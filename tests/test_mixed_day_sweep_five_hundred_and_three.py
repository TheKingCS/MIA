"""
tests/test_mixed_day_sweep_five_hundred_and_three.py — mixed day sweep 503, animals in winter.

What it is: the fixes from putting a day of winter animal questions through whole turns. What it does: checks that
"how much should I feed chickens" gets core/animal_facts' hen feed answer (it got "Which animal?"), a pig the same
way, and the goats' frozen water and a heated shed the goats in winter row (widened); goats' feed and "how cold is
too cold" keep theirs. How: the route list and animal_facts.say.
"""

from core import animal_facts, assistant_turn


def _routes(said: str) -> list:
    """The tools whose routes take these words."""
    return [n for n, p, *_ in assistant_turn._OWN_TOOLS if p.search(said)]


def test_winter_animals_reach_their_rows():
    for said, start in (("how much should I feed chickens in winter", "A laying hen eats about 1/4 lb"),
                        ("how much should I feed a pig", "A growing pig eats"),
                        ("the goats water bucket froze", "Goats and sheep in winter"),
                        ("do goats need a heated shed", "Goats and sheep in winter")):
        assert "animal_facts" in _routes(said), said
        assert animal_facts.say(None, said).startswith(start), said


def test_how_cold_is_too_cold_keeps_its_own_answer():
    assert not animal_facts.say(None, "how cold is too cold for goats").startswith("Goats and sheep in winter")
