"""
tests.test_hundred_eighth_sweep
=================================

The kitchen, the house and selling online (2026-12-03): a basic loaf, rice on the stove, bone broth, cooked rice kept,
chicken pieces baked (core/kitchen_making), drywall patched and a tub recaulked (core/house_fixes), pricing his 3D
prints (core/print_shop, with a rule of thumb before he has products), what sells on Etsy, its fees and what a shop
makes, and Facebook Marketplace (core/craft_rules) each went to the model; now each is answered in code.
"""

from __future__ import annotations

from types import SimpleNamespace as E

import core.region as region
from core import assistant_turn, craft_rules, house_fixes, kitchen_making, print_shop


def _route(words):
    """The own-tool route his words take, or None."""
    return assistant_turn._own_tool_for(E(), words)


def test_the_kitchens_basics():
    """Each routed to making_food and answered from its row; a whole bird stays cook_time's, soup the model's."""
    for words, start in (("how do I make bread?", "A basic loaf"),
                         ("how long do I bake chicken?", "Baking chicken pieces at 400 F"),
                         ("how long to bake chicken breasts?", "Baking chicken pieces at 400 F"),
                         ("how do I cook rice?", "Rice on the stove"),
                         ("how do I make bone broth?", "Bone broth"),
                         ("how long does cooked rice last in the fridge?", "Cooked rice: cool it within an hour")):
        assert _route(words) == ("making_food", True), words
        assert kitchen_making.making_food(E(), words).startswith(start), words
    assert _route("how long do I bake a whole chicken?") == ("cook_time", True)
    assert _route("how do I make chicken soup?") is None


def test_the_houses_fixes():
    """Drywall said plainly and a tub recaulked reach house_fix; a faucet keeps its own."""
    for words, start in (("how do I patch drywall?", "Patching drywall"),
                         ("how do I caulk a bathtub?", "Recaulking a tub"),
                         ("how do I fix a leaky faucet?", "A dripping faucet")):
        assert _route(words) == ("house_fix", True), words
        assert house_fixes.house_fix(E(), words).startswith(start), words


def test_selling_online(monkeypatch):
    """His prints priced by the print shop (a rule of thumb before products); Etsy and Marketplace by craft rules, Etsy's
    fees in US dollars written as such abroad."""
    for words in ("how much should I charge for my 3d prints?", "how do I price my 3d prints?"):
        assert _route(words) == ("print_shop", True), words
    monkeypatch.setattr(print_shop, "page", lambda context: {"products": []})
    assert print_shop.say(E()).startswith("Pricing a print: its cost")
    for words, start in (("what sells well on etsy?", "What sells on Etsy"),
                         ("how much can I make on Etsy?", "Most Etsy shops are small"),
                         ("what are etsy's fees?", "Most Etsy shops are small"),
                         ("how do I sell on facebook marketplace?", "Selling on Facebook Marketplace")):
        assert _route(words) == ("craft_rule", True), words
        assert craft_rules.craft_rule(E(), words).startswith(start), words
    assert "$0.20 a listing" in craft_rules.craft_rule(E(), "how much can I make on Etsy?")
    monkeypatch.setattr(region, "country_of", lambda context: "GB")
    assert "US$0.20 a listing" in craft_rules.craft_rule(E(), "how much can I make on Etsy?")


def test_what_the_review_found():
    """Dried or air-fried chicken (cooked chicken kept in the fridge has the food storage sweep's answer), a pressure cooker's rice, pickles, pudding and crumbs
    are never the new rows (vegetable broth has its own row since sweep 459, never the bone broth) (a yeastless bread is its own row, never the yeast loaf); rice sat out is the cooked rice's; a quilt keeps its prices on Etsy; his
    own sales never the general rules; mold on caulk is the mold row's; a sagging ceiling never a patch."""
    for words in ("how long do I dehydrate cooked chicken?",
                  "cook chicken for my dog", "chicken wings in the air fryer", "how long to cook rice in a pressure "
                  "cooker?", "how do I make bread and butter pickles?", "how do I make bread pudding?",
                  "how do I make bread crumbs?"):
        assert kitchen_making.making_food(E(), words) is None, words
    # vegetable broth is never the bone broth: since sweep 459 it has its own row
    assert kitchen_making.making_food(E(), "how do I make vegetable broth?").startswith("Vegetable stock")
    # cooked chicken in the fridge has its own answer since the food storage sweep (2026-12-13), never a dehydrator's
    assert kitchen_making.making_food(E(), "how long does cooked chicken last in the fridge?").startswith(
        "Cooked chicken or meat in the fridge")
    # a yeastless bread is never the yeast loaf: since the hundred and forty-sixth sweep it has its own row
    assert kitchen_making.making_food(E(), "how do I make bread without yeast?").startswith("Bread with no yeast")
    assert kitchen_making.making_food(E(), "how long can cooked rice sit out?").startswith("Cooked rice")
    assert craft_rules.craft_rule(E(), "what do quilts sell for on etsy?").startswith("Handmade quilts")
    for words in ("how much did I make on etsy this month?", "is my etsy shop profitable?",
                  "how much did I sell on marketplace?"):
        assert craft_rules.craft_rule(E(), words) is None, words
    assert house_fixes.house_fix(E(), "why is there mold on my shower caulk?").startswith("Mold")
    assert house_fixes.house_fix(E(), "how do I fix my drywall ceiling sagging?") is None
