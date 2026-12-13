"""A small stock sweep (2026-12-11): forty questions about rabbits, ducks, turkeys, quail, guineas and geese through whole turns; twenty-eight had gone to the model.

What it does: checks each now reaches core/animal_facts.py with its own answer (`STOCK` first: feeding each kind,
sexing rabbits and ducks, GI stasis, rabbits in the heat, a colony, meat breeds, ducks in winter and the best layers,
a limp, angel wing, heat lamps, turkeys laying, turkeys with chickens, blackhead, quail space, guineas, guard geese,
predators; and the older profiles, space table, breeding and turkey answers; how long to raise a turkey is `FOWL_TWO`'s
butcher-age answer since a poultry sweep, 2026-12-13), that none of them is a gestation or
"which animal?", that GI stasis is called an emergency, and that feeding a rabbit to a dog isn't the rabbit's own
feeding. How: `_own_tool_for` for the route, `say` for the answer.
"""
from types import SimpleNamespace

import pytest

import tools.cloud_tests as ct

ct.stub_missing()

from core.animal_facts import say  # noqa: E402
from core.assistant_turn import _own_tool_for  # noqa: E402

ROUTED = {
    "how many rabbits should I start with?": "Rabbits: meat (about",
    "how big should a rabbit hutch be?": "A rabbit needs",
    "what do rabbits eat?": "Feeding rabbits: unlimited",
    "how often can rabbits breed?": "Breeding rabbits: does",
    "how do I sex a rabbit?": "Sexing a rabbit:",
    "what is gi stasis in rabbits?": "GI stasis is",
    "how do I keep rabbits cool in summer?": "Keeping rabbits cool:",
    "what is a rabbit colony?": "A rabbit colony",
    "what are the best meat rabbit breeds?": "Meat rabbit breeds:",
    "how many ducks should I get?": "Ducks: eggs (many",
    "what do ducks eat?": "Feeding ducks: a",
    "how do I keep ducks warm in winter?": "Ducks in winter:",
    "what is the best laying duck?": "The best laying",
    "how do I sex ducks?": "Sexing ducks: by",
    "why is my duck limping?": "A limping duck:",
    "what is angel wing in ducks?": "Angel wing: a",
    "do ducks need a heat lamp?": "Grown ducks, geese",
    "when do turkeys start laying?": "Turkeys start laying",
    "what do turkeys eat?": "Feeding turkeys: poults",
    "can turkeys live with chickens?": "Turkeys with chickens:",
    "what is blackhead in turkeys?": "Blackhead (histomoniasis) is",
    # how long, asked outright, gets the butcher-age answer (a poultry sweep, 2026-12-13)
    "how long to raise a turkey for meat?": "Raising a turkey to butcher: br",
    "how much space do quail need?": "Quail (Coturnix) need",
    "what do quail eat?": "Feeding quail: a",
    "how many guinea fowl should I get?": "Guinea fowl: get",
    "do geese make good guard animals?": "Geese as guards:",
    "what do geese eat?": "Feeding geese: mostly",
    "how do I keep predators away from my birds?": "Keeping predators off"
}


@pytest.mark.parametrize("said", sorted(ROUTED))
def test_each_small_stock_question_gets_its_own_answer(said):
    assert _own_tool_for(SimpleNamespace(), said) == ("animal_facts", True)
    answer = say(SimpleNamespace(), said)
    assert answer.startswith(ROUTED[said])
    assert " carries about " not in answer and not answer.startswith("Which animal?")


def test_gi_stasis_is_an_emergency():
    assert "emergency" in say(None, "what is gi stasis in rabbits?")


def test_feeding_a_rabbit_to_a_dog_is_not_the_rabbits_own_feeding():
    assert not say(None, "how much should I feed my rabbit to my dog?").startswith("Feeding rabbits")
