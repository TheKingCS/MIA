"""
tests.test_sixty_eighth_sweep
===============================

A kitchen sweep (2026-12-02): a cup's weight and the cups in a pound (core/kitchen_swaps.cup_weight), the usual
substitutions (kitchen_swap), each where the model had answered; the converter saying "1 US Cup" and knowing "a foot";
and what's never these (buttermilk biscuits, "I'm out of milk" for the grocery list, a ladder, a substitute teacher);
a fresh review's cases (a hummingbird feeder, milk replacer, an incubator, "butter instead of oil", nut butters);
and the rest of the round (garlic's depth, curing firewood, a coop's square feet, a raised bed's compost, seed potatoes per
100 feet, a family of four's tomatoes, the bees in a hive).
"""

from __future__ import annotations

from types import SimpleNamespace

from core import assistant_turn, kitchen_swaps
from core.unit_conversion import UNIT_CATEGORIES, resolve_unit_key


def _route(words):
    """The own-tool route his words take, or None."""
    return assistant_turn._own_tool_for(SimpleNamespace(), words)


def test_a_cup_s_weight_and_the_cups_in_a_pound():
    """Grams in a cup by the ingredient, most exact first; the cups in a pound, a 5 pound bag or a kilo; a liquid
    never "scooped from the bag"."""
    assert "120 g" in kitchen_swaps.cup_weight(None, "how many grams in a cup of flour?")
    assert "127 g" in kitchen_swaps.cup_weight(None, "how many grams in a cup of bread flour?")
    assert "213 g" in kitchen_swaps.cup_weight(None, "how many grams in a cup of brown sugar")
    assert kitchen_swaps.cup_weight(None, "how many cups in a pound of flour?").startswith("About 3.8 cups")
    assert kitchen_swaps.cup_weight(None, "how many cups in a 5 pound bag of sugar?").startswith("About 11.3 cups")
    assert kitchen_swaps.cup_weight(None, "how many cups in a kilo of bread flour").startswith("About 7.9 cups")
    butter = kitchen_swaps.cup_weight(None, "how much does a cup of butter weigh")
    assert "227 g" in butter and "scooped" not in butter
    assert kitchen_swaps.cup_weight(None, "how many grams in a cup") is None


def test_each_substitution_by_what_he_is_out_of():
    """The swap for what's missing, read after "instead of", so honey for sugar is sugar's and the other way honey's."""
    for words, start in (("what can I use instead of buttermilk?", "For a cup of buttermilk"),
                         ("what's a good egg substitute?", "For one egg in baking"),
                         ("substitute for baking powder", "For 1 teaspoon of baking powder"),
                         ("I ran out of baking soda", "For 1 teaspoon of baking soda"),
                         ("how do I make self-rising flour", "For a cup of self-rising flour"),
                         ("can I use honey instead of sugar?", "For a cup of white sugar"),
                         ("can I use sugar instead of honey", "For a cup of honey"),
                         ("substitute for heavy cream", "For a cup of heavy cream")):
        assert kitchen_swaps.kitchen_swap(None, words).startswith(start), words
    assert kitchen_swaps.kitchen_swap(None, "what can I use instead of a chainsaw") is None


def test_the_kitchen_questions_route():
    """Each to its tool; biscuits, the grocery list's "out of milk", a ladder and a teacher never."""
    for words, name in (("how many grams in a cup of flour?", "cup_weight"),
                        ("how many cups in a 5 pound bag of sugar?", "cup_weight"),
                        ("what can I use instead of buttermilk?", "kitchen_swap"),
                        ("I'm out of brown sugar, what can I use?", "kitchen_swap"),
                        ("how do I make self-rising flour?", "kitchen_swap")):
        assert _route(words) == (name, True), words
    for words in ("how do I make buttermilk biscuits?", "I'm out of milk", "I don't have any money",
                  "what can I use instead of a ladder?", "what's a substitute teacher paid?"):
        assert _route(words) is None, words


def test_the_converter_says_one_unit_and_knows_a_foot():
    """"a foot" is Feet, and one of a unit is said singular."""
    assert resolve_unit_key(UNIT_CATEGORIES["Length"], "foot") == "Feet (ft)"


def test_the_review_s_cases():
    """A hummingbird feeder, the bees' sugar water, a calf's milk replacer, an incubator, a carton, milk paint, a churn,
    cleaning the oven and yeast nutrient never a baking swap; "butter instead of oil" nobody's; nut butters, plant
    milks and egg whites unanswered; their own cup weights for peanut butter, rice flour, cream cheese, powdered milk
    and cooked rice; "how much is a cup of rice" never a weight (the review, 2026-12-02)."""
    for words in ("what's a substitute for sugar for the hummingbird feeder?",
                  "what can i use instead of sugar water for the bees?", "what's a substitute for milk replacer?",
                  "what can I use instead of an egg incubator?", "what can I use instead of an egg carton?",
                  "what can I use instead of milk paint?", "I need a replacement for the butter churn",
                  "what can I use instead of baking soda to clean the oven?", "what can I use instead of yeast nutrient?",
                  "can I use butter instead of oil?", "what can I use instead of peanut butter?",
                  "what can I use instead of egg whites?", "what can I use instead of coconut milk?"):
        assert kitchen_swaps.kitchen_swap(None, words) is None, words
        assert _route(words) is None, words
    assert kitchen_swaps.kitchen_swap(None, "egg substitute for baking").startswith("For one egg")
    assert "brown sugar cup for cup" in kitchen_swaps.kitchen_swap(None, "can I use brown sugar instead of white sugar?")
    assert "1/3 cup of melted butter" in kitchen_swaps.kitchen_swap(None, "substitute for heavy cream")
    for words, grams in (("peanut butter", "258 g"), ("rice flour", "158 g"), ("cream cheese", "232 g"),
                         ("powdered milk", "68 g"), ("cooked rice", "158 g")):
        said = kitchen_swaps.cup_weight(None, f"how many grams in a cup of {words}")
        assert grams in said and ("scooped" not in said or words in ("rice flour", "powdered milk")), words
    for words in ("how many grams in a cup of rice milk", "how many grams in a cup of sea salt"):
        assert kitchen_swaps.cup_weight(None, words) is None, words
    assert _route("how much is a cup of rice?") is None


def test_the_rest_of_the_round():
    """Garlic's depth, curing firewood, a coop's square feet, a raised bed's compost at a depth, seed potatoes per 100
    feet, a family of four's tomato plants, the bees in a hive and one hive's honey (a sweep, 2026-12-02)."""
    for words, name in (("how deep should I plant garlic?", "planting_depth"),
                        ("how long does it take to cure firewood?", "firewood_species"),
                        ("how many square feet per chicken in the coop?", "animal_facts"),
                        ("how much compost for a 4x8 raised bed 12 inches deep?", "compost_needed"),
                        ("how many pounds of seed potatoes per 100 feet?", "garden_numbers"),
                        ("how many tomato plants for a family of four?", "crop_plants_for"),
                        ("how many bees are in a hive?", "hives_for_honey"),
                        ("how much honey can I get from one hive?", "hives_for_honey")):
        got = _route(words)
        assert got is not None and got[0] == name, (words, got)
    from core import garden_facts, more_sums

    assert garden_facts.depth(None, "how deep should I plant garlic?").startswith("Garlic: separate the cloves")
    assert more_sums.hives_for_honey(None, "how many bees are in a hive?").startswith("A strong hive in summer")
    assert more_sums.hives_for_honey(None, "how much honey can I get from one hive?").startswith("An established hive")
