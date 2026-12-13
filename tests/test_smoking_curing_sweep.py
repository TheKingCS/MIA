"""The smoking and curing sweep (2026-12-13): everyday smoking, curing and meat-keeping questions answered in code.

16 of 40 went to the model before, and "how do I make jerky?" got the preserving course's step on drying herbs and
fruit. Each question here must reach making_food through its route and start with the answer
core/kitchen_making.MEAT (or an older row) gives; jerky goes to core/kitchen_sums.jerky_time, which heats the meat to
160 F first.
"""

from types import SimpleNamespace

import pytest

from core import kitchen_making, kitchen_sums, lesson_answer
from core.assistant_turn import _own_tool_for

ANSWERS = {
    'how do I smoke a brisket?': 'Smoking meat to eat (hot smokin',
    'what wood should I use for smoking?': 'Woods for smoking: hickory and ',
    'what temperature should I smoke pork shoulder at?': 'Smoking a pork shoulder: the sm',
    'what is the stall when smoking meat?': "The stall: a big cut's inside t",
    'how do I make bacon at home?': 'Curing bacon (a pork belly, ski',
    'how do I cure bacon?': 'Curing bacon (a pork belly, ski',
    'what is pink curing salt?': 'Pink curing salt is ordinary sa',
    'how much curing salt do I use?': 'Curing salt for a dry cure: cur',
    'how do I make sausage?': 'Making fresh sausage: pork shou',
    'what is the fat ratio for sausage?': 'Fat for sausage: about 25 to 30',
    'how do I stuff sausage casings?': 'Stuffing sausage: rinse the sal',
    'how do I cold smoke cheese?': 'Cold smoking is smoke at under ',
    'is cold smoking meat safe?': 'Cold smoking is smoke at under ',
    'how do I build a smokehouse?': 'A smokehouse: a small wooden bu',
    'how do I brine a turkey?': 'Brining a turkey (wet): 1 cup k',
    'how do I dry brine a chicken?': 'Dry brining a chicken: about 1/',
    'how do I make a ham?': 'Curing a ham: two ways. A wet-c',
    'how do I make corned beef?': 'Corned beef: a brisket (or roun',
    'how do I make pastrami?': 'Pastrami: corned beef first (as',
    'how do I cure a pork belly?': 'Curing a pork belly (for bacon)',
    'how long does homemade bacon last?': 'Homemade bacon keeps about 1 to',
    'how do I make salami?': 'Salami is a fermented, dry-cure',
    'can I make prosciutto at home?': 'Prosciutto at home is possible ',
    'how do I age beef at home?': 'Aging beef: a whole carcass or ',
    'how do I process a deer?': 'Processing a deer: field dress ',
    'how do I butcher a chicken?': 'Processing a chicken: no feed f',
    'how do I butcher a pig?': 'Butchering a hog at home: wait ',
    'how do I package meat for the freezer?': 'Wrapping meat for the freezer: ',
    'how do I keep a smoker temperature steady?': 'Keeping a smoker steady: contro',
}


@pytest.mark.parametrize("question", sorted(ANSWERS))
def test_each_smoking_and_curing_question_is_answered_in_code(question):
    """Each sweep question routes to making_food and gets its own answer, never the model's."""
    assert _own_tool_for(SimpleNamespace(), question) == ("making_food", True)
    assert kitchen_making.making_food(None, question).startswith(ANSWERS[question])


def test_making_jerky_heats_it_first_and_skips_the_drying_lesson():
    """Making jerky routes to jerky_time, which says to heat it to 160 F, and the drying lesson steps aside."""
    for question in ("how do I make jerky?", "how do I make venison jerky safely?"):
        assert _own_tool_for(SimpleNamespace(), question) == ("jerky_time", True)
        assert lesson_answer.NOT_ASKS[("preserving", "freeze_dry")].search(question)
    assert "160 F" in kitchen_sums.jerky_time(SimpleNamespace(), "how do I make jerky?")


def test_salami_says_to_follow_a_tested_recipe():
    """Salami, a fermented dry-cured sausage, names its curing salt and a tested recipe, never improvising."""
    answer = kitchen_making.making_food(None, "how do I make salami?")
    assert "curing salt #2" in answer and "tested recipe" in answer
