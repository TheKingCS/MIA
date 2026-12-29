"""
tests/test_mixed_day_sweep_five_hundred_and_twenty_two.py — mixed day sweep 522, the wood stove.

What it is: the fix from putting a day of wood stove questions through whole turns. What it does: checks that "is it
safe to burn cardboard in the stove" reaches core/offgrid_rules' older cardboard row, and that the house smelling of
smoke still gets the emergency floor's answer (a turn, not this route). How: the route list and
offgrid_rules.offgrid_rule.
"""

from core import assistant_turn, offgrid_rules


def _routes(said: str) -> list:
    """The tools whose routes take these words."""
    return [n for n, p, *_ in assistant_turn._OWN_TOOLS if p.search(said)]


def test_burning_cardboard_reaches_its_row():
    for said in ("is it safe to burn cardboard in the stove", "can I burn cardboard in the wood stove"):
        assert "offgrid_rule" in _routes(said), said
        assert offgrid_rules.offgrid_rule(None, said).startswith("Cardboard in a wood stove"), said


def test_the_cardboard_route_is_not_a_smoke_smell():
    cardboard = next(p for n, p, *_ in assistant_turn._OWN_TOOLS if n == "offgrid_rule" and "cereal box" in p.pattern)
    assert not cardboard.search("the house smells like smoke")
