"""The ninety-ninth mixed day sweep: the chainsaw and felling said as they are.

What it is: the tests for a ninety-ninth mixed sweep (2026-12-16), in which 24 of 30 chainsaw and felling troubles
said as statements ("the saw kicked back", "the chainsaw chain is spinning at idle", "the branch is under tension")
went to the model, several with an answer MIA already had (a pinched bar, a leaning tree, a hung-up tree, stalling,
smoke). A bare "the chain is loose" could be a bike, so only a chainsaw's chain is routed.
What it does: checks that each has a route and its answer (CHAINSAW rows in core/craft_rules.py for chain tension,
oiling, bogging, dust, kickback, idle, the bar, broken teeth, oil leaks, flooding, cutting straight, stumps, spring
poles, stretch and the sprocket); that a bike chain, a political kickback and a necklace get none of the saw answers;
and that nearby everyday sentences aren't routed to them.
How: `_own_tool_for` picks the tool and the tool's function is called with the words; nothing touches the model.
"""

from types import SimpleNamespace

import pytest

import tools.cloud_tests as ct

ct.stub_missing()

from core import craft_rules, equipment_rules, woods_rules  # noqa: E402
from core.assistant_turn import _own_tool_for  # noqa: E402

# each tool's function, called the way the turn calls it
TOOLS = {
    "craft_rule": lambda said: craft_rules.craft_rule(None, said),
    "equipment_rule": lambda said: equipment_rules.equipment_rule(None, said),
    "woods_rule": lambda said: woods_rules.woods_rule(None, said),
}

# sentence -> (its tool, the start of its answer), from the probe after the fix
ROUTED = {
    'the chainsaw chain keeps coming off': ('equipment_rule', 'A chainsaw chain that comes of'),
    'the chainsaw is cutting crooked': ('craft_rule', 'A chainsaw cutting crooked: th'),
    'the chainsaw chain is smoking': ('equipment_rule', 'A chainsaw smoking: from the b'),
    'the chainsaw bogs down in the cut': ('craft_rule', 'A chainsaw bogging in the cut:'),
    'the chainsaw bar is getting hot': ('craft_rule', 'A smoking chain or a hot bar m'),
    "the chain won't oil": ('craft_rule', 'A smoking chain or a hot bar m'),
    'the chainsaw dies when I give it gas': ('equipment_rule', 'A chainsaw that keeps stalling'),
    'the saw is throwing dust instead of chips': ('craft_rule', 'Fine dust instead of chips mea'),
    'the chainsaw chain is loose': ('equipment_rule', "A chainsaw chain's tension: en"),
    'the bar is pinched in the cut': ('craft_rule', 'A pinched log or stuck bar: st'),
    'the tree is leaning the wrong way': ('craft_rule', 'A leaning tree is dangerous to'),
    'the tree hung up in another tree': ('woods_rule', 'A hung-up tree is one of the m'),
    'the saw kicked back': ('craft_rule', "Kickback: the bar's upper nose"),
    'the chainsaw idles too fast': ('craft_rule', 'A chain spinning at idle is da'),
    'the chainsaw chain is spinning at idle': ('craft_rule', 'A chain spinning at idle is da'),
    'the chainsaw bar has a burr on it': ('craft_rule', 'A burr on the chainsaw bar: fi'),
    'the chainsaw chain has a broken tooth': ('craft_rule', 'A broken tooth on a chainsaw c'),
    'the chainsaw is leaking oil': ('craft_rule', 'A chainsaw leaking oil: some b'),
    'the pull cord is stuck': ('equipment_rule', "A pull cord that won't pull: p"),
    'the pull cord broke': ('equipment_rule', "Replacing a small engine's pul"),
    'the chainsaw floods every time': ('craft_rule', 'A chainsaw that floods every t'),
    'the chainsaw smokes a lot': ('equipment_rule', 'A chainsaw smoking: from the b'),
    "the saw won't cut straight through the log": ('craft_rule', "A saw that won't cut straight:"),
    'the stump is too tall': ('craft_rule', 'A stump too tall: cut it down '),
    'the branch is under tension': ('craft_rule', 'A branch under tension (a spri'),
    'the chainsaw chain stretched': ('craft_rule', 'A chainsaw chain stretching: n'),
    'the chainsaw sprocket is worn': ('craft_rule', 'A worn chainsaw sprocket (groo'),
}

# everyday sentences near the new routes, none a chainsaw or felling trouble
NEARBY = [
    'the bike chain keeps coming off',
    'the bike chain is loose',
    'the necklace chain broke',
    'the chain on the gate is loose',
    "the dog's chain is loose",
    'the bar is getting crowded',
    'the candy bar is melting',
    'the bar tab is high',
    'the stump of my arm aches',
    'the tree stump is rotting',
    'the mayor took a kickback',
    'the gun kicked back hard',
    'the engine idles too fast',
    'my heart is racing at idle',
    'the dust is everywhere',
    'the baby is throwing food instead of eating',
    'the bathroom floods every time it rains',
    'the oil is leaking from my car',
    'the bike sprocket is worn',
    'the necklace chain stretched',
    'the rubber band is under tension',
    'the relationship is under tension',
    'the rope is under tension',
    'the branch fell on the roof',
    'the saw blade is dull',
    'the hand saw is rusty',
    'the jigsaw is bogging down',
    'the stump grinder is broken',
    "the bar code won't scan",
]


@pytest.mark.parametrize("said", sorted(ROUTED))
def test_each_squash_or_melon_trouble_said_as_it_is_gets_its_answer(said):
    tool, head = ROUTED[said]
    assert _own_tool_for(SimpleNamespace(), said) == (tool, True)
    assert TOOLS[tool](said).startswith(head)


@pytest.mark.parametrize("said", NEARBY)
def test_everyday_sentences_near_a_squash_or_melon_trouble_are_not_routed_to_its_answer(said):
    assert _own_tool_for(SimpleNamespace(), said) not in {(tool, True) for tool in TOOLS}


@pytest.mark.parametrize("said", ["the bike chain keeps coming off", "the bike chain is loose",
                                  "the mayor took a kickback", "the necklace chain stretched", "the bike sprocket is worn"])
def test_bikes_bribes_and_necklaces_get_no_saw_answer(said):
    answer = craft_rules.craft_rule(None, said) or ""
    assert not answer.startswith(("Kickback", "A worn chainsaw"))


def test_no_ninety_ninth_sweep_answer_carries_a_dated_sweep_note():
    for said, (tool, _head) in ROUTED.items():
        assert "sweep, 20" not in TOOLS[tool](said)
