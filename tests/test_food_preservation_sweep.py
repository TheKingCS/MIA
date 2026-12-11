"""A food preservation sweep (2026-12-11): forty questions about canning, drying, freezing and storing food through whole turns; ten had gone to the model.

What it does: checks each now reaches code with its own answer: core/kitchen_making.py (which foods need a pressure
canner, botulism, runny jam, oxygen absorbers, blanching times, freezer burn, and freezing tomatoes on its older row), core/canning_times.py
(the lemon juice in canned tomatoes), core/kitchen_sums.py (jerky's temperature, what a root cellar is). Also that
botulism's signs say to call your emergency number, that oxygen absorbers warn off moist food, and that a garden
frost on the tomatoes is never the freezing answer. How: `_own_tool_for` for the route, each module's own function
for the answer.
"""
from types import SimpleNamespace

import pytest

import tools.cloud_tests as ct

ct.stub_missing()

from core import canning_times, kitchen_making, kitchen_sums  # noqa: E402
from core.assistant_turn import _own_tool_for  # noqa: E402

ANSWER = {"making_food": lambda said: kitchen_making.making_food(None, said),
          "canning_time": lambda said: canning_times.say(None, said),
          "jerky_time": lambda said: kitchen_sums.jerky_time(None, said),
          "root_cellar": lambda said: kitchen_sums.root_cellar(None, said)}

ROUTED = {
    "what foods need a pressure canner?": ("making_food", "Pressure canning is"),
    "what is botulism?": ("making_food", "Botulism is a"),
    "why is my jam runny?": ("making_food", "Runny jam: give"),
    "how much lemon juice in canned tomatoes?": ("canning_time", "Whole tomatoes (whole"),
    "what temperature to dehydrate jerky?": ("jerky_time", "Jerky: slice the"),
    "what are oxygen absorbers for?": ("making_food", "Oxygen absorbers are"),
    "how long do I blanch green beans?": ("making_food", "Blanching times in"),
    "how do I prevent freezer burn?": ("making_food", "Preventing freezer burn:"),
    "how do I freeze tomatoes?": ("making_food", "Yes, tomatoes freeze"),
    "what is a root cellar?": ("root_cellar", "A root cellar")
}


@pytest.mark.parametrize("said", sorted(ROUTED))
def test_each_food_preservation_question_gets_its_own_answer(said):
    tool, start = ROUTED[said]
    assert _own_tool_for(SimpleNamespace(), said) == (tool, True)
    assert ANSWER[tool](said).startswith(start)


def test_botulism_and_oxygen_absorbers_say_their_warnings():
    assert "your emergency number" in kitchen_making.making_food(None, "what is botulism?")
    assert "moist food" in kitchen_making.making_food(None, "what are oxygen absorbers for?")


def test_a_frost_on_the_tomatoes_is_never_the_freezing_answer():
    answer = kitchen_making.making_food(None, "will tonight's frost freeze my tomato plants?") or ""
    assert not answer.startswith("Yes, tomatoes freeze")
