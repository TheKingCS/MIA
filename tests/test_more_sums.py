"""
tests.test_more_sums
======================

A fifth live sweep's homestead sums, in code (core/more_sums.py, 2026-12-01): fruit trees for his household (never
fewer than four, so two kinds can each have a partner), beehives for the honey he wants (two at the least), compost an
inch or two a year for the beds he names, and a fish pond's surface for the pounds a year he wants; and his words reach
each, never a lost hive or a compost pile; and rain off his own roof at his yearly rain, and his hours worked.
"""

from __future__ import annotations

from types import SimpleNamespace as E

from core import assistant_turn, food_plan, more_sums


def test_four_people_need_four_fruit_trees_at_the_least(monkeypatch):
    monkeypatch.setattr(food_plan, "_people", lambda c, said: said or 4)
    assert more_sums.fruit_trees(E(), "how many fruit trees should I plant?").startswith("For 4 people, about 4 fruit "
                                                                                          "trees")
    assert more_sums.fruit_trees(E(), "for a family of 8").startswith("For 8 people, about 6 fruit trees")


def test_a_hundred_pounds_of_honey_takes_three_hives():
    assert more_sums.hives_for_honey(E(), "how many hives do I need for 100 lb of honey").startswith(
        "For 100 lb of honey a year, 3 hives")
    assert more_sums.hives_for_honey(E(), "how many bees do I need for honey?").startswith("Start with 2 hives")


def test_compost_for_a_20_by_30_garden_is_two_to_four_yards():
    said = more_sums.compost_needed(E(), "how much compost do I need for a 20 by 30 garden")
    assert "600 square feet" in said and "1.9 to 3.7 cubic yards" in said


def test_a_pond_is_sized_by_the_fish_a_year():
    said = more_sums.fish_pond(E(), "how big a pond for 200 lb of fish a year")
    assert said.startswith("For 200 lb of fish to harvest a year: unfed about 4.00 to 8.00 acres; fed about 0.25 acres "
                           "(10,890 square feet)")  # a quarter acre at the least


def test_his_words_reach_each_and_never_a_lost_hive_or_a_pile():
    def first(words):
        """The first code route these words reach."""
        return next((n for n, p, _w in assistant_turn._OWN_TOOLS if p.search(words)), None)

    for words, name in (("how many fruit trees should I plant?", "fruit_trees"),
                        ("how many bees do I need for honey?", "hives_for_honey"),
                        ("how much compost do I need for my garden?", "compost_needed"),
                        ("how big of a pond for fish?", "fish_pond")):
        assert first(words) == name, words
    for words in ("how many hives did I lose", "how much compost should I add to my pile"):
        assert first(words) is None, words


def test_the_reviews_sentences_and_sizes():
    """The review (2026-12-01): compost per hole, a duck pond and an inventory question aren't these; a decimal bed,
    beds counted, a depth, two hundred pounds in words."""
    def first(words):
        """The first code route these words reach."""
        return next((n for n, p, _w in assistant_turn._OWN_TOOLS if p.search(words)), None)

    for words in ("how much compost should I add per hole", "how much compost should I put on my lawn",
                  "how big a pond do I need for ducks", "how many fruit trees do I have",
                  "how many bees do I need to pollinate my orchard"):
        assert first(words) is None, words
    assert first("how many hives do I need for two hundred pounds of honey") == "hives_for_honey"
    assert "36 square feet" in more_sums.compost_needed(E(), "a 4.5 by 8 bed")
    assert "96 square feet" in more_sums.compost_needed(E(), "3 beds that are 4 by 8")
    assert more_sums.compost_needed(E(), "a 4x8 bed 12 inches deep").startswith("To fill 32 square feet 12 inches deep")
    assert more_sums.hives_for_honey(E(), "two hundred pounds of honey").startswith("For 200 lb of honey a year, 5 hives")


def test_rain_a_year_off_his_own_roof_and_hours_worked_reach_code(monkeypatch):
    """The fifth sweep's last two: "how much rainwater can I collect?" off his catchment roof at his yearly rain, and
    "how many hours did I work this week?" reaching his project hours."""
    from core import person_settings, rain_catchment

    monkeypatch.setattr(person_settings, "get",
                        lambda c, k, d=None: {"prepared.roof_sqft": 400, "water.rain_inches_a_year": 40}.get(k, d))
    said = rain_catchment.say(E(), "")
    assert said.startswith("A 400 square foot roof keeps about 199.4 gallons") and "about 7,974 gallons a year" in said
    assert rain_catchment.rain_a_year_said("we get 40 inches of rain a year") == 40.0
    first = next((n for n, p, _w in assistant_turn._OWN_TOOLS if p.search("how much rainwater can I collect?")), None)
    assert first == "rain_catchment"
    assert assistant_turn._WORKED_ASK.match("how many hours did I work this week?")
