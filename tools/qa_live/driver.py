"""
tools.qa_live.driver
====================

The child process of the live-model benchmark (QA only; nothing here edits MIA's code): one test's cases run through
MIA's real runtime and its real typed-message path, with every tool call and model round recorded.

Usage (the runner starts it; not meant to be run by hand): ``python -m tools.qa_live.driver <spec.json> <out.json>``
with ``MIA_HOME`` set to a throwaway home the runner already made (a profile with a password, the server and model
settings) and ``PYTHONPATH`` holding the MIA checkout under test.

What it does, in order:

1. For the offline test (``spec["offline"]``), before MIA is imported: every proxy variable points at a port nothing
   listens on, and Python's sockets refuse any address that isn't this computer (``OfflineGuard``), each refusal
   noted; then it checks that a fetch of an outside address really fails.
2. Builds MIA's full headless runtime (``core.runtime.Runtime``: every service and the full tool registry) without
   its background schedule, so no daily check or insight talks to the model while the cases run.
3. Seeds the data the cases need through MIA's own tools (``assistant_actions.execute`` on the person's own view, as
   the model's tool call would), each seed's answer kept. A test's made-up library packs (``spec["library_packs"]``,
   .zim files from tools/qa_live/fixtures) are installed first, through the library's own install
   (``reference_library.install_pack_from_file``, what the Knowledge page's install does).
4. Starts MIA's own phone/web server (``core.phone_server.PhoneServer``, server/app.py) on 127.0.0.1, signs in with
   ``/api/login``, and for each case starts a new chat (``/api/voice/reset``) and sends its turns, one by one, to
   ``/api/voice/text``: the route the phone and the web page use for a typed message, which runs
   ``core.assistant_turn.run_assistant_turn`` on the signed-in person's view. A test's made-up documents
   (``spec["uploads"]``) are uploaded first through ``/api/files/upload``, the phone's own upload into the person's
   files folder (core/my_files.py), each answer kept.
5. Records, per turn, only what happened on that turn's own thread (``Recorder``): every tool MIA ran with its
   arguments, its answer and whether it may change records (``core.main_thread``), every model round (the tools
   offered, the model's words and tool calls), the turn's route (model, code, a plan...) and the store files that
   changed under MIA_HOME/data. Background work (memory notes, chat titles) runs on other threads and isn't counted.
6. Writes everything to ``out.json`` and exits.

How: the recorder wraps three things on the live objects in this process only, for observation (the registry's
``execute``, the model manager's ``chat_with_tools`` and ``server.app.run_assistant_turn``); each wrapper calls the
original unchanged and returns its result.
"""
import copy
import hashlib
import json
import os
import socket
import sys
import threading
import time
import traceback
import urllib.error
import urllib.request
from pathlib import Path

LOOPBACK_NAMES = {"localhost", "127.0.0.1", "::1", "ip6-localhost", ""}


def is_loopback(host):
    """Whether a host (a name or an address) is this computer."""
    host = str(host or "").strip("[]").lower()
    return host in LOOPBACK_NAMES or host.startswith("127.") or host == "0.0.0.0"


class OfflineGuard:
    """For the offline test: proxies pointed at a dead local port, and sockets that refuse any outside address, so
    nothing in this process can reach past this computer; every refused attempt is kept in ``refused``."""

    def __init__(self, dead_port):
        """Nothing is changed until install()."""
        self.dead_port = dead_port
        self.refused = []
        self._lock = threading.Lock()

    def _refuse(self, what, where):
        """Notes one refused attempt and raises the error a computer with no network gives."""
        with self._lock:
            self.refused.append({"what": what, "where": str(where)[:200], "thread": threading.current_thread().name})
        raise OSError(101, f"QA offline guard: {what} to {where} refused (network is unreachable)")

    def install(self):
        """Points every proxy variable at the dead port (loopback exempt) and wraps socket connect and name lookup."""
        dead = f"http://127.0.0.1:{self.dead_port}"
        for key in ("HTTP_PROXY", "HTTPS_PROXY", "ALL_PROXY", "http_proxy", "https_proxy", "all_proxy"):
            os.environ[key] = dead
        os.environ["NO_PROXY"] = os.environ["no_proxy"] = "127.0.0.1,localhost,::1"
        guard = self
        real_connect, real_connect_ex = socket.socket.connect, socket.socket.connect_ex
        real_getaddrinfo, real_create = socket.getaddrinfo, socket.create_connection

        def outside(address):
            """Whether a socket address is outside this computer (a Unix socket path never is)."""
            return isinstance(address, tuple) and not is_loopback(address[0])

        def connect(sock, address):
            """socket.connect, refused for an outside address."""
            if outside(address):
                guard._refuse("connect", address)
            return real_connect(sock, address)

        def connect_ex(sock, address):
            """socket.connect_ex, refused for an outside address."""
            if outside(address):
                guard._refuse("connect_ex", address)
            return real_connect_ex(sock, address)

        def getaddrinfo(host, *args, **kwargs):
            """socket.getaddrinfo, refused for a name or address outside this computer."""
            if host is not None and not is_loopback(host if isinstance(host, str) else host.decode()):
                guard._refuse("name lookup", host)
            return real_getaddrinfo(host, *args, **kwargs)

        def create_connection(address, *args, **kwargs):
            """socket.create_connection, refused for an outside address."""
            if not is_loopback(address[0]):
                guard._refuse("create_connection", address)
            return real_create(address, *args, **kwargs)

        socket.socket.connect, socket.socket.connect_ex = connect, connect_ex
        socket.getaddrinfo, socket.create_connection = getaddrinfo, create_connection
        return self

    def probe(self):
        """Checks the guard holds before MIA starts: a fetch of an outside address through urllib (the way MIA's own
        fetches go) and a direct socket to an outside address must both fail. Returns what each did. Neither reaches
        the network: the first goes to the dead local proxy or is refused at name lookup, the second is refused
        before connecting."""
        seen = {}
        try:
            urllib.request.urlopen("http://example.com/", timeout=5)
            seen["urllib_outside"] = "REACHED"
        except Exception as problem:  # noqa: BLE001 - any failure is what we want
            seen["urllib_outside"] = f"failed: {type(problem).__name__}: {str(problem)[:160]}"
        try:
            s = socket.socket()
            try:
                s.settimeout(3)
                s.connect(("192.0.2.1", 80))  # TEST-NET-1: never routed, and refused here before any packet
                seen["socket_outside"] = "REACHED"
            finally:
                s.close()
        except Exception as problem:  # noqa: BLE001
            seen["socket_outside"] = f"failed: {type(problem).__name__}: {str(problem)[:160]}"
        seen["refused_before_mia"] = len(self.refused)
        return seen


def plain(value):
    """A JSON-safe copy of a value (anything that isn't JSON becomes its str)."""
    try:
        return json.loads(json.dumps(value, default=str))
    except (TypeError, ValueError):
        return str(value)


class Recorder:
    """Keeps what each turn did, only from the thread the turn runs on: tool calls, model rounds, the turn itself."""

    def __init__(self, context):
        """Wraps the registry's execute, the model manager's chat_with_tools and server.app.run_assistant_turn."""
        from core.main_thread import call_changes, changes_records

        self._call_changes, self._changes_records = call_changes, changes_records
        self._lock = threading.Lock()
        self._threads = set()
        self.calls, self.rounds, self.turns = [], [], []
        registry = context.assistant_actions
        real_execute = registry.execute
        recorder = self

        def execute(ctx, name, arguments=None, *args, **kwargs):
            """The registry's execute, its call and answer kept when it runs on a turn's thread."""
            mine = threading.get_ident() in recorder._threads
            kept = plain(copy.deepcopy(arguments)) if mine else None
            try:
                result = real_execute(ctx, name, arguments, *args, **kwargs)
            except Exception as problem:
                if mine:
                    recorder._keep_call(name, kept, f"(raised {type(problem).__name__}: {problem})", True)
                raise
            if mine:
                recorder._keep_call(name, kept, result, False)
            return result

        registry.execute = execute
        llm = context.llm
        if llm is not None:
            real_chat = llm.chat_with_tools

            def chat_with_tools(messages, tools, *args, **kwargs):
                """The model manager's chat_with_tools, each round's offer and answer kept on a turn's thread."""
                started = time.monotonic()
                reply = real_chat(messages, tools, *args, **kwargs)
                if threading.get_ident() in recorder._threads:
                    with recorder._lock:
                        recorder.rounds.append({
                            "tools_offered": [t.get("function", {}).get("name", "") for t in tools or []],
                            "answered": reply is not None,
                            "content": (reply.content if reply is not None else None),
                            "tool_calls": [{"name": c.name, "arguments": plain(c.arguments)}
                                           for c in (reply.tool_calls if reply is not None else [])],
                            "seconds": round(time.monotonic() - started, 2),
                            "fell_back": getattr(llm, "fell_back", ""), "level": getattr(llm, "level", ""),
                        })
                return reply

            llm.chat_with_tools = chat_with_tools
        import server.app as server_app

        real_turn = server_app.run_assistant_turn

        def run_assistant_turn(ctx, conversation, prompt, surface=""):
            """server.app's run_assistant_turn, its thread marked as a turn's for its length and the turn kept."""
            me = threading.get_ident()
            with recorder._lock:
                recorder._threads.add(me)
            try:
                turn = real_turn(ctx, conversation, prompt, surface)
            finally:
                with recorder._lock:
                    recorder._threads.discard(me)
            with recorder._lock:
                recorder.turns.append({"prompt": prompt, "route": turn.route, "llm_available": turn.llm_available,
                                       "tools_offered": list(turn.tools_offered), "tools_called": list(turn.tools_called),
                                       "replies": list(turn.replies)})
            return turn

        server_app.run_assistant_turn = run_assistant_turn

    def _keep_call(self, name, arguments, result, raised):
        """Keeps one tool call: its name, arguments, answer and whether it may change records."""
        with self._lock:
            self.calls.append({"name": name, "arguments": arguments, "result": plain(result), "raised": raised,
                               "changes_records": bool(self._call_changes(name, arguments or {})),
                               "tool_changes_records": bool(self._changes_records(name))})

    def take(self):
        """Everything kept since the last take(), and starts afresh."""
        with self._lock:
            out = {"calls": self.calls, "model_rounds": self.rounds, "turns": self.turns}
            self.calls, self.rounds, self.turns = [], [], []
        return out


def store_files(home):
    """Every file under MIA_HOME/data and a hash of its bytes, to tell which a turn changed."""
    out = {}
    root = Path(home, "data")
    for p in root.rglob("*"):
        try:
            if p.is_file():
                out[str(p.relative_to(root))] = hashlib.sha1(p.read_bytes()).hexdigest()
        except OSError:
            continue
    return out


def changed_files(before, after):
    """The data files a turn created, changed or removed, sorted."""
    return sorted(k for k in set(before) | set(after) if before.get(k) != after.get(k))


def http(method, url, body=None, token=None, timeout=60):
    """One request to MIA's own server on 127.0.0.1 with no proxy; returns (status, the JSON answer or the error
    text)."""
    data = json.dumps(body).encode() if body is not None else None
    headers = {"Content-Type": "application/json"}
    if token:
        headers["Authorization"] = f"Bearer {token}"
    req = urllib.request.Request(url, data=data, method=method, headers=headers)
    opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
    try:
        with opener.open(req, timeout=timeout) as r:
            return r.status, json.loads(r.read() or b"null")
    except urllib.error.HTTPError as e:
        return e.code, (e.read() or b"").decode("utf-8", "replace")[:2000]
    except Exception as problem:  # noqa: BLE001 - a timeout or a dropped connection is a result too
        return 0, f"{type(problem).__name__}: {problem}"


def install_packs(context, paths):
    """Installs each made-up library pack through the library's own install; returns what each install said."""
    out = []
    for path in paths:
        try:
            result = context.reference_library.install_pack_from_file(Path(path))
            out.append({"pack": Path(path).name, "installed": bool(result.passed), "errors": list(result.errors)})
        except Exception as problem:  # noqa: BLE001 - a pack that fails is said in the results
            out.append({"pack": Path(path).name, "installed": False, "errors": [f"{type(problem).__name__}: {problem}"]})
    return out


def upload(base, token, name, path, timeout=60):
    """One made-up document sent through MIA's own upload (/api/files/upload, as the phone sends it): (status,
    answer)."""
    from urllib.parse import quote

    data = Path(path).read_bytes()
    headers = {"Content-Type": "application/octet-stream", "X-Filename": quote(name), "Authorization": f"Bearer {token}"}
    req = urllib.request.Request(f"{base}/api/files/upload", data=data, method="POST", headers=headers)
    opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
    try:
        with opener.open(req, timeout=timeout) as r:
            return r.status, json.loads(r.read() or b"null")
    except urllib.error.HTTPError as e:
        return e.code, (e.read() or b"").decode("utf-8", "replace")[:2000]
    except Exception as problem:  # noqa: BLE001 - a dropped connection is a result too
        return 0, f"{type(problem).__name__}: {problem}"


def seed(context, view, seeds):
    """Runs each seed ({tool, args}) through MIA's own tool on the person's view; returns each one's answer."""
    out = []
    for item in seeds:
        try:
            answer = context.assistant_actions.execute(view, item["tool"], item.get("args") or {})
        except Exception as problem:  # noqa: BLE001 - a seed that fails is said in the results
            answer = f"(seed raised {type(problem).__name__}: {problem})"
        out.append({"tool": item["tool"], "args": item.get("args") or {}, "answer": plain(answer)})
    return out


def run(spec):
    """Runs one test's cases as the module's opening describes; returns the results to write."""
    home = os.environ["MIA_HOME"]
    out = {"test": spec["test"], "mia_home": home, "started": time.strftime("%Y-%m-%dT%H:%M:%S")}
    guard = None
    if spec.get("offline"):
        guard = OfflineGuard(spec["dead_port"]).install()
        out["offline_probe"] = guard.probe()
    import logging

    logging.getLogger("uvicorn").setLevel(logging.WARNING)
    from core.runtime import Runtime
    from core.personal_data import view_for
    from core.llm_manager import local_server_url

    runtime = Runtime()  # every service and tool; its schedule is never started here
    context = runtime.context
    pid = context.config.get("system.active_profile_id")
    view = view_for(context, pid)
    llm = context.llm
    out["model"] = {"url": local_server_url(context), "model": context.config.get("llm.model"),
                    "num_ctx": context.config.get("llm.num_ctx"),
                    "available": bool(llm is not None and llm.is_available()),
                    "tools_registered": len(context.assistant_actions._actions)}
    out["library_packs"] = install_packs(context, spec.get("library_packs") or [])
    out["seeds"] = seed(context, view, spec.get("seeds") or [])
    recorder = Recorder(context)
    from core.phone_server import PhoneServer

    context.phone_server = PhoneServer(context)
    if not context.phone_server.start():
        out["error"] = f"MIA's server didn't start: {context.phone_server.last_error}"
        return out
    base = f"http://127.0.0.1:{context.phone_server.port}"
    status, answer = http("POST", f"{base}/api/login", {"profile_id": spec["email"], "password": spec["password"]})
    if status != 200 or not isinstance(answer, dict):
        out["error"] = f"sign-in failed: {status} {answer}"
        return out
    token = answer["token"]
    out["uploads"] = []
    for item in spec.get("uploads") or []:
        status, answer = upload(base, token, item["name"], item["path"])
        out["uploads"].append({"name": item["name"], "status": status, "answer": answer})
    timeout = float(spec.get("turn_timeout", 900))
    out["cases"] = []
    for case in spec["cases"]:
        done = {"id": case["id"], "turns": []}
        status, answer = http("POST", f"{base}/api/voice/reset", {}, token)
        done["new_chat"] = status == 200
        for said in case["turns"]:
            recorder.take()
            before = store_files(home)
            started = time.monotonic()
            status, answer = http("POST", f"{base}/api/voice/text", {"text": said}, token, timeout=timeout)
            seconds = round(time.monotonic() - started, 2)
            time.sleep(0.2)  # the turn's own writes are done before the answer is sent; this only settles timestamps
            kept = recorder.take()
            turn = kept["turns"][-1] if kept["turns"] else {}
            body = answer if isinstance(answer, dict) else {}
            done["turns"].append({
                "said": said, "http_status": status, "error": None if status == 200 else answer,
                "reply_text": body.get("reply_text", ""), "replies": body.get("replies", []),
                "steps": body.get("steps", []), "draft": body.get("draft"), "level": body.get("level", ""),
                "route": turn.get("route", ""), "llm_available": turn.get("llm_available"),
                "tools_offered": turn.get("tools_offered", []), "tools_called": turn.get("tools_called", []),
                "calls": kept["calls"], "model_rounds": kept["model_rounds"],
                "files_changed": changed_files(before, store_files(home)), "seconds": seconds,
                "guard_refused_so_far": len(guard.refused) if guard else None,
            })
        out["cases"].append(done)
    if guard is not None:
        out["offline_refused"] = guard.refused
    context.phone_server.stop()
    return out


def main(argv):
    """Reads the spec, runs it, writes the results (an error is written too) and exits without waiting on threads."""
    spec = json.loads(Path(argv[1]).read_text(encoding="utf-8"))
    try:
        out = run(spec)
    except Exception:  # noqa: BLE001 - written down for the runner, never lost
        out = {"test": spec.get("test"), "error": traceback.format_exc()[-4000:]}
    Path(argv[2]).write_text(json.dumps(out, indent=1, default=str), encoding="utf-8")
    sys.stdout.flush()
    os._exit(0)  # the server's and MIA's daemon threads needn't be waited for


if __name__ == "__main__":
    main(sys.argv)
