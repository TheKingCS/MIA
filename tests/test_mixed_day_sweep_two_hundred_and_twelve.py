"""A two-hundred-and-twelfth mixed day (2026-12-19): money in an ordinary week.

What it is: sweep 212 found "I got paid 1200 today" only noted (then "how much money did I make this month" said
nothing came in and told him to say "got paid $1,200.00"), "how much did I spend at Walmart" answered with all of
Groceries (Kroger's too), and "I spent 12 on lunch" and "how much did I spend eating out this week" going to the model.
What it does: checks pay is read without a "$", a store asked about is never its category, lunch and takeout are
Entertainment (as her budgets file eating out) and "spend eating out" is asked without "on". How: `_GOT_PAID`,
`_spent_on_reply`, `_SPENT_ON` and `_SPENT_ON_ASK` in core/assistant_turn.
"""

from core import assistant_turn as turn
from tests import live_model_check


def test_pay_said_without_a_dollar_sign_is_income():
    assert turn._GOT_PAID.match("I got paid 1200 today").group("a") == "1200"
    assert turn._GOT_PAID.match("got paid $1,200").group("a") == "1,200"
    assert not turn._GOT_PAID.match("I got paid 2 weeks ago")
    assert not turn._GOT_PAID.match("I got paid twice this month")


def test_a_store_asked_about_is_only_that_store():
    context = live_model_check._build_context()
    context.budget.add_expense(amount=45.0, category="Groceries", description="Groceries at Quillmart")
    said = turn._spent_on_reply(context, "how much did I spend at Walmart")
    assert said.startswith("Nothing logged") and "Walmart" in said
    assert "Quillmart" in turn._spent_on_reply(context, "how much did I spend at Quillmart")


def test_eating_out_is_entertainment_and_asked_without_on():
    category = lambda w: next((c for c, words in turn._SPENT_ON if __import__("re").search(words, w, 2)), None)
    for words in ("lunch", "takeout", "eating out", "a restaurant"):
        assert category(words) == "Entertainment", words
    assert turn._SPENT_ON_ASK.match("how much did I spend eating out this week").group("what2") == "eating out"
