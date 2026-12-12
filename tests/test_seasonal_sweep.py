"""A seasonal chores sweep (2026-12-12): forty questions on the homestead's year through whole turns; twenty-two had gone to the model.

What it does: checks that a month's or a season's chores reach the homestead year (`_HOMESTEAD_MONTH` widened: "what
garden chores are there in December?", "what should I do to get ready for spring?", "what fall chores does a homestead
have?"), that planting in a named month is the frost calendar's (`_PLANT_IN_MONTH`, fall's from July to October),
that ordering seeds is a month before the first indoor start (planting_now.say_order_seeds), that fall crops reach the
fall garden, and that the season's single chores reach their own rows: the garden's (crop_growing `GARDEN_SEASON`),
the house's and the hoses' (offgrid_rules), and the flock's and the bees' (animal_facts `HENS`, `BEES_TWO`).
How: `_own_tool_for` for the routes, the tables for the answers, and planting_now with a frost date set.
"""
from datetime import date
from types import SimpleNamespace

import pytest

import tools.cloud_tests as ct

ct.stub_missing()

from core import animal_facts, assistant_turn, crop_growing, offgrid_rules, planting_now  # noqa: E402
from core.assistant_turn import _own_tool_for  # noqa: E402

ROWS = {
    "how do I put the garden to bed for winter?": ("offgrid_rule", "Putting the garden to bed for w"),
    "how do I winterize my garden hoses?": ("offgrid_rule", "Winterizing garden hoses: befor"),
    "what should I check before winter on my house?": ("offgrid_rule", "Winterizing the house: change t"),
    "when should I mulch my garden?": ("grow_rule", "Mulching the garden: once the s"),
    "when should I divide perennials?": ("grow_rule", "Dividing perennials: every 3 to"),
    "when should I spread manure on the garden?": ("grow_rule", "Spreading manure on the garden:"),
    "what should I do with my chickens in winter?": ("animal_facts", "The flock in winter: chickens h"),
    "how do I winterize a chicken waterer?": ("animal_facts", "Keeping the hens' water open in"),
    "when should I clean out the coop?": ("animal_facts", "Two ways, both fine: clean out "),
    "when should I put the bees' supers on?": ("animal_facts", "Supers: a strong hive in a good"),
}
ANSWER = {"offgrid_rule": offgrid_rules.offgrid_rule, "grow_rule": crop_growing.grow_rule,
          "animal_facts": lambda context, words: animal_facts.say(context, words)}


@pytest.mark.parametrize("question", sorted(ROWS))
def test_each_seasonal_chore_reaches_its_own_answer(question):
    tool, start = ROWS[question]
    assert _own_tool_for(SimpleNamespace(), question) == (tool, True)
    assert ANSWER[tool](SimpleNamespace(), question).startswith(start)


@pytest.mark.parametrize("question", ["what garden chores are there in December?",
                                      "what should I do to get ready for spring?",
                                      "what fall chores does a homestead have?",
                                      "what spring chores does a homestead have?"])
def test_a_season_or_month_said_reaches_the_homestead_year(question):
    assert assistant_turn._HOMESTEAD_MONTH.match(question)


def test_the_month_and_season_groups_are_read_by_name():
    found = assistant_turn._HOMESTEAD_MONTH.match("what garden chores are there in December?")
    assert found.group("month3") == "December"
    assert assistant_turn._HOMESTEAD_MONTH.match("what fall chores does a homestead have?").group("season4") == "fall"
    assert assistant_turn._HOMESTEAD_MONTH.match("what should I do to get ready for spring?").group("season3") == "spring"


def test_a_vacation_or_a_workout_season_is_not_the_homestead_year():
    assert not assistant_turn._HOMESTEAD_MONTH.match("what should I do this summer?")
    assert not assistant_turn._HOMESTEAD_MONTH.match("what winter workouts should I do?")


class _Config(dict):
    """A config stand-in holding the frost dates: `get` as ConfigManager's."""

    def get(self, key, default=None):
        """The value saved under `key`, or `default`."""
        return super().get(key, default)


def _with_frost(last="April 20", first="October 15"):
    """A context whose garden has a last spring and a first fall frost."""
    return SimpleNamespace(config=_Config({"garden.last_frost": last, "garden.first_frost": first}))


def test_planting_in_a_named_month_is_that_months_from_his_frost():
    said = planting_now.say_next_month(_with_frost(), today=date(2026, 12, 12), month="march")
    assert said.startswith("In March (your last frost is Apr 20)")


def test_planting_from_july_to_october_is_the_fall_garden():
    found = assistant_turn._PLANT_IN_MONTH.match("what should I plant in August?")
    assert found and found.group("month") == "August"
    assert assistant_turn._garden_kit_reply(_with_frost(), "what should I plant in August?") == planting_now.say_fall(
        _with_frost())


def test_ordering_seeds_is_a_month_before_the_first_indoor_start():
    said = planting_now.say_order_seeds(_with_frost(), today=date(2026, 12, 12))
    assert said.startswith("Order seeds by about ") and "a month before your first indoor start" in said
    assert planting_now.say_order_seeds(SimpleNamespace(), today=date(2026, 12, 12)).startswith("Order seeds in winter")


def test_fall_crops_reach_the_fall_garden():
    assert assistant_turn._PLANT_FALL.match("when should I plant fall crops?")
    assert assistant_turn._PLANT_FALL.match("what can I plant for fall?")
    assert not assistant_turn._PLANT_FALL.match("when should I plant garlic?")
