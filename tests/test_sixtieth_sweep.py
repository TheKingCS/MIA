"""
tests.test_sixtieth_sweep
===========================

A truck and tractor sweep (2026-12-02): a trailer's tongue weight, a truck's towing and payload, gravel and
firewood by the load, hitch balls, trailer tires, greasing a tractor, jump-starting and a small engine's oil
(core/truck_facts); and a fresh review of the shop's facts: grit only for wood or drywall (never a grinder's,
concrete's or a lawn's), a machine screw or a bolt never given a wood screw's pilot, "flagstone" never a lag, a header,
rafter or deck joist never a floor joist's span, the corrected figures (16d sinkers 3 1/4 in, the IRC's drain slopes,
A153 for nails and screws); and a cord's weight asked with no wood named, the weight first (core/firewood).
"""

from __future__ import annotations

from types import SimpleNamespace

from core import assistant_turn, shop_facts, truck_facts


def _route(words):
    """The own-tool route his words take, or None."""
    return assistant_turn._own_tool_for(SimpleNamespace(), words)


def test_tongue_weight_and_the_truck_s_rules():
    """10 to 15% on a bumper hitch, 15 to 25% on a gooseneck; each rule routed."""
    assert truck_facts.tongue_weight(None, "what's the tongue weight for a 5000 lb trailer?").startswith(
        "For a 5,000 lb loaded trailer on a bumper hitch: about 500 to 750 lb")
    assert "1,800 to 3,000 lb" in truck_facts.tongue_weight(None, "tongue weight for a 12k gooseneck")
    for words in ("how much can my truck tow?", "how much weight can a half ton pickup carry?",
                  "what size hitch ball do I need?", "how much does a cord of wood weigh in a truck?",
                  "how many yards of gravel fit in a pickup?", "what tire pressure for a trailer?",
                  "how often should I grease my tractor?", "how do I jump start a truck?",
                  "what oil does a small engine take?"):
        assert _route(words) == ("truck_rule", True), words
    assert _route("what's the tongue weight for a 5000 lb trailer?") == ("tongue_weight", True)


def test_the_shop_review_s_cases():
    """Each misreading the review found, now refused or answered as meant."""
    for words in ("what grit for a grinder?", "what grit for concrete?", "what grit for sharpening a chisel?",
                  "what grit for my lawn?", "how long should the screw be for a machine screw in steel?",
                  "how long do screws last in treated decks", "how much does a bag of drywall mud weigh"):
        assert shop_facts.shop_rule(words) is None, words
    assert shop_facts.shop_rule("what grit for sanding drywall?").startswith("Drywall mud: 120 to 150 grit")
    assert shop_facts.shop_rule("how long should my screws be for drywall?").startswith("Drywall screws: 1 1/4 in")
    for words in ("what size pilot hole for a #10 screw in flagstone?", "drill bit for a #10 machine screw"):
        assert shop_facts.pilot_hole(None, words).startswith("That isn't a wood screw's pilot"), words
    assert _route("what drill bit for a 5/16 x 4 lag screw?") == ("pilot_hole", True)
    for words in ("how far can a 2x10 header span", "how far can a 2x8 rafter span", "how far can a 2x6 deck joist span",
                  "2 x 8 span 24 inches on center", "how far can a 12x8 beam span"):
        assert "has its own span table" in shop_facts.span_for(None, words), words
    assert shop_facts.span_for(None, "how far can a 2x4 span").startswith("A 2x4 isn't sized as a floor joist")
    rules = " ".join(answer for _p, answer in shop_facts.RULES)
    assert "3 1/4 in sinkers" in rules and "2 1/2 in and smaller" in rules and "ASTM A153" in rules


def test_a_cord_s_weight_leads_with_the_weight():
    """"How much does a cord of wood weigh?" with no wood named: the weight first, a face cord a third; a named wood
    its own figure; the best firewood still the list."""
    from core import firewood

    assert firewood.say_species(None, "how much does a cord of wood weigh?").startswith(
        "A full cord (4 by 4 by 8 ft) of seasoned hardwood weighs about 3,000 to 4,500 lb")
    assert "a third of that" in firewood.say_species(None, "how much does a face cord of wood weigh?")
    assert firewood.say_species(None, "how much does a cord of oak weigh?").startswith("A seasoned cord of red oak")
    assert firewood.say_species(None, "what's the best firewood?").startswith("The hottest firewood")


def test_the_truck_review_s_cases():
    """The trailer's weight with its unit and the largest of them, never a length, an axle or a ball size; kg and tons;
    a ball joint, a tow truck, "carry over", jumping a fence and a truck's own tires never a hitch's answer; an old
    tractor's 6 volts warned of (the review, 2026-12-02)."""
    for words, start in (("what's the tongue weight for a 16 ft trailer with 5000 lb?", "For a 5,000 lb"),
                         ("tongue weight for a 2 axle 7000 lb trailer?", "For a 7,000 lb"),
                         ("how much tongue weight for a 2,000 lb tongue on a 10,000 lb trailer?", "For a 10,000 lb"),
                         ("tongue weight for a 3,500lbs trailer?", "For a 3,500 lb"),
                         ("tongue weight for a 2000 kg trailer?", "For a 4,409 lb"),
                         ("tongue weight for a trailer that weighs 3 tons?", "For a 6,000 lb"),
                         ("tongue weight for a 24 foot gooseneck?", "Tongue weight is about 15% to 25%"),
                         ("tongue weight for my 1 7/8 ball trailer?", "Tongue weight is about 10% to 15%")):
        assert truck_facts.tongue_weight(None, words).startswith(start), words
    for words in ("what ball for a ball joint?", "my truck's ball joint is bad", "how much can my truck carry over to next "
                  "year?", "I carry a gun in my truck", "how much can a tow truck tow?", "how do I tow the car with a "
                  "strap", "jump the fence with the tractor", "what tire pressure for the truck when pulling a trailer"):
        assert truck_facts.truck_rule(words) is None, words
    assert "6-volt or positive-ground" in truck_facts.truck_rule("how do i jump start my tractor?")
    assert _route("how much can my truck pull?") == ("truck_rule", True)
