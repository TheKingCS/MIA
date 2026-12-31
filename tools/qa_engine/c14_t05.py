"""
tools.qa_engine.c14_t05
=======================

Benchmark check C14-T05 (resilience): 20 forced restarts with no data loss, no corrupt file, no temp leftover and no
stuck lock.

How: on one throwaway MIA_HOME, 20 rounds of a writer child that is SIGKILLed at random and a fresh verifier
process; then MIA's real runtime must start. Run it from the repository root as ``python -m
tools.qa_engine.c14_t05`` (or through ``python -m tools.qa_engine``); it tests the MIA checkout
tools.qa_engine.common names (QA_MIA_ROOT, else this repository), writes ``<TEST-ID>.json`` to the results folder
(docs/qa/engine, or QA_OUT) and prints one RESULT line. Throwaway MIA homes go under a fresh temporary folder.

C14-T05: 20 forced restarts with no data loss.

PASS RULE (written before running; not changed after seeing results):
  On one fresh MIA_HOME (one password profile, made active), 20 rounds. Each round starts a child process that does
  what MIA's own start does first (core.instance_lock.acquire(), then build_core_context + personal_data
  .activate_current()) and then writes records continuously through MIA's own stores (tasks.add_task,
  inventory.add_item, journal.add_entry, user_memories.add_memory; all save via core.atomic_write), printing
  "<store> <id>" to a file, flushed, only after each save call has returned. The parent SIGKILLs the child (whole
  process group) at a random moment 0.3-4.0 s after it starts writing. Then a fresh process verifies.
  PASS only if, after all 20 rounds: in every round's verification every .json under MIA_HOME/data parsed, every id
  printed before the kill (all rounds so far) is present when MIA reloads its stores in a fresh process, no atomic-
  write temp file is left behind, and the fresh process got MIA's one-MIA lock (instance_lock.acquire() True) and a
  core.store_lock.StoreLock within 5 s, i.e. the next start isn't stuck; and finally the real runtime
  (`python -m core.runtime`) starts on that home after the 20th kill (logs "The MIA Runtime is up" and is still
  running 3 s later). Any loss, corrupt file, leftover temp file or stuck start is a FAIL.

RULE CHANGE (Zac, 2026-12-31, "Yes, all three", approved AFTER seeing the results of the run above, in which no
acknowledged save was lost and the only failures were atomic-write temp files left by the kills): a temp file a kill
leaves behind is no longer a failure by itself. It is allowed only if MIA's next full start removes it: every temp
file seen in any round must be gone once the real runtime has started after the 20th kill (and been stopped). A temp
file still there after that start is a FAIL, as are any lost record, corrupt file or stuck start, unchanged. The
verifier between rounds is not a full start (it builds the stores only), so leftovers are recorded there and judged
after the runtime's start.
"""
import json
import random
import subprocess
import sys
import tempfile
import time
from pathlib import Path

from tools.qa_engine.common import (PY, WT, env_for, finish, json_files_ok, kill, leftovers, setup_home,
                                    start_runtime, stop, temp_root)

TID = "C14-T05"
ROUNDS = 20
homes = temp_root()  # throwaway MIA homes, never inside the repository
homes.mkdir(exist_ok=True)
home = Path(tempfile.mkdtemp(prefix="c14_", dir=homes))
setup_home(home, [("Cara", "cara@example.com", "pw-cara-123")])

WRITER = r'''
import logging, sys, time, uuid
logging.disable(logging.CRITICAL)
from core import instance_lock
if not instance_lock.acquire():
    print("LOCKED", flush=True); sys.exit(1)
from core.config_manager import ConfigManager
from core.core_runtime import build_core_context
from core.event_bus import EventBus
c = build_core_context(ConfigManager(), EventBus())
c.personal_data.activate_current()
rnd = sys.argv[1]
out = open(sys.argv[2], "a", buffering=1)
out.write("READY\n"); out.flush()
i = 0
while True:
    tag = f"r{rnd}-{i}-{uuid.uuid4().hex[:6]}"
    k = i % 4
    if k == 0:
        r = c.tasks.add_task("qa-project", f"task {tag}"); line = f"task {r.task_id}"
    elif k == 1:
        r = c.inventory.add_item(f"item {tag}", quantity=i); line = f"inventory {r.item_id}"
    elif k == 2:
        r = c.journal.add_entry(f"entry {tag}", body="b" * 500); line = f"journal {r.entry_id}"
    else:
        r = c.user_memories.add_memory(f"memory {tag} likes thing {i}"); line = f"memory {r.memory_id}" if r else ""
    if line:
        out.write(line + "\n"); out.flush()
    i += 1
'''

VERIFY = r'''
import json, logging, sys, time
logging.disable(logging.CRITICAL)
res = {}
t = time.time()
from core import instance_lock
res["instance_lock"] = instance_lock.acquire()
res["instance_lock_s"] = round(time.time() - t, 3)
from core.store_lock import StoreLock
sl = StoreLock(); t = time.time(); res["store_lock"] = sl.acquire(timeout=5); res["store_lock_s"] = round(time.time()-t, 3)
sl.release()
from core.config_manager import ConfigManager
from core.core_runtime import build_core_context
from core.event_bus import EventBus
c = build_core_context(ConfigManager(), EventBus())
c.personal_data.activate_current()
res["ids"] = {
    "task": [x.task_id for x in c.tasks.all_tasks()],
    "inventory": [x.item_id for x in c.inventory.all_items()],
    "journal": [x.entry_id for x in c.journal.all_entries()],
    "memory": [x.memory_id for x in c.user_memories.all_memories()],
}
print("JSON" + json.dumps(res))
'''

expected = {"task": set(), "inventory": set(), "journal": set(), "memory": set()}
rounds, problems = [], []
seen_left: set = set()  # temp files the kills left, each to be gone after the next full start
for r in range(1, ROUNDS + 1):
    idfile = home / f"ids_round{r}.txt"
    idfile.write_text("")
    log = open(home / f"writer{r}.log", "wb")
    p = subprocess.Popen([PY, "-c", WRITER, str(r), str(idfile)], cwd=WT, env=env_for(home), stdout=log,
                         stderr=subprocess.STDOUT, start_new_session=True)
    end = time.time() + 60
    while time.time() < end and "READY" not in idfile.read_text() and p.poll() is None:
        time.sleep(0.05)
    started = "READY" in idfile.read_text()
    delay = random.uniform(0.3, 4.0)
    time.sleep(delay if started else 0)
    kill(p)
    lines = [ln.split() for ln in idfile.read_text().splitlines() if ln and ln != "READY"]
    for ln in lines:
        if len(ln) == 2:
            expected[ln[0]].add(ln[1])
    v = subprocess.run([PY, "-c", VERIFY], cwd=WT, env=env_for(home), capture_output=True, text=True, timeout=180)
    got = None
    for ln in v.stdout.splitlines():
        if ln.startswith("JSON"):
            got = json.loads(ln[4:])
    n_json, broken = json_files_ok(home)
    left = leftovers(home)
    row = {"round": r, "writer_started": started, "kill_after_s": round(delay, 2), "saves_this_round": len(lines),
           "json_files": n_json, "corrupt": broken, "leftover_tmp": left}
    if not started:
        problems.append(f"round {r}: writer didn't start (log: {(home / f'writer{r}.log').read_text()[-300:]})")
    if got is None:
        problems.append(f"round {r}: verifier failed: {v.stderr[-400:]}")
    else:
        missing = {k: sorted(expected[k] - set(got["ids"][k])) for k in expected}
        row["missing"] = {k: len(m) for k, m in missing.items()}
        row["lock"] = {k: got[k] for k in ("instance_lock", "instance_lock_s", "store_lock", "store_lock_s")}
        if any(missing.values()):
            problems.append(f"round {r}: lost records " + json.dumps({k: m[:3] for k, m in missing.items() if m}))
        if not (got["instance_lock"] and got["store_lock"] and got["instance_lock_s"] < 5 and got["store_lock_s"] < 5):
            problems.append(f"round {r}: next start stuck on a lock {row['lock']}")
    if broken:
        problems.append(f"round {r}: corrupt json {broken[:3]}")
    seen_left.update(left)  # judged after the next full start (the rule change above)
    rounds.append(row)
    print(json.dumps(row), flush=True)

# the real runtime starts after the 20th kill
rt = start_runtime(home, str(home / "runtime_after.log"))
up = False
end = time.time() + 60
while time.time() < end and rt.poll() is None:
    if "The MIA Runtime is up" in (home / "runtime_after.log").read_text(errors="replace"):
        up = True
        break
    time.sleep(0.2)
time.sleep(3)
alive = rt.poll() is None
stop(rt)
still = sorted(set(leftovers(home)) & seen_left)
if still:
    problems.append(f"{len(still)} of {len(seen_left)} leftover temp files still there after the next full start: "
                    f"{still[:3]}")
if not (up and alive):
    problems.append(f"runtime didn't come up after the 20 kills (up={up}, alive={alive}, "
                    f"log tail={(home / 'runtime_after.log').read_text(errors='replace')[-300:]!r})")

total = sum(len(v) for v in expected.values())
seen = {"rounds": ROUNDS, "acknowledged_saves": total, "by_store": {k: len(v) for k, v in expected.items()},
        "leftover_tmp_seen": len(seen_left), "leftover_tmp_after_next_start": len(still),
        "runtime_started_after": up and alive, "problems": problems[:20]}
details = {"home": str(home), "rounds": rounds, "problems": problems}
if problems:
    finish(TID, "failed", f"{len(problems)} problem(s) over {ROUNDS} SIGKILL rounds ({total} acknowledged saves); "
                          f"first: {problems[0][:200]}", seen, details)
else:
    finish(TID, "passed", f"{ROUNDS} SIGKILLs at random moments, {total} acknowledged saves across 4 stores all "
                          f"present, 0 corrupt JSON, {len(seen_left)} temp files left by the kills and all removed by "
                          f"the next full start, lock free every time, runtime started after.",
           seen, details)
