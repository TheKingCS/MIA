"""The hundred-and-twenty-third mixed day sweep: time and getting things done, said as they are.

What it is: the tests for a hundred-and-twenty-third mixed sweep (2026-12-16), in which all 30 of 30 sentences like
"I procrastinate too much", "I keep forgetting appointments" and "I never finish projects" went to the model.
What it does: checks that each has a route and its answer (core/time_help.py, a new read-only tool in the Missions
manifest, each answer pointing to what MIA already does: "what should I do today?", a repeating reminder, her
projects), that the weekly reminder it suggests ("every Sunday at 4pm to call my mom") is read with its time
(core/assistant_turn._REMIND_EVERY), that "I'm overwhelmed" and "I don't know what to do first" are left to the plan mode, and that nearby
sentences (a dog late for dinner, hens overwhelmed by heat, a lot to do in the garden) aren't routed to it.
How: `_own_tool_for` picks the tool and the tool's function is called with the words; nothing touches the model.
"""

from types import SimpleNamespace

import pytest

import tools.cloud_tests as ct

ct.stub_missing()

from core import conversation_modes, time_help  # noqa: E402
from core.assistant_turn import _own_tool_for  # noqa: E402

# sentence -> the start of its answer, from the probe after the fix
ROUTED = {
    'I procrastinate too much': 'Make the first step tiny and s',
    'I have too much to do': "Write it all down so it's out ",
    'I keep forgetting appointments': 'Put every appointment in her c',
    'I never finish projects': 'Finish before starting: pick t',
    'I waste too much time on my phone': 'Put friction in the way: move ',
    "I can't get started in the morning": 'Decide tonight what the first ',
    'I have too many projects going': 'Finish before starting: pick t',
    'I keep putting off the taxes': 'Make the first step tiny and s',
    "I'm always running late": 'Most lateness is underestimati',
    'I keep getting interrupted': 'Protect a block for the work t',
    'I have no free time': 'Look at where a normal week ac',
    'I start things and never finish': 'Finish before starting: pick t',
    'I forget to take my vitamins': 'Tie it to something you never ',
    "I can't say no to people": "You don't have to answer on th",
    'I work too much': 'Set a stopping time and treat ',
    "the house is a mess and I can't keep up": 'Do small and daily instead of ',
    'I keep losing my keys': 'Give them one home: a hook or ',
    'I forget to water the plants': 'Water on a set day (Sunday and',
    'I have a hard time focusing': 'One thing at a time with a tim',
    'I get nothing done on weekends': 'Pick one or two things for the',
    'I feel behind on everything': "Write it all down so it's out ",
    'I keep forgetting to call my mom': 'Put it on a rhythm: say "remin',
    'I spend all day on email': 'Check email at set times (morn',
    'I want to be more organized': 'Keep it simple: one place for ',
    'my to-do list never ends': "Write it all down so it's out ",
    "I'm bad at planning": 'Keep it simple: one place for ',
    'I keep missing deadlines': 'Put every appointment in her c',
    'I want a better routine': 'Keep it simple: one place for ',
}

# nearby sentences, none of them his time
NEARBY = [
    "the dog is always late for dinner",
    "the hens are overwhelmed by the heat",
    "I have a lot to do in the garden",
    "the kids keep losing their shoes",
    "I worked too much on the fence",
    "I forgot to water the hens",
]


@pytest.mark.parametrize("said", sorted(ROUTED))
def test_each_time_trouble_said_as_it_is_gets_its_answer(said):
    assert _own_tool_for(SimpleNamespace(), said) == ("time_help", True)
    assert time_help.time_help(None, said).startswith(ROUTED[said])


@pytest.mark.parametrize("said", NEARBY)
def test_nearby_sentences_are_never_given_time_help(said):
    assert _own_tool_for(SimpleNamespace(), said) != ("time_help", True)


@pytest.mark.parametrize("said", ["I'm overwhelmed with chores", "I don't know what to do first"])
def test_feeling_overwhelmed_is_left_to_the_plan_mode(said):
    assert _own_tool_for(SimpleNamespace(), said) != ("time_help", True)
    assert conversation_modes._PLAN.search(said.lower())


def test_the_reminders_it_suggests_are_ones_she_makes():
    assert 'say "remind me every day at 8 to take my vitamins"' in time_help.time_help(None, "I forget to take my vitamins")


def test_a_weekly_reminder_reads_a_time_said_after_the_weekday():
    from core.assistant_turn import _REMIND_EVERY

    found = _REMIND_EVERY.match("remind me every Sunday at 4pm to call my mom")
    assert (found.group(2), found.group("h0"), found.group("ap0"), found.group("what2")) == ("Sunday", "4", "pm",
                                                                                            "call my mom")
    assert _REMIND_EVERY.match("remind me every sunday to water the plants").group("what2") == "water the plants"


def test_time_help_is_read_only_in_the_missions_manifest():
    import json

    manifest = json.load(open("apps/missions/manifest.json"))
    assert "time_help" in manifest["capabilities"]["tools"]
    assert manifest["capabilities"]["tiers"]["time_help"] == "observe"


def test_no_hundred_and_twenty_third_sweep_answer_carries_a_dated_sweep_note():
    for said in ROUTED:
        assert "sweep, 20" not in time_help.time_help(None, said)
