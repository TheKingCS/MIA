"""
tests.test_hundred_thirty_first_sweep
=======================================

The truck and the house, through a whole turn (a sweep, 2026-12-03): changing a tire, bleeding brakes and what oil
the truck takes (core/truck_facts), replacing an outlet, wiring a light switch and a dryer's breaker
(core/house_fixes, each with the breaker off and tested first, and an electrician for what's unsure), and "should I
plant today?" (what's due to plant now) went to the model. Its review: a cover or plate, a furnace's switch, a tub's
plug and a dryer that trips are never the wiring answers.
"""

from __future__ import annotations

from core import assistant_turn, house_fixes, truck_facts


def _routes(said):
    """The routes whose words match, in order."""
    return [name for name, rx, *rest in assistant_turn._OWN_TOOLS if rx.search(said)]


def test_each_reaches_its_route():
    """Each question's route."""
    for said, name in (("how do I change a tire?", "truck_rule"), ("how do I change a tire on my truck?", "truck_rule"),
                       ("how do I bleed brakes?", "truck_rule"), ("what oil does my truck take?", "truck_rule"),
                       ("how do I replace an outlet?", "house_fix"), ("how do I wire a light switch?", "house_fix"),
                       ("what size breaker for a dryer?", "house_fix"), ("should I plant today?", "what_to_plant")):
        assert name in _routes(said), said


def test_the_new_rules_say_safety_first():
    """Each electrical answer starts from the breaker off and tested; the tire never trusts a jack."""
    for said in ("how do I replace an outlet?", "how do I wire a light switch?"):
        answer = house_fixes.house_fix(None, said)
        assert "breaker off" in answer and "electrician" in answer, said
    assert house_fixes.house_fix(None, "what size breaker for a dryer?").startswith("An electric dryer: a 30 A")
    assert "Never get under a truck held only by a jack" in truck_facts.truck_rule("how do I change a tire?")
    assert truck_facts.truck_rule("how do I bleed brakes?").startswith("Bleeding brakes")
    assert truck_facts.truck_rule("what oil does my truck take?").startswith("Your truck's oil")


def test_the_thirteenth_reviews_house_cases():
    """A cover or plate, a furnace's pressure switch, a tub's drain plug and a dryer that trips are never the wiring
    or the new-install answers (a fresh review of 31a479e8)."""
    for said in ("how do I replace an outlet cover", "how do I change the light switch plate",
                 "how do I replace the pressure switch on my furnace", "how do I replace the drain plug in my tub",
                 "my dryer keeps tripping the breaker"):
        answer = house_fixes.house_fix(None, said) or ""
        assert not answer.startswith(("Replacing an outlet", "Wiring a single-pole", "An electric dryer")), said
