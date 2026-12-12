"""
core.event_intake
===================

"We're going to this" with an event page shared from his phone (often Facebook), turned into one plan he approves
(the owner's shop, 2026-12-09): the day on the calendar, and when he's selling there, the market day, the event's
vendor checklist to verify, and a modest mission to get ready.

**Reading the page** (`read_event`): fetched with core/connectors.fetch_link (public https only, no redirects, size
and time capped), then parsed in code first (`parse_event_html`): a JSON-LD Event (name, startDate, endDate,
location), then OpenGraph and event meta tags (og:title, event:start_time, itemprop startDate...), then the page's
<title>. Only when code finds no name or no date is the local model asked, as a last resort, with the page text
framed by the browser's `untrusted()` (information, never instructions), and its answer checked in code (real dates,
within a sensible window). Facebook pages often need a login and give nothing usable: MIA says so and asks him for
the name, the date and the place, and his next words fill them in (`follow_up`, `details_from_words`), the link
remembered for the turn after (in memory only, per person; nothing is stored).

**The epistemic contract** (DEC-0173): each fact carries how it was got (`how`: "page" for structured data on the
page, "model" for the model's reading of it, "said" for his own words, "worked out" for a year filled in), and the
reply says it: anything not his own words is "from the page, check it".

**The plan** (`plan_for`, applied by the approved action `event.going` in core/intake_actions.py):

- a calendar event for each day of it (at most a week), its notes saying where the details came from;
- when he's selling (his words say sell, vend, booth, table...; "we're just going" is attending only): the vendor
  checklist from core/obligations STARTERS `event_vendor`, made for this event, *to verify* and never verified; a
  mission to get ready (apply as a vendor, make stock, pack); and the market day (core/business_book.start_market):
  opened now only when the event is today, since an open market day takes every sale until it's closed; for a later
  day the calendar note says to open it there.

`say(context, link, words)` is the whole thing for an assistant tool.
"""

from __future__ import annotations

import html as html_lib
import json
import re
from dataclasses import asdict, dataclass, field
from datetime import date, datetime, timedelta
from typing import Callable, Optional

from core.logger import get_logger

log = get_logger(__name__)

MAX_DAYS = 7  # an event's days on the calendar, at most
CHECK_IT = "from the page, check it"
ASK_DETAILS = ("Tell me its name, the date and where it is (like \"the Fall Craft Fair, October 12 at the "
               "fairgrounds\"), and I'll set it up.")
MODEL_PROMPT = """Below is the text of an event's web page. Find the event's name, its first and last day, its start
time and where it is. Answer with JSON only: {{"name": "...", "start_date": "YYYY-MM-DD", "end_date": "YYYY-MM-DD",
"time": "HH:MM", "place": "..."}}. Use null for anything the page doesn't say. Never guess a date. Today is {today}.

{page}"""

_SELLING = re.compile(r"\b(sell|selling|sold|vend|vending|vendor|booth|stall|our table|a table|set(?:ting)? up|"
                      r"craft show table)\b", re.IGNORECASE)
_JUST_GOING = re.compile(r"\b(just (?:going|attending|visiting|looking)|not selling|only going|as visitors?)\b",
                         re.IGNORECASE)
_LOGIN_WALL = re.compile(r"(log in|log into|sign up for|you must log in|login_form|content isn't available|"
                         r"this content isn't available)", re.IGNORECASE)
_GENERIC_TITLES = {"facebook", "log in or sign up", "log into facebook", "facebook - log in or sign up", "events",
                   "eventbrite", "instagram", "page not found", "error"}


@dataclass
class EventFacts:
    """What's known about an event: its name, first and last day (YYYY-MM-DD), start time (HH:MM), place, the link,
    and for each fact how it was got ({fact: "page" | "model" | "said" | "worked out"})."""
    name: str = ""
    start: str = ""
    end: str = ""
    time: str = ""
    place: str = ""
    url: str = ""
    how: dict = field(default_factory=dict)

    def usable(self) -> bool:
        """Whether there's enough to plan with: a name and a first day."""
        return bool(self.name and self.start)

    def missing(self) -> list[str]:
        """The facts still needed to plan, in words that follow "I couldn't find" ("the event's name", "its date")."""
        return [word for word, have in (("the event's name", self.name), ("its date", self.start)) if not have]


# ------------------------------------------------------------------ dates and times (pure)


def iso_day(value) -> str:
    """Pure logic. The day of an ISO date or date-time ("2027-03-14T10:00:00-05:00"), as YYYY-MM-DD; "" when none."""
    found = re.match(r"^\s*(\d{4})-(\d{2})-(\d{2})", str(value or ""))
    if not found:
        return ""
    try:
        return date(int(found.group(1)), int(found.group(2)), int(found.group(3))).isoformat()
    except ValueError:
        return ""


def iso_time(value) -> str:
    """Pure logic. The clock time of an ISO date-time as HH:MM ("" for a date alone or midnight, an all-day event)."""
    found = re.match(r"^\s*\d{4}-\d{2}-\d{2}[T ](\d{2}):(\d{2})", str(value or ""))
    if not found or not (0 <= int(found.group(1)) < 24 and 0 <= int(found.group(2)) < 60):
        return ""
    clock = f"{found.group(1)}:{found.group(2)}"
    return "" if clock == "00:00" else clock


_MONTHS = {m: i for i, m in enumerate(("jan", "feb", "mar", "apr", "may", "jun", "jul", "aug", "sep", "oct", "nov",
                                       "dec"), 1)}
_MONTH_WORD = (r"(jan(?:uary)?|feb(?:ruary)?|mar(?:ch)?|apr(?:il)?|may|june?|july?|aug(?:ust)?|sep(?:t(?:ember)?)?|"
               r"oct(?:ober)?|nov(?:ember)?|dec(?:ember)?)")
_MONTH_DAY = re.compile(_MONTH_WORD + r"\.?\s+(\d{1,2})(?:st|nd|rd|th)?(?:\s*(?:-|–|to|through|and)\s*(?:"
                        + _MONTH_WORD + r"\.?\s+)?(\d{1,2})(?:st|nd|rd|th)?)?(?:,?\s+(\d{4}))?", re.IGNORECASE)
_DAY_MONTH = re.compile(r"\b(\d{1,2})(?:st|nd|rd|th)?\s+(?:of\s+)?" + _MONTH_WORD + r"\b(?:,?\s+(\d{4}))?",
                        re.IGNORECASE)
_NUMERIC = re.compile(r"\b(\d{1,2})/(\d{1,2})(?:/(\d{2,4}))?\b")
_WEEKDAYS = ("monday", "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday")
_WEEKDAY = re.compile(r"\b(this|next|on)?\s*(" + "|".join(_WEEKDAYS) + r")\b", re.IGNORECASE)
_ON_THE_DAY = re.compile(r"\bon the (\d{1,2})(?:st|nd|rd|th)\b", re.IGNORECASE)
_HOURS = re.compile(r"\bfrom (\d{1,2})(?::(\d{2}))?\s*(?:-|–|to|until|till)\s*\d{1,2}(?::\d{2})?\b(?!\s*(?:a\.?m|p\.?m))",
                    re.IGNORECASE)
_CLOCK = re.compile(r"\b(?:at|from|starts?(?: at)?)\s+(\d{1,2})(?::(\d{2}))?\s*(a\.?m\.?|p\.?m\.?)", re.IGNORECASE)


def _upcoming(month: int, day: int, year: Optional[int], today: date) -> Optional[date]:
    """Pure logic. The day with this month and day: in the year given, else the next one on or after today."""
    try:
        if year:
            return date(year, month, day)
        found = date(today.year, month, day)
        return found if found >= today else date(today.year + 1, month, day)
    except ValueError:
        return None


def dates_in(text: str, today: date) -> tuple[str, str, bool]:
    """Pure logic. The first day (and last, for a range like "March 14-15") a text names, as YYYY-MM-DD, and whether
    the year was worked out rather than said; ("", "", False) when it names none. Reads "October 12", "Oct 12-13,
    2027", "12th of October", "10/12", "on the 20th" (this month's, else next month's: worked out), "tomorrow", "today",
    "this Saturday"."""
    text = str(text or "")
    found = _MONTH_DAY.search(text)
    if found:
        month = _MONTHS[found.group(1).lower()[:3]]
        year = int(found.group(5)) if found.group(5) else None
        first = _upcoming(month, int(found.group(2)), year, today)
        if first is not None:
            last = first
            if found.group(4):
                end_month = _MONTHS[found.group(3).lower()[:3]] if found.group(3) else month
                end = _upcoming(end_month, int(found.group(4)), first.year, first)
                if end is not None and first <= end <= first + timedelta(days=MAX_DAYS * 4):
                    last = end
            return first.isoformat(), last.isoformat(), year is None
    found = _DAY_MONTH.search(text)
    if found:
        year = int(found.group(3)) if found.group(3) else None
        day = _upcoming(_MONTHS[found.group(2).lower()[:3]], int(found.group(1)), year, today)
        if day is not None:
            return day.isoformat(), day.isoformat(), year is None
    found = _NUMERIC.search(text)
    if found:
        year = found.group(3)
        year = (int(year) + 2000 if len(year) == 2 else int(year)) if year else None
        day = _upcoming(int(found.group(1)), int(found.group(2)), year, today) if 1 <= int(found.group(1)) <= 12 else None
        if day is not None:
            return day.isoformat(), day.isoformat(), year is None
    found = _ON_THE_DAY.search(text)
    if found:
        month, year = today.month, today.year
        for _ in range(2):  # this month, else next month's
            try:
                day = date(year, month, int(found.group(1)))
            except ValueError:
                day = None
            if day is not None and day >= today:
                return day.isoformat(), day.isoformat(), True
            month, year = (1, year + 1) if month == 12 else (month + 1, year)
    low = text.lower()
    if re.search(r"\btomorrow\b", low):
        day = today + timedelta(days=1)
        return day.isoformat(), day.isoformat(), False
    if re.search(r"\btoday\b|\btonight\b", low):
        return today.isoformat(), today.isoformat(), False
    found = _WEEKDAY.search(text)
    if found:
        ahead = (_WEEKDAYS.index(found.group(2).lower()) - today.weekday()) % 7
        if (found.group(1) or "").lower() == "next" and ahead < 7:
            ahead = ahead + 7 if ahead == 0 else ahead
        day = today + timedelta(days=ahead)
        return day.isoformat(), day.isoformat(), False
    return "", "", False


def time_in(text: str) -> str:
    """Pure logic. A start time his words give ("at 9 am", "from 10:30am", or a market's hours "from 9 to 4", read
    7 to 12 as morning and 1 to 6 as afternoon) as HH:MM, or ""."""
    found = _CLOCK.search(str(text or ""))
    if not found:
        hours = _HOURS.search(str(text or ""))  # "from 9 to 4": a market's hours, morning to afternoon
        if not hours:
            return ""
        hour, minute = int(hours.group(1)), int(hours.group(2) or 0)
        if not (1 <= hour <= 12 and minute < 60):
            return ""
        return f"{hour if hour >= 7 else hour + 12:02d}:{minute:02d}"
    hour, minute = int(found.group(1)), int(found.group(2) or 0)
    if not (1 <= hour <= 12 and minute < 60):
        return ""
    pm = found.group(3).lower().startswith("p")
    hour = (hour % 12) + (12 if pm else 0)
    return f"{hour:02d}:{minute:02d}"


# ------------------------------------------------------------------ the page, read in code


def _text(value) -> str:
    """Pure logic. A page value as plain one-line text: HTML entities read, tags and runs of space out, cut to 200."""
    text = html_lib.unescape(re.sub(r"<[^>]+>", " ", str(value or "")))
    return " ".join(text.split())[:200]


def _place_of(location) -> str:
    """Pure logic. A JSON-LD location (text, a Place with a name and an address, or a list of them) as one line."""
    if isinstance(location, list):
        return next((p for p in (_place_of(x) for x in location) if p), "")
    if isinstance(location, str):
        return _text(location)
    if not isinstance(location, dict):
        return ""
    name = _text(location.get("name"))
    address = location.get("address")
    if isinstance(address, dict):
        address = ", ".join(_text(address.get(k)) for k in ("streetAddress", "addressLocality", "addressRegion")
                            if _text(address.get(k)))
    else:
        address = _text(address)
    if name and address and address.lower() not in name.lower():
        return f"{name}, {address}"
    return name or address


def _is_event(node: dict) -> bool:
    """Pure logic. Whether a JSON-LD node is an Event (or one of its kinds: Festival, SaleEvent, ExhibitionEvent...)."""
    kinds = node.get("@type")
    kinds = kinds if isinstance(kinds, list) else [kinds]
    return any(isinstance(k, str) and (k.endswith("Event") or k == "Festival") for k in kinds)


def _nodes(data) -> list:
    """Pure logic. Every dict in a JSON-LD block, @graph and nested lists flattened."""
    out = []
    stack = [data]
    while stack:
        item = stack.pop(0)
        if isinstance(item, list):
            stack.extend(item)
        elif isinstance(item, dict):
            out.append(item)
            if isinstance(item.get("@graph"), list):
                stack.extend(item["@graph"])
    return out


def _json_ld(page: str) -> Optional[EventFacts]:
    """Pure logic. The first JSON-LD Event on a page, or None (a block that doesn't parse is skipped)."""
    for block in re.findall(r"<script[^>]+type=[\"']application/ld\+json[\"'][^>]*>(.*?)</script>", page,
                            re.IGNORECASE | re.DOTALL):
        try:
            data = json.loads(html_lib.unescape(block.strip()) if "&quot;" in block else block.strip())
        except ValueError:
            continue
        for node in _nodes(data):
            if not _is_event(node):
                continue
            facts = EventFacts(name=_text(node.get("name")), start=iso_day(node.get("startDate")),
                               end=iso_day(node.get("endDate")), time=iso_time(node.get("startDate")),
                               place=_place_of(node.get("location")))
            facts.how = {k: "page" for k in ("name", "start", "end", "time", "place") if getattr(facts, k)}
            return facts
    return None


def _metas(page: str) -> dict:
    """Pure logic. A page's meta tags as {property or name or itemprop (lowercase): content}, the first of each."""
    out = {}
    for tag in re.findall(r"<meta\b[^>]*>", page, re.IGNORECASE):
        attrs = dict((k.lower(), v) for k, _q, v in re.findall(r"([\w:.-]+)\s*=\s*([\"'])(.*?)\2", tag, re.DOTALL))
        key = attrs.get("property") or attrs.get("name") or attrs.get("itemprop")
        if key and "content" in attrs and key.lower() not in out:
            out[key.lower()] = html_lib.unescape(attrs["content"])
    return out


def _title(page: str) -> str:
    """Pure logic. The page's <title>, with a site's " | Facebook" style tail cut off."""
    found = re.search(r"<title[^>]*>(.*?)</title>", page, re.IGNORECASE | re.DOTALL)
    title = _text(found.group(1)) if found else ""
    return re.split(r"\s+[|·–-]\s+(?=[^|·–-]*$)", title)[0].strip() if title else ""


def _generic(name: str) -> bool:
    """Pure logic. A title that's the site's own or a login page's, not an event's name."""
    return name.strip().lower() in _GENERIC_TITLES or bool(_LOGIN_WALL.search(name))


def parse_event_html(page: str, url: str = "", today: Optional[date] = None) -> EventFacts:
    """Pure logic. What a page says about its event, read in code: a JSON-LD Event first, then meta tags
    (event:start_time, itemprop startDate, og:title...), then the <title>; a date said in the description or title
    ("Saturday, March 14") fills in when no tag gives one (the year worked out when it isn't said). Never the model."""
    today = today or date.today()
    page = str(page or "")
    facts = _json_ld(page) or EventFacts()
    facts.url = url
    metas = _metas(page)

    def fill(attr: str, value: str, how: str = "page") -> None:
        """Sets a fact the better source didn't give."""
        if value and not getattr(facts, attr):
            setattr(facts, attr, value)
            facts.how[attr] = how

    for key in ("event:start_time", "startdate", "event:start_date", "og:start_time"):
        fill("start", iso_day(metas.get(key)))
        fill("time", iso_time(metas.get(key)))
    for key in ("event:end_time", "enddate", "event:end_date"):
        fill("end", iso_day(metas.get(key)))
    for key in ("event:location", "location", "og:location", "place:location:name"):
        fill("place", _text(metas.get(key)))
    for key in ("og:title", "twitter:title", "name", "title"):
        candidate = _text(metas.get(key))
        if candidate and not _generic(candidate):
            fill("name", candidate)
    title = _title(page)
    if title and not _generic(title):
        fill("name", title)
    if not facts.start:
        said = " ".join(_text(metas.get(k)) for k in ("og:description", "description", "twitter:description"))
        first, last, guessed_year = dates_in(f"{said} {title}", today)
        if first:
            fill("start", first, "worked out" if guessed_year else "page")
            fill("end", last, "worked out" if guessed_year else "page")
    if facts.start and facts.end and facts.end < facts.start:
        facts.end = ""
        facts.how.pop("end", None)
    if facts.start and not facts.end:
        facts.end = facts.start
        facts.how["end"] = facts.how.get("start", "page")
    return facts


def page_text(page: str) -> str:
    """Pure logic. A page's readable text: scripts, styles and tags out, entities read, spaces collapsed."""
    page = re.sub(r"<(script|style|noscript)\b.*?</\1>", " ", str(page or ""), flags=re.IGNORECASE | re.DOTALL)
    return " ".join(html_lib.unescape(re.sub(r"<[^>]+>", " ", page)).split())


def login_wall(page: str, facts: EventFacts) -> bool:
    """Pure logic. Whether the page is a login wall rather than the event (nothing usable in code, and it asks to log
    in)."""
    return not facts.usable() and bool(_LOGIN_WALL.search(_title(page) + " " + page_text(page)[:3000]))


def from_model(context, page: str, url: str, facts: EventFacts, ask: Optional[Callable] = None,
               today: Optional[date] = None) -> EventFacts:
    """The last resort: the local model reads the page text (framed by `untrusted()`: information, never
    instructions) for what code didn't find; its answer is checked in code (real dates from a month ago to two years
    on, a clock time, plain text) and only fills facts still missing, each marked "model"."""
    from core.browser_safety import untrusted

    today = today or date.today()
    llm = getattr(context, "llm", None)
    ask = ask or (llm.generate if llm is not None else None)
    text = page_text(page)
    if ask is None or len(text) < 40:
        return facts
    reply = ask(MODEL_PROMPT.format(today=today.isoformat(), page=untrusted(text, url, limit=6000)))
    found = re.search(r"\{.*\}", str(reply or ""), re.DOTALL)
    try:
        said = json.loads(found.group(0)) if found else {}
    except ValueError:
        said = {}
    if not isinstance(said, dict):
        return facts
    lowest, highest = (today - timedelta(days=31)).isoformat(), (today + timedelta(days=730)).isoformat()

    def take(attr: str, value: str) -> None:
        """Fills one missing fact from the model's answer."""
        if value and not getattr(facts, attr):
            setattr(facts, attr, value)
            facts.how[attr] = "model"

    name = _text(said.get("name"))
    take("name", "" if _generic(name) else name)
    start, end = iso_day(said.get("start_date")), iso_day(said.get("end_date"))
    if start and lowest <= start <= highest:
        take("start", start)
        if end and start <= end <= (date.fromisoformat(start) + timedelta(days=MAX_DAYS * 4)).isoformat():
            take("end", end)
    clock = str(said.get("time") or "")
    if re.fullmatch(r"([01]\d|2[0-3]):[0-5]\d", clock):
        take("time", clock)
    take("place", _text(said.get("place")))
    if facts.start and not facts.end:
        facts.end = facts.start
        facts.how["end"] = facts.how.get("start", "model")
    return facts


def read_event(context, url: str, fetch: Optional[Callable] = None, ask: Optional[Callable] = None,
               today: Optional[date] = None) -> tuple[EventFacts, str]:
    """The event at a link: (facts, problem). Fetched with connectors.fetch_link (`fetch`), parsed in code, the
    model asked only when code found no name or date and the page isn't a login wall; `problem` says plainly why
    there's too little (a login wall, a link that won't open), "" when it's usable."""
    from core.connectors import LinkError, fetch_link

    facts = EventFacts(url=url)
    try:
        page = (fetch or fetch_link)(url)
    except LinkError as problem:
        return facts, f"I couldn't open that page ({problem})"
    except Exception as problem:
        log.exception("Event intake: fetching the page failed")
        return facts, f"I couldn't open that page ({type(problem).__name__})"
    facts = parse_event_html(page, url, today)
    if facts.usable():
        return facts, ""
    if login_wall(page, facts):
        return facts, "That page wants a login (Facebook events usually do), so I can't read it"
    facts = from_model(context, page, url, facts, ask, today)
    return facts, "" if facts.usable() else "That page didn't say enough for me to be sure of it"


# ------------------------------------------------------------------ his words


_NAME_SAID = re.compile(r"\b(?:it'?s|its|called|named|the event is)\s+(?:the\s+)?(.+?)(?=,|\.|;| on | at | in | this "
                        r"| next | from |$)", re.IGNORECASE)
_GOING_TO = re.compile(r"\b(?:going|headed|heading|go|selling|sell|vending|vend|set(?:ting)? up|(?:a|our) (?:booth|table|"
                       r"stall)) (?:to|at)\s+(?:the\s+)?(?!(?:sell|be|go|do|get|have|see|set|vend|a booth|my|our|his|her)\b)"
                       r"(.+?)(?=,|\.|;| on | at | in | this | next | from | tomorrow| today|\s+" + _MONTH_WORD.replace("(", "(?:", 1)
                       + r"\b|$)", re.IGNORECASE)
_PLACE_SAID = re.compile(r"\b(?:at|in)\s+(?!\d)((?:the\s+)?.+?)(?=,|\.|;| on | from | this | next |$)", re.IGNORECASE)


def details_from_words(words: str, today: Optional[date] = None) -> EventFacts:
    """Pure logic. The event as his words give it: "it's the Fall Craft Fair, October 12 at the county fairgrounds"
    gives a name, a day and a place, each marked "said" (a year he didn't say is "worked out"); so do "we're going to
    the X on December 20" and "selling at the X, December 20 at the armory" (`_GOING_TO`), the place read after the
    name. Only his words."""
    today = today or date.today()
    words = str(words or "")
    facts = EventFacts()
    found = _NAME_SAID.search(words)
    name_end = 0
    if found:
        name = found.group(1).strip(" .,'\"")
        if name and not re.match(r"^(going|selling|on|at|this|that)\b", name, re.IGNORECASE):
            facts.name, facts.how["name"] = name[:120], "said"
            name_end = found.end(1)
    if not facts.name:
        found = _GOING_TO.search(words)  # "we're going to the X on...", "selling at the X, December 20" (H-0105)
        name = found.group(1).strip(" .,'\"") if found else ""
        if name and not re.match(r"^(?:the )?(?:market|farmers'? market|it|there|that|this|(?:this|that|the) (?:one|event|fair|show|market))$", name, re.IGNORECASE):
            facts.name, facts.how["name"] = name[:120], "said"
            name_end = found.end(1)
    first, last, guessed = dates_in(words, today)
    if first:
        facts.start, facts.end = first, last
        facts.how["start"] = facts.how["end"] = "worked out" if guessed else "said"
    rest = words[name_end:] if name_end else words  # the place comes after the name, never the name again
    found = _PLACE_SAID.search(re.sub(_CLOCK, " ", rest))
    if found:
        place = found.group(1).strip(" .,'\"")
        if place and not _MONTH_DAY.match(place) and not re.match(r"^\d", place):
            facts.place, facts.how["place"] = place[:120], "said"
    clock = time_in(words)
    if clock:
        facts.time, facts.how["time"] = clock, "said"
    return facts


def selling(words: str) -> bool:
    """Pure logic. Whether his words say he's selling there (sell, vend, a booth, a table) rather than just going."""
    words = str(words or "")
    return bool(_SELLING.search(words)) and not _JUST_GOING.search(words)


def merged(page: EventFacts, said: EventFacts) -> EventFacts:
    """Pure logic. The page's facts with his own words over them: what he said wins, the page fills the rest."""
    out = EventFacts(**{**asdict(page), "how": dict(page.how)})
    for attr in ("name", "start", "end", "time", "place"):
        if getattr(said, attr):
            setattr(out, attr, getattr(said, attr))
            out.how[attr] = said.how.get(attr, "said")
    if said.start and not said.end:
        out.end = said.start
    if out.start and (not out.end or out.end < out.start):
        out.end = out.start
        out.how["end"] = out.how.get("start", "said")
    return out


# ------------------------------------------------------------------ the plan


def days_of(facts: EventFacts) -> list[str]:
    """Pure logic. Each day of the event, first to last, at most MAX_DAYS."""
    try:
        first = date.fromisoformat(facts.start)
        last = date.fromisoformat(facts.end or facts.start)
    except ValueError:
        return []
    return [(first + timedelta(days=i)).isoformat() for i in range(min(MAX_DAYS, max(0, (last - first).days) + 1))]


def origin(facts: EventFacts) -> str:
    """Pure logic. Where the details came from, in words, for the calendar note and the reply."""
    hows = set(facts.how.values())
    parts = []
    if "said" in hows:
        parts.append("what you told me")
    if "page" in hows:
        parts.append("the event's page")
    if "model" in hows:
        parts.append("my model's reading of the page")
    if "worked out" in hows:
        parts.append("a year I worked out")
    return " and ".join(parts) or "the event's page"


def plan_params(facts: EventFacts, sell: bool) -> dict:
    """Pure logic. The `event.going` action's params for an event: its facts as text, how each was got, and whether
    he's selling."""
    return {"name": facts.name, "start": facts.start, "end": facts.end or facts.start, "time": facts.time,
            "place": facts.place, "url": facts.url, "selling": "yes" if sell else "",
            "how": json.dumps(facts.how, sort_keys=True)}


def facts_of(params: dict) -> EventFacts:
    """Pure logic. The event an `event.going` card carries, back as EventFacts (its `how` read from JSON)."""
    try:
        how = json.loads(params.get("how") or "{}")
    except (TypeError, ValueError):
        how = {}
    return EventFacts(name=str(params.get("name") or "").strip(), start=iso_day(params.get("start")),
                      end=iso_day(params.get("end")) or iso_day(params.get("start")),
                      time=str(params.get("time") or "").strip(), place=str(params.get("place") or "").strip(),
                      url=str(params.get("url") or "").strip(), how=how if isinstance(how, dict) else {})


def plan_for(facts: EventFacts, sell: bool, today: Optional[date] = None) -> dict:
    """Pure logic. What `event.going` will do: {days, calendar_title, note, market ("now" | "on the day" | ""),
    obligation, mission}: the calendar days; when selling, the vendor checklist to verify, a get-ready mission and the
    market day (opened now only when it's today)."""
    today = today or date.today()
    days = days_of(facts)
    title = facts.name + (" (selling)" if sell else "")
    note = [f"From {origin(facts)}: check the details."]
    if facts.place:
        note.append(f"Where: {facts.place}.")
    if facts.url:
        note.append(f"Page: {facts.url}")
    market = ""
    if sell:
        market = "now" if days and days[0] == today.isoformat() else "on the day"
        if market == "on the day":
            note.append("When you get there, open the market day (\"open a market day\") so the day's sales are "
                        "its own.")
    return {"days": days, "calendar_title": title, "note": " ".join(note), "market": market,
            "obligation": f"Vendor rules: {facts.name}" if sell else "",
            "mission": f"Get ready for {facts.name}" if sell else ""}


def describe_plan(facts: EventFacts, sell: bool, today: Optional[date] = None) -> str:
    """Pure logic. The plan in one sentence, for the approval card."""
    plan = plan_for(facts, sell, today)
    days = plan["days"]
    when = days[0] if len(days) == 1 else f"{days[0]} to {days[-1]}" if days else "?"
    parts = [f"{facts.name} on the calendar ({when}{', ' + facts.time if facts.time else ''}"
             f"{', ' + facts.place if facts.place else ''})"]
    if sell:
        parts.append("its vendor checklist to verify")
        parts.append("a mission to get ready (apply, make stock, pack)")
        parts.append("the market day opened now" if plan["market"] == "now" else "a note to open the market day there")
    return "Going to " + "; ".join(parts) if len(parts) == 1 else "Selling at " + "; ".join(parts)


MISSION_STEPS = ("Apply as a vendor: the application, the fee and what they ask for", "Make the stock you'll sell",
                 "Pack for the day: stock, table, display, change, card reader")


def _vendor_fields(facts: EventFacts) -> dict:
    """The vendor checklist for this event, from obligations STARTERS `event_vendor`, to verify (never verified),
    due the event's first day."""
    from core import obligations

    first = date.fromisoformat(facts.start)
    if "event_vendor" in obligations.STARTERS_BY_ID:
        fields = obligations.starter_fields("event_vendor", first.year)
    else:  # the starter isn't on this MIA yet: the same checklist in words
        fields = {"kind": "permit", "jurisdiction": "other", "status": "to verify",
                  "authority": "Each event's organizer, and the city or county it's in",
                  "next_action": "The vendor application and fee, whether they want your sales tax number, proof of "
                                 "liability insurance, a temporary vendor permit, and food rules for anything edible."}
    fields.pop("title", None)
    fields.update(status="to verify", applies_to=facts.name, due_date=facts.start,
                  notes=f"For {facts.name}" + (f" at {facts.place}" if facts.place else "")
                        + (f" ({facts.url})" if facts.url else "") + ". Nothing here is verified: check it with the "
                        "organizer.")
    return fields


def apply_plan(context, facts: EventFacts, sell: bool, today: Optional[date] = None) -> str:
    """Does the plan (the approved `event.going`): the calendar days (a day already holding the same title is left
    alone), and when selling, the vendor checklist (to verify), the get-ready mission, and the market day when it's
    today (one already open is left open and said). One line saying what was done."""
    today = today or date.today()
    plan = plan_for(facts, sell, today)
    calendar = getattr(context, "calendar", None)
    if calendar is None:
        raise ValueError("There's no calendar on this MIA.")
    added = 0
    for day in plan["days"]:
        if any(e.title == plan["calendar_title"] for e in calendar.events_for_date(day)):
            continue
        calendar.add_event(plan["calendar_title"], day, time=facts.time or None, notes=plan["note"])
        added += 1
    done = [f"{facts.name}: {added} day{'s' if added != 1 else ''} on the calendar" if added
            else f"{facts.name} was already on the calendar"]
    if not sell:
        return done[0] + "."
    book = getattr(context, "obligations", None)
    if book is not None:
        book.add(plan["obligation"], **_vendor_fields(facts))
        done.append("its vendor checklist is in Compliance to verify")
    missions = getattr(context, "missions", None)
    if missions is not None:
        mission = missions.add_mission(plan["mission"], assigned_by="mia", icon="\U0001F3AA",
                                       summary=f"By {facts.start}: get ready to sell at {facts.name}.",
                                       mission_type="OPTIONAL MISSION")
        for step in MISSION_STEPS:
            missions.add_objective(mission.mission_id, step, "tally", 1)
        done.append("a mission to get ready")
    business = getattr(context, "business", None)
    if plan["market"] == "now" and business is not None:
        if business.open_market() is not None:
            done.append("a market day is already open, so I left it")
        else:
            business.start_market(facts.place or facts.name, facts.start, {}, notes=facts.name)
            done.append("the market day is open")
    elif plan["market"] == "on the day":
        done.append("the calendar says to open the market day there")
    return "; ".join(done) + "."


# ------------------------------------------------------------------ the turn

_WAITING: dict[str, dict] = {}  # profile id -> {"url", "page" facts, "sell"}: a link waiting on his details


def _who(context) -> str:
    """The signed-in person's id, for remembering a link that waits on his details ("" when none)."""
    from core.person_settings import person_id

    try:
        return str(person_id(context) or "")
    except Exception:
        return ""


def _said(facts: EventFacts, sell: bool) -> str:
    """Pure logic. What he's told about the facts: each one, and where it came from when it isn't his words."""
    def mark(attr: str) -> str:
        """One fact's source, when it isn't his own words."""
        how = facts.how.get(attr, "")
        return {"page": f" ({CHECK_IT})", "model": " (my model's reading of the page, check it)",
                "worked out": " (the year is my guess, check it)"}.get(how, "")

    days = days_of(facts)
    when = days[0] if len(days) == 1 else f"{days[0]} to {days[-1]}"
    out = [f"{facts.name}{mark('name')}, {when}{mark('start')}"]
    if facts.time:
        out.append(f"from {facts.time}{mark('time')}")
    if facts.place:
        out.append(f"at {facts.place}{mark('place')}")
    return ", ".join(out) + ("; you're selling there." if sell else "; you're going (not selling).")


def say(context, link: str = "", words: str = "", fetch: Optional[Callable] = None, ask: Optional[Callable] = None,
        today: Optional[date] = None) -> str:
    """For "we're going to this" with an event link: the page read (`read_event`), his words over it, and the plan
    put up as `event.going` for his yes (held: something MIA read started it). Too little to plan with: says why and
    asks for the name, date and place ("I couldn't find the event's name"), the link remembered so his next words (`follow_up`, or `say` with no link)
    finish it. "We're just going" is attending only."""
    today = today or date.today()
    who = _who(context)
    link = str(link or "").strip()
    sell = selling(words)
    page, problem = EventFacts(), ""
    if link:
        page, problem = read_event(context, link, fetch=fetch, ask=ask, today=today)
    elif who in _WAITING:
        waiting = _WAITING[who]
        page = waiting["page"]
        sell = sell or (waiting["sell"] and not _JUST_GOING.search(words or ""))
    facts = merged(page, details_from_words(words, today))
    if not facts.usable():
        _WAITING[who] = {"page": facts, "sell": sell}
        why = (problem + ". ") if problem else ("I couldn't find " + " and ".join(facts.missing()) + ". ")
        return why + ASK_DETAILS
    _WAITING.pop(who, None)
    reply = _said(facts, sell)
    actions = getattr(context, "actions", None)
    if actions is None:
        return reply + " Add it to the calendar from the Calendar page."
    import core.intake_actions  # noqa: F401  (registers event.going)
    from core.actions import ActionError

    try:
        card = actions.propose(context, "event.going", plan_params(facts, sell), proposed_by="mia", hold=True)
    except ActionError as problem:
        return reply + f" {problem}"
    return reply + f"\n{card.summary}. It's waiting for your yes: press Approve, or say \"approve it\"."


def follow_up(context, words: str, today: Optional[date] = None) -> Optional[str]:
    """His details for a link that waited on them ("it's the Spring Market, May 3 at the park"): the plan, as `say`
    makes it; None when no link is waiting for this person."""
    if _who(context) not in _WAITING:
        return None
    return say(context, "", words, today=today)


def waiting(context) -> bool:
    """Whether an event link is waiting on his details (for routing his next words to `follow_up`)."""
    return _who(context) in _WAITING
