"""A goat and sheep sweep (2026-12-11): forty goat and sheep questions through whole turns; twenty-two had gone to the
model.

What it does: checks each now reaches core/animal_facts.py's `STOCK` (its new first rows, and the older weaning answer)
with its own answer, never a gestation figure (hooves, feed, coughing, bloat, enterotoxemia, hair loss, lice, a doe's
heat, castrating, CAE, salty milk, mastitis, escaping, goats with sheep, raw wool, fly strike, docking, a bottle lamb,
pregnancy toxemia, sheep breeds), that copper for sheep is warned of, and that a goat's shot is never only a cow's.
How: `_own_tool_for` for the route, `say` for the answer.
"""
from types import SimpleNamespace

import pytest

import tools.cloud_tests as ct

ct.stub_missing()

from core.animal_facts import say  # noqa: E402
from core.assistant_turn import _own_tool_for  # noqa: E402

ROUTED = {
    "how often should I trim goat hooves?": "Hoof trimming: about",
    "what do goats eat?": "What goats eat:",
    "why is my goat coughing?": "A coughing goat",
    "how do I treat bloat in a goat?": "Bloat in a",
    "what is enterotoxemia?": "Enterotoxemia (overeating disease):",
    "why is my goat losing hair?": "A goat losing",
    "how do I treat lice on goats?": "Lice on goats",
    "how do I tell when a goat is in heat?": "A doe in",
    "when do I wean goat kids?": "A kid is",
    "how do I castrate a goat?": "Castrating a goat",
    "what is CAE in goats?": "CAE (caprine arthritis",
    "why is my goat's milk salty?": "Salty milk usually",
    "how do I treat mastitis in a goat?": "Mastitis in a",
    "how do I keep goats from escaping?": "Keeping goats in:",
    "can goats live with sheep?": "Goats and sheep",
    "what do I do with raw wool?": "Raw wool: first",
    "what is fly strike?": "Fly strike: blowflies",
    "how do I prevent fly strike?": "Fly strike: blowflies",
    "how do I dock lambs' tails?": "Docking lambs' tails:",
    "how do I raise a bottle lamb?": "A bottle lamb:",
    "what is pregnancy toxemia in sheep?": "Pregnancy toxemia (ketosis):",
    "what breed of sheep is best for a small farm?": "Sheep for a"
}


@pytest.mark.parametrize("said", sorted(ROUTED))
def test_each_goat_and_sheep_question_gets_its_own_answer(said):
    assert _own_tool_for(SimpleNamespace(), said) == ("animal_facts", True)
    answer = say(SimpleNamespace(), said)
    assert answer.startswith(ROUTED[said])
    assert " carries about " not in answer, said


def test_washing_a_wool_sweater_stays_the_houses():
    assert _own_tool_for(SimpleNamespace(), "how do I wash wool?") == ("house_fix", True)


def test_copper_for_sheep_is_warned_of_and_a_goats_shot_is_its_own():
    assert "poisons sheep" in say(SimpleNamespace(), "can goats live with sheep?")
    assert "goats and sheep" in say(SimpleNamespace(), "how do I give a goat a shot?")
