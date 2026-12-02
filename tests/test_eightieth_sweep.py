"""
tests.test_eightieth_sweep
============================

An off-grid sweep (2026-12-02): composting toilets and humanure, greywater, rainwater to drink, a wood stove's reach,
its clearances and installing one, lithium or lead-acid, series or parallel, net metering, heat and cold food without
power, a spring house, building a root cellar (never the lesson on drying herbs), a solar oven, a rocket stove (used
outdoors), the cheapest build and a shed's permit (core/offgrid_rules), each where the model had answered; a phone
plan, a fishing permit, the kitchen stove and string lights never these; and a fresh review's cases (the cheapest
build only a dwelling's, a kitchen or pellet stove never the wood stove's, food kept cold without power).
"""

from __future__ import annotations

from types import SimpleNamespace

from core import assistant_turn, offgrid_rules


def _route(words):
    """The own-tool route his words take, or None."""
    return assistant_turn._own_tool_for(SimpleNamespace(), words)


def test_each_system_by_its_words():
    """Each by its subject, routed."""
    for words, start in (("how does a composting toilet work?", "A composting toilet"),
                         ("what is a humanure system?", "Humanure"),
                         ("can I use greywater on my garden?", "Greywater"),
                         ("is rainwater safe to drink?", "Rainwater to drink"),
                         ("how many square feet will a wood stove heat?", "What a wood stove heats"),
                         ("how far does a wood stove need to be from the wall?", "Wood stove clearances"),
                         ("how do I install a wood stove?", "Installing a wood stove"),
                         ("should I get a lithium or lead acid battery?", "Lithium (LiFePO4) against lead-acid"),
                         ("how do I wire solar panels in series or parallel?", "Series and parallel"),
                         ("what is net metering?", "Net metering"),
                         ("how do I heat a house off grid?", "Heating off grid"),
                         ("how do I keep food cold without electricity?", "Keeping food cold without power"),
                         ("what's a spring house?", "A spring house"),
                         ("how do I build a root cellar?", "Building a root cellar"),
                         ("how do I make a solar oven?", "A solar oven"),
                         ("how do I build a rocket stove?", "A rocket stove"),
                         ("what's the cheapest way to build a house?", "The cheapest house to build"),
                         ("do I need a permit to build a shed?", "A shed's permit")):
        assert offgrid_rules.offgrid_rule(None, words).startswith(start), words
        assert _route(words) == ("offgrid_rule", True), words


def test_the_safety_said_and_what_is_never_these():
    """Clearances by the label and NFPA 211, rainwater disinfected, a rocket stove outdoors; the lookalikes never."""
    assert "NFPA 211" in offgrid_rules.offgrid_rule(None, "how far does a wood stove need to be from the wall?")
    assert "disinfecting it every time" in offgrid_rules.offgrid_rule(None, "is rainwater safe to drink?")
    assert "outdoors" in offgrid_rules.offgrid_rule(None, "how do I build a rocket stove?")
    for words in ("what's the cheapest phone plan?", "do I need a permit to fish?", "is the stove on?",
                  "how do I wire my lights in series?"):
        assert _route(words) is None, words


def test_the_review_of_the_off_grid_round():
    """The cheapest build only a dwelling's (a shed or fence stays the plan library's, credit and insurance nobody's);
    a kitchen or pellet stove never the wood stove's; food kept cold without power routed; rainwater for the garden,
    a greenhouse's heat never these; "is lithium better than lead acid" answered; never galvanized metal in a rocket
    stove (the review, 2026-12-02)."""
    for words in ("what's the cheapest way to build credit", "what's the cheapest home insurance",
                  "is it cheapest to heat my home with wood or propane", "how far is the stove from the fridge",
                  "how far should my stove be from the wall", "how many square feet will my pellet stove heat",
                  "how do I install a chimney cap", "is my rainwater safe for my garden",
                  "can I heat my greenhouse off grid"):
        assert offgrid_rules.offgrid_rule(None, words) is None, words
        assert _route(words) is None, words
    for words in ("what's the cheapest way to build a shed", "what's the cheapest way to build a fence"):
        assert (_route(words) or ("",))[0] != "offgrid_rule", words
    for words, start in (("how do I keep food cold without power", "Keeping food cold without power"),
                         ("is lithium better than lead acid", "Lithium (LiFePO4) against lead-acid")):
        assert offgrid_rules.offgrid_rule(None, words).startswith(start), words
        assert _route(words) == ("offgrid_rule", True), words
    assert "galvanized" in offgrid_rules.offgrid_rule(None, "how do I build a rocket stove?")
