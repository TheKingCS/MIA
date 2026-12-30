"""
tests/test_mixed_day_sweep_five_hundred_and_twenty_eight.py — mixed day sweep 528, garden planning.

What it is: the fixes from putting a day of garden planning questions through whole turns. What it does: checks that
starting a garden and the pH tomatoes like reach core/crop_growing's new rows (the first ends by offering the
gardening course, never starting it), keeping weeds out and companion plants its older rows, and adding lime
core/land_rules' older lime row; a pool's pH and a garden tractor stay out. How: the route list, grow_rule and
land_rule.
"""

from core import assistant_turn, crop_growing, land_rules


def _routes(said: str) -> list:
    """The tools whose routes take these words."""
    return [n for n, p, *_ in assistant_turn._OWN_TOOLS if p.search(said)]


def test_garden_planning_questions_reach_their_rows():
    for said, start in (("how do I start a garden next spring", "Starting a garden"),
                        ("what is the ph for tomatoes", "Soil pH for the garden"),
                        ("how do I keep weeds out of the garden", "Keeping weeds down"),
                        ("what are companion plants", "Good neighbors in the garden")):
        assert "grow_rule" in _routes(said), said
        assert crop_growing.grow_rule(None, said).startswith(start), said
    assert "teach me gardening" in crop_growing.grow_rule(None, "how do I start a garden")
    assert "land_rule" in _routes("how do I add lime to the garden")
    assert land_rules.land_rule(None, "how do I add lime to the garden").startswith("Lime by a soil test")


def test_a_pool_and_a_garden_tractor_are_not_these_rows():
    for said in ("what ph should the pool be", "how do I start a garden tractor"):
        assert not (crop_growing.grow_rule(None, said) or "").startswith(("Soil pH", "Starting a garden")), said
