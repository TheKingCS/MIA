"""
tests.test_hundred_fifty_seventh_sweep
========================================

His health asked plainly (a sweep, 2026-12-03): "how did I sleep last night?" and "how much do I weigh?" went to the
model. Now the first is his sleep record (get_health) and the second his weight's trend (weight_trend), the last
weigh-in first. ("I practiced guitar for 30 minutes" was already logged on a started path; with none started it is
noted as done.) Sweep 158: "how am I doing on my habits?" is his routines' progress and streaks.
"""

from __future__ import annotations

from types import SimpleNamespace as E

from core import assistant_turn


def test_the_words():
    """Last night's sleep and his weight, each to its own answer."""
    assert assistant_turn._SLEEP_ASK.match("how did I sleep last night?")
    for said in ("how much do I weigh?", "what's my weight?", "what did I weigh last?"):
        assert (assistant_turn._own_tool_for(E(assistant_actions=None), said) or (None,))[0] == "weight_trend", said
    assert (assistant_turn._own_tool_for(E(assistant_actions=None), "how much does a cow weigh?") or (None,))[0] != \
        "weight_trend"


def test_his_habits():
    """His habits and streaks are his routines' (sweep 158); a horse's habits never."""
    for said in ("how am I doing on my habits?", "what are my streaks?", "how are my routines going?"):
        assert (assistant_turn._own_tool_for(E(assistant_actions=None), said) or (None,))[0] == \
            "list_household_routines", said
    assert (assistant_turn._own_tool_for(E(assistant_actions=None), "what are my horse's habits?") or (None,))[0] != \
        "list_household_routines"
