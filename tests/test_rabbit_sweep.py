"""A rabbit sweep (2026-12-12): forty rabbit questions through whole turns; nineteen had gone to the model, and "why did my doe eat her babies?" got a goat's pregnancy.

What it does: checks each now reaches its own answer in core/animal_facts.py's `RABBITS` (feed amounts, hay only,
winter, kits' eyes, the nest box's day, false pregnancy, snuffles, ear mites, RHDV2, coccidiosis, sore
hocks, nails, manure, pasture, angoras, chickens, telling a doe is pregnant); that a doe eating her babies reaches the
older rabbit row, not a goat's; that RHDV2 says it's reportable; and that tanning a rabbit hide reaches
core/making_facts's outline.
How: `_own_tool_for` for the route, `stock_answer` for the answer.
"""
from types import SimpleNamespace

import pytest

import tools.cloud_tests as ct

ct.stub_missing()

from core.animal_facts import stock_answer  # noqa: E402
from core.assistant_turn import _own_tool_for  # noqa: E402

ROUTED = {
    'how much feed does a rabbit eat?': 'Feeding a rabbit',
    'can rabbits eat hay only?': 'Rabbits can live on go',
    'should rabbits live in a colony?': 'A rabbit colony is rabbits',
    'how do I keep rabbits warm in winter?': 'Rabbits handle cold far better',
    'when do kits open their eyes?': 'Kits open their eyes a',
    'when do I put the nest box in?': 'Put the nest box in on',
    'what is a false pregnancy in rabbits?': 'A false pregnancy in a doe',
    'what is snuffles in rabbits?': 'Snuffles is Pasteurell',
    'what is ear mites in rabbits?': 'Ear mites in rabbits',
    'what is RHDV?': 'RHDV2 (rabbit hemorrha',
    'what is coccidiosis in rabbits?': 'Coccidiosis in rabbits',
    'what is sore hocks?': 'Sore hocks',
    'how do I trim rabbit nails?': "Trimming a rabbit's nails",
    'what do I do with rabbit manure?': 'Rabbit manure is a cold manure',
    'can I put rabbit manure straight on the garden?': 'Rabbit manure is a cold manure',
    'how do I raise rabbits on pasture?': 'Rabbits on pasture',
    'how do I raise angora rabbits?': 'Angora rabbits grow wo',
    'how do I harvest angora wool?': 'Angora rabbits grow wo',
    'can rabbits and chickens live together?': 'Rabbits and chickens together',
    'how do I tell if a rabbit is pregnant?': 'Telling if a doe is pregnant',
    'why did my doe eat her babies?': 'A doe eating her kits',
}


@pytest.mark.parametrize("said", sorted(ROUTED))
def test_each_rabbit_question_gets_its_own_answer(said):
    assert _own_tool_for(SimpleNamespace(), said) == ("animal_facts", True)
    assert stock_answer(said).startswith(ROUTED[said])


def test_rhdv2_is_reportable_and_a_rabbit_hide_reaches_the_tanning_outline():
    assert "reportable" in stock_answer("what is RHDV?")
    assert _own_tool_for(SimpleNamespace(), "how do I tan rabbit hides?") == ("making_rule", True)
