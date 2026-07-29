"""Local preview server for a pgzero2web build.

pygbag has a dev-only quirk: when the page URL starts with `http://localhost:8...`
it force-redirects its WebAssembly wheel downloads to `http://localhost:8000/cdn/`,
which a plain static server does not host — so the game hangs on "Loading...".
Serving from any port that does NOT begin with 8 (default 9000) avoids the redirect,
so pygbag loads those wheels from its real CDN, exactly like a live deploy.
"""

from __future__ import annotations

import http.server
import webbrowser
from functools import partial
from pathlib import Path


def serve(web_dir, port=9000, open_browser=True, log=print):
    web_dir = Path(web_dir).expanduser().resolve()
    if not (web_dir / "index.html").is_file():
        raise SystemExit(f"no index.html in {web_dir} — is this a built site?")

    if str(port).startswith("8"):
        log(f"  note : port {port} starts with 8 and breaks pygbag's wheel loading; using 9000")
        port = 9000

    handler = partial(http.server.SimpleHTTPRequestHandler, directory=str(web_dir))
    httpd = http.server.ThreadingHTTPServer(("localhost", port), handler)
    url = f"http://localhost:{port}"
    log(f"serving {web_dir}\n  -> {url}   (Ctrl+C to stop)")
    if open_browser:
        webbrowser.open(url)
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        log("\nstopped.")
