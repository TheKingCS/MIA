"""
tests.test_ninety_sixth_sweep
===============================

A canning sweep (2026-12-02): "can I water bath green beans?" went to the model, and the pressure canner's lesson
then answered without ever saying no; "what pressure for canning at 3000 feet?" and "how many jars of tomatoes from a
bushel?" went to the model. Now a low-acid food asked of a water bath is core/canning_times' plain no first, for
botulism, then its pressure canning; a pressure asked alone is the gauges' at his altitude; and the bushel's jars
reach core/canning_yield.
"""

from __future__ import annotations

from types import SimpleNamespace as E

from core import assistant_turn, canning_times


def _route(words):
    """The own-tool route his words take, or None."""
    return assistant_turn._own_tool_for(E(), words)


def test_a_water_bath_for_a_low_acid_food_is_a_plain_no():
    """Green beans, carrots and corn: no, for botulism, then the pressure canner's time; tomatoes stay the acid
    lesson's; each routed, never the lessons first."""
    beans = canning_times.say(E(), "can I water bath green beans?")
    assert beans.startswith("No: green beans are low-acid") and "go in the pressure canner" in beans
    assert canning_times.say(E(), "is it safe to water bath corn?").startswith("No: corn is low-acid")
    for words in ("can I water bath green beans?", "should I water bath carrots?", "is it safe to water bath corn?"):
        assert _route(words) == ("canning_time", True), words
    from core import lesson_answer

    assert lesson_answer.NOT_ASKS[("preserving", "canner")].search("can i water bath green beans?")
    assert not lesson_answer.NOT_ASKS[("preserving", "acid")].search("can i water bath tomatoes?")


def test_the_pressure_at_an_altitude_and_a_bushels_jars():
    """3,000 ft is 15 lb weighted and 12 lb dial; with no altitude, the table; the bushel's jars routed."""
    at = canning_times.say(E(), "what pressure for canning at 3000 feet?")
    assert at.startswith("At 3,000 ft (the altitude you said): 15 lb on a weighted gauge, or 12 lb on a dial gauge")
    assert canning_times.say(E(), "what pressure should I use for canning?").startswith(
        "The pressure depends on your altitude (USDA)")
    assert _route("what pressure for canning at 3000 feet?") == ("canning_time", True)
    assert _route("how many jars of tomatoes from a bushel?") == ("canning_yield", True)
