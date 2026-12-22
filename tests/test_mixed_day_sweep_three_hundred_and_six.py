"""
tests/test_mixed_day_sweep_three_hundred_and_six.py — mixed day sweep 306, cooking.

What it is: the fix from putting everyday kitchen sentences through whole turns. What it does: checks that "what can I
make with eggs and cheese?" names his saved recipes holding every food named (plurals either way, a locked recipe
never), and gives None (the model's ideas) when none fits or the words are some other question. How:
recipe_said.make_with with a stand-in kitchen.
"""

from types import SimpleNamespace

from core import recipe_said


def _recipe(name, *foods, locked=False):
    """A stand-in recipe with these ingredient names."""
    return SimpleNamespace(name=name, ingredients=[{"name": f} for f in foods], locked=locked)


def _context():
    """A stand-in kitchen with three recipes, one of them locked."""
    recipes = [_recipe("Quillfern scramble", "3 eggs", "cheddar cheese", "chives"),
               _recipe("Quillgrove quiche", "egg", "milk"),
               _recipe("Quillmarrow bake", "eggs", "cheese", locked=True)]
    return SimpleNamespace(kitchen=SimpleNamespace(all_recipes=lambda: recipes))


def test_his_recipes_with_every_food_named():
    context = _context()
    assert recipe_said.make_with(context, "what can I make with eggs and cheese?") == \
        "From your recipes, with eggs and cheese: Quillfern scramble."
    assert recipe_said.make_with(context, "what can we cook with eggs for dinner") == \
        "From your recipes, with eggs: Quillfern scramble, Quillgrove quiche."


def test_none_fitting_or_another_question_is_the_models():
    context = _context()
    assert recipe_said.make_with(context, "what can I make with chicken and rice") is None
    assert recipe_said.make_with(context, "what can I make with what I have") is None
    assert recipe_said.make_with(context, "what can I build with eggs") is None
