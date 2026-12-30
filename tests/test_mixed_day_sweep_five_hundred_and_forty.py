"""
tests/test_mixed_day_sweep_five_hundred_and_forty.py — mixed day sweep 540, pigs.

What it is: the fixes from putting a day of pig questions through whole turns. What it does: checks that a pig's
minerals reach core/animal_facts' new row, a heat lamp the winter row (which now says grown pigs don't need one and
piglets do need warmth), a butcher hog's size the butcher-weight row (widened), and rooting and an electric fence
their older rows. How: the route list and animal_facts.say.
"""

from core import animal_facts, assistant_turn


def _routes(said: str) -> list:
    """The tools whose routes take these words."""
    return [n for n, p, *_ in assistant_turn._OWN_TOOLS if p.search(said)]


def test_pig_questions_reach_their_rows():
    for said, start in (("what minerals do pigs need", "Minerals for pigs"),
                        ("do pigs need a heat lamp", "Pigs in winter"),
                        ("how big is a butcher hog", "A pig takes about 6 months"),
                        ("why is my pig rooting so much", "Pigs root"),
                        ("how do I keep pigs in an electric fence", "Training pigs to an electric fence")):
        assert "animal_facts" in _routes(said), said
        assert animal_facts.say(None, said).startswith(start), said
    assert "heat lamp" in animal_facts.say(None, "do pigs need a heat lamp")
