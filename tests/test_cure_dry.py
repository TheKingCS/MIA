"""Cure and dry timers (core/cure_dry.py): a finish's cure gives a ready-on date, a drying stave is dry when its
weight stops falling, the actions are undoable, and the daily check says when something's ready."""

from datetime import date, datetime

import pytest

from core.actions import ActionError

from core import cure_dry
from tests.maker_world import do, maker  # noqa: F401  (the fixture)


def test_a_cure_is_ready_on_its_day_and_drying_reads_the_weights():
    assert cure_dry.ready_on("2026-12-01", 14) == date(2026, 12, 15)
    weights = [{"date": "2026-11-01", "weight": 2400}, {"date": "2026-11-10", "weight": 2200},
               {"date": "2026-11-20", "weight": 2190}]
    found = cure_dry.dry_check(weights)
    assert found["dry"] and found["loss_pct"] == round(10 / 2200 * 100, 2) and found["since"] == date(2026, 11, 10)
    assert not cure_dry.dry_check(weights[:2])["dry"]  # still losing 8% a week
    assert cure_dry.dry_check(weights[:1])["loss_pct"] is None  # one weighing tells nothing
    piece = {"kind": "cure", "started": "2026-12-01", "days": 14}
    assert cure_dry.status(piece, date(2026, 12, 14)) == "curing" and cure_dry.status(piece, date(2026, 12, 15)) == "ready"


def test_curing_and_drying_through_the_actions_with_undo_and_the_daily_check(maker):  # noqa: F811
    w = maker
    p = do(w, "cure.start", name="Walnut bowl", days=21, started="2026-12-01")
    assert p.status == "executed" and "ready on 2026-12-22" in p.result
    with pytest.raises(ActionError, match="How many days"):  # no days: never guessed
        do(w, "cure.start", name="Cherry spoon")
    do(w, "dry.start", name="Osage stave", weight=2400, started="2026-11-01")
    do(w, "dry.weigh", name="osage", weight=2200, date="2026-11-10")
    last = do(w, "dry.weigh", name="osage", weight=2195, date="2026-11-18")
    assert "dry" in last.result
    said = cure_dry.say(w, "", date(2026, 12, 9))
    assert "Walnut bowl: curing, ready on 2026-12-22" in said and "Osage stave: dry" in said
    found = cure_dry.offer(w, datetime(2026, 12, 9, 9))
    assert [c.topic for c in found] == ["cure_dry_ready"] and "Osage stave" in found[0].message
    later = cure_dry.offer(w, datetime(2026, 12, 23, 9))
    assert "Walnut bowl" in later[0].message
    w.actions.undo(w, last.proposal_id)  # the last weighing taken back
    assert len(cure_dry.book(w).items("pieces")[1]["weights"]) == 2
    do(w, "cure.done", name="walnut")
    assert [p["name"] for p in cure_dry.open_pieces(w)] == ["Osage stave"]


def test_a_drying_piece_not_weighed_lately_gets_a_weekly_nudge(maker):  # noqa: F811
    cure_dry.start_dry(maker, "Hickory bow blank", 1800, started="2026-11-01")
    found = cure_dry.offer(maker, datetime(2026, 11, 20, 9))
    assert [c.topic for c in found] == ["dry_weigh"] and "Hickory bow blank" in found[0].message
