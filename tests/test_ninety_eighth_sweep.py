"""
tests.test_ninety_eighth_sweep
================================

A daily-records sweep (2026-12-02): "when is my next bill due?", "when is my electric bill due?" and "what bills are
due this week?" went to the model; now they reach list_bills, his bills' own due dates, most urgent first. The bare
"what bills are due?" stays the model's (the everyday corpus).
"""

from __future__ import annotations

from types import SimpleNamespace as E

from core import assistant_turn


def _route(words):
    """The own-tool route his words take, or None."""
    return assistant_turn._own_tool_for(E(), words)


def test_when_a_bill_is_due():
    """Each way of asking when a bill is due reaches list_bills; the bare question and a bill's cost never do."""
    for words in ("when is my next bill due?", "when is my electric bill due?", "what bills are due this week?",
                  "are any bills overdue?", "what bills are coming up?"):
        assert _route(words) == ("list_bills", True), words
    assert _route("what bills are due?") is None
    assert _route("how much is my car insurance?") != ("list_bills", True)
