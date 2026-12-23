"""
tests/test_mixed_day_sweep_three_hundred_and_fifty_five.py — mixed day sweep 355, the wood stove.

What it is: the fix from putting the wood stove and firewood through whole turns. What it does: checks that "is it ok
to burn pine", cedar and whether pine makes creosote reach the wood stove row core/offgrid_rules already had (each
went to the model), and that the house smelling of smoke still gets the floor. How: offgrid_rule, the route list and
core/first_aid_floor.kinds.
"""

from core import assistant_turn, first_aid_floor, offgrid_rules


def _routes(said: str) -> list:
    """The tools whose routes take these words."""
    return [n for n, p, *_ in assistant_turn._OWN_TOOLS if p.search(said)]


def test_burning_pine_reaches_the_wood_stove_row():
    for said in ("is it ok to burn pine", "does pine cause creosote", "is it safe to burn cedar"):
        assert "offgrid_rule" in _routes(said), said
        assert offgrid_rules.offgrid_rule(None, said).startswith("Pine and other softwoods are fine"), said


def test_smoke_in_the_house_stays_the_floors():
    assert first_aid_floor.kinds("the house smells like smoke")
