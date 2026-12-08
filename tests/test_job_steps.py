"""
tests.test_job_steps
======================

A job of several steps shown as a checklist in Talk (core/job_steps.py, DEC-0305 H5): each change in one reply is a
step said in her own first sentence, marked done, waiting for his yes (a card went up) or failed (the registry's
own words); one change is no checklist; her orb says "Step 2 of 3" while each runs; and a real turn with two changes
carries both steps out to Talk.
"""

from __future__ import annotations

from types import SimpleNamespace

from core import job_steps as j
from core import orb_state
from core.assistant_turn import run_assistant_turn
from core.llm_manager import ChatReply, ToolCall
from tests.test_passing_mentions import ctx  # noqa: F401 - the fixture: her stores on temporary files


def test_each_step_is_her_first_sentence_without_the_undo_hint():
    """The checklist says what she said, shortened to its first sentence; the undo hint is left off."""
    assert j.first_sentence('Moved a.pdf to Receipts. Say "undo that" to put it back.') == "Moved a.pdf to Receipts."
    assert j.first_sentence("Noted on Riding Mower: New battery") == "Noted on Riding Mower: New battery"
    assert j.first_sentence("x" * 300).endswith("…") and len(j.first_sentence("x" * 300)) == 140


def test_a_step_is_failed_by_the_registry_s_words_waiting_when_a_card_went_up_else_done():
    """Broke or wasn't run: failed; a new card: waiting; otherwise done."""
    assert j.status_of("Something on my side broke while I was doing that, sorry.", 0, 0) == j.FAILED
    assert j.status_of("I got that mixed up on my end. Could you say it another way?", 0, 1) == j.FAILED
    assert j.status_of("The Trash is on a card for your yes.", 1, 2) == j.WAITING
    assert j.status_of("Moved it.", 2, 2) == j.DONE
    assert j.step("move_file", "Moved it.", 0, 0) == {"tool": "move_file", "words": "Moved it.", "status": "done"}


def test_one_change_is_no_checklist_and_the_summary_counts_each_kind():
    """A single step stays just her reply; two or more are listed and counted in words."""
    one = [j.step("a", "Done.", 0, 0)]
    assert j.checklist(one) == [] and j.summary(one) is None
    steps = one + [j.step("b", "On a card.", 0, 1), j.step("c", "Something on my side broke.", 1, 1)]
    assert j.checklist(steps) == steps
    assert j.summary(steps) == "3 steps: 1 done, 1 waiting for your yes, 1 didn't work"


def test_her_orb_says_which_step_of_how_many_is_running():
    """The orb's words while a step runs."""
    assert j.running_words(2, 3, "move_file") == "Step 2 of 3: move file"


def test_without_an_action_center_no_cards_are_counted():
    """No ActionCenter, or one that can't say: nothing is waiting."""
    assert j.pending_count(SimpleNamespace()) == 0
    broken = SimpleNamespace(actions=SimpleNamespace(pending=lambda who: 1 / 0), config=None)
    assert j.pending_count(broken) == 0


def test_a_turn_with_two_changes_carries_both_steps_and_shows_each_on_the_orb_as_it_runs(ctx):  # noqa: F811
    """The model asks for two changes: both run, each is a done step in the turn's checklist, and while each ran
    her orb said which step it was."""
    seen = []
    original = ctx.assistant_actions.execute

    def watched(context, name, arguments):
        """Notes what her orb said while the tool ran."""
        seen.append(orb_state.detail())
        return original(context, name, arguments)
    ctx.assistant_actions.execute = watched
    ctx.llm = SimpleNamespace(chat_with_tools=lambda m, t: ChatReply(content="", tool_calls=[
        ToolCall(name="mark_bill_paid", arguments={"name": "Electric"}),
        ToolCall(name="add_asset_note", arguments={"asset_name": "Riding Mower", "note": "New battery"})]))
    turn = run_assistant_turn(ctx, ctx.conversations.create_conversation(),
                              "I paid the electric bill, and put a note on the mower that it got a new battery")
    assert [s["tool"] for s in turn.steps] == ["mark_bill_paid", "add_asset_note"]
    assert all(s["status"] == "done" for s in turn.steps)
    assert turn.steps[0]["words"].startswith("Marked 'Electric' paid")
    assert seen == ["Step 1 of 2: mark bill paid", "Step 2 of 2: add asset note"]
    assert orb_state.detail() == ""
