"""
tests.test_forty_first_sweep
==============================

A sweep of off-grid power, water and outages (2026-12-01): food in a freezer or fridge without power, FoodSafety.gov's
hours (core/outage_plan.food_without_power); how long stored gasoline keeps (core/homestead_sums.FUEL_KEEPS) and a
generator's hours on his fuel, now routed; "how many batteries for my solar?" to the battery's size; a family's water
a day (core/homestead_sums.water_to_store).
"""

from __future__ import annotations

from core import assistant_turn, homestead_sums, outage_plan


def _route(words):
    """The first own-tool route his words take, or None."""
    return next((name for name, pattern, _ in assistant_turn._OWN_TOOLS if pattern.search(words)), None)


def test_food_without_power_and_never_a_fridge_s_eggs():
    """48 hours a full freezer, 24 half, 4 a fridge, kept shut; eggs in the fridge stay fresh eggs' keeping."""
    said = outage_plan.reply(None, "how long will food last in the freezer without power?")
    assert said.startswith("Kept shut, a full freezer holds food safe about 48 hours and a half-full one about 24; a "
                           "closed fridge about 4.")
    for words in ("how long will my freezer stay cold without power?", "how long does a fridge last in an outage?"):
        assert outage_plan._FOOD_ASK.match(words), words
    for words in ("how long will food last in the freezer?", "how long do eggs keep in the fridge?"):
        assert not outage_plan._FOOD_ASK.match(words), words


def test_stored_fuel_s_keeping_and_a_family_s_water_a_day():
    """Gasoline 3 to 6 months, a year or two stabilized; a gallon a person a day, then the target's store."""
    said = homestead_sums.generator_runtime(None, "how long does gasoline last?")
    assert said.startswith("Gasoline keeps about 3 to 6 months") and "Propane doesn't go bad" in said
    assert homestead_sums.generator_runtime(None, "how long will my generator run on 5 gallons?").startswith(
        "I need your generator's burn rate")
    said = homestead_sums.water_to_store(None, "how much water does a family of 4 need per day?")
    assert said.startswith("A gallon a person a day") and "4 gallons a day for 4 people" in said
    assert "1 gallon a day for 1 person" in homestead_sums.water_to_store(None, "how much water does a family need "
                                                                                "per day?")
    assert homestead_sums.water_to_store(None, "how much water for a day?").startswith(
        "Store 1 gallon: a gallon a person a day, for 1 person (if there are more of you, say how many), for 1 day.")
    assert homestead_sums.water_to_store(None, "how much water should I store?").startswith("Store 14 gallons")


def test_the_routes_take_this_sweep_s_questions():
    """Each to its tool; a generator's run stays off the fuel's keeping."""
    for words, name in (("how long will my generator run on 5 gallons?", "generator_runtime"),
                        ("how long does gasoline last?", "generator_runtime"),
                        ("how many batteries for my solar?", "battery_size"),
                        ("how many batteries do I need for off grid?", "battery_size"),
                        ("how much water does a family need per day?", "water_to_store")):
        assert _route(words) == name, words
