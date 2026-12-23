"""
tests/test_mixed_day_sweep_three_hundred_and_fifty_six.py — mixed day sweep 356, the shop in the cold.

What it is: the fixes from putting a cold woodshop through whole turns. What it does: checks that glue in the cold
(more ways of asking), finishing in the cold, a finish that won't dry, wood that cracked after coming inside, how long
wood acclimates, and a cold shop warmed safely reach core/shop_facts (each went to the model), and that motor oil,
house paint and a garage door are never taken for the shop. How: shop_rule and the route list.
"""

from core import assistant_turn, shop_facts


def _routes(said: str) -> list:
    """The tools whose routes take these words."""
    return [n for n, p, *_ in assistant_turn._OWN_TOOLS if p.search(said)]


def test_the_shop_in_the_cold_reaches_its_rows():
    for said, start in (("is it too cold to glue in the shop", "Most wood glue needs about 50 F"),
                        ("how cold is too cold for wood glue", "Most wood glue needs about 50 F"),
                        ("can I apply finish when it's cold", "Most finishes want the wood"),
                        ("the finish won't dry", "A finish that won't dry"),
                        ("the wood cracked after I brought it inside", "Wood moved from a cold, damp shop"),
                        ("how long should wood acclimate in the shop", "Wood moved from a cold, damp shop"),
                        ("my shop is 40 degrees", "Heating a shop safely"),
                        ("how do I heat the shop safely", "Heating a shop safely")):
        assert "shop_rule" in _routes(said), said
        assert shop_facts.shop_rule(said).startswith(start), said


def test_the_new_rows_keep_to_the_shop():
    for said in ("what oil should I use in the truck in winter", "can I paint the house in the cold",
                 "how do I warm up the garage door opener", "is my garage door too cold"):
        assert shop_facts.shop_rule(said) is None, said
