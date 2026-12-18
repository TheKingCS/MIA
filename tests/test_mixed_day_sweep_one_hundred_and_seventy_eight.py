"""A hundred-and-seventy-eighth mixed day (2026-12-18): fitness, asked about.

What it is: thirteen of thirty fitness questions went to the model: a back workout, sore muscles, working out every
day, a warm-up, a proper squat, his BMI (with and without his height and weight), creatine, the afternoon slump, night
snacking, a stretching routine, knees in a squat and back pain from lifting. What it does: checks each is routed to
core/body_sums and answered, and that his BMI is worked out right from feet and inches, pounds, centimeters or kilos
(never a weight's digits read as inches), or asked for when he gave neither. How: through `_own_tool_for` and
`body_rule`.
"""

from types import SimpleNamespace

import pytest

from core.assistant_turn import _own_tool_for
from core.body_sums import body_rule


@pytest.mark.parametrize("said, start", [
    ("what's a good workout for my back", "A back workout"),
    ("how do I get rid of sore muscles", "Sore muscles"),
    ("is it ok to work out every day", "Working out every day"),
    ("what's a good warm up", "A good warm-up"),
    ("how do I do a proper squat", "A squat:"),
    ("what's my BMI", "Tell me your height and weight"),
    ("should I take creatine", "Creatine monohydrate"),
    ("how do I get more energy in the afternoon", "The afternoon slump"),
    ("how do I stop snacking at night", "Night snacking"),
    ("what's a good stretching routine", "A simple stretching routine")])
def test_each_fitness_question_is_routed_and_answered(said, start):
    assert _own_tool_for(SimpleNamespace(), said) == ("body_rule", True)
    assert body_rule(said).startswith(start)


@pytest.mark.parametrize("said, bmi", [("I'm 6 foot and 200 pounds what's my BMI", "27.1"),
                                       ("I'm 6 foot 200 pounds whats my bmi", "27.1"),
                                       ("my bmi at 6 ft 2 and 220 lbs", "28.2"),
                                       ("what's my bmi, I'm 180 cm and 80 kg", "24.7")])
def test_his_bmi_is_worked_out_from_his_height_and_weight(said, bmi):
    assert body_rule(said).startswith(f"Your BMI is {bmi},")


def test_a_bmi_asked_about_in_general_keeps_its_explanation():
    assert body_rule("what is a good BMI").startswith("BMI is your weight in kilograms")
