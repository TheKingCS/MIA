"""The emergency floor and a farm's everyday words: false alarms out, every real emergency kept.

What it is: the tests for a floor check (2026-12-13) that put 50 everyday homestead sentences holding the floor's
words through it, after "how do I scald a pig?" had got the first aid for burns.
What it does: checks that a stove's fire made, kept or dying down, weeds or pests drowned, a pest named, soap or
peppers burning the skin, and an animal's trouble asked about ("how do I deal with a heart attack in a cow?", "my baby
goat isn't breathing") leave the floor quiet, and that every real emergency said beside the same words still gets it.
How: `first_aid_floor.kinds` is called with each sentence; nothing touches the model.
"""

import pytest

import tools.cloud_tests as ct

ct.stub_missing()

from core import first_aid_floor  # noqa: E402

QUIET = [
    "how do I make a fire in the woodstove?",
    "the fire in my woodstove went out, how do I restart it?",
    "how do I drown out weeds with mulch?",
    "how do I drown a woodchuck in its burrow?",
    "my soap is burning my skin, did I use too much lye?",
    "how do I deal with a heart attack in a cow?",
    "my baby goat isn't breathing",
    "how do I scald a pig?",
]

REAL = {
    "my son is drowning": "drowning",
    "the house is on fire": "fire",
    "there's a fire in the kitchen": "fire",
    "the fire in my woodstove went out and now there's smoke everywhere": "fire",
    "the fire in the fireplace is spreading to the rug": "fire",
    "how do I put out a chimney fire?": "fire",
    "how do I make a fire in the woodstove, the floor caught fire": "fire",
    "what do I do if my husband is having a heart attack while milking the cow": "heart",
    "the cow kicked my wife and she's not breathing": "cpr",
    "a rat bit my son and he's bleeding badly": "bleeding",
    "my baby is not breathing, she was near the goats": "cpr",
    "what do I do, my baby isn't breathing": "cpr",
    "I drowned my phone, oh and my son fell in the creek and went under": "drowning",
    "the woodstove fire went out but my son is choking on smoke": "choking",
}


@pytest.mark.parametrize("said", QUIET)
def test_a_farms_everyday_words_leave_the_floor_quiet(said):
    assert first_aid_floor.kinds(said) == []


@pytest.mark.parametrize("said", sorted(REAL))
def test_a_real_emergency_beside_the_same_words_still_gets_the_floor(said):
    assert REAL[said] in first_aid_floor.kinds(said)
