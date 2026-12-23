"""
tests/test_mixed_day_sweep_three_hundred_and_sixty_four.py — mixed day sweep 364, logging health and fitness.

What it is: the fix from putting a day's health logging through whole turns. What it does: checks that "log a workout:
30 minutes on the bike" is read as the workout said as done ("I did 30 minutes on the bike"; "I ran 2 miles" when it
starts with a done verb), which went to the model, and that a bare "log a workout" stays as said, for the model to ask
what. How: reshaped.
"""

from core import assistant_turn


def test_a_workout_logged_is_said_as_done():
    assert assistant_turn.reshaped("log a workout: 30 minutes on the bike") == "I did 30 minutes on the bike"
    assert assistant_turn.reshaped("log a workout: ran 2 miles") == "I ran 2 miles"
    assert assistant_turn.reshaped("log my workout, 40 pushups") == "I did 40 pushups"
    assert assistant_turn.reshaped("log a workout") == "log a workout"
