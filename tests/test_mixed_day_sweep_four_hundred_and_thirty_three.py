"""
tests/test_mixed_day_sweep_four_hundred_and_thirty_three.py — mixed day sweep 433, horses in winter.

What it is: the fixes from putting horses in winter through whole turns. What it does: checks that shoes, the farrier
and clipping reach core/animal_facts' answers no route reached, that snow balling in the hooves and warm water reach
older rows (widened), and that out in the snow, telling if he's cold, riding in snow and shivering reach new
HORSES_COLD rows, each of which went to the model; a bike in the snow stays out. How: the route list and
animal_facts.say.
"""

from core import animal_facts, assistant_turn


def _routes(said: str) -> list:
    """The tools whose routes take these words."""
    return [n for n, p, *_ in assistant_turn._OWN_TOOLS if p.search(said)]


def test_horses_in_winter_reach_their_rows():
    for said, start in (("how do I keep snow from balling in my horse's hooves", "Shoes in winter"),
                        ("can horses stay out in the snow", "Horses out in the snow"),
                        ("how do I tell if my horse is cold", "Telling if a horse is cold"),
                        ("should I give my horse warm water", "A horse not drinking in winter"),
                        ("does my horse need shoes in winter", "Shoes for a horse"),
                        ("how often should the farrier come in winter", "A horse's hooves are trimmed"),
                        ("can I ride my horse in the snow", "Riding in snow"),
                        ("my horse is shivering", "A shivering horse"),
                        ("how do I clip a horse for winter", "Clipping a horse")):
        assert "animal_facts" in _routes(said), said
        assert animal_facts.say(None, said).startswith(start), said


def test_a_shivering_horse_never_gets_the_goat_answer():
    assert not animal_facts.say(None, "the horse is shivering").startswith("A shivering goat or sheep")


def test_a_bike_in_the_snow_is_not_riding_a_horse():
    assert not (animal_facts.say(None, "can I ride my bike in the snow") or "").startswith("Riding in snow")
