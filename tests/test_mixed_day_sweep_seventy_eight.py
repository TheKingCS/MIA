"""The seventy-eighth mixed day sweep: sugaring and foraging said as they are.

What it is: the tests for a seventy-eighth mixed sweep (2026-12-15), in which all 30 maple sugaring and foraging
sentences said as statements ("the sap stopped running", "the evaporator pan scorched", "the puffballs are in the
field") went to the model, ten with an answer MIA already had (cloudy sap and syrup, bitter acorns, hickory nuts,
ramps, chanterelles, dandelions, pawpaws, moldy syrup) and ripe persimmons and black walnuts once widened.
What it does: checks that each has a route and its answer (new SUGARBUSH rows in core/woods_rules.py for sap that
stopped, crystallized and thin syrup, frozen sap, a scorched pan and buddy syrup; new RULES rows there for morels,
wild blackberries, elderberries, walnut stains, wild grapes, fiddleheads, rose hips, a nettle sting, puffballs and
sumac; new rows in core/land_rules.py for wormy chestnuts and wild garlic in the lawn); that the mushroom answers end
with the identification warning; that simple syrup, poison sumac, berries in the freezer and a puffball jacket get
none of these answers; and that nearby everyday sentences aren't routed to them.
How: `_own_tool_for` picks the tool and the tool's function is called with the words; nothing touches the model.
"""

from types import SimpleNamespace

import pytest

import tools.cloud_tests as ct

ct.stub_missing()

from core import kitchen_making, land_rules, woods_rules  # noqa: E402
from core.assistant_turn import _own_tool_for  # noqa: E402

# each tool's function, called the way the turn calls it
TOOLS = {
    "woods_rule": lambda said: woods_rules.woods_rule(None, said),
    "land_rule": lambda said: land_rules.land_rule(None, said),
    "making_food": lambda said: kitchen_making.making_food(None, said),
}

# sentence -> (its tool, the start of its answer), from the probe after the fix
ROUTED = {
    'the sap stopped running': ('woods_rule', 'Sap runs on a freeze and thaw '),
    'the sap is cloudy': ('woods_rule', 'Keeping maple sap: it spoils l'),
    'the syrup is cloudy': ('woods_rule', 'Filtering maple syrup: filter '),
    'the syrup crystallized in the jar': ('woods_rule', 'Crystals in a jar of maple syr'),
    'the syrup is too thin': ('woods_rule', "Thin maple syrup wasn't boiled"),
    'the syrup has mold on top': ('making_food', 'Mold on jam or jelly: throw ou'),
    'the sap bucket froze': ('woods_rule', 'Frozen sap in the bucket is fi'),
    'the evaporator pan scorched': ('woods_rule', 'A scorched evaporator pan: pul'),
    'the syrup tastes like buddy sap': ('woods_rule', 'Buddy syrup: once the maples s'),
    "the morels aren't coming up": ('woods_rule', 'Morels come up in spring when '),
    'the wild blackberries are ripe': ('woods_rule', 'Blackberries are ripe when the'),
    'the elderberries are ripe': ('woods_rule', 'Elderberries are ripe when the'),
    'the acorns are bitter': ('woods_rule', 'Acorns are food once leached: '),
    'the dandelions are everywhere': ('land_rule', 'Dandelions: dig them out with '),
    'the black walnuts are falling': ('land_rule', 'Harvesting black walnuts: gath'),
    'the black walnut stained my hands': ('woods_rule', 'Black walnut stain on the hand'),
    'the hickory nuts are hard to crack': ('woods_rule', 'Hickory nuts: gather them off '),
    'the wild grapes are sour': ('woods_rule', 'Wild grapes are often sour: pi'),
    'the ramps are up': ('woods_rule', 'Ramps (wild leeks) come up in '),
    'the fiddleheads are coming up': ('woods_rule', 'Fiddleheads: the ones to eat a'),
    'the chestnuts have worms': ('land_rule', 'Worms in chestnuts are chestnu'),
    'the persimmons are puckery': ('land_rule', 'Ripe persimmons: American pers'),
    'the pawpaws are ripe': ('land_rule', 'Ripe pawpaws: late summer to e'),
    'the rose hips are ready': ('woods_rule', 'Rose hips are ready after the '),
    'the nettles stung me': ('woods_rule', "A nettle sting: don't rub or s"),
    'the wild garlic is taking over': ('land_rule', 'Wild garlic or wild onion in t'),
    'the puffballs are in the field': ('woods_rule', 'Puffballs: a few are good eati'),
    'the chanterelles are up': ('woods_rule', 'Chanterelles are a prized summ'),
    'the sumac berries are red': ('woods_rule', 'Red sumac berries in upright, '),
}

# everyday sentences near the new routes, none about sugaring or foraging
NEARBY = [
    'the simple syrup crystallized',
    'the pancake syrup is too thin',
    'the cough syrup is runny',
    'the sap got on my jacket',
    'the frying pan is burned',
    'the pan scorched the rice',
    'the blackberries are in the freezer',
    'the elderberry syrup is done',
    'the walnut table is stained',
    'the grape juice is sour',  # garden grapes got their own answer in a hundred-and-second sweep
    'the ferns are coming up',
    'the roses are blooming',
    'the bees stung me',
    'the poison sumac berries are white',
    'the chestnuts are roasting',
    'the garlic is ready to harvest',
    'the onions are taking over the pantry',
    'the morel sauce is ready',
    'the puffball jacket is warm',
]


@pytest.mark.parametrize("said", sorted(ROUTED))
def test_each_sugaring_or_foraging_sentence_said_as_it_is_gets_its_answer(said):
    tool, head = ROUTED[said]
    assert _own_tool_for(SimpleNamespace(), said) == (tool, True)
    assert TOOLS[tool](said).startswith(head)


@pytest.mark.parametrize("said", NEARBY)
def test_everyday_sentences_near_a_sugaring_or_foraging_sentence_are_not_routed_to_its_answer(said):
    assert _own_tool_for(SimpleNamespace(), said) not in {(tool, True) for tool in TOOLS}


@pytest.mark.parametrize("said", ["the morels aren't coming up", "the puffballs are in the field"])
def test_the_new_wild_mushroom_answers_end_with_the_identification_warning(said):
    assert woods_rules.woods_rule(None, said).endswith(woods_rules.ID)


@pytest.mark.parametrize("said, head", [
    ("the simple syrup crystallized", "Crystals in a jar of maple"),
    ("the poison sumac berries are white", "Red sumac berries"),
    ("the blackberries are in the freezer", "Blackberries are ripe"),
    ("the puffball jacket is warm", "Puffballs"),
])
def test_lookalike_sentences_get_none_of_the_new_answers(said, head):
    assert not (woods_rules.woods_rule(None, said) or "").startswith(head)


def test_no_seventy_eighth_sweep_answer_carries_a_dated_sweep_note():
    for said, (tool, _head) in ROUTED.items():
        assert "sweep, 20" not in TOOLS[tool](said)
