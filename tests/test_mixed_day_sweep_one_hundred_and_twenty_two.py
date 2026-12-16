"""The hundred-and-twenty-second mixed day sweep: learning and hobbies said as they are.

What it is: the tests for a hundred-and-twenty-second mixed sweep (2026-12-16), in which 27 of 30 learning and hobby
sentences ("my fingers hurt from playing guitar", "I can't get the F chord", "I forget what I read") went to the
model.
What it does: checks that each trouble has a route and its answer (core/practice_help.py, a new read-only tool in the
Classroom's manifest), that a wish to learn something new is left to start_learning and the model (DEC-0112: a path
drafted for him starts on his say-so), and that nearby sentences (a stuck fence, hands sore from the chainsaw, a hand
hurt splitting wood) aren't routed to it.
How: `_own_tool_for` picks the tool and the tool's function is called with the words; nothing touches the model.
"""

from types import SimpleNamespace

import pytest

import tools.cloud_tests as ct

ct.stub_missing()

from core import practice_help  # noqa: E402
from core.assistant_turn import _own_tool_for  # noqa: E402

# sentence -> the start of its answer, from the probe after the fix
ROUTED = {
    'my fingers hurt from playing guitar': 'Sore fingertips are normal for',
    "I can't get the F chord": 'The F barre takes most people ',
    'I keep losing motivation to practice': 'Make it smaller instead of wai',
    "I don't have time to learn new things": 'Fifteen minutes a day beats th',
    'I forget what I read': 'Rereading feels like learning ',
    'my guitar is out of tune': 'Tune every time you pick it up',
    "I'm stuck at the same level": "A plateau means it's time to p",
    'I quit every hobby after a month': 'Trying things and moving on is',
    'I want to read more books': 'Ten pages a day is a book or t',
    'I get distracted when I study': 'Put the phone in another room,',
    'the strings buzz on my guitar': 'A buzz on one fretted note: pr',
    "I can't switch chords fast enough": 'Faster chord changes come from',
    "I'm too old to learn an instrument": "You're not too old: adults oft",
    "I can't read music": "You don't need to read music t",
    'my hands are too small for guitar': 'Small hands play guitar fine: ',
    'I have too many hobbies': 'Pick one or two to focus on fo',
    'my drawing looks bad': "Everyone's early drawings look",
    "I can't keep a rhythm": 'Rhythm is learned: play with a',
    'I learn better by doing': 'Then learn just enough to star',
    'I forgot everything from the class': 'Rereading feels like learning ',
    "my bread baking isn't improving": 'Change one thing at a time and',
    'I want to get better at photography': 'Light first: shoot in soft lig',
}

# nearby sentences, none of them practice help
NEARBY = [
    "the fence is stuck",
    "my truck is stuck in the mud",
    "my hands hurt from the chainsaw",
    "I hurt my hand splitting wood",
    "the guitar sounds great",
    "I want to learn to weld",
    "I want to learn Spanish",
]


@pytest.mark.parametrize("said", sorted(ROUTED))
def test_each_learning_trouble_said_as_it_is_gets_its_answer(said):
    assert _own_tool_for(SimpleNamespace(), said) == ("practice_help", True)
    assert practice_help.practice_help(None, said).startswith(ROUTED[said])


@pytest.mark.parametrize("said", NEARBY)
def test_nearby_sentences_are_never_given_practice_help(said):
    assert _own_tool_for(SimpleNamespace(), said) != ("practice_help", True)


def test_the_f_chord_points_to_her_own_guitar_course_without_starting_it():
    answer = practice_help.practice_help(None, "I can't get the F chord")
    assert 'say "teach me guitar"' in answer and "You're set" not in answer


def test_sore_fingers_say_when_it_is_strain_not_calluses():
    assert "numbness" in practice_help.practice_help(None, "my fingers hurt from playing guitar")


def test_practice_help_is_read_only_in_the_classroom_manifest():
    import json

    manifest = json.load(open("apps/classroom/manifest.json"))
    assert "practice_help" in manifest["capabilities"]["tools"]
    assert manifest["capabilities"]["tiers"]["practice_help"] == "observe"


def test_no_hundred_and_twenty_second_sweep_answer_carries_a_dated_sweep_note():
    for said in ROUTED:
        assert "sweep, 20" not in practice_help.practice_help(None, said)
