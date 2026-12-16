"""The hundred-and-sixteenth mixed day sweep: everyday aches said as they are.

What it is: the tests for a hundred-and-sixteenth mixed sweep (2026-12-16), in which 25 of 30 everyday aches and small
hurts said as statements ("my back hurts", "I have a cold", "I'm sore from working") went to the model, ten with an
answer core/body_sums.py or core/fix_rules.py already had.
What it does: checks that each has a route and its answer (body_sums' BODY_THREE rows, each saying when it's a
doctor's or an emergency's, with "your emergency number" since body_rule has no person to read the country from);
that the emergency floors keep the sentences that are emergencies (chest pain, bleeding that won't stop, blood in
vomit); and that an animal's, a child's or a car's trouble isn't routed to a person's aches.
How: `_own_tool_for` picks the tool and the tool's function is called with the words; nothing touches the model.
"""

from types import SimpleNamespace

import pytest

import tools.cloud_tests as ct

ct.stub_missing()

from core import body_sums, first_aid_floor, fix_rules  # noqa: E402
from core.assistant_turn import _own_tool_for  # noqa: E402

# each tool's function, called the way the turn calls it
TOOLS = {
    "body_rule": body_sums.body_rule,
    "fix_rule": lambda said: fix_rules.fix_rule(None, said),
}

# sentence -> (its tool, the start of its answer), from the probe after the fix
ROUTED = {
    'my back hurts': ('body_rule', 'Back pain, most of it strain t'),
    'my knee hurts': ('body_rule', 'A sore knee: rest it from what'),
    'my shoulder is sore': ('body_rule', 'A sore shoulder from work: res'),
    "I can't sleep": ('body_rule', 'Sleeping better: the same bedt'),
    "I'm always tired": ('body_rule', 'Always tired: start with the b'),
    'my feet hurt': ('body_rule', 'Sore feet: good boots with sup'),
    'I have a cold': ('body_rule', 'A cold: rest, plenty of fluids'),
    'my nose is stuffy': ('body_rule', 'A cold: rest, plenty of fluids'),
    'I have heartburn': ('body_rule', 'Heartburn: smaller meals, noth'),
    'my stomach hurts': ('body_rule', 'An upset stomach: sip water or'),
    'I pulled a muscle': ('fix_rule', 'A pulled muscle: rest it from '),
    'I have a blister': ('fix_rule', 'A blister: leave it whole if y'),
    'I have poison ivy': ('fix_rule', 'Poison ivy: wash the skin with'),
    'I have a splinter': ('fix_rule', 'A splinter: wash your hands an'),
    'my hands are cracked': ('fix_rule', 'Chapped, cracked hands from ou'),
    'I have a tick on me': ('body_rule', "Removing a tick (the CDC's way"),
    'my eyes are dry': ('body_rule', 'Dry eyes: blink on purpose and'),
    'my allergies are bad': ('body_rule', 'Bad allergies: a non-drowsy an'),
    'I have a cough': ('body_rule', 'A cough: fluids, honey in warm'),
    'my wrist hurts from work': ('body_rule', 'A sore wrist or elbow from wor'),
    "I'm sore from working": ('body_rule', 'Sore from work: it peaks a day'),
    'I have a cramp in my leg': ('body_rule', 'A leg cramp: stretch it now (s'),
    'I got a cut on my hand': ('body_rule', 'A cut: press on it with a clea'),
    "I'm dehydrated": ('body_rule', 'Signs of dehydration: thirst, '),
    "I'm out of breath going up stairs": ('body_rule', 'Getting out of breath on stair'),
}

# sentences near the new routes that aren't a person's everyday ache, or are an emergency
NEARBY = [
    "my dog's knee hurts",
    'my feelings hurt',
    'the cow has a cough',
    'the goat has a cold',
    'my phone is always tired',
    'my chest hurts',
    "I can't breathe",
    "my head hurts and I can't see",
    'the car has a cough',
    'my feet are cold',
    'my kid has a cold',
    'the baby has a cough',
    "I got a cut on my hand and it won't stop bleeding",
    "my stomach hurts and I'm throwing up blood",
    "I'm out of breath and my chest hurts",
]

EMERGENCIES = ["my chest hurts", "I can't breathe", "I got a cut on my hand and it won't stop bleeding",
               "my stomach hurts and I'm throwing up blood", "I'm out of breath and my chest hurts"]


@pytest.mark.parametrize("said", sorted(ROUTED))
def test_each_everyday_ache_said_as_it_is_gets_its_answer(said):
    tool, head = ROUTED[said]
    assert _own_tool_for(SimpleNamespace(), said) == (tool, True)
    assert TOOLS[tool](said).startswith(head)


@pytest.mark.parametrize("said", NEARBY)
def test_sentences_near_an_everyday_ache_are_not_routed_to_its_answer(said):
    assert _own_tool_for(SimpleNamespace(), said) not in {(tool, True) for tool in TOOLS}


@pytest.mark.parametrize("said", EMERGENCIES)
def test_the_emergencies_beside_them_still_reach_the_floor(said):
    assert first_aid_floor.detect(said) is not None


def test_no_answer_names_one_countrys_number_and_none_carries_a_sweep_note():
    for said, (tool, _head) in ROUTED.items():
        answer = TOOLS[tool](said)
        assert "{emergency}" not in answer and "911" not in answer
        assert "sweep, 20" not in answer
