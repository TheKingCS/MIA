"""Mixed day sweep two hundred and seventy-five (2026-12-21), money: "what bills are due this week?" listed every
bill ever tracked, and "what's my credit card balance?" went to the model. Now a week's question runs to Sunday (the
next 7 days when said so), overdue first, without the month's debt minimums; "what's my X balance?" and "what's the
balance on the X?" read a debt as "how much do I owe on the X?" does.
Run with: pytest tests/test_mixed_day_sweep_two_hundred_and_seventy_five.py
"""
from datetime import date
from types import SimpleNamespace

from core import assistant_today_actions, assistant_turn, today


def test_a_week_s_bills_run_to_sunday_without_the_month_s_minimums(monkeypatch):
    asked = []

    def days(context, day=None, days=7):
        asked.append(days)
        return [{"date": "2026-12-21", "items": [{"module_id": "budget", "record_id": "b1", "title": "Pay Electric",
                                                  "when": "overdue", "time": ""}]}]

    monkeypatch.setattr(today, "week_days", days)
    monkeypatch.setattr(assistant_today_actions, "_minimums_due", lambda c, t: "MINIMUMS")
    said = assistant_today_actions.due_through(None, "what bills are due this week", date(2026, 12, 21))
    assert asked == [7], "Monday through Sunday"
    assert "Pay Electric" in said and "MINIMUMS" not in said
    assistant_today_actions.due_through(None, "what's due this week", date(2026, 12, 24))
    assistant_today_actions.due_through(None, "what bills are due in the next 7 days", date(2026, 12, 24))
    assert asked[1:] == [4, 7], "Thursday to Sunday; then a week on"


def test_nothing_due_this_week_is_said_so(monkeypatch):
    monkeypatch.setattr(today, "week_days", lambda context, day=None, days=7: [])
    assert assistant_today_actions.due_through(None, "what's due this week", date(2026, 12, 21)) == \
        "Nothing's due this week."


def test_the_week_s_words_reach_it(monkeypatch):
    monkeypatch.setattr(assistant_today_actions, "due_through", lambda c, w, t=None: "the week")
    for words in ("what bills are due this week", "What's due this week?", "what bills are due in the next 7 days"):
        assert assistant_turn._own_tool_reply(SimpleNamespace(), words) == "the week", words


def test_a_balance_asked_is_the_debt_s():
    debts = [SimpleNamespace(name="Quillbank Card", balance=4200.0, interest_rate=24.99, minimum_payment=90.0,
                             debt_type="Credit Card"),
             SimpleNamespace(name="Quillrover Loan", balance=18250.0, interest_rate=6.9, minimum_payment=455.0,
                             debt_type="Auto Loan")]
    context = SimpleNamespace(budget=SimpleNamespace(all_debts=lambda: debts))
    assert assistant_turn._debt_line(context, "what's my credit card balance").startswith("Quillbank Card: $4,200.00")
    assert assistant_turn._debt_line(context, "what's the balance on the quillrover loan?").startswith("Quillrover Loan")
    assert assistant_turn._debt_line(context, "what's my quillrover loan balance").startswith("Quillrover Loan")
    assert assistant_turn._debt_line(context, "what's my account balance") is None
