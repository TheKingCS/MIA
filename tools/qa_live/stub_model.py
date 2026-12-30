"""
tools.qa_live.stub_model
========================

A stand-in for Ollama's HTTP API on 127.0.0.1, for proving the live-model benchmark's plumbing in a session that has
no real model (QA only). Usage: ``python stub_model.py <port> <model> [script.json]``.

What it does: answers as a model server holding exactly one model (the one named): /api/tags, /api/version, /api/ps
and / as Ollama does, /api/show for that model, /api/generate with an empty answer (so MIA keeps no memory notes from
it), and /api/chat with either a fixed reply or, when a script is given, scripted rounds. It is not a model: against
it most benchmark cases are expected to fail; what it shows is that every case runs end to end and every automatic rule is evaluated.

How: a standard-library HTTPServer that serves forever from the moment it is run; the runner starts it by its file
path as its own process and kills it when done. A script is a JSON list of ``{"when": <words>, "rounds": [<round>,
...]}``: the first entry whose words appear (case-insensitively) in the conversation's last user message answers;
the round used is the number of assistant messages after that user message (0 for the first call of a turn, 1 after
one round of lookups, and so on), and a round is ``{"content": <text>, "tool_calls": [{"name": ..., "arguments":
{...}}]}``. Past its last round, or when no entry matches, the fixed reply is given. Every request it answers is
appended to ``<script>.log`` as one JSON line when a script is given, so a run can show what MIA sent. It is not
meant to be imported.
"""
import json
import sys
from http.server import BaseHTTPRequestHandler, HTTPServer

PORT, MODEL = int(sys.argv[1]), sys.argv[2]
SCRIPT_PATH = sys.argv[3] if len(sys.argv) > 3 else ""
SCRIPT = json.loads(open(SCRIPT_PATH, encoding="utf-8").read()) if SCRIPT_PATH else []
NAME = MODEL if ":" in MODEL else MODEL + ":latest"
DETAILS = {"family": "qwen2", "parameter_size": "14.8B", "quantization_level": "Q4_K_M", "format": "gguf"}
FIXED = "This is the QA stub model speaking; it has no real answer."


def last_user(messages):
    """The index and text of the last user message in a chat request ((-1, "") when there is none)."""
    for i in range(len(messages) - 1, -1, -1):
        if messages[i].get("role") == "user":
            return i, str(messages[i].get("content") or "")
    return -1, ""


def scripted(messages):
    """The scripted round for this chat request, or None when the script has nothing for it."""
    i, said = last_user(messages)
    rounds_done = sum(1 for m in messages[i + 1:] if m.get("role") == "assistant") if i >= 0 else 0
    for entry in SCRIPT:
        if str(entry.get("when", "")).lower() in said.lower():
            rounds = entry.get("rounds") or []
            return rounds[rounds_done] if rounds_done < len(rounds) else None
    return None


def note(path, body, answer):
    """Appends one request and the stub's answer to the script's log (only when a script is given)."""
    if not SCRIPT_PATH:
        return
    tools = [t.get("function", {}).get("name", "") for t in body.get("tools") or []]
    _i, said = last_user(body.get("messages") or [])
    with open(SCRIPT_PATH + ".log", "a", encoding="utf-8") as f:
        f.write(json.dumps({"path": path, "last_user": said[:300], "tools_offered": tools, "answer": answer}) + "\n")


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
            self._send(200, {"models": [{"name": NAME, "model": NAME, "size": 9000000000, "details": DETAILS}]})
        elif self.path.startswith("/api/version"):
            self._send(200, {"version": "0.5.7"})
        elif self.path.startswith("/api/ps"):
            self._send(200, {"models": []})
        elif self.path == "/":
            self._send(200, "Ollama is running")
        else:
            self._send(404, {"error": "not found"})

    def do_POST(self):
        """/api/chat answers from the script or with the fixed reply; /api/generate with an empty answer; /api/show
        describes the one model (404 for another name); anything else (embeddings included) is 404."""
        n = int(self.headers.get("Content-Length") or 0)
        body = json.loads(self.rfile.read(n) or b"{}")
        if self.path.startswith("/api/chat"):
            got = scripted(body.get("messages") or [])
            message = {"role": "assistant", "content": FIXED}
            if got is not None:
                message = {"role": "assistant", "content": got.get("content", ""),
                           "tool_calls": [{"function": {"name": c["name"], "arguments": c.get("arguments", {})}}
                                          for c in got.get("tool_calls", [])]}
            note(self.path, body, message)
            self._send(200, {"model": NAME, "message": message, "done": True})
        elif self.path.startswith("/api/generate"):
            self._send(200, {"model": NAME, "response": "", "done": True})  # no memory notes from the stub
        elif self.path.startswith("/api/show"):
            want = body.get("model") or body.get("name") or ""
            if want in (MODEL, NAME):
                self._send(200, {"details": DETAILS, "model_info": {"qwen2.context_length": 32768}})
            else:
                self._send(404, {"error": f"model '{want}' not found"})
        else:
            self._send(404, {"error": "not supported by the QA stub"})

    def log_message(self, *a):
        """Keeps quiet: no request log on stderr."""
        pass


HTTPServer(("127.0.0.1", PORT), H).serve_forever()
