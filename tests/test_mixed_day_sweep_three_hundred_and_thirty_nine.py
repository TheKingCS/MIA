"""
tests/test_mixed_day_sweep_three_hundred_and_thirty_nine.py — mixed day sweep 339, money at the year's end.

What it is: the fixes from putting the year's-end money questions through whole turns. What it does: checks that a
month said alone reads "spent in November" (it was "spent November"); that "did I make a profit this year" reaches
money_ahead_by, "how much did I spend this month compared to last month" the month comparison, and "am I on track
with my budget" his budgets (each went to the model); and that "last month compared to this month" is put the right
way round. How: money_periods with a stand-in budget, reshaped and the route list.
"""

from datetime import date
from types import SimpleNamespace

from core import assistant_turn, money_periods


def test_a_month_said_alone_is_spent_in_it():
    book = SimpleNamespace(total_expenses_by_category=lambda *a, **k: {})
    said = money_periods.spent(SimpleNamespace(budget=book), "how much did I spend in november", today=date(2026, 12, 23))
    assert said.startswith("Nothing logged as spent in November."), said
    assert money_periods._in("this year") == "this year"


def test_the_years_end_questions_are_routed():
    assert any(n == "money_ahead_by" and p.search("did I make a profit this year")
               for n, p, *_ in assistant_turn._OWN_TOOLS)
    assert assistant_turn._MONTH_VS.match("how much did I spend this month compared to last month")
    assert (assistant_turn.reshaped("how much did I spend last month compared to this month")
            == "how much did I spend this month compared to last month")
    assert assistant_turn.reshaped("am I on track with my budget") == "am I on budget"
