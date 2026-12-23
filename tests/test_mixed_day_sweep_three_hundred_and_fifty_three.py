"""
tests/test_mixed_day_sweep_three_hundred_and_fifty_three.py — mixed day sweep 353, around Christmas.

What it is: the fixes from putting Christmas questions through whole turns. What it does: checks that ham, poinsettia,
mistletoe and lilies are in the table of what animals can eat ("is X poisonous to dogs" read as well as "for"), that
pigs are read at all (their entry had sat inside a comment, so "can pigs eat ham?" never had an answer), that cats get
their own lily warning, and that thawing a turkey in the fridge, how long leftovers keep and the Christmas tree reach
code (each went to the model). How: animal_facts.can_eat, house_fixes.house_fix and the route list.
"""

from types import SimpleNamespace

from core import animal_facts, assistant_turn, house_fixes


def _routes(said: str) -> list:
    """The tools whose routes take these words."""
    return [n for n, p, *_ in assistant_turn._OWN_TOOLS if p.search(said)]


def test_the_christmas_table_and_plants_for_animals():
    assert animal_facts.can_eat("can dogs eat ham").startswith("Ham for dogs: a small bite")
    assert animal_facts.can_eat("is poinsettia poisonous to dogs").startswith("Poinsettia for dogs: it's only mildly")
    assert "kidney failure in cats" in animal_facts.can_eat("are lilies toxic to cats")
    assert animal_facts.can_eat("is mistletoe poisonous to dogs").startswith("Mistletoe for dogs: no")


def test_pigs_are_read_by_the_food_table():
    assert animal_facts.can_eat("can pigs eat ham").startswith("Ham for pigs: no")
    assert animal_facts.can_eat("can pigs eat grapes") == "Grapes for pigs: yes, a few."


def test_the_turkey_the_leftovers_and_the_tree_are_routed():
    assert "cook_time" in _routes("how long to thaw a turkey in the fridge")
    assert "making_food" in _routes("how long are leftovers good for")
    for said in ("how do I keep the Christmas tree from drying out", "the Christmas tree is dropping needles"):
        assert "house_fix" in _routes(said), said
        assert house_fixes.house_fix(SimpleNamespace(), said).startswith("A cut Christmas tree"), said
