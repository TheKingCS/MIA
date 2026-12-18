"""The hundred-and-twenty-first mixed day sweep: shopping and errands said as they are.

What it is: the tests for a hundred-and-twenty-first mixed sweep (2026-12-16), in which 25 of 30 shopping and errand
sentences ("the delivery never came", "I got the wrong size bolts", "I bought too much produce and it's going bad")
went to the model and "I got charged twice at the store" was kept as done ("Noted").
What it does: checks that each has a route and its answer (core/money_rules.py's TROUBLES rows, a store refusing a
return in TROUBLES_FIRST before the shop's own returns policy), that "I forgot the milk at the store" goes on the
grocery list like "we're out of milk", that "I need to stock up", "I need to make a trip to town" and "I bought a
tool I never used" pass the to-do step (core/did_it.py), and that nearby sentences (chat about the store, keys left at
the store, the hens' eggs, a test's wrong answer) aren't routed to it.
How: `_own_tool_for` picks the tool and the tool's function is called with the words; nothing touches the model.
"""

from types import SimpleNamespace

import pytest

import tools.cloud_tests as ct

ct.stub_missing()

from core import did_it, money_rules  # noqa: E402
from core.assistant_turn import _FORGOT_AT_STORE, _own_tool_for  # noqa: E402

# sentence -> the start of its answer, from the probe after the fix
ROUTED = {
    'groceries are so expensive now': 'Cutting the grocery bill: plan',
    'I keep forgetting things at the store': 'Keep the list where you are: s',
    'I spend too much at the hardware store': 'Less at the hardware store: go',
    'I need to stock up before winter': 'Stocking up before winter: wat',
    "the store didn't have the part I need": 'Call ahead next time, or order',
    'I got the wrong size bolts': 'Take the wrong ones back with ',
    "I bought too much produce and it's going bad": 'Use it before it goes: soups, ',
    'I want to shop less often': 'Shopping less often: one big t',
    'the delivery never came': 'Look around the house, the mai',
    "my package says delivered but it's not here": 'Look around the house, the mai',
    'I got charged twice at the store': "A second charge that's only pe",
    'I lost my receipt': 'Most stores can find the purch',
    'the item I bought is broken': 'Take a photo, then return it w',
    "the store won't take my return": 'Ask for a manager and say what',
    'I want to buy in bulk': "Buy in bulk only what you'll u",
    'I always forget my shopping list': 'Keep the list where you are: s',
    'the price of gas went up': 'When fuel goes up: combine err',
    'I need to make a trip to town': 'Your grocery list is empty',  # the list read out first since sweep 169
    'the hardware store gave me the wrong paint color': "Tinted paint usually can't be ",
    'I bought a tool I never used': "If it's still in the return wi",
    'I want to buy used tools': 'Used tools: estate sales, farm',
    'the co-op raised its membership fee': 'Weigh it: what you save there ',
}

# everyday sentences near the new route: chat about the store, left to the model, and others
NEARBY = [
    "the store was out of eggs",
    "the line at the store was so long",
    "the town is an hour away",
    "the farmers market was sold out",
    "I forgot my keys at the store",
    "I got the wrong answer on the test",
    "I want to buy a tractor",
    "I'm going to town tomorrow at 3",
]


@pytest.mark.parametrize("said", sorted(ROUTED))
def test_each_shopping_trouble_said_as_it_is_gets_its_answer(said):
    assert _own_tool_for(SimpleNamespace(), said) == ("money_rule", True)
    assert money_rules.money_rule(None, said).startswith(ROUTED[said])


@pytest.mark.parametrize("said", NEARBY)
def test_everyday_sentences_near_shopping_are_not_routed_to_its_answers(said):
    assert _own_tool_for(SimpleNamespace(), said) != ("money_rule", True)


def test_milk_forgotten_at_the_store_is_the_grocery_list_s():
    assert _FORGOT_AT_STORE.match("I forgot the milk at the store").group(1) == "milk"
    assert _FORGOT_AT_STORE.match("we forgot to get eggs at the store").group(1) == "eggs"


def test_a_store_refusing_a_return_never_gets_the_shop_s_own_returns_policy():
    assert money_rules.money_rule(None, "the store won't take my return").startswith("Ask for a manager")
    assert money_rules.money_rule(None, "what should my return policy be").startswith("Returns:")


def test_these_errands_are_never_kept_as_done():
    for said in ("I got charged twice at the store", "I bought a tool I never used",
                 "I need to stock up before winter", "I need to make a trip to town"):
        assert did_it.activities(said) == ([], False), said


def test_no_hundred_and_twenty_first_sweep_answer_carries_a_dated_sweep_note():
    for said in ROUTED:
        assert "sweep, 20" not in money_rules.money_rule(None, said)
