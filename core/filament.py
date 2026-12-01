"""
core.filament
===============

Filament: how much he has, how long it lasts, and what to reorder at what price (docs/future/PRINT_BUSINESS_PLAN.md
step 3; Zac, 2026-11-30: "help me order materials").

**Spools are materials** (core/material_manager.py), never a store of their own: a material whose name names a
filament (PLA, PETG, ABS, ASA, TPU, PC, nylon, or the word filament) kept in grams (unit "g", or "kg" read as a
thousand grams). So the workshop's own paths count them: a recipe's filament line ("34.6 g PLA filament") is used up
when its build finishes (core/print_queue.py through craft.finish), and he adds a spool with the workshop's
`material.add` (the Printer page's Add A Spool). A print that isn't a recipe's (a plain print, or one started from
the files) uses the grams Bambu Studio worked out from the spool of the kind the printer has loaded (`use`, called by
the watcher when it finishes).

**How long it lasts** (`stock`): each spool's grams on hand, what it used in the last 30 days (its usage log), so much a
day, and the days that leaves; low when it's at or under its reorder point, or under `LEAD_DAYS` at the pace he
prints. **What to buy** (`reorder`): each low spool, how many 1 kg spools bring it to `COVER_DAYS` at that pace (one at
least), at the price last seen.

**Said in time** (`offer`, the daily check "filament_reorder"): a low spool is said once a week through the
communication gate, with what to buy and its price, so it's ordered before it runs out.

**Prices** (`check_prices`, one at a time): each spool's supplier, when it's a product page's address, read in her
price check window (core/store_window: a real Edge window, minimized unless he watches): only the page's own structured
price (its first product's schema.org offers, else its price meta tags), in his currency, and only when the page states
one price (a page of several products or sizes is left for him), never a guess from the page's words; a page that turns her away
(core/store_prices.BLOCKED) is said plainly. Each price is kept in his price book (core/price_book.py, "observed", the
page as where it came from). She only reads: nothing is put in a cart or bought. Buying is his press, from the page.
"""

from __future__ import annotations

import json
import re
from datetime import datetime, timedelta
from typing import Optional
from urllib.parse import urlparse

from core.logger import get_logger

log = get_logger(__name__)

KINDS = ("PLA+", "PLA", "PETG", "ABS", "ASA", "TPU", "PC", "PA", "NYLON", "HIPS", "PVA")
_KIND = re.compile(r"\b(PLA\+|PLA|PETG|ABS|ASA|TPU|PC|PA|NYLON|HIPS|PVA)(?!\w)|\bfilament\b", re.I)
SPOOL_G = 1000.0
LEAD_DAYS = 14  # under this many days at his pace, a spool is low (shipping takes days)
COVER_DAYS = 45  # a reorder brings a spool to this many days
WINDOW_DAYS = 30


def kind_of(name: str) -> str:
    """Pure logic. The filament kind a name says ("PLA" from "Bambu PLA Basic white"; "PLA+" kept), or "" when it
    names none (a name with only the word "filament" is "")."""
    for found in _KIND.finditer(str(name or "")):
        if found.group(1):
            return found.group(1).upper()
    return ""


_NOT_SPOOL = re.compile(r"\b(?:rope|cement|glue|pipe|sheet|board|pellets?|resin|tube|tubing|cord)\b", re.I)


def is_spool(material) -> bool:
    """Pure logic. Whether a material is a filament spool: its name names a filament (and nothing else: no rope,
    cement, glue, pipe, sheet, board, pellets, resin, tubing or cord) and it's kept in grams or kg."""
    name = material.name or ""
    return bool(_KIND.search(name)) and not _NOT_SPOOL.search(name) and \
        str(material.unit or "").strip().lower() in ("g", "gram", "grams", "kg")


def _grams(material) -> float:
    """Pure logic. A spool's amount in grams (kg read as a thousand)."""
    factor = 1000.0 if str(material.unit).strip().lower() == "kg" else 1.0
    return float(material.quantity_on_hand or 0) * factor


def spools(context) -> list:
    """His filament spools (materials kept in grams that name a filament)."""
    materials = getattr(context, "materials", None)
    return [m for m in (materials.all_materials() if materials is not None else []) if is_spool(m)]


def used_since(context, material, since: datetime) -> float:
    """Grams a spool has used since a time (its usage log's decreases)."""
    factor = 1000.0 if str(material.unit).strip().lower() == "kg" else 1.0
    total = 0.0
    for entry in context.materials.usage_log_for_material(material.material_id):
        try:
            when = datetime.fromisoformat(entry.timestamp)
        except (TypeError, ValueError):
            continue
        if when >= since and entry.delta < 0:
            total += -entry.delta * factor
    return total


def stock(context, now: Optional[datetime] = None) -> list[dict]:
    """Each spool: {id, name, kind, grams, used_30, per_day, days_left (None with no use yet), low, why, price, store,
    url}, lowest days first."""
    now = now or datetime.now()
    out = []
    for material in spools(context):
        grams = _grams(material)
        used = used_since(context, material, now - timedelta(days=WINDOW_DAYS))
        per_day = used / WINDOW_DAYS
        days_left = int(grams / per_day) if per_day > 0 else None
        threshold = float(material.reorder_threshold or 0) * (1000.0 if str(material.unit).lower() == "kg" else 1.0)
        why = ""
        if grams <= 0:
            why = "empty"
        elif threshold and grams <= threshold:
            why = f"at or under its reorder point ({threshold:g} g)"
        elif days_left is not None and days_left < LEAD_DAYS:
            why = f"about {days_left} days left at your pace"
        price = _last_price(context, material)
        out.append({"id": material.material_id, "name": material.name, "kind": kind_of(material.name),
                    "grams": round(grams), "used_30": round(used), "per_day": round(per_day, 1),
                    "days_left": days_left, "low": bool(why), "why": why,
                    "price": price[0] if price else None, "store": price[1] if price else "",
                    "url": material.supplier if _is_url(material.supplier) else ""})
    return sorted(out, key=lambda r: (not r["low"], r["days_left"] if r["days_left"] is not None else 10 ** 6))


def reorder(context, now: Optional[datetime] = None) -> dict:
    """What to buy: {rows: [{id, name, spools, price, total, url, store, why, price_text, total_text}], total (None
    when a price is unknown), total_text, unknown: [names with no price seen]}. Amounts are said in his currency
    (core/region.money), so a screen never formats money itself."""
    rows, total, unknown = [], 0.0, []
    for row in stock(context, now):
        if not row["low"]:
            continue
        need = max(SPOOL_G, row["per_day"] * COVER_DAYS - row["grams"])
        count = max(1, int(-(-need // SPOOL_G)))
        price = row["price"]
        rows.append({"id": row["id"], "name": row["name"], "spools": count, "price": price,
                     "total": round(price * count, 2) if price is not None else None, "url": row["url"],
                     "store": row["store"], "why": row["why"],
                     "price_text": _money(context, price) if price is not None else "price not seen",
                     "total_text": _money(context, price * count) if price is not None else ""})
        if price is None:
            unknown.append(row["name"])
        else:
            total += price * count
    return {"rows": rows, "total": None if unknown else round(total, 2), "unknown": unknown,
            "total_text": "" if unknown or not rows else _money(context, total)}


def use(context, grams: Optional[float], loaded: str = "") -> str:
    """A print that isn't a recipe's used so many grams: taken from the spools of the kind the printer has loaded
    ("PLA, #FFFFFF": the PLA spools, PLA+ counting as PLA; the one with the least left first, so a spool is used up
    before the next is opened, the rest from the next). Returns what was taken from which ("" when nothing could be:
    no grams, no such spool)."""
    if not grams or grams <= 0:
        return ""
    family = kind_of(loaded).rstrip("+")
    candidates = sorted((m for m in spools(context) if family and kind_of(m.name).rstrip("+") == family
                         and _grams(m) > 0), key=_grams)
    if not candidates:
        return ""
    left, taken = float(grams), []
    for spool in candidates:  # the emptiest first, so a spool is used up before the next is opened
        take = min(left, _grams(spool)) if spool is not candidates[-1] else left
        factor = 1000.0 if str(spool.unit).strip().lower() == "kg" else 1.0
        context.materials.adjust_quantity(spool.material_id, -take / factor)
        taken.append(f"{round(take, 1):g} g from {spool.name}")
        left -= take
        if left <= 0:
            break
    return " and ".join(taken)


# ------------------------------------------------------------------ prices


def _is_url(text: str) -> bool:
    """Pure logic. Whether a supplier is a web page's address (http or https, with a host)."""
    parsed = urlparse(str(text or "").strip())
    return parsed.scheme in ("http", "https") and bool(parsed.netloc)


def _store_of(url: str) -> str:
    """Pure logic. A page's store as its site's name ("us.store.bambulab.com" → "bambulab.com")."""
    host = urlparse(url).netloc.lower().split(":")[0]
    parts = host.split(".")
    return ".".join(parts[-2:]) if len(parts) >= 2 else host


def _last_price(context, material) -> Optional[tuple[float, str]]:
    """The price last seen for a spool in his price book (price, store), or None."""
    book = getattr(context, "prices", None)
    if book is None:
        return None
    try:
        seen = book.for_item(material.name)
    except Exception:  # noqa: BLE001 - a price book that can't be read has no price
        return None
    if not seen:
        return None
    last = seen[-1]  # oldest first
    return float(last.unit_price()), last.store


_LD = re.compile(r"<script[^>]+application/ld\+json[^>]*>(.*?)</script>", re.I | re.S)
_META = re.compile(r"<meta\b[^>]*>", re.I)
_ATTR = re.compile(r"""(\w[\w:-]*)\s*=\s*["']([^"']*)["']""")


def amount(text) -> Optional[float]:
    """Pure logic. A price as a page writes it: "19.99", "19,99", "1,299.00", "1.299,00" (the last mark with two
    digits or fewer after it is the decimal one); None when it isn't one."""
    raw = re.sub(r"[^\d.,]", "", str(text if text is not None else ""))
    if not raw or not re.search(r"\d", raw):
        return None
    last = max(raw.rfind("."), raw.rfind(","))
    if last >= 0 and len(raw) - last - 1 <= 2:
        whole, cents = re.sub(r"[.,]", "", raw[:last]), raw[last + 1:]
        raw = f"{whole or '0'}.{cents}"
    else:
        raw = re.sub(r"[.,]", "", raw)
    try:
        return float(raw)
    except ValueError:
        return None


def _types(node: dict) -> set:
    """Pure logic. A JSON-LD node's types, lowercased (a list or a single one)."""
    kind = node.get("@type", "")
    return {str(k).lower() for k in (kind if isinstance(kind, list) else [kind])}


def _nodes(node) -> list:
    """Pure logic. Every node in a JSON-LD block, in order (lists, @graph and mainEntity opened)."""
    out = []
    if isinstance(node, list):
        for item in node:
            out += _nodes(item)
    elif isinstance(node, dict):
        out.append(node)
        for key in ("@graph", "mainEntity"):
            if key in node:
                out += _nodes(node[key])
    return out


def _offer_prices(offers, currency: str) -> list:
    """Pure logic. An offer list's prices in the currency asked for (an offer stating another is left out); an
    aggregate offer counts only when its low and high are the same."""
    prices = []
    for offer in offers if isinstance(offers, list) else [offers]:
        if not isinstance(offer, dict):
            continue
        stated = str(offer.get("priceCurrency") or "").upper()
        if currency and stated and stated != currency:
            continue
        kinds = _types(offer)
        if "aggregateoffer" in kinds:
            low, high = amount(offer.get("lowPrice")), amount(offer.get("highPrice"))
            if low is not None and (high is None or high == low):
                prices.append(low)
        elif "offer" in kinds or "price" in offer:
            got = amount(offer.get("price"))
            if got is not None:
                prices.append(got)
    return prices


def page_price(html: str, currency: str = "") -> Optional[float]:
    """Pure logic. A product page's own price: the first product's offers in its schema.org data (a product group's
    variants only when they all cost the same), else its price meta tags; in the currency asked for (one stating
    another is left out). None when the page states none, or several different prices (a page of many products, a
    sample beside a spool): never a guess, and never a number read from its words."""
    for block in _LD.findall(html or ""):
        try:
            nodes = _nodes(json.loads(block.strip()))
        except json.JSONDecodeError:
            continue
        product = next((n for n in nodes if _types(n) & {"product", "productgroup"}), None)
        if product is None:
            continue
        prices = _offer_prices(product.get("offers", []), currency)
        for variant in product.get("hasVariant") or []:
            if isinstance(variant, dict):
                prices += _offer_prices(variant.get("offers", []), currency)
        prices = sorted({round(p, 2) for p in prices if 0 < p < 10000})
        return prices[0] if len(prices) == 1 else None
    prices, stated = set(), ""
    for tag in _META.findall(html or ""):
        attrs = {k.lower(): v for k, v in _ATTR.findall(tag)}
        name = (attrs.get("property") or attrs.get("itemprop") or attrs.get("name") or "").lower()
        if name in ("product:price:currency", "og:price:currency", "pricecurrency"):
            stated = attrs.get("content", "").upper()
        elif name in ("product:price:amount", "og:price:amount", "price"):
            got = amount(attrs.get("content"))
            if got is not None and 0 < got < 10000:
                prices.add(round(got, 2))
    if currency and stated and stated != currency:
        return None
    return next(iter(prices)) if len(prices) == 1 else None


def currency_code(context) -> str:
    """His currency's ISO code (his setting, else his country's), "" unknown."""
    from core import person_settings, region

    try:
        chosen = str(person_settings.get(context, "region.currency", "") or "").upper()
    except Exception:  # noqa: BLE001 - no setting is no currency chosen
        chosen = ""
    if chosen in region.CURRENCIES:
        return chosen
    try:
        return region.region_for(context).currency or ""
    except Exception:  # noqa: BLE001 - no region is an unknown currency
        return ""


_checking = __import__("threading").Lock()  # one price check at a time (two presses never open two windows)


def check_prices(context, only_low: bool = True, now: Optional[datetime] = None) -> str:
    """Reads the price on each spool's product page (the low ones, or all) in her price check window, keeps each in his
    price book, and says what it found, what had no page and what turned her away. Reads only."""
    from core import store_prices

    if not _checking.acquire(blocking=False):
        return "I'm reading the filament prices already."
    try:
        return _check(context, only_low, now)
    finally:
        _checking.release()


def _check(context, only_low: bool, now: Optional[datetime]) -> str:
    """The price check itself (`check_prices`)."""
    from core import store_prices

    rows = [r for r in stock(context, now) if r["low"] or not only_low]
    if not rows:
        return "No spool is low, so there's nothing to price." if only_low else "No filament spools in your materials."
    paged = [r for r in rows if r["url"]]
    said, missed, blocked = [], [r["name"] for r in rows if not r["url"]], []
    if paged:
        book = getattr(context, "prices", None)
        try:
            with store_prices._window(context) as window:
                for row in paged:
                    page = window.read(row["url"])
                    html = window.structured()
                    if store_prices.BLOCKED.search(f"{page.title} {str(page.text)[:300]}"):
                        blocked.append(row["name"])
                        continue
                    price = page_price(html, currency_code(context))
                    if price is None:
                        missed.append(row["name"])
                        continue
                    said.append(f"{row['name']}: {_money(context, price)} at {_store_of(row['url'])}")
                    if book is not None:
                        try:
                            book.record(row["name"], _store_of(row["url"]), price, link=row["url"],
                                        origin=row["url"], how="observed")
                        except Exception:  # noqa: BLE001 - a price that can't be kept is still said
                            log.exception("Couldn't keep the price for %s", row["name"])
        except Exception:  # noqa: BLE001 - a window that won't open is said, never a crash
            log.exception("The filament price check failed")
            return "My price check window didn't open, so I couldn't read the filament prices."
    out = ("Prices now: " + "; ".join(said) + ".") if said else "I couldn't read a price."
    if missed:
        out += " No price I can trust for: " + ", ".join(missed) + " (give each its product page as its supplier)."
    if blocked:
        out += " Turned me away: " + ", ".join(blocked) + "."
    return out


def _money(context, amount: float) -> str:
    """An amount in his currency (core/region.money)."""
    from core.region import money

    return money(amount)


def say(context, now: Optional[datetime] = None) -> str:
    """His filament in a few sentences: each spool's grams and days left, and what to reorder with its cost."""
    rows = stock(context, now)
    if not rows:
        return ("No filament spools in your materials yet: add each spool (its kind and colour, grams, and its "
                "product page as the supplier) on the Printer page.")
    parts = []
    for r in rows[:6]:
        days = f", about {r['days_left']} days at your pace" if r["days_left"] is not None else ""
        parts.append(f"{r['name']}: {r['grams']} g{days}" + (" (low)" if r["low"] else ""))
    said = "Filament: " + "; ".join(parts) + "."
    order = reorder(context, now)
    if order["rows"]:
        items = "; ".join(f"{o['spools']} × {o['name']}" + (f" at {_money(context, o['price'])}" if o["price"]
                                                                  is not None else "") for o in order["rows"])
        said += f" To reorder: {items}."
        if order["total"] is not None:
            said += f" About {_money(context, order['total'])} in all."
        else:
            said += " Say \"check filament prices\" and I'll read each spool's page."
    return said


def offer(context, now: Optional[datetime] = None) -> list:
    """The daily check "filament_reorder" (Jarvis round 20): when a spool runs low (at its reorder point, or under
    `LEAD_DAYS` at his pace), one paced message through the communication gate saying which, how long it lasts, and
    what to buy at the price last seen; at most once a week for the same spools (its fingerprint), and nothing when
    none is low. Ordering stays his press."""
    from core.communication_gate import AMBIENT, Candidate

    now = now or datetime.now()
    order = reorder(context, now)
    if not order["rows"]:
        return []
    low = {r["id"]: r for r in stock(context, now) if r["low"]}
    parts = []
    for row in order["rows"]:
        spool = low.get(row["id"], {})
        days = f", about {spool['days_left']} days left" if spool.get("days_left") is not None else ""
        parts.append(f"{row['name']} ({spool.get('grams', 0)} g{days}): {row['spools']} spool"
                     f"{'s' if row['spools'] != 1 else ''}" + (f" at {row['price_text']}" if row["price"] is not None
                                                               else ""))
    said = "Filament running low: " + "; ".join(parts) + "."
    said += (f" About {order['total_text']} in all; the Printer page's Buy opens each one's page." if order["total_text"]
             else " Say \"check filament prices\" and I'll read each one's page.")
    week = now.isocalendar()
    names = ",".join(sorted(r["id"] for r in order["rows"]))
    return [Candidate(topic="filament_reorder", title="Filament running low", message=said, urgency=AMBIENT,
                      source="system", fingerprint=f"filament-{names}-{week[0]}-{week[1]}")]

