"""Mixed day sweep two hundred and sixty-six (2026-12-20), alarms and timers: "set a timer for 10 minutes" was "Alarm
'Timer' set for 23:41", "set an alarm for 6am" was "Alarm 'Alarm' set for 06:00", and the alarms were listed at
"07:00". Now a timer says when it goes off, an alarm's time is said in words ("6 AM"), and so is the list.
Run with: pytest tests/test_mixed_day_sweep_two_hundred_and_sixty_six.py
"""
from tests import live_model_check
from core import reminders_view
from core.calendar_move import alarm_set_said


def test_an_alarm_or_timer_set_is_said_in_words():
    assert alarm_set_said("Timer", "23:41") == "Timer set: it goes off at 11:41 PM."
    assert alarm_set_said("Alarm", "06:00") == "Alarm set for 6 AM."
    assert alarm_set_said("", "12:00") == "Alarm set for noon."
    assert alarm_set_said("Feed the chickens", "18:00") == "Alarm “Feed the chickens” set for 6 PM."


def test_the_tool_and_the_list_say_the_time_in_words():
    context = live_model_check._build_context()
    said = context.assistant_actions.execute(context, "add_alarm", {"label": "Quillfeed", "time": "17:30"})
    assert said == "Alarm “Quillfeed” set for 5:30 PM."
    assert "the Quillfeed alarm at 5:30 PM" in reminders_view.listing(context)
    listed = context.assistant_actions.execute(context, "list_alarms", {})
    assert "'Quillfeed' at 5:30 PM" in listed
