"""
tests.test_goods_price
========================

"How do I price my jam?" from his own Workshop recipe (core/goods_price.py, a live sweep 2026-12-01): a jar's cost
from the recipe's priced lines and his time over the jars a batch makes, the price that covers it in person and on
Etsy at his margin, and his own price's real margin; with no recipe, how to save one; and only his goods' words reach
it (never his time, a build, or eggs).
"""

from __future__ import annotations

from types import SimpleNamespace as E

from core import assistant_turn, craft_recipes, goods_price, print_shop


def _jam():
    """A batch recipe of twelve jars."""
    return E(recipe_id="r", name="Strawberry Jam", makes=12, makes_unit="jars", est_hours=3, price=8.0)


def test_a_jar_is_priced_from_his_recipe_and_his_time(monkeypatch):
    monkeypatch.setattr(craft_recipes, "check", lambda recipe, mats, times=1: {"est_material_cost": 27.2,
                                                                                 "unpriced": 0})
    monkeypatch.setattr(print_shop, "_setting",
                        lambda c, k, d=None: 20 if k == "workshop.labor_rate_per_hour" else d)
    context = E(craft_recipes=E(all_recipes=lambda: [_jam()]), materials=None)
    said = goods_price.say(context, "how do I price my jam?")
    assert said.startswith("Strawberry Jam: about $7.27 a jar (ingredients and jars $2.27, your time $5.00). At your "
                           "30% margin that's $10.99 in person or $12.99 on Etsy, after its fees. Your price, $8.00, "
                           "makes 9.1% in person.")


def test_with_no_recipe_she_says_how_to_save_one():
    assert goods_price.say(E(), "how do I price my soap?").startswith("Save it as a recipe in the Workshop")


def test_only_his_goods_words_reach_it():
    def first(words):
        """The first code route these words reach."""
        return next((n for n, p, _w in assistant_turn._OWN_TOOLS if p.search(words)), None)

    assert first("how do I price my jam?") == "price_my_goods"
    assert first("what should I charge for my candles at the farmers market") == "price_my_goods"
    for words in ("what should I charge for my time", "what should I charge for my deck build",
                  "how much should I sell my eggs for at the market", "how do I price my house"):
        assert first(words) is None, words
