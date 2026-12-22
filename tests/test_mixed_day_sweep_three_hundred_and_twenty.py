"""
tests/test_mixed_day_sweep_three_hundred_and_twenty.py — mixed day sweep 320, the shop and the house's needs.

What it is: the fix from putting a maker's and a house's everyday sentences through whole turns. What it does: checks
that "I need more milk" and "we need to buy some paper towels" are read as "we're out of" for the grocery list, while
"I need some coffee" (a cup now), "I need more time" and "I need more help" are not. How: the `_OUT_OF` pattern, and
the grocery words that decide what it may take.
"""

from core import assistant_turn


def test_needing_more_of_a_grocery_is_the_out_of_route():
    for said, thing in (("I need more milk", "milk"), ("we need to buy some paper towels", "paper towels"),
                        ("we still need more eggs", "eggs")):
        found = assistant_turn._OUT_OF.match(said)
        assert found and found.group(1) == thing, said


def test_a_want_or_a_feeling_is_not():
    assert assistant_turn._OUT_OF.match("I need some coffee") is None
    for said in ("I need more time", "I need more help with this"):
        found = assistant_turn._OUT_OF.match(said)
        assert found is None or not set(found.group(1).split()) <= assistant_turn._GROCERY_WORDS, said
