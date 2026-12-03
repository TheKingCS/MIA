"""
tests.test_hundred_third_sweep
================================

Heat and power sources (2026-12-02): a greenhouse's heat, a creek's micro hydro, a wind turbine's month and a
deep-cycle battery's years each went to the model; now a greenhouse's heat is core/house_sums.greenhouse_heat's
(through core/eng_calcs' greenhouse_heat), and the other three are core/power_sums' micro_hydro, wind_power and
battery_life.
"""

from __future__ import annotations

from types import SimpleNamespace as E

from core import assistant_turn, house_sums, power_sums


def _route(words):
    """The own-tool route his words take, or None."""
    return assistant_turn._own_tool_for(E(), words)


def test_a_greenhouses_heat():
    """A hoop greenhouse's covering for its size, its loss through the covering said (double and single poly when
    none is), a night's propane and wood; a house's heater never; the size and temperatures said are used."""
    for words in ("how much does a greenhouse cost to heat?", "how much does it cost to heat a greenhouse?",
                  "how much propane to heat a 12 by 24 greenhouse?", "how much wood to heat a greenhouse?",
                  "what size heater for my greenhouse?", "how much propane does a 10x12 greenhouse use?",
                  "how much propane to keep a greenhouse at 50 degrees on a 20 degree night?",
                  "how much does it take to heat a 20 by 48 hoop house to 45 degrees on a 0 degree night with twin wall?"):
        assert _route(words) == ("house_rule", True), words
    said = house_sums.house_rule("how much propane to heat a 12 by 24 greenhouse?")
    assert said.startswith("A 12 by 24 hoop greenhouse has about 565 sq ft of covering. Holding 40 F inside on a 10 F "
                           "night, double poly loses about 11,865 BTU an hour (single poly about 19,493)")
    assert "about 2.2 gallons of propane" in said and "45 lb of dry hardwood" in said
    assert house_sums.house_rule("how much does a greenhouse cost to heat?").startswith("For example, a 10 by 12 hoop")
    worked = house_sums.house_rule("how much does it take to heat a 20 by 48 hoop house to 45 degrees on a 0 degree "
                                   "night with twin wall?")
    assert worked.startswith("A 20 by 48 hoop greenhouse has about 1,822 sq ft of covering. Holding 45 F inside on a 0 F "
                             "night, twin-wall polycarbonate loses about 49,194 BTU an hour")
    assert _route("what size heater do I need for my house?") is None
    assert house_sums.greenhouse_heat("how do I start seeds in a greenhouse?") is None


def test_a_creeks_micro_hydro():
    """Head times flow over 10 in watts, its day and month; the rule and how to measure without them; a price, water or
    fishing never."""
    for words in ("how much power can I get from my creek?", "can I make power from my creek?",
                  "how much power from a micro hydro?",
                  "how much power will a micro hydro with 50 feet of head and 30 gpm make?"):
        assert _route(words) == ("micro_hydro", True), words
    assert power_sums.micro_hydro(E(), "a micro hydro with 50 feet of head and 30 gpm").startswith(
        "At 50 ft of head and 30 gallons a minute: about 150 W, 3.6 kWh a day")
    assert power_sums.micro_hydro(E(), "can I make power from my creek?").startswith("Micro hydro makes about the feet")
    for words in ("how much does a hydro turbine cost?", "how much water is in my creek?", "can I fish in my creek?"):
        assert _route(words) != ("micro_hydro", True), words


def test_a_wind_turbines_month():
    """Its month at the wind said, else at 8, 10 and 12 mph; its price never."""
    for words in ("how much does a wind turbine make?", "how much power does a 2 kw wind turbine make at 11 mph?",
                  "is a wind turbine worth it?"):
        assert _route(words) == ("wind_power", True), words
    assert power_sums.wind_power(E(), "how much power does a 2 kw wind turbine make at 11 mph?").startswith(
        "A 2,000 W turbine at a 11 mph average makes about 219 kWh a month")
    assert power_sums.wind_power(E(), "how much does a wind turbine make?").startswith(
        "A 1,000 W turbine makes at a 8 mph average about 36 kWh a month")
    assert _route("how much does a wind turbine cost?") != ("wind_power", True)


def test_a_batterys_years():
    """By its kind, else each; "how long will my battery last" stays his battery's hours."""
    for words, start in (("how long does a deep cycle battery last?", "A deep-cycle battery's life by its kind"),
                         ("how long do lithium batteries last?", "Lithium iron phosphate"),
                         ("how many years does a golf cart battery last?", "Flooded lead-acid"),
                         ("what's the lifespan of a lifepo4 battery?", "Lithium iron phosphate")):
        assert _route(words) == ("battery_life", True), words
        assert power_sums.battery_life(E(), words).startswith(start), words
    assert _route("how long will my battery last?") == ("battery_hours", False)


def test_what_the_review_found():
    """A creek's pump, depth, pond or money; a tree or a city's wind; a phone's or a car's battery; a fish tank or a
    brooder in the greenhouse: none routed. Temperatures read in more shapes, an odd size asked again, single poly
    named whole."""
    for words in ("can I make my creek deeper", "can I make my stream into a pond", "can I make money off my creek",
                  "how much power does my creek pump use", "how much energy does a stream lose",
                  "how much power does my well pump use near the creek",
                  "how much wind power does it take to knock down a tree",
                  "how many wind turbines does it take to power a city",
                  "what is the life of a phone battery", "what is the lifespan of my car battery",
                  "what size heater do I need for my fish tank in the greenhouse",
                  "how much propane do i need to heat the brooder in the greenhouse"):
        assert _route(words) is None, words
    assert "Holding 45 F inside on a 20 F night" in house_sums.house_rule(
        "heat a 12 by 24 greenhouse at 45 degrees when it's 20 degrees outside")
    assert "Holding 40 F inside on a 5 F night" in house_sums.house_rule(
        "how much propane to heat my greenhouse when it's 5 outside")
    assert "Holding 32 F inside on a 20 F night" in house_sums.house_rule("heat my greenhouse above 32 on a 20 degree night")
    assert house_sums.house_rule("heat a 2 by 3 greenhouse").startswith("What size is the greenhouse, in feet?")
    assert "(single poly about 19,493)" in house_sums.house_rule("how much propane to heat a 12 by 24 greenhouse?")
    assert "wears out in months" in power_sums.battery_life(E(), "how long does a deep cycle battery last?")
