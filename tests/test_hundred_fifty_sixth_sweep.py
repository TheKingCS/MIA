"""
tests.test_hundred_fifty_sixth_sweep
======================================

The greenhouse and the fish tank asked plainly (a sweep, 2026-12-03): "what's the greenhouse temperature?", "what's
the ammonia level?", "how are the fish?" and "any alerts from the greenhouse?" went to the model, and "when did I last
feed the fish?" got the upkeep tool's "which task on which thing?". Now a reading is the greenhouse node's, filtered
to what was asked (core/greenhouse_link.reading_line; "not watching yet" until he takes it over), and the last time
he did something is what he told her (core/did_it.last_did). Its review's cases (the twenty-sixth) are here too.
"""

from __future__ import annotations

from datetime import date
from types import SimpleNamespace as E

from core import did_it, greenhouse_link


def _state():
    """A node with two cells, a stale humidity, and one open alert."""
    return {"cells": [{"name": "Greenhouse", "monitors": [
        {"type": "air_temperature", "value": 78.5, "unit": "F", "stale": False},
        {"type": "humidity", "value": 64, "unit": "%", "stale": True}]},
        {"name": "Fish tank", "monitors": [{"type": "ph", "value": 7.1, "unit": "", "stale": False},
                                           {"type": "ammonia", "value": 0.25, "unit": "ppm", "stale": False}]}],
        "alerts": [{"severity": "warning", "message": "Ammonia rising", "resolved": False}]}


def test_the_words():
    """Each reading asked, and the cistern's water never."""
    for said, word in (("what's the greenhouse temperature?", "temperature"), ("what's the ammonia level?", "ammonia"),
                       ("is the greenhouse too hot?", "hot"), ("how are the fish?", "fish"),
                       ("any alerts from the greenhouse?", "alerts"),
                       ("what's the water temperature in the fish tank?", "water temperature")):
        found = greenhouse_link._READING.match(said)
        assert found and next(g for g in found.groups() if g).lower() == word, said
    assert not greenhouse_link._READING.match("what's the water temperature in the cistern?")


def test_a_reading_from_the_node(monkeypatch):
    """Filtered to what was asked, stale said; alerts listed; not watching said until he takes it over."""
    monkeypatch.setattr(greenhouse_link, "monitors", lambda state: [
        {"cell": c["name"], **m} for c in state["cells"] for m in c["monitors"]])
    assert greenhouse_link.reading_line(_state(), "ammonia") == "Ammonia: Fish tank 0.25 ppm."
    assert greenhouse_link.reading_line(_state(), "humidity") == "Humidity: Greenhouse 64 % (stale)."
    assert greenhouse_link.reading_line(_state(), "alerts") == "Greenhouse alerts: warning: Ammonia rising."
    link = E(taken_over=False, state={})
    assert greenhouse_link.reply(E(greenhouse_link=link), "what's the ammonia level?").startswith(
        "I'm not watching the greenhouse yet.")


def test_when_he_last_did_it(monkeypatch):
    """The last day he told her, by the activity's words; nothing said, None."""
    from core import life_events

    monkeypatch.setattr(life_events, "events_for", lambda context, since="", types=None: [
        E(at="2026-12-01T08:00:00", payload={"key": did_it.key("fed the fish")})])
    said = did_it.last_did(E(), "when did I last feed the fish?", date(2026, 12, 3))
    assert said.startswith("The last time you told me you fed the fish was ")
    assert did_it.last_did(E(), "when did I last water the goats?", date(2026, 12, 3)) is None


def test_the_twenty_sixth_reviews_cases():
    """The weather's bare temperature and humidity are never the greenhouse's; a unit said must be the stock's own; a
    unit's word alone names no material; "let's do the dishes" is never a build; the upkeep tool's fallback checks
    what he said he did (a fresh review of a29a5921 and c3cc2377)."""
    from core import assistant_turn, craft_recipes, maintenance_said

    for said in ("what's the temperature?", "what's the humidity?", "what's the ph?", "any alerts?",
                 "is the pump running?"):
        assert not greenhouse_link._READING.match(said), said
    ran = []
    stock = [E(name="Screws 2 inch", unit="box"), E(name="Walnut", unit="board foot"), E(name="Paint can", unit="can")]
    context = E(materials=E(all_materials=lambda: stock),
                assistant_actions=E(_actions={"adjust_material_quantity": 1}, execute=lambda c, n, a: ran.append(a) or "ok"))
    for said in ("I used 2 screws", "I used 2 boards of walnut", "I used a can"):
        ran.clear()
        assistant_turn._told_reply(context, said)
        assert ran == [], said
    ran.clear()
    assistant_turn._told_reply(context, "I used 2 boxes of screws")
    assert ran == [{"name": "Screws 2 inch", "delta": -2.0}]
    assert not assistant_turn._BUILD_START.match("let's do the dishes")
    book = E(craft_recipes=E(all_recipes=lambda: [craft_recipes.CraftRecipe(recipe_id="d", name="Dishes")]))
    assert craft_recipes.recipe_exactly(book, "dishes")  # a recipe of that name still exists; the words never reach it
    said = maintenance_said._last_done_tool(E(), {"question": "when was the fish food last changed"})
    assert said.startswith("I don't have a record of that: it isn't one of your upkeep tasks")
