"""
tests/test_mixed_day_sweep_three_hundred_and_ninety_five.py — mixed day sweep 395, horses in winter.

What it is: the fixes from putting the horses' winter through whole turns. What it does: checks that snow for water
(which got the chickens' answer), a trough freezing, shoes and snowballs, clipping and how cold
is too cold reach core/animal_facts' new HORSES_COLD rows, that a horse not drinking enough, colic and the farrier reach the answers no route
reached, each of which went to the model, and that the chickens and snow keep their answer. How: the route list and
animal_facts.say.
"""

from core import animal_facts, assistant_turn


def _routes(said: str) -> list:
    """The tools whose routes take these words."""
    return [n for n, p, *_ in assistant_turn._OWN_TOOLS if p.search(said)]


def test_horses_in_winter_reach_their_rows():
    for said, start in (("can horses eat snow for water", "Snow isn't enough water for horses"),
                        ("my horse isn't drinking enough", "A horse not drinking in winter"),
                        ("how do I keep the horse trough from freezing", "Keeping a trough from freezing"),
                        ("should I pull my horse's shoes for winter", "Shoes in winter"),
                        ("snowballs in my horse's hooves", "Shoes in winter"),
                        ("should I clip my horse", "Clipping a horse"),
                        ("how cold is too cold for a horse", "Horses handle cold well"),
                        ("how do I tell if my horse is colicking", "Colic (belly pain)"),
                        ("how often does a farrier need to come", "A horse's hooves are trimmed")):
        assert "animal_facts" in _routes(said), said
        assert animal_facts.say(None, said).startswith(start), said


def test_chickens_and_snow_keep_their_answer():
    assert animal_facts.say(None, "can chickens eat snow").startswith("Chickens peck at snow")
