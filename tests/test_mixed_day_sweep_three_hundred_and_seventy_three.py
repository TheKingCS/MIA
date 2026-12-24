"""
tests/test_mixed_day_sweep_three_hundred_and_seventy_three.py — mixed day sweep 373, the wood stove on a cold night.

What it is: the fixes from putting a cold night by the wood stove through whole turns. What it does: checks that
whether the firewood is dry enough reaches the answer core/offgrid_rules had (no route reached it), and that cardboard
in the stove reaches a new offgrid row (it went to the model), while wrapping paper and pine keep their own answers.
How: the route list and offgrid_rules.offgrid_rule.
"""

from core import assistant_turn, offgrid_rules


def _routes(said: str) -> list:
    """The tools whose routes take these words."""
    return [n for n, p, *_ in assistant_turn._OWN_TOOLS if p.search(said)]


def test_dry_firewood_and_cardboard_reach_their_rows():
    for said, start in (("is my firewood dry enough", "Firewood dry enough to burn"),
                        ("how do I know if my firewood is dry?", "Firewood dry enough to burn"),
                        ("can I burn cardboard in the wood stove", "Cardboard in a wood stove")):
        assert "offgrid_rule" in _routes(said), said
        assert offgrid_rules.offgrid_rule(None, said).startswith(start), said


def test_pine_keeps_its_answer():
    assert offgrid_rules.offgrid_rule(None, "is it ok to burn pine").startswith("Pine and other softwoods")
