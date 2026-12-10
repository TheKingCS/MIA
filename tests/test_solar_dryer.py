"""
tests.test_solar_dryer
========================

A solar food dryer from salvage (core/solar_dryer.py, DEC-0310 S5): the water to take out, the trays and the clear
days worked out in code; the food-safety stops said first (food-safe trays only, meat never dried raw, screened
vents, damp nights, insects' eggs) and the glass's, a pallet's and old paint's when he names them; each part's place
or why it never touches food; the new parts found by their names; the routes that bring his words here, never buying
one or what one is; and the dryer on the Salvage tab and in what he could build with what he's got.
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
