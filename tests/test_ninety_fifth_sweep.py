"""
tests.test_ninety_fifth_sweep
===============================

An everyday-life sweep (2026-12-02): cooking times (a boiled egg, a turkey's roast and thaw by its weight, a whole
chicken, turkey a person), US quarterly taxes and self-employment tax, and the dentist, vitamin D, BMI and a flu shot
each went to the model; now core/kitchen_sums.cook_time (the Kitchen's cook_time), core/money_rules (US rules, said
only in the US) and core/body_sums answer them. And its fresh review's cases: side income's tax outside the US,
cooking that isn't a whole bird roasted, the body's new rows after the older ones.
"""

from __future__ import annotations

from types import SimpleNamespace as E

from core import assistant_turn, body_sums, kitchen_sums, money_rules


def _route(words):
    """The own-tool route his words take, or None."""
    return assistant_turn._own_tool_for(E(), words)


def test_cooking_times_by_the_weight_said():
    """A 14 lb turkey's roast, a 20 lb one's thaw, turkey for 12 people, a chicken, an egg; each routed."""
    assert kitchen_sums.cook_time(E(), "how long to cook a 14 lb turkey?").startswith(
        "A 14 lb turkey, unstuffed at 325 F: about 3 hours to 3 hours 45 minutes.")
    thaw = kitchen_sums.cook_time(E(), "how long does it take to thaw a 20 lb turkey?")
    assert thaw.startswith("A 20 lb turkey thaws in the fridge in about 5 days") and "about 10 hours" in thaw
    assert kitchen_sums.cook_time(E(), "how much turkey for 12 people?").endswith("For 12 people, a 12 to 18 lb bird.")
    assert kitchen_sums.cook_time(E(), "how long do I cook a chicken?").startswith("A whole chicken at 350 F")
    assert kitchen_sums.cook_time(E(), "how long do I boil an egg?").startswith("Into boiling water from the fridge")
    for words in ("how long do I boil an egg?", "how long to cook a turkey?", "how long do I cook a chicken?",
                  "how long does it take to thaw a turkey?", "how much turkey per person?",
                  "how long to cook a 14 lb turkey?", "how much turkey for 12 people?"):
        assert _route(words) == ("cook_time", True), words
    assert kitchen_sums.cook_time(E(), "how long do I cook chicken breasts?") is None


def test_taxes_in_the_us_and_the_body():
    """Quarterly taxes and self-employment tax said as the US's in the US, his tax office's elsewhere; the dentist,
    vitamin D, BMI and a flu shot; each routed."""
    import core.region as region

    real = region.country_of
    try:
        region.country_of = lambda context: "US"
        assert money_rules.money_rule(E(), "when are quarterly taxes due?").startswith(
            "US quarterly estimated taxes are due April 15, June 15, September 15 and January 15")
        assert money_rules.money_rule(E(), "how much is self employment tax?").startswith("US self-employment tax is 15.3%")
        region.country_of = lambda context: "GB"
        assert money_rules.money_rule(E(), "when are quarterly taxes due?").startswith("Your country's tax office")
    finally:
        region.country_of = real
    for words, start in (("how often should I see the dentist?", "A cleaning and checkup every 6 months"),
                         ("how much vitamin d should I take?", "The US recommended amount is 600 IU"),
                         ("what's a good bmi?", "BMI is your weight in kilograms"),
                         ("when should I get a flu shot?", "The CDC's advice: a flu shot every year")):
        assert body_sums.body_rule(words).startswith(start), words
        assert _route(words) == ("body_rule", True), words
    for words in ("when are quarterly taxes due?", "how much is self employment tax?"):
        assert _route(words) == ("money_rule", True), words


def test_the_review_of_the_everyday_round():
    """The fresh review's cases (2026-12-02): side income's tax outside the US keeps its set-aside advice (a second
    _TAX_ELSE had replaced it); a set-aside asked with quarterly taxes is the side tax's; a turkey burger, a breast,
    deep-fried or smoked turkey, leftovers, turkey eggs, boiled eggs' keeping, chicken soup and a slow cooker are never
    the roast's; 350 F said as faster; under 8 lb and kilograms read; the body's new rows never take water or sleep
    after the dentist or a flu shot, nor chickens' vitamin D."""
    import core.region as region

    real = region.country_of
    try:
        region.country_of = lambda context: "GB"
        assert money_rules.money_rule(E(), "how much should I set aside for taxes on my side income?").startswith(
            "Side income is usually taxable")
        region.country_of = lambda context: "US"
        assert not money_rules.money_rule(
            E(), "how much should I set aside for quarterly taxes on my egg sales?").startswith("US quarterly")
    finally:
        region.country_of = real
    for words in ("how long do I cook a turkey burger?", "how long to cook a 6 lb turkey breast",
                  "how long to deep fry a 14 lb turkey", "how long to smoke a 14 lb turkey",
                  "how long is cooked turkey good in the fridge", "how long do turkey eggs take to hatch",
                  "how long do boiled eggs last?", "how long do I cook chicken soup?",
                  "how long to cook a chicken in the slow cooker", "how much turkey breast for 10 people"):
        assert kitchen_sums.cook_time(E(), words) is None, words
    assert "At 350 F it goes about 10 to 20% faster" in kitchen_sums.cook_time(E(), "how long to cook my turkey at 350 "
                                                                                 "degrees?")
    assert kitchen_sums.cook_time(E(), "how long to cook a 6 lb turkey").startswith("A 6 lb turkey is under USDA's chart")
    assert kitchen_sums.cook_time(E(), "how long to cook a 6 kg turkey").startswith("A 13.2 lb turkey")
    assert _route("how long to cook a 14-lb turkey?") == ("cook_time", True)
    assert body_sums.body_rule("how much water should I drink after the dentist?").startswith("About 3.7 liters")
    assert body_sums.body_rule("how much sleep do I need after a flu shot?").startswith("Adults need 7 or more hours")
    assert body_sums.body_rule("how much vitamin d do chickens need?") is None
