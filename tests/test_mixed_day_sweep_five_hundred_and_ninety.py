"""
tests/test_mixed_day_sweep_five_hundred_and_ninety.py — mixed day sweep 590, chickens.

What it is: the fix from putting a day of chicken questions through whole turns. What it does: checks that bananas and
their peels are in core/animal_facts' table of what animals can eat (CAN_EAT), so "can chickens eat banana peels?"
gets a verdict instead of "I don't have that food", and that a rabbit is told no to the peel. How: animal_facts.say.
"""

from core import animal_facts


def test_bananas_and_their_peels_get_a_verdict_for_each_animal():
    assert animal_facts.say(None, "can chickens eat banana peels").startswith("Banana peels for chickens: yes")
    assert animal_facts.say(None, "can my dog eat bananas").startswith("Bananas for dogs:")
    assert "not the peel" in animal_facts.say(None, "can rabbits eat banana peels")
