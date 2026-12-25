"""
tests/test_mixed_day_sweep_four_hundred_and_twenty_two.py — mixed day sweep 422, sheep in winter.

What it is: the fixes from putting sheep in winter through whole turns. What it does: checks that a barn for sheep in
winter and foot rot reach core/animal_facts' answers no route reached, and that shearing before winter reaches its new
GOATS_COLD row (it got "which animal?"); asking when to shear keeps the spring shearing answer. How: the route list and
animal_facts.say.
"""

from core import animal_facts, assistant_turn


def _routes(said: str) -> list:
    """The tools whose routes take these words."""
    return [n for n, p, *_ in assistant_turn._OWN_TOOLS if p.search(said)]


def test_sheep_in_winter_reach_their_rows():
    for said, start in (("do sheep need a barn in winter", "Goats and sheep in winter"),
                        ("what is foot rot", "Foot rot in sheep"),
                        ("should I shear before winter", "Shearing before winter")):
        assert "animal_facts" in _routes(said), said
        assert animal_facts.say(None, said).startswith(start), said


def test_asking_when_to_shear_keeps_the_spring_answer():
    assert animal_facts.say(None, "when should I shear my sheep").startswith("Shearing sheep: once a year")
