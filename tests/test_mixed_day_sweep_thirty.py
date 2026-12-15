"""The thirtieth mixed day sweep: 30 heating, cooling and electrical troubles said as they are, each to its answer.

What it is: the tests for a thirtieth mixed sweep (2026-12-14), in which 18 of 30 house troubles said as statements
("the thermostat is blank", "the AC is leaking water inside", "the doorbell doesn't work") went to the model, and two
("the light bulb keeps burning out", "the furnace smells like burning dust") got the fire floor's "get out now".
What it does: checks each has a route and its answer in core/house_fixes.py (new HEATING rows: a blank thermostat, a
heat pump blowing cool air, an AC leaking or noisy, a clicking baseboard heater, a wobbling fan, weak vents, a hot
upstairs, a banging boiler, a dry house, a space heater shutting off, an attic fan, a dehumidifier, a bulb burning
out, a doorbell); that the fire floor lets only those two sayings go, so smoke beside them, a plain burning smell,
burning plastic or a house burning stay a fire; and that everyday heating sentences aren't routed.
How: `_own_tool_for` picks the tool and house_fix is called with the words; `first_aid_floor.detect` for the floor;
nothing touches the model.
"""

from types import SimpleNamespace

import pytest

import tools.cloud_tests as ct

ct.stub_missing()

from core import first_aid_floor, house_fixes  # noqa: E402
from core.assistant_turn import _own_tool_for  # noqa: E402

# trouble -> (its tool, the start of its answer), from the probe after the fix
ROUTED = {
    "the furnace won't turn on": ('house_fix', "A furnace that won't come on, "),
    'the AC is freezing up': ('house_fix', 'An AC freezing up: turn the co'),
    'the thermostat is blank': ('house_fix', 'A blank thermostat: first its '),
    'the heat pump is blowing cold air': ('house_fix', 'A heat pump blowing cool air: '),
    'the breaker keeps tripping': ('house_fix', 'A breaker that keeps tripping '),
    "the outlet doesn't work": ('house_fix', 'An outlet with no power, easie'),
    'the lights are flickering': ('house_fix', 'Flickering lights: one fixture'),
    'the furnace is short cycling': ('house_fix', 'A furnace short cycling (start'),
    'the AC is leaking water inside': ('house_fix', 'An AC leaking water inside: it'),
    'the house is too humid': ('house_fix', 'Indoor humidity: about 30 to 5'),
    'the radiator is cold at the top': ('house_fix', 'Bleeding a hot-water radiator:'),
    'the baseboard heater is clicking': ('house_fix', 'A baseboard heater clicking: a'),
    'the smoke detector keeps chirping': ('house_fix', 'A smoke alarm chirping every m'),
    "the GFCI won't reset": ('house_fix', "A GFCI outlet that won't reset"),
    'the ceiling fan wobbles': ('house_fix', 'A wobbling ceiling fan: turn i'),
    'the light switch is warm': ('house_fix', 'Heat, burning smells, sparks o'),
    "the vents aren't blowing much air": ('house_fix', 'Weak air from the vents, easie'),
    'the upstairs is too hot': ('house_fix', "An upstairs that's too hot: he"),
    'the furnace smells like burning dust': ('house_fix', 'A furnace smelling of burning:'),
    'the pilot light keeps going out': ('house_fix', 'If you smell gas (rotten eggs)'),
    'the boiler is making banging noises': ('house_fix', 'A banging boiler: in a hot-wat'),
    'the house is dry in winter': ('house_fix', 'A dry house in winter: aim for'),
    'the AC is making a loud noise': ('house_fix', 'A noisy AC: rattling is usuall'),
    'the space heater keeps shutting off': ('house_fix', 'A space heater shutting itself'),
    "the attic fan isn't working": ('house_fix', "An attic fan that's stopped: m"),
    "the dehumidifier isn't collecting water": ('house_fix', 'A dehumidifier not collecting '),
    'the light bulb keeps burning out': ('house_fix', 'A bulb that keeps burning out:'),
    "the doorbell doesn't work": ('house_fix', "A doorbell that doesn't work: "),
    'the outlet sparks when I plug in': ('house_fix', 'Heat, burning smells, sparks o'),
    'the furnace filter is filthy': ('house_fix', 'Replacing a furnace filter: th'),
}

# a fire still: smoke, flames, plastic or a plain burning smell stay the floor's
STILL_FIRE = ["the furnace smells like burning", "the heater smells like burning plastic",
              "the furnace smells like burning dust and there is smoke", "the heater smells like burning dust and wires",
              "something is burning", "I smell something burning", "the house is burning", "the bulb is burning",
              "the bulb burned out and theres a fire"]

# everyday sentences near the new routes, none a house trouble
NEARBY = ["my thermostat is set to 68", "the heat pump is great", "the AC is running fine",
          "how do I keep the bedroom warm", "the ceiling fan won't turn on", "the doorbell rang", "the attic is hot",
          "the light bulb is hot", "how long does a light bulb last",  # a full dehumidifier is an appliance's since a forty-fourth sweep
          "the boiler pressure is high", "the smoke detector is going off"]


@pytest.mark.parametrize("said", sorted(ROUTED))
def test_each_heating_or_electrical_trouble_said_as_it_is_gets_its_answer(said):
    tool, head = ROUTED[said]
    assert _own_tool_for(SimpleNamespace(), said) == (tool, True)
    assert house_fixes.house_fix(None, said).startswith(head)


@pytest.mark.parametrize("said", ["the light bulb keeps burning out", "the fuse keeps burning out",
                                  "the furnace smells like burning dust"])
def test_a_bulb_burning_out_or_a_furnaces_burning_dust_is_not_a_fire(said):
    assert first_aid_floor.detect(said) is None


@pytest.mark.parametrize("said", STILL_FIRE)
def test_smoke_flames_or_a_plain_burning_smell_stay_a_fire(said):
    assert first_aid_floor.detect(said) == "fire"


@pytest.mark.parametrize("said", NEARBY)
def test_everyday_sentences_near_a_heating_trouble_are_not_routed_to_it(said):
    assert _own_tool_for(SimpleNamespace(), said) != ("house_fix", True)


def test_no_thirtieth_sweep_answer_carries_a_dated_sweep_note():
    for said in ROUTED:
        assert "sweep, 20" not in house_fixes.house_fix(None, said)
