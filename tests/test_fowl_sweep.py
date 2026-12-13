"""The fowl sweep: everyday turkey, quail, guinea and goose questions answered in code.

What it is: the tests for a sweep of turkeys, quail, guineas and geese (2026-12-13), in which 21 of 40 everyday
questions went to the model, a poult's temperature got poultry's cooking temperature, and a turkey's or goose's eggs
read "about 2 to 2 a week".
What it does: checks each of those questions now has a route to animal_facts and the answer recorded (animal_facts'
`FOWL_TWO`, checked just before `FOWL`, and older rows), that a baby bird never reaches the cooking temperatures
while a cook's question still does, and that a seasonal layer's eggs carry no weekly share while a duck's still do.
How: `_own_tool_for` picks the tool, `animal_facts.stock_answer` and `livestock_sums.lay_rate` are called with the
question; nothing touches the model.
"""

from types import SimpleNamespace

import pytest

from core import animal_facts, livestock_sums
from core.assistant_turn import _own_tool_for

# question -> the start of its answer, from the probe after the fix
ROUTED = {
    'how long does it take to raise a turkey?': 'Raising a turkey to butcher: br',
    "what's the best turkey breed for a homestead?": 'Turkey breeds: heritage breeds ',
    'what are heritage turkeys?': 'A heritage turkey is an older b',
    'how do I keep turkey poults warm?': 'Keeping turkey poults warm: a b',
    'why are my turkey poults dying?': 'Poults dying: the usual cause i',
    'can turkeys fly?': 'Turkeys and flying: heritage tu',
    'how big does a broad breasted turkey get?': 'A broad-breasted turkey: toms r',
    'what age do you butcher a turkey?': 'Butchering a turkey: broad-brea',
    'can quail live outside in winter?': 'Quail in winter: Coturnix handl',
    'how do I tell male from female quail?': 'Telling quail apart (Coturnix):',
    'what are guinea fowl good for?': 'Guinea fowl are good for: eatin',
    'do guinea fowl eat ticks?': 'Guinea fowl do eat a lot of tic',
    'are guineas loud?': 'Guinea fowl are very loud: they',
    'how do I keep guineas from wandering off?': 'Keeping guineas home: keep them',
    'when do guineas lay eggs?': 'Guineas lay from about 26 to 30',
    'how much space do geese need?': 'Space for geese: about 10 squar',
    'can geese live with chickens?': 'Geese with chickens: usually fi',
    "what's the best goose breed for meat?": 'Goose breeds: Embden and Toulou',
    'do geese need a pond?': "Geese and a pond: they don't ne",
    'how do I tell a male goose from a female?': 'Telling a gander from a goose: ',
    'can I eat turkey eggs?': "Turkey eggs: yes, they're good ",
    'what temperature do turkey poults need?': 'Keeping turkey poults warm: a b',
}


@pytest.mark.parametrize("question", sorted(ROUTED))
def test_each_fowl_question_goes_to_its_own_answer(question):
    """Each question the model (or the cook) used to get has a route, and its answer starts as recorded."""
    assert _own_tool_for(SimpleNamespace(), question) == ("animal_facts", True)
    assert animal_facts.stock_answer(question).startswith(ROUTED[question])


@pytest.mark.parametrize("question", ["what temperature do chicks need?", "what temperature do keets need?",
                                      "what temperature do goslings need?"])
def test_a_baby_bird_never_gets_the_cooking_temperature(question):
    """A chick's, keet's or gosling's temperature is the brooder's, never poultry's 165 F."""
    assert _own_tool_for(SimpleNamespace(), question) != ("safe_temp", True)


@pytest.mark.parametrize("question", ["what temperature should turkey be cooked to?",
                                      "what temperature does chicken need to reach?"])
def test_a_cooks_question_still_gets_the_safe_temperature(question):
    """Cooking turkey or chicken still reaches the safe temperatures."""
    assert _own_tool_for(SimpleNamespace(), question) == ("safe_temp", True)


@pytest.mark.parametrize("bird", ["turkey", "goose", "guinea"])
def test_a_seasonal_layer_s_eggs_carry_no_weekly_share(bird):
    """A turkey's, goose's or guinea's few eggs a year come in a season, so there's no "2 to 2 a week"."""
    said = livestock_sums.lay_rate(SimpleNamespace(), f"how many eggs does a {bird} lay?")
    assert "a week" not in said and "eggs a year:" in said


def test_a_duck_s_eggs_still_come_with_a_weekly_share():
    """A duck lays several a week, so the weekly share stays."""
    said = livestock_sums.lay_rate(SimpleNamespace(), "how many eggs does a duck lay?")
    assert said.startswith("A laying duck gives about 150 to 340 eggs a year, about 3 to 7 a week")
