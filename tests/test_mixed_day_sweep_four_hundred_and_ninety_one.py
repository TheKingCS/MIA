"""
tests/test_mixed_day_sweep_four_hundred_and_ninety_one.py — mixed day sweep 491, the bathroom.

What it is: the fixes from putting a day of bathroom trouble through whole turns. What it does: checks that mold on
grout, soap scum, regrouting and no shower pressure (widened) reach core/house_fixes' older rows (no route reached
them), and a fogged mirror, a loud fill, a loose towel bar and a musty bathroom new rows (the drain-smell row took
a musty one); a smelly sink, a sewer smell and a running toilet keep their rows. How: the route list and
house_fixes.house_fix.
"""

from core import assistant_turn, house_fixes


def _routes(said: str) -> list:
    """The tools whose routes take these words."""
    return [n for n, p, *_ in assistant_turn._OWN_TOOLS if p.search(said)]


def test_the_bathroom_reaches_its_rows():
    for said, start in (("there's mold on the shower grout", "Mold"),
                        ("the shower has no pressure", "Weak pressure at one shower"),
                        ("how do I clean soap scum", "Soap scum"),
                        ("the mirror fogs up", "A bathroom mirror that fogs"),
                        ("the toilet is loud when it fills", "A toilet loud while it fills"),
                        ("how do I fix a loose towel bar", "A loose towel bar"),
                        ("the bathroom smells musty", "A musty bathroom"),
                        ("how do I regrout a shower", "Regrouting tile")):
        assert "house_fix" in _routes(said), said
        assert house_fixes.house_fix(None, said).startswith(start), said


def test_smelly_drains_and_running_toilets_keep_their_rows():
    for said, start in (("the bathroom sink smells", "A sink or drain that smells"),
                        ("the bathroom smells like sewer", "A sink or drain that smells"),
                        ("the toilet keeps running", "A running toilet")):
        assert house_fixes.house_fix(None, said).startswith(start), said
