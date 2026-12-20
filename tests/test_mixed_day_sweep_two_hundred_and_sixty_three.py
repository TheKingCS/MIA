"""Mixed day sweep two hundred and sixty-three (2026-12-20), money: "add a bill for internet 60 dollars due on the
15th" went on the calendar as an event called "Bill for internet 60 dollars due", a bill added was said as "due
2027-01-15", and "how much is left in my budget" gave the year's income and tax lines. Now an amount in dollars said
as a word is a bill's amount, never an event; the due day is said in words; and "left in my budget" is the month's
money left (core/money_periods). Run with: pytest tests/test_mixed_day_sweep_two_hundred_and_sixty_three.py
"""
from datetime import date, timedelta

from tests import live_model_check
from core import assistant_turn
from core.calendar_move import day_said


def test_dollars_said_as_a_word_are_read_as_an_amount():
    assert assistant_turn._DOLLARS_SAID.sub(r"$\1", "add the water bill 35 bucks on the 3rd") == \
        "add the water bill $35 on the 3rd"
    assert assistant_turn._DOLLARS_SAID.sub(r"$\1", "I paid $60 dollars") == "I paid $60 dollars"


def test_a_bill_with_an_amount_in_words_is_a_bill_never_a_calendar_event():
    context = live_model_check._build_context()
    events = len(context.calendar.all_events())
    said = assistant_turn._told_reply(context, "add a bill for quillnet 60 dollars due on the 15th")
    assert said is not None and said.startswith("Added the Quillnet bill: $60.00, due ")
    assert said.endswith(", repeating monthly.") and not any(c.isdigit() for c in said.split("due ")[1].split(",")[0])
    assert len(context.calendar.all_events()) == events
    assert any(b.name == "Quillnet" for b in context.budget.all_bills())


def test_a_bill_added_by_the_tool_says_its_due_day_in_words():
    context = live_model_check._build_context()
    day = date.today() + timedelta(days=10)
    said = context.assistant_actions.execute(context, "add_bill", {"name": "Quillgas bill", "amount": 42,
                                                                    "due_date": day.isoformat()})
    assert said == f"Added the Quillgas bill: $42.00, due {day_said(day)}."


def test_what_s_left_in_my_budget_is_the_month_s_money_left():
    for said in ("how much is left in my budget", "what's left in our budget", "how much is left in the budget"):
        assert assistant_turn._MONEY_LEFT.match(said), said
