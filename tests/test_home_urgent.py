"""
tests.test_home_urgent
========================

The home's urgent water troubles in fixed words (core/home_urgent.py): a burst pipe gets the water off first (a
sink's own valve, else the main), a frozen one the faucet open and never a flame, a flooding basement the wiring
first; none opens with an emergency call the way a fire does; other words with "line", "pipe" or "flood" in them never
reach it; and a turn answers them in code before the model.
"""

from __future__ import annotations

from types import SimpleNamespace as E

from core import home_urgent


def test_each_trouble_is_known_by_its_words_and_other_words_never_are():
    for words, kind in (("a pipe burst in the kitchen!", "burst"), ("what do I do if a pipe bursts", "burst"),
                        ("the water line is leaking under the sink", "burst"), ("my pipes are frozen", "frozen"),
                        ("there's no water, I think the pipes froze", "frozen"),
                        ("the pipes froze and one split", "burst"), ("the basement is flooding", "basement"),
                        ("water is coming into the basement", "basement")):
        assert home_urgent.kind_of(words) == kind, words
    for words in ("my fishing line broke", "is it a pipe dream to build a cabin", "how do I flood the market with eggs",
                  "how much rain could I catch off a 400 square foot roof?"):
        assert home_urgent.kind_of(words) is None, words


def test_the_water_comes_off_first_never_a_flame_and_the_wiring_before_the_water():
    """Water off first, never a flame, the wiring before the water, and your emergency number (not one country's) only
    when something sparks (2026-12-11)."""
    burst = home_urgent.respond("a pipe burst!")
    assert burst.startswith("Shut the water off now.") and "main water valve" in burst and "well pump's breaker" in burst
    assert "never a torch or any open flame" in home_urgent.respond("my pipes are frozen")
    flood = home_urgent.respond("the basement is flooding")
    assert flood.startswith("If water is anywhere near outlets") and "your emergency number if anything is sparking" in flood
    assert not any(home_urgent.respond(w).startswith("Call") for w in ("a pipe burst!", "my pipes are frozen",
                                                                       "the basement is flooding"))


def test_a_turn_answers_it_in_code_before_the_model():
    from core import assistant_turn

    said = assistant_turn.instant_answer(E(), E(messages=[]), "help, a pipe burst in the basement ceiling")
    assert said is not None and said.startswith("Shut the water off now.")


def test_a_worse_emergency_or_an_ordinary_question_is_never_answered_with_water_words():
    for words in ("the gas pipe is leaking", "gas pipe burst in the basement", "the propane pipe cracked",
                  "my pipe burst and my son got shocked", "my basement flooded last year, should I get a sump pump?",
                  "is my basement in a flood zone", "how do I prevent frozen pipes?",
                  "the pipe under the sink is leaking a little, how do I fix it", "the pipe broke in bash"):
        assert home_urgent.kind_of(words) is None, words
    assert home_urgent.kind_of("water heater burst") == "burst"
    assert home_urgent.kind_of("water is pouring through the ceiling") == "burst"
