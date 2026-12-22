"""
tests/test_mixed_day_sweep_three_hundred_and_six.py — mixed day sweep 306, cooking.

What it is: the check left from putting everyday kitchen sentences through whole turns (the sweep's own copy of this
answer was taken out in sweep 309: core/assistant_domain_actions.recipes_with already gave it, and better). What it
does: checks that "what can I make with eggs and cheese?" names his saved recipes holding every food named (plurals
either way, a locked recipe never), and that none fitting leaves it to the model. How: recipes_with and
found_words_need_recipes with a stand-in kitchen.
"""

from types import SimpleNamespace

from core.assistant_domain_actions import recipes_with
from core.assistant_turn import found_words_need_recipes


def _recipe(name, *foods, locked=False):
    """A stand-in recipe with these ingredient names."""
    return SimpleNamespace(name=name, ingredients=[{"name": f} for f in foods], locked=locked)


def _context():
    """A stand-in kitchen with three recipes, one of them locked, all of them makeable now."""
    recipes = [_recipe("Quillfern scramble", "3 eggs", "cheddar cheese", "chives"),
               _recipe("Quillgrove quiche", "egg", "milk"),
               _recipe("Quillmarrow bake", "eggs", "cheese", locked=True)]
    return SimpleNamespace(kitchen=SimpleNamespace(all_recipes=lambda: recipes,
                                                   recipes_makeable_now=lambda: [(r, []) for r in recipes]))


def test_his_recipes_with_every_food_named():
    """recipes_with names the unlocked recipe holding both foods (sweep 309: the answer sweep 306 had copied)."""
    context = _context()
    said = recipes_with(context, "what can I make with eggs and cheese?")
    assert "Quillfern scramble" in said and "Quillgrove quiche" not in said and "Quillmarrow" not in said
    assert found_words_need_recipes(context, "what can I make with eggs and cheese?") is True


def test_none_fitting_is_the_models():
    context = _context()
    assert recipes_with(context, "what can I make with chicken and rice") is None
    assert found_words_need_recipes(context, "what can I make with chicken and rice") is False
