"""
tests/test_mixed_day_sweep_three_hundred_and_twenty_two.py — mixed day sweep 322, money coming in.

What it is: the fix from putting a month's income sentences through whole turns. What it does: checks that side money
said ("I made 150 mowing a lawn", "I earned $60 from the yard sale", "made 40 bucks babysitting yesterday") is
`_MADE_DOING`'s, kept as income named for the work, while "I made 12 muffins for the bake sale" and "I made 3 loaves
of bread" (things made, not money) are not. How: the pattern's matches and groups.
"""

from core import assistant_turn


def _money(said):
    """The amount and the work `_MADE_DOING` reads, or None."""
    found = assistant_turn._MADE_DOING.match(said)
    if not found:
        return None
    amount = found.group("a") or found.group("b") or found.group("c")
    work = found.group("w") or found.group("g") or found.group("w2") or found.group("g2")
    return amount, work


def test_side_money_said_is_income():
    assert _money("I made 150 mowing a lawn") == ("150", "mowing a lawn")
    assert _money("I earned $60 from the yard sale") == ("60", "the yard sale")
    assert _money("made 40 bucks babysitting yesterday")[0] == "40"


def test_things_made_are_not_money():
    for said in ("I made 12 muffins for the bake sale", "I made 3 loaves of bread", "I made 20 for the bake sale"):
        assert _money(said) is None, said
