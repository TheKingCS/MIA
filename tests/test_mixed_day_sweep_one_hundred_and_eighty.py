"""A hundred-and-eightieth mixed day (2026-12-18): money said plainly.

What it is: of thirty everyday money sentences, fourteen went to the model, "split 120 three ways" was kept as a
thing he did ("Noted: split 120 three ways."), and "how much do my subscriptions cost a month" got the list of
subscriptions not checked lately. Her own "no budgets yet" answer suggests "set my grocery budget to $400", and that
went to the model too. What it does: checks the everyday sums (core/money_math.everyday: a split, pay for hours, a
tip, a unit price, some at a price each), interest "for a year", a budget set and asked about (core/budget_said),
whether a bill is paid (core/bills_said.paid), a bare amount kept only for a thing money buys, and each sentence's
route. How: through the modules, the tools on the whole app's context (tests/live_model_check) and `_own_tool_for`.
"""

from types import SimpleNamespace

import pytest

from core import money_math
from core.assistant_turn import _SPENT, _own_tool_for


@pytest.mark.parametrize("said, answer", [
    ("split 120 three ways", "$120 split 3 ways is $40.00 each."),
    ("split $90 between 4 people", "$90 split 4 ways is $22.50 each."),
    ("how much is 20 dollars an hour for 37 hours",
     "37 hours at $20 an hour is $740.00 (before any taxes come out)."),
    ("what's the tip on 64 dollars", "On $64: 15% is $9.60 ($73.60 in all); 18% is $11.52 ($75.52 in all); 20% is "
                                     "$12.80 ($76.80 in all)."),
    ("what's the price per pound if 50 pounds cost 22 dollars", "$22 for 50 pounds is $0.44 a pound."),
    ("how much would 3 bags of feed at 18.50 each cost", "3 bags of feed at $18.50 each is $55.50.")])
def test_an_everyday_money_sum_is_worked_out_in_code(said, answer):
    assert money_math.arithmetic(None, said) == answer


def test_interest_for_a_year_is_read_as_one_year():
    said = money_math.interest(None, "how much interest on 5000 at 6 percent for a year")
    assert said.startswith("$5,000 at 6% for 1 year: $300 simple interest")


def test_words_that_only_look_like_a_sum_are_left_alone():
    assert money_math.everyday("split the difference") is None
    assert money_math.everyday("split 120 one way") is None


@pytest.mark.parametrize("said, tool", [
    ("split 120 three ways", "arithmetic"), ("what's the tip on 64 dollars", "arithmetic"),
    ("how much would 3 bags of feed at 18.50 each cost", "arithmetic"),
    ("how much interest on 5000 at 6 percent for a year", "interest"),
    ("did I pay the water bill", "bills_said"), ("is the phone bill paid", "bills_said"),
    ("how much do my subscriptions cost a month", "bills_said")])
def test_each_money_sentence_goes_to_its_tool(said, tool):
    assert _own_tool_for(SimpleNamespace(), said)[0] == tool


def test_did_i_pay_someone_back_is_not_a_bill():
    assert (_own_tool_for(SimpleNamespace(), "did I pay Sarah back") or (None,))[0] != "bills_said"


def test_a_bare_amount_is_spending_only_with_on_or_for():
    assert _SPENT.match("I spent 30 on hay today").group("b") == "30"
    assert _SPENT.match("I spent 3 hours on the shed") is None


def test_a_budget_is_set_and_asked_about_in_his_words_and_a_bill_says_whether_it_is_paid():
    from core import bills_said, budget_said
    from tests import live_model_check

    context = live_model_check._build_context()
    assert budget_said.answer(context, "set my grocery budget to $400") == "Set your Groceries budget to $400.00 a month."
    assert budget_said.answer(context, "set a budget of 150 for gas") == "Set your Transportation budget to $150.00 a month."
    left = budget_said.answer(context, "how much is left in my grocery budget")
    assert "Groceries: $0.00 of $400.00, $400.00 left." in left
    assert "Transportation" in budget_said.answer(context, "am I over budget on gas")
    assert budget_said.answer(context, "what's my budget") is None
    said = bills_said.paid(context, "did I pay the water bill")
    assert said.startswith("I don't have a water bill in your records")
    context.budget.add_bill(name="Water", amount=45.0, category="Utilities", due_date="2026-12-20",
                            recurrence="monthly")
    assert bills_said.paid(context, "did I pay the water bill").startswith("Water: not marked paid yet, next due")
    assert bills_said.paid(context, "what bills are due") is None
