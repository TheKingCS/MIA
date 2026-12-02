"""
tests.test_butchering
=======================

The meat side, in code (core/butchering.py; a sweep, 2026-12-01: each went to the model): live weight to hanging to
take-home with the freezer room, smoking a cut by its weight and its done temperature, and how long a carcass hangs.
Typical figures only.
"""

from __future__ import annotations

from core import assistant_turn, butchering


def _route(words):
    """The first own-tool route his words take, or None."""
    return next((name for name, pattern, _ in assistant_turn._OWN_TOOLS if pattern.search(words)), None)


def test_live_to_hanging_to_take_home_and_the_freezer():
    said = butchering.meat_yield(None, "how much meat will I get from a 250 pound hog?")
    assert said.startswith("A 250 lb hog gives about 175 to 185 lb hanging and about 122 to 144 lb of meat to take home: "
                           "about 5.8 cubic feet of freezer.")
    assert butchering.meat_yield(None, "how much meat from 2 hogs?").startswith("2 hogs give about 350 to 370 lb hanging")
    assert "lb field dressed" in butchering.meat_yield(None, "how much meat from a deer?")
    assert "lb dressed (whole birds)" in butchering.meat_yield(None, "how much meat do 25 meat birds give?")


def test_smoking_by_weight_and_done_by_temperature_and_hanging_days():
    said = butchering.smoke_time(None, "how long do I smoke an 8 pound pork butt?")
    assert said.startswith("Pork butt: smoke at 225 to 250 F, about 12 to 16 hours for 8 lb")
    assert "195 to 203 F inside" in said
    assert butchering.hang_time(None, "how long should I let a deer hang?").startswith("Deer: 3 to 7 days at 34 to 40 F")


def test_the_routes_and_their_gates():
    for words, name in (("how much meat will I get from a 250 pound hog?", "meat_yield"),
                        ("how long do I smoke a pork butt?", "smoke_time"),
                        ("how long should I let a deer hang?", "hang_time")):
        assert _route(words) == name, words
    assert _route("how much meat do I have in the freezer?") != "meat_yield"
    assert _route("how long should I let the dough rest?") is None
    assert butchering._named(butchering.SMOKE, "how long do I smoke my bees?") is None
