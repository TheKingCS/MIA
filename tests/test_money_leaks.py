"""
tests.test_money_leaks
========================

A tenth live sweep (2026-12-01): "where am I losing money?" from his records (core/money_leaks.py, built on core/money_periods.cut_back): an
overdue bill first (never a task called "Pay ..."), a subscription he hasn't said he uses by its own period, a product
under cost, then his spending against its usual; "what should I cut?" and "where is my money going?" stay theirs; "how can I make an extra $1000 a month?" to his money levers;
and "what's the next step to get off grid?" to his Water and power area's own step (core/self_reliance.offgrid_next).
"""

from __future__ import annotations

from datetime import date
from types import SimpleNamespace as E

from core import assistant_turn, money_leaks


def test_late_bills_come_first_and_subscriptions_are_said_by_their_own_period(monkeypatch):
    from core import subscriptions, today as today_mod

    late = E(when=today_mod.OVERDUE, module_id="budget", title="Pay Electric", detail="$120.00, 10 days late",
             record_id="b1")
    task = E(when=today_mod.OVERDUE, module_id="toolbox", title="Pay Dave back for the hay", detail="3 days",
             record_id="t1")
    monkeypatch.setattr(today_mod, "today_items", lambda c, d: [late, task])
    monkeypatch.setattr(subscriptions, "unconfirmed", lambda c, d: [
        E(bill_id="s1", name="Software", amount=120.0, recurrence="yearly"),
        E(bill_id="s2", name="Gym", amount=40.0, recurrence="monthly")])
    got = money_leaks.leaks(E(products=None), date(2026, 12, 1))
    assert got[0].startswith("Electric is overdue ($120.00, 10 days late)")
    assert not any("Dave" in g for g in got)  # a task, never a bill
    assert got[1].startswith("Gym, $40.00 a month") and got[2].startswith("Software, $120.00 a year")


def test_with_nothing_in_his_records_she_says_what_to_log():
    assert money_leaks.say(E(), date(2026, 12, 1)).startswith("Not enough in your records to say")


def test_his_words_reach_each():
    def first(words):
        """The first code route these words reach."""
        return next((n for n, p, _w in assistant_turn._OWN_TOOLS if p.search(words)), None)

    for words, name in (("where am I losing money?", "money_leaks"), ("what's my biggest waste of money?", "money_leaks"),
                        ("how can I make an extra 1000 dollars a month?", "money_moves"),
                        ("what's the next step to get off grid?", "offgrid_next")):
        assert first(words) == name, words
    for words in ("what should I cut?", "where is my money going?", "where did my money clip go"):
        assert first(words) is None, words
