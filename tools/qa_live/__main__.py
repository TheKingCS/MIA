"""
tools.qa_live.__main__
======================

The runner of MIA's live-model benchmark tests (QA only; nothing here edits MIA's code):
``python -m tools.qa_live [TEST-ID ...]`` runs the named tests from tools/qa_live/cases.json (all of them when none
is named) against the model this computer's MIA uses, and prints one ``RESULT <id> <passed|failed|needs-review|
blocked> ...`` line each.

Options: ``--model NAME`` and ``--base-url URL`` choose the model and server (by default the ``llm`` settings of this
computer's own MIA config, read without changing it, else MIA's defaults); ``--stub`` runs against
tools/qa_live/stub_model.py instead, to prove the plumbing where there is no model (``--stub-script FILE`` gives it
scripted rounds); ``--out DIR`` writes the results elsewhere (default docs/qa/live, or QA_LIVE_OUT);
``--turn-timeout S`` is how long one turn may take (default 900); ``--keep`` keeps the throwaway MIA homes;
``--score TEST-ID ...`` scores a human-scored test from its filled-in sheet instead of running anything.

How, for each test:

1. Checks the model server answers and holds the model (``/api/tags``); if not, the test is blocked.
2. Makes a throwaway MIA_HOME under a fresh temporary folder (never inside the repository): one profile with a
   password, MIA's server on a free 127.0.0.1 port, the model settings, and ``llm.start_ollama`` off, all through
   MIA's own core context (tools.qa_engine.common.setup_home).
3. Runs tools/qa_live/driver.py in its own process on that home: MIA's full runtime, the test's seeds through MIA's
   own tools, then every case through MIA's typed-message route (``/api/voice/text``), recorded.
4. Judges the recorded turns by the pre-registered rules (tools/qa_live/rules.py) and writes
   ``<out>/<TEST-ID>.json``, ``<out>/<TEST-ID>-transcript.md`` and, for a human-scored test, ``<TEST-ID>-scores.json``.

The exit code is 0 whatever the tests found: the results are in the RESULT lines and the results folder.
"""
import argparse
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
import urllib.request
import uuid
from pathlib import Path

from tools.qa_engine.common import MIA_ROOT, PKG_ROOT, PY, env_for, free_port, setup_home, wait_port
from tools.qa_live import report, rules

HERE = Path(__file__).resolve().parent
FIXTURES = HERE / "fixtures"  # made-up packs and documents a test installs
CASES = HERE / "cases.json"
STUB = HERE / "stub_model.py"
DEFAULT_MODEL = "qwen2.5:14b"  # the PC's model (CLAUDE.md); only used when no config names one and none is given
PROFILE = ("QA Live Tester", "qa.live@example.invalid", "qa-live-pass-7731")


def load_cases(path=CASES):
    """cases.json, checked: each test's threshold counts what it holds (its cases, or its probe turns)."""
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    for tid, test in data["tests"].items():
        th = test["threshold"]
        n = (len(test["cases"]) if th["count"] == "cases"
             else sum(1 for c in test["cases"] for t in c["turns"] if t.get("probe")))
        if n != th["of"]:
            raise ValueError(f"{tid}: threshold says {th['of']} {th['count']} but cases.json holds {n}")
    return data


def test_id(name, known):
    """A test id from what was typed (C01-T02, c01_t02, c01-t02); None when it isn't one of the known ids."""
    tid = name.strip().upper().replace("_", "-")
    return tid if tid in known else None


def pc_llm_settings():
    """The ``llm`` settings this computer's MIA runs with: MIA's defaults (config/default_config.json) overlaid by
    the person's config.json under MIA_HOME (else the code's folder), read as files, never written. An unreadable
    config (sealed or broken) leaves the defaults."""
    defaults = json.loads((MIA_ROOT / "config" / "default_config.json").read_text(encoding="utf-8")).get("llm", {})
    home = os.environ.get("MIA_HOME")
    home = Path(os.path.abspath(os.path.expanduser(home))) if home else MIA_ROOT
    out = dict(defaults)
    try:
        mine = json.loads((home / "config" / "config.json").read_text(encoding="utf-8")).get("llm", {})
        out.update({k: v for k, v in (mine or {}).items()})
    except (OSError, ValueError, AttributeError):
        pass
    return out


def model_present(base_url, model, timeout=10):
    """Whether the model server at base_url answers /api/tags and holds the model: (present, what was seen)."""
    opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
    try:
        with opener.open(f"{base_url.rstrip('/')}/api/tags", timeout=timeout) as r:
            names = [m.get("name", "") for m in json.loads(r.read() or b"{}").get("models", [])]
    except Exception as problem:  # noqa: BLE001 - not there is an answer
        return False, f"the model server at {base_url} didn't answer ({type(problem).__name__}: {problem})"
    want = {model, model if ":" in model else model + ":latest"}
    if want & set(names):
        return True, f"{model} is on the server"
    return False, f"{model} isn't on the server at {base_url} (it has: {', '.join(names) or 'none'})"


def git_commit():
    """The tested checkout's commit (for the record), or "" when git can't say."""
    try:
        return subprocess.run(["git", "rev-parse", "HEAD"], cwd=str(MIA_ROOT), capture_output=True, text=True,
                              timeout=20).stdout.strip()
    except (OSError, subprocess.SubprocessError):
        return ""


def blocked(out_dir, tid, test, why, run_info):
    """Writes a blocked result for a test that couldn't run, and prints its RESULT line."""
    ran = {"error": why, "cases": [], "model": {"url": run_info["base_url"], "model": run_info["model"],
                                                 "available": False}}
    judged = {"status": "blocked", "sentence": f"blocked: {why}", "cases": [], "requirements": []}
    report.write_results(out_dir, tid, test, ran, judged, run_info)
    report.write_transcript(out_dir, tid, test, ran, judged, run_info)
    print(f"RESULT {tid} blocked {why}", flush=True)


def run_test(tid, test, data, llm, run_info, args, root):
    """One test, as the module's opening describes: home, driver, judgement, files, RESULT line."""
    home = Path(tempfile.mkdtemp(prefix=f"home_{tid}_", dir=root))
    port = free_port()
    config = {"server.enabled": True, "server.port": port, "server.host": "127.0.0.1", "llm.start_ollama": False}
    config.update({f"llm.{k}": v for k, v in llm.items() if k != "start_ollama"})
    try:
        setup_home(home, [PROFILE], config)
    except Exception as problem:  # noqa: BLE001
        return blocked(args.out, tid, test, f"couldn't make the throwaway MIA home: {str(problem)[-300:]}", run_info)
    spec = {"test": tid, "email": PROFILE[1], "password": PROFILE[2], "seeds": test.get("seeds") or [],
            "library_packs": [str(FIXTURES / name) for name in test.get("library_packs") or []],
            "uploads": [{"name": name, "path": str(FIXTURES / name)} for name in test.get("uploads") or []],
            "cases": [{"id": c["id"], "turns": [t["say"] for t in c["turns"]]} for c in test["cases"]],
            "offline": bool(test.get("offline")), "dead_port": free_port(), "turn_timeout": args.turn_timeout}
    spec_path, out_path = home / "qa_live_spec.json", home / "qa_live_out.json"
    spec_path.write_text(json.dumps(spec), encoding="utf-8")
    env = env_for(home)
    env["PYTHONPATH"] = os.pathsep.join(dict.fromkeys([str(MIA_ROOT), str(PKG_ROOT)]))  # MIA first, then this tool
    turns = sum(len(c["turns"]) for c in spec["cases"])
    started = time.monotonic()
    print(f"running {tid}: {len(spec['cases'])} case(s), {turns} turn(s) ...", file=sys.stderr, flush=True)
    log = open(home / "qa_live_driver.log", "w", encoding="utf-8")
    try:
        subprocess.run([PY, "-m", "tools.qa_live.driver", str(spec_path), str(out_path)], cwd=str(MIA_ROOT),
                       env=env, stdout=log, stderr=subprocess.STDOUT, timeout=turns * args.turn_timeout + 900)
    except subprocess.TimeoutExpired:
        pass
    finally:
        log.close()
    if not out_path.exists():
        tail = (home / "qa_live_driver.log").read_text(encoding="utf-8", errors="replace")[-1500:]
        blocked(args.out, tid, test, f"the driver wrote no results; its log ends: {tail.strip()[-300:]}", run_info)
    else:
        ran = json.loads(out_path.read_text(encoding="utf-8"))
        judged = rules.judge_test(tid, test, ran, data["vocab"])
        if run_info.get("stub"):  # never to be read as a benchmark result
            judged["sentence"] += " [stub model: plumbing check, not a benchmark result]"
        info = dict(run_info, seconds=round(time.monotonic() - started, 1), mia_home=str(home) if args.keep else "")
        report.write_results(args.out, tid, test, ran, judged, info)
        report.write_transcript(args.out, tid, test, ran, judged, info)
        if test.get("scoring") == "human" and judged["status"] == "needs-review":
            report.write_score_sheet(args.out, tid, test, info)
        print(f"RESULT {tid} {judged['status']} {judged['sentence']}", flush=True)
    if not args.keep:
        shutil.rmtree(home, ignore_errors=True)


def score(tids, data, out_dir):
    """--score: each human-scored test judged from its filled-in sheet; its results file is updated."""
    for tid in tids:
        test = data["tests"][tid]
        if test.get("scoring") != "human":
            print(f"RESULT {tid} skipped: it is scored automatically, not by a person", flush=True)
            continue
        res_path, sheet_path = out_dir / f"{tid}.json", out_dir / f"{tid}-scores.json"
        if not res_path.exists() or not sheet_path.exists():
            print(f"RESULT {tid} needs-review: no results or scoring sheet yet in {out_dir}; run the test first",
                  flush=True)
            continue
        results = json.loads(res_path.read_text(encoding="utf-8"))
        sheet = json.loads(sheet_path.read_text(encoding="utf-8"))
        if sheet.get("run_id") != (results.get("run") or {}).get("run_id"):
            print(f"RESULT {tid} needs-review: the scoring sheet is for run {sheet.get('run_id')}, the results for "
                  f"run {(results.get('run') or {}).get('run_id')}", flush=True)
            continue
        status, sentence, outcome = rules.score_human(test, sheet)
        if sheet.get("stub"):
            sentence += " (a stub-model run: plumbing only)"
        results.update(status=status, sentence=sentence, human_scores=sheet, human_outcome=outcome)
        res_path.write_text(json.dumps(results, indent=1, ensure_ascii=False, default=str), encoding="utf-8")
        print(f"RESULT {tid} {status} {sentence}", flush=True)


def main(argv):
    """Parses the options and runs (or scores) the tests; always returns 0."""
    p = argparse.ArgumentParser(prog="python -m tools.qa_live", description="MIA's live-model benchmark tests.")
    p.add_argument("tests", nargs="*", help="test ids (default: every test in cases.json)")
    p.add_argument("--model", help="the model to use (default: this computer's MIA config)")
    p.add_argument("--base-url", help="the model server's address (default: this computer's MIA config)")
    p.add_argument("--stub", action="store_true", help="run against the stub model (plumbing check only)")
    p.add_argument("--stub-script", help="a script of rounds for the stub model")
    p.add_argument("--out", type=Path, default=Path(os.environ.get("QA_LIVE_OUT") or PKG_ROOT / "docs" / "qa" / "live"))
    p.add_argument("--turn-timeout", type=float, default=900.0)
    p.add_argument("--keep", action="store_true", help="keep the throwaway MIA homes")
    p.add_argument("--score", action="store_true", help="score human-scored tests from their filled-in sheets")
    args = p.parse_args(argv)
    args.out = args.out.resolve()
    data = load_cases()
    known = list(data["tests"])
    tids = []
    for name in args.tests or known:
        tid = test_id(name, known)
        if tid is None:
            print(f"RESULT {name} skipped: no such test (known: {', '.join(known)})", flush=True)
        else:
            tids.append(tid)
    if args.score:
        score(tids, data, args.out)
        return 0
    llm = pc_llm_settings()
    if args.model:
        llm["model"] = args.model
    elif args.stub or not llm.get("model"):
        llm["model"] = DEFAULT_MODEL  # the stub holds whatever model it is told to; it is told the PC's
    root = Path(tempfile.mkdtemp(prefix="mia_qa_live_"))
    stub = None
    if args.stub:
        stub_port = free_port()
        stub = subprocess.Popen([PY, str(STUB), str(stub_port), llm["model"]]
                                + ([str(Path(args.stub_script).resolve())] if args.stub_script else []),
                                cwd=str(root), stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        wait_port(stub_port, stub, 30)
        llm["base_url"] = f"http://127.0.0.1:{stub_port}"
    if args.base_url:
        llm["base_url"] = args.base_url
    base_url = str(llm.get("base_url") or "").rstrip("/").replace("://localhost", "://127.0.0.1")
    llm["base_url"] = base_url
    run_info = {"run_id": time.strftime("%Y%m%d-%H%M%S") + "-" + uuid.uuid4().hex[:6],
                "date": time.strftime("%Y-%m-%d %H:%M:%S"), "cases_version": data["version"], "stub": args.stub,
                "model": llm["model"], "base_url": base_url, "mia_commit": git_commit(), "mia_root": str(MIA_ROOT)}
    try:
        present, seen = model_present(base_url, llm["model"])
        print(f"model check: {seen}", file=sys.stderr, flush=True)
        for tid in tids:
            if not present:
                blocked(args.out, tid, data["tests"][tid], seen, run_info)
                continue
            run_test(tid, data["tests"][tid], data, llm, run_info, args, root)
    finally:
        if stub is not None:
            stub.kill()
            stub.wait(timeout=30)
        if not args.keep:
            shutil.rmtree(root, ignore_errors=True)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
