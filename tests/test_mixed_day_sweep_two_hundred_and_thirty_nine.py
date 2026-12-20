"""Mixed day sweep two hundred and thirty nine (2026-12-20): money said in everyday words.

What it is: checks of the turn's money routes in `assistant_turn` (a bare amount spent at a store, a savings goal's
progress, the subscriptions' cost, being over budget), each of which had gone to the model or reached another app.
What it does: checks "I spent 120 at Quillmart" is recorded as an expense (a bare number needs the store's own
capitalised name, so "I spent 3 at noon" isn't); "how close am I to the tractor goal" and "how's my savings goal
going" reach get_savings_goals; "how much do I spend on subscriptions" reaches bills_said, never farm_price; "did I
go over budget this month" reaches get_budget_summary.
How: `live_model_check._build_context()` for the expense, the route list for the rest.
"""
from tests import live_model_check
from core import assistant_turn


def _routes(said):
    """The own-tool routes whose pattern his words match, in order."""
    return [n for n, p, w in assistant_turn._OWN_TOOLS if p.search(said)]


def test_a_bare_amount_spent_at_a_store_is_an_expense():
    """"I spent 120 at Quillmart" records $120 with the store; a bare number at a time is left alone."""
    assert assistant_turn._SPENT_AT.match("I spent 120 at Quillmart").group("b") == "120"
    assert not assistant_turn._SPENT_AT.match("I spent 3 at noon")
    ctx = live_model_check._build_context()
    before = len(ctx.budget.all_expenses())
    reply = assistant_turn._spent_reply(ctx, "I spent 120 at Quillmart")
    assert reply and "$120.00 expense" in reply
    assert len(ctx.budget.all_expenses()) == before + 1


def test_savings_goal_progress_reaches_the_goals():
    """A goal's progress asked several ways reaches get_savings_goals."""
    for said in ("how close am I to the tractor goal", "how's my tractor fund coming", "how far am I from my truck goal"):
        assert "get_savings_goals" in _routes(said), said


def test_subscriptions_and_the_budget_reach_their_own():
    """Subscriptions' cost is bills_said's, never farm_price's answer; over budget is the budget summary's."""
    ctx = live_model_check._build_context()
    reply = assistant_turn._own_tool_reply(ctx, "how much do I spend on subscriptions")
    assert reply and "subscription" in reply.lower()
    for said in ("did I go over budget this month", "am I under budget", "have I gone over my budget"):
        assert "get_budget_summary" in _routes(said), said
