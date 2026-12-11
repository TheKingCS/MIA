"""A sweep of building, fencing and lane questions (2026-12-11): forty went through whole turns with a stubbed model;
28 had gone to the model. Each now reaches core/shop_facts' building rows (a post in concrete, woven wire, an H
brace, an electric fence, concrete by hand, a slab, a shed's foundation, framing, rafters, a metal roof, insulating a
shed, drywall, a flapper, PEX, power to a shed, a deck, a level floor, stairs, a retaining wall, a gate, a pole barn,
a gravel drive, a pothole, a culvert, a chicken run), each with its permit, dig-safe or safety line where it matters.
"""

from types import SimpleNamespace

import tools.cloud_tests as ct

ct.stub_missing()

from core import assistant_turn as at, shop_facts  # noqa: E402

BUILD = [
    "how do I set a fence post in concrete?", "how do I stretch woven wire fence?", "how do I build an h brace?",
    "how do I install an electric fence?", "how do I mix concrete by hand?", "how do I pour a concrete slab?",
    "how thick should a shed slab be?", "how do I build a shed foundation?", "how do I frame a wall?",
    "how far apart are rafters?", "how do I put on a metal roof?", "how much overhang on a metal roof?",
    "how do I insulate a shed?", "how do I hang drywall?", "how do I replace a toilet flapper?",
    "how do I use pex fittings?", "how do I run power to a shed?", "how do I build a deck?", "how do I level a floor?",
    "how do I build stairs?", "what's the rise and run for stairs?", "how do I build a retaining wall?",
    "how do I build a gate that doesn't sag?", "how do I build a pole barn?", "how do I lay a gravel driveway?",
    "how do I fix a pothole in a gravel road?", "how do I install a culvert?", "how do I build a chicken run?",
]
AWAY = ["how do I level up faster?", "how do I frame a picture?", "how do I build a website?",
        "how do I run power to my phone?", "how do I build my credit?"]


def _routed(said):
    """The name of the tool `_own_tool_for` picks for these words, or None."""
    hit = at._own_tool_for(SimpleNamespace(), said)
    return hit[0] if hit else None


def test_each_building_question_from_the_sweep_reaches_the_shop_table_and_gets_an_answer():
    for said in BUILD:
        assert _routed(said) == "shop_rule", said
        assert shop_facts.shop_rule(said), said


def test_questions_that_only_sound_like_them_stay_away():
    for said in AWAY:
        assert _routed(said) != "shop_rule", said


def test_the_building_answers_carry_their_permit_dig_and_safety_lines():
    rule = shop_facts.shop_rule
    for said in ("how do I set a fence post in concrete?", "how do I pour a concrete slab?",
                 "how do I build a retaining wall?", "how do I run power to a shed?", "how do I build a pole barn?"):
        assert "811" in rule(said), said
    assert "licensed electrician" in rule("how do I run power to a shed?")
    assert "never nailed" in rule("how do I build a deck?")
    assert "engineer" in rule("how do I build a retaining wall?")
    assert "fall protection" in rule("how do I put on a metal roof?")
    assert "never charge barbed wire" in rule("how do I install an electric fence?")
    assert "wet concrete burns skin" in rule("how do I mix concrete by hand?")
