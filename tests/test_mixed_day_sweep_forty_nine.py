"""The forty-ninth mixed day sweep: greenhouse and seed-starting troubles said as they are.

What it is: the tests for a forty-ninth mixed sweep (2026-12-15), in which 27 of 30 greenhouse and seed-starting
troubles said as statements ("the greenhouse is too hot", "there are fungus gnats on the seedlings", "the cuttings
aren't rooting") went to the model, and "the seedlings got sunburned" would have met the answer for a person's sunburn.
What it does: checks that each trouble has a route and its answer (new SPRING_GARDEN rows in core/crop_growing.py for
yellow or purple seedlings, mold on the mix, a greenhouse too hot or too cold, its fan, heater and door,
wilting transplants, sunburned seedlings, a grow light too close, a heat mat, drying trays, a hot cold frame, row
cover blown off, cuttings, hydrophobic soil, brown hydroponic roots and ripped shade cloth; the seeds-not-sprouting and
fungus gnat rows widened; aphids, whiteflies and powdery mildew in the greenhouse routed to core/garden_trouble.py); that a greenhouse
heater answer warns of carbon monoxide; and that "is the greenhouse too hot?" stays the live reading's while nearby
everyday sentences (the seedlings are up, the row cover is on) aren't routed.
How: `_own_tool_for` picks the tool and the tool's own function is called with the words; nothing touches the model.
"""

from types import SimpleNamespace

import pytest

import tools.cloud_tests as ct

ct.stub_missing()

from core import crop_growing, garden_trouble  # noqa: E402
from core.assistant_turn import _own_tool_for  # noqa: E402

TOOLS = {"grow_rule": lambda w: crop_growing.grow_rule(None, w), "garden_trouble": garden_trouble.trouble}

# trouble -> (its tool, the start of its answer), from the probe after the fix
ROUTED = {
    "the seeds aren't sprouting": ('grow_rule', "Seeds that didn't come up, the"),
    'the seedlings are turning yellow': ('grow_rule', 'Seedlings turning yellow: once'),
    "there's mold on the seed starting mix": ('grow_rule', 'White fuzz or mold on seed sta'),
    'there are fungus gnats on the seedlings': ('grow_rule', 'Fungus gnats: they breed in we'),
    'the greenhouse is too hot': ('grow_rule', 'A greenhouse getting too hot: '),
    'the greenhouse is too cold at night': ('grow_rule', 'A greenhouse too cold at night'),
    'the greenhouse fan stopped working': ('grow_rule', 'A greenhouse fan that stopped:'),
    'the greenhouse heater quit': ('grow_rule', 'A greenhouse heater that quit '),
    'there are aphids in the greenhouse': ('garden_trouble', 'Aphids: knock them off with a '),
    'there are whiteflies in the greenhouse': ('garden_trouble', 'Whiteflies (tiny white moths t'),
    'the tomato seedlings are purple': ('grow_rule', 'Purple tomato seedlings (purpl'),
    'the transplants are wilting': ('grow_rule', 'Transplants wilting after plan'),
    'the seedlings got sunburned': ('grow_rule', 'Seedlings sunburned (white or '),
    'the grow light is too close': ('grow_rule', 'A grow light too close bleache'),
    'the heat mat is too hot': ('grow_rule', 'A heat mat too hot: put it on '),
    'the seed trays are drying out too fast': ('grow_rule', 'Seed trays drying out too fast'),
    'the greenhouse has condensation dripping': ('grow_rule', 'Preventing mold in a greenhous'),
    'the cold frame is too hot': ('grow_rule', 'A cold frame overheats fast: o'),
    'the row cover blew off': ('grow_rule', 'Row cover that blew off: put i'),
    "the pepper seeds won't germinate": ('grow_rule', "Seeds that didn't come up, the"),
    'the seedlings have white fuzz on the soil': ('grow_rule', 'White fuzz or mold on seed sta'),
    "the cuttings aren't rooting": ('grow_rule', "Cuttings that aren't rooting: "),
    'the potting soil is hydrophobic': ('grow_rule', 'Hydrophobic potting soil (wate'),
    'the hydroponic roots are brown': ('grow_rule', 'Brown, slimy hydroponic roots '),
    "the greenhouse door won't close": ('grow_rule', "A greenhouse door that won't c"),
    'the shade cloth ripped': ('grow_rule', 'Ripped shade cloth: knitted sh'),
    'the plants in the greenhouse have powdery mildew': ('garden_trouble', 'Powdery mildew (white powder o'),
}

# everyday sentences near the new routes, none a trouble
NEARBY = [
    'the seedlings are up',
    'the seeds came in the mail',
    'the seedlings are growing fast',
    'the greenhouse is warm',
    'the greenhouse is done',
    'the greenhouse fan is loud',
    'the heater is on',
    'the transplants are in',
    'the grow light is on',
    'the heat mat is plugged in',
    'the seed trays are full',
    'the cold frame is built',
    'the row cover is on',
    'the cuttings are in water',
    'the potting soil is in the shed',
    'the hydroponic lettuce is ready',
    'the greenhouse door is open',
    'the shade cloth is up',
    'the plants in the greenhouse look great',
    'I sunburned my neck',
    'the tomatoes are purple',
    'the leaves are turning yellow in fall',
]


@pytest.mark.parametrize("said", sorted(ROUTED))
def test_each_greenhouse_or_seed_starting_trouble_said_as_it_is_gets_its_answer(said):
    tool, head = ROUTED[said]
    assert _own_tool_for(SimpleNamespace(), said) == (tool, True)
    assert TOOLS[tool](said).startswith(head)


@pytest.mark.parametrize("said", NEARBY)
def test_everyday_sentences_near_a_greenhouse_or_seed_starting_trouble_are_not_routed_to_it(said):
    assert _own_tool_for(SimpleNamespace(), said) not in {(t, True) for t in TOOLS}


def test_asking_whether_the_greenhouse_is_too_hot_is_not_routed_to_the_growing_rules():
    assert _own_tool_for(SimpleNamespace(), "is the greenhouse too hot?") != ("grow_rule", True)


def test_sunburned_seedlings_get_the_plants_answer_not_a_persons():
    assert crop_growing.grow_rule(None, "the seedlings got sunburned").startswith("Seedlings sunburned")


def test_a_greenhouse_heater_answer_warns_of_carbon_monoxide():
    assert "carbon monoxide" in crop_growing.grow_rule(None, "the greenhouse heater quit")


def test_no_forty_ninth_sweep_answer_carries_a_dated_sweep_note():
    for said, (tool, _head) in ROUTED.items():
        assert "sweep, 20" not in TOOLS[tool](said)
