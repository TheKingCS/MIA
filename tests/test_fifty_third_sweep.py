"""
tests.test_fifty_third_sweep
==============================

A livestock and production sweep (2026-12-02): a counted flock's eggs a week, a bird's eggs a day, when chicks start
laying, one meat chicken's cost, a hen's feed, how long a goat milks, a plant's pounds "per plant", and the fryers so
many does raise a year (a rabbit's doe never a goat), each in code where the model had answered or the general
answer ignored the count; and "how many bales for my garden?" as straw to mulch it.
"""

from __future__ import annotations

from types import SimpleNamespace

from core import animal_facts, assistant_turn, livestock_sums


def _route(words):
    """The own-tool route his words take, or None."""
    return assistant_turn._own_tool_for(SimpleNamespace(), words)


def test_a_counted_flock_s_eggs_and_a_bird_s_eggs_a_day():
    """12 hens: their week, dozens and day; quail by the day."""
    assert livestock_sums.lay_rate(None, "how many eggs will 12 hens lay a week?").startswith(
        "12 laying chickens give about 46 to 69 eggs a week (3.8 to 5.8 dozen)")
    assert livestock_sums.lay_rate(None, "how many quail eggs a day?").startswith(
        "About 0.7 to 0.8 eggs a day from each")
    assert _route("how many quail eggs a day?") == ("lay_rate", True)


def test_laying_age_feed_milking_and_rabbits():
    """Each fact by its words; a rabbit's doe counted for fryers, never a goat's pregnancy."""
    assert animal_facts.say(None, "how long until my chicks start laying?") == animal_facts.POINT_OF_LAY
    assert animal_facts.say(None, "how much feed does a chicken eat a day?") == animal_facts.HEN_FEED
    assert animal_facts.say(None, "how long does a goat give milk?") == animal_facts.GOAT_MILKING
    assert animal_facts.say(None, "how many rabbits can I raise a year from 3 does?").startswith(
        "3 does raise about 72 to 105 fryers a year")
    assert animal_facts.say(None, "how many fryers will I get from a doe a year?").startswith(
        "A doe raises about 24 to 35 fryers a year")


def test_the_production_questions_route():
    """Each to its own tool."""
    for words, name in (("how long until my chicks start laying?", "animal_facts"),
                        ("how much feed does a chicken eat a day?", "animal_facts"),
                        ("how long does a goat give milk?", "animal_facts"),
                        ("how many rabbits can I raise a year from 3 does?", "animal_facts"),
                        ("how much does it cost to raise a meat chicken?", "broiler_cost"),
                        ("how many pounds of tomatoes per plant?", "garden_numbers")):
        assert _route(words) == (name, True), words


def test_bales_for_the_garden_are_straw_s():
    """"How many bales for my garden?" is straw to mulch it, by its size or asked for; hay for animals stays hay's."""
    from core import more_sums

    assert _route("how many bales for my garden?") == ("compost_needed", True)
    assert more_sums.compost_needed(None, "how many bales for a 20 by 40 garden?").startswith(
        "For those 800 square feet: about 11 small square bales of straw")
    assert _route("how many bales of hay for my goats?") == ("hay_needed", True)
