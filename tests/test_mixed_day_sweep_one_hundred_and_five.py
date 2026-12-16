"""The hundred-and-fifth mixed day sweep: the well, the pump and the water said as they are.

What it is: the tests for a hundred-and-fifth mixed sweep (2026-12-16), in which 11 of 30 troubles with the well, the
pump and the house water said as statements ("the well water has sand in it", "the well test came back positive for
coliform", "the hand pump lost its prime") went to the model, five with an answer MIA already had (sand, air spitting from
the faucets, orange stains, a frozen spigot, a jet pump that lost prime); a muddy spring box got the building answer.
What it does: checks that each has a route and its answer (WELL_THREE rows in core/water_system.py, and the
air-in-the-lines row widened to take spurting); that a medical test, a cracked phone screen and spurting blood get none
of the new answers; and that nearby everyday sentences aren't routed to them.
How: `_own_tool_for` picks the tool and the tool's function is called with the words; nothing touches the model.
"""

from types import SimpleNamespace

import pytest

import tools.cloud_tests as ct

ct.stub_missing()

from core import water_system  # noqa: E402
from core.assistant_turn import _own_tool_for  # noqa: E402

# each tool's function, called the way the turn calls it
TOOLS = {
    "water_rule": water_system.water_rule,
}

# sentence -> (its tool, the start of its answer), from the probe after the fix
ROUTED = {
    'the pressure tank is waterlogged': ('water_rule', 'A waterlogged pressure tank (t'),
    'the well water is orange': ('water_rule', 'Orange or rust-colored water f'),
    'the well water has sand in it': ('water_rule', 'Sand in the water: a well pull'),
    'the well ran dry': ('water_rule', 'A well gone dry: turn the pump'),
    'the water has a metallic taste': ('water_rule', 'A metallic taste in water: iro'),
    'the pressure switch is clicking': ('water_rule', 'Most well pressure switches ar'),
    "the water softener isn't working": ('water_rule', 'A water softener not working: '),
    'the water is spurting from the faucet': ('water_rule', 'Water sputtering air: after wo'),
    'the faucets are spitting air': ('water_rule', 'Water sputtering air: after wo'),
    'the water bill is high': ('water_rule', 'A high water bill: a leak most'),
    'the cistern smells': ('water_rule', 'A smelly cistern: leaves and d'),
    'the spring box is muddy': ('water_rule', 'A muddy spring box means surfa'),
    'the hand pump lost its prime': ('water_rule', 'A hand pump that lost its prim'),
    'the well cap is cracked': ('water_rule', 'A cracked well cap lets in ins'),
    'the well test came back positive for coliform': ('water_rule', 'A well test positive for colif'),
    'the water stains the toilet orange': ('water_rule', 'Orange or rust-colored water f'),
    'the water is leaving white scale': ('water_rule', 'White scale is hard water: cal'),
    'the outdoor spigot froze': ('water_rule', 'A frozen hose bib: unhook the '),
    'the jet pump lost prime': ('water_rule', 'A pump that runs but gives no '),
}

# everyday sentences near the new routes, none a well or water trouble
NEARBY = [
    'the kids have sand in their shoes',
    "there's sand in the car",
    'the sandbox has sand in it',
    'the beach water was cold',
    'the toilet tank smells',
    'the gas cap is cracked',
    'the phone screen is cracked',
    'the covid test came back positive',
    'the strep test came back positive',
    "the dog's poop test showed worms",
    'the teeth have white spots',
    'the soap scum is white',
    'the box is muddy',
    'the dog is muddy',
    'the bike pump lost its seal',
    'the sprinkler is spurting',
    'the dog bowl water froze',
    'the pump at the gas station is broken',
    'the kettle is whistling',
    'the cat litter box smells',
]


@pytest.mark.parametrize("said", sorted(ROUTED))
def test_each_well_or_water_trouble_said_as_it_is_gets_its_answer(said):
    tool, head = ROUTED[said]
    assert _own_tool_for(SimpleNamespace(), said) == (tool, True)
    assert TOOLS[tool](said).startswith(head)


@pytest.mark.parametrize("said", NEARBY)
def test_everyday_sentences_near_a_well_or_water_trouble_are_not_routed_to_its_answer(said):
    assert _own_tool_for(SimpleNamespace(), said) not in {(tool, True) for tool in TOOLS}


@pytest.mark.parametrize("said", ["the strep test came back positive", "the phone screen is cracked",
                                  "the blood is spurting", "the kids have sand in their shoes", "the cat litter box smells"])
def test_medical_tests_phones_and_blood_get_no_new_water_answer(said):
    assert water_system.water_rule(said) is None


def test_a_positive_coliform_test_says_to_drink_boiled_or_bottled_water_first():
    assert "boiled" in water_system.water_rule("the well test came back positive for coliform")


def test_no_hundred_and_fifth_sweep_answer_carries_a_dated_sweep_note():
    for said, (tool, _head) in ROUTED.items():
        assert "sweep, 20" not in TOOLS[tool](said)
