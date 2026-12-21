"""Mixed day sweep two hundred and sixty-nine (2026-12-21), the evening wind-down: "what time is my alarm", "what do
I have to do today/tomorrow", "what's due tomorrow" and "mark the eggs as bought" went to the model; an alarm
cancelled was "Deleted the alarm 'Alarm'.", a night slept was "the night of 2026-12-20", today's times read "07:00",
and "I slept 6 hours on Friday" went to the model. Now each is answered or done in code and said in words.
Run with: pytest tests/test_mixed_day_sweep_two_hundred_and_sixty_nine.py
"""
from datetime import date, timedelta

from tests import live_model_check
from core import assistant_turn
from core.calendar_move import day_said
from core.health_actions import _night_said
from core.today import TodayItem, TODAY, describe, due_tomorrow_said


def _routes(said):
    """The routes whose words match, in order."""
    return [name for name, rx, *rest in assistant_turn._OWN_TOOLS if rx.search(said)]


def test_alarms_and_the_day_s_list_reach_their_routes():
    for said in ("what time is my alarm", "what are my alarms?", "do I have an alarm set for tomorrow?",
                 "when is my alarm set for"):
        assert "list_alarms" in _routes(said), said
    for said in ("what do I have to do today", "what do I need to do today?"):
        assert "get_today" in _routes(said), said
    for said in ("what's due tomorrow?", "what do I have to do tomorrow", "anything due tomorrow?"):
        assert assistant_turn._DUE_TOMORROW.match(said), said
    assert not assistant_turn._DUE_TOMORROW.match("what's due tomorrow at the bank in town for the loan")


def test_what_falls_due_tomorrow_is_said_with_its_time_and_the_overdue_count():
    context = live_model_check._build_context()
    tomorrow = (date.today() + timedelta(days=1)).isoformat()
    context.calendar.add_event(title="Quillwen visit", date=tomorrow, time="09:00")
    said = due_tomorrow_said(context)
    assert said.startswith("Due tomorrow (") and "Quillwen visit at 9 AM" in said


def test_marking_a_listed_grocery_bought_checks_it_off_and_other_things_fall_through():
    context = live_model_check._build_context()
    context.kitchen.add_grocery_item("Quillsorrel")
    said = assistant_turn._own_tool_reply(context, "mark the quillsorrel as bought")
    assert said is not None and "Quillsorrel" in said
    assert not any(g.name == "Quillsorrel" and not g.checked for g in context.kitchen.all_grocery_items())
    assert assistant_turn._MARK_BOUGHT.match("mark the truck as done")
    assert assistant_turn._on_grocery_list(context, "truck") == []


def test_nights_days_and_times_are_said_in_words():
    today = date.today()
    assert day_said(today - timedelta(days=1), today).startswith("yesterday (")
    assert _night_said((today - timedelta(days=1)).isoformat()).startswith("last night (")
    assert _night_said("2026-12-18") == "the night of Friday, Dec 18" + (", 2026" if today.year != 2026 else "")
    item = TodayItem(TODAY, "Wake Up", "alarm", "07:00", "toolbox", None, "")
    assert "7 AM Wake Up" in describe([item])


def test_a_weekday_s_night_slept_is_read_as_that_night():
    slept = assistant_turn._SLEPT.match("I slept 6 hours on friday")
    assert slept and slept.group("night") == "friday"
    assert assistant_turn._SLEPT.match("I slept 8 hours sunday night").group("night") == "sunday"
