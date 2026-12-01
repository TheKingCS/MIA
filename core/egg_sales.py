"""
core.egg_sales
================

"I want to start selling eggs", answered from his own flock in code (the eighteenth live sweep, 2026-12-01: it was
the model asking "Should I add eggs to the grocery list?"): what his hens laid this week and how many dozen that is,
what a dozen costs him in feed and a carton (his floor price, never a market price made up; only the flocks with
eggs logged count), and the steps to start:
the rules, cartons and labels, keeping them cold, where farm eggs sell, and logging each sale so the money is counted.

Read only. His flock's numbers come from core/flock.figures (the last 7 and 30 days of his log).
"""

from __future__ import annotations

from datetime import date
from typing import Optional

from core.logger import get_logger

log = get_logger(__name__)

CARTON = 0.50  # a new carton, roughly


def start_selling(context, today: Optional[date] = None) -> str:
    """For "I want to start selling eggs": his eggs a week and dozens, his feed-and-carton floor per dozen, and the
    steps to start selling."""
    from core.region import money

    today = today or date.today()
    flock_store = getattr(context, "flock", None)
    rows = list(getattr(flock_store, "flocks", None) or [])
    parts = []
    if rows:
        try:
            from core.flock import figures

            hens = week = month = feed = 0.0
            for f in rows:  # only the flocks with eggs logged: ducks or meat birds with none never count (the review)
                got = figures(f, flock_store.entries_for(f.flock_id), today)
                if not (got.get("month") or 0):
                    continue
                hens += max(0, int(f.hens))
                week += got.get("week") or 0
                month += got.get("month") or 0
                feed += got.get("feed_cost_month") or 0
            hens = int(hens) or sum(max(0, int(f.hens)) for f in rows)
            if week:
                parts.append(f"Your {hens} hens laid {week:g} eggs in the last 7 days: about {week / 12:.1f} dozen a "
                             "week, less what your house eats.")
            elif hens:
                parts.append(f"You have {hens} hens but no eggs logged this week; log a few days (\"collected 8 eggs\") "
                             "and I'll say how many dozen you have to sell.")
            per_dozen = feed / (month / 12) if month and feed else None
            if per_dozen:
                parts.append(f"A dozen costs you about {money(per_dozen)} in feed (the last 30 days) and about "
                             f"{money(CARTON)} for a new carton, so {money(per_dozen + CARTON)} is your floor before "
                             "your time.")
            else:
                parts.append(f"Log your feed (\"bought 50 lb of layer feed for {money(18)}\") and I'll work out what "
                             "a dozen costs you, your floor price.")
        except Exception:  # noqa: BLE001 - the steps still stand
            log.exception("Couldn't read the flock for selling eggs")
    else:
        parts.append("There's no flock in MIA yet: add yours in Flock (the hens you have) and log eggs as you collect "
                     "them, and I'll say how many dozen you have to sell.")
    parts.append("To start: check your state's rules first (many let a small flock sell from home or a farm stand, "
                 "often with a label giving your name and address and \"ungraded\"; some ban reused store cartons). "
                 "Collect daily, keep them clean and in the fridge, and sell them within a few weeks. Price at or a "
                 "little under what farm eggs go for near you (a farm stand, the feed store's board, local listings), "
                 "never under your floor. Start with neighbors, coworkers and a sign at the road.")
    parts.append(f"Tell me each sale (\"sold 3 dozen eggs for {money(15)}\") and I'll keep the count and the money.")
    return " ".join(parts)


def register_egg_sales_actions(registry) -> None:
    """Registers start_selling_eggs (read only)."""
    from core.assistant_actions import AssistantAction

    registry.register(AssistantAction(
        name="start_selling_eggs", domain="flock",
        description="How to start selling his eggs: his eggs a week and dozens, his feed-and-carton floor price, the "
                    "rules, cartons, where to sell, and logging sales.",
        parameters={"type": "object", "properties": {}, "required": []},
        handler=lambda c, a: start_selling(c),
        trigger_phrases=("start selling eggs", "sell my eggs", "selling eggs"),
    ))
