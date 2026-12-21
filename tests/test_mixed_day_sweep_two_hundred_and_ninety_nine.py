"""
tests/test_mixed_day_sweep_two_hundred_and_ninety_nine.py — mixed day sweep 299, the evening at home.

What it is: the fix from putting everyday evening sentences through whole turns. What it does: checks that a
reminder said thing first ("lock up reminder at 10", "set my pill reminder for 9 tonight") is reshaped into "remind
me to ... at ..." so the alarms and calendar take it, and that questions and changes about reminders ("is there a
reminder at 6", "cancel the lock up reminder at 10", "set a reminder for 5") are left as they were. How:
assistant_turn.reshaped directly.
"""

from core import assistant_turn


def test_a_reminder_said_thing_first_is_a_remind_me():
    assert assistant_turn.reshaped("lock up reminder at 10") == "remind me to lock up at 10"
    assert assistant_turn.reshaped("set my pill reminder for 9 tonight") == "remind me to pill at 9 tonight"
    assert assistant_turn.reshaped("add a vet reminder at 3 pm") == "remind me to vet at 3 pm"


def test_questions_and_changes_about_reminders_are_left_alone():
    for said in ("is there a reminder at 6", "do I have a reminder at 6", "what reminder is at 10",
                 "cancel the lock up reminder at 10", "set a reminder for 5", "another reminder at 4",
                 "daily reminder at 9"):
        assert assistant_turn.reshaped(said) == said, said
