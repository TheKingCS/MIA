"""
tests.test_third_sweep
========================

A third live sweep's misses, answered in code (2026-12-01): meat rabbits and meat chickens for a household
(core/homestead_sums.meat_animals; the model had said "2-3 rabbits" for a family of four), the water to store reached
in code, what to make and sell from his printer (core/print_sell.py), cutting the electric bill from his loads
(core/utility_bills.cut), what the homestead cost this year (core/homestead_costs.say_spent) and what to preserve
(core/food_plan.say_preserve); and each one's words reach it.
"""

from __future__ import annotations

from datetime import date
from types import SimpleNamespace as E

from core import assistant_turn, food_plan, homestead_costs, homestead_sums, power_picture, print_sell, utility_bills


def _first(words):
    """The first code route these words reach."""
    return next((n for n, p, _w in assistant_turn._OWN_TOOLS if p.search(words)), None)


def test_his_words_reach_each_answer_in_code():
    assert _first("how many rabbits for meat for a family of 4?") == "meat_animals"
    assert _first("how many meat chickens do I need for my family?") == "meat_animals"
    assert _first("how much water should I store?") == "water_to_store"
    assert _first("what can I make and sell from my 3d printer?") == "print_to_sell"
    assert _first("how can I cut my electric bill?") == "cut_electric_bill"
    assert _first("what did I spend on the homestead this year?") == "homestead_spent"
    assert _first("what should I preserve this fall?") == "what_to_preserve"
    for words in ("how many rabbits do I have", "how much water should I store if the well fails and the tank is low"):
        assert _first(words) is None, words
    # the hens for a number of eggs is code now (the eighteenth sweep: the model had said 0.4 hens for 10 dozen a
    # week), never the meat birds' answer
    assert _first("how many chickens do I need for a dozen eggs a week?") == "hens_for_eggs"


def test_a_family_of_four_eating_rabbit_weekly_takes_three_does(monkeypatch):
    monkeypatch.setattr(homestead_sums, "_setting", lambda c, k, d: d)
    said = homestead_sums.meat_animals(E(), "how many rabbits for meat for a family of 4?")
    assert said.startswith("For 4 people eating rabbit once a week: about 52 fryers a year, 130 lb dressed")
    assert "That takes 3 does and 1 buck" in said


def test_meat_chickens_twice_a_week_come_in_batches_with_the_freezer_room(monkeypatch):
    monkeypatch.setattr(homestead_sums, "_setting", lambda c, k, d: d)
    said = homestead_sums.meat_animals(E(), "how many meat chickens for a family of 4, twice a week")
    assert said.startswith("For 4 people eating chicken twice a week: about 104 meat birds a year")
    assert "3 batches of about 35, a few weeks apart from spring to fall" in said and "about 19 cubic feet" in said


def test_printer_parts_to_sell_cheapest_plastic_first():
    rows = print_sell.catalog_rows()
    assert rows and [r["plastic"] for r in rows] == sorted(r["plastic"] for r in rows)
    assert print_sell.say(E()).startswith("Parts I can make that homesteaders buy")


def test_cutting_the_bill_prices_his_loads_and_never_an_hour_off_one_always_on(monkeypatch):
    monkeypatch.setattr(power_picture, "loads", lambda c: ([
        {"name": "chest freezer", "watts": 100.0, "hours": 24.0, "kwh_day": 2.4},
        {"name": "well pump", "watts": 1000.0, "hours": 1.0, "kwh_day": 1.0}], True))
    said = utility_bills.cut(E())
    assert "chest freezer about $12.24 a month;" in said  # 2.4 kWh x 30 x $0.17, always on: no hour line
    assert "well pump about $5.10 a month (an hour a day less saves $5.10)" in said
    assert "well pump: fix any leak" in said and "chest freezer: check the door seal" in said


def test_the_homesteads_spending_is_its_categories_and_the_flock_books_feed_beyond_moneys():
    rows = [E(amount=120.0, category="Building Materials", date="2026-03-02", project_id="", asset_id=""),
            E(amount=60.0, category="Groceries", date="2026-03-02", project_id="", asset_id="")]
    flock = E(entries=[E(kind="feed", cost=30.0, date="2026-04-01")])
    got = homestead_costs.spent(E(budget=E(all_expenses=lambda: rows), flock=flock, projects=None), date(2026, 12, 1))
    assert got["total"] == 150.0 and got["feed_book"] == 30.0
    rows.append(E(amount=25.0, category="Animals & Feed", date="2026-04-01", project_id="", asset_id=""))
    got = homestead_costs.spent(E(budget=E(all_expenses=lambda: rows), flock=flock, projects=None), date(2026, 12, 1))
    assert got["total"] == 150.0 and got["feed_book"] == 5.0  # the same feed in both books, counted once


def test_what_to_preserve_is_the_food_plans_put_by_share():
    said = food_plan.say_preserve(E(), "what should I preserve for 4 people")
    assert said.startswith("To put by a year's worth for 4 people: tomatoes 80 quarts canned")


def test_the_reviews_sentences_stay_with_the_model_or_their_own_answer():
    """The review (2026-12-01): eggs, past counts, a tank's water, savings and plain printing aren't these answers."""
    for words in ("how many chickens do I need for eggs for a family of 4?", "how many chickens died this year",
                  "how many rabbits does my neighbor have for meat", "how much water should I store for my chickens",
                  "how much water do we keep in the rain barrels", "how much should I put away",
                  "what can I make with my 3d printer", "what can I print on my printer"):
        assert _first(words) is None, words
    assert _first("what 3d prints sell well?") == "print_to_sell"
    assert _first("how can I save money on my electric bill?") == "cut_electric_bill"
    assert _first("what did I spend on the farm last year?") == "homestead_spent"
    assert _first("what should I put away for the winter?") == "what_to_preserve"


def test_one_person_eats_a_quarter_of_a_fryer_a_meal(monkeypatch):
    monkeypatch.setattr(homestead_sums, "_setting", lambda c, k, d: d)
    assert homestead_sums.meat_animals(E(), "how many rabbits for meat for 1 person").startswith(
        "For 1 person eating rabbit once a week: about 13 fryers a year")


def test_a_water_heater_gets_its_own_fix_and_a_part_months_meter_isnt_a_rate(monkeypatch):
    monkeypatch.setattr(power_picture, "loads", lambda c: ([
        {"name": "water heater", "watts": 4500.0, "hours": 3.0, "kwh_day": 13.5}], True))
    bills = [E(amount=182.0, description="electric bill", payee="", category="Utilities", notes="", date="2026-11-05")]
    monkeypatch.setattr(utility_bills, "kwh_used", lambda c, m: 5.0)  # a part month: $36 a kWh
    said = utility_bills.cut(E(budget=E(all_expenses=lambda: bills)))
    assert "water heater: set it to 120" in said and "$0.17 a kWh (a typical rate" in said
    assert said.startswith("Your electric bill was $182.00 last month.")


def test_last_months_homestead_spending_is_last_month_only():
    rows = [E(amount=40.0, category="Animals & Feed", date="2026-11-10", project_id="", asset_id=""),
            E(amount=99.0, category="Animals & Feed", date="2026-10-10", project_id="", asset_id=""),
            E(amount=50.0, category="Groceries", date="2026-11-10", project_id="p1", asset_id="")]
    got = homestead_costs.spent(E(budget=E(all_expenses=lambda: rows)), date(2026, 12, 1), "last month")
    assert got["total"] == 40.0 and got["when"] == "last month"  # tagged groceries are never the homestead's
