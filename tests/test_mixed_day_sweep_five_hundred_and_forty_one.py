"""
tests/test_mixed_day_sweep_five_hundred_and_forty_one.py — mixed day sweep 541, rabbits.

What it is: the fixes from putting a day of rabbit questions through whole turns. What it does: checks that a
rabbit's minerals reach core/animal_facts' new row, lettuce the what-can-eat table's new row (romaine yes, iceberg
no), how much a rabbit should eat the feeding row (widened), and breeding and weaning their older rows. How: the
route list and animal_facts.say.
"""

from core import animal_facts, assistant_turn


def _routes(said: str) -> list:
    """The tools whose routes take these words."""
    return [n for n, p, *_ in assistant_turn._OWN_TOOLS if p.search(said)]


def test_rabbit_questions_reach_their_rows():
    for said, start in (("what minerals do rabbits need", "Minerals for rabbits"),
                        ("how much should a rabbit eat a day", "Feeding a rabbit"),
                        ("when can I breed my doe rabbit", "Breeding rabbits"),
                        ("when do baby rabbits wean", "Baby rabbits leave their mother"),
                        ("can rabbits eat lettuce", "Lettuce for rabbits")):
        assert "animal_facts" in _routes(said), said
        assert animal_facts.say(None, said).startswith(start), said
    assert "not iceberg" in animal_facts.say(None, "can rabbits eat lettuce")


def test_lettuce_is_answered_for_the_other_animals_too():
    assert animal_facts.say(None, "can chickens eat lettuce").startswith("Lettuce for chickens")
