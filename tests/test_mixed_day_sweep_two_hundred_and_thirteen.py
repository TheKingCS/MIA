"""A two-hundred-and-thirteenth mixed day (2026-12-19): the house and its upkeep.

What it is: sweep 213 found "the fridge is making a buzzing noise" answered first with how long food keeps in an
outage, "I paid the plumber 180 dollars" only noted (so "how much did I spend on house repairs" found nothing),
"there's a leak under the bathroom sink" and "the furnace isn't kicking on" going to the model.
What it does: checks a noisy fridge that's still cold starts with the fans (a warm one, or a freezer, keeps the food first), a trade
paid is spending under Maintenance, and the sink leak and the furnace reach their fixes. How: core/home_trouble's
"freezer noise" row, `_PAID_TRADE` and `_SPENT_ON` in core/assistant_turn, and core/house_fixes.
"""

import re

from core import assistant_turn as turn
from core import home_trouble, house_fixes


def test_a_noisy_fridge_still_cold_starts_with_the_fans_and_a_freezer_keeps_the_meat_first():
    assert home_trouble.reply("the fridge is making a buzzing noise").startswith("A noisy fridge")
    assert home_trouble.reply("the fridge is really loud").startswith("A noisy fridge")
    assert home_trouble.reply("the freezer is really loud").startswith("Keep the door shut")  # the meat first
    assert home_trouble.reply("the freezer is making a noise and it's warm").startswith("Keep the door shut")
    assert home_trouble.reply("the fridge isn't cold").startswith("Keep the door shut")


def test_a_trade_paid_is_house_repair_spending():
    found = turn._PAID_TRADE.match("I paid the plumber 180 dollars")
    assert found.group("who") == "plumber" and found.group("a") == "180"
    found = turn._PAID_TRADE.match("paid $90 to the electrician yesterday")
    assert found.group("who2") == "electrician" and found.group("day") == "yesterday"
    assert not turn._PAID_TRADE.match("I paid the man 50 dollars")
    category = next(c for c, words in turn._SPENT_ON if re.search(words, "the roofer", re.I))
    assert category == "Maintenance"


def test_a_leak_under_the_sink_and_a_furnace_reach_their_fixes():
    words = "there's a leak under the bathroom sink"
    assert "house_fix" in [n for n, p, _w in turn._OWN_TOOLS if p.search(words)]
    assert house_fixes.house_fix(None, words).startswith("A leak under a sink")
    assert house_fixes.house_fix(None, "the furnace isn't kicking on").startswith("A furnace that won't come on")
