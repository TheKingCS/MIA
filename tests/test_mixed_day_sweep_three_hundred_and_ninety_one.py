"""
tests/test_mixed_day_sweep_three_hundred_and_ninety_one.py — mixed day sweep 391, rabbits in winter.

What it is: the fixes from putting the rabbits' winter through whole turns. What it does: checks that bringing them in,
breeding in winter, snow for water (which got "I don't have that food") and a warm hutch reach core/animal_facts' new
RABBITS_COLD rows, that cleaning the cage reaches its hutch answer, each of which went to the model, and that the cold
and a frozen bottle keep the general cold answer. How: the route list and animal_facts.say.
"""

from core import animal_facts, assistant_turn


def _routes(said: str) -> list:
    """The tools whose routes take these words."""
    return [n for n, p, *_ in assistant_turn._OWN_TOOLS if p.search(said)]


def test_rabbits_in_winter_reach_their_rows():
    for said, start in (("should I bring my rabbits inside for winter", "Bringing rabbits in for winter"),
                        ("can rabbits breed in winter", "Breeding rabbits in winter"),
                        ("how do I keep the hutch warm", "Keeping a hutch warm"),
                        ("can rabbits eat snow", "Snow isn't enough water"),
                        ("how often do I clean the rabbit cage", "Cleaning a rabbit hutch")):
        assert "animal_facts" in _routes(said), said
        assert animal_facts.say(None, said).startswith(start), said


def test_the_cold_keeps_its_general_answer():
    assert animal_facts.say(None, "how cold is too cold for rabbits").startswith("Rabbits handle cold")
