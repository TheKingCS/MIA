"""
tests/test_mixed_day_sweep_three_hundred_and_nineteen.py — mixed day sweep 319, the chickens.

What it is: the fixes from putting a flock's everyday sentences through whole turns. What it does: checks that "when
will I run out of chicken feed" reaches get_eggs ("how many eggs this week?" stays the question plan's and look-up's); that a feed question
gets only how long the feed lasts, never the eggs first; and that a dozen's cost with a priced bag but no eggs this
month says the eggs are missing, not the feed cost. How: the route list, and _get_eggs on the crafting test world
with a flock book.
"""

from core import assistant_turn
from core.assistant_goods_actions import _get_eggs
from tests.test_crafting import do, shop  # noqa: F401  (the fixture)


def _reaches(name, said):
    """Whether one of a tool's route patterns matches the sentence."""
    return any(n == name and p.search(said) for n, p, *_ in assistant_turn._OWN_TOOLS)


def test_running_out_of_feed_reaches_get_eggs():
    for said in ("when will I run out of chicken feed", "when do we have to buy more feed"):
        assert _reaches("get_eggs", said), said
    assert not _reaches("get_eggs", "how many eggs this week?")  # a question plan's and the look-up's (sweep 160)


def test_feed_asked_about_is_answered_first(shop):  # noqa: F811
    from core.flock import FlockBook

    w = shop
    w.flock = FlockBook(w, data_dir=w.home_dir)
    do(w, "flock.add", name="Quillhens", hens=6)
    flock = w.flock.flocks[0]
    w.flock.log(flock.flock_id, "feed", pounds=50, cost=22)
    said = _get_eggs(w, {"question": "when do I need more chicken feed"})
    assert said.startswith("Quillhens has about 50 lb of feed left") and "eggs today" not in said
    cost = _get_eggs(w, {"question": "what's the egg cost per dozen"})
    assert "no eggs logged this month yet" in cost and "no feed cost logged" not in cost
