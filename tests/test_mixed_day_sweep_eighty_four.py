"""The eighty-fourth mixed day sweep: aquaponics and raising fish said as they are.

What it is: the tests for an eighty-fourth mixed sweep (2026-12-15), in which 28 of 30 aquaponics and fish troubles
said as statements ("the nitrites are spiking", "the bell siphon won't start", "the fish have white spots") went to
the model, several with an answer MIA already had (high ammonia, yellow plants, green tank water). "The fish are
gasping at the surface" meets the animal emergency floor and "the tank smells like rotten eggs" the gas leak floor,
both reported to Zac rather than narrowed.
What it does: checks that each has a route and its answer (AQUA rows in core/land_rules.py for nitrite, fish off
their feed, a flooding grow bed, a bell siphon that won't start or stop, ich, fin rot, dying fish, a stopped pump,
a cold tank, trout too warm, fish floating sideways, moldy feed, fry eaten, cloudy water, crayfish, stunted fish,
falling pH, worms in a bed, duckweed, a root-clogged bed and algae on rafts); that a basement sump pump, cooking
trout, a pot's foam, soil pH, an air mattress and a gas can's siphon get none of these answers; and that nearby
everyday sentences aren't routed to them.
How: `_own_tool_for` picks the tool and the tool's function is called with the words; nothing touches the model.
"""

from types import SimpleNamespace

import pytest

import tools.cloud_tests as ct

ct.stub_missing()

from core import land_rules, water_system  # noqa: E402
from core.assistant_turn import _own_tool_for  # noqa: E402

# each tool's function, called the way the turn calls it
TOOLS = {
    "land_rule": lambda said: land_rules.land_rule(None, said),
    "water_rule": lambda said: water_system.water_rule(said),
}

# sentence -> (its tool, the start of its answer), from the probe after the fix
ROUTED = {
    'the ammonia is high in the fish tank': ('land_rule', 'Ammonia is fish waste, and it '),
    'the nitrites are spiking': ('land_rule', 'Nitrite spiking: the bacteria '),
    'the tilapia stopped eating': ('land_rule', 'Fish that stopped eating: chec'),
    'the grow bed is flooding': ('land_rule', 'A grow bed flooding: the water'),
    "the bell siphon won't start": ('land_rule', "A bell siphon that won't start"),
    "the bell siphon won't stop": ('land_rule', "A bell siphon that won't stop:"),
    'the fish tank water is green': ('water_rule', 'Green water in a tank is algae'),
    'the pH keeps dropping in the aquaponics': ('land_rule', 'pH dropping in aquaponics is n'),
    'the plants are yellow in the aquaponics': ('land_rule', 'Yellow aquaponics plants: usua'),
    'the fish have white spots': ('land_rule', 'White spots like salt grains o'),
    'the catfish are dying': ('land_rule', 'Fish dying: net out the dead o'),
    'the pump in the sump tank stopped': ('land_rule', 'The aquaponics pump stopped: k'),
    'the fish tank is too cold': ('land_rule', 'A fish tank too cold: it depen'),
    'the duckweed took over': ('land_rule', 'Duckweed taking over: skim it '),
    'the worms in the grow bed died': ('land_rule', 'Worms dying in a grow bed: the'),
    'the fish have fin rot': ('land_rule', 'Fin rot: a bacterial infection'),
    'the fish are jumping out': ('land_rule', 'Fish jumping out: put a net or'),
    'the trout are too warm': ('land_rule', 'Trout too warm: they need wate'),
    'the fish are floating sideways': ('land_rule', 'A fish floating sideways: one '),
    'the fish food is moldy': ('land_rule', 'Moldy fish food goes out: mold'),
    'the fry are being eaten': ('land_rule', 'Fry being eaten: adults eat th'),
    'the media bed is clogged with roots': ('land_rule', 'A media bed clogged with roots'),
    'the raft beds have algae': ('land_rule', 'Algae in raft beds: light is r'),
    'the fish tank is cloudy': ('land_rule', 'A cloudy fish tank: white is a'),
    'the crayfish are escaping': ('land_rule', 'Crayfish escaping: they climb '),
    "the bluegill aren't growing": ('land_rule', "Fish that aren't growing: usua"),
}

# everyday sentences near the new routes, none a fish or aquaponics trouble
NEARBY = [
    'the sump pump stopped',
    'the fish fillet is too cold',
    'how do I cook trout',
    'the boiling water is foamy',
    'the soil pH keeps dropping',
    'the air mattress pump died',
    "the siphon on the gas can won't start",
    'the plants are yellow',
    "the kids aren't growing",
    'the dog stopped eating',
    "the cat won't eat",
    'the pool water is green',
    'the water is cloudy',
    'the trout are biting',
    'the fish are biting',
    'the fries are soggy',
    'the worms died',
    'the tank is empty',
]


@pytest.mark.parametrize("said", sorted(ROUTED))
def test_each_fish_or_aquaponics_trouble_said_as_it_is_gets_its_answer(said):
    tool, head = ROUTED[said]
    assert _own_tool_for(SimpleNamespace(), said) == (tool, True)
    assert TOOLS[tool](said).startswith(head)


@pytest.mark.parametrize("said", NEARBY)
def test_everyday_sentences_near_a_fish_or_aquaponics_trouble_are_not_routed_to_its_answer(said):
    assert _own_tool_for(SimpleNamespace(), said) not in {(tool, True) for tool in TOOLS}


@pytest.mark.parametrize("said", ["the sump pump stopped", "the pump in the sump stopped", "how do I cook trout hot",
                                  "the fish fillet is too cold", "the boiling water is foamy", "the soil pH keeps dropping",
                                  "the air mattress pump died", "the siphon on the gas can won't start"])
def test_a_house_sump_cooking_a_pot_soil_and_other_pumps_get_no_fish_answer(said):
    assert land_rules.land_rule(None, said) is None


@pytest.mark.parametrize("said", ["the fish are dying in the pond", "the pond fish aren't growing"])
def test_pond_fish_keep_the_ponds_own_answers(said):
    assert not land_rules.land_rule(None, said).startswith(("Fish dying:", "Fish that aren't growing"))


def test_no_eighty_fourth_sweep_answer_carries_a_dated_sweep_note():
    for said, (tool, _head) in ROUTED.items():
        assert "sweep, 20" not in TOOLS[tool](said)
