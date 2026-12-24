"""
tests/test_mixed_day_sweep_three_hundred_and_eighty_two.py — mixed day sweep 382, a maker's year-end books.

What it is: the fixes from putting year-end business questions through whole turns. What it does: checks that receipts
to keep, mileage and hobby-or-business reach core/money_rules answers no route reached, that shop tools reach the tools
answer (they got deducting the shop itself), and that taxes on Etsy sales, an invoice and when taxes are due reach new
BOOKS rows (each went to the model; taxes due got "Compliance isn't kept"). The US answers are said only in the US.
How: the route list and money_rules.money_rule with a US or other country.
"""

from types import SimpleNamespace

from core import assistant_turn, money_rules


def _routes(said: str) -> list:
    """The tools whose routes take these words."""
    return [n for n, p, *_ in assistant_turn._OWN_TOOLS if p.search(said)]


def _in(country: str, monkeypatch):
    """A context whose country is this one."""
    monkeypatch.setattr("core.region.country_of", lambda context: country)
    return SimpleNamespace()


def test_the_year_end_books_reach_their_rows(monkeypatch):
    us = _in("US", monkeypatch)
    for said, start in (("what receipts do I need to keep for taxes", "Business records (US)"),
                        ("can I deduct my shop tools", "Deducting tools (US)"),
                        ("do I need to file taxes on my etsy sales", "In the US: income from selling"),
                        ("how do I track mileage for the business", "Tracking mileage"),
                        ("what's the difference between a hobby and a business", "Hobby or business (US)"),
                        ("how do I make an invoice", "An invoice:"),
                        ("when are taxes due", "Taxes are due April 15")):
        assert "money_rule" in _routes(said), said
        assert money_rules.money_rule(us, said).startswith(start), said


def test_the_us_tax_dates_are_said_only_in_the_us(monkeypatch):
    elsewhere = _in("GB", monkeypatch)
    assert "April 15" not in money_rules.money_rule(elsewhere, "when are taxes due")
    assert not money_rules.money_rule(elsewhere, "can I deduct my shop tools").startswith("Deducting tools (US)")
