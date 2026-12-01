"""
core.customer_care
====================

Reviews and win-backs (docs/future/BUSINESS_DESK_AND_DISTILLATION_PLAN.md step 4): an order he delivered gets a
review request drafted, and a regular who's gone quiet a short note, each a draft he sends (core/email_drafts.py);
nothing is sent by MIA.

- **A review request** (`review_due`, `draft_review`, the action `order.review_request`): an order delivered (its
  delivery first noticed here, kept in the household's `customer_care.json`) at least `REVIEW_AFTER_DAYS` ago, whose
  customer has an email, once per order. Etsy's own orders (titled "Etsy #...") are left out: Etsy asks its buyers
  itself.
- **A win-back note** (`quiet`, `draft_winback`, the action `customer.winback`): a customer core/best_customers.py
  finds gone quiet (two orders or more, none in `QUIET_DAYS`, nothing open), once in that long.
- **The daily check** "customer_care" (`offer`): each one due proposed as MIA's own card for his yes (never drafted
  on her own), once, and one message through the gate naming them. The first time it looks, orders already delivered
  are left out: when they were delivered isn't known. On the Business page (Ask For A Review on a delivered
  order, Write A Note on a quiet customer) and by voice ("ask Sarah for a review", "write to my quiet customers").
"""

from __future__ import annotations

import json
from datetime import date, timedelta
from pathlib import Path
from typing import Optional

from core.at_rest import open_text
from core.atomic_write import atomic_write_text
from core.logger import get_logger

log = get_logger(__name__)

REVIEW_AFTER_DAYS = 3


def _path(context) -> Path:
    """The household's `customer_care.json`, beside its business book."""
    book = getattr(context, "business", None)
    folder = Path(getattr(book, "data_dir", None) or getattr(context, "home_dir", None) or ".")
    return folder / "customer_care.json"


def _kept(context) -> dict:
    """{"started": the day it first looked, "delivered": {order_id: first seen delivered, "" when already delivered
    before it first looked}, "reviews": {order_id: drafted}, "winbacks": {customer_id: drafted}, "offered": {"review:"
    or "winback:" + id: the day its card was offered}}."""
    path = _path(context)
    try:
        got = json.loads(open_text(path)) if path.exists() else {}
    except Exception:  # noqa: BLE001 - a record that can't be read starts again
        log.exception("Couldn't read the customer care record")
        got = {}
    got = got if isinstance(got, dict) else {}
    out = {k: dict(got.get(k) or {}) for k in ("delivered", "reviews", "winbacks", "offered")}
    out["started"] = str(got.get("started") or "")
    return out


def _day(text: str) -> Optional[date]:
    """A record's YYYY-MM-DD as a date, or None (never raising for one written wrong)."""
    try:
        return date.fromisoformat(str(text or "")[:10])
    except ValueError:
        return None


def _keep(context, kept: dict) -> None:
    """Keeps the record (through atomic_write_text: undoable)."""
    path = _path(context)
    path.parent.mkdir(parents=True, exist_ok=True)
    atomic_write_text(path, json.dumps(kept, indent=1))


def notice_deliveries(context, today: date) -> None:
    """Notes today as the delivery day of each order newly found Delivered (the order keeps no date of its own). The
    first time it looks, orders already delivered are noted with no day (""): when they were delivered isn't known,
    so they get no review request and are never counted late from today."""
    book = getattr(context, "business", None)
    if book is None:
        return
    kept = _kept(context)
    first = not kept["started"]
    changed = first
    if first:
        kept["started"] = today.isoformat()
    for order in book.orders:
        if order.status == "Delivered" and order.order_id not in kept["delivered"]:
            kept["delivered"][order.order_id] = "" if first else today.isoformat()
            changed = True
    if changed:
        _keep(context, kept)


def _customer(context, order):
    """The order's customer, or None."""
    book = context.business
    return book.get_customer(order.customer_id) if order.customer_id else None


def review_due(context, today: date) -> list:
    """Delivered orders due a review request (see the module docstring): never an Etsy order
    (core/etsy_orders.is_etsy), nor one delivered before the first look (its day unknown)."""
    from core import etsy_orders

    book = getattr(context, "business", None)
    if book is None:
        return []
    kept = _kept(context)
    out = []
    for order in book.orders:
        seen = _day(kept["delivered"].get(order.order_id, ""))
        if (order.status != "Delivered" or seen is None or order.order_id in kept["reviews"]
                or etsy_orders.is_etsy(order)):
            continue
        customer = _customer(context, order)
        if customer is None or not customer.email:
            continue
        if seen <= today - timedelta(days=REVIEW_AFTER_DAYS):
            out.append(order)
    return out


def quiet(context, today: date) -> list:
    """Customers gone quiet (core/best_customers.ranked, matched by id: two can share a name) with no win-back note
    in that long, who have an email."""
    from core.best_customers import QUIET_DAYS, ranked

    book = getattr(context, "business", None)
    if book is None:
        return []
    kept = _kept(context)
    ids = {r["customer_id"] for r in ranked(context, today) if r["quiet"]}  # by id: two customers can share a name
    out = []
    for customer in book.customers:
        if customer.customer_id not in ids or not customer.email:
            continue
        last = _day(kept["winbacks"].get(customer.customer_id, ""))
        if last and last > today - timedelta(days=QUIET_DAYS):
            continue
        out.append(customer)
    return out


def _me(context) -> str:
    """His name for the sign-off ("" unknown)."""
    profiles = getattr(context, "profiles", None)
    me = profiles.get_active_profile() if profiles is not None else None
    return getattr(me, "name", "") or ""


def review_email(context, order) -> tuple[list[str], str, str]:
    """A review request for a delivered order: (to, subject, body), short, in his words."""
    customer = _customer(context, order)
    first = customer.name.split(" ")[0] if customer is not None and customer.name else ""
    body = "\n".join([f"Hi {first}," if first else "Hi,", "",
                      f"Thanks again for ordering {order.title}. I hope it's everything you wanted.",
                      "If you have a minute, a short review would mean a lot to a small shop like mine: just reply with "
                      "a line or two about how it turned out, and whether I can share it.", "", _me(context)]).rstrip()
    return ([customer.email] if customer is not None and customer.email else []), \
        f"How is your {order.title}?", body + "\n"


def winback_email(context, customer) -> tuple[list[str], str, str]:
    """A note to a regular gone quiet: (to, subject, body), short, in his words, no offer made up."""
    first = customer.name.split(" ")[0] if customer.name else ""
    body = "\n".join([f"Hi {first}," if first else "Hi,", "",
                      "It's been a while, and I wanted to say thanks again for your past orders. If there's anything "
                      "you need made, I'd be glad to help.", "", _me(context)]).rstrip()
    return [customer.email], "It's been a while", body + "\n"


def draft_review(context, order_id: str, today: Optional[date] = None) -> str:
    """Drafts a delivered order's review request and notes it. ValueError when it can't be."""
    book = getattr(context, "business", None)
    order = book.get_order(order_id) if book is not None else None
    if order is None or order.status != "Delivered":
        raise ValueError("A review request is for an order that's been delivered.")
    if getattr(context, "email_drafts", None) is None:
        raise ValueError("Email drafts aren't available here.")
    to, subject, body = review_email(context, order)
    if not to:
        raise ValueError("That customer has no email yet: add it on their page.")
    context.email_drafts.create(to, subject, body)
    kept = _kept(context)
    kept["reviews"][order.order_id] = (today or date.today()).isoformat()
    _keep(context, kept)
    return f"Drafted a review request for {order.title}. Check it, then press Send."


def draft_winback(context, customer_id: str, today: Optional[date] = None) -> str:
    """Drafts a note to a customer and notes it. ValueError when it can't be."""
    book = getattr(context, "business", None)
    customer = book.get_customer(customer_id) if book is not None else None
    if customer is None:
        raise ValueError("That customer isn't there.")
    if not customer.email:
        raise ValueError(f"{customer.name} has no email yet: add it on their page.")
    if getattr(context, "email_drafts", None) is None:
        raise ValueError("Email drafts aren't available here.")
    to, subject, body = winback_email(context, customer)
    context.email_drafts.create(to, subject, body)
    kept = _kept(context)
    kept["winbacks"][customer.customer_id] = (today or date.today()).isoformat()
    _keep(context, kept)
    return f"Drafted a note to {customer.name}. Check it, then press Send."


def offer(context, now) -> list:
    """The daily check "customer_care": deliveries noticed, then each review request and win-back note due proposed as
    MIA's own card for his yes, and one message through the gate naming them. Each card is offered once (a review
    request once for its order, a note once in QUIET_DAYS): one he turned down or let expire isn't offered again,
    and he can still ask for it on the Business page or by voice."""
    from core.best_customers import QUIET_DAYS
    from core.communication_gate import AMBIENT, Candidate

    today = now.date()
    notice_deliveries(context, today)
    actions = getattr(context, "actions", None)
    if actions is None:
        return []
    kept = _kept(context)
    names = []
    for order in review_due(context, today):
        key = f"review:{order.order_id}"
        if key in kept["offered"]:
            continue
        try:
            actions.propose(context, "order.review_request", {"order_id": order.order_id}, proposed_by="mia")
            names.append(f"a review request for {order.title}")
            kept["offered"][key] = today.isoformat()
        except Exception:  # noqa: BLE001 - one that can't be proposed never stops the rest
            log.exception("Couldn't propose a review request for %s", order.title)
    for customer in quiet(context, today):
        key = f"winback:{customer.customer_id}"
        last = _day(kept["offered"].get(key, ""))
        if last and last > today - timedelta(days=QUIET_DAYS):
            continue
        try:
            actions.propose(context, "customer.winback", {"customer_id": customer.customer_id}, proposed_by="mia")
            names.append(f"a note to {customer.name}, a regular gone quiet")
            kept["offered"][key] = today.isoformat()
        except Exception:  # noqa: BLE001 - one that can't be proposed never stops the rest
            log.exception("Couldn't propose a note to %s", customer.name)
    if not names:
        return []
    _keep(context, kept)
    return [Candidate(topic="customer_care", title="Customers to write to", message="Ready for your yes: "
                      + "; ".join(names) + ".", urgency=AMBIENT, source="system",
                      fingerprint=f"customer-care-{today.isoformat()}")]


def _wrap(do):
    """A describe or execute that turns a ValueError into the contract's ActionError."""
    def run(context, params):
        from core.actions import ActionError

        try:
            return do(context, params or {})
        except ValueError as problem:
            raise ActionError(str(problem)) from None
    return run


def _describe_review(context, params) -> str:
    """The approval sentence for order.review_request."""
    book = getattr(context, "business", None)
    order = book.get_order(str(params.get("order_id") or "")) if book is not None else None
    if order is None or order.status != "Delivered":
        raise ValueError("A review request is for an order that's been delivered.")
    if not review_email(context, order)[0]:
        raise ValueError("That customer has no email yet: add it on their page.")
    return f"Draft a review request for {order.title}. You press Send"


def _describe_winback(context, params) -> str:
    """The approval sentence for customer.winback."""
    book = getattr(context, "business", None)
    customer = book.get_customer(str(params.get("customer_id") or "")) if book is not None else None
    if customer is None:
        raise ValueError("That customer isn't there.")
    if not customer.email:
        raise ValueError(f"{customer.name} has no email yet: add it on their page.")
    return f"Draft a note to {customer.name}. You press Send"


def _register() -> None:
    """Puts order.review_request and customer.winback on the action contract (core/actions.py imports this module)."""
    from core.actions import ACTION_TYPES, ActionType

    ACTION_TYPES["order.review_request"] = ActionType(
        "order.review_request", "Ask For A Review", {"order_id": "a delivered order"}, _wrap(_describe_review),
        _wrap(lambda c, p: draft_review(c, str(p.get("order_id") or ""))))
    ACTION_TYPES["customer.winback"] = ActionType(
        "customer.winback", "Write A Note", {"customer_id": "the customer"}, _wrap(_describe_winback),
        _wrap(lambda c, p: draft_winback(c, str(p.get("customer_id") or ""))))


_register()
