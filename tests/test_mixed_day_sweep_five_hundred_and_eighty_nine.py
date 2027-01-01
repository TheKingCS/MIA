"""
tests/test_mixed_day_sweep_five_hundred_and_eighty_nine.py — mixed day sweep 589, money.

What it is: the fix from putting a day of money questions through whole turns. What it does: checks that leasing or
buying a car reaches core/money_rules' older buy-or-lease row (now said of any vehicle, not only a truck) and that
cash, debit or a credit card gets its new row, both through a new money_rule route. How: the route list and money_rule.
"""

from core import assistant_turn, money_rules


def _routes(said: str) -> list:
    """The tools whose routes take these words."""
    return [n for n, p, *_ in assistant_turn._OWN_TOOLS if p.search(said)]


def test_leasing_a_car_and_cash_or_card_get_the_money_rows():
    for said, start in (("should I lease or buy a car", "Buying or leasing a vehicle"),
                        ("should I lease or buy a truck", "Buying or leasing a vehicle"),
                        ("is it better to pay cash or use a credit card", "Cash or a credit card"),
                        ("should I pay cash or credit", "Cash or a credit card"),
                        ("which is better debit or credit", "Cash or a credit card")):
        assert "money_rule" in _routes(said), said
        assert money_rules.money_rule(None, said).startswith(start), said
