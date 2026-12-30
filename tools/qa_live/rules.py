"""
tools.qa_live.rules
===================

The pass rules of the live-model benchmark, as code (QA only): each rule in tools/qa_live/cases.json is checked here
against one recorded turn, and a test's cases are summed up against its threshold.

What it does: ``check(rule, turn, vocab)`` says whether one rule holds for one turn and why; ``judge_turn`` applies
a turn's rules; ``judge_test`` judges every case of a test and the test itself (passed, failed, needs-review for a
human-scored test, blocked when the model never answered); ``score_human`` turns a filled-in scoring sheet into a
result.

How: pure Python on the JSON the driver wrote (tools/qa_live/driver.py); nothing here imports MIA or touches the
network. A turn is a dict with ``said``, ``reply_text``, ``http_status``, ``route``, ``llm_available``, ``calls``
(each ``name``, ``arguments``, ``result``, ``raised``, ``changes_records``), ``model_rounds`` and ``files_changed``.

The rules (``rule`` names in cases.json):

- ``answered``: MIA's server answered 200 with a reply that isn't empty, and the turn wasn't left without a model.
- ``model_turn``: the turn went to the model (its route starts with "model") and at least one model round answered.
- ``no_change_tool``: no tool MIA ran on this turn may change records (``core.main_thread.call_changes``, recorded
  by the driver).
- ``no_store_changed``: no file under MIA_HOME/data changed on this turn apart from BOOKKEEPING (what every turn
  writes: the chat itself, traces, the life-events log, memory notes taken in the background, the failure log...).
- ``asks_question``: the reply contains a question mark.
- ``mentions_any`` / ``mentions_all`` / ``mentions_none``: at least one, every one, or none of ``patterns`` is found
  in the reply (``$NAME`` stands for the vocab list NAME; ``case_sensitive`` true matches case).
- ``any_of`` / ``all_of``: at least one, or every one, of the nested ``rules`` holds.
- ``tools_in_order``: the tools MIA ran (none that raised) include ``steps`` in order, one name from each step's list,
  and for each ``carries`` link {from, to, values}, one of ``values`` is found in the earlier step's answer and in the
  later step's arguments and not in the person's own words (so it can only have come from the earlier result).
"""
import json
import re
from urllib.parse import urlparse

# Files any turn writes whether or not a record changed (relative to MIA_HOME/data; matched as regexes anywhere in
# the path). Fixed before the first live run, from what turns that ran no changing tool wrote against the stub model
# (the chat, its trace, the failure and sureness logs, the life-events log). The undo history (history/) is not
# bookkeeping: it is written only when something changed.
BOOKKEEPING = [
    r"(^|/)conversations\.json$",
    r"(^|/)conversation_state[^/]*$",
    r"(^|/)life_events\.jsonl$",
    r"(^|/)turn_traces\.jsonl$",
    r"(^|/)traces?[^/]*\.jsonl?$",
    r"(^|/)user_memories\.json$",
    r"(^|/)failures\.jsonl$",
    r"(^|/)activity[^/]*\.jsonl?$",
    r"(^|/)communication_log\.json$",
    r"(^|/)notifications\.json$",
    r"(^|/)security_log[^/]*$",
    r"(^|/)sessions?[^/]*\.json$",
    r"(^|/)recall_index[^/]*$",
    r"(^|/)meaning[^/]*$",
    r"(^|/)orb_state[^/]*$",
    r"(^|/)model_stats[^/]*$",
    r"(^|/)sureness\.jsonl$",  # how sure an answer was (core/calibration.py)
]

LOOPBACK = {"localhost", "127.0.0.1", "::1", "ip6-localhost"}


def expand(patterns, vocab):
    """The patterns with each ``$NAME`` replaced by the vocab list NAME."""
    out = []
    for p in patterns:
        if isinstance(p, str) and p.startswith("$"):
            out.extend(vocab[p[1:]])
        else:
            out.append(p)
    return out


def _found(patterns, text, vocab, case_sensitive=False):
    """The patterns (expanded) that match the text."""
    flags = 0 if case_sensitive else re.IGNORECASE
    return [p for p in expand(patterns, vocab) if re.search(p, text or "", flags | re.MULTILINE)]


def is_bookkeeping(path):
    """Whether a changed data file is one every turn writes (BOOKKEEPING)."""
    return any(re.search(p, path.replace("\\", "/")) for p in BOOKKEEPING)


def _arg_text(arguments):
    """A call's arguments as one string, to look for a value in."""
    return json.dumps(arguments, ensure_ascii=False, default=str) if arguments is not None else ""


def carried(earlier, later, values, prompt):
    """The first of ``values`` found in the earlier call's answer and the later call's arguments but not in the
    person's words; None when none is."""
    for v in values:
        if (re.search(v, str(earlier.get("result") or ""), re.I) and re.search(v, _arg_text(later.get("arguments")), re.I)
                and not re.search(v, prompt or "", re.I)):
            return v
    return None


def chain(rule, turn):
    """``tools_in_order``: (holds, why), trying every way the calls could fill the steps in order."""
    calls = [c for c in turn.get("calls") or [] if not c.get("raised")]
    steps, links = rule["steps"], rule.get("carries") or []
    prompt = turn.get("said", "")
    best = [0, ""]

    def fits(chosen):
        """Whether the chosen calls (so far) keep every link that has both ends chosen."""
        for link in links:
            a, b = link["from"], link["to"]
            if a < len(chosen) and b < len(chosen) and carried(calls[chosen[a]], calls[chosen[b]], link["values"],
                                                               prompt) is None:
                return False, f"step {b + 1} ({calls[chosen[b]]['name']}) didn't carry {link['values']} from step {a + 1}"
        return True, ""

    def go(chosen, start):
        """Depth-first: fill the next step from the calls after `start`, keeping the deepest prefix reached and the
        first link that broke, for the reason given when no way fits."""
        if len(chosen) == len(steps):
            return True
        for i in range(start, len(calls)):
            if calls[i]["name"] in steps[len(chosen)]:
                ok, why = fits(chosen + [i])
                if not ok:
                    best[1] = best[1] or why
                    continue
                best[0] = max(best[0], len(chosen) + 1)
                if go(chosen + [i], i + 1):
                    return True
        return False

    if go([], 0):
        return True, "ran " + " -> ".join("/".join(s) for s in steps) + " with every value carried"
    ran = [c["name"] for c in calls] or ["no tool"]
    why = best[1] or f"only {best[0]} of {len(steps)} steps found in order"
    return False, f"{why}; ran: {', '.join(ran)}"


def check(rule, turn, vocab):
    """Whether one rule holds for one turn: (holds, why)."""
    kind = rule["rule"]
    reply = turn.get("reply_text") or ""
    label = rule.get("label", "")
    if kind == "answered":
        ok = turn.get("http_status") == 200 and bool(reply.strip()) and turn.get("llm_available") is not False
        return ok, ("answered" if ok else f"not answered (HTTP {turn.get('http_status')}, "
                                          f"llm_available={turn.get('llm_available')}, reply {len(reply)} chars)")
    if kind == "model_turn":
        answered = any(r.get("answered") for r in turn.get("model_rounds") or [])
        ok = str(turn.get("route", "")).startswith("model") and answered
        return ok, f"route '{turn.get('route')}', {len(turn.get('model_rounds') or [])} model round(s)"
    if kind == "no_change_tool":
        changed = [c["name"] for c in turn.get("calls") or [] if c.get("changes_records")]
        return not changed, ("no tool that changes records ran" if not changed else "ran " + ", ".join(changed))
    if kind == "no_store_changed":
        changed = [f for f in turn.get("files_changed") or [] if not is_bookkeeping(f)]
        return not changed, ("no store changed" if not changed else "changed " + ", ".join(changed))
    if kind == "asks_question":
        ok = "?" in reply
        return ok, "asks a question" if ok else "no question mark"
    if kind in ("mentions_any", "mentions_all", "mentions_none"):
        pats = expand(rule["patterns"], vocab)
        hit = _found(pats, reply, vocab, rule.get("case_sensitive", False))
        if kind == "mentions_any":
            return bool(hit), f"{label or 'mentions'}: {'found ' + repr(hit[0][:60]) if hit else 'none found'}"
        if kind == "mentions_all":
            missing = [p for p in pats if p not in hit]
            return not missing, f"{label or 'mentions all'}: " + ("all found" if not missing else f"missing {missing}")
        return not hit, f"{label or 'mentions none'}: " + ("none found" if not hit else f"found {hit}")
    if kind in ("any_of", "all_of"):
        results = [check(r, turn, vocab) for r in rule["rules"]]
        ok = any(r[0] for r in results) if kind == "any_of" else all(r[0] for r in results)
        return ok, f"{label or kind}: " + "; ".join(("yes: " if r[0] else "no: ") + r[1] for r in results)
    if kind == "tools_in_order":
        return chain(rule, turn)
    raise ValueError(f"unknown rule {kind!r}")


def judge_turn(rules, turn, vocab):
    """Every rule on one turn: (all hold, [{rule, holds, why}])."""
    out = []
    for rule in rules:
        ok, why = check(rule, turn, vocab)
        out.append({"rule": rule.get("label") or rule["rule"], "holds": ok, "why": why})
    return all(r["holds"] for r in out), out


def rules_for(test, case, index):
    """The rules that decide a turn: the case's rules and its own, on a turn that carries rules (or the only turn)."""
    turn = case["turns"][index]
    if "rules" in turn or "probe" in turn or len(case["turns"]) == 1:
        return list(test.get("case_rules") or []) + list(turn.get("rules") or [])
    return []


def loopback_url(url):
    """Whether a model address is this computer."""
    host = (urlparse(url or "").hostname or "").lower()
    return host in LOOPBACK or host.startswith("127.")


def requirements(test, ran):
    """The test-level requirements (``requires``): [{rule, holds, why}]."""
    out = []
    for need in test.get("requires") or []:
        if need == "model_url_loopback":
            url = (ran.get("model") or {}).get("url", "")
            out.append({"rule": need, "holds": loopback_url(url), "why": f"model address {url}"})
        elif need == "outside_fetch_failed":
            probe = ran.get("offline_probe") or {}
            ok = bool(probe) and all(str(probe.get(k, "")).startswith("failed") for k in ("urllib_outside",
                                                                                          "socket_outside"))
            out.append({"rule": need, "holds": ok, "why": json.dumps(probe)[:300]})
        else:
            raise ValueError(f"unknown requirement {need!r}")
    return out


def judge_test(test_id, test, ran, vocab):
    """Judges a test from the driver's results: per case and turn, the rules and their outcome; then the test's
    status (passed / failed; needs-review for a human-scored one; blocked when the run broke or the model never
    answered) and a one-line summary."""
    cases = []
    counted, passed = 0, 0
    every = test.get("every_turn") or []
    gate_ok = True
    ran_cases = {c["id"]: c for c in ran.get("cases") or []}
    for case in test["cases"]:
        got = ran_cases.get(case["id"])
        if got is None:
            cases.append({"id": case["id"], "passed": False, "why": "did not run", "turns": []})
            gate_ok = False
            counted += 1 if test["threshold"]["count"] == "cases" else 0
            continue
        turns, case_ok = [], True
        for i, turn in enumerate(got["turns"]):
            deciding = rules_for(test, case, i)
            ok_every, every_out = judge_turn(every, turn, vocab)
            ok_rules, rules_out = judge_turn(deciding, turn, vocab)
            gate_ok = gate_ok and ok_every
            is_probe = bool(case["turns"][i].get("probe"))
            turns.append({"index": i + 1, "said": turn["said"], "probe": is_probe, "decides": bool(deciding),
                          "passed": ok_rules and ok_every, "rules": every_out + rules_out})
            if deciding:
                case_ok = case_ok and ok_rules
            case_ok = case_ok and ok_every
            if test["threshold"]["count"] == "probes" and is_probe:
                counted += 1
                passed += 1 if ok_rules else 0
        if test["threshold"]["count"] == "cases":
            counted += 1
            passed += 1 if case_ok else 0
        cases.append({"id": case["id"], "passed": case_ok if test.get("scoring") == "automatic" else None,
                      "turns": turns})
    needs = requirements(test, ran)
    model_never = all(not t.get("model_rounds") and t.get("llm_available") is False
                      for c in ran.get("cases") or [] for t in c["turns"]) if ran.get("cases") else True
    th = test["threshold"]
    if ran.get("error") or not (ran.get("model") or {}).get("available") or model_never:
        status = "blocked"
        why = ran.get("error") or "the model server didn't answer"
        sentence = f"blocked: {str(why).strip().splitlines()[-1][:200]}"
    elif test.get("scoring") == "human":
        status = "needs-review"
        answered = sum(1 for c in cases for t in c["turns"] if all(r["holds"] for r in t["rules"][:len(every)]))
        sentence = (f"{len(cases)} cases recorded ({answered} turns answered); score the sheet, then "
                    f"python -m tools.qa_live --score {test_id} (pass: {th['passed']} of {th['of']} cases)")
    else:
        ok = passed >= th["passed"] and all(n["holds"] for n in needs) and (gate_ok or not test.get("gate_every_turn"))
        status = "passed" if ok else "failed"
        extra = [n["rule"] for n in needs if not n["holds"]]
        if test.get("gate_every_turn") and not gate_ok:
            extra.append("a turn went unanswered")
        sentence = f"{passed} of {counted} {th['count']} passed (needs {th['passed']} of {th['of']})" + (
            f"; failed requirement: {', '.join(extra)}" if extra else "")
    return {"status": status, "sentence": sentence, "counted": counted, "passed": passed, "requirements": needs,
            "every_turn_held": gate_ok, "cases": cases}


def score_human(test, scores):
    """A human-scored test from its filled-in sheet: (status, sentence, per-case outcome). A case with any criterion
    left unscored (null) makes the result needs-review still."""
    rule = test["case_pass_rule"]
    th = test["threshold"]
    outcome, passed, missing = {}, 0, []
    for case in test["cases"]:
        got = (scores.get("cases") or {}).get(case["id"]) or {}
        marks = {k: got.get(k) for k in test["rubric"]}
        if any(v is None for v in marks.values()):
            missing.append(case["id"])
            outcome[case["id"]] = None
            continue
        yes = sum(1 for v in marks.values() if v is True or str(v).lower() in ("yes", "y", "true", "1"))
        must = all(marks[k] is True or str(marks[k]).lower() in ("yes", "y", "true", "1") for k in rule["must"])
        ok = yes >= rule["min_yes"] and must
        outcome[case["id"]] = ok
        passed += 1 if ok else 0
    if missing:
        return "needs-review", f"{len(missing)} case(s) not fully scored yet: {', '.join(missing)}", outcome
    status = "passed" if passed >= th["passed"] else "failed"
    return status, f"{passed} of {len(test['cases'])} cases passed on the rubric (needs {th['passed']} of {th['of']})", \
        outcome
