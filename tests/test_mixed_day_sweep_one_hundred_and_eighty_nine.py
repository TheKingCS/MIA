"""A hundred-and-eighty-ninth mixed day (2026-12-18): hobbies and downtime.

What it is: of thirty hobby sentences, twenty-one went to the model. Most were his to choose (a movie, a hobby, a
rainy day, "I'm bored") and stay the model's; four had his own records behind them. "I went fishing today and caught
3 bass" wasn't read as a catch (only "I caught 3 bass" was), and "how much did I practice guitar this week", "what
should I practice on guitar today" and "how long have I been learning guitar" never reached the learning tools.
What it does: checks the catch said after "went fishing" (core/catch_actions `_CATCH`; "yesterday" stays the
model's, never kept as today's), the practice and learning questions routed to learning_progress and practice_today
(a course not started is the tools' own "not started yet"), and that "how's my day going?" is still no course's. How:
through the turn's own routes and replies on the whole app's context (tests/live_model_check).
"""

import pytest

from core import assistant_turn as turn
from core import catch_actions


@pytest.fixture()
def context():
    """The whole app's context, no learning path started."""
    from tests import live_model_check

    return live_model_check._build_context()


def test_a_catch_said_after_went_fishing_is_read():
    assert catch_actions.parse("I went fishing today and caught 3 bass") == {"species": "bass", "count": 3}
    assert catch_actions.parse("went fishing and caught 2 crappie today") == {"species": "crappie", "count": 2}
    assert catch_actions.parse("we went fishing this morning, caught a 4 pound catfish")["weight"] == 4.0
    assert catch_actions.parse("I went fishing yesterday and caught 3 bass") is None
    assert catch_actions.parse("I went fishing today") is None


def test_practice_and_learning_questions_reach_the_learning_tools(context):
    assert turn._own_tool_for(context, "how much did I practice guitar this week") == ("learning_progress", True)
    assert turn._own_tool_for(context, "how long have I been learning guitar") == ("learning_progress", True)
    assert turn._own_tool_for(context, "what should I practice on guitar today") == ("practice_today", True)
    assert turn._own_tool_reply(context, "what should I practice on guitar today").startswith('Say "start Guitar"')
    assert turn._own_tool_for(context, "how's my day going") is None
