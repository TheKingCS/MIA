"""
tests.test_hundred_twenty_sixth_sweep
=======================================

A whole-turn sweep (2026-12-03) found these going to the model: how much rice to store for a family (now
core/preparedness._one_staple, one staple's row of the year, for months too), pectin for a batch and cheese's time
(core/making_facts), the best dog for a homestead (core/animal_care), and egg profit a dozen and the eggs that pay the
feed (core/enterprise_sums._egg_dozen). And "for 6 months" was read as six people. Its fresh review: what he has
is never the guide's year, a dozen bagels is never eggs, cheese kept or melted is never made, a hurt dog never the
breed answer.
"""

from __future__ import annotations

from core import animal_care, assistant_turn, enterprise_sums, making_facts, preparedness


def _routes(said):
    """The routes whose words match, in order."""
    return [name for name, rx, *rest in assistant_turn._OWN_TOOLS if rx.search(said)]


def test_each_reaches_its_route():
    """Each question's route."""
    for said, name in (("how much rice should I store for a family of 4?", "food_for_a_year"),
                       ("how much beans should I store for 6 months?", "food_for_a_year"),
                       ("how much pectin for a batch of jam?", "making_rule"),
                       ("how long does it take to make cheese?", "making_rule"),
                       ("how long does cheddar need to age?", "making_rule"),
                       ("what's the best dog for a homestead?", "animal_care"),
                       ("how much profit on a dozen eggs?", "enterprise_sums"),
                       ("how many eggs do I need to sell to pay for feed?", "enterprise_sums")):
        assert name in _routes(said), said


def test_one_staple_for_a_family_or_months():
    """Rice is the grains' row; months are never people."""
    said = preparedness.year_supply(None, "how much rice should I store for a family of 4?")
    assert said.startswith("Rice is one of the grains: the basic guide stores about 400 lb of grain a person a year, so "
                           "about 1,600 lb of grain for 4 people for a year.")
    assert preparedness.year_supply(None, "how much beans should I store for 6 months?").startswith(
        "About 30 lb of beans and lentils for you for 6 months")
    assert preparedness.year_supply(None, "how much food do I need to store for a year?").startswith(
        "A year's basic storage for you")


def test_the_rules_answer():
    """Pectin, cheese and a homestead dog each say their rule."""
    assert making_facts.making_rule("how much pectin for a batch of jam?").startswith("Pectin goes by its kind")
    assert making_facts.making_rule("how long does cheddar need to age?").startswith("Cheese's time")
    assert animal_care.care_rule(None, "what's the best dog for a homestead?").startswith("A homestead dog by its job")


def test_egg_profit_a_dozen():
    """A dozen's feed and carton against its price, and the share that pays the feed."""
    said = enterprise_sums.enterprise(None, "how much profit on a dozen eggs?")
    assert said.startswith("A dozen eggs from laying hens takes about 4.4 lb of layer feed ($1.09 to $1.53)")
    assert "of the eggs pays the feed" in said


def test_the_tenth_reviews_cases():
    """What he has is never the guide's year; a dozen bagels is never eggs; cheese kept or melted is never made; a hurt
    dog is never the breed answer (a fresh review of c48a94fd)."""
    for said in ("how much rice do I have?", "how much salt should I have?"):
        assert "food_for_a_year" not in _routes(said), said
    assert enterprise_sums.enterprise(None, "how much can I make on a dozen bagels?") is None
    for said in ("how long does cheese last in the fridge", "how long does it take cheese to melt"):
        assert making_facts.making_rule(said) is None, said
    for said in ("my guardian dog is bleeding", "my farm dog got bit by a snake"):
        assert animal_care.care_rule(None, said) is None or not animal_care.care_rule(None, said).startswith(
            "A homestead dog"), said
    assert animal_care.care_rule(None, "do I need a livestock guardian dog?").startswith("A homestead dog by its job")
