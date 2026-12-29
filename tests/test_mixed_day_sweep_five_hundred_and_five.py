"""
tests/test_mixed_day_sweep_five_hundred_and_five.py — mixed day sweep 505, snow and ice.

What it is: the fixes from putting a day of snow and ice questions through whole turns. What it does: checks that
salt on concrete and a safe ice melt near plants reach core/house_fixes' salt-or-sand row (widened), while salt in a
recipe stays out of it and a bare "the door is frozen shut" stays the model's (sweep 71). How: the route list,
_own_tool_for and house_fixes.house_fix.
"""

from core import assistant_turn, house_fixes


def _routes(said: str) -> list:
    """The tools whose routes take these words."""
    return [n for n, p, *_ in assistant_turn._OWN_TOOLS if p.search(said)]


def test_salt_on_concrete_and_melt_near_plants_reach_the_salt_or_sand_row():
    for said in ("can I use salt on concrete", "will rock salt damage my concrete",
                 "what's safe to melt ice near plants"):
        assert "house_fix" in _routes(said), said
        assert house_fixes.house_fix(None, said).startswith("Salt or sand"), said


def test_salt_in_the_kitchen_and_a_frozen_door_are_not_this_row():
    assert not (house_fixes.house_fix(None, "how much salt goes in bread") or "").startswith("Salt or sand")
    assert assistant_turn._own_tool_for(None, "the door is frozen shut") is None
