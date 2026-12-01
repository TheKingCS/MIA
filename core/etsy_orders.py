"""
core.etsy_orders
==================

His Etsy sales brought in as orders (docs/future/PRINT_BUSINESS_PLAN.md step 5; DEC-0297: his printed products sell on
Etsy first). Etsy lets a seller download what sold as a CSV file (Shop Manager, Settings, Options, Download Data:
"Orders" and "Order Items"); MIA reads that file, never his Etsy account, so nothing of his leaves the PC and nothing
on Etsy is changed.

- **Reading it** (`read`): the order items file, one row an item sold (its order number, the buyer's name, the item's
  title, how many and the price), or the orders file (one row an order, its items as a count). Columns are found by
  their names as Etsy writes them, in any order; a file that isn't one of Etsy's is said, never guessed at.
- **What each item is** (`product_for`): the printed product whose listing it is: the item's title begins with the
  recipe's name, the way MIA's own listing titles do ("Mini planter | PLA 3D printed | 3 x 3 x 3 in"), the longest
  name winning; an item no printed product names is said, not ordered.
- **Bringing them in** (`import_orders`, the action `printshop.import_orders`, records, undoable): each sale not
  brought in before (its Etsy order number is kept in the order's notes, "Etsy order 1234567890") becomes an order of
  the product's recipe, for as many prints as make the pieces sold, at what it sold for, for the buyer (a customer made
  the first time). They show at once among the orders to print (core/print_queue.orders_to_print). Etsy's own API
  brings the same sales in by itself once he's connected it (core/etsy_api.sync, through `import_sales`).
- **Where the file comes from** (`latest_download`): the newest Etsy orders file in his Downloads folder (its name as
  Etsy gives it, "EtsySoldOrderItems..." or "EtsySoldOrders..."), so "import my Etsy orders" works by voice; the
  Printer page takes the file too.
"""

from __future__ import annotations

import csv
import io
import math
import re
from pathlib import Path
from typing import Optional

from core.logger import get_logger

log = get_logger(__name__)

MAX_BYTES = 1_000_000  # an orders file of a year's sales is far smaller
_COLUMNS = {  # what MIA needs: the names Etsy uses for it
    "order": ("order id", "order number"),
    "buyer": ("ship name", "full name", "buyer", "buyer user id"),
    "item": ("item name", "title"),
    "quantity": ("quantity", "number of items"),
    "price": ("item total", "price", "order value", "order total"),
    "date": ("sale date", "date paid", "order date"),
}


def _header(row: list) -> dict:
    """Pure logic. Which column holds each thing MIA needs ({} when the order number or the item can't be found)."""
    names = [str(c or "").strip().lower() for c in row]
    found = {}
    for key, wanted in _COLUMNS.items():
        for name in wanted:
            if name in names:
                found[key] = names.index(name)
                break
    return found if "order" in found and ("item" in found or "quantity" in found) else {}


def _money(text) -> float:
    """Pure logic. A price as Etsy writes it ("12.00", "$12.00"); 0 when it isn't one."""
    from core.filament import amount

    return amount(text) or 0.0


def read(text: str) -> list[dict]:
    """Pure logic. An Etsy orders file as its sales: [{order, buyer, item, quantity, price, date}], one a row. ValueError
    for a file that isn't one of Etsy's orders files, or is too big to be one."""
    if len(text or "") > MAX_BYTES:
        raise ValueError("That file is too big to be an Etsy orders file.")
    rows = list(csv.reader(io.StringIO((text or "").lstrip("﻿"))))
    if not rows:
        raise ValueError("That file is empty.")
    columns = _header(rows[0])
    if not columns:
        raise ValueError("That isn't an Etsy orders file: download Orders or Order Items from Etsy's Shop Manager "
                         "(Settings, Options, Download Data).")
    out = []
    for row in rows[1:]:
        get = lambda key: row[columns[key]].strip() if key in columns and columns[key] < len(row) else ""  # noqa: E731
        order = get("order")
        if not order:
            continue
        try:
            quantity = max(1, int(float(get("quantity") or 1)))
        except ValueError:
            quantity = 1
        out.append({"order": order, "buyer": get("buyer"), "item": get("item"), "quantity": quantity,
                    "price": _money(get("price")), "date": get("date")})
    return out


def product_for(context, title: str):
    """The printed recipe an item's title names: its title begins with the recipe's name (the longest winning);
    None."""
    from core.print_queue import recipes_printed

    said = " ".join(str(title or "").lower().split())
    best, length = None, 0
    for recipe in recipes_printed(context):
        name = " ".join(recipe.name.lower().split())
        if name and len(name) > length and (said == name or said.startswith(name + " ") or
                                            said.startswith(name + "|") or said.startswith(name + " |")):
            best, length = recipe, len(name)
    return best


def _known(context) -> set:
    """The Etsy order numbers already brought in (from the orders' notes)."""
    book = getattr(context, "business", None)
    found = set()
    for order in (book.orders if book is not None else []):
        found.update(re.findall(r"Etsy order ([^\s,]+)", order.notes or ""))
    return found


def plan(context, text: str) -> dict:
    """What a file would bring in (`plan_sales` of its sales). ValueError for a file that isn't Etsy's."""
    return plan_sales(context, read(text))


def plan_sales(context, sales: list[dict]) -> dict:
    """What these sales would bring in: {new: [{order, buyer, recipe, recipe_id, pieces, prints, price}], known: count,
    unknown: [item titles no printed product names]}."""
    known = _known(context)
    new, unknown, seen = [], [], set()
    for sale in sales:
        key = (sale["order"], sale["item"])
        if sale["order"] in known:
            continue
        if key in seen:
            continue
        seen.add(key)
        recipe = product_for(context, sale["item"])
        if recipe is None:
            unknown.append(sale["item"] or f"order {sale['order']}")
            continue
        makes = max(1.0, float(recipe.makes or 1))
        new.append({"order": sale["order"], "buyer": sale["buyer"] or "Etsy buyer", "recipe": recipe.name,
                    "recipe_id": recipe.recipe_id, "pieces": sale["quantity"],
                    "prints": max(1, math.ceil(sale["quantity"] / makes)), "price": sale["price"],
                    "date": sale["date"]})
    return {"new": new, "known": len({s["order"] for s in sales} & known), "unknown": unknown}


def import_orders(context, text: str) -> str:
    """Brings each new sale in a file in as an order (`import_sales`). ValueError for a file that isn't Etsy's or
    nothing new in it."""
    return import_sales(context, read(text))


def import_sales(context, sales: list[dict]) -> str:
    """Brings each new sale in as an order (see the module docstring), from a file or from Etsy itself
    (core/etsy_api.sync); says how many, and what it couldn't place. ValueError for nothing new."""
    book = getattr(context, "business", None)
    if book is None:
        raise ValueError("The business book isn't on this MIA.")
    got = plan_sales(context, sales)
    if not got["new"]:
        reason = "everything in it is in already" if got["known"] else "no sale in it is one of your printed products"
        raise ValueError(f"Nothing new to bring in: {reason}." + (
            f" Not matched: {', '.join(got['unknown'][:5])}." if got["unknown"] else ""))
    by_name = {c.name.lower(): c for c in book.customers}
    made = []
    for sale in got["new"]:
        customer = by_name.get(sale["buyer"].lower())
        if customer is None:
            customer = book.add_customer(sale["buyer"], notes="From Etsy")
            by_name[customer.name.lower()] = customer
        title = f"Etsy #{sale['order']}: {sale['pieces']} {sale['recipe']}"
        book.add_order(title, customer_id=customer.customer_id, recipe_id=sale["recipe_id"],
                       quantity=sale["prints"], price=sale["price"],
                       notes=f"Etsy order {sale['order']}" + (f", sold {sale['date']}" if sale["date"] else ""))
        made.append(title)
    said = f"Brought in {len(made)} Etsy order{'s' if len(made) != 1 else ''}: {'; '.join(made[:4])}" + (
        f" and {len(made) - 4} more" if len(made) > 4 else "") + ". They're waiting to be queued on the Printer page."
    if got["unknown"]:
        said += f" Not one of your printed products, so not brought in: {', '.join(got['unknown'][:5])}."
    return said


def latest_download(folder: Optional[Path] = None) -> Optional[Path]:
    """The newest Etsy orders file in his Downloads folder (EtsySoldOrderItems... or EtsySoldOrders..., .csv), or
    None."""
    folder = Path(folder) if folder is not None else Path.home() / "Downloads"
    try:
        found = [p for p in folder.glob("EtsySoldOrder*.csv") if p.is_file()]
    except OSError:
        return None
    return max(found, key=lambda p: p.stat().st_mtime) if found else None


def _text_of(params) -> str:
    """The file's text from the action's params: given (from the page), else the newest download."""
    text = str((params or {}).get("text") or "")
    if text:
        return text
    path = latest_download(getattr(_context_hint, "downloads", None))
    if path is None:
        raise ValueError("I don't see an Etsy orders file in your Downloads: download Order Items from Etsy's Shop "
                         "Manager (Settings, Options, Download Data), or add the file on the Printer page.")
    if path.stat().st_size > MAX_BYTES:
        raise ValueError("That file is too big to be an Etsy orders file.")
    return path.read_text(encoding="utf-8-sig", errors="replace")


class _Hint:
    """Where a test points the Downloads folder (`downloads`); None for his own."""
    downloads = None


_context_hint = _Hint()


def _describe(context, params) -> str:
    """The approval sentence for printshop.import_orders: how many orders, and for whom."""
    got = plan(context, _text_of(params))
    if not got["new"]:
        raise ValueError("Nothing new to bring in from that file." + (
            f" Not matched: {', '.join(got['unknown'][:5])}." if got["unknown"] else ""))
    names = "; ".join(f"{s['buyer']}: {s['pieces']} {s['recipe']}" for s in got["new"][:4])
    return f"Bring in {len(got['new'])} Etsy order{'s' if len(got['new']) != 1 else ''} ({names})"


def _do(context, params) -> str:
    """Does printshop.import_orders."""
    return import_orders(context, _text_of(params))


def _register() -> None:
    """Puts printshop.import_orders on the action contract (core/actions.py imports this module)."""
    from core.actions import ACTION_TYPES, ActionError, ActionType

    def wrap(do):
        def run(context, params):
            try:
                return do(context, params or {})
            except ValueError as problem:
                raise ActionError(str(problem)) from None
        return run

    ACTION_TYPES["printshop.import_orders"] = ActionType(
        "printshop.import_orders", "Bring In Etsy Orders", {"text": "the orders file's text (else his newest download)"},
        wrap(_describe), wrap(_do))


_register()
