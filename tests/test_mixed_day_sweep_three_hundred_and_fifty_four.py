"""
tests/test_mixed_day_sweep_three_hundred_and_fifty_four.py — mixed day sweep 354, the flock in winter.

What it is: the fixes from putting the chickens in winter through whole turns. What it does: checks that a heat lamp,
a frostbitten comb and light in the coop (answers core/animal_facts had, with no route) are routed, that a hen sitting
on her eggs reaches the older broody answer, that how much a flock eats in winter reaches the older feed answer, and
that hens that won't go out in the snow have a row of their own (each went to the
model). How: animal_facts.hen_answer, say and the route list.
"""

from types import SimpleNamespace

from core import animal_facts, assistant_turn


def _routes(said: str) -> list:
    """The tools whose routes take these words."""
    return [n for n, p, *_ in assistant_turn._OWN_TOOLS if p.search(said)]


def test_the_flock_in_winter_is_routed():
    for said, start in (("do my chickens need a heat lamp", "Grown chickens don't need a heat lamp"),
                        ("a hen has frostbite on her comb", "Black spots on a chicken's comb"),
                        ("should I add light to the coop", "Lights for winter laying"),
                        ("my hen is sitting on eggs and won't move", "A broody hen stays on the nest"),
                        ("how much feed do my chickens eat in winter", "A laying hen eats about 1/4 lb"),
                        ("the chickens won't come out of the coop in the snow", "Many hens won't walk on snow")):
        assert "animal_facts" in _routes(said), said
        assert animal_facts.say(SimpleNamespace(), said).startswith(start), said


def test_the_new_hen_rows():
    assert animal_facts.hen_answer("my hen is broody") == animal_facts.BROODY
