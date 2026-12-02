"""
tests.test_forty_eighth_sweep
===============================

A house and yard sweep (2026-12-02): a room's drywall (never a stud wall), a driveway's gravel, a block wall's blocks
and mortar, a roof's shingles, and the rules of thumb (a fence post's depth, tire pressure, outlets on a circuit,
attic insulation), each in code (core/house_sums) where the model had guessed.
"""

from __future__ import annotations

from types import SimpleNamespace

from core import assistant_turn, house_sums


def test_a_room_s_drywall_in_sheets():
    """Walls and ceiling less a door and a window, 10% over; a ceiling height from the words."""
    said = house_sums.drywall_needed(None, "how many sheets of drywall for a 12 by 12 room?")
    assert said.startswith("A 12 by 12 room, 8 ft ceilings: walls 349 sq ft and ceiling 144")
    assert "about 17 sheets of 4x8" in said
    assert house_sums.drywall_needed(None, "how much drywall for a 12 by 14 room with 9 foot ceilings?").startswith(
        "A 12 by 14 room, 9 ft ceilings")


def test_gravel_blocks_and_shingles():
    """A driveway taken 10 ft wide, 4 in deep; a wall's blocks at 1.125 a sq ft; a roof's bundles at 3 a square."""
    assert house_sums.gravel_needed(None, "how much gravel for a 100 foot driveway?").startswith(
        "100 by 10 ft (taken 10 ft wide), 4 in deep: about 12.3 cubic yards, about 17.3 tons")
    assert house_sums.gravel_needed(None, "how much gravel for a 10 by 20 pad 4 inches deep?").startswith(
        "10 by 20 ft, 4 in deep: about 2.5 cubic yards")
    assert house_sums.blocks_needed(None, "how many cinder blocks for a 10 by 10 wall?").startswith(
        "A 10 by 10 ft wall: about 119 8x16 blocks")
    assert house_sums.blocks_needed(None, "how many bags of mortar for 100 blocks?").startswith(
        "100 blocks: about 4 bags of mortar mix")
    assert "about 33 bundles" in house_sums.shingles_needed(None, "how many shingles for a 1000 sq ft roof?")
    assert "30 by 40 footprint" in house_sums.shingles_needed(None, "how many shingles for a 30 by 40 house?")


def test_the_house_questions_route_and_their_lookalikes_do_not():
    """Each reaches its own tool; a drywall question never the stud-wall calculator; city blocks and fallen
    shingles stay the model's."""
    for words, name in (("how many sheets of drywall for a 12 by 12 room?", "drywall_needed"),
                        ("how much gravel for a 100 foot driveway?", "gravel_needed"),
                        ("how many cinder blocks for a 10 by 10 wall?", "blocks_needed"),
                        ("how many bags of mortar for 100 blocks?", "blocks_needed"),
                        ("how many shingles for a 30 by 40 house?", "shingles_needed"),
                        ("how deep should fence posts be?", "house_rule"),
                        ("what pressure should my tires be?", "house_rule"),
                        ("how many outlets can I put on a 15 amp circuit?", "house_rule"),
                        ("how much insulation do I need for my attic?", "house_rule")):
        assert assistant_turn._own_tool_for(SimpleNamespace(), words) == (name, True), words
    for words in ("how many blocks to the store?", "how many shingles fell off?"):
        assert assistant_turn._own_tool_for(SimpleNamespace(), words) is None, words
    from core import assistant_plan_actions

    assert assistant_plan_actions._NOT_MATERIALS.search("how many sheets of drywall for a 12 by 12 room?")


def test_each_rule_of_thumb_answers_its_own_question():
    """The fence post's depth, the door-jamb sticker, the outlets' rule and the attic's R-value."""
    assert house_sums.house_rule("how deep should fence posts be?").startswith("A fence post goes into the ground")
    assert "door jamb" in house_sums.house_rule("what pressure should my tires be?")
    assert "8 on a 15 A" in house_sums.house_rule("how many outlets can I put on a 15 amp circuit?")
    assert "R-49 to R-60" in house_sums.house_rule("how much insulation do I need for my attic?")
    assert house_sums.house_rule("how deep is the pond?") is None
