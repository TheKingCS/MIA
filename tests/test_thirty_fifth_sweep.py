"""
tests.test_thirty_fifth_sweep
===============================

A sweep of keeping and starting things (2026-12-01): fresh eggs' keeping, washed or not, and never a dish of them
(core/garden_facts.fresh_eggs), how long firewood takes to season (core/firewood.season_time), a roof's gallons from
the size his words give (the rain_catchment tool), a dairy goat's or family cow's year (core/livestock_sums.dairy_keep)
and what starting bees costs (core/more_sums.hive_start_cost). Placeholder figures only.
"""

from __future__ import annotations

from core import assistant_turn, firewood, garden_facts, livestock_sums, more_sums


def _route(words):
    """The first own-tool route his words take, or None."""
    return next((name for name, pattern, _ in assistant_turn._OWN_TOOLS if pattern.search(words)), None)


def test_fresh_eggs_keep_and_a_dish_of_them_is_never_their_answer():
    """Unwashed on the counter and in the fridge; boiled eggs, egg salad, hatching and laying are something else."""
    said = garden_facts.store_life(None, "how long do eggs keep unwashed?")
    assert said.startswith("Fresh eggs, unwashed, keep about 2 weeks on the counter")
    assert "floating means it's old, not that it's unsafe" in said
    for words in ("how long do hard boiled eggs keep?", "how long does egg salad keep?", "how long do eggs take to hatch?",
                  "how long do my hens lay eggs?", "how long do water glassed eggs keep?"):
        assert not garden_facts.fresh_eggs(words), words
    assert garden_facts.fresh_eggs("how long do eggs keep in the fridge?")
    assert garden_facts.store_life(None, "how long can I store potatoes?").startswith("Potatoes keep about 4 to 6 months")


def test_firewood_s_seasoning_by_the_wood_named():
    """Most hardwood 6 to 12 months, oak and the dense woods a year or two, and how to know it's ready."""
    assert firewood.say_species(None, "how long does it take to season firewood?").startswith(
        "Most hardwood: 6 to 12 months split and stacked")
    assert firewood.say_species(None, "how long does oak need to season?").startswith("Red oak is dense and slow: 1 to 2")
    assert firewood.season_time("sugar maple" if "sugar maple" in firewood.SPECIES else None).endswith("chimney fire.")
    assert "under 20% moisture" in firewood.season_time()


def test_a_dairy_animal_s_year_and_starting_bees():
    """Hay, grain, care and breeding a year, for the count said; the hive, the bees, the suit and tools once."""
    said = livestock_sums.dairy_keep("how much does it cost to keep 2 dairy goats?")
    assert said.startswith("A dairy goat a year: about 1,400 lb of hay ($84 to $140")
    assert "For 2: about $598 to $1,150 a year." in said
    assert livestock_sums.steer_cost(None, "how much does a family cow cost a year?").startswith(
        "A family cow a year: about 8,000 lb of hay")
    assert livestock_sums.steer_cost(None, "how much does it cost to raise a steer?").startswith("A steer from a weaned")
    said = more_sums.hives_for_honey(None, "how much does it cost to start beekeeping?")
    assert said.startswith("Starting 2 hives:") and "about $825 to $1,430 in all" in said
    assert more_sums.hive_start_cost("what would 3 hives cost?").startswith("Starting 3 hives:")


def test_a_roof_s_size_in_his_words_is_the_roof():
    """The tool reads the roof from his question when none is passed; with none at all it asks."""
    from types import SimpleNamespace

    from core import assistant_project_plan_actions as plan

    context = SimpleNamespace(config=None)
    said = plan._catchment(context, {"question": "how many gallons does a 1000 sq ft roof collect?"})
    assert said.startswith("A 1000 square foot roof keeps about 498.4 gallons from each inch of rain")


def test_the_routes_take_this_sweep_s_questions():
    """Each question to its answer, and a steer still the steer's."""
    for words, name in (("how long do eggs keep unwashed?", "store_life"),
                        ("how long does it take to season firewood?", "firewood_species"),
                        ("how long does oak need to season?", "firewood_species"),
                        ("how many gallons does a 1000 sq ft roof collect?", "rain_catchment"),
                        ("how much does a dairy goat cost to keep?", "steer_cost"),
                        ("how much does it cost to start beekeeping?", "hives_for_honey"),
                        ("how much does a beehive cost to start?", "hives_for_honey")):
        assert _route(words) == name, words
    assert _route("how long do hard boiled eggs keep?") != "store_life" or not garden_facts.fresh_eggs(
        "how long do hard boiled eggs keep?")
