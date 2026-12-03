"""
tests.test_hundred_fifty_fourth_sweep
=======================================

His recipe against his stock (a sweep, 2026-12-03): "what materials do I need for 5 birdhouses?" and "how many cutting
boards can I make with what I have?" went to the model. Now his recipe named whole (core/craft_recipes.recipe_exactly)
is checked against his materials (`check`): what that many takes and what's short with its cost (`say_needs`), and how
many his stock makes and what runs out first (`say_can_make`).
"""

from __future__ import annotations

from types import SimpleNamespace as E

from core import assistant_turn, craft_recipes


def _context():
    """A Birdhouse recipe (a 1x6 board at $9 and 8 screws a build) and the stock: 3 boards, 20 screws."""
    recipe = craft_recipes.CraftRecipe(recipe_id="r1", name="Birdhouse",
                                       materials="1 board 1x6 8ft @ 9\n8 screw 1-1/4in @ 0.1")
    stock = [E(name="1x6 8ft", unit="board", quantity_on_hand=3, unit_cost=9.0, material_id="m1"),
             E(name="screw 1-1/4in", unit="screw", quantity_on_hand=20, unit_cost=0.1, material_id="m2")]
    return E(craft_recipes=E(all_recipes=lambda: [recipe]), materials=E(all_materials=lambda: stock))


def test_what_five_take():
    """Five builds' lines, what's short and its cost."""
    said = craft_recipes.say_needs(_context(), "birdhouses", 5)
    assert said == ("For 5 Birdhouse: 5 boards 1x6 8ft (short 2 boards); 40 screw 1-1/4in (short 20 screws). Short "
                    "on 2, about $20.00 to buy.")
    assert craft_recipes.say_needs(_context(), "a bench", 2) is None


def test_how_many_his_stock_makes():
    """The screws run out first: 20 screws at 8 a build is 2."""
    assert craft_recipes.say_can_make(_context(), "birdhouses") == (
        "About 2 Birdhouse from what you have; screw 1-1/4in runs out first.")


def test_the_words():
    """Each phrasing reads its count and thing; a party's needs never."""
    found = assistant_turn._RECIPE_NEEDS.match("what materials do I need for 5 birdhouses?")
    assert found and found.group("n") == "5" and found.group("what") == "birdhouses"
    assert assistant_turn._CAN_MAKE.match("how many cutting boards can I make with what I have?").group("what") == \
        "cutting boards"
    assert not assistant_turn._RECIPE_NEEDS.match("what do I need for a party?")
