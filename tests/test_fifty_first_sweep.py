"""
tests.test_fifty_first_sweep
==============================

A kitchen sweep (2026-12-02): whole tomatoes' water-bath time from the USDA's table (sauce, juice, stewed and
raw-packed without liquid still none), safe cooking temperatures, sauerkraut's salt, jerky, bread's yeast, butter and
cheese from milk, and honey from a frame, each in code (core/canning_times, core/kitchen_sums) where the model had
answered; and lookalikes (a greenhouse's temperature, a brisket's smoke, a brooder) left to what answered before.
"""

from __future__ import annotations

from types import SimpleNamespace

from core import assistant_turn, canning_times, kitchen_sums


def _route(words):
    """The own-tool route his words take, or None."""
    return assistant_turn._own_tool_for(SimpleNamespace(), words)


def test_whole_tomatoes_get_the_usda_s_water_bath_time_and_their_lookalikes_none():
    """Whole or halved in water: 40 minutes for pints, 45 for quarts at low altitude; sauce, juice, stewed, green and
    raw-packed whole tomatoes get no time."""
    assert canning_times.food_in("how long to water bath tomatoes?") == ("water", "whole tomatoes")
    assert canning_times.food_in("crushed tomatoes quarts") == ("water", "crushed tomatoes")
    for words in ("tomato sauce", "stewed tomatoes", "green tomatoes", "whole tomatoes raw pack",
                  "whole tomatoes packed in their own juice"):
        assert canning_times.food_in(words) is None, words
    assert _route("how long to water bath tomatoes?") == ("canning_time", True)


def test_safe_temperatures_by_food():
    """Poultry (breasts and wings too) 165, ground meat 160 and ground poultry 165, whole cuts 145 with a rest, the
    whole table with no food named."""
    assert "poultry (whole, pieces, breasts or wings) at 165 F" in kitchen_sums.safe_temp(None, "what temperature is chicken "
                                                                                         "done?")
    assert "ground meat (beef, pork, lamb) at 160 F" in kitchen_sums.safe_temp(None, "ground beef")
    assert "ground poultry (burgers, meatballs, meatloaf, sausage) at 165 F" in kitchen_sums.safe_temp(None, "ground turkey")
    assert "145 F with a 3 minute rest" in kitchen_sums.safe_temp(None, "pork chops")
    assert kitchen_sums.safe_temp(None, "").startswith("Safe internal temperatures (USDA)")


def test_kraut_jerky_yeast_milk_and_honey():
    """Each figure for the amount his words give."""
    assert kitchen_sums.kraut_salt(None, "how much salt for 5 lb of cabbage?").startswith(
        "For 5 lb of cabbage: about 45 g of salt")
    assert "heat the strips to 165 F" in kitchen_sums.jerky_time(None, "how long to dehydrate turkey jerky")
    assert "6.75 teaspoons" in kitchen_sums.bread_yeast(None, "how much yeast for 3 loaves?")
    assert "about 0.3 lb of butter from Holstein" in kitchen_sums.from_milk(None, "how much butter from a gallon of milk?")
    assert kitchen_sums.from_milk(None, "how much mozzarella from 2 gallons of milk?").startswith("About 2 lb")
    assert kitchen_sums.honey_a_frame(None, "how much honey in 10 medium frames?").startswith(
        "From 10 medium frames, full and capped: about 40 to 50 lb")


def test_the_kitchen_questions_route_and_their_lookalikes_do_not():
    """Each to its own tool; a greenhouse's temperature to none, a brisket's smoke and a brooder to theirs."""
    for words, name in (("what temperature is chicken done?", "safe_temp"),
                        ("what temp should ground beef be cooked to?", "safe_temp"),
                        ("how much salt for sauerkraut?", "kraut_salt"),
                        ("how long does it take to dehydrate jerky?", "jerky_time"),
                        ("how much yeast for a loaf of bread?", "bread_yeast"),
                        ("how much butter from a gallon of milk?", "from_milk"),
                        ("how much milk to make a pound of cheese?", "from_milk"),
                        ("how much honey from a frame?", "honey_a_frame")):
        assert _route(words) == (name, True), words
    for words in ("what temperature is the greenhouse?", "what temp should I smoke a brisket at?",
                  "what temperature should my brooder be?"):
        assert (_route(words) or ("",))[0] != "safe_temp", words
