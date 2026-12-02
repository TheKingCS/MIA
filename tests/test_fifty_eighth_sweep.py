"""
tests.test_fifty_eighth_sweep
===============================

A keeping sweep (2026-12-02): a crop's keeping "in a root cellar" (the route had wanted "the"), a root cellar's own
temperature and humidity (never the drying lesson), a food's best time in the freezer at 0 F and eggs never frozen
in the shell, and dried food's and jerky's keeping (core/kitchen_sums), each in code where the model had answered; and
a fresh review's cases (dishes that freeze poorly, cooked and cured meats, dairy before meat, freeze-dried food).
"""

from __future__ import annotations

from types import SimpleNamespace

from core import assistant_turn, kitchen_sums, lesson_answer


def _route(words):
    """The own-tool route his words take, or None."""
    return assistant_turn._own_tool_for(SimpleNamespace(), words)


def test_the_freezer_by_food_and_eggs_out_of_the_shell():
    """Venison as a steak or roast, ground first, a whole bird before pieces; eggs out of the shell."""
    assert "steaks and roasts (beef, venison, lamb) is 6 to 12 months" in kitchen_sums.freezer_life(
        None, "how long can I keep venison in the freezer?")
    assert "ground meat is 3 to 4 months" in kitchen_sums.freezer_life(None, "ground venison in the freezer")
    assert "a whole chicken or turkey is about a year" in kitchen_sums.freezer_life(None, "a whole turkey in the freezer")
    assert kitchen_sums.freezer_life(None, "can I freeze eggs?").startswith("Eggs freeze well out of the shell")


def test_dried_food_jerky_and_the_root_cellar():
    """Each by its words; the root cellar's temperature is its own, not the drying lesson's."""
    assert "6 to 12 months" in kitchen_sums.dried_life(None, "how long does dehydrated food last?")
    assert "1 to 2 months" in kitchen_sums.dried_life(None, "how long does homemade jerky last?")
    assert kitchen_sums.root_cellar(None).startswith("A root cellar does best at 32 to 40 F")
    assert lesson_answer.find("what temperature should a root cellar be?") is None


def test_the_keeping_questions_route():
    """Each to its own tool; a freezer in an outage stays the outage's."""
    for words, name in (("how long do potatoes keep in a root cellar?", "store_life"),
                        ("what temperature should a root cellar be?", "root_cellar"),
                        ("how long does frozen meat last?", "freezer_life"),
                        ("how long can I keep venison in the freezer?", "freezer_life"),
                        ("can I freeze eggs?", "freezer_life"),
                        ("how long does dehydrated food last?", "dried_life"),
                        ("how long does homemade jerky last?", "dried_life")):
        assert _route(words) == (name, True), words
    assert (_route("how long does food last in the freezer if the power goes out?") or ("",))[0] != "freezer_life"


def test_the_review_s_freezer_cases():
    """Dishes that freeze poorly, cooked and cured meats, dairy before meat, breast milk, freeze-dried and dried meat,
    and the routes that had missed or stolen (the review, 2026-12-02)."""
    for words in ("egg salad", "deviled eggs", "hard boiled eggs", "tuna salad", "cream cheese"):
        assert kitchen_sums.freezer_life(None, words).startswith("That one doesn't freeze well"), words
    for words, food in (("fried chicken", "cooked poultry"), ("chicken broth", "broth and stock"),
                        ("ham", "cooked or cured meats"), ("corned beef", "cooked or cured meats"),
                        ("beef jerky", "cooked or cured meats"), ("pulled pork", "cooked dishes"),
                        ("goat milk", "milk"), ("breast milk", "breast milk")):
        assert f"the best quality for {food}" in kitchen_sums.freezer_life(None, words), words
    assert not kitchen_sums.freezer_known("peanut butter") and not kitchen_sums.freezer_known("coffee")
    assert kitchen_sums.dried_life(None, "how long does freeze dried food last?").startswith("Freeze-dried food")
    assert "dried meat" in kitchen_sums.dried_life(None, "how long does dehydrated meat last?")
    for words, name in (("how long does beef jerky last?", "dried_life"), ("how long do dried apples keep?", "dried_life"),
                        ("what temperature does my root cellar need to be?", "root_cellar"),
                        ("what temperature should a root cellar be for potatoes?", "root_cellar")):
        assert _route(words) == (name, True), words
    for words in ("how long can I keep refrozen meat in the freezer?", "how long can I keep coffee in the freezer?"):
        assert _route(words) is None, words
