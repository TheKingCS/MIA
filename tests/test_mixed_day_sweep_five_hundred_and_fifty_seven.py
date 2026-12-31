"""
tests/test_mixed_day_sweep_five_hundred_and_fifty_seven.py — mixed day sweep 557, chicks and meat birds.

What it is: the fixes from putting a day of chick and meat chicken questions through whole turns. What it does:
checks that a brooder's room, what chicks eat and raising meat chickens reach core/animal_facts' new rows, and that a
chick that won't eat is never the feeding row. How: the route list and animal_facts.say.
"""

from core import animal_facts, assistant_turn


def _routes(said: str) -> list:
    """The tools whose routes take these words."""
    return [n for n, p, *_ in assistant_turn._OWN_TOOLS if p.search(said)]


def test_chick_questions_reach_their_rows():
    for said, start in (("how many chicks can I put in a brooder", "A brooder's room"),
                        ("what do I feed baby chicks", "Feeding chicks"),
                        ("what do chicks eat", "Feeding chicks"),
                        ("how do I raise meat chickens", "Raising meat chickens")):
        assert "animal_facts" in _routes(said), said
        assert animal_facts.say(None, said).startswith(start), said


def test_a_chick_that_wont_eat_is_not_the_feeding_row():
    assert not (animal_facts.say(None, "my chick won't eat") or "").startswith("Feeding chicks")
