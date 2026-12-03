"""
tests.test_hundred_fifty_fifth_sweep
======================================

The shop's work by voice (a sweep, 2026-12-03): "start a build of 3 birdhouses", "I used 2 boards of walnut" and "what
materials am I low on?" went to the model. Now a build of his recipe is put up as the Workshop's craft.start card for
his yes (core/craft_recipes.start_build), a material of his used is taken off its stock (adjust_material_quantity,
undoable, only a material his words name), and his materials at or below their reorder levels are said
(core/material_manager.say_restock).
"""

from __future__ import annotations

from types import SimpleNamespace as E

from core import assistant_turn, craft_recipes
from core.material_manager import say_restock


def test_a_build_put_up_for_his_yes():
    """Enough builds for that many, or so many batches; only a recipe of his; never started on its own."""
    proposed = []
    honey = craft_recipes.CraftRecipe(recipe_id="h", name="Hot Honey", makes=12)
    bird = craft_recipes.CraftRecipe(recipe_id="b", name="Birdhouse")
    context = E(craft_recipes=E(all_recipes=lambda: [honey, bird]),
                actions=E(propose=lambda c, kind, p: proposed.append((kind, p)) or E(summary="Start Build")))
    assert craft_recipes.start_build(context, "birdhouses", 3).startswith("Start Build. It's waiting for your yes")
    assert craft_recipes.start_build(context, "hot honey", 2, batches=True)
    assert proposed == [("craft.start", {"recipe_id": "b", "times": 3}), ("craft.start", {"recipe_id": "h", "times": 2})]
    assert craft_recipes.start_build(context, "dinner") is None
    found = assistant_turn._BUILD_START.match("let's make 2 batches of hot honey")
    assert found.group("n") == "2" and found.group("b") == "batches" and found.group("what") == "hot honey"


def test_a_material_used():
    """Its name's words said, taken off; eggs or two of his materials never."""
    ran = []
    stock = [E(name="Walnut 4/4", unit="board"), E(name="Plywood 3/4", unit="sheet"), E(name="Plywood 1/2", unit="sheet")]
    context = E(materials=E(all_materials=lambda: stock),
                assistant_actions=E(_actions={"adjust_material_quantity": 1},
                                    execute=lambda c, n, a: ran.append(a) or "Used."))
    assert assistant_turn._told_reply(context, "I used 2 boards of walnut") == "Used."
    assert ran == [{"name": "Walnut 4/4", "delta": -2.0}]
    for said in ("I used 2 eggs", "I used a sheet of plywood"):
        ran.clear()
        assistant_turn._told_reply(context, said)
        assert ran == [], said


def test_what_is_low():
    """At or below the level he set, or none left; none low said with how to set one."""
    stock = [E(name="Walnut", unit="board", quantity_on_hand=1, reorder_threshold=2),
             E(name="Glue", unit="bottle", quantity_on_hand=0, reorder_threshold=0),
             E(name="Screws", unit="box", quantity_on_hand=5, reorder_threshold=1)]
    assert say_restock(stock) == "Low: Walnut (1 board left, reorder at 2); Glue (0 bottle left)."
    assert say_restock(stock[2:]).startswith("Nothing's at or below its reorder level.")
    assert assistant_turn._RESTOCK_ASK.match("what supplies am I low on?")
