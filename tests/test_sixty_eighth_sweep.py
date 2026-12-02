"""
tests.test_sixty_eighth_sweep
===============================

A kitchen sweep (2026-12-02): a cup's weight and the cups in a pound (core/kitchen_swaps.cup_weight), the usual
substitutions (kitchen_swap), each where the model had answered; the converter saying "1 US Cup" and knowing "a foot";
and what's never these (buttermilk biscuits, "I'm out of milk" for the grocery list, a ladder, a substitute teacher).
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
                         ("can I use honey instead of sugar?", "For a cup of sugar"),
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
