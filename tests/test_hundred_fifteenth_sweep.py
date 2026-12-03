"""
tests.test_hundred_fifteenth_sweep
====================================

Follow-ups through a whole turn (a sweep, 2026-12-03, tools/turn_probe now continuing a conversation on "> "): "and a
month?" after a water question, "what about 300?" after fence posts for 200 feet, "what about 250?" after a 100-mile
drive, "and a freezer?" after a fridge's panels, and "what will it need?" after a shed's cost all went to the model.
Now core/follow_through.merged swaps a length of time, an appliance, and a bare figure in feet, miles, gallons, acres,
hours or pounds; core/follow_on.kind names "materials"; and the generator route takes "how long does a gallon of gas
run a 2000 watt generator?".
"""

from __future__ import annotations

from types import SimpleNamespace as E

from core import assistant_turn, follow_on, follow_through


def test_a_length_of_time_swapped_for_the_questions_own():
    """"and a month?" for "2 weeks"; a question with no length of time, or two, is left alone."""
    assert follow_through.merged("how much water should I store for 4 people for 2 weeks?", "a month") == (
        "how much water should I store for 4 people for a month?")
    assert follow_through._span_swap("how much water should I store?", "a month") is None
    assert follow_through._span_swap("water for 2 weeks or 3 weeks?", "a month") is None
    assert follow_through._span_swap("water for a month?", "a month") is None
    # a rate is never a length: "a dozen eggs a day" stays a day's (the suite)
    assert follow_through._span_swap("how many hens do I need for a dozen eggs a day?", "2 days") is None
    assert follow_through.merged("how much water should I store for a week?", "2 weeks") == (
        "how much water should I store for 2 weeks?")


def test_an_appliance_swapped_for_the_questions_own():
    """"and a freezer?" for "a fridge"; a thing that isn't an appliance isn't swapped this way."""
    assert follow_through.merged("how many solar panels do I need for a fridge?", "a freezer") == (
        "how many solar panels do I need for a freezer?")
    assert follow_through._appliance_swap("how many solar panels do I need for a fridge?", "a goat") is None


def test_a_bare_number_takes_the_questions_own_unit():
    """"what about 300?" after 200 feet, "what about 250?" after 100 miles."""
    assert follow_through.merged("how many fence posts for 200 feet?", "300") == (
        "how many fence posts for 300 feet?")
    assert follow_through.merged("how much does it cost to drive 100 miles?", "250") == (
        "how much does it cost to drive 250 miles?")


def test_what_will_it_need_is_a_materials_follow_on():
    """The materials list's follow-on, and not a cost or a plain question."""
    for said in ("what will it need?", "and what would it take?", "what materials will it need?",
                 "what's the cut list?", "what do I need for it?"):
        assert follow_on.kind(said) == "materials", said
    assert follow_on.kind("how much will it cost?") != "materials"
    assert follow_on.kind("what will the weather be?") != "materials"


def test_materials_follow_on_uses_the_newest_size(monkeypatch):
    """After a 10 by 12 shed's cost and "what about 12 by 16?", the list is the 12 by 16 shed's."""
    asked = []
    monkeypatch.setattr(assistant_turn, "_materials_reply", lambda context, prompt: asked.append(prompt) or "list")

    said = ["how much does a 10 by 12 shed cost to build?", "what about 12 by 16?", "what will it need?"]
    conversation = E(messages=[E(role="user", content=q) for q in said])
    assert assistant_turn._then_reply(object(), conversation, "what will it need?") == "list"
    assert asked == ["what do I need to build a 12 by 16 shed?"]


def test_materials_follow_on_needs_a_build_before_it(monkeypatch):
    """With no structure and size in his recent questions, it's left to the model."""
    monkeypatch.setattr(assistant_turn, "_materials_reply", lambda context, prompt: "list")
    conversation = E(messages=[E(role="user", content=q) for q in ("how much hay for 2 goats?", "what will it need?")])
    assert assistant_turn._then_reply(object(), conversation, "what will it need?") is None


def test_the_generator_asked_fuel_first():
    """"how long does a gallon of gas run a 2000 watt generator?" is the generator's runtime, by any of its routes."""
    routes = [rx for name, rx, *rest in assistant_turn._OWN_TOOLS if name == "generator_runtime"]  # its every route
    for said in ("how long does a gallon of gas run a 2000 watt generator?",
                 "how long will 5 gallons of propane last my generator?",
                 "how long does one gallon of diesel run the inverter generator?"):
        assert any(rx.search(said) for rx in routes), said
    assert not any(rx.search("how long does a gallon of milk last?") for rx in routes)
