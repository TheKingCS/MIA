"""
tests/test_mixed_day_sweep_four_hundred_and_fifty_seven.py — mixed day sweep 457, goats in winter.

What it is: the fixes from putting a goat keeper's winter through whole turns. What it does: checks that a pregnant
doe lying down, a dry goat barn and warm water for goats reach new GOATS_COLD rows, a coat with no season the
blanketing row (widened), and blanketing, snow and a winter hoof trim the answers no route reached; washing a cow
with warm water isn't the winter water, and a horse's warm water stays sweep 433's. How: the route list and
animal_facts.say.
"""

from core import animal_facts, assistant_turn


def _routes(said: str) -> list:
    """The tools whose routes take these words."""
    return [n for n, p, *_ in assistant_turn._OWN_TOOLS if p.search(said)]


def test_goats_in_winter_reach_their_rows():
    for said, start in (("my pregnant doe is lying down a lot", "A pregnant doe lying down a lot"),
                        ("how do I keep the goat barn dry", "Keeping a goat barn dry"),
                        ("should I give my goats warm water", "Warm water in winter"),
                        ("do goats need a coat", "Blanketing goats"),
                        ("should I blanket my goat", "Blanketing goats"),
                        ("can goats stay out in the snow", "Goats hate snow"),
                        ("how do I trim goat hooves in winter", "Trimming a goat's hooves")):
        assert "animal_facts" in _routes(said), said
        assert animal_facts.say(None, said).startswith(start), said


def test_washing_with_warm_water_and_a_horses_water_stay_off_the_new_row():
    assert not (animal_facts.say(None, "wash the cow with warm water") or "").startswith("Warm water in winter")
    assert animal_facts.say(None, "should I give my horse warm water").startswith("A horse not drinking in winter")
