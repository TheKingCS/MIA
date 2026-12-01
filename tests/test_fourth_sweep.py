"""
tests.test_fourth_sweep
=========================

A fourth live sweep's misses, answered in code (2026-12-01): when meat birds and rabbits are ready (by age, never by
laying: core/broiler_batch.say_when), the hay animals need (core/homestead_sums.hay_needed), what feeding the flock
costs (core/flock.say_feed_cost), the cheapest way to heat a house (core/heat_cost.py) with his own fuel prices kept,
and his words for the firewood left, money today and how long his food lasts reaching their answers.
"""

from __future__ import annotations

from datetime import date
from types import SimpleNamespace as E

from core import assistant_turn, broiler_batch, flock, heat_cost, homestead_sums


def _first(words):
    """The first code route these words reach."""
    return next((n for n, p, _w in assistant_turn._OWN_TOOLS if p.search(words)), None)


def test_his_words_reach_each_answer():
    for words, name in (("when should I butcher my meat chickens?", "when_to_butcher"),
                        ("how much hay do I need for 2 goats for the winter?", "hay_needed"),
                        ("how much does it cost to feed my chickens?", "feed_cost"),
                        ("how many cords of wood do I have left?", "firewood_check"),
                        ("what should I work on today to make money?", "money_moves"),
                        ("what's the cheapest way to heat my house?", "heat_cost"),
                        ("propane is $2.60 a gallon here", "set_heat_price"),
                        ("how long will my food last?", "how_prepared")):
        assert _first(words) == name, words
    for words in ("when should I butcher a pig", "how much hay do I have left", "propane is at 60%",
                  "how long will the food in the freezer last?"):
        assert _first(words) is None, words


def test_meat_birds_are_ready_by_age_never_by_laying():
    said = broiler_batch.say_when(E(config=None, missions=None), "when should I butcher my meat chickens?")
    assert said.startswith("Meat birds are ready by age, never by laying: Cornish Cross at about 8 weeks")
    assert broiler_batch.say_when(E(), "when do I butcher rabbits").startswith("Meat rabbits are ready as fryers at "
                                                                              "about 10 to 12 weeks")


def test_two_goats_for_a_winter_take_about_28_small_bales():
    said = homestead_sums.hay_needed(E(), "how much hay do I need for 2 goats for the winter?")
    assert said.startswith("For 2 goats at 4 lb a day, for 150 days: about 1,380 lb of hay") and "28 small square" in said


def test_the_flocks_feed_cost_is_a_months_share_of_its_last_90_days():
    hens = E(flock_id="f", name="The hens", hens=6, started="")
    entries = [E(flock_id="f", kind="feed", cost=24.0, count=0, date="2026-11-20", use=""),
               E(flock_id="f", kind="eggs", cost=0, count=120.0, date="2026-11-25", use="")]
    book = E(flocks=[hens], entries_for=lambda fid: entries)
    said = flock.say_feed_cost(E(flock=book), date(2026, 12, 1))
    assert said.startswith("The hens: about $24.00 of feed a month, $4.00 a hen; $2.40 of feed in a dozen eggs.")


def test_heat_is_compared_by_a_million_btu_delivered_and_his_price_wins(monkeypatch):
    rows = heat_cost.rows(E())
    assert rows[0]["id"] == "natural_gas" and rows[-1]["id"] == "electric"
    assert round(heat_cost.cost_per_mmbtu(heat_cost.FUELS[1], 2.80), 2) == 32.21  # propane, 95%
    from core import person_settings

    monkeypatch.setattr(person_settings, "get", lambda c, k, d=None: 100.0 if k == "heat.price.wood" else d)
    wood = next(r for r in heat_cost.rows(E()) if r["id"] == "wood")
    assert wood["mine"] and wood["per_mmbtu"] == 7.14
    assert heat_cost.price_said("I pay $200 a cord") == ("wood", 200.0)
    assert heat_cost.price_said("pellets run $340 a ton") == ("pellets", 340.0)


def test_the_reviews_sentences_go_where_they_belong():
    """The review (2026-12-01): other meat, a sick bird, hay to sell and gasoline aren't these answers."""
    for words in ("when should I process the deer meat", "when should I butcher my meat chickens if one is sick",
                  "when should I harvest the tomatoes near the rabbit hutch", "how much hay do I need to buy to sell",
                  "how much hay do i need for my garden mulch", "what's my feed cost per dozen"):
        assert _first(words) is None, words
    for words, name in (("how old should my cornish cross be to butcher", "when_to_butcher"),
                        ("when are my meat birds ready", "when_to_butcher"),
                        ("cheapest way to heat my house", "heat_cost"), ("which is cheaper propane or wood", "heat_cost"),
                        ("a ton of pellets is $340", "set_heat_price"), ("electricity is $0.15 a kwh", "set_heat_price")):
        assert _first(words) == name, words


def test_every_animal_and_head_count_is_counted():
    said = homestead_sums.hay_needed(E(), "how much hay do I need for 20 head of cattle")
    assert said.startswith("For 20 head of cattle at 25 lb a day, for 150 days: about 86,250 lb")
    said = homestead_sums.hay_needed(E(), "how much hay do I need for two goats and a horse for 5 months")
    assert said.startswith("For 1 horse at 20 lb a day, 2 goats at 4 lb a day, for 150 days: about 4,830 lb")
    assert "I counted a winter" not in said  # five months was said


def test_a_fuel_is_placed_by_its_unit_and_a_wrong_price_is_asked_about():
    for words in ("I pay $5 a gallon for gas", "the gas station charges $3 a gallon", "I pay $200 a ton for hay",
                  "I pay $40 a cord for kindling", "$3 a gallon"):
        assert heat_cost.price_said(words) is None, words
    assert heat_cost.price_said("a ton of pellets is $340") == ("pellets", 340.0)
    assert heat_cost.set_price(E(), "propane", 26).startswith("$26.00 a gallon for propane doesn't look right")
