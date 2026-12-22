"""
tests/test_mixed_day_sweep_three_hundred_and_twenty_nine.py — mixed day sweep 329, bills.

What it is: the fixes from putting a month's bill sentences through whole turns. What it does: checks that "when is
the internet bill due" with no internet bill says so (it had listed every bill), while "what's my biggest bill" is
left to the other routes; that "how much are my bills this month" and "what's my total for bills this month" reach
bills_said (the model's) and read as the bills' total; and that one bill's total is said as itself, never "Your 1
bill come to". How: the route list, _bill_ask and bills_said with stand-in budgets.
"""

from types import SimpleNamespace

from core import assistant_turn, bills_said


def _budget(*bills):
    """A context whose budget holds these bills."""
    return SimpleNamespace(budget=SimpleNamespace(all_bills=lambda: list(bills)))


def test_a_bill_he_doesnt_have_is_said_so():
    context = _budget()
    said = assistant_turn._bill_ask(context, "when is the internet bill due")
    assert said.startswith("I don't have an internet bill in your records.")
    assert assistant_turn._bill_ask(context, "what's my biggest bill") is None
    assert assistant_turn._bill_ask(context, "how much is the internet bill") is None  # the other bill routes


def test_the_months_bills_asked_are_their_total():
    for said in ("how much are my bills this month", "what's my total for bills this month"):
        assert any(n == "bills_said" and p.search(said) for n, p, *_ in assistant_turn._OWN_TOOLS), said
        assert bills_said._BILLS_TOTAL.search(said), said
    one = SimpleNamespace(name="Quill Power", amount=120.0, recurrence="monthly")
    assert bills_said.monthly_total(_budget(one)) == "Your one bill is Quill Power, about $120.00 a month."
    two = SimpleNamespace(name="Quill Water", amount=40.0, recurrence="monthly")
    assert bills_said.monthly_total(_budget(one, two)).startswith("Your 2 bills come to about $160.00 a month")
