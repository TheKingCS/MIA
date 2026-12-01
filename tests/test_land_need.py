"""
tests.test_land_need
======================

"How many acres do I need to be self-sufficient?" worked out for his household (core/land_need.py, a live sweep
2026-12-01): the food plan's vegetables and the hens in square feet, a whole diet at a quarter acre a person (or
Ecology Action's biointensive figure), a woodlot for the cords he burns, goats, and the whole added up; and only those
words reach it.
"""

from __future__ import annotations

from types import SimpleNamespace as E

from core import assistant_turn, land_need, person_settings


def test_a_family_of_four_burning_four_cords_takes_five_to_nine_and_a_half_acres(monkeypatch):
    """Ten laying hens for four people (two and a half a person), a quarter acre a person, and 4 to 8 acres of woodlot."""
    monkeypatch.setattr(person_settings, "get", lambda c, k, d=None: 4 if k == "prepared.firewood_cords" else d)
    said = land_need.say(E(), "how many acres do I need to be self sufficient for a family of 4")
    assert said.startswith("For 4 people: vegetables for the year take about")
    assert "10 laying hens about 100 square feet" in said and "the usual planning figure (ordinary methods often take "         "more), 1.00 acres" in said
    assert "the 4 cords you burn takes 4 to 8 acres" in said and said.split("All of it: ")[1].startswith(
        "about 5.0 to 9.5 acres")


def test_with_no_cords_said_she_asks_for_them(monkeypatch):
    monkeypatch.setattr(person_settings, "get", lambda c, k, d=None: d)
    assert "tell me yours (\"I burn 4 cords a winter\")" in land_need.say(E(), "")


def test_only_self_sufficiency_words_reach_it():
    def first(words):
        """The first code route these words reach."""
        return next((n for n, p, _w in assistant_turn._OWN_TOOLS if p.search(words)), None)

    assert first("how many acres do I need to be self sufficient?") == "land_needed"
    assert first("how much land do we need to feed a family of 4") == "land_needed"
    for words in ("how many acres do I need for my house lot", "how much land do I need to buy for a house"):
        assert first(words) is None, words
