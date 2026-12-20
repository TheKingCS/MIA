"""Mixed day sweep two hundred and forty-eight (2026-12-20), the everyday: "set an alarm for 6am" was read as moving an
alarm called "an" ("I don't have an alarm called 'an'"), and "set another alarm for 6:30" went to the model. A new
alarm said with "an" or "another" is a new one; moving one by name stays the retime's.
Run with: pytest tests/test_mixed_day_sweep_two_hundred_and_forty_eight.py
"""
from core import assistant_turn


def test_a_new_alarm_is_never_read_as_moving_one():
    assert not assistant_turn._ALARM_RETIME.match("set an alarm for 6am")
    assert not assistant_turn._ALARM_RETIME.match("set another alarm for 6:30")
    assert assistant_turn._ALARM_RETIME.match("set the wake up alarm for 5:30").group("label") == "wake up"
    assert assistant_turn._ALARM_RETIME.match("change my alarm to 7")


def test_a_new_alarm_said_with_an_or_another_is_set():
    found = assistant_turn._WAKE_AT.match("set an alarm for 6am")
    assert found and found.group("h") == "6" and found.group("ap") == "am"
    found = assistant_turn._WAKE_AT.match("set another alarm for 6:30")
    assert found and found.group("m") == "30"
