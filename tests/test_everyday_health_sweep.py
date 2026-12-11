"""An everyday-health sweep (2026-12-11): forty sleep, cold, heart, weight, aches, skin, tick and habit questions went
through whole turns with a stubbed model; 22 had gone to the model. Each now reaches core/body_sums' last rows, usual
guidance and never a diagnosis, with when it's a doctor's and when it's the emergency number said. Stress and
overthinking stay hers to talk through, and a dog's tick is the vet's.
"""

from types import SimpleNamespace

import tools.cloud_tests as ct

ct.stub_missing()

from core import assistant_turn as at, body_sums, first_aid_floor  # noqa: E402

HEALTH = [
    "how do I fall asleep faster?",
    "why do I wake up at 3am?",
    "how do I get over a cold faster?",
    "how do I lower my cholesterol?",
    "how do I lower my blood pressure naturally?",
    "how do I lose weight?",
    "how do I stop snoring?",
    "what helps back pain?",
    "how do I fix my posture?",
    "how do I get rid of a splinter?",
    "how do I quit caffeine?",
    "how do I stop drinking soda?",
    "how do I get rid of a tick?",
    "when should I worry about a tick bite?",
    "what helps muscle cramps?",
    "what should I eat before a workout?",
    "how do I stretch my hamstrings?",
    "how do I get rid of dandruff?",
    "what should I keep in my medicine cabinet?"
]
AWAY = [
    "how do I deal with stress?",
    "how do I stop overthinking?",
    "how do I lose my fear of heights?",
    "how do I lower my car?",
    "how do I get rid of a tick on my dog?",
    "how do I fix my posture in photos of the barn?",
    "how do I quit my job?"
]


def _routed(said):
    """The name of the tool `_own_tool_for` picks for these words, or None."""
    hit = at._own_tool_for(SimpleNamespace(), said)
    return hit[0] if hit else None


def test_each_everyday_health_question_from_the_sweep_reaches_the_body_table_and_gets_an_answer():
    for said in HEALTH:
        assert _routed(said) == "body_rule", said
        assert body_sums.body_rule(said), said


def test_questions_that_only_sound_like_them_stay_away():
    for said in AWAY:
        assert _routed(said) != "body_rule", said


def test_real_emergencies_in_the_same_words_still_reach_the_floor():
    assert first_aid_floor.detect("my back hurts and i can't feel my legs or control my bladder")
    assert first_aid_floor.detect("i got bit by a tick and now my face is swelling and i can't breathe")


def test_the_everyday_health_answers_say_when_it_is_a_doctor_or_an_emergency():
    rule = body_sums.body_rule
    assert "call your emergency number" in rule("what helps back pain?").lower()
    assert "call your emergency number" in rule("how do I lower my blood pressure naturally?").lower()
    assert "a clot" in rule("what helps muscle cramps?")
    assert "30 days" in rule("when should I worry about a tick bite?")
    assert "Never use heat" in rule("how do I get rid of a tick?")
    assert "sleep apnea" in rule("how do I stop snoring?")
    assert "out of children's reach" in rule("what should I keep in my medicine cabinet?")
    for said in HEALTH:
        assert "911" not in rule(said), said
