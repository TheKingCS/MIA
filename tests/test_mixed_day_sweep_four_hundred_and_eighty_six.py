"""
tests/test_mixed_day_sweep_four_hundred_and_eighty_six.py — mixed day sweep 486, laundry.

What it is: the fixes from putting a day of laundry through whole turns. What it does: checks that red wine on a
shirt reaches a new core/house_fixes row, gum on clothes its older row (no route reached it), and gray or dingy
whites the keeping-white row (the dye-run row took them); whites turned pink and wine on carpet keep their rows.
How: the route list and house_fixes.house_fix.
"""

from core import assistant_turn, house_fixes


def _routes(said: str) -> list:
    """The tools whose routes take these words."""
    return [n for n, p, *_ in assistant_turn._OWN_TOOLS if p.search(said)]


def test_laundry_reaches_its_rows():
    for said, start in (("how do I get red wine out of a shirt", "Red wine on clothes"),
                        ("how do I get gum off clothes", "Gum out of carpet or fabric"),
                        ("my whites turned gray", "Keeping whites white"),
                        ("my whites are dingy", "Keeping whites white")):
        assert "house_fix" in _routes(said), said
        assert house_fixes.house_fix(None, said).startswith(start), said


def test_dye_runs_and_wine_on_carpet_keep_their_rows():
    assert house_fixes.house_fix(None, "my whites turned pink").startswith("Whites that picked up color")
    assert house_fixes.house_fix(None, "how do I get red wine out of the carpet").startswith("Red wine on carpet")
