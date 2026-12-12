"""A propagation sweep (2026-12-12): forty questions on growing mushrooms indoors, sprouts, microgreens, grafting, cuttings and trees from seed through whole turns; thirty-three had gone to the model.

What it does: checks each now reaches its own answer, in core/land_rules.py (`PROPAGATE`, checked first: oysters
on coffee grounds, white fuzz on a block, a still air box, fruiting humidity, sprouting in a jar, the seeds for it,
moldy sprouts, raw sprouts' risk, microgreens' fastest, falling over and their harvest, whip and
tongue and bud grafting, when to graft, collecting and storing scion wood, blueberry and willow cuttings, willow
water, air layering, dividing rhubarb, raspberries, apple seeds not true to type; a fig's cuttings,
grapes, a rootstock, a tree from seed and stratifying keep their older rows) or core/making_facts.py (the shiitake logs and
mushroom bags it already had), microgreens on a windowsill to core/crop_growing's; that "when do I harvest microgreens?" no longer gets "which crop?"; that the safety
rides on the answers (raw sprouts for the vulnerable, never a nightshade's sprouts, only the mushroom you grew); and
that a stump's sprouts and potatoes sprouting stay with their own rows.
How: `_own_tool_for` for the route, `land_rule` and `making_rule` for the answers.
"""
from types import SimpleNamespace

import pytest

import tools.cloud_tests as ct

ct.stub_missing()

from core.assistant_turn import _own_tool_for  # noqa: E402
from core.land_rules import land_rule  # noqa: E402
from core.making_facts import making_rule  # noqa: E402

LAND = {
    'can I grow mushrooms on coffee grounds?': 'Oyster mushrooms on coffee gro',
    'what is the white fuzz on my mushroom block?': 'White fuzz on a mushroom block',
    'how do I make a still air box for mushrooms?': 'A still air box: a clear plast',
    'what humidity do oyster mushrooms need?': 'Oyster mushrooms fruiting: hig',
    'how do I sprout seeds in a jar?': 'Sprouting in a jar: 1 to 2 tab',
    'which seeds are good for sprouting?': 'Seeds for sprouting: alfalfa, ',
    'how do I keep sprouts from going moldy?': 'Keeping sprouts from going mol',
    'are alfalfa sprouts safe to eat raw?': 'Raw sprouts carry a real food-',
    'what microgreens grow fastest?': 'Fastest microgreens: radish, m',
    'why are my microgreens falling over?': 'Microgreens falling over: if t',
    'what is whip and tongue grafting?': 'Whip and tongue grafting joins',
    'when is the best time to graft fruit trees?': 'When to graft fruit trees: ben',
    'how do I collect scion wood?': 'Collecting scion wood: in mid ',
    'how do I store scion wood until spring?': 'Storing scion wood until sprin',
    'what rootstock should I use for a small apple tree?': 'Choosing a rootstock: it sets ',
    'how do I bud graft a peach?': 'Bud grafting (chip or T-buddin',
    'how do I take cuttings from a fig?': 'Propagating a fig: in late win',
    'how do I root blueberry cuttings?': 'Rooting blueberry cuttings: in',
    'how do I propagate grapes from cuttings?': 'Propagating grapes from hardwo',
    'what is air layering?': 'Air layering roots a branch wh',
    'how do I divide rhubarb?': 'Dividing rhubarb: in early spr',
    'how do I propagate raspberries?': 'Propagating raspberries: they ',
    'how do I root a willow cutting?': 'Rooting willow: the easiest tr',
    'can I use willow water as rooting hormone?': 'Willow water as rooting hormon',
    'how do I start a tree from a seed?': 'Growing trees from seed: colle',
    'do apple seeds grow true to type?': "Apple seeds don't grow true: e",
    'how do I stratify tree seeds?': 'Growing trees from seed: colle',
    'when do I harvest microgreens?': 'Harvesting microgreens: most a',
}

MAKING = {
    'how do I inoculate logs with shiitake plugs?': 'Mushrooms on logs (shiitake th',
    'what kind of wood is best for shiitake logs?': 'Mushrooms on logs (shiitake th',
    'how do I force fruit a shiitake log?': 'Forcing shiitake logs to fruit',
    'why are my mushroom bags turning green?': 'Green on a mushroom bag or jar',
    "how do I grow lion's mane at home?": "Lion's mane: on supplemented h",
}


@pytest.mark.parametrize("question", sorted(LAND))
def test_each_growing_question_reaches_its_own_land_rule_answer(question):
    """Routed to land_rule, and answered by its own row."""
    assert _own_tool_for(SimpleNamespace(), question) == ("land_rule", True)
    assert land_rule(SimpleNamespace(), question).startswith(LAND[question])


def test_microgreens_on_a_windowsill_reach_the_older_growing_answer():
    """Growing microgreens was core/crop_growing's already; only the windowsill's words had gone to the model."""
    from core.crop_growing import grow_rule

    question = "how do I grow microgreens on a windowsill?"
    assert _own_tool_for(SimpleNamespace(), question) == ("grow_rule", True)
    assert grow_rule(SimpleNamespace(), question).startswith("Microgreens: a shallow tray")


@pytest.mark.parametrize("question", sorted(MAKING))
def test_each_mushroom_log_and_bag_question_reaches_making_rule(question):
    """Routed to making_rule, whose shiitake and mushroom-bag rows already had the answer."""
    assert _own_tool_for(SimpleNamespace(), question) == ("making_rule", True)
    assert making_rule(question).startswith(MAKING[question])


@pytest.mark.parametrize("question", ["how do I sprout seeds in a jar?", "are alfalfa sprouts safe to eat raw?",
                                      "how do I keep sprouts from going moldy?"])
def test_sprout_answers_say_who_should_eat_them_cooked(question):
    """Raw sprouts carry salmonella and E. coli: each sprout answer names the people who should eat them cooked."""
    assert "should eat them cooked" in land_rule(SimpleNamespace(), question)


def test_the_seeds_for_sprouting_rule_out_nightshades():
    """Tomato, potato, pepper and eggplant sprouts are toxic: the seed list says never."""
    assert "Never sprout tomato, potato" in land_rule(SimpleNamespace(), "which seeds are good for sprouting?")


@pytest.mark.parametrize("question", ["what is the white fuzz on my mushroom block?",
                                      "can I grow mushrooms on coffee grounds?"])
def test_mushroom_answers_say_to_eat_only_what_was_grown(question):
    """Something else coming up on a block or bed is never eaten."""
    assert "don't eat" in land_rule(SimpleNamespace(), question)


@pytest.mark.parametrize("question", ["what are stump sprouts?", "why are my potatoes sprouting?"])
def test_a_stump_or_a_potato_sprouting_never_gets_the_sprouting_jar(question):
    """The sprout rows need a jar, seeds, mold or eating in the words."""
    answer = land_rule(SimpleNamespace(), question) or ""
    assert "Sprouting in a jar" not in answer and "Raw sprouts" not in answer
