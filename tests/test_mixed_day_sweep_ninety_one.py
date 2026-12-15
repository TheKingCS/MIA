"""The ninety-first mixed day sweep: greens, the cabbage family, beans and peas said as they are.

What it is: the tests for a ninety-first mixed sweep (2026-12-15), in which 28 of 30 troubles with greens, the
cabbage family, beans and peas said as statements ("the spinach went to seed", "the broccoli heads are tiny", "the pole
beans won't climb") went to the model, several with an answer MIA already had (cabbage worms, a split cabbage, aphids,
slugs, stringy beans, holes in bean leaves, powdery mildew, loose Brussels sprouts).
What it does: checks that each has a route and its answer (GARDEN_SEASON rows in core/crop_growing.py for spinach and
bok choy bolting, little green worms, tiny broccoli, purple and brown cauliflower, collard holes, spicy arugula, chard
spots, beanless plants, bean rust, Mexican bean beetles, peas that stop, yellow, toughen or rot, pole beans, limas and
hollow celery); that salads, soups, chips and cauliflower rice get none of the plant answers; and that nearby everyday
sentences aren't routed to them.
How: `_own_tool_for` picks the tool and the tool's function is called with the words; nothing touches the model.
"""

from types import SimpleNamespace

import pytest

import tools.cloud_tests as ct

ct.stub_missing()

from core import crop_growing, garden_trouble, land_rules  # noqa: E402
from core.assistant_turn import _own_tool_for  # noqa: E402

# each tool's function, called the way the turn calls it
TOOLS = {
    "grow_rule": lambda said: crop_growing.grow_rule(None, said),
    "garden_trouble": lambda said: garden_trouble.trouble(said),
    "land_rule": lambda said: land_rules.land_rule(None, said),
}

# sentence -> (its tool, the start of its answer), from the probe after the fix
ROUTED = {
    'the lettuce is bitter': ('garden_trouble', 'Bitter lettuce: heat and long '),
    'the lettuce bolted': ('garden_trouble', 'Bitter lettuce: heat and long '),
    'the spinach went to seed': ('grow_rule', 'Spinach going to seed: long da'),
    'the kale has little green worms': ('grow_rule', 'Little green worms on kale and'),
    'the cabbage worms are back': ('garden_trouble', 'Cabbage worms (green caterpill'),
    'the broccoli heads are tiny': ('grow_rule', 'Tiny broccoli heads (buttoning'),
    'the broccoli flowered before I picked it': ('garden_trouble', 'Broccoli flowering: it was lef'),
    'the cauliflower turned purple': ('grow_rule', 'Cauliflower turning purple or '),
    'the cauliflower heads are brown': ('grow_rule', 'Brown cauliflower heads: sunbu'),
    'the cabbage heads split': ('garden_trouble', 'A split cabbage took up a lot '),
    'the brussels sprouts are loose': ('grow_rule', 'Small Brussels sprouts: they n'),
    'the kale has aphids': ('garden_trouble', 'Aphids: knock them off with a '),
    'the collards have holes in the leaves': ('grow_rule', 'Holes in collard leaves: ragge'),
    'the arugula is too spicy': ('grow_rule', 'Arugula gets spicy and bitter '),
    'the swiss chard has spots': ('grow_rule', 'Spots on chard leaves: small r'),
    'the lettuce has slugs': ('garden_trouble', 'Slugs: lay boards or overturne'),
    'the bean plants have no beans': ('grow_rule', 'Bean plants with no beans: hea'),
    'the beans are stringy': ('garden_trouble', 'Tough, stringy beans were left'),
    'the bean leaves have holes': ('garden_trouble', 'Holes in bean leaves, by the c'),
    'the bean leaves have rust spots': ('grow_rule', 'Bean rust (reddish-brown powde'),
    'the beans have mexican bean beetles': ('grow_rule', 'Mexican bean beetles: copper b'),
    'the peas stopped producing': ('grow_rule', 'Peas that stopped producing: h'),
    'the pea vines turned yellow': ('grow_rule', 'Pea vines turning yellow: from'),
    'the peas have powdery mildew': ('garden_trouble', 'Powdery mildew (white powder o'),
    'the snap peas are tough': ('grow_rule', 'Tough snap peas were picked to'),
    'the pea seeds rotted in the ground': ('grow_rule', 'Pea seeds rotting in the groun'),
    "the pole beans won't climb": ('grow_rule', "Pole beans that won't climb: t"),
    "the lima beans won't set pods": ('grow_rule', 'Lima beans not setting pods: h'),
    'the bok choy bolted': ('grow_rule', 'Bok choy bolting: long days, h'),
    'the celery is hollow': ('grow_rule', 'Hollow or tough celery: too li'),
}

# everyday sentences near the new routes, none a greens, bean or pea trouble
NEARBY = [
    'the kale salad is bitter',
    'the kale chips are too spicy',
    'the arugula pesto is bitter',
    'the celery soup is stringy',
    'the frozen cauliflower turned brown',
    'the cauliflower rice is brown',
    'the broccoli soup is too thin',
    'my car has rust spots',
    'the truck bed has rust',
    'the gate has rust spots',
    'the dog has spots',
    'the kid has spots on his face',
    'the canned beans are tough',
    'the meat is stringy',
    'the coffee beans are stale',
    'the pea gravel is washing away',
    'the dog peed on the rug',
    'the walls are hollow',
    'the door sounds hollow',
    'the chocolate went to seed',
    'my phone stopped producing sound',
    'the cow stopped producing milk',
    'the hens stopped producing eggs',
    "the vines won't climb the fence",
    "the kids won't climb the ladder",
    'the ladder is too thin',
    'the worms are in the compost',
    'the green worms are in the compost',
    'the potatoes rotted in the ground',
]


@pytest.mark.parametrize("said", sorted(ROUTED))
def test_each_squash_or_melon_trouble_said_as_it_is_gets_its_answer(said):
    tool, head = ROUTED[said]
    assert _own_tool_for(SimpleNamespace(), said) == (tool, True)
    assert TOOLS[tool](said).startswith(head)


@pytest.mark.parametrize("said", NEARBY)
def test_everyday_sentences_near_a_squash_or_melon_trouble_are_not_routed_to_its_answer(said):
    assert _own_tool_for(SimpleNamespace(), said) not in {(tool, True) for tool in TOOLS}


@pytest.mark.parametrize("said", ["the kale salad is bitter", "the kale chips are too spicy",
                                  "the arugula pesto is bitter", "the celery soup is stringy",
                                  "the frozen cauliflower turned brown", "the cauliflower rice is brown"])
def test_salads_soups_and_dishes_get_no_greens_plant_answer(said):
    answer = crop_growing.grow_rule(None, said) or ""
    assert not answer.startswith(("Arugula gets", "Hollow or tough celery", "Brown cauliflower", "Cauliflower turning"))


def test_no_ninety_first_sweep_answer_carries_a_dated_sweep_note():
    for said, (tool, _head) in ROUTED.items():
        assert "sweep, 20" not in TOOLS[tool](said)
