"""
tests.test_hundred_forty_fourth_sweep
=======================================

What the homestead produced, through a whole turn (a sweep, 2026-12-03): "how much is my garden worth?", "how much did I
save by growing my own food?", "how many pounds of food did I grow?", "what's my best producing crop?", "what's my
egg cost per dozen?" and "log 12 eggs today" went to the model. The garden's are its year (harvest_this_year: crop by
crop at his store prices), a dozen's cost is the flock's (get_eggs), and eggs logged are kept (log_eggs).
"""

from __future__ import annotations

from types import SimpleNamespace as E

from core import assistant_turn


def _tool(said):
    """The route his words take."""
    return (assistant_turn._own_tool_for(E(assistant_actions=None), said) or (None,))[0]


def test_the_gardens_year_and_a_dozens_cost():
    """The garden's worth, savings, pounds and best crop to its year; a dozen's cost to the flock."""
    for said in ("how much is my garden worth?", "how much did I save by growing my own food?",
                 "how many pounds of food did I grow this year?", "what's my best producing crop?"):
        assert _tool(said) == "harvest_this_year", said
    for said in ("what's my egg cost per dozen?", "how much does a dozen eggs cost me?", "what do my eggs cost me?"):
        assert _tool(said) == "get_eggs", said
    for said in ("how much does a dozen eggs cost at the store?", "what's a dozen eggs cost?"):
        assert _tool(said) != "get_eggs", said


def test_eggs_logged():
    """"Log 12 eggs today" keeps 12; "log 12 eggs to the grocery list" never."""
    found = assistant_turn._EGGS_LAID.match("log 12 eggs today")
    assert found and found.group("n4") == "12"
    assert not assistant_turn._EGGS_LAID.match("add 12 eggs to the grocery list")


def test_whats_ready_to_harvest():
    """His garden's week answers what's ready; honey, a hog or a deer never reach it."""
    for said in ("what's ready to harvest?", "what can I harvest this week?", "what should we pick in the garden?"):
        assert _tool(said) == "garden_this_week", said
    for said in ("when should I harvest honey?", "when is my hog ready to butcher?", "what can I hunt this week?"):
        assert _tool(said) != "garden_this_week", said
