"""
tests/test_mixed_day_sweep_four_hundred_and_twenty_four.py — mixed day sweep 424, ice and snow around the place.

What it is: the fixes from putting ice and snow through whole turns. What it does: checks that ice on the steps, a
driveway kept from icing (the icy-steps row, widened), sand or salt and wood ash on ice (the salt-or-sand row,
widened) reach core/house_fixes, and that raking a roof and ice dams reach core/offgrid_rules, each an answer no route
reached, so each went to the model. How: the route list, house_fixes.house_fix and offgrid_rules.offgrid_rule.
"""

from core import assistant_turn, house_fixes, offgrid_rules


def _routes(said: str) -> list:
    """The tools whose routes take these words."""
    return [n for n, p, *_ in assistant_turn._OWN_TOOLS if p.search(said)]


def test_ice_on_the_steps_and_drive_reaches_the_house_rows():
    for said, start in (("how do I get ice off my steps", "Keeping ice off the steps"),
                        ("how do I keep my driveway from icing", "Keeping ice off the steps"),
                        ("is sand or salt better for ice", "Salt or sand"),
                        ("can I use wood ashes on ice", "Salt or sand")):
        assert "house_fix" in _routes(said), said
        assert house_fixes.house_fix(None, said).startswith(start), said


def test_snow_on_the_roof_reaches_the_offgrid_rows():
    for said, start in (("should I rake snow off my roof", "Getting snow off a roof"),
                        ("what are ice dams", "Ice dams come from heat leaking")):
        assert "offgrid_rule" in _routes(said), said
        assert offgrid_rules.offgrid_rule(None, said).startswith(start), said
