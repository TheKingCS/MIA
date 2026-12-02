"""
tests.test_review_of_the_decisions_and_bills
==============================================

A fresh review of the decisions and bills sweeps (2026-12-01) found: "car" matching a Carpet cleaning bill and a
Credit Card, "rent" a Rental; "how much do we charge an hour?" unanswered; "3 days at 8 hours a day" read as 8 hours;
"buy a splitter for my neighbor for $50" read as the splitter's price; a lawn tractor and Tractor Supply taken as a
compact tractor; the firewood summary disagreeing with its own rows; any "or" turning an animal question into a
comparison ("bred on March 3 or 4"); a fence's post count let through when charging. Each is checked here.
"""

from __future__ import annotations

from datetime import date
from types import SimpleNamespace as N

from core import animal_facts, assistant_plan_actions, bills_said, buy_or_rent, wood_sell


def test_his_bills_by_whole_words_and_his_rate_asked_as_a_charge():
    """A car payment is the truck loan alone; rent is rent, never a rental; "charge an hour" is his rate."""
    bills = [N(name="Carpet cleaning", amount=40.0, category="Services", recurrence="monthly", notes="",
               still_using_on=""),
             N(name="Rental storage unit", amount=60.0, category="Other", recurrence="monthly", notes="",
               still_using_on="")]
    debts = [N(name="Credit Card", balance=900.0, interest_rate=24.0, minimum_payment=35.0),
             N(name="Truck Loan", balance=18000.0, interest_rate=6.9, minimum_payment=455.0)]
    context = N(budget=N(all_bills=lambda: bills, all_debts=lambda: debts))
    assert bills_said.say(context, "how much is my car payment?") == \
        "Truck Loan: $455.00 a month minimum, $18,000.00 left at 6.9%."
    assert bills_said.say(context, "how much is my rent?").startswith("I don't have a rent bill")
    assert bills_said.say(N(), "how much do we charge an hour?").startswith("You haven't set an hourly rate")


def test_a_job_s_days_a_price_for_someone_else_and_the_tractor_kinds(monkeypatch):
    """3 days at 8 hours is 24; "for my neighbor for $50" is no price; a lawn tractor isn't a compact one."""
    monkeypatch.setattr("core.print_shop._setting", lambda c, key: 40.0)
    said = assistant_plan_actions.cost_reply(N(), "how much should I charge to build a 8 by 10 shed, it takes me 3 days "
                                                  "at 8 hours a day?")
    assert "Your time: 24 hours at $40.00 is $960." in said
    assert assistant_plan_actions.cost_reply(N(), "how much should I charge for 20 fence posts around a 100 by 100 "
                                                  "garden?") is None
    assert buy_or_rent.say(None, "should I buy a splitter for my neighbor for $50?").startswith(
        "A log splitter rents for about $75 to $120 a day and costs about $1,200 to $2,500 new")
    assert "costs about $12,000 new" in buy_or_rent.say(None, "should I buy a used tractor for $12,000?")
    for words in ("should I buy a lawn tractor?", "should I buy a garden tractor or rent one?",
                  "should I buy a chicken coop from tractor supply?"):
        assert buy_or_rent.tool_in(words) is None, words


def test_the_firewood_summary_follows_its_rows_and_an_or_is_no_choice():
    """A heat pump about even is said as even; "March 3 or 4" is a due date; "goats or pigs better" is a choice."""
    said = wood_sell.sell_or_burn(None, "should I sell firewood or burn it?")
    assert "with natural gas, selling pays more; with a heat pump, it's about even." in said
    assert animal_facts.say(None, "I bred my doe on March 3 or 4, when will she be due?", date(2026, 6, 1)).startswith(
        "Bred March 3, she's due about July 31")
    assert animal_facts.say(None, "how long are goats or sheep pregnant?").startswith("A goat carries about 150 days")
    assert animal_facts.say(None, "are goats or pigs better for a beginner?").startswith("Goats: milk")
