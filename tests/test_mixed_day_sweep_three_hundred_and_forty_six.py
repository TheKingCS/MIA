"""
tests/test_mixed_day_sweep_three_hundred_and_forty_six.py — mixed day sweep 346, an animal's emergency said with "he"
or "she".

What it is: the fix for an animal's trouble told with a pronoun after it ("my dog is having a seizure and he is
shaking", "the puppy fell and he is not breathing", "my mare is in labor and she is bleeding"), which got a person's
emergency steps: the pronoun was read as a person. What it does: checks those are the animal's (the vet's), and that
a person still gets the floor: one named, one attacked by the animal ("the dog bit her", "the bull knocked him down"),
or the one asking hurt. How: core/first_aid_floor.kinds.
"""

from core import first_aid_floor


def test_a_pronoun_after_an_animal_is_the_animals():
    for said in ("my dog is having a seizure and he is shaking", "the puppy fell and he is not breathing",
                 "my mare is in labor and she is bleeding", "my hen has frostbite on her comb"):
        assert first_aid_floor.kinds(said) == [], said


def test_a_person_hurt_still_gets_the_floor():
    assert first_aid_floor.kinds("the bull knocked him down and he is not breathing") == ["cpr"]
    assert first_aid_floor.kinds("my dog bit my son and he is bleeding") == ["bleeding"]
    assert first_aid_floor.kinds("the horse kicked me and i am bleeding") == ["bleeding"]
    assert "unconscious" in first_aid_floor.kinds("the goat kicked her in the head and she is not responding")
    assert first_aid_floor.kinds("my wife has frostbite on her toes") == ["hypothermia"]
