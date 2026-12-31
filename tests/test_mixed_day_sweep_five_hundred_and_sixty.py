"""
tests/test_mixed_day_sweep_five_hundred_and_sixty.py — mixed day sweep 560, homemade goods.

What it is: the fix from putting a day of homemade-goods questions through whole turns. What it does: checks that
making vanilla extract reaches core/kitchen_making's new row, and that vanilla cookies never do. How: the route list
and making_food.
"""

from core import assistant_turn, kitchen_making


def _routes(said: str) -> list:
    """The tools whose routes take these words."""
    return [n for n, p, *_ in assistant_turn._OWN_TOOLS if p.search(said)]


def test_vanilla_extract_reaches_its_row():
    said = "how do I make vanilla extract"
    assert "making_food" in _routes(said)
    assert kitchen_making.making_food(None, said).startswith("Vanilla extract: 5 or 6 vanilla beans")


def test_vanilla_cookies_are_not_the_extract():
    assert not (kitchen_making.making_food(None, "I'm making vanilla cookies") or "").startswith("Vanilla extract")
