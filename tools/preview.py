"""Build and serve _site locally on http://127.0.0.1:4174 with multi-threading and HTTP Range (206) support."""

from __future__ import annotations

import argparse
import functools
import http.server
import os
import re
from pathlib import Path

from build_site import ROOT, build_site

RANGE_RE = re.compile(r"bytes=(\d*)-(\d*)")


class PreviewHandler(http.server.SimpleHTTPRequestHandler):
    extensions_map = {
        **http.server.SimpleHTTPRequestHandler.extensions_map,
        ".webm": "video/webm",
        ".wav": "audio/wav",
        ".mp4": "video/mp4",
        ".vtt": "text/vtt; charset=utf-8",
        ".woff2": "font/woff2",
        ".svg": "image/svg+xml",
        ".json": "application/json; charset=utf-8",
        ".md": "text/markdown; charset=utf-8",
        ".webmanifest": "application/manifest+json; charset=utf-8",
    }

    def end_headers(self) -> None:
        self.send_header("Accept-Ranges", "bytes")
        self.send_header("Cache-Control", "no-store")
        super().end_headers()

    def do_GET(self) -> None:
        range_header = self.headers.get("Range")
        if range_header:
            path = self.translate_path(self.path)
            if os.path.isfile(path):
                self._serve_range(path, range_header)
                return
        try:
            super().do_GET()
        except (BrokenPipeError, ConnectionResetError, ConnectionAbortedError):
            pass

    def _serve_range(self, file_path: str, range_header: str) -> None:
        m = RANGE_RE.match(range_header.strip())
        if not m:
            super().do_GET()
            return
        size = os.path.getsize(file_path)
        start_s, end_s = m.group(1), m.group(2)
        if start_s == "" and end_s == "":
            self.send_error(416)
            return
        if start_s == "":
            length = int(end_s)
            start = max(0, size - length)
            end = size - 1
        else:
            start = int(start_s)
            end = int(end_s) if end_s else size - 1
        if start >= size or end < start:
            self.send_response(416)
            self.send_header("Content-Range", f"bytes */{size}")
            self.end_headers()
            return
        end = min(end, size - 1)
        length = end - start + 1
        ctype = self.guess_type(file_path)

        try:
            with open(file_path, "rb") as fh:
                fh.seek(start)
                self.send_response(206)
                self.send_header("Content-Type", ctype)
                self.send_header("Content-Range", f"bytes {start}-{end}/{size}")
                self.send_header("Content-Length", str(length))
                self.end_headers()
                remaining = length
                while remaining > 0:
                    chunk = fh.read(min(65536, remaining))
                    if not chunk:
                        break
                    self.wfile.write(chunk)
                    remaining -= len(chunk)
        except (BrokenPipeError, ConnectionResetError, ConnectionAbortedError):
            pass

    def send_error(self, code: int, message: str | None = None, explain: str | None = None) -> None:
        if code == 404:
            not_found = Path(self.directory) / "404.html"
            if not_found.exists():
                body = not_found.read_bytes()
                self.send_response(404)
                self.send_header("Content-Type", "text/html; charset=utf-8")
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                self.wfile.write(body)
                return
        super().send_error(code, message, explain)


class ThreadedPreviewServer(http.server.ThreadingHTTPServer):
    allow_reuse_address = True
    daemon_threads = True


def main() -> None:
    parser = argparse.ArgumentParser(description="Build and preview 1749.io locally.")
    parser.add_argument("--port", type=int, default=4174)
    parser.add_argument("--host", default="127.0.0.1")
    args = parser.parse_args()

    out_dir = ROOT / "_site"
    build_site(out_dir, base_url=f"http://{args.host}:{args.port}")

    handler = functools.partial(PreviewHandler, directory=str(out_dir))
    with ThreadedPreviewServer((args.host, args.port), handler) as httpd:
        print(f"Serving 1749.io preview at http://{args.host}:{args.port}/ (Ctrl+C to stop)", flush=True)
        httpd.serve_forever()


if __name__ == "__main__":
    main()
