"""
core.email_extract
=====================

Turn an email into the real-world facts hiding in it — the engine behind DEC-0133 (MIA watches your email). A message
(sender, subject, body, date, id) goes to `extract()`, which returns a list of `EmailFact`s: a purchase MIA could add
to the Garage, a service she could log, a bill, a warranty expiry, a delivery. Each fact becomes a *proposal* the owner
approves (`core/actions.py`); nothing here changes a record.

Pure logic, no network and no model: the matchers are plain code over the text, the same "code decides" rule as
`core/user_sync.py`. That keeps it testable against real email shapes (Lowe's orders, a Walmart service receipt, a
utility bill, a warranty notice) with no inbox.

**Secrets never survive extraction.** `_strip_secrets` removes long digit runs (card and account numbers) before any
text is kept in a fact, so a card number in a receipt can't ride into a stored record or a log (docs/SECURITY.md
step 6). Only structured facts — a vendor, an amount, a date, an order number, an item — are ever kept.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional

# A run of 12–19 digits (optionally space/dash grouped) reads as a card/account number — never keep it.
_SECRET_DIGITS = re.compile(r"\b(?:\d[ -]?){12,19}\b")
_MONEY = re.compile(r"\$\s?(\d[\d,]*(?:\.\d{2})?)")
_ORDER = re.compile(r"(?:order|confirmation|invoice)\s*#?\s*:?\s*([0-9][0-9\-]{4,})", re.I)
_DUE = re.compile(r"due\s*(?:date)?\s*:?\s*([A-Za-z]{3,9}\.?\s+\d{1,2},?\s*\d{4}|\d{1,2}/\d{1,2}/\d{2,4})", re.I)
_DATE_WORDS = re.compile(r"\b([A-Za-z]{3,9}\.?\s+\d{1,2},?\s+\d{4})\b")


@dataclass
class EmailFact:
    """One fact pulled from an email, headed for one of MIA's stores on the owner's approval."""

    kind: str  # purchase | service | bill | warranty | delivery
    title: str  # the one-line summary the owner would approve
    sink: str  # where it would go: garage | budget | reminders
    fields: dict = field(default_factory=dict)  # structured, secret-free: vendor, amount, date, order, item, due...
    source: str = ""  # the message id it came from, so MIA can show her work and not re-process it
    confidence: str = "medium"  # high = sender + shape both say so; medium = shape only; low = a guess


def _strip_secrets(text: str) -> str:
    """Remove card/account-length digit runs so no secret is ever kept in a fact or shown."""
    return _SECRET_DIGITS.sub("[number removed]", text or "")


def _money(text: str) -> Optional[float]:
    """The largest dollar amount in the text (a total beats a line item), or None."""
    amounts = [float(m.replace(",", "")) for m in _MONEY.findall(text)]
    return max(amounts) if amounts else None


def _order(text: str) -> str:
    """An order/confirmation/invoice number, if the text states one."""
    m = _ORDER.search(text)
    return m.group(1) if m else ""


def _domain(sender: str) -> str:
    """The sender's domain, lowered (from 'Lowe's <no-reply@email.lowes.com>' -> 'email.lowes.com')."""
    m = re.search(r"@([\w.-]+)", sender or "")
    return m.group(1).lower() if m else (sender or "").lower()


def _has(text: str, *words: str) -> bool:
    """Whether any of the words appears in the text (case-insensitive)."""
    low = text.lower()
    return any(w in low for w in words)


def extract(message: dict) -> list[EmailFact]:
    """Every fact a single message yields, secret-free. `message` is {from, subject, body, date, id}."""
    sender = message.get("from", "")
    domain = _domain(sender)
    # The order/confirmation/invoice number is read from the RAW text first: it is labelled (so not a secret) and is
    # often a long digit run that _strip_secrets would otherwise remove. Everything else is read from stripped text,
    # so bare card/account numbers never survive.
    order = _order(f"{message.get('subject', '')}\n{message.get('body', '')}")
    subject = _strip_secrets(message.get("subject", ""))
    body = _strip_secrets(message.get("body", ""))
    text = f"{subject}\n{body}"
    mid = message.get("id", "")
    low = text.lower()
    facts: list[EmailFact] = []
    amount = _money(text)

    # Order / purchase confirmation -> a thing bought, for the Garage or records.
    if _has(low, "order confirmation", "your order", "order #", "order number", "thanks for your order", "purchase"):
        vendor = _vendor(domain, sender)
        item = _first_item_line(body)
        facts.append(EmailFact(
            kind="purchase", sink="garage",
            title=f"Bought{(' ' + item) if item else ''}{(' for $' + f'{amount:,.2f}') if amount else ''}"
                  f"{(' from ' + vendor) if vendor else ''}",
            fields={k: v for k, v in (("vendor", vendor), ("item", item), ("amount", amount),
                                      ("order", order), ("date", _any_date(text))) if v},
            source=mid, confidence="high" if (vendor and (amount or order)) else "medium"))

    # Service / auto-care receipt -> a maintenance-done event on a vehicle.
    if _has(low, "oil change", "auto care", "tire rotation", "service completed", "vehicle service", "brake"):
        facts.append(EmailFact(
            kind="service", sink="garage",
            title=f"Service: {_service_task(low)}{(' $' + f'{amount:,.2f}') if amount else ''}",
            fields={k: v for k, v in (("vendor", _vendor(domain, sender)), ("task", _service_task(low)),
                                      ("amount", amount), ("order", order), ("date", _any_date(text))) if v},
            source=mid, confidence="high" if amount else "medium"))

    # Bill / statement -> a bill with an amount and a due date.
    if _has(low, "your bill", "statement", "amount due", "payment due", "bill is ready", "autopay") and amount:
        due = _DUE.search(text)
        facts.append(EmailFact(
            kind="bill", sink="budget",
            title=f"Bill{(' from ' + _vendor(domain, sender)) if _vendor(domain, sender) else ''}: ${amount:,.2f}"
                  f"{(' due ' + due.group(1)) if due else ''}",
            fields={k: v for k, v in (("vendor", _vendor(domain, sender)), ("amount", amount),
                                      ("due", due.group(1) if due else "")) if v},
            source=mid, confidence="high" if due else "medium"))

    # Warranty notice -> a reminder before it lapses.
    if _has(low, "warranty", "protection plan") and _has(low, "expire", "expiring", "ends", "coverage"):
        facts.append(EmailFact(
            kind="warranty", sink="reminders",
            title=f"Warranty {_warranty_when(low)}{(' — ' + _vendor(domain, sender)) if _vendor(domain, sender) else ''}",
            fields={k: v for k, v in (("vendor", _vendor(domain, sender)), ("expires", _any_date(text))) if v},
            source=mid, confidence="medium"))

    # Delivery -> a status note (e.g. an ordered asset has arrived).
    if _has(low, "has been delivered", "was delivered", "out for delivery", "delivered to"):
        facts.append(EmailFact(
            kind="delivery", sink="garage",
            title=f"Delivered{(' by ' + _vendor(domain, sender)) if _vendor(domain, sender) else ''}"
                  f"{(' on ' + _any_date(text)) if _any_date(text) else ''}",
            fields={k: v for k, v in (("vendor", _vendor(domain, sender)), ("date", _any_date(text)),
                                      ("order", order)) if v},
            source=mid, confidence="low"))
    return facts


_VENDORS = {"lowes.com": "Lowe's", "walmart.com": "Walmart", "homedepot.com": "The Home Depot",
            "deere.com": "John Deere", "amazon.com": "Amazon"}


def _vendor(domain: str, sender: str) -> str:
    """A readable vendor name from the sender domain (known ones by name, else the domain's main label)."""
    for known, name in _VENDORS.items():
        if domain.endswith(known):
            return name
    parts = [p for p in domain.split(".") if p not in ("com", "net", "org", "email", "mail", "no-reply", "www")]
    return parts[-1].capitalize() if parts else ""


def _first_item_line(body: str) -> str:
    """The first line that looks like a product name (has letters, isn't boilerplate), kept short."""
    for line in (body or "").splitlines():
        line = line.strip()
        if len(line) > 6 and re.search(r"[A-Za-z]", line) and not _has(line.lower(),
                "order", "total", "thank", "http", "unsubscribe", "shipping", "subtotal", "tax"):
            return line[:80]
    return ""


def _service_task(low: str) -> str:
    """Which service the receipt is for."""
    for key, name in (("oil change", "oil & filter change"), ("tire rotation", "tire rotation"),
                      ("brake", "brake service")):
        if key in low:
            return name
    return "vehicle service"


def _warranty_when(low: str) -> str:
    """How the warranty notice frames timing."""
    return "has expired" if _has(low, "has expired", "expired") else "is expiring soon"


def _any_date(text: str) -> str:
    """A written date in the text (e.g. 'Sep 12, 2026'), if any."""
    m = _DATE_WORDS.search(text)
    return m.group(1) if m else ""
