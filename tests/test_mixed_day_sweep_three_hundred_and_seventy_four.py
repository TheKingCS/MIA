"""
tests/test_mixed_day_sweep_three_hundred_and_seventy_four.py — mixed day sweep 374, the flock in deep winter.

What it is: the fixes from putting the flock's winter through whole turns. What it does: checks that a hen's feed (an
answer core/animal_facts had, with no route), the coop's window or vents in winter (it got the door's answer, or went
to the model), eggs freezing and chickens eating snow (each went to the model) reach their rows, and that closing the
coop door at night keeps the door's answer. How: the route list and animal_facts.say.
"""

from core import animal_facts, assistant_turn


def _routes(said: str) -> list:
    """The tools whose routes take these words."""
    return [n for n, p, *_ in assistant_turn._OWN_TOOLS if p.search(said)]


def test_the_flock_in_winter_reaches_its_rows():
    for said, start in (("how much feed do the chickens need", "A laying hen eats about 1/4 lb"),
                        ("should I close the coop window in winter", "A coop in winter needs its vents open"),
                        ("does the coop need ventilation in winter", "A coop in winter needs its vents open"),
                        ("how do I keep the eggs from freezing", "Keeping eggs from freezing"),
                        ("can chickens eat snow", "Chickens peck at snow")):
        assert "animal_facts" in _routes(said), said
        assert animal_facts.say(None, said).startswith(start), said


def test_closing_the_coop_door_keeps_its_answer():
    assert animal_facts.say(None, "should I close the coop door at night in winter").startswith("Close the coop's door")
