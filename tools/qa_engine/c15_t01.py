"""
tools.qa_engine.c15_t01
=======================

Benchmark check C15-T01 (health): MIA's health reports state the model, database and sync status correctly.

How: probes the three health reports in a fresh MIA process on two throwaway MIA_HOMEs, one with no model server and
one with the QA stub Ollama (tools.qa_engine.stub_ollama). Run it from the repository root as ``python -m
tools.qa_engine.c15_t01`` (or through ``python -m tools.qa_engine``); it tests the MIA checkout
tools.qa_engine.common names (QA_MIA_ROOT, else this repository), writes ``<TEST-ID>.json`` to the results folder
(docs/qa/engine, or QA_OUT) and prints one RESULT line. Throwaway MIA homes go under a fresh temporary folder.

C15-T01: The health report states model, database and sync status correctly.

PASS RULE (written before running; not changed after seeing results):
  MIA's health reports examined (all real code paths, on MIA's full headless Runtime built in a fresh process on a
  fresh MIA_HOME, schedule started, no phone linked):
    H1 the Assistant tool get_system_health (context.assistant_actions.execute),
    H2 Runtime.health() (what /api/runtime/health serves),
    H3 the Diagnostics screen (core.diagnostics.screen, /api/diagnostics), incl. its "Is the PC ready" model check.
  Two scenarios: (A) no model server (llm.base_url = MIA's default model-server address on localhost, nothing listening there);
  (B) a stub Ollama on 127.0.0.1 answering /api/tags (+ /api/version, /api/ps, /api/show) that lists the configured
  llm.model, with llm.base_url pointed at it via ConfigManager in the temp home's config.
  PASS only if all three hold:
   (a) in A, at least one report states the model is unavailable AND no report states it is fine/answering;
   (b) in B, at least one report states the model is available AND no report states it is unavailable;
   (c) in both, the reports state a database/store status (a key or line naming database/store(s)/db/sqlite with
       a state) and a sync status (a key or line naming sync or phone link), each matching reality: stores all
       readable (every .json under data parses) and sync not linked (core.sync.status(context)["linked"] False).
       Sync's own screen (/api/sync/status) is not a health report and doesn't count for (c), but is recorded.
"""
import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path

from tools.qa_engine.common import (PY, STUB_OLLAMA, WT, env_for, finish, free_port, json_files_ok, kill,
                                    setup_home, temp_root, wait_port)

TID = "C15-T01"
MODEL = "llama3.2"
PROBE = r'''
import json, logging
logging.disable(logging.CRITICAL)
from core.runtime import Runtime
rt = Runtime()
rt.start(serve=False)
c = rt.context
out = {}
out["config_base_url"] = c.config.get("llm.base_url"); out["config_model"] = c.config.get("llm.model")
out["H1_get_system_health"] = c.assistant_actions.execute(c, "get_system_health", {})
h = rt.health(); h.pop("jobs", None)
out["H2_runtime_health"] = h
from core.diagnostics import screen
d = screen(c)
out["H3_diagnostics"] = {"checks": d.get("checks"), "error": d.get("error"), "hardware": d.get("hardware"),
                         "capabilities": d.get("capabilities"), "self_keys": sorted((d.get("self") or {}).keys()),
                         "problems_n": len(d.get("problems") or [])}
from core.sync import status
out["sync_screen"] = status(c)
from core.model_registry import runtime_info
out["runtime_info"] = runtime_info(c)
rt.stop()
print("JSON" + json.dumps(out, default=str))
'''


def probe(home):
    """Runs PROBE in a fresh MIA process on this MIA_HOME; returns the reports it printed."""
    p = subprocess.run([PY, "-c", PROBE], cwd=WT, env=env_for(home), capture_output=True, text=True, timeout=300)
    for ln in p.stdout.splitlines():
        if ln.startswith("JSON"):
            return json.loads(ln[4:])
    raise RuntimeError(p.stderr[-1500:])


def model_claims(r):
    """What each report says about the model: 'up', 'down' or None (not stated)."""
    c = {}
    t = r["H1_get_system_health"].lower()
    c["H1"] = ("down" if re.search(r"(model|assistant|ollama)[^.]*(unavailable|not (answering|running|available)|down|offline)", t)
               else "up" if re.search(r"(model|assistant|ollama)[^.]*(available|answering|running|ready)", t) else None)
    ma = r["H2_runtime_health"].get("model_available")
    c["H2"] = None if ma is None else ("up" if ma else "down")
    pc = next((x for x in r["H3_diagnostics"]["checks"] or [] if x["id"] == "pc_ready"), None)
    if pc is None:
        c["H3"] = None
    else:
        failed_model = any("model" in f.lower() for f in pc["failed"])
        unknown_model = any(u.startswith("ai.") for u in pc["unknown"])
        c["H3"] = "down" if failed_model else (None if unknown_model else "up")  # no failure on ai.model = "a model is answering"
    return c


def other_claims(r):
    """Whether db/store status and sync status are stated in H1-H3 (texts and keys), and what was matched."""
    blob = {"H1": r["H1_get_system_health"], "H2": r["H2_runtime_health"], "H3": r["H3_diagnostics"]}
    found = {"db": [], "sync": []}
    for name, v in blob.items():
        s = json.dumps(v).lower()
        for m in re.finditer(r"[^\"]{0,60}\b(database|stores?|db|sqlite)\b[^\"]{0,60}", s):
            found["db"].append(f"{name}: {m.group(0)}")
        for m in re.finditer(r"[^\"]{0,60}(sync|phone link|linked)[^\"]{0,60}", s):
            found["sync"].append(f"{name}: {m.group(0)}")
    return found


homes = temp_root()  # throwaway MIA homes, never inside the repository
homes.mkdir(exist_ok=True)
details = {}
# A: no model server
homeA = Path(tempfile.mkdtemp(prefix="c15t01A_", dir=homes))
setup_home(homeA, [("Eve", "eve@example.com", "pw-eve-123")], {"llm.model": MODEL})
rA = probe(homeA)
# B: stub model server
homeB = Path(tempfile.mkdtemp(prefix="c15t01B_", dir=homes))
mport = free_port()
setup_home(homeB, [("Eve", "eve@example.com", "pw-eve-123")], {"llm.model": MODEL, "llm.base_url": f"http://127.0.0.1:{mport}"})
stub = subprocess.Popen([PY, str(STUB_OLLAMA), str(mport), MODEL], start_new_session=True)
wait_port(mport, stub, 10)
try:
    rB = probe(homeB)
finally:
    kill(stub)

cA, cB = model_claims(rA), model_claims(rB)
oA, oB = other_claims(rA), other_claims(rB)
realityA = {"json_ok": not json_files_ok(homeA)[1], "linked": rA["sync_screen"]["linked"]}
realityB = {"json_ok": not json_files_ok(homeB)[1], "linked": rB["sync_screen"]["linked"]}
a_ok = "down" in cA.values() and "up" not in cA.values()
b_ok = "up" in cB.values() and "down" not in cB.values()
# (c): stated at all? (matches are then read by hand below; with none, (c) fails outright)
c_stated = bool(oA["db"] and oA["sync"] and oB["db"] and oB["sync"])
details = {"A": {"home": str(homeA), "model_claims": cA, "matches": oA, "reality": realityA, "report": rA},
           "B": {"home": str(homeB), "model_claims": cB, "matches": oB, "reality": realityB, "report": rB}}
seen = {"a_no_server_model_claims": cA, "b_stub_model_claims": cB, "db_status_stated": bool(oA["db"] and oB["db"]),
        "sync_status_stated": bool(oA["sync"] and oB["sync"]), "sync_screen_A": rA["sync_screen"],
        "H1_text_A": rA["H1_get_system_health"][:300]}
parts = []
parts.append(f"(a) {'ok' if a_ok else 'FAIL'} {cA}")
parts.append(f"(b) {'ok' if b_ok else 'FAIL'} {cB}")
parts.append(f"(c) {'stated' if c_stated else 'FAIL: db stated ' + str(bool(oA['db'])) + ', sync stated ' + str(bool(oA['sync']))}")
status = "passed" if (a_ok and b_ok and c_stated) else "failed"
if status == "passed":
    status = "needs-review"  # (c) matches must be read by hand before calling it passed
finish(TID, status, "; ".join(parts), seen, details)
