"""
tests.test_did_that
=====================

"ok I did the first one" right after MIA named things to do (the eighteenth live sweep, 2026-12-01: the model said
"now that you've taken care of the electric bill" and marked nothing) is the bill or task her reply named, marked
through its own tool (core/assistant_turn._did_that_reply). Placeholder names only (DEC-0002).
"""

from __future__ import annotations

from types import SimpleNamespace as E

from core import assistant_turn


def _context(ran):
    """A bill (Electric) and an open task (Clean the coop), and a tool runner that records what it ran."""
    return E(budget=E(all_bills=lambda: [E(name="Electric")]),
             tasks=E(all_tasks=lambda: [E(title="Clean the coop", done=False)]),
             assistant_actions=E(_actions={"mark_bill_paid": 1, "mark_task_done": 1},
                                 execute=lambda c, name, args: ran.append((name, args)) or f"ran {name}"))


def _said(reply):
    """A conversation whose last reply from MIA is `reply`."""
    return E(messages=[E(role="user", content="what should I do today?"), E(role="assistant", content=reply)])


def test_the_first_one_named_is_marked_through_its_own_tool():
    ran = []
    reply = "First, pay the overdue electric bill. Then clean the coop."
    assert assistant_turn._did_that_reply(_context(ran), _said(reply), "ok I did the first one") == "ran mark_bill_paid"
    assert ran[-1] == ("mark_bill_paid", {"name": "Electric"})
    assistant_turn._did_that_reply(_context(ran), _said(reply), "I did the second one")
    assert ran[-1] == ("mark_task_done", {"title": "Clean the coop", "done": True})


def test_nothing_named_or_not_about_paying_is_never_marked():
    ran = []
    assert assistant_turn._did_that_reply(_context(ran), _said("Check the electric fence today."), "that's done") is None
    assert assistant_turn._did_that_reply(_context(ran), _said("Nice weather today."), "ok I did it") is None
    reply = "Pay the electric bill and clean the coop."
    assert assistant_turn._did_that_reply(_context(ran), _said(reply), "that's done") is None  # two: which?
    assert ran == []
    assert not assistant_turn._DID_THAT.match("I did the first one I could find in the shed")
