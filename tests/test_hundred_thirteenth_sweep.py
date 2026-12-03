"""
tests.test_hundred_thirteenth_sweep
=====================================

More of what he tells MIA as he goes (a whole-turn sweep, 2026-12-03): "worked 3 hours on the garage rewire today"
(no "I"), "I owe Mike $200" and "the freezer is at 15 degrees" went to the model. Now the hours are logged on his
project as before, a debt to a person said with a name and an amount goes to add_debt, and a freezer's temperature
said gets its safe range and what to do, all in code (core/assistant_turn).
"""

from __future__ import annotations

from types import SimpleNamespace as E

from core import assistant_turn


class _Actions:
    """A stand-in registry with add_debt: keeps each call."""

    _actions = {"add_debt": 1}

    def __init__(self):
        """No calls yet."""
        self.calls = []

    def execute(self, context, name, arguments):
        """Keeps the call."""
        self.calls.append((name, arguments))
        return "kept"


def _told(words):
    """_told_reply's answer and the call it made, if any (with a Chase Freedom debt already tracked)."""
    actions = _Actions()
    budget = E(all_debts=lambda: [E(name="Chase Freedom")])  # one debt he already tracks
    said = assistant_turn._told_reply(E(assistant_actions=actions, budget=budget), words)
    return said, (actions.calls[-1] if actions.calls else None)


def test_a_debt_to_a_person():
    """A name with a capital and an amount: add_debt; "I owe you one" or a name with no amount never."""
    assert _told("I owe Mike $200")[1] == ("add_debt", {"name": "Mike", "balance": 200.0, "debt_type": "Other"})
    assert _told("I owe the IRS $500")[1][1]["name"] == "IRS"
    assert _told("we owe Dave Smith $1,200 for hay")[1][1] == {"name": "Dave Smith", "balance": 1200.0,
                                                               "debt_type": "Other"}
    for words in ("I owe you one", "I owe Mike", "Mike owes me $200", "how much do I owe?"):
        assert _told(words)[1] is None, words


def test_the_freezers_temperature():
    """0 F or colder is right; up to 10 a little warm; above it too warm, with what to keep and what goes."""
    assert _told("the freezer is at 0 degrees")[0] == (
        "0 F is right: a freezer keeps food safe indefinitely at 0 F or colder.")
    assert _told("the freezer is at 5 degrees")[0].startswith("5 F is a little warm")
    hot = _told("the freezer is at 15 degrees")[0]
    assert hot.startswith("15 F is too warm for a freezer") and "40 F or below can be refrozen" in hot
    assert _told("how cold should the freezer be?")[0] is None


def test_hours_said_without_i(monkeypatch):
    """"Worked 3 hours on the garage rewire today" reaches the project's hours like "I worked ..." does."""
    found = [p.match("worked 3 hours on the garage rewire today") for p in assistant_turn._TIME_ON]
    assert any(m and m.group("p") == "the garage rewire" for m in found)


def test_what_the_review_found():
    """A debt he already tracks is never added again; Celsius is read as Celsius; a sentence about more than the
    freezer is the model's."""
    assert _told("I owe Chase Freedom $4200")[1] is None
    assert _told("the freezer is at 0 degrees Celsius")[0].startswith("0 C (32 F) is too warm for a freezer")
    assert _told("the freezer is at -18 degrees C")[0].startswith("-18 C (0 F) is right")
    assert _told("the freezer is at 5 degrees but the fridge is at 50")[0] is None
