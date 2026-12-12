"""A second bee sweep (2026-12-11): forty beekeeping questions through whole turns; twenty-eight had gone to the model.

What it does: checks each now reaches core/animal_facts.py (`BEES_HOW` first, and the older bee answers) with its own
answer (how many hives, equipment, a package, a nuc, inspections, a smoker, the queen, queenless, requeening,
preventing swarms, mite timing and tests, oxalic acid, feeding and winter stores, dying hives, robbing, harvesting,
straining, crystallized honey, beeswax, ants, wax moths, small hive beetle, foulbrood, stings), that foulbrood is said
to be reportable and oxalic acid's protection is said, and that catching a swarm keeps its own answer. How:
`_own_tool_for` for the route, `say` for the answer.
"""
from types import SimpleNamespace

import pytest

import tools.cloud_tests as ct

ct.stub_missing()

from core.animal_facts import say  # noqa: E402
from core.assistant_turn import _own_tool_for  # noqa: E402

ROUTED = {
    "how many hives should I start with?": "Start with two",
    "what equipment do I need for beekeeping?": "Beekeeping equipment to",
    "how do I install a package of bees?": "Installing a package:",
    "what is a nuc?": "A nuc (nucleus",
    "how often should I inspect my hive?": "Hive inspections: every",
    "how do I use a smoker?": "Using a smoker:",
    "how do I find the queen?": "Finding the queen:",
    "what do I do if my hive is queenless?": "Signs a hive",
    "how do I requeen a hive?": "Requeening: find and",
    "how do I prevent swarming?": "Preventing swarms: they",
    "what is an alcohol wash?": "A mite count",
    "when do I treat for mites?": "When to treat",
    "what is oxalic acid treatment?": "Oxalic acid kills",
    "how do I feed bees in winter?": "Syrup is for spring",  # winter is fondant, not syrup (a bee sweep three, 2026-12-12)
    "what sugar ratio for bee syrup?": "Feeding bees sugar",
    "how much honey do bees need for winter?": "Getting bees ready",
    "why are my bees dying?": "Why a hive",
    "what is robbing?": "Robbing: bees from",
    "how do I stop robbing?": "Robbing: bees from",
    "how do I harvest honey?": "Harvesting honey: take",
    "how do I strain honey?": "Straining honey: pour",
    "why did my honey crystallize?": "Crystallized honey is",
    "what do I do with beeswax?": "Uses for beeswax:",
    "how do I keep ants out of my hive?": "Ants and a",
    "how do I deal with wax moths?": "Wax moths: their",
    "what is small hive beetle?": "Small hive beetle:",
    "what is foulbrood?": "Foulbrood: American foulbrood",
    "how do I avoid getting stung?": "Avoiding bee stings:"
}


@pytest.mark.parametrize("said", sorted(ROUTED))
def test_each_bee_question_gets_its_own_answer(said):
    assert _own_tool_for(SimpleNamespace(), said) == ("animal_facts", True)
    assert say(SimpleNamespace(), said).startswith(ROUTED[said])


def test_foulbrood_and_oxalic_acid_say_their_warnings():
    assert "reportable" in say(SimpleNamespace(), "what is foulbrood?")
    assert "respirator" in say(SimpleNamespace(), "what is oxalic acid treatment?")


def test_catching_a_swarm_keeps_its_own_answer():
    assert say(SimpleNamespace(), "how do I catch a swarm?").startswith("A swarm is the old queen")
