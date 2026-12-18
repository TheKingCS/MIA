"""A hundred-and-ninety-fifth mixed day (2026-12-18): money owed both ways and the small sums of a day.

What it is: sweep 195 sent 30 money sentences through whole turns. "I paid Mike back", "I paid the phone bill" (no
such bill), "split the $60 dinner three ways" and "put $50 in savings" were kept as done ("Noted"); "I owe Mike $20"
was said as "at 0% APR"; "how much are my subscriptions a month" answered which were unchecked; money he owes a
person, asked, and his savings, asked, went to the model.
What it does: checks core/owe_said (a debt to a person added, asked, listed and paid back), the paid-bill reply for
a bill he doesn't have, the split, the savings questions and "put $50 in savings", the subscriptions route, and
"who owes me money" leading with the people, and eggs sold with no count. How: on the whole app's context (tests/live_model_check) with names
used only here, removed afterwards; the turn's code paths (`_told_reply`, `savings_goals.reply`,
`money_math.everyday`, `_own_tool_for`).
"""

import pytest

from core import money_math, owe_said, savings_goals


@pytest.fixture()
def ctx():
    """The whole app's context; debts named for this test removed afterwards (the store can be shared)."""
    from tests import live_model_check

    context = live_model_check._build_context()
    yield context
    for debt in [d for d in context.budget.all_debts() if d.name.startswith("Quill")]:
        context.budget.delete_debt(debt.debt_id)


def test_a_debt_to_a_person_is_added_asked_and_paid_back(ctx):
    assert owe_said.reply(ctx, "I owe Quillon $20") == \
        "Noted: you owe Quillon $20.00. Say \"I paid Quillon back\" when you do."
    assert owe_said.reply(ctx, "I owe Quillon $5") is None  # one he has: never a second
    assert owe_said.reply(ctx, "how much do I owe Quillon?") == "You owe Quillon $20.00."
    assert owe_said.reply(ctx, "I paid Quillon back $5") == "Recorded a $5.00 payment on Quillon. $15.00 left."
    assert owe_said.reply(ctx, "I paid Quillon back") == "Recorded a $15.00 payment on Quillon. That one's paid off!"
    assert owe_said.reply(ctx, "how much do I owe Quillon") == "You've paid Quillon back in full."
    assert owe_said.reply(ctx, "I paid Quillmore back") == \
        "You don't owe Quillmore anything in your records, so there's nothing to mark paid."


def test_borrowed_and_owed_to_a_relation_and_listed(ctx):
    said = owe_said.reply(ctx, "I borrowed $30 from Quilldad for the feed")
    assert said.startswith("Noted: you owe Quilldad $30.00 for the feed.")
    assert "Quilldad: $30.00" in owe_said.reply(ctx, "who do I owe money to?")


def test_what_isn_t_a_person_is_left_alone(ctx):
    for words in ("I owe the IRS $500", "how much do I owe on my card", "I paid the phone bill", "I owe it to myself"):
        assert owe_said.reply(ctx, words) is None, words


def test_a_bill_paid_that_isn_t_his_is_said_so(ctx):
    from core.assistant_turn import _told_reply

    said = _told_reply(ctx, "I paid the quillpine bill")
    assert said.startswith("There's no quillpine bill in your records to mark paid.")


def test_a_split_with_what_it_was_for():
    assert money_math.everyday("split the $60 dinner three ways") == "$60 split 3 ways is $20.00 each."


def test_savings_asked_and_put_in_with_no_goal(ctx):
    if ctx.budget.all_savings_goals():
        pytest.skip("this test's household has savings goals")
    for words in ("how much do I have saved?", "how much is in my emergency fund?", "put $50 in savings"):
        assert savings_goals.reply(ctx, words).startswith("You don't have a savings goal yet."), words


def test_the_subscriptions_month_goes_to_the_bills(ctx):
    from core.assistant_turn import _own_tool_for

    assert _own_tool_for(ctx, "how much are my subscriptions a month")[0] == "bills_said"


def test_eggs_sold_with_no_count_are_kept_as_egg_sales():
    from core.assistant_turn import _SOLD_EGGS_SOME

    assert _SOLD_EGGS_SOME.match("I sold eggs for $25")
    found = _SOLD_EGGS_SOME.match("we sold some duck eggs to Sarah for $12 at the market")
    assert found.group("k") == "duck" and found.group("who") == "Sarah" and found.group("a") == "12"
    assert not _SOLD_EGGS_SOME.match("I sold 3 dozen eggs for $15")  # a count: the older route's
