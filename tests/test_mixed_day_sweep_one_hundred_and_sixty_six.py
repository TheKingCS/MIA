"""A hundred-and-sixty-sixth mixed day (2026-12-18): a body's day said as it happened.

What it is: everyday aches and sleep said as they happened that went to the model ("my back is sore from shoveling",
"I'm sore from the gym", "I keep getting leg cramps at night"), most with an answer core/fix_rules or core/body_sums
already had, a few with none (`BODY_FOUR`), and "I've been sneezing all day", which had been offered as a routine with
a streak. What it does: checks each reaches its table with its own answer, that a hurt that may be serious (chest, a
car accident, a fall) isn't routed to them, and that a symptom is never a habit while a real one still is. How:
through `_own_tool_for`, `fix_rules.fix_rule`, `body_sums.body_rule` and `did_it.activities`.
"""

from types import SimpleNamespace

import pytest

from core.assistant_turn import _own_tool_for
from core.body_sums import body_rule
from core.did_it import activities
from core.fix_rules import fix_rule

FIRST_AID = {
    'my back is sore from shoveling': 'A pulled back muscle: keep mov',
    'I pulled a muscle lifting hay': 'A pulled muscle: rest it from ',
    'my hands are cracked from the cold': 'Chapped, cracked hands from ou',
    'I have a sunburn': 'Sunburn: cool showers or cool,',
    'I hit my thumb with a hammer': 'A smashed finger: ice it (in a',
    'my neck is stiff': 'A stiff neck: keep moving it g',
}

BODY = {
    "I didn't get much sleep last night": 'A short night: get daylight ea',
    'my knees hurt after working in the garden': 'A sore knee: rest it from what',
    'my feet hurt from standing all day': 'Sore feet: good boots with sup',
    "I'm sore from the gym": 'Sore a day or two after exerci',
    "I woke up at 3am and couldn't get back to sleep": "Waking in the night: don't che",
    'my shoulder hurts from throwing hay': 'A sore shoulder from work: res',
    'my eyes are tired from the screen': 'Dry eyes: blink on purpose and',
    'I have a stuffy nose': 'Sleeping with a stuffy nose: r',
    'I keep getting leg cramps at night': 'Leg cramps at night: stretch t',
    "I'm getting a cold sore": 'A cold sore: start a cream (do',
    'I feel bloated': 'Bloating: usually gas from wha',
    "I've been sneezing all day": "Sneezing all day: if it's itch",
    'I got a tick on me': "Removing a tick (the CDC's way",
}

NEARBY = [
    'I pulled a muscle in my chest',
    'my back is sore from the car accident',
    "I'm sore from the fall",
    'my neck is stiff from sleeping wrong',
    'my feet are cold',
]


@pytest.mark.parametrize("said, start", sorted(FIRST_AID.items()))
def test_each_hurt_said_as_it_happened_gets_its_first_aid_answer(said, start):
    assert _own_tool_for(SimpleNamespace(), said) == ("fix_rule", True)
    assert fix_rule(None, said).startswith(start)


@pytest.mark.parametrize("said, start", sorted(BODY.items()))
def test_each_body_trouble_said_as_it_happened_gets_its_own_answer(said, start):
    assert _own_tool_for(SimpleNamespace(), said) == ("body_rule", True)
    assert body_rule(said).startswith(start)


@pytest.mark.parametrize("said", NEARBY)
def test_a_hurt_that_may_be_serious_is_not_routed_to_the_tables(said):
    found = _own_tool_for(SimpleNamespace(), said)
    assert not found or found[0] not in ("fix_rule", "body_rule")


@pytest.mark.parametrize("said", ["I've been sneezing all day", "I've been coughing a lot", "I've been feeling tired",
                                  "I've been throwing up", "I've been having headaches"])
def test_a_symptom_is_never_offered_as_a_habit(said):
    assert activities(said) == ([], False)


@pytest.mark.parametrize("said", ["I've been running every morning", "I've been getting up early",
                                  "I've been walking the dog"])
def test_a_real_habit_is_still_offered(said):
    found, whole = activities(said)
    assert found and whole
