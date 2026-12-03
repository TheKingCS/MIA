"""
tests.test_hundred_fourth_sweep
=================================

A building-and-business sweep (2026-12-02): starting a side business, keeping its books, a business license to sell
eggs, a woodshed's size, a pole barn's and a shipping container's price, yogurt's time and a crop's plants for a year
said without "plants" each went to the model; now each is answered in code (core/money_rules, core/house_sums
.woodshed_size, core/buying_prices.pole_barn and its container row, core/kitchen_making, core/garden_facts.plants_for).
"""

from __future__ import annotations

from types import SimpleNamespace as E

import core.region as region
from core import assistant_turn, buying_prices, garden_facts, house_sums, money_rules


def _route(words):
    """The own-tool route his words take, or None."""
    return assistant_turn._own_tool_for(E(), words)


def test_a_side_business_started_and_its_books():
    """Starting one, keeping its books (pointing at her own business tools), and the egg license asked as a
    business license; its taxes keep their own answer, and a truck or a fire is never a business."""
    for words, start in (("how do I start a side business?", "Starting a side business"),
                         ("how do I start a business from home?", "Starting a side business"),
                         ("how do I track my business expenses?", "Keeping a business's books"),
                         ("do I need a business license to sell eggs?", "Selling your own hens' eggs")):
        assert _route(words) == ("money_rule", True), words
        assert money_rules.money_rule(E(), words).startswith(start), words
    assert "\"which charges need a business?\"" in money_rules.money_rule(E(), "how do I track my business expenses?")
    assert money_rules.money_rule(E(), "how much tax do I owe on side income?").startswith("In the US")
    for words in ("how do I start my truck?", "how do I start a fire?", "how do I log into my business account?"):
        assert _route(words) is None, words


def test_a_woodsheds_size():
    """The floor for the cords said (4 when none), as an 8 ft deep shed, and twice that for two winters."""
    for words in ("how big a woodshed do I need?", "how big a woodshed do I need for 6 cords?",
                  "what size woodshed for 3 cords?"):
        assert _route(words) == ("house_rule", True), words
    assert house_sums.house_rule("how big a woodshed do I need for 6 cords?").startswith(
        "For 6 cords stacked 6 ft high: about 154 sq ft of floor with room for air and a path, a shed about 8 by 20 ft; "
        "for two winters' wood (one drying while you burn the other), about 307 sq ft, 8 by 40")
    assert house_sums.house_rule("how big a woodshed do I need?").startswith("For 4 cords (a middle winter's; tell me")
    assert house_sums.woodshed_size("how many cords fit in my woodshed?") is None


def test_a_pole_barn_and_a_container():
    """A pole barn by the square foot, for the size said; a container's rows; US dollars written as such elsewhere; a
    pole barn's paint or his own never."""
    for words in ("how much does it cost to build a pole barn?", "what would a 30 by 40 pole barn cost to build?",
                  "how much does a pole barn cost?", "how much does a shipping container cost?"):
        assert _route(words) == ("buying_price", True), words
    sized = buying_prices.say(E(), "what would a 30 by 40 pole barn cost to build?")
    assert sized.startswith("A 30 by 40 pole barn (1,200 sq ft): about $18,000 yourself from a kit to $54,000 built")
    assert buying_prices.say(E(), "how much does a shipping container cost?").startswith(
        "For a shipping container: a used 20 ft container (wind and watertight) $2,000 to $3,500")
    assert buying_prices.pole_barn(E(), "how much does it cost to paint my pole barn?") is None
    real = region.country_of
    region.country_of = lambda context: "GB"
    try:
        abroad = buying_prices.say(E(), "how much does a pole barn cost?")
    finally:
        region.country_of = real
    assert "US$15 to US$25 a square foot" in abroad and "typical late-2026 US figures, in US dollars" in abroad


def test_yogurt_and_a_crops_plants_for_a_year():
    """Yogurt's time reaches making_food; potatoes for a year and a crop per person reach crop_plants_for."""
    assert _route("how long does it take to make yogurt?") == ("making_food", True)
    for words in ("how many potatoes should I plant for a year?", "how many potatoes do I need to plant for a year?",
                  "how many tomato plants per person?"):
        assert _route(words) == ("crop_plants_for", True), words
    assert garden_facts.plants_for(E(), "how many potatoes should I plant for a year?").startswith(
        "For you for a year: about 50 potato plants")


def test_what_the_review_found():
    """A kitchen's storage containers and a barn's door, a pole barn torn down, rented, worth or charged for, an egg
    business, a truck, a plan or an account: none answered as these are; face cords read; a woodshed out of range
    asked again; "how long does yogurt take" reaches its row; "30x40x12" read."""
    for words in ("how much does a storage container for flour cost?", "how much are food storage containers?",
                  "how much does a pole barn door cost?"):
        assert _route(words) is None, words
    for words in ("how much does it cost to demolish a pole barn?", "how much does it cost to rent a pole barn?",
                  "how much is the pole barn worth", "how much should I charge for a pole barn I built"):
        assert buying_prices.pole_barn(E(), words) is None, words
    assert buying_prices.pole_barn(E(), "what does a 30x40x12 pole barn cost?").startswith("A 30 by 40 pole barn")
    assert money_rules.money_rule(E(), "do I need a license to start a business selling eggs?").startswith(
        "Selling your own hens' eggs")
    for words in ("can I start selling eggs from my business", "how do I start my business's truck",
                  "how do I start a business plan document", "when did I start my business",
                  "how do I set up a business account"):
        said = money_rules.money_rule(E(), words)
        assert said is None or not said.startswith("Starting a side business"), words
    assert house_sums.house_rule("how big a woodshed do I need for 6 face cords?").startswith(
        "For 6 face cords (about 2 full cords) stacked 6 ft high: about 51 sq ft")
    for words in ("how big a woodshed do I need for 50 cords?", "how big a woodshed do I need for 0.1 cords?"):
        assert house_sums.house_rule(words).startswith("How many cords should it hold?"), words
    from core import kitchen_making

    assert kitchen_making.making_food(E(), "how long does yogurt take to set?").startswith("Yogurt: heat milk to 180 F")
