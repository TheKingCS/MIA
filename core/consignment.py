"""
core.consignment
==================

Consignment (docs/future/MAKER_BUSINESS_OS_PLAN.md sections 5 and 6): which shops hold which of his pieces, what sold,
and what each owes at month end.

**What it does.**
- `consign.place`: pieces of a product (core/product_manager.py) left at a shop, at a price, with the shop's cut (a
  percent; the shop is made the first time it's named, its cut kept for next time). The pieces come out of his stock
  on hand, since they're on the shop's shelf and can't sell anywhere else.
- `consign.sold`: some sold there (he says, or the shop reports): the sale goes in the workshop ledger at the full
  price (`add_revenue` with the product and how many, noted `consignment:<shop>`; the stock already left at placing).
- `consign.settle`: the shop paid for a month: its sales that month are settled, and the shop's cut goes in the ledger
  as a Fees expense, so the books show the price and the cut both.
- `owed(context, shop, month)`: sales not settled in the month × (1 - cut).

**How.** The household's `consignment.json` (core/maker_store.py, undoable): `shops`, `placements`. `offer(context,
now)` at month end (the last `MONTH_END_DAYS` days and the first days of the next) says what each shop owes for the
month (topic `consignment_settle`). `say(context, words)` answers "what's at the gallery?" and "what do the shops owe
me?".
"""

from __future__ import annotations

from datetime import date, datetime, timedelta
from typing import Optional

from core.logger import get_logger
from core.maker_store import MakerStore, day, money, new_id, number, store_for

log = get_logger(__name__)

MONTH_END_DAYS = 3


class ConsignmentBook(MakerStore):
    """The household's consignment (`shops`: {id, name, cut_pct}; `placements`: {id, shop_id, product_id, name,
    quantity, price, placed_on, sold [{id, date, quantity, amount, entry_id, settled}]})."""

    FILE = "consignment.json"
    ATTR = "consignment"
    LISTS = ("shops", "placements")


def book(context) -> ConsignmentBook:
    """The household's ConsignmentBook, kept on the context."""
    return store_for(context, ConsignmentBook)


def shop_named(context, shop_id: str = "", name: str = "") -> Optional[dict]:
    """A shop by id, else by its name (exactly, any case), else None."""
    store = book(context)
    if shop_id:
        return store.get("shops", shop_id)
    said = " ".join(str(name or "").lower().split())
    return next((s for s in store.items("shops") if s["name"].lower() == said), None)


def on_shelf(placement: dict) -> float:
    """Pure logic. Pieces still at the shop: placed less sold."""
    return round(float(placement["quantity"]) - sum(float(s["quantity"]) for s in placement.get("sold") or []), 4)


def owed_from(placements: list, cut_pct: float, month: str) -> dict:
    """Pure logic. {sales, gross, cut, owed} for the month's unsettled sales ("YYYY-MM")."""
    gross = sum(float(s["amount"]) for p in placements for s in p.get("sold") or []
                if s["date"][:7] == month and not s.get("settled"))
    cut = round(gross * cut_pct / 100, 2)
    sales = sum(1 for p in placements for s in p.get("sold") or [] if s["date"][:7] == month and not s.get("settled"))
    return {"sales": sales, "gross": round(gross, 2), "cut": cut, "owed": round(gross - cut, 2)}


def place(context, product_id: str, quantity, shop: str = "", shop_id: str = "", cut_pct=None, price=None,
          on: str = "") -> dict:
    """Pieces left at a shop (made the first time, its cut kept), taken out of stock on hand. The placement."""
    products = getattr(context, "products", None)
    product = products.get_product(product_id) if products is not None and product_id else None
    if product is None:
        raise ValueError("Which product? It has to be one of your products.")
    count = number(quantity, "How many")
    if not count:
        raise ValueError("How many pieces did you leave there?")
    if count > float(product.quantity_in_stock or 0):
        raise ValueError(f"Only {float(product.quantity_in_stock or 0):g} {product.name} in stock.")
    store = book(context)
    found = shop_named(context, shop_id, shop)
    cut = number(cut_pct, "The shop's cut")
    if found is None:
        if not str(shop or "").strip():
            raise ValueError("Which shop?")
        if cut is None:
            raise ValueError(f"What's {shop}'s cut (a percent)?")
        if cut > 100:
            raise ValueError("The cut is a percent, 0 to 100.")
        found = store.add("shops", {"name": str(shop).strip(), "cut_pct": cut})
    elif cut is not None and cut != found["cut_pct"]:
        store.update("shops", found["id"], cut_pct=cut)
    each = number(price, "The price", float(product.base_price or 0))
    products.adjust_stock(product.product_id, -count)
    return store.add("placements", {"shop_id": found["id"], "product_id": product.product_id, "name": product.name,
                                    "quantity": count, "price": each,
                                    "placed_on": (day(on) or date.today()).isoformat(), "sold": []})


def sold(context, placement_id: str = "", quantity=1, amount=None, on: str = "", shop: str = "",
         product_id: str = "") -> dict:
    """Pieces sold at a shop, recorded in the ledger at the full price. The placement."""
    store = book(context)
    placement = store.get("placements", placement_id) if placement_id else None
    if placement is None and (shop or product_id):
        s = shop_named(context, name=shop) if shop else None
        candidates = [p for p in store.items("placements") if on_shelf(p) > 0
                      and (s is None or p["shop_id"] == s["id"]) and (not product_id or p["product_id"] == product_id)]
        placement = candidates[0] if len(candidates) == 1 else None
    if placement is None:
        raise ValueError("Which pieces at which shop?")
    count = number(quantity, "How many", 1)
    if not count or count > on_shelf(placement):
        raise ValueError(f"{on_shelf(placement):g} {placement['name']} are at the shop.")
    total = number(amount, "What they sold for", round(count * placement["price"], 2))
    when = (day(on) or date.today()).isoformat()
    shop_rec = store.get("shops", placement["shop_id"]) or {"name": "a shop"}
    ledger = getattr(context, "ledger", None)
    entry_id = ""
    if ledger is not None:
        entry = ledger.add_revenue(total, description=f"Sold {placement['name']} at {shop_rec['name']}", date=when,
                                   product_id=placement["product_id"], quantity_sold=count,
                                   notes=f"consignment:{shop_rec['name']}")
        entry_id = entry.entry_id
    sale = {"id": new_id(), "date": when, "quantity": count, "amount": total, "entry_id": entry_id, "settled": False}
    return store.update("placements", placement["id"], sold=list(placement["sold"]) + [sale])


def owed(context, shop_id: str, month: str) -> dict:
    """What a shop owes for a month ("YYYY-MM"): {sales, gross, cut, owed}."""
    s = book(context).get("shops", shop_id)
    if s is None:
        raise ValueError("That shop isn't there anymore.")
    return owed_from([p for p in book(context).items("placements") if p["shop_id"] == shop_id], s["cut_pct"], month)


def settle(context, shop_id: str = "", month: str = "", shop: str = "") -> dict:
    """A shop paid for a month (last month when blank): its sales settled and its cut in the ledger as a Fees
    expense. What was owed."""
    s = shop_named(context, shop_id, shop)
    if s is None:
        raise ValueError("Which shop?")
    if not month:
        first = date.today().replace(day=1)
        month = (first - timedelta(days=1)).strftime("%Y-%m")
    found = owed(context, s["id"], month)
    if not found["sales"]:
        raise ValueError(f"{s['name']} has no unsettled sales in {month}.")
    store = book(context)
    for p in store.items("placements"):
        if p["shop_id"] == s["id"]:
            p["sold"] = [{**x, "settled": True} if x["date"][:7] == month else x for x in p.get("sold") or []]
    store.save()
    ledger = getattr(context, "ledger", None)
    if ledger is not None and found["cut"]:
        ledger.add_expense(found["cut"], category="Fees", description=f"{s['name']}'s consignment cut, {month}",
                           notes=f"consignment:{s['name']}")
    return {**found, "shop": s["name"], "month": month}


def say(context, words: str = "", today: Optional[date] = None) -> str:
    """What's at each shop (or the one his words name) and what each owes this month."""
    today = today or date.today()
    store = book(context)
    shops = store.items("shops")
    if not shops:
        return ("No pieces out on consignment. Say \"I left 4 walnut spoons at the gallery, they take 30%\" and I'll "
                "keep track of what sells and what they owe.")
    said = str(words or "").lower()
    chosen = [s for s in shops if s["name"].lower() in said] or shops
    month = today.strftime("%Y-%m")
    parts = []
    for s in chosen:
        here = [p for p in store.items("placements") if p["shop_id"] == s["id"]]
        shelf = [f"{on_shelf(p):g} {p['name']}" for p in here if on_shelf(p) > 0]
        o = owed_from(here, s["cut_pct"], month)
        parts.append(f"{s['name']} ({s['cut_pct']:g}% cut): " + (", ".join(shelf) if shelf else "nothing on the shelf")
                     + (f"; owes {money(o['owed'])} for this month so far" if o["sales"] else ""))
    return ". ".join(parts) + "."


def offer(context, now: datetime) -> list:
    """The daily check at month end: what each shop owes for the month closing (or just closed), once a shop a
    month."""
    from core.communication_gate import AMBIENT, Candidate

    today = now.date()
    last = (today.replace(day=28) + timedelta(days=4)).replace(day=1) - timedelta(days=1)
    if (last - today).days < MONTH_END_DAYS:
        month = today.strftime("%Y-%m")
    elif today.day <= MONTH_END_DAYS:
        month = (today.replace(day=1) - timedelta(days=1)).strftime("%Y-%m")
    else:
        return []
    out = []
    try:
        for s in book(context).items("shops"):
            o = owed(context, s["id"], month)
            if o["sales"]:
                out.append(Candidate(topic="consignment_settle", title=f"{s['name']} owes {money(o['owed'])}",
                                     message=f"For {month}: {o['sales']} sale{'s' if o['sales'] != 1 else ''}, "
                                             f"{money(o['gross'])}, less their {s['cut_pct']:g}% "
                                             f"({money(o['cut'])}): {money(o['owed'])} to you.",
                                     urgency=AMBIENT, fingerprint=f"consign-{s['id']}-{month}"))
    except Exception:  # noqa: BLE001 - a store that can't be read never breaks the check
        log.exception("Consignment: couldn't be read")
    return out
