"""
tests.test_eighty_ninth_sweep
===============================

A hatching sweep (2026-12-02): "how many eggs do I need to hatch to get 10 hens?", "how long can eggs sit before
incubating?", "what temperature for an incubator?" and "how many cords of wood for winter?" each went to the model;
now the eggs to set for so many hens (from his own and from shipped eggs, half the chicks cockerels) and how hatching
eggs keep are core/hatch_tracker's, an incubator's heat its hatch answer, and the cords the winter's. And its fresh
review's cases: eggs to eat never the hatching eggs' answer, ducks' drakes, waterfowl's humidity.
"""

from __future__ import annotations

from types import SimpleNamespace as E

from core import assistant_turn, hatch_tracker


def _route(words):
    """The own-tool route his words take, or None."""
    return assistant_turn._own_tool_for(E(), words)


def test_the_hatch_questions():
    """Eggs to set for 10 hens (27 chicken eggs of his own, 40 shipped); a dozen hens; storing hatching eggs; an
    incubator's temperature as the hatch answer; each routed to hatch_days."""
    ten = hatch_tracker.hatch_days(E(), "how many eggs do I need to hatch to get 10 hens?")
    assert ten.startswith("For 10 hens, set about 27 chicken eggs of your own or a neighbor's") and "about 40 shipped" in ten
    assert hatch_tracker.eggs_for_hens("how many eggs should I set for a dozen hens?").startswith(
        "For 12 hens, set about 32 chicken eggs")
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


def test_the_review_of_the_hatching_round():
    """The fresh review's cases (2026-12-02): eggs to eat ("how do I store eggs?", "how long can eggs keep?") never
    get the hatching eggs' "never the fridge"; the storage answer only for eggs said as to hatch, never a hatch's days
    asked with "stored" or "kept" in it; 0 hens never routed; ducks' drakes and ducklings, no sexed chicks; waterfowl
    run wetter; the hatch falls off after 7 days."""
    for words in ("how long can eggs keep?", "how long can eggs be stored?"):
        assert _route(words) == ("store_life", True), words
    for words in ("how do I store eggs?", "how long can eggs sit?", "how many eggs do I need to hatch to get 0 hens?"):
        assert _route(words) is None, words
    for words in ("how long can hatching eggs sit?", "how do I store fertile eggs?"):
        assert _route(words) == ("hatch_days", True), words
    for words in ("how long does it take stored eggs to hatch?", "what humidity should my incubator be kept at?"):
        assert hatch_tracker.hatch_days(E(), words).startswith("Chicken eggs hatch in about 21 days"), words
    ducks = hatch_tracker.hatch_days(E(), "how many duck eggs should I set for 10 ducks?")
    assert "half the ducklings are drakes" in ducks and "Sexed" not in ducks
    goose = hatch_tracker.hatch_days(E(), "how long do goose eggs take to hatch?")
    assert "humidity up to 70 to 75%" in goose and "55 to 60% humidity until lockdown" in goose
    assert "falls off after that and sharply after about 10 days" in hatch_tracker.STORE_EGGS
