"""
tests/test_mixed_day_sweep_four_hundred_and_ninety_four.py — mixed day sweep 494, the wood stove.

What it is: the fixes from putting a day of wood stove questions through whole turns. What it does: checks that a
stove smoking into the house reaches core/fix_rules' row (offgrid_rule's route took it and had nothing) and
cleaning the ash out core/offgrid_rules' ash row, widened; a bare "door gasket" stays the model's (a fridge, an
oven or a stove). How: the route list, fix_rules.fix_rule and offgrid_rules.offgrid_rule.
"""

from core import assistant_turn, fix_rules, offgrid_rules


def _routes(said: str) -> list:
    """The tools whose routes take these words."""
    return [n for n, p, *_ in assistant_turn._OWN_TOOLS if p.search(said)]


def test_a_smoking_stove_and_the_ash_reach_their_rows():
    said = "the stove is smoking into the house"
    assert _routes(said)[0] == "fix_rule"
    assert fix_rules.fix_rule(None, said).startswith("A stove smoking into the house")
    said = "how do I clean the ash out"
    assert "offgrid_rule" in _routes(said)
    assert offgrid_rules.offgrid_rule(None, said).startswith("Wood stove ashes")


def test_a_bare_door_gasket_is_not_the_stove_answer():
    assert not (offgrid_rules.offgrid_rule(None, "the fridge door gasket is torn") or "").startswith("Replacing a wood stove")
