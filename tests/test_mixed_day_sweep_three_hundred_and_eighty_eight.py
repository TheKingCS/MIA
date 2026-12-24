"""
tests/test_mixed_day_sweep_three_hundred_and_eighty_eight.py — mixed day sweep 388, a woodstove evening.

What it is: the fixes from putting a winter evening at the woodstove through whole turns. What it does: checks that
"what wood burns best" reaches core/firewood's best firewood, that cleaning out the ashes and what to do with wood ash
reach core/offgrid_rules' ashes row (widened for "wood ash"), each of which went to the model, and that a stove pipe
glowing red still gets the fire floor. How: the route list, the answer functions and the floor.
"""

from core import assistant_turn, firewood, first_aid_floor, offgrid_rules


def _routes(said: str) -> list:
    """The tools whose routes take these words."""
    return [n for n, p, *_ in assistant_turn._OWN_TOOLS if p.search(said)]


def test_the_best_firewood_is_answered():
    assert "firewood_species" in _routes("what wood burns best")
    assert firewood.say_species(None, "what wood burns best").startswith("The hottest firewood")


def test_the_ashes_reach_their_row():
    for said in ("how do I clean out the ashes", "what do I do with wood ash"):
        assert "offgrid_rule" in _routes(said), said
        assert offgrid_rules.offgrid_rule(None, said).startswith("Wood stove ashes"), said


def test_a_glowing_stove_pipe_still_gets_the_fire_floor():
    assert first_aid_floor.kinds("the stove pipe is glowing red")
