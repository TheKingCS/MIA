"""
tests/test_mixed_day_sweep_four_hundred_and_ninety.py — mixed day sweep 490, kitchen appliances.

What it is: the fixes from putting a day of kitchen appliance trouble through whole turns. What it does: checks that
a smelly disposal gets a new core/house_fixes row (the jammed disposal's row took it), a microwave that stopped
heating and a warm freezer their widened rows, an ice maker its older row (no route reached it), and a dishwasher
that won't start a new row; a jammed disposal, a dead freezer full of meat and a dishwasher that won't drain keep
theirs. How: the route list and house_fixes.house_fix.
"""

from core import assistant_turn, house_fixes


def _routes(said: str) -> list:
    """The tools whose routes take these words."""
    return [n for n, p, *_ in assistant_turn._OWN_TOOLS if p.search(said)]


def test_appliances_reach_their_rows():
    for said, start in (("the microwave stopped heating", "A microwave that runs but won't heat"),
                        ("the ice maker isn't making ice", "An ice maker not working"),
                        ("the dishwasher won't start", "A dishwasher that won't start"),
                        ("the garbage disposal smells", "A smelly garbage disposal"),
                        ("the freezer is too warm", "A fridge that isn't cold")):
        assert "house_fix" in _routes(said), said
        assert house_fixes.house_fix(None, said).startswith(start), said


def test_the_older_appliance_rows_keep_their_own():
    for said, start in (("the garbage disposal is jammed", "A garbage disposal that hums"),
                        ("the freezer died and the meat is warm", "Food in a freezer or fridge that died"),
                        ("the dishwasher won't drain", "A dishwasher that won't drain")):
        assert house_fixes.house_fix(None, said).startswith(start), said
