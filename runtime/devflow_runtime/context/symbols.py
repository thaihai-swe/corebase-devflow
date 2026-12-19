"""Pure definition matching on already bounded source text."""
from __future__ import annotations

import re
from pathlib import Path


def python_tree(content):
    import ast
    return ast.parse(content)


def match_symbol(content, locator, symbol, digest, patterns, prepared=None):
    matches = []
    suffix = Path(locator).suffix.lower()
    if suffix == '.py':
        import ast
        try:
            tree = (prepared.tree if prepared else python_tree)(content)

            def walk(node, prefix=''):
                for child in ast.iter_child_nodes(node):
                    if isinstance(child, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                        name = prefix + child.name
                        if ('.' in symbol and name == symbol) or ('.' not in symbol and child.name == symbol):
                            first = min([child.lineno] + [d.lineno for d in child.decorator_list])
                            matches.append({'kind': type(child).__name__, 'qualified_name': name,
                                            'start_line': first, 'end_line': child.end_lineno,
                                            'confidence': 'AST_DEFINITION'})
                        walk(child, name + '.')
                    else:
                        walk(child, prefix)
            walk(tree)
        except (SyntaxError, RecursionError):
            pass
    elif suffix in patterns:
        pat = patterns[suffix]
        target = symbol.rsplit('.', 1)[-1]
        all_lines = content.splitlines()
        for number, line in enumerate(all_lines, 1):
            m = pat.match(line)
            if m and m.group(1) == target:
                matches.append({'kind': 'definition', 'qualified_name': m.group(1),
                                'start_line': number, 'end_line': min(len(all_lines), number + 40),
                                'confidence': 'HEURISTIC_OUTLINE'})
    if not matches:
        for number, line in enumerate(content.splitlines(), 1):
            if re.search(r'(?<![\w$])' + re.escape(symbol.rsplit('.', 1)[-1]) + r'(?![\w$])', line):
                matches.append({'kind': 'text-match', 'start_line': number, 'end_line': number,
                                'confidence': 'TEXT_MATCH_NOT_SEMANTIC'})
                if len(matches) >= 60:
                    break
    bounded = matches[:60]
    basis = bounded[0]['confidence'] if bounded else 'NONE'
    result = {
        'path': locator, 'source': locator, 'symbol': symbol,
        'status': 'MISSING' if not matches else 'AMBIGUOUS' if len(matches) > 1 else 'RETRIEVED',
        'retrieval': 'python-ast' if basis == 'AST_DEFINITION' else 'polyglot-outline' if basis == 'HEURISTIC_OUTLINE' else 'bounded-text-fallback',
        'matches': bounded, 'truncated': len(matches) >= 60, 'sha256': digest,
    }
    return result
