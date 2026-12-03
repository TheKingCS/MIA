"""
tests.test_hundred_twenty_first_sweep
=======================================

Homestead questions through a whole turn (a sweep, 2026-12-03) that went to the model: "what's the best wood for
smoking?" (the route wanted a meat after it), "how many jars do I need for 20 pounds of tomatoes?" (now that share of
a bushel's yield, core/canning_yield), "what's the altitude adjustment for canning?" (core/canning_times.ALTITUDE),
"how much bleach to disinfect a well?" and "how do I test my well water?" (core/water_system's own answers), and
"how much does it cost to feed a goat?" (core/homestead_sums.feed_cost: the hay, by the ton and the bale). And an
older follow-up slip: "a month" after "how many days until my 2 week vacation?" was made a day to count to.
"""

from __future__ import annotations

from core import assistant_turn, canning_times, canning_yield, homestead_sums


def _routes(said):
    """The routes whose words match, in order."""
    return [name for name, rx, *rest in assistant_turn._OWN_TOOLS if rx.search(said)]


def test_each_reaches_its_route():
    """Each question's route."""
    for said, name in (("what's the best wood for smoking?", "smoke_time"),
                       ("how many jars do I need for 20 pounds of tomatoes?", "canning_yield"),
                       ("how many pints will 10 lb of green beans make?", "canning_yield"),
                       ("what's the altitude adjustment for canning?", "canning_time"),
                       ("do I need to adjust canning times for altitude?", "canning_time"),
                       ("how much bleach to disinfect a well?", "water_rule"),
                       ("how do I test my well water?", "water_rule"),
                       ("how much does it cost to feed a goat?", "hay_needed"),
                       ("how much does it cost to feed a cow for a year?", "hay_needed")):
        assert name in _routes(said), said
    assert "hay_needed" not in _routes("how much does it cost to feed my chickens?")


def test_jars_for_a_weight():
    """That share of the guide's bushel, in quarts or pints, with the jars to have ready."""
    assert canning_yield.say(None, "how many jars do I need for 20 pounds of tomatoes?").startswith(
        "20 lb of tomatoes makes about 6 to 8 quarts (whole or halved; crushed needs more), from the USDA guide's 15 "
        "to 21 quarts from a bushel of 53 lb: have 8 jars ready.")
    assert canning_yield.say(None, "how many pints will 10 lb of green beans make?").startswith(
        "10 lb of green beans makes about 8 to 14 pints")
    assert canning_yield.say(None, "how many quarts does a bushel of tomatoes make?").startswith(
        "A bushel of tomatoes (53 lb) makes about 15 to 21 quarts")


def test_the_altitude_rule():
    """No food or altitude said: the rule; a food and an altitude stay that food's time."""
    assert canning_times.say(None, "what's the altitude adjustment for canning?") == canning_times.ALTITUDE
    assert canning_times.say(None, "how long do I pressure can green beans at 3000 feet altitude?").startswith(
        "Green beans")


def test_a_grazers_feed_cost():
    """The hay a month and a year (or the winter), by the ton and by the bale, as hay only, each range in one form."""
    said = homestead_sums._hay_tool(None, {"question": "how much does it cost to feed a goat?"})
    assert said.startswith("Hay for 1 goat (about 5 lb a day with 15% wasted): a month about $8 to $14 by the ton")
    assert "a year about $101 to $168 by the ton" in said and said.endswith("pasture in season cuts the hay.")
    winter = homestead_sums._hay_tool(None, {"question": "how much does it cost to feed 2 goats for the winter?"})
    assert winter.startswith("Hay for 2 goats") and "a winter about $83 to $138" in winter and "a year" not in winter
    assert homestead_sums._hay_tool(None, {"question": "how much hay for 2 goats for the winter?"}).startswith(
        "For 2 goats at 4 lb a day")


def test_a_span_is_never_the_day_counted_to():
    """"a month" after "how many days until my 2 week vacation?" isn't merged; a holiday still is."""
    from core import follow_through

    assert follow_through.merged("how many days until my 2 week vacation?", "a month") is None
    assert follow_through.merged("how many days until christmas?", "thanksgiving") == "how many days until thanksgiving?"
