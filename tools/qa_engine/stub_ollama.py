"""
tools.qa_engine.stub_ollama
===========================

A tiny stand-in for Ollama's HTTP API on 127.0.0.1 (QA only): /api/tags, /api/version, /api/ps, /api/show.
Usage: python stub_ollama.py <port> <model>

What it does: answers as a model server holding exactly one model (the one named), so MIA's health reports can be
checked with a model "up", and then "down" when the checks kill it (C15-T01, C15-T02).

How: a standard-library HTTPServer that serves forever from the moment it is run; the checks start it by its file
path (tools.qa_engine.common.STUB_OLLAMA) as its own process and SIGKILL it when done. It is not meant to be imported.
"""
import json
import sys
from http.server import BaseHTTPRequestHandler, HTTPServer

PORT, MODEL = int(sys.argv[1]), sys.argv[2]
NAME = MODEL if ":" in MODEL else MODEL + ":latest"
DETAILS = {"family": "llama", "parameter_size": "3.2B", "quantization_level": "Q4_K_M", "format": "gguf"}


class H(BaseHTTPRequestHandler):
    """The stub's request handler."""
    def _send(self, code, obj):
        """Sends obj as a JSON answer with this status code."""
        b = json.dumps(obj).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(b)))
        self.end_headers()
        self.wfile.write(b)

    def do_GET(self):
        """/api/tags lists the one model; /api/version, /api/ps and / answer as Ollama does; anything else is 404."""
        if self.path.startswith("/api/tags"):
            self._send(200, {"models": [{"name": NAME, "model": NAME, "size": 2019393189, "details": DETAILS}]})
        elif self.path.startswith("/api/version"):
            self._send(200, {"version": "0.5.7"})
        elif self.path.startswith("/api/ps"):
            self._send(200, {"models": []})
        elif self.path == "/":
            self._send(200, "Ollama is running")
        else:
            self._send(404, {"error": "not found"})

    def do_POST(self):
        """/api/show describes the one model (404 for any other name); every other POST is 404."""
        n = int(self.headers.get("Content-Length") or 0)
        body = json.loads(self.rfile.read(n) or b"{}")
        if self.path.startswith("/api/show"):
            want = body.get("model") or body.get("name") or ""
            if want in (MODEL, NAME):
                self._send(200, {"details": DETAILS, "model_info": {"llama.context_length": 131072}})
            else:
                self._send(404, {"error": f"model '{want}' not found"})
        else:
            self._send(404, {"error": "not supported by the QA stub"})

    def log_message(self, *a):
        """Keeps quiet: no request log."""
        pass


HTTPServer(("127.0.0.1", PORT), H).serve_forever()
