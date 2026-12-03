"""
tests.test_ninety_third_sweep
===============================

A making sweep (2026-12-02): "how many 2x4s for an 8 foot wall?" had been worked out as a 4 ft wall, the "4" of
"2x4s" taken for its size (core/assistant_plan_actions.size_words now leaves lumber's nominal size said as lumber);
how long wood glue takes and what sells best at a farmers market went to the model, now core/shop_facts's and
core/enterprise_sums.best_bets's. And its fresh review's cases: a structure's own size kept whatever
follows it, other glues never wood glue's, the market's sellers only for what sells best.
"""

from __future__ import annotations

from types import SimpleNamespace as E

from core import assistant_turn, enterprise_sums, shop_facts
from core.assistant_plan_actions import size_words


def _route(words):
    """The own-tool route his words take, or None."""
    return assistant_turn._own_tool_for(E(), words)


def test_lumber_is_never_a_size():
    """"2x4s" and "2x6 joists" are lumber, never a size; "a 4x8 bed", "10 by 12" and "4x8x2" stay sizes."""
    for words, size in (("how many 2x4s for an 8 foot wall?", (8.0,)),
                        ("how many 2x6 joists for a 12x16 deck?", (12.0, 16.0)),
                        ("how many 2x4 for a 10 foot wall", (10.0,)), ("a 4x8 raised bed", (4.0, 8.0)),
                        ("a 10 by 12 shed", (10.0, 12.0)), ("4x8x2 bed", (4.0, 8.0, 2.0))):
        assert size_words(words) == size, words


def test_glue_and_the_market():
    """Wood glue's clamping and cure, asked either way; the farmers market's steady sellers; each routed, a good's
    own price still the farm table's."""
    for words in ("how long does wood glue take to dry?", "how long should I clamp wood glue?"):
        assert shop_facts.shop_rule(words).startswith("Wood glue (PVA, like Titebond): clamp 30 to 60 minutes"), words
        assert _route(words) == ("shop_rule", True), words
    for words in ("what sells best at a farmers market?", "what are the best things to sell at a farmers market?"):
        assert enterprise_sums.best_bets(E(), words).startswith("At a farmers market, the steady sellers"), words
        assert _route(words) == ("best_bets", True), words
    assert _route("what does honey sell for?") == ("farm_price", True)


def test_the_review_of_the_making_round():
    """The fresh review's cases (2026-12-02): a structure's own size stays whatever follows it ("a shed 6x8 on skids",
    "a raised bed 4x8 for tomatoes", "a 4x8 for the garden"); "2 by 4s" and "4x4 posts" are lumber; super glue, hot
    glue and a screw asked with glue are never wood glue's; Titebond said alone is; the market's sellers only for
    what sells best, never animals sold at market; "a farmer's market" and "farmers markets" route."""
    from core.assistant_plan_actions import materials_reply

    for words, size in (("what do I need to build a shed 6x8 on skids?", (6.0, 8.0)),
                        ("a raised bed 4x8 for tomatoes", (4.0, 8.0)), ("a 4x8 for the garden", (4.0, 8.0)),
                        ("how many 2 by 4s for an 8 foot wall", (8.0,)),
                        ("how many 4x4 posts for a 10x12 deck", (10.0, 12.0)), ("a 2x8 bed", (2.0, 8.0))):
        assert size_words(words) == size, words
    assert not materials_reply(E(), "what do I need to build a shed 6x8 on skids?").startswith("Tell me its size")
    for words in ("how long does super glue take to dry?", "how long does hot glue take to set?"):
        assert shop_facts.shop_rule(words) is None, words
    assert not shop_facts.shop_rule("how long a screw should I use with glue to set a cabinet?").startswith("Wood glue")
    assert shop_facts.shop_rule("how long does titebond take to dry?").startswith("Wood glue")
    assert enterprise_sums.best_bets(E(), "what are the most profitable animals to raise and sell at market?").startswith(
        "For a small place, the animals")
    for words in ("what sells best at a farmer's market?", "what sells best at farmers markets?",
                  "what are the best things to sell at the market?"):
        assert _route(words) == ("best_bets", True), words
