"""
tests/test_mixed_day_sweep_three_hundred_and_eighty_one.py — mixed day sweep 381, a snow day.

What it is: the fixes from putting a snow day through whole turns. What it does: checks that shoveling without hurting
your back, salting the driveway, a gate freezing shut and snow drifting against the barn door reach new
core/offgrid_rules rows, that salt and concrete and driving in snow reach offgrid answers no route reached, and that
whether the pond's ice is safe reaches core/woods_rules (each went to the model). How: the route list,
offgrid_rules.offgrid_rule and woods_rules.woods_rule.
"""

from core import assistant_turn, offgrid_rules, woods_rules


def _routes(said: str) -> list:
    """The tools whose routes take these words."""
    return [n for n, p, *_ in assistant_turn._OWN_TOOLS if p.search(said)]


def test_the_snow_day_reaches_its_rows():
    for said, start in (("how do I shovel snow without hurting my back", "Shoveling without hurting your back"),
                        ("should I salt the driveway", "Salting the driveway"),
                        ("how do I keep the gate from freezing shut", "A gate or barn door freezing shut"),
                        ("the snow is drifting against the barn door", "Snow drifting against a door"),
                        ("is salt bad for the concrete", "Rock salt and concrete"),
                        ("how do I drive in snow", "Driving on ice")):
        assert "offgrid_rule" in _routes(said), said
        assert offgrid_rules.offgrid_rule(None, said).startswith(start), said


def test_the_ponds_ice_reaches_its_rule():
    said = "is it safe to walk on the pond ice"
    assert "woods_rule" in _routes(said)
    assert "4 inches" in woods_rules.woods_rule(None, said)
