"""
tests.test_twenty_fourth_sweep
================================

A sweep (2026-12-01) of the flock, money and haying: eggs on hand straight to get_eggs; what to do with extra eggs
and how many hens an egg profit takes (core/egg_sales); when to cut hay by the forecast's dry days
(core/homestead_sums.hay_cut); feed spending counting the flock book's feed (the budget alone had said nothing);
and a rental with no rent logged this month named in "who owes me?" (core/receivables). Placeholder figures only.
"""

from __future__ import annotations

from datetime import date
from types import SimpleNamespace as E

from core import assistant_turn, egg_sales, homestead_sums, receivables

_TODAY = date.today().isoformat()  # "this year so far" is the clock's: the feed entries are dated today (they had
# said March and April 2026, and broke when the year turned, 2027-01-01)


def _route(words):
    """The first own-tool route his words take, or None."""
    return next((name for name, pattern, _ in assistant_turn._OWN_TOOLS if pattern.search(words)), None)


def test_each_question_reaches_its_answer():
    for words, name in (("how many eggs do I have on hand?", "get_eggs"),
                        ("how many dozen do I have to sell?", "get_eggs"),
                        ("what should I do with my extra eggs?", "extra_eggs"),
                        ("we have too many eggs", "extra_eggs"),
                        ("how many chickens do I need to sell eggs for profit?", "hens_for_profit"),
                        ("can I make money selling eggs?", "hens_for_profit"),
                        ("when should I cut hay?", "hay_cut"),
                        ("is this week a good time to cut hay?", "hay_cut")):
        assert _route(words) == name, words
    for words in ("how many eggs do I need for this recipe?", "what should I do with the eggs in this recipe?",
                  "how much hay do I need for the winter?"):
        assert _route(words) not in ("get_eggs", "extra_eggs", "hay_cut"), words


def test_an_egg_profit_is_counted_at_the_cautious_price():
    said = egg_sales.hens_for_profit(None, "how many chickens do I need to sell eggs for profit?")
    assert said.startswith("A good laying hen gives about 250 eggs a year, about 21 dozen, at $2.04 to $2.92 a dozen")
    assert "So 25 hens at $5.00 keep about $1,081 to $1,544 a year" in said
    goal = egg_sales.hens_for_profit(None, "how many hens do I need to make $300 a month?")
    assert "For $3,600 a year at $5.00 a dozen: about 58 to 83 hens" in goal
    assert "the eggs" not in egg_sales.extra_eggs(None)[:5] and "water-glassed in pickling lime" in egg_sales.extra_eggs(None)


def test_hay_is_cut_in_the_forecast_s_first_three_dry_days(monkeypatch):
    days = [{"date": "2026-06-01", "rain": 70}, {"date": "2026-06-02", "rain": 10}, {"date": "2026-06-03", "rain": 0},
            {"date": "2026-06-04", "rain": 20}, {"date": "2026-06-05", "rain": 80}]
    monkeypatch.setattr("core.build_sequence._forecast", lambda context: (days, "°F"))
    said = homestead_sums.hay_cut(None, "when should I cut hay?", date(2026, 6, 1))
    assert said.startswith("Cut grass hay when the heads are just coming out")
    assert said.endswith("Your forecast has 3 dry days from tomorrow: that's your window.")
    monkeypatch.setattr("core.build_sequence._forecast", lambda context: ([], ""))
    assert homestead_sums.hay_cut(None, "", date(2026, 6, 1)).endswith("I'll find the dry stretch in your forecast.")


def test_feed_spending_counts_the_flock_book_once():
    """A feed bag in both the budget and the flock book counts once (entries dated today, so "this year" holds them
    whatever the clock)."""
    budget = E(total_expenses_by_category=lambda start, end: {"Animals & Feed": 18.0},
               all_expenses=lambda: [E(category="Animals & Feed", amount=18.0, date=_TODAY, entity_id="")])
    flock = E(entries=[E(kind="feed", cost=18.0, date=_TODAY), E(kind="feed", cost=18.0, date=_TODAY),
                       E(kind="eggs", cost=0.0, date=_TODAY)])
    said = assistant_turn._spent_on_reply(E(budget=budget, flock=flock, config=None),
                                          "how much did I spend on animals & feed this year?")
    assert said == ("$36.00 on Animals & Feed this year: $18.00 in your budget and $18.00 more in feed logged in "
                    "the flock book.")


def test_a_rental_quiet_this_month_is_owed():
    props = [E(property_id="p1", name="Maple St"), E(property_id="p2", name="Oak Ave")]
    paid = {("p1", "2026-11-01"): [E(amount=900)], ("p2", "2026-11-01"): [E(amount=800)],
            ("p2", "2026-12-01"): [E(amount=800)]}

    def income(pid, start, end):
        """The rent logged for a property in a span: November's for both, December's for Oak Ave only."""
        return [x for (p, month), got in paid.items() if p == pid and start <= month <= end for x in got]

    estate = E(all_properties=lambda: props, income_for_property=income)
    said = receivables.say(E(business=None, real_estate=estate), date(2026, 12, 10))
    assert said == ("There are no orders here yet. Rent not logged yet this month from Maple St, which paid in the "
                    "months before.")
    assert receivables.say(E(business=None, real_estate=estate), date(2026, 12, 3)) == "There are no orders here yet."


def test_the_review_s_cases_stay_fixed(monkeypatch):
    """The sweep's review (2026-12-01): a price under the cost is said as that, never a million hens; a plain egg
    question isn't the extra eggs'; hay out of season; feed bags matched one by one (dated today, so "this year" holds them whatever the clock); a
    sold rental owes nothing."""
    said = egg_sales.hens_for_profit(None, "how many hens do I need to make $300 a month selling eggs at $2 a dozen?")
    assert "she doesn't cover her cost" in said and "no number of hens makes money at $2.00" in said
    for words in ("what can I do with eggs?", "what should I do with the eggs?", "how do I store eggs?"):
        assert _route(words) != "extra_eggs", words
    assert homestead_sums.hay_cut(None, "when should I cut hay?", date(2026, 12, 1)).endswith(
        "It isn't haying season now: the first cutting comes in late spring, when the grass heads out.")
    days = [{"date": "2026-05-31", "rain": 0}, {"date": "2026-06-01", "rain": 0}, {"date": "2026-06-02", "rain": 0},
            {"date": "2026-06-03", "rain": 0}, {"date": "2026-06-04", "rain": 90}]
    monkeypatch.setattr("core.build_sequence._forecast", lambda context: (days, "°F"))
    assert homestead_sums.hay_cut(None, "when should I cut my alfalfa hay?", date(2026, 6, 1)).endswith(
        "Your forecast has no 4 dry days in a row yet: wait for one.".replace("Your forecast has", "Your forecast (4 days) has"))
    # a $200 vet bill under Animals & Feed never hides a $60 bag only the flock book has; a bag in both counts once
    budget = E(total_expenses_by_category=lambda start, end: {"Animals & Feed": 218.0},
               all_expenses=lambda: [E(category="Animals & Feed", amount=200.0, date=_TODAY, entity_id=""),
                                     E(category="Animals & Feed", amount=18.0, date=_TODAY, entity_id="")])
    flock = E(entries=[E(kind="feed", cost=60.0, date=_TODAY), E(kind="feed", cost=18.0, date=_TODAY)])
    assert assistant_turn._spent_on_reply(E(budget=budget, flock=flock, config=None),
                                          "how much did I spend on animals & feed this year?").startswith(
        "$278.00 on Animals & Feed this year: $218.00 in your budget and $60.00 more")
    sold = [E(property_id="p1", name="Old Place", sale_date="2026-10-15", status="Sold")]
    estate = E(all_properties=lambda: sold,
               income_for_property=lambda pid, start, end: [E(amount=900)] if start <= "2026-09-01" <= end else [])
    assert receivables.say(E(business=None, real_estate=estate), date(2026, 12, 10)) == "There are no orders here yet."
