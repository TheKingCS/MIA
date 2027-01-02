"""
tests/test_mixed_day_sweep_six_hundred_and_fifteen.py — mixed day sweep 615, the vegetable garden.

What it is: the fix from putting a day of garden questions through whole turns. What it does: checks that the
easiest vegetables get core/crop_growing's new row through a new route, and that "why won't my peppers produce" gets
the peppers-not-setting row (widened), while growing peppers, shade and garlic keep their own rows. How: the route
list and crop_growing.grow_rule.
"""

from core import assistant_turn, crop_growing


def _routes(said: str) -> list:
    """The tools whose routes take these words."""
    return [n for n, p, *_ in assistant_turn._OWN_TOOLS if p.search(said)]


def test_the_easiest_vegetables_and_peppers_get_their_rows():
    for said, start in (("what vegetables are easiest to grow", "The easiest vegetables"),
                        ("what should I grow in my first garden", "The easiest vegetables"),
                        ("why won't my peppers produce", "Peppers not setting fruit")):
        assert "grow_rule" in _routes(said), said
        assert crop_growing.grow_rule(None, said).startswith(start), said


def test_growing_peppers_shade_and_garlic_keep_their_own_rows():
    for said, start in (("how do I grow peppers", "Peppers: start seed"),
                        ("what grows well in shade", "What grows in part shade"),
                        ("how easy is it to grow garlic", "Growing garlic")):
        assert crop_growing.grow_rule(None, said).startswith(start), said
