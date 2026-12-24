"""
tests/test_mixed_day_sweep_three_hundred_and_ninety.py — mixed day sweep 390, bees in winter.

What it is: the fixes from putting the bees' depth of winter through whole turns. What it does: checks that telling if
they're alive, fondant (which got the syrup answer), a heavy hive, wrapping, flying in January, winter mite treatment,
opening the hive and mice reach core/animal_facts' new BEES_COLD rows, each of which went to the model, and that dead
bees in front of the hive keep their own answer. How: the route list and animal_facts.say.
"""

from core import animal_facts, assistant_turn


def _routes(said: str) -> list:
    """The tools whose routes take these words."""
    return [n for n, p, *_ in assistant_turn._OWN_TOOLS if p.search(said)]


def test_bees_in_winter_reach_their_rows():
    for said, start in (("how do I know if my bees are alive in winter", "Telling if bees are alive"),
                        ("how do I make fondant for bees", "Fondant or a sugar brick"),
                        ("the hive is heavy, is that good", "A heavy hive in winter"),
                        ("should I wrap my beehive", "Wrapping a hive"),
                        ("bees are flying in January", "Bees flying on a warm winter day"),
                        ("how do I treat for mites in winter", "Mites in winter"),
                        ("is it ok to open the hive in winter", "Opening a hive in winter"),
                        ("mice in the beehive", "Mice in a beehive"),
                        ("what do bees need in winter", "Getting bees ready for winter")):
        assert "animal_facts" in _routes(said), said
        assert animal_facts.say(None, said).startswith(start), said


def test_dead_bees_in_front_keep_their_answer():
    assert animal_facts.say(None, "there are dead bees in front of the hive").startswith("Dead bees in front")
