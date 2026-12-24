"""
tests/test_mixed_day_sweep_three_hundred_and_eighty.py — mixed day sweep 380, New Year's.

What it is: the fixes from putting New Year's Eve and Day through whole turns. What it does: checks that black-eyed
peas, collard greens, a ham and bean soup (it got curing a ham) and pork and sauerkraut (the fermenting lesson took it)
reach core/kitchen_making's HOLIDAY_TABLE, that champagne on the carpet and a hangover reach their rows, and that a
reminder "at midnight" or "at noon" is read by the hour (each went to the model). How: the route list, reshaped,
making_food, house_fix, body_rule and lesson_answer.find.
"""

from core import assistant_turn, body_sums, house_fixes, kitchen_making, lesson_answer


def _routes(said: str) -> list:
    """The tools whose routes take these words."""
    return [n for n, p, *_ in assistant_turn._OWN_TOOLS if p.search(said)]


def test_the_new_years_foods_reach_their_rows():
    for said, start in (("how do I cook black eyed peas", "Black-eyed peas"),
                        ("how long do I cook collard greens", "Collard greens"),
                        ("how do I make a ham and bean soup", "Ham and bean soup"),
                        ("how do I cook a pork roast with sauerkraut", "Pork and sauerkraut")):
        assert "making_food" in _routes(said), said
        assert kitchen_making.making_food(None, said).startswith(start), said


def test_pork_and_sauerkraut_is_not_the_fermenting_lesson():
    assert lesson_answer.find("how do I cook a pork roast with sauerkraut") is None
    assert lesson_answer.find("how do I make sauerkraut") == ("preserving", "ferment")


def test_the_champagne_and_the_hangover():
    said = "how do I get champagne out of the carpet"
    assert "house_fix" in _routes(said)
    assert house_fixes.house_fix(None, said).startswith("Champagne, beer, soda or punch")
    said = "how do I make a hangover go away"
    assert "body_rule" in _routes(said)
    assert body_sums.body_rule(said).startswith("A hangover")


def test_a_reminder_at_midnight_or_noon_is_said_by_the_hour():
    assert assistant_turn.reshaped("remind me to call mom at midnight") == "remind me to call mom at 12 am"
    assert assistant_turn.reshaped("remind me to eat lunch at noon") == "remind me to eat lunch at 12 pm"
