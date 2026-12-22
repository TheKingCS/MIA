"""
tests/test_mixed_day_sweep_three_hundred_and_thirty.py — mixed day sweep 330, groceries and errands.

What it is: the fixes from putting a trip to town's sentences through whole turns. What it does: checks that "I spent
86 dollars at walmart" (a store said in lower case, as speech comes) is read as at Walmart (it went to the model);
that "do I need eggs?" answers from the grocery list, then the pantry, and leaves "do I need a coat" and "do I need to
call Sarah" alone; and that "how many items are on the list?" counts and names the open lines. How: the patterns and
_grocery_ask with a stand-in kitchen.
"""

from types import SimpleNamespace

from core import assistant_turn as turn


def test_a_store_said_in_lower_case_is_its_name():
    said = turn._KNOWN_STORES.sub(lambda m: turn._STORE_SPELLED.get(m.group(0).lower(), m.group(0).title()),
                                  "I spent 86 dollars at walmart")
    assert turn._SPENT_AT.match(said).group("store") == "Walmart"
    lowes = turn._KNOWN_STORES.sub(lambda m: turn._STORE_SPELLED.get(m.group(0).lower(), m.group(0).title()),
                                   "I spent 40 at lowes on screws")
    assert turn._SPENT_AT.match(lowes).group("store") == "Lowe's"


def _context():
    """A kitchen with Quill eggs on the list and Quill rice in the pantry."""
    grocery = [SimpleNamespace(name="Quill eggs", checked=False), SimpleNamespace(name="Quill jam", checked=True)]
    pantry = [SimpleNamespace(name="Quill rice", quantity=2.0, unit="lb")]
    return SimpleNamespace(kitchen=SimpleNamespace(all_grocery_items=lambda: grocery, all_pantry_items=lambda: pantry))


def test_whether_he_needs_a_food_is_his_list_then_his_pantry():
    context = _context()
    assert turn._grocery_ask(context, "do I need eggs?") == "Yes: Quill eggs is on your grocery list."
    assert turn._grocery_ask(context, "do I need rice").startswith(
        "It isn't on your grocery list, and your pantry has Quill rice (2 lb).")
    for said in ("do I need a coat", "do I need to call Sarah", "do I need jam"):
        assert turn._grocery_ask(context, said) is None, said
    assert turn._grocery_ask(context, "how many items are on the list?") == "1 thing on the grocery list: Quill eggs."
