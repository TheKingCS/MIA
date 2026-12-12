"""A hand tools sweep (2026-12-12): forty sharpening and hand tool questions through whole turns; twenty-six had gone to the model.

What it does: checks each now reaches its own answer in core/equipment_rules.py's `TOOLCARE` (a plane iron, pruners,
whetstones, angles, flattening a stone, stropping, honing and peening a scythe, hanging an axe head, a shovel handle,
a loose hammer head, restoring and sharpening a hand saw, a drawknife, froe, shaving horse and spokeshave, a
homestead's hand tools, storing them, oiling handles, a bench grinder and dressing its wheel, using and cleaning a
file); that a loose head and the grinder carry their warnings and oily rags theirs; and that a splitting maul goes to
core/woods_rules's axe sharpening.
How: `_own_tool_for` for the route, `equipment_rule` for the answer.
"""
from types import SimpleNamespace

import pytest

import tools.cloud_tests as ct

ct.stub_missing()

from core.assistant_turn import _own_tool_for  # noqa: E402
from core.equipment_rules import equipment_rule  # noqa: E402

ROUTED = {
    'how do I sharpen a hand plane blade?': 'Sharpening a plane iron',
    'how do I sharpen pruning shears?': 'Sharpening pruners',
    'how do I sharpen a knife with a whetstone?': 'Using a whetstone',
    'what angle should I sharpen a knife?': 'Sharpening angles (each side)',
    'how do I use a whetstone?': 'Using a whetstone',
    'what grit whetstone do I need?': 'Using a whetstone',
    'how do I flatten a whetstone?': 'Flattening a whetstone',
    'how do I strop a knife?': 'Stropping',
    'how do I sharpen a scythe?': 'Keeping a scythe sharp',
    'how do I peen a scythe?': 'Peening a scythe',
    'how do I hang an axe head?': 'Hanging an axe head',
    'how do I replace a shovel handle?': 'Replacing a shovel handle',
    'how do I fix a loose hammer head?': 'A loose hammer head',
    'how do I restore an old hand saw?': 'Restoring a hand saw',
    'how do I sharpen a hand saw?': 'Sharpening a hand saw',
    'how do I set the teeth on a saw?': 'Sharpening a hand saw',
    'how do I use a drawknife?': 'Using a drawknife',
    'how do I use a froe?': 'Using a froe',
    'how do I build a shaving horse?': 'A shaving horse',
    'how do I use a spokeshave?': 'Using a spokeshave',
    'what hand tools does a homestead need?': 'Hand tools for a homestead',
    'how do I store hand tools?': 'Storing hand tools',
    'how do I oil wooden tool handles?': 'Oiling wooden handles',
    'how do I use a grinding wheel safely?': 'Using a bench grinder safely',
    'how do I dress a grinding wheel?': 'Dressing a grinding wheel',
    'how do I use a file?': 'Using a file',
    'how do I clean a file?': 'Cleaning a file',
}


@pytest.mark.parametrize("said", sorted(ROUTED))
def test_each_hand_tool_question_gets_its_own_answer(said):
    assert _own_tool_for(SimpleNamespace(), said) == ("equipment_rule", True)
    assert equipment_rule(SimpleNamespace(), said).startswith(ROUTED[said])


def test_a_loose_head_the_grinder_and_oily_rags_carry_their_warnings():
    def say(words):
        """The answer `equipment_rule` gives these words."""
        return equipment_rule(SimpleNamespace(), words)
    assert "kill" in say("how do I fix a loose hammer head?")
    assert "face shield" in say("how do I use a grinding wheel safely?")
    assert "catch fire" in say("how do I oil wooden tool handles?")


def test_a_splitting_maul_is_sharpened_like_an_axe():
    assert _own_tool_for(SimpleNamespace(), "how do I sharpen a splitting maul?") == ("woods_rule", True)
