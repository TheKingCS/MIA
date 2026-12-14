"""The twenty-first mixed day sweep: 30 off-grid troubles said as they are, each to its answer.

What it is: the tests for a twenty-first mixed sweep (2026-12-14), in which 19 of 30 troubles with wood heat, solar
power, water and storage said as statements ("the firewood won't catch", "the inverter keeps shutting off", "the
canned goods froze") went to the model, five of them with an answer in core/offgrid_rules.py or core/woods_rules.py
that only a question reached.
What it does: checks each has a route and its answer: new offgrid rows (firewood that won't catch, a cold house with
the stove going, an inverter shutting off, snow on the panels, a charge controller's
error, a clogged filter, apples rotting in storage, a smokehouse too hot, sticky dehydrated food, canned goods that
froze, a noisy wind turbine, a splitter that won't split, a smelly outhouse, termites in the woodpile), the solar batteries row widened to "dying fast"; that a phone's
or truck's battery dying isn't the solar answer; and that "the power is out" stays the model's, which starts the
outage clock with its own tool (core/outage_actions.py).
How: `_own_tool_for` picks the tool and the tool's own function is called with the words; nothing touches the model.
"""

from types import SimpleNamespace

import pytest

import tools.cloud_tests as ct

ct.stub_missing()

from core import offgrid_rules, woods_rules  # noqa: E402
from core.assistant_turn import _own_tool_for  # noqa: E402

TOOLS = {"offgrid_rule": lambda w: offgrid_rules.offgrid_rule(None, w),
         "woods_rule": lambda w: woods_rules.woods_rule(None, w)}

# trouble -> (its tool, the start of its answer), from the probe after the fix
ROUTED = {
    "the firewood won't catch": ('offgrid_rule', "Firewood that won't catch: it'"),
    'the wood is hissing in the stove': ('woods_rule', 'Wood too wet to burn well: it '),
    'the house is cold even with the stove going': ('offgrid_rule', 'A cold house with the stove go'),
    'the woodpile has termites': ('offgrid_rule', 'Termites in the woodpile: burn'),
    "the splitter won't split this round": ('offgrid_rule', "A splitter that won't split a "),
    'the solar batteries are dying fast': ('offgrid_rule', 'Solar batteries flat by morning'),
    'the inverter keeps shutting off': ('offgrid_rule', 'An inverter that keeps shuttin'),
    'the solar panels are covered in snow': ('offgrid_rule', 'Snow on the solar panels: tilt'),
    'the generator is surging': ('offgrid_rule', 'A generator surging is most of'),
    'the charge controller shows an error': ('offgrid_rule', 'A charge controller error: its'),
    'the propane tank is frozen': ('offgrid_rule', 'A propane tank in the cold: pr'),
    'the outhouse smells': ('offgrid_rule', 'A smelly outhouse or compostin'),
    'the water filter is clogged': ('offgrid_rule', 'A clogged water filter: a cart'),
    'the cistern water is green': ('offgrid_rule', 'Water turning green means ligh'),
    'the apples are rotting in storage': ('offgrid_rule', 'Apples rotting in storage: one'),
    'the smokehouse is too hot': ('offgrid_rule', 'A smokehouse too hot: cold smo'),
    'the dehydrator food is still sticky': ('offgrid_rule', 'Dehydrated food still sticky: '),
    'the canned goods froze': ('offgrid_rule', 'Canned goods that froze: check'),
    'the wind turbine is noisy': ('offgrid_rule', 'A noisy wind turbine: a whine '),
    "the battery bank won't hold a charge": ('offgrid_rule', 'Batteries not holding a charge'),
}

# everyday sentences near the new rows, none a trouble
NEARBY = ["the firewood is stacked", "the fire is going well", "the house is warm", "the splitter is in the shed",
          "the solar panels are clean", "the generator is full of gas", "the apples are in storage",
          "the dehydrator is running", "the canned goods are in the cellar", "the wind is strong today"]


@pytest.mark.parametrize("said", sorted(ROUTED))
def test_each_off_grid_trouble_said_as_it_is_gets_its_answer(said):
    tool, head = ROUTED[said]
    assert _own_tool_for(SimpleNamespace(), said) == (tool, True)
    assert TOOLS[tool](said).startswith(head)


@pytest.mark.parametrize("said", NEARBY)
def test_everyday_off_grid_sentences_are_not_troubles(said):
    assert _own_tool_for(SimpleNamespace(), said) not in {(t, True) for t in TOOLS}


@pytest.mark.parametrize("said", ["my phone battery is dying fast", "my truck battery is dying fast"])
def test_a_phone_or_truck_battery_is_not_the_solar_answer(said):
    assert not (offgrid_rules.offgrid_rule(None, said) or "").startswith("Solar batteries")


def test_the_power_going_out_stays_the_models_for_its_outage_clock():
    assert _own_tool_for(SimpleNamespace(), "the power is out") is None


def test_no_twenty_first_sweep_answer_carries_a_dated_sweep_note():
    for said, (tool, _head) in ROUTED.items():
        assert "sweep, 20" not in TOOLS[tool](said)
