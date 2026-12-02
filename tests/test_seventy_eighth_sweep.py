"""
tests.test_seventy_eighth_sweep
=================================

A preserving sweep (2026-12-02): reusing canning lids, jars that didn't seal, how long pickles sit, curing bacon with
the cure's exact dose, smoking a ham, a smoker's temperature, processing a chicken, aging beef, processing a deer,
sausage and its salt, yogurt, butter, cheese, vinegar (never for canning) and dehydrating by food
(core/kitchen_making), each where the model had answered; a chicken hawk (a protected bird) and bacon grease never
these.
"""

from __future__ import annotations

from types import SimpleNamespace

from core import assistant_turn, kitchen_making


def _route(words):
    """The own-tool route his words take, or None."""
    return assistant_turn._own_tool_for(SimpleNamespace(), words)


def test_each_step_by_its_words():
    """Each by its subject, routed."""
    for words, start in (("can I reuse canning lids?", "Canning lids: never reuse"),
                         ("why didn't my jars seal?", "Jars that didn't seal"),
                         ("how long do pickles need to sit?", "How long pickles sit"),
                         ("how do I cure bacon?", "Curing bacon"),
                         ("how do I smoke a ham?", "Smoking a ham"),
                         ("what temperature should a smoker be?", "A smoker for hot smoking"),
                         ("how do I butcher a chicken?", "Processing a chicken"),
                         ("how do I age beef?", "Aging beef"),
                         ("how do I process a deer?", "Processing a deer"),
                         ("how do I make sausage?", "Making fresh sausage"),
                         ("how much salt for sausage?", "Salt for fresh sausage"),
                         ("how do I make yogurt?", "Yogurt: heat milk"),
                         ("how do I make butter?", "Butter: heavy cream"),
                         ("how do I make cheese?", "A first cheese"),
                         ("how do I make vinegar?", "Vinegar: start from"),
                         ("how long do I dehydrate tomatoes?", "Dehydrating, by the food")):
        assert kitchen_making.making_food(None, words).startswith(start), words
        assert _route(words) == ("making_food", True), words


def test_the_safety_said_and_what_is_never_these():
    """The cure's exact dose, cold smoking only cured, homemade vinegar never for canning; a hawk and bacon grease
    never these."""
    assert "1 level teaspoon per 5 lb" in kitchen_making.making_food(None, "how do I cure bacon?")
    assert "unsafe" in kitchen_making.making_food(None, "what temperature should a smoker be?")
    assert "never use it for canning" in kitchen_making.making_food(None, "how do I make vinegar?")
    for words in ("how do I kill a chicken hawk?", "can I reuse my bacon grease?"):
        assert _route(words) is None, words
