"""Serve E:/Ideas/_gallery and accept exported files from the export page.

GET  /<path>            static files from the gallery folder
POST /save/<relpath>    writes the body to export/<relpath>
POST /log               appends one JSON line to export/log.jsonl
Usage: python -I serve_export.py [port]
"""
import http.server
import os
import sys

ROOT = os.path.abspath(os.environ.get("GALLERY_DIR", "E:/Ideas/_gallery"))
OUT = os.path.join(ROOT, "export")


class H(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *a, **k):
        super().__init__(*a, directory=ROOT, **k)

    def log_message(self, fmt, *args):
        pass

    def do_POST(self):
        n = int(self.headers.get("Content-Length") or 0)
        body = self.rfile.read(n)
        if self.path.startswith("/save/"):
            rel = self.path[len("/save/"):].split("?")[0]
            rel = os.path.normpath(rel)
            if rel.startswith("..") or os.path.isabs(rel):
                self.send_response(400); self.end_headers(); return
            dst = os.path.join(OUT, rel)
            os.makedirs(os.path.dirname(dst), exist_ok=True)
            with open(dst, "wb") as f:
                f.write(body)
        elif self.path.startswith("/log"):
            os.makedirs(OUT, exist_ok=True)
            with open(os.path.join(OUT, "log.jsonl"), "ab") as f:
                f.write(body + b"\n")
        else:
            self.send_response(404); self.end_headers(); return
        self.send_response(200)
        self.send_header("Content-Length", "2")
        self.end_headers()
        self.wfile.write(b"ok")


if __name__ == "__main__":
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 8766
    http.server.ThreadingHTTPServer(("127.0.0.1", port), H).serve_forever()
