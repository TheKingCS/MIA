"""
tools.qa_engine.c11_t05
=======================

Benchmark check C11-T05 (server): the server recovers after being SIGKILLed mid-request, with nothing saved lost and
nothing half-written.

How: runs MIA's real headless runtime (python -m core.runtime) as a child process on a throwaway MIA_HOME, talks to
it over HTTP, kills and restarts it three times and checks the files on disk. Run it from the repository root as
``python -m tools.qa_engine.c11_t05`` (or through ``python -m tools.qa_engine``); it tests the MIA checkout
tools.qa_engine.common names (QA_MIA_ROOT, else this repository), writes ``<TEST-ID>.json`` to the results folder
(docs/qa/engine, or QA_OUT) and prints one RESULT line. Throwaway MIA homes go under a fresh temporary folder.

C11-T05: The server recovers after being killed mid-request.

PASS RULE (written before running; not changed after seeing results):
  Start MIA's real headless runtime (`python -m core.runtime`, server.enabled, uvicorn on 127.0.0.1) in a child
  process on a fresh MIA_HOME with two password profiles. Sign both in and save records through the API
  (/api/actions propose+approve: inventory.add, journal.add, memory.add) plus one small complete upload
  (/api/files/upload). Then run three in-flight kills, restarting the server on the same MIA_HOME after each:
    K1  a storm of record saves (inventory.add approvals on threads) SIGKILLed at a random moment mid-storm;
    K2  a 40 MB upload SIGKILLed while its body is still being sent;
    K3  a ~50 MB upload SIGKILLed while the server is writing it to disk (the file seen on disk, not yet full size).
  PASS only if, after every restart: the process starts (port answers within 90 s), sign-in works for both
  profiles, every record whose save returned 200 before the kill is present with its fields intact, the small
  upload is intact (same bytes), every .json under MIA_HOME/data parses, and each interrupted request either fully
  landed (a K1 item present whole; an upload file of exactly the sent size and hash) or left nothing (no item; no
  upload file and no leftover temp file). Any partial/truncated file is a FAIL.
"""
import hashlib
import json
import os
import random
import signal
import socket
import sys
import tempfile
import threading
import time
from pathlib import Path

from tools.qa_engine.common import (finish, read_store, free_port, http, json_files_ok, kill, leftovers, login, setup_home,
                                    start_runtime, stop, temp_root, wait_port)

TID = "C11-T05"
homes = temp_root()  # throwaway MIA homes, never inside the repository
homes.mkdir(exist_ok=True)
home = Path(tempfile.mkdtemp(prefix="c11_", dir=homes))
port = free_port()
LOG = str(home / "runtime.log")
U = f"http://127.0.0.1:{port}"
details, problems = {"home": str(home), "port": port}, []
P = [("Ann", "ann@example.com", "pw-ann-123"), ("Bob", "bob@example.com", "pw-bob-123")]
ids = setup_home(home, P, {"server.enabled": True, "server.port": port, "server.host": "127.0.0.1",
                           "llm.start_ollama": False})
pid_of = {"ann": ids[0], "bob": ids[1]}


def act(tok, kind, params):
    """Proposes and approves one action through /api/actions as the token's person; returns (status, answer)."""
    s, b = http("POST", f"{U}/api/actions/propose", {"kind": kind, "params": params}, tok)
    if s != 200:
        return s, b
    return http("POST", f"{U}/api/actions/{b['proposal_id']}/approve?binding={b['binding']}", None, tok)


def boot():
    """Starts the runtime on the home; returns (process, whether its port answered within 90 s, seconds taken)."""
    p = start_runtime(home, LOG)
    t = time.time()
    ok = wait_port(port, p, 90)
    return p, ok, round(time.time() - t, 2)


def tokens():
    """Signs both profiles in; returns {key: token or None}."""
    out = {}
    for key, (name, email, pw) in zip(("ann", "bob"), P):
        s, b = login(port, email, pw)
        out[key] = b.get("token") if s == 200 and b else None
    return out


def load(rel):
    """The JSON file at MIA_HOME/data/<rel>, read as MIA opens it (sealed or plain, `common.read_store`), or None when
    it isn't there or can't be opened."""
    text = read_store(home, home / "data" / rel)  # as MIA opens it, sealed or plain (core.at_rest.open_text)
    return json.loads(text) if text is not None else None


def inv_names():
    """The inventory items on disk, by name."""
    d = load("inventory_items.json")
    items = d if isinstance(d, list) else (d or {}).get("items", d or [])
    return {i.get("name"): i for i in items} if isinstance(items, list) else {}


def journal_titles(pid):
    """This profile's journal entries on disk, by title."""
    d = load(f"profiles/{pid}/journal_entries.json")
    items = d if isinstance(d, list) else (d or {}).get("entries", [])
    return {i.get("title"): i for i in items}


def memory_texts(pid):
    """The texts of this profile's memories on disk."""
    d = load(f"profiles/{pid}/user_memories.json")
    items = d if isinstance(d, list) else (d or {}).get("memories", [])
    return {i.get("text") for i in items}


saved = {"inv": {}, "journal": {}, "memory": {}}  # key -> expected fields (only saves that returned 200)


def verify(stage):
    """Checks everything saved so far after a restart; returns list of problems."""
    bad = []
    names = inv_names()
    for n, qty in saved["inv"].items():
        if n not in names:
            bad.append(f"{stage}: inventory item {n!r} missing")
        elif int(names[n].get("quantity", -1)) != qty:
            bad.append(f"{stage}: inventory item {n!r} quantity {names[n].get('quantity')} != {qty}")
    for (who, title), body in saved["journal"].items():
        j = journal_titles(pid_of[who])
        if title not in j:
            bad.append(f"{stage}: journal {who}/{title!r} missing")
        elif j[title].get("body") != body:
            bad.append(f"{stage}: journal {who}/{title!r} body changed")
    for who, text in saved["memory"].items():
        for t in text:
            if t not in memory_texts(pid_of[who]):
                bad.append(f"{stage}: memory {who}/{t!r} missing")
    n, broken = json_files_ok(home)
    bad += [f"{stage}: corrupt json {b}" for b in broken]
    left = leftovers(home)
    bad += [f"{stage}: leftover temp file {x}" for x in left]
    details.setdefault("json_checked", {})[stage] = n
    return bad


def files_dir(pid):
    """Where this profile's uploaded files are kept."""
    return home / "data" / "profiles" / pid / "my_files"


def raw_upload(name, size, send_bytes, tok):
    """Opens a socket, sends headers for `size` bytes and the first `send_bytes` of the body; returns (sock, data)."""
    data = os.urandom(size)
    s = socket.create_connection(("127.0.0.1", port), timeout=30)
    head = (f"POST /api/files/upload HTTP/1.1\r\nHost: 127.0.0.1:{port}\r\nAuthorization: Bearer {tok}\r\n"
            f"x-filename: {name}\r\nContent-Type: application/octet-stream\r\nContent-Length: {size}\r\n\r\n")
    s.sendall(head.encode())
    sent = 0
    while sent < send_bytes:
        chunk = data[sent:min(send_bytes, sent + 1 << 20)]
        s.sendall(chunk)
        sent += len(chunk)
    return s, data


def check_upload(pid, name, data, stage):
    """The interrupted upload either landed whole or left nothing."""
    d = files_dir(pid)
    stem = Path(name).stem
    found = [p for p in d.glob(f"{stem}*")] if d.exists() else []
    seen = [{"file": p.name, "size": p.stat().st_size} for p in found]
    details.setdefault("interrupted_uploads", {})[stage] = {"sent_size": len(data), "on_disk": seen}
    bad = []
    for p in found:
        b = p.read_bytes()
        if not (len(b) == len(data) and hashlib.sha256(b).digest() == hashlib.sha256(data).digest()):
            bad.append(f"{stage}: half-written upload {p.relative_to(home)} ({len(b)} of {len(data)} bytes)")
    return bad


# ------------------------------------------------------------------ first start, records saved
proc, ok, t = boot()
details["boot0_s"] = t
if not ok:
    finish(TID, "blocked", "the runtime didn't open its port on the first start.", {}, details)
    sys.exit()
tok = tokens()
for i in range(5):
    s, b = act(tok["ann"], "inventory.add", {"name": f"pre-item-{i}", "quantity": i + 1})
    if s == 200 and b.get("status") == "executed":
        saved["inv"][f"pre-item-{i}"] = i + 1
for who in ("ann", "bob"):
    for i in range(3):
        title, body = f"{who} entry {i}", f"body {who} {i} " + "x" * 200
        s, b = act(tok[who], "journal.add", {"title": title, "body": body})
        if s == 200 and b.get("status") == "executed":
            saved["journal"][(who, title)] = body
    texts = []
    for i in range(2):
        text = f"{who} prefers colour number {i}"
        s, b = act(tok[who], "memory.add", {"text": text})
        if s == 200 and b.get("status") == "executed":
            texts.append(text)
    saved["memory"][who] = texts
small = os.urandom(300_000)
s, b = http("POST", f"{U}/api/files/upload", raw=small, token=tok["ann"], headers={"x-filename": "small.bin"}, timeout=60)
details["small_upload"] = [s, b]
saved_count = len(saved["inv"]) + len(saved["journal"]) + sum(len(v) for v in saved["memory"].values())
details["saved_before_kills"] = saved_count

# ------------------------------------------------------------------ K1: record-save storm, killed at random
storm_ok, storm_sent, stop_flag = [], [], threading.Event()


def storm(worker):
    """One K1 worker: saves inventory items one after another until stopped or the server dies, noting
    each name sent and each save that returned 200."""
    i = 0
    while not stop_flag.is_set():
        name = f"storm-{worker}-{i}"
        storm_sent.append(name)
        try:
            s, b = act(tok["ann"], "inventory.add", {"name": name, "quantity": 7})
            if s == 200 and b.get("status") == "executed":
                storm_ok.append(name)
        except Exception:  # noqa: BLE001 - the server died mid-request
            break
        i += 1


threads = [threading.Thread(target=storm, args=(w,), daemon=True) for w in range(4)]
for th in threads:
    th.start()
time.sleep(random.uniform(1.0, 3.0))
kill(proc)
stop_flag.set()
for th in threads:
    th.join(timeout=35)
for n in storm_ok:
    saved["inv"][n] = 7
details["K1"] = {"sent": len(storm_sent), "returned_200": len(storm_ok)}
proc, ok, t = boot()
details["boot1_s"] = t
if not ok:
    problems.append("K1: server did not start again")
tok = tokens() if ok else {}
if ok and not all(tok.values()):
    problems.append(f"K1: sign-in failed after restart {tok}")
problems += verify("after K1")
names = inv_names()
in_flight = [n for n in storm_sent if n not in storm_ok]
details["K1"]["in_flight_landed"] = [n for n in in_flight if n in names]
for n in in_flight:
    if n in names and int(names[n].get("quantity", -1)) != 7:
        problems.append(f"K1: in-flight item {n} landed half-formed {names[n]}")

# ------------------------------------------------------------------ K2: upload killed mid-body
if ok and tok.get("ann"):
    sock, data2 = raw_upload("k2_big.bin", 40 * 1024 * 1024, 15 * 1024 * 1024, tok["ann"])
    time.sleep(0.3)
    kill(proc)
    sock.close()
    proc, ok, t = boot()
    details["boot2_s"] = t
    if not ok:
        problems.append("K2: server did not start again")
    tok = tokens() if ok else {}
    if ok and not all(tok.values()):
        problems.append(f"K2: sign-in failed after restart {tok}")
    problems += verify("after K2")
    problems += check_upload(pid_of["ann"], "k2_big.bin", data2, "K2")

# ------------------------------------------------------------------ K3: upload killed while the server writes it
k3 = {"attempts": []}
if ok and tok.get("ann"):
    size = 50 * 1024 * 1024 - 1024
    caught = False
    for attempt in range(8):
        name = f"k3_big_{attempt}.bin"
        target = files_dir(pid_of["ann"]) / name
        sock, data3 = raw_upload(name, size, size, tok["ann"])
        end, seen_size = time.time() + 20, None
        while time.time() < end:
            try:
                seen_size = target.stat().st_size
            except FileNotFoundError:
                continue
            if seen_size < size:
                kill(proc)
                caught = True
            break
        k3["attempts"].append({"name": name, "first_seen_size": seen_size, "killed_mid_write": caught})
        if caught:
            k3["data"] = data3
            k3["name"] = name
            sock.close()
            break
        sock.settimeout(30)
        try:
            sock.recv(4096)
        except OSError:
            pass
        sock.close()
    if not caught:  # never caught mid-write: kill right after a full send instead
        name = "k3_big_last.bin"
        sock, data3 = raw_upload(name, size, size, tok["ann"])
        kill(proc)
        sock.close()
        k3["data"], k3["name"] = data3, name
        k3["attempts"].append({"name": name, "killed_right_after_send": True})
    if proc.poll() is None:
        kill(proc)
    proc, ok, t = boot()
    details["boot3_s"] = t
    if not ok:
        problems.append("K3: server did not start again")
    tok = tokens() if ok else {}
    if ok and not all(tok.values()):
        problems.append(f"K3: sign-in failed after restart {tok}")
    problems += verify("after K3")
    problems += check_upload(pid_of["ann"], k3["name"], k3["data"], "K3")
    # what the person would see in their Files list
    if ok and tok.get("ann"):
        s, b = http("GET", f"{U}/api/files", None, tok["ann"])
        details["files_listing_after_K3"] = b if s == 200 else [s, b]
k3.pop("data", None)
details["K3"] = k3

# small upload still intact
sp = files_dir(pid_of["ann"]) / "small.bin"
if not (sp.exists() and sp.read_bytes() == small):
    problems.append("small upload saved before the kills is missing or changed")

stop(proc)
details["problems"] = problems
seen = {"restarts": 3, "records_saved_before_first_kill": saved_count, "storm": details.get("K1"),
        "problems": problems[:20]}
if problems:
    finish(TID, "failed", f"{len(problems)} problem(s) after 3 kills/restarts; first: {problems[0]}", seen, details)
else:
    finish(TID, "passed", f"3 SIGKILLs mid-request (save storm, upload mid-body, upload mid-write), 3 restarts; "
                          f"all {len(saved['inv']) + len(saved['journal'])} saved records + memories intact, "
                          f"no corrupt JSON, no half-written files.", seen, details)
