"""A butchering sweep (2026-12-12): forty butchering and meat questions through whole turns; twenty-four had gone to the model.

What it does: checks each now reaches core/kitchen_making.py's `MEAT` with its own answer (scalding and resting a
chicken, butchering and scraping a hog, hanging weight, dry aging, fat in sausage, stuffing casings, curing a ham,
pink curing salt and its dose, vacuum sealing, grinding, beef's and a hog's cuts, head cheese, a turkey, a duck, a
goat or lamb, corned beef, pemmican, curing without a fridge, pastrami), and that "how long should beef hang?" reaches
core/butchering.py's hang_time; that the curing salt's dose is 1 level teaspoon per 5 lb and says it's poisonous in
excess, that curing without a fridge says cold weather, and that a sealed raw cut still needs the cold.
How: `_own_tool_for` for the route, `making_food` for the answer.
"""
from types import SimpleNamespace

import pytest

import tools.cloud_tests as ct

ct.stub_missing()

from core.assistant_turn import _own_tool_for  # noqa: E402
from core.kitchen_making import making_food  # noqa: E402

ROUTED = {
    'what temperature to scald chickens?': 'Scalding a chicken:',
    'how do I scald a chicken for plucking?': 'Scalding a chicken:',
    'how long should chicken rest before freezing?': 'Resting a home-butchered',
    'how do I butcher a pig at home?': 'Butchering a hog',
    'how do I scrape a pig?': 'Scraping a hog:',
    'what is hanging weight?': 'Hanging weight is',
    'what is dry aging beef?': 'Aging beef: a',
    'what is the ratio of fat to lean in sausage?': 'Fat in sausage:',
    'how do I stuff sausage casings?': 'Stuffing sausage: rinse',
    'how do I cure a ham?': 'Curing a ham:',
    'what is pink curing salt?': 'Pink curing salt',
    'how much curing salt per pound of meat?': 'Curing salt for',
    'how do I vacuum seal meat?': 'Vacuum sealing meat:',
    'how do I grind my own meat?': 'Grinding meat: cube',
    'what cuts of beef are there?': "Beef's main (primal)",
    'what cuts do I get from a pig?': "A hog's cuts:",
    'how do I make head cheese?': 'Head cheese (souse):',
    'how do I butcher a turkey?': 'Processing a turkey:',
    'how do I butcher a duck?': 'Processing a duck',
    'how do I butcher a goat?': 'Processing a goat',
    'how do I make corned beef?': 'Corned beef: a',
    'how do I make pemmican?': 'Pemmican: lean meat',
    'how do I salt cure meat without a fridge?': 'Salt-curing meat without',
    'how do I make pastrami?': 'Pastrami: corned beef',
    'what is prague powder?': 'Pink curing salt',
    'how do I butcher a lamb?': 'Processing a goat',
    'how do I dry age beef?': 'Aging beef: a',
    'how do I grind venison?': 'Grinding meat: cube',
}


@pytest.mark.parametrize("said", sorted(ROUTED))
def test_each_butchering_question_gets_its_own_answer(said):
    assert _own_tool_for(SimpleNamespace(), said) == ("making_food", True)
    assert making_food(None, said).startswith(ROUTED[said])


def test_beef_hanging_time_goes_to_the_butchering_sums():
    assert _own_tool_for(SimpleNamespace(), "how long should beef hang?") == ("hang_time", True)


def test_curing_salt_gives_its_exact_dose_and_warns_it_is_poisonous():
    said = making_food(None, "how much curing salt per pound of meat?")
    assert "1 level teaspoon per 5 lb" in said and "poisonous" in said
    assert "Himalayan" in making_food(None, "what is pink curing salt?")


def test_curing_without_a_fridge_needs_cold_weather_and_sealed_meat_still_needs_cold():
    assert "winter" in making_food(None, "how do I salt cure meat without a fridge?")
    assert "botulism" in making_food(None, "how do I vacuum seal meat?")


def test_a_dry_aged_steak_and_a_smoked_ham_are_left_to_their_own_answers():
    assert _own_tool_for(SimpleNamespace(), "how do I dry age a steak?") is None
    assert making_food(None, "how do I smoke a ham?").startswith("Smoking a ham")
    assert making_food(None, "how do I make bacon at home?").startswith("Curing bacon")
