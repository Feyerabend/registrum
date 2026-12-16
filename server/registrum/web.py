"""A page for a person, served to this machine only.

    python3 -m registrum web [--store-dir DIR] [--cases DIR] [--port 8770] [--play]

The page calls the same tools as an agent does, through `tools.call`. --play copies the records to a
temporary folder first, so that nothing written on the page reaches the originals.

It listens on 127.0.0.1 and has no accounts. Requests that a web page elsewhere could cause are
refused: the Host must be this address, and a call must be JSON and come from this page.
"""

from __future__ import annotations

import argparse
import glob
import json
import os
import shutil
import sys
import tempfile
import traceback
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlsplit

from . import __version__
from .case import Case
from .core import Refused
from .server import doc, options, store_of
from .tools import UnknownTool, call, listing, picture

LARGEST = 64 * 1024


def overview(store, play: bool) -> dict:
    """The records with what a chooser needs. A file that cannot be read is listed with its fault."""
    rows = []
    for n in store.names():
        try:
            with store.locked():
                svc = store.open(n)
                row = {"name": n, "entries": len(svc.rec.items), "isolated": svc.isolated}
                if not svc.isolated:
                    row["authors"] = list(dict.fromkeys(i.act.author for i in svc.rec.items))
            c = Case.find(store.cases, n)
            if c:
                row.update(title=c.info.get("title", ""), about=c.info.get("about", ""), ask=c.info.get("ask", ""))
        except Exception as e:
            row = {"name": n, "fault": f"{type(e).__name__}: {e}"}
        rows.append(row)
    return {"records": rows, "tools": listing(named=True), "play": play, "version": __version__, "folder": store.dir}


class Page(BaseHTTPRequestHandler):
    server_version, sys_version = "registrum", ""
    store = None
    play = False
    hosts: tuple = ()

    def log_message(self, *a):
        pass

    def send(self, code, body, mime="application/json", **extra):
        data = body.encode() if isinstance(body, str) else json.dumps(body, ensure_ascii=False).encode()
        self.send_response(code)
        for k, v in {"Content-Type": mime + "; charset=utf-8", "Content-Length": str(len(data)), "Cache-Control": "no-store",
                     "X-Content-Type-Options": "nosniff", "Referrer-Policy": "no-referrer", "X-Frame-Options": "DENY",
                     "Content-Security-Policy": "default-src 'none'; script-src 'self'; style-src 'self' 'unsafe-inline'; "
                     "connect-src 'self'; img-src 'self' data:; base-uri 'none'; form-action 'none'; frame-ancestors 'none'",
                     **extra}.items():
            self.send_header(k, v)
        self.end_headers()
        if self.command != "HEAD":
            self.wfile.write(data)

    def ours(self) -> bool:
        origin = self.headers.get("Origin")
        if self.headers.get("Host") not in self.hosts or (origin and origin not in [f"http://{h}" for h in self.hosts]):
            self.close_connection = True
            self.send(403, {"error": "this page is served to its own address only"})
            return False
        return True

    def attempt(self, f):
        try:
            return self.send(200, {"result": f()})
        except UnknownTool as e:
            return self.send(404, {"error": f"unknown tool {e}"})
        except (Refused, ValueError) as e:
            return self.send(400, {"error": str(e)})
        except Exception as e:
            traceback.print_exc(file=sys.stderr)
            return self.send(500, {"error": f"{type(e).__name__}: {e}"})

    def do_GET(self):
        if not self.ours():
            return
        u = urlsplit(self.path)
        files = {"/": ("index.html", "text/html"), "/app.js": ("app.js", "text/javascript"), "/style.css": ("style.css", "text/css")}
        if u.path in files:
            name, mime = files[u.path]
            return self.send(200, doc(os.path.join("web_page", name)), mime)
        if u.path == "/api/overview":
            return self.attempt(lambda: overview(self.store, self.play))
        if u.path == "/api/card":
            return self.attempt(lambda: doc("card.md"))
        if u.path == "/api/diagram":
            return self.attempt(lambda: picture(self.store, (parse_qs(u.query).get("record") or [""])[0]))
        self.send(404, {"error": "there is nothing here"})

    do_HEAD = do_GET

    def do_POST(self):
        if not self.ours():
            return
        n = self.headers.get("Content-Length", "")
        if not n.isdigit() or int(n) > LARGEST:
            self.close_connection = True
            return self.send(413, {"error": "the request is too large or gives no length"})
        body = self.rfile.read(int(n))
        if self.path != "/api/call" or self.headers.get_content_type() != "application/json":
            return self.send(404, {"error": "there is nothing here"})

        def go():
            msg = json.loads(body)
            if not isinstance(msg, dict) or not isinstance(msg.get("tool"), str):
                raise ValueError("a call is {\"tool\": NAME, \"args\": {...}}")
            return call(self.store, msg["tool"], msg.get("args"), named=True)
        self.attempt(go)


def serve(store, port: int, play: bool = False) -> ThreadingHTTPServer:
    h = type("Page", (Page,), {"store": store, "play": play})
    s = ThreadingHTTPServer(("127.0.0.1", port), h)
    h.hosts = tuple(f"{a}:{s.server_address[1]}" for a in ("127.0.0.1", "localhost"))
    return s


def main(argv=None):
    ap = options(argparse.ArgumentParser(prog="registrum web", description="A page for a person, on this machine only."))
    ap.add_argument("--port", type=int, default=8770)
    ap.add_argument("--play", action="store_true", help="work on a copy of the records, which is gone when the page is stopped")
    ap.add_argument("--no-open", action="store_true", help="do not open a browser")
    o = ap.parse_args(argv)
    store, tmp = store_of(o), None
    if o.play:
        tmp = tempfile.TemporaryDirectory(prefix="registrum-")
        for f in glob.glob(os.path.join(glob.escape(store.dir), "*.json")):
            shutil.copy(f, tmp.name)
        store.dir = tmp.name
    try:
        s = serve(store, o.port, o.play)
    except OSError as e:
        sys.exit(f"cannot use port {o.port} ({e.strerror}); try --port {o.port + 1}")
    url = f"http://127.0.0.1:{s.server_address[1]}/"
    print(f"registrum page: {url}   (Ctrl-C stops it)", flush=True)
    if not o.no_open:
        webbrowser.open(url)
    try:
        s.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        s.server_close()
        if tmp:
            tmp.cleanup()


if __name__ == "__main__":
    main()
