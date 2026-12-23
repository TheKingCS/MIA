"""
tests/test_mixed_day_sweep_three_hundred_and_sixty_three.py — mixed day sweep 363, the dog and cat in winter.

What it is: the fixes from putting pets in winter through whole turns. What it does: checks that too cold to walk the
dog (an answer core/animal_facts had, with no route) is routed, and that salt and ice balls on paws, a dog eating snow,
a cat out in the snow, a dog's coat, barn cats, a frozen bowl, sleeping outside and a pet by the stove reach
`PETS_WINTER` (each went to the model), checked last so the older pet rows and emergencies come first. How:
animal_facts.pet_answer and the route list.
"""

from core import animal_facts, assistant_turn


def _routes(said: str) -> list:
    """The tools whose routes take these words."""
    return [n for n, p, *_ in assistant_turn._OWN_TOOLS if p.search(said)]


def test_pets_in_winter_reach_their_rows():
    for said, start in (("is it too cold to walk the dog", "Too cold for a dog outside"),
                        ("is salt bad for dog paws", "Road salt and ice melt"),
                        ("my dog has ice balls in his paws", "Road salt and ice melt"),
                        ("the dog ate snow", "A dog eating a little clean snow"),
                        ("my cat wants to go outside in the snow", "Cats can go out in the snow"),
                        ("does my dog need a coat", "A coat helps small"),
                        ("how do I keep the barn cats warm", "Barn cats in winter"),
                        ("the dog's water bowl froze outside", "A frozen water bowl"),
                        ("can the dog sleep outside in winter", "Only a dog bred for it"),
                        ("the cat is sleeping by the wood stove", "Pets love a stove's warmth")):
        assert "pet_care" in _routes(said), said
        assert animal_facts.pet_answer(said).startswith(start), said


def test_a_poisoning_still_comes_first():
    assert animal_facts.pet_answer("the dog drank antifreeze").startswith("Call your vet")
