"""
tests.test_seventy_sixth_sweep
================================

A house sweep (2026-12-02): the everyday fixes (core/house_fixes: a toilet running, weak or clogged, a clogged drain,
a dripping faucet, a tripped or tripping breaker, a GFCI, drywall, a squeaky or sticking door, a water heater, a pilot
light, a furnace, a roof leak, a drafty window, mold, mice, ants, a dryer vent, a disposal, a weak shower), each where
the model had answered; gas said first at the pilot, a breaker never swapped bigger; a relationship, a computer mouse,
jeans and mold on bread never these; and a fresh review's cases (heat at the electrics first, lye, a car door, moldy
hay, a soap mold, a brooder's heat).
"""

from __future__ import annotations

from types import SimpleNamespace

from core import assistant_turn, house_fixes


def _route(words):
    """The own-tool route his words take, or None."""
    return assistant_turn._own_tool_for(SimpleNamespace(), words)


def test_each_fix_by_its_words():
    """Each by its subject, routed."""
    for words, start in (("how do I fix a running toilet?", "A running toilet"),
                         ("why is my toilet not flushing?", "A weak or failed flush"),
                         ("how do I unclog a toilet without a plunger?", "Unclogging a toilet"),
                         ("how do I unclog a drain?", "A clogged drain"),
                         ("how do I fix a leaky faucet?", "A dripping faucet"),
                         ("how do I reset a tripped breaker?", "Resetting a tripped breaker"),
                         ("why does my breaker keep tripping?", "A breaker that keeps tripping"),
                         ("how do I fix a GFCI outlet that won't reset?", "A GFCI outlet"),
                         ("how do I patch a hole in drywall?", "Patching drywall"),
                         ("how do I fix a squeaky door?", "A squeaky door"),
                         ("how do I fix a sticking door?", "A sticking door"),
                         ("why is my water heater not making hot water?", "No hot water"),
                         ("how do I relight a pilot light?", "If you smell gas"),
                         ("why is my furnace not turning on?", "A furnace that won't come on"),
                         ("how do I fix a leaky roof?", "A leaking roof"),
                         ("how do I stop a window from drafting?", "A drafty window"),
                         ("how do I get rid of mold in my basement?", "Mold: fix the water first"),
                         ("how do I get rid of mice?", "Mice: seal the way in"),
                         ("how do I get rid of ants?", "Ants inside"),
                         ("how do I clean a dryer vent?", "Cleaning a dryer vent"),
                         ("how do I fix a garbage disposal?", "A garbage disposal"),
                         ("how do I fix low water pressure in my shower?", "Weak pressure at one shower")):
        assert house_fixes.house_fix(None, words).startswith(start), words
        assert _route(words) == ("house_fix", True), words
    assert "bigger one" in house_fixes.house_fix(None, "why does my breaker keep tripping?")


def test_what_is_never_these():
    """A relationship, a computer mouse, jeans, mold on bread and an open door never a house fix; a hole in jeans is
    mending's since the mending sweep (2026-12-11), never the house's; a computer mouse is computer help's since
    the hundred-and-eighteenth sweep (2026-12-16, DEC-0314), never the house's."""
    for words in ("how do I fix my relationship?", "why is my wife mad?",
                  "the door is open", "my bread has mold", "how do I get rid of mold on my cheese?"):
        assert _route(words) is None, words
    assert _route("my mouse won't click") == ("tech_help", True)
    assert _route("how do I fix a hole in my jeans?") == ("craft_rule", True)


def test_the_review_of_the_house_round():
    """Heat, burning or sparks at the electrics said first, with your emergency number (not one country's, 2026-12-11); lye in a drain and water near a light said; never boiling
    water down a drain; a car or fridge door, a drafting letter, a brooder's heat, moldy hay, a soap mold, disposal of
    a dead animal, a hair dryer, a computer mouse, ants in the garden, blood pressure, the roof of the mouth, a
    generator's breaker, a stock tank and a camper never the house's (the review, 2026-12-02)."""
    for words in ("my breaker keeps tripping and smells like burning", "the outlet won't reset and it sparked"):
        assert house_fixes.house_fix(None, words) == house_fixes.HOT_ELECTRIC, words
    assert "your emergency number" in house_fixes.HOT_ELECTRIC
    drain = house_fixes.house_fix(None, "how do I unclog a drain with lye")
    assert "don't plunge or snake it" in drain and "never boiling" in drain
    assert "shut that circuit's breaker first" in house_fixes.house_fix(None, "my roof is leaking onto the light fixture")
    for words in ("my toilet paper is running low", "my shower is slow to heat up", "the door sticker says 35 psi",
                  "my car door won't close", "my fridge door won't close", "my window to draft the letter closes friday",
                  "my chicks have no heat lamp", "my greenhouse has no heat", "my hay has mold on it",
                  "my soap mold is stuck", "how do I deal with disposal of dead chickens", "how do I clean my hair dryer",
                  "how do I stop my mouse from double clicking", "how do I get rid of ants in my garden",
                  "my low blood pressure in the shower makes me dizzy", "the roof of my mouth is leaking",
                  "how do I reset the breaker on my generator", "the stock tank drain is clogged",
                  "my rv furnace won't turn on"):
        assert house_fixes.house_fix(None, words) is None, words
    assert "air the room out 30 minutes" in house_fixes.house_fix(None, "how do I get rid of mice?")
