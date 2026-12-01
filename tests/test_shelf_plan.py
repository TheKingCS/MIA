"""
tests.test_shelf_plan
=======================

Sales teach the shelf (core/shelf_plan.py; Jarvis brainstorm round 20): eight weeks of a printed product's sales, two
weeks of them kept on the shelf, less what's on hand, in whole prints; nothing suggested for what hasn't sold; on the
Printer page's shop and by voice.
"""

from __future__ import annotations

from datetime import date
from types import SimpleNamespace as E

from core import shelf_plan


def test_two_weeks_of_eight_weeks_sales_less_whats_on_hand_in_whole_prints():
    assert shelf_plan.plan(sold=24, on_hand=2, makes=4) == {"weekly": 3.0, "keep": 6, "pieces": 4, "plates": 1}
    assert shelf_plan.plan(sold=24, on_hand=9, makes=4)["plates"] == 0  # covered
    assert shelf_plan.plan(sold=5, on_hand=0, makes=1) == {"weekly": 0.6, "keep": 2, "pieces": 2, "plates": 2}
    assert shelf_plan.plan(sold=0, on_hand=0, makes=1)["keep"] == 0


def test_the_shop_lists_what_sold_with_its_shelf_and_voice_says_what_to_print(monkeypatch):
    racks = E(recipe_id="r1", name="Egg rack", makes=1, product_id="p1")
    clips = E(recipe_id="r2", name="Film clip", makes=8, product_id="")
    unsold = E(recipe_id="r3", name="Twine winder", makes=1, product_id="")
    monkeypatch.setattr("core.print_queue.recipes_printed", lambda context: [racks, clips, unsold])
    orders = [E(recipe_id="r1", quantity=3, status="Delivered", created_at="2026-11-10T09:00:00"),
              E(recipe_id="r1", quantity=5, status="Open", created_at="2026-11-25T09:00:00"),
              E(recipe_id="r1", quantity=9, status="Cancelled", created_at="2026-11-25T09:00:00"),
              E(recipe_id="r1", quantity=40, status="Delivered", created_at="2026-08-01T09:00:00"),  # too long ago
              E(recipe_id="r2", quantity=2, status="Delivered", created_at="2026-11-20T09:00:00")]
    context = E(business=E(orders=orders),
                products=E(get_product=lambda pid: E(quantity_in_stock=1) if pid == "p1" else None))
    rows = shelf_plan.for_shop(context, date(2026, 11, 30))
    assert [r["name"] for r in rows] == ["Film clip", "Egg rack"]
    rack = rows[1]
    assert (rack["sold"], rack["keep"], rack["on_hand"], rack["plates"]) == (8, 2, 1, 1)
    clip = rows[0]
    assert (clip["sold"], clip["keep"], clip["pieces"], clip["plates"]) == (16, 4, 4, 1)
    said = shelf_plan.say(context, date(2026, 11, 30))
    assert said.startswith("For the shelf, Film clip: 16 sold in eight weeks, keep 4, you have 0, so print 1 (4 pieces)")
    assert shelf_plan.say(E(business=E(orders=[]), products=None), date(2026, 11, 30)).startswith("Nothing printed")
