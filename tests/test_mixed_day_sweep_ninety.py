"""The ninetieth mixed day sweep: tomatoes, peppers and eggplant said as they are.

What it is: the tests for a ninetieth mixed sweep (2026-12-15), in which 27 of 30 tomato, pepper and eggplant
troubles said as statements ("the tomato plants are all leaves and no fruit", "the jalapenos aren't hot", "the
tomatillos are empty husks") went to the model, several with an answer MIA already had (blossom end rot, ripening,
hornworms, yellowing from the bottom, splitting cherry tomatoes, leggy seedlings, pepper flowers falling).
What it does: checks that each has a route and its answer (GARDEN_SEASON rows in core/crop_growing.py for no fruit,
dropping flowers, yellow shoulders, white insides, purple stems, mealy fruit, a fallen plant, soft spots, small
peppers, curling pepper leaves, holes, mild jalapenos, thin walls, eggplant flowers, flea beetles, bitter and small
eggplant, empty tomatillos and dropping ground cherries); that sauces, salsa and eggplant dishes get none of the plant
answers; and that nearby everyday sentences aren't routed to them.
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
    'the tomatoes are cracking': ('garden_trouble', 'Tomatoes split when a lot of w'),
    'the tomato leaves are curling': ('garden_trouble', 'Tomato leaves curling: upward '),
    'the tomatoes have blossom end rot': ('garden_trouble', 'Blossom end rot (a dark, sunke'),
    "the tomatoes won't turn red": ('garden_trouble', "Tomatoes that won't ripen: hea"),
    'the tomato plants are all leaves and no fruit': ('grow_rule', 'Tomato plants all leaves and n'),
    'the tomato flowers are dropping': ('grow_rule', 'Tomato flowers dropping: the u'),
    'the tomatoes have yellow shoulders': ('grow_rule', 'Yellow or green shoulders on t'),
    'the tomato leaves have black spots on the bottom': ('garden_trouble', 'Black spots on tomatoes: on th'),
    'the tomato hornworms are back': ('garden_trouble', 'Big bites gone from tomato lea'),
    'the tomatoes have white spots inside': ('grow_rule', 'White, hard spots inside tomat'),
    'the tomato stems are purple': ('grow_rule', 'Purple tomato stems or leaf un'),
    'the tomatoes are mealy': ('grow_rule', 'Mealy, bland tomatoes: picked '),
    'the cherry tomatoes are splitting': ('land_rule', 'Fruit splitting: uneven water.'),
    'the tomato seedlings are leggy': ('grow_rule', 'Leggy seedlings want more ligh'),
    'the tomato plant fell over': ('grow_rule', 'A tomato plant that fell over:'),
    "the peppers aren't turning red": ('garden_trouble', "Peppers that won't turn red: p"),
    'the peppers have soft spots': ('grow_rule', 'Soft spots on peppers: a pale,'),
    'the pepper flowers fall off': ('grow_rule', 'Peppers not setting fruit: hea'),
    'the peppers are small': ('grow_rule', 'Small peppers: too many fruits'),
    'the pepper leaves are curling': ('grow_rule', 'Pepper leaves curling: look un'),
    'the peppers have holes': ('grow_rule', 'Holes in peppers: a small roun'),
    "the jalapenos aren't hot": ('grow_rule', "Jalapenos that aren't hot: lot"),
    'the bell peppers are thin walled': ('grow_rule', 'Thin-walled bell peppers: pick'),
    'the eggplant flowers drop': ('grow_rule', 'Eggplant flowers dropping: hea'),
    'the eggplant leaves have tiny holes': ('grow_rule', 'Tiny holes in eggplant leaves '),
    'the eggplants are bitter': ('grow_rule', 'Bitter eggplant was picked too'),
    'the eggplants are small and hard': ('grow_rule', 'Small, hard eggplants: cold (t'),
    'the tomatillos are empty husks': ('grow_rule', 'Empty tomatillo husks: they we'),
    'the ground cherries are dropping': ('grow_rule', 'Ground cherries dropping is ho'),
    'the tomato leaves are turning yellow from the bottom': ('garden_trouble', 'Yellowing tomato leaves, by wh'),
}

# everyday sentences near the new routes, none a tomato, pepper or eggplant trouble
NEARBY = [
    'the tomato sauce is too thin',
    'the salsa is too spicy',
    'the stuffed peppers are mushy',
    'the roasted peppers have soft spots',
    'the soup tastes bitter',
    'the pepper spray is empty',
    'my car fell over',
    'the fence fell over',
    'the ladder fell over',
    "the kid's flowers are dropping",
    'the orchid flowers are dropping',
    'the rose leaves are curling',
    "the dog's ear has holes",
    'the jeans have holes',
    'my socks have holes',
    'the stem of the glass broke',
    'the canned tomatoes are mealy',
    'the apples are mealy',
    'the bread is bitter',
    'the coffee is bitter',
    'the ground is frozen',
    'the cherries are dropping',
    'the cherry tree is dropping fruit',
    'the shoulders of the road are soft',
    'my shoulders are sore',
    'the tomato juice is thin',
    'the pizza has white spots',
    'the cheese has white spots inside',
]


@pytest.mark.parametrize("said", sorted(ROUTED))
def test_each_squash_or_melon_trouble_said_as_it_is_gets_its_answer(said):
    tool, head = ROUTED[said]
    assert _own_tool_for(SimpleNamespace(), said) == (tool, True)
    assert TOOLS[tool](said).startswith(head)


@pytest.mark.parametrize("said", NEARBY)
def test_everyday_sentences_near_a_squash_or_melon_trouble_are_not_routed_to_its_answer(said):
    assert _own_tool_for(SimpleNamespace(), said) not in {(tool, True) for tool in TOOLS}


@pytest.mark.parametrize("said", ["the tomato sauce is too thin", "the salsa is too spicy",
                                  "my eggplant parmesan is bitter", "the stuffed peppers are mushy",
                                  "the canned tomatoes are mealy", "the flea beetles are on the radishes"])
def test_sauces_dishes_and_other_crops_get_no_tomato_pepper_or_eggplant_plant_answer(said):
    answer = crop_growing.grow_rule(None, said) or ""
    assert not answer.startswith(("Mealy, bland", "Soft spots on peppers", "Bitter eggplant", "Tiny holes in eggplant"))


def test_no_ninetieth_sweep_answer_carries_a_dated_sweep_note():
    for said, (tool, _head) in ROUTED.items():
        assert "sweep, 20" not in TOOLS[tool](said)
