"""A second chicken sweep (2026-12-11): forty chicken questions through whole turns; eighteen had gone to the model.

What it does: checks each now reaches core/animal_facts.py (`HENS`, its new first rows, and the older answers for
laying age, egg eating and a clean coop) with its own answer (winter laying, thin shells, blood spots, egg eating,
molting, a sick hen and what to do, scaly leg, worming, coccidiosis, pecking, hens per rooster (the older answer), roosts, free ranging,
what not to feed), and that reportable disease and the egg withdrawal time are said. How: `_own_tool_for` for the
route, `say` for the answer.
"""
from types import SimpleNamespace

import pytest

import tools.cloud_tests as ct

ct.stub_missing()

from core.animal_facts import say  # noqa: E402
from core.assistant_turn import _own_tool_for  # noqa: E402

ROUTED = {
    "at what age do chickens start laying?": "Pullets start laying",
    "how do I get my hens to lay in winter?": "Hens and winter",
    "why are my eggs thin shelled?": "Thin or soft",
    "why is there blood in my eggs?": "Blood spots inside",
    "why are my chickens eating their eggs?": "Hens eating eggs",
    "how do I stop egg eating?": "Hens eating eggs:",
    "what is molting?": "Molting: once a",
    "how do I tell if a chicken is sick?": "Signs a chicken",
    "what do I do with a sick chicken?": "A sick chicken:",
    "how do I treat scaly leg mites?": "Scaly leg mites",
    "how do I deworm chickens?": "Deworming chickens: only",
    "what is coccidiosis?": "Coccidiosis: a gut",
    "how do I stop chickens from pecking each other?": "Chickens pecking each",
    "how many chickens per rooster?": "About 8 to",
    "how high should roosting bars be?": "Roosting bars: 2",
    "how do I keep a coop clean?": "Two ways, both",
    "can chickens free range?": "Free ranging: yes,",
    "what should I not feed chickens?": "What not to"
}


@pytest.mark.parametrize("said", sorted(ROUTED))
def test_each_chicken_question_gets_its_own_answer(said):
    assert _own_tool_for(SimpleNamespace(), said) == ("animal_facts", True)
    assert say(SimpleNamespace(), said).startswith(ROUTED[said])


def test_the_reporting_and_withdrawal_lines_are_said():
    assert "must be reported" in say(SimpleNamespace(), "what do I do with a sick chicken?")
    assert "withdrawal time" in say(SimpleNamespace(), "how do I deworm chickens?")
