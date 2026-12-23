"""
tests/test_mixed_day_sweep_three_hundred_and_sixty_two.py — mixed day sweep 362, small talk and the grocery list.

What it is: the fix from putting small talk and the grocery list through whole turns (small talk stays the model's on
purpose: it's her own voice). What it does: checks that "is the grocery list empty" and "is there anything on my
shopping list" are read as "what's on my grocery list" (each went to the model). How: reshaped.
"""

from core import assistant_turn


def test_asking_if_the_list_is_empty_is_whats_on_it():
    for said in ("is the grocery list empty", "is there anything on my shopping list?",
                 "do we have anything on the grocery list"):
        assert assistant_turn.reshaped(said) == "what's on my grocery list", said
