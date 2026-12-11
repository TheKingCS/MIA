"""
tests.test_root_cellar
========================

A root cellar from salvage (core/root_cellar.py, DEC-0310 S5): what a drum, a trash can or an old chest freezer
holds in bushels, worked out in code; the safety stops said first (811, a trench never deeper than his waist alone,
drainage, a vent, and an old freezer's refrigerant and latch so no child is shut in); his frost line used when he
gives it; each crop's keeping (apples kept apart, onions and squash never in one); the routes that bring his words
here, never what one is, a kit, a basement or a bare "how do I build one?" (the general answer's); a sweep of
keeping questions (what goes in one, two crops together, all winter or underground, sprouting potatoes, a cellar
too warm) answered from its storage table, and winter words about anything else left alone; a dead freezer, pallets or a
glass door asked about reaching the parts card, never a repair; and the cellar on the Salvage tab and in the junk pile.
"""

from types import SimpleNamespace

import pytest

from core import assistant_turn
from core import junk_pile
from core import root_cellar as rc
from core import salvage_parts as sp


def test_what_each_container_holds_matches_the_usual_figures():
    assert rc.bushels(55) == pytest.approx(2.96, abs=0.02)
    assert rc.bushels(32) == pytest.approx(1.72, abs=0.02)
    assert rc.bushels(rc.FREEZER_CU_FT * 7.48) == pytest.approx(6.05, abs=0.02)


def test_an_old_freezer_is_found_and_its_dangers_come_first():
    assert [p.key for p in sp.find("an old chest freezer, a 55 gallon drum and a trash can")] == \
        ["old_freezer", "barrel", "trash_can"]
    assert sp.find("the freezer is full") == []
    said = rc.rig_cellar("could I make a root cellar out of an old chest freezer")
    assert said.startswith("Safety first: Call 811") and "deeper than your waist" in said
    assert "certified technician" in said and "no child can ever be shut inside" in said


def test_his_frost_line_and_his_crops_are_used():
    said = rc.rig_cellar("could I make a root cellar out of an old chest freezer for potatoes, carrots and apples, "
                         "my frost line is 36 inches")
    assert "frost line at 36 in" in said and "about 6 bushels" in said
    assert "Potatoes: 38 to 40°F" in said and "damp sand" in said
    assert "Keep the apples or pears in a separate container" in said


def test_onions_and_squash_are_told_never_to_go_in_a_cellar():
    said = rc.rig_cellar("how do I bury a 55 gallon drum to store onions and squash")
    assert "Onions never go in a root cellar" in said and "Winter squash never go in" in said
    assert "about 3.0 bushels" in said and "look up your county's frost depth" in said


@pytest.mark.parametrize("words", ["what is a root cellar", "my basement is a root cellar", "how do I build a root cellar?",
                                   "how much does a root cellar kit cost", "the dog buried a bone by the freezer"])
def test_what_one_is_a_kit_or_a_basement_gets_nothing_here(words):
    assert rc.rig_cellar(words) is None
    assert (assistant_turn._own_tool_for(SimpleNamespace(), words) or ("",))[0] != "rig_cellar"


@pytest.mark.parametrize("words", ["how do I make a root cellar out of an old chest freezer",
                                   "could I bury a 55 gallon drum to store potatoes"])
def test_making_one_reaches_rig_cellar(words):
    assert assistant_turn._own_tool_for(SimpleNamespace(), words)[0] == "rig_cellar"


def test_the_cellar_is_on_the_salvage_tab_and_in_the_junk_pile():
    from core import web_power

    assert "cellar" in [b[0] for b in web_power.SALVAGE_BUILDS]
    assert "Safety first" in web_power.salvage(None, "cellar", "a 55 gallon drum, for potatoes")["answer"]
    assert "cellar" in [b.key for b in junk_pile.BUILDS]


@pytest.mark.parametrize("words, start", [
    ("what can i store in a root cellar", "A root cellar (32 to 40°F, damp) keeps potatoes"),
    ("can i put onions in my root cellar", "Onions never go in a root cellar"),
    ("can apples and potatoes be stored together", "Not together: apples and pears give off ethylene"),
    ("how do i keep carrots all winter without a fridge", "Carrots: 32 to 35°F"),
    ("how do i store potatoes without a basement", "Potatoes: 38 to 40°F"),
    ("how do i store vegetables underground", "A root cellar (32 to 40°F, damp)"),
    ("why are my stored potatoes sprouting", "Stored potatoes sprout when"),
    ("my root cellar is too warm, what do i do", "A root cellar that's too warm"),
    ("how many potatoes will a buried freezer hold", "Safety first: Call 811")])
def test_a_sweep_of_keeping_questions_reaches_rig_cellar_from_its_storage_table(words, start):
    assert assistant_turn._own_tool_for(SimpleNamespace(), words)[0] == "rig_cellar"
    assert rc.rig_cellar(words).startswith(start)


@pytest.mark.parametrize("words", ["how do I keep my chickens warm all winter", "my seeds are sprouting",
                                   "how do i keep my pipes from freezing all winter", "we stored the boxes together",
                                   "i went without a fridge for a week", "the underground railroad"])
def test_winter_and_underground_words_about_anything_else_stay_out_of_rig_cellar(words):
    assert (assistant_turn._own_tool_for(SimpleNamespace(), words) or ("",))[0] != "rig_cellar"


@pytest.mark.parametrize("words", ["i have an old freezer that doesnt work, what can i do with it",
                                   "we have a stack of pallets, what can we build with them",
                                   "i have an old sliding glass door, what can i make with it"])
def test_a_dead_freezer_pallets_or_a_glass_door_asked_about_reach_the_parts_card(words):
    assert assistant_turn._own_tool_for(SimpleNamespace(), words)[0] == "salvage_part"


def test_a_broken_freezer_asked_about_as_a_repair_never_reaches_the_parts_card():
    assert (assistant_turn._own_tool_for(SimpleNamespace(), "my freezer is broken what do i do") or ("",))[0] \
        != "salvage_part"
