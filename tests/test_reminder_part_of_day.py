"""
tests.test_reminder_part_of_day
=================================

"Remind me to go fishing Saturday morning" keeps its morning (core/assistant_turn._reminder_reply, the fishing
conversation check 2026-11-26: the event had no time): a part of the day with no hour is that part's usual time. The
day named is never today, so the test holds whatever day it runs (a time already gone today is rightly left out).
"""

from datetime import date, timedelta
from types import SimpleNamespace

from core import assistant_turn


def test_a_part_of_the_day_is_its_usual_time():
    ran = []
    context = SimpleNamespace(assistant_actions=SimpleNamespace(execute=lambda c, n, a: ran.append(a) or "Added."))
    day = (date.today() + timedelta(days=2)).strftime("%A")  # never today
    assistant_turn._reminder_reply(context, f"remind me to go fishing {day} morning")
    assistant_turn._reminder_reply(context, "remind me to call mom tomorrow evening")
    assistant_turn._reminder_reply(context, f"remind me to check the oil {day}")
    assistant_turn._reminder_reply(context, f"remind me to plant garlic {day} morning at 10")
    assert [a.get("time") for a in ran] == ["08:00", "18:00", None, "10:00"]
