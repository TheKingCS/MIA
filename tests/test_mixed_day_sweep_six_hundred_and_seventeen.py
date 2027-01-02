"""
tests/test_mixed_day_sweep_six_hundred_and_seventeen.py — mixed day sweep 617, plumbing (all code), then dogs.

What it is: the fix from putting a day of dog questions through whole turns. What it does: checks that a dog
scratching so much and a dog's bad breath get core/animal_facts' scratching and bad breath rows (widened), through a
new route, while a cat's bad breath keeps the cat's row and brushing a dog's teeth its own. How: the route list and
animal_facts.say.
"""

from core import animal_facts, assistant_turn


def _routes(said: str) -> list:
    """The tools whose routes take these words."""
    return [n for n, p, *_ in assistant_turn._OWN_TOOLS if p.search(said)]


def test_a_scratching_dog_and_bad_breath_get_their_rows():
    for said, start in (("why is my dog scratching so much", "A dog that keeps scratching"),
                        ("why does my dog have bad breath", "Bad breath in a dog"),
                        ("my dog's breath stinks", "Bad breath in a dog")):
        assert "animal_facts" in _routes(said), said
        assert animal_facts.say(None, said).startswith(start), said


def test_a_cats_breath_and_brushing_keep_their_own_rows():
    assert animal_facts.say(None, "why does my cat have bad breath").startswith("A cat with bad breath")
    assert animal_facts.say(None, "how do I brush my dog's teeth").startswith("Brushing a dog's teeth")
