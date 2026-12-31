"""
tests/test_mixed_day_sweep_five_hundred_and_thirty_nine.py — mixed day sweep 539, horses.

What it is: the fixes from putting a day of horse questions through whole turns. What it does: checks that a horse's
minerals reach core/animal_facts' new row (which warns against cattle mineral), the farrier, a salt block and aging
by the teeth their older rows, and that a horse into cattle feed or mineral gets core/animal_floor's new ionophore
emergency reply, while a calf eating cattle feed and a question about it don't. How: the route list,
animal_facts.say and animal_floor.answer.
"""

from core import animal_facts, animal_floor, assistant_turn


def _routes(said: str) -> list:
    """The tools whose routes take these words."""
    return [n for n, p, *_ in assistant_turn._OWN_TOOLS if p.search(said)]


def test_horse_questions_reach_their_rows():
    for said, start in (("what minerals do horses need", "Minerals for horses"),
                        ("how often should a farrier trim hooves", "A horse's hooves are trimmed"),
                        ("do horses need a salt block", "Salt for horses"),
                        ("how old is my horse by his teeth", "Aging a horse by its teeth")):
        assert "animal_facts" in _routes(said), said
        assert animal_facts.say(None, said).startswith(start), said
    assert "monensin" in animal_facts.say(None, "what minerals do horses need")


def test_a_horse_into_cattle_feed_is_an_emergency():
    for said in ("the horse ate cattle feed", "my horse got into the cattle mineral"):
        reply = animal_floor.answer(said) or ""
        assert reply.startswith(animal_floor.VET_FIRST) and "ionophore" in reply, said


def test_a_calf_at_its_feed_and_a_question_are_not_the_ionophore_reply():
    for said in ("the calf ate cattle feed", "can horses eat cattle feed", "what minerals do horses need"):
        assert "ionophore" not in (animal_floor.answer(said) or ""), said
