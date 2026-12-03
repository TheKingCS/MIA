"""
tests.test_review_of_round_123
================================

A fresh review of commit f5a6632d (2026-12-03) found jars by weight still misreading: "20 lb. of tomatoes" refused,
"twenty pounds" taken as a bushel, "20 pounds tomatoes" and three describing words refused, and a table word anywhere
in the sentence ("tomatoes seasoned with salt and pepper", "for corn salsa", "apple cider vinegar") read as a second
food; pickled beets and pepper jelly given a plain food's process; and "how many litters does a goat doe have" given a
rabbit's year. core/canning_yield.weighed now reads a weight and only the words it's of, and a recipe made from the
food points to its own tested recipe first.
"""

from __future__ import annotations

from core import animal_facts, canning_yield


def test_a_weight_said_any_usual_way():
    """"lb.", a spelled number, no "of", and any describing words are the food's."""
    for said in ("how many jars for 20 lb. of tomatoes", "how many jars for twenty pounds of tomatoes",
                 "how many jars for 20 pounds tomatoes", "20 pounds of fresh ripe roma tomatoes",
                 "how many jars from 20 pounds of my own garden tomatoes"):
        assert canning_yield.say(None, said).startswith("20 lb of tomatoes makes about 6 to 8 quarts"), said
    assert canning_yield.say(None, "20 lbs. of corn, how many jars").startswith("20 lb of corn makes")


def test_only_the_weighed_words_count():
    """A word after "with", "for" or a comma is never a second food weighed."""
    for said in ("20 pounds of tomatoes seasoned with salt and pepper", "20 pounds of tomatoes, I did peppers last week"):
        assert canning_yield.say(None, said).startswith("20 lb of tomatoes makes"), said
    assert canning_yield.say(None, "20 pounds of cucumbers with apple cider vinegar").startswith("20 lb of cucumbers")
    assert canning_yield.say(None, "how many jars do I need for 20 pounds of peppers and tomatoes").startswith(
        "That's more than one food")
    assert canning_yield.say(None, "how many jars for 10 pounds of onions and tomatoes").startswith(
        "That weight isn't of the tomatoes")


def test_a_recipe_points_to_its_tested_recipe():
    """Salsa, pickled beets and pepper jelly: their own tested recipe first, then the plain food's figure."""
    for said, dish in (("how many jars for 20 pounds of tomatoes for corn salsa", "salsa"),
                       ("how many jars of pickled beets from 10 pounds of beets", "pickle"),
                       ("pepper jelly from 5 pounds of peppers", "jelly")):
        assert canning_yield.say(None, said).startswith(f"A {dish} recipe's jars come from its own tested recipe"), said
    assert canning_yield.say(None, "how many jars for 20 pounds of apples for applesauce?").startswith(
        "20 lb of apples for applesauce makes")


def test_a_goat_named_is_never_a_rabbit():
    """A goat doe's litters are a goat's; a doe alone with litters is a rabbit's."""
    assert animal_facts.say(None, "how many litters does a goat doe have").startswith("A goat usually has 1 to 3 kids")
    assert animal_facts.say(None, "how many litters a year does a doe have").startswith("A doe raises about 24 to 35")
