"""
tests.test_food_plan
======================

Grow a year's food (core/food_plan.py): plants a person scaled to the household, the space each takes at its own
spacing (core/garden_plans.CROPS), the beds, the yield, and quarts put up at the USDA's pounds a quart; said as a
starting point from planting guides, never as his own; by voice for the people he says (never a date's number) or
the household he set, answered in code before the model; laid out as a draft garden plan, no bed overfull.
"""

from __future__ import annotations

from types import SimpleNamespace as E

from core import food_plan
from core.garden_plans import CROPS


def test_a_household_scales_each_staple_its_space_and_its_jars():
    one, four = food_plan.plan(1), food_plan.plan(4)
    tomato = next(r for r in four["rows"] if r["crop"] == "tomato")
    assert (tomato["plants"], tomato["fresh"], tomato["put_by"]) == (36, 12, 24)
    assert tomato["sqft"] == 36 / CROPS["tomato"].per_sqft and tomato["jars"] == 80  # 24 plants x 10 lb / 3 lb a quart
    beans = next(r for r in four["rows"] if r["crop"] == "bean_bush")
    assert beans["jars"] == 25  # 200 plants x 0.25 lb / 2 lb a quart
    assert four["beds"] == -(-four["sqft"] // food_plan.BED_SQFT) and four["sqft"] > one["sqft"] * 3
    assert all(r["crop"] in CROPS for r in four["rows"])


def test_by_voice_for_the_people_he_says_or_his_household_and_said_as_a_starting_point(monkeypatch):
    from core.assistant_today_actions import _action_food_plan

    monkeypatch.setattr("core.person_settings.get", lambda c, k, d=None: 3 if k == "prepared.people" else d)
    said = _action_food_plan(E(), {})
    assert said.startswith("To grow most of a year's vegetables for 3 people")
    assert "a starting point" in said and "your own harvests" in said
    assert _action_food_plan(E(), {"people": 1}).startswith("To grow most of a year's vegetables for you")


def test_his_words_say_how_many_people_and_never_a_dates_number():
    for words, n in (("how much should I plant to feed a family of five", 5), ("for 4 people", 4),
                     ("the two of us", 2), ("just me", 1), ("make it my garden plan, last frost April 20", None)):
        assert food_plan.people_in(words) == n, words


def test_the_plan_is_laid_out_as_a_draft_garden_plan_no_bed_overfull():
    got = food_plan.plan(2)
    params = food_plan.garden_params(got)
    assert params["kind"] == "garden" and len(params["beds"]) == got["beds"]
    per_bed: dict = {}
    for c in params["crops"]:
        per_bed[c["bed"]] = per_bed.get(c["bed"], 0) + c["sqft"]
    assert max(per_bed.values()) <= food_plan.BED_SQFT and round(sum(per_bed.values())) == got["sqft"]


def test_asked_in_his_words_it_is_answered_in_code_before_the_model():
    from core import assistant_turn
    from core.parity import desktop_registry

    context = E(assistant_actions=desktop_registry())
    for words in ("how big a garden do I need for 4 people", "how much should I plant to feed a family of five?"):
        said = assistant_turn._own_tool_reply(context, words)
        assert said and said.startswith("To grow most of a year's vegetables for"), words

