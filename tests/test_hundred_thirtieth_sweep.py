"""
tests.test_hundred_thirtieth_sweep
====================================

His day and his money, through a whole turn (a sweep, 2026-12-03): "what chores do I have today?" and "what needs doing
today?" (now get_today, everything due today), "what needs fixing around here?" (the upkeep that's due), "how much did
the homestead make this month?", "what did I spend on the truck this year?" (said like "how much did I spend on...")
and "am I making money on the chickens?" (the flock's own figures) went to the model. Its review: the bare
questions ("what needs fixing?", "what chores do I have?") match too.
"""

from __future__ import annotations

from core import assistant_turn


def _routes(said):
    """The routes whose words match, in order."""
    return [name for name, rx, *rest in assistant_turn._OWN_TOOLS if rx.search(said)]


def test_each_reaches_its_route():
    """Each question's route."""
    for said, name in (("what chores do I have today?", "get_today"),
                       ("what needs doing today?", "get_today"),
                       ("what needs fixing around here?", "maintenance_due"),
                       ("how much did the homestead make this month?", "homestead_paying"),
                       ("am I making money on the chickens?", "get_eggs")):
        assert name in _routes(said), said


def test_what_he_spent_said_either_way():
    """"what did I spend on X" reads as "how much did I spend on X"."""
    found = assistant_turn._SPENT_ON_ASK.match("what did I spend on the truck this year?")
    assert found and found.group("what") == "the truck" and found.group("when") == "this year"


def test_the_bare_questions_match_too():
    """"what needs fixing?" and "what chores do I have?" with nothing after them (a fresh review: the space before the
    optional place or day was required); "in my code" is never upkeep."""
    for said, name in (("what needs fixing?", "maintenance_due"), ("what needs work?", "maintenance_due"),
                       ("what chores do I have?", "get_today")):
        assert name in _routes(said), said
    assert _routes("what needs fixing in my code") == []
