"""
tests.test_forty_sixth_sweep
==============================

A greenhouse and aquaponics sweep (2026-12-02): the water's pH, ammonia and testing, feeding the fish and how many,
and what grows in the greenhouse in winter, each to the Greenhouse growing course's own lesson (core/lesson_answer,
core/greenhouse_path), never a soil's pH, a dog's food or a well's water.
"""

from __future__ import annotations

from core import lesson_answer


def test_the_aquaponics_and_winter_questions_reach_their_lessons():
    """pH, ammonia and testing to the nitrogen cycle; feeding and stocking to the balance; winter crops to the cold."""
    for words, lesson in (("what ph should my aquaponics water be?", ("greenhouse", "cycle")),
                          ("what's the ammonia level supposed to be?", ("greenhouse", "cycle")),
                          ("how often should I test the water?", ("greenhouse", "cycle")),
                          ("how much should I feed my fish?", ("greenhouse", "balance")),
                          ("how many fish for my aquaponics tank?", ("greenhouse", "balance")),
                          ("what can I grow in the greenhouse in winter?", ("greenhouse", "cold_crops")),
                          ("how do I heat a greenhouse in winter?", ("greenhouse", "heat_safe"))):
        assert lesson_answer.find(words) == lesson, words


def test_a_soil_s_ph_a_dog_s_food_and_a_well_stay_off_the_fish():
    """Each stays with whatever answered it before."""
    for words in ("what ph should my soil be?", "how much should I feed my dog?", "how often should I test my well "
                                                                                  "water?"):
        assert lesson_answer.find(words) is None, words
