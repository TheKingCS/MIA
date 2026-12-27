"""
tests/test_mixed_day_sweep_four_hundred_and_sixty.py — mixed day sweep 460, the wood stove.

What it is: the fix from putting a day at the wood stove through whole turns. What it does: checks that the glass on
the stove's door going black reaches core/offgrid_rules' stove glass row (widened), that a glass stovetop stays off
it, and that a bare "smoke is coming into the room" gets no stove route (it may be a fire). How: the route list and
offgrid_rules.offgrid_rule.
"""

from core import assistant_turn, offgrid_rules


def _routes(said: str) -> list:
    """The tools whose routes take these words."""
    return [n for n, p, *_ in assistant_turn._OWN_TOOLS if p.search(said)]


def test_the_glass_on_the_stove_door_reaches_the_stove_glass_row():
    said = "the glass on my stove door is black"
    assert "offgrid_rule" in _routes(said)
    assert offgrid_rules.offgrid_rule(None, said).startswith("Wood stove glass going black")


def test_a_glass_stovetop_and_bare_smoke_stay_off_the_stove():
    assert not (offgrid_rules.offgrid_rule(None, "the glass stove top is dirty") or "").startswith("Wood stove glass")
    assert "offgrid_rule" not in _routes("smoke is coming into the room")
