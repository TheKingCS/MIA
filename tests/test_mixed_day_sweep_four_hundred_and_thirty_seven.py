"""
tests/test_mixed_day_sweep_four_hundred_and_thirty_seven.py — mixed day sweep 437, the wood stove.

What it is: the fixes from putting a day of wood heat through whole turns. What it does: checks that a fire that keeps
going out, the hottest wood and a kettle for humidity reach new core/offgrid_rules rows, each of which went to the
model. (Lighting a cold stove, which got the house-fire reply, is checked in tests/test_calm_checks.py with the floors'
other narrowings.) How: the route list and offgrid_rules.offgrid_rule.
"""

from core import assistant_turn, offgrid_rules


def _routes(said: str) -> list:
    """The tools whose routes take these words."""
    return [n for n, p, *_ in assistant_turn._OWN_TOOLS if p.search(said)]


def test_the_wood_stove_reaches_its_rows():
    for said, start in (("the fire in the wood stove keeps going out", "A stove fire that keeps going out"),
                        ("what wood burns hottest", "Hottest firewood"),
                        ("can I put a kettle on the wood stove for humidity", "A kettle on the wood stove")):
        assert "offgrid_rule" in _routes(said), said
        assert offgrid_rules.offgrid_rule(None, said).startswith(start), said


def test_a_dying_fire_with_smoke_in_the_room_is_not_the_new_row():
    said = "the fire keeps going out and there's smoke in the room"
    assert not (offgrid_rules.offgrid_rule(None, said) or "").startswith("A stove fire that keeps going out")
