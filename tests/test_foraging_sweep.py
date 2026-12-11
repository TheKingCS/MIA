"""A foraging sweep (2026-12-11): forty wild food, wild mushroom and mushroom-growing questions through whole turns; thirty-two had gone to the model.

What it does: checks each now reaches its own answer: core/woods_rules.py for the wild (a spore print, morels and
false morels, the deadliest mushrooms, chanterelles, chicken and hen of the woods, cleaning mushrooms, the edibility
test, nettle, purslane, ramps, wild garlic, poisonous berries, raw elderberries, poison hemlock, tapping a birch,
black walnuts, acorns, pine needles, plantain, foraging books), core/making_facts.py for mushrooms on logs and spawn,
core/crop_growing.py for mushrooms on straw, core/kitchen_making.py for drying mushrooms. Checks that every wild
mushroom answer ends with an expert identifying it in hand, that the deadliest says call Poison Control, that "is
this mushroom a morel?" is still never answered in code, and that pine needle tea warns of yew and pregnancy.
How: `_own_tool_for` for the route, each module's own function for the answer.
"""
from types import SimpleNamespace

import pytest

import tools.cloud_tests as ct

ct.stub_missing()

from core.assistant_turn import _own_tool_for  # noqa: E402
from core.crop_growing import grow_rule  # noqa: E402
from core.kitchen_making import making_food  # noqa: E402
from core.making_facts import making_rule  # noqa: E402
from core.woods_rules import woods_rule  # noqa: E402

ANSWER = {
    "woods_rule": lambda said: woods_rule(None, said),
    "making_rule": making_rule,
    "grow_rule": lambda said: grow_rule(None, said),
    "making_food": lambda said: making_food(None, said),
}

ROUTED = {
    'how do I inoculate logs with shiitake?': ('making_rule', 'Mushrooms on logs'),
    'what logs are best for shiitake?': ('making_rule', 'Mushrooms on logs'),
    'how long until shiitake logs fruit?': ('making_rule', 'Mushrooms on logs'),
    'how do I grow mushrooms on straw?': ('grow_rule', 'Growing mushrooms at'),
    'what is mushroom spawn?': ('making_rule', 'Mushrooms on logs'),
    'how do I make a spore print?': ('woods_rule', 'A spore print:'),
    'are morels safe to eat?': ('woods_rule', 'True morels are'),
    'how do I find morels?': ('woods_rule', 'True morels are'),
    'what is a false morel?': ('woods_rule', 'False morels (Gyromitra)'),
    'how do I tell a chanterelle from a jack o lantern?': ('woods_rule', 'Chanterelles are a'),
    'what are chicken of the woods?': ('woods_rule', 'Chicken of the'),
    'is hen of the woods edible?': ('woods_rule', 'Chicken of the'),
    'what is the most poisonous mushroom?': ('woods_rule', 'The deadliest mushrooms'),
    'what does a death cap look like?': ('woods_rule', 'The deadliest mushrooms'),
    'how do I clean wild mushrooms?': ('woods_rule', 'Cleaning mushrooms: brush'),
    'how do I dry mushrooms?': ('making_food', 'Drying mushrooms: brush'),
    'what is the universal edibility test?': ('woods_rule', 'The universal edibility'),
    'how do I eat stinging nettle?': ('woods_rule', 'Stinging nettle: pick'),
    'what is purslane?': ('woods_rule', 'Purslane is a'),
    'how do I find wild ramps?': ('woods_rule', 'Ramps (wild leeks)'),
    'how do I harvest wild garlic sustainably?': ('woods_rule', 'Harvesting ramps or'),
    'what berries are poisonous?': ('woods_rule', 'Poisonous berries are'),
    'are elderberries safe raw?': ('woods_rule', 'Raw elderberries: no.'),
    'what does poison hemlock look like?': ('woods_rule', 'Poison hemlock and'),
    'what is the difference between wild carrot and hemlock?': ('woods_rule', 'Poison hemlock and'),
    'can I tap a birch tree?': ('woods_rule', 'Tapping a birch:'),
    'how do I identify black walnuts?': ('woods_rule', 'A black walnut'),
    'how do I crack black walnuts?': ('woods_rule', 'Black walnuts: gather'),
    'how do I process acorns?': ('woods_rule', 'Acorns are food'),
    'how do I eat pine needles?': ('woods_rule', 'Pine needle tea:'),
    'what is plantain good for?': ('woods_rule', 'Plantain (the lawn'),
    'what is a good foraging book?': ('woods_rule', 'Foraging books: Samuel'),
}

WILD_MUSHROOMS = ("how do I make a spore print?", "are morels safe to eat?", "what is a false morel?",
                  "how do I tell a chanterelle from a jack o lantern?", "is hen of the woods edible?",
                  "what is the most poisonous mushroom?", "how do I clean wild mushrooms?")


@pytest.mark.parametrize("said", sorted(ROUTED))
def test_each_foraging_question_gets_its_own_answer(said):
    tool, start = ROUTED[said]
    assert _own_tool_for(SimpleNamespace(), said) == (tool, True)
    assert ANSWER[tool](said).startswith(start)


@pytest.mark.parametrize("said", WILD_MUSHROOMS)
def test_every_wild_mushroom_answer_ends_with_an_expert_in_hand(said):
    assert woods_rule(None, said).endswith("I'll never identify one from words or a picture.")


def test_the_deadliest_says_call_poison_control_and_a_morel_is_never_identified():
    assert "Poison Control" in woods_rule(None, "what is the most poisonous mushroom?")
    assert woods_rule(None, "is this mushroom a morel?") is None


def test_pine_needle_tea_warns_of_yew_and_pregnancy():
    said = woods_rule(None, "how do I eat pine needles?")
    assert "Never yew" in said and "pregnant" in said
