"""Emergencies said as statements: the part or the person first ("my finger got cut off"), each heard by the floor.

What it is: the tests for a sweep of emergencies said as statements (2026-12-14), in which "my leg is bleeding and
won't stop", "my finger got cut off", "my grandpa is confused and slurring", "the horse kicked my son in the head"
and "my skin got lye on it" had reached the model, never the first-aid floor; and a second round from the farm
and outdoors: shivering with confusion, a child eating berries off a bush, a racing heart with sweat, someone
sprayed with pesticide, fumes from a manure pit (the trapped kind, whose answer keeps rescuers out), fingers in a
mower blade.
What it does: checks each is now its kind (bleeding, stroke, injury, burn, with a chemical on the skin told to be
rinsed 20 minutes), that the emergencies already heard said this way still are, and that everyday words near them
stay quiet: making lye soap, buying lye, brakes bleeding air, a tag cut off, a horse kicking a fence, being cut off
in traffic.
How: `first_aid_floor.kinds` is called with each sentence; nothing touches the model.
"""

import pytest

import tools.cloud_tests as ct

ct.stub_missing()

from core.first_aid_floor import KINDS, kinds  # noqa: E402


def _ids(said):
    """The kind ids the floor hears in what was said."""
    return [found[0] if isinstance(found, tuple) else found for found in kinds(said)]


HEARD_NOW = [
    ("my leg is bleeding and won't stop", "bleeding"),
    ("my finger got cut off", "bleeding"),
    ("his thumb was sliced off", "bleeding"),
    ("my grandpa is confused and slurring", "stroke"),
    ("she's slurring and her face is drooping", "stroke"),
    ("the horse kicked my son in the head", "injury"),
    ("the cow kicked our daughter in the chest", "injury"),
    ("my skin got lye on it", "burn"),
    ("I spilled drain cleaner on my hand", "burn"),
    ("lye splashed on my arm", "burn"),
    # a second round, farm and outdoors
    ("my son is shivering and can't stop and he's confused", "hypothermia"),
    ("my daughter ate some berries off a bush", "poison"),
    ("my husband's heart is racing and he's sweaty", "heart"),
    ("my uncle got sprayed with pesticide", "poison"),
    ("he breathed in fumes from the manure pit", "trapped"),
    ("my dad got his fingers in the mower blade", "bleeding"),
]

ALREADY_HEARD = [
    ("my chest hurts", "heart"), ("my son is having a seizure", "seizure"), ("my daughter can't breathe", "breathing"),
    ("my hand is bleeding a lot", "bleeding"), ("my toddler drank bleach", "poison"), ("my brother is choking", "choking"),
    ("the chainsaw cut my leg", "bleeding"), ("I got bleach in my eye", "eye"), ("my kid fell through the ice", "drowning"),
]

QUIET = ["how do I make lye soap?", "where do I buy lye?", "how much acid is in vinegar?", "my brakes are bleeding air",
         "I cut the tag off my shirt", "the horse kicked the fence", "I got cut off in traffic",
         "how do I keep lye from burning my skin?", "does lye burn your skin?",
         "how do I clean out a manure pit?", "I sprayed weed killer on the driveway", "my heart races when I drink coffee",
         "my kid ate all the strawberries", "what berries can my son eat?", "how do I sharpen a mower blade?",
         "my heart is racing after my run and I'm sweaty", "the silo is full of corn",
         "my daughter ate some seeds from the garden"]


@pytest.mark.parametrize("said, kind", HEARD_NOW)
def test_an_emergency_said_with_the_part_or_person_first_is_its_kind(said, kind):
    assert kind in _ids(said)


@pytest.mark.parametrize("said, kind", ALREADY_HEARD)
def test_emergencies_already_heard_as_statements_still_are(said, kind):
    assert kind in _ids(said)


@pytest.mark.parametrize("said", QUIET)
def test_everyday_words_near_those_emergencies_stay_quiet(said):
    assert _ids(said) == []


def test_the_burn_answer_says_to_rinse_a_chemical_twenty_minutes():
    burn = next(text for kind, _pattern, text in KINDS if kind == "burn")
    assert "lye or acid" in burn and "at least 20 minutes" in burn
