"""
tests/test_mixed_day_sweep_four_hundred_and_sixteen.py — mixed day sweep 416, raising rabbits.

What it is: the fixes from putting a rabbitry through whole turns. What it does: checks that a rabbit's cage size and
a rabbit pulling her fur and what a nest box is (those rows widened) reach core/animal_facts' answers no route reached,
and that how often she can have babies and bucks to does reach its new RABBITS_COLD rows, each of which went to the model (or, for the first, got
the gestation answer); how long she's pregnant keeps its own, and a dog's or a goat's litters stay theirs. How: the route list and animal_facts.say.
"""

from core import animal_facts, assistant_turn


def _routes(said: str) -> list:
    """The tools whose routes take these words."""
    return [n for n, p, *_ in assistant_turn._OWN_TOOLS if p.search(said)]


def test_raising_rabbits_reaches_its_rows():
    for said, start in (("how often can a rabbit have babies", "How often a rabbit can have babies"),
                        ("my rabbit pulled out her fur", "A doe pulling her fur"),
                        ("how big a cage for a rabbit", "A rabbit needs a cage or hutch"),
                        ("how many rabbits does a buck need", "Bucks to does"),
                        ("what is a nest box for rabbits", "A nest box for a rabbit: a wooden box")):
        assert "animal_facts" in _routes(said), said
        assert animal_facts.say(None, said).startswith(start), said


def test_how_long_shes_pregnant_keeps_its_answer():
    assert animal_facts.say(None, "how long are rabbits pregnant").startswith("A rabbit carries about 31 days")


def test_a_dogs_and_a_goats_litters_are_not_a_rabbits():
    assert animal_facts.say(None, "how many litters does a dog have a year").startswith("A dog usually has")
    assert animal_facts.say(None, "how many litters does a goat doe have").startswith("A goat usually has")
