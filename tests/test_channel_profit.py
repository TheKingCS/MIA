"""True profit by channel and by event (core/channel_profit.py): Etsy's and the card reader's fees at his rates (the
typical ones said as typical), booth fee and gas for an event, materials of what sold, and break-even before
applying, against his typical day at that place."""

import pytest

from core import channel_profit as cp
from core.actions import ActionError
from tests.maker_world import do, maker  # noqa: F401  (the fixture)


def test_the_fees_and_the_tally_are_plain_arithmetic():
    r = dict(cp.TYPICAL)
    assert cp.fees_for(cp.ETSY, 30, 1, r) == round(0.20 + 30 * 0.095 + 0.25, 2)
    assert cp.fees_for(cp.MARKET, 40, 1, r) == round(40 * 0.026 + 0.15, 2)
    assert cp.fees_for(cp.MARKET, 40, 1, {**r, "card_share_pct": 50}) == round(20 * 0.026 + 0.075, 2)
    assert cp.fees_for(cp.DIRECT, 40, 1, r) == 0.0
    rows = [{"channel": cp.ETSY, "amount": 30.0, "materials": 5.0, "hours": 0.5},
            {"channel": cp.ETSY, "amount": 20.0, "materials": None, "hours": 0.0}]
    t = cp.tally(rows, r)
    assert (t["sales"], t["money"], t["materials"], t["unknown_cost"]) == (2, 50.0, 5.0, 1)


def _sales(w):
    """A spoon batch costing 5 a piece; two at the Harvest Fair for 40, one on Etsy for 30, one direct for 25."""
    job = w.jobs.add_job("Spoon batch", status="Complete")
    w.jobs.update_job(job.job_id, cost_each=5.0, finished_at="2026-11-01")
    market = w.business.start_market("Harvest Fair", "2026-11-14", {})
    w.business.update_market(market.market_id, status="closed")
    w.ledger.add_revenue(40, "Sold spoon", date="2026-11-14", job_id=job.job_id, quantity_sold=2,
                         notes=f"market:{market.market_id}")
    w.ledger.add_revenue(30, "Sold spoon", date="2026-11-20", job_id=job.job_id, quantity_sold=1, notes="Etsy order 1")
    w.ledger.add_revenue(25, "Sold spoon", date="2026-11-22", job_id=job.job_id, quantity_sold=1)
    return market


def test_profit_by_channel_and_event_counts_every_cost(maker):  # noqa: F811
    """Each channel and event keeps what fees, booth, gas and materials leave, and the note names the figures still typical, in words."""
    from datetime import date

    w = maker
    market = _sales(w)
    p = do(w, "profit.settings", place="Harvest Fair", booth_fee=50, miles=40, mile_rate=0.70, booth_hours=8)
    assert p.status == "executed"
    with pytest.raises(ActionError, match="Which place"):
        do(w, "profit.settings", booth_fee=50)
    today = date(2026, 12, 9)
    [event] = cp.by_event(w, today)
    assert event["market_id"] == market.market_id and event["booth"] == 50 and event["gas"] == 28.0
    assert event["profit"] == round(40 - 1.19 - 50 - 28 - 10, 2) and event["hours"] == 8
    channels = {c["channel"]: c for c in cp.by_channel(w, today)}
    assert channels[cp.ETSY]["profit"] == round(30 - 3.30 - 5, 2)
    assert channels[cp.DIRECT]["profit"] == 20.0 and channels[cp.MARKET]["profit"] == event["profit"]
    said = cp.say(w, "which channel makes me the most?", today)
    assert "Etsy" in said and "Harvest Fair" in said and "typical US figures" in said


def test_break_even_before_applying_against_his_typical_day(maker):  # noqa: F811
    from datetime import date

    w = maker
    _sales(w)
    cp.set_settings(w, mile_rate=0.70)
    found = cp.break_even(w, 50, 40, 1, "Harvest Fair", date(2026, 12, 9))
    assert found["average_sale"] == 20.0 and found["margin_each"] == round(20 - 5 - (20 * 0.026 + 0.15), 2)
    assert found["pieces"] == 6 and found["money"] == 120.0 and found["typical_day"] == 40.0
    said = cp.say(w, "is the Harvest Fair worth it at $50 and 40 miles?", date(2026, 12, 9))
    assert "break even at 6 pieces" in said and "less than it needs" in said


def test_without_sales_or_a_mile_rate_nothing_is_guessed(maker):  # noqa: F811
    found = cp.break_even(maker, 75, 30)
    assert not found["known"] and found["gas"] is None and found["pieces"] is None
    assert "not counted" in cp.words_for_break_even(found)
