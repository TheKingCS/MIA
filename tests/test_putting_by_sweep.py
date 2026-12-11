"""A putting-by sweep (2026-12-11): forty canning, freezing, storing and curing questions put through whole turns.

What it does: checks that the thirteen that went to the model (jar seals, an unsealed jar, tomatoes frozen whole,
carrots in sand, curing garlic and squash, freezer jam, salsa and relish to can, freezing milk, smoking meat, the
altitude adjustment, applesauce to can) reach kitchen_making or canning_times and get their own answer, and that
salsa is canned only by a tested recipe. How: `_own_tool_for` for the route, the tool's own function for the answer.
"""
from types import SimpleNamespace

import pytest

from core import canning_times, kitchen_making
from core.assistant_turn import _own_tool_for

ROUTED = {
    "how do I know if my jars sealed?": [
        "making_food",
        "Checking jar seals"
    ],
    "what do I do if a jar didn't seal?": [
        "making_food",
        "Jars that didn't seal"
    ],
    "can I freeze tomatoes whole?": [
        "making_food",
        "Yes, tomatoes freeze whole"
    ],
    "how do I store carrots in sand?": [
        "making_food",
        "Carrots in sand"
    ],
    "how do I cure garlic?": [
        "making_food",
        "Curing garlic"
    ],
    "how do I cure winter squash?": [
        "making_food",
        "Curing winter squash"
    ],
    "how do I make freezer jam?": [
        "making_food",
        "Freezer jam"
    ],
    "how do I make salsa for canning?": [
        "making_food",
        "Canning salsa"
    ],
    "how do I make relish?": [
        "making_food",
        "Making relish"
    ],
    "how do I freeze milk?": [
        "making_food",
        "Freezing milk"
    ],
    "how do I smoke meat?": [
        "making_food",
        "Smoking meat"
    ],
    "what altitude adjustment do I need for canning?": [
        "canning_time",
        "Above 1,000 ft"
    ],
    "how do I make applesauce for canning?": [
        "canning_time",
        "Applesauce"
    ]
}


@pytest.mark.parametrize("said", sorted(ROUTED))
def test_each_putting_by_question_gets_its_own_answer(said):
    tool, start = ROUTED[said]
    assert _own_tool_for(SimpleNamespace(), said) == (tool, True)
    answer = kitchen_making.making_food(None, said) if tool == "making_food" else canning_times.say(None, said)
    assert answer.startswith(start)


def test_salsa_is_canned_only_by_a_tested_recipe_with_its_acid():
    said = kitchen_making.making_food(None, "how do I make salsa for canning?")
    assert "tested recipe" in said and "never cut it" in said


def test_cold_smoking_is_never_called_cooking():
    assert "doesn't cook" in kitchen_making.making_food(None, "how do I smoke meat?")
