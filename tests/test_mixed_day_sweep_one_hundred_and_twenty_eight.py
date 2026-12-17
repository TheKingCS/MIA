"""The hundred-and-twenty-eighth mixed day sweep: seed starting and the greenhouse, said as they are.

What it is: the tests for a hundred-and-twenty-eighth mixed sweep (2026-12-17), in which 17 of 30 seedling and
greenhouse sentences went to the model: "the greenhouse gets too hot", "there are gnats in my seed trays", "the
peppers won't germinate", "whiteflies are in the greenhouse", "my seeds rotted" and others.
What it does: checks that each reaches core/crop_growing's answer through a route of seedling and greenhouse
statements (gated on the table having an answer), the new rows (`SEEDLINGS_TWO`: fungus gnats, slow peppers, aphids
and whiteflies under cover, starts too big, grow light height, greenhouse cucumbers not setting, greens bolting under
cover, flopping onion seedlings, slow seedlings, a muddy floor, crusty mix, rotted seeds), and that nearby sentences
(peppers on sale, seeds in the mail, mold on the bread, lettuce bolted outdoors) aren't taken by it.
How: `_own_tool_for` picks the tool and grow_rule is called with the words; nothing touches the model.
"""

from types import SimpleNamespace

import pytest

import tools.cloud_tests as ct

ct.stub_missing()

from core.assistant_turn import _own_tool_for  # noqa: E402
from core.crop_growing import grow_rule  # noqa: E402

# sentence -> the start of its answer, from the probe after the fix
ROUTED = {
    'the greenhouse gets too hot': 'A greenhouse getting too hot: ',
    'there are gnats in my seed trays': 'Fungus gnats in seed trays: th',
    "the peppers won't germinate": 'Peppers are slow and want heat',
    'the greenhouse plants have aphids': 'Aphids in a greenhouse: they m',
    'my starts are too big for their pots': 'Starts too big for their pots:',
    'the grow light is too far away': 'Grow lights: LED shop lights o',
    'the greenhouse is too humid': 'Preventing mold in a greenhous',
    "the cucumbers in the greenhouse won't set fruit": 'Greenhouse cucumbers not setti',
    'whiteflies are in the greenhouse': 'Whiteflies: yellow sticky card',
    'how long do seedlings need to harden off': 'Hardening off seedlings, over ',
    'the seed trays dry out too fast': 'Seed trays drying out too fast',
    'the lettuce bolted in the greenhouse': 'Greens bolting in the greenhou',
    'the onion seedlings are falling over': 'Onion seedlings flopping over ',
    'the seedlings are growing slowly': 'Seedlings growing slowly: usua',
    'the greenhouse floor is muddy': 'A muddy greenhouse floor: lay ',
    'the potting soil is crusty': 'Crusty potting mix: it dried o',
    'my seeds rotted': 'Seeds that rot before sproutin',
}

# nearby sentences, none of them a seedling or greenhouse trouble
NEARBY = ["the peppers are on sale", "my seeds came in the mail", "the greenhouse is finished", "the grow light is on",
          "there's mold on the bread", "the peppers are hot", "my seedlings are 3 weeks old", "the heat mat arrived"]


@pytest.mark.parametrize("said", sorted(ROUTED))
def test_each_seedling_or_greenhouse_trouble_said_as_it_is_gets_its_answer(said):
    assert _own_tool_for(SimpleNamespace(), said) == ("grow_rule", True)
    assert grow_rule(None, said).startswith(ROUTED[said])


@pytest.mark.parametrize("said", NEARBY)
def test_nearby_sentences_are_never_given_a_growing_answer(said):
    assert _own_tool_for(SimpleNamespace(), said) != ("grow_rule", True)


def test_lettuce_bolted_outdoors_stays_the_garden_troubles():
    assert _own_tool_for(SimpleNamespace(), "the lettuce bolted") == ("garden_trouble", True)


def test_no_hundred_and_twenty_eighth_sweep_answer_carries_a_dated_sweep_note():
    for said in ROUTED:
        assert "sweep, 20" not in grow_rule(None, said)
