"""
tests.test_ninety_fourth_sweep
================================

A 3D printing sweep (2026-12-02): "how much does it cost to 3d print something?", "how much filament for a print?"
and "how long does a 3d print take?" each went to the model; now core/print_sums answers them (a print's cost worked
out for the grams and hours said), on the Printer app as print_sum. His own products' costs stay core/print_shop's. And its fresh review's cases: only a 3D print said as one, never
paper, ink, resin, a printer's price or his own stock; kilograms, commas and minutes read.
"""

from __future__ import annotations

from types import SimpleNamespace as E

from core import assistant_turn, print_sums


def _route(words):
    """The own-tool route his words take, or None."""
    return assistant_turn._own_tool_for(E(), words)


def test_a_prints_cost_filament_and_time():
    """The rule with its example; a 50 g, 3 hour print worked out; filament and time; each routed; his own print
    never these."""
    rule = print_sums.print_rule(E(), "how much does it cost to 3d print something?")
    assert rule.startswith("Mostly filament: about $1.80 to $2.50 per 100 g ($18 to $25 a 1 kg spool)")
    worked = print_sums.print_rule(E(), "how much does a 50 gram print that takes 3 hours cost?")
    assert worked.startswith("About $0.96 to $1.31: 50 g of filament $0.90 to $1.25; 3 hours of power about $0.06.")
    assert print_sums.print_rule(E(), "how much filament for a print?").startswith("The slicer says it exactly")
    for words in ("how long does a 3d print take?", "how long will it take to 3d print a phone stand?"):
        assert print_sums.print_rule(E(), words).startswith("Most small parts take 1 to 4 hours"), words
    for words in ("how much does it cost to 3d print something?", "how much does a 50 gram print that takes 3 hours cost?",
                  "how much filament for a print?", "how long does a 3d print take?",
                  "how long will it take to 3d print a phone stand?"):
        assert _route(words) == ("print_sum", True), words
    assert _route("how much does my print cost?") is None
    assert print_sums.print_rule(E(), "how long does bread take to rise?") is None


def test_the_review_of_the_print_round():
    """The fresh review's cases (2026-12-02): a 3D printer's own price, ink, paper, Staples, resin, his own filament
    left or wasted, a document, a bare "print" (a photo or an art print), and a house are never these, through the
    route or the tool; kilograms, commas, minutes and "1h30m" read; one figure when low and high are the same."""
    for words in ("how much does a 3d printer cost?", "how much does printer ink cost?",
                  "how much does a print cost at Staples?", "how much does a resin print cost?",
                  "how much filament is left on the spool?", "my print failed how much filament did I waste?",
                  "how long to print a document?", "how much does a print cost?", "how long does a print take?",
                  "how much does it cost to 3d print a house?"):
        assert print_sums.print_rule(E(), words) is None, words
        assert _route(words) is None, words
    assert print_sums.print_cost("1,000 g over 30 hours print cost").startswith("About $19 to $26: 1000 g of filament")
    assert print_sums.print_cost("a 1.5 kg 3d print over 20h cost").startswith("About $27 to $38: 1500 g")
    assert "1.5 hours of power" in print_sums.print_cost("a 50 g print 1h30m cost")
    assert print_sums.print_cost("what does it cost to run the 3d printer for 3 hours?").startswith(
        "About $0.06: 3 hours of power")
