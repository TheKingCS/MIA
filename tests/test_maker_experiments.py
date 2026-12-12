"""Small-batch experiments (core/maker_experiments.py): a new product made in a small batch, its sell-through read
from the ledger in its window, and a verdict (keep, change, drop) with the numbers at the end."""

from datetime import date, datetime

import pytest

from core import maker_experiments as mx
from core.actions import ActionError
from tests.maker_world import do, maker  # noqa: F401  (the fixture)


def test_the_verdict_reads_sell_through_and_margin():
    assert mx.verdict(5, 4, 120, 10) == "keep"
    assert mx.verdict(5, 4, 30, 10) == "change"  # sold, but under cost
    assert mx.verdict(5, 2, 60, None) == "change"
    assert mx.verdict(5, 1, 30, None) == "drop"


def test_an_experiment_from_start_to_verdict(maker):  # noqa: F811
    w = maker
    stake = w.products.add_product("Mushroom stake", quantity_in_stock=5, base_price=18)
    with pytest.raises(ActionError):
        do(w, "experiment.start", product_id=stake.product_id)
    p = do(w, "experiment.start", product_id=stake.product_id, pieces=5, started="2026-11-01", days=30, cost_each=6)
    assert p.status == "executed" and "2026-12-01" in p.result
    with pytest.raises(ActionError, match="already has an experiment"):
        do(w, "experiment.start", product_id=stake.product_id, pieces=5)
    w.ledger.record_sale(stake.product_id, 2, 36, date="2026-11-08")
    w.ledger.record_sale(stake.product_id, 2, 36, date="2026-11-20")
    w.ledger.record_sale(stake.product_id, 1, 18, date="2026-12-05")  # after the window: not counted
    assert "heading for keep" in mx.say(w, "", date(2026, 11, 25))
    [c] = mx.offer(w, datetime(2026, 12, 2, 9))
    assert c.topic == "maker_experiment" and "4 of 5 sold (80% sell-through)" in c.message
    x = mx.book(w).items("experiments")[0]
    done = do(w, "experiment.close", experiment_id=x["id"])
    assert done.result.startswith("Mushroom stake: keep (4 of 5 sold")
    assert mx.offer(w, datetime(2026, 12, 3, 9)) == []
