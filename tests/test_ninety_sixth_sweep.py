"""
tests.test_ninety_sixth_sweep
===============================

A canning sweep (2026-12-02): "can I water bath green beans?" went to the model, and the pressure canner's lesson
then answered without ever saying no; "what pressure for canning at 3000 feet?" and "how many jars of tomatoes from a
bushel?" went to the model. Now a low-acid food asked of a water bath is core/canning_times' plain no first, for
botulism, then its pressure canning; a pressure asked alone is the gauges' at his altitude; and the bushel's jars
reach core/canning_yield. And its fresh review's cases: every low-acid food named, beside an acid one or not in the
table, a plain no with its cautions; acidified recipes never a no; tires, pipes and cheesecake never canning.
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


def test_the_review_of_the_canning_round():
    """The fresh review's cases (2026-12-02): a low-acid food named beside an acid one is still a no first, never
    the acid food's water-bath time; pumpkin, squash, soup, fish, mushrooms, okra and turkey (not in the USDA table)
    get a plain no with their cautions, never only "use a tested recipe"; acidified recipes (dilly beans, relish,
    pickled carrots, salsa) are never a no; tires', a pipe's and a cheesecake's pressure or bath never canning's; an
    Instant Pot is no canner; jam asked of pressure is a water bath's; the other ways of asking reach the no."""
    from core import lesson_answer

    for words in ("can I water bath tomatoes and green beans together?", "can I water bath peaches and corn",
                  "can I water bath pumpkin?", "how do I water bath can pumpkin?", "can I water bath squash?",
                  "can I water bath soup?", "can I water bath fish?", "can I water bath mushrooms?",
                  "can I water bath okra?", "can I water bath turkey?", "can I can green beans in a water bath?",
                  "can I use a water bath for green beans?", "can I process green beans in boiling water?"):
        said = canning_times.say(E(), words)
        assert said.startswith("No: ") and "botulism" in said, words
        assert lesson_answer.find(words) is None and _route(words) == ("canning_time", True), words
    assert "In one jar with tomatoes or fruit, the low-acid food decides" in canning_times.say(
        E(), "can I water bath tomatoes and green beans together?")
    assert "only in 1-inch cubes, never mashed or pureed" in canning_times.say(E(), "can I water bath pumpkin?")
    for words in ("can I water bath dilly beans?", "can I water bath corn relish?", "can I water bath pickled carrots?",
                  "can I water bath salsa?"):
        assert not canning_times.say(E(), words).startswith("No: "), words
    for words in ("what pressure can my tires handle?", "how much pressure can a PEX pipe take?",
                  "water bath for cheesecake"):
        assert _route(words) is None, words
    assert canning_times.say(E(), "what pressure for canning at 3000 feet in my instant pot").startswith(
        "An Instant Pot or an electric pressure cooker isn't a canner")
    assert canning_times.say(E(), "how much pressure for canning jam at 2000 feet").startswith(
        "Jam, fruit and tomatoes are acid foods")
    assert "only in 1-inch cubes" in canning_times.say(E(), "what pressure for canning pumpkin at 3000 ft")
