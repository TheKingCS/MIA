"""
tests.test_forty_fourth_sweep
===============================

A sweep of decisions (2026-12-01): "should I get goats or pigs?" side by side in the order he said them, "should I
get meat rabbits?", "what animals should I start with?" (core/animal_facts.compare, START_WITH, money said through
core/region), "how close am I to being self sufficient?" to the self-reliance map, "what should I build this
winter?" to what to build next; firewood sold or burned (core/wood_sell.sell_or_burn) and solar or a generator
(core/offgrid_cost.solar_or_generator), a tractor bought or rented (core/buy_or_rent), and what to charge to build
it for someone (core/assistant_plan_actions.charge_for).
"""

from __future__ import annotations

from core import animal_facts, assistant_turn


def _route(words):
    """The first own-tool route his words take, or None."""
    return next((name for name, pattern, _ in assistant_turn._OWN_TOOLS if pattern.search(words)), None)


def test_animals_side_by_side_in_his_order_and_what_to_start_with():
    """Goats then pigs as said, each with its start, its year's feed, the work, the room and the catch."""
    said = animal_facts.say(None, "should I get goats or pigs?")
    assert said.startswith("Goats: milk") and said.index("Goats:") < said.index("Pigs:")
    assert "Starting: $500 to $1,000 for two does" in said and "feed a year: $250 a pig" in said
    assert said.endswith("say \"what animals should I start with?\" for an order.")
    assert animal_facts.say(None, "should I get meat rabbits?").startswith("Rabbits: meat (about 13 fryers")
    assert animal_facts.say(None, "what animals should I start with?").startswith("Start with chickens")
    assert animal_facts.say(None, "how long are goats pregnant?").startswith("A goat carries")


def test_the_decision_routes_and_a_truck_left_alone():
    """Each to its answer; buying a truck stays the model's."""
    for words, name in (("should I get goats or pigs?", "animal_facts"),
                        ("should I get meat rabbits?", "animal_facts"),
                        ("what animals should I start with?", "animal_facts"),
                        ("how close am I to being self sufficient?", "my_homestead"),
                        ("what should I build this winter?", "build_next")):
        assert _route(words) == name, words
    assert _route("should I get a new truck?") is None


def test_firewood_sold_or_burned_and_solar_or_a_generator():
    """A cord's sale against the heat it replaces, fuel by fuel and his first; both power sources sized for his
    essentials with the generator's gas a day and solar's payback, money said through core/region."""
    from core import offgrid_cost, wood_sell

    said = wood_sell.sell_or_burn(None, "should I sell firewood or burn it?")
    assert said.startswith("Sold, a seasoned cord brings about $250 to $450.")
    assert "propane, about $451 a cord at a typical price (burn it)" in said and "(sell it)" in said
    assert "  " not in said
    assert wood_sell.firewood_price(None, "should I sell my wood or use it?").startswith("Sold, a seasoned cord")
    power = offgrid_cost.solar_or_generator(None, "should I get solar or a generator?")
    assert "a generator with a transfer switch is about $550 to $2,000" in power
    assert "at $0.17 a kWh" in power and "paying for itself in about" in power
    assert offgrid_cost.say(None, "solar vs generator?").startswith("For typical homestead essentials")
    for words, name in (("should I sell firewood or burn it?", "firewood_price"),
                        ("should I get solar or a generator?", "offgrid_cost"),
                        ("solar vs generator for backup?", "offgrid_cost")):
        assert _route(words) == name, words


def test_a_tractor_bought_or_rented_and_his_own_price_read():
    """A compact tractor's rent and price, his days a year weighed, and "buy a tractor for $12,000" as his price."""
    from core import buy_or_rent

    assert buy_or_rent.say(None, "should I buy a tractor?").startswith(
        "A tractor rents for about $150 to $300 a day and costs about $20,000 to $35,000 new")
    assert "At 20 days a year" in buy_or_rent.say(None, "should I buy or rent a tractor if I would use it 20 days a year?")
    assert "costs about $12,000" in buy_or_rent.say(None, "should I buy a tractor for $12,000?")
    assert buy_or_rent.say(None, "a log splitter rents for $85 a day, should I buy one?").startswith(
        "A log splitter rents for about $85 a day and costs about $1,200 to $2,500")
    assert _route("should I buy a tractor?") == "buy_or_rent"


def test_what_to_charge_to_build_it_for_someone(monkeypatch):
    """Materials at his size, his hours at his rate when said, a margin on the whole; asks for what's missing, and a past
    charge ("what did the fence guy charge?") stays the model's."""
    from types import SimpleNamespace

    from core import assistant_plan_actions as plans

    context = SimpleNamespace()
    said = plans.cost_reply(context, "how much should I charge to build a 6 by 8 chicken coop?")
    assert said.startswith("For a 6 x 8 ft chicken coop for 12 hens: materials about $") and "set your rate" in said
    monkeypatch.setattr("core.print_shop._setting", lambda c, key: 35.0)
    said = plans.cost_reply(context, "how much should I charge someone for building a 10 by 12 shed, about 40 hours?")
    assert "Your time: 40 hours at $35.00 is $1,400." in said and "With 15% on the whole for tools, travel, the store runs and profit" in said
    assert "how many hours do you expect?" in plans.cost_reply(context, "how much should I charge to build a 6 by 8 coop?")
    assert plans.cost_reply(context, "what did the fence guy charge?") is None
