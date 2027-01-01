"""
tests/test_mixed_day_sweep_five_hundred_and_sixty_two.py — mixed day sweep 562, sharpening.

What it is: the fix from putting a day of sharpening questions through whole turns. What it does: checks that
soaking a whetstone reaches core/equipment_rules' older whetstone row (widened), and that soaking beans never does.
How: the route list and equipment_rule.
"""

from core import assistant_turn, equipment_rules


def _routes(said: str) -> list:
    """The tools whose routes take these words."""
    return [n for n, p, *_ in assistant_turn._OWN_TOOLS if p.search(said)]


def test_soaking_a_whetstone_reaches_the_whetstone_row():
    said = "should I soak my whetstone"
    assert "equipment_rule" in _routes(said)
    assert equipment_rules.equipment_rule(None, said).startswith("Using a whetstone")


def test_soaking_beans_is_not_the_whetstone():
    assert "equipment_rule" not in _routes("should I soak the beans")
    assert not (equipment_rules.equipment_rule(None, "should I soak the beans") or "").startswith("Using a whetstone")
