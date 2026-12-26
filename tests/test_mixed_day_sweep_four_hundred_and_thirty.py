"""
tests/test_mixed_day_sweep_four_hundred_and_thirty.py — mixed day sweep 430, bees in winter.

What it is: the fixes from putting bees in winter through whole turns. What it does: checks that wrapping, opening in
the cold, dead bees out front, a mouse guard, ventilation and the spring check reach core/animal_facts' answers no
route reached, that a candy board reaches the fondant row (widened) and that hefting a hive reaches a new BEES_COLD
row, each of which went to the model. How: the route list and animal_facts.say.
"""

from core import animal_facts, assistant_turn


def _routes(said: str) -> list:
    """The tools whose routes take these words."""
    return [n for n, p, *_ in assistant_turn._OWN_TOOLS if p.search(said)]


def test_bees_in_winter_reach_their_rows():
    for said, start in (("should I wrap my beehive for winter", "Wrapping a hive"),
                        ("can I open the hive in winter", "Opening a hive in winter"),
                        ("dead bees in front of the hive", "Dead bees in front of the hive"),
                        ("what is a candy board", "Syrup is for spring and fall"),
                        ("should I put a mouse guard on", "Mice in a beehive"),
                        ("my hive is heavy in back", "Hefting a hive"),
                        ("do bees need ventilation in winter", "Getting bees ready for winter"),
                        ("when should I check my bees in spring", "The first check of a hive"),
                        ("how cold is too cold to open a hive", "Opening a hive in winter")):
        assert "animal_facts" in _routes(said), said
        assert animal_facts.say(None, said).startswith(start), said
