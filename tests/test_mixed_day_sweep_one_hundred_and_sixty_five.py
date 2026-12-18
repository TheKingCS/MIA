"""A hundred-and-sixty-fifth mixed day (2026-12-18): everyday money said as it is.

What it is: money sentences that went to the model ("I spent too much money this week", "I'm broke until Friday", "I
forgot to pay the phone bill", "I'm saving for a tractor"), some with a core/money_rules row its routes didn't reach
and most with none (`TROUBLES_TWO`). What it does: checks each reaches money_rule with its own answer, with no "$"
written in (money goes through `core.region.money`), that nearby sentences (saving seeds, taxes done, paying a brother
back) aren't routed there, and that propane bought is kept under Utilities. How: through `_own_tool_for`,
`money_rules.money_rule` and `_SPENT_ON`.
"""

import re
from types import SimpleNamespace

import pytest

from core.assistant_turn import _SPENT_ON, _own_tool_for
from core.money_rules import money_rule

ANSWERS = {
    'I spent too much money this week': 'See where it went first: ask m',
    'I need to save more money': 'Pay yourself first: on payday,',
    "I'm broke until Friday": "Get to payday on what's here: ",
    'I want to pay off my credit card': 'Stop using the card first (tak',
    'I keep spending money on fast food': 'Plan a few quick meals for the',
    'I need to cut back on spending': 'Track a month first: tell me a',
    'I forgot to pay the phone bill': 'Pay it now, online or by phone',
    'I want to start an emergency fund': 'An emergency fund is 3 to 6 mo',
    'I have too many subscriptions': 'No subscriptions in your recor',
    "I'm saving for a tractor": 'Name the amount and the date, ',
    "I want to stop buying things I don't need": 'Track a month first: tell me a',
    'I need money for Christmas presents': 'Set the total first and divide',
    'my taxes are due soon': 'Gather your W-2s and 1099s, la',
    'I want to make extra money on the side': 'Start with what you already ha',
}

NEARBY = [
    "I'm saving the seeds",
    "I'm saving for a rainy day",
    'my taxes are done',
    'I forgot to pay my brother back',
    'I spent too much time on it',
]


@pytest.mark.parametrize("said, start", sorted(ANSWERS.items()))
def test_each_everyday_money_trouble_said_as_it_is_gets_its_own_answer(said, start):
    assert _own_tool_for(SimpleNamespace(), said) == ("money_rule", True)
    assert money_rule(None, said).startswith(start)


@pytest.mark.parametrize("said", sorted(ANSWERS))
def test_no_everyday_money_answer_writes_a_dollar_sign_itself(said):
    from core.region import money

    assert "$" not in money_rule(None, said).replace(money(6000, ",.0f"), "").replace(money(335, ",.0f"), "")


@pytest.mark.parametrize("said", NEARBY)
def test_nearby_sentences_are_not_routed_to_the_money_rules(said):
    found = _own_tool_for(SimpleNamespace(), said)
    assert not found or found[0] != "money_rule"


def test_propane_bought_is_kept_under_utilities_not_other():
    category = next((c for c, words in _SPENT_ON if re.search(words, "propane", re.I)), "Other")
    assert category == "Utilities"
