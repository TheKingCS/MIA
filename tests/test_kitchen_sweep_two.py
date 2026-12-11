"""A kitchen sweep (2026-12-11): forty canning, fermenting, baking, storing and cooking questions went through whole
turns with a stubbed model; 12 had gone to the model. Each now reaches core/kitchen_making's last rows (sauerkraut
gone slimy, soft pickles, dense bread, blanching before freezing, flour and rice stored long-term, water-glassed
eggs, jam without pectin, ghee, kombucha, a smoked brisket, a sharpened knife), each with its safety said.
"""

from types import SimpleNamespace

import tools.cloud_tests as ct

ct.stub_missing()

from core import assistant_turn as at, kitchen_making  # noqa: E402

KITCHEN = [
    "why is my sauerkraut slimy?",
    "why are my pickles soft?",
    "why is my bread dense?",
    "do I need to blanch vegetables before freezing?",
    "how do I store flour long term?",
    "how do I store rice long term?",
    "how do I water glass eggs?",
    "how do I make jam without pectin?",
    "how do I make ghee?",
    "how do I make kombucha?",
    "how do I smoke a brisket?",
    "how do I sharpen a kitchen knife?"
]
AWAY = [
    "why is my dog so soft?",
    "how do I store photos long term?",
    "why is my phone heavy?",
    "how do I sharpen my skills?",
    "how do I smoke less?",
    "why are my kids so slimy?",
    "how do I sharpen a pencil?",
    "how do I make jam session plans?",
    "how do I store wine long term?"
]


def _routed(said):
    """The name of the tool `_own_tool_for` picks for these words, or None."""
    hit = at._own_tool_for(SimpleNamespace(), said)
    return hit[0] if hit else None


def test_each_kitchen_question_from_the_sweep_reaches_the_making_table_and_gets_an_answer():
    for said in KITCHEN:
        assert _routed(said) == "making_food", said
        assert kitchen_making.making_food(None, said), said


def test_questions_that_only_sound_like_them_stay_away():
    for said in AWAY:
        assert _routed(said) != "making_food", said
        assert kitchen_making.making_food(None, said) is None, said


def test_the_kitchen_answers_put_their_dangers_in():
    make = lambda said: kitchen_making.making_food(None, said)  # noqa: E731
    assert "Throw it out: don't taste" in make("why is my sauerkraut slimy?")
    assert "Never cut the vinegar" in make("why are my pickles soft?")
    assert "not tested by the USDA" in make("how do I water glass eggs?")
    assert "Lime is caustic" in make("how do I water glass eggs?")
    assert "Never home-can butter or ghee" in make("how do I make ghee?")
    assert "throw it all out" in make("how do I make kombucha?")
    assert "can burst" in make("how do I make kombucha?")
    assert "never your thumb" in make("how do I sharpen a kitchen knife?")
