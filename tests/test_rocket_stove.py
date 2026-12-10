"""
tests.test_rocket_stove
=========================

A rocket cookstove from salvage (core/rocket_stove.py, DEC-0310 S5): its sizes and a boil's wood worked out in code;
the safety stops said first (outdoors only, no galvanized steel or concrete in the fire, an old propane tank made
safe before it's cut, sharp edges, the footing); each part's place in the stove or why it stays out of the fire;
the new stove parts found by their names and never "10 cans of beans"; and the routes that bring his words here,
never what a rocket stove is, one indoors, or a bare "how do I build one?" (the general answer's).
"""

from types import SimpleNamespace

import pytest

from core import assistant_turn
from core import rocket_stove as rs
from core import salvage_parts as sp


def test_the_stoves_sizes_and_a_boils_wood_match_the_usual_figures():
    assert rs.sizes(4) == {"tube": 4, "tunnel": 8, "riser": 16, "feed": 8, "gap": 1}
    assert rs.wood_for_boil(1) == pytest.approx(0.53, abs=0.02)
    assert rs.wood_for_boil(1, rs.OPEN_FIRE_SHARE) == pytest.approx(3 * rs.wood_for_boil(1))


def test_the_stove_parts_are_found_by_their_names_and_never_cans_of_food():
    assert [p.key for p in sp.find("coffee cans and some bricks")] == ["steel_can", "bricks"]
    assert [p.key for p in sp.find("cinder blocks, a galvanized bucket and an old propane tank")] == \
        ["cinder_block", "galvanized_steel", "propane_tank"]
    assert sp.find("10 cans of beans") == []


def test_a_can_stove_says_its_safety_first_and_its_sizes():
    said = rs.rig_rocket("could I build a rocket stove out of coffee cans")
    assert said.startswith("Safety first") and "outdoors only" in said and "galvanized" in said
    assert "razor sharp" in said and "riser at least 16 in" in said and "0.5 lb of dry sticks" in said


def test_cinder_blocks_and_galvanized_steel_are_kept_out_of_the_fire_and_a_propane_tank_made_safe():
    said = rs.rig_rocket("can I make a rocket stove from cinder blocks and a galvanized bucket")
    assert "outside the fire only, never the fire's own walls" in said
    said = rs.rig_rocket("how would I make a rocket stove from an old propane tank with 5 inch pipe")
    assert "filled to the brim with water" in said and "riser at least 20 in" in said


@pytest.mark.parametrize("words", ["what is a rocket stove", "can I put a rocket stove in my cabin",
                                   "how much does a rocket stove cost", "how do I build a rocket stove?"])
def test_what_one_is_one_indoors_or_a_bare_how_to_gets_nothing_here(words):
    assert rs.rig_rocket(words) is None
    assert (assistant_turn._own_tool_for(SimpleNamespace(), words) or ("",))[0] != "rig_rocket"


@pytest.mark.parametrize("words", ["could I build a rocket stove out of coffee cans",
                                   "how do I build a rocket stove with bricks"])
def test_making_one_reaches_rig_rocket(words):
    assert assistant_turn._own_tool_for(SimpleNamespace(), words)[0] == "rig_rocket"
