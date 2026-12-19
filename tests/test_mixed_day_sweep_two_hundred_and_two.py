"""A two-hundred-and-second mixed day (2026-12-19): planning the garden in winter.

What it is: sweep 202 put thirty garden-planning sentences through whole turns; most were already answered in code.
"Something is eating my cabbage" went to the model (only "what's eating my cabbage" reached the cabbage worms).
What it does: checks core/garden_trouble answers a cabbage or broccoli eaten by "something" with the cabbage worms,
and that the whole turn's route reaches it. How: `trouble()` and `_own_tool_for` on the whole app's context.
"""

from core import garden_trouble


def test_something_eating_the_cabbage_is_the_cabbage_worms():
    for words in ("something is eating my cabbage", "something's eating the broccoli", "something eating our kale"):
        assert garden_trouble.trouble(words).startswith("Cabbage worms"), words


def test_the_whole_turn_reaches_it():
    from core.assistant_turn import _own_tool_for
    from tests import live_model_check

    found = _own_tool_for(live_model_check._build_context(), "something is eating my cabbage")
    assert found and found[0] == "garden_trouble"
