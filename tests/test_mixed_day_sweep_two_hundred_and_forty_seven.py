"""Mixed day sweep two hundred and forty-seven (2026-12-20), money: "I made a $300 payment on the truck loan" was only
noted as something done, never paid on the loan; "log $32 for gas" and "what's my budget for groceries" went to the
model. A payment said that way goes on the debt, spending said as a command is kept (only with "$" or "dollars":
"add 2 for dinner" is never money), and one budget asked by name is read against its target.
Run with: pytest tests/test_mixed_day_sweep_two_hundred_and_forty_seven.py
"""
from tests import live_model_check
from core import assistant_turn


def test_a_payment_made_on_a_loan_is_paid_on_it():
    context = live_model_check._build_context()
    context.budget.add_debt("Quilltractor Loan", 5000.0, 5.0, minimum_payment=200.0, debt_type="Auto Loan")
    said = assistant_turn._told_reply(context, "I made a $300 payment on the quilltractor loan")
    assert said == "Recorded a $300.00 payment on Quilltractor Loan. $4,700.00 left."


def test_spending_said_as_a_command_needs_dollars():
    context = live_model_check._build_context()
    said = assistant_turn._spent_reply(context, "log $32 for quillgas")
    assert said and said.startswith("Recorded $32.00 expense")
    assert assistant_turn._spent_reply(context, "add 2 for dinner") is None


def test_one_budget_asked_by_name_is_read_against_its_target():
    assert assistant_turn._BUDGET_FOR.match("what's my budget for groceries?")
    assert assistant_turn._BUDGET_FOR.match("how much do I have left for groceries this month")
    assert assistant_turn._BUDGET_FOR.match("what's my grocery budget")
    context = live_model_check._build_context()
    context.budget.set_budget_target("Personal Care", 61.0)  # the shared stores: a category no other sweep sets
    said = assistant_turn._own_tool_reply(context, "what's my budget for personal care?")
    assert "Personal Care: " in said and "of $61.00" in said
