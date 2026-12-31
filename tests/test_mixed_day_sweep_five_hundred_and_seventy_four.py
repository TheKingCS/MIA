"""
tests/test_mixed_day_sweep_five_hundred_and_seventy_four.py — mixed day sweep 574, pets.

What it is: the fix from putting a day of pet questions through whole turns. What it does: checks that training a
dog or puppy to sit reaches core/animal_facts' older teaching-sit row (widened for "train"), and that sitting
somewhere in particular (in the truck) isn't routed there. How: the route list and animal_facts.say.
"""

from core import animal_facts, assistant_turn


def _routes(said: str) -> list:
    """The tools whose routes take these words."""
    return [n for n, p, *_ in assistant_turn._OWN_TOOLS if p.search(said)]


def test_training_a_dog_to_sit_reaches_its_row():
    for said in ("how do I train my dog to sit", "how do I train my puppy to sit"):
        assert "animal_facts" in _routes(said), said
        assert animal_facts.say(None, said).startswith("Teaching sit"), said


def test_sitting_in_the_truck_is_not_routed_to_the_row():
    assert "animal_facts" not in _routes("how do I train my dog to sit in the truck")
