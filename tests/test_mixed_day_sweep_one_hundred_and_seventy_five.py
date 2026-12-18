"""A hundred-and-seventy-fifth mixed day (2026-12-18): the kitchen, asked about.

What it is: nine of thirty everyday cooking questions went to the model, six with a row already in
core/kitchen_making (a baked potato's time, soda against powder, a floating egg, a new cast iron pan, a dull knife) and
two new (guacamole kept green on the avocado row, a roast's minutes a pound). What it does: checks each is routed and
answered, and that a plain recipe (pancakes from scratch), ideas for leftover rice and a sweet potato (which would get
the russet's answer) are left to the model. How: through `_own_tool_for` and `making_food`.
"""

from types import SimpleNamespace

import pytest

from core.assistant_turn import _own_tool_for
from core.kitchen_making import making_food


@pytest.mark.parametrize("said, start", [
    ("how long do I bake potatoes", "A baked potato"),
    ("how do I keep guacamole from turning brown", "Keeping a cut avocado green"),
    ("how long do I cook a roast per pound", "Roasting time by the pound"),
    ("how many minutes per pound for a turkey", "Roasting time by the pound"),
    ("what's the difference between baking soda and baking powder", "Baking soda and baking powder"),
    ("can I eat an egg that floats", "An egg that floats"),
    ("how do I season a new cast iron pan", "Seasoning cast iron"),
    ("how do I sharpen a dull knife quickly", "Sharpening a kitchen knife")])
def test_each_kitchen_question_is_routed_and_answered(said, start):
    assert _own_tool_for(SimpleNamespace(), said) == ("making_food", True)
    assert making_food(None, said).startswith(start)


@pytest.mark.parametrize("said", ["how do I make pancakes from scratch", "what can I make with leftover rice",
                                  "how long do I bake sweet potatoes"])
def test_a_plain_recipe_ideas_and_a_sweet_potato_are_left_to_the_model(said):
    assert _own_tool_for(SimpleNamespace(), said) != ("making_food", True)
