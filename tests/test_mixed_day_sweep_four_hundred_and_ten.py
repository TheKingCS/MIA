"""
tests/test_mixed_day_sweep_four_hundred_and_ten.py — mixed day sweep 410, dogs in winter.

What it is: the fixes from putting a dog's winter through whole turns. What it does: checks that an outside dog kept
warm, its house's bedding and the barn, frostbite, paw fur, not going out in the snow, a freezing bowl and an old dog
stiff in the cold reach core/animal_facts' new DOGS_COLD rows, each of which went to the model, and that antifreeze
keeps the emergency answer. How: the route list and animal_facts.say.
"""

from core import animal_facts, assistant_turn


def _routes(said: str) -> list:
    """The tools whose routes take these words."""
    return [n for n, p, *_ in assistant_turn._OWN_TOOLS if p.search(said)]


def test_dogs_in_winter_reach_their_rows():
    for said, start in (("how do I keep my outside dog warm", "Keeping an outside dog warm"),
                        ("what bedding for a dog house", "Keeping an outside dog warm"),
                        ("can my dog sleep in the barn in winter", "Keeping an outside dog warm"),
                        ("can dogs get frostbite", "Frostbite in dogs"),
                        ("should I trim my dog's paw fur in winter", "Trimming a dog's paw fur"),
                        ("my dog won't go outside to pee in the snow", "A dog that won't go out to pee"),
                        ("my dog's water bowl keeps freezing", "A dog's water bowl freezing"),
                        ("my old dog is stiff in the cold", "An old dog stiff in the cold")):
        assert "animal_facts" in _routes(said), said
        assert animal_facts.say(None, said).startswith(start), said


def test_antifreeze_keeps_the_emergency_answer():
    assert animal_facts.say(None, "my dog ate antifreeze").startswith("Call your vet or an emergency vet now")
