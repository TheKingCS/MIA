"""
tests/test_mixed_day_sweep_three_hundred_and_eighty_five.py — mixed day sweep 385, the house on a rainy day.

What it is: the fixes from putting a day of indoor fixes through whole turns. What it does: checks that a loud bathroom
fan reaches a new core/house_fixes row, and that a sticking drawer and a warm light switch or outlet reach the answers
core/house_fixes had (the warm switch's check widened), each of which went to the model. How: the route list and
house_fixes.house_fix.
"""

from core import assistant_turn, house_fixes


def _routes(said: str) -> list:
    """The tools whose routes take these words."""
    return [n for n, p, *_ in assistant_turn._OWN_TOOLS if p.search(said)]


def test_the_rainy_day_fixes_reach_their_rows():
    for said, start in (("the bathroom fan is loud", "A loud bathroom fan"),
                        ("how do I fix a sticking drawer", "A sticking drawer"),
                        ("a light switch is warm", "Heat, burning smells, sparks"),
                        ("a warm outlet", "Heat, burning smells, sparks")):
        assert "house_fix" in _routes(said), said
        assert house_fixes.house_fix(None, said).startswith(start), said
