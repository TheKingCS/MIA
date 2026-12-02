"""
tests.test_review_of_sweeps_forty_to_three
============================================

A fresh review of sweeps 40 to 43 (2026-12-01) found answers that misread his words: "does" read as a goat, a cage's
size as a weight, a breeding year ignored, a planned breeding and a long-ago one said as past due, a leap day that
crashed, a vet bill due taken as a due date; a 2 ft deep bed read as 2 inches and compost worked into soil read as a
fill; water "a day" as a one-day store; "8 oz candles" as eight; a generator's run taken as food safety; two rows of
seed potatoes as one; chia seed and pickled beets taken as the garden's; only the first of two boards counted. Each is
checked here, with the money sweep's bills asked plainly (core/bills_said.py).
"""

from __future__ import annotations

from datetime import date
from types import SimpleNamespace

from core import (animal_facts, assistant_turn, bills_said, garden_facts, homestead_sums, more_sums, outage_plan,
                  shop_sums, soap_said)
from core.assistant_toolbox_actions import _board_feet

TODAY = date(2026, 12, 1)


def test_the_animal_named_is_the_one_asked_about_and_its_dates_read_right():
    """A sow's piglets, a pig's and a rabbit's space; a stated year, a planned breeding, a long-ago one, a leap day."""
    assert animal_facts.say(None, "how many piglets does a sow have?", TODAY).startswith("A pig usually has 8 to 12")
    assert animal_facts.say(None, "how much space does a pig need?", TODAY).startswith("A pig needs about 50 square")
    assert animal_facts.say(None, "how big a cage does a rabbit need?", TODAY).startswith("A rabbit needs a cage")
    assert animal_facts.bred_on("bred may 1st 2025", TODAY) == date(2025, 5, 1)
    assert animal_facts.say(None, "my sow will be bred on december 15, when will she be due?", TODAY).startswith(
        "Bred December 15 as planned, she'll be due about April 8, 128 days from now")
    assert "she'll have given birth by now" in animal_facts.say(None, "my goat was bred on March 3, when is she due?",
                                                                TODAY)
    assert animal_facts.say(None, "my goat was bred on feb 29, when is she due?", date(2027, 2, 10)).startswith(
        "A goat carries about 150 days")
    assert assistant_turn._own_tool_for(SimpleNamespace(), "my cat was bred, the vet visit is due 12/15") is None
    assert animal_facts.say(None, "how much does a sheep weigh?", TODAY).startswith("Sheep, grown:")


def test_a_bed_s_depth_compost_in_soil_a_day_s_water_and_candles():
    """2 deep is feet; compost in soil is compost; water a day is a rate; an 8 oz candle is one; pillars aren't jars."""
    assert more_sums.compost_needed(None, "how much soil for a 4 by 8 by 2 raised bed?").startswith(
        "To fill 32 square feet 24 inches deep: 64 cubic feet")
    assert more_sums.compost_needed(None, "how much soil for a 4 foot by 8 foot by 2 foot raised bed?").startswith(
        "To fill 32 square feet 24 inches deep")
    assert more_sums.compost_needed(None, "how much compost should i add to the soil for a 10 by 20 garden?").startswith(
        "For those 200 square feet, an inch to two a year")
    assert homestead_sums.water_to_store(None, "how much water does a family need a day?").startswith(
        "A gallon a person a day")
    assert shop_sums.candle_wax(None, "how much wax for 8 oz candles?").startswith("For 1 candle in an 8 oz jar:")
    assert shop_sums.candle_wax(None, "how much wax for 2 dozen candles?").startswith("For 24 candles")
    assert shop_sums.candle_wax(None, "how much wax for 100 tealight candles?").startswith(
        "This works out soy wax for container candles.")


def test_a_generator_seeds_pickles_boards_stain_and_soap():
    """Each found by the review, now its own; a fresh bar handled with gloves."""
    assert not outage_plan._FOOD_ASK.match("how long can my generator run the freezer during an outage?")
    assert outage_plan._FOOD_ASK.match("how long will food last in the fridge if the power goes out?")
    assert garden_facts.garden_numbers(None, "how much seed potato do I need for 2 rows of 25 feet?").startswith(
        "For 50 feet of row: about 5 lb")
    for words in ("how long do chia seeds last?", "how long do pickled beets take to be ready?",
                  "how long do tomato seeds take to grow?"):
        assert assistant_turn._own_tool_for(SimpleNamespace(), words) is None, words
    assert _board_feet(None, {"question": "how many board feet in a 2x6x8 and 3 2x4x10s?"}).endswith(
        "28 board feet in all.")
    assert "about 1 gallon of stain" in shop_sums.paint_needed(None, "how much stain for a 10x12 deck?")
    assert "with gloves" in soap_said.CURE


def test_his_bills_asked_plainly_and_his_rate_kept(monkeypatch):
    """A car payment from his debts, subscriptions, the biggest bill by its month, his rate set by his words."""
    bills = [SimpleNamespace(name="Netflix", amount=15.0, category="Entertainment", recurrence="monthly", notes="",
                             still_using_on=""),
             SimpleNamespace(name="Car Insurance", amount=900.0, category="Insurance", recurrence="yearly", notes="",
                             still_using_on=""),
             SimpleNamespace(name="Electric", amount=120.0, category="Utilities", recurrence="monthly", notes="",
                             still_using_on="")]
    debts = [SimpleNamespace(name="Truck Loan", balance=18250.0, interest_rate=6.9, minimum_payment=455.0)]
    context = SimpleNamespace(budget=SimpleNamespace(all_bills=lambda: bills, all_debts=lambda: debts))
    said = bills_said.say(context, "how much is my car payment?")
    assert "Car Insurance: $900.00 a year (about $75.00 a month)" in said and "Truck Loan: $455.00 a month" in said
    assert bills_said.say(context, "what subscriptions do I have?").startswith("1 subscription, about $15.00 a month")
    assert bills_said.say(context, "what's my biggest bill?").startswith("Electric, $120.00 a month.")
    assert bills_said.say(context, "how much is my phone bill?").startswith("I don't have a phone bill")
    kept = {}
    monkeypatch.setattr("core.person_settings.put", lambda c, k, v: kept.update({k: v}))
    assert bills_said.set_rate(context, "my rate is $35 an hour") == \
        "Kept: your rate is $35.00 an hour. I'll price your builds, goods and quotes with it."
    assert kept == {"workshop.labor_rate_per_hour": 35.0}
    for words, name in (("how much is my car payment?", "bills_said"), ("what subscriptions do I have?", "bills_said"),
                        ("what's my biggest bill?", "bills_said"), ("my rate is $35 an hour", "set_hourly_rate")):
        assert next(n for n, p, _ in assistant_turn._OWN_TOOLS if p.search(words)) == name, words
