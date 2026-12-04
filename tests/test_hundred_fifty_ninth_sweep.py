"""
tests.test_hundred_fifty_ninth_sweep
======================================

Every task is a mission (DEC-0300, Zac 2026-12-04): "add fix the gate to my list" had nowhere to go. Now a job said
with its verb ("add fix the gate to my list", "put call the vet on my to-do list", "make a mission to clean the coop")
is a mission (add_mission, undoable); "add milk to my list" (groceries?) stays the model's to ask, the shopping list's
own words stay the grocery list's, and "...on my to-do list" is never noted as something he did.
"""

from __future__ import annotations

from types import SimpleNamespace as E

from core import assistant_turn, did_it


def test_a_job_is_a_mission():
    """The job's words, capitalised, as the mission's name; a noun alone never."""
    ran = []
    context = E(assistant_actions=E(_actions={"add_mission": 1}, execute=lambda c, n, a: ran.append((n, a)) or "ok"))
    for said, name in (("add fix the gate to my list", "Fix the gate"),
                       ("put call the vet on my to-do list", "Call the vet"),
                       ("make a mission to clean the coop", "Clean the coop")):
        ran.clear()
        assert assistant_turn._own_tool_reply(context, said) == "ok", said
        assert ran == [("add_mission", {"name": name})], said
    for said in ("add milk to my list", "add eggs to the shopping list"):
        assert not assistant_turn._JOB_ADD.match(said), said


def test_never_noted_as_done():
    """A list request is never a thing he did."""
    assert did_it.activities("put the gate on my to-do list")[0] == []
