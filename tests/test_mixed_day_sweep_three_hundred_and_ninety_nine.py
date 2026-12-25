"""
tests/test_mixed_day_sweep_three_hundred_and_ninety_nine.py — mixed day sweep 399, ducks and geese in winter.

What it is: the fixes from putting the waterfowl's winter through whole turns. What it does: checks that a heat lamp,
the water freezing, swimming and a pool reach core/animal_facts' ducks in winter, that geese's feed, a hissing goose and
telling a drake reach their answers no route reached, and that geese's shelter reaches the new GEESE_COLD row, each of
which went to the model. How: the route list and animal_facts.say.
"""

from core import animal_facts, assistant_turn


def _routes(said: str) -> list:
    """The tools whose routes take these words."""
    return [n for n, p, *_ in assistant_turn._OWN_TOOLS if p.search(said)]


def test_ducks_and_geese_in_winter_reach_their_rows():
    for said, start in (("do ducks need a heat lamp in winter", "Ducks in winter"),
                        ("how do I keep the duck water from freezing", "Ducks in winter"),
                        ("can ducks swim in winter", "Ducks in winter"),
                        ("do ducks need a pool in winter", "Ducks in winter"),
                        ("what do geese eat in winter", "Feeding geese"),
                        ("my goose is hissing at me", "Aggressive geese"),
                        ("how do I tell a duck from a drake", "Telling drakes from ducks"),
                        ("do geese need shelter in winter", "Geese in winter")):
        assert "animal_facts" in _routes(said), said
        assert animal_facts.say(None, said).startswith(start), said
