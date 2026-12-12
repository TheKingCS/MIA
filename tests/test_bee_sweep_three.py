"""A bee sweep three (2026-12-12): forty beekeeping and honey questions through whole turns; nineteen had gone to the model.

What it does: checks each now reaches core/animal_facts.py's `BEES_TWO` (or an older bee row, widened) with its own answer (capped honey and its
moisture, bottling and creamed honey, an inspection, the smoker, a laying worker, signs of swarming, an alcohol wash,
oxalic acid, wax moths, fondant and feeding in winter, supers, a queen excluder, robbing, a sting, combining hives, a
hive's site, a bee waterer); that an allergic sting says call your emergency number, that oxalic acid says a
respirator and the label, and that winter feeding is fondant, not syrup.
How: `_own_tool_for` for the route, `say` for the answer.
"""
from types import SimpleNamespace

import pytest

import tools.cloud_tests as ct

ct.stub_missing()

from core.animal_facts import say  # noqa: E402
from core.assistant_turn import _own_tool_for  # noqa: E402

ROUTED = {
    'how do I tell if honey is capped?': 'Capped honey: the',
    'what is the moisture content of honey?': "Honey's moisture: 18.6%",
    'how do I bottle honey?': 'Bottling honey: strain',
    'how do I make creamed honey?': 'Creamed honey: liquid',
    'how do I inspect a hive?': 'Inspecting a hive:',
    'how do I use a smoker for bees?': 'Using a smoker:',
    'what does a laying worker mean?': 'A laying worker:',
    'how do I tell if bees are getting ready to swarm?': 'Signs a hive',
    'how do I do an alcohol wash for mites?': 'A mite count',
    'how do I treat varroa with oxalic acid?': 'Oxalic acid kills',
    'how do I keep wax moths out?': 'Wax moths: their',
    'what is fondant for bees?': 'Syrup is for',
    'how many supers do I need?': 'Supers: a strong',
    'what is a queen excluder?': 'A queen excluder',
    'why are my bees robbing?': 'Robbing: bees from',
    'what do I do if I get stung?': 'A bee sting:',
    'how do I combine two hives?': 'Combining two hives',
    'where should I put a beehive?': 'Siting a beehive:',
    'how do I make a bee waterer?': 'A bee waterer:',
    'how do I feed bees in winter?': 'Syrup is for',
    'how do I light a smoker?': 'Using a smoker:',
    'how do I stop robbing?': 'Robbing: bees from',
}


@pytest.mark.parametrize("said", sorted(ROUTED))
def test_each_bee_question_gets_its_own_answer(said):
    assert _own_tool_for(SimpleNamespace(), said) == ("animal_facts", True)
    assert say(None, said).startswith(ROUTED[said])


def test_an_allergic_sting_is_an_emergency_and_oxalic_acid_needs_a_respirator():
    assert "call your emergency number now" in say(None, "what do I do if I get stung?")
    said = say(None, "how do I treat varroa with oxalic acid?")
    assert "respirator" in said and "label" in said


def test_winter_feeding_is_fondant_not_syrup_and_syrup_keeps_its_own_answer():
    assert "In winter, fondant" in say(None, "how do I feed bees in winter?")
    assert say(None, "how do I feed my bees sugar syrup?").startswith("Feeding bees sugar syrup")
