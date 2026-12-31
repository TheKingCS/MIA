"""
tests/test_mixed_day_sweep_five_hundred_and_seventy.py — mixed day sweep 570, root crops.

What it is: the fix from putting a day of root crop questions through whole turns. What it does: checks that "when
are onions ready" (a garden crop named, being ready) reaches core/garden_facts.harvest_when, and that dinner or the
turkey being ready never does. How: the route list and harvest_when.
"""

from core import assistant_turn, garden_facts


def _routes(said: str) -> list:
    """The tools whose routes take these words."""
    return [n for n, p, *_ in assistant_turn._OWN_TOOLS if p.search(said)]


def test_a_crop_being_ready_reaches_harvest_when():
    for said, start in (("when are onions ready", "Onions:"), ("when are my carrots ready to pull", "Carrots:")):
        assert "harvest_when" in _routes(said), said
        assert garden_facts.harvest_when(None, said).startswith(start), said


def test_dinner_or_the_turkey_being_ready_is_not_a_harvest():
    for said in ("when is dinner ready", "when is the turkey ready"):
        assert "harvest_when" not in _routes(said), said
