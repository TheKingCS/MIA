"""
tests/test_mixed_day_sweep_three_hundred_and_sixteen.py — mixed day sweep 316, savings and debts.

What it is: the fixes from putting everyday savings and debt sentences through whole turns. What it does: checks that
"put 200 toward the quilltractor" counts toward the goal by that whole name (a debt's words stay the debt's), that
"how much do I have saved for" and "when will I have enough for" reach get_savings_goals, and that "what if I paid 100
extra on the truck loan" reaches debt_free and says how much sooner. How: the route list, savings_goals.reply and the
debt_free tool on the whole app's context, with goals and debts named for this test removed afterwards.
"""

import pytest

from core import assistant_turn, savings_goals


@pytest.fixture()
def ctx():
    """The whole app's context; goals and debts named for this test removed afterwards (the store can be shared)."""
    from tests import live_model_check

    context = live_model_check._build_context()
    yield context
    for goal in [g for g in context.budget.all_savings_goals() if g.name.startswith("Quill")]:
        context.budget.delete_savings_goal(goal.goal_id)
    for debt in [d for d in context.budget.all_debts() if d.name.startswith("Quill")]:
        context.budget.delete_debt(debt.debt_id)


def _reaches(name, said):
    """Whether one of a tool's route patterns matches the sentence."""
    return any(n == name and p.search(said) for n, p, *_ in assistant_turn._OWN_TOOLS)


def test_put_toward_a_goal_by_its_whole_name_counts(ctx):
    savings_goals.reply(ctx, "start a savings goal for Quilltractor, 8000 by June 2028")
    assert savings_goals.reply(ctx, "put 200 toward the quilltractor").startswith("Counted. Quilltractor: $200 of")
    assert savings_goals.reply(ctx, "put 200 toward the quilltractor loan") is None


def test_the_goal_and_extra_payment_questions_reach_their_tools():
    for said in ("how much do I have saved for the tractor", "when will I have enough for the tractor"):
        assert _reaches("get_savings_goals", said), said
    for said in ("what if I paid 100 extra on the truck loan", "what if I paid 50 more a month on the chase card"):
        assert _reaches("debt_free", said), said


def test_an_extra_payment_says_how_much_sooner(ctx):
    from core.assistant_today_actions import _action_debt_free

    ctx.budget.add_debt(name="Quilltruck Loan", balance=18250.0, interest_rate=6.9, minimum_payment=455.0,
                        debt_type="Auto Loan")
    said = _action_debt_free(ctx, {"question": "what if I paid 100 extra on the quilltruck loan"})
    assert said.startswith("Quilltruck Loan: paid off in") and "With $100.00 more a month" in said
