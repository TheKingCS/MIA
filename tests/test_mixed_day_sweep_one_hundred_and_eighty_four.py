"""A hundred-and-eighty-fourth mixed day (2026-12-18): kitchen measures and conversions.

What it is: of thirty measuring sentences, twelve went to the model, and "how many eggs in a dozen and a half" got
"No flock in MIA yet". The converter had no centimeters or millimeters, so "how many inches is 30 cm" had no unit to
find. What it does: checks a measure halved, doubled or tripled and a recipe's amount scaled (core/kitchen_measures,
said as a cook measures), the kitchen facts (butter's sticks, a gallon of water's weight, sugar by the pound, a
pinch, a dozen and a half), "how many X is Y" and "how long is 90 minutes in hours" conversions (a fraction read),
and centimeters. How: through core/kitchen_measures, core/unit_conversion and `_convert_reply` on the whole app's
context (tests/live_model_check).
"""

import pytest

from core import kitchen_measures


@pytest.mark.parametrize("said, answer", [
    ("what's half of 3/4 cup", "Half of 3/4 cup is 3/8 cup (6 tablespoons)."),
    ("double 2/3 cup", "Double 2/3 cup is 1 1/3 cups."),
    ("I need to triple a recipe that calls for 1/3 cup oil", "Triple 1/3 cup of oil is 1 cup."),
    ("half of 1/3 cup", "Half of 1/3 cup is 2 tablespoons and 2 teaspoons."),
    ("double 3/4 teaspoon", "Double 3/4 teaspoon is 1 1/2 teaspoons."),
    ("how many eggs in a dozen and a half", "A dozen and a half is 18.")])
def test_a_measure_is_scaled_and_said_as_a_cook_measures_it(said, answer):
    assert kitchen_measures.answer(said) == answer


@pytest.mark.parametrize("said, opening", [
    ("how many sticks of butter is a cup", "Butter (US sticks): 1 stick is 1/2 cup"),
    ("how much does a gallon of water weigh", "A US gallon of water weighs about 8.34 lb"),
    ("how many cups is a pound of sugar", "A pound of sugar: granulated about 2 1/4 cups"),
    ("how much is a pinch", "A pinch is about 1/16 teaspoon")])
def test_each_kitchen_fact_is_answered(said, opening):
    assert kitchen_measures.answer(said).startswith(opening)


def test_words_that_are_not_a_measure_are_left_alone():
    assert kitchen_measures.answer("half of the cake") is None
    assert kitchen_measures.answer("double the batch") is None


@pytest.mark.parametrize("said, answer", [
    ("how many inches is 30 cm", "30 Centimeters (cm) = 11.81 Inches (in)"),
    ("how many tablespoons is 1/4 cup", "0.25 US Cups (cup) = 4 US Tablespoons (tbsp)"),
    ("how long is 90 minutes in hours", "90 Minutes (min) = 1.5 Hours (hr)"),
    ("how many yards of fabric is 108 inches", "108 Inches (in) = 3 Yards (yd)")])
def test_a_conversion_said_the_other_way_round_is_worked_out(said, answer):
    from core.assistant_turn import _convert_reply
    from tests import live_model_check

    assert _convert_reply(live_model_check._build_context(), said) == answer
