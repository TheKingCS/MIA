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
    """Each way of asking when a bill is due reaches list_bills; the bare question, a bill's cost and what's due
    this week without a bill (tasks or school, the review) never do."""
    for words in ("when is my next bill due?", "when is my electric bill due?", "what bills are due this week?",
                  "are any bills overdue?", "what bills are coming up?"):
        assert _route(words) == ("list_bills", True), words
    assert _route("what bills are due?") is None
    # the review: a bill's longer name and other plain ways reach it; "what's due this week" alone could be tasks
    for words in ("when is my credit card bill due?", "which bills are due this week?", "do I have any bills due?"):
        assert _route(words) == ("list_bills", True), words
    for words in ("what's due this week?", "whats due this week", "what's coming due this week?"):
        assert _route(words) != ("list_bills", True), words
    assert _route("how much is my car insurance?") != ("list_bills", True)
