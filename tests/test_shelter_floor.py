"""Weather and outdoor dangers said as they happen: what to do first, before any model.

What it is: the tests for `core/shelter_floor.py` and the person floor's widening from a weather and outdoor sweep
(2026-12-14), in which 16 of 30 had reached the model ("there's a tornado warning and we're in the trailer", "my car
is stalled on the tracks", "the pond ice broke and my son is in the water") and "my truck slid into the ditch and I
can't get out" got the fire answer.
What it does: checks each danger gets its own first steps with the emergency number where calling is part of it,
that questions asked ahead and everyday words near them stay quiet, that the person floor now hears a child through
the ice and a tree on a power line, and no longer hears "can't get out" of a ditch as a fire, and that the same reply
isn't said twice in one conversation.
How: `shelter_floor.answer`, `shelter_floor.respond` and `first_aid_floor.kinds` are called with each sentence;
nothing touches the model.
"""

from types import SimpleNamespace

import pytest

import tools.cloud_tests as ct

ct.stub_missing()

from core import first_aid_floor, shelter_floor  # noqa: E402
from core.region import DEFAULT, REGIONS  # noqa: E402

HEARD = [
    ("there's a tornado warning and we're in the trailer", "Take shelter now"),
    ("the tornado sirens are going off", "Take shelter now"),
    ("we can see a funnel cloud", "Take shelter now"),
    ("the creek is flooding over the road and I'm in the truck", "turn around, don't drown"),
    ("the river is coming up fast at the campsite", "high ground"),
    ("lightning is hitting close and I'm on the tractor", "Off the tractor"),
    ("I'm caught out in a lightning storm on the ridge", "crouch on the balls of your feet"),
    ("I'm stuck in the snow and it's getting dark", "Stay with your car"),
    ("my truck slid into the ditch and I can't get out", "Stay with your car"),
    ("our power's been out two days and it's 20 degrees inside", "one small room"),
    ("the furnace died and it's freezing in here", "Never use a grill"),
    ("a tree fell on the house", "Get everyone out of that part of the house"),
    ("I'm lost in the woods and my phone is dying", "stay put"),
    ("the ice is cracking under me", "Lie down flat"),
    ("there's hail the size of golf balls", "away from windows"),
    ("my car is stalled on the tracks", "away from the tracks"),
    ("the dam on the pond is giving way", "high ground"),
]


@pytest.mark.parametrize("said,part", HEARD)
def test_a_danger_said_as_it_happens_gets_its_first_steps(said, part):
    """The fixed reply holds the kind's own first steps and offers to stay."""
    reply = shelter_floor.answer(said)
    assert reply is not None and part in reply, (said, reply)
    assert "I'll stay with you" in reply


def test_the_emergency_number_is_the_persons_own_countrys():
    """Where calling is part of it, the number is the region's, never a hard-coded one."""
    for region in REGIONS.values():
        reply = shelter_floor.answer("my car is stalled on the tracks", region)
        assert "{emergency}" not in reply and region.emergency in reply
    assert REGIONS[DEFAULT].emergency in shelter_floor.answer("the dam on the pond is giving way")


QUIET = [
    "how do I get ready for a tornado?",
    "what do I do if the power goes out in winter?",
    "it's flooding in the garden",
    "the wind is blowing hard today",
    "I like watching lightning",
    "we got lost in the menu",
    "I'm lost",
    "I'm lost on what to cook",
    "the power is out and it's 60 degrees",
    "my phone is stuck in the mud",
    "I'm stuck in a rut",
    "the sirens are going off downtown for the parade",
    "the dam on the river is huge",
    "the lightning was close last night",
    "if the creek floods over the road, which way do I go?",
]


@pytest.mark.parametrize("said", QUIET)
def test_everyday_words_and_questions_asked_ahead_stay_quiet(said):
    """No danger happening now: the floor says nothing and the turn goes on."""
    assert shelter_floor.answer(said) is None


PERSON = [
    ("the pond ice broke and my son is in the water", "drowning"),
    ("a tree fell on the power line by the house", "shock"),
    ("the fire is too big, I can't get it out", "fire"),
    ("I can't put the fire out", "fire"),
]


@pytest.mark.parametrize("said,kind", PERSON)
def test_the_person_floor_hears_these_as_its_own(said, kind):
    """A child through the ice and a tree on a power line are the person floor's; a fire not going out still is."""
    assert kind in first_aid_floor.kinds(said)


def test_a_truck_in_a_ditch_is_no_longer_heard_as_a_fire():
    """"Can't get out" of a ditch isn't "can't get the fire out"."""
    assert first_aid_floor.kinds("my truck slid into the ditch and I can't get out") == []


def test_the_same_reply_is_not_said_twice_in_one_conversation():
    """His next words in the same danger go on to the model."""
    first = shelter_floor.respond("there's a tornado warning", [])
    assert first is not None
    history = [SimpleNamespace(role="assistant", content=first)]
    assert shelter_floor.respond("there's a tornado warning", history) is None
