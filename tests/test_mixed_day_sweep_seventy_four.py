"""The seventy-fourth mixed day sweep: plumbing and wiring in the house said as they are.

What it is: the tests for a seventy-fourth mixed sweep (2026-12-15), in which only 2 of 30 plumbing and electrical
troubles said as statements went to the model ("the washing machine is leaking", "the doorbell doesn't ring"); the
house was already well covered.
What it does: checks that both now have a route and their answer (a new SPRING_HOUSE row in core/house_fixes.py for a
leaking washing machine; the doorbell's answer was already there); that a faucet's washer or a pressure washer isn't
taken for a washing machine; and that nearby everyday sentences aren't routed to it.
How: `_own_tool_for` picks the tool and `house_fixes.house_fix` is called with the words; nothing touches the model.
"""

from types import SimpleNamespace

import pytest

import tools.cloud_tests as ct

ct.stub_missing()

from core import house_fixes  # noqa: E402
from core.assistant_turn import _own_tool_for  # noqa: E402

# trouble -> the start of its house_fix answer, from the probe after the fix
ROUTED = {
    "the washing machine is leaking": "A washing machine leaking: unp",
    "the doorbell doesn't ring": "A doorbell that doesn't work: ",
}

# everyday sentences near the new routes, none a house trouble
NEARBY = [
    "the washing machine is new",
    "the doorbell rang",
    "the washer is full of towels",
    "the roof over the washer is new",
]


@pytest.mark.parametrize("said", sorted(ROUTED))
def test_each_plumbing_or_wiring_trouble_said_as_it_is_gets_its_answer(said):
    assert _own_tool_for(SimpleNamespace(), said) == ("house_fix", True)
    assert house_fixes.house_fix(None, said).startswith(ROUTED[said])


@pytest.mark.parametrize("said", NEARBY)
def test_everyday_sentences_near_a_washer_or_doorbell_are_not_routed_to_them(said):
    assert _own_tool_for(SimpleNamespace(), said) != ("house_fix", True)


@pytest.mark.parametrize("said", ["the washer on the faucet is leaking", "the pressure washer is leaking"])
def test_a_faucet_washer_or_a_pressure_washer_is_not_a_washing_machine(said):
    assert not (house_fixes.house_fix(None, said) or "").startswith("A washing machine leaking")


def test_no_seventy_fourth_sweep_answer_carries_a_dated_sweep_note():
    for said in ROUTED:
        assert "sweep, 20" not in house_fixes.house_fix(None, said)
