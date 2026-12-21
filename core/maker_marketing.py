"""
core.maker_marketing
======================

Marketing from his own records (docs/future/MAKER_BUSINESS_OS_PLAN.md section 6, "Selling"): the "where we'll be
this month" post, restock notes to regulars, the booth sign-up list, and a monthly newsletter draft. Every word to
another person is a draft: posts go through his approval, emails through core/email_drafts.py for his Send.

**Where we'll be** (`where_we_will_be`): his market days still ahead (core/business_book.MarketDay, dated today or
later) and the festivals he was accepted to (core/festival_finder.py, status accepted, when that module is on this
MIA; one already made into a market day isn't said twice), in date order, as post text signed with his brand name
(core/brand_kit.py) when he set one. `next_text` says only the first of them ("when is the next craft fair?",
sweep 298), with how many days off.

**Restock notes** (`restock_drafts`, action `restock.draft`): when a product is back in stock, an email draft to each
customer in his business book who ordered it before (an order on its recipe, or titled with its name) and has an
email. `offer(context, now)` notices a product that went from none to some since the last look (kept in this store's
settings, `stock_seen`) and has past buyers, and offers to draft the notes.

**The booth sign-up list** (`signup.add`, `signup.remove`): people who asked to hear from him, each with an email or a
phone, the day they agreed and where (their consent, as he typed it). There's no public form here: he types or says
them in. Each person's details are used only for his own newsletter drafts.

**The newsletter** (`newsletter.draft`): a monthly email draft: what's new (products added and builds finished in the
last 30 days), where he'll be, and story cards (core/wood_lineage.py, when a tree has pieces). Addressed to no one:
the sign-up list's emails are said as a count, to go in BCC when he sends it, so no one sees another's address.

**How.** The household's `maker_marketing.json` (core/maker_store.py, undoable): `signups` and the settings.
"""

from __future__ import annotations

import calendar
import re
from datetime import date, datetime, timedelta
from typing import Optional

from core.logger import get_logger
from core.maker_store import MakerStore, day, store_for

log = get_logger(__name__)

AHEAD_DAYS = 31  # "this month": the coming month from today
NEW_DAYS = 30  # what's new in the newsletter
_EMAIL = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


class MarketingBook(MakerStore):
    """The booth sign-up list (`signups`: {id, name, email, phone, consent_date, where}) and the settings
    (`stock_seen`: product id → the stock last looked at)."""

    FILE = "maker_marketing.json"
    ATTR = "maker_marketing"
    LISTS = ("signups",)


def book(context) -> MarketingBook:
    """The household's MarketingBook, kept on the context."""
    return store_for(context, MarketingBook)


def _brand_name(context) -> str:
    """His brand's name, or "" when he hasn't set one."""
    try:
        from core.brand_kit import kit

        return kit(context).get("name", "")
    except Exception:  # noqa: BLE001
        return ""


# ---------------------------------------------------------------- where we'll be


def upcoming(context, today: Optional[date] = None, days: int = AHEAD_DAYS) -> list:
    """{date, place, source} for his market days, accepted festivals and the events he said he's selling at (the
    calendar's "(selling)" days, source "event") from today to `days` ahead, by date, one a day."""
    today = today or date.today()
    end = today + timedelta(days=days)
    out, seen_markets = [], set()
    for m in getattr(getattr(context, "business", None), "markets", []) or []:
        when = day(m.date)
        if when and today <= when <= end:
            out.append({"date": when, "place": m.place or "a market", "source": "market"})
            seen_markets.add(m.market_id)
    for f in getattr(getattr(context, "festivals", None), "festivals", []) or []:
        when = day(getattr(f, "start", ""))
        if (getattr(f, "status", "") == "accepted" and when and today <= when <= end
                and getattr(f, "market_id", "") not in seen_markets):
            where = ", ".join(x for x in (f.name, getattr(f, "town", "")) if x)
            out.append({"date": when, "place": where, "source": "festival"})
    # events he said he's selling at (core/event_intake's "Name (selling)" days on the calendar, a day-test finding,
    # docs/HANDOFFS/H-0105), unless that day already has a market day or a festival of his
    taken = {e["date"] for e in out}
    calendar_store = getattr(context, "calendar", None)
    for e in (calendar_store.all_events() if calendar_store is not None else []):
        title = str(getattr(e, "title", "") or "")
        when = day(getattr(e, "date", ""))
        if not title.endswith(" (selling)") or not when or not today <= when <= end or when in taken:
            continue
        where = re.search(r"\bWhere: (.+?)\.(?:\s|$)", str(getattr(e, "notes", "") or ""))
        name = title[: -len(" (selling)")]
        place = name + (", " + re.sub(r"^the ", "", where.group(1)) if where else "")
        out.append({"date": when, "place": place, "source": "event"})
        taken.add(when)
    return sorted(out, key=lambda x: (x["date"], x["place"]))


def next_text(context, today: Optional[date] = None, kind: str = "") -> str:
    """For "when is the next craft fair?" (sweep 298: it went to the model): the first of `upcoming` (his market
    days, accepted festivals and selling events, a month ahead), with how many days off; with `kind` "market", only
    a market day. None coming up is said, with how to add one."""
    today = today or date.today()
    found = [e for e in upcoming(context, today) if kind != "market" or e["source"] == "market"]
    if not found:
        what = "market day" if kind == "market" else "market day, festival or selling event"
        return (f"No {what} of yours in the next {AHEAD_DAYS} days. Tell me one (\"we're selling at the Holiday Craft "
                f"Fair on December 20\") and I'll keep it.")
    first = found[0]
    away = (first["date"] - today).days
    when = "today" if away == 0 else "tomorrow" if away == 1 else f"in {away} days"
    said = f"Next: {first['place']}, {first['date']:%A, %B} {first['date'].day} ({when})."
    if len(found) > 1:
        said += f" Then {len(found) - 1} more this month."
    return said


def where_text(events: list, brand: str = "") -> str:
    """Pure logic. The "where we'll be" post: one line a day, signed with the brand when there is one."""
    if not events:
        return ""
    lines = ["Where we'll be this month:"]
    for e in events:
        lines.append(f"{calendar.day_abbr[e['date'].weekday()]} {calendar.month_abbr[e['date'].month]} "
                     f"{e['date'].day}: {e['place']}")
    lines.append("Come say hi!" + (f" - {brand}" if brand else ""))
    return "\n".join(lines)


def where_we_will_be(context, today: Optional[date] = None) -> str:
    """The post text for this month's events, or "" with none ahead."""
    return where_text(upcoming(context, today), _brand_name(context))


# ---------------------------------------------------------------- restock notes


def past_buyers(context, product) -> list:
    """The customers in his business book who ordered this product before (an order on its recipe, or titled with its
    name), each once."""
    business = getattr(context, "business", None)
    if business is None:
        return []
    recipes = getattr(context, "craft_recipes", None)
    recipe_ids = {r.recipe_id for r in recipes.all_recipes() if r.product_id == product.product_id} if recipes else set()
    name = product.name.lower()
    ids = []
    for o in getattr(business, "orders", []) or []:
        if str(o.status or "").lower() in ("cancelled", "canceled", "declined", "refunded"):
            continue
        if (o.recipe_id and o.recipe_id in recipe_ids) or name in str(o.title or "").lower():
            if o.customer_id and o.customer_id not in ids:
                ids.append(o.customer_id)
    found = [business.get_customer(c) for c in ids]
    return [c for c in found if c is not None]


def restock_note(customer_name: str, product_name: str, brand: str = "") -> tuple:
    """Pure logic. (subject, body) of a restock note."""
    first = str(customer_name or "").split()[0] if str(customer_name or "").strip() else "there"
    subject = f"The {product_name} is back"
    body = (f"Hi {first},\n\nYou picked up a {product_name} from me before, so I wanted you to know it's back in "
            f"stock. If you'd like one, just reply and I'll set it aside.\n\nThanks,\n{brand}".rstrip())
    return subject, body


def restock_drafts(context, product_id: str) -> list:
    """Email drafts (core/email_drafts.py) to each past buyer of the product with an email. The drafts made."""
    products = getattr(context, "products", None)
    product = products.get_product(product_id) if products is not None else None
    if product is None:
        raise ValueError("That product isn't there anymore.")
    drafts = getattr(context, "email_drafts", None)
    if drafts is None:
        raise ValueError("Email drafts aren't available on this MIA.")
    brand = _brand_name(context)
    made = []
    for c in past_buyers(context, product):
        if not c.email:
            continue
        subject, body = restock_note(c.name, product.name, brand)
        made.append(drafts.create([c.email], subject, body))
    return made


# ---------------------------------------------------------------- the sign-up list


def add_signup(context, name: str = "", email: str = "", phone: str = "", consent_date: str = "",
               where: str = "") -> dict:
    """Someone who asked to hear from him: an email or a phone, the day they agreed (today when blank) and where.
    One already on the list (same email or phone) is updated, not doubled."""
    email, phone = str(email or "").strip().lower(), re.sub(r"[^\d+]", "", str(phone or ""))
    if not email and not phone:
        raise ValueError("A sign-up needs an email or a phone number.")
    if email and not _EMAIL.match(email):
        raise ValueError(f"{email} doesn't look like an email address.")
    record = {"name": str(name or "").strip(), "email": email, "phone": phone,
              "consent_date": (day(consent_date) or date.today()).isoformat(), "where": str(where or "").strip()}
    store = book(context)
    same = next((s for s in store.items("signups") if (email and s["email"] == email) or (phone and s["phone"] == phone)),
                None)
    if same is not None:
        return store.update("signups", same["id"], **{k: v for k, v in record.items() if v})
    return store.add("signups", record)


def signup_named(context, signup_id: str = "", who: str = "") -> dict:
    """A sign-up by id, else by name, email or phone; ValueError when it isn't there or several match."""
    store = book(context)
    if signup_id:
        found = store.get("signups", signup_id)
        if found is None:
            raise ValueError("That sign-up isn't on the list.")
        return found
    said = str(who or "").strip().lower()
    digits = re.sub(r"[^\d+]", "", said)
    hits = [s for s in store.items("signups") if said and (said in s["name"].lower() or said == s["email"]
                                                           or (digits and digits == s["phone"]))]
    if len(hits) != 1:
        raise ValueError("Who? Give their name, email or phone." if not hits else "More than one matches: which?")
    return hits[0]


def remove_signup(context, signup_id: str = "", who: str = "") -> dict:
    """Someone taken off the list (they asked to stop hearing from him)."""
    found = signup_named(context, signup_id, who)
    return book(context).remove("signups", found["id"])


# ---------------------------------------------------------------- the newsletter


def whats_new(context, today: date) -> list:
    """Product names added and builds finished in the last NEW_DAYS, each once."""
    since = today - timedelta(days=NEW_DAYS)
    names = []
    products = getattr(context, "products", None)
    for p in products.all_products() if products is not None else []:
        when = day(p.created_at)
        if when and since <= when <= today and p.name not in names:
            names.append(p.name)
    jobs = getattr(context, "jobs", None)
    for j in jobs.all_jobs() if jobs is not None else []:
        when = day(j.finished_at)
        if when and since <= when <= today and j.name not in names:
            names.append(j.name)
    return names


def newsletter_body(month: str, new: list, events: list, stories: list, brand: str = "") -> str:
    """Pure logic. The newsletter's text from its parts (a part with nothing in it is left out)."""
    parts = [f"Hello from the workshop! Here's {month}."]
    if new:
        parts.append("New this month:\n" + "\n".join(f"- {n}" for n in new[:10]))
    if events:
        parts.append(where_text(events, ""))
    for story in stories[:2]:
        parts.append(story)
    parts.append("Thanks for following along," + (f"\n{brand}" if brand else ""))
    parts.append("(You're getting this because you signed up at my booth. Reply \"stop\" and I'll take you off.)")
    return "\n\n".join(parts)


def _stories(context) -> list:
    """Story cards from wood lineage (core/wood_lineage.py), or [] when there are none."""
    try:
        from core.wood_lineage import newsletter_stories

        return newsletter_stories(context)
    except Exception:  # noqa: BLE001 - no lineage yet: no story
        log.debug("No wood stories for the newsletter")
        return []


def has_news(context, today: Optional[date] = None) -> bool:
    """Whether there's anything for a newsletter: something new, an event ahead, or a story."""
    today = today or date.today()
    return bool(whats_new(context, today) or upcoming(context, today) or _stories(context))


def newsletter_draft(context, today: Optional[date] = None):
    """This month's newsletter as an email draft for his Send (addressed to no one; the list goes in BCC). The
    draft."""
    today = today or date.today()
    drafts = getattr(context, "email_drafts", None)
    if drafts is None:
        raise ValueError("Email drafts aren't available on this MIA.")
    stories = _stories(context)
    month = f"{calendar.month_name[today.month]} {today.year}"
    new, events = whats_new(context, today), upcoming(context, today)
    if not (new or events or stories):
        raise ValueError("Nothing new, no events ahead and no stories yet: nothing to write about this month.")
    brand = _brand_name(context)
    return drafts.create([], f"{brand or 'Workshop'} news: {month}", newsletter_body(month, new, events, stories, brand))


def emails(context) -> list:
    """The sign-up list's email addresses (for BCC)."""
    return [s["email"] for s in book(context).items("signups") if s.get("email")]


# ---------------------------------------------------------------- reading


def say(context, words: str = "", today: Optional[date] = None) -> str:
    """"Where will we be this month?" (the post text), "how many are on my list?", else both."""
    today = today or date.today()
    said = str(words or "").lower()
    post = where_we_will_be(context, today)
    signups = book(context).items("signups")
    listing = (f"{len(signups)} on your sign-up list ({len(emails(context))} with an email)." if signups
               else "No one on your sign-up list yet.")
    if re.search(r"\b(list|sign.?ups?|newsletter)\b", said) and not re.search(r"\bwhere\b", said):
        return listing
    return (post or "No market days or accepted festivals in the coming month.") + ("\n\n" + listing if not said else "")


def offer(context, now: datetime) -> list:
    """The daily check: a product back in stock (none at the last look, some now) that past buyers ordered, once per
    restock: offers to draft notes to them. Remembers each product's stock for the next look."""
    from core.communication_gate import AMBIENT, Candidate

    products = getattr(context, "products", None)
    if products is None:
        return []
    out = []
    try:
        store = book(context)
        seen = dict(store.settings.get("stock_seen") or {})
        now_stock = {p.product_id: float(p.quantity_in_stock or 0) for p in products.all_products()}
        for p in products.all_products():
            before = seen.get(p.product_id)
            if before is not None and before <= 0 < now_stock[p.product_id]:
                buyers = [c for c in past_buyers(context, p) if c.email]
                if buyers:
                    out.append(Candidate(
                        topic="restock_regulars", title=f"{p.name} is back",
                        message=f"{p.name} is back in stock and {len(buyers)} past buyer"
                                f"{'s' if len(buyers) != 1 else ''} ordered it before. Draft them a note?",
                        urgency=AMBIENT, fingerprint=f"restock-{p.product_id}-{now.date().isoformat()}"))
        if now_stock != seen:
            store.set_settings(stock_seen=now_stock)
    except Exception:  # noqa: BLE001 - a store that can't be read never breaks the check
        log.exception("Marketing: restocks couldn't be read")
    return out
