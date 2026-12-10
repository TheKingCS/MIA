"""A sweep of everyday salvage questions (2026-12-10): each one reaches the code that answers it.

Forty questions about rigging salvaged parts went through whole turns with a stubbed model; these are the
ones that went to the model though the code could answer them (DEC-0310). Each is routed by
`core.assistant_turn._own_tool_for`, so the gates in that function run too, and a few that belong to
nobody's salvage tools are checked to stay away.
"""
from types import SimpleNamespace

import tools.cloud_tests as ct

ct.stub_missing()

from core import assistant_turn as at, improvise, salvage_parts  # noqa: E402

ROUTED = [
    ("I've got an old truck, can I use its water pump for my well? the water is 25 ft down", "rig_water"),
    ("could I build a ram pump? my creek drops 6 feet across the property", "rig_water"),
    ("how do I get water from my well with no power?", "rig_water"),
    ("how do I pump water uphill without electricity?", "rig_water"),
    ("how much power could I get from pedaling?", "rig_pedal"),
    ("how do I heat water with the sun?", "rig_hot_water"),
    ("is it safe to cut open a propane tank?", "salvage_part"),
    ("can I use old laptop batteries for a power bank?", "salvage_part"),
    ("I have a 275 gallon tote, what can I use it for?", "salvage_part"),
    ("what can I use an old washing machine for?", "salvage_part"),
]

AWAY = ["what can I use for dinner?", "can I use the car tomorrow?", "how much did I spend on my bike?",
        "I have a meeting at 3, what can I use for notes?", "how much is a new bicycle?"]


def _routed(said):
    """The name of the tool `_own_tool_for` picks for these words, or None."""
    hit = at._own_tool_for(SimpleNamespace(), said)
    return hit[0] if hit else None


def test_each_salvage_question_from_the_sweep_reaches_the_tool_that_answers_it():
    for said, tool in ROUTED:
        assert _routed(said) == tool, said


def test_everyday_questions_that_only_sound_like_salvage_stay_with_their_own_tools():
    for said in AWAY:
        assert _routed(said) not in ("rig_water", "rig_pedal", "rig_hot_water", "salvage_part",
                                     "salvage_from_parts"), said


def test_water_with_no_power_names_the_ways_that_need_none():
    said = improvise.rig_water("how do I get water from my well with no power?")
    assert said and "ram pump" in said and "bucket" in said


def test_plural_car_batteries_and_a_whole_washing_machine_are_parts_she_knows():
    keys = [p.key for p in salvage_parts.find("two car batteries and an old washing machine")]
    assert "car_battery" in keys and "washer_motor" in keys
