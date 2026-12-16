"""The ninety-eighth mixed day sweep: the tractor said as it is.

What it is: the tests for a ninety-eighth mixed sweep (2026-12-16), in which 21 of 30 tractor troubles said as
statements ("the pto won't engage", "the glow plugs are bad", "the tractor shuts off when I let go of the seat") went
to the model, several with an answer MIA already had (smoke, loader drift, gelled diesel, a hydraulic leak). A bare
"the clutch is slipping" could be a car, so only the tractor's clutch is routed.
What it does: checks that each has a route and its answer (TRACTORS rows in core/equipment_rules.py for slow
hydraulics, the PTO, gears, the clutch, water in fuel, glow plugs, power loss, a bouncing tiller, spinning tires,
steering, the fuel filter, the seat switch, the bucket, surging and a clicking starter); that a car's starter, a
truck's fuel filter and a starter pistol get none of the tractor answers; and that nearby everyday sentences aren't
routed to them.
How: `_own_tool_for` picks the tool and the tool's function is called with the words; nothing touches the model.
"""

from types import SimpleNamespace

import pytest

import tools.cloud_tests as ct

ct.stub_missing()

from core import equipment_rules  # noqa: E402
from core.assistant_turn import _own_tool_for  # noqa: E402

# each tool's function, called the way the turn calls it
TOOLS = {
    "equipment_rule": lambda said: equipment_rules.equipment_rule(None, said),
}

# sentence -> (its tool, the start of its answer), from the probe after the fix
ROUTED = {
    "the tractor won't start": ('equipment_rule', "A tractor that won't start, in"),
    'the tractor is blowing white smoke': ('equipment_rule', 'White smoke (from a gas engine'),
    'the tractor is blowing black smoke': ('equipment_rule', 'Engine smoke by its color: bla'),
    'the tractor loader is drifting down': ('equipment_rule', 'A loader bucket leaking down: '),
    'the hydraulics are slow': ('equipment_rule', 'Slow or jerky tractor hydrauli'),
    'the hydraulic hose burst': ('equipment_rule', 'A hydraulic leak: never feel f'),
    "the pto won't engage": ('equipment_rule', "A PTO that won't engage: the s"),
    "the tractor won't go into gear": ('equipment_rule', "A tractor that won't go into g"),
    'the tractor clutch is slipping': ('equipment_rule', 'A slipping clutch (the engine '),
    'the tractor tire is flat': ('equipment_rule', 'A flat tractor tire: rear tire'),
    'the tractor has water in the fuel': ('equipment_rule', 'Water in the fuel: drain the w'),
    'the diesel gelled': ('equipment_rule', 'Keeping diesel from gelling: i'),
    'the glow plugs are bad': ('equipment_rule', "Glow plugs: a diesel that's ha"),
    'the tractor is losing power': ('equipment_rule', 'A tractor losing power: fuel f'),
    'the front end loader is jerky': ('equipment_rule', 'Slow or jerky tractor hydrauli'),
    "the three point hitch won't lift": ('equipment_rule', "A three-point hitch that won't"),
    'the brush hog is vibrating': ('equipment_rule', 'A brush hog vibrating: stop, P'),
    'the tiller is bouncing': ('equipment_rule', 'A tiller bouncing or jumping f'),
    'the box blade is digging in': ('equipment_rule', 'A box blade digging in: adjust'),
    'the tractor is leaking hydraulic fluid': ('equipment_rule', 'A hydraulic leak: never feel f'),
    'the tractor tires are spinning': ('equipment_rule', 'Tractor tires spinning: add we'),
    'the tractor is hard to steer': ('equipment_rule', 'A tractor hard to steer: check'),
    'the tractor fuel filter is clogged': ('equipment_rule', 'A clogged tractor fuel filter:'),
    'the tractor shuts off when I let go of the seat': ('equipment_rule', 'A tractor shutting off when yo'),
    "the bucket won't curl": ('equipment_rule', "A loader bucket that won't cur"),
    'the tractor is surging': ('equipment_rule', 'A surging tractor engine: fuel'),
    'the tractor starter is clicking': ('equipment_rule', 'A tractor starter that only cl'),
}

# everyday sentences near the new routes, none a tractor trouble
NEARBY = [
    'the clutch is slipping on my truck',
    'the kids are bouncing on the bed',
    'the ball is bouncing',
    'the check is bouncing',
    'my tires are spinning in the snow',
    'the wheels are spinning on the ice',
    'the car is hard to steer',
    'my car is losing power',
    'the wifi is losing power',
    'the power is surging',
    'the crowd is surging',
    'the starter pistol clicked',
    'the car starter is clicking',
    'the bucket is full',
    'the bucket of water is leaking',
    'the seat belt is stuck',
    'the conversation is jerky',
    'the video is jerky',
    'the hydrangeas are slow to bloom',
    'the water in the fuel can is fine',
    'the plugs are loose',
    'the spark plugs are bad',
    'the pto is in the barn',
    'the fuel filter on my truck is clogged',
    "the diesel truck won't start",
    'the baby is hard to steer in the stroller',
    "the kids won't go into the house",
    'the fish are losing color',
    'the tiller is in the shed',
]


@pytest.mark.parametrize("said", sorted(ROUTED))
def test_each_squash_or_melon_trouble_said_as_it_is_gets_its_answer(said):
    tool, head = ROUTED[said]
    assert _own_tool_for(SimpleNamespace(), said) == (tool, True)
    assert TOOLS[tool](said).startswith(head)


@pytest.mark.parametrize("said", NEARBY)
def test_everyday_sentences_near_a_squash_or_melon_trouble_are_not_routed_to_its_answer(said):
    assert _own_tool_for(SimpleNamespace(), said) not in {(tool, True) for tool in TOOLS}


@pytest.mark.parametrize("said", ["the car starter is clicking", "the starter pistol clicked",
                                  "the fuel filter on my truck is clogged", "the water in the fuel can is fine",
                                  "the clutch is slipping on my truck"])
def test_cars_trucks_and_a_starter_pistol_get_no_tractor_answer(said):
    answer = equipment_rules.equipment_rule(None, said) or ""
    assert not answer.startswith(("A tractor starter", "A clogged tractor", "Water in the fuel", "A slipping clutch"))


def test_no_ninety_eighth_sweep_answer_carries_a_dated_sweep_note():
    for said, (tool, _head) in ROUTED.items():
        assert "sweep, 20" not in TOOLS[tool](said)
