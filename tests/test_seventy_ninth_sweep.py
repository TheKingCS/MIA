"""
tests.test_seventy_ninth_sweep
================================

What MIA knows about a topic (2026-12-02): "what do you know about goats?" and "what can you tell me about canning?"
list what her own tools answer, from their descriptions (core/capabilities.know_about), said to him ("your shelf",
never "his shelf"); "about goats" had asked which person, "about canning" had gone to the model; "about me" and a topic
no tool answers stay with their own answers.
"""

from __future__ import annotations

from types import SimpleNamespace

from core import assistant_turn, capabilities


def _route(words):
    """The own-tool route his words take, or None."""
    return assistant_turn._own_tool_for(SimpleNamespace(), words)


class _Registry:
    """A registry of three tools, as core/assistant_actions holds them."""

    def __init__(self):
        """The goats' care, canning times and the system's own (never listed)."""
        self._actions = {
            "animal_care": SimpleNamespace(name="animal_care", domain="flock",
                                           description="First steps for the animals' care: goat hooves, bloat."),
            "canning_time": SimpleNamespace(name="canning_time", domain="kitchen",
                                            description="How long to process his canning jars, by his altitude."),
            "what_can_you_do": SimpleNamespace(name="what_can_you_do", domain="system",
                                               description="Everything MIA can do about goats and canning."),
        }


def test_a_topic_lists_her_own_tools_said_to_him():
    """Goats and canning each their tools; the system's own never; "his" said as "your"."""
    context = SimpleNamespace(assistant_actions=_Registry())
    goats = capabilities.know_about(context, "what do you know about goats?")
    assert goats.startswith("About goats") and "goat hooves" in goats and "Everything MIA" not in goats
    canning = capabilities.know_about(context, "what can you tell me about canning?")
    assert "your canning jars, by your altitude" in canning and "his" not in canning
    assert capabilities.know_about(context, "what do you know about quantum physics?") is None
    assert capabilities.know_about(context, "what do you know about it?") is None


def test_the_route_takes_a_topic():
    """The route's shapes; the gate decides by her tools."""
    pattern = next(p for name, p, _w in assistant_turn._OWN_TOOLS if name == "know_about")
    for words in ("what do you know about goats?", "what can you tell me about canning?",
                  "what can you help me with on the homestead?", "what do you have on bees"):
        assert pattern.search(words), words
    assert not pattern.search("what do you know about goats and why are they sick?")
