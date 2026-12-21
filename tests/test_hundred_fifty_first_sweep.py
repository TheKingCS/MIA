"""
tests.test_hundred_fifty_first_sweep
======================================

A timer once it's set (a sweep, 2026-12-03): "how much time is left on the timer?" and "cancel the timer" went to the
model. Now they read his timers still to go off today (core/reminders_view: alarms named "Timer", or the thing it was
for, "Bread"): the minutes left and when it goes off, or cancelled by its id. Its review's cases (the twenty-fourth)
are here too.
"""

from __future__ import annotations

from datetime import date, datetime
from types import SimpleNamespace as E

from core import assistant_turn, reminders_view


def _context(ran):
    """A timer at 12:34 and a bread timer at 12:44, one gone off at 12:00 (listed first) and one turned off."""
    alarms = [E(alarm_id="old", label="Timer", time="12:00", enabled=True),
              E(alarm_id="t1", label="Timer", time="12:34", enabled=True),
              E(alarm_id="b1", label="Bread", time="12:44", enabled=True),
              E(alarm_id="off", label="Timer", time="12:50", enabled=False)]
    return E(alarms=E(all_alarms=lambda: alarms, delete_alarm=ran.append))


def test_the_time_left_and_cancelling():
    """The soonest still to go, rounded up; the bread's by name; none running said; the running one cancelled by its
    id. Times said in words since sweep 291 ("12:34 PM", "9 AM")."""
    now = datetime(2026, 12, 3, 12, 24, 30)
    ran = []
    assert reminders_view.timer_left(_context(ran), "", now) == "About 10 minutes left: it goes off at 12:34 PM."
    assert reminders_view.timer_left(_context(ran), "bread", now).startswith("About 20 minutes left")
    assert reminders_view.timer_left(_context(ran), "oven", now) == "No oven timer running."
    assert reminders_view.cancel_timer(_context(ran), "", now) == "Cancelled the timer for 12:34 PM."
    assert ran == ["t1"]  # the running one by its id, never the old timer of the same name (the review)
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


def test_the_twenty_fourth_reviews_cases():
    """A timer past midnight is found; "fall" is the season; a product made counts a dozen and a couple, and only
    when his words are its own name (a fresh review of 23804b18 and da4967ef). Times said in words since sweep 291 ("12:34 PM", "9 AM")."""
    from core import holidays

    late = [E(alarm_id="m", label="Timer", time="00:15", enabled=True)]
    assert reminders_view.timer_left(E(alarms=E(all_alarms=lambda: late)), "", datetime(2026, 12, 3, 23, 55)) == (
        "About 20 minutes left: it goes off at 12:15 AM.")
    assert holidays.reply(None, "when is fall?", date(2026, 12, 3)).startswith("The first day of fall is")
    ran = []
    products = [E(name="Birdhouse", base_price=25.0), E(name="Cutting board", base_price=40.0)]
    context = E(products=E(all_products=lambda: products),
                assistant_actions=E(_actions={"adjust_product_stock": 1}, execute=lambda c, n, a: ran.append(a) or "ok"))
    for said, delta in (("I made a dozen birdhouses", 12), ("I made a couple of birdhouses", 2)):
        ran.clear()
        assistant_turn._told_reply(context, said)
        assert ran == [{"name": "Birdhouse", "delta": delta}], said
    for said in ("I made 2 birdhouses for Mike", "I made 2 birdhouses as gifts", "I finished a cutting board order",
                 "I made a birdhouse cake", "I made a cutting board last week"):
        ran.clear()
        assistant_turn._told_reply(context, said)
        assert ran == [], said
