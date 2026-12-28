"""
tests/test_mixed_day_sweep_four_hundred_and_ninety_nine.py — mixed day sweep 499, the hose and outdoor water.

What it is: the fixes from putting a day of hose, faucet and gutter questions through whole turns. What it does:
checks that a garden hose leaking at the connection reaches core/house_fixes' hose connection row (widened), a stuck
hose reel a new row, and a kinked hose core/crop_growing's kinking row (widened); a radiator hose stays out of the
connection row. How: the route list, house_fixes.house_fix and crop_growing.grow_rule.
"""

from core import assistant_turn, crop_growing, house_fixes


def _routes(said: str) -> list:
    """The tools whose routes take these words."""
    return [n for n, p, *_ in assistant_turn._OWN_TOOLS if p.search(said)]


def test_the_garden_hose_reaches_its_rows():
    for said, start in (("the garden hose leaks at the connection", "A leaky hose connection"),
                        ("the hose reel is stuck", "A stuck hose reel")):
        assert "house_fix" in _routes(said), said
        assert house_fixes.house_fix(None, said).startswith(start), said
    said = "how do I fix a kinked hose"
    assert "grow_rule" in _routes(said)
    assert crop_growing.grow_rule(None, said).startswith("A hose that keeps kinking")


def test_machine_hoses_are_not_the_garden_hose():
    reply = house_fixes.house_fix(None, "the radiator hose leaks at the connection") or ""
    assert not reply.startswith("A leaky hose connection")
