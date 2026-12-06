#!/usr/bin/env python3
"""Lightweight multi-threaded HTTP server for outsmart-ai-skills docs/ and output/.

Supports HTTP Range requests (206 Partial Content) so MP4 videos and MP3 audio
stream and scrub smoothly in Chrome, Safari, and mobile browsers over LAN.

Usage:
    python3 scripts/serve_docs.py [--host 0.0.0.0] [--port 18400]
"""

from __future__ import annotations

import argparse
import mimetypes
import os
import re
import socket
from http import HTTPStatus
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import unquote

REPO_ROOT = Path(__file__).resolve().parents[1]
DOCS_DIR = REPO_ROOT / "docs"
OUTPUT_DIR = REPO_ROOT / "output"

RANGE_RE = re.compile(r"bytes=(\d*)-(\d*)")


class ReusableThreadingHTTPServer(ThreadingHTTPServer):
    allow_reuse_address = True


class RangeAwareHandler(SimpleHTTPRequestHandler):
    """Serves docs/ at / and output/ at /output/, with HTTP Range support."""

    def log_message(self, format: str, *args: object) -> None:
        try:
            super().log_message(format, *args)
        except OSError:
            # Never drop an HTTP response if stdout/stderr PTY was detached or closed.
            pass

    def translate_path(self, path: str) -> str:
        clean = unquote(path.split("?", 1)[0].split("#", 1)[0])
        if clean == "/output" or clean.startswith("/output/"):
            rel = clean[len("/output"):].lstrip("/")
            base = OUTPUT_DIR.resolve()
        else:
            rel = clean.lstrip("/")
            base = DOCS_DIR.resolve()

        candidate = (base / rel).resolve()
        # Prevent path traversal outside allowed roots
        if base not in candidate.parents and candidate != base:
            return str(base / "__forbidden__")
        return str(candidate)

    def end_headers(self) -> None:
        self.send_header("Accept-Ranges", "bytes")
        self.send_header("Cache-Control", "no-cache")
        super().end_headers()

    def do_GET(self) -> None:
        range_header = self.headers.get("Range")
        path = self.translate_path(self.path)
        if not range_header or not os.path.isfile(path):
            super().do_GET()
            return

        match = RANGE_RE.match(range_header.strip())
        if not match:
            super().do_GET()
            return

        file_size = os.path.getsize(path)
        start_str, end_str = match.groups()
        if start_str == "" and end_str == "":
            self.send_error(HTTPStatus.REQUESTED_RANGE_NOT_SATISFIABLE)
            return

        if start_str == "":
            length = int(end_str)
            start = max(0, file_size - length)
            end = file_size - 1
        else:
            start = int(start_str)
            end = int(end_str) if end_str else file_size - 1

        if start >= file_size or end < start:
            self.send_response(HTTPStatus.REQUESTED_RANGE_NOT_SATISFIABLE)
            self.send_header("Content-Range", f"bytes */{file_size}")
            self.end_headers()
            return

        end = min(end, file_size - 1)
        chunk_len = end - start + 1
        ctype, _ = mimetypes.guess_type(path)
        self.send_response(HTTPStatus.PARTIAL_CONTENT)
        self.send_header("Content-Type", ctype or "application/octet-stream")
        self.send_header("Content-Range", f"bytes {start}-{end}/{file_size}")
        self.send_header("Content-Length", str(chunk_len))
        self.end_headers()

        with open(path, "rb") as fh:
            fh.seek(start)
            remaining = chunk_len
            while remaining > 0:
                buf = fh.read(min(65536, remaining))
                if not buf:
                    break
                try:
                    self.wfile.write(buf)
                except BrokenPipeError:
                    break
                remaining -= len(buf)


def main() -> int:
    parser = argparse.ArgumentParser(description="Serve outsmart-ai-skills HTML pages, PDFs & MP4s over LAN HTTP.")
    parser.add_argument("--host", default="0.0.0.0", help="Bind address (default: 0.0.0.0)")
    parser.add_argument("--port", type=int, default=18400, help="HTTP port (default: 18400)")
    args = parser.parse_args()

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    hostname = socket.gethostname()
    local_host = hostname if hostname.endswith(".local") else f"{hostname}.local"

    server = ReusableThreadingHTTPServer((args.host, args.port), RangeAwareHandler)
    print(f"Serving outsmart-ai-skills on http://{args.host}:{args.port}", flush=True)
    print(f"  Showcase Guide : http://{local_host}:{args.port}/", flush=True)
    print(f"  Yes-Bot Game   : http://{local_host}:{args.port}/demo-yes-bot.html", flush=True)
    print(f"  Voiced Short   : http://{local_host}:{args.port}/video/short-9x16.html", flush=True)
    print(f"  Short MP4      : http://{local_host}:{args.port}/video/out/kids_ai_skills_short.mp4", flush=True)
    print(f"  Generated Out  : http://{local_host}:{args.port}/output/", flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nStopped HTTP server.")
    finally:
        server.server_close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
