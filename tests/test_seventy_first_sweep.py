"""
tests.test_seventy_first_sweep
================================

A making sweep (2026-12-02): the shop's welder and welding rods, concrete's cure and a post hole's bags, air-drying
lumber, a board's weight, deck joists' spacing, figuring board feet and charging a car battery (core/shop_facts), and
charcoal, biochar, tanning a hide, rendering lard, candles' cure and tomatoes for a quart of sauce
(core/making_facts), each where the model had answered; board feet said as 5.3, never 5.333; and a fresh review's cases
(fishing rods, his own skin, a phone's battery, charcoal drawings, a gas engine's electric start).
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
                         ("how do I render lard?", "Rendering lard (or tallow)"),  # the how since a pantry staples sweep (2026-12-12)
                         ("how long do candles need to cure?", "Let candles cure"),
                         ("how many pounds of tomatoes for a quart of sauce?", "For canned tomato sauce")):
        assert making_facts.making_rule(words).startswith(start), words
        assert _route(words) == ("making_rule", True), words
    assert "carbon monoxide" in making_facts.making_rule("how do I make charcoal?")


def test_board_feet_said_plainly():
    """5.3, never 5.333; whole ones whole."""
    assert board_feet(2, 4, 8)["text"] == "5.3 board feet"
    assert board_feet(2, 6, 8, 10)["text"] == "80 board feet (8 each)"


def test_the_review_of_the_making_round():
    """Fishing rods, stainless and aluminum never mild steel's rods; his own skin never a hide; a phone's or a bare
    battery never a car's; lard and tallow made or rendered answered with the how (the yield for "how much
    lard", since a pantry staples sweep, 2026-12-12); a gas engine with an electric start still a gas
    engine; charcoal drawings and spaghetti sauce never these; what a 2x4 holds never its weight; wood glue its own
    row, never lumber drying; bees and the coop still their own in the cold (the review, 2026-12-02)."""
    from core import animal_facts, fix_rules

    for words in ("what rod for a beginner?", "what rod for farm pond fishing?", "what rod for stainless steel?",
                  "what rod for welding aluminum", "how do I tan my skin?", "how long does my battery take to charge?",
                  "how long does a dead battery take to charge?"):
        assert _route(words) is None, words
    for words in ("how much weight can a 2x4 hold", "what's a welder's salary",
                  "how long does an electric car battery take to charge"):
        assert shop_facts.shop_rule(words) is None, words
    # wood glue is its own row since the ninety-third sweep, never the lumber's air-drying
    assert shop_facts.shop_rule("how long does wood glue take to dry").startswith("Wood glue (PVA")
    for words in ("how do I make charcoal drawings", "how much tomato sauce for spaghetti"):
        assert making_facts.making_rule(words) is None, words
    # making and rendering get the how since a pantry staples sweep (2026-12-12); "how much lard" keeps the yield
    assert making_facts.making_rule("how much lard does a hog give?").startswith("A 250 lb hog")
    for words in ("how do I make lard?", "how can I render tallow"):
        assert making_facts.making_rule(words).startswith("Rendering lard (or tallow)"), words
        assert _route(words) == ("making_rule", True), words
    for words in ("my generator won't start and the battery is dead", "my riding mower won't start, is it the battery"):
        assert fix_rules.fix_rule(None, words) is not None, words
    assert fix_rules.fix_rule(None, "my battery powered mower won't start") is None
    assert "3 bags of 80 lb (4 to be safe)" in shop_facts.shop_rule("how many bags of concrete for a post hole?")
    assert "never a frozen battery" in shop_facts.shop_rule("how long to charge a car battery?")
    assert animal_facts.say(None, "is it too cold for my bees, how do I winterize my hives").startswith(
        animal_facts.BEES_WINTER[:30])
    assert _route("is it too cold outside for my chickens?") == ("animal_facts", True)
