"""
tests.test_review_of_sweeps_thirty_four_to_eight
==================================================

A fresh review of sweeps 34 to 38 (2026-12-01) found answers that took questions they shouldn't: fresh eggs' keeping
for yolks, cracked, raw or boiled eggs and egg noodles (a food-safety answer); the smoking woods for "how long do I
smoke it with hickory wood?" (losing the done temperature); seasoning for "a cord of seasoned oak's weight"; the
panels' room for "solar for a 2000 sq ft house"; rabbits for "how many rabbits can I feed with a bale of hay?"; a
lumber list for a shed's wire; a dairy goat for a steer kept a year; starting bees dropping the honey's sizing; the
water line for "how deep should my well be?". Each is checked here.
"""

from __future__ import annotations

from core import (assistant_turn, butchering, firewood, garden_facts, homestead_estimates, livestock_sums, more_sums,
                  solar_size)
from core.assistant_plan_actions import materials_reply


def _route(words):
    """The first own-tool route his words take, or None."""
    return next((name for name, pattern, _ in assistant_turn._OWN_TOOLS if pattern.search(words)), None)


def test_only_eggs_whole_in_the_shell_get_fresh_eggs_keeping():
    """Yolks, whites, cracked, raw out of the shell, boiled however said, and egg foods never do."""
    for words in ("how long do egg yolks keep in the fridge?", "how long do cracked eggs keep?",
                  "how long do raw eggs last out of the shell?", "how long are eggs good for after you boil them?",
                  "how long do egg noodles keep?", "how long do egg rolls keep?"):
        assert not garden_facts.fresh_eggs(words), words
    assert garden_facts.fresh_eggs("how long do farm fresh eggs last?")


def test_the_smoking_woods_only_when_he_asks_which_wood():
    """A time asked with a wood named keeps its time and done temperature; beef ribs get beef's woods."""
    said = butchering.smoke_time(None, "how long do I smoke a pork butt with hickory wood?")
    assert said.startswith("Pork butt: smoke at 225 to 250 F") and "203 F" in said
    assert butchering.smoke_wood("what's the best wood for smoking beef ribs?").startswith("For that: oak or hickory")


def test_seasoning_only_for_how_long_and_light_woods_sooner():
    """A seasoned cord's weight is the weight; white pine seasons in about 6 months."""
    assert firewood.say_species(None, "how much does a cord of seasoned oak weigh?").startswith(
        "A seasoned cord of red oak")
    assert firewood.say_species(None, "how long does white pine take to season?").startswith("White pine: about 6 months")


def test_the_panels_room_only_when_he_asks_for_room_and_a_panel_s_watts_aren_t_a_count():
    """Solar for a house of a size is sized, never the room; "20 400w solar panels" is 20 of them."""
    assert not solar_size._AREA.search("how much solar do I need for a 2000 sq ft house?")
    assert solar_size.panel_area("how much room do 20 400w solar panels need?").startswith(
        "20 panels of 400 W (8 kW) take about 430 square feet")


def test_rabbits_wire_steers_hives_and_wells_stay_their_own():
    """Each question the review found taken keeps to its own answer."""
    assert _route("how many rabbits can I feed with one bale of hay?") != "meat_animals"
    assert _route("how many rabbits do people eat?") != "meat_animals"
    assert _route("how many rabbits do I need to feed my family?") == "meat_animals"
    assert materials_reply(None, "how much wire do I need for a 10 by 12 shed?") is None
    assert materials_reply(None, "how much wire do I need for the coop light?") is None
    assert materials_reply(None, "how much hardware cloth for a 10 by 20 run?").startswith("10 x 20 ft chicken run")
    assert livestock_sums.steer_cost(None, "how much does it cost to raise a steer and keep it for a year?").startswith(
        "A steer from a weaned calf")
    said = more_sums.hives_for_honey(None, "how many hives do I need for 100 lb of honey and what will it cost?")
    assert said.startswith("For 100 lb of honey a year, 3 hives") and "Starting 3 hives" in said
    assert homestead_estimates.well_cost(None, "how deep should my well be?").startswith("A drilled well")
    assert "bedding ($2.00 to $5.00)" in livestock_sums.turkey_cost("a turkey")
