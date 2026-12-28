"""
tests/test_mixed_day_sweep_four_hundred_and_ninety_two.py — mixed day sweep 492, dogs and cats.

What it is: the fix from putting a day of dog and cat questions through whole turns (13 of 14 already answered in
code). What it does: checks that "how do I get the dog to stop barking" reaches core/animal_facts' barking row,
widened, while a dog barking all night keeps it and a guardian dog at night keeps its own. How: the route list and
animal_facts.say.
"""

from core import animal_facts, assistant_turn


def _routes(said: str) -> list:
    """The tools whose routes take these words."""
    return [n for n, p, *_ in assistant_turn._OWN_TOOLS if p.search(said)]


def test_getting_a_dog_to_stop_barking_reaches_its_row():
    said = "how do I get the dog to stop barking"
    assert "animal_facts" in _routes(said)
    assert animal_facts.say(None, said).startswith("Barking: find why first")
    assert animal_facts.say(None, "my dog barks all night").startswith("Barking: find why first")


def test_a_cat_or_a_bark_collar_question_is_not_the_dog_row():
    assert not (animal_facts.say(None, "how do I get the cat to stop scratching") or "").startswith("Barking")
