"""
tests/test_mixed_day_sweep_five_hundred_and_twenty_nine.py — mixed day sweep 529, a road trip.

What it is: the fixes from putting a day of road trip questions through whole turns. What it does: checks that
staying awake and how often to stop reach core/truck_facts' new long-drive row, a dog in the car core/animal_facts'
new row, food cold on a trip core/offgrid_rules' cooler row (widened), and the check engine light and a flat on the
highway their older rows; "teach me to garden" now starts the gardening course; an oil change and a dog hit by a car
stay out of the new rows. How: the route list and each module's answer.
"""

from core import animal_facts, assistant_turn, equipment_rules, offgrid_rules, paths, truck_facts


def _routes(said: str) -> list:
    """The tools whose routes take these words."""
    return [n for n, p, *_ in assistant_turn._OWN_TOOLS if p.search(said)]


def test_road_trip_questions_reach_their_rows():
    for said, start in (("how do I stay awake driving", "On a long drive"),
                        ("how often should I stop on a long drive", "On a long drive"),
                        ("what do I do if I get a flat on the highway", "A flat on the road")):
        assert "truck_rule" in _routes(said), said
        assert truck_facts.truck_rule(said).startswith(start), said
    assert "animal_facts" in _routes("how do I keep the dog calm in the car")
    assert animal_facts.say(None, "how do I keep the dog calm in the car").startswith("A dog in the car")
    assert "offgrid_rule" in _routes("how do I keep food cold on a road trip")
    assert offgrid_rules.offgrid_rule(None, "how do I keep food cold on a road trip").startswith("Keeping a cooler cold")
    assert "equipment_rule" in _routes("the check engine light came on during a trip")
    assert equipment_rules.equipment_rule(None, "the check engine light came on during a trip").startswith("A check engine light")


def test_teach_me_to_garden_finds_the_gardening_course():
    assert paths.find_program(None, "teach me to garden").id == "gardening"


def test_an_oil_change_and_a_hurt_dog_are_not_these_rows():
    assert not (truck_facts.truck_rule("how often should I change the oil") or "").startswith("On a long drive")
    assert not (animal_facts.say(None, "the dog got hit by a car") or "").startswith("A dog in the car")
