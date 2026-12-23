"""
tests/test_mixed_day_sweep_three_hundred_and_forty_seven.py — mixed day sweep 347, hurt by an animal.

What it is: the fix for the one asking hurt by an animal, said by a part of their own body ("the cow stepped on my
foot and it is bleeding badly", "the dog bit my hand and it is bleeding badly"): the animal was named and no person,
so it was taken as the vet's and got nothing. What it does: checks those get the floor, and that an animal's own body
("my dog's leg", "my horse cut her leg") stays the animal's. How: core/first_aid_floor.kinds.
"""

from core import first_aid_floor


def test_the_askers_own_body_hurt_by_an_animal_gets_the_floor():
    for said in ("the cow stepped on my foot and it is bleeding badly", "the dog bit my hand and it is bleeding badly",
                 "the horse kicked my leg and it wont stop bleeding",
                 "my goat headbutted my face and my nose is bleeding badly"):
        assert first_aid_floor.kinds(said) == ["bleeding"], said


def test_an_animals_own_body_stays_the_animals():
    for said in ("my dog's leg is bleeding badly", "my horse cut her leg and it is bleeding badly",
                 "my hen has frostbite on her comb"):
        assert first_aid_floor.kinds(said) == [], said
