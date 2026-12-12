"""
core.listing_sync
===================

One inventory across every place a piece is listed (Zac sells handmade things at markets and festivals, on Etsy, on
Facebook Marketplace and in his Facebook and Instagram shop): when a sale takes stock down (the ledger's
`record_sale`, core/ledger_manager.py), every OTHER listing of that product is brought in line, so nothing he no longer
has stays for sale somewhere.

**Where the listings are**: on each product (core/product_manager.ProductListing: platform, price, status, url).
What a listing needs beyond that is kept here, in the household's `listing_links.json` beside products.json
(`ListingBook`), keyed by the listing's id, so product_manager's records stay as they are and a product's listings
keep one home:
- **links** (`listing_id` → `{remote_id, one_of_a_kind, channel, synced_quantity, deactivated_by_mia,
  marked_by_mia}`): the listing's own id on its site (an Etsy listing's number; read from its link when not set),
  whether the piece is one of a kind (set on any of its listings, it holds for all of them), the channel when its platform's name doesn't say it, and what MIA last set;
- **reminders**: a listing he has to change himself, open until he says it's done;
- **holds**: a piece kept for a buyer until a date: reserved everywhere, not sold.

**Channels** (`channel_of`, from the platform's name unless a link says otherwise):
- `etsy`: Etsy's Open API (core/etsy_api.set_listing_quantity / set_listing_state): its quantity set to what's
  left, or made inactive when none is (or a one-of-a-kind sold). Without a connection, or when Etsy says no, it
  becomes a reminder instead.
- `social` (his Facebook or Instagram shop): no connection exists yet, so a reminder to mark it sold out.
- `marketplace` (Facebook Marketplace has no API for this): a reminder to remove it or mark it sold.
- `other` (a market table, a web store): nothing to do.

**Available** is the stock less what's on hold. `plan(context, product_id, sold, sold_via)` works out each step for
the product's listings (pure of the network and the stores; `sold_via` is the listing or channel the sale came through,
which already knows); `sync` carries it out and says what it did, line by line.

**Reminders and the follow-up**: a reminder is said the day it's made (the result of the sync), and `offer(context,
now)` puts it through the communication gate (TIMELY): once while it's fresh, and a second time when he hasn't said
it's done within `REMIND_AGAIN_HOURS`; after that it stays on the list `say()` reads, never nagged a third time.
Confirming ("I took it down", the action `listing.removed`) closes it and marks the listing sold out (or inactive, for
Etsy). The follow-up is worked out from when the reminder was made, so offering writes nothing.

**Holds** count until he releases them (`listing.release`), even past their date: a hold that ran out is offered once
("release it, or sell it?"), never let go on its own, since only he knows whether the buyer came.

What's available again after a release or a restock isn't put back on sale by MIA: a listing she took down is named
for him to bring back (a reactivated Etsy listing may cost him a renewal: Etsy's to say, not hers).
"""

from __future__ import annotations

import json
import re
import uuid
from datetime import date, datetime, timedelta
from pathlib import Path
from typing import Optional

from core.at_rest import open_text
from core.atomic_write import atomic_write_text
from core.data_recovery import notify_data_corruption
from core.logger import get_logger

log = get_logger(__name__)

REMIND_AGAIN_HOURS = 24  # an open reminder is said again after this long
ETSY, SOCIAL, MARKETPLACE, OTHER = CHANNELS = ("etsy", "social", "marketplace", "other")
_FILE = "listing_links.json"


def _now() -> str:
    """Now, as an ISO timestamp to the second."""
    return datetime.now().isoformat(timespec="seconds")


def channel_of(platform: str) -> str:
    """Pure logic. A listing's channel from its platform's name: Marketplace before Facebook (both say "Facebook"),
    Etsy, then a Facebook or Instagram shop; anything else is `other`."""
    p = str(platform or "").lower()
    if "marketplace" in p:
        return MARKETPLACE
    if "etsy" in p:
        return ETSY
    if re.search(r"facebook|instagram|\bfb\b|\big\b|\binsta\b", p):
        return SOCIAL
    return OTHER


def remote_from_url(url: str) -> str:
    """Pure logic. An Etsy listing's number from its link (etsy.com/listing/1234567890/...), else ""."""
    found = re.search(r"/listing/(\d+)", str(url or ""))
    return found.group(1) if found else ""


class ListingBook:
    """What a listing needs beyond product_manager's record (links), the reminders he's to act on, and the holds:
    the household's `listing_links.json`, beside products.json, written through atomic_write_text so undo restores it.
    """

    def __init__(self, context, data_dir: Optional[Path] = None) -> None:
        """Points at the household's file (data/ by default) and loads it."""
        from core.data_root import DATA_DIR

        self.context = context
        self.data_dir = Path(data_dir) if data_dir is not None else DATA_DIR
        self.path = self.data_dir / _FILE
        self.links: dict = {}
        self.reminders: list = []
        self.holds: list = []
        self._load()

    def _load(self) -> None:
        """Reads the file (undo calls this to reload); a damaged one is logged, reported and starts empty."""
        self.links, self.reminders, self.holds = {}, [], []
        if not self.path.exists():
            return
        try:
            raw = json.loads(open_text(self.path))
            self.links = dict(raw.get("links") or {})
            self.reminders = list(raw.get("reminders") or [])
            self.holds = list(raw.get("holds") or [])
        except (ValueError, OSError, AttributeError):
            log.exception("Failed to load %s: starting empty.", _FILE)
            notify_data_corruption(self.context, _FILE)

    def reload(self) -> None:
        """Reads the file again."""
        self._load()

    def _save(self) -> None:
        """Writes the file atomically."""
        self.data_dir.mkdir(parents=True, exist_ok=True)
        atomic_write_text(self.path, json.dumps({"links": self.links, "reminders": self.reminders,
                                                 "holds": self.holds}, indent=2), encoding="utf-8")

    # links
    def link(self, listing_id: str) -> dict:
        """What's kept for a listing ({} when nothing is)."""
        return dict(self.links.get(str(listing_id), {}))

    def set_link(self, listing_id: str, **fields) -> dict:
        """Keeps fields for a listing (remote_id, one_of_a_kind, channel, synced_quantity, deactivated_by_mia,
        marked_by_mia); ValueError for another field or an unknown channel."""
        allowed = ("remote_id", "one_of_a_kind", "channel", "synced_quantity", "deactivated_by_mia", "marked_by_mia")
        kept = self.links.setdefault(str(listing_id), {})
        for name, value in fields.items():
            if name not in allowed:
                raise ValueError(f"No field '{name}'.")
            if name == "channel" and value not in ("", *CHANNELS):
                raise ValueError("Unknown channel.")
            kept[name] = value
        self._save()
        return dict(kept)

    # reminders
    def open_reminders(self, product_id: str = "") -> list[dict]:
        """The reminders not yet done, all or one product's, oldest first."""
        return [r for r in self.reminders if r.get("status") == "open"
                and (not product_id or r.get("product_id") == product_id)]

    def remind(self, product_id: str, listing_id: str, channel: str, platform: str, message: str,
               target: int = 0) -> dict:
        """A reminder for a listing he must change himself; one open per listing (a newer one takes its words)."""
        for r in self.open_reminders():
            if r["listing_id"] == listing_id:
                r.update({"message": message, "target": int(target)})
                self._save()
                return r
        r = {"reminder_id": uuid.uuid4().hex[:10], "product_id": product_id, "listing_id": listing_id,
             "channel": channel, "platform": platform, "message": message, "target": int(target),
             "created_at": _now(), "status": "open", "done_at": ""}
        self.reminders.append(r)
        self._save()
        return r

    def get_reminder(self, reminder_id: str) -> Optional[dict]:
        """The reminder with this id, or None."""
        return next((r for r in self.reminders if r.get("reminder_id") == reminder_id), None)

    def close_reminder(self, reminder_id: str) -> dict:
        """Marks a reminder done; ValueError when it isn't there or is done already."""
        r = self.get_reminder(reminder_id)
        if r is None or r.get("status") != "open":
            raise ValueError("That reminder isn't open.")
        r.update({"status": "done", "done_at": _now()})
        self._save()
        return r

    # holds
    def open_holds(self, product_id: str = "") -> list[dict]:
        """The holds still on, all or one product's."""
        return [h for h in self.holds if h.get("status") == "open"
                and (not product_id or h.get("product_id") == product_id)]

    def held(self, product_id: str) -> float:
        """How many of a product are on hold."""
        return sum(float(h.get("quantity") or 0) for h in self.open_holds(product_id))

    def hold(self, product_id: str, quantity: float, buyer: str, until: str) -> dict:
        """Keeps pieces for a buyer until a day."""
        h = {"hold_id": uuid.uuid4().hex[:10], "product_id": product_id, "quantity": float(quantity),
             "buyer": str(buyer or "").strip(), "until": str(until or ""), "status": "open", "created_at": _now(),
             "released_at": ""}
        self.holds.append(h)
        self._save()
        return h

    def get_hold(self, hold_id: str) -> Optional[dict]:
        """The hold with this id, or None."""
        return next((h for h in self.holds if h.get("hold_id") == hold_id), None)

    def release(self, hold_id: str) -> dict:
        """Ends a hold; ValueError when it isn't on."""
        h = self.get_hold(hold_id)
        if h is None or h.get("status") != "open":
            raise ValueError("That hold isn't on.")
        h.update({"status": "released", "released_at": _now()})
        self._save()
        return h


def book(context) -> ListingBook:
    """The household's ListingBook: the context's own (`listing_links`), else one beside the products' file, kept on
    the context from then on."""
    found = getattr(context, "listing_links", None)
    if found is not None:
        return found
    products = getattr(context, "products", None)
    found = ListingBook(context, data_dir=getattr(products, "data_dir", None))
    try:
        context.listing_links = found
    except AttributeError:
        pass
    return found


def available(context, product) -> float:
    """Pure of the network. A product's stock less what's on hold, never below none."""
    return max(0.0, float(product.quantity_in_stock or 0) - book(context).held(product.product_id))


def _count(x: float) -> str:
    """A count as words read it: 2, 1.5."""
    return f"{x:g}"


def plan(context, product_id: str, sold: bool = False, sold_via: str = "", why: str = "") -> list[dict]:
    """What each of a product's listings needs, other than the one the sale came through (`sold_via`: its listing id
    or channel): [{product_id, product, listing_id, platform, channel, do, target, remote_id, line}], `do` one of
    etsy_quantity, etsy_deactivate, remind_remove (Marketplace), mark_sold_out (his Facebook/Instagram shop),
    link_needed (an Etsy listing without its number) or bring_back (available again where MIA took it down). `sold`:
    a sale just happened, so a one-of-a-kind is gone whatever the stock says. `why` is said in reminders ("sold",
    "on hold for ..."), unless the line already says it ("mark it sold", never "mark it sold (sold)"). [] for an unknown
    product."""
    products = getattr(context, "products", None)
    product = products.get_product(product_id) if products is not None else None
    if product is None:
        return []
    links = book(context)
    left = available(context, product)
    reminded = {r["listing_id"] for r in links.open_reminders(product_id)}
    why = why or ("sold" if sold else "none left")
    one = any(links.link(lst.listing_id).get("one_of_a_kind") for lst in product.listings)
    out = []
    for listing in product.listings:
        kept = links.link(listing.listing_id)
        channel = kept.get("channel") or channel_of(listing.platform)
        if sold_via and sold_via in (listing.listing_id, channel):
            continue
        target = int(left)
        if one:
            target = 0 if sold else min(target, 1)
        step = {"product_id": product_id, "product": product.name, "listing_id": listing.listing_id,
                "platform": listing.platform, "channel": channel, "target": target,
                "remote_id": str(kept.get("remote_id") or remote_from_url(listing.url))}
        name, where = product.name, listing.platform or channel
        if channel == ETSY:
            if target <= 0 and listing.status == "Active":
                if step["remote_id"]:
                    step.update(do="etsy_deactivate", line=f"Etsy: make {name}'s listing inactive ({why}).")
                elif listing.listing_id not in reminded:
                    step.update(do="link_needed", line=f"Etsy: {name} is {why}, but its listing has no Etsy number: "
                                                       "make it inactive in Shop Manager, or link it.")
            elif target > 0 and listing.status == "Active" and kept.get("synced_quantity") != target:
                if step["remote_id"]:
                    step.update(do="etsy_quantity", line=f"Etsy: set {name} to {target} for sale.")
                else:
                    step.update(do="link_needed", line=f"Etsy: {name}'s listing has no Etsy number, so its quantity "
                                                       f"can't follow your stock ({target}): link it.")
            elif target > 0 and listing.status != "Active" and kept.get("deactivated_by_mia"):
                step.update(do="bring_back", line=f"Etsy: {name} is available again ({target}): reactivate its "
                                                  "listing in Shop Manager when you want it back on sale.")
        elif channel in (MARKETPLACE, SOCIAL):
            if target <= 0 and listing.status == "Active" and listing.listing_id not in reminded:
                if channel == MARKETPLACE:
                    step.update(do="remind_remove", line=f"Marketplace: remove {name} or mark it sold"
                                                        + ("." if why == "sold" else f" ({why})."))
                else:
                    step.update(do="mark_sold_out", line=f"{where}: mark {name} sold out"
                                                        + ("." if why in ("sold", "none left") else f" ({why})."))
            elif target > 0 and listing.status == "Sold Out" and kept.get("marked_by_mia"):
                step.update(do="bring_back", line=f"{where}: {name} is available again ({target}): list it again "
                                                  "when you want.")
        if step.get("do"):
            out.append(step)
    return out


def _set_status(context, product_id: str, listing_id: str, status: str) -> None:
    """Changes one listing's status on its product (product_manager keeps the listings on the product)."""
    products = context.products
    product = products.get_product(product_id)
    if product is None:
        return
    for listing in product.listings:
        if listing.listing_id == listing_id:
            listing.status = status
    products.update_product(product_id, listings=product.listings)


def apply(context, steps: list[dict]) -> list[str]:
    """Carries out a plan's steps and says each, one line a step: Etsy changed through its API when he's connected
    (a refusal, or no connection, becomes a reminder with Etsy's reason); Marketplace and his Facebook/Instagram shop
    become reminders; a listing to link or bring back is only said."""
    from core import etsy_api

    links = book(context)
    lines = []
    for step in steps:
        do, name, lid = step["do"], step["product"], step["listing_id"]
        if do in ("etsy_quantity", "etsy_deactivate"):
            if not etsy_api.connected(context):
                links.remind(step["product_id"], lid, ETSY, step["platform"], _etsy_by_hand(step), step["target"])
                lines.append(f"Etsy isn't connected, so: {_etsy_by_hand(step)}")
                continue
            try:
                if do == "etsy_quantity":
                    etsy_api.set_listing_quantity(context, step["remote_id"], step["target"])
                    links.set_link(lid, synced_quantity=step["target"])
                    lines.append(f"Etsy: {name} set to {step['target']} for sale.")
                else:
                    etsy_api.set_listing_state(context, step["remote_id"], "inactive")
                    links.set_link(lid, synced_quantity=0, deactivated_by_mia=True)
                    _set_status(context, step["product_id"], lid, "Inactive")
                    lines.append(f"Etsy: {name}'s listing is inactive now.")
            except ValueError as problem:
                links.remind(step["product_id"], lid, ETSY, step["platform"], _etsy_by_hand(step), step["target"])
                lines.append(f"Etsy didn't take {name}'s change ({str(problem).rstrip('.')}), so: {_etsy_by_hand(step)}")
        elif do in ("remind_remove", "mark_sold_out"):
            links.remind(step["product_id"], lid, step["channel"], step["platform"], step["line"], 0)
            lines.append(step["line"] + " Tell me when it's done.")
        else:
            lines.append(step["line"])
    return lines


def _etsy_by_hand(step: dict) -> str:
    """Pure logic. The Etsy change in words for him to make in Shop Manager."""
    if step["do"] == "etsy_deactivate" or step["target"] <= 0:
        return f"make {step['product']}'s Etsy listing inactive in Shop Manager."
    return f"set {step['product']}'s Etsy listing to {step['target']} in Shop Manager."


def sync(context, product_id: str, sold: bool = False, sold_via: str = "", why: str = "") -> list[str]:
    """Plans and carries out what a product's other listings need (`plan`, then `apply`); the lines said."""
    return apply(context, plan(context, product_id, sold=sold, sold_via=sold_via, why=why))


def all_steps(context) -> list[dict]:
    """Every product's steps as things stand now (no sale just happened)."""
    products = getattr(context, "products", None)
    out = []
    for product in (products.all_products() if products is not None else []):
        if product.listings:
            out += plan(context, product.product_id)
    return out


def _name(context, product_id: str) -> str:
    """A product's name, or "a product" when it's gone."""
    products = getattr(context, "products", None)
    product = products.get_product(product_id) if products is not None else None
    return product.name if product is not None else "a product"


def _age(stamp: str, now: datetime) -> timedelta:
    """How long ago an ISO timestamp was (none for one that doesn't read)."""
    try:
        return now - datetime.fromisoformat(str(stamp))
    except ValueError:
        return timedelta(0)


def say(context, now: Optional[datetime] = None) -> str:
    """Answers "what listings need updating?": the reminders open (and how long), the steps the listings need as
    things stand, and the holds on."""
    now = now or datetime.now()
    links = book(context)
    parts = []
    reminders = links.open_reminders()
    if reminders:
        parts.append("Waiting on you: " + "; ".join(
            f"{r['message'].rstrip('.')}" + (f" (since {int(_age(r['created_at'], now).total_seconds() // 3600)} "
                                               "hours ago)" if _age(r['created_at'], now) >= timedelta(hours=1) else "")
            for r in reminders[:6]) + ".")
    waiting = {r["listing_id"] for r in reminders}
    steps = [s for s in all_steps(context) if s["listing_id"] not in waiting]
    if steps:
        parts.append("To update: " + " ".join(s["line"] for s in steps[:6]))
    holds = links.open_holds()
    if holds:
        parts.append("On hold: " + "; ".join(
            f"{_count(h['quantity'])} {_name(context, h['product_id'])} for {h['buyer'] or 'a buyer'} until "
            f"{h['until'] or 'you release it'}" for h in holds[:6]) + ".")
    if not parts:
        return "Every listing matches your stock: nothing to update."
    return " ".join(parts)


def offer(context, now: datetime) -> list:
    """The daily check's messages: each open reminder (TIMELY) while fresh, and once more when he hasn't said it's done
    within REMIND_AGAIN_HOURS; a hold past its day, once (AMBIENT). Writes nothing."""
    from core.communication_gate import AMBIENT, TIMELY, Candidate

    try:
        links = book(context)
    except Exception:  # noqa: BLE001 - a store that can't be read never breaks the check
        log.exception("Listing sync: the listings couldn't be read")
        return []
    out = []
    for r in links.open_reminders():
        again = _age(r["created_at"], now) >= timedelta(hours=REMIND_AGAIN_HOURS)
        name = _name(context, r["product_id"])
        where = r.get("platform") or r.get("channel")
        title = f"Still listed: {name} on {where}" if again else f"Update {where}: {name}"
        message = (f"Still to do: {r['message']} Say \"done\" when it is." if again
                   else f"{r['message']} Say \"done\" when it is.")
        out.append(Candidate(topic="listing_sync", title=title, message=message, urgency=TIMELY, source="system",
                             fingerprint=f"listing-{r['reminder_id']}-{2 if again else 1}"))
    today = now.date().isoformat()
    for h in links.open_holds():
        if h.get("until") and h["until"] < today:
            name = _name(context, h["product_id"])
            out.append(Candidate(topic="listing_sync", title=f"Hold ran out: {name}",
                                 message=f"The hold on {_count(h['quantity'])} {name} for {h['buyer'] or 'a buyer'} "
                                         f"ran out {h['until']}: release it, or sell it?", urgency=AMBIENT,
                                 source="system", fingerprint=f"hold-{h['hold_id']}-expired"))
    return out
