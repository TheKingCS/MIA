"""A two-hundred-and-eighty-sixth mixed day (2026-12-21): the morning.

What it is: sweep 286 found "what's the first thing I should do today", "what's my top priority today", "how many
things are due today" and "did I sleep well" going to the model.
What it does: checks the first three reach her day (get_today, overdue first) and "did I sleep well" reaches her sleep
log. How: `_own_tool_for` on the whole app's context and `_SLEEP_ASK`.
"""

from core import assistant_turn as turn
from tests import live_model_check


def test_the_morning_s_first_thing_is_her_day():
    context = live_model_check._build_context()
    for said in ("what's the first thing I should do today", "what's my top priority today",
                 "how many things are due today", "what are my priorities for today"):
        found = turn._own_tool_for(context, said)
        assert found is not None and found[0] == "get_today", said


def test_did_i_sleep_well_is_her_sleep_log():
    assert turn._SLEEP_ASK.match("did I sleep well")
    assert turn._SLEEP_ASK.match("did I sleep enough last night")
    assert not turn._SLEEP_ASK.match("did I sleep through the alarm")
