"""
tests.test_hundred_fifty_first_sweep
======================================

A timer once it's set (a sweep, 2026-12-03): "how much time is left on the timer?" and "cancel the timer" went to the
model. Now they read his timers still to go off today (core/reminders_view: alarms named "Timer", or the thing it was
for, "Bread"): the minutes left and when it goes off, or cancelled through delete_alarm.
"""

from __future__ import annotations

from datetime import datetime
from types import SimpleNamespace as E

from core import assistant_turn, reminders_view


def _context(ran):
    """A timer at 12:34 and a bread timer at 12:44, one gone off at 12:00 and one turned off."""
    alarms = [E(label="Timer", time="12:34", enabled=True), E(label="Bread", time="12:44", enabled=True),
              E(label="Timer", time="12:00", enabled=True), E(label="Timer", time="12:50", enabled=False)]
    return E(alarms=E(all_alarms=lambda: alarms),
             assistant_actions=E(execute=lambda c, n, a: ran.append((n, a)) or "Deleted."))


def test_the_time_left_and_cancelling():
    """The soonest still to go, rounded up; the bread's by name; none running said; cancelled through delete_alarm."""
    now = datetime(2026, 12, 3, 12, 24, 30)
    ran = []
    assert reminders_view.timer_left(_context(ran), "", now) == "About 10 minutes left: it goes off at 12:34."
    assert reminders_view.timer_left(_context(ran), "bread", now).startswith("About 20 minutes left")
    assert reminders_view.timer_left(_context(ran), "oven", now) == "No oven timer running."
    assert reminders_view.cancel_timer(_context(ran), "", now) == "Deleted."
    assert ran == [("delete_alarm", {"label": "Timer"})]
    late = datetime(2026, 12, 3, 13, 0)
    assert reminders_view.timer_left(_context(ran), "", late) == "No timer running."


def test_the_words():
    """Time left, when it goes off, and cancelling, by name or not; an alarm or a reminder never."""
    for said, stop, what in (("how much time is left on the timer?", None, None), ("cancel the timer", "cancel", None),
                             ("when will the bread timer go off?", None, "bread"), ("stop my timer", "stop", None)):
        found = assistant_turn._TIMER_ASK.match(said)
        assert found and found.group("stop") == stop and (found.group("what") or found.group("what2")) == what, said
    for said in ("cancel my alarm", "how much time is left on the clock?", "cancel the reminder"):
        assert not assistant_turn._TIMER_ASK.match(said), said


def test_the_seasons_first_days():
    """The first day of each season in the north, said from the sentence's start; spring planting or a fall festival
    never one."""
    from datetime import date

    from core import holidays

    assert holidays.reply(None, "when is the first day of winter?", date(2026, 12, 3)) == (
        "The first day of winter is Monday, December 21, 2026 (in 18 days).")
    assert holidays.reply(None, "when is spring?", date(2026, 12, 3)).startswith("The first day of spring is Saturday, "
                                                                                "March 20, 2027")
    for said in ("when is spring planting?", "when is the fall festival?"):
        assert holidays.reply(None, said, date(2026, 12, 3)) is None, said
