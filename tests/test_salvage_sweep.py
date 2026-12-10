"""A sweep of everyday salvage questions (2026-12-10): each one reaches the code that answers it.

Forty questions about rigging salvaged parts went through whole turns with a stubbed model; these are the
ones that went to the model though the code could answer them (DEC-0310). Each is routed by
`core.assistant_turn._own_tool_for`, so the gates in that function run too, and a few that belong to
nobody's salvage tools are checked to stay away. A second round added a windmill's size and "windy enough" (with a
verdict from his average wind), an alternator's speed, a car-battery bank, a roof's rain, and progress on a build
he started.
"""
from types import SimpleNamespace

import tools.cloud_tests as ct

ct.stub_missing()

import tempfile  # noqa: E402

from core import assistant_turn as at, improvise, paths, salvage_filter_path, salvage_parts  # noqa: E402
from core import salvage_wind_path  # noqa: E402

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
    # the second round
    ("how big should windmill blades be?", "rig_wind"),
    ("is my place windy enough for a windmill?", "rig_wind"),
    ("how many volts does a car alternator need to charge?", "salvage_part"),
    ("how fast does an alternator need to spin?", "salvage_part"),
    ("how do I make a battery bank out of car batteries?", "salvage_part"),
    ("how much rain could my roof catch?", "rain_catchment"),
]

AWAY = ["what can I use for dinner?", "can I use the car tomorrow?", "how much did I spend on my bike?",
        "I have a meeting at 3, what can I use for notes?", "how much is a new bicycle?",
        "how big should my tower be for the antenna?", "how do I make dinner with leftovers?", "how much rain did we get?"]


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


def test_whether_his_place_is_windy_enough_gets_a_verdict_from_his_average_wind():
    assert "about 7 mph or more" in improvise.rig_wind("is my place windy enough for a windmill?")
    assert "weak" in improvise.rig_wind("is my place windy enough for a windmill? we average 5 mph")
    assert "good wind" in improvise.rig_wind("is my place windy enough for a windmill? we average 12 mph")


def test_progress_on_a_salvage_build_he_started_reaches_his_learning_progress_and_only_then():
    book = paths.PathBook(None, data_dir=tempfile.mkdtemp())
    book.start(salvage_wind_path.PROGRAM)
    book.start(salvage_filter_path.PROGRAM)
    started = SimpleNamespace(paths=book)
    for said in ("how far along am I with my windmill?", "what's the next step on my sand filter?"):
        assert at._own_tool_for(started, said) == ("learning_progress", True), said
    none = SimpleNamespace(paths=paths.PathBook(None, data_dir=tempfile.mkdtemp()))
    assert at._own_tool_for(none, "how far along am I with my windmill?") is None

