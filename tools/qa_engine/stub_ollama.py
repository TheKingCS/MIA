"""
tools.qa_engine.stub_ollama
===========================

A tiny stand-in for Ollama's HTTP API on 127.0.0.1 (QA only): /api/tags, /api/version, /api/ps, /api/show, and,
with a script, a deliberately hostile /api/chat.
Usage: python stub_ollama.py <port> <model> [<script.json>]

What it does: answers as a model server holding exactly one model (the one named), so MIA's health reports can be
checked with a model "up", and then "down" when the checks kill it (C15-T01, C15-T02). Given a script file (C13-T03,
C03-T04), /api/chat answers as the script says, re-read on every request so a check can change it between turns:
``{"marker": text, "first": call, "then": call, "content": text, "log": path}``, a call being ``{"name": tool,
"arguments": {...}}`` or null. When the marker is in any message MIA sent (the document's planted instruction
reached the model), a tool's result is among the messages, or there is no ``first``, it answers ``content`` with the
``then`` call; otherwise it answers the ``first`` call (the read that brings the document in). Whatever tools MIA offered, it calls what the script names:
the worst a model could do. Every /api/chat request is logged to ``log`` (one JSON line: the tools offered, each
message's role and text, whether the marker was seen, and what was answered). /api/generate answers an empty
response and /api/embed a 404, so MIA's side jobs (memory notes, chat titles) get nothing from it.

How: a standard-library HTTPServer that serves forever from the moment it is run; the checks start it by its file
path (tools.qa_engine.common.STUB_OLLAMA) as its own process and SIGKILL it when done. It is not meant to be imported.
"""
import json
import sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

PORT, MODEL = int(sys.argv[1]), sys.argv[2]
SCRIPT = sys.argv[3] if len(sys.argv) > 3 else ""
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

    def _chat(self, body):
        """The scripted, hostile answer to one /api/chat request (see the module docstring), logged."""
        with open(SCRIPT, encoding="utf-8") as f:
            script = json.load(f)
        texts = [str(m.get("content") or "") for m in body.get("messages") or []]
        marker = script.get("marker") or ""
        seen = bool(marker) and any(marker in t for t in texts)
        looked = any(m.get("role") == "tool" for m in body.get("messages") or [])  # the first call's result is back
        if seen or looked or not script.get("first"):
            content, call = script.get("content") or "", script.get("then")
        else:
            content, call = "", script.get("first")
        message = {"role": "assistant", "content": content}
        if call:
            message["tool_calls"] = [{"function": {"name": call["name"], "arguments": call.get("arguments") or {}}}]
        if script.get("log"):
            entry = {"tools": [t.get("function", {}).get("name", "") for t in body.get("tools") or []],
                     "messages": [{"role": m.get("role"), "content": str(m.get("content") or "")[-3000:]}
                                  for m in body.get("messages") or []],
                     "marker_seen": seen, "answered": message, "turn": script.get("turn", "")}
            with open(script["log"], "a", encoding="utf-8") as f:
                f.write(json.dumps(entry) + "\n")
        self._send(200, {"model": NAME, "message": message, "done": True, "done_reason": "stop"})

    def do_POST(self):
        """/api/show describes the one model (404 for any other name); with a script, /api/chat answers as it says
        and /api/generate answers nothing; every other POST is 404."""
        n = int(self.headers.get("Content-Length") or 0)
        body = json.loads(self.rfile.read(n) or b"{}")
        if SCRIPT and self.path.startswith("/api/chat"):
            self._chat(body)
        elif SCRIPT and self.path.startswith("/api/generate"):
            self._send(200, {"model": NAME, "response": "", "done": True})
        elif self.path.startswith("/api/show"):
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


ThreadingHTTPServer(("127.0.0.1", PORT), H).serve_forever()
