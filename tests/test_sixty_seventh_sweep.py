"""
tests.test_sixty_seventh_sweep
================================

A water-system sweep (2026-12-02): a pressure tank's size, the pressure switch's settings, a house's gallons a
minute, a long water line's pipe, a pump for a well's lift, shocking and testing a well, a hose's flow and weak
pressure (core/water_system), each where the model had answered; a drain's pipe, a gas line and a pool's pump never
these; and a fresh review's cases (a stove's pipe, "how well", blood pressure, a shock from the well).
"""

from __future__ import annotations

from types import SimpleNamespace

from core import assistant_turn, water_system


def _route(words):
    """The own-tool route his words take, or None."""
    return assistant_turn._own_tool_for(SimpleNamespace(), words)


def test_each_figure_by_its_subject():
    """Each answer by what the words ask."""
    for words, start in (("what size pressure tank do I need?", "Size a pressure tank"),
                         ("what should my well pressure switch be set at?", "Most well pressure switches"),
                         ("how many gallons per minute does my house need?", "A house needs about 1 gallon"),
                         ("what size pipe for 200 feet of water line?", "For a water line at about 10 gpm"),
                         ("what size pump for a 200 foot well?", "A well pump is sized by the total lift"),
                         ("how do I shock my well?", "Shocking a well, in outline"),
                         ("how often should I test my well water?", "Test a well every year"),
                         ("how much water does a garden hose put out?", "A 5/8 in garden hose"),
                         ("how do I make my water pressure better?", "Weak water pressure on a well")):
        assert water_system.water_rule(words).startswith(start), words
    for words in ("what size pipe for a drain?", "what size pipe for a gas line 50 feet",
                  "what size pump for a pool in a 200 ft well"):
        assert water_system.water_rule(words) is None, words


def test_the_water_questions_route():
    """Each to water_rule; a drain's pipe and a pool's pump never."""
    for words in ("what size pressure tank do I need?", "how do I shock my well?", "how often should I test my well water?",
                  "what size pump for a 200 foot well?"):
        assert _route(words) == ("water_rule", True), words
    for words in ("what size pipe for a drain?", "what size pump for my pool?"):
        assert _route(words) is None, words


def test_the_review_s_cases():
    """A stove's, a toilet's or a water heater's pipe, "how well", a shock absorber, blood or tire pressure, a table
    saw's cut-in and a shower head never these; a shock from the well said as a ground fault; "what psi should my well
    be" and "fix my water pressure" answered; the switch's 240 volts and shocking's safety said (the review,
    2026-12-02)."""
    for words in ("what size pipe for a woodstove", "what size pipe for a toilet", "what size pipe for a water heater",
                  "how well does a shock absorber work", "how well did I do on my test", "my blood pressure is low",
                  "my tire pressure is low", "does the cut-in on my table saw matter",
                  "how many gallons per minute does my shower head need at home"):
        assert water_system.water_rule(words) is None, words
    assert water_system.water_rule("I got a shock from the well pump").startswith("A shock from the water")
    for words, start in (("what psi should my well be", "Most well pressure switches"),
                         ("how do I fix my water pressure", "Weak water pressure on a well")):
        assert water_system.water_rule(words).startswith(start), words
    rules = " ".join(a for _p, a in water_system.RULES)
    assert "live 240 volts" in rules and "never mixed with ammonia" in rules and "don't drink it until" in rules
    assert _route("what size pipe for a woodstove") is None
