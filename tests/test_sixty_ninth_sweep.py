"""
tests.test_sixty_ninth_sweep
==============================

A money sweep (2026-12-02): what a live pig, sawn lumber and rabbit meat sell for (core/farm_prices), what a side job
usually charges (core/service_rates), and money's rules of thumb (core/money_rules: an emergency fund from his own
spending, 50/30/20, side income's tax by his country, selling eggs, baked goods, raw milk and firewood), each where the
model had answered; and a fresh review's cases of the last round (compost at a depth all compost, "sq ft" a space,
a finish or treated wood curing never firewood, a garlic press never garlic, a family of twelve twelve people).
"""

from __future__ import annotations

from datetime import date
from types import SimpleNamespace

from core import animal_facts, assistant_turn, farm_prices, garden_facts, money_rules, more_sums, service_rates


def _route(words):
    """The own-tool route his words take, or None."""
    return assistant_turn._own_tool_for(SimpleNamespace(), words)


def test_a_pig_lumber_and_rabbit_meat_have_prices():
    """Each named, a whole hog still pork's, guinea pigs and cutting boards never."""
    assert farm_prices.named("how much does a pig sell for?") == "pig"
    assert farm_prices.named("how much is rough sawn lumber worth?") == "lumber"
    assert farm_prices.named("how much can I sell oak boards for?") == "lumber"
    assert farm_prices.named("how much should I sell rabbit meat for?") == "rabbit"
    assert farm_prices.named("how much is a half a hog?") == "pork"
    for words in ("how much do guinea pigs sell for?", "how much do cutting boards sell for?"):
        assert farm_prices.named(words) is None, words


def test_a_side_job_s_usual_rate():
    """Each job by its words, as typical; a dozen eggs and a phone never."""
    for words, job in (("how much can I charge for mowing a lawn?", "mowing a lawn"),
                       ("how much do people charge to split firewood?", "splitting firewood"),
                       ("how much should I charge per hour for handyman work?", "handyman work"),
                       ("what's the going rate for brush hogging?", "brush hogging"),
                       ("what should I charge to plow a driveway?", "plowing a driveway"),
                       ("how much should I charge for custom sawmilling?", "custom sawmilling")):
        said = service_rates.rate(None, words)
        assert said.startswith(f"For {job}") and "vary by region" in said, words
        assert _route(words) == ("service_rate", True), words
    assert "electrician" in service_rates.rate(None, "how much should I charge for handyman work?")
    assert _route("how much should I charge for my phone?") is None


def test_money_s_rules_of_thumb():
    """Each by its words; the egg, cottage food, raw milk and firewood rules US only, side tax by country."""
    us = SimpleNamespace(config=SimpleNamespace(get=lambda key, default=None: "US" if key == "region.country" else default))
    for words, start in (("what's the 50 30 20 rule?", "The 50/30/20 rule"),
                         ("how much should I set aside for taxes on my side income?", "In the US"),
                         ("do I need a license to sell eggs?", "Selling your own hens' eggs"),
                         ("can I sell baked goods from my home?", "Cottage food laws"),
                         ("is it legal to sell raw milk?", "Raw milk is the most tightly ruled"),
                         ("do I need a permit to sell firewood?", "Selling firewood rarely needs")):
        assert money_rules.money_rule(us, words).startswith(start), words
        assert _route(words) == ("money_rule", True), words
    assert money_rules.money_rule(None, "how much should I save for emergencies?").startswith("An emergency fund")
    for words in ("do I need to pay taxes on my house?", "can I sell my truck without a license?"):
        assert money_rules.money_rule(us, words) is None, words


def test_an_emergency_fund_from_his_own_spending():
    """Three months of his logged expenses make his month; nothing logged, the rule and the ask."""
    class Budget:
        """A budget with 9,000 out in the last three months."""

        def total_expenses(self, start, end):
            """What went out."""
            return 9000.0

    said = money_rules.emergency_fund(SimpleNamespace(budget=Budget()), "", today=date(2026, 12, 2))
    assert said.startswith("Your logged spending runs about") and "3,040" in said
    empty = SimpleNamespace(budget=SimpleNamespace(total_expenses=lambda s, e: 0))
    assert "Log your expenses" in money_rules.emergency_fund(empty, "", today=date(2026, 12, 2))


def test_the_review_of_the_last_round():
    """Compost at a depth on a garden all compost; "sq ft" a space; finishes and treated wood never firewood; a
    garlic press, garlic chives and society garlic never garlic's depth; a family of twelve twelve people, a family of
    deer nobody's (the review, 2026-12-02)."""
    said = more_sums.compost_needed(None, "how much compost for a 20x30 garden, 2 inches deep?")
    assert said.startswith("A layer of compost") and "3.7 cubic yards" in said
    assert "0.40 cubic yards of compost" in more_sums.compost_needed(None, "how much compost for a 4x8 raised bed 12 inches deep?")
    assert "1 inch deep" in more_sums.compost_needed(None, "how much compost for a 4x8 raised bed 1 inch deep?")
    assert animal_facts.say(None, "how many sq ft per goat?").startswith("A goat needs")
    for words in ("how long does polyurethane on wood take to cure?", "how long does pressure treated wood take to cure?",
                  "how long does stain on wood need to cure?", "how deep should I plant a garlic press?",
                  "how deep should I plant garlic chives?", "how deep should I plant society garlic?",
                  "how many tomato plants for a family of deer?"):
        assert _route(words) is None, words
    assert _route("how long does oak take to cure?") == ("firewood_species", True)
    assert garden_facts.plants_for(None, "how many tomato plants for a family of twelve?").startswith("For 12 people")
