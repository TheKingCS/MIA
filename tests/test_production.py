"""
tests.test_production
=======================

What the homestead made this month and what it's worth (core/production.py): each kind counted from its own records
for the month alone, against last month to the same day; eggs, harvest and jars valued only at his own store prices (one he hasn't
given said as not valued, never made up); sales and the month's costs said apart; a store price kept through its
action; and the line the homestead's sheet carries.
"""

from __future__ import annotations

from datetime import date
from types import SimpleNamespace as E

import pytest

from core import production

TODAY = date(2026, 12, 20)


@pytest.fixture
def home(monkeypatch):
    """Eggs and jars counted by day, two prints and a build this month, a sale, feed bought and his egg price."""
    from core import life_milestones as lm

    eggs = {"2026-11-01": 300, "2026-11-21": 150, "2026-12-01": 120, "2027-01-01": 0}  # all logged since each day
    jars = {"2026-11-01": 6, "2026-12-01": 6, "2027-01-01": 0}
    monkeypatch.setattr(lm, "eggs_collected", lambda c, since="": eggs.get(since, 0))
    monkeypatch.setattr(lm, "jars_canned", lambda c, since="": jars.get(since, 0))
    monkeypatch.setattr(lm, "produce_pounds", lambda c, since="": 0.0)
    monkeypatch.setattr("core.print_queue.history", lambda c, many=20: [
        {"ok": True, "at": "2026-12-03T10:00:00"}, {"ok": True, "at": "2026-12-05T10:00:00"},
        {"ok": False, "at": "2026-12-06T10:00:00"}, {"ok": True, "at": "2026-11-28T10:00:00"}])
    monkeypatch.setattr("core.catch_log.catches", lambda c: [])
    settings = {"production.price.eggs": 5.0}
    monkeypatch.setattr("core.person_settings.get", lambda c, k, d=None: settings.get(k, d))
    monkeypatch.setattr("core.person_settings.put", lambda c, k, v: settings.__setitem__(k, v))
    return E(jobs=E(all_jobs=lambda: [E(finished_at="2026-12-10T12:00:00"), E(finished_at="")]),
             ledger=E(all_revenue=lambda: [E(amount=45.0, date="2026-12-08"), E(amount=30.0, date="2026-11-08")],
                      all_expenses=lambda: [E(amount=12.5, date="2026-12-02")]),
             flock=E(entries=[E(kind="feed", cost=22.0, date="2026-12-04"), E(kind="eggs", cost=0, date="2026-12-04")]),
             settings=settings)


def test_the_month_is_counted_from_each_record_alone_and_valued_at_his_prices(home):
    got = production.month(home, TODAY)
    assert got["made"] == {"eggs": 120.0, "harvest_lb": 0.0, "jars": 6.0, "prints": 2, "builds": 1, "fish": 0}
    assert got["last"]["eggs"] == 150.0 and got["last"]["prints"] == 0  # last month to the 20th only
    assert got["worth"] == 50.0 and got["unpriced"] == ["jars"]  # 10 dozen at $5; jars have no price yet
    assert got["money"] == {"sold": 45.0, "food_sold": 0, "feed": 22.0, "workshop_spent": 12.5}
    said = production.say(home, TODAY)
    assert said.startswith("This month: 120 eggs (10.0 dozen), 6 jars put up, 2 prints finished, 1 build finished.")
    assert "30 eggs fewer than last month by this day." in said and "about $50.00 of food you didn't buy" in said
    assert "Not valued yet: jars" in said and "Sales brought in $45.00." in said
    assert said.endswith("Spent: feed $22.00, the workshop $12.50.")


def test_a_store_price_is_kept_through_its_action_and_the_sheet_carries_the_line(home):
    from core.actions import ACTION_TYPES, ActionError

    assert ACTION_TYPES["production.price"].execute(home, {"kind": "jars", "price": "$4"}) == \
        "Kept: jars at 4 a jar at the store."
    assert production.month(home, TODAY)["worth"] == 74.0
    with pytest.raises(ActionError, match="eggs, harvest and jars"):
        ACTION_TYPES["production.price"].describe(home, {"kind": "milk", "price": 3})
    with pytest.raises(ActionError, match="above zero"):
        ACTION_TYPES["production.price"].execute(home, {"kind": "eggs", "price": 0})
    assert production.line(home, TODAY).startswith("Made this month: 120 eggs")
