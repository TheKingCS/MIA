"""
tests.test_livestock_sums
===========================

Livestock's land, water and a steer's cost in code (core/livestock_sums.py; a stubbed sweep, 2026-12-01: each had gone
to the model), and the hay a goat eats a year and "when do I need to start my tomatoes?" reaching their existing
answers. Typical figures only.
"""

from __future__ import annotations

from core import assistant_turn, livestock_sums


def _route(words):
    """The first own-tool route his words take, or None."""
    return next((name for name, pattern, _ in assistant_turn._OWN_TOOLS if pattern.search(words)), None)


def test_his_livestock_questions_reach_their_answers():
    for words, name in (("how many acres for a cow?", "livestock_land"),
                        ("how many chickens can I keep on half an acre?", "livestock_land"),
                        ("how many cows on 5 acres?", "livestock_land"),
                        ("how much water does a cow drink a day?", "livestock_water"),
                        ("how much does it cost to raise a steer?", "steer_cost"),
                        ("how much hay does a goat eat a year?", "hay_needed")):
        assert _route(words) == name, words
    assert assistant_turn._PLANT_WHEN.match("when do I need to start my tomatoes?")
    for words in ("how many acres do I need to be self sufficient?", "how much land do I need for a house?"):
        assert _route(words) != "livestock_land", words


def test_land_for_a_count_or_the_count_for_his_acres():
    assert livestock_sums.land_for(None, "how many acres for 3 cows?").startswith("3 cows: 4.5 to 6 acres of pasture")
    assert livestock_sums.land_for(None, "how many cows on 5 acres?").startswith("On 5 acres: 2 to 3 cows")
    assert livestock_sums.land_for(None, "how many chickens on half an acre?").startswith(
        "On half an acre: 50 to 100 hens")
    assert livestock_sums.land_for(None, "how many acres?").startswith("Which animal?")


def test_water_and_a_steer_are_typical_figures_said_as_typical():
    assert livestock_sums.water_for(None, "how much water do 3 goats need?").startswith(
        "3 goats drink 3 to 9 gallons a day, 90 to 270 gallons a month")
    said = livestock_sums.steer_cost(None, "")
    assert "12 to 14 months" in said and "about 475 lb of beef" in said and "Typical late-2026 prices" in said


def test_the_review_s_cases_hens_in_square_feet_counts_and_a_count_on_his_acres():
    """The review (2026-12-01): a hen's land is square feet (it had been "about 0 acres"), a bare plural is each one's,
    big and comma counts are read, two steers are priced, "can I keep 3 cows on 5 acres?" says whether they fit, "per
    acre" and "a day" are answered as asked."""
    from core import homestead_sums

    assert livestock_sums.land_for(None, "how many acres for a hen?").startswith("A hen: 218 to 436 square feet")
    assert livestock_sums.water_for(None, "how much water do cows drink?").startswith("Each cow drinks 10 to 20")
    assert livestock_sums.count_in("1,000 hens", "hen") == 1000
    assert livestock_sums.land_for(None, "how many acres for 10000 cows?").startswith("10,000 cows: 15,000 to 20,000")
    assert "For 2: about" in livestock_sums.steer_cost(None, "how much does it cost to raise two steers?")
    assert livestock_sums.land_for(None, "can I keep 3 cows on 5 acres?").startswith(
        "3 cows on 5 acres is at the edge of what fits")
    assert livestock_sums.land_for(None, "how many cows on 1.5 acres?").startswith("On 1.5 acres: about 1 cow")
    assert "hay" not in livestock_sums.land_for(None, "how many acres for 20 pigs?")
    for words in ("how many sheep per acre?", "how many acres do two horses need?", "is raising a steer worth it?",
                  "how much water does a rabbit drink?", "how much water do ten goats drink?"):
        assert _route(words) in ("livestock_land", "livestock_water", "steer_cost"), words
    assert homestead_sums.hay_needed(None, "how much hay does a cow eat in a day?").startswith(
        "About 25 lb of hay a day")
