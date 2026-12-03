"""
tests.test_seventh_sweep
==========================

A seventh live sweep's misses, answered in code (2026-12-01): this month's customers from his business book
(core/business_book.say_customers), taxes owed reaching tax_set_aside, what one load costs to run
(core/power_picture.say_load_cost, the load named by the most of its words: core/power_picture.load_named), and the
garden's water in gallons (core/more_sums.garden_water); what he puts in the freezer and a business drive, kept
from his words, with the freezer's meat and his business miles read back; and his words reach each.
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
    """The well pump is never the aquaponics pump; the typical chest freezer at 12 hours a day, 0.96 kWh."""
    rows, _mine = power_picture.loads(E())
    assert power_picture.load_named(rows, "how much does it cost to run the well pump")["name"] == "well pump"
    assert power_picture.load_named(rows, "the fridge")["name"] == "refrigerator"
    assert power_picture.load_named(rows, "my toaster") is None
    said = power_picture.say_load_cost(E(), "how much does it cost to run my freezer?")
    assert said.startswith("The chest freezer (80 W for 12 h a day, a typical one's): 0.96 kWh a day, about $4.90 a "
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


def test_the_freezer_and_a_business_drive_said_plainly_are_kept():
    """"Add 12 lb of venison to the freezer" goes to the pantry as Meat in pounds, "drove 34 miles to the Maple duplex
    for the business" to the business-use log in miles; and the freezer's meat is read back."""
    ran = []

    class Actions:
        _actions = {"add_pantry_item": 1, "log_business_use": 1}

        def execute(self, context, name, args):
            ran.append((name, args))
            return "ok"

    context = E(assistant_actions=Actions())
    assistant_turn._kept_said_reply(context, "add 12 lb of venison to the freezer")
    assistant_turn._kept_said_reply(context, "drove 34 miles to the Maple duplex for the business")
    assert ran[0][0] == "add_pantry_item" and ran[0][1]["category"] == "Meat" and ran[0][1]["unit"] == "lb"
    assert ran[1] == ("log_business_use", {"miles": 34.0, "for_whom": "the Maple duplex", "tool": "",
                                           "purpose": "business"})
    from core import kitchen_manager

    kitchen = E(all_pantry_items=lambda: [E(name="venison", quantity=12.0, unit="lb", category="Meat", notes=""),
                                          E(name="peas", quantity=2.0, unit="bags", category="Frozen", notes="")])
    said = kitchen_manager.say_freezer(E(kitchen=kitchen, inventory=None), "how much meat do I have in the freezer")
    assert said.startswith("In the freezer, meat: 12 lb venison. That's 12 lb by weight")


def test_business_miles_and_the_freezer_are_reached():
    def first(words):
        """The first code route these words reach."""
        return next((n for n, p, _w in assistant_turn._OWN_TOOLS if p.search(words)), None)

    assert first("how many miles did I drive for the business?") == "business_miles"
    assert first("how much meat do I have in the freezer?") == "whats_in_the_freezer"
    assert first("what's in the freezer?") == "whats_in_the_freezer"


def test_the_freezer_reviews_fixes():
    """The review (2026-12-01): "lbs" is a unit, never part of the name; "add" adds to what's there; broth and sauce
    aren't meat, hamburger and shrimp are; ounces count toward the pounds; "for work" is never logged as business."""
    found = assistant_turn._FREEZER_ADD.match("add 3 lbs of venison to the freezer")
    assert (found.group("u"), found.group("n")) == ("lbs", "venison")
    ran = []

    class Actions:
        _actions = {"add_pantry_item": 1}

        def execute(self, context, name, args):
            ran.append(args)
            return "ok"

    kitchen = E(all_pantry_items=lambda: [E(name="venison", quantity=10.0, unit="lb", category="Meat", notes="")])
    assistant_turn._kept_said_reply(E(assistant_actions=Actions(), kitchen=kitchen), "add 12 lb of venison to the freezer")
    assert ran[0]["quantity"] == 22.0
    from core import kitchen_manager

    assert not kitchen_manager.is_meat("chicken broth") and kitchen_manager.is_meat("hamburger")
    assert kitchen_manager.pounds_of(16, "oz") == 1.0
    assert assistant_turn._BUSINESS_DRIVE.match("I drove 20 miles for work") is None
