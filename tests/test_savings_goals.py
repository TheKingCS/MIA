"""
tests.test_savings_goals
==========================

Savings goals (core/savings_goals, the house plan's step 4): the budget store keeps them, the arithmetic says a month
and a paycheck by the goal's date, a house's size becomes its estimate, and "how are my savings goals?" reaches them.
MIA only counts: nothing here moves money. And the second Fable review's cases: money counted only into a goal his
words name as savings, dates said the way he says them, and part questions left alone.
"""

from datetime import date, timedelta
from types import SimpleNamespace

import pytest

from core import assistant_turn, build_calcs, build_cost, savings_goals
from core.budget_manager import BudgetManager


@pytest.fixture
def context(tmp_path):
    """A context with only a budget store, in its own folder."""
    ctx = SimpleNamespace()
    ctx.budget = BudgetManager(ctx, data_dir=tmp_path)
    return ctx


def test_target_dates_read_the_way_he_says_them():
    today = date(2026, 11, 28)
    assert savings_goals.read_target_date("June 2028", today) == "2028-06-30"
    assert savings_goals.read_target_date("by the end of 2028", today) == "2028-12-31"
    assert savings_goals.read_target_date("in 18 months", today) == "2028-05-28"
    assert savings_goals.read_target_date("two years", today) == "2028-11-28"
    assert savings_goals.read_target_date("2027-03-01", today) == "2027-03-01"
    assert savings_goals.read_target_date("someday", today) is None


def test_a_month_and_a_paycheck_by_the_date(context):
    today = date.today()
    context.budget.add_income_source("Paycheck", 1800.0, category="Salary", next_date=today.isoformat(),
                                     recurrence="biweekly")
    by = (today + timedelta(days=365)).isoformat()
    goal = context.budget.add_savings_goal("House", 26000.0, by, saved=0.0)
    plan = savings_goals.plan_for(goal, context.budget.all_income_sources(), today)
    assert plan["paydays"] in (26, 27) and round(plan["per_month"]) in range(2150, 2180)
    said = savings_goals.describe(goal, plan)
    assert said.startswith("House: $0 of $26,000 (0%), $26,000 to go by ") and "a month, or $" in said


def test_a_house_size_becomes_its_estimate_and_money_in_is_counted(context):
    said = savings_goals.action_add(context, {"name": "the 24 by 32 house", "by": "June 2028"})
    goal = context.budget.all_savings_goals()[0]
    assert goal.target_amount == build_cost.total_with_contingency(context, build_calcs.house(24, 32))
    assert said.startswith("Started a savings goal.") and "never move money" in said and "materials estimate" in said
    assert savings_goals.action_add(context, {"name": "the 24 by 32 house"}).startswith("You already have that one.")
    counted = savings_goals.action_put_in(context, {"goal": "the house fund", "amount": "300"})
    assert counted.startswith("Counted.") and context.budget.all_savings_goals()[0].saved == 300.0
    assert "Only $300.00 is saved" in savings_goals.action_put_in(context, {"amount": -500})
    assert savings_goals.action_add(context, {"name": "a truck", "amount": 9000, "by": "someday"}).startswith("When")


def test_the_words_reach_the_goals(context):
    assert assistant_turn._own_tool_reply(context, "how are my savings goals?").startswith("You don't have a savings")
    context.budget.add_savings_goal("Truck", 9000.0, (date.today() + timedelta(days=400)).isoformat(), saved=1000)
    said = assistant_turn._own_tool_reply(context, "how much should I save each month for the truck?")
    assert said.startswith("Truck: $1,000 of $9,000 (11%), $8,000 to go by ")
    assert "Add your paycheck as an income source" in said


def test_the_screen_and_its_action(context):
    from core import money_actions

    goal = context.budget.add_savings_goal("Truck", 9000.0)
    rows = savings_goals.screen_rows(context, date.today())
    assert rows[0]["plan"] == "no date yet" and rows[0]["values"]["name"] == "Truck"
    assert money_actions._describe_put_in(context, {"goal_id": goal.goal_id, "amount": "250"}).startswith(
        "Count $250.00 put into Truck")
    assert money_actions._put_in(context, {"goal_id": goal.goal_id, "amount": "250"}) == (
        "Truck: $250.00 of $9,000.00, $8,750.00 to go.")


def test_the_cost_estimate_answers_only_a_build_cost():
    ask = lambda words: assistant_turn._own_tool_reply(SimpleNamespace(), words)  # noqa: E731
    said = ask("what would a 24 by 32 house cost to build?")
    assert said.startswith("Materials for the 24 x 32 ft house, 1 story (768 sq ft): about $") and "00, or $" in said
    assert "Worked out on a slab, with trusses, for climate zone 4 and 8 windows" in said
    for other in ("what does a 24x32 house cost to heat", "how much would a 12 by 16 dog house cost",
                  "how much did a 24 by 32 house cost in 1990", "what would a 24 by 32 house sell for",
                  "how much would a 24 by 32 house addition cost"):
        assert ask(other) is None, other
    assert ask("how much to build a 24 by 32 house with 12 windows").count("12 windows") == 1
    assert ask("mia, what's the cost to build a 24x32 house on a basement?").startswith("I can price a house on a slab")


def test_his_own_price_is_only_an_exact_material():
    house = build_calcs.house(24, 32)
    mix = SimpleNamespace(name="concrete mix 80 lb bag", unit_cost=6.5)
    studs = SimpleNamespace(name="2x6x8", unit_cost="5.10")
    broken = SimpleNamespace(name="drip edge x 10 ft", unit_cost="n/a")
    found = build_cost.priced(house, [mix, studs, broken])
    line = {entry["name"]: entry for entry in found["lines"]}
    assert line["concrete"]["how"] == "typical" and line["2x6 x 8 ft"]["how"] == "yours"
    assert line["drip edge x 10 ft"]["how"] == "typical" and found["mine"] == 1
    rafters = build_cost.priced(build_calcs.house(24, 32, roof="rafters"), [])
    assert rafters["by_phase"]["roof"] > 3000


def test_starting_and_counting_by_his_own_words(context):
    ask = lambda words: assistant_turn._own_tool_reply(context, words)  # noqa: E731
    assert ask("start a savings goal for a 24 by 32 house by June 2028").startswith(
        "Started a savings goal. 24 by 32 house: $0 of $")
    assert ask("I want to save 9k for a truck in 18 months").startswith("Started a savings goal. Truck: $0 of $9,000")
    assert [g.target_amount for g in context.budget.all_savings_goals()][1] == 9000.0
    assert ask("I put $300 into the house fund").startswith("Counted. 24 by 32 house: $300 of")
    assert ask("I put $40 into gas") is None
    assert ask("make a savings goal for a new roof, 8000, by next year").startswith("Started a savings goal. New roof")
    assert savings_goals.action_add(context, {"name": "the 20 by 24 cabin", "amount": 0}).startswith("Started")


def test_the_second_reviews_cases(context):
    context.budget.add_savings_goal("House", 20000)
    context.budget.add_savings_goal("Truck", 9000)
    ask = lambda words: assistant_turn._own_tool_reply(context, words)  # noqa: E731
    for other in ("I put $80 for house insurance", "I put $40 in the house", "I put $60 toward the truck payment",
                  "am I on track?", "am I on track for my guitar practice?", "how's my fitness goal going?",
                  "I want to save 20 for lunch", "savings goal for a 12 by 16 dog house by 2028",
                  "what would it cost to roof a 24 by 32 house", "how much is a 24 by 32 house",
                  "how much material do I need to build a 24 by 32 house"):
        assert ask(other) is None, other
    assert ask("I put 200 in my truck savings").startswith("Counted. Truck: $200")
    assert ask("how's the truck fund doing?").startswith("Truck: $200 of $9,000")
    assert ask("start a savings goal for a 24 by 32 house with a basement").startswith("How much do you want to save")
    assert ask("make a savings goal for a vacation, 3000 by next summer").startswith(
        "Started a savings goal. Vacation: $0 of $3,000")
    assert ask("how much would a 24 by 32 house on a slab foundation cost").startswith("Materials for the 24 x 32")
    today = date(2026, 11, 28)
    assert savings_goals.read_target_date("by June", today) == "2027-06-30"
    assert savings_goals.read_target_date("before Christmas", today) == "2026-12-25"
    assert savings_goals.read_target_date("in 90 days", today) == "2027-02-26"
    assert savings_goals.read_target_date("by March 3", today) == "2027-03-03"
    assert savings_goals.read_target_date("by friday", today) == "2026-12-04"
    close = context.budget.add_savings_goal("Close", 1000, saved=999.6)
    assert savings_goals.describe(close, savings_goals.plan_for(close, [], today)).startswith("Close: $999 of $1,000")
    with pytest.raises(ValueError):
        context.budget.add_savings_goal("truck", 500)
