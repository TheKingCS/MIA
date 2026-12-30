"""
tests.test_fuel_log
=====================

Fill-ups and gas mileage (core/fuel_log.py; a sweep, 2026-12-01: "what's my gas mileage?" went to the model with
nothing to read): a fill-up said once keeps the gallons on the vehicle's Fuel meter, the odometer on its mileage
upkeep, and the money as a Transportation expense tagged to it; the mileage is each tank's miles over the gallons
that refilled it. Placeholder figures only.
"""

from __future__ import annotations

from datetime import date
from types import SimpleNamespace as E

from core import assistant_turn, fuel_log


class _Upkeep:
    """A stand-in Maintenance with one truck, its oil change in miles, and readings kept in memory."""

    def __init__(self):
        """One truck and its oil change."""
        self.truck = E(asset_id="t1", name="Truck", category="Vehicle")
        self.oil = E(task_id="o1", title="Oil Change", is_meter_task=True, meter_unit="miles")
        self.readings, self.task_readings = [], []

    def all_assets(self):
        """His assets."""
        return [self.truck]

    def tasks_for_asset(self, asset_id):
        """The truck's tasks."""
        return [self.oil]

    def log_asset_reading(self, asset_id, meter, value, unit="", note=""):
        """Keeps an asset meter reading."""
        self.readings.append(E(meter=meter, value=value, note=note, timestamp=f"2026-12-0{len(self.readings) + 1}"))

    def asset_readings(self, asset_id, meter):
        """An asset meter's readings."""
        return [r for r in self.readings if r.meter == meter]

    def log_reading(self, task_id, value, unit="", note="", share=True):
        """Keeps a task's meter reading."""
        self.task_readings.append((task_id, value))


def test_a_fill_up_is_read_as_said_and_never_water_or_the_generator():
    assert fuel_log.parse("filled up the truck with 15 gallons for $52 at 52,300 miles") == \
        {"gallons": 15.0, "cost": 52.0, "miles": 52300.0}
    assert fuel_log.parse("got 15 gallons of gas for $4 a gallon at 120k") == {"gallons": 15.0, "cost": 60.0,
                                                                                "miles": 120000.0}
    for words in ("put 5 gallons of water in the tank", "I bought 3 gallons of paint",
                  "how many gallons does the truck hold?", "got 50 gallons of rain", "got 5 gallons of honey for $200",
                  "got a 5 gallon gas can for $25", "I put 10 gallons in the boat",
                  "filled up the truck with 15 gallons and spent $10 on snacks"):
        assert fuel_log.parse(words) is None, words
    # never a street number or a trip's miles as the odometer; 52.3k is
    assert fuel_log.parse("filled up the truck with 15 gallons at 1200 Main St")["miles"] is None
    assert fuel_log.parse("filled up with 15 gallons for $52 at 300 miles since last fill")["miles"] is None
    assert fuel_log.parse("filled up at 52.3k with 15 gallons")["miles"] == 52300.0


def test_two_fill_ups_keep_the_miles_the_money_and_the_mileage():
    upkeep, spent = _Upkeep(), []
    budget = E(add_expense=lambda **kw: spent.append(kw))
    context = E(maintenance=upkeep, budget=budget)
    first = fuel_log.log_fill(context, "filled up the truck with 15 gallons for $52 at 52,300 miles")
    assert first == "Logged 15 gallons for the Truck, at 52,300 miles, $52.00 as Transportation."
    second = fuel_log.log_fill(context, "I filled up with 14 gallons for $49 at 52,650 miles")
    assert second.endswith("That tank went 350 miles: 25.0 mpg.")
    assert upkeep.task_readings == [("o1", 52300.0), ("o1", 52650.0)]  # the oil change reads the odometer
    assert [s["asset_id"] for s in spent] == ["t1", "t1"] and spent[0]["category"] == "Transportation"
    said = fuel_log.say_mpg(context, today=date(2026, 12, 9))
    assert said == ("The Truck: 25.0 mpg on the last tank, 25.0 averaged over the last 1, about $0.14 a mile in gas; "
                    "$101.00 on gas this month.")


def test_the_routes_take_the_mileage_question_and_leave_the_odometer_s():
    route = lambda words: next((n for n, p, _ in assistant_turn._OWN_TOOLS if p.search(words)), None)  # noqa: E731
    for words in ("what's my gas mileage?", "how many miles per gallon am I getting?", "what mpg is the truck getting?"):
        assert route(words) == "gas_mileage", words
    assert route("what's the mileage on the truck?") != "gas_mileage"


def test_a_tank_counts_every_gallon_since_the_last_odometer_in_odometer_order():
    rows = [{"on": "1", "gallons": 15, "miles": 52300, "cost": 50, "at": "1"},
            {"on": "2", "gallons": 10, "miles": None, "cost": 30, "at": "2"},
            {"on": "3", "gallons": 12, "miles": 52900, "cost": 40, "at": "3"}]
    assert round(fuel_log.tanks(rows)[0]["mpg"], 1) == 27.3  # 600 miles on 22 gallons, never 50 mpg
    late = [{"on": "1", "gallons": 15, "miles": 52300, "cost": None, "at": "1"},
            {"on": "2", "gallons": 14, "miles": 52650, "cost": None, "at": "2"},
            {"on": "3", "gallons": 10, "miles": 52500, "cost": None, "at": "3"}]
    assert [t["mpg"] for t in fuel_log.tanks(late)] == [25.0]


def test_the_vehicle_said_best_and_an_odometer_that_would_break_the_oil_change_never_kept():
    car = lambda name: E(asset_id=name, name=name, category="Vehicle")  # noqa: E731
    two = E(maintenance=E(all_assets=lambda: [car("Car"), car("Truck"), car("Truck Bed Cover")]))
    assert fuel_log.vehicle_named(two, "filled up the truck with 15 gal carefully")[0].name == "Truck"
    reds = E(maintenance=E(all_assets=lambda: [car("Red Truck"), car("Blue Truck")]))
    assert fuel_log.vehicle_named(reds, "filled up the red truck")[0].name == "Red Truck"
    assert fuel_log.vehicle_named(reds, "filled up the truck")[1].startswith("Which one")
    upkeep, spent = _Upkeep(), []
    context = E(maintenance=upkeep, budget=E(add_expense=lambda **kw: spent.append(kw)))
    fuel_log.log_fill(context, "filled up the truck with 15 gallons for $52 at 52,300 miles", today=date(2026, 12, 1))
    said = fuel_log.log_fill(context, "filled up the truck with 14 gallons at 5,230 miles", today=date(2026, 12, 2))
    assert "I didn't keep 5,230 miles: the last odometer I have is 52,300" in said
    assert upkeep.task_readings == [("o1", 52300.0)]
    again = fuel_log.log_fill(context, "filled up the truck with 14 gallons at 5,230 miles", today=date(2026, 12, 2))
    assert again == "That fill-up is already logged for the Truck today."
