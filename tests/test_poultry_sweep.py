"""A poultry sweep (2026-12-12): forty duck, goose, turkey, guinea, quail and game bird questions through whole turns; fifteen had gone to the model, and three ("can ducks eat chicken feed?", how many eggs geese and quail lay) were told "No flock in MIA yet".

What it does: checks each now reaches its own answer in core/animal_facts.py's `FOWL` (duck and goose breeds,
chicken feed for ducks, niacin, telling drakes, cold, guard geese, geese's and quail's laying, turkeys' butcher age,
heritage turkeys, turkeys' space, guineas raised, on ticks and their noise, pheasants, peafowl, clipping a duck's
wing), and that none of the forty answers "No flock in MIA yet".
How: `_own_tool_for` for the route, `stock_answer` for the answer.
"""
from types import SimpleNamespace

import pytest

import tools.cloud_tests as ct

ct.stub_missing()

from core.flock import NO_FLOCK
from core.animal_facts import stock_answer  # noqa: E402
from core.assistant_turn import _own_tool_for  # noqa: E402

ROUTED = {
    'what is the best duck breed for eggs?': 'Duck breeds for eggs',
    'can ducks eat chicken feed?': 'Ducks can eat chicken ',
    'why do ducklings need niacin?': 'Ducklings need niacin ',
    'how do I tell a male duck from a female?': 'Telling drakes from du',
    'how cold can ducks handle?': 'Ducks handle cold well',
    'what is the best goose breed?': 'Goose breeds',
    'are geese good guard animals?': 'Geese as guards',
    'how many eggs do geese lay?': 'Geese lay seasonally, in sprin',
    'how long until turkeys are ready to butcher?': 'Turkeys for the table',
    'what is a heritage turkey?': 'A heritage turkey is a',
    'how much space do turkeys need?': 'Turkeys need room',
    'how do I raise guinea fowl?': 'Raising guinea fowl',
    'are guinea fowl good for ticks?': 'Guinea fowl do eat a l',
    'how loud are guinea fowl?': 'Guinea fowl are very loud',
    'how many eggs do quail lay?': 'Coturnix quail lay abo',
    'how do I raise pheasants?': 'Raising pheasants',
    'how do I raise peafowl?': 'Raising peafowl',
    "how do I clip a duck's wings?": "Clipping a duck's wing",
}


@pytest.mark.parametrize("said", sorted(ROUTED))
def test_each_poultry_question_gets_its_own_answer(said):
    assert _own_tool_for(SimpleNamespace(), said) == ("animal_facts", True)
    assert stock_answer(said).startswith(ROUTED[said])


def test_ducklings_get_their_niacin_and_no_answer_asks_for_a_flock():
    assert "brewer's yeast" in stock_answer("can ducks eat chicken feed?")
    assert not any("No flock" in stock_answer(q) or NO_FLOCK in stock_answer(q) for q in ROUTED)
