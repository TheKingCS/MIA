"""
tests/test_mixed_day_sweep_three_hundred_and_fifty_seven.py — mixed day sweep 357, the herd in winter.

What it is: the fixes from putting goats and cattle in winter through whole turns. What it does: checks that a coat for
goats (an answer core/animal_facts had, with no route), cattle in mud, more feed in the cold, goats in the snow, when
hay starts and a doe due to kid reach core/animal_facts, and that a winter's hay with no animals named asks which (each
went to the model). How: animal_facts.say, the route list and hay_needed's route.
"""

from types import SimpleNamespace

from core import animal_facts, assistant_turn


def _routes(said: str) -> list:
    """The tools whose routes take these words."""
    return [n for n, p, *_ in assistant_turn._OWN_TOOLS if p.search(said)]


def test_the_herd_in_winter_reaches_its_rows():
    for said, start in (("do goats need a coat in winter", "Goats and sheep in winter"),
                        ("the cows are standing in the mud", "Cattle in deep mud"),
                        ("the cattle need more feed in the cold", "Yes: below their comfort point"),
                        ("should the goats be inside in the snow", "Goats hate snow"),
                        ("when should I start feeding hay", "Start feeding hay when"),
                        ("my doe is due to kid in January", "A doe due to kid")):
        assert "animal_facts" in _routes(said), said
        assert animal_facts.say(SimpleNamespace(), said).startswith(start), said


def test_a_winters_hay_is_the_hay_sums():
    for said in ("will I have enough hay for the winter", "how many bales do I need for winter"):
        assert "hay_needed" in _routes(said), said
