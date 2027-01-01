"""
tests/test_mixed_day_sweep_five_hundred_and_fifty_nine.py — mixed day sweep 559, bees.

What it is: the fixes from putting a day of beekeeping questions through whole turns. What it does: checks that a
beginner's bees reach core/animal_facts' new row, starting a beehive the older starting-with-bees row (widened) and a
bee suit the gear row, and that a dog breed or Italian food is never the bees'. How: the route list and
animal_facts.say.
"""

from core import animal_facts, assistant_turn


def _routes(said: str) -> list:
    """The tools whose routes take these words."""
    return [n for n, p, *_ in assistant_turn._OWN_TOOLS if p.search(said)]


def test_bee_questions_reach_their_rows():
    for said, start in (("how do I start a beehive", "Starting with bees"),
                        ("do I need to wear a bee suit", "Beekeeping gear"),
                        ("what's a good beginner bee breed", "Bees for a beginner")):
        assert "animal_facts" in _routes(said), said
        assert animal_facts.say(None, said).startswith(start), said


def test_a_dog_breed_or_italian_food_is_not_the_bees():
    for said in ("what's a good beginner dog breed", "is italian dressing good"):
        assert not (animal_facts.say(None, said) or "").startswith("Bees for a beginner"), said
