"""
tests/test_mixed_day_sweep_five_hundred_and_forty_four.py — mixed day sweep 544, a dog.

What it is: the fixes from putting a day of dog questions through whole turns. What it does: checks that how much
water a dog drinks reaches core/animal_facts' new row, a rabies shot the shots row (widened), and how much a dog
should eat, trimming its nails and too cold outside their older rows; and that a cat's water gets the new row too.
How: the route list and animal_facts.say.
"""

from core import animal_facts, assistant_turn


def _routes(said: str) -> list:
    """The tools whose routes take these words."""
    return [n for n, p, *_ in assistant_turn._OWN_TOOLS if p.search(said)]


def test_dog_questions_reach_their_rows():
    for said, start in (("how much should my dog eat a day", "Feeding a dog"),
                        ("how often should I trim my dog's nails", "Trimming a dog's nails"),
                        ("how often do dogs need a rabies shot", "Shots:"),
                        ("is it too cold to leave the dog outside", "Too cold for a dog outside"),
                        ("how much water should a dog drink", "Water for a dog")):
        assert "animal_facts" in _routes(said), said
        assert animal_facts.say(None, said).startswith(start), said


def test_a_cat_s_water_gets_the_new_row():
    assert animal_facts.say(None, "how much water does a cat drink").startswith("Water for a dog")
    assert "a cat about" in animal_facts.say(None, "how much water does a cat drink")
