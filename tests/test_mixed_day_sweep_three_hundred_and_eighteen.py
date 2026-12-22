"""
tests/test_mixed_day_sweep_three_hundred_and_eighteen.py — mixed day sweep 318, an evening.

What it is: the fix from putting an evening's everyday sentences through whole turns. What it does: checks that
"remind me to take the trash out in the morning" (or "remind me in the morning to ...") is read as tomorrow morning
once 8 has gone and this morning before it, that "this evening" and "this afternoon" are today's, and that a
reminder already saying its day, hour or "every" is left as it was. How: assistant_turn.reshaped with a set clock.
"""

from datetime import datetime

from core.assistant_turn import reshaped

_NIGHT, _DAWN = datetime(2026, 12, 22, 21, 0), datetime(2026, 12, 22, 6, 0)


def test_in_the_morning_is_the_next_morning():
    assert reshaped("remind me to take the trash out in the morning", now=_NIGHT) == \
        "remind me to take the trash out tomorrow morning"
    assert reshaped("remind me in the morning to take the trash out", now=_NIGHT) == \
        "remind me to take the trash out tomorrow morning"
    assert reshaped("remind me to take the trash out in the morning", now=_DAWN) == \
        "remind me to take the trash out today morning"


def test_this_evening_and_this_afternoon_are_today():
    assert reshaped("remind me to feed the chickens this evening", now=_DAWN) == \
        "remind me to feed the chickens today evening"
    assert reshaped("remind me to check the mail this afternoon", now=_DAWN) == \
        "remind me to check the mail today afternoon"


def test_a_reminder_saying_its_day_or_hour_is_left_alone():
    for said in ("remind me to water the garden every morning", "remind me to call at 9 in the morning",
                 "remind me to take the trash out tomorrow morning"):
        assert reshaped(said, now=_NIGHT) == said
