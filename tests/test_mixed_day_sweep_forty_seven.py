"""The forty-seventh mixed day sweep: fences, pasture, ponds and hay troubles said as they are.

What it is: the tests for a forty-seventh mixed sweep (2026-12-15), in which 24 of 30 fence, pasture, pond and hay
troubles said as statements ("the pasture is overgrazed", "the hay got rained on", "the t-posts are pulling out")
went to the model, ten of them with an answer land_rules, shop_facts or animal_facts already had.
What it does: checks that each trouble has a route and its answer (new SPRING_LAND rows in core/land_rules.py for an
overgrazed pasture, hay rained on, wet bales, round bales rotting on the bottom, a field too wet to cut, a low pond,
a green or leaking trough, a packed cattle guard, an overgrown fence line, T-posts pulling out and a broken gate
latch; the reseed row widened for bare spots); that wet bales are watched for heat and not opened hot; and that
nearby everyday sentences (the pasture is green, the hay is in the barn) aren't routed.
How: `_own_tool_for` picks the tool and the tool's own function is called with the words; nothing touches the model.
"""

from types import SimpleNamespace

import pytest

import tools.cloud_tests as ct

ct.stub_missing()

from core import animal_facts, land_rules, shop_facts  # noqa: E402
from core.assistant_turn import _own_tool_for  # noqa: E402

TOOLS = {"land_rule": lambda w: land_rules.land_rule(None, w), "shop_rule": shop_facts.shop_rule,
         "animal_facts": lambda w: animal_facts.say(None, w)}

# trouble -> (its tool, the start of its answer), from the probe after the fix
ROUTED = {
    'the fence charger is clicking but no shock': ('land_rule', 'An electric fence shorting or '),
    'the fence post is rotten': ('shop_rule', 'Replacing a rotted fence post:'),
    'the woven wire fence is sagging': ('shop_rule', 'Sagging woven wire: tighten fr'),
    'the corner post is leaning': ('land_rule', 'A loose fence post: dig around'),
    'the goats keep escaping': ('animal_facts', 'Keeping goats in: they test ev'),
    'the pasture is overgrazed': ('land_rule', 'An overgrazed pasture, or gras'),
    'the pasture is full of weeds': ('land_rule', 'Weeds in a pasture are a sign '),
    "the grass isn't growing in the pasture": ('land_rule', 'An overgrazed pasture, or gras'),
    "there's thistle in the pasture": ('land_rule', 'Weeds in a pasture are a sign '),
    'the pond is green with algae': ('land_rule', 'Algae in a pond comes from nut'),
    'the pond is low': ('land_rule', 'A pond going low: in summer mo'),
    'the pond is leaking': ('land_rule', 'A leaking farm pond: first rul'),
    'the pond has cattails everywhere': ('land_rule', 'Weeds in a pond: keep the edge'),
    'the hay got rained on': ('land_rule', 'Hay rained on in the windrow: '),
    'the hay bales are too wet': ('land_rule', 'Bales that are too wet (over a'),
    'the round bales are rotting on the bottom': ('land_rule', 'Round bales rotting on the bot'),
    'the field is too wet to cut': ('land_rule', 'A field too wet to cut or work'),
    'the hay field has bare spots': ('land_rule', 'Reseeding a pasture: a soil te'),
    'the water trough is green': ('land_rule', 'A green water trough: scrub it'),
    'the stock tank is leaking': ('land_rule', 'A leaking stock tank or trough'),
    'the cattle guard is full of dirt': ('land_rule', 'A cattle guard full of dirt st'),
    'the fence line is overgrown': ('land_rule', 'An overgrown fence line: cut t'),
    'the t-posts are pulling out': ('land_rule', 'T-posts pulling out are usuall'),
    'the gate latch is broken': ('land_rule', 'A broken gate latch: a chain w'),
}

# everyday sentences near the new routes, none a trouble
NEARBY = [
    'the electric fence is on',
    'the fence charger is new',
    'the fence post is set',
    'the corner post is in',
    'the goats are in the barn',
    'the pasture is green',
    'the pasture looks good',
    'the grass is growing fast',
    'the pond is full',
    'the pond is pretty',
    'the hay is in the barn',
    'the hay bales are stacked',
    'the round bales are delivered',
    'the field is cut',
    'the hay field looks good',
    'the water trough is full',
    'the stock tank is clean',
    'the cattle guard is installed',
    'the fence line is cleared',
    'the t-posts are in the truck',
    'the gate latch is new',
    'the bales are dry',
    'it rained on the garden',
    'the field is too big',
]


@pytest.mark.parametrize("said", sorted(ROUTED))
def test_each_fence_pasture_pond_or_hay_trouble_said_as_it_is_gets_its_answer(said):
    tool, head = ROUTED[said]
    assert _own_tool_for(SimpleNamespace(), said) == (tool, True)
    assert TOOLS[tool](said).startswith(head)


@pytest.mark.parametrize("said", NEARBY)
def test_everyday_sentences_near_a_fence_pasture_pond_or_hay_trouble_are_not_routed_to_it(said):
    assert _own_tool_for(SimpleNamespace(), said) not in {(t, True) for t in TOOLS}


def test_wet_bales_are_watched_for_heat_and_not_opened_hot():
    answer = land_rules.land_rule(None, "the hay bales are too wet")
    assert "probe thermometer" in answer and "don't open them yourself" in answer


def test_no_forty_seventh_sweep_answer_carries_a_dated_sweep_note():
    for said, (tool, _head) in ROUTED.items():
        assert "sweep, 20" not in TOOLS[tool](said)
