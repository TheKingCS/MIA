"""
tests.test_hundred_thirty_fourth_sweep
========================================

"What should I learn next?" went to the model (a whole-turn sweep, 2026-12-03). Now core/paths.learn_next says each
started path's next step, or with none started the self-reliance and money programs, his own records' first (his
flock's chickens, his debts' money basics), and how to start one. "What should I work on today?" stays the day's.
Its review: "did the dishes" is a statement again, an outlet by a sink is a dead outlet, practising today is the
day's.
"""

from __future__ import annotations

from types import SimpleNamespace as E

from core import assistant_turn, paths


def test_the_learning_question_only():
    """Learning, studying or practising next is this; working on today is the day's plan."""
    for said in ("what should I learn next?", "what should I study next", "what's my next skill to learn?"):
        assert assistant_turn._LEARN_NEXT.match(said), said
    assert not assistant_turn._LEARN_NEXT.match("what should I work on today?")


def test_none_started_suggests_by_his_records():
    """Debts put money basics first, a flock the chickens; the rest by the self-reliance order."""
    context = E(paths=E(started=lambda: []), flock=E(flocks=[E(name="Layers")]),
                budget=E(all_debts=lambda: [E(balance=4200)]))
    said = paths.learn_next(context)
    assert said.startswith("You haven't started a learning path yet. For self-reliance and making money, these fit "
                           "first: Money basics, Backyard chickens, Off-grid water and power and Food preservation.")
    assert paths.learn_next(E()) is None


def test_the_fifteenth_reviews_cases():
    """"did the dishes" is a statement again; "did the chickens get fed" stays a question; an outlet by a sink is a
    dead outlet; practising today is the day's (a fresh review of 23b11461 and a5f0bce1)."""
    from core import did_it, house_fixes

    assert did_it.activities("did the dishes and swept the floor") == (["did the dishes", "swept the floor"], True)
    assert did_it.activities("Did the laundry") == (["did the laundry"], True)
    assert did_it.activities("did the chickens get fed") == ([], False)
    assert house_fixes.house_fix(None, "the outlet by the kitchen sink isn't working").startswith(
        "An outlet with no power")
    assert house_fixes.house_fix(None, "my sink plug isn't working") is None
    assert not assistant_turn._LEARN_NEXT.match("what should I practice today?")
    assert assistant_turn._LEARN_NEXT.match("what should I practice next?")
