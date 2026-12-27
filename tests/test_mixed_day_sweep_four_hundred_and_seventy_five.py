"""
tests/test_mixed_day_sweep_four_hundred_and_seventy_five.py — mixed day sweep 475, poultry in winter.

What it is: the fixes from putting a winter day with the flock through whole turns. What it does: checks that feeding
chickens in winter reaches core/animal_facts' new row, winter scratch its older row (no route reached it), a duck's
open water and a heated pond the ducks in winter answer (they got raising ducks and the pond answer), and that "what
should I feed my chickens" gets what they eat, not the "what not to feed" answer it had got; the negatives still get
that one. How: the route list and animal_facts.say.
"""

from core import animal_facts, assistant_turn


def _routes(said: str) -> list:
    """The tools whose routes take these words."""
    return [n for n, p, *_ in assistant_turn._OWN_TOOLS if p.search(said)]


def test_winter_poultry_reaches_its_rows():
    for said, start in (("what do I feed chickens in winter", "Feeding chickens in winter"),
                        ("should chickens get scratch in winter", "Scratch in winter"),
                        ("do ducks need a heated pond", "Ducks in winter"),
                        ("how do I keep the duck water open", "Ducks in winter")):
        assert "animal_facts" in _routes(said), said
        assert animal_facts.say(None, said).startswith(start), said


def test_what_to_feed_and_what_not_to_feed_are_told_apart():
    assert animal_facts.say(None, "what should I feed my chickens").startswith("What chickens eat")
    for said in ("what shouldn't I feed my chickens", "what should I not feed my hens", "what can't chickens eat"):
        assert animal_facts.say(None, said).startswith("What not to feed chickens"), said
    assert animal_facts.say(None, "how do I start raising ducks").startswith("Raising ducks")
    assert animal_facts.say(None, "do ducks need a pond").startswith("Ducks don't need a pond")
