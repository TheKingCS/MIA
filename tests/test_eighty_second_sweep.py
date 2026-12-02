"""
tests.test_eighty_second_sweep
================================

A crafts sweep (2026-12-02): starting blacksmithing and a forge, hardening and tempering steel, bark tanning, sewing
leather and a belt's leather, a workbench, a cutting board's wood and oil, carving a spoon and carving woods,
spinning, felting, knitting, a button, a quilt, a basket, soap without lye (all true soap is made with lye; never
the lye-safety lesson), paper, brazing and sweating copper pipe (core/craft_rules), each where the model had answered;
and a fresh review's cases (tempering hotter for toughness, galvanized steel, cadmium rods, oily rags).
"""

from __future__ import annotations

from types import SimpleNamespace

from core import assistant_turn, craft_rules


def _route(words):
    """The own-tool route his words take, or None."""
    return assistant_turn._own_tool_for(SimpleNamespace(), words)


def test_each_craft_by_its_words():
    """Each by its subject, routed; the dangers said."""
    for words, start in (("how do I get started blacksmithing?", "Starting blacksmithing"),
                         ("what do I need for a forge?", "A forge needs a fire"),
                         ("how do I harden a knife?", "Hardening a knife"),
                         ("how do I temper steel?", "Tempering hardened steel"),
                         ("how do I tan leather with bark?", "Bark tanning"),
                         ("how do I sew leather?", "Sewing leather by hand"),
                         ("what's the best leather for a belt?", "A belt is made from"),
                         ("how do I build a workbench?", "A first workbench"),
                         ("what's the best wood for a cutting board?", "Cutting board woods"),
                         ("what oil for a cutting board?", "A cutting board's finish"),
                         ("how do I make a wooden spoon?", "Carving a spoon"),
                         ("what's the best wood for carving?", "Carving woods"),
                         ("how do I spin wool?", "Spinning wool"),
                         ("how do I felt wool?", "Felting wool"),
                         ("how do I knit?", "Starting to knit"),
                         ("how do I sew a button?", "Sewing on a button"),
                         ("how do I make a quilt?", "A first quilt"),
                         ("how do I weave a basket?", "A first basket"),
                         ("how do I make soap without lye?", "All true soap is made with lye"),
                         ("how do I make paper?", "Making paper"),
                         ("how do I braze?", "Brazing joins metal"),
                         ("how do I solder copper pipe?", "Sweating copper pipe")):
        assert craft_rules.craft_rule(None, words).startswith(start), words
        assert _route(words) == ("craft_rule", True), words
    assert "carbon monoxide" in craft_rules.craft_rule(None, "how do I get started blacksmithing?")
    assert "never olive" in craft_rules.craft_rule(None, "what oil for a cutting board?").lower() or \
        "Never olive" in craft_rules.craft_rule(None, "what oil for a cutting board?")


def test_the_review_of_the_crafts_round():
    """Hotter tempering is tougher (a chisel at bronze, a spring at blue), galvanized steel never heated or brazed
    over, cadmium-free rod, oily rags that self-heat, lead-free solder rated for drinking water and a fire watch;
    "what do I need for blacksmithing" and felting yarn answered; aluminum brazing its own (the review, 2026-12-02)."""
    temper = craft_rules.craft_rule(None, "how do I temper steel?")
    assert "Hotter is tougher" in temper and "550 to 600 F (blue)" in temper
    assert "galvanized" in craft_rules.craft_rule(None, "how do I get started blacksmithing?")
    braze = craft_rules.craft_rule(None, "how do I braze?")
    assert "cadmium-free" in braze and "galvanizing" in braze
    assert "catch fire on their own" in craft_rules.craft_rule(None, "what oil for a cutting board?")
    assert "smoldering" in craft_rules.craft_rule(None, "how do I solder copper pipe?")
    assert craft_rules.craft_rule(None, "what do I need for blacksmithing?").startswith("Starting blacksmithing")
    assert craft_rules.craft_rule(None, "how do I felt yarn?").startswith("Felting wool")
    assert craft_rules.craft_rule(None, "how do I braze aluminum?") is None
