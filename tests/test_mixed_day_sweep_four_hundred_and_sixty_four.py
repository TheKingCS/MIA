"""
tests/test_mixed_day_sweep_four_hundred_and_sixty_four.py — mixed day sweep 464, winter garden planning.

What it is: the fixes from putting a winter day of garden planning through whole turns. What it does: checks that
pruning blueberries, a cover crop and liming reach core/land_rules' answers, planning the layout core/crop_growing's
garden plan (no route reached them), and the garden in winter core/offgrid_rules' put-to-bed row (widened); the
house's garden hose in winter stays off that row. How: the route list, land_rules.land_rule, crop_growing.grow_rule
and offgrid_rules.offgrid_rule.
"""

from core import assistant_turn, crop_growing, land_rules, offgrid_rules


def _routes(said: str) -> list:
    """The tools whose routes take these words."""
    return [n for n, p, *_ in assistant_turn._OWN_TOOLS if p.search(said)]


def test_winter_garden_planning_reaches_its_answers():
    for said, start in (("should I prune my blueberries", "Pruning blueberries"),
                        ("what cover crop should I plant", "Winter cover crops"),
                        ("should I lime my garden", "Lime by a soil test")):
        assert "land_rule" in _routes(said), said
        assert land_rules.land_rule(None, said).startswith(start), said
    said = "how do I plan my garden layout"
    assert "grow_rule" in _routes(said)
    assert crop_growing.grow_rule(None, said).startswith("Planning the garden")
    said = "what do I do with the garden in winter"
    assert "offgrid_rule" in _routes(said)
    assert offgrid_rules.offgrid_rule(None, said).startswith("Putting the garden to bed")


def test_a_garden_hose_in_winter_is_not_the_garden_put_to_bed():
    assert not (offgrid_rules.offgrid_rule(None, "what do I do with the garden hose in winter") or "").startswith(
        "Putting the garden to bed")
