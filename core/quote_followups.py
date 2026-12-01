"""
core.quote_followups
======================

Follow-up until they decide (docs/future/BUSINESS_DESK_AND_DISTILLATION_PLAN.md step 3): a quote he sent with no
answer gets a follow-up email drafted at a week, a second at two weeks, and at three she lets it go and says so,
suggesting he mark it declined. Every email is a draft (core/email_drafts.py): he presses Send. Nothing is sent.

- **What's due** (`due`): each quote marked Sent (its `sent_at`, core/business_book.py) still Sent, with the
  follow-ups drafted for it so far (`drafted`, kept in the household's `quote_followups.json`): the first at
  `FIRST_DAYS`, the second at `SECOND_DAYS`, letting it go at `LET_GO_DAYS`.
- **The email** (`followup_email`): to the customer, from him, short and in his words: the quote, when it went, its
  price, that he's happy to answer questions or adjust it, and its good-until date; the second says it's the last
  check-in. Never the margin or the labor rate (core/business_actions.quote_email's rule).
- **Drafting it** (`draft`, the action `quote.followup`): on his press on the Business page (Follow Up), by voice
  ("follow up on Sarah's deck quote"), or on his yes to MIA's own card: the daily check "quote_followups" proposes each
  one that's due as a card (core/actions.py), never drafting by itself, and says it through the gate with the quotes
  she's letting go.
"""

from __future__ import annotations

import json
from datetime import date, datetime
from pathlib import Path
from typing import Optional

from core.at_rest import open_text
from core.atomic_write import atomic_write_text
from core.logger import get_logger

log = get_logger(__name__)

FIRST_DAYS, SECOND_DAYS, LET_GO_DAYS = 7, 14, 21


def _path(context) -> Path:
    """The follow-ups drafted so far: the household's `quote_followups.json`, beside its business book."""
    book = getattr(context, "business", None)
    folder = Path(getattr(book, "data_dir", None) or getattr(context, "home_dir", None) or ".")
    return folder / "quote_followups.json"


def drafted(context) -> dict:
    """Each quote's follow-ups drafted so far: {quote_id: [ISO dates]} ({} at first), with the daily check's
    "offered:<quote id>:<step>" notes beside them (`_offered`)."""
    path = _path(context)
    try:
        got = json.loads(open_text(path)) if path.exists() else {}
    except Exception:  # noqa: BLE001 - a record that can't be read starts again
        log.exception("Couldn't read the quote follow-ups")
        return {}
    return {k: list(v) for k, v in got.items() if isinstance(v, list)} if isinstance(got, dict) else {}


def _note(context, quote_id: str, today: date) -> None:
    """Notes a follow-up drafted for a quote today."""
    got = drafted(context)
    got.setdefault(quote_id, []).append(today.isoformat())
    path = _path(context)
    path.parent.mkdir(parents=True, exist_ok=True)
    atomic_write_text(path, json.dumps(got, indent=1))


def _offered(context, quote_id: str, step: str) -> bool:
    """Whether the daily check already offered this step for this quote (kept beside the drafts, under
    "offered:<quote id>:<step>", so a card he turned down or let expire isn't offered every day)."""
    return f"offered:{quote_id}:{step}" in drafted(context)


def _note_offered(context, quote_id: str, step: str, today: date) -> None:
    """Notes a step offered for a quote today."""
    got = drafted(context)
    got[f"offered:{quote_id}:{step}"] = [today.isoformat()]
    path = _path(context)
    path.parent.mkdir(parents=True, exist_ok=True)
    atomic_write_text(path, json.dumps(got, indent=1))


def _sent_on(quote) -> Optional[date]:
    """The day a quote was marked Sent, or None."""
    try:
        return datetime.fromisoformat(str(quote.sent_at or "")).date()
    except ValueError:
        return None


def due(context, today: date) -> list[dict]:
    """Quotes still Sent with no answer and what's due for each: {quote, days, step} where step is "first",
    "second" or "let_go"; quotes with nothing due are left out."""
    book = getattr(context, "business", None)
    if book is None:
        return []
    done = drafted(context)
    out = []
    for quote in book.quotes:
        sent = _sent_on(quote)
        if quote.status != "Sent" or sent is None:
            continue
        days, count = (today - sent).days, len(done.get(quote.quote_id, []))
        step = ("let_go" if days >= LET_GO_DAYS else "second" if days >= SECOND_DAYS and count < 2
                else "first" if days >= FIRST_DAYS and count < 1 else "")
        if step:
            out.append({"quote": quote, "days": days, "step": step})
    return out


def followup_email(context, quote, second: bool = False) -> tuple[list[str], str, str]:
    """The follow-up email for a quote (see the module docstring): (to, subject, body)."""
    from core.business_actions import _money, quote_figures

    book = context.business
    customer = book.get_customer(quote.customer_id) if quote.customer_id else None
    profiles = getattr(context, "profiles", None)
    me = profiles.get_active_profile() if profiles is not None else None
    first = customer.name.split(" ")[0] if customer is not None and customer.name else ""
    sent = _sent_on(quote)
    when = f" on {sent:%B} {sent.day}" if sent else ""
    price = _money(quote_figures(context, quote)["price"])
    lines = [f"Hi {first}," if first else "Hi,", ""]
    if second:
        lines.append(f"One last check-in on the quote I sent{when} for {quote.title} ({price}). If the timing isn't "
                     "right or you've gone another way, no problem at all: just let me know either way.")
    else:
        lines.append(f"Just following up on the quote I sent{when} for {quote.title} ({price}). I'm happy to answer "
                     "any questions or adjust anything.")
    if quote.valid_until:
        try:
            until = date.fromisoformat(quote.valid_until)
            lines.append(f"It's good until {until:%B} {until.day}.")
        except ValueError:
            pass
    lines += ["", getattr(me, "name", "") or ""]
    to = [customer.email] if customer is not None and customer.email else []
    return to, f"Following up: your quote for {quote.title}", "\n".join(lines).rstrip() + "\n"


def _quote(context, quote_id: str):
    """A quote still out (Sent), or ValueError."""
    book = getattr(context, "business", None)
    quote = book.get_quote(quote_id) if book is not None else None
    if quote is None:
        raise ValueError("That quote isn't there.")
    if quote.status != "Sent":
        raise ValueError(f"{quote.title} is {quote.status}: a follow-up is for a quote that's been sent.")
    return quote


def draft(context, quote_id: str, today: Optional[date] = None) -> str:
    """Drafts the quote's follow-up (the second when one was drafted before) and notes it; he presses Send.
    ValueError for a quote that isn't out, or no email drafts here."""
    if getattr(context, "email_drafts", None) is None:
        raise ValueError("Email drafts aren't available here.")
    quote = _quote(context, quote_id)
    second = len(drafted(context).get(quote.quote_id, [])) >= 1
    to, subject, body = followup_email(context, quote, second)
    context.email_drafts.create(to, subject, body)
    _note(context, quote.quote_id, today or date.today())
    who = "" if to else " Add the customer's email when you send it."
    return f"Drafted {'a last' if second else 'a'} follow-up for {quote.title}. Check it, then press Send.{who}"


def offer(context, now: datetime) -> list:
    """The daily check "quote_followups": each follow-up due proposed as MIA's own card for his yes (never drafted on
    her own), and one message through the gate naming them and the quotes she's letting go; each step offered once
    for each quote (`_offered`), so one he turned down isn't offered again (he can still ask for it)."""
    from core.communication_gate import AMBIENT, Candidate

    rows = due(context, now.date())
    if not rows:
        return []
    proposed, letting = [], []
    actions = getattr(context, "actions", None)
    for row in rows:
        quote = row["quote"]
        if _offered(context, quote.quote_id, row["step"]):
            continue
        if row["step"] == "let_go":
            letting.append(f"{quote.title} ({row['days']} days)")
            _note_offered(context, quote.quote_id, "let_go", now.date())
            continue
        if actions is not None:
            try:
                actions.propose(context, "quote.followup", {"quote_id": quote.quote_id}, proposed_by="mia")
                proposed.append(quote.title)
                _note_offered(context, quote.quote_id, row["step"], now.date())
            except Exception:  # noqa: BLE001 - one that can't be proposed is said, never stops the rest
                log.exception("Couldn't propose a follow-up for %s", quote.title)
    parts = []
    if proposed:
        parts.append(f"Follow-ups ready for your yes: {', '.join(proposed)} (no answer yet).")
    if letting:
        parts.append(f"No answer in three weeks, so I'm letting these go: {', '.join(letting)}. Mark them declined "
                     "when you're sure.")
    if not parts:
        return []
    return [Candidate(topic="quote_followups", title="Quotes waiting on an answer", message=" ".join(parts),
                      urgency=AMBIENT, source="system", fingerprint=f"quote-followups-{now.date().isoformat()}")]


def _describe(context, params) -> str:
    """The approval sentence for quote.followup."""
    from core.actions import ActionError

    try:
        quote = _quote(context, str((params or {}).get("quote_id") or ""))
    except ValueError as problem:
        raise ActionError(str(problem)) from None
    second = len(drafted(context).get(quote.quote_id, [])) >= 1
    return f"Draft {'a last' if second else 'a'} follow-up email for {quote.title}. You press Send"


def _do(context, params) -> str:
    """Does quote.followup."""
    from core.actions import ActionError

    try:
        return draft(context, str((params or {}).get("quote_id") or ""))
    except ValueError as problem:
        raise ActionError(str(problem)) from None


def _register() -> None:
    """Puts quote.followup on the action contract (core/actions.py imports this module)."""
    from core.actions import ACTION_TYPES, ActionType

    ACTION_TYPES["quote.followup"] = ActionType("quote.followup", "Follow Up", {"quote_id": "the quote"}, _describe,
                                                _do)


_register()
