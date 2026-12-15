"""The sixty-seventh mixed day sweep: the pond and the creek said as they are.

What it is: the tests for a sixty-seventh mixed sweep (2026-12-15), in which 23 of 30 pond, creek, spring and ditch
troubles said as statements ("the pond smells bad", "the beavers dammed the creek", "the pond liner has a hole") went
to the model, seven of them with an answer MIA already had (a fish kill, muddy water, herons, a plugged culvert; the
pond weeds, winter pond, leaking pond and overflow rows once widened for duckweed, "froze over", a leaking dam and an
overflow washing out).
What it does: checks that each trouble has a route and its answer (new POND rows in core/land_rules.py for a hole in
a liner, mosquitoes, a smelly pond, muskrats in the dam, an eroding creek bank, a creek drying up, beavers, geese, a
snapping turtle, leeches, a pond too shallow, a stopped pond pump, stunted fish, a spring running dry and a ditch
full of water); that mosquitoes in a pond get the pond answer, not the repellent one; and that nearby everyday
sentences aren't routed or answered.
How: `_own_tool_for` picks the tool and the tool's function is called with the words; nothing touches the model.
"""

from types import SimpleNamespace

import pytest

import tools.cloud_tests as ct

ct.stub_missing()

from core import land_rules, shop_facts  # noqa: E402
from core.assistant_turn import _own_tool_for  # noqa: E402

# each tool's function, called the way the turn calls it
TOOLS = {
    "land_rule": lambda said: land_rules.land_rule(None, said),
    "shop_rule": shop_facts.shop_rule,
}

# trouble -> (its tool, the start of its answer), from the probe after the fix
ROUTED = {
    'the fish are dying in the pond': ('land_rule', 'A fish kill is almost always l'),
    'the pond smells bad': ('land_rule', 'A smelly pond is short of oxyg'),
    'the pond froze over': ('land_rule', 'A pond in winter: fish need a '),
    'the muskrats are digging in the dam': ('land_rule', 'Muskrats tunneling in a dam ca'),
    'the dam is leaking': ('land_rule', 'A leaking farm pond: first rul'),
    'the pond water is muddy': ('land_rule', 'Muddy pond water is clay held '),
    'the creek bank is eroding': ('land_rule', 'A creek bank eroding: plant it'),
    'the creek dried up': ('land_rule', 'A creek drying up in late summ'),
    'the culvert is plugged': ('shop_rule', 'A clogged culvert: clear it in'),
    'the beavers dammed the creek': ('land_rule', 'Beavers damming a creek: teari'),
    'the pond has duckweed on it': ('land_rule', 'Weeds in a pond: keep the edge'),
    'the geese are messing up the pond': ('land_rule', 'Geese messing up a pond: they '),
    'the snapping turtle is eating the ducklings': ('land_rule', 'A snapping turtle taking duckl'),
    'the pond overflow is washing out': ('land_rule', "A pond's overflow pipe (princi"),
    'the pond has leeches': ('land_rule', 'Leeches in a pond are normal a'),
    'the pond is too shallow': ('land_rule', 'A pond too shallow is usually '),
    'the herons are eating the fish': ('land_rule', 'Keeping herons off a pond: the'),
    'the pond has mosquitoes': ('land_rule', 'Mosquitoes in a pond: fish eat'),
    'the pond liner has a hole': ('land_rule', 'A hole in a pond liner: drop t'),
    'the pond pump stopped working': ('land_rule', 'A pond pump that stopped: chec'),
    "the pond fish aren't growing": ('land_rule', 'Pond fish not growing: too man'),
    'the spring is running dry': ('land_rule', 'A spring running dry: most slo'),
    'the ditch is full of water': ('land_rule', "A ditch full of water isn't dr"),
}

# everyday sentences near the new routes, none a pond or creek trouble
NEARBY = [
    'the pond is pretty',
    'the fish are biting',
    'the creek is beautiful',
    'the dam is done',
    'the kitchen smells bad',
    'the spring is here',
    'the spring is my favorite season',
    'the ditch is by the road',
    'the kids are messing up the house',
    'the geese are flying south',
    'the turtle is sunning on the log',
    'the pump is in the shed',
    'the beavers are cute',
    'my phone has a hole in the case',
    'the fish are growing fast',
    'the bank is closed',
    'the bank account is low',
    'the liner is in the truck',
    'the mosquitoes are bad tonight',
]


@pytest.mark.parametrize("said", sorted(ROUTED))
def test_each_pond_or_creek_trouble_said_as_it_is_gets_its_answer(said):
    tool, head = ROUTED[said]
    assert _own_tool_for(SimpleNamespace(), said) == (tool, True)
    assert TOOLS[tool](said).startswith(head)


@pytest.mark.parametrize("said", NEARBY)
def test_everyday_sentences_near_a_pond_or_creek_trouble_are_neither_routed_nor_answered(said):
    assert _own_tool_for(SimpleNamespace(), said) not in {(tool, True) for tool in TOOLS}
    assert not land_rules.land_rule(None, said)


def test_mosquitoes_in_a_pond_get_the_pond_answer_not_the_repellent_one():
    answer = land_rules.land_rule(None, "the pond has mosquitoes")
    assert "Bti" in answer and "DEET" not in answer


def test_no_sixty_seventh_sweep_answer_carries_a_dated_sweep_note():
    for said, (tool, _head) in ROUTED.items():
        assert "sweep, 20" not in TOOLS[tool](said)
