"""A repair sweep (2026-12-11): forty everyday house repair questions put through whole turns.

What it does: checks that the fifteen that went to the model (a faucet cartridge, low water pressure, a wax ring, a
dripping shower head, regrouting, a squeaky floor, gutters, a window that won't stay up, rescreening, weatherstripping,
an attic's insulation, a furnace filter, a furnace that won't turn on asked the other way round, a leaking pipe, a
hole in a screen door) are routed to house_fixes and get their own answer, and that a phone's screen isn't a door's.
How: `_own_tool_for` for the route, `house_fix` for the answer.
"""
from types import SimpleNamespace

import pytest

from core.assistant_turn import _own_tool_for
from core.house_fixes import house_fix

ROUTED = {
    "how do I replace a faucet cartridge?": "Replacing a faucet cartridge",
    "how do I fix low water pressure?": "Low water pressure",
    "how do I replace a toilet wax ring?": "Replacing a toilet's wax ring",
    "how do I fix a dripping shower head?": "A dripping shower head",
    "how do I regrout tile?": "Regrouting tile",
    "how do I fix a squeaky floor?": "A squeaky floor",
    "how do I clean gutters?": "Cleaning gutters",
    "how do I fix a window that won't stay up?": "A window that won't stay up",
    "how do I replace a window screen?": "Rescreening",
    "how do I weatherstrip a door?": "Weatherstripping a door",
    "how do I insulate an attic?": "Insulating an attic",
    "how do I replace a furnace filter?": "Replacing a furnace filter",
    "why won't my furnace turn on?": "A furnace that won't come on",
    "how do I fix a leaky pipe?": "A leaking pipe",
    "how do I fix a hole in a screen door?": "Rescreening"
}


@pytest.mark.parametrize("said", sorted(ROUTED))
def test_each_repair_question_gets_its_own_answer(said):
    assert _own_tool_for(SimpleNamespace(), said) == ("house_fix", True)
    assert house_fix(None, said).startswith(ROUTED[said])


def test_a_hole_in_a_phone_screen_is_not_a_screen_doors():
    assert house_fix(None, "there's a hole in my phone screen") is None


def test_gutters_put_the_ladder_and_power_lines_first():
    said = house_fix(None, "how do I clean gutters?")
    assert "ladder" in said and "power lines" in said
