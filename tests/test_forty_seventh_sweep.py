"""
tests.test_forty_seventh_sweep
================================

A house and garage sweep (2026-12-02): how often a furnace filter, a septic tank, a tractor's or a small engine's oil,
a chainsaw's chain, a chimney or a water heater is seen to, at the usual intervals when he keeps no task for it
(core/maintenance_said.typical); the two-stroke oil for his gas at a mix ratio and the copper wire for a circuit's
amps (core/shop_sums.two_stroke_mix, wire_for_amps), each in code where the model had guessed or "which job on which
thing?" had been the answer.
"""

from __future__ import annotations

from types import SimpleNamespace

from core import assistant_turn, maintenance_said, shop_sums


def test_the_usual_intervals_for_jobs_he_keeps_no_task_for():
    """Each job and thing to its own interval; a chainsaw's "oil change" said as the two-stroke it is; nothing for
    a job the table doesn't know."""
    for words, start in (("how often should I change my furnace filter?", "A furnace filter: a 1-inch one every 1 to 3"),
                         ("how often should I change the oil in my tractor?", "A tractor's engine oil"),
                         ("how often should a septic tank be pumped?", "A septic tank: pumped every 3 to 5 years"),
                         ("how often should I change the oil in my chainsaw?", "A chainsaw's engine is a two-stroke"),
                         ("how often should I sharpen my chainsaw?", "A chainsaw chain"),
                         ("how often should I change the oil in my lawn mower?", "A small four-stroke engine"),
                         ("how often should I change my oil?", "Most cars and trucks today"),
                         ("how often should I flush my water heater?", "A tank water heater")):
        assert maintenance_said.typical(words).startswith(start), words
    assert maintenance_said.typical("how often should I change my sheets?") is None


def test_the_upkeep_questions_route_and_a_sheet_does_not():
    """The interval questions reach maintenance_how_often; one the table doesn't know stays the model's."""
    for words in ("how often should I change my furnace filter?", "how often should I pump my septic tank?",
                  "how often should a septic tank be pumped?", "how often should I clean my chimney?"):
        assert assistant_turn._own_tool_for(SimpleNamespace(), words) == ("maintenance_how_often", True), words
    assert assistant_turn._own_tool_for(SimpleNamespace(), "how often should I change my sheets?") is None


def test_the_two_stroke_oil_for_his_gas_at_its_ratio():
    """128 oz a gallon over the ratio; litres in millilitres; no ratio said as the usual ones."""
    assert shop_sums.two_stroke_mix(None, "how much oil for 1 gallon of 50 to 1?").startswith(
        "At 50 to 1, 1 gallon: 2.6 oz (76 ml)")
    assert "2.5 gallons: 8.0 oz" in shop_sums.two_stroke_mix(None, "how much oil for 2.5 gallons at 40:1?")
    assert shop_sums.two_stroke_mix(None, "how much oil for 5 litres at 50:1").startswith("5 litres at 50 to 1: 100 ml")
    assert shop_sums.two_stroke_mix(None, "what's the mix ratio for my chainsaw?").startswith("Most chainsaws")
    for words in ("how much oil for 1 gallon of 50 to 1?", "what's the mix ratio for my chainsaw?"):
        assert assistant_turn._own_tool_for(SimpleNamespace(), words) == ("two_stroke_mix", True), words
    for words in ("how much oil does my truck take?", "how much bar oil does a chainsaw use?"):
        assert assistant_turn._own_tool_for(SimpleNamespace(), words) is None, words


def test_the_copper_wire_for_a_circuit_s_amps():
    """The usual gauges, an odd breaker wired as the next step (said beside the gauge), a long run a size up, a service
    beyond it."""
    assert shop_sums.wire_for_amps(None, "what size wire for 30 amps?").startswith("30 A: 10 gauge copper")
    assert shop_sums.wire_for_amps(None, "what wire for 25 amps").startswith(
        "25 A: 10 gauge (wired as a 30 A circuit would be) copper")
    assert "At 150 feet the voltage drop" in shop_sums.wire_for_amps(None, "what size wire for 50 amps 150 feet?")
    assert "electrician" in shop_sums.wire_for_amps(None, "what wire for 100 amps")
    assert assistant_turn._own_tool_for(SimpleNamespace(), "what gauge wire do I need for a 20 amp circuit?") == (
        "wire_for_amps", True)
    assert assistant_turn._own_tool_for(SimpleNamespace(), "what size wire for my dryer?") is None
