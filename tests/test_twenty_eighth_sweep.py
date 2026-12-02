"""
tests.test_twenty_eighth_sweep
================================

A sweep (2026-12-01) of everyday life questions that went to the model: protein from his plan or his weight
(core/weight_said.protein) and how a learning path of his is going ("how far along am I in my guitar practice?",
the learning_progress tool by his own words, only for a path he's started), and one of his things' spending for a
period ("how much did I spend on the truck this year?", core/homestead_costs). Placeholder figures only.
"""

from __future__ import annotations

from datetime import date
from types import SimpleNamespace as E

from core import assistant_path_actions, assistant_turn, paths, weight_said


def _route(words):
    """The first own-tool route his words take, or None."""
    return next((name for name, pattern, _ in assistant_turn._OWN_TOOLS if pattern.search(words)), None)


def _fitness(targets=None, latest=None, protein_today=None):
    """A stand-in Fitness store: its plan's targets, his last weigh-in and today's protein."""
    return E(plan={"targets": targets or {}, "units": "lb"},
             weight_trend=lambda today: {"latest": latest},
             day_totals=lambda day: {"totals": {"protein_g": protein_today}})


def test_protein_from_his_target_or_his_weight():
    """His protein a day from his target or his weight; a food's own protein is the food table's answer."""
    said = weight_said.protein(E(fitness=_fitness(latest=200)), date(2026, 12, 1))
    assert said.startswith("At your last weigh-in (200 lb): about 140 to 200 g of protein a day")
    assert "70 g is the minimum anyone needs (the RDA)" in said
    assert weight_said.protein(E(fitness=_fitness(targets={"protein_g": 160}, protein_today=90))) == \
        "Your target is 160 g of protein a day. Today so far: 90 g."
    assert weight_said.protein(E(fitness=_fitness())).startswith("Tell me your weight")
    assert _route("how much protein should I eat?") == "protein_to_eat"
    # a food's protein is the food table's (core/nutrition_said, 2026-12-01), never his day's target
    assert _route("how much protein is in an egg?") == "nutrition_in"


def test_a_learning_path_s_progress_by_his_own_words(monkeypatch):
    assert _route("how far along am I in my guitar practice?") == "learning_progress"
    assert _route("how's my guitar practice going?") == "learning_progress"
    assert paths.find_program(None, "how far along am I in my guitar practice?").id == "guitar"
    assert paths.find_program(None, "how's my day going?") is None
    # the tool reads the path from his words when the route passes them as "question"
    seen = {}
    monkeypatch.setattr(assistant_path_actions, "_book", lambda context: E(started=lambda: []))
    monkeypatch.setattr(assistant_path_actions, "_which", lambda context, book, words: seen.update(words=words))
    monkeypatch.setattr(paths, "ensure_homework", lambda context: None)
    said = assistant_path_actions._action_progress(None, {"question": "how far along am I in my guitar practice?"})
    assert seen["words"] == "how far along am I in my guitar practice?"
    assert said.startswith("You haven't started learning anything with me yet")


def test_one_thing_s_spending_for_a_period_is_what_s_tagged_to_it():
    """"How much did I spend on the truck this year?" (a sweep, 2026-12-01: the money plan's model had it): the expenses
    tagged to the asset named, its purchase left out; a thing with nothing tagged says what counts."""
    from core import homestead_costs

    truck = E(asset_id="t1", name="Truck", category="Vehicle")
    mower = E(asset_id="m1", name="Riding Mower", category="Power Equipment")
    spent = [E(asset_id="t1", asset_purchase=False, date="2026-03-01", amount=52.0, category="Transportation"),
             E(asset_id="t1", asset_purchase=False, date="2026-05-01", amount=120.0, category="Maintenance"),
             E(asset_id="t1", asset_purchase=True, date="2026-01-02", amount=9000.0, category="Transportation"),
             E(asset_id="t1", asset_purchase=False, date="2025-12-01", amount=40.0, category="Maintenance")]
    context = E(maintenance=E(all_assets=lambda: [truck, mower]), budget=E(all_expenses=lambda: spent))
    assert homestead_costs.asset_named(context, "the truck").name == "Truck"
    assert homestead_costs.asset_named(context, "the mower").name == "Riding Mower"
    assert homestead_costs.asset_named(context, "fishing gear") is None
    said = homestead_costs.say_asset_spent(context, truck, date(2026, 1, 1), date(2026, 12, 1), "this year")
    assert said == "The Truck cost you $172 this year: Maintenance $120, Transportation $52. That's what's tagged to it " \
                   "in Money."
    assert homestead_costs.say_asset_spent(context, mower, None, date(2026, 12, 1), "so far").startswith(
        "Nothing tagged to the Riding Mower so far. What counts here: its upkeep logged done")
    rod = E(asset_id="r1", name="Fishing Rod", category="Tool")
    assert homestead_costs.asset_named(E(maintenance=E(all_assets=lambda: [rod])), "fishing gear") is None
