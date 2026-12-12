"""A seed saving sweep (2026-12-12): forty seed saving questions through whole turns; twenty-four had gone to the model, "how many plants do I need to save seeds?" was asked which crop for how many people, and "how do I start a seed library?" got the seed-starting lesson.

What it does: checks each now reaches its own answer in core/making_facts.py's `SEEDS` (fermenting tomato seed,
biennials, corn, sunflowers, herbs, flowers, heirloom, open-pollinated and hybrid seed, what crosses, isolation,
storing, drying, freezing and bugs, a seed library, seed potatoes, garlic, sweet potato slips, threshing and
winnowing, the easiest seeds, labels), that how many plants reaches its older row, and that the seed-starting lesson
stands aside for a seed library.
How: `_own_tool_for` for the route, `making_rule` for the answer, core/lesson_answer.find for the lesson.
"""
from types import SimpleNamespace

import pytest

import tools.cloud_tests as ct

ct.stub_missing()

from core.assistant_turn import _own_tool_for  # noqa: E402
from core.making_facts import making_rule  # noqa: E402

ROUTED = {
    'how do I ferment tomato seeds?': 'Fermenting tomato seeds',
    'how do I save carrot seeds?': 'Biennials (carrots, be',
    'how do I save onion seeds?': 'Biennials (carrots, be',
    'how do I save corn seeds?': 'Saving corn seed',
    'how do I save sunflower seeds?': 'Saving sunflower seeds',
    'how do I save herb seeds?': 'Saving herb seeds',
    'how do I save flower seeds?': 'Saving flower seeds',
    'what is an heirloom seed?': 'An heirloom seed is an',
    'what is open pollinated?': 'Open-pollinated means ',
    'what is a hybrid seed?': 'A hybrid (F1) seed is ',
    'can I save seeds from hybrid plants?': 'A hybrid (F1) seed is ',
    'what plants cross pollinate?': 'What crosses',
    'how far apart to plant squash to prevent crossing?': 'What crosses',
    'how do I isolate plants for seed saving?': 'Isolating plants for seed',
    'what is a biennial for seed saving?': 'Biennials (carrots, be',
    'how do I store seeds?': 'Storing seeds',
    'how do I dry seeds?': 'Drying seeds',
    'can I freeze seeds?': 'Storing seeds',
    'how do I keep bugs out of stored seeds?': 'Keeping bugs out of stored see',
    'how do I start a seed library?': 'Starting a seed library or swa',
    'how do I save potato seed?': 'Saving seed potatoes',
    'how do I save garlic for planting?': 'Saving garlic for planting',
    'how do I save sweet potato slips?': 'Sweet potato slips',
    'how do I collect wildflower seeds?': 'Saving flower seeds',
    'how do I winnow seeds?': 'Threshing and winnowing',
    'how do I thresh beans?': 'Threshing and winnowing',
    'what seeds are easiest to save?': 'The easiest seeds to save',
    'how do I label saved seeds?': 'Labelling saved seed',
    'how many plants do I need to save seeds?': 'How many plants to save seed from',
}


@pytest.mark.parametrize("said", sorted(ROUTED))
def test_each_seed_saving_question_gets_its_own_answer(said):
    assert _own_tool_for(SimpleNamespace(), said) == ("making_rule", True)
    assert making_rule(said).startswith(ROUTED[said])


def test_the_seed_starting_lesson_stands_aside_for_a_seed_library():
    from core import lesson_answer
    assert lesson_answer.reply(SimpleNamespace(), "how do I start a seed library?") is None
