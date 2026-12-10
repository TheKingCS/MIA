"""
tests.test_water_sweep
========================

A sweep of everyday water questions (2026-12-10): rain barrels, tanks, the first flush, bleach for a tank, creek
water and shock-chlorinating a well had gone to the model. Each now reaches her own code (core/offgrid_rules.py's
rules and roof sums, the bleach tool, the salvaged-parts catalogue), and the figures are worked out in code. Near
misses that aren't these questions stay out.
"""

from __future__ import annotations

from types import SimpleNamespace

import pytest

import tools.cloud_tests as ct

ct.stub_missing()

from core import assistant_turn, offgrid_rules, salvage_parts  # noqa: E402

REACHED = (
    ("is rain barrel water safe to drink", "offgrid_rule"),
    ("can I drink water off an asphalt shingle roof", "offgrid_rule"),
    ("how big a first flush diverter do I need for a 1200 square foot roof", "offgrid_rule"),
    ("how many rain barrels do I need for a 20 by 30 roof", "offgrid_rule"),
    ("how much bleach do I put in a 275 gallon tank", "bleach_for_water"),
    ("how much bleach per gallon of water to make it safe to drink", "bleach_for_water"),
    ("can I drink water from the creek", "offgrid_rule"),
    ("how do I clean a rain barrel", "offgrid_rule"),
    ("my rain barrel has mosquitoes", "offgrid_rule"),
    ("the water in my rain barrel turned green", "offgrid_rule"),
    ("how do I clean my cistern", "offgrid_rule"),
    ("how do I keep my water tank from freezing", "offgrid_rule"),
    ("how do I shock chlorinate my well", "offgrid_rule"),
    ("can I use a trash can as a rain barrel", "salvage_part"),
)


@pytest.mark.parametrize("said,tool", REACHED)
def test_each_everyday_water_question_reaches_her_own_code(said, tool):
    found = assistant_turn._own_tool_for(SimpleNamespace(), said)
    assert found is not None and found[0] == tool, (said, found)


# "the tank" and "the water tank" can be the aquaponics fish tank, where bleach kills the fish
@pytest.mark.parametrize("said", ("how do I fix my roof", "the tank is full", "how often should I clean my roof",
                                  "how do I clean the water tank", "the water in my tank turned green",
                                  "the water in the fish tank turned green"))
def test_near_misses_that_arent_water_questions_stay_out(said):
    found = assistant_turn._own_tool_for(SimpleNamespace(), said)
    assert found is None or found[0] != "offgrid_rule", (said, found)


def test_the_roof_sums_are_worked_out_in_code():
    flush = offgrid_rules.offgrid_rule(None, "how big a first flush diverter do I need for a 1200 square foot roof")
    assert "about 12 gallons" in flush and "about 18 ft" in flush
    barrels = offgrid_rules.offgrid_rule(None, "how many rain barrels do I need for a 20 by 30 roof")
    assert "600 square foot" in barrels and "about 299 gallons" in barrels and "about 6 55-gallon" in barrels
    assert offgrid_rules._roof_sums("how big a first flush diverter do I need") is None  # no roof size, no sum


def test_the_water_answers_keep_their_safety_lines():
    said = lambda words: offgrid_rules.offgrid_rule(None, words)  # noqa: E731
    assert "never put one in water you drink" in said("my rain barrel has mosquitoes")
    assert "confined space" in said("how do I clean a rain barrel")
    assert "boil it a full minute" in said("can I drink water from the creek")
    assert "ammonia" in said("how do I shock chlorinate my well")
    assert "asphalt shingles" in said("can I drink water off an asphalt shingle roof")
    can = salvage_parts.find("can I use a trash can as a rain barrel")[0]
    assert can.key == "trash_can" and any("drinking water" in n for n in can.never_for)
