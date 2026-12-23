"""
tests/test_mixed_day_sweep_three_hundred_and_forty_five.py — mixed day sweep 345, the animals in winter.

What it is: the fixes from putting winter animal care through whole turns. What it does: checks that "my hen has
frostbite on her comb" is the hen's, not a person's emergency ("her" read as a person gave the floor's frostbite
steps), while a person's frostbite and "the dog bit her" still are; and that a heat lamp for goats, the coop door at
night, rabbits in winter and how cold it gets tonight reach code (each went to the model). How: the floor's kinds, the
route list and core/animal_facts.say.
"""

from core import animal_facts, assistant_turn, first_aid_floor


def _routes(said: str) -> list:
    """The tools whose routes take these words."""
    return [n for n, p, *_ in assistant_turn._OWN_TOOLS if p.search(said)]


def test_an_animals_frostbite_is_the_animals():
    assert first_aid_floor.kinds("my hen has frostbite on her comb") == []
    assert first_aid_floor.kinds("the goat has frostbite on her ears") == []
    assert first_aid_floor.kinds("my wife has frostbite on her toes") == ["hypothermia"]
    assert first_aid_floor.kinds("my dog bit her and she has frostbite") == ["hypothermia"]
    assert "frostbite" in animal_facts.say(None, "my hen has frostbite on her comb")


def test_winter_care_reaches_code():
    assert "animal_facts" in _routes("do goats need a heat lamp")
    assert "don't need a heat lamp" in animal_facts.say(None, "do goats need a heat lamp")
    assert "animal_facts" in _routes("should I close the coop door at night in winter")
    assert animal_facts.say(None, "should I close the coop door at night in winter").startswith("Close the coop")
    assert "animal_facts" in _routes("do rabbits need extra food in winter")
    assert "get_weather" in _routes("how cold is it supposed to get tonight")
