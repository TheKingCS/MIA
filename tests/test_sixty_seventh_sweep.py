"""
tests.test_sixty_seventh_sweep
================================

A water-system sweep (2026-12-02): a pressure tank's size, the pressure switch's settings, a house's gallons a
minute, a long water line's pipe, a pump for a well's lift, shocking and testing a well, a hose's flow and weak
pressure (core/water_system), each where the model had answered; a drain's pipe, a gas line and a pool's pump never
these.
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
