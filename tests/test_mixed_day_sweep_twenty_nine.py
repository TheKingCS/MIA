"""The twenty-ninth mixed day sweep: 30 water-system troubles said as they are, each to its answer.

What it is: the tests for a twenty-ninth mixed sweep (2026-12-14), in which 21 of 30 well, pump and water troubles
said as statements ("the pressure tank is waterlogged", "the well went dry", "the water bill is high") went to the
model, nine of them with an answer in core/water_system.py that no route reached.
What it does: checks each has a route and its answer: new WELL_THREE rows (sand in the water, a salty taste, a well
gone dry, a pump running with no water, sputtering air, a metallic taste, a high water bill, a frozen hose bib, green
water in a tank, a softener not working, a low cistern), hard water widened in core/offgrid_rules.py, the sump pump
routed to house_fixes; and that everyday water sentences aren't routed.
How: `_own_tool_for` picks the tool and the tool's own function is called with the words; nothing touches the model.
"""

from types import SimpleNamespace

import pytest

import tools.cloud_tests as ct

ct.stub_missing()

from core import fix_rules, house_fixes, offgrid_rules, water_system  # noqa: E402
from core.assistant_turn import _own_tool_for  # noqa: E402

TOOLS = {"water_rule": water_system.water_rule, "offgrid_rule": lambda w: offgrid_rules.offgrid_rule(None, w),
         "house_fix": lambda w: house_fixes.house_fix(None, w), "fix_rule": lambda w: fix_rules.fix_rule(None, w)}

# trouble -> (its tool, the start of its answer), from the probe after the fix
ROUTED = {
    'the well pump keeps cycling': ('house_fix', "A well pump that won't stop or"),
    'the water pressure is low': ('house_fix', 'Low water pressure: one fixtur'),
    'the well water is cloudy': ('water_rule', 'Cloudy water: fill a clear gla'),
    'the water smells like rotten eggs': ('fix_rule', 'Water that smells of rotten eg'),
    'the pressure tank is waterlogged': ('water_rule', 'A waterlogged pressure tank (t'),
    "the well pump won't turn off": ('house_fix', "A well pump that won't stop or"),
    'the water is orange': ('water_rule', 'Orange or rust-colored water f'),
    'the water heater is making noise': ('house_fix', 'A water heater that pops or ru'),
    "there's sand in the water": ('water_rule', 'Sand in the water: a well pull'),
    'the water tastes salty': ('water_rule', 'Salty water: a softener using '),
    'the frost-free hydrant is leaking': ('water_rule', 'A frost-free hydrant keeps its'),
    "the water softener isn't working": ('water_rule', 'A water softener not working: '),
    'the water is coming out brown': ('water_rule', 'Orange or rust-colored water f'),
    'the well went dry': ('water_rule', 'A well gone dry: turn the pump'),
    'the pump runs but no water': ('water_rule', 'A pump that runs but gives no '),
    'the faucet sputters air': ('water_rule', 'Water sputtering air: after wo'),
    'the water has a metallic taste': ('water_rule', 'A metallic taste in water: iro'),
    'the rain barrel smells': ('water_rule', 'Keeping rain barrel water fres'),
    'the cistern is low': ('water_rule', 'A low cistern: cut back on use'),
    'the spring box is muddy': ('water_rule', 'A muddy spring box means surf'),  # its own answer from a hundred-and-fifth sweep
    'the water bill is high': ('water_rule', 'A high water bill: a leak most'),
    'the shower has no hot water': ('house_fix', 'No hot water: electric, check '),
    'the pressure switch is clicking': ('water_rule', 'Most well pressure switches ar'),
    'the water filter is brown already': ('water_rule', 'Orange or rust-colored water f'),
    'the hose bib is frozen': ('water_rule', 'A frozen hose bib: unhook the '),
    'the toilet runs constantly': ('house_fix', 'A running toilet is almost alw'),
    'the water is green in the tank': ('water_rule', 'Green water in a tank is algae'),
    "the sump pump won't stop running": ('house_fix', 'A sump pump that keeps running'),
    'the water is hard': ('offgrid_rule', 'Hard water (calcium and magnes'),
}

# everyday sentences near the new routes, none a water trouble
NEARBY = ["the water is cold", "the well is 200 feet deep", "the pump is new", "the water tastes great",
          "the rain barrel is full", "the cistern is full", "the water bill came", "the hose is frozen to the ground",
          "the water is clear", "the tank is in the basement", "the filter is new", "the spring is flowing well"]


@pytest.mark.parametrize("said", sorted(ROUTED))
def test_each_water_trouble_said_as_it_is_gets_its_answer(said):
    tool, head = ROUTED[said]
    assert _own_tool_for(SimpleNamespace(), said) == (tool, True)
    assert TOOLS[tool](said).startswith(head)


@pytest.mark.parametrize("said", NEARBY)
def test_everyday_sentences_near_a_water_trouble_are_not_routed_to_it(said):
    assert _own_tool_for(SimpleNamespace(), said) not in {(t, True) for t in TOOLS}


def test_no_twenty_ninth_sweep_answer_carries_a_dated_sweep_note():
    for said, (tool, _head) in ROUTED.items():
        assert "sweep, 20" not in TOOLS[tool](said)
