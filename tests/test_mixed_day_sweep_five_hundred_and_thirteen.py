"""
tests/test_mixed_day_sweep_five_hundred_and_thirteen.py — mixed day sweep 513, plumbing and food storage.

What it is: the fixes from putting a day of plumbing questions (all 14 already in code) and food storage questions
(13 of 14) through whole turns. What it does: checks that "the onions are going soft" reaches core/offgrid_rules'
stored-onions row (widened), while onions soft in the garden stay out of it. How: the route list and
offgrid_rules.offgrid_rule.
"""

from core import assistant_turn, offgrid_rules


def _routes(said: str) -> list:
    """The tools whose routes take these words."""
    return [n for n, p, *_ in assistant_turn._OWN_TOOLS if p.search(said)]


def test_soft_onions_reach_the_stored_onions_row():
    said = "the onions are going soft"
    assert _routes(said)[0] == "offgrid_rule"
    assert offgrid_rules.offgrid_rule(None, said).startswith("Storing onions over winter")


def test_onions_soft_in_the_garden_are_not_the_storage_row():
    assert not (offgrid_rules.offgrid_rule(None, "the onions are soft in the garden") or "").startswith("Storing onions")
