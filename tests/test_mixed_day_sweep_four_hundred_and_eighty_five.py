"""
tests/test_mixed_day_sweep_four_hundred_and_eighty_five.py — mixed day sweep 485, painting.

What it is: the fixes from putting a day of painting through whole turns. What it does: checks that peeling paint
and primer reach core/house_fixes' older rows (no route reached them), and paint off your hands, over wallpaper,
drying, cleaning brushes and trim new rows; a wire, toilet or hair brush and peeling wallpaper stay off them. How:
the route list and house_fixes.house_fix.
"""

from core import assistant_turn, house_fixes


def _routes(said: str) -> list:
    """The tools whose routes take these words."""
    return [n for n, p, *_ in assistant_turn._OWN_TOOLS if p.search(said)]


def test_painting_reaches_its_rows():
    for said, start in (("the paint is peeling in the bathroom", "Fixing peeling paint"),
                        ("how do I get paint off my hands", "Paint off your hands"),
                        ("can I paint over wallpaper", "Painting over wallpaper"),
                        ("how long does paint take to dry", "Paint drying"),
                        ("how do I clean paint brushes", "Cleaning paint brushes"),
                        ("how do I paint trim", "Painting trim"),
                        ("do I need primer", "Primer")):
        assert "house_fix" in _routes(said), said
        assert house_fixes.house_fix(None, said).startswith(start), said


def test_other_brushes_and_wallpaper_keep_their_own():
    for said in ("how do I clean a wire brush", "how do I clean the toilet brush", "how do I clean my hair brush"):
        assert not (house_fixes.house_fix(None, said) or "").startswith("Cleaning paint brushes"), said
    assert house_fixes.house_fix(None, "the wallpaper is peeling").startswith("Wallpaper coming off")
