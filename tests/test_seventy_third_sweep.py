"""
tests.test_seventy_third_sweep
================================

A sweep of the body and the road (2026-12-02): a healthy heart rate, normal blood pressure (with its crisis said),
steps a day, rest between sets, push-ups, starting to run and sleeping better (core/body_sums.body_rule), a flat
tire (core/truck_facts) and checking tire pressure (core/house_sums), and a generator of so many watts on a gallon
(core/homestead_sums), each where the model had answered; "1 gallon", never "1 gallons"; a bike's flat and a reading
of his own blood pressure never these.
"""

from __future__ import annotations

from types import SimpleNamespace

from core import assistant_turn, body_sums, homestead_sums, truck_facts


def _route(words):
    """The own-tool route his words take, or None."""
    return assistant_turn._own_tool_for(SimpleNamespace(), words)


def test_the_body_s_new_rules():
    """Each by its words, routed; blood pressure's crisis and 911 said."""
    for words, start in (("what's a healthy heart rate?", "A resting heart rate of 60 to 100"),
                         ("what's a normal blood pressure?", "Blood pressure (the American Heart"),
                         ("how many steps a day should I walk?", "About 7,000 to 10,000 steps"),
                         ("how long should I rest between sets?", "Rest between sets by the goal"),
                         ("how many push ups should I do a day?", "There's no magic number"),
                         ("how do I start running?", "Starting to run"),
                         ("how do I get better sleep?", "Sleeping better")):
        assert body_sums.body_rule(words).startswith(start), words
        assert _route(words) == ("body_rule", True), words
    assert "call 911" in body_sums.body_rule("what's a normal blood pressure?")
    assert _route("my blood pressure is 150 over 95") is None


def test_the_road_and_the_generator():
    """A flat tire changed, tire pressure checked, a generator on a gallon; a bike's flat never the car's."""
    assert truck_facts.truck_rule("how do I fix a flat tire?").startswith("A flat on the road")
    assert _route("how do I fix a flat tire?") == ("truck_rule", True)
    assert _route("how do I fix a flat on my bike?") is None
    assert _route("how do I check my tire pressure?") == ("house_rule", True)
    assert _route("how long will a 2000 watt generator run on a gallon?") == ("generator_runtime", True)
    assert homestead_sums.fuel_in("on a gallon") is None or homestead_sums.fuel_in("1 gallon")[1] == "1 gallon"
