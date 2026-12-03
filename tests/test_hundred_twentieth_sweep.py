"""
tests.test_hundred_twentieth_sweep
====================================

"How many days until my last frost?" went to the model (a whole-turn sweep, 2026-12-03). Now the garden's numbers
route takes it and core/garden_facts._frost_in says the days (and weeks) to his next last spring or first fall frost,
from the date he gave, or that this spring's has just gone by.
"""

from __future__ import annotations

from datetime import date
from types import SimpleNamespace as E

from core import assistant_turn, garden_facts


def _context(**dates):
    """His frost dates as he gave them."""
    settings = {f"garden.{k}": v for k, v in dates.items()}
    return E(config=E(get=lambda key, default=None: settings.get(key, default)))


def test_days_until_his_frost():
    """The next last frost in December is next spring's; the first frost after this fall's is next year's."""
    context = _context(last_frost="April 20", first_frost="October 15")
    assert garden_facts._frost_in(context, "last", "April 20", date(2026, 12, 3)) == (
        "Your last frost is about April 20, 2027: 138 days from today, about 20 weeks. I work the planting dates "
        "from it.")
    assert garden_facts._frost_in(context, "first", "October 15", date(2026, 12, 3)).startswith(
        "Your first frost is about October 15, 2027: 316 days from today")
    assert garden_facts._frost_in(context, "first", "October 15", date(2026, 10, 10)) == (
        "Your first frost is about October 15, 2026: 5 days from today. I work the planting dates from it.")
    assert garden_facts._frost_in(context, "last", "April 20", date(2026, 5, 1)) == (
        "Your last frost, about April 20, was 11 days ago; the garden's season is on.")


def test_no_frost_date_is_still_the_ask():
    """No date given: how to find it, as before."""
    assert garden_facts.garden_numbers(_context(), "how many days until my last frost?").startswith(
        "I don't have your last frost date yet.")


def test_the_route_takes_it():
    """Each way of asking reaches the garden's numbers."""
    for said in ("how many days until my last frost?", "how long till the first frost",
                 "how many weeks until my last frost"):
        assert "garden_numbers" in [n for n, rx, *rest in assistant_turn._OWN_TOOLS if rx.search(said)], said


def test_an_insulations_r_value():
    """So many inches of a named insulation, or the inches an R takes; walls' rule stays the rule."""
    from core import house_sums

    assert house_sums.house_rule("what's the r value of 6 inches of fiberglass?").startswith(
        "6 inches of fiberglass batts is about R-19 to R-20 (R-3.1 to 3.4 an inch).")
    assert house_sums.house_rule("how many inches of cellulose for r-49?").startswith(
        "R-49 takes about 12.9 to 15.3 inches of blown cellulose")
    assert house_sums.house_rule("what's the r-value of an inch of xps").startswith("1 inch of XPS foam board is about R-5")
    assert house_sums.house_rule("what r value should my walls be?").startswith("Walls: R-13 to R-15")
    assert house_sums.r_value("what's the r value of 6 inches of unobtainium?") is None
    for said in ("what's the r value of 6 inches of fiberglass?", "how many inches of cellulose for r-49?"):
        assert "house_rule" in [n for n, rx, *rest in assistant_turn._OWN_TOOLS if rx.search(said)], said
