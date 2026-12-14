"""The ninth mixed day sweep: 30 household problems said as they are, each to its own answer, and a gas smell heard.

What it is: the tests for a ninth mixed sweep (2026-12-14), in which 23 of 30 household problems said as statements
went to the model, a slow dryer and an uneven oven got answers for other troubles, and "my propane smells" reached
nothing at all.
What it does: checks each problem has a route and the answer recorded. New rows: a dryer slow to dry (the vent, a
fire risk), an oven's hot spots, a musty house, a slippery deck that isn't icy, an outdoor light that won't go off,
a hot attic, a stain on the ceiling, a sump pump that keeps running, a sliding door stuck, a gate that won't close,
potholes; a fence leaning heard by the loose post's row. The emergency floor now hears the gas said to smell, the
thing first ("my propane smells", "the gas stove smells"), a gas meter or regulator hissing, and a pump, a cord or a
power strip smoking or melting, and still stays quiet for propane's price, a gas station and asking about a melted
outlet. A swelling phone battery gets its own answer. Nearby questions keep the answers they had.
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
from core.truck_facts import truck_rule  # noqa: E402
from core.water_system import water_rule  # noqa: E402

TOOLS = {"house_fix": house_fix, "land_rule": land_rule, "offgrid_rule": offgrid_rule,
         "truck_rule": lambda _context, words: truck_rule(words), "water_rule": lambda _context, words: water_rule(words)}

# problem -> (its tool, the start of its answer), from the probe after the fix
ROUTED = {
    'my house smells musty': ('house_fix', 'A musty-smelling house is damp '),
    'my fridge is leaking water': ('house_fix', 'A fridge leaking water: inside '),
    'my dryer takes forever to dry': ('house_fix', 'A dryer slow to dry is nearly a'),
    'my washing machine smells': ('house_fix', 'A smelly washer (front-loaders '),
    'my dishwasher leaves spots': ('house_fix', 'White film from a dishwasher: u'),
    "my oven doesn't heat evenly": ('house_fix', 'An oven that bakes unevenly: pu'),
    'my smoke alarm keeps chirping': ('house_fix', 'A smoke alarm chirping every mi'),
    'my lights flicker': ('house_fix', 'Flickering lights: one fixture '),
    'my floor squeaks': ('house_fix', 'A squeaky floor: from below, if'),
    'my ceiling has a water stain': ('house_fix', 'A water stain on the ceiling me'),
    'my paint is peeling': ('house_fix', 'Fixing peeling paint: moisture '),
    'my deck is slippery': ('house_fix', "A deck slippery when it isn't i"),
    'my driveway has potholes': ('land_rule', 'Potholes in a gravel drive: fil'),
    'my generator surges': ('offgrid_rule', 'A generator surging is most oft'),
    'my sump pump keeps running': ('house_fix', 'A sump pump that keeps running:'),
    'my well water is cloudy': ('water_rule', 'Cloudy water: fill a clear glas'),
    'my hose bib is leaking': ('water_rule', 'A leaking outdoor faucet: from '),
    "my porch light won't turn off": ('house_fix', "An outdoor light that won't tur"),
    'my attic is too hot': ('house_fix', 'A hot attic: in summer it can r'),
    'my mailbox post is leaning': ('land_rule', 'A loose fence post: dig around '),
    "my gate won't close": ('land_rule', "A gate that won't close or latc"),
    'my fence is leaning': ('land_rule', 'A loose fence post: dig around '),
    'my barn door is stuck': ('house_fix', 'A sliding barn door stuck: look'),
    "my trailer lights don't work": ('truck_rule', 'Wiring trailer lights (a 4-pin '),
}

# nearby questions and the answers they had before this sweep (None: none before, and still none)
KEPT = [
    (house_fix, "how do I clean my dryer vent?", "Cleaning a dryer vent"),
    (house_fix, "my dryer won't heat", "A dryer that won't start or won't heat"),
    (house_fix, "my oven won't heat", "An oven not heating"),
    (house_fix, "my basement smells musty", "A musty basement"),
    (house_fix, "my washing machine smells musty", "A smelly washer"),
    (house_fix, "my towels smell musty", "Smelly towels"),
    (house_fix, "how do I keep ice off my steps?", "Keeping ice off the steps"),
    (house_fix, "my deck is icy and slippery", None),
    (house_fix, "how do I check my sump pump?", "Checking a sump pump"),
    (land_rule, "how do I fix a loose fence post?", "A loose fence post"),
]

# the gas said to smell, the thing first: each is the floor's gas emergency now
GAS_SMELLED = ["my propane smells", "my propane tank smells", "the gas stove smells", "our gas line stinks",
               "my gas grill smells", "the propane heater smells"]
# and what isn't a leak stays quiet
NOT_A_LEAK = ["how much is propane?", "the gas station smells weird", "how do I fill my propane tank?",
              "the gas meter reading is high"]
# a gas meter or regulator hissing, and a pump, a cord or a power strip smoking or melting: the floor's now
HEARD_NOW = [("my natural gas meter is hissing", "gas"), ("the propane regulator is leaking", "gas"),
             ("the well pump is smoking", "fire"), ("the sump pump is smoking", "fire"),
             ("the extension cord is melting", "fire"), ("the power strip is smoking", "fire")]
# while asking about one, or its price, stays quiet
QUIET_STILL = ["how do I fix a melted outlet?", "how much does a well pump cost?", "my extension cord is too short",
               "I'm a big fan of smoking meat"]


@pytest.mark.parametrize("said", sorted(ROUTED))
def test_each_household_problem_said_as_it_is_gets_its_own_answer(said):
    tool, head = ROUTED[said]
    assert _own_tool_for(SimpleNamespace(), said) == (tool, True)
    assert TOOLS[tool](SimpleNamespace(), said).startswith(head)


@pytest.mark.parametrize("tool, said, head", KEPT)
def test_the_ninth_sweeps_rows_leave_nearby_questions_alone(tool, said, head):
    answer = tool(SimpleNamespace(), said)
    assert answer is None if head is None else answer.startswith(head)


@pytest.mark.parametrize("said", GAS_SMELLED)
def test_the_gas_said_to_smell_is_the_floors_gas_emergency(said):
    assert "gas" in [kind[0] if isinstance(kind, tuple) else kind for kind in kinds(said)]


@pytest.mark.parametrize("said", NOT_A_LEAK)
def test_propane_with_no_smell_or_leak_stays_quiet(said):
    assert "gas" not in [kind[0] if isinstance(kind, tuple) else kind for kind in kinds(said)]


@pytest.mark.parametrize("said, kind", HEARD_NOW)
def test_a_gas_meter_hissing_or_a_pump_or_cord_smoking_is_heard_by_the_floor(said, kind):
    assert kind in [found[0] if isinstance(found, tuple) else found for found in kinds(said)]


@pytest.mark.parametrize("said", QUIET_STILL)
def test_asking_about_a_melted_outlet_or_a_pump_stays_off_the_floor(said):
    assert kinds(said) == []


def test_a_swelling_phone_battery_gets_the_stop_and_set_it_aside_answer():
    assert _own_tool_for(SimpleNamespace(), "my phone battery is swelling") == ("house_fix", True)
    answer = house_fix(SimpleNamespace(), "my phone battery is swelling")
    assert answer.startswith("A swelling lithium battery can catch fire") and "never the trash" in answer


def test_no_ninth_sweep_answer_carries_a_dated_sweep_note():
    for said, (tool, _head) in ROUTED.items():
        assert "sweep, 20" not in TOOLS[tool](SimpleNamespace(), said)
