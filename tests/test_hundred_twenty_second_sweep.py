"""
tests.test_hundred_twenty_second_sweep
========================================

A whole-turn sweep (2026-12-03) found these going to the model, each answered by code MIA already had once its words
reach it: honey this year, a roof's inch of rain, how long savings last, an emergency fund to save, a doe rabbit's
year, the acres of woods firewood takes and the trees in a cord (a new rule in core/woods_rules). And the review of
44b74098: a weight of the food named its own way ("roma tomatoes", "a 25 lb box of peaches", "apples for
applesauce") is the food's, only sugar, salt and the like are refused, the food is said as he named it; the altitude
rule asked "altitude adjustments for canning?" or "what about altitude?"; and a money range in one form.
"""

from __future__ import annotations

from core import assistant_turn, canning_times, canning_yield, homestead_sums, woods_rules


def _routes(said):
    """The routes whose words match, in order."""
    return [name for name, rx, *rest in assistant_turn._OWN_TOOLS if rx.search(said)]


def test_each_reaches_its_route():
    """Each question's route."""
    for said, name in (("how much honey will I get this year?", "hives_for_honey"),
                       ("how many gallons does a 1 inch rain put on my roof?", "rain_catchment"),
                       ("how long will my savings last?", "quit_runway"),
                       ("how long will my money last if I quit my job?", "quit_runway"),
                       ("how much do I need to save for an emergency fund?", "money_rule"),
                       ("how many rabbits does a doe have a year?", "animal_facts"),
                       ("how many litters a year does a rabbit have?", "animal_facts"),
                       ("how many acres of woods for firewood?", "woods_rule"),
                       ("how many trees in a cord of wood?", "woods_rule")):
        assert name in _routes(said), said


def test_trees_in_a_cord_and_a_woodlots_acres():
    """The new rule, and the acres row taking firewood's acres."""
    assert woods_rules.woods_rule(None, "how many trees in a cord of wood?").startswith("Trees in a cord")
    assert woods_rules.woods_rule(None, "how many acres of woods for firewood?").startswith("Cords an acre")


def test_a_weight_named_its_own_way_is_the_foods():
    """Roma tomatoes, a box of peaches, cucumbers and apples for applesauce, said as he named them."""
    for said, start in (("how many jars for 20 pounds of roma tomatoes?", "20 lb of tomatoes makes about 6 to 8"),
                        ("how many jars from a 25 lb box of peaches?", "25 lb of peaches makes about 8 to 13"),
                        ("how many jars for 20 lbs of pickling cucumbers?", "20 lb of cucumbers makes"),
                        ("how many jars for 20 pounds of apples for applesauce?", "20 lb of apples for applesauce makes")):
        assert canning_yield.say(None, said).startswith(start), said
    assert canning_yield.say(None, "how many jars do I need for 20 lbs of sugar for peach jam?").startswith(
        "That weight is the sugar, not the peaches")


def test_the_altitude_rule_asked_shorter():
    """"altitude adjustments for canning?" and "what about altitude?" are the rule; a food still isn't."""
    for said in ("altitude adjustments for canning?", "what about altitude?"):
        assert canning_times.say(None, said) == canning_times.ALTITUDE, said
    assert canning_times.say(None, "how long do I water bath pesto at high altitude?") != canning_times.ALTITUDE


def test_a_money_range_in_one_form():
    """Cents when its top is under ten, else whole: never "$8.28 to $14"."""
    said = homestead_sums._hay_tool(None, {"question": "how much does it cost to feed a goat a day?"})
    assert "a day about $0.28 to $0.46 by the ton" in said and "a month about $8 to $14 by the ton" in said
