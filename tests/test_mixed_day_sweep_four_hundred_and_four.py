"""
tests/test_mixed_day_sweep_four_hundred_and_four.py — mixed day sweep 404, the coop in deep winter.

What it is: the fixes from putting a hard winter in the coop through whole turns. What it does: checks that winter
light, eggs freezing and hens staying in from the snow (sweep 354's row, widened for "go outside") reach core/
animal_facts answers no route reached, and that frost inside the coop, scratch, a frozen egg and space per bird reach its new COOP_COLD rows ahead of "what can it eat",
each of which went to the model or "which animal?". How: the route list and animal_facts.say.
"""

from core import animal_facts, assistant_turn


def _routes(said: str) -> list:
    """The tools whose routes take these words."""
    return [n for n, p, *_ in assistant_turn._OWN_TOOLS if p.search(said)]


def test_the_coop_in_deep_winter_reaches_its_rows():
    for said, start in (("why is there frost inside the coop", "Frost inside the coop"),
                        ("my chickens won't go outside in the snow", "Many hens won't walk on snow"),
                        ("should I add light to the coop in winter", "Lights for winter laying"),
                        ("should I feed chickens scratch in winter", "Scratch in winter"),
                        ("my eggs are freezing", "Keeping eggs from freezing"),
                        ("can I eat a frozen egg", "A frozen egg"),
                        ("how many chickens per square foot in the coop", "Space for chickens")):
        assert "animal_facts" in _routes(said), said
        assert animal_facts.say(None, said).startswith(start), said
