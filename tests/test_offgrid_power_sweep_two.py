"""An off-grid power sweep two (2026-12-11): forty solar, battery and generator questions through whole turns; twenty-five had gone to the model.

What it does: checks each now reaches core/offgrid_rules.py with its own answer (pure against modified sine, a
freezer on solar, sizing a battery bank, lithium against lead-acid, LiFePO4, how deep to discharge, watering and
equalizing flooded batteries, a bank that won't hold a charge, which way and what angle panels go, cleaning them,
solar in winter and clouds, a watt-hour, watts to amps, a transfer switch, backfeeding, storing generator gas,
inverter against conventional generators, grounding one, what a 2,000 W generator runs, a bank in the cold, where it
goes and using less), that backfeeding is refused and a LiFePO4 isn't charged below freezing, and that a car battery
in the cold or AA batteries aren't taken for a battery bank.
How: `_own_tool_for` for the route, `offgrid_rule` for the answer.
"""
from types import SimpleNamespace

import pytest

import tools.cloud_tests as ct

ct.stub_missing()

from core.assistant_turn import _own_tool_for  # noqa: E402
from core.offgrid_rules import offgrid_rule  # noqa: E402

ROUTED = {
    'what is the difference between a pure sine and modified sine inverter?': 'Pure sine against',
    'can I run a chest freezer on solar?': 'A fridge or',
    'how do I size a battery bank?': 'Sizing a battery',
    'lithium or lead acid batteries for solar?': 'Lithium (LiFePO4) against',
    'what is LiFePO4?': 'LiFePO4 (lithium iron',
    'how deep can I discharge a lead acid battery?': 'How deep to',
    'how do I add water to flooded batteries?': 'Watering flooded batteries:',
    'how do I equalize batteries?': 'Equalizing batteries: only',
    'why are my batteries not holding a charge?': 'Batteries not holding',
    'which way should my solar panels face?': 'Solar panels face',
    'what angle should my solar panels be?': 'Solar panel angle:',
    'how do I clean solar panels?': 'Cleaning solar panels:',
    'do solar panels work in winter?': 'Solar panels do',
    'do solar panels work on cloudy days?': 'Solar panels do',
    'what is a watt hour?': 'A watt-hour (Wh)',
    'how do I convert watts to amps?': 'Watts to amps:',
    'what is a transfer switch?': 'A transfer switch',
    'can I backfeed my house through a dryer outlet?': 'Never backfeed a',
    'how do I store gas for a generator?': 'Storing gasoline: in',
    'inverter generator or regular generator?': 'Inverter generator against',
    'how do I ground a portable generator?': 'Grounding a portable',
    'what can I run on a 2000 watt generator?': 'What a generator',
    'how do I keep batteries warm in winter?': 'A battery bank',
    'where should I put my battery bank?': 'Where to put',
    'how do I reduce my power use off grid?': 'Cutting power use',
}


@pytest.mark.parametrize("said", sorted(ROUTED))
def test_each_power_question_gets_its_own_answer(said):
    assert _own_tool_for(SimpleNamespace(), said) == ("offgrid_rule", True)
    assert offgrid_rule(None, said).startswith(ROUTED[said])


def test_backfeeding_is_refused_and_a_safe_way_given():
    said = offgrid_rule(None, "can I backfeed my house through a dryer outlet?")
    assert said.startswith("Never backfeed") and "transfer switch" in said


def test_lithium_is_never_charged_below_freezing():
    assert "below freezing" in offgrid_rule(None, "what is LiFePO4?")
    assert "below 32 F" in offgrid_rule(None, "how do I keep batteries warm in winter?")


def test_a_car_battery_or_aa_cells_are_not_taken_for_a_battery_bank():
    for said in ("how do I keep my car battery warm in winter?", "how do I keep AA batteries from the cold?"):
        assert not (offgrid_rule(None, said) or "").startswith("A battery bank in winter")
