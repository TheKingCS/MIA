"""
tests.test_hundred_forty_seventh_sweep
========================================

His money asked plainly, through a whole turn (a sweep, 2026-12-03): "when will my truck be paid off?", "I spent $40
at Tractor Supply", "what did I spend at Tractor Supply?", "what's my monthly budget?" and "how can I cut my
spending?" went to the model. Now one debt's payoff is its own minimum's (core/debt_math.say_one_paid_off, the debt
named by a word of its name or its kind, only his own), a store is kept as what it was for and found again, the
budget is its summary, and cutting back is cut_back's.
"""

from __future__ import annotations

from datetime import date
from types import SimpleNamespace as E

from core import assistant_turn, debt_math


def _debts():
    """A truck loan and a card."""
    return [E(name="Truck Loan", balance=18250.0, interest_rate=6.9, minimum_payment=455.0, debt_type="Auto Loan",
              promo_apr=None, promo_expires_date=None),
            E(name="Chase Freedom", balance=4200.0, interest_rate=24.99, minimum_payment=90.0, debt_type="Credit Card",
              promo_apr=None, promo_expires_date=None)]


def test_one_debt_paid_off():
    """By a word of its name or its kind; a debt he hasn't got is never one."""
    debts = _debts()
    assert debt_math.debt_named(debts, "when will my truck be paid off?").name == "Truck Loan"
    assert debt_math.debt_named(debts, "how long until my credit card is paid off?").name == "Chase Freedom"
    assert debt_math.debt_named(debts, "when will my car loan be paid off?").name == "Truck Loan"
    assert debt_math.debt_named(debts, "when will my house be paid off?") is None
    context = E(budget=E(debt_payoff_priority=lambda: [E(debt=d) for d in debts]))
    said = debt_math.say_one_paid_off(context, "when will my truck be paid off?", date(2026, 12, 3))
    assert said.startswith("Truck Loan: paid off in ") and "at its $455.00 minimum" in said
    assert said.endswith("Sooner once your other debts are paid and their payments go to it.")
    found = assistant_turn._own_tool_for(E(assistant_actions=None, budget=context.budget), "when will my truck be paid off?")
    assert found and found[0] == "debt_free"
    assert assistant_turn._own_tool_for(E(assistant_actions=None, budget=context.budget),
                                        "when will my house be paid off?") is None


def test_a_store_kept_and_asked():
    """"Spent $40 at" a store is an expense for it; asked "at" a store, its own words."""
    found = assistant_turn._SPENT.match("I spent $40 at Tractor Supply")
    assert found and found.group("what") == "Tractor Supply"
    asked = assistant_turn._SPENT_ON_ASK.match("what did I spend at Tractor Supply?")
    assert asked and asked.group("what") == "Tractor Supply"


def test_the_budget_and_cutting_back():
    """His budget's summary and cut_back, each by its own words."""
    for said in ("what's my monthly budget?", "how is my budget looking?"):
        assert (assistant_turn._own_tool_for(E(assistant_actions=None), said) or (None,))[0] == "get_budget_summary", said
    assert assistant_turn._CUT_BACK.match("how can I cut my spending?")
    assert not assistant_turn._CUT_BACK.match("how can I cut my hair?")
