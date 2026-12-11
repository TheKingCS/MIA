"""A heating and cooling sweep (2026-12-11): forty furnace, air conditioner, insulation and indoor-air questions through whole turns; twenty-nine had gone to the model.

What it does: checks each now reaches core/house_fixes.py's `HEATING` with its own answer (a filter's MERV, a furnace
blowing cold, thermostat settings, an AC not cooling or freezing up, cleaning a condenser and a window unit, sizing a
room AC, a heat pump, SEER, a lower heating bill, R-values, window and door drafts (their older rows), smart thermostats, humidity and a
dehumidifier, window condensation, cooling without AC, a ceiling fan in winter, a mini-split, heating a garage or a
room cheaply, radiant floors), that a burning furnace says to leave on a gas smell, and that a car's AC is never
taken for the house's.
How: `_own_tool_for` for the route, `house_fix` for the answer.
"""
from types import SimpleNamespace

import pytest

import tools.cloud_tests as ct

ct.stub_missing()

from core.assistant_turn import _own_tool_for  # noqa: E402
from core.house_fixes import house_fix  # noqa: E402

ROUTED = {
    'what MERV filter should I use?': 'Furnace filters: MERV',
    'why is my furnace blowing cold air?': 'A furnace blowing',
    'what temperature should I set my thermostat in winter?': 'Thermostat settings that',
    'what temperature should I set my thermostat in summer?': 'Thermostat settings that',
    'why is my AC not cooling?': 'An AC not',
    'why is my AC freezing up?': 'An AC freezing',
    'how do I clean my AC condenser?': 'Cleaning an AC',
    'how do I clean a window air conditioner?': 'Cleaning a window',
    'what size air conditioner do I need for a room?': 'Sizing a room',
    'what is a heat pump?': 'A heat pump',
    'what is SEER?': 'SEER (now SEER2)',
    'how do I lower my heating bill?': 'Lowering a heating',
    'how much attic insulation do I need?': 'Insulation R-values (the',
    'what R value insulation do I need?': 'Insulation R-values (the',
    'how do I stop drafts around windows?': 'A drafty window: feel',
    'how do I insulate windows for winter?': 'A drafty window: feel',
    'how do I seal around a door?': 'Weatherstripping a door:',
    'what is a programmable thermostat?': 'A programmable or',
    'how do I install a smart thermostat?': 'A programmable or',
    'why does my house feel humid?': 'Indoor humidity: about',
    'what humidity should my house be in winter?': 'Indoor humidity: about',
    'do I need a dehumidifier?': 'Indoor humidity: about',
    'how do I get rid of condensation on windows?': 'Condensation on windows',
    'how do I keep a room cool without AC?': 'Cooling a room',
    'how do I use a ceiling fan in winter?': "A ceiling fan's",
    'what is a mini split?': 'A mini-split is',
    'how do I heat a garage?': 'Heating a garage',
    'how do I heat a room cheaply?': 'Heating a room',
    'what is radiant floor heating?': 'Radiant floor heating',
}


@pytest.mark.parametrize("said", sorted(ROUTED))
def test_each_heating_and_cooling_question_gets_its_own_answer(said):
    assert _own_tool_for(SimpleNamespace(), said) == ("house_fix", True)
    assert house_fix(None, said).startswith(ROUTED[said])


def test_a_burning_furnace_says_leave_on_a_gas_smell():
    said = house_fix(None, "why does my furnace smell like burning?")
    assert "leave the house now" in said and "emergency number" in said


def test_a_cars_air_conditioning_is_never_the_houses():
    assert house_fix(None, "why is my car AC not cooling?") is None
