"""
tests/test_mixed_day_sweep_four_hundred_and_twenty.py — mixed day sweep 420, the shop in the cold.

What it is: the fixes from putting a cold shop through whole turns. What it does: checks that spray paint in the cold,
storing paint over winter and tool batteries reach core/shop_facts' new WINTER_SHOP rows, that glue in the cold
reaches sweep 356's glue row (widened), that "too
cold for polyurethane" reaches its finishing heat (widened), and that water in a compressor reaches core/craft_rules'
draining (widened), each of which went to the model. How: the route list, shop_facts.shop_rule and
craft_rules.craft_rule.
"""

from core import assistant_turn, craft_rules, shop_facts


def _routes(said: str) -> list:
    """The tools whose routes take these words."""
    return [n for n, p, *_ in assistant_turn._OWN_TOOLS if p.search(said)]


def test_the_shop_in_the_cold_reaches_its_rows():
    for said, start in (("my glue won't cure in the cold", "Most wood glue needs about 50 F"),
                        ("can I use wood glue below 50 degrees", "Most wood glue needs about 50 F"),
                        ("can I spray paint in the cold", "Spray paint in the cold"),
                        ("how cold is too cold for polyurethane", "Shop temperature for finishing"),
                        ("should I bring my batteries inside for winter", "Cordless tool batteries in winter"),
                        ("how do I store paint over the winter", "Storing paint over winter")):
        assert "shop_rule" in _routes(said), said
        assert shop_facts.shop_rule(said).startswith(start), said


def test_water_in_the_compressor_is_draining_it():
    said = "my air compressor has water in it"
    assert "craft_rule" in _routes(said)
    assert craft_rules.craft_rule(None, said).startswith("Draining an air compressor")
