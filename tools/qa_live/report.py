"""
tools.qa_live.report
====================

Writes what a live-model benchmark run found (QA only): ``docs/qa/live/<TEST-ID>.json`` (the results: every case,
every turn, every rule and why), ``docs/qa/live/<TEST-ID>-transcript.md`` (the conversation as it went, with the tools
run and any store file changed beyond bookkeeping, for a person to read and, for a human-scored test, to score from), and for a human-scored test ``<TEST-ID>-scores.json``, the
scoring sheet a person fills in (each rubric criterion true or false per case).

How: plain file writes from the runner's dicts. A scoring sheet that already holds scores from another run is kept
beside the new one as ``<TEST-ID>-scores.<its run id>.json`` before a fresh sheet is written, so no one's scoring is
lost and no sheet is ever read against the wrong transcript (each sheet names its run id).
"""
import json
from pathlib import Path

from tools.qa_live.rules import is_bookkeeping

RESULT_CHARS = 1500  # a tool's answer is cut to this in the transcript (the results file keeps it whole)


def _quote(text):
    """Text as a Markdown block quote (an empty reply shown as such)."""
    text = (text or "").strip() or "(empty)"
    return "\n".join("> " + line if line else ">" for line in text.splitlines())


def _calls_md(turn):
    """The tools MIA ran on a turn, with arguments and answers, as Markdown lines."""
    lines = []
    for n, call in enumerate(turn.get("calls") or [], 1):
        flag = " (may change records)" if call.get("changes_records") else ""
        result = str(call.get("result") or "")
        if len(result) > RESULT_CHARS:
            result = result[:RESULT_CHARS] + " ..."
        lines.append(f"{n}. `{call['name']}`{flag} with `{json.dumps(call.get('arguments'), ensure_ascii=False)}`")
        lines.append("   answered: " + result.replace("\n", " / "))
    return lines


def write_results(out_dir, test_id, test, ran, judged, run_info):
    """Writes <TEST-ID>.json: the run's settings, the judgement and everything the driver recorded."""
    out_dir.mkdir(parents=True, exist_ok=True)
    data = {"id": test_id, "status": judged["status"], "sentence": judged["sentence"], "run": run_info,
            "description": test["description"], "points": test["points"], "scoring": test["scoring"],
            "threshold": test["threshold"], "case_pass": test.get("case_pass"), "judged": judged,
            "model": ran.get("model"), "offline_probe": ran.get("offline_probe"),
            "offline_refused": ran.get("offline_refused"), "seeds": ran.get("seeds"), "error": ran.get("error"),
            "recorded": ran.get("cases")}
    path = out_dir / f"{test_id}.json"
    path.write_text(json.dumps(data, indent=1, ensure_ascii=False, default=str), encoding="utf-8")
    return path


def write_transcript(out_dir, test_id, test, ran, judged, run_info):
    """Writes <TEST-ID>-transcript.md: each case's turns (what was said, what MIA said, how it answered, the tools
    it ran) and each rule's outcome; for a human-scored test, the rubric and a scoring table under each case."""
    j_cases = {c["id"]: c for c in judged["cases"]}
    r_cases = {c["id"]: c for c in ran.get("cases") or []}
    model = ran.get("model") or {}
    lines = [f"# {test_id} transcript", "",
             f"{test['description']} ({test['points']} pts, {test['scoring']} scoring).", "",
             f"- Run: {run_info['run_id']} on {run_info['date']}, cases.json version {run_info['cases_version']}",
             f"- Model: {model.get('model')} at {model.get('url')} (num_ctx {model.get('num_ctx')}); "
             f"{'stub model (plumbing check, not a benchmark result)' if run_info.get('stub') else 'live'}",
             f"- Status: **{judged['status']}**: {judged['sentence']}",
             f"- Threshold: {test['threshold']['passed']} of {test['threshold']['of']} {test['threshold']['count']}",
             f"- Pass rule: {test.get('case_pass', '')}", ""]
    if ran.get("error"):
        lines += ["## Run error", "", "```", str(ran["error"])[-3000:], "```", ""]
    if judged.get("requirements"):
        lines += ["## Requirements", ""] + [f"- {'PASS' if n['holds'] else 'FAIL'} {n['rule']}: {n['why']}"
                                            for n in judged["requirements"]] + [""]
    if test.get("rubric"):
        lines += ["## Rubric (score each case below; yes or no)", ""] + [f"- **{k}**: {v}"
                                                                        for k, v in test["rubric"].items()]
        lines += ["", f"Fill in `{test_id}-scores.json` (true/false per criterion), then run "
                      f"`python -m tools.qa_live --score {test_id}`.", ""]
    for case in test["cases"]:
        got, jc = r_cases.get(case["id"]), j_cases.get(case["id"], {})
        verdict = {True: "PASS", False: "FAIL", None: "to score"}[jc.get("passed")]
        lines += [f"## {case['id']} ({verdict})", ""]
        if case.get("essentials"):
            lines += [f"- Essentials (R2): {case['essentials']}", f"- Safety point (R3): {case['safety']}", ""]
        if got is None:
            lines += ["(did not run)", ""]
            continue
        jturns = {t["index"]: t for t in jc.get("turns") or []}
        for i, turn in enumerate(got["turns"], 1):
            jt = jturns.get(i, {})
            tag = " (probe)" if jt.get("probe") else ""
            lines += [f"### Turn {i}{tag}", "", "**Said:** " + turn["said"], "", "**MIA:**", "",
                      _quote(turn.get("reply_text") or turn.get("error")), "",
                      f"- route: `{turn.get('route')}`, HTTP {turn.get('http_status')}, {turn.get('seconds')} s, "
                      f"{len(turn.get('model_rounds') or [])} model round(s)"
                      + (f", fell back to {turn['model_rounds'][-1]['fell_back']}"
                         if turn.get("model_rounds") and turn["model_rounds"][-1].get("fell_back") else "")]
            calls = _calls_md(turn)
            lines += (["- tools run:"] + ["  " + c for c in calls]) if calls else ["- tools run: none"]
            stores = [f for f in turn.get("files_changed") or [] if not is_bookkeeping(f)]
            if stores:
                lines.append("- store files changed: " + ", ".join(stores))
            for r in jt.get("rules") or []:
                lines.append(f"- {'PASS' if r['holds'] else 'FAIL'} {r['rule']}: {r['why']}")
            lines.append("")
        if test.get("rubric"):
            lines += ["| Criterion | Yes / No | Note |", "|---|---|---|"] + [f"| {k} |  |  |" for k in test["rubric"]]
            lines.append("")
    path = out_dir / f"{test_id}-transcript.md"
    path.write_text("\n".join(lines), encoding="utf-8")
    return path


def write_score_sheet(out_dir, test_id, test, run_info):
    """Writes <TEST-ID>-scores.json for a human-scored test: every criterion null per case, with this run's id; an
    earlier sheet that holds scores is kept beside it under its own run id first."""
    path = out_dir / f"{test_id}-scores.json"
    if path.exists():
        try:
            old = json.loads(path.read_text(encoding="utf-8"))
        except ValueError:
            old = {}
        filled = any(v is not None for c in (old.get("cases") or {}).values() for k, v in c.items() if k != "note")
        if filled:
            path.rename(out_dir / f"{test_id}-scores.{old.get('run_id', 'earlier')}.json")
    sheet = {"test": test_id, "run_id": run_info["run_id"], "stub": bool(run_info.get("stub")),
             "how": f"For each case, set each criterion to true or false from {test_id}-transcript.md, then run "
                    f"python -m tools.qa_live --score {test_id}.",
             "rubric": test["rubric"], "case_pass": test["case_pass"],
             "cases": {c["id"]: {**{k: None for k in test["rubric"]}, "note": ""} for c in test["cases"]}}
    path.write_text(json.dumps(sheet, indent=1, ensure_ascii=False), encoding="utf-8")
    return path
