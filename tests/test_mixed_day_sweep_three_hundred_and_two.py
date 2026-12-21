"""
tests/test_mixed_day_sweep_three_hundred_and_two.py — mixed day sweep 302, the garden.

What it is: the fixes from putting everyday garden sentences through whole turns. What it does: checks that "do I
need to water today" reaches should_i_water (it went to the model), and that a daily reminder whose time has already
gone today starts tomorrow ("every morning at 7" said at 9 PM had been "for today at 7 AM"). How: the route list,
and _daily_reminder_reply with a recorder for the action run, at midnight (a time that has always gone by).
"""

from datetime import date, timedelta
from types import SimpleNamespace

from core import assistant_turn


def _reaches(name, said):
    """Whether one of a tool's route patterns matches the sentence."""
    return any(n == name and p.search(said) for n, p, *_ in assistant_turn._OWN_TOOLS)


def test_do_i_need_to_water_reaches_should_i_water():
    for said in ("do I need to water today", "do we have to water this week?", "should I water the garden"):
        assert _reaches("should_i_water", said), said
    assert not _reaches("should_i_water", "do I need to water the horses before work")


def test_a_daily_reminder_whose_time_has_gone_starts_tomorrow():
    ran = []
    context = SimpleNamespace(assistant_actions=SimpleNamespace(execute=lambda c, n, a: ran.append((n, a)) or "ok"))
    assistant_turn._daily_reminder_reply(context, "remind me every night at 12:00 am to lock the coop")
    assert ran[-1][1]["time"] == "00:00"
    assert ran[-1][1]["date"] == (date.today() + timedelta(days=1)).isoformat()
