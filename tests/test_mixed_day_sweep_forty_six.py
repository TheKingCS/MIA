"""The forty-sixth mixed day sweep: fishing, hunting and game meat troubles said as they are.

What it is: the tests for a forty-sixth mixed sweep (2026-12-15), in which 29 of 30 fishing, hunting and game meat
troubles said as statements ("the fish are not biting", "the hide is starting to slip", "the jerky is too dry") went
to the model, five of them with an answer kitchen_making or truck_facts already had.
What it does: checks that each trouble has a route and its answer (new FISH rows in core/woods_rules.py for fish not
biting, tangling line, a jammed reel, snags, a frayed bowstring, arrows flying off, a trail camera, deer leaving a
feeder, a slipping hide, tangled decoys, leaking waders, boat and trolling motors and dying minnows; the sighting-in
and bait worm rows widened; new MEAT rows in core/kitchen_making.py for dry jerky, fishy fish, meat spoiled in a
cooler, dry sausage, salty bacon, lean ground venison and muddy duck); that a frayed bowstring isn't shot; and that
nearby everyday sentences (the fish are biting, the jerky is done) aren't routed.
How: `_own_tool_for` picks the tool and the tool's own function is called with the words; nothing touches the model.
"""

from types import SimpleNamespace

import pytest

import tools.cloud_tests as ct

ct.stub_missing()

from core import kitchen_making, truck_facts, woods_rules  # noqa: E402
from core.assistant_turn import _own_tool_for  # noqa: E402

TOOLS = {"woods_rule": lambda w: woods_rules.woods_rule(None, w),
         "making_food": lambda w: kitchen_making.making_food(None, w), "truck_rule": truck_facts.truck_rule}

# trouble -> (its tool, the start of its answer), from the probe after the fix
ROUTED = {
    'the deer meat tastes gamey': ('making_food', 'Gamey venison is mostly the fa'),
    'the venison is tough': ('making_food', "Venison tender: it's very lean"),
    'the jerky is too dry': ('making_food', 'Jerky too dry: it went too lon'),
    'the fish smells fishy': ('making_food', 'Fish that smells fishy: fresh '),
    'the fish are not biting': ('woods_rule', 'Fish not biting: change one th'),
    'my fishing line keeps tangling': ('woods_rule', 'Fishing line that keeps tangli'),
    'the reel is jammed': ('woods_rule', 'A jammed fishing reel: first c'),
    'the hook keeps snagging': ('woods_rule', "Hooks that keep snagging: you'"),
    'the scope is off': ('woods_rule', 'Sighting in a rifle: at a safe'),
    'the rifle is shooting high': ('woods_rule', 'Sighting in a rifle: at a safe'),
    'the bow string is fraying': ('woods_rule', "A frayed bowstring: don't shoo"),
    'the arrows are flying left': ('woods_rule', 'Arrows flying off one way: rul'),
    "the trail camera isn't working": ('woods_rule', "A trail camera that isn't work"),
    "the deer aren't coming to the feeder": ('woods_rule', 'Deer that stopped coming to a '),
    'the meat went bad in the cooler': ('making_food', 'Meat that went bad in a cooler'),
    'the hide is starting to slip': ('woods_rule', 'A hide starting to slip (hair '),
    'the sausage is too dry': ('making_food', 'Dry, crumbly sausage: too litt'),
    'the smoker temperature keeps dropping': ('making_food', 'A smoker for hot smoking runs '),
    'the bacon is too salty': ('making_food', 'Too-salty homemade bacon: slic'),
    'the decoys are tangled': ('woods_rule', 'Tangled decoy lines: unwrap on'),
    'my waders leak': ('woods_rule', 'Leaking waders: find it by tur'),
    "the boat motor won't start": ('woods_rule', "A boat motor that won't start:"),
    'the trolling motor is weak': ('woods_rule', 'A weak trolling motor is nearl'),
    'the boat trailer lights are out': ('truck_rule', 'Wiring trailer lights (a 4-pin'),
    'the minnows are dying': ('woods_rule', 'Minnows dying: they need cool '),
    'the worms are dying': ('woods_rule', 'Keeping bait worms alive: in a'),
    'the freezer burned the venison': ('making_food', "Preventing freezer burn: it's "),
    'the ground venison is too lean': ('making_food', "Ground venison too lean: it's "),
    'the duck tastes muddy': ('making_food', 'Duck that tastes muddy: diving'),
}

# everyday sentences near the new routes, none a trouble
NEARBY = [
    'the fish are biting today',
    'we caught a lot of fish',
    'the scope is mounted',
    'I bought a new scope',
    'the arrows came in the mail',
    'the trail camera got a picture of a buck',
    'the deer are coming to the feeder every night',
    'the hide is drying',
    'the decoys are in the truck',
    'my waders are in the garage',
    'the boat motor is running great',
    'the minnows are in the bucket',
    'the worms are in the fridge',
    'the jerky is done',
    'the bacon smells good',
    'the fish was delicious',
    'the meat is in the cooler',
    'the duck was good',
    'the sausage turned out great',
    'the venison was delicious',
    'the line at the store was long',
    'my reel is new',
    'the rifle is cleaned',
    'the bow is in the case',
    'the boat trailer is hitched',
    "I'm going fishing tomorrow",
]


@pytest.mark.parametrize("said", sorted(ROUTED))
def test_each_fishing_or_hunting_trouble_said_as_it_is_gets_its_answer(said):
    tool, head = ROUTED[said]
    assert _own_tool_for(SimpleNamespace(), said) == (tool, True)
    assert TOOLS[tool](said).startswith(head)


@pytest.mark.parametrize("said", NEARBY)
def test_everyday_sentences_near_a_fishing_or_hunting_trouble_are_not_routed_to_it(said):
    assert _own_tool_for(SimpleNamespace(), said) not in {(t, True) for t in TOOLS}


def test_a_frayed_bowstring_is_not_shot():
    assert "don't shoot it" in woods_rules.woods_rule(None, "the bow string is fraying")


def test_meat_spoiled_in_a_cooler_is_thrown_out_not_trimmed():
    assert "throw it out, don't trim it" in kitchen_making.making_food(None, "the meat went bad in the cooler")


def test_no_forty_sixth_sweep_answer_carries_a_dated_sweep_note():
    for said, (tool, _head) in ROUTED.items():
        assert "sweep, 20" not in TOOLS[tool](said)
