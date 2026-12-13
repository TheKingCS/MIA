"""The berry sweep: everyday questions about a berry patch answered in code.

What it is: the tests for a berry sweep (2026-12-13), in which 17 of 30 everyday questions about strawberries,
raspberries, blackberries and blueberries went to the model, blackberry pruning got the red raspberry answer and the
strawberry plants for a family got "Which crop?".
What it does: checks each question has a route to its tool and the answer recorded (crop_growing's `BERRIES`,
checked first in grow_rule, and the older rows), that blackberries asked alone get their own pruning while raspberries
keep theirs, and that the berries a family needs are counted (garden_facts' `_BERRY_PER`).
How: `_own_tool_for` picks the tool and the tool's own function is called with the question; nothing touches the
model.
"""

from types import SimpleNamespace

import pytest

import tools.cloud_tests as ct

ct.stub_missing()

from core.assistant_turn import _own_tool_for  # noqa: E402
from core.crop_growing import grow_rule  # noqa: E402
from core.garden_facts import plants_for  # noqa: E402
from core.land_rules import land_rule  # noqa: E402
from core.orchard import prune_when  # noqa: E402

TOOLS = {"grow_rule": grow_rule, "land_rule": land_rule, "prune_when": prune_when}

# question -> (its tool, the start of its answer), from the probe after the fix
ROUTED = {
    'when do I plant strawberries?': ('grow_rule', 'Planting strawberries: early sp'),
    'how far apart do I plant strawberries?': ('grow_rule', 'Strawberries: plant crowns in e'),
    'should I pinch off strawberry flowers the first year?': ('grow_rule', 'Pinching strawberry flowers the'),
    'what are strawberry runners?': ('grow_rule', 'Strawberry runners: the long st'),
    "what's the difference between June bearing and everbearing strawberries?": ('grow_rule', 'June-bearing strawberries give '),
    'how do I renovate a strawberry bed?': ('land_rule', 'Renovating a June-bearing straw'),
    'how do I keep birds off strawberries?': ('land_rule', 'Keeping birds off berries: nett'),
    'why are my strawberries small?': ('grow_rule', 'Small strawberries, the usual r'),
    'how do I winterize strawberries?': ('grow_rule', 'Winterizing strawberries: wait '),
    'how do I prune raspberries?': ('prune_when', 'Red raspberries, summer-bearing'),
    "what's the difference between summer and fall raspberries?": ('grow_rule', 'Summer-bearing raspberries (flo'),
    'how far apart do I plant raspberries?': ('grow_rule', 'Raspberries: plant canes in ear'),
    'do raspberries need a trellis?': ('grow_rule', 'Raspberries and a trellis: yes '),
    'how do I prune blackberries?': ('prune_when', 'Pruning blackberries: a cane gr'),
    'are thornless blackberries good?': ('grow_rule', 'Thornless blackberries: yes, to'),
    'how do I plant blueberries?': ('grow_rule', 'Blueberries: acid soil is every'),
    'what soil pH do blueberries need?': ('grow_rule', 'Blueberries need acid soil, pH '),
    'how do I lower soil pH for blueberries?': ('grow_rule', 'Making soil more acidic (a lowe'),
    'do I need two blueberry bushes?': ('grow_rule', 'Two blueberry bushes: yes, plan'),
    'how long until blueberries produce?': ('grow_rule', 'Blueberries and time: pick off '),
    'how do I prune blueberries?': ('land_rule', 'Pruning blueberries, in late wi'),
    'why are my blueberry leaves turning red?': ('grow_rule', 'Red blueberry leaves: in fall i'),
    'how do I grow elderberries?': ('land_rule', 'Growing elderberries: easy and '),
    'how do I grow currants?': ('land_rule', 'Growing currants: easy, hardy b'),
    'how do I grow gooseberries?': ('land_rule', 'Growing gooseberries: a hardy, '),
    'when do I pick raspberries?': ('grow_rule', "Picking raspberries: when they'"),
    'how do I propagate raspberries?': ('land_rule', 'Propagating raspberries: they d'),
    'can I grow berries in containers?': ('grow_rule', 'Berries in containers: yes. Str'),
    'how do I fertilize blueberries?': ('grow_rule', 'Fertilizing blueberries: use an'),
}


@pytest.mark.parametrize("said", sorted(ROUTED))
def test_each_berry_question_gets_its_own_answer(said):
    tool, head = ROUTED[said]
    assert _own_tool_for(SimpleNamespace(), said) == (tool, True)
    assert TOOLS[tool](SimpleNamespace(), said).startswith(head)


def test_blackberries_get_their_own_pruning_and_raspberries_keep_theirs():
    assert prune_when(SimpleNamespace(), "when do I prune my blackberries?").startswith("Pruning blackberries")
    assert prune_when(SimpleNamespace(), "how do I prune raspberries and blackberries?").startswith("Red raspberries")
    assert prune_when(SimpleNamespace(), "how do I prune black raspberries?").startswith("Red raspberries")


def test_the_berries_a_family_needs_are_counted_for_the_people_said():
    said = plants_for(SimpleNamespace(), "how many strawberry plants do I need for 4 people?")
    assert said.startswith("For 4 people: about 100 strawberry plants to eat fresh, or about 200")
    assert "2 blueberry bushes" in plants_for(SimpleNamespace(), "how many blueberry bushes for one person?")
    assert "Which crop" not in plants_for(SimpleNamespace(), "how many strawberry plants do I need for a family?")


def test_a_houseplants_winter_and_a_tomatos_pot_are_not_the_berry_rows():
    assert not (grow_rule(SimpleNamespace(), "how do I winterize my roses?") or "").startswith("Winterizing strawb")
    assert not (grow_rule(SimpleNamespace(), "can I grow tomatoes in containers?") or "").startswith("Berries in")
