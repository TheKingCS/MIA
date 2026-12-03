"""
tests.test_hundred_fifth_sweep
================================

A land, truck and field sweep (2026-12-02): mulch, seed and fertilizer by the acre, hay an acre and its worth, clearing
an acre and land's price (core/land_sums), lime by the acre (core/land_rules' own), a trip's fuel
(core/truck_facts.trip_cost), and tires' life, a truck's mpg, backing a trailer, a trailer's weight, a tractor's hours
and sharpening a mower's blade (truck_facts' RULES) each went to the model; now each is answered in code. A raised
bed's soil stays core/more_sums.compost_needed's and a brush hog's horsepower core/equipment_rules'.
"""

from __future__ import annotations

from types import SimpleNamespace as E

import core.region as region
from core import assistant_turn, land_sums, truck_facts


def _route(words):
    """The own-tool route his words take, or None."""
    return assistant_turn._own_tool_for(E(), words)


def test_the_lands_sums():
    """Each routed to land_sum and answered from its own sum."""
    for words, start in (("how much does a yard of mulch cover?", "A cubic yard of mulch covers about 108 sq ft"),
                         ("how many bags of mulch do I need for a 10 by 20 bed?", "For 200 sq ft at 3 inches: about "
                                                                                  "1.9 cubic yards, or 25 bags"),
                         ("how much grass seed per acre?", "Lawn seed, new: tall fescue"),
                         ("when should I overseed my lawn?", "Sow cool-season grass in early fall"),
                         ("how much fertilizer per acre?", "Fertilizer goes by a soil test"),
                         ("how many hay bales per acre?", "An acre of decent grass hay makes about 1 to 2 tons"),
                         ("how much does it cost to clear an acre?", "Clearing an acre, hired"),
                         ("how much does land cost per acre?", "US farmland averaged roughly")):
        assert _route(words) == ("land_sum", True), words
        assert land_sums.land_sum(E(), words).startswith(start), words
    worth = land_sums.land_sum(E(), "how much is an acre of hay worth?")
    assert "a cutting sold in small squares is worth about $200 to $720; at $45 to $85 a round, about $100 to $378" in worth
    assert land_sums.land_sum(E(), "how many round bales from 10 acres of hay?").startswith(
        "10 acres of decent grass hay makes about 10 to 20 tons a cutting")
    assert _route("how much compost do I need?") == ("compost_needed", True)
    assert _route("how much soil for a 4x8 raised bed?") == ("compost_needed", True)
    assert _route("how much lime per acre?") == ("land_rule", True)
    assert _route("how much horsepower do I need for a brush hog?") == ("equipment_rule", True)


def test_a_trips_fuel():
    """Miles at a typical half-ton's mpg and gallon, said as such; his own mpg and price; a round trip doubled; US
    dollars written as such outside the US."""
    for words in ("how much does it cost to drive 100 miles?", "how much gas will a 300 mile trip take?"):
        assert _route(words) == ("trip_cost", True), words
    said = truck_facts.trip_cost(E(), "how much does it cost to drive 100 miles?")
    assert said.startswith("100 miles at about 18 mpg (a typical half-ton pickup's") and "about 5.6 gallons, $18" in said
    assert truck_facts.trip_cost(E(), "how much does it cost to drive 100 miles round trip at 25 mpg").startswith(
        "100 miles at 25 mpg: about 4.0 gallons")
    assert truck_facts.trip_cost(E(), "drive 50 miles each way at 25 mpg").startswith("100 miles at 25 mpg")
    import core.person_settings as person_settings

    real = person_settings.get
    person_settings.get = lambda context, key, default=None: {"procurement.mpg": 15, "procurement.fuel_price": 3.0}.get(
        key, default)
    try:
        mine = truck_facts.trip_cost(E(), "how much does it cost to drive 150 miles?")
    finally:
        person_settings.get = real
    assert mine.startswith("150 miles at your 15 mpg: about 10.0 gallons, $30.00 at your $3.00 a gallon")
    real_country = region.country_of
    region.country_of = lambda context: "GB"
    try:
        abroad = truck_facts.trip_cost(E(), "how much does it cost to drive 100 miles?")
    finally:
        region.country_of = real_country
    assert "US$18 at about US$3.20 a gallon (typical late-2026 US figures, in US dollars)" in abroad
    assert _route("how much does it cost to drive to the store?") is None


def test_the_trucks_new_rules():
    """Tires, mpg, backing a trailer, a trailer's weight, a tractor's hours, a mower's blade."""
    for words, start in (("how long do tires last?", "Tires last about 40,000 to 60,000 miles"),
                         ("what's a good mpg for a truck?", "Usual gas mileage"),
                         ("how do I back up a trailer?", "Backing a trailer"),
                         ("how much does a trailer weigh?", "Empty trailers, about"),
                         ("how many hours is a lot for a tractor?", "Tractor hours"),
                         ("how often should I sharpen my mower blades?", "Sharpen a mower's blade")):
        assert _route(words) == ("truck_rule", True), words
        assert truck_facts.truck_rule(words).startswith(start), words
    for words in ("how much does my trailer weigh loaded?", "how long will my tires last on a road trip?"):
        assert _route(words) is None, words


def test_what_the_review_found():
    """The truck's new rows keep to their own; a trip's mpg and price said are used; land_sum answers only what it
    knows, and its route only when it does; beds counted."""
    assert truck_facts.truck_rule("what pressure should my trailer tires be at with a full weight").startswith(
        "Trailer tires (ST)")
    assert truck_facts.truck_rule("what size ball for a trailer with a gross weight of 5000").startswith("The hitch ball")
    assert truck_facts.truck_rule("how long do trailer tires last").startswith("Trailer tires (ST)")
    assert truck_facts.truck_rule("how many hours should I grease my tractor").startswith("Grease a tractor's")
    for words in ("what's my trailer's tongue weight", "how many hours between greasing my tractor"):
        said = truck_facts.truck_rule(words)
        assert said is None or not said.startswith(("Empty trailers", "Tractor hours")), words
    assert truck_facts.trip_cost(E(), "getting 25 miles to the gallon, how much for 100 miles").startswith(
        "100 miles at 25 mpg")
    assert truck_facts.trip_cost(E(), "my truck gets 17 miles per gallon and gas is $3.10, how much to drive 200 "
                                      "miles").startswith("200 miles at 17 mpg: about 11.8 gallons, $36.47 at $3.10")
    for words in ("how many bales per acre", "how many bales from 3 acres", "how much seed for my lawn",
                  "how much seed for 2 acres"):
        assert _route(words) == ("land_sum", True), words
    for words in ("how much hay does a cow eat", "how much does a bale of hay cost", "how much does it cost to land a "
                  "job", "how much does it cost to fence an acre of pasture", "how much tomato seed per acre",
                  "clover seed per acre"):
        assert land_sums.land_sum(E(), words) is None, words
        assert _route(words) != ("land_sum", True), words
    assert land_sums.land_sum(E(), "how many bags of mulch for 12 beds 4x8").startswith("For 384 sq ft at 3 inches")
