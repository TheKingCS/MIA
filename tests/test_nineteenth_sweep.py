"""
tests.test_nineteenth_sweep
=============================

The nineteenth live sweep (2026-12-01): "grow all our vegetables" is the garden plan, "when do I start the seeds?" his
seed-starting dates from his frost (core/planting_now.say_seed_starting), raising pigs their feed, weeks and cost
(core/homestead_estimates.pig_plan) with "when are they ready?" after them, maple syrup in code
(core/maple_syrup.py), and making or raising something is never the project picture. Placeholder numbers only.
"""

from __future__ import annotations

from datetime import date
from types import SimpleNamespace as E

from core import assistant_turn, follow_on, homestead_estimates, maple_syrup, planting_now, question_plans

TODAY = date(2026, 12, 1)


def _route(words):
    """The first own-tool route his words take, or None."""
    return next((name for name, pattern, _ in assistant_turn._OWN_TOOLS if pattern.search(words)), None)


def test_each_of_his_words_reaches_its_answer_and_not_the_project_picture():
    for words, name in (("I want to grow all our vegetables next year", "food_plan"),
                        ("when do I start the seeds?", "seed_starting"),
                        ("I'm going to raise pigs", "pig_plan"), ("how much feed will 2 pigs eat?", "pig_plan"),
                        ("I want to make maple syrup", "maple_syrup"),
                        ("how many trees do I need for a gallon?", "maple_syrup")):
        assert _route(words) == name, words
    assert _route("how many apple trees do I need for a gallon of cider?") is None
    for words in ("I want to make maple syrup", "I want to grow all our vegetables next year"):
        assert question_plans._not_for("project picture", words), words
    assert not question_plans._not_for("project picture", "I'm planning to build a greenhouse.")


def test_seed_starting_dates_come_from_his_frost():
    context = E(config=E(get=lambda key, default="": "April 20" if key == "garden.last_frost" else default))
    said = planting_now.say_seed_starting(context, TODAY)
    assert said.startswith("Seed starting, from your last frost (Apr 20):") and "tomatoes" in said
    no_frost = E(config=E(get=lambda key, default="": default))
    assert planting_now.say_seed_starting(no_frost, TODAY).startswith("When's your last spring frost?")


def test_pigs_their_feed_and_their_weeks_and_when_they_re_ready_after_them():
    feed = homestead_estimates.pig_plan(None, "how much feed will 2 pigs eat?", "feed", TODAY)
    assert feed.startswith("2 pigs raised from an 8-week feeder to about 250 lb eat about 1,450 lb of hog feed")
    ready = homestead_estimates.pig_plan(None, "", "ready", TODAY)
    assert "16 to 20 weeks" in ready and "March 23 to April 20" in ready
    assert follow_on.kind("when are they ready?") == "ready"


def test_maple_syrup_is_forty_to_one_and_a_quart_a_tap():
    assert maple_syrup.gallons_wanted("3 quarts of syrup") == 0.75
    said = maple_syrup.say(None, "how many trees do I need for 2 gallons?")
    assert said.startswith("For 2 gallons of syrup: about 80 gallons of sap") and "about 8 taps" in said
    assert maple_syrup.say(None, "when do I tap my maple trees?").startswith("Tap in late winter")


def test_the_review_s_cases_calendar_words_builds_contractions_counts_and_sap():
    """The review (2026-12-01): "doctor's appointment on friday" finds the Doctor Appointment and "oil change" moves
    nothing; a build said keeps the project picture; contractions reach the routes; "a couple of pigs" is 2; bird
    feeders are never pigs; "1/2 gallon" and "40 gallons of sap" are read as said."""
    from core import calendar_move

    events = [E(event_id="d", title="Doctor Appointment", date="2026-08-14", time="")]
    assert calendar_move.which(events, "the doctor's appointment on friday at 3pm") is events[0]
    assert calendar_move.which(events, "vet visit") is None
    assert not question_plans._not_for("project picture", "I want to build a greenhouse to grow all our vegetables")
    for words, name in (("I'd like to make maple syrup", "maple_syrup"), ("we'd like to raise some pigs", "pig_plan"),
                        ("We'd like to grow all our vegetables", "food_plan")):
        assert _route(words) == name, words
    assert homestead_estimates.pig_plan(None, "a couple of pigs", "feed").startswith("2 pigs")
    assert maple_syrup.gallons_wanted("1/2 gallon") == 0.5
    assert maple_syrup.gallons_wanted("40 gallons of sap") == 1.0
    ran = E(messages=[E(role="user", content="I filled the bird feeders"), E(role="user", content="when are they ready?")])
    assert assistant_turn._then_reply(E(assistant_actions=None), ran, "when are they ready?") is None
