"""A hundred-and-sixty-fourth mixed day (2026-12-18): a day's getting things done said as it happened.

What it is: everyday sentences about the day that went to the model ("I overslept", "I missed my workout", "my email
inbox is out of control", "I keep forgetting to take my vitamins"), some with a core/time_help row its route didn't
reach and some with none. What it does: checks each reaches time_help with its own answer, and that nearby sentences
(a missed flight, a desk in the office, "I'm overwhelmed", which stays plan mode's) aren't routed there. How: through
`_own_tool_for` and `time_help.time_help`.
"""

from types import SimpleNamespace

import pytest

from core.assistant_turn import _own_tool_for
from core.time_help import time_help

ANSWERS = {
    'I overslept': 'Put the alarm across the room ',
    "I can't focus today": 'One thing at a time with a tim',
    'I keep forgetting to take my vitamins': 'Tie it to something you never ',
    'I have too much to do today': "Write it all down so it's out ",
    'I keep putting off the taxes': 'Make the first step tiny and s',
    "I've been on my phone too much": 'Make it harder to pick up: not',
    'my desk is a mess': 'Clear it in one go: everything',
    'I keep losing my keys': 'Give them one home: a hook or ',
    'I missed my workout': "One missed workout doesn't mat",
    "I'm procrastinating": 'Make the first step tiny and s',
    'I stayed up too late again': 'Set a bedtime alarm an hour be',
    'my email inbox is out of control': "Don't try to read it all: arch",
    'I forgot to call my mom back': 'Put it on a rhythm: say "remin',
    'I keep snoozing my alarm': 'Put the alarm across the room ',
    "I can't decide what to work on": "Pick by what's due, what's wai",
    'I wasted the whole afternoon': "It happens; the day isn't gone",
    'I keep forgetting to water the plants': 'Water on a set day (Sunday and',
    "I can't stick to a routine": 'Start smaller than seems worth',
}

NEARBY = [
    'I missed my flight',
    'my desk is in the office',
    "I'm overwhelmed",
    "I'm bored",
    'I spent too much money this week',
]


@pytest.mark.parametrize("said, start", sorted(ANSWERS.items()))
def test_each_getting_things_done_trouble_said_as_it_happened_gets_its_own_answer(said, start):
    assert _own_tool_for(SimpleNamespace(), said) == ("time_help", True)
    assert time_help(None, said).startswith(start)


@pytest.mark.parametrize("said", NEARBY)
def test_nearby_sentences_are_not_routed_to_time_help(said):
    found = _own_tool_for(SimpleNamespace(), said)
    assert not found or found[0] != "time_help"
