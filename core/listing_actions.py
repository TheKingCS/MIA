"""
core.listing_actions
======================

The actions for one inventory across his selling channels (core/listing_sync.py) and a selling day's sales from
Square (core/square_sales.py), on the action contract in core/actions.py: proposed in plain words, approved, run,
undoable where only his records change (an Etsy change reaches Etsy, which restoring files can't take back).

- `listing.link`: what a listing needs beyond its product's record: its number on its site (`remote_id`, an Etsy
  listing's), whether the piece is one of a kind, its channel when the platform's name doesn't say it, and its status
  (Active, Inactive, Sold Out) when he's changed it himself (a listing brought back on Etsy).
- `listing.sync`: a product's other listings brought in line with its stock (core/listing_sync.sync): Etsy's quantity
  set or the listing made inactive, reminders made for Marketplace and his Facebook/Instagram shop. Blank product:
  every product whose listings need it. `sold` says a sale just happened (a one-of-a-kind is gone).
- `listing.removed`: he's done what a reminder asked ("I took it down"): the reminder closes and the listing is marked
  sold out (inactive, for Etsy). Blank reminder: the only one open; `all` closes every one.
- `listing.hold`: pieces kept for a buyer until a day, reserved everywhere (the other listings synced), not sold.
- `listing.release`: a hold ended (the buyer bought it or didn't come); the listings synced again.
- `square.import_day`: a selling day's sales brought in from a Square export or typed lines (core/square_sales.py),
  each once, tagged to that day's market day, then each product sold synced across its listings.
"""

from __future__ import annotations

from datetime import date

from core.actions import ACTION_TYPES, ActionError, ActionType, _need
from core.product_manager import LISTING_STATUSES


def _yes(value) -> bool:
    """Pure logic. Whether a param says yes (true, yes, 1, on)."""
    return str(value or "").strip().lower() in ("1", "true", "yes", "y", "on")


def _product(context, product_id):
    """The product with this id, or ActionError."""
    product = _need(context, "products").get_product(str(product_id or ""))
    if product is None:
        raise ActionError("That product isn't there anymore.")
    return product


def _listing(context, params):
    """(product, listing) named by the params' product_id and listing_id, or ActionError."""
    product = _product(context, params.get("product_id"))
    listing = next((lst for lst in product.listings if lst.listing_id == str(params.get("listing_id") or "")), None)
    if listing is None:
        raise ActionError(f"That listing isn't on {product.name} anymore.")
    return product, listing


# ---------------------------------------------------------------- link


def _link_fields(context, params) -> tuple:
    """What listing.link changes: (product, listing, fields for the link, a new status or ""), checked."""
    from core.listing_sync import CHANNELS

    product, listing = _listing(context, params)
    fields = {}
    if "remote_id" in params:
        remote = str(params.get("remote_id") or "").strip()
        if remote and not remote.isdigit():
            raise ActionError("A listing's number is the digits in its link (etsy.com/listing/1234567890).")
        fields["remote_id"] = remote
    if "one_of_a_kind" in params:
        fields["one_of_a_kind"] = _yes(params.get("one_of_a_kind"))
    if params.get("channel"):
        if params["channel"] not in CHANNELS:
            raise ActionError("A channel is etsy, social, marketplace or other.")
        fields["channel"] = params["channel"]
    status = str(params.get("status") or "")
    if status and status not in LISTING_STATUSES:
        raise ActionError("A listing is Active, Inactive or Sold Out.")
    if not fields and not status:
        raise ActionError("Nothing to change.")
    return product, listing, fields, status


def _link_describe(context, params) -> str:
    """The sentence the approval card shows for `listing.link`; ActionError when it can't be done."""
    product, listing, fields, status = _link_fields(context, params)
    bits = []
    if "remote_id" in fields:
        bits.append(f"its number {fields['remote_id']}" if fields["remote_id"] else "no number")
    if "one_of_a_kind" in fields:
        bits.append("one of a kind" if fields["one_of_a_kind"] else "not one of a kind")
    if "channel" in fields:
        bits.append(f"channel {fields['channel']}")
    if status:
        bits.append(f"status {status}")
    return f"{product.name} on {listing.platform}: " + ", ".join(bits)


def _link(context, params) -> str:
    """Does `listing.link` once approved. A listing he marks Active again is no longer one MIA took down."""
    from core.listing_sync import _set_status, book

    product, listing, fields, status = _link_fields(context, params)
    if status:
        _set_status(context, product.product_id, listing.listing_id, status)
        if status == "Active":
            fields.update(deactivated_by_mia=False, marked_by_mia=False, synced_quantity=None)
    if fields:
        book(context).set_link(listing.listing_id, **fields)
    return f"{product.name}'s {listing.platform} listing updated."


# ---------------------------------------------------------------- sync


def _sync_steps(context, params) -> list:
    """The steps listing.sync would take: one product's (with `sold`), or every product's; ActionError for none."""
    from core import listing_sync

    if params.get("product_id"):
        product = _product(context, params.get("product_id"))
        steps = listing_sync.plan(context, product.product_id, sold=_yes(params.get("sold")))
    else:
        _need(context, "products")
        steps = listing_sync.all_steps(context)
    if not steps:
        raise ActionError("Every listing matches the stock already: nothing to update.")
    return steps


def _sync_describe(context, params) -> str:
    """The sentence the approval card shows for `listing.sync`: each step, in words."""
    steps = _sync_steps(context, params)
    return "Update your listings: " + " ".join(s["line"] for s in steps[:8])


def _sync(context, params) -> str:
    """Does `listing.sync` once approved, and says each step's outcome."""
    from core import listing_sync

    return " ".join(listing_sync.apply(context, _sync_steps(context, params)))


# ---------------------------------------------------------------- removed (a reminder done)


def _reminders(context, params) -> list:
    """The reminders listing.removed closes: the one named, the only one open, or all with `all`; ActionError when
    it isn't clear which."""
    from core.listing_sync import _name, book

    links = book(context)
    open_ = links.open_reminders()
    if params.get("reminder_id"):
        found = links.get_reminder(str(params["reminder_id"]))
        if found is None or found.get("status") != "open":
            raise ActionError("That reminder isn't open.")
        return [found]
    if params.get("listing_id"):
        found = [r for r in open_ if r["listing_id"] == str(params["listing_id"])]
        if not found:
            raise ActionError("There's no reminder open for that listing.")
        return found
    if not open_:
        raise ActionError("There's nothing waiting to be taken down.")
    if _yes(params.get("all")) or len(open_) == 1:
        return open_
    raise ActionError("Which one? " + "; ".join(f"{_name(context, r['product_id'])} on "
                                                 f"{r.get('platform') or r.get('channel')}" for r in open_[:6]) + ".")


def _removed_describe(context, params) -> str:
    """The sentence the approval card shows for `listing.removed`."""
    from core.listing_sync import _name

    found = _reminders(context, params)
    return "Done: " + "; ".join(f"{_name(context, r['product_id'])} on {r.get('platform') or r.get('channel')}"
                                for r in found)


def _removed(context, params) -> str:
    """Does `listing.removed` once approved: each reminder closed, its listing marked (sold out, or for Etsy inactive
    or at the quantity asked)."""
    from core.listing_sync import ETSY, _set_status, book

    links = book(context)
    found = _reminders(context, params)
    for r in found:
        links.close_reminder(r["reminder_id"])
        if r["channel"] == ETSY:
            if int(r.get("target") or 0) <= 0:
                _set_status(context, r["product_id"], r["listing_id"], "Inactive")
                links.set_link(r["listing_id"], synced_quantity=0, deactivated_by_mia=True)
            else:
                links.set_link(r["listing_id"], synced_quantity=int(r["target"]))
        else:
            _set_status(context, r["product_id"], r["listing_id"], "Sold Out")
            links.set_link(r["listing_id"], marked_by_mia=True)
    return f"Marked done: {len(found)} listing{'s' if len(found) != 1 else ''}."


# ---------------------------------------------------------------- hold, release


def _holding(context, params) -> tuple:
    """What a hold takes, checked: (product, how many, the buyer, the day it runs to)."""
    from core.listing_sync import available

    product = _product(context, params.get("product_id"))
    try:
        quantity = float(params.get("quantity") or 1)
    except (TypeError, ValueError):
        raise ActionError("How many has to be a number.") from None
    if quantity <= 0:
        raise ActionError("How many are you holding?")
    until = str(params.get("until") or "").strip()
    try:
        day = date.fromisoformat(until[:10])
    except ValueError:
        raise ActionError("Hold it until when? A day like 2026-12-20.") from None
    if day < date.today():
        raise ActionError("That day has passed.")
    left = available(context, product)
    if quantity > left:
        raise ActionError(f"{product.name}: only {left:g} available to hold.")
    return product, quantity, str(params.get("buyer") or "").strip(), until[:10]


def _hold_describe(context, params) -> str:
    """The sentence the approval card shows for `listing.hold`."""
    product, quantity, buyer, until = _holding(context, params)
    return (f"Hold {quantity:g} {product.name} for {buyer or 'a buyer'} until {until}, reserved on every listing "
            "(not sold)")


def _hold(context, params) -> str:
    """Does `listing.hold` once approved: the hold kept, then the other listings synced."""
    from core import listing_sync

    product, quantity, buyer, until = _holding(context, params)
    listing_sync.book(context).hold(product.product_id, quantity, buyer, until)
    lines = listing_sync.sync(context, product.product_id, why=f"on hold for {buyer or 'a buyer'}")
    return " ".join([f"Holding {quantity:g} {product.name} for {buyer or 'a buyer'} until {until}."] + lines)


def _the_hold(context, params) -> dict:
    """The hold named, or the only one on (for a product when one is given); ActionError otherwise."""
    from core.listing_sync import _name, book

    links = book(context)
    if params.get("hold_id"):
        found = links.get_hold(str(params["hold_id"]))
        if found is None or found.get("status") != "open":
            raise ActionError("That hold isn't on.")
        return found
    holds = links.open_holds(str(params.get("product_id") or ""))
    if len(holds) == 1:
        return holds[0]
    if not holds:
        raise ActionError("Nothing is on hold.")
    raise ActionError("Which hold? " + "; ".join(f"{_name(context, h['product_id'])} for {h['buyer'] or 'a buyer'}"
                                                 for h in holds[:6]) + ".")


def _release_describe(context, params) -> str:
    """The sentence the approval card shows for `listing.release`."""
    from core.listing_sync import _name

    h = _the_hold(context, params)
    return f"Release the hold on {h['quantity']:g} {_name(context, h['product_id'])} for {h['buyer'] or 'a buyer'}"


def _release(context, params) -> str:
    """Does `listing.release` once approved: the hold ended, then the listings synced."""
    from core import listing_sync

    h = _the_hold(context, params)
    listing_sync.book(context).release(h["hold_id"])
    lines = listing_sync.sync(context, h["product_id"])
    return " ".join([f"Released the hold on {listing_sync._name(context, h['product_id'])}."] + lines)


# ---------------------------------------------------------------- a selling day from Square


def _square_text(context, params) -> str:
    """The sales' text: given (a file's text from the page, or typed lines), else his newest Square export."""
    from core.square_sales import MAX_BYTES, latest_download

    text = str(params.get("text") or "")
    if text.strip():
        return text
    path = latest_download(getattr(context, "downloads", None))
    if path is None:
        raise ActionError("I don't see a Square export in your Downloads: export Item Sales from Square's Dashboard "
                          "(Reports), or tell me what sold, like \"2 spoon 50 cash\".")
    if path.stat().st_size > MAX_BYTES:
        raise ActionError("That file is too big to be a day's Square export.")
    return path.read_text(encoding="utf-8-sig", errors="replace")


def _day(params) -> str:
    """The day param checked (YYYY-MM-DD), or "" when not given."""
    day = str(params.get("day") or "").strip()[:10]
    if day:
        try:
            date.fromisoformat(day)
        except ValueError:
            raise ActionError("The day has to look like 2026-12-06.") from None
    return day


def _import_describe(context, params) -> str:
    """The sentence the approval card shows for `square.import_day`; ActionError when there's nothing new."""
    from core import square_sales

    _need(context, "ledger")
    try:
        found = square_sales.preview(context, _square_text(context, params), _day(params) or None,
                                     str(params.get("market_id") or ""))
    except ValueError as problem:
        raise ActionError(str(problem)) from None
    if not found["new"]:
        raise ActionError(square_sales.preview_words(found))
    return square_sales.preview_words(found)


def _import(context, params) -> str:
    """Does `square.import_day` once approved, and says what came in."""
    from core import square_sales

    try:
        return square_sales.import_day(context, _square_text(context, params), _day(params) or None,
                                       str(params.get("market_id") or ""))
    except ValueError as problem:
        raise ActionError(str(problem)) from None


def _register() -> None:
    """Adds the listing and Square action kinds to ACTION_TYPES. Runs once, when this module is imported."""
    for kind in (
        ActionType("listing.link", "Save", {"product_id": "the product", "listing_id": "its listing",
                                            "remote_id": "its number on the site (an Etsy listing's)",
                                            "one_of_a_kind": "yes when the piece is one of a kind",
                                            "channel": "etsy, social, marketplace or other (blank: from the platform)",
                                            "status": "Active, Inactive or Sold Out, when you've changed it"},
                   _link_describe, _link),
        ActionType("listing.sync", "Update Listings", {"product_id": "the product (blank: every one that needs it)",
                                                       "sold": "yes when a sale just happened"},
                   _sync_describe, _sync),
        ActionType("listing.removed", "Done", {"reminder_id": "the reminder (blank: the only one open)",
                                               "listing_id": "or the listing", "all": "yes for every one open"},
                   _removed_describe, _removed),
        ActionType("listing.hold", "Hold", {"product_id": "the product", "quantity": "how many (blank: 1)",
                                            "buyer": "who for", "until": "the day it's held to"},
                   _hold_describe, _hold),
        ActionType("listing.release", "Release", {"hold_id": "the hold (blank: the only one on)",
                                                  "product_id": "or the product"}, _release_describe, _release),
        ActionType("square.import_day", "Bring In The Day", {"text": "a Square export's text or typed sales "
                                                                     "(blank: the newest Square export in Downloads)",
                                                             "day": "the typed sales' day (blank: today)",
                                                             "market_id": "the market day (blank: that date's)"},
                   _import_describe, _import),
    ):
        ACTION_TYPES[kind.kind] = kind


_register()
