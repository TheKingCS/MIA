"""
tests.test_twenty_third_sweep
===============================

A sweep (2026-12-01) of questions that went to the model or to a plan that didn't fit, now in code: when his fruit
trees bear from their planting dates (core/orchard.say_bearing), one crop's year put by with its jars on the shelf
(core/food_plan.crop_row), what firewood sells for and what a cord pays an hour (core/wood_sell.firewood_price), the
best laying breeds (core/livestock_sums.best_layers), and whether growing his own food is cheaper than buying it
(core/harvest_log.buy_or_grow). Placeholder figures only.
"""

from __future__ import annotations

from datetime import date
from types import SimpleNamespace as E

from core import assistant_turn, food_plan, harvest_log, livestock_sums, orchard, wood_sell


def _route(words):
    """The first own-tool route his words take, or None."""
    return next((name for name, pattern, _ in assistant_turn._OWN_TOOLS if pattern.search(words)), None)


def test_each_question_reaches_its_answer_and_near_misses_do_not():
    for words, name in (("how long until my apple trees produce?", "fruit_bearing"),
                        ("when will my peach trees start bearing?", "fruit_bearing"),
                        ("how many jars of tomatoes do I need for a year?", "what_to_preserve"),
                        ("how much corn should we freeze for a year?", "what_to_preserve"),
                        ("how much is a cord of firewood worth?", "firewood_price"),
                        ("what's the going rate for a cord of firewood?", "firewood_price"),
                        ("what's the best breed of chicken for eggs?", "best_layers"),
                        ("which breed lays the most eggs?", "best_layers"),
                        ("is it cheaper to buy or grow my own food?", "buy_or_grow"),
                        ("is it cheaper to grow my own vegetables than buy them?", "buy_or_grow")):
        assert _route(words) == name, words
    for words in ("how much money do I need for a year?", "how much hay do I need for the winter?",
                  "how much firewood do I need for winter?", "when will the tree guy come?",
                  "is it cheaper to buy or lease a truck?", "what's the best chicken for meat?"):
        assert _route(words) not in ("what_to_preserve", "firewood_price", "fruit_bearing", "buy_or_grow",
                                     "best_layers"), words


def test_his_trees_bear_from_their_planting_year():
    assets = [E(asset_id="a1", name="Honeycrisp apple tree", category="Garden/Plant", purchase_date="2024-04-10"),
              E(asset_id="a2", name="2 Elberta peaches", category="Garden/Plant", purchase_date="")]
    upkeep = E(all_assets=lambda: assets, get_asset=lambda i: next(a for a in assets if a.asset_id == i))
    context = E(maintenance=upkeep)
    said = orchard.say_bearing(context, "how long until my apple trees produce?", date(2026, 12, 1))
    assert said.startswith("Apple trees bear in about 2 to 7 years from planting")
    assert "Honeycrisp apple tree planted 2024, so any year now, by 2031" in said and "peach" not in said.lower()
    both = orchard.say_bearing(context, "when will my fruit trees produce?", date(2026, 12, 1))
    assert "2 Elberta peaches: no planting date" in both
    assert orchard.say_bearing(context, "how long until my oak trees produce?").startswith(
        "I don't have bearing figures for oak trees")
    # the review: a describing word before "trees" is his trees; a year alone is a planting date
    assert "Honeycrisp apple tree planted 2024" in orchard.say_bearing(context, "when will my new trees produce?",
                                                                     date(2026, 12, 1))
    assets[1].purchase_date = "2025"
    assert "2 Elberta peaches planted 2025, so about 2027 to 2029" in orchard.say_bearing(
        context, "when will my peach trees produce?", date(2026, 12, 1))


def test_one_crop_s_year_is_its_own_row():
    rows = food_plan.preserve(4)
    assert food_plan.crop_row(rows, "how many jars of tomatoes do I need for a year?")["name"] == "tomatoes"
    assert food_plan.crop_row(rows, "how many quarts of green beans should I can?")["name"] == "bush beans"
    assert food_plan.crop_row(rows, "what should I preserve this fall?") is None
    said = food_plan.say_preserve(E(kitchen=None, config=None, profiles=None),
                                  "how many jars of tomatoes do I need for a year?")
    assert said.startswith("For a year's tomatoes for you: about 20 quarts canned")


def test_firewood_s_price_and_his_spare_cords(monkeypatch):
    said = wood_sell.firewood_price(None)
    assert said.startswith("Seasoned hardwood sells for about $250 to $450 a full cord")
    assert "it pays about $18.33 to $54.38 an hour" in said
    monkeypatch.setattr("core.firewood.cords_on_hand", lambda items: (6.0, []))
    monkeypatch.setattr("core.firewood._setting", lambda context, key: 4.0)
    rated = wood_sell.firewood_price(E(inventory=E(all_items=lambda: []),
                                       config=E(get=lambda key, default=None: 30)))
    assert "against your $30.00 an hour" in rated
    assert rated.endswith("Past your 4 cords a winter you have 2 to spare: about $500 to $900 at those prices.")


def test_the_laying_breeds_most_eggs_first():
    said = livestock_sums.best_layers(None)
    assert said.startswith("For eggs: ISA Brown, Golden Comet and other sex-link hybrids: about 280 to 320 brown eggs")
    assert "Australorps or Rhode Island Reds" in said


def test_buy_or_grow_weighs_his_harvest_against_the_garden_s_costs(monkeypatch):
    monkeypatch.setattr(harvest_log, "year", lambda context, today=None: [
        {"crop": "Tomato", "unit": "lb", "amount": 40.0, "times": 6, "cost": 12.0, "value": 120.0,
         "price_from": "Store", "fish": False},
        {"crop": "Kale", "unit": "bunch", "amount": 10.0, "times": 4, "cost": 3.0, "value": None, "price_from": "",
         "fish": False}])
    budget = E(all_expenses=lambda: [E(amount=45.0, description="Garden soil and compost", date="2026-04-01",
                                       entity_id=""),
                                     E(amount=60.0, description="Truck tires", date="2026-05-01", entity_id=""),
                                     E(amount=20.0, description="Bird seed", date="2026-05-01", entity_id="")])
    # each batch's cost once: a tomato batch harvested in two units, a squash that failed, last year's not at all
    lab = E(batches=[E(cost=12.0, planted="2026-04-01", harvests=[{"date": "2026-07-01"}, {"date": "2026-08-01"}]),
                     E(cost=3.0, planted="2026-05-01", harvests=[]),
                     E(cost=50.0, planted="2025-04-01", harvests=[])])
    said = harvest_log.buy_or_grow(E(budget=budget, grow_lab=lab), date(2026, 12, 1))
    assert said.startswith("This year your harvest would cost about $120.00 at store prices you recorded (1 crop), "
                           "against $15.00 in seeds and starts and $45.00 in 1 garden purchase: growing it came out "
                           "about $60.00 ahead")
    assert "Not priced: Kale, so its worth is missing from that and the garden did better than it says." in said
    monkeypatch.setattr(harvest_log, "year", lambda context, today=None: [])
    assert harvest_log.buy_or_grow(E(budget=None), date(2026, 12, 1)).startswith("I can't weigh yours yet.")


def test_the_review_s_cases_stay_fixed():
    """The sweep's review (2026-12-01): a crop word inside another food is never the crop; a phone cord or a cable
    bundle is never firewood."""
    rows = food_plan.preserve(4)
    for words in ("how much pea soup should I can for a year?", "how many jars of carrot cake do I need",
                  "how many jars of pepper jelly should I can", "how much coffee beans should I freeze for a year?",
                  "how many jars of baked beans should I can"):
        assert food_plan.crop_row(rows, words) is None, words
    for words in ("how much does a cord cost?", "how much is my bundle worth?", "how much do cords cost?"):
        assert _route(words) != "firewood_price", words
    for words in ("how much is a cord of firewood?", "how much is my firewood worth?"):
        assert _route(words) == "firewood_price", words
