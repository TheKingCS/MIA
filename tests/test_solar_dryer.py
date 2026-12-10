"""
tests.test_solar_dryer
========================

A solar food dryer from salvage (core/solar_dryer.py, DEC-0310 S5): the water to take out, the trays and the clear
days worked out in code; the food-safety stops said first (food-safe trays only, meat never dried raw, screened
vents, damp nights, insects' eggs) and the glass's, a pallet's and old paint's when he names them; each part's place
or why it never touches food; the new parts found by their names; the routes that bring his words here, never buying
one or what one is; and the dryer on the Salvage tab and in what he could build with what he's got. A sweep of
drying questions (sizing, temperature, drying without electricity, a homemade dehydrator) reaches it, clothes dryers
never do, and herbs are told to dry out of direct sun.
"""

from types import SimpleNamespace

import pytest

from core import assistant_turn
from core import junk_pile
from core import salvage_parts as sp
from core import solar_dryer as sd


def test_the_water_trays_and_days_match_the_usual_figures():
    gone, dried = sd.water_out(10, 0.84, True)
    assert dried == pytest.approx(2.0) and gone == pytest.approx(8.0)
    assert sd.water_out(10, 0.94, False)[1] == pytest.approx(0.65, abs=0.01)
    assert sd.tray_sqft(12) == pytest.approx(8)
    assert sd.sunny_days(7, 8) == pytest.approx(2.5)


def test_the_dryer_parts_are_found_by_their_names():
    assert [p.key for p in sp.find("an old window, window screen, pallets and roofing tin")] == \
        ["glass_door", "window_screen", "pallet", "roof_tin"]
    assert sp.find("the chicken wire around the coop") == []


def test_a_dryer_from_an_old_window_says_food_safety_first_and_each_parts_place():
    said = sd.rig_dryer("how would I build a solar dryer out of an old window, window screen and pallets")
    assert said.startswith("Safety first: Food lies only on food-safe trays")
    assert "lead paint" in said and "HT stamp" in said and "Tempered glass" in said
    assert "The old window: the collector's cover" in said and "never under the food" in said
    assert "Meat and fish" not in said


def test_apples_by_the_pound_get_their_trays_and_days():
    said = sd.rig_dryer("could I make a solar food dehydrator for 10 lb of apples")
    assert "10 lb of apples is about 84% water" in said and "about 2.0 lb dried" in said
    assert "7 sq ft of trays" in said and "clear days" in said


def test_jerky_says_meat_is_never_dried_raw():
    said = sd.rig_dryer("can I make jerky in a solar dryer I build")
    assert "never dried raw" in said and "160°F" in said


@pytest.mark.parametrize("words", ["how much does a solar dehydrator cost", "what is a solar dryer",
                                   "should I buy an electric dehydrator"])
def test_buying_one_or_what_one_is_gets_nothing_here(words):
    assert sd.rig_dryer(words) is None
    assert (assistant_turn._own_tool_for(SimpleNamespace(), words) or ("",))[0] != "rig_dryer"


@pytest.mark.parametrize("words", ["how would I build a solar dryer out of an old window",
                                   "could I make a solar food dehydrator for 10 lb of apples"])
def test_making_one_reaches_rig_dryer(words):
    assert assistant_turn._own_tool_for(SimpleNamespace(), words)[0] == "rig_dryer"


def test_the_dryer_is_on_the_salvage_tab_and_in_the_junk_pile():
    from core import web_power

    assert "dryer" in [b[0] for b in web_power.SALVAGE_BUILDS]
    assert "Safety first" in web_power.salvage(None, "dryer", "an old window and roofing tin")["answer"]
    assert "dryer" in [b.key for b in junk_pile.BUILDS]


@pytest.mark.parametrize("words", [
    "how many days will 20 lb of tomatoes take in a solar dryer",
    "I want to dry my garden tomatoes with the sun, how do I build something for that",
    "how big should my solar dryer be for 15 pounds of peaches", "how do i dry food without electricity",
    "can I use pallets to build a food dryer", "what should I use for trays in a homemade dehydrator",
    "can i dry herbs in the sun", "what temperature should a solar dryer reach"])
def test_a_sweep_of_drying_questions_reaches_rig_dryer(words):
    assert assistant_turn._own_tool_for(SimpleNamespace(), words)[0] == "rig_dryer"


@pytest.mark.parametrize("words", ["drying my clothes in the sun", "how do I build a clothes dryer vent",
                                   "my dryer is broken", "what is a food dehydrator", "should i buy a food dehydrator"])
def test_clothes_dryers_and_buying_one_stay_out_of_rig_dryer(words):
    assert (assistant_turn._own_tool_for(SimpleNamespace(), words) or ("",))[0] != "rig_dryer"


def test_herbs_are_told_to_dry_out_of_direct_sun_and_peaches_get_their_sizes():
    assert "out of direct sun" in sd.rig_dryer("can i dry herbs in the sun")
    said = sd.rig_dryer("how big should my solar dryer be for 15 pounds of peaches")
    assert "15 lb of peaches is about 89% water" in said and "10 sq ft of trays" in said
