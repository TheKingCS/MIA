"""
tests.test_twenty_seventh_sweep
=================================

A multi-turn sweep (2026-12-01) of the older code answers' follow-ups (core/follow_through): a bare count for the
question's one animal ("what about 2?" after a steer), a count for "a dozen", sun hours on a solar question, one
crop for another ("and peppers?" after tomato plants); and garlic's harvest (core/garden_facts: it's fall-planted,
so the Planner's crops lacked it and the answer was "Which crop?").
"""

from __future__ import annotations

from core import follow_through, garden_facts


def _merged(question, follow_up):
    """His question with a follow-up's words folded in, as a turn does it."""
    return follow_through.thread([question], follow_through.follow_on(follow_up))


def test_counts_sun_hours_and_crops_carry_into_the_question():
    assert _merged("how much does it cost to raise a steer?", "what about 2?") == \
        "how much does it cost to raise 2 steers?"
    assert _merged("how much milk does a goat give?", "what about 2?") == "how much milk does 2 goats give?"
    assert _merged("how many hens do I need for a dozen eggs a week?", "what about 3 dozen?") == \
        "how many hens do I need for 3 dozen eggs a week?"
    assert _merged("how much solar do I need for a chest freezer?", "what about 5 sun hours?") == \
        "how much solar do I need for a chest freezer at 5 peak sun hours?"
    assert _merged("how many tomato plants do I need for 4 people?", "and peppers?") == \
        "how many pepper plants do I need for 4 people?"
    assert _merged("when do I harvest garlic?", "and potatoes?") == "when do I harvest potatoes?"


def test_a_bare_number_never_lands_where_it_is_unclear():
    assert _merged("how much did I spend on gas last month?", "what about 2?") is None
    assert _merged("how much hay for 2 goats and a horse?", "what about 3?") is None


def test_garlic_has_its_own_harvest():
    said = garden_facts.harvest_when(None, "when do I harvest garlic?")
    assert said.startswith("Garlic: planted in fall, it's ready the next early to mid summer")
    assert garden_facts.harvest_when(None, "when do I harvest honey?").startswith("Which crop?")


def test_the_review_s_cases_stay_fixed():
    """The review (2026-12-01): a rate is never a count; a crop is swapped only where it's the crop itself; a bare
    count only on a question an animal sizes; sun hours only on sizing, its own figure replaced; garlic chives and
    garlic mustard are never the bulb."""
    for question, follow_up in (("how many hens do I need for a dozen eggs a day?", "what about 2 days?"),
                                ("how much did I spend on chicken feed?", "what about 2?"),
                                ("how much feed do I have left for the chickens?", "what about 2?"),
                                ("how much did I pay for solar panels?", "what about 5 sun hours?")):
        assert _merged(question, follow_up) is None, follow_up
    assert _merged("how much did I spend on corn feed?", "and beans?") == "how much did I spend on beans?"
    assert _merged("how much solar do I need for a freezer with 4 hours of sun?", "what about 5 sun hours?") == \
        "how much solar do I need for a freezer with 5 hours of sun?"
    assert not garden_facts.names_garlic("when do I harvest garlic chives?")
    assert not garden_facts.names_garlic("when do I pick garlic mustard?")
