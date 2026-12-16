"""The hundred-and-nineteenth mixed day sweep: money and bills said as they are.

What it is: the tests for a hundred-and-nineteenth mixed sweep (2026-12-16), in which 27 of 30 money troubles said as
statements ("I'm behind on the electric bill", "someone used my card without asking", "I'm getting calls from a debt
collector") went to the model, and "I got a late fee" and "I got a raise" were kept as things done ("Noted").
What it does: checks that each has a route and its answer (core/money_rules.py's TROUBLES rows, his subscriptions and
energy bills read from his records, an emergency fund RULES' own answer), that a late fee, a raise or saving up is
never kept as done nor taken for a to-do (core/did_it.py), and that nearby everyday sentences (saving seeds, a gift
card, being behind on the laundry, feed in the barn) aren't routed to it.
How: `_own_tool_for` picks the tool and the tool's function is called with the words; nothing touches the model.
"""

from types import SimpleNamespace

import pytest

import tools.cloud_tests as ct

ct.stub_missing()

from core import did_it, money_rules  # noqa: E402
from core.assistant_turn import _own_tool_for  # noqa: E402

# sentence -> the start of its answer, from the probe after the fix (no records: the throwaway context's none)
ROUTED = {
    "I'm behind on the electric bill": 'Call the company before the sh',
    'my car insurance went up': 'Ask why first: a claim, a tick',
    'I have too much credit card debt': 'Stop adding to the cards first',
    "I can't afford groceries this week": "Start with what's in the pantr",
    "I got a bill I don't recognize": "Don't pay it from the bill's o",
    'my paycheck is late': 'Ask payroll or your boss in wr',
    'I overdrew my bank account': 'Put money in today to stop mor',
    'I need to save for a tractor': 'Name the amount and the month ',
    'my credit score dropped': 'Get your free reports at annua',
    'I owe taxes this year': "File on time even if you can't",
    'I lost my debit card': 'Lock or freeze the card in you',
    'someone used my card without asking': 'Call the number on the back of',
    'I want to start budgeting': 'Start simple: write your month',
    'the propane bill is too high': "I don't see a propane bill in ",
    "I'm getting calls from a debt collector": "Don't pay or agree to anything",
    'I need to build an emergency fund': 'An emergency fund is 3 to 6 mo',
    'the feed prices went up': 'Cut the waste first: a good fe',
    'my phone bill is too high': "Call and say you're thinking o",
    'I got a late fee': 'Call and ask them to take it o',
    "I can't pay rent this month": 'Call the landlord or the lende',
    'my check bounced': 'Put money in today to stop mor',
    'I want to pay off my truck early': 'Check the loan has no prepayme',
    'I spend too much eating out': 'Plan a few quick meals for the',
    'the vet bill was huge': 'Ask for an itemized bill and c',
    'I need a cheaper internet plan': "Call and say you're thinking o",
    'I forgot to pay the mortgage': 'Call the landlord or the lende',
    'my subscriptions add up': 'No subscriptions in your recor',
    'I got a raise': 'Well done. Before it becomes e',
    'the hospital bill came': "Don't pay it on a credit card ",
}

# everyday sentences near the new route, none of them money troubles
NEARBY = [
    "I need to save the seeds for next year",
    "I lost my gift card",
    "I'm behind on the laundry",
    "the feed is in the barn",
    "I can't pay attention today",
    "I need to buy feed",
    "I got a new card from the bank",
]


@pytest.mark.parametrize("said", sorted(ROUTED))
def test_each_money_trouble_said_as_it_is_gets_its_answer(said):
    assert _own_tool_for(SimpleNamespace(), said) == ("money_rule", True)
    assert money_rules.money_rule(None, said).startswith(ROUTED[said])


@pytest.mark.parametrize("said", NEARBY)
def test_everyday_sentences_near_money_troubles_are_not_routed_to_them(said):
    assert _own_tool_for(SimpleNamespace(), said) != ("money_rule", True)


def test_a_late_fee_a_raise_or_saving_up_is_never_kept_as_done():
    for said in ("I got a late fee", "I got a raise", "I need to save for a tractor",
                 "I need to build an emergency fund"):
        assert did_it.activities(said) == ([], False), said


def test_the_water_bill_keeps_its_leak_answer():
    assert _own_tool_for(SimpleNamespace(), "the water bill is really high") != ("money_rule", True)


def test_no_hundred_and_nineteenth_sweep_answer_carries_a_dated_sweep_note():
    for said in ROUTED:
        assert "sweep, 20" not in money_rules.money_rule(None, said)
