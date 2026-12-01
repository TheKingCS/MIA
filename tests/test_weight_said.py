"""
tests.test_weight_said
========================

The seventeenth live sweep (2026-12-01): "I want to lose 20 pounds", "how many calories should I eat?", "set my
calories to 2,400" and "how's my weight going?" are answered from his own plan and weigh-ins in code
(core/weight_said.py), "why?" after them is the rule behind the numbers, and a goal weight said is never logged as a
weigh-in (core/quick_commands.py). Placeholder numbers only (DEC-0002).
"""

from __future__ import annotations

from datetime import date, timedelta
from types import SimpleNamespace

import pytest

import core.config_manager as config_module
from core import assistant_turn, fitness_manager as fm, weight_said
from core.config_manager import ConfigManager
from core.quick_commands import parse

TODAY = date(2026, 12, 1)


@pytest.fixture
def context(tmp_path, monkeypatch):
    """A context with one person's fitness store on a temporary folder; the plan action applied straight to it."""
    monkeypatch.setattr(config_module, "_CONFIG_FILE", tmp_path / "config.json")
    ctx = SimpleNamespace(config=ConfigManager())
    ctx.fitness = fm.FitnessManager(ctx, data_dir=tmp_path / "fit")
    kept = []

    def run_plan(context, targets):
        """Stands in for the fitness.plan action: keeps the targets and remembers them."""
        kept.append(targets)
        context.fitness.update_plan({"targets": targets})
        return ""

    monkeypatch.setattr(weight_said, "_run_plan", run_plan)
    ctx.kept = kept
    return ctx


def _weigh(context, weights, last=TODAY):
    """Logs weigh-ins five days apart, the last on `last`."""
    for i, weight in enumerate(weights):
        context.fitness.log_weight(weight, on=(last - timedelta(days=5 * (len(weights) - 1 - i))).isoformat(),
                                   unit="lb")


def _route(words):
    """The own-tool route his words take, or None."""
    return next((name for name, pattern, _ in assistant_turn._OWN_TOOLS if pattern.search(words)), None)


def test_his_weight_words_reach_their_own_answers_and_other_goals_do_not():
    for words, name in (("I want to lose 20 pounds", "set_weight_goal"), ("my goal weight is 190", "set_weight_goal"),
                        ("I'd like to gain 10 pounds", "set_weight_goal"),
                        ("set my calories to 2,100 a day", "set_fitness_target"),
                        ("set my protein to 160 grams", "set_fitness_target"),
                        ("how many calories should I eat?", "calories_to_eat"),
                        ("how's my weight going?", "weight_trend"), ("what do I weigh?", "weight_trend")):
        assert _route(words) == name, words
    for words in ("I want to lose my temper", "I need to lose 20 minutes a day on email", "I want to be 30 years old"):
        assert _route(words) is None, words


def test_a_goal_weight_said_is_never_logged_as_a_weigh_in():
    for words in ("my goal weight is 190", "my target weight is 190", "I want to weigh 190"):
        assert parse(words) is None, words
    assert parse("I weighed 212 this morning") == ("fitness.weigh_in", {"weight": "212"})


def test_losing_twenty_pounds_is_a_goal_under_his_last_weigh_in(context):
    assert weight_said.set_goal(context, "I want to lose 20 pounds", TODAY).startswith("What do you weigh now?")
    _weigh(context, [212])
    said = weight_said.set_goal(context, "I want to lose 20 pounds", TODAY)
    assert context.kept[-1] == {"target_weight": 192.0}
    assert said.startswith("Goal set: 192 lb, 20 under your last weigh-in (212). At a steady 1 to 2 lb a week, "
                           "that's about 10 to 20 weeks (Feb 9, 2027 to Apr 20, 2027).")
    assert weight_said.set_goal(context, "get down to 190", TODAY).startswith("Goal set: 190 lb, 22 under")


def test_a_goal_in_the_wrong_unit_is_asked_about_never_kept(context):
    _weigh(context, [212])
    said = weight_said.set_goal(context, "my goal weight is 190 kg", TODAY)
    assert "I haven't set it" in said and "190 lb" in said and context.kept == []


def test_calories_from_his_target_or_a_rough_start_from_his_weight(context):
    assert "no weigh-in yet" in weight_said.calories(context, TODAY)
    _weigh(context, [212])
    rough = weight_said.calories(context, TODAY)
    assert "about 2,950 to 3,400 a day" in rough and "2,450 to 2,900" in rough and "set my calories to 2,700" in rough
    assert weight_said.set_target(context, "set my calories to 2,400") == \
        "Target set: 2,400 calories a day. (Say \"undo that\" to take it back.)"
    assert weight_said.calories(context, TODAY).startswith("Your target is 2,400 calories a day")
    assert "about 550 to 1,000 under" in weight_said.why_calories(context, "", TODAY)
    assert weight_said.set_target(context, "set my calories to 90000").endswith("doesn't look right. Say it like "
                                                                                 "\"set my calories to 2,100\".")


def test_the_trend_says_the_rate_and_when_he_reaches_his_goal(context):
    assert weight_said.trend_said(context, TODAY).startswith("No weigh-ins yet.")
    _weigh(context, [216, 215, 214.2, 213.5, 212])
    weight_said.set_goal(context, "get down to 192", TODAY)
    said = weight_said.trend_said(context, TODAY)
    assert said.startswith("Last weigh-in: 212 lb on Dec 1") and "Down 4 since your first weigh-in." in said
    assert "lb a week over the last 4 weeks" in said and "Goal 192: on track for" in said


def test_the_review_s_cases_a_bare_number_a_real_weigh_in_and_a_gain(context):
    """The review (2026-12-01): a bare number after be/hit/reach is never a goal weight; a goal word after the number
    leaves a weigh-in a weigh-in; "lose 10" is the plan's unit; a gain is paced slower; a big real loss is kept; a
    calorie target under 1,200 isn't."""
    for words in ("I want to be 30", "I want to hit 200", "help me reach 50", "my goal is 100",
                  "I want to hit 100 in the deadlift by summer"):
        assert _route(words) is None, words
    for words in ("I weigh 212, trying to get lower", "weighed 210 should be 200", "I weigh 199, hit my goal!",
                  "weight 210 target 190", "I weigh 212 hoping for 200"):
        assert parse(words) and parse(words)[0] == "fitness.weigh_in", words
    _weigh(context, [212])
    assert weight_said.set_goal(context, "I want to lose 10", TODAY).startswith("Goal set: 202 lb")
    assert "0.5 to 1 lb a week" in weight_said.set_goal(context, "I want to gain 10 pounds", TODAY)
    assert "slow gain" in weight_said.why_goal(context)
    assert weight_said.set_goal(context, "I want to lose 90 pounds", TODAY).startswith("Goal set: 122 lb")
    assert "with a doctor" in weight_said.set_target(context, "set my calories to 900")
    assert context.kept[-1] == {"target_weight": 122.0}


def test_why_after_a_calorie_answer_is_the_rule_never_the_model(context):
    assert assistant_turn._WHY.match("why that many calories?")
    whys = assistant_turn._why_tools()
    assert whys["calories_to_eat"] is weight_said.why_calories and whys["set_weight_goal"] is weight_said.why_goal
