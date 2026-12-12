"""A greenhouse and season sweep (2026-12-12): forty cold frame, tunnel, greenhouse, frost and fall garden questions through whole turns; twenty-seven had gone to the model, and a greenhouse from old windows got a sliding glass door's panel.

What it does: checks each now reaches its own answer in core/crop_growing.py's `COVER` (a cold frame in winter, a
low tunnel, row cover, greenhouse plastic and how long it lasts, anchoring a hoop house, a hot bed, watering, pests,
a walipini, a Chinese solar greenhouse, thermal mass, succession planting, a fall garden, frost-hardy vegetables, a
wall of water, the Persephone period, a greenhouse business, a greenhouse's size, one from old windows, insulating,
mold, snow), checked first; the greenhouse course's lessons answer theirs before it; and the safety stays: a
walipini's walls shored, old windows' lead paint, never under a snow-loaded roof.
How: `_own_tool_for` for the route, `grow_rule` for the answer.
"""
from types import SimpleNamespace

import pytest

import tools.cloud_tests as ct

ct.stub_missing()

from core.assistant_turn import _own_tool_for  # noqa: E402
from core.crop_growing import grow_rule  # noqa: E402

ROUTED = {
    'how do I use a cold frame in winter?': 'Using a cold frame in winter: ',
    'what is a low tunnel?': 'A low tunnel: hoops of 9 or 10',
    'how do I use row cover?': 'Row cover is a light spun fabr',
    'what is the best greenhouse plastic?': 'Greenhouse plastic: UV-treated',
    'how long does greenhouse plastic last?': 'Greenhouse plastic lasts about',
    'how do I anchor a hoop house?': 'Anchoring a hoop house: wind l',
    'what is a hot bed?': 'A hot bed: a cold frame heated',
    'how do I make a manure hot bed?': 'A hot bed: a cold frame heated',
    'how do I water a greenhouse?': 'Watering a greenhouse: at the ',
    'how do I control pests in a greenhouse?': 'Pests in a greenhouse multiply',
    'what is a walipini?': 'A walipini (underground or pit',
    'how do I build an underground greenhouse?': 'A walipini (underground or pit',
    'what is a chinese solar greenhouse?': 'A Chinese-style passive solar ',
    'how do I use thermal mass in a greenhouse?': 'Thermal mass in a greenhouse: ',
    'how do I use water barrels in a greenhouse?': 'Thermal mass in a greenhouse: ',
    'what is succession planting?': 'Succession planting: sowing a ',
    'how do I plant a fall garden?': 'A fall garden: count back from',
    'what vegetables survive frost?': 'Vegetables that survive frost:',
    'how do I use a wall of water?': 'A wall of water: a ring of wat',
    'what is the Persephone period?': 'The Persephone period is the s',
    'how do I start a greenhouse business?': 'Starting a greenhouse business',
    'how big a greenhouse do I need?': 'How big a greenhouse: bigger t',
    'how do I build a greenhouse from old windows?': 'A greenhouse from old windows:',
    'how do I insulate a greenhouse?': 'Insulating a greenhouse: horti',
    'what is bubble wrap insulation for a greenhouse?': 'Insulating a greenhouse: horti',
    'how do I prevent mold in a greenhouse?': 'Preventing mold in a greenhous',
    'how do I keep snow off a hoop house?': 'Keeping snow off a hoop house:',
}


@pytest.mark.parametrize("question", sorted(ROUTED))
def test_each_greenhouse_and_season_question_reaches_its_own_answer(question):
    """Routed to grow_rule, and answered by its own COVER row."""
    assert _own_tool_for(SimpleNamespace(), question) == ("grow_rule", True)
    assert grow_rule(SimpleNamespace(), question).startswith(ROUTED[question])


def test_a_greenhouse_from_old_windows_is_a_build_not_a_salvaged_part():
    """The salvage part routes come first, so this question has its own route ahead of them."""
    assert _own_tool_for(SimpleNamespace(), "how do I build a greenhouse from old windows?") == ("grow_rule", True)


@pytest.mark.parametrize("question, warning", [
    ("what is a walipini?", "never work in a deep, unshored trench"),
    ("how do I build a greenhouse from old windows?", "lead paint"),
    ("how do I keep snow off a hoop house?", "Never stand under a sagging roof"),
])
def test_greenhouse_answers_keep_their_warnings(question, warning):
    """A trench, old paint and a loaded roof each carry their warning."""
    assert warning in grow_rule(SimpleNamespace(), question)
