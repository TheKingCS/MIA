"""
tests/test_mixed_day_sweep_three_hundred_and_sixty_eight.py — mixed day sweep 368, the run-up to New Year's.

What it is: the fix from putting New Year's through whole turns. What it does: checks that calming the dog during
fireworks, thunderstorms or New Year's Eve (the model's) is read as the dog scared of them, which core/animal_facts
answers. How: reshaped.
"""

from core import assistant_turn


def test_calming_the_dog_is_the_dog_scared():
    assert assistant_turn.reshaped("how do I keep the dog calm during fireworks") == "the dog is scared of fireworks"
    assert assistant_turn.reshaped("how do I calm the dog on new year's eve") == "the dog is scared of fireworks"
    assert assistant_turn.reshaped("how can I help my dog during thunderstorms?") == "the dog is scared of thunder"
