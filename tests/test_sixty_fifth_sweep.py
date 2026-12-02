"""
tests.test_sixty_fifth_sweep
==============================

A producing sweep (2026-12-02): maple sap to syrup and taps per tree (core/maple_syrup, its route widened), a sheep's
wool "from a sheep" (core/livestock_sums), and a gallon of wine's sugar, a sourdough starter's days, mushrooms on
logs, saving seed, a hive's beeswax and a hog's lard (core/making_facts), each where the model had answered; and a
fresh review's cases (cider, wine's gravity and gallons, wild mushrooms, taps by size, milk per day).
"""

from __future__ import annotations

from types import SimpleNamespace

from core import assistant_turn, making_facts


def _route(words):
    """The own-tool route his words take, or None."""
    return assistant_turn._own_tool_for(SimpleNamespace(), words)


def test_the_making_figures():
    """Each figure by its words (a gallon's wine said as "1 gallon"); none for a question the table hasn't."""
    for words, start in (("how much sugar for a gallon of wine?", "For 1 gallon of fruit wine"),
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


def test_the_review_s_cases():
    """Cider its own (juice alone), wine's sugar matching its gravity and scaled to the gallons, a safety question about
    wild mushrooms and other lookalikes never answered, taps by the tree's size, milk per day, the wax route and its
    table agreeing, and seed saving's hybrids and biennials (the review, 2026-12-02)."""
    from core import maple_syrup

    assert making_facts.making_rule("how much sugar for a gallon of cider").startswith("Hard cider is usually just the "
                                                                                       "juice")
    said = making_facts.making_rule("how much sugar for 5 gallons of wine")
    assert "about 7.5 to 10 lb of sugar" in said and "1.085 to 1.095" in said
    assert "about 15 lb of honey for 5 gallons" in making_facts.making_rule("how much honey for five gallons of mead")
    for words in ("are the mushrooms on my firewood logs poisonous", "lard vs butter for pie crust",
                  "how to make tallow candles", "how do I make beeswax wraps", "is there sugar in wine",
                  "where do I save my seed packets"):
        assert making_facts.making_rule(words) is None, words
    assert "Hybrids (F1) don't come true" in making_facts.making_rule("how many seeds should I save?")
    assert maple_syrup.say(None, "how many taps on a 20 inch tree").startswith("A 20 inch maple: 2 taps")
    for words, name in (("how many taps on a 20 inch tree", "maple_syrup"), ("how much milk from a cow per day",
                                                                             "livestock_yield"),
                        ("how much milk per cow", "livestock_yield"), ("how much wax does a hive make", "making_rule")):
        assert _route(words) == (name, True), words
