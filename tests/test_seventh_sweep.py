"""
tests.test_seventh_sweep
==========================

A seventh live sweep's misses, answered in code (2026-12-01): this month's customers from his business book
(core/business_book.say_customers), taxes owed reaching tax_set_aside, what one load costs to run
(core/power_picture.say_load_cost, the load named by the most of its words: core/power_picture.load_named), and the
garden's water in gallons (core/more_sums.garden_water); and his words reach each.
"""

from __future__ import annotations

from datetime import date
from types import SimpleNamespace as E

from core import assistant_turn, business_book, more_sums, power_picture


def test_this_months_customers_and_the_new_ones():
    orders = [E(customer_id="a", created_at="2026-10-03"), E(customer_id="a", created_at="2026-11-04"),
              E(customer_id="b", created_at="2026-11-09"), E(customer_id="b", created_at="2026-11-20")]
    book = E(orders=orders, get_customer=lambda cid: E(name={"a": "Ann", "b": "Bo"}[cid]))
    got = business_book.customers_in(E(business=book), date(2026, 11, 30))
    assert got == {"orders": 3, "customers": 2, "new": 1, "names": got["names"], "month": "2026-11"}
    assert sorted(got["names"]) == ["Ann", "Bo"]


def test_the_well_pump_is_never_the_aquaponics_pump():
    rows, _mine = power_picture.loads(E())
    assert power_picture.load_named(rows, "how much does it cost to run the well pump")["name"] == "well pump"
    assert power_picture.load_named(rows, "the fridge")["name"] == "refrigerator"
    assert power_picture.load_named(rows, "my toaster") is None
    said = power_picture.say_load_cost(E(), "how much does it cost to run my freezer?")
    assert said.startswith("The chest freezer (80 W for 24 h a day, a typical one's): 1.92 kWh a day, about $9.79 a "
                           "month")


def test_a_20_by_30_garden_takes_about_374_gallons_a_week():
    assert more_sums.garden_water(E(), "a 20 by 30 garden").startswith(
        "For those 600 square feet, an inch a week is about 374 gallons a week, 53 a day")


def test_his_words_reach_each():
    def first(words):
        """The first code route these words reach."""
        return next((n for n, p, _w in assistant_turn._OWN_TOOLS if p.search(words)), None)

    for words, name in (("how many customers did I have this month?", "customers_this_month"),
                        ("how much do I owe in taxes this quarter?", "tax_set_aside"),
                        ("how much does it cost to run my freezer?", "load_cost"),
                        ("how much water does my garden need?", "garden_water")):
        assert first(words) == name, words


def test_the_reviews_fixes():
    """The review (2026-12-01): a load is named by its own word (never an air conditioner as the air pump, a water
    heater as the water pump, a pool pump as the well pump), "cost to run my car" is never a load's, two loads named are
    both sized, beds are counted, and a cancelled order never counts."""
    rows, _mine = power_picture.loads(E())
    for words in ("my air conditioner", "the water heater", "the pool pump", "my car"):
        assert power_picture.load_named(rows, words) is None, words
    assert assistant_turn._own_tool_for(E(assistant_actions=None), "how much does it cost to run my car") is None
    from core import homestead_estimates

    assert "(well pump, chest freezer)" in homestead_estimates.generator_size(E(), "for my freezer and well pump")
    assert more_sums._bed_area("3 beds 4 by 8") == 96.0 and more_sums._bed_area("20 ft by 30 ft") == 600.0
    book = E(orders=[E(customer_id="a", created_at="2026-11-04", status="Cancelled", notes="")],
             get_customer=lambda cid: None)
    assert business_book.customers_in(E(business=book), date(2026, 11, 30))["orders"] == 0
