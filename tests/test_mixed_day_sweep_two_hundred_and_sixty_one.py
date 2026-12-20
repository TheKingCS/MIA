"""Mixed day sweep two hundred and sixty-one (2026-12-20), the household: an event put on the calendar was said as
"Calendar event 'Call the vet' added for 2026-12-21 at 09:00", "we're out of flour" left the pantry saying 10 lb,
and "when is my doctor appointment?" with only a past one went to the model. Now the event is said in words
("tomorrow (Monday, Dec 21) at 9 AM"), the pantry item is set to none, and the past appointment is said as past.
Run with: pytest tests/test_mixed_day_sweep_two_hundred_and_sixty_one.py
"""
from datetime import date, timedelta
from types import SimpleNamespace

from tests import live_model_check
from core import assistant_turn, calendar_move


def test_a_clock_time_and_a_day_are_said_in_words():
    assert [calendar_move.clock_said(t) for t in ("09:00", "14:30", "12:00", "00:00", "soon")] == [
        "9 AM", "2:30 PM", "noon", "midnight", "soon"]
    today = date(2026, 12, 20)
    assert calendar_move.day_said(date(2026, 12, 21), today) == "tomorrow (Monday, Dec 21)"
    assert calendar_move.day_said(date(2027, 1, 5), today) == "Tuesday, Jan 5, 2027"
    event = SimpleNamespace(title="Call the vet", date="2026-12-21", time="09:00", recurrence=None)
    assert calendar_move.added_said(event, today) == \
        "Added \"Call the vet\" to your calendar for tomorrow (Monday, Dec 21) at 9 AM."


def test_an_event_added_by_the_tool_is_said_in_words():
    context = live_model_check._build_context()
    day = date.today() + timedelta(days=3)
    said = context.assistant_actions.execute(context, "add_calendar_event", {
        "title": "Quillfern visit", "date": day.isoformat(), "time": "15:00"})
    assert said == f"Added \"Quillfern visit\" to your calendar for {calendar_move.day_said(day)} at 3 PM."


def test_being_out_of_a_pantry_food_sets_it_to_none():
    context = live_model_check._build_context()
    context.kitchen.add_pantry_item("Quillmeal", quantity=4, unit="lb")
    said = assistant_turn._own_tool_reply(context, "we're out of quillmeal")
    assert said is not None and said.endswith("Your pantry had 4 lb; I've set it to none.")
    item = next(i for i in context.kitchen.all_pantry_items() if i.name == "Quillmeal")
    assert float(item.quantity) == 0


def test_a_past_appointment_asked_about_is_said_as_past():
    context = live_model_check._build_context()
    day = date.today() - timedelta(days=20)
    context.calendar.add_event(title="Quillgrove checkup", date=day.isoformat(), time="10:00")
    said = assistant_turn._event_when(context, "when is my quillgrove checkup")
    assert said.startswith(f"Your Quillgrove checkup was on {calendar_move.day_said(day)};")
    assert assistant_turn._event_when(context, "when is my quillnothing appointment") is None
