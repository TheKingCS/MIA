"""
tests.test_forty_fifth_sweep
==============================

A life sweep (2026-12-01): the calories and protein in an amount of a food from MIA's own USDA food table, with the
food it matched said (core/nutrition_said.py), never his own meals' (those stay core/meals_said's); and "when's my
next appointment?" as the soonest event alone (core/calendar_move.listing); and the follow-ups to the day's
choices, a food and a count made whole (core/follow_through._swap_choice).
"""

from __future__ import annotations

from datetime import date
from types import SimpleNamespace as N

import pytest

from core import assistant_turn, calendar_move, food_table, nutrition_said


def _route(words):
    """The first own-tool route his words take, or None."""
    return next((name for name, pattern, _ in assistant_turn._OWN_TOOLS if pattern.search(words)), None)


def test_the_amount_and_the_food_read_from_his_words():
    """A dozen, a pound of, 100 g of; his own diet or day is never a food."""
    assert nutrition_said.parse("how many calories in a dozen eggs?") == (12.0, "", "eggs")
    assert nutrition_said.parse("how many calories in a pound of potatoes?") == (1.0, "lb", "potatoes")
    assert nutrition_said.parse("how much protein in 100 g of chicken breast?") == (100.0, "g", "chicken breast")
    assert nutrition_said.parse("how many calories in my diet?") is None
    assert nutrition_said.parse("how many calories did I eat today?") is None


@pytest.mark.skipif(not food_table.available(), reason="the food table isn't on this checkout")
def test_a_food_s_nutrition_from_the_table_with_its_match_said():
    """The dozen eggs' calories and protein, the USDA food it matched named; an unknown food said as unknown."""
    said = nutrition_said.say(None, "how many calories in a dozen eggs?")
    assert said.startswith('A dozen eggs (about 528 g, as USDA\'s "Egg, whole, raw, fresh"): about 755 calories, 66.5 g')
    assert nutrition_said.say(None, "how many calories in a zorblax?").startswith("I don't have \"zorblax\"")


def test_the_next_appointment_is_the_soonest_one_alone():
    """Only the next event, its day said plainly. Its day is said in words since sweep 280."""
    events = [N(title="Dentist", date="2026-12-09", time="10:00", recurrence=None),
              N(title="Feed store", date="2026-12-03", time="", recurrence=None)]
    said = calendar_move.listing(events, "when's my next appointment?", today=date(2026, 12, 2))
    assert said == "Your next one: 'Feed store' is tomorrow (Thursday, Dec 3)."
    for words, name in (("how many calories in a dozen eggs?", "nutrition_in"),
                        ("when's my next appointment?", "list_calendar_events")):
        assert _route(words) == name, words
    assert _route("how many calories did I eat today?") != "nutrition_in"


def test_follow_ups_to_the_choices_a_food_and_a_count_made_whole():
    """"What about rabbits?" after goats or pigs, a log splitter after a tractor (buy or rent kept), a pound of
    potatoes after a dozen eggs, 24 after 12 candles; "2 goats and a horse" still unclear."""
    from core.follow_through import merged

    assert merged("should I get goats or pigs?", "rabbits") == "should I get rabbits?"
    assert merged("should I buy a tractor?", "a log splitter") == "should I buy a log splitter?"
    assert merged("should I buy or rent a tiller?", "a chipper") == "should I buy or rent a chipper?"
    assert merged("how many calories in a dozen eggs?", "a pound of potatoes") == \
        "how many calories in a pound of potatoes?"
    assert merged("how much wax for 12 candles?", "24") == "how much wax for 24 candles?"
    assert merged("should I call the vet?", "tomorrow") is None
    assert merged("how much hay for 2 goats and a horse?", "3") is None
