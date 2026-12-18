"""A hundred-and-seventy-third mixed day (2026-12-18): the garden, asked about.

What it is: "how do I overwinter rosemary", "my zucchini flowers fall off without fruit" and "what do I do with green
tomatoes at the end of the season" went to the model, each with a row in core/crop_growing. What it does: checks each
goes to `grow_rule` and gets its row, that green tomatoes rotting stay the kitchen's and a fried green tomato recipe
isn't taken, and that "how do I ripen bananas" or "overwinter my bees" isn't the garden's. How: through
`_own_tool_for` and `grow_rule`.
"""

from types import SimpleNamespace

import pytest

from core.assistant_turn import _own_tool_for
from core.crop_growing import grow_rule


@pytest.mark.parametrize("said, start", [("how do I overwinter rosemary", "Rosemary in winter"),
                                         ("my zucchini flowers fall off without fruit", "Squash flowers falling"),
                                         ("what do I do with green tomatoes at the end of the season",
                                          "Green tomatoes ripening indoors"),
                                         ("how do I ripen green tomatoes", "Green tomatoes ripening indoors")])
def test_each_garden_question_goes_to_its_row(said, start):
    assert _own_tool_for(SimpleNamespace(), said) == ("grow_rule", True)
    assert grow_rule(None, said).startswith(start)


@pytest.mark.parametrize("said", ["my green tomatoes are rotting", "how do I make fried green tomatoes",
                                  "how do I ripen bananas", "how do I overwinter my bees"])
def test_rotting_frying_bananas_and_bees_are_not_the_gardens(said):
    assert _own_tool_for(SimpleNamespace(), said) != ("grow_rule", True)
