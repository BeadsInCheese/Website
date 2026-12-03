"""Zero-dependency static HTTP server for the aarnituli homepage.

Run with:
    python server.py
Then open http://127.0.0.1:8765 in your browser.
"""

from __future__ import annotations

import os
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

SITE_DIR = Path(__file__).resolve().parent / "site"
HOST = "127.0.0.1"
PORT = int(os.environ.get("PORT", "8765"))


class StaticHandler(SimpleHTTPRequestHandler):
    # Make sure ES modules and markdown are served with sensible types.
    extensions_map = {
        **SimpleHTTPRequestHandler.extensions_map,
        ".js": "text/javascript",
        ".mjs": "text/javascript",
        ".md": "text/markdown; charset=utf-8",
        ".json": "application/json",
    }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(SITE_DIR), **kwargs)

    def end_headers(self) -> None:
        self.send_header("Cache-Control", "no-store")
        super().end_headers()


def main() -> None:
    server = ThreadingHTTPServer((HOST, PORT), StaticHandler)
    print(f"Serving {SITE_DIR.name}/ at http://{HOST}:{PORT}")
    print("Press Ctrl+C to stop.")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nServer stopped.")
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
