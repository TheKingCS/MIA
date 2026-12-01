"""
tests.test_twenty_sixth_sweep
===============================

Follow-ups to the newer code answers (a stubbed multi-turn sweep, 2026-12-01: each went to the model): a number and
unit for its own ("what about 20 inches?" after a log's board feet; "what if we use 900 kWh a month?" after the
off-grid cost), a thing for one of its kind ("what about a cow?" after a goat's milk, "and jam?" after honey's
price), and "and we already have a well?" said with the question (core/follow_through).
"""

from __future__ import annotations

from core import follow_through


def _merged(question, follow_up):
    """His question with a follow-up's words folded in, as a turn does it."""
    return follow_through.thread([question], follow_through.follow_on(follow_up))


def test_a_unit_is_swapped_for_its_own_or_added_to_a_power_question():
    assert _merged("how many board feet in a 16 inch log 10 feet long?", "what about 20 inches?") == \
        "how many board feet in a 20 inch log 10 feet long?"
    assert _merged("what would it cost to go fully off grid?", "what if we use 900 kWh a month?") == \
        "what would it cost to go fully off grid, we use 900 kWh a month?"
    assert _merged("how many board feet in a 16 inch log 10 feet long?", "what about 20 inches of rain?") is None


def test_a_thing_is_swapped_for_one_of_its_kind():
    assert _merged("how much milk does a goat give?", "what about a cow?") == "how much milk does a cow give?"
    assert _merged("how much water does a cow drink a day?", "what about a horse?") == \
        "how much water does a horse drink a day?"
    assert _merged("how much is a jar of honey worth?", "what about jam?") == "how much is jam worth?"
    # the same animal first; two named and another asked: unclear, never a guess
    assert _merged("how much hay do I need for 2 goats and a horse for the winter?", "what about 4 goats?") == \
        "how much hay do I need for 4 goats and a horse for the winter?"
    assert follow_through.merged("how much hay do I need for 2 goats and a horse for the winter?", "a cow") is None


def test_what_he_has_is_said_with_the_question():
    assert _merged("what would it cost to go fully off grid?", "and we already have a well?") == \
        "what would it cost to go fully off grid, we already have a well?"


def test_the_older_follow_ups_still_merge_as_they_did():
    assert _merged("how much did I spend on gas last month?", "what about this month?") == \
        "how much did I spend on gas this month?"
    assert _merged("how much is my truck loan?", "and the card?") == "how much is my card?"
    assert follow_through.follow_on("what if I paid an extra 100 a month?") is None  # the debt's own follow-on


def test_the_review_s_cases_stay_fixed():
    """The review (2026-12-01): "what if" leads only what he uses or has; "we have 6 goats" never tacked onto the
    hay question; never a guess between two figures of a unit; a qualifier picks its figure; a bare kWh is no use
    figure; a good swapped only in a price question; the same question or an unclear animal never a follow-up."""
    for question, follow_up in (("how much did I spend on gas last month?", "what if inflation?"),
                                ("when should I start tomatoes?", "what if frost?"),
                                ("how much hay do I need for 4 goats?", "what if we have 6 goats?"),
                                ("how much would a 12 foot by 16 foot shed cost?", "what about 2 feet?"),
                                ("how big a battery bank do I need?", "what about 20 kWh?"),
                                ("how much does the tomato sauce recipe make?", "and salsa?"),
                                ("how much hay for 2 goats and a horse?", "and a horse?"),
                                ("how much did I spend on gas last month?", "and if so?")):
        assert _merged(question, follow_up) is None, follow_up
    assert _merged("how many board feet in a 16 inch log 10 feet long?", "what about 12 feet long?") == \
        "how many board feet in a 16 inch log 12 feet long?"
    assert _merged("how much did my 2 pigs cost to raise?", "and a cow?") == "how much did my cow cost to raise?"
    assert follow_through.thread(["how much did I spend on gas last month?", "what if I want to build a chicken coop?"],
                                 "groceries") is None
