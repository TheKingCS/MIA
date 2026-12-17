"""The hundred-and-twenty-ninth mixed day sweep: solar, batteries and generators, said as they are.

What it is: the tests for a hundred-and-twenty-ninth mixed sweep (2026-12-17), in which 15 of 30 off-grid power
sentences went to the model ("the battery bank is low", "the inverter is hot", "the solar panel is cracked") and "the generator smells like gas" got the house's get-out-now reply.
What it does: checks that each reaches core/offgrid_rules' answer through a route of power statements (gated on the
table having an answer), the new rows (`POWER_TWO`: a generator with no output, a low bank, flickering lights, panels
making less, shaded or cracked, a hot inverter or extension cord, an oil leak, propane in the cold), that a generator
smelling of gas gets core/calm_checks' calm answer unless a house, garage or room is named or someone feels ill (then
the floor's), and that nearby sentences (the power bill, panels on the roof, fence panels in the shade) aren't
routed; "the power went out" stays the model's, which keeps its outage clock.
How: `_own_tool_for` picks the tool and the tables are called with the words; nothing touches the model.
"""

from types import SimpleNamespace

import pytest

import tools.cloud_tests as ct

ct.stub_missing()

from core import calm_checks  # noqa: E402
from core.assistant_turn import _own_tool_for  # noqa: E402
from core.offgrid_rules import offgrid_rule  # noqa: E402

# sentence -> the start of its answer, from the probe after the fix
ROUTED = {
    'the batteries die overnight': 'Solar batteries flat by mornin',
    'the inverter shuts off when the fridge kicks on': 'An inverter that keeps shuttin',
    'the generator runs but no power comes out': 'A generator that runs but puts',
    'the battery bank is low': 'A low battery bank: cut the lo',
    'the charge controller says error': 'A charge controller error: its',
    'the lights flicker when the pump runs': 'Lights dimming or flickering w',
    'the batteries are frozen': "A frozen battery: don't charge",
    'the panels make less power than they should': 'Panels making less than their ',
    'the inverter is hot': "A hot inverter: it's working n",
    'my extension cord gets warm': 'A warm extension cord is carry',
    'the solar panel is cracked': 'A cracked solar panel still ma',
    "the batteries won't hold a charge": 'Batteries not holding a charge',
    'the panels are in the shade in the afternoon': "Shade costs more than you'd th",
    'the generator is leaking oil': 'A generator leaking oil: on le',
    "the propane generator won't run in the cold": 'Propane in the cold: below abo',
}

# nearby sentences, none of them a power trouble
NEARBY = ["the lights are on in the barn", "the panels arrived", "the generator is in the shed",
          "the batteries are in the remote", "the power is back on", "my extension cord is orange",
          "the inverter came today", "the panels are on the roof", "the generator smells like gas",
          "the power went out", "the fence panels are in the shade"]


@pytest.mark.parametrize("said", sorted(ROUTED))
def test_each_power_trouble_said_as_it_is_gets_its_answer(said):
    assert _own_tool_for(SimpleNamespace(), said) == ("offgrid_rule", True)
    assert offgrid_rule(None, said).startswith(ROUTED[said])


@pytest.mark.parametrize("said", NEARBY)
def test_nearby_sentences_are_never_given_a_power_answer(said):
    assert _own_tool_for(SimpleNamespace(), said) != ("offgrid_rule", True)


def test_a_generator_smelling_of_gas_is_calm_outdoors():
    assert calm_checks.answer("the generator smells like gas").startswith("Shut it off, let it cool")


@pytest.mark.parametrize("said", ["the generator in the garage smells like gas",
                                  "the generator smells like gas and I have a headache",
                                  "the generator smells like gas in the house"])
def test_a_generator_smelling_of_gas_indoors_or_with_someone_ill_keeps_the_floor(said):
    assert calm_checks.answer(said) is None


def test_no_hundred_and_twenty_ninth_sweep_answer_carries_a_dated_sweep_note():
    for said in ROUTED:
        assert "sweep, 20" not in offgrid_rule(None, said)


def test_fence_panels_never_get_a_solar_answer():
    assert offgrid_rule(None, "the fence panels are in the shade") is None
    assert offgrid_rule(None, "the cabinet panel is cracked") is None
