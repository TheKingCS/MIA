"""The seventy-third mixed day sweep: kitchen mishaps said as they are.

What it is: the tests for a seventy-third mixed sweep (2026-12-15), in which 8 of 30 cooking and baking mishaps said
as statements ("the rice burned on the bottom", "the fried food is greasy", "the cream won't whip") went to the model;
22 already reached kitchen_making, three more had an answer there unreached (gummy bread, a soggy bottom crust, gluey
potatoes) and flat biscuits once widened.
What it does: checks that each mishap has a route and its answer (new COOKING rows in core/kitchen_making.py for
cream that won't whip, rice burned on the bottom, greasy fried food and soggy vegetables); that vegetables soggy in
the fridge don't get the cooking answer; and that nearby everyday sentences aren't routed or answered.
How: `_own_tool_for` picks the tool and `kitchen_making.making_food` is called with the words; nothing touches the
model.
"""

from types import SimpleNamespace

import pytest

import tools.cloud_tests as ct

ct.stub_missing()

from core import kitchen_making  # noqa: E402
from core.assistant_turn import _own_tool_for  # noqa: E402

# mishap -> the start of its making_food answer, from the probe after the fix
ROUTED = {
    'the bread is gummy inside': 'Gummy bread in the middle: und',
    'the pie crust is soggy on the bottom': 'A soggy pie crust: blind bake ',
    'the rice burned on the bottom': 'Rice burned on the bottom: don',
    'the biscuits are flat': 'Flat biscuits: the butter got ',
    'the fried food is greasy': 'Greasy fried food: the oil was',
    'the vegetables are soggy': 'Soggy vegetables: overcooked o',
    'the potatoes are gluey': 'Gluey mashed potatoes: overwor',
    "the cream won't whip": "Cream that won't whip: it's to",
}

# everyday sentences near the new routes, none a kitchen mishap
NEARBY = [
    'the bread is in the oven',
    'the biscuits are done',
    'the cream is in the fridge',
    'the rice is ready',
    'the vegetables are in the fridge',
    'the fried chicken is good',
    'the potatoes are peeled',
    'the pie crust is in the freezer',
    'the kids are flat out tired',
    'my tires are flat',
    'the vegetables are in the garden',
]


@pytest.mark.parametrize("said", sorted(ROUTED))
def test_each_kitchen_mishap_said_as_it_is_gets_its_answer(said):
    assert _own_tool_for(SimpleNamespace(), said) == ("making_food", True)
    assert kitchen_making.making_food(None, said).startswith(ROUTED[said])


@pytest.mark.parametrize("said", NEARBY)
def test_everyday_sentences_near_a_kitchen_mishap_are_neither_routed_nor_answered(said):
    assert _own_tool_for(SimpleNamespace(), said) != ("making_food", True)
    assert not kitchen_making.making_food(None, said)


def test_vegetables_soggy_in_the_fridge_do_not_get_the_cooking_answer():
    assert not (kitchen_making.making_food(None, "the carrots are soggy in the fridge") or "").startswith("Soggy vegetables")


def test_no_seventy_third_sweep_answer_carries_a_dated_sweep_note():
    for said in ROUTED:
        assert "sweep, 20" not in kitchen_making.making_food(None, said)
