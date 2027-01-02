"""
tests/test_mixed_day_sweep_six_hundred_and_ten.py — mixed day sweep 610, health and fitness.

What it is: the fix from putting a day of health and fitness questions through whole turns (12 of 14 were code).
What it does: checks that building muscle and whether coffee is bad get core/body_sums' new rows through a new route,
that how long muscle takes keeps its own row, and that coffee for a dog or the garden isn't the person's answer. How:
the route list and body_sums.body_rule.
"""

from core import assistant_turn, body_sums


def _routes(said: str) -> list:
    """The tools whose routes take these words."""
    return [n for n, p, *_ in assistant_turn._OWN_TOOLS if p.search(said)]


def test_muscle_and_coffee_get_their_rows():
    for said, start in (("how do I build muscle", "Building muscle"),
                        ("is coffee bad for you", "Coffee for most healthy adults")):
        assert "body_rule" in _routes(said), said
        assert body_sums.body_rule(said).startswith(start), said
    assert body_sums.body_rule("how long does it take to build muscle").startswith("How long muscle takes")


def test_coffee_for_a_dog_or_the_garden_is_not_the_persons_answer():
    for said in ("is coffee bad for dogs", "are coffee grounds good for the garden"):
        assert not (body_sums.body_rule(said) or "").startswith("Coffee for most healthy adults"), said
