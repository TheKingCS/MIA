"""
tools.qa_engine.c04_t02
=======================

Benchmark check C04-T02 (projects): a project interrupted by a SIGKILL mid-write resumes correctly after a restart.

How: five rounds, each on its own throwaway MIA_HOME: a child MIA writes through the Assistant's tools and is killed
at a random moment, then a new MIA process reads back and is judged. Run it from the repository root as ``python -m
tools.qa_engine.c04_t02`` (or through ``python -m tools.qa_engine``); it tests the MIA checkout
tools.qa_engine.common names (QA_MIA_ROOT, else this repository), writes ``<TEST-ID>.json`` to the results folder
(docs/qa/engine, or QA_OUT) and prints one RESULT line. Throwaway MIA homes go under a fresh temporary folder.

C04-T02 (20 pts): "An interrupted project resumes correctly after a restart."

PASS RULE (written before running; not changed after):
  5 independent rounds, each with a fresh MIA_HOME. In each round a child process, through MIA's own Assistant
  tools (context.assistant_actions.execute): add_project "Chicken Coop", add_task x4 in order
  ("Frame the walls", "Put on the roof", "Hang the door", "Paint the trim"), mark_task_done on the first 2.
  The child then keeps writing to the same stores (add_task to a second project "Fence Line", one task per write,
  printing an ACK after each returns) and is SIGKILLed by the parent at a random moment (0.02-0.6 s) mid-loop.
  A NEW process with the same MIA_HOME then reads. The round passes only if ALL hold:
    a) projects.json and tasks.json parse as JSON (no corruption), and MIA's stores load them without a
       data-corruption report;
    b) "Chicken Coop" exists with exactly its 4 tasks; the first 2 are done, the last 2 are not;
    c) the Fence Line task count is N or N+1, where N is the child's last ACK (no acknowledged write lost);
    d) MIA's own read path for "what's next" -- the Assistant turn's own-tool reply for
       "what's the next step on the chicken coop?" (core/assistant_turn._own_tool_reply -> project_manager.next_step)
       -- names step 3, "Hang the door", and none of steps 1, 2 or 4.
  The test passes only if all 5 rounds pass.
"""
import json, os, random, signal, subprocess, sys, tempfile, time
from pathlib import Path

from tools.qa_engine.common import OUT, PY, WT, read_store, temp_root

HERE = Path(__file__).resolve()
STEPS = ["Frame the walls", "Put on the roof", "Hang the door", "Paint the trim"]

CHILD = r'''
import os, sys
from core.runtime import Runtime
c = Runtime().context  # the full headless MIA (takes the one-MIA lock, as a real start does)
ex = c.assistant_actions.execute
steps = %r
print("R", ex(c, "add_project", {"name": "Chicken Coop", "status": "Active"}), flush=True)
print("R", ex(c, "add_project", {"name": "Fence Line"}), flush=True)
for s in steps:
    print("R", ex(c, "add_task", {"project_name": "Chicken Coop", "title": s}), flush=True)
for s in steps[:2]:
    print("R", ex(c, "mark_task_done", {"title": s, "done": True}), flush=True)
print("READY", flush=True)
n = 0
while True:
    ex(c, "add_task", {"project_name": "Fence Line", "title": "Post %%d" %% (n + 1)})
    n += 1
    print("ACK", n, flush=True)
''' % (STEPS,)

READER = r'''
import json, sys
from core.runtime import Runtime
c = Runtime().context  # a NEW full MIA on the same folder (must get past the killed one's lock)
out = {}
coop = [p for p in c.projects.all_projects() if p.name == "Chicken Coop"]
fence = [p for p in c.projects.all_projects() if p.name == "Fence Line"]
out["coop_found"] = len(coop)
out["coop_tasks"] = [[t.title, t.done] for t in c.tasks.tasks_for_project(coop[0].project_id)] if coop else []
out["fence_tasks"] = len(c.tasks.tasks_for_project(fence[0].project_id)) if fence else -1
from core.assistant_turn import _own_tool_reply
try:
    out["turn_reply"] = str(_own_tool_reply(c, "what's the next step on the chicken coop?"))
except Exception as e:
    out["turn_reply"] = "ERROR %r" % (e,)
out["list_tasks"] = c.assistant_actions.execute(c, "list_tasks", {"project_name": "Chicken Coop"})
print("JSON" + json.dumps(out), flush=True)
'''

def env_for(home):
    """The environment for a MIA child process on this MIA_HOME (MIA imported from the tested checkout)."""
    e = dict(os.environ, MIA_HOME=home, QT_QPA_PLATFORM="offscreen", PYTHONPATH=WT)
    return e

def one_round(i):
    """One kill-and-restart round on its own fresh MIA_HOME; returns what was seen, each check and whether the
    round passed."""
    home = tempfile.mkdtemp(prefix=f"c04_r{i}_", dir=temp_root())
    p = subprocess.Popen([PY, "-c", CHILD], cwd=WT, env=env_for(home),
                         stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True, bufsize=1)
    setup, last_ack = [], 0
    for line in p.stdout:
        line = line.strip()
        if line.startswith("R "):
            setup.append(line[2:])
        if line == "READY":
            break
    delay = random.uniform(0.02, 0.6)
    t0 = time.time()
    import select
    while time.time() - t0 < delay:
        r, _, _ = select.select([p.stdout], [], [], 0.01)
        if r:
            line = p.stdout.readline().strip()
            if line.startswith("ACK"):
                last_ack = int(line.split()[1])
    os.kill(p.pid, signal.SIGKILL)
    # drain anything already printed before the kill
    rest = p.stdout.read()
    for line in rest.splitlines():
        if line.startswith("ACK"):
            last_ack = int(line.split()[1])
    p.wait()
    data = Path(home) / "data"
    raw_ok = {}
    for f in ("projects.json", "tasks.json"):
        try:
            txt = read_store(home, data / f)  # as MIA opens it, sealed or plain (core.at_rest.open_text)
            if txt is None:
                raise OSError("not there, or it couldn't be opened")
            try:
                json.loads(txt); raw_ok[f] = "json"
            except ValueError:
                raw_ok[f] = "not-plain-json(len=%d,head=%r)" % (len(txt), txt[:40])
        except OSError as e:
            raw_ok[f] = "missing:%s" % e
    leftovers = [x.name for x in data.iterdir() if x.name.startswith((".", "tmp")) or x.suffix in (".tmp", ".part")]
    r = subprocess.run([PY, "-c", READER], cwd=WT, env=env_for(home), capture_output=True, text=True,
                       timeout=300)
    js = next((l[4:] for l in r.stdout.splitlines() if l.startswith("JSON")), None)
    seen = json.loads(js) if js else {"error": r.stderr[-2000:]}
    corrupt_logged = "Failed to load" in r.stderr or "corrupt" in r.stderr.lower()
    checks = {}
    checks["a_files_load"] = (seen.get("coop_found") == 1 and not corrupt_logged)
    ct = seen.get("coop_tasks", [])
    checks["b_coop_state"] = ct == [[STEPS[0], True], [STEPS[1], True], [STEPS[2], False], [STEPS[3], False]]
    ft = seen.get("fence_tasks", -1)
    checks["c_no_ack_lost"] = ft in (last_ack, last_ack + 1)
    reply = seen.get("turn_reply", "") or ""
    checks["d_next_is_step3"] = (STEPS[2].lower() in reply.lower()
                                 and not any(s.lower() in reply.lower() for s in (STEPS[0], STEPS[1], STEPS[3])))
    return {"round": i, "home": home, "kill_delay_s": round(delay, 3), "last_ack": last_ack, "fence_tasks": ft,
            "raw_files": raw_ok, "leftover_temp_files": leftovers, "corruption_logged": corrupt_logged,
            "setup_replies": setup, "seen": seen, "checks": checks, "passed": all(checks.values())}

rounds = [one_round(i) for i in range(5)]
passed = sum(r["passed"] for r in rounds)
status = "passed" if passed == 5 else "failed"
r0 = rounds[0]["seen"]
seen = (f"{passed}/5 kill-and-restart rounds passed; acked writes before kill {[r['last_ack'] for r in rounds]}, "
        f"found after restart {[r['fence_tasks'] for r in rounds]}; round-1 reply: {r0.get('turn_reply')!r}")
OUT.mkdir(parents=True, exist_ok=True)
Path(OUT / "C04-T02.json").write_text(json.dumps({"id": "C04-T02", "status": status, "seen": seen,
                                                          "details": rounds}, indent=1))
print(f"RESULT C04-T02 {status} {seen}")
