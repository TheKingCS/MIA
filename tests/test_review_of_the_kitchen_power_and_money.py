"""
tests.test_review_of_the_kitchen_power_and_money
==================================================

A fresh review of the kitchen, off-grid power and money sweeps (2026-12-02) found unsafe answers and misreadings:
raw-packed tomatoes and tomato mixtures given the in-water canning times, ground poultry given ground beef's 160 F,
an incubator's or an oven's temperature answered with a meat's, an overflow crashing a turn, four panels read as
one, only the first load counted, 6 V batteries read as 12, a 30 year mortgage read as $30, "5k" as $5, 2% a month
as 2% a year, "what percent of 80 is 20" reversed, a phone number worked out as a sum. Each case here is one it found.
"""

from __future__ import annotations

from types import SimpleNamespace

from core import assistant_turn, canning_times, kitchen_sums, money_math, power_sums


def _route(words):
    """The own-tool route his words take, or None."""
    return assistant_turn._own_tool_for(SimpleNamespace(), words)


def test_no_canning_time_for_untested_tomatoes_or_white_peaches():
    """Raw-packed, mixed, roasted, sun-dried and diced tomatoes, and white peaches: none; plain tomatoes still timed."""
    for words in ("how long to water bath tomatoes packed raw?", "raw pack tomatoes", "tomatoes and peppers",
                  "tomatoes with onions", "roasted tomatoes", "sun dried tomatoes", "diced tomatoes",
                  "how long to water bath white peaches?"):
        assert canning_times.food_in(words) is None, words
    assert canning_times.food_in("how long to water bath tomatoes?") == ("water", "whole tomatoes")


def test_safe_temperatures_for_ground_poultry_stuffing_game_seafood_and_raw():
    """Ground poultry 165, stuffed 165, jerky 160, tuna as fish, rabbit and venison 160, shellfish by look, tartare
    none; incubating, storing, thawing, winter and an oven's setting never routed here."""
    for words in ("chicken burger", "chicken meatballs", "turkey meatloaf", "meatloaf with turkey", "ground duck"):
        assert "ground poultry" in kitchen_sums.safe_temp(None, words) and "165 F" in kitchen_sums.safe_temp(None, words)
    assert "stuffing itself at 165 F" in kitchen_sums.safe_temp(None, "stuffed pork chop")
    assert "at 160 F" in kitchen_sums.safe_temp(None, "beef jerky")
    assert ": fish" in kitchen_sums.safe_temp(None, "tuna steak").replace("USDA): fish", ": fish")
    assert "160 F" in kitchen_sums.safe_temp(None, "rabbit") and "160 F" in kitchen_sums.safe_temp(None, "venison")
    assert "pearly and opaque" in kitchen_sums.safe_temp(None, "shrimp")
    assert kitchen_sums.safe_temp(None, "steak tartare").startswith("Eaten raw")
    for words in ("what temperature should chicken eggs be incubated at?", "what temperature should my hens be in "
                  "winter?", "what temperature should chicken be stored at?", "what temperature should chicken be "
                  "thawed at?", "what temperature should a turkey be roasted at?", "what temperature do I cook a chicken "
                  "at?"):
        assert _route(words) is None, words
    assert _route("what temperature should a turkey be cooked to?") == ("safe_temp", True)


def test_arithmetic_never_crashes_and_never_sums_a_lookalike():
    """Overflow said, a long chain refused, phone numbers, dates, 24/7 and a 2x4 never worked out; percents both
    ways."""
    assert money_math.arithmetic(None, "what is 999999 to the power of 60?") == "That's too big a number for me to work out."
    assert _route("what is 999999 to the power of 60?") == ("arithmetic", True)
    assert money_math.arithmetic(None, "what is " + " plus ".join(["1"] * 60)) is None
    for words in ("what is 1-800-555-1212?", "what is 555-1234", "what is 7-11", "what is 10-4", "what is 12/25",
                  "what is 24/7", "what is 9/11", "what is 2x4"):
        assert money_math.arithmetic(None, words) is None, words
    assert money_math.arithmetic(None, "what is 3/4") == "That's 0.75."
    assert money_math.arithmetic(None, "what percent of 80 is 20?") == "20 is 25% of 80."


def test_money_reads_the_balance_the_rate_and_the_time():
    """A mortgage's term never its balance, "5k", a rate by the month made yearly, a year and a half, the time
    after "in", a dozen bought and sold each."""
    assert money_math.payoff(None, "how long to pay off a 30 year mortgage of 300000 at 1800 a month").startswith(
        "$300,000 at $1,800 a month")
    assert money_math.payoff(None, "how long to pay off 5k at 200 a month").startswith("$5,000 at $200 a month")
    assert "2% a month (24% a year)" in money_math.payoff(
        None, "how long to pay off my credit card of 3000 at 2% a month paying 150 a month")
    assert money_math.payoff(None, "how long to pay off 0 at 200 a month") is None
    assert "about 1 month " in money_math.payoff(None, "how long to pay off 100 at 150 a month")
    assert money_math.interest(None, "what's the interest on 10k at 5% for 3 years").startswith("$10,000 at 5%")
    assert "for 1.5 years" in money_math.savings_growth(None, "if I save 500 a month how much will I have in a year "
                                                              "and a half")
    assert "for 3 years" in money_math.savings_growth(None, "if I start saving in 2 months 500 a month how much will I "
                                                            "have in 3 years")
    assert "$9 on 12" in money_math.markup(None, "what's my profit if I buy a dozen at 3 and sell 12 at 1 each")


def test_power_counts_panels_loads_and_6_volt_batteries():
    """Four panels times their watts, every load summed, 6 V read, a week made a day, DC without the inverter, a
    load's hours, a past run left alone, a big array split across controllers."""
    assert "For 1,200 W of panels" in power_sums.charge_controller(None, "what size charge controller for four 300 "
                                                                         "watt panels?")
    assert "for 150 W" in power_sums.battery_run(None, "how long will a 100 ah battery run a 50 watt light and a 100 "
                                                       "watt tv")
    assert "for 150 W" in power_sums.battery_run(None, "how long will a 100ah battery run 3 50w lights")
    assert "4 x 225 Ah batteries at 6 V hold 5,400 Wh" in power_sums.battery_run(
        None, "how long will four 6v golf cart batteries of 225ah run a 100 watt load")
    assert power_sums.battery_run(None, "how long did my 100ah battery run the 50 watt fridge yesterday?") is None
    assert "about a 375 W inverter" in power_sums.inverter_size(None, "what size inverter for 3 100 watt lights")
    assert "2,500 W running" in power_sums.inverter_size(None, "inverter for 1500 watts and a 1000 watt well pump")
    assert power_sums.inverter_size(None, "a 12v system with 400 watts of panels").startswith("What will it run")
    assert power_sums.amp_hours_needed(None, "how many amp hours do I need for 3 kwh a week").startswith("429 Wh a day")
    assert ", on DC:" in power_sums.amp_hours_needed(None, "1 kwh a day of dc loads")
    assert power_sums.amp_hours_needed(None, "a 500 watt load for 10 hours").startswith("5,000 Wh a day")
    assert "more than one controller" in power_sums.charge_controller(None, "charge controller for 10 kw of panels")


def test_milk_honey_and_bread_amounts():
    """A gallon of cream, pounds of cheddar routed, frames counted with no size, no zero loaves."""
    assert kitchen_sums.from_milk(None, "how much butter from a gallon of cream?").startswith("4 quarts of heavy cream")
    assert _route("how much milk for 2 pounds of cheddar?") == ("from_milk", True)
    assert "about 60 to 80 lb if they're deeps" in kitchen_sums.honey_a_frame(None, "how much honey from 10 frames")
    assert kitchen_sums.bread_yeast(None, "how much yeast for 0 loaves").startswith("How many loaves?")
