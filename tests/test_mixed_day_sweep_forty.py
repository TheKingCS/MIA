"""The fortieth mixed day sweep: 30 small engine and yard machine troubles said as they are.

What it is: the tests for a fortieth mixed sweep (2026-12-15), in which 12 of 30 small engine and yard machine
troubles said as statements ("the pull cord is stuck", "the gas is old", "the mower dies when it gets hot") went to
the model, four with an answer in core/equipment_rules.py that no route reached.
What it does: checks each routed one reaches equipment_rule and its answer (new ENGINE rows for a stuck pull cord, a small
engine running rough, dying when hot, hard to start, old gas and a dull brush cutter blade; the uncut strips and dead
tractor battery rows widened); that a car, a truck or a diesel never gets a small engine's answer;
and that nearby sentences (a car running rough, a phone dying when hot, a dull knife) aren't routed to it.
How: `_own_tool_for` picks the tool and the tool's own function is called with the words; nothing touches the model.
"""

from types import SimpleNamespace

import pytest

import tools.cloud_tests as ct

ct.stub_missing()

from core import equipment_rules  # noqa: E402
from core.assistant_turn import _own_tool_for  # noqa: E402

# trouble -> the start of equipment_rule's answer, from the probe after the fix
ROUTED = {
    'the chainsaw chain keeps coming off': 'A chainsaw chain that comes of',
    'the weed eater line keeps breaking': 'Trimmer line that keeps breaki',
    'the lawn mower is leaving strips': 'A mower leaving strips of uncu',
    'the mower is vibrating': 'A mower vibrating: stop the en',
    "the riding mower won't move": "A riding mower that won't move",
    "the tractor won't start": "A tractor that won't start, in",
    'the battery is dead on the tractor': 'A dead tractor battery: clean',
    'the log splitter is slow': "A log splitter that won't spli",
    'the pull cord is stuck': "A pull cord that won't pull: p",
    'the pull cord broke': "Replacing a small engine's pul",
    'the spark plug is black': 'Checking a spark plug: engine ',
    'the small engine is running rough': 'A small engine running rough: ',
    'the mower dies when it gets hot': "An engine that dies once it's ",
    'the small engine is hard to start': "A small engine that's hard to ",
    'the gas is old': 'Old gas: ethanol gas starts go',
    'the brush cutter blade is dull': 'A dull brush cutter blade: eng',
}

# everyday sentences near the new routes, none a small engine trouble
NEARBY = ["the engine is running rough", "my car is running rough", "the truck dies when it gets hot",
          "my car battery is dead", "the battery is dead", "my truck is hard to start", "the gas bill is high",
          "the gas stove won't light", "my phone dies when it gets hot", "the knife is dull",
          "the mower is leaving stripes", "the chain is smoking", "my legs are stuck", "the log splitter is ready"]


@pytest.mark.parametrize("said", sorted(ROUTED))
def test_each_small_engine_trouble_said_as_it_is_gets_its_answer(said):
    assert _own_tool_for(SimpleNamespace(), said) == ("equipment_rule", True)
    assert equipment_rules.equipment_rule(None, said).startswith(ROUTED[said])


@pytest.mark.parametrize("said", NEARBY)
def test_everyday_sentences_near_a_small_engine_trouble_are_not_routed_to_it(said):
    assert _own_tool_for(SimpleNamespace(), said) != ("equipment_rule", True)


@pytest.mark.parametrize("said", ["my car is running rough", "the truck is hard to start", "the truck dies when it gets hot",
                                  "my phone dies when it gets hot", "my diesel tractor is hard to start"])
def test_a_car_a_truck_a_phone_or_a_diesel_never_gets_a_small_engines_answer(said):
    answer = equipment_rules.equipment_rule(None, said) or ""
    assert not answer.startswith(("A small engine running rough", "An engine that dies once",
                                  "A small engine that's hard to start"))


def test_a_stuck_pull_cord_says_to_pull_the_plug_wire_first():
    assert "spark plug wire off first" in equipment_rules.equipment_rule(None, "the pull cord is stuck")


def test_no_fortieth_sweep_answer_carries_a_dated_sweep_note():
    for said in ROUTED:
        assert "sweep, 20" not in equipment_rules.equipment_rule(None, said)
