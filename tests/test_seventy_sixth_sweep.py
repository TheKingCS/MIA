"""
tests.test_seventy_sixth_sweep
================================

A house sweep (2026-12-02): the everyday fixes (core/house_fixes: a toilet running, weak or clogged, a clogged drain,
a dripping faucet, a tripped or tripping breaker, a GFCI, drywall, a squeaky or sticking door, a water heater, a pilot
light, a furnace, a roof leak, a drafty window, mold, mice, ants, a dryer vent, a disposal, a weak shower), each where
the model had answered; gas said first at the pilot, a breaker never swapped bigger; a relationship, a computer mouse,
jeans and mold on bread never these.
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
    """A relationship, a computer mouse, jeans, mold on bread and an open door never a house fix."""
    for words in ("how do I fix my relationship?", "why is my wife mad?", "my mouse won't click",
                  "how do I fix a hole in my jeans?", "the door is open", "my bread has mold",
                  "how do I get rid of mold on my cheese?"):
        assert _route(words) is None, words
