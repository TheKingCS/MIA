"""
tests.test_seventy_first_sweep
================================

A making sweep (2026-12-02): the shop's welder and welding rods, concrete's cure and a post hole's bags, air-drying
lumber, a board's weight, deck joists' spacing, figuring board feet and charging a car battery (core/shop_facts), and
charcoal, biochar, tanning a hide, rendering lard, candles' cure and tomatoes for a quart of sauce
(core/making_facts), each where the model had answered; board feet said as 5.3, never 5.333.
"""

from __future__ import annotations

from types import SimpleNamespace

from core import assistant_turn, making_facts, shop_facts
from core.toolbox_calcs import board_feet


def _route(words):
    """The own-tool route his words take, or None."""
    return assistant_turn._own_tool_for(SimpleNamespace(), words)


def test_the_shop_s_new_rules():
    """Each by its words, routed."""
    for words, start in (("what size welder do I need?", "A welder by what you'll weld"),
                         ("what welding rod for mild steel?", "Stick rods for mild steel"),
                         ("how long does concrete take to cure?", "Concrete: walk on it"),
                         ("how many bags of concrete for a post hole?", "A post hole about three times"),
                         ("how long does lumber take to air dry?", "Air-drying lumber"),
                         ("how much does a 2x4 weigh?", "Kiln-dried pine or SPF"),
                         ("how far apart should deck joists be?", "Deck joists go 16 in"),
                         ("how do I calculate board feet?", "Board feet: thickness"),
                         ("how long to charge a car battery?", "A flat car battery"),
                         ("how long does a car battery take to charge?", "A flat car battery")):
        assert shop_facts.shop_rule(words).startswith(start), words
        assert _route(words) == ("shop_rule", True), words
    for words in ("how long to charge my phone battery?", "what size welder helmet do I need?",
                  "how long does firewood take to dry?"):
        assert shop_facts.shop_rule(words) is None or _route(words) != ("shop_rule", True), words


def test_the_making_s_new_rules():
    """Each by its words, routed; charcoal's carbon monoxide said."""
    for words, start in (("how do I make charcoal?", "Charcoal is wood heated"),
                         ("how do I make biochar?", "Biochar is charcoal"),
                         ("how do I tan a hide?", "Tanning a hide"),
                         ("how do I render lard?", "A 250 lb hog gives"),
                         ("how long do candles need to cure?", "Let candles cure"),
                         ("how many pounds of tomatoes for a quart of sauce?", "For canned tomato sauce")):
        assert making_facts.making_rule(words).startswith(start), words
        assert _route(words) == ("making_rule", True), words
    assert "carbon monoxide" in making_facts.making_rule("how do I make charcoal?")


def test_board_feet_said_plainly():
    """5.3, never 5.333; whole ones whole."""
    assert board_feet(2, 4, 8)["text"] == "5.3 board feet"
    assert board_feet(2, 6, 8, 10)["text"] == "80 board feet (8 each)"
