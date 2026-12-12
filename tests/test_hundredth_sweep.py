"""
tests.test_hundredth_sweep
============================

A homestead-and-earning sweep (2026-12-02): a generator's running cost and its propane an hour, a meat bird's feed and
weeks to butcher, what to make and sell from home, pricing handmade work, a winter's cords, maple sap to syrup, a
roof's gallons from an inch, and a pig's feed to butcher weight each went to the model; now each is answered in code.
"""

from __future__ import annotations

from types import SimpleNamespace as E

import core.region as region
from core import assistant_turn, craft_rules, enterprise_sums, homestead_sums


def _route(words):
    """The own-tool route his words take, or None."""
    return assistant_turn._own_tool_for(E(), words)


def test_a_generators_running_cost_and_propane():
    """Its cost an hour and a day from a typical portable (or its watts), and propane in pounds a 20 lb cylinder lasts;
    how long it runs on fuel and storing propane keep their own answers."""
    for words in ("how much does it cost to run a generator?", "how much propane does a generator use?",
                  "how much does a 7500 watt generator cost to run a day?", "how much gas does my generator use an hour?"):
        assert _route(words) == ("generator_runtime", True), words
    said = homestead_sums.generator_runtime(E(), "how much does it cost to run a generator?")
    assert said.startswith("Running a typical 5,000 watt portable at half load, about 0.5 gallons of gasoline an hour")
    assert "about $1.60 an hour at about $3.20 a gallon" in said and "$13 for 8 hours a day (4.0 gallons)" in said
    big = homestead_sums.generator_runtime(E(), "how much does a 7500 watt generator cost to run a day?")
    assert big.startswith("Running a 7,500 watt generator at half load, about 0.75 gallons")
    gas = homestead_sums.generator_runtime(E(), "how much propane does a generator use?")
    assert gas.startswith("On propane, a typical 5,000 watt portable at half load burns about 2.7 lb an hour")
    assert "a 20 lb cylinder lasts about 8 hours" in gas
    assert homestead_sums.generator_runtime(E(), "how should I store propane?").startswith("Propane doesn't go bad")
    assert homestead_sums.generator_runtime(E(), "how long will my generator run on 5 gallons?").startswith(
        "I need your generator's burn rate")


def test_a_size_he_names_over_his_kept_rate(monkeypatch):
    """With his burn rate kept, a generator he names by its watts is worked from its size; his own from his rate."""
    import core.person_settings as person_settings

    monkeypatch.setattr(person_settings, "get", lambda context, key, default=None: 0.6 if key ==
                        "prepared.generator_gph" else default)
    assert homestead_sums.generator_runtime(E(), "how much does a 7500 watt generator cost to run a day?").startswith(
        "Running a 7,500 watt generator at half load, about 0.75 gallons")
    assert homestead_sums.generator_runtime(E(), "how much does it cost to run my generator?").startswith(
        "Running your generator, about 0.6 gallons of gasoline an hour (the rate you told me)")


def test_a_generators_cost_outside_the_us():
    """Outside the US its cost is US dollars written as such, never his own sign on a US figure."""
    real = region.country_of
    region.country_of = lambda context: "GB"
    try:
        said = homestead_sums.generator_runtime(E(), "how much does it cost to run a generator?")
    finally:
        region.country_of = real
    assert "about US$1.60 an hour at about US$3.20 a gallon (typical late-2026 US figures, in US dollars)" in said


def test_a_meat_birds_feed_and_weeks():
    """Feed and weeks to butcher for one bird or the birds counted; "how many for a family" keeps the year's count."""
    for words in ("how much feed does a meat chicken eat?", "how long to raise meat chickens?",
                  "how much feed do 25 broilers eat?", "how long until broilers are ready?"):
        assert _route(words) == ("meat_animals", True), words
        assert homestead_sums.meat_animals(E(), words).startswith("A Cornish Cross reaches butcher weight"), words
    assert "For 25: about 300 to 375 lb of feed, 6 to 8 bags of 50 lb" in homestead_sums.meat_animals(
        E(), "how much feed do 25 broilers eat?")
    assert homestead_sums.meat_animals(E(), "how many meat chickens for a family of 4?").startswith("For 4 people")
    # the review: one bag said once, dozens counted, an age never a count, a household's year never the feed
    assert "For 2: about 24 to 30 lb of feed, 1 bag of 50 lb" in homestead_sums.meat_animals(
        E(), "how much feed do 2 broilers eat?")
    assert "For 24: about 288 to 360 lb" in homestead_sums.meat_animals(E(), "how much feed do my 2 dozen broilers eat?")
    assert "For 6:" not in homestead_sums.meat_animals(E(), "how much feed does a 6 week old broiler eat?")
    for words in ("I want to raise meat chickens to feed my family of 4",
                  "meat chickens for a family of 4 eating chicken twice a week"):
        assert homestead_sums.meat_animals(E(), words).startswith("For 4 people eating chicken"), words
    assert homestead_sums.meat_animals(E(), "how many rabbits do I need to feed a family of 4?").startswith(
        "For 4 people eating rabbit")


def test_earning_from_home_and_pricing_handmade_work():
    """Making money from home gets the usual ways; pricing handmade work its floor and the market's check; jam and
    bread never get the shop's answer, and soap gets its own pricing row."""
    for words in ("what can I make and sell from home?", "how can I make money from home?"):
        assert _route(words) == ("best_bets", True), words
        assert enterprise_sums.best_bets(E(), words).startswith("The usual ways a homestead earns"), words
    for words in ("how do I price my woodworking?", "how should I price my crafts?", "how do I price my wooden bowls?"):
        assert _route(words) == ("craft_rule", True), words
        assert craft_rules.craft_rule(E(), words).startswith("Pricing handmade work: materials"), words
    # the review: a quilt keeps its prices, and food or soap never gets the shop's answer
    assert craft_rules.craft_rule(E(), "what price can I get for my handmade quilt").startswith("Handmade quilts")
    for words in ("how do I price my handmade jam", "how do I price my handmade bread"):
        assert _route(words) != ("craft_rule", True), words
        assert craft_rules.craft_rule(E(), words) is None or not craft_rules.craft_rule(E(), words).startswith(
            "Pricing handmade work"), words
    # soap has its own pricing since the soap and candle sweep (2026-12-12), never the shop's
    assert craft_rules.craft_rule(E(), "how do I price my handmade soap").startswith("Pricing handmade soap")


def test_the_other_ways_now_routed():
    """A winter's cords, sap to syrup, trees to tap, a roof's inch and a pig's feed to butcher reach their tools."""
    for words, name in (("how many cords of wood does a winter take?", "cords_a_winter"),
                        ("how many gallons of maple sap make a gallon of syrup?", "maple_syrup"),
                        ("how many maple trees do I need to tap?", "maple_syrup"),
                        ("how many gallons from a 1000 square foot roof in an inch of rain?", "rain_catchment"),
                        ("how much does a pig eat to get to butcher weight?", "pig_plan")):
        assert _route(words) == (name, True), words
