"""
tests/test_mixed_day_sweep_four_hundred_and_forty_seven.py — mixed day sweep 447, cattle in winter.

What it is: the fixes from putting a winter with cattle through whole turns. What it does: checks that a shivering cow
gets a cow's answer (it got the goat or sheep one, with their temperatures), that calves born in the snow (it got
"which animal?") reach a new row, that a windbreak reaches the cattle-in-winter row (widened) and minerals in winter
the cattle minerals row, which no route reached; goats, does and a cold calf keep their own answers. How: the route
list and animal_facts.say.
"""

from core import animal_facts, assistant_turn


def _routes(said: str) -> list:
    """The tools whose routes take these words."""
    return [n for n, p, *_ in assistant_turn._OWN_TOOLS if p.search(said)]


def test_cattle_in_winter_reach_their_rows():
    for said, start in (("can calves be born in the snow", "Calves born in the snow"),
                        ("do cattle need a windbreak", "Cattle in winter"),
                        ("do cows need mineral in winter", "Minerals for cattle")):
        assert "animal_facts" in _routes(said), said
        assert animal_facts.say(None, said).startswith(start), said


def test_a_shivering_cow_gets_a_cows_answer_and_the_others_keep_theirs():
    assert animal_facts.say(None, "my cow is shivering").startswith("A shivering cow")
    assert animal_facts.say(None, "my goat is shivering").startswith("A shivering goat or sheep")
    assert animal_facts.say(None, "the doe is shivering").startswith("A shivering goat or sheep")
    assert animal_facts.say(None, "my calf is cold and weak").startswith("A weak, cold calf")
