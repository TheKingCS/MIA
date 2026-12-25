"""
tests/test_mixed_day_sweep_four_hundred_and_two.py — mixed day sweep 402, the wood shop in winter.

What it is: the fixes from putting a winter day in the wood shop through whole turns. What it does: checks that cold
finishing, a cupped board, letting lumber acclimate and keeping the shop warm reach core/shop_facts answers no route
reached (sweep 356's rows, widened), that the shop's temperature for finishing and flattening a board reach its new
WINTER_SHOP rows, each of which went to the model, and that a garage door freezing isn't taken for heating the shop. How: the route list and
shop_facts.shop_rule.
"""

from core import assistant_turn, shop_facts


def _routes(said: str) -> list:
    """The tools whose routes take these words."""
    return [n for n, p, *_ in assistant_turn._OWN_TOOLS if p.search(said)]


def test_the_wood_shop_in_winter_reaches_its_rows():
    for said, start in (("can I apply finish in a cold shop", "Most finishes want"),
                        ("how warm should the shop be for finishing", "Shop temperature for finishing"),
                        ("why is my wood cupping", "A cupped board"),
                        ("how do I flatten a board", "Flattening a board"),
                        ("how long should lumber acclimate", "Wood moved from a cold, damp shop"),
                        ("how do I keep my shop warm", "Heating a shop safely")):
        assert "shop_rule" in _routes(said), said
        assert shop_facts.shop_rule(said).startswith(start), said


def test_a_garage_door_freezing_is_not_heating_the_shop():
    assert not (shop_facts.shop_rule("how do I keep the garage door from freezing") or "").startswith("Heating a shop")
