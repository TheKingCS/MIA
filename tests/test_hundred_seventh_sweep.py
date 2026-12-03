"""
tests.test_hundred_seventh_sweep
==================================

Personal money and stored food and water (2026-12-03): retirement savings, a 401(k), debt or savings first, building
credit and a good score, the house and rent he can afford, making a budget, groceries, tipping and an LLC's cost
(core/money_rules), storing water long term (core/homestead_sums.water_to_store), bleach's life and a gallon's dose
(core/assistant_today_actions' bleach_for_water) and dry staples' years (core/kitchen_sums.dried_life) each went to
the model; now each is answered in code.
"""

from __future__ import annotations

from types import SimpleNamespace as E

import core.region as region
from core import assistant_today_actions, assistant_turn, homestead_sums, kitchen_sums, money_rules


def _route(words):
    """The own-tool route his words take, or None."""
    return assistant_turn._own_tool_for(E(), words)


def test_personal_moneys_rules():
    """Each routed to money_rule and answered from its own row; his own spending never the rule's."""
    for words, start in (("how much should I have saved for retirement?", "A common yardstick for retirement"),
                         ("how much should I have in my 401k?", "A 401(k): put in at least enough"),
                         ("should I pay off debt or save?", "Debt or savings, in the usual order"),
                         ("how do I build credit?", "Building credit"),
                         ("how do I raise my credit score?", "Building credit"),
                         ("what's a good credit score?", "Credit scores (FICO, 300 to 850)"),
                         ("how much house can I afford?", "How much house"),
                         ("how much should I spend on rent?", "Rent: the usual rule is about 30%"),
                         ("how do I make a budget?", "A budget: list your take-home pay"),
                         ("how much should I spend on groceries?", "Groceries: many households"),
                         ("how much should I tip?", "Tipping in the US"),
                         ("how much does an LLC cost?", "An LLC costs its state's filing fee")):
        assert _route(words) == ("money_rule", True), words
        assert money_rules.money_rule(E(), words).startswith(start), words
    assert money_rules.money_rule(E(), "how much did I spend on groceries this month?") is None
    for words in ("how much did I spend on groceries this month?", "how's my budget looking?"):
        assert _route(words) != ("money_rule", True), words


def test_us_figures_only_in_the_us():
    """The 401(k), tipping and an LLC are US rules: elsewhere, his country's own."""
    real = region.country_of
    region.country_of = lambda context: "GB"
    try:
        said = {w: money_rules.money_rule(E(), w) for w in ("how much should I have in my 401k?",
                                                            "how much should I tip?", "how much does an LLC cost?")}
    finally:
        region.country_of = real
    assert said["how much should I have in my 401k?"].startswith("That one's ruled by your country's own system")
    assert said["how much should I tip?"].startswith("Tipping differs by country")
    assert "$" not in "".join(said.values())


def test_water_bleach_and_dry_staples():
    """Water stored long term, bleach's life and a gallon's dose with no amount said, dry staples' years."""
    assert _route("how do I store water long term?") == ("water_to_store", True)
    assert homestead_sums.water_to_store(E(), "how do I store water long term?").startswith("Storing water long term")
    assert homestead_sums.water_to_store(E(), "how much water should I store?").startswith("Store 14 gallons")
    for words in ("how much bleach to purify water?", "how long does a gallon of bleach last?"):
        assert _route(words) == ("bleach_for_water", True), words
    dose = assistant_today_actions._action_bleach_for_water(E(), {"question": "how much bleach to purify water?"})
    assert "For 1 gal of clear water: 8 drops of 6% unscented bleach" in dose
    assert assistant_today_actions._action_bleach_for_water(
        E(), {"question": "how long does a gallon of bleach last?"}).startswith("Household bleach loses strength")
    assert _route("how long does rice last in storage?") == ("dried_life", True)
    assert kitchen_sums.dried_life(E(), "how long does rice last in storage?").startswith("Dry staples stored long")


def test_what_the_review_found():
    """A long-term amount keeps its gallons; an LLC's tax, his own 401(k), retirement balance and rent, a pasture's
    rent and the chickens' food are never these rules; bleach's life only of the bottle; staples cooked never the
    stored ones'; nothing US-only said outside the US."""
    assert homestead_sums.water_to_store(E(), "how much water should I store long term?").startswith("Store 14 gallons")
    for words in ("how much tax do I pay on my LLC?", "how much do I have in my 401k?",
                  "how much do I have saved for retirement?", "how much is a 401k loan?", "what's my 401k balance?",
                  "how much do I pay in rent?", "how much should I pay for rent on pasture?",
                  "how much should I spend on groceries for my chickens?"):
        assert money_rules.money_rule(E(), words) is None, words
        assert _route(words) != ("money_rule", True) or money_rules.money_rule(E(), words) is None, words
    for words in ("how much bleach to purify an old well's water?", "how long does bleach last on a counter?",
                  "does bleach go bad in the sun?"):
        assert not assistant_today_actions._action_bleach_for_water(E(), {"question": words}).startswith(
            "Household bleach loses strength"), words
    for words in ("how long does cooked rice last in the fridge?", "how long do beans take to cook?"):
        assert not kitchen_sums.dried_life(E(), words).startswith("Dry staples stored long"), words
    real = region.country_of
    region.country_of = lambda context: "GB"
    try:
        abroad = " ".join(money_rules.money_rule(E(), w) for w in ("how do I make a budget?", "what's a good credit score?",
                                                                  "how do I build credit?",
                                                                  "how much should I spend on groceries?"))
    finally:
        region.country_of = real
    assert "$" not in abroad and "FICO" not in abroad and "USDA" not in abroad
