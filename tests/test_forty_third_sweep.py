"""
tests.test_forty_third_sweep
==============================

A garden sweep (2026-12-01): a crop's days to harvest asked as "how long do tomatoes take to grow?" (the harvest
answer), a plant's yield from the food plan's own figures, seed potatoes for a row, how long seeds keep, a raised
bed's depth and its soil, and his frost date asked plainly (core/garden_facts.garden_numbers, core/more_sums).
"""

from __future__ import annotations

from types import SimpleNamespace

from core import assistant_turn, garden_facts, more_sums


def _route(words):
    """The first own-tool route his words take, or None."""
    return next((name for name, pattern, _ in assistant_turn._OWN_TOOLS if pattern.search(words)), None)


class _Config:
    """A config with his frost date, or none."""

    def __init__(self, frost=""):
        """Keeps the date."""
        self.frost = frost

    def get(self, key, default=None):
        """His last frost, else the default."""
        return self.frost if key == "garden.last_frost" else default


def test_a_plant_s_yield_seed_potatoes_and_seeds_keeping():
    """Each in its own words, singular where it's one plant; a seed's years by kind or the rule and the paper towel."""
    assert garden_facts.plant_yield("how many potatoes from one plant?").startswith(
        "A potato plant gives about 2 lb (6 to 10 potatoes)")
    assert garden_facts.plant_yield("how much does a zucchini plant produce?").startswith("A zucchini plant gives")
    assert garden_facts.garden_numbers(None, "how much seed potato do I need for 100 feet?").startswith(
        "For 100 feet of row: about 10 lb of seed potatoes")
    assert garden_facts.garden_numbers(None, "how long do tomato seeds last?").startswith(
        "Tomato seed keeps about 4 years.")
    said = garden_facts.garden_numbers(None, "how long do seeds last?")
    assert said.startswith("Most vegetable seed keeps 3 to 4 years") and "Short-lived: onion" in said


def test_a_raised_bed_s_depth_and_soil_and_his_frost_date():
    """10 to 12 inches for most; the fill at 12 said as assumed; his frost date when he gave it, else how to find it."""
    assert garden_facts.garden_numbers(None, "how deep should a raised bed be?").startswith(
        "Most vegetables do well in 10 to 12 inches")
    assert more_sums.compost_needed(None, "how much soil for a 4x8 raised bed?").startswith(
        "To fill 32 square feet 12 inches deep (12 inches, the usual; say yours): 32 cubic feet, 1.2 cubic yards")
    assert more_sums.compost_needed(None, "how much soil to fill a 4x8x18 raised bed?").startswith(
        "To fill 32 square feet 18 inches deep: 48 cubic feet")
    assert garden_facts.garden_numbers(SimpleNamespace(config=_Config("April 20")), "when is my last frost?") == \
        "Your last frost is about April 20, the date you gave me; I work the planting dates from it."
    assert garden_facts.garden_numbers(SimpleNamespace(config=_Config()), "when is my last frost?").startswith(
        "I don't have your last frost date yet.")


def test_the_routes_take_the_garden_s_questions_and_leave_others():
    """Days to harvest to the harvest answer; the rest to the garden's numbers; dinner and a drive past the gates."""
    for words, name in (("how long do tomatoes take to grow?", "harvest_when"),
                        ("how long until my carrots are ready?", "harvest_when"),
                        ("how many days to harvest for corn?", "harvest_when"),
                        ("how many potatoes from one plant?", "garden_numbers"),
                        ("how long do seeds last?", "garden_numbers"),
                        ("when is my last frost?", "garden_numbers"),
                        ("how deep should a raised bed be?", "garden_numbers"),
                        ("how much soil for a 4x8 raised bed?", "compost_needed")):
        assert _route(words) == name, words
    for words in ("how long does it take to drive to town?", "how long until dinner is ready?"):
        assert assistant_turn._own_tool_for(SimpleNamespace(), words) is None, words
