"""
tests.test_thirty_ninth_sweep
===============================

A multi-turn sweep (2026-12-01): the follow-ups to this day's new answers, made whole in code by core/follow_through:
"what about 3 of them?" after a bed's straw is that many beds of that size, "what about a cow?" after a dairy goat
keeps "dairy", "what about a face cord?" swaps the cord, and "what about 2500?" swaps a house's square feet or a
system's kilowatts (`_bare_figure`, `_cord_swap`).
"""

from __future__ import annotations

from core.follow_through import merged


def test_the_follow_ups_to_the_day_s_answers_are_made_whole():
    """Each follow-up lands in its question's own place."""
    for prev, x, whole in (
            ("how much straw for a 4x8 bed?", "3 of them", "how much straw for 3 beds of 4x8?"),
            ("how much does a dairy goat cost to keep?", "a cow", "how much does a dairy cow cost to keep?"),
            ("how long does a cord of wood last?", "a face cord", "how long does a face cord of wood last?"),
            ("how much wood to heat a 1500 square foot house?", "2500",
             "how much wood to heat a 2500 square foot house?"),
            ("how many square feet of solar panels for 5 kw?", "8", "how many square feet of solar panels for 8 kw?"),
            ("how much does it cost to raise a turkey?", "10 of them", "how much does it cost to raise 10 turkeys?"),
            ("how much milk does my goat give?", "a cow", "how much milk does my cow give?")):
        assert merged(prev, x) == whole, (prev, x)


def test_a_bare_number_never_lands_where_it_can_t_be_placed():
    """A spending question's "2", a question with two numbers, and a bed's count with nothing to spread on stay None."""
    assert merged("how much did I spend this month?", "2") is None
    assert merged("how much wood for a 1500 square foot house with 8 foot ceilings?", "2500") is None
    assert merged("how many tomato plants for a 4x8 bed?", "3 of them") is None
