"""
tests/test_mixed_day_sweep_three_hundred_and_seventeen.py — mixed day sweep 317, the truck (and payoff months).

What it is: the fixes from putting a vehicle's everyday sentences through whole turns, and from sweep 316's left
items. What it does: checks that a payoff month is said as "September 2030", never "2030-09", in a debt's answer, and
that "when is the truck registration due" finds the truck's "Renew Tags" upkeep task (tags, plates and registration
are one renewal) while insurance still doesn't. How: core/debt_math and core/renewal_said with stand-ins.
"""

from datetime import date
from types import SimpleNamespace

from core import debt_math, renewal_said


def test_a_payoff_month_is_said_in_words():
    assert debt_math.month_said("2030-09") == "September 2030"
    assert debt_math.month_said("") == "" and debt_math.month_said("soon") == "soon"
    loan = SimpleNamespace(name="Quilltruck Loan", balance=18250.0, interest_rate=6.9, minimum_payment=455.0,
                           debt_id="q1", promo_rate=None, promo_end=None)
    context = SimpleNamespace(budget=SimpleNamespace(debt_payoff_priority=lambda: [SimpleNamespace(debt=loan)]))
    said = debt_math.say_one_paid_off(context, "the quilltruck loan", today=date(2026, 12, 22), extra=100)
    assert said.startswith("Quilltruck Loan: paid off in ") and not any(c + "-" in said for c in "0123")
    assert "2030" in said and "With $100.00 more a month: paid off in " in said


def test_the_registration_is_the_trucks_renew_tags_task():
    assert renewal_said._names_kind("Renew Tags", "registration")
    assert renewal_said._names_kind("Truck registration due", "tag")
    assert not renewal_said._names_kind("Renew Tags", "insurance")
