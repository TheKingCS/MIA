"""
tests.test_forty_sixth_sweep
==============================

A greenhouse and aquaponics sweep (2026-12-02): the water's pH, ammonia and testing, feeding the fish and how many,
and what grows in the greenhouse in winter, each to the Greenhouse growing course's own lesson (core/lesson_answer,
core/greenhouse_path), never a soil's pH, a dog's food or a well's water; and an aquaponics tank's gallons, fish and
grow bed at the rules of thumb (core/more_sums.tank_numbers), never a propane tank.
"""

from __future__ import annotations

from core import lesson_answer


def test_the_aquaponics_and_winter_questions_reach_their_lessons():
    """pH, ammonia and testing (the fish or system named) to the nitrogen cycle; feeding and stocking to the balance;
    winter crops to the cold."""
    for words, lesson in (("what ph should my aquaponics water be?", ("greenhouse", "cycle")),
                          ("what ammonia level should my fish tank have?", ("greenhouse", "cycle")),
                          ("how often should I test the aquaponics water?", ("greenhouse", "cycle")),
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


def test_an_aquaponics_tank_s_gallons_fish_and_grow_bed():
    """A tank's gallons from its size, the fish and the bed at the rules of thumb; a propane tank never."""
    from types import SimpleNamespace

    from core import assistant_turn, more_sums

    said = more_sums.fish_pond(None, "how many gallons in a 4 by 8 tank 2 feet deep?")
    assert said.startswith("A 4 by 8 tank 2 ft deep holds about 479 gallons")
    assert "about 48 to 96 lb of fish at harvest" in said
    assert more_sums.fish_pond(None, "how many tilapia for a 300 gallon tank?").startswith(
        "For 300 gallons of fish tank: about 30 to 60 lb of fish")
    assert more_sums.fish_pond(None, "how many tilapia per gallon?").startswith("The rule of thumb: about a pound")
    assert more_sums.fish_pond(None, "how big a fish pond do I need for 100 lb of fish?") != \
        more_sums.tank_numbers("100 lb of fish")
    for words in ("how many gallons in a 4 by 8 tank 2 feet deep?", "how many tilapia per gallon?",
                  "how big should my grow bed be for 300 gallons of fish tank?"):
        assert assistant_turn._own_tool_for(SimpleNamespace(), words) == ("fish_pond", True), words
    for words in ("how many gallons in my propane tank?", "how many gallons does my water tank hold?"):
        assert assistant_turn._own_tool_for(SimpleNamespace(), words) is None, words
