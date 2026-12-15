"""The eighty-seventh mixed day sweep: herbs and the herb garden said as they are.

What it is: the tests for an eighty-seventh mixed sweep (2026-12-15), in which 28 of 30 herb troubles said as
statements ("the mint has rust spots", "the tarragon has no flavor", "the cilantro tastes like soap") went to the
model, several with an answer MIA already had (basil blackened by cold or flowering, rosemary in winter, spreading
mint and comfrey, grey lavender, leggy windowsill herbs).
What it does: checks that each has a route and its answer (HERB_GARDEN rows in core/crop_growing.py for spots and
holes in basil, bolted cilantro, yellow parsley, browning rosemary, mint rust, woody thyme, leggy sage, flopping
chives and dill, spreading oregano, herbs seeding everywhere, gnats in pots, flavorless tarragon, scale on a bay
tree, soapy-tasting cilantro, stevia that isn't sweet, lavender and chamomile not blooming, and moldy dried herbs);
that a bay horse on a scale and a bathroom scale get no scale answer; and that nearby everyday sentences aren't
routed to them.
How: `_own_tool_for` picks the tool and the tool's function is called with the words; nothing touches the model.
"""

from types import SimpleNamespace

import pytest

import tools.cloud_tests as ct

ct.stub_missing()

from core import crop_growing, garden_trouble  # noqa: E402
from core.assistant_turn import _own_tool_for  # noqa: E402

# each tool's function, called the way the turn calls it
TOOLS = {
    "grow_rule": lambda said: crop_growing.grow_rule(None, said),
    "garden_trouble": lambda said: garden_trouble.trouble(said),
}

# sentence -> (its tool, the start of its answer), from the probe after the fix
ROUTED = {
    'the basil is turning black': ('garden_trouble', 'Basil turning black is cold da'),
    'the basil keeps flowering': ('garden_trouble', 'Herbs going to seed: pinch off'),
    'the basil has brown spots': ('grow_rule', 'Brown spots on basil: dark pat'),
    'the cilantro bolted already': ('grow_rule', 'Cilantro bolting: heat and lon'),
    'the parsley is turning yellow': ('grow_rule', 'Yellow parsley: the outer, old'),
    'the rosemary is drying out': ('grow_rule', 'Rosemary browning or drying ou'),
    'the rosemary died over winter': ('grow_rule', 'Rosemary in winter: most kinds'),
    'the mint is taking over the bed': ('grow_rule', 'Mint without it spreading: gro'),
    'the mint has rust spots': ('grow_rule', 'Mint rust: orange-brown bumps '),
    'the thyme is woody': ('grow_rule', 'Woody thyme is age: trim it by'),
    'the lavender is turning grey': ('grow_rule', 'Lavender dying is almost alway'),
    "the lavender won't bloom": ('grow_rule', 'Lavender not blooming: too lit'),
    'the chives are flopping over': ('grow_rule', 'Chives flopping over: it happe'),
    'the dill fell over': ('grow_rule', "Dill falling over: it's tall a"),
    'the sage is getting leggy': ('grow_rule', 'Leggy sage: cut it back by abo'),
    'the oregano is spreading everywhere': ('grow_rule', 'Oregano spreading: it creeps b'),
    'the lemon balm is everywhere': ('grow_rule', 'An herb seeding everywhere: cu'),
    "the chamomile isn't flowering": ('grow_rule', 'Chamomile not flowering: it ne'),
    'the herbs on the windowsill are leggy': ('grow_rule', 'Leggy seedlings want more ligh'),
    'the potted herbs have gnats': ('grow_rule', 'Gnats in potted herbs are fung'),
    'the basil has holes in the leaves': ('grow_rule', 'Holes in basil: ragged holes w'),
    'the dried herbs went moldy': ('grow_rule', "Moldy dried herbs weren't dry "),
    "the herb seeds won't sprout": ('grow_rule', "Seeds that didn't come up, the"),
    'the tarragon has no flavor': ('grow_rule', 'Tarragon with no flavor is lik'),
    'the bay leaf plant has scale': ('grow_rule', 'Scale on a bay tree: brown bum'),
    'the cilantro tastes like soap': ('grow_rule', 'Cilantro tasting like soap is '),
    'the garlic chives are seeding everywhere': ('grow_rule', 'An herb seeding everywhere: cu'),
    "the stevia isn't sweet": ('grow_rule', 'Stevia not sweet: the leaves a'),
    'the comfrey is spreading': ('grow_rule', 'Growing comfrey: plant root cu'),
}

# everyday sentences near the new routes, none an herb trouble
NEARBY = [
    'the bay mare is on the scale',
    'the bathroom scale is broken',
    'the fruit bowl has fruit flies',
    'the soap tastes bad',
    "my dog's sage collar is too big",
    'the mint chocolate chip ice cream melted',
    'the old man is getting woody',
    'the dill pickles are soft',
    'the parsnips are yellow',
    'the cilantro is in the fridge',
    'the tarragon vinegar is cloudy',
    'the rosemary bread is dry',
    'the oregano oil spilled',
    'the chamomile tea is bitter',
    'the lavender soap is soft',
]


@pytest.mark.parametrize("said", sorted(ROUTED))
def test_each_herb_trouble_said_as_it_is_gets_its_answer(said):
    tool, head = ROUTED[said]
    assert _own_tool_for(SimpleNamespace(), said) == (tool, True)
    assert TOOLS[tool](said).startswith(head)


@pytest.mark.parametrize("said", NEARBY)
def test_everyday_sentences_near_a_herb_trouble_are_not_routed_to_its_answer(said):
    assert _own_tool_for(SimpleNamespace(), said) not in {(tool, True) for tool in TOOLS}


@pytest.mark.parametrize("said", ["the bay mare is on the scale", "the bathroom scale is broken"])
def test_a_bay_horse_and_a_bathroom_scale_get_no_scale_on_a_bay_tree_answer(said):
    assert not (crop_growing.grow_rule(None, said) or "").startswith("Scale on a bay tree")


def test_no_eighty_seventh_sweep_answer_carries_a_dated_sweep_note():
    for said, (tool, _head) in ROUTED.items():
        assert "sweep, 20" not in TOOLS[tool](said)
