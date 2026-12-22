"""
tests/test_mixed_day_sweep_three_hundred_and_twenty_six.py — mixed day sweep 326, cooking and meals.

What it is: the fix from putting a kitchen evening's sentences through whole turns. What it does: checks that "what
can I make with chicken and rice" reaches recipes_using and answers with his recipes that use every food named (only
those), says so when none use both, and that "what recipes use rice" still answers with rice alone. How: the route
list and recipe_said.using with a stand-in kitchen.
"""

from types import SimpleNamespace

from core import assistant_turn, recipe_said


def _kitchen():
    """A kitchen with three recipes: chicken and rice, chicken alone, rice alone."""
    def recipe(name, *foods):
        """A stand-in recipe with these ingredients."""
        return SimpleNamespace(name=name, ingredients=[{"name": f} for f in foods], locked=False)
    recipes = [recipe("Quill Pilaf", "chicken thighs", "rice"), recipe("Quill Roast", "whole chicken"),
               recipe("Quill Rice Pudding", "rice", "milk")]
    return SimpleNamespace(kitchen=SimpleNamespace(all_recipes=lambda: recipes))


def test_making_with_two_foods_is_his_recipes_with_both():
    said = "what can I make with chicken and rice"
    assert any(n == "recipes_using" and p.search(said) for n, p, *_ in assistant_turn._OWN_TOOLS)
    assert recipe_said.using(_kitchen(), said) == "Your recipes with chicken and rice: Quill Pilaf."
    assert recipe_said.using(_kitchen(), "what can I make with milk and chicken").startswith(
        "None of your saved recipes use both milk and chicken.")
    assert recipe_said.using(_kitchen(), "what recipes use rice") == (
        "Your recipes with rice: Quill Pilaf, Quill Rice Pudding.")
