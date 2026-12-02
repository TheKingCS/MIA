"""
tests.test_thirtieth_sweep
============================

A sweep (2026-12-01): what a bird lays (core/livestock_sums.lay_rate; "how many eggs does a duck lay?" had been his
flock's count), how long a bird's eggs take to hatch with when to candle and lock down (core/hatch_tracker.hatch_days),
and how long a crop keeps in storage (core/garden_facts.store_life). Typical figures only.
"""

from __future__ import annotations

from core import assistant_turn, garden_facts, hatch_tracker, livestock_sums


def _route(words):
    """The first own-tool route his words take, or None."""
    return next((name for name, pattern, _ in assistant_turn._OWN_TOOLS if pattern.search(words)), None)


def test_a_bird_s_eggs_a_year_and_its_hatch():
    assert livestock_sums.lay_rate(None, "how many eggs does a duck lay?").startswith(
        "A laying duck gives about 150 to 340 eggs a year, about 3 to 7 a week")
    assert livestock_sums.lay_rate(None, "how many eggs does a lizard lay?").startswith("Which bird?")
    said = hatch_tracker.hatch_days(None, "how long does it take duck eggs to hatch?")
    assert said.startswith("Duck eggs hatch in about 28 days: candle at day 7 and 14, then lock down at day 25")
    assert hatch_tracker.hatch_days(None, "how long does it take for an egg to hatch?").startswith(
        "Chicken eggs hatch in about 21 days")


def test_a_crop_s_keeping():
    assert garden_facts.store_life(None, "how long can I store potatoes?").startswith(
        "Potatoes keep about 4 to 6 months stored dark, 38 to 40 F")
    assert garden_facts.store_life(None, "how long does garlic keep?").startswith("Garlic keeps about 6 to 8 months")
    assert garden_facts.store_life(None, "how long do tomatoes keep?").startswith("Which crop?")


def test_the_routes_and_what_they_leave():
    for words, name in (("how many eggs does a duck lay?", "lay_rate"),
                        ("how long does it take duck eggs to hatch?", "hatch_days"),
                        ("how long can I store potatoes?", "store_life")):
        assert _route(words) == name, words
    assert _route("how many eggs did my hens lay today?") != "lay_rate"
