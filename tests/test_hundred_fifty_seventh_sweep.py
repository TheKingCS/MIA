"""
tests.test_hundred_fifty_seventh_sweep
========================================

His health asked plainly (a sweep, 2026-12-03): "how did I sleep last night?" and "how much do I weigh?" went to the
model. Now the first is his sleep record (get_health) and the second his weight's trend (weight_trend), the last
weigh-in first. ("I practiced guitar for 30 minutes" was already logged on a started path; with none started it is
noted as done.)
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
