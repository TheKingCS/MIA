"""
tests/test_mixed_day_sweep_four_hundred_and_seventy_seven.py — mixed day sweep 477, firewood.

What it is: the fixes from putting a day of splitting and stacking through whole turns. What it does: checks that an
axe or a maul, knotty wood, a stuck wedge and burning wet wood reach core/offgrid_rules' older rows (three widened, one
no route reached), a face cord its new row, and kindling core/woods_rules' row; a full cord keeps its own answer. How:
the route list, offgrid_rules.offgrid_rule and woods_rules.woods_rule.
"""

from core import assistant_turn, offgrid_rules, woods_rules


def _routes(said: str) -> list:
    """The tools whose routes take these words."""
    return [n for n, p, *_ in assistant_turn._OWN_TOOLS if p.search(said)]


def test_firewood_reaches_its_rows():
    for said, start in (("what's the difference between an axe and a maul", "A splitting maul"),
                        ("how do I split knotty wood", "Splitting wood easier"),
                        ("the splitting wedge is stuck", "A maul stuck in a round"),
                        ("what's a face cord", "A face cord"),
                        ("is it ok to burn wet wood", "Firewood dry enough to burn")):
        assert "offgrid_rule" in _routes(said), said
        assert offgrid_rules.offgrid_rule(None, said).startswith(start), said
    said = "how do I make kindling"
    assert "woods_rule" in _routes(said)
    assert woods_rules.woods_rule(None, said).startswith("Splitting kindling")


def test_a_full_cord_keeps_its_own_answer():
    assert offgrid_rules.offgrid_rule(None, "what is a cord of wood").startswith("A cord of firewood")
