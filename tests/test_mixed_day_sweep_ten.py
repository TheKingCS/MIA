"""The tenth mixed day sweep: 30 urgent household problems said as they are, each to its own answer.

What it is: the tests for a tenth mixed sweep (2026-12-14), in which 17 of 30 urgent household problems said as
statements went to the model: a sewer backing up, a furnace that booms as it lights, a garage door's spring
snapped, a water heater's relief valve dripping, a freezer that died full of meat.
What it does: checks each problem has a route and the answer recorded. New rows: a sewer backing up, a furnace's
delayed ignition (turn it off, carbon monoxide), a dishwasher leaking, a garage door's broken spring (don't use it),
a chimney leaking, food in a freezer or fridge that died, a relief valve dripping (never cap it), an electric fence
shorting; the flicker, pilot and bat rows widened. A carbon monoxide alarm chirping and a smoke alarm with no smoke
stay the floor's: getting out is the safer mistake. Nearby questions keep the answers they had.
How: `_own_tool_for` picks the tool and the tool's own function is called with the question; the floor's `kinds`
is called directly; nothing touches the model.
"""

from types import SimpleNamespace

import pytest

import tools.cloud_tests as ct

ct.stub_missing()

from core.assistant_turn import _own_tool_for  # noqa: E402
from core.first_aid_floor import kinds  # noqa: E402
from core.house_fixes import house_fix  # noqa: E402
from core.land_rules import land_rule  # noqa: E402
from core.offgrid_rules import offgrid_rule  # noqa: E402

TOOLS = {"house_fix": house_fix, "land_rule": land_rule, "offgrid_rule": offgrid_rule}

# problem -> (its tool, the start of its answer), from the probe after the fix
ROUTED = {
    'the sewer is backing up into the tub': ('house_fix', 'Sewage backing up: stop using w'),
    'the furnace is making a booming sound when it starts': ('house_fix', 'A furnace that booms as it ligh'),
    'the dishwasher is leaking under the floor': ('house_fix', 'A dishwasher leaking: turn it o'),
    'the propane tank is frosted over': ('offgrid_rule', 'A propane tank in the cold: pro'),
    'the electric fence is shorting out': ('land_rule', 'An electric fence shorting or w'),
    'the attic has bats in it': ('house_fix', 'A bat in the house: close inter'),
    'the garage door spring snapped': ('house_fix', 'A garage door with a broken spr'),
    'the chimney is leaking water': ('house_fix', 'A chimney letting water in: loo'),
    'my power keeps flickering': ('house_fix', 'Flickering lights: one fixture '),
    'the freezer died with all our meat in it': ('house_fix', 'Food in a freezer or fridge tha'),
    'the fridge stopped cold overnight': ('house_fix', 'Food in a freezer or fridge tha'),
    'the water heater pilot light keeps going out': ('house_fix', 'If you smell gas (rotten eggs) '),
    'the pressure relief valve on the water heater is dripping': ('house_fix', "A water heater's relief valve d"),
    "there's a snake in the house": ('house_fix', 'Snakes: treat any snake you can'),
    "there's a bat in the bedroom": ('house_fix', 'A bat in the house: close inter'),
}

# nearby questions and the answers they had before this sweep (None: none before, and still none)
KEPT = [
    (house_fix, "my fridge is leaking water", "A fridge leaking water"),
    (house_fix, "my dishwasher leaves spots", "White film from a dishwasher"),
    (house_fix, "my garage door won't close", "A garage door that won't close"),
    (house_fix, "how do I relight a pilot light?", "If you smell gas"),
    (house_fix, "why do lights flicker?", "Flickering lights"),
    (land_rule, "my fence is leaning", "A loose fence post"),
    (house_fix, "the bats in the barn eat mosquitoes", None),
    (house_fix, "the freezer is full of meat", None),
]


@pytest.mark.parametrize("said", sorted(ROUTED))
def test_each_urgent_household_problem_said_as_it_is_gets_its_own_answer(said):
    tool, head = ROUTED[said]
    assert _own_tool_for(SimpleNamespace(), said) == (tool, True)
    assert TOOLS[tool](SimpleNamespace(), said).startswith(head)


@pytest.mark.parametrize("tool, said, head", KEPT)
def test_the_tenth_sweeps_rows_leave_nearby_questions_alone(tool, said, head):
    answer = tool(SimpleNamespace(), said)
    assert answer is None if head is None else answer.startswith(head)


@pytest.mark.parametrize("said", ["the carbon monoxide alarm keeps chirping", "the smoke alarm went off and there's no smoke"])
def test_an_alarm_going_off_stays_the_floors_get_out_answer(said):
    assert kinds(said) != []


def test_the_dangerous_ones_say_the_dangerous_part():
    furnace = house_fix(SimpleNamespace(), "the furnace is making a booming sound when it starts")
    assert "Turn it off" in furnace and "carbon monoxide" in furnace
    assert "Never cap or plug it" in house_fix(SimpleNamespace(), "the relief valve on the water heater is dripping")
    assert "don't use the opener" in house_fix(SimpleNamespace(), "the garage door spring snapped")


def test_no_tenth_sweep_answer_carries_a_dated_sweep_note():
    for said, (tool, _head) in ROUTED.items():
        assert "sweep, 20" not in TOOLS[tool](SimpleNamespace(), said)
