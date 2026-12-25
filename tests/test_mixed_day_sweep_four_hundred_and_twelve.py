"""
tests/test_mixed_day_sweep_four_hundred_and_twelve.py — mixed day sweep 412, the well and pipes in winter.

What it is: the fixes from putting a freeze at the well and the water lines through whole turns. What it does: checks
that a frozen well pump, a frost-free hydrant that won't drain and heat tape on plastic pipe reach core/house_fixes'
new WINTER_HOUSE rows, that the pressure tank cycling reaches the well pump's row (widened), and that insulating the
pipes reaches core/winter_house's keep_pipes; each went to the model. How: the route list and house_fixes.house_fix.
"""

from core import assistant_turn, house_fixes


def _routes(said: str) -> list:
    """The tools whose routes take these words."""
    return [n for n, p, *_ in assistant_turn._OWN_TOOLS if p.search(said)]


def test_the_well_and_pipes_in_winter_reach_their_rows():
    for said, start in (("my well pump froze", "A frozen well"),
                        ("the pressure tank is cycling on and off", "A well pump that won't stop"),
                        ("the frost free hydrant won't drain", "A frost-free hydrant that won't drain"),
                        ("can I use heat tape on PVC", "Heat tape on plastic pipe")):
        assert "house_fix" in _routes(said), said
        assert house_fixes.house_fix(None, said).startswith(start), said


def test_insulating_the_pipes_is_kept_from_freezing():
    assert "keep_pipes" in _routes("how do I insulate my pipes")
