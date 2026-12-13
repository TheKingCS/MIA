"""
tests.test_hundred_forty_seventh_sweep
========================================

His money asked plainly, through a whole turn (a sweep, 2026-12-03): "when will my truck be paid off?", "I spent $40
at Tractor Supply", "what did I spend at Tractor Supply?", "what's my monthly budget?" and "how can I cut my
spending?" went to the model. Now one debt's payoff is its own minimum's (core/debt_math.say_one_paid_off, the debt
named by a word of its name or its kind, only his own), a store is kept as what it was for and found again, the
budget is its summary, and cutting back is cut_back's. Its review's cases (the twenty-second) are here too, the
extra after one debt's payoff put on that debt, and what he usually spends on a category (sweep 148).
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
    """"Spent $40 at" a store's name is read as the store (`_SPENT_AT`); asked "at" a store, its own words."""
    found = assistant_turn._SPENT_AT.match("I spent $40 at Tractor Supply")
    assert found and found.group("store") == "Tractor Supply"
    asked = assistant_turn._SPENT_ON_ASK.match("what did I spend at Tractor Supply?")
    assert asked and asked.group("what") == "Tractor Supply"


def test_the_budget_and_cutting_back():
    """His budget's summary and cut_back, each by its own words."""
    for said in ("what's my monthly budget?", "how is my budget looking?"):
        assert (assistant_turn._own_tool_for(E(assistant_actions=None), said) or (None,))[0] == "get_budget_summary", said
    assert assistant_turn._CUT_BACK.match("how can I cut my spending?")
    assert not assistant_turn._CUT_BACK.match("how can I cut my hair?")


def test_the_twenty_second_reviews_cases():
    """"At" only a store's capitalised name (never a time, an event or the door), the store beside what it was for;
    a debt never by a lone "s"; an extra a month kept for the one debt named; a yeasted flatbread and splitting the
    bill are never these rows, and a cheese kept gets the food storage sweep's own answer, never a cheese-making row
    (a fresh review of bee0f298 and 03991a3c; 2026-12-13)."""
    from core import kitchen_making, woods_rules

    ran = []
    context = E(assistant_actions=E(_actions={"add_expense": 1}, execute=lambda c, n, a: ran.append(a) or "ok"),
                budget=None, flock=None)
    for said in ("I paid $1200 at the end of the month", "I spent $9 at 3pm", "I paid $20 at the door",
                 "I spent $5 at the gas station on snacks", "I paid $20 at Christmas"):
        assistant_turn._spent_reply(context, said)
        assert ran == [], said
    assistant_turn._spent_reply(context, "I spent $60 at Walmart on groceries")
    assert ran == [{"amount": 60.0, "category": "Groceries", "description": "Groceries at Walmart"}]
    debts = [E(name="Ford F-150", debt_type="Auto Loan"), E(name="Lowe's Card", debt_type="Credit Card")]
    assert debt_math.debt_named(debts, "how long until my truck's paid off") is None
    budget = E(debt_payoff_priority=lambda: [E(debt=d) for d in _debts()])
    more = debt_math.say_one_paid_off(E(budget=budget), "my truck", date(2026, 12, 3), extra=200.0)
    assert "With $200.00 more a month: paid off in " in more
    assert kitchen_making.making_food(None, "how do I make flatbread with yeast") is None
    # keeping cheese is the food storage sweep's own answer (2026-12-13), never a cheese-making row
    assert kitchen_making.making_food(None, "how do I make cheese last longer").startswith("Storing cheese")
    assert woods_rules.woods_rule(None, "what's the best way to split the bill?") is None
    for said in ("how do I make money?", "how do I make friends?"):
        assert not any(n == "making_food" and p.search(said) for n, p, _w in assistant_turn._OWN_TOOLS), said


def test_the_extra_after_one_debts_payoff_is_that_debts():
    """After "when will my truck be paid off?", "what if I paid $200 more a month?" puts it on the truck loan alone;
    after a debts question, all of them as before."""
    budget = E(debt_payoff_priority=lambda: [E(debt=d) for d in _debts()])
    context = E(budget=budget, assistant_actions=E(_actions={"debt_free": 1}))
    turns = ["when will my truck be paid off?", "Truck Loan: paid off in 2030-09.", "what if I paid $200 more a month?"]
    convo = E(messages=[E(role=("user", "assistant")[i % 2], content=t) for i, t in enumerate(turns)])
    said = assistant_turn._then_reply(context, convo, turns[-1])
    assert said.startswith("Truck Loan: paid off in ") and "With $200.00 more a month: paid off in " in said
    turns[0] = "how close am I to being debt free?"
    convo = E(messages=[E(role=("user", "assistant")[i % 2], content=t) for i, t in enumerate(turns)])
    assert assistant_turn._then_reply(context, convo, turns[-1]).startswith("At the minimums")


def test_what_he_usually_spends():
    """"How much do I spend on gas?" is the last three whole months averaged, a week's that over 13; no category,
    the model's."""
    totals = iter([120.0, 90.0, 150.0])
    book = E(total_expenses_by_category=lambda start, end: {"Transportation": next(totals)})
    said = assistant_turn._spent_on_reply(E(budget=book), "how much do I spend on gas?")
    assert said.startswith("About $120.00 a month on Transportation, from the last three whole months (")
    totals = iter([120.0, 90.0, 150.0])
    assert assistant_turn._spent_on_reply(E(budget=book), "how much do I spend on gas a week?").startswith(
        "About $27.69 a week on Transportation")
    assert assistant_turn._spent_on_reply(E(budget=book), "how much do I spend on fishing gear?") is None
