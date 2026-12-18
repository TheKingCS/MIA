"""A hundred-and-eighty-third mixed day (2026-12-18): housework and laundry.

What it is: of thirty housework sentences, eight went to the model; three of those (blood out of a shirt, a smelly
fridge, a cleaning schedule) already had answers no route reached. What it does: checks the five new answers in
core/house_fixes' `CLEANING_THREE` (a dog smell in the house, washing down, a dryer that leaves clothes wet, rust
stains in a toilet, sticker residue), that a truck smelling of dog isn't the house's, and that each sentence goes to
house_fix. How: through core/house_fixes and `_own_tool_for`.
"""

from types import SimpleNamespace

import pytest

from core import house_fixes
from core.assistant_turn import _own_tool_for

ROWS = [
    ("the house smells like a wet dog", "A house that smells like dog:"),
    ("can I wash a down comforter", "Washing down (a comforter, pillow or jacket):"),
    ("my clothes came out of the dryer still wet", "Clothes still wet after the dryer:"),
    ("how do I get rust stains out of the toilet", "Rust stains in a toilet, sink or tub"),
    ("how do I remove a sticker residue", "Sticker or label residue:"),
    ("how do I get blood out of a shirt", "Blood out of fabric:"),
    ("what's a good cleaning schedule", "A cleaning schedule:"),
    ("the fridge smells", "A smelly fridge:"),
]


@pytest.mark.parametrize("said, opening", ROWS)
def test_each_housework_sentence_gets_its_answer_through_house_fix(said, opening):
    assert house_fixes.house_fix(None, said).startswith(opening)
    assert _own_tool_for(SimpleNamespace(), said)[0] == "house_fix"


def test_a_truck_that_smells_like_a_dog_is_not_the_house_s():
    assert not str(house_fixes.house_fix(None, "the truck smells like a wet dog")).startswith("A house that smells")
