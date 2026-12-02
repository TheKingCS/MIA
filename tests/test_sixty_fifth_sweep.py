"""
tests.test_sixty_fifth_sweep
==============================

A producing sweep (2026-12-02): maple sap to syrup and taps per tree (core/maple_syrup, its route widened), a sheep's
wool "from a sheep" (core/livestock_sums), and a gallon of wine's sugar, a sourdough starter's days, mushrooms on
logs, saving seed, a hive's beeswax and a hog's lard (core/making_facts), each where the model had answered.
"""

from __future__ import annotations

from types import SimpleNamespace

from core import assistant_turn, making_facts


def _route(words):
    """The own-tool route his words take, or None."""
    return assistant_turn._own_tool_for(SimpleNamespace(), words)


def test_the_making_figures():
    """Each figure by its words; none for a question the table hasn't."""
    for words, start in (("how much sugar for a gallon of wine?", "For a gallon of fruit wine"),
                         ("how long does it take to make sourdough starter?", "A sourdough starter takes about 5 to 7"),
                         ("how do I grow mushrooms on logs?", "Mushrooms on logs (shiitake the easiest)"),
                         ("how many seeds should I save?", "How many plants to save seed from"),
                         ("how much beeswax from a hive?", "A hive gives about 1 to 2 lb of beeswax"),
                         ("how much lard from a pig?", "A 250 lb hog gives about 20 to 30 lb of fat")):
        assert making_facts.making_rule(words).startswith(start), words
    assert making_facts.making_rule("how do I make bread?") is None


def test_the_producing_questions_route():
    """Each to its own answer."""
    for words, name in (("how much sap to make a gallon of syrup?", "maple_syrup"),
                        ("how many taps per tree?", "maple_syrup"),
                        ("how much wool from a sheep?", "livestock_yield"),
                        ("how much sugar for a gallon of wine?", "making_rule"),
                        ("how long does it take to make sourdough starter?", "making_rule"),
                        ("how do I grow mushrooms on logs?", "making_rule"),
                        ("how many seeds should I save?", "making_rule"),
                        ("how much beeswax from a hive?", "making_rule"),
                        ("how much lard from a pig?", "making_rule")):
        assert _route(words) == (name, True), words
