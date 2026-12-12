"""
core.square_sales
===================

A selling day's sales from Square, with no connection to Square at all: at the end of a market, festival or fair he
exports the day from Square's Dashboard (Reports, Item Sales, Export: the **Item Sales CSV**; or Transactions, Export:
the **Transactions CSV**) and saves or shares it; MIA reads the file, so nothing of his leaves the PC. Cash sales he
didn't ring up in Square are typed or said in the **plain-text EOD format** below.

**Reading a Square file** (`read_csv`): columns are found by their header names, in any order, lowercased and trimmed.
- Item Sales (one row an item line): `Date`, `Time`, `Item`, `Qty`, `Price Point Name`, `Net Sales` (else `Gross
  Sales`), `Transaction ID`, `Event Type` (a Refund row is skipped and said), and a payment column when the export has
  one (`Payment Method`, `Tender`, `Payment Type`, `Tender Type`).
- Transactions (one row a payment): `Date`, `Description` (its items, "2 x Spoon"), `Net Sales` (else `Gross Sales`,
  else `Total Collected`), `Cash` and `Card` (which one paid), `Transaction ID`. A payment of several different items
  can't be split into each one's money without guessing, so it's skipped and said: export Item Sales for those.
Money is read as Square writes it ("$12.00", "-$1.00", "($1.00)", "1,234.50"). Columns MIA doesn't use are known and
ignored; any column it doesn't know at all is said (`unknown_columns`), never guessed at, and a file without an item
and a quantity, or a Transaction ID and a description, isn't a Square sales export and is refused plainly.

**The plain-text EOD format** (`read_text`), one sale a line, blank lines and lines starting with # ignored:

    [quantity] [x] <item words> [for|@] <amount> [each|ea] [payment]

- `quantity`: a whole number first ("2 spoon ..."; "2x spoon" too); 1 when it isn't there.
- `amount`: the last number (a "$" allowed), the line's total ("2 spoon 50" is two spoons for 50 together), or each
  one's price when "@" comes before it or "each"/"ea" after it ("3 mug @ 15" is 45).
- `payment`: an optional last word: cash, card (credit, debit), venmo, paypal, zelle, cashapp, check, square.
- e.g. "2 spoon 50 cash", "walnut wand 40", "3 x mug @ 15 card". A line without an amount or an item is said as not
  understood; nothing in it is guessed.

**What each item is** (`match`): a product (core/product_manager.py) or craft recipe (core/craft_recipes.py) whose name
the item is, or begins with followed by " | ", " - ", " (", ", " or " / " (the longest name winning; a recipe before
a product of the same name, since its batches are the stock); the item with its price point name ("Spoon" "Walnut")
is tried first; a plural ("spoons") is its name too. A longer name that only starts the same ("Spoon rest") is never
it. An item that matches nothing is still money he took: it goes in the ledger by its own name, with no stock moved,
and is said.

**Bringing a day in** (`preview`, then the approved action `square.import_day`, core/listing_actions.py): each new
sale is recorded in the workshop ledger (core/ledger_manager.record_sale; a recipe's goods from its oldest batches
first, as core/goods_actions' `goods.sell` does) on its own date, tagged to that day's market day
(core/goods.market_tag: the one asked for, else the open one on that date, else any on that date). None is ever made:
without one the sales go in as direct sales, and that's said. Never twice: each row's key (its Transaction ID with the
item, price point and its place among identical rows; a typed line's date, words and place) is kept in the household's
`square_sales.json` (`SquareBook`) with the ledger entries it made and how it was paid. Then each product sold is
synced across its other listings (core/listing_sync.sync).

**The day's summary** (`day_report`, short enough for a phone): the total and pieces, by item, paid by (cash, card,
other, not said), the best seller, what's left in stock of what sold (less holds), and anything still to take down from
Marketplace or mark sold. `say(context, words, today)` answers "how did today go?".
"""

from __future__ import annotations

import csv
import io
import json
import re
from collections import defaultdict
from datetime import date, datetime
from pathlib import Path
from typing import Optional

from core.at_rest import open_text
from core.atomic_write import atomic_write_text
from core.data_recovery import notify_data_corruption
from core.logger import get_logger

log = get_logger(__name__)

MAX_BYTES = 2_000_000  # a season of item lines is far smaller
_FILE = "square_sales.json"
_ITEM_COLUMNS = {
    "date": ("date",), "time": ("time",), "item": ("item", "item name"), "qty": ("qty", "quantity"),
    "price_point": ("price point name", "variation"), "net": ("net sales",), "gross": ("gross sales",),
    "transaction": ("transaction id",), "event": ("event type",),
    "payment": ("payment method", "tender", "payment type", "tender type"),
}
_TRANSACTION_COLUMNS = {
    "date": ("date",), "time": ("time",), "description": ("description",), "net": ("net sales",),
    "gross": ("gross sales",), "collected": ("total collected",), "cash": ("cash",), "card": ("card",),
    "other_tender": ("other tender",), "other_type": ("other tender type",), "transaction": ("transaction id",),
    "event": ("event type",),
}
_KNOWN = {  # Square's other columns: read past, never said as unknown
    "time zone", "category", "sku", "modifiers applied", "discounts", "tax", "payment id", "device name", "notes",
    "details", "location", "dining option", "customer id", "customer name", "customer reference id", "unit", "count",
    "itemization type", "commission", "employee", "fulfillment note", "channel", "token", "card brand", "pan suffix",
    "service charges", "gift card sales", "tip", "partial refunds", "source", "card entry methods",
    "square gift card", "other tender note", "fees", "net total", "staff name", "staff id", "device nickname",
    "deposit id", "deposit date", "deposit details", "fee percentage rate", "fee fixed rate", "refund reason",
    "e-money", "buy now pay later", "cash app", "transaction status", "gtin", "vendor name", "vendor code",
    "item token", "price point token", "gross sales (net of discounts)", "order", "order reference id",
}
PAYMENTS = {"cash": "cash", "card": "card", "credit": "card", "debit": "card", "venmo": "venmo", "paypal": "paypal",
            "zelle": "zelle", "cashapp": "cash app", "check": "check", "cheque": "check", "square": "card"}
_SEPARATORS = (" | ", " - ", " (", ", ", " / ")


# ------------------------------------------------------------------ reading


def money_of(text) -> Optional[float]:
    """Pure logic. Money as Square writes it: "$12.00", "-$1.00", "($1.00)", "1,234.50"; None when it isn't any."""
    from core.filament import amount

    raw = str(text if text is not None else "").strip()
    if not raw:
        return None
    value = amount(raw)
    if value is None:
        return None
    negative = raw.startswith("-") or raw.startswith("(") or "-$" in raw or raw.endswith("-")
    return -value if negative else value


def day_of(text) -> Optional[str]:
    """Pure logic. A date as Square writes it ("2026-12-06", "12/06/2026", "12/6/26") as YYYY-MM-DD, else None."""
    raw = str(text or "").strip()[:10]
    for shape in ("%Y-%m-%d", "%m/%d/%Y", "%m/%d/%y"):
        try:
            return datetime.strptime(raw, shape).date().isoformat()
        except ValueError:
            continue
    return None


def _columns(names: list, wanted: dict) -> dict:
    """Pure logic. Which column holds each thing wanted, by header name."""
    found = {}
    for key, options in wanted.items():
        for option in options:
            if option in names:
                found[key] = names.index(option)
                break
    return found


def _keyed(rows: list[dict]) -> list[dict]:
    """Pure logic. Each row's key made unique by its place among identical rows (two of the same line are two
    sales)."""
    seen: dict = defaultdict(int)
    for row in rows:
        base = row["key"]
        seen[base] += 1
        row["key"] = f"{base}|{seen[base]}"
    return rows


def _payment_word(text: str) -> str:
    """Pure logic. A payment column's words as one of PAYMENTS' kinds, "other" for something else, "" for nothing."""
    low = str(text or "").strip().lower()
    if not low:
        return ""
    for word, kind in PAYMENTS.items():
        if word in low.replace(" ", ""):
            return kind
    return "other"


def read_csv(text: str, day: Optional[str] = None) -> dict:
    """Pure logic. A Square export as sales: {kind: "items"|"transactions", rows: [{key, date, item, price_point, qty,
    amount, payment, transaction, line}], skipped: [why], unknown_columns: [names]}. `day` stands in for a row whose
    date doesn't read. ValueError for a file that isn't a Square sales export, or is too big to be one."""
    if len(text or "") > MAX_BYTES:
        raise ValueError("That file is too big to be a day's Square export.")
    table = [r for r in csv.reader(io.StringIO((text or "").lstrip("﻿"))) if any(c.strip() for c in r)]
    if not table:
        raise ValueError("That file is empty.")
    names = [str(c or "").strip().lower() for c in table[0]]
    items = _columns(names, _ITEM_COLUMNS)
    payments = _columns(names, _TRANSACTION_COLUMNS)
    if "item" in items and "qty" in items:
        kind, columns = "items", items
    elif "transaction" in payments and "description" in payments:
        kind, columns = "transactions", payments
    else:
        raise ValueError("That isn't a Square sales export: export Item Sales (or Transactions) from Square's "
                         "Dashboard, Reports.")
    used = {names[i] for i in columns.values()}
    unknown = [n for n in names if n and n not in used and n not in _KNOWN
               and n not in {o for options in (*_ITEM_COLUMNS.values(), *_TRANSACTION_COLUMNS.values()) for o in options}]
    rows, skipped = [], []
    for number, row in enumerate(table[1:], start=2):
        get = lambda key: row[columns[key]].strip() if key in columns and columns[key] < len(row) else ""  # noqa: E731
        when = day_of(get("date")) or day
        if when is None:
            skipped.append(f"line {number}: its date doesn't read")
            continue
        if "refund" in get("event").lower():
            skipped.append(f"line {number}: a refund ({get('item') or get('description') or 'no item'})")
            continue
        if kind == "items":
            item = get("item")
            try:
                qty = float(get("qty") or 1)
            except ValueError:
                skipped.append(f"line {number}: its quantity doesn't read")
                continue
            amount = money_of(get("net"))
            amount = money_of(get("gross")) if amount is None else amount
            payment = _payment_word(get("payment"))
            point = get("price_point")
            if point.lower() == "regular":  # Square's name for an item's only price
                point = ""
            entries = [(item, point, qty, amount)]
        else:
            described = [p.strip() for p in get("description").split(",") if p.strip()]
            amount = money_of(get("net"))
            amount = money_of(get("gross")) if amount is None else amount
            amount = money_of(get("collected")) if amount is None else amount
            cash, card = money_of(get("cash")) or 0, money_of(get("card")) or 0
            payment = ("cash and card" if cash and card else "cash" if cash else "card" if card
                       else _payment_word(get("other_type")) if money_of(get("other_tender")) else "")
            parsed = []
            for part in described:
                found = re.match(r"^(\d+)\s*x\s+(.+)$", part, re.I)
                parsed.append((found.group(2).strip(), float(found.group(1))) if found else (part, 1.0))
            if len({name.lower() for name, _q in parsed}) > 1:
                skipped.append(f"line {number}: one payment for several items ({get('description')}): export Item "
                               "Sales to bring those in")
                continue
            if not parsed:
                skipped.append(f"line {number}: no item in its description")
                continue
            entries = [(parsed[0][0], "", sum(q for _n, q in parsed), amount)]
        for item, point, qty, money in entries:
            if not item:
                skipped.append(f"line {number}: no item")
                continue
            if qty <= 0 or (money is not None and money < 0):
                skipped.append(f"line {number}: {item} has a negative quantity or amount (a refund?)")
                continue
            if money is None:
                skipped.append(f"line {number}: {item} has no amount")
                continue
            tid = get("transaction")
            base = f"sq|{tid}|{item}|{point}" if tid else f"sq|{when}|{get('time')}|{item}|{point}|{qty:g}|{money:.2f}"
            rows.append({"key": base.lower(), "date": when, "item": item, "price_point": point, "qty": qty,
                         "amount": round(money, 2), "payment": payment, "transaction": tid,
                         "line": f"{qty:g} {item}{' (' + point + ')' if point else ''} {money:.2f}"})
    return {"kind": kind, "rows": _keyed(rows), "skipped": skipped, "unknown_columns": unknown}


def read_text(text: str, day: str) -> dict:
    """Pure logic. Typed or said sales in the plain-text EOD format (the module docstring) for `day` (YYYY-MM-DD), the
    same shape as read_csv's (kind "typed"); a line it can't read is in `skipped`, said as it was written."""
    rows, skipped = [], []
    for raw in str(text or "").splitlines():
        line = " ".join(raw.strip().split())
        if not line or line.startswith("#"):
            continue
        words = line.replace("$", " ").split()
        payment = ""
        if words and words[-1].lower() in PAYMENTS:
            payment = PAYMENTS[words.pop().lower()]
        each = False
        if words and words[-1].lower() in ("each", "ea"):
            words.pop()
            each = True
        amount = money_of(words.pop()) if words and re.fullmatch(r"[\d.,]+", words[-1]) else None
        if words and words[-1].lower() in ("@", "for", "at"):
            each = each or words.pop() in ("@", "at")
        qty = 1.0
        if words:
            first = re.fullmatch(r"(\d+)x?", words[0].lower())
            if first and len(words) > 1:
                qty = float(first.group(1))
                words.pop(0)
                if words and words[0].lower() == "x" and len(words) > 1:
                    words.pop(0)
        item = " ".join(words).strip()
        if amount is None or not item or qty <= 0:
            skipped.append(f"\"{line}\": not understood (it needs an item and an amount, like \"2 spoon 50 cash\")")
            continue
        total = round(amount * qty, 2) if each else round(amount, 2)
        rows.append({"key": f"typed|{day}|{line.lower()}", "date": day, "item": item, "price_point": "", "qty": qty,
                     "amount": total, "payment": payment, "transaction": "", "line": line})
    return {"kind": "typed", "rows": _keyed(rows), "skipped": skipped, "unknown_columns": []}


def looks_like_csv(text: str) -> bool:
    """Pure logic. Whether text is a CSV export (its first line has commas and a Square header word) rather than typed
    lines."""
    first = str(text or "").lstrip("﻿").split("\n", 1)[0].lower()
    return "," in first and any(w in first for w in ("item", "qty", "transaction id", "net sales", "gross sales"))


def read(text: str, day: Optional[str] = None) -> dict:
    """A Square export or typed lines, whichever the text is (`looks_like_csv`); `day` is the typed lines' date
    (today when not given)."""
    if looks_like_csv(text):
        return read_csv(text, day)
    return read_text(text, day or date.today().isoformat())


def latest_download(folder: Optional[Path] = None) -> Optional[Path]:
    """The newest Square sales export in his Downloads folder: a .csv whose header is Square's Item Sales or
    Transactions (Square names them "items-<dates>.csv" and "transactions-<dates>.csv"; the header is what decides),
    or None."""
    folder = Path(folder) if folder is not None else Path.home() / "Downloads"
    try:
        found = sorted((p for p in folder.glob("*.csv") if p.is_file()), key=lambda p: p.stat().st_mtime, reverse=True)
    except OSError:
        return None
    for path in found[:40]:
        try:
            with open(path, encoding="utf-8-sig", errors="replace") as handle:
                head = handle.readline()
        except OSError:
            continue
        names = [n.strip().lower() for n in next(csv.reader([head]), [])]
        if ("item" in names and "qty" in names) or ("transaction id" in names and "description" in names):
            return path
    return None


# ------------------------------------------------------------------ matching


def _norm(text: str) -> str:
    """Pure logic. A name lowercased with its spaces evened."""
    return " ".join(str(text or "").lower().split())


def fits(said: str, name: str) -> bool:
    """Pure logic. Whether an item said is this name: the same, its plural, or the name followed by a separator
    (" | ", " - ", " (", ", ", " / "); never a longer name that only begins the same."""
    said, name = _norm(said), _norm(name)
    if not name:
        return False
    if said in (name, name + "s", name + "es"):
        return True
    return any(said.startswith(name + sep) for sep in _SEPARATORS)


def match(context, item: str, price_point: str = "") -> Optional[dict]:
    """What an item is: {name, product_id, recipe_id}, the longest fitting name (a recipe before a product of the same
    name), the item with its price point tried first; None when nothing fits."""
    candidates = []
    recipes = getattr(context, "craft_recipes", None)
    for r in (recipes.all_recipes() if recipes is not None else []):
        candidates.append((r.name, 1, {"name": r.name, "product_id": r.product_id or "", "recipe_id": r.recipe_id}))
    products = getattr(context, "products", None)
    for p in (products.all_products() if products is not None else []):
        candidates.append((p.name, 0, {"name": p.name, "product_id": p.product_id, "recipe_id": ""}))
    tries = ([f"{item} {price_point}", f"{item} - {price_point}"] if price_point else []) + [item]
    for said in tries:
        fitting = [c for c in candidates if fits(said, c[0])]
        if fitting:
            return dict(max(fitting, key=lambda c: (len(_norm(c[0])), c[1]))[2])
    return None


# ------------------------------------------------------------------ the store


class SquareBook:
    """Which Square rows and typed lines are in the ledger already (their keys), with the ledger entries each made and
    how it was paid: the household's `square_sales.json`, written through atomic_write_text so undo restores it."""

    def __init__(self, context, data_dir: Optional[Path] = None) -> None:
        """Points at the household's file (data/ by default) and loads it."""
        from core.data_root import DATA_DIR

        self.context = context
        self.data_dir = Path(data_dir) if data_dir is not None else DATA_DIR
        self.path = self.data_dir / _FILE
        self.rows: dict = {}
        self._load()

    def _load(self) -> None:
        """Reads the file (undo calls this to reload); a damaged one is logged, reported and starts empty."""
        self.rows = {}
        if not self.path.exists():
            return
        try:
            self.rows = dict(json.loads(open_text(self.path)).get("rows") or {})
        except (ValueError, OSError, AttributeError):
            log.exception("Failed to load %s: starting empty.", _FILE)
            notify_data_corruption(self.context, _FILE)

    def reload(self) -> None:
        """Reads the file again."""
        self._load()

    def keep(self, key: str, **record) -> None:
        """Keeps one row as brought in."""
        self.rows[key] = record
        self.data_dir.mkdir(parents=True, exist_ok=True)
        atomic_write_text(self.path, json.dumps({"rows": self.rows}, indent=2), encoding="utf-8")

    def payment_of(self, entry_id: str) -> str:
        """How the sale a ledger entry came from was paid ("" when it wasn't said or isn't one of these)."""
        for record in self.rows.values():
            if entry_id in (record.get("entries") or []):
                return record.get("payment", "")
        return ""


def square_book(context) -> SquareBook:
    """The household's SquareBook: the context's own (`square_sales`), else one beside the ledger's files, kept on
    the context from then on."""
    found = getattr(context, "square_sales", None)
    if found is not None:
        return found
    ledger = getattr(context, "ledger", None)
    found = SquareBook(context, data_dir=getattr(ledger, "data_dir", None))
    try:
        context.square_sales = found
    except AttributeError:
        pass
    return found


# ------------------------------------------------------------------ bringing a day in


def market_for(context, day: str, market_id: str = ""):
    """The market day the sales of `day` belong to: the one asked for (ValueError when it isn't there), else the open
    one on that date, else any on that date; None when there's none (none is ever made)."""
    business = getattr(context, "business", None)
    if market_id:
        found = business.get_market(market_id) if business is not None else None
        if found is None:
            raise ValueError("That market day isn't there anymore.")
        return found
    markets = [m for m in (getattr(business, "markets", []) or []) if m.date == day]
    return next((m for m in markets if m.status == "open"), markets[-1] if markets else None)


def preview(context, text: str, day: Optional[str] = None, market_id: str = "") -> dict:
    """What bringing this in would do, changing nothing: {kind, new: [row with its match], known (count), skipped,
    unknown_columns, unmatched (items), markets: {date: market or None}, short: [stock warnings], total}. ValueError
    for a file that isn't Square's."""
    got = read(text, day)
    kept = square_book(context).rows
    new = [dict(r, match=match(context, r["item"], r["price_point"])) for r in got["rows"] if r["key"] not in kept]
    markets = {d: market_for(context, d, market_id) for d in sorted({r["date"] for r in new})}
    unmatched = sorted({r["item"] for r in new if r["match"] is None})
    wanted: dict = defaultdict(float)
    for r in new:
        if r["match"] and r["match"]["product_id"]:
            wanted[r["match"]["product_id"]] += r["qty"]
    short = []
    products = getattr(context, "products", None)
    for product_id, qty in wanted.items():
        product = products.get_product(product_id) if products is not None else None
        if product is not None and product.quantity_in_stock < qty:
            short.append(f"{product.name}: stock showed {product.quantity_in_stock:g}, {qty:g} sold, so it goes to 0")
    return {"kind": got["kind"], "new": new, "known": len(got["rows"]) - len(new), "skipped": got["skipped"],
            "unknown_columns": got["unknown_columns"], "unmatched": unmatched, "markets": markets, "short": short,
            "total": round(sum(r["amount"] for r in new), 2)}


def _money(x: float) -> str:
    """An amount in the person's currency (core.region.money)."""
    from core.region import money

    return money(x)


def preview_words(found: dict) -> str:
    """Pure logic. The approval sentence: how many sales and how much, for which day and market, and what won't fit."""
    new = found["new"]
    if not new:
        return "Nothing new to bring in" + (f": {found['known']} already in." if found["known"] else ".")
    pieces = sum(r["qty"] for r in new)
    days = []
    for d, market in found["markets"].items():
        days.append(f"{d} at {market.place or 'the market day'}" if market is not None
                    else f"{d} (no market day that date: direct sales)")
    text = f"Bring in {len(new)} sale{'s' if len(new) != 1 else ''}, {pieces:g} pieces, {_money(found['total'])}, " \
           f"for {', '.join(days)}"
    if found["known"]:
        text += f"; {found['known']} already in"
    if found["unmatched"]:
        text += f"; not one of your products (money only, no stock): {', '.join(found['unmatched'][:5])}"
    if found["short"]:
        text += "; " + "; ".join(found["short"][:3])
    if found["skipped"]:
        text += f"; skipped {len(found['skipped'])}: " + "; ".join(found["skipped"][:3])
    if found["unknown_columns"]:
        text += f"; columns I don't know, not read: {', '.join(found['unknown_columns'][:5])}"
    return text


def _record(context, row: dict, note: str) -> list[str]:
    """One sale into the ledger, its entries' ids: a recipe's goods from its oldest batches first (as goods.sell), the
    rest against its product, an unmatched item as money by its own name."""
    from core.goods import fifo, split_amount

    ledger = context.ledger
    found = row["match"]
    if found is None:
        entry = ledger.add_revenue(row["amount"], description=f"Sold {row['item']}", date=row["date"],
                                   quantity_sold=row["qty"], notes=note)
        return [entry.entry_id]
    description = f"Sold {found['name']}"
    taken = []
    if found["recipe_id"]:
        from core.goods_actions import _lots

        taken = fifo(_lots(context, found["recipe_id"]), row["qty"])
    rest = round(row["qty"] - sum(q for _l, q in taken), 4)
    parts = [q for _l, q in taken] + ([rest] if rest > 0 else [])
    money = split_amount(row["amount"], parts)
    ids = []
    for (lot, q), piece in zip(taken, money):
        ids.append(ledger.record_sale(found["product_id"], q, piece, description=description, job_id=lot.job_id,
                                      date=row["date"], notes=note).entry_id)
    if rest > 0:
        if found["product_id"]:
            ids.append(ledger.record_sale(found["product_id"], rest, money[-1], description=description,
                                          date=row["date"], notes=note).entry_id)
        else:
            ids.append(ledger.add_revenue(money[-1], description=description, date=row["date"], quantity_sold=rest,
                                          notes=note).entry_id)
    return ids


def import_day(context, text: str, day: Optional[str] = None, market_id: str = "") -> str:
    """Brings the new sales in (see the module docstring) and syncs each product sold across its other listings;
    says what came in, the listings' lines, and what didn't fit. ValueError for nothing new or a file that isn't
    Square's."""
    from core import listing_sync
    from core.goods import market_tag

    if getattr(context, "ledger", None) is None:
        raise ValueError("The workshop ledger isn't on this MIA.")
    found = preview(context, text, day, market_id)
    if not found["new"]:
        raise ValueError(preview_words(found))
    store = square_book(context)
    sold: list = []
    for row in found["new"]:
        market = found["markets"].get(row["date"])
        note = market_tag(market.market_id) if market is not None else ""
        ids = _record(context, row, note)
        store.keep(row["key"], entries=ids, payment=row["payment"], date=row["date"], item=row["item"],
                   qty=row["qty"], amount=row["amount"], source=found["kind"])
        product_id = (row["match"] or {}).get("product_id")
        if product_id and product_id not in sold:
            sold.append(product_id)
    lines = [f"Brought in {len(found['new'])} sale{'s' if len(found['new']) != 1 else ''}: "
             f"{sum(r['qty'] for r in found['new']):g} pieces, {_money(found['total'])}."]
    for d, market in found["markets"].items():
        if market is None:
            lines.append(f"No market day on {d}, so those went in as direct sales.")
    if found["unmatched"]:
        lines.append(f"Not one of your products, so money only: {', '.join(found['unmatched'][:5])}.")
    if found["skipped"]:
        lines.append("Skipped: " + "; ".join(found["skipped"][:4]) + ".")
    for product_id in sold:
        try:
            lines += listing_sync.sync(context, product_id, sold=True)
        except Exception:  # noqa: BLE001 - the sales are in; a listing that can't be synced is said, never lost
            log.exception("Listing sync after a Square import failed")
            lines.append("I couldn't check your other listings this time: ask \"what listings need updating?\".")
    return " ".join(lines)


# ------------------------------------------------------------------ the day's summary


def _item_name(context, entry) -> str:
    """What a ledger sale was: its product's name, else its description less "Sold "."""
    products = getattr(context, "products", None)
    if entry.product_id and products is not None:
        product = products.get_product(entry.product_id)
        if product is not None:
            return product.name
    text = str(entry.description or "").strip()
    return text[len("Sold "):] if text.startswith("Sold ") else (text or "something unnamed")


def day_report(context, day) -> str:
    """A selling day's summary, a few short lines for a phone: where, the total and pieces, by item, how it was paid,
    the best seller, what's left of what sold, and what's still to take down or mark sold elsewhere."""
    from core import listing_sync

    day = day.isoformat() if isinstance(day, date) else str(day or date.today().isoformat())[:10]
    ledger = getattr(context, "ledger", None)
    if ledger is None:
        return "The workshop ledger isn't on this MIA."
    sales = [e for e in ledger.all_revenue() if e.date == day and (e.amount or 0) > 0]
    if not sales:
        return f"No sales recorded for {day}."
    business = getattr(context, "business", None)
    places = sorted({m.place for m in (getattr(business, "markets", []) or []) if m.date == day and m.place})
    pieces = lambda e: float(e.quantity_sold or 0) or 1.0  # noqa: E731
    total = round(sum(e.amount for e in sales), 2)
    money, count = defaultdict(float), defaultdict(float)
    for e in sales:
        money[_item_name(context, e)] += e.amount
        count[_item_name(context, e)] += pieces(e)
    items = sorted(money, key=lambda i: (-count[i], -money[i], i))
    head = f"{day}" + (f" at {', '.join(places)}" if places else "")
    n = sum(count.values())
    lines = [f"{head}: {_money(total)} from {n:g} piece{'' if n == 1 else 's'}."]
    lines.append("By item: " + "; ".join(f"{i} {count[i]:g}, {_money(money[i])}" for i in items[:8]) + ".")
    store = square_book(context)
    paid = defaultdict(float)
    for e in sales:
        paid[store.payment_of(e.entry_id) or "not said"] += e.amount
    if set(paid) != {"not said"}:
        order = sorted(paid, key=lambda k: (k == "not said", -paid[k]))
        lines.append("Paid: " + ", ".join(f"{k} {_money(paid[k])}" for k in order) + ".")
    lines.append(f"Best seller: {items[0]} ({count[items[0]]:g}).")
    products = getattr(context, "products", None)
    left = []
    sold_ids = []
    for e in sales:
        if e.product_id and e.product_id not in sold_ids:
            sold_ids.append(e.product_id)
    links = listing_sync.book(context)
    for product_id in sold_ids:
        product = products.get_product(product_id) if products is not None else None
        if product is None:
            continue
        held = links.held(product_id)
        stock = float(product.quantity_in_stock or 0)
        left.append(f"{product.name} {stock:g}" + (f" ({held:g} on hold)" if held else "")
                    + (" (sold out)" if stock <= 0 else ""))
    if left:
        lines.append("Left: " + ", ".join(left) + ".")
    reminders = links.open_reminders()
    if reminders:
        lines.append("Still to take down or mark sold: " + "; ".join(
            f"{listing_sync._name(context, r['product_id'])} on {r.get('platform') or r.get('channel')}"
            for r in reminders[:5]) + ".")
    return "\n".join(lines)


def say(context, words: str = "", today: Optional[date] = None) -> str:
    """Answers "how did today go?" / "end of day sales": today's summary, else the latest day with sales."""
    today = today or date.today()
    ledger = getattr(context, "ledger", None)
    if ledger is None:
        return "The workshop ledger isn't on this MIA."
    days = sorted({e.date for e in ledger.all_revenue() if e.date and e.date <= today.isoformat()})
    if not days:
        return ("No sales in the ledger yet. Export Item Sales from Square at the end of the day, or tell me what "
                "sold, like \"2 spoon 50 cash\".")
    return day_report(context, today if days[-1] == today.isoformat() else days[-1])
