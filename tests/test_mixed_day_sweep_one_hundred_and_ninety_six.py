"""A hundred-and-ninety-sixth mixed day (2026-12-18): an evening at home.

What it is: sweep 196 sent 30 evening sentences through whole turns. "Turn off the lights" and "did I lock the
shop" went to the model, which could say it had done or seen what MIA can't; "how many eggs this week" and "what do
I need to do before bed" went to the model too.
What it does: checks core/home_control_said (switching or locking the house is said plainly as not hers to do, with
the reminder she can set; a how-to or "lock in the price" is never this), and the routes for the eggs laid (get_eggs,
even with no flock yet: it says so; "how many eggs this week?" stays the egg count's direct look-up,
tests/test_hundred_sixtieth_sweep.py) and what's left tonight (get_today). How: the module's `answer`
directly, and `_own_tool_for` on the whole app's context (tests/live_model_check).
"""

import pytest

from core.home_control_said import answer


@pytest.mark.parametrize("said", ["turn off the lights", "turn the lights off in the kitchen", "lock the front door",
                                  "can you turn up the heat?", "set the thermostat to 68", "switch on the fan"])
def test_switching_or_locking_the_house_is_said_as_not_hers(said):
    assert answer(said).startswith("I can't switch or lock anything in the house from here")


def test_did_i_lock_it_is_said_as_unknown_with_a_reminder_offered():
    said = answer("did I lock the shop?")
    assert said.startswith("I can't tell from here: nothing in MIA watches the shop.")
    assert "remind me every night at 9 to lock the shop" in said


@pytest.mark.parametrize("said", ["how do I turn off the water to the house", "turn off the water", "lock in the price",
                                  "did I lock in the rate"])
def test_what_isn_t_the_house_s_switches_is_left_alone(said):
    assert answer(said) is None


@pytest.fixture(scope="module")
def ctx():
    """The whole app's context."""
    from tests import live_model_check

    return live_model_check._build_context()


@pytest.mark.parametrize("said,tool", [("how many eggs did the hens lay today", "get_eggs"),
                                       ("what do I need to do before bed", "get_today"),
                                       ("what's left tonight", "get_today")])
def test_the_evening_s_questions_have_their_tools(ctx, said, tool):
    from core.assistant_turn import _own_tool_for

    assert _own_tool_for(ctx, said)[0] == tool
