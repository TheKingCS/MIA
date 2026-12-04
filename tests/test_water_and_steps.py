"""
tests.test_water_and_steps
============================

Water drunk and steps walked (DEC-0302, Zac 2026-12-04), in his health record (core/health_manager.py): each drink
adds to the day's water (glasses, cups, bottles, ounces, liters as ounces: core/health_actions.OZ_PER), a day's steps
are its total (said again, replaced), each through its action (water.log, steps.log) and said back by get_health; the
words that reach them (core/assistant_turn `_DRANK`, `_STEPS_SAID`, `_WATER_STEPS_ASK`).
"""

from __future__ import annotations

from types import SimpleNamespace as E

import pytest

from core import assistant_turn
from core.actions import ACTION_TYPES, ActionError
from core.health_manager import HealthStore


def test_the_store(tmp_path):
    """Water adds up by the day; steps are the day's total; out-of-range refused; kept on disk."""
    store = HealthStore(E(), data_dir=tmp_path)
    store.log_water(16, "2026-12-04")
    store.log_water(8, "2026-12-04")
    store.log_water(8, "2026-12-03")
    assert store.water_on("2026-12-04") == 24
    store.log_steps(5000, "2026-12-04")
    store.log_steps(8200, "2026-12-04")
    assert store.steps_on("2026-12-04") == 8200 and len(store.steps) == 1
    with pytest.raises(ValueError):
        store.log_water(0)
    with pytest.raises(ValueError):
        store.log_steps(500_000)
    again = HealthStore(E(), data_dir=tmp_path)
    assert again.water_on("2026-12-04") == 24 and again.steps_on("2026-12-04") == 8200


def test_the_actions(tmp_path):
    """Two glasses are 16 oz; a bottle 16.9; steps said with their comma; an unknown unit asked."""
    context = E(health=HealthStore(E(), data_dir=tmp_path))
    assert ACTION_TYPES["water.log"].execute(context, {"amount": 2, "unit": "glasses"}).startswith(
        "Logged. 16 oz of water today")
    ACTION_TYPES["water.log"].execute(context, {"amount": 1, "unit": "bottle"})
    assert context.health.water_on() == 32.9
    assert ACTION_TYPES["steps.log"].execute(context, {"steps": 8000}) == "Logged 8,000 steps for today."
    with pytest.raises(ActionError):
        ACTION_TYPES["water.log"].execute(context, {"amount": 2, "unit": "buckets"})


def test_the_words():
    """Said and asked; "I walked 3 miles" and a glass of milk never."""
    found = assistant_turn._DRANK.match("I drank 2 glasses of water")
    assert found and found.group("n") == "2" and found.group("unit") == "glasses"
    assert assistant_turn._DRANK.match("I had a bottle of water").group("unit") == "bottle"
    assert assistant_turn._STEPS_SAID.match("I walked 8,000 steps today").group("n") == "8,000"
    assert assistant_turn._WATER_STEPS_ASK.match("how much water have I drunk today?").group("water") == "water"
    assert assistant_turn._WATER_STEPS_ASK.match("how many steps did I take today?").group("steps") == "steps"
    for said in ("I walked 3 miles", "I drank a glass of milk", "I walked 5 steps"):
        assert not (assistant_turn._DRANK.match(said) or assistant_turn._STEPS_SAID.match(said)), said
