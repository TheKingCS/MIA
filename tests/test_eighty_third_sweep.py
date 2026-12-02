"""
tests.test_eighty_third_sweep
===============================

An equipment sweep (2026-12-02): a tractor's size and attachments, implement and PTO horsepower, a 3-point hitch's
lift, greasing, a diesel's white smoke, cold starts and bleeding, gas or diesel, storing a mower, a mower blade, bar
oil, transmission fluid, a check engine light, an oil change, a serpentine belt, a tractor tire and a hydraulic leak
(core/equipment_rules), and brake fluid, coolant, belts and plugs' intervals (core/maintenance_said), each where the
model had answered; "how do I bleed a diesel engine?", which had got the bleeding first aid, is the engine's, and a
real bleed beside it still the floor's; and a fresh review's cases (bleeding tractor injuries still first aid, a tractor's
shed, a two-stroke's winter, common-rail lines, a timing chain).
"""

from __future__ import annotations

from types import SimpleNamespace

from core import assistant_turn, equipment_rules, first_aid_floor, maintenance_said


def _route(words):
    """The own-tool route his words take, or None."""
    return assistant_turn._own_tool_for(SimpleNamespace(), words)


def test_each_machine_by_its_words():
    """Each by its subject, routed; the dangers said first (white smoke a gas engine's and a diesel's)."""
    for words, start in (("what size tractor do I need for 10 acres?", "A tractor by the land"),
                         ("how much horsepower do I need for a brush hog?", "PTO horsepower for an implement"),
                         ("what attachments should I get for my tractor?", "The tractor attachments"),
                         ("how do I grease a tractor?", "Greasing a tractor"),
                         ("how do I bleed a diesel engine?", "Bleeding air from a diesel"),
                         ("why is my tractor smoking white?", "White smoke (from a gas engine"),
                         ("why is my diesel hard to start in the cold?", "A diesel hard to start in the cold"),
                         ("what's the difference between gas and diesel?", "Gas against diesel"),
                         ("how do I store a lawn mower for winter?", "Storing a mower or small engine"),
                         ("how do I sharpen a mower blade?", "Sharpening a mower blade: pull the spark plug wire"),
                         ("what's the bar oil for a chainsaw?", "Bar and chain oil"),
                         ("how much weight can a 3 point hitch lift?", "A 3-point hitch's lift"),
                         ("what's PTO horsepower?", "PTO horsepower is the power"),
                         ("how do I check transmission fluid?", "Checking transmission fluid"),
                         ("why is my check engine light on?", "A check engine light"),
                         ("how do I replace a serpentine belt?", "Changing a serpentine belt"),
                         ("how do I change my oil?", "Changing oil"),
                         ("how do I change a tire on a tractor?", "A tractor tire"),
                         ("how do I fix a hydraulic leak?", "A hydraulic leak: never feel for it with a hand")):
        assert equipment_rules.equipment_rule(None, words).startswith(start), words
        assert _route(words) == ("equipment_rule", True), words
    assert "starting fluid" in equipment_rules.equipment_rule(None, "why is my diesel hard to start in the cold?")


def test_intervals_the_floor_and_jumping_a_tractor():
    """Brake fluid and the rest's intervals; bleeding an engine never first aid, a real bleed still the floor's;
    jumping a tractor the truck rule's."""
    for words, start in (("how often should I change my brake fluid?", "Brake fluid"),
                         ("how often should I change coolant?", "Coolant (antifreeze)"),
                         ("how often should I replace my serpentine belt?", "A serpentine belt"),
                         ("how often should I change spark plugs?", "Spark plugs")):
        assert maintenance_said.typical(words).startswith(start), words
    assert first_aid_floor.teach("how do I bleed a diesel engine?") is None
    assert first_aid_floor.teach("how do I stop bleeding?").startswith("The standard first aid")
    assert first_aid_floor.detect("I cut myself bleeding the diesel and it won't stop bleeding") == "bleeding"
    assert _route("how do I jump a tractor?") == ("truck_rule", True)


def test_the_review_of_the_machines_round():
    """Bleeding tractor injuries are first aid again; a tractor's shed or the truck that pulls it, a lawn mower's own
    horsepower and greasing a mower never these; a chainsaw winterized as a two-stroke; common-rail lines never
    cracked; a flashing engine light means stop; a timing chain its own (the review, 2026-12-02)."""
    for words in ("how do I treat bleeding tractor injuries", "how do I stop a bleeding engine cut"):
        assert first_aid_floor.teach(words).startswith("The standard first aid"), words
    for words in ("how big do I need for my tractor shed", "how much horsepower do I need for my truck to pull my tractor",
                  "how much horsepower do I need for a lawn mower", "how do I grease my mower"):
        assert _route(words) is None, words
    saw = equipment_rules.equipment_rule(None, "how do I winterize my chainsaw")
    assert saw.startswith("Storing a chainsaw or other two-stroke") and "no crankcase oil" in saw
    assert "never crack an injector line" in equipment_rules.equipment_rule(None, "how do I bleed a diesel engine?")
    assert "stop driving it" in equipment_rules.equipment_rule(None, "why is my check engine light on?")
    assert maintenance_said.typical("how often should I replace my timing chain").startswith("A timing chain")
