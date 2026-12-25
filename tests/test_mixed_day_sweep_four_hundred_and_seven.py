"""
tests/test_mixed_day_sweep_four_hundred_and_seven.py — mixed day sweep 407, cattle in winter.

What it is: the fixes from putting the herd's winter through whole turns. What it does: checks that when cows calve and
whether they need minerals reach core/animal_facts answers no route reached, and that getting ready for calving (which
got "which animal?") reaches its new LAMBING row, each of which went to the model. How: the route list and
animal_facts.say.
"""

from core import animal_facts, assistant_turn


def _routes(said: str) -> list:
    """The tools whose routes take these words."""
    return [n for n, p, *_ in assistant_turn._OWN_TOOLS if p.search(said)]


def test_cattle_in_winter_reach_their_rows():
    for said, start in (("when do cows calve", "A cow carries about 283 days"),
                        ("what do I need for calving", "Getting ready for calving"),
                        ("do cows need minerals in winter", "Minerals for cattle")):
        assert "animal_facts" in _routes(said), said
        assert animal_facts.say(None, said).startswith(start), said
