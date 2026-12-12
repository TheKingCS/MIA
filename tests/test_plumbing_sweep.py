"""A plumbing sweep (2026-12-11): forty toilet, faucet, drain, pipe and water heater questions through whole turns; twenty-four had gone to the model.

What it does: checks each now reaches its own answer: core/house_fixes.py's `PLUMBING` (a drain snake, a toilet's
water level, sweating and rocking, a fill valve, a new faucet, a P-trap, the main shutoff, push-fit fittings, PEX A
and B, low hot water pressure, a water heater's life and size, tankless, a shower valve, a shower head, a backflow
preventer) or its older rows widened (no hot water, banging pipes, a slow sink), core/water_system.py for a running
outdoor spigot and core/winter_house.py for frozen pipes. Checks that a toilet gets a toilet auger, never a sink
snake, and that a hose's spigot stays out of the house's rows.
How: `_own_tool_for` for the route, each module's own function for the answer.
"""
from types import SimpleNamespace

import pytest

import tools.cloud_tests as ct

ct.stub_missing()

from core.assistant_turn import _own_tool_for  # noqa: E402
from core.house_fixes import house_fix  # noqa: E402
from core.water_system import water_rule  # noqa: E402
from core.winter_house import keep_pipes  # noqa: E402

ANSWER = {
    "house_fix": lambda said: house_fix(None, said),
    "water_rule": water_rule,
    "keep_pipes": lambda said: keep_pipes(None, said),
}

ROUTED = {
    'how do I use a drain snake?': ('house_fix', 'Using a drain'),
    'how do I adjust the water level in a toilet tank?': ('house_fix', "A toilet tank's"),
    'why is my toilet tank sweating?': ('house_fix', 'A sweating toilet'),
    'how do I replace a toilet fill valve?': ('house_fix', 'Replacing a toilet'),
    'how do I replace a kitchen faucet?': ('house_fix', 'Replacing a faucet:'),
    'what is a p trap?': ('house_fix', 'A P-trap is'),
    'how do I fix a leaky p trap?': ('house_fix', 'A P-trap is'),
    'how do I shut off the water to my house?': ('house_fix', 'The main water'),
    'how do I fix a running outdoor spigot?': ('water_rule', 'A leaking outdoor'),
    'how do I use a sharkbite fitting?': ('house_fix', 'A push-fit (SharkBite)'),
    'what is the difference between pex a and pex b?': ('house_fix', 'PEX A and'),
    'how do I fix low hot water pressure?': ('house_fix', 'Low pressure on'),
    'why is there no hot water?': ('house_fix', 'No hot water:'),
    'how long do water heaters last?': ('house_fix', 'A water heater'),
    'what size water heater do I need?': ('house_fix', 'Sizing a tank'),
    'should I get a tankless water heater?': ('house_fix', 'Tankless water heaters:'),
    'how do I fix water hammer?': ('house_fix', 'Clicking or ticking'),
    'why are my pipes banging?': ('house_fix', 'Clicking or ticking'),
    'how do I install a new shower valve?': ('house_fix', 'A new shower'),
    'how do I fix a slow draining sink?': ('house_fix', 'A clogged drain,'),
    'how do I clean a shower head?': ('house_fix', 'Cleaning a shower'),
    'how do I stop a toilet from rocking?': ('house_fix', 'A rocking toilet:'),
    'what is a backflow preventer?': ('house_fix', 'A backflow preventer'),
    'how do I prevent frozen pipes?': ('keep_pipes', 'Keeping pipes from'),
}


@pytest.mark.parametrize("said", sorted(ROUTED))
def test_each_plumbing_question_gets_its_own_answer(said):
    tool, start = ROUTED[said]
    assert _own_tool_for(SimpleNamespace(), said) == (tool, True)
    assert ANSWER[tool](said).startswith(start)


def test_a_toilet_gets_a_toilet_auger_and_a_spigot_stays_the_water_systems():
    assert "toilet auger" in house_fix(None, "how do I use a drain snake?")
    assert house_fix(None, "how do I fix a running outdoor spigot?") is None
