"""A two-hundred-and-ninety-third mixed day (2026-12-21): the garden.

What it is: sweep 293 found "when did I plant the tomatoes" saying no planting was in his records right after "I
planted 12 tomato seedlings today" ("tomatoes" was read as "tomatoe", so it never met "tomato"; peppers worked), and
"I picked 2 dozen eggs" going to the model where "collected" and "gathered" were logged.
What it does: checks a plural in "-oes" is its singular ("tomato", "potato"; "shoes" still "shoe"), so the planting
he said is found, and "picked" eggs are eggs collected. How: core/did_it.key and `_EGGS_LAID`.
"""

from core import assistant_turn, did_it


def test_a_plural_in_oes_is_its_singular():
    assert "tomato" in did_it.key("plant the tomatoes").split()
    assert "tomato" in did_it.key("planted 12 tomato seedlings today").split()
    assert did_it._singular("tomatoes") == "tomato" and did_it._singular("potatoes") == "potato"
    assert did_it._singular("shoes") == "shoe" and did_it._singular("dishes") == "dish"


def test_picked_eggs_are_eggs_collected():
    found = assistant_turn._EGGS_LAID.match("I picked 24 eggs")
    assert found and found.group("n2") == "24"
    assert assistant_turn._EGGS_LAID.match("I picked 5 tomatoes") is None
