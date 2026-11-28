"""
tests.test_paycheck_plan
==========================

The next paycheck's plan (core/paycheck_plan, the house plan's step 5): the bills due before the next payday, the
budgets' share, each goal's share and what's left; said, never moved.
"""

from datetime import date, timedelta
from types import SimpleNamespace

import pytest

from core import assistant_turn, paycheck_plan
from core.budget_manager import BudgetManager


@pytest.fixture
def context(tmp_path):
    """A budget with a biweekly paycheck on a fixed day, a bill inside its stretch and one after, a grocery budget and a
    savings goal."""
    ctx = SimpleNamespace()
    ctx.budget = BudgetManager(ctx, data_dir=tmp_path)
    return ctx


TODAY = date.today()  # the code route reads today, so the records are dated from it


def _fill(budget):
    """The fixture's records, dated from TODAY."""
    budget.add_income_source("Paycheck", 1800.0, (TODAY + timedelta(days=3)).isoformat(), category="Salary",
                             recurrence="biweekly")
    budget.add_bill("Electric", 120.0, (TODAY + timedelta(days=9)).isoformat(), recurrence="monthly")
    budget.add_bill("Rent", 900.0, (TODAY + timedelta(days=20)).isoformat(), category="Mortgage/Rent",
                    recurrence="monthly")
    budget.set_budget_target("Groceries", 600.0)
    budget.add_savings_goal("House", 26000.0, (TODAY + timedelta(days=364)).isoformat())


def test_the_plan_covers_the_stretch_to_the_next_payday(context):
    _fill(context.budget)
    found = paycheck_plan.plan(context, TODAY)
    assert found["payday"] == TODAY + timedelta(days=3) and found["until"] == TODAY + timedelta(days=16)
    assert [b[0] for b in found["bills"]] == ["Electric"] and found["bills_total"] == 120.0
    assert round(found["spending_total"]) == round(600 * 14 / 30.44)
    assert found["goals"][0][0] == "House" and 950 < found["goals_total"] < 1050
    assert found["free"] == round(1800 - 120 - found["spending_total"] - found["goals_total"], 2)
    said = paycheck_plan.say(context, TODAY)
    payday, short = paycheck_plan._day(TODAY + timedelta(days=3), TODAY), paycheck_plan._short
    assert said.startswith(f"Your next paycheck: Paycheck, $1,800, {payday}.")
    assert (f"Due before the next one ({short(TODAY + timedelta(days=17))}): Electric $120 "
            f"({short(TODAY + timedelta(days=9))}): $120.") in said
    assert said.endswith("Nothing moves until you move it.")


def test_without_a_paycheck_it_says_what_to_add(context):
    assert paycheck_plan.say(context).startswith("I don't know your paycheck yet")


def test_the_words_reach_it(context):
    _fill(context.budget)
    for words in ("plan my paycheck", "what should I do with my next paycheck?", "how should I split my paycheck",
                  "Mia, where should my paycheck go?"):
        assert assistant_turn._own_tool_reply(context, words).startswith("Your next paycheck:"), words
    assert paycheck_plan.reply(context, "when is my next paycheck?") is None
    assert paycheck_plan.reply(context, "what's a good way to budget my paycheck?") is None


def test_the_paycheck_reviews_cases_are_fixed(context):
    budget = context.budget
    soon = (TODAY + timedelta(days=4)).isoformat()
    budget.add_income_source("Job A", 2000.0, soon, recurrence="biweekly")
    budget.add_income_source("Job B", 600.0, soon, recurrence="weekly")
    budget.add_income_source("Shop draw", 900.0, soon, recurrence="weekly", entity_id="shop")
    budget.add_bill("Phone", 80.0, (TODAY - timedelta(days=3)).isoformat(), recurrence="monthly")
    budget.add_bill("Rent", 900.0, (TODAY + timedelta(days=2)).isoformat(), category="Mortgage/Rent",
                    recurrence="monthly")
    budget.add_bill("Netflix", 15.0, (TODAY + timedelta(days=25)).isoformat(), category="Entertainment",
                    recurrence="monthly")
    budget.add_bill("Shop lease", 2000.0, (TODAY + timedelta(days=5)).isoformat(), recurrence="monthly",
                    entity_id="shop")
    budget.set_budget_target("Entertainment", 200.0)
    budget.add_savings_goal("Boat", 5000.0)
    found = paycheck_plan.plan(context, TODAY)
    assert found["amount"] == 2600.0 and found["sources"] == ["Job A", "Job B"]
    assert found["overdue_total"] == 80.0 and [b[0] for b in found["before"]] == ["Rent"]
    assert not any(b[0] == "Shop lease" for b in found["bills"])
    assert round(found["spending_total"]) == round(185 * 7 / 30.44)
    assert found["goals_said"] == ["Boat has no date, so it isn't in the plan"]
    assert found["free"] == round(2600 - 80 - found["bills_total"] - found["spending_total"], 2)
    said = paycheck_plan.say(context, TODAY)
    assert "Job A and Job B, $2,600" in said and "Before it comes, from what you have now: Rent $900" in said
    for words in ("can you help me plan my paycheck", "plan this paycheck please", "give me a paycheck plan",
                  "how much of my paycheck can I save", "I just got paid, what should I do with it"):
        assert paycheck_plan.reply(context, words), words


def test_bills_alone_over_the_paycheck_are_said_so(context):
    context.budget.add_income_source("Pay", 1000.0, (TODAY + timedelta(days=1)).isoformat(), recurrence="biweekly")
    context.budget.add_bill("Rent", 1400.0, (TODAY + timedelta(days=5)).isoformat(), recurrence="monthly")
    assert "the bills alone are more than it brings" in paycheck_plan.say(context, TODAY)
