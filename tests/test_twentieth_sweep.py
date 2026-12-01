"""
tests.test_twentieth_sweep
============================

The twentieth live sweep (2026-12-01): "I want to save $5000 by summer" is a savings goal and "how much a week is
that?" its week (core/savings_goals); a freezer making a noise or going warm is fixed steps, the meat first
(core/home_trouble); winter eggs and their light are code even with no flock logged; "the best thing this week to get
closer to off grid" is the next step from his records; and "$500 to start a side business" is what he can start from
what he has (core/side_start.py). Placeholder numbers only (DEC-0002).
"""

from __future__ import annotations

from datetime import date
from types import SimpleNamespace as E

from core import assistant_turn, follow_on, home_trouble, homestead_estimates, savings_goals, side_start

TODAY = date(2026, 12, 1)


def _route(words):
    """The first own-tool route his words take, or None."""
    return next((name for name, pattern, _ in assistant_turn._OWN_TOOLS if pattern.search(words)), None)


def test_each_of_his_words_reaches_its_answer():
    for words, name in (("how do I get more eggs in winter?", "winter_eggs"),
                        ("how much light do chickens need?", "winter_eggs"),
                        ("what's the best thing I can do this week to get closer to living off grid?", "offgrid_next"),
                        ("I have $500 to start a side business, what should I do?", "side_business_start")):
        assert _route(words) == name, words
    # with no money said, it's core/side_hustle's, which the budget answer builds on (the review)
    assert _route("what side business can I start?") is None
    assert assistant_turn._SIDE_HUSTLE.match("what side business can I start?")
    assert follow_on.kind("how much a week is that?") == "week"


def test_a_savings_goal_said_with_only_a_date_and_its_week():
    """"I want to save $5000 by summer" matches; "how much a week is that?" is that goal's week, and nothing after a
    question that wasn't about a savings goal (the review: "savings bonds")."""
    assert savings_goals._WANT_BY.fullmatch("i want to save $5000 by summer")
    goal = E(name="Savings by August 31, 2027", target_amount=5000.0, saved=0.0, target_date="2027-08-31")
    truck = E(name="Truck", target_amount=2000.0, saved=0.0, target_date="2027-03-01")
    context = E(budget=E(all_savings_goals=lambda: [truck, goal]))
    said = savings_goals.per_week(context, "I want to save $5000 by summer", TODAY)
    assert said.startswith("Savings by August 31, 2027: about $129 a week for the 39 weeks until")
    assert savings_goals.per_week(context, "how much should I save each paycheck for the truck?", TODAY).startswith(
        "Truck:")
    assert savings_goals.per_week(context, "how much did I spend on savings bonds?", TODAY) is None


def test_a_freezer_in_trouble_is_the_meat_first_and_ordinary_freezer_talk_is_not():
    for words in ("the freezer is making a weird noise", "my chest freezer stopped working", "the fridge is warm"):
        assert (home_trouble.reply(words) or "").startswith("Keep the door shut first"), words
    for words in ("the freezer is full", "how do I defrost the freezer?", "I bought a new freezer",
                  "is it normal for a freezer to be loud?", "the freezer stopped beeping", "the fridge light went out",
                  "is my freezer too loud", "I put the meat in the freezer and it's warm outside"):
        assert home_trouble.reply(words) is None, words


def test_winter_eggs_with_no_flock_is_the_light_and_care_never_only_a_question():
    said = homestead_estimates.winter_eggs(E(flock=None), "how do I get more eggs in winter?")
    assert said.startswith("Hens slow or stop laying under about 14 hours of light") and "14 to 16 hours" in said


def test_a_side_business_is_what_he_has_cheapest_first_within_his_budget(monkeypatch):
    monkeypatch.setattr("core.bambu.the_printer", lambda *a, **k: None)
    monkeypatch.setattr("core.product_pricing.checked",
                        lambda c: [{"name": "Cutting Board", "price": 40.0, "materials": 8.0}])
    assert side_start.budget_in("I have $500 to start") == 500.0 and side_start.budget_in("1.5k dollars") == 1500.0
    monkeypatch.setattr("core.side_hustle.ideas", lambda c, today=None: [])
    said = side_start.say(E(flock=None), "I have $500 to start a side business", TODAY)
    assert said.startswith("With $500, start with what you already have: 1. Cutting Board")
    assert "seedlings in spring" in said
    assert side_start.say(E(flock=None), "I have $30", TODAY).startswith("Nothing I know of in your records")
    # a product not costed yet is said apart, never as fitting a budget (the review)
    monkeypatch.setattr("core.product_pricing.checked",
                        lambda c: [{"name": "Birdhouse", "price": 25.0, "materials": None}])
    assert side_start.say(E(flock=None), "I have $30", TODAY).startswith("Nothing I know of in your records")
    assert side_start.budget_in("I have 1.5k to start") == 1500.0
