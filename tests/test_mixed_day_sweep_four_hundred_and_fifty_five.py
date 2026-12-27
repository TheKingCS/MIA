"""
tests/test_mixed_day_sweep_four_hundred_and_fifty_five.py — mixed day sweep 455, bees in winter.

What it is: the fixes from putting a beekeeper's winter through whole turns. What it does: checks that mice in the
hive (it got mice in the house), a hive alive in winter, mites in winter and the spring check reach core/animal_facts'
bee rows (no route reached them), that bees fed in winter reach the fondant row (widened; it got the fall prep), and a
moisture quilt (it got "which animal?") a new BEES_COLD row; condensation on a window isn't the bees'. How: the route
list and animal_facts.say.
"""

from core import animal_facts, assistant_turn


def _routes(said: str) -> list:
    """The tools whose routes take these words."""
    return [n for n, p, *_ in assistant_turn._OWN_TOOLS if p.search(said)]


def test_bees_in_winter_reach_their_rows():
    for said, start in (("do my bees need to be fed in winter", "Syrup is for spring and fall"),
                        ("how do I know if my hive is still alive", "Telling if bees are alive in winter"),
                        ("should I treat for mites in winter", "Mites in winter"),
                        ("what is a moisture quilt", "A moisture quilt"),
                        ("when do I start feeding bees in spring", "The first check of a hive after winter"),
                        ("how do I keep mice out of the hive", "Mice in a beehive")):
        assert "animal_facts" in _routes(said), said
        assert animal_facts.say(None, said).startswith(start), said


def test_condensation_on_a_window_is_not_the_bees():
    assert not (animal_facts.say(None, "my windows have condensation") or "").startswith("A moisture quilt")
