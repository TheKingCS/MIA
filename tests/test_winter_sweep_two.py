"""A winter sweep two (2026-12-11): forty winter questions, house, road, body, garden and stock, through whole turns.

What it does: checks that the twenty-eight that went to the model reach offgrid_rules' `WINTER` or animal_facts and get
their own answer (a goat in winter never a gestation, "too cold" still the COLD table's), with the dangers said: carbon
monoxide for a heater indoors, the emergency number for hypothermia, never climbing a snowy roof. How: `_own_tool_for`
for the route, the table's own function for the answer.
"""
from types import SimpleNamespace

import pytest

from core import animal_facts, offgrid_rules
from core.assistant_turn import _own_tool_for

OFFGRID = {
    "how do I winterize an outdoor faucet?": "Winterizing an outdoor faucet",
    "how do I keep a stock tank from freezing?": "Keeping a stock tank",
    "how do I heat one room in a power outage?": "Heating one room",
    "is it safe to use a propane heater indoors?": "Propane or kerosene heaters indoors",
    "how do I keep my car from freezing?": "Getting a car ready for winter",
    "how do I drive on ice?": "Driving on ice",
    "what do I do if my car slides on ice?": "If the car slides on ice",
    "how do I melt ice on my driveway without salt?": "Melting ice without rock salt",
    "is rock salt bad for concrete?": "Rock salt and concrete",
    "how do I prevent ice dams?": "Ice dams",
    "how do I remove snow from my roof?": "Getting snow off a roof",
    "how much snow can a roof hold?": "How much snow a roof holds",
    "what are the signs of hypothermia?": "Hypothermia's signs",
    "how do I dress for cold weather?": "Dressing for the cold",
    "how do I layer clothes for winter?": "Dressing for the cold",
    "how do I warm up cold hands fast?": "Warming cold hands",
    "how do I keep my feet warm?": "Keeping feet warm",
    "how do I start a car in extreme cold?": "Starting a car in extreme cold",
    "how do I keep my phone battery from dying in the cold?": "Keeping a phone's battery",
    "how do I keep pipes from freezing in a mobile home?": "A mobile home's pipes",
    "how do I overwinter a fig tree?": "Overwintering a fig",
    "how do I overwinter geraniums?": "Overwintering geraniums",
    "how do I store dahlia tubers?": "Storing dahlia tubers",
    "how do I mulch for winter?": "Mulching for winter",
    "how do I prepare for a power outage in winter?": "In a power outage"
}
ANIMALS = {
    "how do I care for goats in winter?": "Goats and sheep in winter",
    "do horses need blankets in winter?": "Horse blankets",
    "how do I keep bees warm in winter?": "Getting bees ready for winter",
    "do chickens need heat in winter?": "Chickens don't need heat"
}


@pytest.mark.parametrize("said", sorted(OFFGRID))
def test_each_winter_question_gets_its_own_answer(said):
    assert _own_tool_for(SimpleNamespace(), said) == ("offgrid_rule", True)
    assert offgrid_rules.offgrid_rule(SimpleNamespace(), said).startswith(OFFGRID[said])


@pytest.mark.parametrize("said", sorted(ANIMALS))
def test_each_winter_stock_question_gets_its_own_answer(said):
    assert _own_tool_for(SimpleNamespace(), said) == ("animal_facts", True)
    assert animal_facts.say(None, said).startswith(ANIMALS[said])


def test_the_dangerous_winter_answers_say_their_danger():
    heater = offgrid_rules.offgrid_rule(None, "is it safe to use a propane heater indoors?")
    assert "carbon monoxide" in heater and "emergency number" in heater
    assert "emergency number" in offgrid_rules.offgrid_rule(None, "what are the signs of hypothermia?")
    assert "never climbing" in offgrid_rules.offgrid_rule(None, "how do I remove snow from my roof?")


def test_a_battery_bank_in_the_cold_is_not_told_about_phones():
    said = offgrid_rules.offgrid_rule(None, "how do I keep my battery bank warm in winter?") or ""
    assert "phone" not in said.lower()
