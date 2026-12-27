"""
tests/test_mixed_day_sweep_four_hundred_and_sixty_two.py — mixed day sweep 462, ice and snow.

What it is: the fixes from putting a day of ice and snow around the place through whole turns. What it does: checks
that ice on the steps and winter hoses reach the answers no route reached, ice melt that won't hurt the dog and a gate
frozen shut core/offgrid_rules' widened rows, a frozen lock core/truck_facts' answer, sand on ice sweep 424's row
(widened), and shoveling the deck and icicles new WINTER_HOUSE rows; icicle lights and sanding the deck stay off them. How: the route list,
house_fixes.house_fix, offgrid_rules.offgrid_rule and truck_facts.truck_rule.
"""

from core import assistant_turn, house_fixes, offgrid_rules, truck_facts


def _routes(said: str) -> list:
    """The tools whose routes take these words."""
    return [n for n, p, *_ in assistant_turn._OWN_TOOLS if p.search(said)]


def test_ice_and_snow_at_the_house_reach_their_rows():
    for said, start in (("how do I get rid of ice on the steps", "Keeping ice off the steps"),
                        ("can I use sand on ice", "Salt or sand"),
                        ("should I shovel the deck", "Shoveling a deck"),
                        ("what do I do about icicles", "Icicles")):
        assert "house_fix" in _routes(said), said
        assert house_fixes.house_fix(None, said).startswith(start), said


def test_ice_melt_gates_hoses_and_locks_reach_their_rows():
    for said, start in (("what melts ice without hurting the dog", "Melting ice without rock salt"),
                        ("the gate is frozen shut", "A gate or barn door freezing shut"),
                        ("how do I keep the hose from freezing", "Winterizing garden hoses")):
        assert "offgrid_rule" in _routes(said), said
        assert offgrid_rules.offgrid_rule(None, said).startswith(start), said
    said = "how do I thaw a frozen lock"
    assert "truck_rule" in _routes(said)
    assert truck_facts.truck_rule(said).startswith("A frozen car lock or door")


def test_icicle_lights_and_sanding_the_deck_stay_off_the_new_rows():
    for said in ("icicle lights on the porch", "how do I sand the deck"):
        assert house_fixes.house_fix(None, said) is None, said
