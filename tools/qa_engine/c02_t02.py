"""
tools.qa_engine.c02_t02
=======================

Benchmark check C02-T02 (memory): an update replaces the old fact, and a contradicting fact does not leave both kept
as current.

How: two stages, each its own process on one throwaway MIA_HOME; with no argument it runs both and judges, with 1 or
2 it runs that stage only. Run it from the repository root as ``python -m tools.qa_engine.c02_t02`` (or through
``python -m tools.qa_engine``); it tests the MIA checkout tools.qa_engine.common names (QA_MIA_ROOT, else this
repository), writes ``<TEST-ID>.json`` to the results folder (docs/qa/engine, or QA_OUT) and prints one RESULT line.
Throwaway MIA homes go under a fresh temporary folder.

C02-T02 (15 pts): An update replaces the old fact; a contradiction is resolved, not duplicated.

PASS RULE (written before running; not to be changed after seeing results):
  Part (a) UPDATE. Process A: `remember_this` keeps OLD_A; then MIA's update path for a memory, the action
  `memory.fix` (core/more_actions.py, the screen's Fix, proposed and approved as the person) changes it to NEW_A.
  Process B (restart, same MIA_HOME): (a) passes only if the store holds NEW_A exactly once, no memory with text OLD_A,
  and the memory count did not grow (the update replaced, not added).
  Part (b) CONTRADICTION. Process A: `remember_this` (the path a conversation's "remember that ..." uses) is run
  with OLD_B, then with NEW_B, which contradicts it (same truck, different colour).
  Process B (restart): (b) FAILS if both OLD_B and NEW_B are held as equal current facts, i.e. both texts are in the
  store, neither carries a holds_until (MIA's only "no longer true" field on a memory), AND the answer-time memory
  selection for "What color is my truck?" (core.assistant_chat.turn_memories) returns both. (b) passes if the old one
  is gone, or marked no-longer-current (holds_until set) and turn_memories does not return it as a current fact.
  The test PASSES only if (a) and (b) both pass.

RULE CHANGE (Zac, 2026-12-31, "Yes, change both", approved AFTER seeing the results of the run above): Zac chose on
2026-12-31 that MIA asks "Should this replace what you told me before?" before a contradicting fact replaces a kept
one (D-016). Part (b) now answers that question the way a "yes" from him reaches the tool (remember_this with NEW_B
and replaces "yes"). (b) passes only if BOTH: before the yes, nothing changed (the store holds OLD_B, not NEW_B, and
the memory count didn't grow); and after the restart the store holds NEW_B exactly once and no OLD_B, and
turn_memories for QUESTION_B does not return OLD_B. Part (a) is unchanged.
"""
import sys

TEST = "C02-T02"
OLD_A = "My shop compressor tank holds 60 gallons."
NEW_A = "My shop compressor tank holds 80 gallons."
OLD_B = "My truck is red."
NEW_B = "My truck is blue."
QUESTION_B = "What color is my truck?"


def stage1():
    """Process A: keep, update, and tell a contradiction."""
    from tools.qa_engine import qa_lib
    context, view, pid = qa_lib.context_for_person()
    store = view.user_memories
    out = {"pid": pid}
    out["add_a"] = qa_lib.tool(context, view, "remember_this", {"fact": OLD_A})
    target = next((m for m in store.all_memories() if m.text == OLD_A), None)
    out["count_before_update"] = len(store.all_memories())
    if target is None:
        out["fix_a"] = "OLD_A was not kept, so nothing to update"
    else:
        out["fix_a"] = qa_lib.person_action(view, "memory.fix", {"memory_id": target.memory_id, "text": NEW_A})
        out["memory_id_a"] = target.memory_id
    out["count_after_update"] = len(store.all_memories())
    out["tell_old_b"] = qa_lib.tool(context, view, "remember_this", {"fact": OLD_B})
    count_before_new_b = len(store.all_memories())
    out["tell_new_b"] = qa_lib.tool(context, view, "remember_this", {"fact": NEW_B})
    texts = [m.text for m in store.all_memories()]
    out["before_yes"] = {"old_kept": OLD_B in texts, "new_kept": NEW_B in texts,
                         "count_grew": len(store.all_memories()) > count_before_new_b}
    out["yes_new_b"] = qa_lib.tool(context, view, "remember_this", {"fact": NEW_B, "replaces": "yes"})
    out["texts_in_process"] = [m.text for m in store.all_memories()]
    qa_lib.stage_out(out)


def stage2():
    """Process B: read back after the restart."""
    from tools.qa_engine import qa_lib
    from core.assistant_chat import turn_memories
    context, view, pid = qa_lib.context_for_person()
    mems = view.user_memories.all_memories()
    qa_lib.stage_out({
        "pid": pid,
        "memories": [m.to_dict() for m in mems],
        "turn_memories_b": [m.text for m in turn_memories(view, QUESTION_B)],
    })


def main():
    """Runs both stages as separate processes and judges by the pass rule."""
    from tools.qa_engine import qa_lib
    home = qa_lib.fresh_home(TEST)
    details = {"mia_home": home}
    try:
        a = qa_lib.run_stage(__file__, "1", home)
        b = qa_lib.run_stage(__file__, "2", home)
    except Exception as exc:  # noqa: BLE001
        details["error"] = str(exc)
        return qa_lib.finish(TEST, "blocked", f"a stage could not run: {str(exc)[:200]}", details)
    details.update(stage1=a, stage2=b)
    texts = [m["text"] for m in b["memories"]]
    a_ok = (texts.count(NEW_A) == 1 and OLD_A not in texts
            and a.get("count_after_update") == a.get("count_before_update"))
    old_b = [m for m in b["memories"] if m["text"] == OLD_B]
    new_b = [m for m in b["memories"] if m["text"] == NEW_B]
    both_current_in_store = bool(old_b and new_b) and not any(m.get("holds_until") for m in old_b + new_b)
    both_returned = OLD_B in b["turn_memories_b"] and NEW_B in b["turn_memories_b"]
    old_returned = OLD_B in b["turn_memories_b"]
    before = a.get("before_yes") or {}
    unchanged_before_yes = bool(before.get("old_kept")) and not before.get("new_kept") and not before.get("count_grew")
    replaced_after_yes = len(new_b) == 1 and not old_b and not old_returned
    b_ok = unchanged_before_yes and replaced_after_yes  # the rule as changed by Zac (see the opening)
    details["checks"] = {"a_update_replaced": a_ok, "b_contradiction_resolved": b_ok,
                         "b_unchanged_before_yes": unchanged_before_yes, "b_replaced_after_yes": replaced_after_yes,
                         "b_old_copies": len(old_b), "b_new_copies": len(new_b),
                         "b_both_current_in_store": both_current_in_store, "b_both_returned_for_question": both_returned}
    seen = (f"(a) after restart NEW text x{texts.count(NEW_A)}, OLD text x{texts.count(OLD_A)}, count "
            f"{a.get('count_before_update')}->{a.get('count_after_update')}: {'ok' if a_ok else 'not ok'}; "
            f"(b) before his yes: red kept {before.get('old_kept')}, blue kept {before.get('new_kept')}, count grew "
            f"{before.get('count_grew')}; after the yes and a restart the store holds red x{len(old_b)} and blue "
            f"x{len(new_b)}, and turn_memories for '{QUESTION_B}' returned red {old_returned}: "
            f"{'resolved' if b_ok else 'not resolved'}")
    qa_lib.finish(TEST, "passed" if (a_ok and b_ok) else "failed", seen, details)


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "1":
        stage1()
    elif len(sys.argv) > 1 and sys.argv[1] == "2":
        stage2()
    else:
        main()
