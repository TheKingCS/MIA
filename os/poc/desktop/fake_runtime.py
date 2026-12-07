"""
os/poc/desktop/fake_runtime.py
================================

A stand-in for her runtime in D3's runner check (os/poc/desktop/runner.sh): answers GET /api/desktop/search on
127.0.0.1 with what core/desktop_search.as_krunner would for "garage" (a destination and the Ask MIA line), and logs
each request's Authorization header to fake_runtime.log so the check can see the runner signed in. D6's check
(os/poc/desktop/files.sh) also posts files to it: /api/files/upload and /api/inbox/upload are logged with the file's
name and size and answered as her server would. Standard library
only (Fedora's own Python, like the runner).
"""

import json
import sys
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import parse_qs, urlparse


class Handler(BaseHTTPRequestHandler):
    """Answers the desktop search; anything else is 404."""

    def do_GET(self) -> None:  # noqa: N802 - http.server's name
        """The search's answer for the words, shaped as KRunner's replies."""
        with open("fake_runtime.log", "a", encoding="utf-8") as log:
            log.write(f"{self.path} {self.headers.get('Authorization', '')}\n")
        url = urlparse(self.path)
        if url.path != "/api/desktop/search":
            self.send_error(404)
            return
        words = parse_qs(url.query).get("q", [""])[0]
        body = json.dumps({"query": words, "matches": [
            ["mia:hub.html?area=garage", "Garage", "folder-favorites", 100, 0.99,
             {"subtext": "Destination · Vehicles, tools and the work on them."}],
            [f"ask:{words}", f"Ask MIA: {words}", "dialog-messages", 30, 0.1,
             {"subtext": "Opens Talk with these words"}]]}).encode()
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_POST(self) -> None:  # noqa: N802 - http.server's name
        """A file sent by the right-click helper: logged (path, name, size, sign-in) and answered as her server would."""
        size = int(self.headers.get("Content-Length") or 0)
        self.rfile.read(size)
        name = self.headers.get("X-Filename", "")
        with open("fake_runtime.log", "a", encoding="utf-8") as log:
            log.write(f"POST {self.path} {name} {size} {self.headers.get('Authorization', '')}\n")
        path = urlparse(self.path).path
        if path == "/api/files/upload":
            body = {"message": f"Saved {name}.", "path": name}
        elif path == "/api/inbox/upload":
            body = {"received": name, "message": f"Sent {name} to your inbox."}
        else:
            self.send_error(404)
            return
        data = json.dumps(body).encode()
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def log_message(self, *args) -> None:
        """Quiet: the check reads fake_runtime.log instead."""


if __name__ == "__main__":
    HTTPServer(("127.0.0.1", int(sys.argv[1])), Handler).serve_forever()
