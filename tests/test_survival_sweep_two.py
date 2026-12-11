"""A survival sweep two (2026-12-11): forty survival and bushcraft questions through whole turns; ten had gone to the model.

What it does: checks each now reaches core/woods_rules.py with its own answer (a ferro rod, the rule of threes, a
survival knife, a quinzhee, water in the desert, a Faraday cage, and the older char cloth, cattails, acorns and
stranded in the cold, now heard as a snowstorm in the car), that the stranded answer says your emergency number,
and that a quinzhee warns of carbon monoxide. How: `_own_tool_for` for the route, `woods_rule` for the answer.
"""
from types import SimpleNamespace

import pytest

import tools.cloud_tests as ct

ct.stub_missing()

from core.assistant_turn import _own_tool_for  # noqa: E402
from core.woods_rules import woods_rule  # noqa: E402

ROUTED = {
    "what is a ferro rod?": "A ferro rod",
    "how do I make a char cloth?": "Char cloth: 100%",
    "what is the rule of threes in survival?": "The survival rule",
    "how do I identify cattails?": "Cattails: young shoots",
    "is acorn edible?": "Acorns are food",
    "what is the best survival knife?": "A good survival",
    "how do I stay warm in a snow storm in my car?": "Stranded in the",
    "how do I build a quinzhee?": "A quinzhee is",
    "how do I find water in the desert?": "Finding water in",
    "what is a faraday cage?": "A Faraday cage"
}


@pytest.mark.parametrize("said", sorted(ROUTED))
def test_each_survival_question_gets_its_own_answer(said):
    assert _own_tool_for(SimpleNamespace(), said) == ("woods_rule", True)
    assert woods_rule(None, said).startswith(ROUTED[said])


def test_the_stranded_and_snow_shelter_answers_say_their_warnings():
    assert "your emergency number" in woods_rule(None, "how do I stay warm in a snow storm in my car?")
    assert "carbon monoxide" in woods_rule(None, "how do I build a quinzhee?")
