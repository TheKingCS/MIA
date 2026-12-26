"""
tests/test_mixed_day_sweep_four_hundred_and_forty_four.py — mixed day sweep 444, ducks in winter.

What it is: the fixes from putting ducks in winter through whole turns. What it does: checks that duck feed and
bedding reach core/animal_facts' answers no route reached, and that ducks that stopped laying (they got the laying
breeds) and ducks out in the snow (it got "which animal?") reach new GEESE_COLD rows; hens that stopped laying keep
their own route. How: the route list and animal_facts.say.
"""

from core import animal_facts, assistant_turn


def _routes(said: str) -> list:
    """The tools whose routes take these words."""
    return [n for n, p, *_ in assistant_turn._OWN_TOOLS if p.search(said)]


def test_ducks_in_winter_reach_their_rows():
    for said, start in (("why did my ducks stop laying", "Ducks that stopped laying"),
                        ("what do I feed ducks in winter", "Feeding ducks"),
                        ("do ducks need bedding", "Bedding for ducks"),
                        ("should I let my ducks out in the snow", "Ducks out in the snow")):
        assert "animal_facts" in _routes(said), said
        assert animal_facts.say(None, said).startswith(start), said


def test_hens_that_stopped_laying_are_not_the_ducks_answer():
    assert not (animal_facts.say(None, "why did my hens stop laying") or "").startswith("Ducks that stopped laying")
