"""Mixed day sweep two hundred and twenty six (2026-12-19): alarms switched off, on and deleted by voice.

What it is: whole turns through `assistant_turn` on throwaway data.
What it does: checks "turn off my alarm", "turn off the wake up alarm", "turn on ...", "delete the 5:30 alarm" and
"turn off all my alarms" reach `switch_alarm` / `delete_alarm` in code (each went to the model), that two alarms and
none named are asked about, never guessed, and that "turn off the timer" stays the timer's.
How: `live_model_check._build_context()`, alarms added through the context's own alarm store.
"""
from tests import live_model_check
from core import assistant_turn


def _ctx():
    """A throwaway context with two alarms: Quill Wake at 07:00 and an unnamed one at 05:30."""
    ctx = live_model_check._build_context()
    for alarm in list(ctx.alarms.all_alarms()):
        ctx.alarms.delete_alarm(alarm.alarm_id)
    ctx.alarms.add_alarm("Quill Wake", "07:00")
    ctx.alarms.add_alarm("Alarm", "05:30")
    return ctx


def _by_label(ctx, label):
    """The alarm with this label, or None."""
    return next((a for a in ctx.alarms.all_alarms() if a.label == label), None)


def test_turn_off_my_alarm_with_two_set_asks_which():
    """Two alarms on and none named: she lists them and asks, nothing is switched."""
    ctx = _ctx()
    reply = assistant_turn._alarm_said(ctx, "turn off my alarm")
    assert reply.startswith("Which one?") and "Quill Wake at 07:00" in reply
    assert _by_label(ctx, "Quill Wake").enabled


def test_turn_off_and_on_an_alarm_by_its_label():
    """"turn off the quill wake alarm" switches it off and keeps it; "turn on" switches it back."""
    ctx = _ctx()
    assistant_turn._alarm_said(ctx, "turn off the quill wake alarm")
    assert not _by_label(ctx, "Quill Wake").enabled
    assistant_turn._alarm_said(ctx, "turn on the quill wake alarm")
    assert _by_label(ctx, "Quill Wake").enabled


def test_delete_an_alarm_by_its_time():
    """"delete the 5:30 alarm" removes the 05:30 one and leaves the other."""
    ctx = _ctx()
    reply = assistant_turn._alarm_said(ctx, "delete the 5:30 alarm")
    assert "Deleted" in reply
    assert _by_label(ctx, "Alarm") is None and _by_label(ctx, "Quill Wake") is not None


def test_turn_off_all_my_alarms_switches_every_one_off():
    """"turn off all my alarms" switches each one off, none deleted."""
    ctx = _ctx()
    assistant_turn._alarm_said(ctx, "turn off all my alarms")
    assert all(not a.enabled for a in ctx.alarms.all_alarms()) and len(ctx.alarms.all_alarms()) == 2


def test_an_alarm_that_isnt_there_is_named_back_with_his_alarms():
    """An unknown label gets "I don't have that alarm" and his alarms listed."""
    ctx = _ctx()
    assert assistant_turn._alarm_said(ctx, "turn off the nap alarm").startswith("I don't have that alarm")


def test_the_timer_and_other_words_are_left_alone():
    """"turn off the timer" and an ordinary sentence aren't the alarm route's."""
    ctx = _ctx()
    assert assistant_turn._alarm_said(ctx, "turn off the timer") is None
    assert assistant_turn._alarm_said(ctx, "turn off the porch light") is None
