"""
tests.test_ninety_ninth_sweep
===============================

A making sweep (2026-12-02): the best wood for a cutting board, a candle's wick size, a forge's heat and its fuel,
and what a handmade quilt sells for each went to the model ("how hot does a forge need to be?" had got the forge's
building); now each is core/craft_rules', the quilt's prices in his currency.
"""

from __future__ import annotations

from types import SimpleNamespace as E

from core import assistant_turn, craft_rules


def _route(words):
    """The own-tool route his words take, or None."""
    return assistant_turn._own_tool_for(E(), words)


def test_the_makings_rules():
    """Each answered from its row and routed; building a forge and starting blacksmithing keep their own."""
    for words, start in (("what wood is best for a cutting board?", "Cutting board woods: hard, closed-grain"),
                         ("what wick size for a 3 inch candle?", "A candle's wick goes by the container's width"),
                         ("how hot does a forge need to be?", "A forge's heats, by the steel's color"),
                         ("what's the best charcoal for a forge?", "Forge fuel: lump hardwood charcoal"),
                         ("how much can I sell a quilt for?", "Handmade quilts usually sell for (typical late-2026 figures that vary by region): a baby quilt about $100"),
                         ("what does a handmade quilt sell for?", "Handmade quilts usually sell for")):
        assert craft_rules.craft_rule(E(), words).startswith(start), words
        assert _route(words) == ("craft_rule", True), words
    assert craft_rules.craft_rule(E(), "how do I build a forge?").startswith("A forge needs a fire")
    assert craft_rules.craft_rule(E(), "how do I start blacksmithing?").startswith("Starting blacksmithing")
    # the review: a coal forge's building is still the building, not its fuel; the colors agree with the heats
    assert craft_rules.craft_rule(E(), "how do I build a coal forge?").startswith("A forge needs a fire")
    assert "cherry red, about 1,500 F" in craft_rules.craft_rule(E(), "how hot does a forge need to be?")


def test_a_quilts_prices_outside_the_us():
    """Outside the US the quilt's prices are US dollars written as such, never his own sign on a US figure (the
    review)."""
    import core.region as region

    real = region.country_of
    region.country_of = lambda context: "GB"
    try:
        said = craft_rules.craft_rule(E(), "how much can I sell a quilt for?")
    finally:
        region.country_of = real
    assert said.startswith("Handmade quilts usually sell for (typical late-2026 US figures, in US dollars): a baby quilt "
                           "about US$100 to US$250")
    assert "about US$0.02 to US$0.03 a square inch" in said and "£" not in said
