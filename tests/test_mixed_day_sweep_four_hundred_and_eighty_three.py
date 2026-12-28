"""
tests/test_mixed_day_sweep_four_hundred_and_eighty_three.py — mixed day sweep 483, plumbing.

What it is: the fixes from putting a day of plumbing through whole turns (all 14 answered in code, two by the wrong
row). What it does: checks that a rocking toilet gets core/house_fixes' rocking-toilet row (the wax ring row took it
first), and banging water pipes a new water hammer row (the clicking-in-the-walls row took them first), while a wax
ring, a leak at the base, clicking walls and banging heating pipes keep their rows. How: house_fixes.house_fix and
the route list.
"""

from core import assistant_turn, house_fixes


def _routes(said: str) -> list:
    """The tools whose routes take these words."""
    return [n for n, p, *_ in assistant_turn._OWN_TOOLS if p.search(said)]


def test_a_rocking_toilet_and_banging_pipes_get_their_own_rows():
    for said, start in (("the toilet is rocking", "A rocking toilet"),
                        ("the pipes are banging", "Banging pipes when a tap"),
                        ("water hammer", "Banging pipes when a tap")):
        assert house_fixes.house_fix(None, said).startswith(start), said
    for said in ("the toilet is rocking", "the pipes are banging"):
        assert "house_fix" in _routes(said), said


def test_the_older_rows_keep_their_own():
    for said, start in (("how do I replace a wax ring", "Replacing a toilet's wax ring"),
                        ("the toilet is leaking at the base", "Replacing a toilet's wax ring"),
                        ("there is clicking in the walls", "Clicking or ticking in the walls"),
                        ("the steam pipes are banging", "Clicking or ticking in the walls")):
        assert house_fixes.house_fix(None, said).startswith(start), said
