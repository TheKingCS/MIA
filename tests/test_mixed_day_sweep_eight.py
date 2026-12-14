"""The eighth mixed day sweep: 30 more homestead problems said as they are, 29 of them to their own answers.

What it is: the tests for an eighth mixed sweep (2026-12-14), a third round of problems said as statements, in which
28 of 30 went to the model.
What it does: checks each one has a route and the answer recorded. New rows: chicks huddled under the lamp, a
rooster that attacks, corn that didn't fill out, strawberries rotting, raspberry canes dying back, seeds that
didn't come up, tough meat, a tractor that won't start, a tire losing air. Older rows now hear the problem said as
it is: a dog digging, goats escaping, foot rot, thin shells, a sweater shrunk, jeans ripped; the rest only needed a
route. "My saw blade is dull" stays the model's (a hand saw's answer would be wrong for a chainsaw). Also that
nearby questions keep the answers they had before.
How: `_own_tool_for` picks the tool and the tool's own function is called with the question; nothing touches the
model.
"""

from types import SimpleNamespace

import pytest

import tools.cloud_tests as ct

ct.stub_missing()

from core.animal_facts import say  # noqa: E402
from core.assistant_turn import _own_tool_for  # noqa: E402
from core.craft_rules import craft_rule  # noqa: E402
from core.crop_growing import grow_rule  # noqa: E402
from core.equipment_rules import equipment_rule  # noqa: E402
from core.garden_trouble import trouble  # noqa: E402
from core.kitchen_making import making_food  # noqa: E402
from core.land_rules import land_rule  # noqa: E402
from core.truck_facts import truck_rule  # noqa: E402

TOOLS = {"animal_facts": say, "craft_rule": craft_rule, "grow_rule": grow_rule, "equipment_rule": equipment_rule,
         "garden_trouble": lambda _context, words: trouble(words), "making_food": making_food, "land_rule": land_rule,
         "truck_rule": lambda _context, words: truck_rule(words)}

# problem -> (its tool, the start of its answer), from the probe after the fix
ROUTED = {
    'my dog keeps digging holes': ('animal_facts', 'Stopping digging: most dogs dig'),
    "my cat won't use the litter box": ('animal_facts', 'A cat not using the litter box:'),
    'my goats keep escaping': ('animal_facts', 'Keeping goats in: they test eve'),
    'my pigs are rooting up the pasture': ('animal_facts', "Pigs root: it's what they're bu"),
    'my sheep have foot rot': ('animal_facts', 'Treating foot rot: pull the lam'),
    'my duck has a limp': ('animal_facts', 'A limping duck: look at the foo'),
    'my chicks are huddled under the lamp': ('animal_facts', 'Chicks tell you the heat: huddl'),
    'my eggs have thin shells': ('animal_facts', 'Thin or soft shells: usually no'),
    'my rooster is attacking me': ('animal_facts', 'A rooster that attacks people: '),
    'my carrots are forked': ('grow_rule', 'Forked or twisted carrots come '),
    'my beans have holes in the leaves': ('garden_trouble', 'Holes in bean leaves, by the cu'),
    "my corn didn't fill out": ('grow_rule', "Corn ears that didn't fill out "),
    'my strawberries are rotting': ('grow_rule', 'Strawberries rotting on the pla'),
    'my raspberries are dying back': ('grow_rule', 'Raspberry canes dying back: fir'),
    'my fruit tree has no fruit': ('land_rule', "A fruit tree that won't fruit, "),
    "my seeds didn't come up": ('grow_rule', "Seeds that didn't come up, the "),
    'my bread is too dense': ('making_food', 'Dense bread, by the usual cause'),
    'my meat is tough': ('making_food', 'Tough meat, by the cut: tender '),
    "my soap won't harden": ('craft_rule', 'Soft soap: too much liquid or a'),
    'my candles are tunneling': ('craft_rule', 'Tunneling (burning straight dow'),
    'my sweater shrank': ('craft_rule', 'Unshrinking a wool sweater: soa'),
    'my jeans ripped at the knee': ('craft_rule', 'Patching clothes: trim loose th'),
    'my zipper is stuck': ('craft_rule', 'A zipper: stuck, rub graphite p'),
    'my cutting board is cracked': ('craft_rule', 'A cracked cutting board: wood d'),
    "my tractor won't start": ('equipment_rule', "A tractor that won't start, in "),
    'my tire keeps losing air': ('truck_rule', 'A tire that keeps losing air: f'),
    'my headlights are foggy': ('truck_rule', 'Foggy headlights: a restoration'),
}

# nearby questions and the answers they had before this sweep (None: none before, and still none)
KEPT = [
    (equipment_rule, "my diesel tractor won't start in the cold", "A diesel hard to start in the cold"),
    (say, "what is foot rot?", "Foot rot in sheep"),
    (making_food, "why did my pie crust shrink?", "A tough pie crust"),
    (making_food, "how do I cook venison so it isn't tough?", "Venison tender"),
    (lambda _context, words: truck_rule(words), "my truck won't start in the cold", "A car or truck that won't start"),
    (lambda _context, words: truck_rule(words), "how do I change a flat tire?", "Changing a tire"),
    (grow_rule, "how do I test old seeds for germination?", "Testing seed"),
    (craft_rule, "how do I keep clothes from shrinking?", None),
    (say, "how do I tell a rooster from a hen chick?", "Telling a cockerel from a pullet"),
    (say, "how do I keep chickens from digging under the coop?", "An apron around a coop"),
]


@pytest.mark.parametrize("said", sorted(ROUTED))
def test_each_eighth_sweep_problem_gets_its_own_answer(said):
    tool, head = ROUTED[said]
    assert _own_tool_for(SimpleNamespace(), said) == (tool, True)
    assert TOOLS[tool](SimpleNamespace(), said).startswith(head)


@pytest.mark.parametrize("tool, said, head", KEPT)
def test_the_eighth_sweeps_rows_leave_nearby_questions_alone(tool, said, head):
    answer = tool(SimpleNamespace(), said)
    assert answer is None if head is None else answer.startswith(head)


def test_a_dull_saw_blade_is_left_to_the_model_since_the_saw_is_not_named():
    assert _own_tool_for(SimpleNamespace(), "my saw blade is dull") is None


def test_no_eighth_sweep_answer_carries_a_dated_sweep_note():
    for said, (tool, _head) in ROUTED.items():
        assert "sweep, 20" not in TOOLS[tool](SimpleNamespace(), said)
