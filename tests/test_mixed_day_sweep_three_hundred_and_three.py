"""
tests/test_mixed_day_sweep_three_hundred_and_three.py — mixed day sweep 303, money.

What it is: the fixes from putting everyday money sentences through whole turns. What it does: checks that "how
much is my paycheck" and "how much do I get paid" reach get_paycheck_plan, and that "can I afford a 500 dollar
purchase" (no "$") is read as a one-time cost of 500 while a monthly cost ("50 bucks a month") stays the model's.
How: the route list and _AFFORD_ONCE directly.
"""

from core import assistant_turn


def _reaches(name, said):
    """Whether one of a tool's route patterns matches the sentence."""
    return any(n == name and p.search(said) for n, p, *_ in assistant_turn._OWN_TOOLS)


def test_paycheck_amount_questions_reach_the_paycheck_plan():
    for said in ("how much is my paycheck", "how much is my next paycheck?", "how much do I get paid"):
        assert _reaches("get_paycheck_plan", said), said
    assert not _reaches("get_paycheck_plan", "how much do I get paid for overtime")


def test_affording_a_cost_said_in_dollars_is_read():
    for said, amount in (("can I afford a 500 dollar purchase", "500"), ("can I afford a 300-dollar chainsaw", "300"),
                         ("can I afford a $40 dinner", "40"), ("can we afford 1,200 bucks", "1,200")):
        found = assistant_turn._AFFORD_ONCE.match(said)
        assert found and (found.group("amount") or found.group("amount2")) == amount, said
    for said in ("can I afford 50 bucks a month for netflix", "can I afford a 400 dollar car payment"):
        assert not assistant_turn._AFFORD_ONCE.match(said), said
