"""
tests/test_mixed_day_sweep_five_hundred_and_forty_two.py — mixed day sweep 542, ducks and geese.

What it is: the fixes from putting a day of duck and goose questions through whole turns. What it does: checks that
a duck's or goose's minerals and geese per acre reach core/animal_facts' new rows and when geese lay its older row,
and that how much a duck should eat reaches core/livestock_sums' lay_rate (its route widened). How: the route list,
animal_facts.say and lay_rate.
"""

from types import SimpleNamespace

from core import animal_facts, assistant_turn, livestock_sums


def _routes(said: str) -> list:
    """The tools whose routes take these words."""
    return [n for n, p, *_ in assistant_turn._OWN_TOOLS if p.search(said)]


def test_duck_and_goose_questions_reach_their_rows():
    for said, start in (("what minerals do ducks need", "Minerals for ducks and geese"),
                        ("what minerals do geese need", "Minerals for ducks and geese"),
                        ("how many geese per acre", "Geese on pasture"),
                        ("when do geese lay eggs", "Geese lay seasonally")):
        assert "animal_facts" in _routes(said), said
        assert animal_facts.say(None, said).startswith(start), said


def test_how_much_a_duck_should_eat_is_worked_out_by_lay_rate():
    said = "how much should a duck eat a day"
    assert "lay_rate" in _routes(said) and "animal_facts" not in _routes(said)
    assert livestock_sums.lay_rate(SimpleNamespace(), said).startswith("A grown duck eats about 0.33 to 0.4 lb")


def test_what_ducks_eat_keeps_its_older_row():
    assert animal_facts.say(None, "what do ducks eat").startswith("Feeding ducks")
