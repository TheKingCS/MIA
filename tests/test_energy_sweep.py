"""An energy sweep (2026-12-13): forty everyday questions on using less energy and water through whole turns; twenty-five had gone to the model.

What it does: checks each now reaches its own answer in core/house_fixes.py's `ENERGY` (thermostats, air leaks,
windows, vents, ceiling fans, LEDs, the biggest users, heat left on, the water heater's blanket and setting, heat
pumps, solar's first questions, the meter, phantom loads, unplugging, curtains, the attic, an energy audit, old
windows, outlets, the water bill, a drip's waste, pipe insulation) or its older heat pump row; that installing a
ceiling fan, finding a water leak and solar for a greenhouse keep their own answers.
How: `_own_tool_for` for the route, `house_fix` for the answer.
"""
from types import SimpleNamespace

import pytest

import tools.cloud_tests as ct

ct.stub_missing()

from core.assistant_turn import _own_tool_for  # noqa: E402
from core.house_fixes import house_fix  # noqa: E402

ROUTED = {
    'is a programmable thermostat worth it?': 'A programmable or smart thermos',
    'how do I find air leaks in my house?': 'Finding air leaks: on a cold, w',
    'how do I seal around windows?': 'Sealing around windows: outside',
    'should I close vents in unused rooms?': 'Closing vents in unused rooms: ',
    'are ceiling fans worth it?': 'Ceiling fans are worth it: a fa',
    'do LED bulbs save money?': 'LED bulbs save money: they use ',
    'what uses the most electricity in a house?': 'What uses the most electricity ',
    'is it cheaper to leave the heat on all day?': 'Leaving the heat on all day isn',
    'how do I insulate my water heater?': 'Insulating a water heater: wort',
    'what temperature should my water heater be set at?': 'Water heater temperature: 120 F',
    'is a heat pump worth it?': 'A heat pump is worth it in most',
    'how does a heat pump work?': 'A heat pump is an air condition',
    'should I get solar panels?': 'Whether solar pays: a sunny, un',
    'how do I read my electric meter?': 'Reading an electric meter: a di',
    'how do I find phantom power loads?': 'Phantom loads: things drawing p',
    'should I unplug things when not in use?': 'Unplugging: worth it for things',
    'are thermal curtains worth it?': 'Curtains do keep heat in: close',
    'how do I make my attic more efficient?': 'A more efficient attic: seal th',
    'what is an energy audit?': 'An energy audit: a trained audi',
    'should I replace my old windows?': 'Replacing old windows rarely pa',
    'how do I insulate an outlet?': 'Insulating outlets on outside w',
    'does closing curtains keep heat in?': 'Curtains do keep heat in: close',
    'how do I reduce my water bill?': 'Lowering a water bill: fix leak',
    'how much water does a dripping faucet waste?': 'A dripping faucet wastes more t',
    'how do I insulate hot water pipes?': 'Insulating hot water pipes: foa',
}


@pytest.mark.parametrize("question", sorted(ROUTED))
def test_each_energy_and_water_question_gets_its_own_answer(question):
    assert _own_tool_for(SimpleNamespace(), question) == ("house_fix", True)
    assert (house_fix(None, question) or "").startswith(ROUTED[question])


def test_a_fan_install_a_water_leak_and_greenhouse_solar_keep_their_own_answers():
    assert house_fix(None, "how do I install a ceiling fan?").startswith("Installing a ceiling fan")
    assert house_fix(None, "how do I find a water leak?").startswith("Finding a water leak")
    assert not (house_fix(None, "should I get solar panels for my greenhouse?") or "").startswith("Whether solar pays")


def test_the_energy_answers_never_write_a_currency_sign():
    from core import house_fixes
    for _pattern, answer in house_fixes.ENERGY:
        assert "$" not in answer
