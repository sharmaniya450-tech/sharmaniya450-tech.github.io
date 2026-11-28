#!/usr/bin/env python3
"""Serve the mirrored site locally with the same clean URLs as the live site.

    python3 serve.py            # http://localhost:8000
    python3 serve.py 3000       # custom port

/contact -> contact.html, /work/braven -> work/braven.html, /contact.html redirects to /contact
(Framer's runtime routes by URL path, so it needs the clean form).
"""
import http.server, os, sys, urllib.parse

ROOT = os.path.dirname(os.path.abspath(__file__))
PORT = int(sys.argv[1]) if len(sys.argv) > 1 else 8000


class Handler(http.server.SimpleHTTPRequestHandler):
    extensions_map = {**http.server.SimpleHTTPRequestHandler.extensions_map,
                      ".mjs": "text/javascript", ".js": "text/javascript",
                      ".woff2": "font/woff2", ".json": "application/json"}

    def __init__(self, *a, **kw):
        super().__init__(*a, directory=ROOT, **kw)

    def do_GET(self):
        path, _, query = self.path.partition("?")
        if not path.startswith("/_assets/"):
            if path.endswith(".html"):
                clean = path[:-5]
                clean = "/" if clean in ("/index", "") else clean
                self.send_response(301)
                self.send_header("Location", clean + (("?" + query) if query else ""))
                self.end_headers()
                return
            rel = path.strip("/")
            target = "index.html" if rel == "" else rel + ".html"
            if os.path.isfile(os.path.join(ROOT, target)):
                self.path = "/" + target
            elif not os.path.isfile(os.path.join(ROOT, rel)):
                self.send_response(404)
                self.send_header("Content-Type", "text/html; charset=utf-8")
                self.end_headers()
                with open(os.path.join(ROOT, "404.html"), "rb") as f:
                    self.wfile.write(f.read())
                return
        else:
            self.path = path
            rng = self.headers.get("Range")
            fpath = os.path.join(ROOT, path.lstrip("/"))
            qs = urllib.parse.parse_qs(query)
            if "range" in qs and os.path.isfile(fpath):
                return self.send_query_ranges(fpath, qs["range"][0])
            if rng and rng.startswith("bytes=") and os.path.isfile(fpath):
                return self.send_range(fpath, rng[6:])
        super().do_GET()

    def send_query_ranges(self, fpath, spec):
        # Framer CMS: GET file.framercms?range=0-99,200-299 -> those byte slices concatenated
        out = bytearray()
        with open(fpath, "rb") as f:
            for part in spec.split(","):
                a, _, b = part.partition("-")
                f.seek(int(a))
                out += f.read(int(b) - int(a) + 1)
        self.send_response(200)
        self.send_header("Content-Type", "application/octet-stream")
        self.send_header("Content-Length", str(len(out)))
        self.end_headers()
        self.wfile.write(bytes(out))

    def send_range(self, fpath, spec):
        # Framer's CMS reads its .framercms data files with HTTP Range requests
        size = os.path.getsize(fpath)
        start_s, _, end_s = spec.split(",")[0].strip().partition("-")
        if start_s == "":
            start, end = max(0, size - int(end_s)), size - 1
        else:
            start, end = int(start_s), (int(end_s) if end_s else size - 1)
        end = min(end, size - 1)
        if start > end:
            self.send_response(416)
            self.send_header("Content-Range", f"bytes */{size}")
            self.end_headers()
            return
        self.send_response(206)
        self.send_header("Content-Type", self.guess_type(fpath))
        self.send_header("Content-Range", f"bytes {start}-{end}/{size}")
        self.send_header("Content-Length", str(end - start + 1))
        self.send_header("Accept-Ranges", "bytes")
        self.end_headers()
        with open(fpath, "rb") as f:
            f.seek(start)
            self.wfile.write(f.read(end - start + 1))


if __name__ == "__main__":
    print(f"Serving on http://localhost:{PORT}")
    http.server.ThreadingHTTPServer(("", PORT), Handler).serve_forever()
