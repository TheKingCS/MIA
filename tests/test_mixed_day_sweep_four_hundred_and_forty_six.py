"""
tests/test_mixed_day_sweep_four_hundred_and_forty_six.py — mixed day sweep 446, rabbits.

What it is: the fixes from putting a day with rabbits through whole turns. What it does: checks that rabbits outside in
winter reaches core/animal_facts' answer no route reached, that a rabbit's water freezing reaches a new RABBITS_COLD
row (sweep 101's frozen bottle, which got the general cold answer, now reaches it too), and carrots for rabbits (it got the food table's "which animal?") a new row; the chickens' frozen water keeps its
own answer. How: the route list and animal_facts.say.
"""

from core import animal_facts, assistant_turn


def _routes(said: str) -> list:
    """The tools whose routes take these words."""
    return [n for n, p, *_ in assistant_turn._OWN_TOOLS if p.search(said)]


def test_rabbit_questions_reach_their_rows():
    for said, start in (("how do I keep my rabbits' water from freezing", "A rabbit's water freezing"),
                        ("can rabbits stay outside in winter", "Rabbits handle cold"),
                        ("the rabbit water bottle froze", "A rabbit's water freezing"),
                        ("can rabbits eat carrots", "Carrots for rabbits")):
        assert "animal_facts" in _routes(said), said
        assert animal_facts.say(None, said).startswith(start), said


def test_the_chickens_frozen_water_keeps_its_answer():
    assert animal_facts.say(None, "the chickens' water froze").startswith("Chicken water freezing")
