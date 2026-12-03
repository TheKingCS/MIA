"""
tests.test_review_of_round_115
================================

A fresh review of commit 0c5afd38 (2026-12-03) found: a lye question about a drain or an oil tank given a soap
recipe (the soap gate let the bare word "oil" through), "what will it need?" sized by a 2x4 asked at the store or by
"2x6 floor joists", a nap ("I just slept 2 hours") put over last night's sleep, and a length of time swapped where
it was how often, an age or a thing's size ("paid every 2 weeks", "a 6 month old pig", "my 2 week vacation"). Each
fixed here.
"""

from __future__ import annotations

from types import SimpleNamespace as E

from core import assistant_turn, follow_through
from core.assistant_plan_actions import size_words


def test_lye_for_a_drain_or_tank_is_never_a_soap_recipe():
    """Only an amount of oil passes the gate, never the bare word."""
    context = E(assistant_actions=E(_actions={"soap_lye_said": 1}))
    for said in ("how much lye for my drain oil clog?", "how much lye do I need to clean my oil tank?"):
        assert assistant_turn._own_tool_for(context, said) is None, said
    assert assistant_turn._own_tool_for(context, "how much lye for 2 pounds of oil?") == ("soap_lye_said", True)


def _materials(monkeypatch, *questions):
    """The materials follow-on's prompt after these questions, or None."""
    asked = []
    monkeypatch.setattr(assistant_turn, "_materials_reply", lambda context, prompt: asked.append(prompt) or "list")
    conversation = E(messages=[E(role="user", content=q) for q in questions + ("what will it need?",)])
    assistant_turn._then_reply(object(), conversation, "what will it need?")
    return asked[0] if asked else None


def test_the_materials_size_is_the_structures_own(monkeypatch):
    """Another question's 2x4 is never the shed's size, and lumber is never a size; a follow-up's size is."""
    assert _materials(monkeypatch, "how much would a 10x12 shed cost?", "how much is a 2x4 at the store?") == (
        "what do I need to build a 10 by 12 shed?")
    assert _materials(monkeypatch, "how much would a shed cost with 2x6 floor joists?") is None
    assert _materials(monkeypatch, "how much does a 10 by 12 shed cost to build?", "what about 12 by 16?") == (
        "what do I need to build a 12 by 16 shed?")
    assert size_words("a 12x16 shed with 2x6 floor joists") == (12.0, 16.0)


def test_a_nap_never_replaces_last_night():
    """"just" or "finally" without "last night" isn't logged; with it, it is."""
    ran = []
    context = E(health=object(), assistant_actions=E(_actions={"log_sleep": 1},
                                                      execute=lambda c, name, args: ran.append(args) or "ran"))
    assert assistant_turn._everyday_reply(context, "I just slept 2 hours") is None
    assert assistant_turn._everyday_reply(context, "I finally slept 3 hours last night") == "ran"
    assert ran == [{"hours": 3.0}]


def test_a_span_that_isnt_a_length_is_never_swapped():
    """How often, an age, or a thing's size stays as said."""
    assert follow_through._span_swap("how much should I save if I get paid every 2 weeks?", "a month") is None
    assert follow_through._span_swap("how much will a 6 month old pig weigh?", "a year") is None
    assert follow_through._span_swap("how many days until my 2 week vacation?", "a month") is None
    assert follow_through._span_swap("how much water for 3 days?", "a week") == "how much water for a week?"
