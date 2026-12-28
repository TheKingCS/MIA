"""The seventeenth mixed day sweep: 30 house troubles said as they are, each to its answer.

What it is: the tests for a seventeenth mixed sweep (2026-12-14), in which 13 of 30 house troubles said as statements
("there's a weird smell in the fridge", "the shower drain is slow", "there are ants in the kitchen") went to the model,
though most already had an answer in core/house_fixes.py that only a question reached.
What it does: checks each has a route to house_fix and its answer; the new rows (a smelly fridge, a washer that won't
drain, rotten porch steps) and the widened ones (a drain that "is slow", frost on the inside of the windows) answer;
and nearby everyday sentences stay out of them.
How: `_own_tool_for` picks the tool and `house_fix` is called with the words; nothing touches the model.
"""

from types import SimpleNamespace

import pytest

import tools.cloud_tests as ct

ct.stub_missing()

from core.assistant_turn import _own_tool_for  # noqa: E402
from core.house_fixes import house_fix  # noqa: E402

# trouble -> the start of its answer, from the probe after the fix
ROUTED = {
    "there's a weird smell in the fridge": 'A smelly fridge: take everythi',
    'the shower drain is slow': 'A clogged drain, gentlest firs',
    "there's mold in the bathroom": 'Mold: fix the water first (a l',
    "there's no hot water": 'No hot water: electric, check ',
    "the washing machine won't drain": "A washer that won't drain: unp",
    'the dishwasher left spots on the glasses': 'White film from a dishwasher: ',
    'there are ants in the kitchen': 'Ants inside: wipe their trail ',
    "there's a mouse in the house": 'Mice: seal the way in first (a',
    "there's a crack in the ceiling": 'A crack in the ceiling: a hair',
    'the water pressure is low': 'Low water pressure: one fixtur',
    'the pipes are banging': 'Banging pipes when a tap or th',  # water hammer's own row: sweep 483
    "there's frost on the inside of the windows": 'Condensation on windows means ',
    'the porch steps are rotten': 'Rotten porch steps: block them',
}

# everyday sentences near the new rows, none of them house troubles
NEARBY = ["there's no milk", "there's a crack in my phone screen", "my washer is done", "the dishwasher is done",
          "the porch steps are painted", "the shower is free", "my fridge is full", "the fridge is cold"]


@pytest.mark.parametrize("said", sorted(ROUTED))
def test_each_house_trouble_said_as_it_is_gets_its_answer(said):
    assert _own_tool_for(SimpleNamespace(), said) == ("house_fix", True)
    assert house_fix(SimpleNamespace(), said).startswith(ROUTED[said])


@pytest.mark.parametrize("said", NEARBY)
def test_everyday_house_sentences_are_not_house_troubles(said):
    assert _own_tool_for(SimpleNamespace(), said) != ("house_fix", True)
    assert house_fix(SimpleNamespace(), said) is None


def test_no_seventeenth_sweep_answer_carries_a_dated_sweep_note():
    for said in ROUTED:
        assert "sweep, 20" not in house_fix(SimpleNamespace(), said)
