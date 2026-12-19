"""A two-hundred-and-third mixed day (2026-12-19): a morning of household money.

What it is: sweep 203 found "I paid $200 on the credit card" only noted (core/did_it), so the card's balance stayed
where it was and "how much do I owe on the credit card" said the old figure.
What it does: checks a payment said on one of his debts, by a word of its name or its kind, is recorded on that
debt, and that money paid "on the floor" or on a debt he doesn't have never is. How: `_told_reply` on a context
whose tools only record, with two debts made here.
"""

from types import SimpleNamespace

from core import assistant_turn as turn


def _recorder():
    """A context with a card and a truck loan whose tools only record what they'd run."""
    ran = []
    debts = [SimpleNamespace(name="Chase Freedom", debt_type="Credit Card"),
             SimpleNamespace(name="Truck Loan", debt_type="Auto Loan")]
    actions = SimpleNamespace(execute=lambda c, n, a: ran.append((n, a)) or "ok",
                              _actions={"record_debt_payment": 1}, has=lambda n: True)
    return ran, SimpleNamespace(assistant_actions=actions, budget=SimpleNamespace(all_debts=lambda: debts,
                                                                                  all_bills=lambda: []))


def test_a_payment_on_one_of_his_debts_is_recorded():
    ran, context = _recorder()
    assert turn._told_reply(context, "I paid $200 on the credit card") == "ok"
    assert ran[-1] == ("record_debt_payment", {"debt_name": "Chase Freedom", "amount": 200.0})
    turn._told_reply(context, "put $455 toward the truck loan")
    assert ran[-1] == ("record_debt_payment", {"debt_name": "Truck Loan", "amount": 455.0})


def test_what_isn_t_one_of_his_debts_is_left_alone():
    assert turn._PAID_ON_DEBT.match("I paid $20 on the floor")
    from core.debt_math import debt_named

    debts = [SimpleNamespace(name="Chase Freedom", debt_type="Credit Card")]
    assert debt_named(debts, "floor") is None and debt_named(debts, "student loan") is None
    assert not turn._PAID_ON_DEBT.match("I paid $20 for lunch")
