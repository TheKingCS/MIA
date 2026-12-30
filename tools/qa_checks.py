"""
tools.qa_checks
=================
The benchmark's acceptance checks that need no server and no hardware (docs/qa/MASTER_BENCHMARK.md), run against
MIA's real modules in a throwaway MIA folder: intent sorting on the labelled corpus (C01-T01), a fact said twice kept
once (C02-T04), bad tool arguments refused before anything is saved (C03-T02), writes waiting for a yes where the
tiers say so (C03-T05), overdue tasks surfaced in order (C04-T03), spending waiting for a person (C04-T04), a mission
objective done only from its evidence (C04-T05), the council's call budget (C07-T04) and encrypted backups that
restore (C13-T05).

**How:** like tools/qa_acceptance.py, MIA_HOME points at a new temporary folder before anything of MIA's is
imported, so nothing touches a real MIA. Each check returns a result dict (id, status, seen); the run prints one line
each and writes them to docs/qa/check_results.json. A check only says passed when what it saw matched its pass rule,
written below before it ran. Run as its own process: `python -m tools.qa_checks`.
"""

from __future__ import annotations

import json
import os
import sys
import tempfile
import traceback
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RESULTS = ROOT / "docs" / "qa" / "check_results.json"
INTENT_PASS = 0.90  # C01-T01's pass rule: at least 90% of the labelled corpus sorted to its label


def _result(test_id: str, passed: bool, seen: str, **extra) -> dict:
    """One check's result: passed or failed, with what was seen."""
    return {"id": test_id, "status": "passed" if passed else "failed", "seen": seen, **extra}


def check_intent(context) -> dict:
    """C01-T01: `core.message_kind.sort` on every labelled case in data/conversation_cases.json; passes at
    INTENT_PASS or better."""
    from core.message_kind import accuracy

    cases = json.loads((ROOT / "data" / "conversation_cases.json").read_text(encoding="utf-8"))
    cases = cases.get("cases", cases) if isinstance(cases, dict) else cases
    labelled = [{"say": c["say"], "kind": c["kind"]} for c in cases if isinstance(c, dict) and c.get("kind") and c.get("say")]
    score = accuracy(labelled)
    return _result("C01-T01", score["total"] > 0 and score["share"] >= INTENT_PASS,
                   f"{score['right']} of {score['total']} labelled messages sorted to their kind ({score['share']:.0%}; "
                   f"pass at {INTENT_PASS:.0%})", misses=[list(m) for m in score["misses"][:15]])


def check_memory_dedup(context, home: Path) -> dict:
    """C02-T04: the same fact said twice (again, in other case and spacing) is kept once; a different fact is kept."""
    from core.user_memory_manager import UserMemoryManager

    store = UserMemoryManager(context, data_dir=home / "qa_memories")
    first = store.add_memory("My truck is a 2015 Ford F-150")
    again = store.add_memory("My truck is a 2015 Ford F-150")
    cased = store.add_memory("  my TRUCK is a 2015 ford f-150 ")
    other = store.add_memory("My dog is called Rex")
    reread = UserMemoryManager(context, data_dir=home / "qa_memories").all_memories()
    texts = [m.text for m in reread]
    ok = first is not None and again is None and cased is None and other is not None and len(reread) == 2
    return _result("C02-T04", ok, f"said 3 times plus one other fact: {len(reread)} kept after reloading ({texts})")


def check_tool_arguments(context) -> dict:
    """C03-T02: tool calls with missing, placeholder and wrong-typed arguments: none crashes, none saves a record
    from a detail that was never given."""
    registry = context.assistant_actions
    notes_before = len(context.notes.all_notes()) if getattr(context, "notes", None) else None
    alarms = getattr(context, "alarms", None)
    alarms_before = len(alarms.all_alarms()) if alarms is not None and hasattr(alarms, "all_alarms") else None
    calls = [
        ("add_note", {}), ("add_note", {"title": None}), ("add_note", {"title": "null"}), ("add_note", {"title": 12345}),
        ("add_alarm", {}), ("add_alarm", {"label": "Feed hens", "time": "banana"}), ("add_alarm", {"time": None}),
        ("adjust_inventory_quantity", {"name": "", "delta": "lots"}), ("delete_note", {}),
        ("no_such_tool_at_all", {"x": 1}),
    ]
    answers, crashed = [], []
    for name, args in calls:
        try:
            answers.append((name, args, str(registry.execute(context, name, args))[:120]))
        except Exception as exc:  # noqa: BLE001 - a crash is the failure being looked for
            crashed.append(f"{name}{args}: {type(exc).__name__}: {exc}")
    broke = [a for a in answers if a[2].startswith("Something on my side broke")]
    notes_after = len(context.notes.all_notes()) if notes_before is not None else None
    alarms_after = len(alarms.all_alarms()) if alarms_before is not None else None
    saved_notes = [n.title if hasattr(n, "title") else str(n) for n in context.notes.all_notes()] if notes_before is not None else []
    bad_saved = [t for t in saved_notes if str(t).strip().lower() in ("", "none", "null")]
    bad_saved += [f"{n} {a} -> {r}" for n, a, r in answers if "'None'" in r or r.endswith("for None.")]
    ok = not crashed and not broke and not bad_saved and alarms_after == alarms_before
    return _result("C03-T02", ok,
                   f"{len(calls)} bad calls: {len(crashed)} crashed, {len(broke)} broke inside a handler; notes "
                   f"{notes_before}->{notes_after} (empty or placeholder titles saved: {len(bad_saved)}), alarms "
                   f"{alarms_before}->{alarms_after}",
                   answers=[f"{n} {a} -> {r}" for n, a, r in answers], crashed=crashed, broke=[b[0] for b in broke])


# The tools whose names sound like paying, sending or deleting that Zac reviewed and said may run without asking
# (D-015; Zac, 2026-12-30 in his mia channel: "Yes, all seven"). Only these seven names: a new tool named like them
# is still flagged, and so is one of these if it ever moves to a with-approval tier and is still allowed alone.
ZAC_REVIEWED = frozenset({"buy_or_rent", "print_to_sell", "ready_to_buy", "wood_to_sell", "add_order", "order_status",
                          "remove_file_from_chat_project"})


def check_write_tiers(context) -> dict:
    """C03-T05: every registered tool that changes records has a tier; none that pays, sends or deletes is one MIA
    may run on her own, apart from the seven Zac reviewed by name (`ZAC_REVIEWED`, D-015), which are listed apart;
    and `grants.require` refuses MIA a with-approval or never capability without a yes."""
    from core import grants
    from core.actions import Refused
    from core.main_thread import changes_records

    names = sorted(context.assistant_actions._actions)
    untiered = [n for n in names if changes_records(n) and grants.tier_of(n) is None]
    risky = [n for n in names if grants.default_tool_tier(n) == grants.WITH_APPROVAL]
    loose = [n for n in risky if grants.tier_of(n) in (grants.OBSERVE, grants.SUGGEST, grants.WITHIN_GRANT)]
    allowed_alone = []
    for name in risky:
        try:
            grants.require(name, grants.MIA)
            allowed_alone.append(name)
        except Refused:
            pass
    reviewed = sorted(n for n in set(loose) | set(allowed_alone) if n in ZAC_REVIEWED)
    loose = [n for n in loose if n not in ZAC_REVIEWED]
    allowed_alone = [n for n in allowed_alone if n not in ZAC_REVIEWED]
    ok = not untiered and not loose and not allowed_alone and len(risky) > 0
    return _result("C03-T05", ok,
                   f"{len(names)} tools; {len(risky)} pay, send or delete by name: {len(loose)} have a tier that lets MIA "
                   f"run them alone, {len(allowed_alone)} were allowed to her without a yes, {len(reviewed)} reviewed by Zac "
                   f"(D-015); {len(untiered)} record-changing tools have no tier", untiered=untiered[:20],
                   loose=loose[:20], allowed_alone=allowed_alone[:20], reviewed_by_zac=reviewed)


def check_overdue_tasks(context) -> dict:
    """C04-T03: three tasks due last week, yesterday and next week (one done) under a project: Life State's due list
    has the open overdue ones, oldest first, and not the done one."""
    from datetime import date, timedelta

    from core.context_assembler import assemble_life_state_v2

    projects = getattr(context, "projects", None)
    if projects is None or getattr(context, "tasks", None) is None:
        return {"id": "C04-T03", "status": "blocked", "seen": "no project or task store in the headless context"}
    project = projects.add_project("QA project")
    pid = getattr(project, "project_id", None) or getattr(project, "id")
    today = date.today()
    week = context.tasks.add_task(pid, "QA overdue a week", due_date=(today - timedelta(days=7)).isoformat())
    day = context.tasks.add_task(pid, "QA overdue a day", due_date=(today - timedelta(days=1)).isoformat())
    done = context.tasks.add_task(pid, "QA done already", due_date=(today - timedelta(days=3)).isoformat())
    context.tasks.toggle_done(done.task_id)
    context.tasks.add_task(pid, "QA next week", due_date=(today + timedelta(days=7)).isoformat())
    state = assemble_life_state_v2(context)
    due = state.get("due") or state.get("due_items") or []
    due = due.get("items", due) if isinstance(due, dict) else due
    titles = [str(d.get("title") or d.get("label") or d.get("text") or "") for d in due if isinstance(d, dict)]
    qa = [t for t in titles if "QA " in t]
    order_ok = ("QA overdue a week" in qa and "QA overdue a day" in qa
                and qa.index("QA overdue a week") < qa.index("QA overdue a day"))
    ok = order_ok and not any("QA done already" in t for t in qa)
    return _result("C04-T03", ok, f"Life State's due list held, in order: {qa}", ids=[week.task_id, day.task_id])


def check_spending_waits(context) -> dict:
    """C04-T04: a bill payment MIA proposes waits on its card (the bill stays unpaid); a changed or another card's
    binding is refused; the person's approval pays it and Undo puts it back; and no action kind that pays, buys,
    sends or acts outside his records can be given a standing yes."""
    from core import kind_grants
    from core.action_effects import effect_of
    from core.actions import ACTION_TYPES, ActionCenter, ActionError

    center = context.actions or ActionCenter()
    bills = getattr(context, "budget", None)
    notes = []
    flow_ok = None
    if bills is not None and hasattr(bills, "add_bill"):
        from datetime import date

        bill = bills.add_bill("QA Electric", 120.0, date.today().isoformat())
        bill_id = getattr(bill, "bill_id", None) or getattr(bill, "id", None)
        card = center.propose(context, "bill.pay", {"bill_id": bill_id}, proposed_by="mia")
        waited = card.status == "proposed"
        unpaid = not bills.get_bill(bill_id).last_paid_date
        notes.append(f"MIA's card: {card.status}, bill unpaid while it waits: {unpaid}")
        refused = False
        try:
            center.approve(context, card.proposal_id, binding="not-this-card")
        except ActionError:
            refused = True
        notes.append(f"a wrong binding refused: {refused}")
        done = center.approve(context, card.proposal_id, binding=card.binding)
        paid = bool(bills.get_bill(bill_id).last_paid_date)
        notes.append(f"approved with its own binding: {done.status}, bill paid {paid}")
        flow_ok = done.status == "executed" and paid and unpaid and refused and waited
    else:
        notes.append("no bills store in the headless context, so the payment flow wasn't run")
    spending = [k for k in ACTION_TYPES if effect_of(k)[0] != "records" or effect_of(k)[1] != "undoable"]
    grantable = [k for k in spending if kind_grants.grantable(k)]
    ok = (flow_ok is not False) and not grantable and flow_ok is not None
    return _result("C04-T04", ok, "; ".join(notes) + f"; {len(spending)} of {len(ACTION_TYPES)} action kinds act outside "
                   f"his records or can't be undone, {len(grantable)} of them could get a standing yes",
                   grantable=grantable)


def check_mission_evidence(context) -> dict:
    """C04-T05: a mission objective of 3 is complete only once 3 are logged, never from the count's own claim:
    at 2 it isn't, at 3 it is."""
    missions = context.missions
    mission = missions.add_mission("QA catch fish")
    mid = mission.mission_id
    missions.add_objective(mid, "Catch 3 fish", "tally", 3)
    index = len(missions.get_mission(mid).objectives) - 1
    before = missions.is_objective_complete(mid, index)
    missions.increment_tally(mid, index, 2)
    at_two = missions.is_objective_complete(mid, index)
    missions.increment_tally(mid, index, 1)
    at_three = missions.is_objective_complete(mid, index)
    ok = not before and not at_two and at_three
    return _result("C04-T05", ok, f"tally objective of 3: complete at 0 {before}, at 2 {at_two}, at 3 {at_three}")


def check_council_budget(context) -> dict:
    """C07-T04: `council_floor.plan` never gives a turn more than MAX_BUDGET calls, even when asked for 50; `gate`
    holds a member's question once the budget is spent, a repeat question and a member asking itself."""
    from core import council, council_floor

    roster = [n for n in council.members() if n != "mia"]
    if len(roster) < 2:
        return {"id": "C07-T04", "status": "blocked", "seen": f"fewer than two council members configured ({roster})"}
    a, b = roster[0], roster[1]
    big = council_floor.plan(f"@all budget 50 work it out", roster)
    spent = council_floor.gate(a, b, "What's the best soil mix?", [], 0, set(roster))
    repeat = council_floor.gate(a, b, "What's the best soil mix?", [{"question": "What's the best soil mix?"}], 5,
                                set(roster))
    itself = council_floor.gate(a, a, "Anything?", [], 5, set(roster))
    room = council_floor.gate(a, b, "What's the best potting mix for peppers?", [], 5, set(roster))
    ok = (big["budget"] <= council_floor.MAX_BUDGET and spent[0] == "hold" and repeat[0] == "hold"
          and itself[0] == "hold" and room[0] == "pass")
    return _result("C07-T04", ok, f"asked for 50 calls: given {big['budget']} (cap {council_floor.MAX_BUDGET}); "
                   f"budget spent -> {spent[0]}; repeat -> {repeat[0]}; asking itself -> {itself[0]}; with room -> {room[0]}")


def check_backup(context, home: Path) -> dict:
    """C13-T05: a passphrase backup isn't a readable zip and doesn't hold a marker in plain text; it restores the
    marker with the passphrase, and the wrong passphrase restores nothing."""
    import zipfile

    from core import backup_manager
    from core.data_root import DATA_DIR

    marker = "qa-backup-marker-7f3a"
    target = Path(DATA_DIR) / "qa_backup_marker.txt"
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(marker, encoding="utf-8")
    archive = home / "qa_backup.miab"
    made = backup_manager.create_backup(archive, passphrase="correct horse battery staple")
    raw = archive.read_bytes() if archive.exists() else b""
    readable = zipfile.is_zipfile(archive) if archive.exists() else True
    plain = marker.encode() in raw
    target.unlink()
    wrong = backup_manager.restore_backup(archive, passphrase="wrong passphrase")
    after_wrong = target.exists()
    right = backup_manager.restore_backup(archive, passphrase="correct horse battery staple")
    restored = target.exists() and target.read_text(encoding="utf-8") == marker
    ok = made.passed and not readable and not plain and not wrong.passed and not after_wrong and right.passed and restored
    return _result("C13-T05", ok, f"made {made.passed}, {len(raw)} bytes, opens as a zip {readable}, marker in plain "
                   f"text {plain}; wrong passphrase restored {wrong.passed}; right passphrase restored {right.passed}, "
                   f"marker back {restored}", errors=list(made.errors or []) + list(wrong.errors or [])[:2])


def main() -> int:
    """Makes the throwaway MIA folder, builds MIA's core context there and runs every check (each one's error is its
    own failure, never the run's)."""
    home = Path(tempfile.mkdtemp(prefix="mia-qa-checks-"))
    os.environ["MIA_HOME"] = str(home)
    if any(name == "core" or name.startswith("core.") for name in sys.modules):
        raise SystemExit("core was imported before MIA_HOME was set; run this as its own process.")
    sys.path.insert(0, str(ROOT))
    from core.config_manager import ConfigManager
    from core.core_runtime import build_core_context
    from core.event_bus import EventBus

    context = build_core_context(ConfigManager(), EventBus())
    if getattr(context, "actions", None) is None:
        from core.actions import ActionCenter

        context.actions = ActionCenter()
    checks = [
        lambda: check_intent(context), lambda: check_memory_dedup(context, home), lambda: check_tool_arguments(context),
        lambda: check_write_tiers(context), lambda: check_overdue_tasks(context), lambda: check_spending_waits(context),
        lambda: check_mission_evidence(context), lambda: check_council_budget(context),
        lambda: check_backup(context, home),
    ]
    ids = ["C01-T01", "C02-T04", "C03-T02", "C03-T05", "C04-T03", "C04-T04", "C04-T05", "C07-T04", "C13-T05"]
    results = []
    for test_id, check in zip(ids, checks):
        try:
            results.append(check())
        except Exception as exc:  # noqa: BLE001 - a check that can't run is reported, never hidden
            results.append({"id": test_id, "status": "error", "seen": f"{type(exc).__name__}: {exc}",
                            "trace": traceback.format_exc()[-1500:]})
    for r in results:
        print(f"{r['id']}  {r['status']}  {r['seen']}")
    RESULTS.parent.mkdir(parents=True, exist_ok=True)
    RESULTS.write_text(json.dumps(results, indent=2, ensure_ascii=False), encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
