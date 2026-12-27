"""
tests/test_mixed_day_sweep_four_hundred_and_seventy_two.py — mixed day sweep 472, the dairy kitchen.

What it is: the fixes from putting a day of butter, yogurt and cheese through whole turns. What it does: checks that
raw milk's keeping reaches core/kitchen_making's answer (no route reached it), and how long homemade butter keeps and
what to do with buttermilk new rows; a buttermilk substitute, butter on the counter and making butter keep their own
answers. How: the route list and kitchen_making.making_food.
"""

from core import assistant_turn, kitchen_making


def _routes(said: str) -> list:
    """The tools whose routes take these words."""
    return [n for n, p, *_ in assistant_turn._OWN_TOOLS if p.search(said)]


def test_the_dairy_kitchen_reaches_its_rows():
    for said, start in (("how long does homemade butter last", "Homemade butter keeps"),
                        ("what do I do with buttermilk", "Buttermilk, from churning"),
                        ("how long is raw milk good for", "Fresh raw milk")):
        assert "making_food" in _routes(said), said
        assert kitchen_making.making_food(None, said).startswith(start), said


def test_the_older_butter_and_buttermilk_answers_stay():
    for said, start in (("what can I use instead of buttermilk", "Buttermilk substitute"),
                        ("how long does butter keep on the counter", "Butter on the counter"),
                        ("how do I make butter", "Butter: heavy cream")):
        assert kitchen_making.making_food(None, said).startswith(start), said
