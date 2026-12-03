"""
tests.test_hundred_forty_eighth_sweep
=======================================

Saving for something he'd buy, through a whole turn (a sweep, 2026-12-03): "how much do I need to save each month to
buy a tractor?" went to the model. Now it's core/buying_prices.save_monthly: the thing's usual price spread over the
months until the day he names (a month, a season next year, so many months; a year when none), said as her price
table is, so "save up for that" reads it. What he usually spends on a category is tests/test_hundred_forty_seventh_
sweep.py's.
"""

from __future__ import annotations

from datetime import date
from types import SimpleNamespace as E

from core import assistant_turn, buying_prices


def test_a_month_to_save_for_it():
    """The usual price over the months to the day he names, a year when none; nothing priced here, the model's."""
    said = buying_prices.save_monthly(E(), "how much do I need to save each month to buy a tractor?", date(2026, 12, 3))
    assert said.startswith("For a tractor: a new subcompact (about 20 to 25 hp) $15,000 to $25,000. To have it in a "
                           "year: about $1,250 to $2,083 a month.")
    june = buying_prices.save_monthly(E(), "how much should I save for a chainsaw by June?", date(2026, 12, 3))
    assert "To have it by June (6 months): about $33 to $58 a month." in june
    assert buying_prices.save_monthly(E(), "how much do I need to save for retirement?") is None
    assert buying_prices.save_monthly(E(), "how much does a tractor cost?") is None


def test_the_route():
    """Its words reach buying_price, whose gate is buying_prices.say."""
    found = assistant_turn._own_tool_for(E(assistant_actions=None), "how much do I need to save each month to buy a tractor?")
    assert found and found[0] == "buying_price"
