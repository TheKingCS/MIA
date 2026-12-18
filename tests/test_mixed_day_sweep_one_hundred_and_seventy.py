"""A hundred-and-seventieth mixed day (2026-12-18): short spoken commands, as said to a speaker.

What it is: "add milk and bread to the list" (with no "grocery"), "remove eggs from the list", and "flip a coin",
"roll a die" and "pick a number between 1 and 10", which went to the model (which can't be random). What it does:
checks the list's add and remove read the items from the words, that a coin, dice and a number are drawn in code
within their bounds (core/chance), and that more than the ask ("flip a coin and tell me a joke") or another list (a
to-do list) isn't taken. How: through `_ADD_GROCERY`, `_REMOVE_GROCERY` and `chance.answer`.
"""

import pytest

from core import chance
from core.assistant_turn import _ADD_GROCERY, _REMOVE_GROCERY


@pytest.mark.parametrize("said, items", [("add milk and bread to the list", "milk and bread"),
                                         ("put eggs on my list", "eggs"),
                                         ("add butter to the grocery list", "butter")])
def test_adding_to_the_list_reads_its_items_with_or_without_grocery(said, items):
    assert _ADD_GROCERY.match(said).group("items") == items


@pytest.mark.parametrize("said, items", [("remove eggs from the list", "eggs"),
                                         ("cross the milk off my shopping list", "the milk"),
                                         ("take bread and butter off the grocery list", "bread and butter")])
def test_taking_off_the_list_reads_its_items(said, items):
    assert _REMOVE_GROCERY.match(said).group("items") == items


@pytest.mark.parametrize("said", ["add mow the lawn to my to-do list", "remove the stain from the list of colors"])
def test_another_list_is_not_the_grocery_list(said):
    assert not _ADD_GROCERY.match(said) and not _REMOVE_GROCERY.match(said)


def test_a_coin_is_heads_or_tails():
    assert {chance.answer("flip a coin") for _ in range(60)} == {"Heads.", "Tails."}
    assert chance.answer("heads or tails?") in ("Heads.", "Tails.")


def test_dice_stay_within_their_sides_and_are_added_up():
    for _ in range(50):
        assert 1 <= int(chance.answer("roll a die").rstrip(".")) <= 6
        assert 1 <= int(chance.answer("roll a d20").rstrip(".")) <= 20
    rolls, total = chance.answer("roll two dice").rstrip(".").split(": ")
    assert sum(int(r) for r in rolls.split(", ")) == int(total.split()[0])


def test_a_number_picked_stays_in_its_range_either_way_round():
    for _ in range(50):
        assert 1 <= int(chance.answer("pick a number between 1 and 10").rstrip(".")) <= 10
        assert 5 <= int(chance.answer("pick a number from 9 to 5").rstrip(".")) <= 9


@pytest.mark.parametrize("said", ["flip a coin and tell me a joke", "roll 50 dice", "pick a number between 1 and 9999999",
                                  "the coin flip went my way", "roll the dough out"])
def test_more_than_the_ask_or_too_much_is_never_drawn(said):
    found = chance.answer(said)
    assert found is None or found.startswith(("I can roll", "Pick a range"))
