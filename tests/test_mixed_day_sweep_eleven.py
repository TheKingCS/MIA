"""The eleventh mixed day sweep: 30 urgent car problems said as they are, each to its own answer.

What it is: the tests for an eleventh mixed sweep (2026-12-14), in which 25 of 30 urgent car problems said as
statements went to the model ("my brake pedal went to the floor", "my gas pedal is stuck", "my tire blew out", "my
trailer is swaying") and "I hit a deer" got a person's injury steps, the driver's "I" counted as someone hurt.
What it does: checks each problem has a route and the answer recorded. New rows, the ones while driving first: brakes
gone, a stuck gas pedal, a blowout, a flat on the highway, trailer sway, the hood flying up, a car dying on the
highway, headlights or wipers out, power steering gone; then spongy brakes, a wheel shaking at speed, pulling to one
side, won't go into gear, a clutch stuck down, green fluid, a tailgate, and an animal hit. Steam from under the hood
is heard by the overheating row. The floor stays quiet for the bare "I hit a deer" and still hears anyone hurt in
it. Nearby questions keep the answers they had.
How: `_own_tool_for` picks the tool and the tool's own function is called with the question; the floor's `kinds`
is called directly; nothing touches the model.
"""

from types import SimpleNamespace

import pytest

import tools.cloud_tests as ct

ct.stub_missing()

from core.assistant_turn import _own_tool_for  # noqa: E402
from core.equipment_rules import equipment_rule  # noqa: E402
from core.first_aid_floor import kinds  # noqa: E402
from core.truck_facts import truck_rule  # noqa: E402

TOOLS = {"truck_rule": lambda _context, words: truck_rule(words), "equipment_rule": equipment_rule}

# problem -> (its tool, the start of its answer), from the probe after the fix
ROUTED = {
    'my brakes feel spongy': ('truck_rule', 'Spongy brakes are air or water '),
    'my brake pedal went to the floor': ('truck_rule', 'Brakes gone while driving: pump'),
    'my steering wheel is shaking at highway speed': ('truck_rule', 'A steering wheel shaking at hig'),
    'my truck is overheating on the highway': ('truck_rule', 'Overheating: pull over safely a'),
    'the temperature gauge is in the red': ('truck_rule', 'Overheating: pull over safely a'),
    'my oil light came on while driving': ('truck_rule', 'The oil light (the oil can) mea'),
    'my check engine light is flashing': ('equipment_rule', 'A check engine light: a flashin'),
    'I have a flat tire on the highway': ('truck_rule', 'A flat on the highway: hazards '),
    'my tire blew out': ('truck_rule', 'A blowout: hold the wheel firml'),
    'my car is pulling hard to one side': ('truck_rule', 'A car pulling to one side: chec'),
    'my wipers stopped working in the rain': ('truck_rule', 'Wipers out in the rain: slow do'),
    'my headlights went out while driving': ('truck_rule', 'Headlights out while driving: t'),
    "my truck won't go into gear": ('truck_rule', "A truck that won't go into gear"),
    'my clutch pedal is stuck to the floor': ('truck_rule', 'A clutch pedal stuck to the flo'),
    'my battery light is on': ('truck_rule', 'The battery light on while driv'),
    'my car died on the highway': ('truck_rule', 'A car that dies while driving: '),
    'my hood flew up while driving': ('truck_rule', "The hood flew up: don't slam th"),
    "there's steam coming from under the hood": ('truck_rule', 'Overheating: pull over safely a'),
    'my trailer is swaying': ('truck_rule', 'Trailer sway: ease off the gas '),
    'my gas pedal is stuck': ('truck_rule', 'A stuck gas pedal: shift into n'),
    'my power steering went out': ('truck_rule', 'Power steering gone: the wheel '),
    'my truck is sliding on ice': ('truck_rule', 'Sliding on ice: off the gas, do'),
    'my car hydroplaned': ('truck_rule', 'Hydroplaning: ease off the gas,'),
    'my car is leaking green fluid': ('truck_rule', 'Green, orange or pink fluid und'),
    "my tailgate won't close": ('truck_rule', "A tailgate that won't latch: op"),
    'I hit a deer': ('truck_rule', 'Hit an animal: pull over where '),
}

# nearby questions and the answers they had before this sweep
KEPT = [
    "how do I check my tire pressure?", "how do I bleed my brakes?", "my brakes squeal", "how do I change a flat tire?",
    "how do I hook up a trailer?", "my car won't start", "my car shakes when idling", "how do I jump start a car?",
    "how do I drive on ice?", "how do I replace wiper blades?", "my truck pulls when towing",
]
BEFORE = {
    'how do I check my tire pressure?': 'Tire pressure: the figure on t',
    'how do I bleed my brakes?': 'Bleeding brakes, the two-perso',
    'my brakes squeal': 'Squeaking brakes: a high squea',
    'how do I change a flat tire?': 'Changing a tire: on flat, firm',
    'how do I hook up a trailer?': 'Hooking up and towing a traile',
    "my car won't start": "A car that won't start, by w",  # its own row since a forty-third sweep
    'my car shakes when idling': None,
    'how do I jump start a car?': 'Jump-starting: both off, red c',
    'how do I drive on ice?': None,
    'how do I replace wiper blades?': 'Replacing wiper blades: get th',
    'my truck pulls when towing': None,
}


@pytest.mark.parametrize("said", sorted(ROUTED))
def test_each_urgent_car_problem_said_as_it_is_gets_its_own_answer(said):
    tool, head = ROUTED[said]
    assert _own_tool_for(SimpleNamespace(), said) == (tool, True)
    assert TOOLS[tool](SimpleNamespace(), said).startswith(head)


@pytest.mark.parametrize("said", KEPT)
def test_the_eleventh_sweeps_rows_leave_nearby_questions_alone(said):
    answer, head = truck_rule(said), BEFORE[said]
    assert answer is None if head is None else answer.startswith(head)


def test_the_ones_while_driving_say_what_to_do_in_the_moment():
    assert "pump the pedal" in truck_rule("my brake pedal went to the floor")
    assert "shift into neutral" in truck_rule("my gas pedal is stuck")
    assert "don't brake hard" in truck_rule("my tire blew out")
    assert "don't brake the truck hard" in truck_rule("my trailer is swaying")


@pytest.mark.parametrize("said", ["I hit a deer", "we hit a deer with the truck"])
def test_a_bare_deer_strike_is_not_a_persons_injury(said):
    assert kinds(said) == []


@pytest.mark.parametrize("said", ["I hit a deer and I'm bleeding", "we hit a deer and my son is hurt",
                                  "I hit a deer and the airbag went off and my neck hurts"])
def test_anyone_hurt_in_a_deer_strike_still_gets_the_floor(said):
    assert kinds(said) != []


def test_no_eleventh_sweep_answer_carries_a_dated_sweep_note():
    for said, (tool, _head) in ROUTED.items():
        assert "sweep, 20" not in TOOLS[tool](SimpleNamespace(), said)
