"""
tests.test_twenty_ninth_sweep
===============================

A sweep of making and producing (2026-12-01): the jars a bushel makes and the bushels his jars take, from the USDA
guide's yields (core/canning_yield.py), a soap batch's lye from the oils he says, worked out by the soap lye
calculator (core/soap_said.py, core/eng_calcs), "what's my profit on a cutting board?" to the product's margin, and
the briefing's homestead line (core/morning_briefing.homestead_line).
Placeholder figures only.
"""

from __future__ import annotations

from core import assistant_turn, canning_yield, soap_said


def _route(words):
    """The first own-tool route his words take, or None."""
    return next((name for name, pattern, _ in assistant_turn._OWN_TOOLS if pattern.search(words)), None)


def test_a_bushel_s_jars_and_the_bushels_a_number_of_jars_takes():
    said = canning_yield.say(None, "how many jars do I need for a bushel of tomatoes?")
    assert said.startswith("A bushel of tomatoes (53 lb) makes about 15 to 21 quarts")
    assert "20 to 30 pints" in canning_yield.say(None, "how many pints does a bushel of peppers make?")
    assert canning_yield.say(None, "how many bushels of tomatoes for 40 quarts?").startswith(
        "For 40 quarts of tomatoes: about 1.9 to 2.7 bushels (101 to 142 lb)")
    assert "2 bushels of peaches (96 lb) make about 32 to 48 quarts" in canning_yield.say(
        None, "how many quarts from 2 bushels of peaches?")
    assert canning_yield.food_in("a bushel of sweet potatoes") == "sweet potatoes"
    assert canning_yield.say(None, "a bushel of okra").startswith("Which food?")


def test_a_soap_batch_s_lye_from_his_oils_in_his_unit():
    """The lye and water from his oils, said in his unit with the grams beside it (the review: never to a tenth)."""
    assert soap_said.oils_in("24 oz lard, 6 oz of coconut oil and 2 oz castor")[0] == \
        {"coconut": (6.0, "oz"), "lard": (24.0, "oz"), "castor": (2.0, "oz")}
    said = soap_said.say(None, "how much lye do I need for 24 oz lard, 6 oz coconut and 2 oz castor at 8% superfat?")
    assert said.startswith("For 6 oz coconut, 24 oz lard, 2 oz castor: 4.29 oz (121.7 g) of lye (sodium hydroxide, "
                           "100% pure) in 12.16 oz (344.7 g) of water, at 8% superfat.")
    assert "never water to lye" in said and "This is a draft calculation." in said
    assert soap_said.say(None, "how much lye do I need for a batch of soap?").startswith(
        "A starter bar from your own lard (24 oz lard, 6 oz coconut, 2 oz castor): 4.43 oz (125.7 g) of lye")


def test_the_routes_take_them_and_leave_a_drain_s_lye_and_his_jars_on_hand():
    for words, name in (("how many jars do I need for a bushel of tomatoes?", "canning_yield"),
                        ("how many bushels of tomatoes for 40 quarts?", "canning_yield"),
                        ("how much lye do I need for a batch of soap?", "soap_lye_said"),
                        ("what's my profit on a cutting board?", "product_margin")):
        assert _route(words) == name, words
    assert _route("how many jars do I have?") != "canning_yield"


def test_the_briefing_says_the_homestead_s_day(monkeypatch):
    """The status report and morning briefing (a sweep, 2026-12-01: it said his list and missions, nothing of the
    homestead): what tonight's weather means for what's planted and kept, and the hens' week of eggs."""
    from datetime import datetime

    from core import morning_briefing

    monkeypatch.setattr("core.weather.card", lambda context, fetch=None: {"text": "kept"})
    monkeypatch.setattr("core.weather_watch.watch", lambda context, today=None, fetch=None, forecast=None: [
        {"text": "Frost tonight (31°F): cover the tomatoes."}])
    monkeypatch.setattr("core.egg_sales.flock_numbers", lambda context, today=None: (6, 38.0, 150.0, 20.0))
    assert morning_briefing.homestead_line(None, datetime(2026, 5, 1, 7)) == \
        "Frost tonight (31°F): cover the tomatoes. The hens laid 38 eggs in the last 7 days."
    monkeypatch.setattr("core.weather.card", lambda context, fetch=None: {})
    monkeypatch.setattr("core.egg_sales.flock_numbers", lambda context, today=None: (0, 0, 0, 0))
    assert morning_briefing.homestead_line(None, datetime(2026, 5, 1, 7)) == ""
    monkeypatch.setattr("core.weather.card", lambda context, fetch=None: {"text": "kept"})
    assert morning_briefing.homestead_line(None, datetime(2026, 5, 1, 7), weather_too=False) == ""
