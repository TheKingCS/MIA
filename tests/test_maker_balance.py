"""The burnout guard (core/maker_balance.py): his business hours a week from builds finished, market days (booth
hours from the debrief or his setting, else said as unknown) and what he logs, against his own weekly target; two
weeks over is said gently, at most once a week."""

from datetime import date, datetime

from core import maker_balance as mb
from tests.maker_world import do, maker  # noqa: F401  (the fixture)


def test_two_weeks_over_his_target_is_said_once_a_week(maker):  # noqa: F811
    w = maker
    assert mb.offer(w, datetime(2026, 12, 9, 9)) == []  # no target: nothing judged
    do(w, "balance.target", hours=20)
    job = w.jobs.add_job("Wand batch", status="Complete", labor_hours=14)
    w.jobs.update_job(job.job_id, finished_at="2026-11-25")
    m = w.business.start_market("Riverside Market", "2026-11-28", {})
    w.business.update_market(m.market_id, status="closed")
    do(w, "profit.settings", place="Riverside Market", booth_hours=8)
    do(w, "balance.log", hours=3, date="2026-12-01", what="packing orders")
    do(w, "balance.log", hours=19, date="2026-12-03", what="the books")
    assert mb.week_hours(w, date(2026, 11, 23)) == {"builds": 14.0, "markets": 8.0, "logged": 0.0, "total": 22.0,
                                                    "unknown_markets": 0}
    [c] = mb.offer(w, datetime(2026, 12, 9, 9))
    assert c.topic == "maker_balance" and "22 and then 22 hours" in c.message
    assert c.fingerprint == mb.offer(w, datetime(2026, 12, 10, 9))[0].fingerprint  # the same week: a repeat
    said = mb.say(w, "", date(2026, 12, 9))
    assert "Last week: 22 hours (22 logged)" in said and "target is 20" in said


def test_a_market_day_without_hours_is_unknown_never_guessed(maker):  # noqa: F811
    m = maker.business.start_market("Hillsdale Faire", "2026-12-05", {})
    maker.business.update_market(m.market_id, status="closed")
    assert mb.week_hours(maker, date(2026, 11, 30))["unknown_markets"] == 1
    assert "1 market day without hours" in mb.say(maker, "", date(2026, 12, 6))
