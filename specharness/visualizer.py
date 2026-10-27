"""Local HTTP visualizer server for CoreBase DevFlow."""
from __future__ import annotations

import functools
import http.server
import os
import socketserver
import sys
import threading
import urllib.parse
import webbrowser
from pathlib import Path


class DevFlowRequestHandler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *args, root_dir: Path | None = None, **kwargs):
        self.root_dir = root_dir or Path(__file__).resolve().parent.parent
        self.product_page_dir = self.root_dir / "product-page"
        self.infographics_dir = self.root_dir / "infographics"
        self.docs_dir = self.root_dir / "docs"
        super().__init__(*args, directory=str(self.product_page_dir), **kwargs)

    def translate_path(self, path: str) -> str:
        parsed = urllib.parse.urlparse(path).path
        clean = urllib.parse.unquote(parsed).lstrip("/")
        if clean.startswith("infographics/"):
            sub = clean.removeprefix("infographics/")
            target = (self.infographics_dir / sub).resolve()
            if target.is_relative_to(self.infographics_dir.resolve()) and target.is_file():
                return str(target)
        elif clean.startswith("docs/"):
            sub = clean.removeprefix("docs/")
            target = (self.docs_dir / sub).resolve()
            if target.is_relative_to(self.docs_dir.resolve()) and target.is_file():
                return str(target)
        target = (self.product_page_dir / clean).resolve()
        if target.is_relative_to(self.product_page_dir.resolve()) and (target.is_file() or target.is_dir()):
            return str(target)
        return str(self.product_page_dir / "index.html")

    def log_message(self, format, *args):
        # Suppress noisy standard logs unless verbose
        pass


def serve(root: Path, port: int = 8080, open_browser: bool = True) -> int:
    root = root.resolve()
    handler_factory = functools.partial(DevFlowRequestHandler, root_dir=root)
    chosen_port = port
    max_tries = 20

    server = None
    for p in range(chosen_port, chosen_port + max_tries):
        try:
            server = socketserver.TCPServer(("127.0.0.1", p), handler_factory)
            chosen_port = p
            break
        except OSError:
            continue

    if server is None:
        print(f"Error: Could not bind local HTTP server in port range {port}-{port + max_tries}", file=sys.stderr)
        return 1

    url = f"http://127.0.0.1:{chosen_port}/"
    print(f"==> CoreBase DevFlow Product Page running at: {url}")
    print("Press Ctrl+C to stop.")

    if open_browser:
        threading.Timer(0.5, lambda: webbrowser.open(url)).start()

    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nStopping visualizer...")
    finally:
        server.server_close()
    return 0
