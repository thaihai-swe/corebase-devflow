#!/usr/bin/env bash
set -euo pipefail
HERE="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
usage() {
  cat <<'EOF'
Usage: bash /path/to/devflow/install.sh [--host DIRECTORY] [--target PATH] [--apply|--dry-run|--validate|--uninstall] [--no-init]
Defaults: --host .agents, --target . --apply --init.
--host sets the repository-relative host root, for example .agents, .claude, or .gemini.
--target . resolves relative to the directory where you run the command, not to install.sh.
Python 3.9+ is required. Runtime, launcher and state are stored under .devflow/.
EOF
}
TARGET="."; HOST=".agents"; MODE="apply"; INIT=true
while (($#)); do
  case "$1" in
    --target) [[ $# -ge 2 ]] || { usage; exit 2; }; TARGET="$2"; shift 2;;
    --host) [[ $# -ge 2 ]] || { usage; exit 2; }; HOST="$2"; shift 2;;
    --dry-run) MODE="plan"; shift;;
    --apply) MODE="apply"; shift;;
    --validate) MODE="validate"; shift;;
    --uninstall) MODE="uninstall"; shift;;
    --init) INIT=true; shift;;
    --no-init) INIT=false; shift;;
    -h|--help) usage; exit 0;;
    *) echo "Unknown argument: $1" >&2; usage; exit 2;;
  esac
done
find_or_provision_python() {
  if [[ -n "${PYTHON:-}" ]]; then
    if "$PYTHON" -c 'import sys; raise SystemExit(0 if sys.version_info >= (3, 9) else 1)' 2>/dev/null; then
      echo "$PYTHON"
      return 0
    fi
  fi

  for candidate in python3.14 python3.13 python3.12 python3.11 python3.10 python3.9 python3; do
    if command -v "$candidate" >/dev/null 2>&1; then
      if "$candidate" -c 'import sys; raise SystemExit(0 if sys.version_info >= (3, 9) else 1)' 2>/dev/null; then
        echo "$candidate"
        return 0
      fi
    fi
  done

  local uv_bin=""
  for candidate in uv "$HOME/.local/bin/uv" "$HOME/.cargo/bin/uv" /opt/homebrew/bin/uv /usr/local/bin/uv; do
    if command -v "$candidate" >/dev/null 2>&1; then
      uv_bin="$candidate"
      break
    elif [[ -x "$candidate" ]]; then
      uv_bin="$candidate"
      break
    fi
  done

  if [[ -n "$uv_bin" ]]; then
    local uv_py
    uv_py="$("$uv_bin" python find ">=3.9" 2>/dev/null || true)"
    if [[ -n "$uv_py" && -x "$uv_py" ]]; then
      echo "$uv_py"
      return 0
    fi
    echo "==> uv detected; provisioning standalone Python 3.11..." >&2
    "$uv_bin" python install 3.11 >&2 || true
    uv_py="$("$uv_bin" python find ">=3.9" 2>/dev/null || true)"
    if [[ -n "$uv_py" && -x "$uv_py" ]]; then
      echo "$uv_py"
      return 0
    fi
  fi

  if command -v curl >/dev/null 2>&1; then
    echo "==> Python 3.9+ not found. Bootstrapping standalone uv to provision Python 3.11..." >&2
    if curl -LsSf https://astral.sh/uv/install.sh | sh >&2; then
      export PATH="$HOME/.local/bin:$HOME/.cargo/bin:$PATH"
      uv_bin="$HOME/.local/bin/uv"
      [[ -x "$uv_bin" ]] || uv_bin="$HOME/.cargo/bin/uv"
      if [[ -x "$uv_bin" ]]; then
        "$uv_bin" python install 3.11 >&2 || true
        local uv_py
        uv_py="$("$uv_bin" python find ">=3.9" 2>/dev/null || true)"
        if [[ -n "$uv_py" && -x "$uv_py" ]]; then
          echo "$uv_py"
          return 0
        fi
      fi
    fi
  fi

  echo "ERROR: Python 3.9+ is required but could not be located or provisioned." >&2
  exit 1
}

RESOLVED_PYTHON="$(find_or_provision_python)"
PYTHON="$RESOLVED_PYTHON"
export PYTHONPATH="$HERE${PYTHONPATH:+:$PYTHONPATH}"
"$PYTHON" -m specharness "install-$MODE" --root "$TARGET" --host "$HOST"
if [[ "$MODE" == apply && "$INIT" == true ]]; then
  "$PYTHON" -m specharness workspace-apply --root "$TARGET"
elif [[ "$MODE" == plan && "$INIT" == true ]]; then
  "$PYTHON" -m specharness workspace-plan --root "$TARGET"
fi
