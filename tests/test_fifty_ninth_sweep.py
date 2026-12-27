"""
tests.test_fifty_ninth_sweep
==============================

A shop sweep (2026-12-02): a screw's or a lag's pilot hole, a joist's span (from core/build_calcs' own table, so the
two never disagree), and the shop's rules of thumb (studs, framing nails, deck screws, a screw's length, a drain's
slope, a sheet's weight, sandpaper), each in code (core/shop_facts) where the model had answered.
"""

from __future__ import annotations

from types import SimpleNamespace

from core import assistant_turn, build_calcs, shop_facts


def _route(words):
    """The own-tool route his words take, or None."""
    return assistant_turn._own_tool_for(SimpleNamespace(), words)


def test_pilot_holes_and_a_joist_s_span():
    """A lag's and a screw's bit; the span is the calculators' own."""
    assert shop_facts.pilot_hole(None, "what size drill bit for a 1/4 inch lag screw?").startswith(
        "A 1/4 in lag screw: a 5/32 in pilot in softwood, 3/16 in hardwood")
    assert shop_facts.pilot_hole(None, "what size pilot hole for a #8 screw?").startswith(
        "A #8 wood screw: a 3/32 in pilot in softwood, 7/64 in hardwood")
    assert dict(build_calcs.JOIST_SPANS)["2x8"] == 11.5
    assert "spans about 11 ft 6 in" in shop_facts.span_for(None, "how far can a 2x8 span?")


def test_the_shop_questions_route():
    """Each to its own tool; a masonry bit goes to core/craft_rules' concrete drilling answer (sweep 474; it was the
    model's when this sweep ran, before that answer existed)."""
    for words, name in (("what size drill bit for a 1/4 inch lag screw?", "pilot_hole"),
                        ("what size pilot hole for a #8 screw?", "pilot_hole"),
                        ("how far can a 2x8 span?", "span_for"),
                        ("how far apart should studs be?", "shop_rule"),
                        ("what size nails for framing?", "shop_rule"),
                        ("what screws for a deck?", "shop_rule"),
                        ("how long should a screw be for 3/4 plywood?", "shop_rule"),
                        ("what's the slope for a drain pipe?", "shop_rule"),
                        ("how much does a sheet of plywood weigh?", "shop_rule"),
                        ("what grit sandpaper for finishing?", "shop_rule")):
        assert _route(words) == (name, True), words
    assert _route("what drill bit for concrete?") == ("craft_rule", True)
