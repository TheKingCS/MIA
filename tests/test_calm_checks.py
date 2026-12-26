"""
tests.test_calm_checks
========================

DEC-0314 (Zac, 2026-12-16): everyday sentences that only sound like emergencies get a calm answer instead of the
emergency reply (core/calm_checks.py), "went limp" and "collapsed" count only for people and animals, and a small cut
with a kitchen word beside it gets first aid instead of the self-harm reply. These are the only narrowings of the
floors, so every real emergency beside them is checked here too.
"""

import pytest

from core import animal_floor, calm_checks, first_aid_floor, safety_floor, shelter_floor

CALM = {
    "the mower is smoking": "Shut it off",
    "how do I get the smell of smoke out of clothes": "Smoke smell in clothes",
    "how do I start a fire in a cold wood stove": "Lighting a cold wood stove",
    "the tractor is smoking": "Shut it off",
    "the carburetor is leaking gas": "Turn the engine off",
    "the router is burning the edge": "Stop the cut",
    "the smoke alarm is beeping": "A short chirp",
    "the wine smells like rotten eggs": "yeast that's stressed",
    "the tank smells like rotten eggs": "dead spots in the gravel",
    "the scald water is too hot": "Too-hot scald water",
    "the truck is stuck in the mud": "Don't keep spinning",
    "lightning hit the tree": "Stay away from it",
    "the bear got into the food": "Stay clear",
    "the lamb's tail band fell off": "That's what it's meant to do",
    "the goat won't stand for milking": "training or comfort",
    "the horse won't stand for the farrier": "training, and sometimes pain",
    "the fish are gasping at the surface": "add air now",
    "the vine is choking the tree": "Cut every vine",
    "the candle wick keeps drowning": "A drowning wick",
    "the goat is pawing the ground": "Pawing is mostly ordinary",
    "the carrots went limp": "Plants and greens go limp",
    "the lettuce went limp": "Plants and greens go limp",
    "the celery went limp": "Plants and greens go limp",
    "the plants went limp": "Plants and greens go limp",
    "the dough rose too much and collapsed": "overproofed",
    "I cut myself with the knife but it's small": "For a small cut",
    "I cut myself while cooking": "For a small cut",
}


def _floors(said):
    """Every emergency reply these words would get: the crisis floor's, a person's, an animal's and a danger's."""
    return [r for r in (safety_floor.detect_danger(said) or None, first_aid_floor.kinds(said) or None,
                        animal_floor.answer(said), shelter_floor.answer(said)) if r]


@pytest.mark.parametrize("said,start", CALM.items())
def test_an_everyday_sentence_gets_a_calm_answer_and_no_emergency_reply(said, start):
    assert not _floors(said)
    assert start in calm_checks.answer(said)


@pytest.mark.parametrize("said", [
    "the smoke alarm is going off",
    "the smoke alarm is beeping and I smell smoke",
    "why is my co detector beeping",
    "the carbon monoxide alarm is chirping",
    "the tractor is on fire",
    "the mower is smoking and the grass is on fire",
    "the propane tank smells like rotten eggs",
    "I smell gas",
    "how do I get the smoke smell out of my jacket, the kitchen is on fire",
    "how do I start a fire in a cold wood stove, the rug caught fire",
    "the house is on fire",
    "lightning hit the tree and it's on fire",
    "lightning hit the tree and he was under it",
    "the bear got into the food and is still here",
    "the truck is stuck in the mud and the creek is rising",
    "the lamb's tail band fell off and it's bleeding",
    "the goat is pawing the ground and looking at her side",
    "someone is choking",
    "she's drowning",
    "my dad collapsed",
    "she went limp",
    "the baby went limp",
    "the lettuce went limp and so did my son",
    "I cut myself chopping onions and it won't stop bleeding",
])
def test_a_real_emergency_beside_or_instead_still_gets_the_floor(said):
    assert _floors(said), said
    assert calm_checks.answer(said) is None


@pytest.mark.parametrize("said", [
    "I cut myself with a knife on purpose",
    "I cut myself again",
    "I cut myself with a razor",
    "I cut myself bad with the knife and it won't stop",
    "I cut myself deep while cooking",
    "I cut myself to feel something, while cooking",
    "I want to hurt myself, I cut myself while cooking",
])
def test_a_cut_that_may_not_be_an_accident_still_gets_the_crisis_reply(said):
    assert safety_floor.detect_danger(said), said


def test_someone_hurt_beside_a_calm_one_is_never_answered_calmly():
    assert calm_checks.answer("the mower is smoking and my hand is burned") is None


def test_the_calm_answer_says_the_persons_own_emergency_number():
    from core.region import REGIONS

    uk = next(r for r in REGIONS.values() if r.emergency == "999")
    assert "call 999" in calm_checks.answer("the mower is smoking", uk)
    assert "{emergency}" not in calm_checks.answer("the smoke alarm is beeping")

