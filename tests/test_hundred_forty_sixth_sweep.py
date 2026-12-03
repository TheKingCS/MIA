"""
tests.test_hundred_forty_sixth_sweep
======================================

The homestead's how-tos, through a whole turn (a sweep, 2026-12-03): a truck's brakes grinding, a chainsaw throwing
its chain, a chickens' waterer that won't freeze, splitting firewood, bread with no yeast, cheese from goat milk, mice
in the barn and what's eating the tomatoes went to the model. Each is now a row in its table (truck_facts,
equipment_rules, animal_care, woods_rules, kitchen_making, garden_trouble; the waterer was animal_facts' already), reached by a route its table's gate
guards; "how do I make ..." reaches the kitchen's table for anything it has.
"""

from __future__ import annotations

from types import SimpleNamespace as E

from core import animal_care, assistant_turn, equipment_rules, garden_trouble, kitchen_making, truck_facts, woods_rules


def _tool(said):
    """The route his words take."""
    return (assistant_turn._own_tool_for(E(assistant_actions=None), said) or (None,))[0]


def test_each_how_to_reaches_its_table():
    """Each sentence to its table's route."""
    for said, name in (("my truck is making a grinding noise when I brake", "truck_rule"),
                       ("why are my brakes grinding?", "truck_rule"),
                       ("the chainsaw chain keeps coming off", "equipment_rule"),
                       ("how do I build a chicken waterer that won't freeze?", "animal_facts"),
                       ("how do I keep the hens' water from freezing?", "animal_facts"),
                       ("how do I get rid of mice in the barn?", "animal_care"),
                       ("what's the best way to split firewood?", "woods_rule"),
                       ("how do I make bread without yeast?", "making_food"),
                       ("how do I make cheese from goat milk?", "making_food"),
                       ("what's eating my tomatoes?", "garden_trouble")):
        assert _tool(said) == name, said


def test_the_rows_say_the_right_thing():
    """Each row's answer, and the nearby ones that stay elsewhere."""
    assert truck_facts.truck_rule("my truck is making a grinding noise when I brake").startswith("Grinding when you brake")
    assert equipment_rules.equipment_rule(None, "the chainsaw chain keeps coming off").startswith("A chainsaw chain")
    assert woods_rules.woods_rule(None, "what's the best way to split firewood?").startswith("Splitting firewood")
    assert kitchen_making.making_food(None, "how do I make bread without yeast?").startswith("Bread with no yeast")
    assert kitchen_making.making_food(None, "how do I make bread?").startswith("A basic loaf")
    assert animal_care.care_rule(None, "how do I get rid of mice in the barn?").startswith("Mice or rats in the barn")
    assert garden_trouble.trouble("what's eating my tomatoes?").startswith("Bites out of the tomatoes")
    assert garden_trouble.trouble("what's eating my tomato leaves?").startswith("Big bites gone from tomato leaves")
    for said in ("how do I make money?", "how do I make friends?", "how do I make a bed?"):
        assert _tool(said) != "making_food", said
    assert _tool("my coffee grinder is making noise") != "truck_rule"
