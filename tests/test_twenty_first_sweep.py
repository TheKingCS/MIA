"""
tests.test_twenty_first_sweep
===============================

The twenty-first live sweep (2026-12-01): "I want to build a 10 by 12 shed" is its cost at his size with what to do
next (core/assistant_plan_actions.build_wanted_reply), "what will it cost?" after it the same, and "how many solar
panels to run a chest freezer?" sizes the freezer alone (core/solar_size), "and a well pump?" adding it; and his
status questions (his hens, what he owes, his next payday) go straight to their tools, and a status report any time
is the morning briefing's words. Placeholder numbers only (DEC-0002).
"""

from __future__ import annotations

from types import SimpleNamespace as E

from core import assistant_plan_actions as plan_actions
from core import solar_size


def test_a_build_he_plans_with_its_size_is_priced_and_without_a_size_is_not(monkeypatch):
    monkeypatch.setattr(plan_actions, "cost_reply", lambda c, words: f"priced: {words}")
    said = plan_actions.build_wanted_reply(None, "I want to build a 10 by 12 shed")
    assert said == "priced: how much would it cost to build a 10 by 12 shed"
    assert plan_actions.build_wanted_reply(None, "we're going to build a 12x20 chicken coop this spring").endswith(
        "12x20 chicken coop")
    for words in ("I want to build a shed", "I want to build a business", "I want to build a 10 by 12 shed?",
                  "how do I build a shed"):
        assert plan_actions.build_wanted_reply(None, words) is None, words


def test_solar_for_the_loads_he_names_only(monkeypatch):
    rows = [{"name": "well pump", "kwh_day": 1.0}, {"name": "chest freezer", "kwh_day": 1.92},
            {"name": "lights", "kwh_day": 0.5}]
    import core.power_picture as power_picture

    monkeypatch.setattr(power_picture, "loads", lambda c: (rows, False))
    one = solar_size.say(E(), "essentials", "how many solar panels to run a chest freezer?")
    assert one.startswith("From a typical chest freezer (1.92 kWh a day;")
    both = solar_size.say(E(), "essentials", "and a well pump? (after: how many solar panels to run a chest freezer?)")
    assert both.startswith("From a typical chest freezer, well pump (2.92 kWh a day;")
    assert solar_size.say(E(), "essentials", "how much solar for my essentials").startswith(
        "From typical homestead essentials (3.42 kWh a day:")


def test_the_review_s_cases_clauses_after_the_build_follow_ons_and_loads_left_out(monkeypatch):
    """The review (2026-12-01): a clause after the build is never a size ("for under 1500" had been a 1500 ft tall
    shed), "what will it cost?" is a cost follow-on, and solar leaves out what he says to and widens again on "all"."""
    from core import follow_on

    monkeypatch.setattr(plan_actions, "cost_reply", lambda c, words: f"Materials for: {words}")
    for words in ("I want to build a 10x12 shed for under 1500", "I want to build a 10 by 12 shed in 3 weeks",
                  "I want to build a 10 by 12 shed and a 200 foot fence"):
        said = plan_actions.build_wanted_reply(None, words)
        assert said.endswith(("10x12 shed", "10 by 12 shed")), (words, said)
    assert plan_actions.build_wanted_reply(None, "I want to build a 2x4 wall 8 feet long") is None
    assert follow_on.kind("what will it cost?") == "cost"
    rows = [{"name": "well pump", "kwh_day": 1.0}, {"name": "chest freezer", "kwh_day": 1.92},
            {"name": "lights", "kwh_day": 0.5}]
    import core.power_picture as power_picture

    monkeypatch.setattr(power_picture, "loads", lambda c: (rows, False))
    assert "chest freezer" not in solar_size.say(E(), "essentials", "how much solar for my essentials, not counting "
                                                                     "the freezer").split(" at ")[0]
    assert solar_size.say(E(), "essentials", "and all my essentials? (after: how many solar panels to run a chest "
                                             "freezer?)").startswith("From typical homestead essentials")
    assert solar_size.say(E(), "essentials", "what about with 6 sun hours? (after: how many solar panels to run a "
                                             "chest freezer?)").startswith("From a typical chest freezer")
    assert solar_size.say(E(), "essentials", "how much solar to keep the lights on during an outage").startswith(
        "From typical homestead essentials")


def test_his_status_questions_go_straight_to_their_tools():
    """2026-12-01: with the model slow, "how are my hens doing?", "how much do I owe?" and "when is my next payday?" go
    straight to get_eggs, list_debts and get_paycheck_plan; "how many eggs this week?" and "how much do I owe on the
    truck?" stay where they were."""
    from core import assistant_turn

    def first(words):
        """The first own-tool route his words take, or None."""
        return next((n for n, p, _ in assistant_turn._OWN_TOOLS if p.search(words)), None)

    for words, name in (("how are my hens doing?", "get_eggs"), ("how is the flock doing?", "get_eggs"),
                        ("how much do I owe?", "list_debts"), ("what are my debts?", "list_debts"),
                        ("when is my next payday?", "get_paycheck_plan")):
        assert first(words) == name, words
    for words in ("how many eggs this week?", "how much do I owe on the truck?"):
        assert first(words) not in ("get_eggs", "list_debts"), words


def test_a_status_report_any_time_is_the_briefing_greeted_for_the_hour(monkeypatch):
    """2026-12-01: "give me a status report", "what's new?", "catch me up" reached no plan or route; now the morning
    briefing's words, greeted for the time of day, or that nothing's waiting."""
    from datetime import datetime

    from core import assistant_turn, morning_briefing

    for words in ("give me a status report", "what's new?", "catch me up", "brief me"):
        assert next((n for n, p, _ in assistant_turn._OWN_TOOLS if p.search(words)), None) == "status_report", words
    monkeypatch.setattr(morning_briefing, "briefing", lambda c, now: "")
    assert morning_briefing.now_said(None).startswith("Nothing's waiting on you")


def test_his_to_do_list_and_next_lesson_go_straight_to_their_tools():
    """A sweep (2026-12-01): "what's left on my to do list?" had reached the job walkthrough's plan and "what's my
    next lesson?" the model; the grocery list and "what did I learn this week?" stay where they were."""
    from core import assistant_turn

    def first(words):
        """The first own-tool route his words take, or None."""
        return next((n for n, p, _ in assistant_turn._OWN_TOOLS if p.search(words)), None)

    for words, name in (("what's left on my to do list?", "list_tasks"), ("what do I have left to do", "list_tasks"),
                        ("what's my next lesson?", "get_learning_progress")):
        assert first(words) == name, words
    for words in ("what's on my grocery list?", "what did I learn this week?"):
        assert first(words) not in ("list_tasks", "get_learning_progress"), words
