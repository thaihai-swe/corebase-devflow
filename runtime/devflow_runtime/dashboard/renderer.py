"""Embed trusted templates and assets; escape artifact values at insertion."""
import base64
import hashlib
from html import escape
from pathlib import Path
from string import Template

from ..context.sources import scrub

ASSETS = Path(__file__).with_name('assets')


def text(value):
    return escape(scrub(str(value))[:512])


def page(title, label, headline, views, stats, content, badge=''):
    script = (ASSETS / 'dashboard.js').read_text(encoding='utf-8')
    digest = base64.b64encode(hashlib.sha256(script.encode()).digest()).decode()
    nav = ''.join(f'<a href="#{name}">{name}</a>' for name in views)
    metrics = ''.join(f'<a href="#{target}"><strong>{value}</strong>{caption}</a>'
                      for target, value, caption in stats)
    template = Template((ASSETS / 'dashboard.html').read_text(encoding='utf-8'))
    output = template.substitute(title=title, label=label, headline=headline, badge=badge,
                                 nav=nav, metrics=metrics, content=content, digest=digest,
                                 css=(ASSETS / 'dashboard.css').read_text(encoding='utf-8'),
                                 script=script).encode('utf-8')
    if len(output) > 16 * 1024 * 1024:
        raise ValueError('Report exceeds 16 MiB; narrow focus')
    return output
