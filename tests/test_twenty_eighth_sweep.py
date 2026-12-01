"""
tests.test_twenty_eighth_sweep
================================

A sweep (2026-12-01) of everyday life questions that went to the model: protein from his plan or his weight
(core/weight_said.protein) and how a learning path of his is going ("how far along am I in my guitar practice?",
the learning_progress tool by his own words, only for a path he's started). Placeholder figures only.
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
    said = weight_said.protein(E(fitness=_fitness(latest=200)), date(2026, 12, 1))
    assert said.startswith("At your last weigh-in (200 lb): about 140 to 200 g of protein a day")
    assert "70 g is the minimum anyone needs (the RDA)" in said
    assert weight_said.protein(E(fitness=_fitness(targets={"protein_g": 160}, protein_today=90))) == \
        "Your target is 160 g of protein a day. Today so far: 90 g."
    assert weight_said.protein(E(fitness=_fitness())).startswith("Tell me your weight")
    assert _route("how much protein should I eat?") == "protein_to_eat"
    assert _route("how much protein is in an egg?") is None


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
