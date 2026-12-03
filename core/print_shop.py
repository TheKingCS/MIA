"""
core.print_shop
=================

The store for his printed products (docs/future/PRINT_BUSINESS_PLAN.md step 4; Zac, 2026-11-30: "set up the store"):
what a printed piece really costs, the price that covers it, and its listing written out, for the shop he picks.

**What a piece costs** (`costing`), each part named with where it came from, worked out in code:
- **material**: the recipe's own lines priced from his stock (core/craft_recipes.check: a spool's cost per gram,
  from what he paid), over the pieces one print makes;
- **printer time**: the sliced file's hours (core/printer.slice_info) at his printer's hourly rate
  (`printshop.machine_rate`: power and wear, his figure), over the pieces a print makes;
- **his time**: the recipe's hours at his labor rate (`workshop.labor_rate_per_hour`, the quotes' own);
- **packaging**: his figure a piece (`printshop.packaging`).
A part he hasn't given a figure for is listed as not counted, never taken as zero silently.

**The price** (`price_for`): what covers the cost and his margin (`printshop.margin`, 30% until he says) after the
shop's own fees (`FEES`: each shop's published schedule, with the date it was read; Etsy's listing, transaction and
payment fees; Shopify's online card rate; none for selling locally). The recipe's own price, when he's set one, is said
beside it, with the margin it really makes.

**The listing** (`listing`): a title of at most 140 characters, a description from the recipe (what it is, size,
material and colour, made to order on his printer), and up to 13 tags of at most 20 characters each (Etsy's limits,
which suit any shop), all from his own records; nothing is invented about the product. `shopify_csv` writes his
printed products as Shopify's product import file; Etsy has no import for new listings, so its listing is laid out to
copy in (`etsy_sheet`).

**Getting sales** (step 5): `post` drafts a post about a product from its records for him to share (nothing is
sent), and `morning_line` puts the print shop in his morning (ready to pack, the queue, the printer, low filament).

**Which shop** is his decision (`printshop.platform`: etsy, shopify or local; WAITING_ON). The actions:
`printshop.settings` (the shop, the printer's hourly rate, the margin, packaging) and `printshop.product` (a printed
recipe made a product before its first build, priced). A drafted listing goes on the product as the workshop's own
`listing.add` (platform and price), so the Business page and the books see it.
"""

from __future__ import annotations

import csv
import io
import re
from typing import Optional

from core.logger import get_logger

log = get_logger(__name__)

DEFAULT_MARGIN = 30.0
# Each shop's fees as published, and when that was read. (fixed per order, percent of the sale, what's included)
FEES = {
    "etsy": {"name": "Etsy", "fixed": 0.45, "percent": 9.5, "as_of": "2025",
             "said": "Etsy: $0.20 to list, 6.5% of the sale, and payment processing of 3% + $0.25 (US)"},
    "shopify": {"name": "Shopify", "fixed": 0.30, "percent": 2.9, "as_of": "2025",
                "said": "Shopify Basic: 2.9% + $0.30 a card payment online, before the monthly plan"},
    "local": {"name": "Local", "fixed": 0.0, "percent": 0.0, "as_of": "",
              "said": "selling in person: no shop fees"},
}
TITLE_MAX, TAGS_MAX, TAG_LEN = 140, 13, 20


def _setting(context, key: str, default=None):
    """One of his settings (core/person_settings), else the default."""
    from core import person_settings

    try:
        value = person_settings.get(context, key, default)
    except Exception:  # noqa: BLE001 - a setting that can't be read is its default
        return default
    return default if value in (None, "") else value


def _number(value) -> Optional[float]:
    """Pure logic. A setting as a non-negative number, or None."""
    try:
        got = float(value)
    except (TypeError, ValueError):
        return None
    return got if got >= 0 else None


def platform(context) -> str:
    """The shop he sells through (`printshop.platform`), or "" before he's picked."""
    got = str(_setting(context, "printshop.platform", "") or "").lower()
    return got if got in FEES else ""


def printed_products(context) -> list:
    """The recipes that print from a file (core/print_queue.recipes_printed)."""
    from core.print_queue import recipes_printed

    return recipes_printed(context)


def costing(context, recipe) -> dict:
    """What one piece costs: {parts: [{what, amount, from}], not_counted: [what], total, pieces_a_print, grams,
    seconds}."""
    from core import craft_recipes, printer

    materials = getattr(context, "materials", None)
    makes = max(float(recipe.makes or 1), 1.0)
    checked = craft_recipes.check(recipe, materials.all_materials() if materials is not None else [])
    parts, not_counted = [], []
    if checked["est_material_cost"] and not checked["unpriced"]:
        parts.append({"what": "material", "amount": round(checked["est_material_cost"] / makes, 2),
                      "from": "the recipe's lines at what you paid for them"})
    else:
        not_counted.append("material (give the spool its cost, or the recipe its filament line)")
    seconds = grams = None
    try:
        seconds, grams = printer.slice_info(printer.file_path(context, recipe.print_file))
    except ValueError:
        pass
    rate = _number(_setting(context, "printshop.machine_rate"))
    if seconds and rate is not None:
        parts.append({"what": "printer time", "amount": round(seconds / 3600 * rate / makes, 2),
                      "from": f"{seconds / 3600:.1f} h a print at your {rate:g} an hour"})
    else:
        not_counted.append("printer time (say your printer's hourly rate: power and wear)" if seconds
                           else "printer time (the file says no time)")
    labor = _number(_setting(context, "workshop.labor_rate_per_hour"))
    if float(recipe.est_hours or 0) > 0:
        if labor is not None:
            parts.append({"what": "your time", "amount": round(float(recipe.est_hours) * labor, 2),
                          "from": f"{float(recipe.est_hours):g} h at your {labor:g} an hour"})
        else:
            not_counted.append("your time (say your labor rate)")
    packaging = _number(_setting(context, "printshop.packaging"))
    if packaging is not None:
        parts.append({"what": "packaging", "amount": round(packaging, 2), "from": "your packaging figure"})
    else:
        not_counted.append("packaging (say what a box and filler cost you)")
    return {"parts": parts, "not_counted": not_counted, "total": round(sum(p["amount"] for p in parts), 2),
            "pieces_a_print": makes, "grams": grams, "seconds": seconds}


def price_for(cost: float, shop: str, margin: float = DEFAULT_MARGIN) -> float:
    """Pure logic. The price that leaves `margin` percent of it as profit after the cost and the shop's fees
    (fixed + percent of the price), rounded up to the next .99 or whole number less a cent."""
    fees = FEES.get(shop or "local", FEES["local"])
    keep = 1 - fees["percent"] / 100 - margin / 100
    if keep <= 0.05:
        raise ValueError("That margin leaves nothing after the shop's fees.")
    raw = (cost + fees["fixed"]) / keep
    whole = int(raw) + (1 if raw > int(raw) else 0)
    return round(max(whole - 0.01, 0.99), 2)


def margin_at(cost: float, price: float, shop: str) -> Optional[float]:
    """Pure logic. The margin a price really makes after the cost and the shop's fees, in percent of the price."""
    if price <= 0:
        return None
    fees = FEES.get(shop or "local", FEES["local"])
    left = price - cost - fees["fixed"] - price * fees["percent"] / 100
    return round(left / price * 100, 1)


def _words(text: str) -> list[str]:
    """Pure logic. A text's words, lowercased, in order, without repeats."""
    seen, out = set(), []
    for w in re.findall(r"[a-z0-9][a-z0-9'-]*", str(text or "").lower()):
        if w not in seen:
            seen.add(w)
            out.append(w)
    return out


def tags_for(recipe, kind: str = "") -> list[str]:
    """Pure logic. Up to 13 tags of at most 20 characters, from the recipe's own words: its name, its category, the
    filament kind, and "3d printed"; never a word it doesn't use."""
    tags = []
    name = " ".join(_words(recipe.name))
    for tag in (name, str(recipe.category or "").lower(), "3d printed", f"{kind.lower()} print" if kind else "",
                *[w for w in _words(recipe.name) + _words(recipe.category) if len(w) > 2]):
        tag = " ".join(tag.split())[:TAG_LEN].strip()
        if tag and tag not in tags:
            tags.append(tag)
    return tags[:TAGS_MAX]


def listing(context, recipe) -> dict:
    """A printed product's listing, from his records: {title, description, tags, price, cost (costing), shop, fees,
    margin, his_price, his_margin}."""
    from core import filament
    from core.region import money

    shop = platform(context) or "etsy"
    cost = costing(context, recipe)
    margin = _number(_setting(context, "printshop.margin")) or DEFAULT_MARGIN
    kinds = [filament.kind_of(line.name) for line in recipe.lines]
    kind = next((k for k in kinds if k), "")
    try:
        price = price_for(cost["total"], shop, margin)
    except ValueError:
        price = None
    title = recipe.name.strip()
    extras = [x for x in (f"{kind} 3D printed" if kind else "3D printed", str(recipe.dimensions or "").strip()) if x]
    for extra in extras:
        if len(f"{title} | {extra}") <= TITLE_MAX:
            title = f"{title} | {extra}"
    lines = [str(recipe.description or "").strip() or recipe.name.strip() + "."]
    if recipe.dimensions:
        lines.append(f"Size: {recipe.dimensions}.")
    if kind:
        lines.append(f"Printed in {kind}.")
    if float(recipe.makes or 1) > 1:
        lines.append(f"Made {float(recipe.makes):g} at a time on my own printer, to order.")
    else:
        lines.append("Made to order on my own printer.")
    his_price = float(recipe.price or 0) or None
    return {"title": title[:TITLE_MAX], "description": "\n\n".join(lines), "tags": tags_for(recipe, kind),
            "price": price, "price_text": money(price) if price else "", "cost": cost,
            "cost_text": money(cost["total"]), "shop": FEES[shop]["name"], "fees": FEES[shop]["said"],
            "fees_as_of": FEES[shop]["as_of"], "margin": margin, "his_price": his_price,
            "his_price_text": money(his_price) if his_price else "",
            "his_margin": margin_at(cost["total"], his_price, shop) if his_price else None}


def page(context) -> dict:
    """The shop section of the Printer page: the shop picked (or not), and each printed product's listing, with the
    product's listings so far and its `shelf` (core/shelf_plan.for_shop: how many to keep from what sold, None
    without sales)."""
    shop = platform(context)
    products = getattr(context, "products", None)
    try:
        from core import shelf_plan
        shelves = {r["recipe_id"]: r for r in shelf_plan.for_shop(context)}
    except Exception:  # noqa: BLE001 - the shop shows without its shelf
        shelves = {}
    rows = []
    for recipe in printed_products(context):
        row = {"recipe_id": recipe.recipe_id, "name": recipe.name, **listing(context, recipe),
               "shelf": shelves.get(recipe.recipe_id)}
        product = products.get_product(recipe.product_id) if products is not None and recipe.product_id else None
        row["product_id"] = product.product_id if product is not None else ""
        row["listed"] = [{"platform": lst.platform, "price": lst.price, "status": lst.status}
                         for lst in (product.listings if product is not None else [])]
        rows.append(row)
    return {"platform": shop, "platforms": [{"id": k, "name": v["name"], "fees": v["said"]} for k, v in FEES.items()],
            "products": rows}


def shopify_csv(context) -> str:
    """His printed products as Shopify's product import file (one row each: handle, title, description, tags,
    price, stock, weight, drafted rather than published so he publishes each himself)."""
    out = io.StringIO()
    columns = ["Handle", "Title", "Body (HTML)", "Vendor", "Type", "Tags", "Published", "Option1 Name",
               "Option1 Value", "Variant Grams", "Variant Inventory Tracker", "Variant Inventory Qty",
               "Variant Inventory Policy", "Variant Fulfillment Service", "Variant Price", "Variant Requires Shipping",
               "Variant Taxable", "Status"]
    writer = csv.writer(out)
    writer.writerow(columns)
    products = getattr(context, "products", None)
    for recipe in printed_products(context):
        got = listing(context, recipe)
        product = products.get_product(recipe.product_id) if products is not None and recipe.product_id else None
        handle = "-".join(_words(recipe.name))[:80] or recipe.recipe_id
        body = "".join(f"<p>{_html(p)}</p>" for p in got["description"].split("\n\n"))
        grams = got["cost"]["grams"]
        pieces = got["cost"]["pieces_a_print"]
        writer.writerow([handle, got["title"], body, "", "3D printed", ", ".join(got["tags"]), "FALSE", "Title",
                         "Default Title", round(grams / pieces) if grams else "", "shopify",
                         int(product.quantity_in_stock) if product is not None else 0, "continue", "manual",
                         f"{(got['his_price'] or got['price'] or 0):.2f}", "TRUE", "TRUE", "draft"])
    return out.getvalue()


def _html(text: str) -> str:
    """Pure logic. Text made safe inside HTML."""
    return str(text).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def etsy_sheet(context, recipe_id: str) -> str:
    """One printed product's listing laid out to copy into Etsy (it has no import for new listings): title, price,
    tags, description, and what the price covers. ValueError for a recipe that doesn't print."""
    from core.print_queue import print_recipe

    recipe = print_recipe(context, recipe_id)
    got = listing(context, recipe)
    parts = "; ".join(f"{p['what']} {p['amount']:.2f}" for p in got["cost"]["parts"]) or "nothing counted yet"
    return "\n".join([f"Title: {got['title']}", f"Price: {got['his_price_text'] or got['price_text']}",
                      f"Tags: {', '.join(got['tags'])}", "", "Description:", got["description"], "",
                      f"Cost a piece: {got['cost_text']} ({parts})",
                      *([f"Not counted: {', '.join(got['cost']['not_counted'])}"] if got["cost"]["not_counted"] else [])])


def say(context) -> str:
    """His printed products' prices in words: each one's cost, the price that covers it and his margin; with none yet,
    how a print is priced and how to make his products (a sweep, 2026-12-03)."""
    rows = page(context)["products"]
    if not rows:
        return ("Pricing a print: its cost (filament by the gram, the printer's time by the hour, packaging and the "
                "failures that come with it) times about 2.5 to 4, or that cost plus your time at a fair wage, then the "
                "shop's fees on top; check what the same kind of print sells for. You have no printed products yet: on "
                "the Printer page, choose what each sliced file makes (Makes), and I'll work out each one's cost and "
                "the price that covers it after the shop's fees.")
    shop = platform(context)
    said = []
    for r in rows[:6]:
        line = f"{r['name']}: costs {r['cost_text']} a piece"
        if r["price_text"]:
            line += f", {r['price_text']} covers it at your {r['margin']:g}% margin on {r['shop']}"
        if r["his_price_text"] and r["his_margin"] is not None:
            line += f" (yours, {r['his_price_text']}, makes {r['his_margin']:g}%)"
        if r["cost"]["not_counted"]:
            line += "; not counted yet: " + ", ".join(n.split(" (")[0] for n in r["cost"]["not_counted"])
        said.append(line)
    head = "" if shop else "You haven't picked a shop yet, so these use Etsy's fees. "
    return head + "; ".join(said) + "."


# ------------------------------------------------------------------ getting sales (step 5)


def post(context, recipe_id: str) -> str:
    """A post about a printed product for him to share (he posts it: nothing is sent), from his records only: its
    name, what it is, its size and material, that it's made to order, its price, its shop link when a listing has one,
    and a few hashtags from its tags. ValueError for a recipe that doesn't print."""
    from core.print_queue import print_recipe

    recipe = print_recipe(context, recipe_id)
    got = listing(context, recipe)
    products = getattr(context, "products", None)
    product = products.get_product(recipe.product_id) if products is not None and recipe.product_id else None
    link = next((lst.url for lst in (product.listings if product is not None else []) if lst.url), "")
    lines = [f"New in the shop: {recipe.name}.", got["description"].split("\n\n")[0]]
    price = got["his_price_text"] or got["price_text"]
    if price:
        lines.append(f"{price}, made to order." if "to order" not in got["description"] else f"{price}.")
    if link:
        lines.append(link)
    tags = " ".join("#" + "".join(w.capitalize() for w in t.split()) for t in got["tags"][:5])
    return "\n\n".join([" ".join(x for x in lines[:3] if x)] + ([link] if link else []) + [tags])


def morning_line(context) -> str:
    """The print shop in the morning (core/morning_briefing): orders printed and ready to pack, what's in the print
    queue and next, the printer needing him, and filament running low; "" with nothing to say."""
    from core import filament, print_queue, printer

    parts = []
    book = getattr(context, "business", None)
    printed = {r.recipe_id for r in printed_products(context)}
    ready = [o.title for o in (book.orders if book is not None else []) if o.status == "Ready"
             and o.recipe_id in printed]
    if ready:
        parts.append(f"{', '.join(ready[:3])} {'is' if len(ready) == 1 else 'are'} printed and ready to pack")
    waiting = print_queue.entries(context)
    if waiting:
        left = sum(e["plates"] - e["printed"] for e in waiting)
        nxt = print_queue.up_next(context)
        parts.append(f"{left} print{'s' if left != 1 else ''} in the queue" + (f" (next: {nxt['name']})" if nxt
                                                                              else ""))
    if printer.the_printer(context) is not None:
        got = printer.status(context)
        if got.state in ("paused", "failed"):
            parts.append(f"the printer needs you: {printer.say_status(got)}")
    low = [r for r in filament.stock(context) if r["low"]]
    if low:
        parts.append("filament low: " + ", ".join(r["name"] + (f" (about {r['days_left']} days)" if r["days_left"]
                                                                is not None else "") for r in low[:3]))
    return ("The print shop: " + "; ".join(parts) + ".") if parts else ""


# ------------------------------------------------------------------ the actions


def _settings_values(params) -> dict:
    """The shop's settings the params give, checked: the shop (etsy, shopify, local), the printer's hourly rate, the
    margin (1 to 80%) and packaging a piece. ValueError for one that can't be right."""
    out = {}
    params = params or {}
    if params.get("platform") not in (None, ""):
        shop = str(params["platform"]).lower().strip()
        if shop not in FEES:
            raise ValueError("The shop is Etsy, Shopify or local.")
        out["printshop.platform"] = shop
    for key, name, low, high in (("machine_rate", "printshop.machine_rate", 0, 50),
                                 ("margin", "printshop.margin", 1, 80), ("packaging", "printshop.packaging", 0, 100)):
        if params.get(key) in (None, ""):
            continue
        value = _number(params[key])
        if value is None or not low <= value <= high:
            raise ValueError(f"The {key.replace('_', ' ')} is a number from {low} to {high}.")
        out[name] = value
    if not out:
        raise ValueError("Nothing to set: the shop, the printer's hourly rate, the margin or packaging.")
    return out


def _describe_settings(context, params) -> str:
    """The approval sentence for printshop.settings."""
    words = {"printshop.platform": "the shop", "printshop.machine_rate": "the printer's hourly rate",
             "printshop.margin": "the margin (%)", "printshop.packaging": "packaging a piece"}
    values = _settings_values(params)
    return "Set " + ", ".join(f"{words[k]} to {FEES[v]['name'] if k == 'printshop.platform' else f'{v:g}'}"
                              for k, v in values.items())


def _do_settings(context, params) -> str:
    """Keeps the shop's settings (device-level config: this PC's shop)."""
    from core import person_settings

    for key, value in _settings_values(params).items():
        person_settings.put(context, key, value)
    return "Done. " + say(context)


def _describe_product(context, params) -> str:
    """The approval sentence for printshop.product."""
    from core.print_queue import print_recipe

    recipe = print_recipe(context, str((params or {}).get("recipe_id") or ""))
    if recipe.product_id and getattr(context, "products", None) is not None and \
            context.products.get_product(recipe.product_id) is not None:
        raise ValueError(f"{recipe.name} is a product already.")
    return f"Make {recipe.name} a product to sell"


def _do_product(context, params) -> str:
    """Makes the printed recipe's product (the one its builds will stock), priced at his price or the one that covers
    it."""
    from core.print_queue import print_recipe

    _describe_product(context, params)
    products = getattr(context, "products", None)
    if products is None:
        raise ValueError("Products aren't on this MIA.")
    recipe = print_recipe(context, str(params.get("recipe_id")))
    got = listing(context, recipe)
    product = products.add_product(recipe.name, description=got["description"],
                                   base_price=got["his_price"] or got["price"] or 0.0)
    context.craft_recipes.update_recipe(recipe.recipe_id, product_id=product.product_id)
    return f"{recipe.name} is a product now, at {got['his_price_text'] or got['price_text'] or 'no price yet'}."


def _wrap(do):
    """An execute or describe that turns a ValueError into the contract's ActionError."""
    def run(context, params):
        from core.actions import ActionError

        try:
            return do(context, params or {})
        except ValueError as problem:
            raise ActionError(str(problem)) from None
    return run


def _register() -> None:
    """Puts the shop's actions on the contract (core/actions.py imports this module)."""
    from core.actions import ACTION_TYPES, ActionType

    ACTION_TYPES["printshop.settings"] = ActionType(
        "printshop.settings", "Shop Settings",
        {"platform": "etsy, shopify or local", "machine_rate": "the printer's cost an hour", "margin": "percent",
         "packaging": "packaging a piece"}, _wrap(_describe_settings), _wrap(_do_settings))
    ACTION_TYPES["printshop.product"] = ActionType("printshop.product", "Make It A Product",
                                                   {"recipe_id": "a recipe that prints"}, _wrap(_describe_product),
                                                   _wrap(_do_product))


_register()
