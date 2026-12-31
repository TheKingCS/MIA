"""
core.side_start
=================

"I have $500 to start a side business, what should I do?" answered from what he already has, in code (the twentieth
live sweep, 2026-12-01: the business plan had asked him what his skills were). It builds on core/side_hustle (what
already sells, his hens, his courses, his equipment: starts that cost nothing new, said first), then adds the starts
that take money, each with what it takes from his budget and the first step, cheapest first:

- **Eggs** (his flock, core/egg_sales): his dozens a week and his floor price; cartons and a sign to start.
- **3D prints** (his printer, core/bambu.the_printer): catalog parts homesteaders buy, their plastic a piece
  (core/print_sell.catalog_rows); a spool or two to start.
- **His workshop's products** (core/product_pricing.checked): the one that clears its floor by the most, a batch's
  materials to start.
- **Seedlings and produce** (always open to a gardener): trays, mix and seed, and a market stall's fee.

What each earns is from his records where they have it, else said as typical; nothing is bought or listed.
A business his words have already chosen ("custom laser-engraved cutting boards as a side business",
`chosen_business`) gets no list of other starts: the list is for choosing one (the C01-T02 live run, D-031).
"""

from __future__ import annotations

import re
from datetime import date
from typing import Optional

from core.logger import get_logger

log = get_logger(__name__)

SEEDLING_START = 60  # trays, seed-starting mix and seed for a first batch, typical (and one stall day, below)
MARKET_STALL = (15, 40)  # a farmers' market stall a day, typical
EGG_START = 25  # 20 dozen cartons and a roadside sign, typical
SPOOL = 20  # a kilogram of PLA, typical


def budget_in(words: str) -> Optional[float]:
    """Pure logic. The money his words say he has to start with ("$500", "500 dollars", "1.5k"), or None."""
    found = re.search(r"\$\s?(\d[\d,]*(?:\.\d+)?)(k)?\b|\b(\d[\d,]*(?:\.\d+)?)(k)?\s*(?:dollars|bucks)\b|"
                      r"\b(\d[\d,]*(?:\.\d+)?)(k)\b", str(words or ""), re.I)
    if not found:
        return None
    raw = (found.group(1) or found.group(3) or found.group(5)).replace(",", "")
    return float(raw) * (1000 if (found.group(2) or found.group(4) or found.group(6)) else 1)


def _whole(amount: float) -> str:
    """Pure logic but for the currency. Money in whole units ("$500")."""
    from core.region import money

    return money(amount, ",.0f")


def ideas(context, today: Optional[date] = None) -> list[dict]:
    """What he can start selling from what he has: [{name, start, text}], cheapest start first; a product of his whose
    materials aren't costed yet has `start` None (after the known ones)."""
    from core.region import money

    today = today or date.today()
    out = []
    flock = getattr(context, "flock", None)
    if list(getattr(flock, "flocks", None) or []):
        try:
            from core.flock import figures

            week = month = feed = 0.0
            for f in flock.flocks:
                got = figures(f, flock.entries_for(f.flock_id), today)
                week, month, feed = week + (got.get("week") or 0), month + (got.get("month") or 0), \
                    feed + (got.get("feed_cost_month") or 0)
            floor = f", your floor {money(feed / (month / 12) + 0.5)} a dozen" if month and feed else ""
            dozens = f"about {week / 12:.1f} dozen a week, less what your house eats" if week else "log your eggs first"
            out.append({"name": "Eggs", "start": EGG_START, "text": (
                f"Eggs from your flock: {dozens}{floor}. About {_whole(EGG_START)} for cartons and a roadside sign; "
                "check your state's rules, then tell neighbors and coworkers.")})
        except Exception:  # noqa: BLE001 - the rest still stand
            log.exception("Side start: the flock couldn't be read")
    try:
        from core import bambu

        printer = bambu.the_printer()
    except Exception:  # noqa: BLE001
        printer = None
    if printer is not None:
        try:
            from core.print_sell import catalog_rows

            rows = catalog_rows()[:3]
            parts = "; ".join(f"{r['name'].lower()} about {money(r['plastic'])} of plastic" for r in rows)
            out.append({"name": "3D prints", "start": SPOOL * 2, "text": (
                f"Prints from your printer: {parts}. About {_whole(SPOOL * 2)} for two spools; print a few, "
                "and list them locally or on Etsy.")})
        except Exception:  # noqa: BLE001
            log.exception("Side start: the print catalog couldn't be read")
    try:
        from core.product_pricing import checked

        priced = [r for r in checked(context) if r.get("price")]
        costed = [r for r in priced if r.get("materials") is not None]
        if costed:
            best = max(costed, key=lambda r: float(r["price"]) - float(r["materials"] or 0))
            batch = round(float(best["materials"] or 0) * 5, 2)
            out.append({"name": best["name"], "start": batch, "text": (
                f"{best['name']} from your shop: sells at {money(best['price'])}, about "
                f"{money(best['materials'])} in materials each; about {_whole(batch)} makes a batch of 5.")})
        elif priced:  # priced, but no build costed yet: said as that, never a made-up cost
            best = max(priced, key=lambda r: float(r["price"]))
            out.append({"name": best["name"], "start": None, "text": (
                f"{best['name']} from your shop, at {money(best['price'])}: its materials aren't costed yet; log a "
                "build of it and I'll say what a batch takes and what each one keeps.")})
    except Exception:  # noqa: BLE001
        log.exception("Side start: the products couldn't be read")
    out.append({"name": "Seedlings", "start": SEEDLING_START + MARKET_STALL[0], "text": (
        f"Vegetable and herb seedlings in spring: about {_whole(SEEDLING_START)} for trays, mix and seed, and "
        f"{_whole(MARKET_STALL[0])} to {_whole(MARKET_STALL[1])} a day for a market stall (typical); tomatoes and "
        "peppers sell best.")})
    return sorted(out, key=lambda i: (i["start"] is None, i["start"] or 0))


# The business already chosen in his words ("I want to offer custom laser-engraved cutting boards as a side business",
# "a side business selling honey"): the starts from his records don't answer it (the C01-T02 live run, D-031: seedlings
# had come back for cutting boards).
_CHOSEN = re.compile(r"\b(?:offer|offering|sell|selling|make|making|do|doing|start|starting|run|running|open|opening)\s+"
                     r"(?P<a>(?!(?:a|my|some|something|anything|what|which)\b)[\w' -]{3,60}?)\s+as (?:a |my )?(?:side )?"
                     r"(?:business|hustle|gig)\b|\bside (?:business|hustle|gig) (?:selling|making|doing|offering|of)\s+"
                     r"(?P<b>(?!(?:what|something|anything)\b)[\w' -]{3,60}?)(?=[.,;!?]|$)", re.I)


def chosen_business(words: str) -> Optional[str]:
    """Pure logic. The side business his words have already chosen ("custom laser-engraved cutting boards"), or None
    when they ask what to start."""
    found = _CHOSEN.search(str(words or ""))
    if not found:
        return None
    return " ".join((found.group("a") or found.group("b") or "").split()) or None


def say(context, words: str = "", today: Optional[date] = None) -> str:
    """For "I have $500 to start a side business": the starts that cost nothing new (core/side_hustle.ideas, his
    eggs included), then those that take money within the budget his words say, cheapest first; a product not costed
    yet said apart, never as fitting a budget. A business his words have already chosen (`chosen_business`) gets
    no list of other starts: what it takes is worked out from what's known about it, and his records add to that."""
    chosen = chosen_business(words)
    if chosen:
        return (f"You've already picked it: {chosen}. My list of starts from your records is for choosing one, so it "
                "doesn't apply here. Its first month is planned from what's known about selling it.")
    budget = budget_in(words)
    free = []
    try:
        from core.side_hustle import ideas as already

        free = already(context, today)
    except Exception:  # noqa: BLE001 - the costed starts still stand
        log.exception("Side start: the side hustle ideas couldn't be read")
    rows = [r for r in ideas(context, today) if not (r["name"] == "Eggs" and any("Eggs" in f for f in free))]
    costed = [r for r in rows if r["start"] is not None and (budget is None or r["start"] <= budget)]
    uncosted = [r for r in rows if r["start"] is None]
    if not free and not costed:
        return (f"Nothing I know of in your records starts under {_whole(budget or 0)}. Tell me what you make or grow "
                "and I'll work out what it takes to sell it.")
    head = (f"With {_whole(budget)}, start with what you already have: " if budget is not None else
            "Start with what you already have: ")
    fits = [{"name": "", "text": f} for f in free] + costed
    lines = [f"{i}. {r['text']}" for i, r in enumerate(fits[:5], 1)]
    spent = sum(r["start"] for r in costed[:1])
    also = (" Also: " + " ".join(r["text"] for r in uncosted[:1])) if uncosted else ""
    leftover = (f" Keep the rest of the {_whole(budget)} as a cushion until the first sales come in."
                if budget and budget > spent else "")
    return head + " ".join(lines) + also + leftover + " Log each sale and I'll show which one pays best for your time."


def register_side_start_actions(registry) -> None:
    """Registers side_business_start (read only)."""
    from core.assistant_actions import AssistantAction

    registry.register(AssistantAction(
        name="side_business_start", domain="business",
        description="What side business he can start with a budget, from what he already has (his flock, his printer, "
                    "his shop's products, a garden), cheapest first, with the first step.",
        parameters={"type": "object", "properties": {"question": {"type": "string", "description": "his words"}},
                    "required": []},
        handler=lambda c, a: say(c, str(a.get("question") or "")), prompt_arg="question",
        trigger_phrases=("start a side business", "side hustle", "start a business with", "side business"),
    ))
