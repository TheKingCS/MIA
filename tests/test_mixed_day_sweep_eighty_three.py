"""The eighty-third mixed day sweep: seeds, grain and mushrooms said as they are.

What it is: the tests for an eighty-third mixed sweep (2026-12-15), in which 29 of 30 troubles with saved seed,
small grains and growing mushrooms said as statements ("the wheat is lodging", "the chaff won't blow off", "the
pinheads aborted") went to the model, a few with an answer MIA already had (weevils in seed, wet seed packets, slow
drying seed, a green mushroom bag).
What it does: checks that each has a route and its answer (SEEDS rows in core/making_facts.py for moldy saved seed,
squash that crossed and seed from bolted lettuce; GROWN rows for mushroom logs that won't fruit or dried out, flies,
stalled mycelium, long stems, wine caps, pink lion's mane, sour spawn, contaminated substrate and dried or aborted
pins; FIELD rows in core/land_rules.py for lodging, grain ready to cut, grain that won't thresh, chaff, smut, moldy
cobs, splitting bean pods, sorghum, buckwheat and flint corn); that a flat wheat bread, drying mushrooms and a
person's ear get none of these answers; and that nearby everyday sentences aren't routed to them.
How: `_own_tool_for` picks the tool and the tool's function is called with the words; nothing touches the model.
"""

from types import SimpleNamespace

import pytest

import tools.cloud_tests as ct

ct.stub_missing()

from core import crop_growing, land_rules, making_facts  # noqa: E402
from core.assistant_turn import _own_tool_for  # noqa: E402

# each tool's function, called the way the turn calls it
TOOLS = {
    "making_rule": lambda said: making_facts.making_rule(said),
    "land_rule": lambda said: land_rules.land_rule(None, said),
    "grow_rule": lambda said: crop_growing.grow_rule(None, said),
}

# sentence -> (its tool, the start of its answer), from the probe after the fix
ROUTED = {
    'the tomato seeds I saved are moldy': ('making_rule', 'Moldy saved seeds: they went i'),
    "the saved seeds won't germinate": ('grow_rule', "Seeds that didn't come up, the"),
    'the squash seeds crossed with the zucchini': ('making_rule', 'Squash that crossed: this year'),
    'the bean seeds have weevils': ('making_rule', 'Keeping bugs out of stored see'),
    'the seed packets got wet': ('grow_rule', "Seeds that got wet: if they've"),
    'the lettuce bolted and I want the seeds': ('making_rule', 'Saving seed from bolted lettuc'),
    'the seeds are drying too slowly': ('making_rule', 'Drying seeds: spread them in a'),
    'the wheat is lodging': ('land_rule', 'Lodged grain (fallen over): it'),
    'the oats are ready to cut': ('land_rule', 'Small grain ready to cut: the '),
    "the wheat won't thresh": ('land_rule', "Grain that won't thresh is usu"),
    "the chaff won't blow off": ('land_rule', "Chaff that won't blow off: you"),
    'the grain has smut': ('land_rule', 'Smut in grain: the black, powd'),
    'the corn for meal is moldy on the cob': ('land_rule', 'Moldy corn on the cob: throw o'),
    'the dry beans are splitting in the pods': ('land_rule', 'Dry beans splitting their pods'),
    'the sorghum is ready': ('land_rule', 'Sorghum is ready when the seed'),
    'the buckwheat is shattering': ('land_rule', 'Buckwheat shatters because it '),
    "the flint corn won't dry": ('land_rule', "Flint corn that won't dry: pul"),
    "the mushroom logs aren't fruiting": ('making_rule', "Mushroom logs that won't fruit"),
    'the oyster mushroom bag is moldy green': ('making_rule', 'Green on a mushroom bag or jar'),
    'the shiitake logs dried out': ('making_rule', 'Mushroom logs that dried out: '),
    'the mushroom bag has flies': ('making_rule', 'Flies on a mushroom bag: fungu'),
    'the mycelium stopped growing': ('making_rule', 'Mycelium that stalled: usually'),
    'the oysters are growing long stems': ('making_rule', 'Oysters with long stems and sm'),
    "the wine caps aren't coming up": ('making_rule', "Wine caps that aren't coming u"),
    "the lion's mane turned pink": ('making_rule', "Pink on lion's mane is from to"),
    'the mushroom spawn smells sour': ('making_rule', 'Spawn that smells sour or has '),
    'the grain spawn has wet spots': ('making_rule', 'Spawn that smells sour or has '),
    'the bulk substrate is contaminated': ('making_rule', 'Contaminated bulk substrate: i'),
    'the mushrooms dried out before they grew': ('making_rule', 'Pins that dried out or aborted'),
    'the pinheads aborted': ('making_rule', 'Pins that dried out or aborted'),
}

# everyday sentences near the new routes, none a seed, grain or mushroom trouble
NEARBY = [
    'how do I dry mushrooms',
    'the whole wheat bread came out flat',
    'the wheat flour has bugs',
    'the seeds came up',
    'the lettuce bolted',
    'the corn is ready',
    'the bag is moldy',
    'the logs are wet',
    'my ear is moldy',
    'the beans are splitting',
    'the oats are soggy',
    'the mushrooms are slimy in the fridge',
    'the bread smells sour',
    'the stems are long',
    'the pins are in the cushion',
]


@pytest.mark.parametrize("said", sorted(ROUTED))
def test_each_seed_grain_or_mushroom_trouble_said_as_it_is_gets_its_answer(said):
    tool, head = ROUTED[said]
    assert _own_tool_for(SimpleNamespace(), said) == (tool, True)
    assert TOOLS[tool](said).startswith(head)


@pytest.mark.parametrize("said", NEARBY)
def test_everyday_sentences_near_a_seed_grain_or_mushroom_trouble_are_not_routed_to_its_answer(said):
    assert _own_tool_for(SimpleNamespace(), said) not in {(tool, True) for tool in TOOLS}


@pytest.mark.parametrize("said", ["the whole wheat bread came out flat", "how do I dry mushrooms", "my ear is moldy"])
def test_a_flat_bread_drying_mushrooms_and_a_persons_ear_get_no_sweep_answer(said):
    answers = (making_facts.making_rule(said) or "", land_rules.land_rule(None, said) or "")
    assert not any(a.startswith(("Lodged grain", "Pins that dried out", "Moldy corn on the cob")) for a in answers)


def test_no_eighty_third_sweep_answer_carries_a_dated_sweep_note():
    for said, (tool, _head) in ROUTED.items():
        assert "sweep, 20" not in TOOLS[tool](said)
