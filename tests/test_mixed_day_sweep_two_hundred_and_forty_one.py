"""Mixed day sweep two hundred and forty one (2026-12-20): the animals' feed, said in everyday words.

What it is: checks of `assistant_goods_actions._get_eggs` with no flock and `assistant_turn._usual_spend`, each of
which answered wrongly.
What it does: checks "how much feed do I have" is never answered with the pantry's eggs (sweep 237's egg answer had
caught it), while "how many eggs do we have" still is; and "how much do I spend on feed a month" with only this
month's spending says this month's so far, never "nothing logged".
How: fake stores, so the shared context's flock and budget don't decide it.
"""
from datetime import date
from types import SimpleNamespace

from core.flock import NO_FLOCK
from core import assistant_goods_actions as goods
from core import assistant_turn


def _no_flock(monkeypatch):
    """A context with no flock and a pantry holding 18 eggs."""
    import core.web_flock as web_flock

    monkeypatch.setattr(web_flock, "flock_page", lambda context: {"available": False, "flocks": []})
    eggs = SimpleNamespace(name="Eggs", quantity=18, unit="")
    return SimpleNamespace(kitchen=SimpleNamespace(all_pantry_items=lambda: [eggs]))


def test_feed_asked_is_never_the_pantrys_eggs(monkeypatch):
    """Feed asked with no flock is the flock's answer; eggs asked are the pantry's."""
    ctx = _no_flock(monkeypatch)
    assert goods._get_eggs(ctx, {"question": "how much feed do I have"})== NO_FLOCK
    assert goods._get_eggs(ctx, {"question": "how many eggs do we have"}) == "Eggs: 18 in the pantry."


def test_this_months_spending_is_said_when_theres_no_usual_yet():
    """Only this month's feed spent: that, never "nothing logged"."""
    first = date.today().replace(day=1).isoformat()

    def by_category(start, end):
        """$54 of feed this month, nothing before."""
        return {"Animals & Feed": 54.0} if start >= first else {}

    ctx = SimpleNamespace(budget=SimpleNamespace(total_expenses_by_category=by_category))
    reply = assistant_turn._usual_spend(ctx, "feed")
    assert reply.startswith("Only this month so far: $54.00 on Animals & Feed.")
