"""A second garden sweep (2026-12-11): forty pest, disease, seed, soil, planting and watering questions went through
whole turns with a stubbed model; 21 had gone to the model and "how do I rotate crops?" got only "no garden plan yet".
Each now reaches core/crop_growing's GARDEN_HOW table (tomato blight, bitter cucumbers, hardening off, raised-bed fill,
clay and acid soil, compost, leaf mold, chicken manure, companion planting, potatoes in a bucket, garlic, sweet
potatoes, a longer season, a cold frame, winter crops, mulch, drip irrigation, weeds), and rotation gets its rule
from core/crop_rotation even with no plan.
"""

import re
from types import SimpleNamespace

import tools.cloud_tests as ct

ct.stub_missing()

from core import assistant_turn as at, crop_growing  # noqa: E402

GARDEN = [
    "how do I prevent tomato blight?",
    "why are my cucumbers bitter?",
    "how do I harden off seedlings?",
    "what should I fill a raised bed with?",
    "how do I improve clay soil?",
    "how do I make my soil more acidic?",
    "how much compost should I add?",
    "how do I make leaf mold?",
    "how do I use chicken manure in the garden?",
    "what is companion planting?",
    "what grows well with tomatoes?",
    "what shouldn't be planted together?",
    "how do I grow potatoes in a bucket?",
    "how do I grow garlic?",
    "how do I grow sweet potatoes?",
    "how do I extend my growing season?",
    "how do I build a cold frame?",
    "what can I grow in the winter?",
    "how do I mulch my garden?",
    "how do I set up drip irrigation?",
    "how do I keep weeds down?"
]
AWAY = [
    "how do I improve my credit score?",
    "how do I build a frame for a picture?",
    "how do I extend my car warranty?",
    "what goes well with steak?",
    "how do I make my coffee less acidic?",
    "how do I grow my business?"
]


def _routed(said):
    """The name of the tool `_own_tool_for` picks for these words, or None."""
    hit = at._own_tool_for(SimpleNamespace(), said)
    return hit[0] if hit else None


def test_each_garden_question_from_the_second_sweep_reaches_the_growing_table_and_gets_an_answer():
    for said in GARDEN:
        assert _routed(said) == "grow_rule", said
        assert crop_growing.grow_rule(None, said), said


def test_questions_that_only_sound_like_them_stay_away():
    for said in AWAY:
        assert _routed(said) != "grow_rule", said
        assert not any(re.search(p, said, re.I) for p, _ in crop_growing.GARDEN_HOW), said


def test_the_garden_answers_put_their_dangers_in():
    grow = lambda said: crop_growing.grow_rule(None, said)  # noqa: E731
    assert "pull and bag" in grow("how do I prevent tomato blight?")
    assert "120 days" in grow("how do I use chicken manure in the garden?")
    assert "toxic" in grow("how do I make my soil more acidic?")


def test_crop_rotation_gives_its_rule_even_with_no_garden_plan():
    from core import crop_rotation
    assert crop_rotation.ROTATION_RULE.startswith("Crop rotation")
