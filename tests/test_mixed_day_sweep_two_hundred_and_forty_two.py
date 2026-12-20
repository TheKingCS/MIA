"""Mixed day sweep two hundred and forty-two (2026-12-20), the calendar and the bills: each sentence here went to the
model in a whole-turn probe. Lunch with someone at noon goes on the calendar ("at noon" is 12 pm), cancelling
lunch with someone deletes it, "how busy is next week" reads the calendar, and what a bill was last month (or in a
month named) is read from what was paid on it. Run with: pytest tests/test_mixed_day_sweep_two_hundred_and_forty_two.py
"""
from datetime import date

from tests import live_model_check
from core import assistant_turn, bills_said


def _routes(said):
    """The names of the code routes whose pattern reads `said`."""
    return [name for name, pattern, _ in assistant_turn._OWN_TOOLS if pattern.search(said)]


def test_lunch_with_someone_at_noon_goes_on_the_calendar_and_comes_off_again():
    context = live_model_check._build_context()
    added = assistant_turn._reminder_reply(context, "add lunch with Quillmara on Tuesday at noon")
    assert "\"Lunch with Quillmara\"" in added and "at noon" in added
    assert assistant_turn._period_reminder_reply(context, "cancel lunch with Quillmara") == \
        "Deleted the calendar event 'Lunch with Quillmara'."
    again = assistant_turn._period_reminder_reply(context, "cancel lunch with Quillmara")
    assert "nothing to cancel" in again


def test_a_lunch_order_is_never_read_as_a_calendar_cancel():
    context = live_model_check._build_context()
    assert assistant_turn._period_reminder_reply(context, "cancel the lunch order") is None


def test_how_busy_a_week_is_goes_to_the_calendar():
    assert "list_calendar_events" in _routes("how busy is next week")
    assert "list_calendar_events" in _routes("how full does this weekend look?")


def test_what_a_bill_was_last_month_is_read_from_what_was_paid_on_it():
    context = live_model_check._build_context()
    bill = context.budget.add_bill("Quillpower", 88.0, "2026-11-05", recurrence="monthly")
    context.budget.add_expense(91.25, category="Utilities", description="Quillpower", date="2026-11-04",
                               bill_id=bill.bill_id)
    assert "bills_said" in _routes("how much was the quillpower bill last month?")
    said = bills_said.was(context, "how much was the quillpower bill last month?", today=date(2026, 12, 20))
    assert said.startswith("Quillpower in November: ") and "91.25" in said
    none = bills_said.was(context, "how much was the quillpower bill in October", today=date(2026, 12, 20))
    assert none == "Nothing paid on Quillpower in October in your records."


def test_a_bill_he_doesnt_have_is_left_to_the_other_answers():
    context = live_model_check._build_context()
    assert bills_said.was(context, "how much was the quillzeppelin bill last month", today=date(2026, 12, 20)) is None
