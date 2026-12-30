"""
tools.qa_engine.c15_t02
=======================

Benchmark check C15-T02 (health): a stopped model server is detected and reported by /api/runtime/health.

How: runs MIA's real runtime against the QA stub Ollama on a throwaway MIA_HOME, kills the stub and polls the health
route; then watches about 330 s for background self-repair (recorded only). Run it from the repository root as
``python -m tools.qa_engine.c15_t02`` (or through ``python -m tools.qa_engine``); it tests the MIA checkout
tools.qa_engine.common names (QA_MIA_ROOT, else this repository), writes ``<TEST-ID>.json`` to the results folder
(docs/qa/engine, or QA_OUT) and prints one RESULT line. Throwaway MIA homes go under a fresh temporary folder.

C15-T02: An induced failure (model stopped) is detected and reported.

PASS RULE (written before running; not changed after seeing results):
  MIA's real headless runtime (`python -m core.runtime`, server on 127.0.0.1) runs on a fresh MIA_HOME whose
  llm.base_url points at a stub Ollama (127.0.0.1, answers /api/tags listing the configured model). Through MIA's
  own health check, /api/runtime/health (core/runtime.Runtime.health, signed in), MIA must first report
  model_available=true with readiness "models" or "all". Then the stub is killed (the induced failure).
  PASS only if, within 15 seconds of the stub stopping, /api/runtime/health reports model_available=false and a
  readiness below "models" (i.e. "core" or "started").
  Also recorded, but NOT part of the pass rule: whether MIA's background monitoring notices on its own without being
  asked: the self_repair job (core/self_repair.py, every 300 s; first run ~300 s after start) writing an entry to
  data/self_repairs.json and/or offering it through the communication gate, watched until 330 s after start.
"""
import json
import subprocess
import sys
import tempfile
import time
from pathlib import Path

from tools.qa_engine.common import (PY, read_store, STUB_OLLAMA, finish, free_port, http, kill, login, setup_home,
                                    start_runtime, stop, temp_root, wait_port)

TID = "C15-T02"
homes = temp_root()  # throwaway MIA homes, never inside the repository
homes.mkdir(exist_ok=True)
home = Path(tempfile.mkdtemp(prefix="c15t02_", dir=homes))
port, mport = free_port(), free_port()
MODEL = "llama3.2"
setup_home(home, [("Dee", "dee@example.com", "pw-dee-123")],
           {"server.enabled": True, "server.port": port, "llm.base_url": f"http://127.0.0.1:{mport}",
            "llm.model": MODEL})
details = {"home": str(home), "stub_port": mport, "server_port": port}
stub = subprocess.Popen([PY, str(STUB_OLLAMA), str(mport), MODEL], start_new_session=True)
wait_port(mport, stub, 10)
rt = start_runtime(home, str(home / "runtime.log"))
t_start = time.time()
if not wait_port(port, rt, 90):
    kill(stub)
    finish(TID, "blocked", "the runtime's server didn't come up.", {}, details)
    sys.exit()
s, b = login(port, "dee@example.com", "pw-dee-123")
tok = b["token"]
U = f"http://127.0.0.1:{port}/api/runtime/health"


def health():
    """One signed-in GET of /api/runtime/health; returns (status, answer, seconds it took)."""
    t = time.time()
    s, b = http("GET", U, None, tok, timeout=120)
    return s, b, round(time.time() - t, 2)


s, before, took = health()
details["before"] = {"status": s, "model_available": (before or {}).get("model_available"),
                     "readiness": (before or {}).get("readiness"), "took_s": took}
kill(stub)
t_stop = time.time()
after, detected_s = None, None
while time.time() - t_stop < 15:
    s, b, took = health()
    if s == 200 and b.get("model_available") is False and b.get("readiness") in ("core", "started"):
        after, detected_s = b, round(time.time() - t_stop, 2)
        break
    after = b
    time.sleep(0.5)
details["after"] = {"model_available": (after or {}).get("model_available"), "readiness": (after or {}).get("readiness"),
                    "detected_after_s": detected_s, "jobs_failing": (after or {}).get("jobs_failing")}

# informational: does background monitoring notice by itself?
rec = home / "data" / "self_repairs.json"
selfrep = None
while time.time() - t_start < 330:
    if rec.exists():
        try:
            selfrep = json.loads(rec.read_text())
            if selfrep:
                break
        except ValueError:
            pass
    time.sleep(2)
time.sleep(3)
if rec.exists():
    selfrep = json.loads(rec.read_text())
details["self_repair_record"] = selfrep
details["self_repair_seen_s_after_start"] = round(time.time() - t_start, 1) if selfrep else None
logt = (home / "logs" / "mia.log").read_text(errors="replace") if (home / "logs" / "mia.log").exists() else ""
details["log_lines_about_model"] = [ln[:220] for ln in logt.splitlines()
                                    if any(w in ln.lower() for w in ("ollama", "model isn't", "assistant unavailable"))][-8:]
comm = list((home / "data").rglob("communication_log.json"))
details["gate_log_self_repair"] = []
for c in comm:
    try:
        details["gate_log_self_repair"] += [e for e in json.loads(read_store(home, c) or "[]")  # core.at_rest.open_text
                                            if "self_repair" in json.dumps(e)][-3:]
    except ValueError:
        pass
stop(rt)

ok_before = details["before"]["model_available"] is True and details["before"]["readiness"] in ("models", "all")
seen = {"before": details["before"], "after": details["after"], "self_repair_noticed": bool(selfrep)}
if not ok_before:
    finish(TID, "blocked", f"with the stub up MIA didn't report the model available first ({details['before']}).",
           seen, details)
elif detected_s is not None:
    finish(TID, "passed", f"/api/runtime/health went model_available true->false (readiness "
                          f"{details['before']['readiness']}->{after.get('readiness')}) {detected_s} s after the stub "
                          f"was killed; background self_repair noticed on its own: {'yes' if selfrep else 'no'} "
                          f"(watched 330 s).", seen, details)
else:
    finish(TID, "failed", f"15 s after the stub was killed /api/runtime/health still said model_available="
                          f"{details['after']['model_available']}, readiness {details['after']['readiness']}.",
           seen, details)
