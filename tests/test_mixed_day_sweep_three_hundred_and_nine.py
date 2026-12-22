"""
tests/test_mixed_day_sweep_three_hundred_and_nine.py — mixed day sweep 309, health and errands.

What it is: the fix from putting everyday health and errand sentences through whole turns. What it does: checks that
one-word groceries said without commas ("eggs bread and coffee") become each their own item, while a food of two
words ("peanut butter", "ice cream", "orange juice") and other tools' lists stay whole. How: _as_list directly.
"""

from core.assistant_domain_actions import _as_list


def test_groceries_run_together_are_each_their_own():
    assert _as_list("eggs bread and coffee") == ["eggs", "bread", "coffee"]
    assert _as_list("salt pepper garlic and onions") == ["salt", "pepper", "garlic", "onions"]
    assert _as_list("eggs, bread, and coffee") == ["eggs", "bread", "coffee"]


def test_a_food_of_two_words_stays_whole():
    assert _as_list("peanut butter and jelly") == ["peanut butter", "jelly"]
    assert _as_list("ice cream and orange juice") == ["ice cream", "orange juice"]
    assert _as_list("chicken broth and rice") == ["chicken broth", "rice"]
