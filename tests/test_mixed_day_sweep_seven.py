"""The seventh mixed day sweep: 30 more homestead problems said as they are, each to its own answer.

What it is: the tests for a seventh mixed sweep (2026-12-14), a second round of problems said as statements, in
which 24 of 30 went to the model and fog between a window's panes got the humid-room answer.
What it does: checks each one has a route and the answer recorded. New rows: mites on chickens, a horse limping,
crumbly cheese, butter that won't come, sticky cast iron, a knife that won't hold an edge, a tool battery that won't
charge, solar batteries flat by morning, a rain barrel overflowing, wood too wet to burn, fog between the panes (a
failed seal). Older rows now heard: a rabbit not eating (GI stasis, an emergency) and a chimney with creosote; the
rest only needed a route. Also that nearby questions keep the answers they had before.
How: `_own_tool_for` picks the tool and the tool's own function is called with the question; nothing touches the
model.
"""

from types import SimpleNamespace

import pytest

import tools.cloud_tests as ct

ct.stub_missing()

from core.animal_facts import say  # noqa: E402
from core.assistant_turn import _own_tool_for  # noqa: E402
from core.crop_growing import grow_rule  # noqa: E402
from core.equipment_rules import equipment_rule  # noqa: E402
from core.garden_trouble import trouble  # noqa: E402
from core.house_fixes import house_fix  # noqa: E402
from core.kitchen_making import making_food  # noqa: E402
from core.land_rules import land_rule  # noqa: E402
from core.offgrid_rules import offgrid_rule  # noqa: E402
from core.water_system import water_rule  # noqa: E402
from core.woods_rules import woods_rule  # noqa: E402

TOOLS = {"animal_facts": say, "grow_rule": grow_rule, "equipment_rule": equipment_rule,
         "garden_trouble": lambda _context, words: trouble(words), "house_fix": house_fix,
         "making_food": making_food, "land_rule": land_rule, "offgrid_rule": offgrid_rule,
         "water_rule": lambda _context, words: water_rule(words), "woods_rule": woods_rule}

# problem -> (its tool, the start of its answer), from the probe after the fix
ROUTED = {
    'my chickens have mites': ('animal_facts', 'Mites or lice on chickens: chec'),
    "my rabbit isn't eating": ('animal_facts', "GI stasis is a rabbit's gut slo"),
    'my horse is limping': ('animal_facts', 'A horse limping: first look at '),
    'my bees are robbing each other': ('animal_facts', 'Robbing: bees from other hives '),
    'my garlic is sprouting': ('making_food', 'Sprouted garlic is safe to eat.'),
    'my potatoes are turning green': ('making_food', 'Green potatoes: the green comes'),
    'my lettuce is bolting': ('garden_trouble', 'Bitter lettuce: heat and long d'),
    'my cucumbers taste bitter': ('grow_rule', 'Bitter cucumbers come from stre'),
    'my apples have worms': ('land_rule', 'Codling moth is the worm in the'),
    "my peppers aren't turning red": ('garden_trouble', "Peppers that won't turn red: pa"),
    'my onions are rotting in storage': ('offgrid_rule', 'Storing onions over winter: cur'),
    "my canning jars didn't seal": ('making_food', "Jars that didn't seal: check th"),
    'my cheese is too crumbly': ('making_food', 'Crumbly homemade cheese, the us'),
    "my butter won't come together": ('making_food', "Butter that won't come: the cre"),
    'my cast iron is sticky': ('making_food', 'Sticky cast iron is too much oi'),
    "my knife won't hold an edge": ('equipment_rule', "A knife that won't hold an edge"),
    "my drill battery won't charge": ('equipment_rule', 'A cordless tool battery that wo'),
    'my roof has ice dams': ('offgrid_rule', 'Ice dams come from heat leaking'),
    'my basement is damp': ('house_fix', "A musty basement: it's damp, so"),
    'my window is foggy between the panes': ('house_fix', "Fog between a window's panes me"),
    'my chimney has creosote': ('offgrid_rule', 'Creosote: tar from wood smoke t'),
    'my solar batteries die overnight': ('offgrid_rule', 'Solar batteries flat by morning'),
    'my rain barrel overflows': ('water_rule', 'A rain barrel that overflows: a'),
    'my wood is too wet to burn': ('woods_rule', 'Wood too wet to burn well: it h'),
    'my pond is green': ('land_rule', 'Algae in a pond comes from nutr'),
}

# nearby questions and the answers they had before this sweep (None: no answer before, and still none)
KEPT = [
    (house_fix, "why do my windows have condensation?", "Condensation on windows"),
    (woods_rule, "how do I keep my firewood from getting wet?", None),
    (woods_rule, "what's the best way to split kindling?", "Splitting kindling"),
    (making_food, "how do I season a cast iron pan?", "Seasoning cast iron"),
    (making_food, "how do I make butter?", "Butter: heavy cream"),
    (offgrid_rule, "what is creosote?", "Creosote: tar"),
    (say, "how do I treat my dog's limp?", "A limping dog"),
    (say, "how do I treat my bees for mites?", "Varroa mites"),
]


@pytest.mark.parametrize("said", sorted(ROUTED))
def test_each_seventh_sweep_problem_gets_its_own_answer(said):
    tool, head = ROUTED[said]
    assert _own_tool_for(SimpleNamespace(), said) == (tool, True)
    assert TOOLS[tool](SimpleNamespace(), said).startswith(head)


@pytest.mark.parametrize("tool, said, head", KEPT)
def test_the_seventh_sweeps_rows_leave_nearby_questions_alone(tool, said, head):
    answer = tool(SimpleNamespace(), said)
    assert answer is None if head is None else answer.startswith(head)


def test_no_seventh_sweep_answer_carries_a_dated_sweep_note():
    for said, (tool, _head) in ROUTED.items():
        assert "sweep, 20" not in TOOLS[tool](SimpleNamespace(), said)
