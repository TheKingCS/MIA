"""
tests/test_mixed_day_sweep_three_hundred_and_thirty_five.py — mixed day sweep 335, Christmas week.

What it is: the fixes from putting the days before Christmas through whole turns. What it does: checks that a
reminder on a holiday ("on christmas", "at 9 on christmas morning") is read with the holiday's next date and the time
after the day (both went to the model), that "at 9am on December 25" keeps its time instead of putting it in the
title, and that a ham's cooking time and how much ham for so many people are answered and routed (they went to the
model). How: reshaped with a fixed clock, kitchen_sums.cook_time and the route list.
"""

from datetime import datetime

from core import assistant_turn, kitchen_sums


def test_a_reminder_on_a_holiday_is_put_on_its_date():
    now = datetime(2026, 12, 23, 10, 0)
    assert assistant_turn.reshaped("remind me to call mom on christmas", now) == "remind me to call mom on December 25"
    assert (assistant_turn.reshaped("remind me to put the ham in the oven at 9 on christmas morning", now)
            == "remind me to put the ham in the oven on December 25 at 9 am")
    assert (assistant_turn.reshaped("remind me to buy flowers on valentine's day", now)
            == "remind me to buy flowers on February 14")
    assert assistant_turn.reshaped("remind me to call mom on tuesday", now) == "remind me to call mom on tuesday"


def test_a_time_said_before_the_date_goes_after_it():
    assert (assistant_turn.reshaped("remind me to put the ham in the oven at 9am on December 25")
            == "remind me to put the ham in the oven on December 25 at 9am")
    assert assistant_turn.reshaped("remind me to pay rent on the 1st") == "remind me to pay rent on the 1st"


def test_a_hams_time_and_how_much_ham_are_answered_and_routed():
    for said, start in (("how long do I cook a 10 pound ham", "Most store hams are fully cooked"),
                        ("how long to heat a spiral ham", "Most store hams are fully cooked"),
                        ("how much ham per person", "About 3/4 lb of bone-in ham a person"),
                        ("I'm hosting 8 people for christmas dinner, how much ham do I need",
                         "About 3/4 lb of bone-in ham a person")):
        assert kitchen_sums.cook_time(None, said).startswith(start), said
        assert any(n == "cook_time" and p.search(said) for n, p, *_ in assistant_turn._OWN_TOOLS), said
    assert "For 8 people, about a 6 lb bone-in ham or 4 lb boneless." in kitchen_sums.cook_time(
        None, "I'm hosting 8 people for christmas dinner, how much ham do I need")
    assert kitchen_sums.cook_time(None, "how long do I cook ham hocks") is None
