"""
tests/test_mixed_day_sweep_three_hundred_and_fifty_eight.py — mixed day sweep 358, New Year's.

What it is: the fixes from putting the turn of the year through whole turns. What it does: checks that his goals "for
next year" (or a year named) are read as "what are my goals", and starting seeds "for spring" or "indoors" as "when
should I start seeds" (each went to the model), while goals for something else stay as said. How: reshaped and the
route list.
"""

from core import assistant_turn


def _routes(said: str) -> list:
    """The tools whose routes take these words."""
    return [n for n, p, *_ in assistant_turn._OWN_TOOLS if p.search(said)]


def test_goals_for_next_year_are_his_goals():
    for said in ("what are my goals for next year", "what are my goals for 2027?", "What are my goals for this year"):
        assert assistant_turn.reshaped(said) == "what are my goals", said
    assert "show_my_why" in _routes("what are my goals")
    assert assistant_turn.reshaped("what are my goals for the garden") == "what are my goals for the garden"


def test_seeds_for_spring_are_when_to_start_seeds():
    for said in ("when should I start seeds for spring", "when should I start seeds indoors"):
        assert assistant_turn.reshaped(said) == "when should I start seeds", said
    assert "seed_starting" in _routes("when should I start seeds")
