"""
tests.test_eighty_ninth_sweep
===============================

A hatching sweep (2026-12-02): "how many eggs do I need to hatch to get 10 hens?", "how long can eggs sit before
incubating?", "what temperature for an incubator?" and "how many cords of wood for winter?" each went to the model;
now the eggs to set for so many hens (from his own and from shipped eggs, half the chicks cockerels) and how hatching
eggs keep are core/hatch_tracker's, an incubator's heat its hatch answer, and the cords the winter's.
"""

from __future__ import annotations

from types import SimpleNamespace as E

from core import assistant_turn, hatch_tracker


def _route(words):
    """The own-tool route his words take, or None."""
    return assistant_turn._own_tool_for(E(), words)


def test_the_hatch_questions():
    """Eggs to set for 10 hens (27 of his own, 40 shipped); a dozen hens; storing hatching eggs; an incubator's
    temperature as the hatch answer; each routed to hatch_days."""
    ten = hatch_tracker.hatch_days(E(), "how many eggs do I need to hatch to get 10 hens?")
    assert ten.startswith("For 10 hens, set about 27 eggs of your own or a neighbor's") and "about 40 shipped" in ten
    assert hatch_tracker.eggs_for_hens("how many eggs should I set for a dozen hens?").startswith(
        "For 12 hens, set about 32 eggs")
    for words in ("how long can eggs sit before incubating?", "how do I store hatching eggs?"):
        assert hatch_tracker.hatch_days(E(), words).startswith("Hatching eggs keep best set within 7 days"), words
    assert hatch_tracker.hatch_days(E(), "what temperature for an incubator?").startswith(
        "Chicken eggs hatch in about 21 days")
    for words in ("how many eggs do I need to hatch to get 10 hens?", "how long can eggs sit before incubating?",
                  "what temperature for an incubator?", "what humidity should my incubator be?",
                  "how do I store hatching eggs?"):
        assert _route(words) == ("hatch_days", True), words
    assert _route("how long do duck eggs take to hatch?") == ("hatch_days", True)
    assert hatch_tracker.hatch_days(E(), "how long do duck eggs take to hatch?").startswith("Duck eggs hatch in about 28")


def test_cords_for_winter_and_near_misses():
    """"How many cords of wood for winter?" is the winter's cords; storing eggs to eat, never the hatch's."""
    assert _route("how many cords of wood for winter?") == ("cords_a_winter", True)
    assert _route("how long do eggs keep in the fridge?") != ("hatch_days", True)
