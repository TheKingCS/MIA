"""
tests/test_mixed_day_sweep_six_hundred_and_eight.py — mixed day sweep 608, dogs and cats.

What it is: the fix from putting a day of dog and cat questions through whole turns (13 of 14 were code). What it
does: checks that a cat's hairballs get core/animal_facts' new row through a new route, while a cat throwing up blood or
hairballs, said as it happens, keeps the throwing-up row with its vet signs. How: the route list and animal_facts.say.
"""

from core import animal_facts, assistant_turn


def _routes(said: str) -> list:
    """The tools whose routes take these words."""
    return [n for n, p, *_ in assistant_turn._OWN_TOOLS if p.search(said)]


def test_hairballs_get_their_row():
    for said in ("why does my cat throw up hairballs", "how do I stop my cat's hairballs"):
        assert "animal_facts" in _routes(said), said
        assert animal_facts.say(None, said).startswith("Hairballs"), said


def test_a_cat_throwing_up_blood_keeps_the_throwing_up_row():
    for said in ("my cat is throwing up blood", "the cat is throwing up hairballs"):
        assert animal_facts.say(None, said).startswith("A cat throwing up"), said
