"""
tests.test_review_of_round_124
================================

A fresh review of commit c98d145d (2026-12-03): "1,000 pounds" read as 0, "twenty-five pounds" as 5, "half a pound"
as 1, "one hundred", "three and a half", "a couple" and kilograms dropped to a bushel's answer; lemon juice (tomatoes'
own acid) and last week's salsa taken as the recipe asked; "or so", "so-called" and "red and green peppers" refused;
"cukes" unknown; the verb "does" read as a rabbit doe; a deer doe given a goat's gestation; apple butter given no
recipe pointer; and the sugar a recipe takes answered with jars. Each fixed here.
"""

from __future__ import annotations

from core import animal_facts, canning_yield


def _jars(said):
    """The answer's start."""
    return canning_yield.say(None, said)


def test_a_weight_in_any_usual_words():
    """Thousands, spelled and hyphenated numbers, halves, a couple and kilograms."""
    for said, start in (("how many quarts from 1,000 pounds of tomatoes?", "1000 lb of tomatoes makes about 283 to 397"),
                        ("twenty-five pounds of tomatoes", "25 lb of tomatoes"),
                        ("half a pound of peppers", "0.5 lb of peppers"),
                        ("one hundred pounds of tomatoes", "100 lb of tomatoes"),
                        ("three and a half pounds of peaches", "3.5 lb of peaches"),
                        ("a couple pounds of peppers", "2 lb of peppers"),
                        ("10 kg of tomatoes", "22 lb of tomatoes"),
                        ("how many quarts of tomatoes from my 20 lbs", "20 lb of tomatoes")):
        assert _jars(said).startswith(start), said
    assert _jars("0 pounds of tomatoes").startswith("How many pounds?")


def test_lemon_juice_and_another_times_salsa_are_never_the_recipe():
    """Tomatoes' acid and last week's salsa leave the plain figure; a recipe made now still points to its own."""
    for said in ("20 pounds of tomatoes with bottled lemon juice", "I'll add lemon juice to 20 pounds of tomatoes",
                 "how many jars for 20 pounds of tomatoes, I made salsa last week"):
        assert _jars(said).startswith("20 lb of tomatoes makes"), said
    assert _jars("apple butter from 20 pounds of apples").startswith("A fruit butter recipe's jars")
    assert _jars("how many pounds of sugar for 20 pounds of peaches").startswith("The sugar, salt, pectin or vinegar")


def test_ordinary_words_around_the_food():
    """"or so", "so-called", colors before "and", and "cukes"."""
    for said, start in (("20 pounds of tomatoes or so", "20 lb of tomatoes"),
                        ("about 20 pounds or so of tomatoes", "20 lb of tomatoes"),
                        ("20 pounds of so-called paste tomatoes", "20 lb of tomatoes"),
                        ("20 pounds of red and green peppers", "20 lb of peppers"),
                        ("20 lbs of pickling cukes", "20 lb of cukes")):
        assert _jars(said).startswith(start), said
    assert _jars("how many jars for 10 pounds of onions and tomatoes").startswith("That weight isn't of the tomatoes")


def test_a_does_young_by_its_animal():
    """The verb "does" is never a rabbit doe; a deer's fawns are a deer's."""
    assert animal_facts.say(None, "how many litters does a dog have a year").startswith("A dog usually has")
    assert animal_facts.say(None, "how many fawns does a deer doe have").startswith("A whitetail doe usually has")
    assert animal_facts.say(None, "how many litters a year does a doe have").startswith("A doe raises about 24 to 35")
