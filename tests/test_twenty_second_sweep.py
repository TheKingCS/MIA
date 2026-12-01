"""
tests.test_twenty_second_sweep
================================

A sweep of everyday homestead, money and food questions (2026-12-01) that went to the model, now in code: what he made
from one thing ("selling eggs this year", core/money_periods.made), a year's food storage and his days of food
(core/preparedness), what a dairy goat or a family cow gives and meat chickens' cost (core/livestock_sums), how long
compost takes and making his own fertilizer (core/garden_facts), the fall garden from his first frost
(core/planting_now.say_fall) and how big a cistern (core/water_budget.cistern_size). Placeholder figures only.
"""

from __future__ import annotations

from datetime import date
from types import SimpleNamespace as E

from core import assistant_turn, garden_facts, livestock_sums, money_periods, planting_now, preparedness, water_budget


def _route(words):
    """The first own-tool route his words take, or None."""
    return next((name for name, pattern, _ in assistant_turn._OWN_TOOLS if pattern.search(words)), None)


def test_each_question_reaches_its_answer():
    for words, name in (("how much did I make selling eggs this year?", "money_made"),
                        ("how much money did I make from firewood last month?", "money_made"),
                        ("how much food do I need to store for a year?", "food_for_a_year"),
                        ("how much food do I need to store for a year for a family of 4?", "food_for_a_year"),
                        ("how many days of food do I have?", "how_prepared"),
                        ("how much food do we have stored?", "how_prepared"),
                        ("how much milk does a goat give?", "livestock_yield"),
                        ("how much wool does a sheep give?", "livestock_yield"),
                        ("how much does it cost to raise chickens for meat?", "broiler_cost"),
                        ("how much would it cost to raise 50 freedom rangers?", "broiler_cost"),
                        ("how long does compost take?", "compost_time"),
                        ("how do I make my own fertilizer?", "fertilizer_homemade"),
                        ("how big should my cistern be?", "cistern_size"),
                        ("how big a water tank do I need?", "cistern_size")):
        assert _route(words) == name, words
    for words in ("how much milk do I have?", "how much food do I need for the week?", "how much compost do I need?",
                  "how big should my propane tank be?", "how much did I make from it?"):
        assert _route(words) not in ("livestock_yield", "food_for_a_year", "compost_time", "cistern_size",
                                     "money_made"), words
    assert planting_now and assistant_turn._PLANT_FALL.match("what should I plant in the fall?")
    assert not assistant_turn._PLANT_FALL.match("what should I plant this spring?")


def _income(amount, category, description, on):
    """One household income line."""
    return E(amount=amount, category=category, description=description, date=on, entity_id="")


def test_what_he_made_from_one_thing_is_its_lines_and_sales_only():
    budget = E(all_income=lambda: [_income(15, "Other", "Egg sales: 1.25 dozen", "2026-06-02"),
                                   _income(1200, "Salary", "", "2026-06-15")])
    ledger = E(all_revenue=lambda: [E(amount=40, description="Sold Farm-fresh eggs", date="2026-08-01"),
                                    E(amount=60, description="Sold Cutting board", date="2026-08-01")],
               total_revenue=lambda s, e: 100)
    context = E(budget=budget, ledger=ledger)
    today = date(2026, 12, 1)
    said = money_periods.made(context, "how much did I make selling eggs this year?", today=today)
    assert said.startswith("From eggs this year: $55.00 (Farm-fresh eggs $40.00, Egg sales $15.00).")
    none = money_periods.made(context, "how much did I make selling firewood this year?", today=today)
    assert none.startswith("Nothing logged this year says firewood. All you took in this year: $1,315.00")
    assert money_periods.from_thing("how much did I make from my job this year?") == ""
    assert money_periods.made(context, "how much did I make this year?", today=today).startswith("You took in $1,315.00")


def test_a_year_of_food_is_counted_for_the_people_said():
    said = preparedness.year_supply(E(kitchen=None, config=None), "for a family of 4")
    assert said.startswith("A year's basic storage for 4 people: about 1,600 lb of grains")
    assert "No staples logged by weight yet" in said


def test_what_animals_give_and_meat_chickens_cost():
    assert livestock_sums.yield_of(None, "how much milk does a goat give?").startswith(
        "A goat gives about 0.75 to 1.5 gallons of milk a day at the peak")
    assert "2 goats give about 1.5 to 3 gallons" in livestock_sums.yield_of(None, "how much milk will 2 goats give?")
    assert livestock_sums.yield_of(None, "how much wool does a sheep give?").startswith(
        "A sheep gives about 5 to 10 lb of wool a year")
    assert livestock_sums.yield_of(None, "how much milk does a pig give?").startswith("Which animal")
    said = livestock_sums.broiler_cost(None, "how much would it cost to raise 50 freedom rangers?")
    assert said.startswith("A Freedom Ranger raised to about 11 weeks") and "For 50: about $500 to $1,200" in said


def test_compost_and_fertilizer_are_the_rules_of_thumb():
    assert "done in 1 to 3 months" in garden_facts.compost_time(None)
    assert "soil test first" in garden_facts.fertilizer_homemade(None)


def test_the_fall_garden_is_counted_back_from_his_first_frost():
    context = E(config=E(get=lambda key, default=None: "10-15" if key == "garden.first_frost" else default))
    summer = planting_now.say_fall(context, date(2026, 7, 1))
    assert summer.startswith("For this fall, counted back from your first frost")
    assert "Carrots sow by Jul 23" in summer and "Tomatoes" not in summer
    assert planting_now.say_fall(context, date(2026, 12, 1)).startswith(
        "For next year's fall (your first frost about Oct 15)")
    asked = planting_now.say_fall(E(config=E(get=lambda key, default=None: default)), date(2026, 7, 1))
    assert asked.startswith("For a fall garden I count back from your first fall frost")


def test_a_cistern_holds_the_dry_spell_s_use(monkeypatch):
    monkeypatch.setattr(water_budget, "uses", lambda context: [{"use": "the house", "gal_day": 80.0},
                                                               {"use": "the garden", "gal_day": 20.0}])
    monkeypatch.setattr(water_budget, "stored", lambda context: [])
    said = water_budget.cistern_size(None, "how big should my cistern be?")
    assert said.startswith("For a month with no rain: the garden, orchard and animals use about 20 gallons a day, so "
                           "about 600 gallons (a 1,100 gallon tank); with the house on it too (100 gallons a day), "
                           "about 3,000 gallons (a 3,000 gallon tank).")
    assert "For 60 days" in water_budget.cistern_size(None, "for 60 days")
    assert water_budget._tank_for(45000) == "2 tanks of 30,000 gallons"


def test_the_review_s_cases_stay_fixed():
    """The sweep's review (2026-12-01): a bare follow-up never meat chickens; a thing matched by whole words; "on the
    side" never a thing; "for 1 year" never one person; what he has never what he needs; a Nigerian Dwarf's own milk;
    garlic in its window after the frost."""
    for words in ("is it worth it?", "is it cheaper?", "is it cheaper than buying?"):
        assert _route(words) != "broiler_cost", words
    assert not money_periods.says_thing("eggs").search("Eggplant sales")
    assert not money_periods.says_thing("bees").search("Beef sold")
    assert money_periods.says_thing("tomatoes").search("Tomato sales")
    for words in ("how much did I make on the side this year?", "how much did I make on average this year?",
                  "how much did I make on top of my salary?"):
        assert money_periods.from_thing(words) == "", words
        assert _route(words) != "money_made", words
    assert preparedness._PEOPLE.search("how much food do I need to store for 1 year?") is None
    assert _route("how much food storage do I have?") == "how_prepared"
    assert _route("how many days of food do we have left?") == "how_prepared"
    assert livestock_sums.yield_of(None, "how much milk does a nigerian dwarf goat give?").startswith(
        "A Nigerian Dwarf gives about 0.25 to 0.5 gallons")
    assert livestock_sums.yield_of(None, "how much milk do my goats give?").startswith("Each goat gives")
    context = E(config=E(get=lambda key, default=None: "10-15" if key == "garden.first_frost" else default))
    assert "Garlic goes in now: from your first frost (Oct 15)" in planting_now.say_fall(context, date(2026, 10, 20))
