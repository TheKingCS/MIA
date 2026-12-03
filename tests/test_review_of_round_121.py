"""
tests.test_review_of_round_121
================================

A fresh review of commit 8928b852 (2026-12-03) found: the altitude rule given for a food the tables don't know
("how long do I water bath succotash at high altitude?" got water-bath minutes, never the tested-recipe answer), 20
lb of sugar for peach jam read as 20 lb of peaches, a day's feed cost asked but never said, "20 head of cattle" missing
the route, and small weights said as "1 to 1 quarts". Each fixed here.
"""

from __future__ import annotations

from core import assistant_turn, canning_times, canning_yield, homestead_sums


def test_the_altitude_rule_never_answers_a_food():
    """A food the tables don't know keeps the tested-recipe answer; the rule asked alone is the rule."""
    for said in ("how long do I water bath succotash at high altitude?",
                 "how long do I process pints of oysters at high altitude?",
                 "how long do I water bath pesto at high altitude?"):
        assert canning_times.say(None, said) != canning_times.ALTITUDE, said
        assert "A water bath runs longer" not in canning_times.say(None, said), said
    assert canning_times.say(None, "what's the altitude adjustment for canning?") == canning_times.ALTITUDE


def test_a_weight_of_something_else_is_never_the_foods():
    """Sugar for a jam is said as the sugar, not the fruit; the fruit's own weight still counts."""
    assert canning_yield.say(None, "how many jars do I need for 20 lbs of sugar for peach jam?").startswith(
        "That weight is the sugar, not the peaches, so I won't read jars from it.")
    assert canning_yield.say(None, "how many jars do I need for 20 pounds of tomatoes?").startswith(
        "20 lb of tomatoes makes about 6 to 8 quarts")
    assert canning_yield.say(None, "how many jars do I need for 2 pounds of tomatoes?").startswith(
        "2 lb of tomatoes makes about 0.6 to 0.8 quarts")
    assert "have 1 jar ready" in canning_yield.say(None, "how many jars do I need for 2 pounds of tomatoes?")


def test_a_days_feed_cost_and_a_herd():
    """A day asked is a day's, in cents; "20 head of cattle" reaches the route."""
    said = homestead_sums._hay_tool(None, {"question": "how much does it cost to feed a goat a day?"})
    assert said.startswith("Hay for 1 goat (about 5 lb a day with 15% wasted): a day about $0.28 to $0.46 by the ton")
    assert "a year" not in said
    said = "how much does it cost to feed 20 head of cattle?"
    assert "hay_needed" in [n for n, rx, *rest in assistant_turn._OWN_TOOLS if rx.search(said)]
