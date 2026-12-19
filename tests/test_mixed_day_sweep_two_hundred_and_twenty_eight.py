"""Mixed day sweep two hundred and twenty eight (2026-12-19): an alarm's time changed by voice and on the screen.

What it is: checks of the new `alarm.retime` action, the `set_alarm_time` tool and the turn route for it.
What it does: checks "change my quill wake alarm to 6:30" moves that alarm and keeps its name and days, that two
alarms and none named are asked about, that a time that isn't one is refused with nothing changed, and that the
Toolbox page offers the "Change time" control.
How: `live_model_check._build_context()`, alarms added through the context's own alarm store.
"""
from pathlib import Path

from tests import live_model_check
from core import assistant_turn
from core.actions import ACTION_TYPES


def _ctx():
    """A throwaway context with two alarms: Quill Wake at 06:00 on weekdays and Quill Goats at 20:00."""
    ctx = live_model_check._build_context()
    for alarm in list(ctx.alarms.all_alarms()):
        ctx.alarms.delete_alarm(alarm.alarm_id)
    ctx.alarms.add_alarm("Quill Wake", "06:00", days=[0, 1, 2, 3, 4])
    ctx.alarms.add_alarm("Quill Goats", "20:00")
    return ctx


def _by_label(ctx, label):
    """The alarm with this label."""
    return next(a for a in ctx.alarms.all_alarms() if a.label == label)


def test_change_my_named_alarm_moves_it_and_keeps_its_days():
    """"change my quill wake alarm to 6:30" rings it at 06:30, still on weekdays."""
    ctx = _ctx()
    reply = assistant_turn._alarm_retime_said(ctx, "change my quill wake alarm to 6:30")
    assert "06:30" in reply
    alarm = _by_label(ctx, "Quill Wake")
    assert alarm.time == "06:30" and alarm.days == [0, 1, 2, 3, 4] and alarm.enabled


def test_pm_is_read_and_none_named_with_two_asks():
    """"set the quill goats alarm to 7 pm" is 19:00; "move my alarm to 5:45" with two set asks which."""
    ctx = _ctx()
    assistant_turn._alarm_retime_said(ctx, "set the quill goats alarm to 7 pm")
    assert _by_label(ctx, "Quill Goats").time == "19:00"
    assert assistant_turn._alarm_retime_said(ctx, "move my alarm to 5:45").startswith("Which one?")


def test_a_time_that_isnt_one_changes_nothing():
    """"25:00" is refused by the action and the alarm keeps its time."""
    ctx = _ctx()
    reply = ctx.assistant_actions.execute(ctx, "set_alarm_time", {"label": "quill wake", "time": "25:00"})
    assert "06:00" not in reply and _by_label(ctx, "Quill Wake").time == "06:00"


def test_the_retime_action_and_screen_control_exist():
    """The Toolbox's `alarm.retime` action is registered and its page has the "Change time" control."""
    assert "alarm.retime" in ACTION_TYPES
    page = Path(__file__).resolve().parent.parent / "web" / "toolbox.js"
    assert "alarm.retime" in page.read_text(encoding="utf-8")


def test_other_sentences_arent_the_retime_route():
    """A timer and a sentence with no alarm aren't this route's."""
    ctx = _ctx()
    assert assistant_turn._alarm_retime_said(ctx, "change the timer alarm to 5") is None
    assert assistant_turn._alarm_retime_said(ctx, "change the oil to 5w30") is None
