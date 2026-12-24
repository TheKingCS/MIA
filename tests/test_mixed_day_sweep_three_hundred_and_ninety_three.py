"""
tests/test_mixed_day_sweep_three_hundred_and_ninety_three.py — mixed day sweep 393, ice fishing and deep cold.

What it is: the fixes from putting a day on the ice and in the cold through whole turns. What it does: checks that ice
fishing gear, bait, drilling a hole and hiking in snow reach core/woods_rules' new DEEP_COLD rows, that warm hands and
dressing for below zero (both widened), frostbite's signs and wind chill (new) reach core/offgrid_rules, each of which
went to the model, and that a chicken's frostbitten comb keeps its own answer. How: the route list and the answer
functions.
"""

from core import animal_facts, assistant_turn, offgrid_rules, woods_rules


def _routes(said: str) -> list:
    """The tools whose routes take these words."""
    return [n for n, p, *_ in assistant_turn._OWN_TOOLS if p.search(said)]


def test_the_ice_reaches_its_rows():
    for said, start in (("what do I need for ice fishing", "Ice fishing gear"),
                        ("what bait for ice fishing", "Ice fishing bait"),
                        ("how do I drill an ice hole", "Drilling an ice hole"),
                        ("can I go hiking in the snow", "Hiking in snow")):
        assert "woods_rule" in _routes(said), said
        assert woods_rules.woods_rule(None, said).startswith(start), said


def test_the_cold_reaches_its_rows():
    for said, start in (("how do I keep my hands warm ice fishing", "Warming cold hands"),
                        ("how do I dress for below zero", "Dressing for the cold"),
                        ("what are the signs of frostbite", "Frostbite's signs"),
                        ("what is wind chill", "Wind chill is")):
        assert "offgrid_rule" in _routes(said), said
        assert offgrid_rules.offgrid_rule(None, said).startswith(start), said


def test_a_frostbitten_comb_keeps_its_answer():
    assert "comb" in animal_facts.say(None, "my chicken's comb has frostbite").lower()
