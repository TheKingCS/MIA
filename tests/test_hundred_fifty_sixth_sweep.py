"""
tests.test_hundred_fifty_sixth_sweep
======================================

The greenhouse and the fish tank asked plainly (a sweep, 2026-12-03): "what's the greenhouse temperature?", "what's
the ammonia level?", "how are the fish?" and "any alerts from the greenhouse?" went to the model, and "when did I last
feed the fish?" got the upkeep tool's "which task on which thing?". Now a reading is the greenhouse node's, filtered
to what was asked (core/greenhouse_link.reading_line; "not watching yet" until he takes it over), and the last time
he did something is what he told her (core/did_it.last_did).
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
