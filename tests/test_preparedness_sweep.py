"""A preparedness sweep (2026-12-11): forty questions about storms, outages, stored water and food, generators and
getting out went through whole turns with a stubbed model; 16 had gone to the model, and "how do I prepare for a
wildfire?" set off the emergency floor's "get out now". Each now reaches core/offgrid_rules' PREPARE rows (a go-bag,
a power outage, a generator's safety and place, a tornado (core/storm_ready's words), a flood, an earthquake, water
in the wild, propane, how much food and what lasts, rotating it, a winter car kit, a family plan, documents,
batteries, getting ready for wildfire), and planning for a wildfire, said alone, is planning; a fire near or coming
still reaches the floor (tests/test_first_aid_floor_never_misses).
"""

from types import SimpleNamespace

import tools.cloud_tests as ct

ct.stub_missing()

from core import assistant_turn as at, first_aid_floor, offgrid_rules, storm_ready  # noqa: E402

PREPARED = [
    "how do I make a bug out bag?",
    "what should I do in a power outage?",
    "how do I safely use a generator?",
    "where should I put my generator?",
    "what do I do in a tornado?",
    "what do I do in a flood?",
    "what do I do in an earthquake?",
    "how do I find water in the wild?",
    "how do I store propane safely?",
    "how much food should I store?",
    "what food lasts the longest?",
    "how do I rotate my food storage?",
    "what should I have in my car for winter?",
    "how do I make a family emergency plan?",
    "what documents should I keep in an emergency?",
    "how do I store batteries?",
    "how do I prepare for a wildfire?",
    "how do I protect my house from wildfire?"
]
AWAY = [
    "how do I store my photos?",
    "how do I make a bag?",
    "what do I do in a meeting?",
    "how do I find water in my basement?",
    "how do I rotate my tires?",
    "how do I rotate a pdf?",
    "what should I have for dinner?",
    "how do I make a plan for my week?",
    "how much food should I feed my dog?"
]


def _routed(said):
    """The name of the tool `_own_tool_for` picks for these words, or None."""
    hit = at._own_tool_for(SimpleNamespace(), said)
    return hit[0] if hit else None


def test_each_preparedness_question_from_the_sweep_reaches_the_offgrid_table_and_gets_an_answer():
    for said in PREPARED:
        assert _routed(said) == "offgrid_rule", said
        assert offgrid_rules.offgrid_rule(None, said), said


def test_questions_that_only_sound_like_them_stay_away():
    for said in AWAY:
        assert _routed(said) != "offgrid_rule", said


def test_planning_for_a_wildfire_said_alone_is_not_an_emergency_but_a_fire_near_still_is():
    assert first_aid_floor.detect("how do I prepare for a wildfire?") is None
    assert first_aid_floor.detect("how do I protect my house from wildfire?") is None
    assert first_aid_floor.detect("theres a wildfire coming toward us")
    assert first_aid_floor.detect("how do I prepare for a wildfire, it is a mile away")


def test_the_preparedness_answers_put_their_dangers_in():
    rule = lambda said: offgrid_rules.offgrid_rule(None, said)  # noqa: E731
    assert "20 feet" in rule("how do I safely use a generator?") and "garage" in rule("where should I put my generator?")
    assert "backfeeds" in rule("how do I safely use a generator?")
    assert rule("what do I do in a tornado?").endswith(storm_ready.TORNADO_NOW)
    assert "turn around, don't drown" in rule("what do I do in a flood?")
    assert "drop, cover and hold on" in rule("what do I do in an earthquake?")
    assert "boil it" in rule("how do I find water in the wild?")
    assert "never indoors" in rule("how do I store propane safely?")
    assert "carbon monoxide" in rule("what should I have in my car for winter?")
    assert "get out and call your emergency number" in rule("how do I prepare for a wildfire?")
    for said in PREPARED:
        assert "911" not in rule(said), said
