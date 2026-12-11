"""
tests.test_crop_rotation
==========================

Next year's beds, rotated (core/crop_rotation.py): each bed's family is the one with the most room in it (greens and
herbs set none); the next family follows the four-step order, legumes to brassicas to roots to fruiting and round;
a bed whose newest plan repeats last plan's family is named; beds going the same way said together; by voice,
with a crop's own rule when he names one and with no plan yet, the rotation rule and how to make one (the rule since a
second garden sweep, 2026-12-11).
"""

from __future__ import annotations

from types import SimpleNamespace as E

from core import crop_rotation


def _plan(created, crops, status="confirmed"):
    """A garden plan of two 4 by 8 beds."""
    beds = [{"name": "Bed 1", "length_ft": 8, "width_ft": 4}, {"name": "Bed 2", "length_ft": 8, "width_ft": 4}]
    return E(kind="garden", status=status, beds=beds, crops=crops, created_at=created)


def test_each_family_is_followed_by_the_next_and_greens_set_none():
    assert [crop_rotation.next_family(f) for f in crop_rotation.ORDER] == ["brassicas", "roots", "fruiting", "legumes"]
    fams = crop_rotation.bed_families(
        _plan("", []).beds, [{"crop": "tomato", "bed": "Bed 1", "sqft": 20}, {"crop": "basil", "bed": "Bed 1"},
                             {"crop": "lettuce", "bed": "Bed 2"}])
    assert fams["Bed 1"][0] == "fruiting" and fams["Bed 2"][0] == ""


def test_next_years_beds_come_from_the_newest_plan_and_a_repeat_is_named():
    old = _plan("2025-04-01", [{"crop": "tomato", "bed": "Bed 1"}, {"crop": "bean_bush", "bed": "Bed 2"}])
    new = _plan("2026-04-01", [{"crop": "pepper", "bed": "Bed 1"}, {"crop": "cabbage", "bed": "Bed 2"}])
    dropped = _plan("2026-06-01", [{"crop": "carrot", "bed": "Bed 1"}], status="dropped")
    context = E(project_plans=E(plans={"a": old, "b": new, "c": dropped}))
    beds = {b["bed"]: b for b in crop_rotation.rotation(context)}
    assert beds["Bed 1"]["next"] == "legumes" and beds["Bed 2"]["next"] == "roots"
    assert crop_rotation.repeats(context) == [{"bed": "Bed 1", "family": "fruiting"}]
    said = crop_rotation.say(context)
    assert said.startswith("Next year: Bed 1 (now peppers): beans or peas, since they put nitrogen back")
    assert "Bed 1 grows fruiting two years running" in said


def test_with_no_garden_plan_it_gives_the_rule_says_how_to_make_one_and_a_crop_named_gets_its_rule():
    said = crop_rotation.say(E(project_plans=E(plans={})))  # the rule first since a second garden sweep (2026-12-11)
    assert said.startswith("Crop rotation") and "Plan this year's garden on the Planner" in said
    said = crop_rotation.say(E(project_plans=E(plans={})), "can I plant tomatoes where they were last year?")
    assert said.startswith("Better not: tomatoes are in the fruiting family") and "early blight" in said


def test_beds_with_the_same_next_family_are_said_together():
    assert crop_rotation._beds_said(["Bed 1", "Bed 2", "Bed 3", "Bed 5", "Bed 7", "Bed 8"]) == "Beds 1-3, 5, 7-8"
    assert crop_rotation._beds_said(["North bed", "South bed"]) == "North bed, South bed"
