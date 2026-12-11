"""A sweep of the house's systems (2026-12-11): forty septic, water heater, well, furnace, chimney, plumbing and
electrical questions went through whole turns with a stubbed model; 20 had gone to the model. Each now reaches
core/house_fixes (what never goes in a septic system, finding the tank and its failing signs, flushing a water heater,
its noises and elements, a furnace short cycling, cleaning a chimney, a sump pump, a well's pressure switch and tank,
finding a water leak, a door knob, a running faucet, a light fixture, a ceiling fan, humidity, keeping mice out,
sealing windows), each with the power off, the gas smell or the pro said where it matters.
"""

from types import SimpleNamespace

import tools.cloud_tests as ct

ct.stub_missing()

from core import assistant_turn as at, house_fixes  # noqa: E402

HOUSE = [
    "what can't go in a septic system?", "how do I find my septic tank?", "signs my septic is failing",
    "how do I flush a water heater?", "why is my water heater making noise?", "how do I replace a water heater element?",
    "why is my furnace short cycling?", "how do I clean a chimney?", "how do I check my sump pump?",
    "how do I adjust a pressure switch?", "how do I replace a pressure tank?", "how do I find a water leak?",
    "how do I replace a door knob?", "how do I fix a running faucet?", "how do I replace a light fixture?",
    "how do I install a ceiling fan?", "how do I lower humidity in my house?", "how do I keep mice out of my house?",
    "how do I seal windows for winter?",
]
AWAY = ["how do I find a leak in my tire?", "how do I find my keys?", "how do I flush the cache?",
        "how do I install a fan for my computer?", "how do I lower my blood pressure?"]


def _routed(said):
    """The name of the tool `_own_tool_for` picks for these words, or None."""
    hit = at._own_tool_for(SimpleNamespace(), said)
    return hit[0] if hit else None


def test_each_home_systems_question_from_the_sweep_reaches_the_house_table_and_gets_an_answer():
    for said in HOUSE:
        assert _routed(said) == "house_fix", said
        assert house_fixes.house_fix(None, said), said


def test_questions_that_only_sound_like_them_stay_away():
    for said in AWAY:
        assert _routed(said) != "house_fix", said


def test_the_home_systems_answers_put_their_dangers_in():
    fix = lambda said: house_fixes.house_fix(None, said)  # noqa: E731
    assert "gases kill in minutes" in fix("how do I find my septic tank?")
    assert "burns out its elements" in fix("how do I flush a water heater?")
    assert "tested dead" in fix("how do I replace a water heater element?")
    assert "get out" in fix("why is my furnace short cycling?")
    assert "tested dead" in fix("how do I adjust a pressure switch?")
    assert "rated for a fan" in fix("how do I install a ceiling fan?")
    assert "an electrician" in fix("how do I replace a light fixture?")
