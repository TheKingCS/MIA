"""
tests.test_seventy_eighth_sweep
=================================

A preserving sweep (2026-12-02): reusing canning lids, jars that didn't seal, how long pickles sit, curing bacon with
the cure's exact dose, smoking a ham, a smoker's temperature, processing a chicken, aging beef, processing a deer,
sausage and its salt, yogurt, butter, cheese, vinegar (never for canning) and dehydrating by food
(core/kitchen_making), each where the model had answered; a chicken hawk (a protected bird) and bacon grease never
these; and a fresh review's cases (sausage salt's true amounts, cure #2, raw cream pasteurized, a person
dehydrating, killing and costumes never processing).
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


def test_the_review_of_the_preserving_round():
    """Sausage salt at about 7 to 9 g a pound and dry-cured sausage on cure #2; raw cream pasteurized for butter;
    bacon cured about 7 days; fermented pickles 3 to 4 weeks; a person dehydrating and meat drying never the fruit
    chart; "how hot should a smoker be" and "salt per pound of sausage" answered; killing, processed food, costumes,
    curls, peanut butter, a cheese board, sausage gravy, a deer hide, a ham radio and beef jerky never these; an
    unsealed lid's reprocessing first (the review, 2026-12-02)."""
    salt = kitchen_making.making_food(None, "how much salt for sausage?")
    assert "7 to 9 g a pound" in salt and "curing salt #2" in salt and "2 1/2 to 3 teaspoons of table salt" not in salt
    assert "pasteurize it first" in kitchen_making.making_food(None, "how do I make butter?")
    bacon = kitchen_making.making_food(None, "how do I cure bacon?")
    assert "about 7 days (5 to 10" in bacon and "half inch" not in bacon
    assert "3 to 4 weeks at 70 to 75 F" in kitchen_making.making_food(None, "how long do fermented pickles need to sit?")
    for words in ("how long will I dehydrate in this heat?", "how long does it take to dehydrate a person?",
                  "how long do I dehydrate meat?"):
        assert _route(words) is None, words
    for words in ("how hot should a smoker be?", "how much salt per pound of sausage?"):
        assert _route(words) == ("making_food", True), words
    for words in ("what's killing my chickens?", "is processed chicken bad for you?",
                  "how do I dress my chickens for halloween?", "why does my bacon curl?", "how do I make peanut butter?",
                  "how do I make a cheese board?", "how do I make sausage gravy?", "how do I process a deer hide?",
                  "smoking near my ham radio", "how long should I hang my beef jerky",
                  "what temperature do I smoke brisket to?", "how long do I dehydrate meat?"):
        assert kitchen_making.making_food(None, words) is None, words
    assert kitchen_making.making_food(None, "my lid didn't seal, can I reuse it?").startswith("Jars that didn't seal")
