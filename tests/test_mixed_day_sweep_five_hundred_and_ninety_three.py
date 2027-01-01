"""
tests/test_mixed_day_sweep_five_hundred_and_ninety_three.py — mixed day sweep 593, pets.

What it is: the fix from putting a day of dog and cat questions through whole turns. What it does: checks that "when
should my dog get shots?", "why does my dog scoot?" and "why is my cat throwing up?" reach core/animal_facts' rows
through the new route (the shots row widened for an adult dog or cat), and that the scooting answer names a cat too
(after its older opening, which older sweeps' tests read).
How: the route list and animal_facts.say.
"""

from core import animal_facts, assistant_turn


def _routes(said: str) -> list:
    """The tools whose routes take these words."""
    return [n for n, p, *_ in assistant_turn._OWN_TOOLS if p.search(said)]


def test_shots_scooting_and_throwing_up_reach_the_pet_rows():
    for said, start in (("when should my dog get shots", "Shots: puppies and kittens"),
                        ("why does my dog scoot", "A dog scooting"),
                        ("why does my cat scoot", "A dog scooting"),
                        ("why is my cat throwing up", "A cat throwing up")):
        assert "animal_facts" in _routes(said), said
        assert animal_facts.say(None, said).startswith(start), said
    assert "A cat scooting is the same" in animal_facts.say(None, "why does my cat scoot")
