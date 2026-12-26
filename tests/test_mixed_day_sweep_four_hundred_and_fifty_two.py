"""
tests/test_mixed_day_sweep_four_hundred_and_fifty_two.py — mixed day sweep 452, dogs and cats in winter.

What it is: the fixes from putting pets in winter through whole turns. What it does: checks that a barn cat's shelter
(it got the survival course's shelter for a person), antifreeze and feeding more in winter reach new DOGS_COLD rows, a
cat's water bowl sweep 410's dog row (widened), and an outdoor cat in winter and a dog outside in the cold core/animal_facts' answers no
route reached; a dog that drank antifreeze still gets the emergency, and house training a cat isn't the shelter
answer. The survival course's shelter lesson stands aside for a barn cat. How: the route list, animal_facts.say and
lesson_answer.reply.
"""

from core import animal_facts, assistant_turn, lesson_answer


def _routes(said: str) -> list:
    """The tools whose routes take these words."""
    return [n for n, p, *_ in assistant_turn._OWN_TOOLS if p.search(said)]


def test_pets_in_winter_reach_their_rows():
    for said, start in (("how do I make a shelter for a barn cat", "A winter shelter for a barn or outdoor cat"),
                        ("my cat's water bowl freezes", "A dog's water bowl freezing"),
                        ("is antifreeze poisonous to dogs", "Antifreeze is deadly to dogs and cats"),
                        ("should I feed my dog more in winter", "Feeding a dog or cat in winter"),
                        ("can my outdoor cat stay out in winter", "Cats can go out in the snow"),
                        ("how long can a dog stay outside in the cold", "Too cold for a dog outside")):
        assert "animal_facts" in _routes(said), said
        assert animal_facts.say(None, said).startswith(start), said


def test_a_dog_that_drank_antifreeze_and_house_training_keep_their_answers():
    assert not animal_facts.say(None, "my dog drank antifreeze").startswith("Antifreeze is deadly")
    assert not (animal_facts.say(None, "how do I house train my cat") or "").startswith("A winter shelter")


def test_the_shelter_lesson_stands_aside_for_a_barn_cat():
    assert lesson_answer.reply(None, "how do I make a shelter for a barn cat") is None
