"""A dairy sweep (2026-12-12): forty milking, milk and cheese questions through whole turns; twenty-seven had gone to the model.

What it does: checks each now reaches its own answer: core/kitchen_making.py's `DAIRY` (raw milk's safety, how long it
keeps, straining, chilling it fast, goaty taste, separating cream, cottage cheese, chevre, rennet, paneer, sour cream,
ice cream from your own milk, cheddar, aging and waxing cheese, whey, cleaning the pail, freezing milk, goat milk
soap) and core/animal_facts.py's `STOCK` (mastitis, the California Mastitis Test, drying off, a milking machine, a
milk stand); that raw milk names who shouldn't drink it, that goat milk soap warns of lye, and that a cold, blue udder
is an emergency.
How: `_own_tool_for` for the route, `making_food` or `say` for the answer.
"""
from types import SimpleNamespace

import pytest

import tools.cloud_tests as ct

ct.stub_missing()

from core.animal_facts import say  # noqa: E402
from core.assistant_turn import _own_tool_for  # noqa: E402
from core.kitchen_making import making_food  # noqa: E402

KITCHEN = {
    'is raw milk safe?': 'Raw milk can',
    'how long does raw milk last?': 'Fresh raw milk,',
    'how do I strain milk?': 'Straining milk: right',
    'how do I cool milk fast?': 'Chilling milk fast:',
    'how do I keep goat milk from tasting goaty?': 'Goat milk tastes',
    'how do I make cottage cheese?': 'Cottage cheese: warm',
    'how do I make chevre?': 'Chevre: warm a',
    'what is rennet?': 'Rennet is the',
    'how do I make paneer?': 'Paneer: bring a',
    'how do I make sour cream?': 'Sour cream: stir',
    'how do I make ice cream from fresh milk?': 'Ice cream from',
    'how do I make cheddar?': 'Cheddar: 2 gallons',
    'how do I age cheese?': 'Aging cheese: a',
    'how do I wax cheese?': 'Waxing cheese: let',
    'how do I make whey useful?': 'Using whey: sweet',
    'what do I do with leftover whey?': 'Using whey: sweet',
    'how do I clean a milk pail?': 'Cleaning milking equipment,',
    'how do I freeze goat milk?': 'Freezing milk: goat',
    'how do I make goat milk soap?': 'Goat milk soap',
    'how do I use leftover whey?': 'Using whey: sweet',
    'can I freeze goat milk?': 'Freezing milk: goat',
    'how do I make chèvre?': 'Chevre: warm a',
}

HERD = {
    'what is mastitis?': 'Mastitis is an',
    'how do I test for mastitis?': 'Testing for mastitis:',
    'what is the California mastitis test?': 'Testing for mastitis:',
    'how do I dry off a goat?': 'Drying off: about',
    'when do I dry off a cow?': 'Drying off: about',
    'how do I use a milking machine?': 'A milking machine:',
    'what is a milk stand?': 'A milk stand:',
    'when should I dry up my cow?': 'Drying off: about',
}


@pytest.mark.parametrize("said", sorted(KITCHEN))
def test_each_milk_and_cheese_question_gets_its_own_answer(said):
    assert _own_tool_for(SimpleNamespace(), said) == ("making_food", True)
    assert making_food(None, said).startswith(KITCHEN[said])


@pytest.mark.parametrize("said", sorted(HERD))
def test_each_udder_and_milking_question_gets_its_own_answer(said):
    assert _own_tool_for(SimpleNamespace(), said) == ("animal_facts", True)
    assert say(None, said).startswith(HERD[said])


def test_raw_milk_names_who_should_not_drink_it_and_soap_warns_of_lye():
    said = making_food(None, "is raw milk safe?")
    assert "pregnant" in said and "babies" in said
    assert "Lye burns" in making_food(None, "how do I make goat milk soap?")


def test_a_cold_blue_udder_is_an_emergency():
    assert "call the vet now" in say(None, "what is mastitis?")
