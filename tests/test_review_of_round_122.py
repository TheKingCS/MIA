"""
tests.test_review_of_round_122
================================

A fresh review of commit 7bc7664f (2026-12-03) found: "how many litters a year does a doe have" answered with a
goat's gestation; "20 pounds of honey crisp apples" and "sugar snap peas" refused as honey and sugar; "peppers and
tomatoes" given tomatoes' yield under a garbled name; "onions and tomatoes" read as all tomatoes; and "logs" in a
cord taken as trees. Each fixed here, and sugar snap and snow peas are said as frozen, never canned.
"""

from __future__ import annotations

from core import animal_facts, assistant_turn, canning_yield


def test_a_does_year_is_a_rabbits():
    """Her litters, rabbits or fryers asked any way; a goat's kids stay a goat's."""
    for said in ("how many litters a year does a doe have", "how many litters per year does my doe have",
                 "how many rabbits does a doe have", "how many fryers does a doe raise"):
        assert animal_facts.say(None, said).startswith("A doe raises about 24 to 35 fryers a year"), said
    assert animal_facts.say(None, "how many kids does a doe have").startswith("A goat usually has 1 to 3 kids")


def test_a_two_word_food_is_the_foods():
    """Honey crisp apples are apples; sugar snap peas are frozen, never canned."""
    assert canning_yield.say(None, "how many jars do I need for 20 pounds of honey crisp apples").startswith(
        "20 lb of apples makes about")
    assert canning_yield.say(None, "how many jars for 20 pounds of sugar snap peas").startswith(
        "Sugar snap and snow peas aren't canned")
    assert canning_yield.say(None, "how many jars do I need for 20 lbs of sugar for peach jam?").startswith(
        "That weight is the sugar, not the peaches")


def test_a_mixed_or_other_weight_is_never_one_foods():
    """Two foods are asked about; a weight of a food the table hasn't is never the named one's."""
    assert canning_yield.say(None, "how many jars do I need for 20 pounds of peppers and tomatoes").startswith(
        "That's more than one food: peppers and tomatoes.")
    for said in ("how many jars for 10 pounds of onions and tomatoes", "how many jars for 5 pounds of onions for tomato salsa"):
        assert canning_yield.say(None, said).startswith("That weight isn't of the tomatoes"), said
    for said, start in (("how many jars for 20 pounds of roma tomatoes?", "20 lb of tomatoes"),
                        ("how many jars from 15 pounds of fresh-picked green beans?", "15 lb of green beans"),
                        ("how many jars for 20 pounds of apples for applesauce?", "20 lb of apples for applesauce")):
        assert canning_yield.say(None, said).startswith(start), said


def test_logs_are_never_trees():
    """"how many logs make a cord?" isn't the trees-in-a-cord rule."""
    assert "woods_rule" not in [n for n, rx, *rest in assistant_turn._OWN_TOOLS if rx.search("how many logs make a cord?")]
