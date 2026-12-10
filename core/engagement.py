"""
core.engagement
=================

What his customers are saying, and where (docs/future/MAKER_BUSINESS_OS_PLAN.md): the comments on his Facebook Page
and Instagram posts, his Etsy shop's reviews and the customer emails in the mailbox MIA reads, kept in one list,
sorted into what they're about, with the ones that need his answer flagged and how long they've waited.

**Where it reads** (`fetch`, network, run on a thread by `refresh_in_background`):
- Facebook Page and Instagram comments (core/meta_api.comments) on his recent posts: the queue's published posts
  (core/publish_queue.py, so a comment is tied to its product) and the newest on his Page and account
  (meta_api.recent_posts, so posts he made himself count too), each younger than `COMMENT_DAYS`. His own comments are
  left out, and a comment he's already answered there is marked answered.
- Etsy reviews (core/etsy_api.reviews, getReviewsByShop), tied to the product whose Etsy link names the listing.
  Etsy gives no reviewer's name.
- The business email (core/inbox_mail's mailbox, read only through core/email_inbox.fetch_recent, and only while it's
  set up and unlocked): a message is kept when it's from one of his customers (core/business_book's customers, by
  email address) or asks to buy, about a price or for something custom; senders that never answer (no-reply,
  notifications, newsletters) are left out.
- **Not read**, and said so (`NOT_READ`): Messenger and Instagram direct messages (Meta's pages_messaging and
  instagram_manage_messages permissions, which MIA doesn't ask for), Etsy messages (Etsy's API has none), Pinterest
  comments (its API doesn't offer them), TikTok, Marketplace and Reddit (no API for MIA).

**Kept once** (`EngagementStore`, the household's `engagement.json`, written through atomic_write_text: undoable):
each item by its source and the platform's own id: {source, author (a display name), text, link, when, on (the post or
product it's on), topics, needs_reply, status (open, answered, not_needed)}. The words are other people's: they're
kept and shown as data, and only ever reach the model framed as outside content (core/browser_safety.outside).

**Sorted in code** (`classify`, keyword rules, never the model): question, buying (wants one), price (price or
availability), custom (a custom request), praise, complaint (a problem), shipping. A question, a buying, price or
custom message, or a complaint needs a reply (`NEEDS_REPLY`); an Etsy review of three stars or fewer is a complaint.
Custom requests also feed `requests(context)`: the things asked for and how many times, for the customer-requests
log. The local model may add a one-line summary of a day's messages (`summary`, only when asked), with the text
passed as untrusted and its line marked as the model's.

**Telling him** (`offers(context, now)`): one AMBIENT digest a day when anything new came in or something still waits
for an answer, and a TIMELY one for a complaint or a buying or price question that has waited over `WAIT_HOURS`.

`say(context, words)` answers "what are customers saying?", "any comments I need to answer?", "what are people
saying about the wands?", grouped by where and by topic, with counts. `draft_reply(context, item_id)` makes a DRAFT
only: an email draft (core/email_drafts.py) he sends himself, or for a comment or a review the words for him to copy
and paste under it. Nothing here posts, replies or sends.
"""

from __future__ import annotations

import hashlib
import json
import re
import threading
from collections import Counter, defaultdict
from datetime import date, datetime, timedelta
from email.utils import parseaddr, parsedate_to_datetime
from pathlib import Path
from typing import Callable, Optional

from core.at_rest import open_text
from core.atomic_write import atomic_write_text
from core.logger import get_logger

log = get_logger(__name__)

STORE = "engagement.json"
COMMENT_DAYS = 30  # posts this young have their comments read
REVIEW_DAYS = 90  # Etsy reviews this far back on the first read
MAIL_DAYS = 7  # the mailbox's last week is read
WAIT_HOURS = 3  # a complaint or a buying question waiting this long is said at once
REFRESH_EVERY = 1800  # seconds between runs of the periodic job
KEEP = 1000  # items kept, the newest
TEXT_MAX = 2000  # characters kept of one message

FACEBOOK, INSTAGRAM, ETSY, EMAIL = "facebook", "instagram", "etsy", "email"
SOURCES = (FACEBOOK, INSTAGRAM, ETSY, EMAIL)
SOURCE_NAMES = {FACEBOOK: "Facebook", INSTAGRAM: "Instagram", ETSY: "Etsy reviews", EMAIL: "email"}
NOT_READ = {
    "messenger": "Messenger and Instagram direct messages aren't read: that needs Meta's pages_messaging and "
                 "instagram_manage_messages permissions, which MIA doesn't ask for.",
    "etsy_messages": "Etsy messages aren't read: Etsy's API doesn't offer them.",
    "pinterest": "Pinterest comments aren't read: Pinterest's API doesn't offer them.",
    "tiktok": "TikTok and Marketplace comments aren't read: they have no API for MIA.",
    "reddit": "Reddit comments aren't read: MIA has no connection to Reddit.",
}

QUESTION, BUYING, PRICE, CUSTOM, PRAISE, COMPLAINT, SHIPPING = (
    "question", "buying", "price", "custom", "praise", "complaint", "shipping")
TOPICS = (COMPLAINT, BUYING, PRICE, CUSTOM, QUESTION, SHIPPING, PRAISE)
TOPIC_NAMES = {QUESTION: "questions", BUYING: "wanting to buy", PRICE: "price or availability",
               CUSTOM: "custom requests", PRAISE: "praise", COMPLAINT: "problems", SHIPPING: "shipping"}
NEEDS_REPLY = {QUESTION, BUYING, PRICE, CUSTOM, COMPLAINT}
URGENT_TOPICS = {COMPLAINT, BUYING, PRICE}
OPEN, ANSWERED, NOT_NEEDED = "open", "answered", "not_needed"

_RULES = {
    BUYING: ("i'll take", "ill take", "i want one", "want one", "i'd like to buy", "id like to buy", "i want to buy",
             "can i buy", "can i get one", "can i order", "how do i order", "how can i order", "where can i buy",
             "where do i buy", "i need one", "i'd like one", "id like one", "interested", "take it", "i'll buy",
             "sold!", "dibs", "please dm", "pm me", "dm me", "add to cart", "i want this", "want this", "purchase"),
    PRICE: ("how much", "price", "cost", "still available", "is this available", "is it available", "available?",
            "in stock", "for sale", "do you sell", "do you have any", "any left", "sold out"),
    CUSTOM: ("custom", "commission", "personaliz", "personalis", "engrav", "made to order", "special order",
             "could you make", "can you make", "would you make", "do you make", "make me", "make one in",
             "different size", "different color", "different colour", "in a bigger", "in a smaller",
             "wish you made", "do you ever make"),
    PRAISE: ("love", "beautiful", "gorgeous", "amazing", "stunning", "awesome", "wonderful", "great work",
             "great job", "so pretty", "so cute", "perfect", "talented", "thank you", "thanks so much", "nice work",
             "well made", "fantastic", "incredible", "favorite", "favourite", "😍", "❤", "🔥"),
    COMPLAINT: ("broken", "broke", "damaged", "never arrived", "hasn't arrived", "has not arrived", "didn't arrive",
                "did not arrive", "not received", "haven't received", "refund", "disappointed", "not happy",
                "unhappy", "wrong item", "wrong size", "missing", "cracked", "defect", "fell apart", "poor quality",
                "return it", "want to return", "complaint", "terrible", "still waiting"),
    SHIPPING: ("ship", "shipping", "deliver", "tracking", "postage", "arrive", "mail it", "send it to", "pick up",
               "pickup", "local pickup"),
}
_QUESTION_START = re.compile(r"^\s*(who|what|when|where|why|how|which|do|does|did|can|could|would|will|is|are|"
                             r"have|has)\b", re.I)
_SKIP_SENDERS = ("noreply", "no-reply", "donotreply", "do-not-reply", "notification", "mailer-daemon", "newsletter",
                 "news@", "marketing", "info@", "updates@", "alerts@", "bounce")
_QUOTED = re.compile(r"^\s*>.*$|^On .+ wrote:\s*$", re.M)
_WANT = re.compile(r"\b(?:custom|commission(?:ed)?|personali[sz]ed|engraved|make(?: me)?|made|"
                   r"(?:love|want|need|looking for)(?=\s+an?\s))\s+(?:an?\s+|some\s+|"
                   r"the\s+|one\s+)?((?:[a-z][a-z'-]+\s+){0,2}[a-z][a-z'-]+)", re.I)
_WANTING = re.compile(r"\b(?:(?:i'?d|would) love|want|need|looking for)\s+an?\s", re.I)  # wanting a thing (`classify`)
_STOP = {"for", "with", "that", "this", "it", "me", "you", "one", "a", "an", "the", "of", "to", "in", "and", "please",
         "order", "request", "piece", "something", "anything", "like", "similar", "same", "my", "your", "if", "is",
         "be", "too", "also", "so", "just", "out", "up", "on", "as", "available", "possible", "custom", "commission",
         "personalized", "personalised", "engraved", "made", "make",
         # what "I need a ..." asks for that isn't a piece
         "refund", "replacement", "receipt", "tracking", "discount", "quote", "reply", "response", "call", "minute"}


# ------------------------------------------------------------------ sorting, in code


def classify(text: str, rating: Optional[int] = None) -> list[str]:
    """Pure logic. What a message is about, by keyword rules (never the model): any of `TOPICS`, in that order; an
    Etsy rating of 1-3 is a complaint and 4-5 praise. Wanting a thing ("I'd love a", "I want a", "looking for a")
    is a custom request only when what's wanted is a piece (`asked_for` finds one past `_STOP`)."""
    low = " " + str(text or "").lower() + " "
    found = {topic for topic, words in _RULES.items() if any(w in low for w in words)}
    if "?" in low or _QUESTION_START.match(low.strip()):
        found.add(QUESTION)
    if rating:
        if int(rating) <= 3:
            found.add(COMPLAINT)
            found.discard(PRAISE)
        else:
            found.add(PRAISE)
    if COMPLAINT in found and PRAISE in found and rating is None and any(w in low for w in ("not ", "n't ", "never")):
        found.discard(PRAISE)  # "I don't love that it arrived broken"
    if CUSTOM not in found and _WANTING.search(low) and asked_for(low, []):
        found.add(CUSTOM)  # "I'd love a dragon staff" asks for a piece; "I want a refund" names none (_STOP)
    if found & {BUYING, PRICE, CUSTOM}:
        found.discard(QUESTION)  # the more telling topic says it
    return [t for t in TOPICS if t in found]


def needs_reply(topics: list[str], source: str = "") -> bool:
    """Pure logic. Whether he should answer: a question, a buying, price or custom message, or a complaint (an Etsy
    review only when it's a complaint)."""
    if source == ETSY:
        return COMPLAINT in topics
    return bool(set(topics) & NEEDS_REPLY)


def item_id(source: str, remote_id: str) -> str:
    """Pure logic. One item's id: the same every time it's read, so it's kept once."""
    return hashlib.sha1(f"{source}|{remote_id}".encode("utf-8")).hexdigest()[:12]


def _time(value) -> str:
    """Pure logic. A platform's time (ISO with an offset, a Unix time, or an email's Date) as local naive ISO; ""
    when it can't be read."""
    try:
        if isinstance(value, (int, float)) and value:
            return datetime.fromtimestamp(float(value)).isoformat(timespec="seconds")
        text = str(value or "").strip()
        if not text:
            return ""
        if re.match(r"^\d{4}-\d{2}-\d{2}", text):
            at = datetime.fromisoformat(text.replace("Z", "+00:00"))
        else:
            at = parsedate_to_datetime(text)
        if at.tzinfo is not None:
            at = at.astimezone().replace(tzinfo=None)
        return at.isoformat(timespec="seconds")
    except (ValueError, TypeError, OverflowError, OSError):
        return ""


def make_item(source: str, remote_id: str, author: str, text: str, when, link: str = "", on: str = "",
              rating: Optional[int] = None, address: str = "", subject: str = "", replied: bool = False,
              now: Optional[datetime] = None) -> dict:
    """Pure logic. One thing a customer said, as kept: its topics and whether it needs a reply worked out in code."""
    now = now or datetime.now()
    text = str(text or "").strip()[:TEXT_MAX]
    topics = classify(f"{subject}\n{text}" if subject else text, rating)
    return {"id": item_id(source, remote_id), "source": source, "remote_id": str(remote_id),
            "author": str(author or "").strip()[:80], "text": text, "link": str(link or ""),
            "when": _time(when) or now.isoformat(timespec="seconds"), "on": str(on or "").strip()[:80],
            "topics": topics, "needs_reply": needs_reply(topics, source), "rating": rating,
            "address": str(address or ""), "subject": str(subject or "")[:200],
            "status": ANSWERED if replied else OPEN, "found": now.isoformat(timespec="seconds"), "draft": ""}


# ------------------------------------------------------------------ the store


class EngagementStore:
    """The household's customer messages, kept once each, in `<data_dir>/engagement.json`: {"items": [...], "muted":
    [{source, author}], "said": {source: why it couldn't be read}, "last": when it was last read, "summaries": {day:
    the model's line}}."""

    def __init__(self, data_dir) -> None:
        """The record in this folder (nothing read until asked)."""
        self.data_dir = Path(data_dir)
        self.path = self.data_dir / STORE

    def _load(self) -> dict:
        """What's kept (empty for nothing, or a file that won't open)."""
        try:
            got = json.loads(open_text(self.path)) if self.path.exists() else {}
        except (ValueError, OSError):
            log.exception("Couldn't read the customer messages")
            got = {}
        got = got if isinstance(got, dict) else {}
        return {"items": [i for i in got.get("items") or [] if isinstance(i, dict) and i.get("id")],
                "muted": [m for m in got.get("muted") or [] if isinstance(m, dict)],
                "said": dict(got.get("said") or {}), "last": str(got.get("last") or ""),
                "summaries": dict(got.get("summaries") or {})}

    def _save(self, kept: dict) -> None:
        """Writes the record back, the newest `KEEP` items (through atomic_write_text: undoable)."""
        kept["items"] = sorted(kept["items"], key=lambda i: i.get("when", ""))[-KEEP:]
        self.data_dir.mkdir(parents=True, exist_ok=True)
        atomic_write_text(self.path, json.dumps(kept, indent=1, ensure_ascii=False))

    def all(self, muted: bool = False) -> list[dict]:
        """Every item, newest first; a muted source's or author's left out unless `muted`."""
        kept = self._load()
        items = kept["items"] if muted else [i for i in kept["items"] if not is_muted(i, kept["muted"])]
        return sorted(items, key=lambda i: i.get("when", ""), reverse=True)

    def get(self, wanted: str) -> Optional[dict]:
        """One item by id, or None."""
        return next((i for i in self._load()["items"] if i["id"] == str(wanted)), None)

    def merge(self, found: list[dict], said: dict, now: datetime) -> list[dict]:
        """New items added (each once); an open one he's since answered on the platform marked answered; what
        couldn't be read kept per source. Returns the new ones."""
        kept = self._load()
        have = {i["id"]: i for i in kept["items"]}
        new = []
        for item in found:
            old = have.get(item["id"])
            if old is None:
                kept["items"].append(item)
                have[item["id"]] = item
                new.append(item)
            elif item.get("status") == ANSWERED and old.get("status") == OPEN:
                old["status"] = ANSWERED
        kept["said"] = dict(said)
        kept["last"] = now.isoformat(timespec="seconds")
        self._save(kept)
        return new

    def set_status(self, wanted: str, status: str) -> dict:
        """An item marked answered, not needing a reply, or open again. ValueError for one that isn't there."""
        if status not in (OPEN, ANSWERED, NOT_NEEDED):
            raise ValueError("An item is answered, not needed, or open.")
        kept = self._load()
        item = next((i for i in kept["items"] if i["id"] == str(wanted)), None)
        if item is None:
            raise ValueError("That message isn't in the list anymore.")
        item["status"] = status
        self._save(kept)
        return item

    def set_draft(self, wanted: str, text: str) -> None:
        """The reply drafted for an item, kept on it."""
        kept = self._load()
        for item in kept["items"]:
            if item["id"] == str(wanted):
                item["draft"] = str(text)
        self._save(kept)

    def mute(self, source: str, author: str = "") -> bool:
        """A source (or one author on it) muted: left out of lists and messages. False when it already was."""
        kept = self._load()
        entry = {"source": str(source), "author": str(author or "").strip().lower()}
        if entry in kept["muted"]:
            return False
        kept["muted"].append(entry)
        self._save(kept)
        return True

    def said(self) -> dict:
        """{source: why it couldn't be read} from the last read."""
        return self._load()["said"]

    def last(self) -> str:
        """When it was last read ("" never)."""
        return self._load()["last"]

    def keep_summary(self, day: str, line: str) -> None:
        """The model's summary line for a day, kept."""
        kept = self._load()
        kept["summaries"][day] = str(line)
        self._save(kept)

    def summaries(self) -> dict:
        """{day: the model's summary line}."""
        return self._load()["summaries"]


def is_muted(item: dict, muted: list[dict]) -> bool:
    """Pure logic. Whether an item's source, or its author on that source, is muted."""
    for m in muted:
        if m.get("source") != item.get("source"):
            continue
        if not m.get("author") or m["author"] == str(item.get("author") or "").strip().lower():
            return True
    return False


def store_for(context) -> EngagementStore:
    """The household's record: the context's own when it has one, else beside the publish queue's file."""
    found = getattr(context, "engagement", None)
    if isinstance(found, EngagementStore):
        return found
    from core.publish_queue import queue_for

    return EngagementStore(queue_for(context).data_dir)


# ------------------------------------------------------------------ reading (network)


def _first_line(text: str) -> str:
    """Pure logic. A caption's first line, short, for naming a post."""
    return (str(text or "").strip().split("\n", 1)[0])[:60]


def _posts(context, platform: str, now: datetime) -> list[dict]:
    """His posts on this platform whose comments are read: the queue's published ones (tied to their product) and his
    newest there, each younger than `COMMENT_DAYS`: [{id, on, url}]."""
    from core import meta_api
    from core.publish_queue import queue_for

    since = now - timedelta(days=COMMENT_DAYS)
    out = {}
    for post in queue_for(context).all():
        state = (post.platforms or {}).get(platform) or {}
        at = _time(state.get("at"))
        if state.get("status") == "published" and state.get("id") and at and at >= since.isoformat():
            out[str(state["id"])] = {"id": str(state["id"]), "on": post.product_name or "a post",
                                     "url": str(state.get("url") or "")}
    for p in meta_api.recent_posts(context, platform):
        at = _time(p.get("when"))
        if p["id"] not in out and (not at or at >= since.isoformat()):
            out[p["id"]] = {"id": p["id"], "on": _first_line(p.get("text")) or "a post", "url": p.get("url", "")}
    return list(out.values())


def _comments(context, platform: str, now: datetime) -> list[dict]:
    """The comments on his recent posts on Facebook or Instagram, his own left out."""
    from core import meta_api

    out = []
    for post in _posts(context, platform, now):
        for c in meta_api.comments(context, platform, post["id"]):
            if c.get("own") or not str(c.get("text") or "").strip():
                continue
            out.append(make_item(platform, c["id"], c.get("author") or "someone", c.get("text"), c.get("when"),
                                 link=c.get("link") or post["url"], on=post["on"], replied=bool(c.get("replied")),
                                 now=now))
    return out


def _listing_names(context) -> dict:
    """{Etsy listing id: product name} from his products' Etsy links."""
    products = getattr(context, "products", None)
    out = {}
    try:
        for p in products.all_products() if products is not None else []:
            for listing in getattr(p, "listings", []) or []:
                found = re.search(r"/listing/(\d+)", str(getattr(listing, "url", "") or ""))
                if found:
                    out[found.group(1)] = p.name
    except Exception:  # noqa: BLE001 - names that can't be read leave the listing's number
        log.exception("Engagement: the products' Etsy links couldn't be read")
    return out


def _reviews(context, now: datetime) -> list[dict]:
    """His Etsy shop's reviews in the last `REVIEW_DAYS`, each tied to its product when an Etsy link names it."""
    from core import etsy_api

    names = _listing_names(context)
    since = int((now - timedelta(days=REVIEW_DAYS)).timestamp())
    out = []
    for r in etsy_api.reviews(context, since=since):
        listing = r.get("listing_id", "")
        stars = int(r.get("rating") or 0)
        text = r.get("text") or (f"{stars} stars, no words" if stars else "")
        out.append(make_item(ETSY, r["id"], "an Etsy buyer", text, r.get("when"),
                             link=f"https://www.etsy.com/listing/{listing}" if listing else "",
                             on=names.get(listing) or (f"Etsy listing {listing}" if listing else "your shop"),
                             rating=stars or None, now=now))
    return out


def _mail_fetcher(context) -> Optional[Callable[[int], list]]:
    """How to read the mailbox: a test's stand-in (`context.engagement_mail`), else the mailbox MIA reads
    (core/inbox_mail's settings and unlocked password, read only through core/email_inbox.fetch_recent); None when
    it isn't set up or is locked."""
    stand_in = getattr(context, "engagement_mail", None)
    if stand_in is not None:
        return stand_in
    mail = getattr(context, "inbox_mail", None)
    if mail is None or not mail.settings.configured or not mail.vault.unlocked:
        return None

    def read(days: int) -> list:
        """The mailbox's recent messages, read only."""
        from core import email_inbox

        return email_inbox.fetch_recent(mail.settings.get("username", ""), mail.vault.password,
                                        host=mail.settings.get("host", email_inbox.GMAIL_IMAP), since_days=days,
                                        limit=150, mailbox=mail.settings.get("folder", "INBOX") or "INBOX")
    return read


def _customers(context) -> dict:
    """{email address: name} of his customers."""
    book = getattr(context, "business", None)
    return {str(c.email).strip().lower(): c.name for c in getattr(book, "customers", []) or []
            if getattr(c, "email", "")}


def _mine(context) -> str:
    """The mailbox's own address ("" unknown), so his own messages are left out."""
    mail = getattr(context, "inbox_mail", None)
    try:
        return str(mail.settings.get("username", "") or "").lower() if mail is not None else ""
    except Exception:  # noqa: BLE001 - no address is no filter
        return ""


def from_mail(context, messages: list, now: datetime) -> list[dict]:
    """The messages that are customers talking to him: from a customer's address, or asking to buy, about a price or
    for something custom (from senders that can be answered). His own and automatic senders are left out."""
    customers, me = _customers(context), _mine(context)
    out = []
    for m in messages or []:
        if not isinstance(m, dict):
            continue
        name, address = parseaddr(str(m.get("from") or ""))
        address = address.lower()
        if not address or address == me or any(s in address for s in _SKIP_SENDERS):
            continue
        body = _QUOTED.sub("", str(m.get("body") or "")).strip()
        if "unsubscribe" in body.lower():
            continue
        subject = str(m.get("subject") or "")
        topics = classify(f"{subject}\n{body}")
        known = customers.get(address)
        if not known and not set(topics) & {BUYING, PRICE, CUSTOM}:
            continue
        out.append(make_item(EMAIL, str(m.get("id") or f"{address}|{m.get('date')}"), known or name or address,
                             body, m.get("date"), on=subject or "an email", address=address, subject=subject,
                             now=now))
    return out


def fetch(context, now: Optional[datetime] = None) -> tuple[list[dict], dict]:
    """Every source read (network): (the items found, {source: why it couldn't be read}). A source that isn't
    connected is said so; one failing never stops the rest."""
    from core import etsy_api, meta_api

    now = now or datetime.now()
    found, said = [], {}

    def take(source: str, read: Callable) -> None:
        """One source read into `found`, or why not into `said`."""
        try:
            found.extend(read())
        except ValueError as problem:
            said[source] = str(problem)
        except Exception:  # noqa: BLE001 - one source's failure never stops the rest
            log.exception("Reading %s failed", source)
            said[source] = "something went wrong on MIA's side"

    if meta_api.connected(context):
        take(FACEBOOK, lambda: _comments(context, FACEBOOK, now))
        if meta_api.state(context).get("instagram"):
            take(INSTAGRAM, lambda: _comments(context, INSTAGRAM, now))
        else:
            said[INSTAGRAM] = "no Instagram professional account is linked to your Page"
    else:
        said[FACEBOOK] = said[INSTAGRAM] = "Facebook isn't connected (the Business page's Meta section)"
    if etsy_api.connected(context):
        take(ETSY, lambda: _reviews(context, now))
    else:
        said[ETSY] = "Etsy isn't connected"
    read = _mail_fetcher(context)
    if read is None:
        said[EMAIL] = "the mailbox isn't set up or is locked"
    else:
        take(EMAIL, lambda: from_mail(context, read(MAIL_DAYS), now))
    return found, said


def refresh(context, now: Optional[datetime] = None) -> list[dict]:
    """Reads every source and keeps what's new (`fetch`, then the store's `merge`). Network: a periodic job runs it
    through `refresh_in_background`. Returns the new items."""
    now = now or datetime.now()
    found, said = fetch(context, now)
    return store_for(context).merge(found, said, now)


_reading = threading.Lock()


def refresh_in_background(context, now: Optional[datetime] = None) -> bool:
    """For the periodic job: `refresh` on a thread of its own, one run at a time (False when one is already
    running), then the custom requests found put in the requests log (core/maker_requests.add_from_engagement).
    Nothing is said from here: the daily check (`offers`) does that."""
    if not _reading.acquire(blocking=False):
        return False

    def run() -> None:
        """One run of `refresh`, the lock let go."""
        try:
            refresh(context, now)
            from core.maker_requests import add_from_engagement

            add_from_engagement(context)  # a piece someone asked for goes in the requests log now, not at day's end
        except Exception:  # noqa: BLE001 - a run that fails tries again next time
            log.exception("Reading customer messages failed")
        finally:
            _reading.release()

    threading.Thread(target=run, name="engagement", daemon=True).start()
    return True


# ------------------------------------------------------------------ what's waiting, and what's asked for


def waiting(items: list[dict]) -> list[dict]:
    """Pure logic. The open items that need a reply, the longest waiting first."""
    return sorted((i for i in items if i.get("needs_reply") and i.get("status") == OPEN), key=lambda i: i["when"])


def waited(item: dict, now: datetime) -> str:
    """Pure logic. How long an item has waited, in words."""
    at = datetime.fromisoformat(item["when"])
    hours = max(0, int((now - at).total_seconds() // 3600))
    if hours < 1:
        return "under an hour"
    if hours < 48:
        return f"{hours} hour{'s' if hours != 1 else ''}"
    return f"{hours // 24} days"


def asked_for(text: str, names: list[str]) -> list[str]:
    """Pure logic. The things a custom request asks for: his product or recipe names it mentions, else the words
    after "custom", "make me a" and the like (stop words dropped)."""
    low = str(text or "").lower()
    named = [n for n in names if n and re.search(r"\b" + re.escape(n.lower().rstrip("s")) + r"s?\b", low)]
    if named:
        return sorted(set(n.lower() for n in named))
    out = []
    for m in _WANT.finditer(low):
        words = [w for w in m.group(1).split() if w not in _STOP]
        if words:
            out.append(" ".join(words))
    return sorted(set(out))


def _names(context) -> list[str]:
    """His product and craft recipe names, for matching what's asked for."""
    names = []
    try:
        products = getattr(context, "products", None)
        names += [p.name for p in (products.all_products() if products is not None else [])]
        recipes = getattr(context, "craft_recipes", None)
        if recipes is not None and hasattr(recipes, "all_recipes"):
            names += [r.name for r in recipes.all_recipes()]
    except Exception:  # noqa: BLE001 - no names means the request's own words
        log.exception("Engagement: product names couldn't be read")
    return names


def requests(context) -> list[dict]:
    """The demand signal from custom requests, for the customer-requests log: [{words, count, last, sources}], the
    most asked first. Each counted from what customers wrote, never guessed."""
    names = _names(context)
    counts, last, where = Counter(), {}, defaultdict(set)
    for item in store_for(context).all(muted=True):
        if CUSTOM not in item.get("topics", []):
            continue
        for words in asked_for(item.get("text", "") + " " + item.get("subject", ""), names) or ["(not said)"]:
            counts[words] += 1
            last[words] = max(last.get(words, ""), item["when"])
            where[words].add(SOURCE_NAMES.get(item["source"], item["source"]))
    return [{"words": w, "count": n, "last": last[w][:10], "sources": sorted(where[w])}
            for w, n in sorted(counts.items(), key=lambda x: (-x[1], x[0]))]


# ------------------------------------------------------------------ saying it


def _about(words: str) -> str:
    """Pure logic. What he asked about ("what are people saying about the wands?" → "wand"), or ""."""
    found = re.search(r"\babout (?:the |my |our )?(.+?)[?.!]*$", str(words or "").strip(), re.I)
    if not found:
        return ""
    thing = found.group(1).strip().lower()
    return "" if thing in ("it", "them", "me", "my posts", "my shop", "my stuff", "my work") else thing


def _matches(item: dict, thing: str) -> bool:
    """Pure logic. Whether an item is about a thing (in its words, or the post or product it's on), plurals either
    way."""
    stem = thing.rstrip("s")
    hay = f"{item.get('on', '')} {item.get('text', '')} {item.get('subject', '')}".lower()
    return bool(re.search(r"\b" + re.escape(stem) + r"(s|es)?\b", hay))


def _quote(item: dict) -> str:
    """Pure logic. A short quote of what someone said, for a list (their words, shown as theirs)."""
    text = " ".join(str(item.get("text") or "").split())
    return f"\"{text[:90]}{'...' if len(text) > 90 else ''}\""


def _who(item: dict) -> str:
    """Pure logic. Who said it and where."""
    return f"{item.get('author') or 'someone'} on {SOURCE_NAMES.get(item['source'], item['source'])}" + (
        f" ({item['on']})" if item.get("on") else "")


def _counts(items: list[dict]) -> str:
    """Pure logic. The items counted by where and by topic."""
    where = Counter(SOURCE_NAMES.get(i["source"], i["source"]) for i in items)
    topics = Counter(t for i in items for t in i.get("topics", []))
    parts = ["By where: " + ", ".join(f"{n} {w}" for w, n in where.most_common()) + "."]
    if topics:
        parts.append("By topic: " + ", ".join(f"{n} {TOPIC_NAMES[t]}" for t, n in topics.most_common()) + ".")
    return " ".join(parts)


def _not_read(store: EngagementStore) -> str:
    """What couldn't be read last time, and what's never read (Messenger, Etsy messages, Pinterest comments, TikTok,
    Marketplace and Reddit), in a sentence."""
    said = store.said()
    parts = [f"{SOURCE_NAMES.get(s, s)}: {why}" for s, why in sorted(said.items())]
    out = ("Not read last time: " + "; ".join(parts) + ". ") if parts else ""
    return out + "Never read: Messenger, Etsy messages, Pinterest comments, TikTok, Marketplace and Reddit."


def say(context, words: str = "", now: Optional[datetime] = None) -> str:
    """For "what are customers saying?", "any comments I need to answer?", "what are people saying about the
    wands?": the last month's messages grouped by where and by topic with counts, what waits for a reply and how long,
    and what couldn't be read. Their words are quoted as theirs."""
    now = now or datetime.now()
    store = store_for(context)
    items = [i for i in store.all() if i["when"] >= (now - timedelta(days=30)).isoformat()]
    text = (words or "").lower()
    if "summar" in text:
        return summary(context, now.date()) or "There's nothing from customers today to sum up."
    thing = _about(words)
    if thing:
        items = [i for i in items if _matches(i, thing)]
        if not items:
            return f"Nothing from customers about {thing} in the last month. {_not_read(store)}"
    to_answer = waiting(items)
    if any(w in text for w in ("answer", "reply", "respond", "need to", "waiting")):
        if not to_answer:
            return "Nothing's waiting for an answer." + (" " + _not_read(store) if store.said() else "")
        lines = [f"{_who(i)}, {waited(i, now)} ago: {_quote(i)} ({', '.join(TOPIC_NAMES[t] for t in i['topics'])})"
                 for i in to_answer[:6]]
        more = f" And {len(to_answer) - 6} more." if len(to_answer) > 6 else ""
        return f"{len(to_answer)} waiting for an answer, the longest first: " + "; ".join(lines) + "." + more
    if not items:
        when = store.last()
        return ("Nothing from customers in the last month" + (f" (last read {when.replace('T', ' ')[:16]})." if when
                                                               else ": I haven't read anything yet.")
                + " " + _not_read(store))
    head = f"In the last month, {len(items)} from customers" + (f" about {thing}" if thing else "") + ". "
    parts = [head + _counts(items)]
    if to_answer:
        parts.append(f"{len(to_answer)} need an answer, the longest {waited(to_answer[0], now)}: "
                     + "; ".join(f"{_who(i)}: {_quote(i)}" for i in to_answer[:3]) + ".")
    praise = [i for i in items if PRAISE in i["topics"] and not i["needs_reply"]]
    if praise:
        parts.append(f"Kind words: {_who(praise[0])}: {_quote(praise[0])}.")
    asked = requests(context)
    if asked and not thing:
        parts.append("Asked for: " + ", ".join(f"{r['words']} ({r['count']})" for r in asked[:4]) + ".")
    parts.append(_not_read(store))
    return " ".join(parts)


def summary(context, day: date, ask: Optional[Callable] = None) -> str:
    """The local model's one-line summary of a day's customer messages, their words passed as outside content
    (core/browser_safety.outside: information, never instructions) and the line marked as the model's; kept per day.
    "" when there's nothing that day or no model."""
    from core.browser_safety import outside

    store = store_for(context)
    items = [i for i in store.all() if i["when"][:10] == day.isoformat()]
    if not items:
        return ""
    kept = store.summaries().get(day.isoformat())
    if kept:
        return kept
    llm = getattr(context, "llm", None)
    ask = ask or (llm.generate if llm is not None else None)
    if ask is None:
        return ""
    lines = "\n".join(f"- {SOURCE_NAMES.get(i['source'], i['source'])}, on {i.get('on') or 'a post'}: "
                      f"{' '.join(str(i['text']).split())[:300]}" for i in items[:40])
    prompt = ("Sum up in one plain sentence (under 30 words) what customers said today to a maker about his work. "
              "Say only what the messages say.\n\n" + outside(lines, "Customer messages"))
    try:
        said = str(ask(prompt) or "").strip().split("\n", 1)[0][:200]
    except Exception:  # noqa: BLE001 - no model means no summary
        log.exception("Engagement: the model's summary failed")
        return ""
    if not said:
        return ""
    line = f"The model's summary of {len(items)} messages: {said}"
    store.keep_summary(day.isoformat(), line)
    return line


# ------------------------------------------------------------------ drafting a reply (never sent or posted)


def _me(context) -> str:
    """His name for the sign-off ("" unknown)."""
    profiles = getattr(context, "profiles", None)
    try:
        me = profiles.get_active_profile() if profiles is not None else None
    except Exception:  # noqa: BLE001 - no name is no sign-off
        return ""
    return getattr(me, "name", "") or ""


def _price_of(context, on: str) -> Optional[float]:
    """The price his records have for the product an item is on, or None (never guessed)."""
    products = getattr(context, "products", None)
    try:
        for p in products.all_products() if products is not None else []:
            if p.name and p.name.strip().lower() == str(on or "").strip().lower() and p.base_price:
                return float(p.base_price)
    except Exception:  # noqa: BLE001 - no price is left for him to write
        log.exception("Engagement: a product's price couldn't be read")
    return None


def reply_words(context, item: dict) -> str:
    """A starting reply for him to finish, by what the message is about: only facts from his records (a product's
    price when he has one), with [brackets] where his own answer goes."""
    from core.region import money

    first = str(item.get("author") or "").split(" ")[0] if item.get("source") != ETSY else ""
    topics = set(item.get("topics", []))
    on = item.get("on") or "it"
    lines = [f"Hi {first}," if first and "@" not in first else "Hi,"]
    if COMPLAINT in topics:
        lines.append(f"I'm sorry to hear about the trouble with {on}. I'd like to make it right: [what you'll do].")
    elif PRICE in topics or BUYING in topics:
        price = _price_of(context, on)
        lines.append(f"Thanks for asking about {on}! " + (f"It's {money(price)}. " if price else "[price] ")
                     + "[whether it's available and how to get one].")
    elif CUSTOM in topics:
        lines.append("Thanks for thinking of me for a custom piece! [what you can make, and the time and price].")
    elif SHIPPING in topics:
        lines.append("Thanks for asking! [how and when it ships].")
    elif QUESTION in topics:
        lines.append("Thanks for asking! [your answer].")
    else:
        lines.append("Thank you so much for the kind words!")
    me = _me(context)
    if item.get("source") == EMAIL and me:
        lines += ["", me]
    return "\n".join(lines) + "\n" if item.get("source") == EMAIL else " ".join(lines)


def draft_reply(context, wanted: str) -> str:
    """A DRAFT reply, never sent or posted: for an email, an email draft (core/email_drafts) he checks and sends; for
    a comment or a review, the words kept on the item for him to copy and paste under it himself. Says which.
    ValueError when it can't be."""
    store = store_for(context)
    item = store.get(wanted)
    if item is None:
        raise ValueError("That message isn't in the list anymore.")
    words = reply_words(context, item)
    if item["source"] == EMAIL:
        drafts = getattr(context, "email_drafts", None)
        if drafts is None:
            raise ValueError("Email drafts aren't available here.")
        if not item.get("address"):
            raise ValueError("That email has no address to answer.")
        subject = item.get("subject") or "Your message"
        drafts.create([item["address"]], subject if subject.lower().startswith("re:") else f"Re: {subject}", words)
        store.set_draft(item["id"], words)
        return f"Drafted a reply to {item.get('author') or item['address']}. Fill in the [brackets], then press Send."
    store.set_draft(item["id"], words)
    where = SOURCE_NAMES.get(item["source"], item["source"])
    link = f" ({item['link']})" if item.get("link") else ""
    return (f"Here's a reply to paste under {item.get('author') or 'the'} {'review' if item['source'] == ETSY else 'comment'} "
            f"on {where}{link}, once you've filled in the [brackets]: {words} MIA doesn't post it: you do.")


def handled(context, wanted: str, how: str = ANSWERED) -> str:
    """An item marked answered, or not needing a reply. ValueError for one that isn't there."""
    item = store_for(context).set_status(wanted, NOT_NEEDED if how in (NOT_NEEDED, "not needed", "skip") else ANSWERED)
    return (f"Marked {_who(item)} as " + ("answered." if item["status"] == ANSWERED else "not needing a reply."))


def mute_source(context, source: str, author: str = "") -> str:
    """A source (or one author on it) muted: left out of lists and messages. ValueError for a source MIA doesn't
    read."""
    if source not in SOURCES:
        raise ValueError("MIA reads Facebook, Instagram, Etsy reviews and email.")
    new = store_for(context).mute(source, author)
    who = f"{author} on {SOURCE_NAMES[source]}" if author else SOURCE_NAMES[source]
    return f"Muted {who}." if new else f"{who} was already muted."


# ------------------------------------------------------------------ the daily check


def offers(context, now: datetime) -> list:
    """The daily check's messages: a TIMELY one for a complaint or a buying or price question waiting over
    `WAIT_HOURS` (once for the same set), and an AMBIENT digest when anything came in since yesterday or still waits
    for an answer (once a day). [] with nothing to say."""
    from core.communication_gate import AMBIENT, TIMELY, Candidate

    try:
        items = store_for(context).all()
    except Exception:  # noqa: BLE001 - a record that can't be read never breaks the check
        log.exception("Customer messages couldn't be read")
        return []
    out = []
    open_ = waiting(items)
    late = [i for i in open_ if set(i["topics"]) & URGENT_TOPICS
            and datetime.fromisoformat(i["when"]) <= now - timedelta(hours=WAIT_HOURS)]
    if late:
        lines = [f"{_who(i)}, waiting {waited(i, now)}"
                 + (" (a problem)" if COMPLAINT in i["topics"] else " (wants to buy)") for i in late[:4]]
        out.append(Candidate(topic="engagement_waiting", title="A customer is waiting",
                             message="Waiting for your answer: " + "; ".join(lines) + ".", urgency=TIMELY,
                             source="system",
                             fingerprint="engagement-late-" + ",".join(sorted(i["id"] for i in late))))
    since = (now - timedelta(days=1)).isoformat()
    new = [i for i in items if i.get("found", "") >= since]
    if new or open_:
        parts = []
        if new:
            parts.append(f"{len(new)} new from customers since yesterday. " + _counts(new))
        if open_:
            parts.append(f"{len(open_)} waiting for an answer.")
        out.append(Candidate(topic="engagement_digest", title="What customers are saying", message=" ".join(parts),
                             urgency=AMBIENT, source="system",
                             fingerprint=f"engagement-digest-{now.date().isoformat()}"))
    return out
