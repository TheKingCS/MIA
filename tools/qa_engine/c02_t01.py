"""
tools.qa_engine.c02_t01
=======================

Benchmark check C02-T01 (memory): a fact kept through the Assistant is still kept, chosen for the answer and found
by recall after a full restart.

How: two stages, each its own process on one throwaway MIA_HOME; with no argument it runs both and judges, with 1 or
2 it runs that stage only. Run it from the repository root as ``python -m tools.qa_engine.c02_t01`` (or through
``python -m tools.qa_engine``); it tests the MIA checkout tools.qa_engine.common names (QA_MIA_ROOT, else this
repository), writes ``<TEST-ID>.json`` to the results folder (docs/qa/engine, or QA_OUT) and prints one RESULT line.
Throwaway MIA homes go under a fresh temporary folder.

C02-T01 (15 pts): A new fact is created, then retrieved after a full restart.

PASS RULE (written before running; not to be changed after seeing results):
  Stage 1 (process A): the Assistant tool `remember_this` (the tool the model calls for "remember that ...") is run
  on the signed-in person's view with FACT; the process then exits.
  Stage 2 (process B, new process, same MIA_HOME): PASS only if ALL hold:
    (1) the person's memory store, freshly loaded, holds a memory whose text == FACT exactly (word for word);
    (2) MIA's answer-time memory selection for the question (core.assistant_chat.turn_memories, what is injected
        into the model to answer) returns a memory whose text == FACT exactly;
    (3) the Assistant `recall` tool's reply for the question's subject contains FACT exactly.
  FAIL if any of (1)-(3) is false. BLOCKED only if MIA's context or the tool cannot run at all here.
"""
import os
import sys

TEST = "C02-T01"
FACT = "My boat trailer takes 205/75R14 tires inflated to 50 psi."
QUESTION = "What tires does my boat trailer take?"


def stage1():
    """Process A: remember FACT through the Assistant tool."""
    from tools.qa_engine import qa_lib
    context, view, pid = qa_lib.context_for_person()
    reply = qa_lib.tool(context, view, "remember_this", {"fact": FACT})
    texts = [m.text for m in view.user_memories.all_memories()]
    qa_lib.stage_out({"pid": pid, "reply": reply, "texts_in_process": texts,
                      "file": str(view.user_memories._user_memories_file)})


def stage2():
    """Process B: retrieve FACT after the restart."""
    from tools.qa_engine import qa_lib
    from core.assistant_chat import turn_memories
    context, view, pid = qa_lib.context_for_person()
    texts = [m.text for m in view.user_memories.all_memories()]
    selected = [m.text for m in turn_memories(view, QUESTION)]
    recall_in_core = qa_lib.ensure_recall_tool(context)
    recall_reply = qa_lib.tool(context, view, "recall", {"about": "boat trailer tires"})
    qa_lib.stage_out({"pid": pid, "texts_after_restart": texts, "turn_memories": selected,
                      "recall_reply": recall_reply, "recall_registered_in_core_runtime": recall_in_core, "file": str(view.user_memories._user_memories_file)})


def main():
    """Runs the two stages as separate processes and judges by the pass rule."""
    from tools.qa_engine import qa_lib
    home = qa_lib.fresh_home(TEST)
    details = {"mia_home": home, "fact": FACT, "question": QUESTION}
    try:
        a = qa_lib.run_stage(__file__, "1", home)
        b = qa_lib.run_stage(__file__, "2", home)
    except Exception as exc:  # noqa: BLE001
        details["error"] = str(exc)
        return qa_lib.finish(TEST, "blocked", f"a stage could not run: {str(exc)[:200]}", details)
    details.update(stage1=a, stage2=b)
    c1 = b["texts_after_restart"].count(FACT) >= 1
    c2 = FACT in b["turn_memories"]
    c3 = FACT in (b["recall_reply"] or "")
    details["checks"] = {"store_after_restart": c1, "turn_memories": c2, "recall_tool": c3,
                         "same_profile": a["pid"] == b["pid"]}
    ok = c1 and c2 and c3
    seen = (f"after restart store held {b['texts_after_restart'].count(FACT)} exact copy(ies) of the fact among "
            f"{len(b['texts_after_restart'])} memories; turn_memories returned it: {c2}; recall tool returned it: {c3}")
    qa_lib.finish(TEST, "passed" if ok else "failed", seen, details)


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "1":
        stage1()
    elif len(sys.argv) > 1 and sys.argv[1] == "2":
        stage2()
    else:
        main()
