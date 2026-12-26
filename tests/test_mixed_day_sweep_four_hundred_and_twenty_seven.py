"""
tests/test_mixed_day_sweep_four_hundred_and_twenty_seven.py — mixed day sweep 427, cattle in winter.

What it is: the fixes from putting cattle in winter through whole turns. What it does: checks that open water,
frostbite, salt and how much a cow drinks reach core/animal_facts' new GOATS_COLD rows, each of which went to the
model, and that a shivering calf gets the cold-calf answer instead of the goat one. How: the route list and
animal_facts.say.
"""

from core import animal_facts, assistant_turn


def _routes(said: str) -> list:
    """The tools whose routes take these words."""
    return [n for n, p, *_ in assistant_turn._OWN_TOOLS if p.search(said)]


def test_cattle_in_winter_reach_their_rows():
    for said, start in (("how do I keep the cattle water from freezing", "Keeping cattle water open"),
                        ("my cow has frostbite on her ears", "Frostbite on cattle"),
                        ("do cows need a salt block", "Salt for cattle"),
                        ("how much does a cow drink a day", "How much a cow drinks")):
        assert "animal_facts" in _routes(said), said
        assert animal_facts.say(None, said).startswith(start), said


def test_a_shivering_calf_is_a_cold_calf_not_a_goat():
    assert animal_facts.say(None, "my calf is shivering").startswith("A weak, cold calf")
    assert animal_facts.say(None, "my goat is shivering").startswith("A shivering goat or sheep")
