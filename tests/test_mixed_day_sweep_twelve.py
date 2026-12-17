"""The twelfth mixed day sweep: 30 urgent machinery problems said as they are, each to its own answer.

What it is: the tests for a twelfth mixed sweep (2026-12-14), in which 20 of 30 urgent machinery problems said as
statements went to the model ("my tractor is leaning on the hill", "the baler keeps jamming", "the PTO shaft is
wobbling", "the grinder wheel is cracked"), a post hole digger stuck in the ground was told what one is, and a
tractor stuck in the mud was only reachable by a car's getting-unstuck steps.
What it does: checks each problem has a route and the answer recorded. New rows lead with what keeps people safe: a
tractor on a slope (never turn uphill), a stuck tractor (never chain to the axle: it flips backward), any jam (PTO
and engine off, key out), a PTO shaft wobbling, an auger stuck, a cracked grinding wheel, table saw kickback; then
hydraulics, a chainsaw stalling, pinched, or smoking, a mower vibrating, a tractor's flat tire, weak brakes, no
reverse, an air compressor, and a truck's four-wheel drive. Nearby questions keep the answers they had.
How: `_own_tool_for` picks the tool and the tool's own function is called with the question; nothing touches the
model.
"""

from types import SimpleNamespace

import pytest

import tools.cloud_tests as ct

ct.stub_missing()

from core.assistant_turn import _own_tool_for  # noqa: E402
from core.equipment_rules import equipment_rule  # noqa: E402
from core.truck_facts import truck_rule  # noqa: E402

TOOLS = {"truck_rule": lambda _context, words: truck_rule(words), "equipment_rule": equipment_rule}

# problem -> (its tool, the start of its answer), from the probe after the fix
ROUTED = {
    "the tractor's hydraulics stopped working": ('equipment_rule', 'Tractor hydraulics stopped: low'),
    'my chainsaw keeps stalling': ('equipment_rule', 'A chainsaw that keeps stalling:'),
    'my chainsaw is stuck in the log': ('equipment_rule', 'A chainsaw stuck in the log: st'),
    'the tractor is stuck in the mud': ('equipment_rule', "A tractor stuck: don't chain an"),
    'my tractor is leaning on the hill': ('equipment_rule', 'A tractor leaning on a slope: d'),
    'the PTO shaft is wobbling': ('equipment_rule', 'A PTO shaft wobbling or whippin'),
    'the log splitter is leaking hydraulic fluid': ('equipment_rule', 'A hydraulic leak: never feel fo'),
    'the baler keeps jamming': ('equipment_rule', 'Before clearing any jam: PTO of'),
    'my mower deck is vibrating': ('equipment_rule', 'A mower vibrating: stop the eng'),
    'the tractor tire is flat': ('equipment_rule', 'A flat tractor tire: rear tires'),
    "my air compressor won't build pressure": ('equipment_rule', "An air compressor that won't bu"),
    'the grinder wheel is cracked': ('equipment_rule', 'A cracked or chipped grinding w'),
    'the table saw is kicking back': ('equipment_rule', 'A table saw kicking back: stop '),
    'the tractor brakes are weak': ('equipment_rule', 'Tractor brakes weak: on the roa'),
    "my truck's 4 wheel drive won't engage": ('truck_rule', "Four-wheel drive that won't eng"),
    'the skid steer is leaking oil': ('truck_rule', 'An oil leak: put cardboard unde'),
    'my chainsaw smokes': ('equipment_rule', 'A chainsaw smoking: from the ba'),
    'the fuel line on the mower is cracked': ('equipment_rule', "Replacing a small engine's fuel"),
    'the post hole digger is stuck in the ground': ('equipment_rule', 'An auger stuck in the ground: P'),
    "the tractor won't go in reverse": ('equipment_rule', "A tractor that won't go in reve"),
    "my snowblower won't throw snow": ('equipment_rule', 'A snowblower not throwing snow:'),
}

# nearby questions and the answers they had before this sweep (None: none before, and still none)
BEFORE = {
    'my tractor shakes at idle': None,
    'my tractor is stuck in gear': None,
    'how do I sharpen mower blades?': 'Sharpening a mower blade: pull',
    'how do I adjust a chainsaw chain?': None,
    "my chainsaw won't start": None,
    'how do I use a post hole digger?': 'A post hole digger is a PTO-dr',
    'how do I check tractor hydraulic fluid?': "Checking a tractor's hydraulic",
    "my mower won't start": None,
    'my mower is smoking': 'A mower smoking, by the color:',
    'how do I change tractor tires?': 'A tractor tire: rear tires are',
    'how do I grease a pto shaft?': None,
    'my splitter is slow': None,
    'how do I maintain an air compressor?': None,
    'how do I use a grinder safely?': None,
    'my bandsaw blade keeps breaking': None,
    "my tractor won't start": "A tractor that won't start, in",
    'how do I drive a tractor on a hill?': None,
    "my baler won't tie": 'A baler missing knots: twine f',  # answered since the sixty-first sweep (2026-12-15)
    'my auger is dull': None,
    'my chainsaw cuts crooked': 'A dull chainsaw chain: it make',  # a dull or unevenly filed chain, since sweep 126
}


@pytest.mark.parametrize("said", sorted(ROUTED))
def test_each_urgent_machinery_problem_said_as_it_is_gets_its_own_answer(said):
    tool, head = ROUTED[said]
    assert _own_tool_for(SimpleNamespace(), said) == (tool, True)
    assert TOOLS[tool](SimpleNamespace(), said).startswith(head)


@pytest.mark.parametrize("said", sorted(BEFORE))
def test_the_twelfth_sweeps_rows_leave_nearby_questions_alone(said):
    answer, head = equipment_rule(SimpleNamespace(), said), BEFORE[said]
    assert answer is None if head is None else answer.startswith(head)


def test_the_ones_that_hurt_people_say_the_safe_way_first():
    said = lambda words: equipment_rule(SimpleNamespace(), words)  # noqa: E731
    assert "don't turn uphill" in said("my tractor is leaning on the hill")
    assert "don't chain anything to the rear axle" in said("the tractor is stuck in the mud")
    assert said("the baler keeps jamming").startswith("Before clearing any jam: PTO off, engine off")
    assert "don't run it again" in said("the grinder wheel is cracked")


def test_no_twelfth_sweep_answer_carries_a_dated_sweep_note():
    for said, (tool, _head) in ROUTED.items():
        assert "sweep, 20" not in TOOLS[tool](SimpleNamespace(), said)
