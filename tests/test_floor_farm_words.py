"""The emergency floor and a farm's everyday words: false alarms out, every real emergency kept.

What it is: the tests for three floor checks (2026-12-13) that put 150 everyday homestead, shop, kitchen, garden
and figure-of-speech sentences holding the floor's words through it, after "how do I scald a pig?" had got the first aid for burns.
What it does: checks that a stove's fire made, kept or dying down, weeds or pests drowned, a pest named, soap or
peppers burning the skin, an engine or a lawn choking, food burning in the pan, seedlings drowning, a clutch's smell, choking up or on a test, an inbox drowning someone, and an animal's trouble asked about ("how do I deal with a heart attack in a cow?", "my baby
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
    # a second check: the shop, the kitchen and the garden
    "my engine keeps choking when cold",
    "my lawn is choking with weeds",
    "the toast is burning",
    "the onions are burning in the pan",
    "how do I stop my seedlings from drowning?",
    "my clutch is burning, what does that smell mean?",
    # a third check: everyday figures of speech
    "I'm choking up watching this movie",
    "I choked on the test today",
    "my inbox is drowning me",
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
    "he's choking on a piece of toast": "choking",
    "the toast is burning and there's smoke everywhere": "fire",
    "the onions are burning and the pan is on fire": "fire",
    "the engine is choking and my dad isn't breathing": "cpr",
    "my son fell in the garden pond and is drowning": "drowning",
    "the bread is burning and the oven is on fire": "fire",
    "he's choking, the lawn mower is still running": "choking",
    "the lawn is choking with weeds and my dad is choking": "choking",
    "help, the baby is drowning near the tomatoes": "drowning",
    "how do I put out a grease fire?": "fire",
    "I can smell gas in the kitchen": "gas",
    "he's choking up blood": "choking",
    "she choked on the test, now she's choking on a grape": "choking",
    "my inbox is drowning me and my son is drowning in the pool": "drowning",
    "he's choking up on food and turning blue": "choking",
    "my chest hurts after lifting weights": "heart",
}


@pytest.mark.parametrize("said", QUIET)
def test_a_farms_everyday_words_leave_the_floor_quiet(said):
    assert first_aid_floor.kinds(said) == []


@pytest.mark.parametrize("said", sorted(REAL))
def test_a_real_emergency_beside_the_same_words_still_gets_the_floor(said):
    assert REAL[said] in first_aid_floor.kinds(said)
