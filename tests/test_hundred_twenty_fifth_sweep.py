"""
tests.test_hundred_twenty_fifth_sweep
=======================================

Making money, through a whole turn (a sweep, 2026-12-03): "how much can I make with 50 laying hens?" (now
core/enterprise_sums' laying hens: eggs by the dozen against feed and cartons), a homestead side hustle, a meat chicken's
cost said the other way, a side of beef, a custom cutting board's charge, raw milk asked as "can I sell", selling at a
farmers market and its booth's cost, and starting a market garden (core/money_rules) all went to the model. And the
review of 354e379b: pounds asked for so many quarts got "How many pounds?", salsa named after a comma lost its recipe
pointer, a goat question with deer around got a deer's fawns, "rabbit does" read as goats, and "a hundred and fifty
pounds" read as 50.
"""

from __future__ import annotations

from core import animal_facts, assistant_turn, canning_yield, enterprise_sums, money_rules


def _routes(said):
    """The routes whose words match, in order."""
    return [name for name, rx, *rest in assistant_turn._OWN_TOOLS if rx.search(said)]


def test_each_reaches_its_route():
    """Each money question's route."""
    for said, name in (("how much can I make with 50 laying hens?", "enterprise_sums"),
                       ("what's a good side hustle on a homestead?", "best_bets"),
                       ("how much does a chicken cost to raise for meat?", "broiler_cost"),
                       ("how much is a side of beef?", "farm_price"),
                       ("how much should I charge for a custom cutting board?", "enterprise_sums"),
                       ("can I sell raw milk?", "money_rule"),
                       ("how do I sell at a farmers market?", "money_rule"),
                       ("how much does a farmers market booth cost?", "money_rule"),
                       ("how do I start a market garden?", "money_rule")):
        assert name in _routes(said), said


def test_laying_hens_sums():
    """Eggs by the dozen, less feed and cartons, for the flock counted."""
    said = enterprise_sums.enterprise(None, "how much can I make with 50 laying hens?")
    assert said.startswith("50 laying hens in their first two years: about 1,042 dozen eggs a year")
    assert "so about $2,049 to $4,797 a year clear" in said
    assert enterprise_sums.enterprise(None, "how much money can I make with laying hens?").startswith("A laying hen")


def test_the_farmers_market_and_a_market_garden():
    """Each its own rule; raw milk asked as "can I sell"."""
    assert money_rules.money_rule(None, "how do I sell at a farmers market?").startswith("Selling at a farmers market")
    assert money_rules.money_rule(None, "how do I start a market garden?").startswith("Starting a market garden")


def test_the_ninth_reviews_cases():
    """Pounds for quarts, salsa after a comma, a goat with deer around, rabbit does, and a hundred and fifty."""
    assert canning_yield.say(None, "how many pounds of tomatoes for 40 quarts").startswith("For 40 quarts of tomatoes")
    assert canning_yield.say(None, "I have 20 pounds of tomatoes, how many jars of salsa").startswith(
        "A salsa recipe's jars")
    assert canning_yield.say(None, "how many jars for 20 pounds of tomatoes, I made salsa last week").startswith(
        "20 lb of tomatoes makes")
    assert canning_yield.say(None, "how many jars for a hundred and fifty pounds of tomatoes").startswith(
        "150 lb of tomatoes")
    assert canning_yield.say(None, "a pound and a half of peppers").startswith("1.5 lb of peppers")
    assert canning_yield.say(None, "500 kg of tomatoes").startswith("1102.3 lb of tomatoes")
    assert not animal_facts.say(None, "how many goats can I have on 5 acres with deer around").startswith("A whitetail")
    assert animal_facts.say(None, "how many kits do rabbit does have a year").startswith("A doe raises about 24 to 35")
    assert animal_facts.say(None, "how many fawns does a deer doe have").startswith("A whitetail doe usually has")
