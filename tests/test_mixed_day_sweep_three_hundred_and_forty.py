"""
tests/test_mixed_day_sweep_three_hundred_and_forty.py — mixed day sweep 340, an evening in the kitchen.

What it is: the fixes from putting an evening of cooking through whole turns. What it does: checks that "what can I
make with ground beef" (one food) reads his recipes with it and routes there (it went to the model), never "what I
have", leftovers or wood; that boiled potatoes' time is answered and routed (the model's); and that a plural name already
on the grocery list is "Eggs are", never "Eggs is". How: recipe_said.using with a stand-in kitchen, kitchen_sums,
the grocery tool and the route list.
"""

from types import SimpleNamespace

from core import assistant_domain_actions, assistant_turn, kitchen_sums, recipe_said


def test_one_food_reads_his_recipes_with_it():
    chili = SimpleNamespace(name="Quill Chili", locked=False, ingredients=[{"name": "ground beef"}])
    kitchen = SimpleNamespace(all_recipes=lambda: [chili])
    assert recipe_said.using(SimpleNamespace(kitchen=kitchen), "what can I make with ground beef") == \
        "Your recipes with ground beef: Quill Chili."
    said = recipe_said.using(SimpleNamespace(kitchen=kitchen), "what can I make with quillroot")
    assert said.startswith("None of your saved recipes use quillroot. Save one with it"), said
    for said in ("what can I make with what I have", "what can I make with leftovers", "what can I make with wood",
                 "what can I make with scrap metal"):
        assert recipe_said._MAKE_WITH_ONE.match(said) is None, said
    assert any(n == "recipes_using" and p.search("what can I make with ground beef")
               for n, p, *_ in assistant_turn._OWN_TOOLS)


def test_boiled_potatoes_are_answered_and_routed():
    for said in ("how long to boil potatoes", "how long do potatoes take to boil"):
        assert kitchen_sums.cook_time(None, said).startswith("Potatoes go into cold, well-salted water"), said
        assert any(n == "cook_time" and p.search(said) for n, p, *_ in assistant_turn._OWN_TOOLS), said


def test_a_plural_already_on_the_list_is_are():
    item = SimpleNamespace(name="eggs", checked=False)
    kitchen = SimpleNamespace(all_grocery_items=lambda: [item], add_grocery_item=lambda *a, **k: None)
    said = assistant_domain_actions._action_add_grocery_item(SimpleNamespace(kitchen=kitchen), {"items": ["eggs"]})
    assert said == "Eggs are already on the grocery list.", said
