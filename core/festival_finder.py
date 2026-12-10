"""
core.festival_finder
======================

The selling events worth his booth (Zac, 2026-12-09: craft fairs, festivals, ren faires, holiday markets and farmers
markets within driving distance of home, for his woodwork, fantasy goods, plant starts and baked goods): found from
the places that list them and vendor calls, kept, scored point by point, and his deadlines watched.

**Where it reads** (`CATALOG`, one row a source, each with its own adapter in `ADAPTERS`; World Intelligence's way,
core/world_sources.py). Claude checked these from the PC on 2026-12-09 with a plain request and MIA's own user agent,
and kept only those that answered with data a program can read (each path allowed by the site's robots.txt):
- **EntryThingy's open calls** (`https://www.entrythingy.com/calls.xml`, RSS, about 1,400 calls nationwide): each
  call's name, category (Festival, Art Fair... gallery calls are left out), the organizer's town and state, and the
  application deadline, the call's page being the application link. No event dates.
- **FairsAndFestivals.net by state** (`/states/<ST>/`, a listing page in fixed markup): name, date, town, state, venue,
  a description (often "will be held on December 11-13, 2026") and the vendor types it takes (Art, Craft, Food,
  Commercial). Fees, deadlines and attendance are for paid members only, so never read; its newest-events RSS
  (`/rss/events`, 50 nationwide) is read too.
- **Eventbrite's searches near a town** (`/d/<st>--<town>/<words>/`): JSON-LD ItemList of Events with dates, the
  place's town, state and map point (so distance is worked out). Shopper-facing: no vendor terms.
- **AllEvents near a town** (`allevents.in/<town>/craft-fairs`, `/festivals`): JSON-LD Events with dates, place and map
  point, and the organizer.
- **The Renaissance Faire Homepage's directory** (`renfaire.com/Sites/json_gen_geo.cgi`, JSON): 187 faires (and
  pirate, fairy, Dickens and Celtic ones) with town, state and map point; no dates (its pages are years old), so a
  faire from it says its dates aren't listed.
- **His own search engine** (SearXNG, core/online_lookup.search): only generic event words and his town and state go
  out ("craft fair vendor application <town> <ST>").
- **His own feeds** (`festival.feeds`, his setting): an iCal calendar (a market's or a county's), an RSS feed or an
  event page, read as iCal, feed or JSON-LD by what comes back.
- **An event he shares** (`add_shared`, the action `festival.add`): a link (a Facebook event, an organizer's page),
  read for JSON-LD or iCal; Facebook shows a sign-in wall to a program (checked 2026-12-09), so what he typed is kept
  and the rest is said as unknown.
Checked and left out: Festival Network Online (festivalnet.com: listings and terms behind membership), ZAPP (its
event list is drawn by a script from a private interface), ArtFairCalendar (hand-written prose pages: dates and
places can't be read without guessing), Craftlister (didn't answer in 20 seconds), state tourism calendars (no
structured events on the one checked, and each state's differs), the USDA farmers-market directory (needs a key: 403).

A source that turns the reader away (`SourceRefused`: a 401, 403 or 429, or a block page with nothing readable)
is kept in `refused` and not read again until he switches the finder on again; one that just doesn't answer is
tried next run.

**A find** (`Festival`): name, kind (`KINDS`, from its own words, `kind_of`), dates, venue, town and state, map point
and distance from home when both are known (his town is the weather's place, `weather.place`, and his state
`region.state`; a listing without a map point is located by its town through Open-Meteo's geocoding, kept once, only
when the town is found in that state: otherwise its distance is unknown, never guessed), vendor application link,
application deadline, booth fee, juried or not, expected attendance (read from the listing's own words by
`details_of`; unknown when it doesn't say), the source's name (always) and link, when first and last seen, status
(`STATUSES`), score and its reasons. The same event from two sources is one find (`series` and start date), the
other source named in `also_from`.

**Scoring** (`score`, pure, explained point by point): fits his goods (a ren faire and fantasy goods, a holiday
market and gifts, a farmers market and plant starts or baking...; his goods are his recipes' and products' names),
distance inside his radius (`festival.radius`, miles), time until the application deadline, what a day at the same
event brought before (core/sales_insights.by_place: a market day's place is the event's name), and the booth fee
against his typical selling day. Strong (`STRONG`) new finds are offered through the communication gate (`offers`),
as are deadlines 14 and 3 days ahead on ones he marked interested, and the morning of an accepted one.

**Running** (`tick`, the background job): off until he switches it on (`festival.on`, DEC-0053: switching it on is
the asking). Once a day the sources are read on one worker thread (`Runner`, World Intelligence's pattern: the thread
only reads the web and returns raw items; the store changes only when the job collects them). Nothing goes online
from a test run.

`say(context, words)` answers "find festivals / ren faires / craft fairs near me" and "any vendor deadlines coming
up?". The household's `festivals.json`, sealed at rest and written through atomic_write_text so undo restores it.
"""

from __future__ import annotations

import html
import json
import math
import os
import re
import threading
import uuid
from dataclasses import asdict, dataclass, field
from datetime import date, datetime, timedelta
from pathlib import Path
from typing import Callable, Optional
from urllib.parse import quote, urlencode

from core.at_rest import open_text, seal
from core.atomic_write import atomic_write_text
from core.data_recovery import notify_data_corruption
from core.data_root import DATA_DIR
from core.logger import get_logger
from core.world_sources import SourceRefused

log = get_logger(__name__)

_DATA_DIR = DATA_DIR
_FILE = "festivals.json"
KINDS = ("ren faire", "craft fair", "art fair", "holiday market", "festival", "farmers market")
STATUSES = ("new", "interested", "applied", "accepted", "declined", "not_for_me", "past")
OPEN = ("new", "interested", "applied")  # still to decide or hear back on
TOPIC_FIND, TOPIC_DEADLINE, TOPIC_DAY = "festival_find", "festival_deadline", "festival_day"
DEFAULT_RADIUS = 100  # miles
STRONG = 30  # a new find this good is offered
DEADLINE_NOTES = (14, 3)  # days before an application deadline he's told, on ones marked interested
RUN_HOURS = 24  # the sources are read once a day
ASK_HOURS = 6  # asking for festivals reads them again when the last read is older than this
GEOCODE_PER_RUN = 30  # towns located a run at most (Open-Meteo's geocoding)
KEEP_PAST_DAYS = 400  # a past event nobody accepted is let go after this long (a year on, its next one is new)
MILES_PER_KM = 0.621371

US_STATES = {
    "AL": "Alabama", "AK": "Alaska", "AZ": "Arizona", "AR": "Arkansas", "CA": "California", "CO": "Colorado",
    "CT": "Connecticut", "DE": "Delaware", "DC": "District of Columbia", "FL": "Florida", "GA": "Georgia",
    "HI": "Hawaii", "ID": "Idaho", "IL": "Illinois", "IN": "Indiana", "IA": "Iowa", "KS": "Kansas", "KY": "Kentucky",
    "LA": "Louisiana", "ME": "Maine", "MD": "Maryland", "MA": "Massachusetts", "MI": "Michigan", "MN": "Minnesota",
    "MS": "Mississippi", "MO": "Missouri", "MT": "Montana", "NE": "Nebraska", "NV": "Nevada", "NH": "New Hampshire",
    "NJ": "New Jersey", "NM": "New Mexico", "NY": "New York", "NC": "North Carolina", "ND": "North Dakota",
    "OH": "Ohio", "OK": "Oklahoma", "OR": "Oregon", "PA": "Pennsylvania", "RI": "Rhode Island", "SC": "South Carolina",
    "SD": "South Dakota", "TN": "Tennessee", "TX": "Texas", "UT": "Utah", "VT": "Vermont", "VA": "Virginia",
    "WA": "Washington", "WV": "West Virginia", "WI": "Wisconsin", "WY": "Wyoming"}
_STATE_CODES = {v.lower(): k for k, v in US_STATES.items()}

# The words that say what kind of event it is, checked in this order ("arts and crafts festival" is a craft fair).
_KIND_WORDS = (
    ("ren faire", r"renaissance|ren ?faire|renfaire|renfest|medieval|faire\b|pirate fest|highland games|dickens|"
                  r"faerie|fairy festival|viking|celtic festival"),
    ("holiday market", r"christmas|holiday|winter market|winter wonderland|santa|yule|gift (?:and decor )?show|"
                       r"ornament|krampus|hallowe?en market|christkindl"),
    ("farmers market", r"farmers'? market|farmer's market|produce market|growers'? market|plant sale"),
    ("craft fair", r"crafts?\b|artisan|handmade|maker'?s? (?:market|fair)|makers|vendor market|bazaar|flea|"
                   r"craft show|arts and crafts|arts & crafts"),
    ("art fair", r"art fair|art festival|arts festival|art show|fine art|art walk|art market|art in the park"),
    ("festival", r"festival|fest\b|fair\b|jubilee|celebration|market"),
)

# His goods by family, from the words in their names (generic craft words, nobody's own).
FAMILIES = {
    "fantasy": ("wand", "staff", "staves", "stave", "grimoire", "spellbook", "potion", "dragon", "elven", "elf",
                "fairy", "faerie", "rune", "medieval", "viking", "sword", "dagger", "shield", "chalice", "mead",
                "amulet", "talisman", "wizard", "witch", "tome", "scroll", "cloak", "goblet", "horn"),
    "wood": ("wood", "wooden", "woodwork", "walnut", "oak", "maple", "cherry", "cedar", "board", "spoon", "bowl",
             "carved", "turned", "box", "sign", "shelf", "coaster", "pen", "stool", "table"),
    "plants": ("plant", "plants", "start", "starts", "seedling", "seedlings", "herb", "herbs", "succulent", "tomato",
               "pepper", "flower", "flowers", "perennial", "sapling", "tree", "trees", "garden", "microgreens"),
    "baked": ("bread", "loaf", "sourdough", "cookie", "cookies", "pie", "pies", "cake", "cakes", "muffin", "scone",
              "baked", "pastry", "pastries", "jam", "jelly", "honey", "brownie", "fudge", "granola"),
}
FAMILY_WORDS = {"fantasy": "fantasy goods", "wood": "woodwork", "plants": "plant starts", "baked": "baked goods"}


# ------------------------------------------------------------------ the catalog


@dataclass(frozen=True)
class Source:
    """One place the finder reads: id, the name every find shows, its adapter's kind, its address (a template:
    {ST}, {st}, {town} and {words} are his state and town, from his own settings, and the event words), the words it
    searches when it searches, and the hours at least between reads."""
    source_id: str
    name: str
    kind: str
    url: str
    words: tuple = ()
    every_hours: int = 24


CATALOG: tuple[Source, ...] = (  # checked from the PC on 2026-12-09 (the module's opening)
    Source("entrythingy", "EntryThingy (open calls)", "calls_rss", "https://www.entrythingy.com/calls.xml"),
    Source("fairsandfestivals", "FairsAndFestivals.net", "ff_state", "https://www.fairsandfestivals.net/states/{ST}/"),
    Source("fairsandfestivals_new", "FairsAndFestivals.net (newest)", "ff_rss",
           "https://www.fairsandfestivals.net/rss/events"),
    Source("eventbrite", "Eventbrite", "jsonld", "https://www.eventbrite.com/d/{st}--{town}/{words}/",
           ("craft-fair", "art-fair", "holiday-market", "renaissance-faire", "farmers-market", "vendor-application")),
    Source("allevents", "AllEvents", "jsonld", "https://allevents.in/{town}/{words}", ("craft-fairs", "festivals")),
    Source("renfaire", "Renaissance Faire Homepage (directory)", "renfaire_geo",
           "https://www.renfaire.com/Sites/json_gen_geo.cgi", (), 168),
)
SEARCH = Source("searxng", "Your search engine (SearXNG)", "search", "",
                ("craft fair vendor application", "renaissance faire vendor application", "holiday market vendors",
                 "art fair call for artists", "farmers market vendors"))
OWN = Source("own_feeds", "Your own event feeds", "own", "")
SHARED = Source("shared", "Shared by you", "shared", "")
BY_ID = {s.source_id: s for s in CATALOG + (SEARCH, OWN, SHARED)}


def source_name(source_id: str) -> str:
    """The name a source's finds show (its id when it isn't one of these)."""
    src = BY_ID.get(source_id)
    return src.name if src is not None else str(source_id or "")


# ------------------------------------------------------------------ the record


@dataclass
class Festival:
    """One selling event found (see the module's opening). Unknown is "" for text and None for numbers and flags."""
    festival_id: str
    key: str  # what makes it the same event again (its series and start date, else its link)
    name: str
    kind: str = ""
    start: str = ""  # YYYY-MM-DD
    end: str = ""
    venue: str = ""
    town: str = ""
    state: str = ""  # two-letter code
    lat: Optional[float] = None
    lon: Optional[float] = None
    distance: Optional[float] = None  # miles from home
    apply_link: str = ""
    deadline: str = ""  # the application deadline, YYYY-MM-DD
    fee: Optional[float] = None  # the booth fee
    juried: Optional[bool] = None
    attendance: Optional[int] = None
    vendor_types: list = field(default_factory=list)
    summary: str = ""
    source_id: str = ""
    source_name: str = ""  # shown on every find
    link: str = ""
    also_from: list = field(default_factory=list)  # other sources that listed it
    first_seen: str = ""
    last_seen: str = ""
    status: str = "new"
    status_at: str = ""
    score: float = 0.0
    why: list = field(default_factory=list)
    offered_at: str = ""
    noted: list = field(default_factory=list)  # the deadline and day notes already given
    obligation_id: str = ""  # the event_vendor obligation made when he applied
    market_id: str = ""  # the market day made when he was accepted
    calendar_ids: list = field(default_factory=list)


# ------------------------------------------------------------------ pure reading


_MONTHS = {m.lower(): i for i, m in enumerate(
    ("January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November",
     "December"), 1)}
_MONTHS.update({k[:3]: v for k, v in list(_MONTHS.items())})
_MONTHS["sept"] = 9
_MONTH = r"(Jan(?:uary)?|Feb(?:ruary)?|Mar(?:ch)?|Apr(?:il)?|May|June?|July?|Aug(?:ust)?|Sept?(?:ember)?|Oct(?:ober)?|"\
         r"Nov(?:ember)?|Dec(?:ember)?)\.?"
_TAGS = re.compile(r"<[^>]+>")


def plain(text: str, limit: int = 600) -> str:
    """Pure logic. Outside text as plain words: tags out, entities read, spaces tidied, at most `limit` characters."""
    return " ".join(html.unescape(_TAGS.sub(" ", str(text or ""))).split())[:limit]


def day_of(text) -> str:
    """Pure logic. A date from the forms listings use ("2026-12-11", "2026-12-11T10:00:00-05:00", "December 11, 2026",
    "Dec 11 2026", "12/11/2026", "20261211") as YYYY-MM-DD, or "" when it isn't one."""
    text = str(text or "").strip()
    m = re.match(r"(\d{4})-(\d{2})-(\d{2})", text) or re.match(r"(\d{4})(\d{2})(\d{2})(?:T|$)", text)
    if m:
        return _iso(int(m.group(1)), int(m.group(2)), int(m.group(3)))
    m = re.search(_MONTH + r"\s+(\d{1,2})(?:st|nd|rd|th)?,?\s+(\d{4})", text, re.I)
    if m:
        return _iso(int(m.group(3)), _month_key(m.group(1)), int(m.group(2)))
    m = re.search(r"\b(\d{1,2})/(\d{1,2})/(\d{4})\b", text)
    if m:
        return _iso(int(m.group(3)), int(m.group(1)), int(m.group(2)))
    return ""


def _month_key(word: str) -> int:
    """Pure logic. A month's number from its name or short name."""
    word = word.lower().rstrip(".")
    return _MONTHS.get(word) or _MONTHS.get(word[:4]) or _MONTHS[word[:3]]


def _iso(year: int, month: int, day: int) -> str:
    """Pure logic. YYYY-MM-DD, or "" for a day that doesn't exist."""
    try:
        return date(year, month, day).isoformat()
    except ValueError:
        return ""


def date_range(text: str) -> tuple[str, str]:
    """Pure logic. An event's first and last day from words like "held on December 11-13, 2026", "Dec 11 - Jan 2,
    2027" or "June 5th, 2027": (start, end), "" where they aren't said."""
    text = str(text or "")
    m = re.search(_MONTH + r"\s+(\d{1,2})(?:st|nd|rd|th)?\s*(?:-|–|to|through|&|and)\s*(?:" + _MONTH +
                  r"\s+)?(\d{1,2})(?:st|nd|rd|th)?,?\s+(\d{4})", text, re.I)
    if m:
        year = int(m.group(5))
        first_month = _month_key(m.group(1))
        last_month = _month_key(m.group(3)) if m.group(3) else first_month
        start = _iso(year - (1 if last_month < first_month else 0), first_month, int(m.group(2)))
        return start, _iso(year, last_month, int(m.group(4)))
    one = day_of(text)
    return one, ""


def kind_of(text: str) -> str:
    """Pure logic. What kind of event its words say (`KINDS`), or "" when they don't say."""
    low = str(text or "").lower()
    for kind, pattern in _KIND_WORDS:
        if re.search(pattern, low):
            return kind
    return ""


def _number(text: str) -> Optional[float]:
    """Pure logic. A number written with commas ("1,250.00"), or None."""
    try:
        return float(str(text).replace(",", ""))
    except ValueError:
        return None


def details_of(text: str) -> dict:
    """Pure logic. What a listing's own words say about vending there: {fee, deadline, juried, attendance}, each only
    when the words say it (a booth fee with its amount, a dated application deadline, "juried" or "non-juried", a
    number of visitors), never guessed."""
    text = plain(text, 5000)
    out: dict = {}
    m = re.search(r"booth(?:\s+(?:fee|fees|space|spaces|rental|price|cost))?s?\s*(?:is|are|:|of|-|–)?\s*"
                  r"(?:only\s+)?\$\s?(\d[\d,]*(?:\.\d\d)?)", text, re.I) or \
        re.search(r"\$\s?(\d[\d,]*(?:\.\d\d)?)\s*(?:per|a|/)\s*(?:booth|space|vendor)", text, re.I)
    if m:
        out["fee"] = _number(m.group(1))
    m = re.search(r"(?:application|applications|apply|entry|entries)\s+(?:deadline|due|close[sd]?|by)\s*(?:is|:|on)?\s*"
                  r"(?:" + _MONTH + r"\s+\d{1,2}(?:st|nd|rd|th)?,?\s+\d{4}|\d{4}-\d{2}-\d{2}|\d{1,2}/\d{1,2}/\d{4})",
                  text, re.I) or re.search(r"deadline\s*(?:is|:)?\s*(?:" + _MONTH + r"\s+\d{1,2}(?:st|nd|rd|th)?,?\s+"
                                           r"\d{4}|\d{4}-\d{2}-\d{2}|\d{1,2}/\d{1,2}/\d{4})", text, re.I)
    if m:
        found = day_of(m.group(0))
        if found:
            out["deadline"] = found
    if re.search(r"\b(?:non|not|un)[- ]?juried\b", text, re.I):
        out["juried"] = False
    elif re.search(r"\bjuried\b", text, re.I):
        out["juried"] = True
    m = re.search(r"(\d[\d,]{2,})\s*\+?\s*(?:attendees|visitors|people|shoppers|guests|patrons)", text, re.I) or \
        re.search(r"attendance\s*(?:of|:|is|over|around|about)?\s*(?:over|around|about)?\s*(\d[\d,]{2,})", text, re.I)
    if m:
        value = _number(m.group(1))
        if value:
            out["attendance"] = int(value)
    return out


def series(name: str) -> str:
    """Pure logic. An event's name without its year and edition ("2026 Springfield Craft Show", "The 10th Annual
    Springfield Craft Show" -> "springfield craft show"): the same event across years."""
    low = html.unescape(str(name or "")).lower().replace("&", " and ")
    low = re.sub(r"\b(?:19|20)\d{2}\b", " ", low)
    low = re.sub(r"\b\d+(?:st|nd|rd|th)\b|\bannual\b|\bthe\b|\byearly\b", " ", low)
    return " ".join(re.findall(r"[a-z0-9']+", low))


def miles(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """Pure logic. Miles between two map points (great circle), to a tenth."""
    from core.waypoint_manager import haversine_distance_km

    return round(haversine_distance_km(lat1, lon1, lat2, lon2) * MILES_PER_KM, 1)


def _raw(source_id: str, name: str, **fields) -> dict:
    """A raw item as every adapter returns it: the source's id and the event's name, with whatever else it gave."""
    item = {"source": source_id, "name": plain(name, 200)}
    for k, v in fields.items():
        if v not in (None, "", [], ()):
            item[k] = v
    return item


def _state_code(text: str) -> str:
    """Pure logic. A US state's two-letter code from its code or name, or "" when it isn't one."""
    text = str(text or "").strip()
    if text.upper() in US_STATES:
        return text.upper()
    return _STATE_CODES.get(text.lower(), "")


def _float(value) -> Optional[float]:
    """Pure logic. A number, or None."""
    try:
        out = float(value)
    except (TypeError, ValueError):
        return None
    return out if math.isfinite(out) else None


def parse_jsonld(text: str, source_id: str) -> list[dict]:
    """Pure logic. Every schema.org Event (or Festival, or a kind of Event) in a page's JSON-LD, inside lists, @graph
    and ItemLists, as raw items: name, dates, venue, town, state, map point, link, summary, organizer; a cancelled
    one is left out."""
    out = []

    def walk(node) -> None:
        """Each object in the JSON, events kept."""
        if isinstance(node, list):
            for x in node:
                walk(x)
            return
        if not isinstance(node, dict):
            return
        kind = node.get("@type")
        kinds = kind if isinstance(kind, list) else [kind]
        if any(isinstance(k, str) and (k.endswith("Event") or k == "Festival") for k in kinds) and node.get("name"):
            if "cancel" not in str(node.get("eventStatus") or "").lower():
                out.append(_event(node, source_id))
            return
        for k in ("@graph", "itemListElement", "item", "mainEntity"):
            if k in node:
                walk(node[k])

    for block in re.findall(r"<script[^>]*application/ld\+json[^>]*>(.*?)</script>", str(text or ""), re.S | re.I):
        try:
            walk(json.loads(block.strip()))
        except (ValueError, RecursionError):
            continue
    return out


def _event(node: dict, source_id: str) -> dict:
    """Pure logic. One JSON-LD Event as a raw item."""
    place = node.get("location")
    place = place[0] if isinstance(place, list) and place else place
    place = place if isinstance(place, dict) else {}
    address = place.get("address") if isinstance(place.get("address"), dict) else {}
    geo = place.get("geo") if isinstance(place.get("geo"), dict) else {}
    organizer = node.get("organizer")
    organizer = organizer[0] if isinstance(organizer, list) and organizer else organizer
    words = plain(node.get("description"), 1500)
    town = plain(address.get("addressLocality"), 80)
    return _raw(source_id, node.get("name"), start=day_of(node.get("startDate")), end=day_of(node.get("endDate")),
                venue=plain(place.get("name"), 120), town=town.title() if town.islower() else town,
                state=_state_code(address.get("addressRegion")), lat=_float(geo.get("latitude")),
                lon=_float(geo.get("longitude")), link=_web(node.get("url")), summary=words,
                organizer=plain(organizer.get("name") if isinstance(organizer, dict) else "", 120),
                **details_of(words))


def _web(link) -> str:
    """Pure logic. A link only when it's a web address (outside text is never opened otherwise)."""
    from core.good_news import web_link

    return web_link(html.unescape(str(link or "")))


def parse_ical(text: str, source_id: str) -> list[dict]:
    """Pure logic. An iCal calendar's events as raw items: SUMMARY, DTSTART and DTEND (an all-day DTEND is the day
    after the last, as iCal writes it), LOCATION, GEO, URL and DESCRIPTION; folded lines joined, escapes read."""
    lines = re.sub(r"\r?\n[ \t]", "", str(text or "")).splitlines()
    out, event = [], None
    for line in lines:
        if line.strip() == "BEGIN:VEVENT":
            event = {}
            continue
        if line.strip() == "END:VEVENT" and event is not None:
            if event.get("SUMMARY"):
                start, end = day_of(event.get("DTSTART")), day_of(event.get("DTEND"))
                if end and "T" not in str(event.get("DTEND")) and start and end > start:
                    end = (date.fromisoformat(end) - timedelta(days=1)).isoformat()
                lat = lon = None
                if ";" in event.get("GEO", ""):
                    lat, lon = (_float(x) for x in event["GEO"].split(";", 1))
                where = event.get("LOCATION", "")
                out.append(_raw(source_id, event["SUMMARY"], start=start, end=end if end != start else "",
                                venue=plain(where.split(",")[0], 120), town=_town_in(where),
                                state=_state_in(where), lat=lat, lon=lon, link=_web(event.get("URL")),
                                summary=plain(event.get("DESCRIPTION"), 1500),
                                **details_of(event.get("DESCRIPTION", ""))))
            event = None
            continue
        if event is not None and ":" in line:
            head, value = line.split(":", 1)
            name = head.split(";", 1)[0].upper()
            value = value.replace("\\n", " ").replace("\\N", " ").replace("\\,", ",").replace("\\;", ";")
            event[name] = value.replace("\\\\", "\\")
    return out


def _state_in(where: str) -> str:
    """Pure logic. The state in an address ("..., Springfield, IL 62701" -> "IL"), or ""."""
    m = re.search(r",\s*([A-Z]{2})(?:\s+\d{5}(?:-\d{4})?)?\s*(?:,|$)", str(where or ""))
    return m.group(1) if m and m.group(1) in US_STATES else ""


def _town_in(where: str) -> str:
    """Pure logic. The town before the state in an address ("1 Main St, Springfield, IL 62701" -> "Springfield")."""
    m = re.search(r"([A-Za-z .'-]+),\s*[A-Z]{2}(?:\s+\d{5}(?:-\d{4})?)?\s*(?:,|$)", str(where or ""))
    return m.group(1).strip() if m and _state_in(where) else ""


_CALL = re.compile(r"^(?P<category>[A-Za-z ]+?) from (?P<org>.+?) in (?P<town>[^,]+), (?P<state>[A-Z]{2})\. "
                   r"Deadline: (?P<deadline>[A-Za-z]+ \d{1,2}, \d{4})")
CALL_KINDS = {"Festival": "festival", "Art Fair": "art fair"}  # EntryThingy's categories that are selling events


def parse_calls(feed_text: str, source_id: str) -> list[dict]:
    """Pure logic. EntryThingy's open calls (RSS) as raw items: only its Festival and Art Fair calls (gallery and
    online exhibits aren't selling days), each with its organizer's town and state and its deadline, the call's page
    being where to apply. The event's own dates aren't in the feed."""
    from core.good_news import parse_feed

    out = []
    for item in parse_feed(feed_text, source_id):
        m = _CALL.match(item.get("summary", ""))
        if not m or m.group("category") not in CALL_KINDS:
            continue
        kind = kind_of(item["title"]) if kind_of(item["title"]) not in ("", "festival") else \
            CALL_KINDS[m.group("category")]
        out.append(_raw(source_id, item["title"], kind=kind, town=m.group("town").strip(), state=m.group("state"),
                        deadline=day_of(m.group("deadline")), link=item["link"], apply_link=item["link"],
                        organizer=m.group("org").strip(), summary=item.get("summary", ""),
                        juried=True if "juried" in item["title"].lower() else None))
    return out


_FF_EVENT = re.compile(r'<div class="event">(.*?)<div class="clear"></div>\s*</div>', re.S)


def parse_ff_state(text: str, source_id: str) -> list[dict]:
    """Pure logic. A FairsAndFestivals.net state page's listings as raw items: name, date (and the last day when its
    words say "held on December 11-13"), town, state, venue, words, the details page and the vendor types it takes."""
    out = []
    for block in _FF_EVENT.findall(str(text or "")):
        name = re.search(r"<h4>(.*?)</h4>", block, re.S)
        if not name:
            continue
        when = re.search(r'<span class="month">(\w+)</span>\s*(\d{1,2})\s*<span class="year">(\d{4})</span>', block)
        start = day_of(f"{when.group(1)} {when.group(2)}, {when.group(3)}") if when else ""
        town = re.search(r'<span class="city">(.*?)</span>', block, re.S)
        state = re.search(r'<span class="state">(.*?)</span>', block, re.S)
        venue = re.search(r'<span class="state">.*?</span>(.*?)</td>', block, re.S)
        words = re.search(r'Description:</td>\s*<td>(.*?)<a href', block, re.S)
        link = re.search(r'href="(/events/details/[^"]+)"', block)
        summary = plain(words.group(1) if words else "", 1500)
        first, last = date_range(summary)
        out.append(_raw(source_id, html.unescape(name.group(1)), start=first if first and first == start else start,
                        end=last if first == start else "", town=plain(town.group(1) if town else "", 80),
                        state=_state_code(plain(state.group(1) if state else "", 4)),
                        venue=plain(venue.group(1) if venue else "", 120), summary=summary,
                        link="https://www.fairsandfestivals.net" + link.group(1) if link else "",
                        vendor_types=[plain(v, 30) for v in re.findall(r'<li class="allowed[^"]*">(.*?)</li>', block)],
                        **details_of(summary)))
    return out


def parse_ff_rss(feed_text: str, source_id: str) -> list[dict]:
    """Pure logic. FairsAndFestivals.net's newest-events feed as raw items: "Date: ...", "Location: Town, ST,
    Venue" and "Description: ..." read from each item's words."""
    from core.good_news import parse_feed

    out = []
    for item in parse_feed(feed_text, source_id):
        words = item.get("summary", "")
        when = re.search(r"Date:\s*(.*?)\s*Location:", words)
        where = re.search(r"Location:\s*([^,]+),\s*([A-Z]{2}),?\s*(.*?)\s*Description:", words)
        about = words.split("Description:", 1)[1].strip() if "Description:" in words else ""
        first, last = date_range(about)
        start = day_of(when.group(1)) if when else ""
        out.append(_raw(source_id, item["title"], start=start, end=last if first == start else "",
                        town=where.group(1).strip() if where else "", state=where.group(2) if where else "",
                        venue=where.group(3).strip() if where else "", link=item["link"], summary=about,
                        **details_of(about)))
    return out


def parse_renfaire(text: str, source_id: str) -> list[dict]:
    """Pure logic. The Renaissance Faire Homepage's directory (JSON) as raw items: each faire's name, town, state and
    map point, and its page; the kind is a ren faire (its pirate, fairy, Dickens and Celtic ones too). No dates."""
    try:
        markers = json.loads(text).get("markers") or []
    except (ValueError, AttributeError):
        return []
    out = []
    for m in markers:
        if not isinstance(m, dict) or not m.get("title"):
            continue

        def nice(words: str) -> str:
            """The site's own page-name rule (its maps3.js): '&' as 'and', spaces as dashes, nothing else."""
            words = re.sub(r"\s*&(amp;)?\s*", " and ", str(words))
            return re.sub(r"[^-\w]+", "", re.sub(r"\s+", "-", words))

        page = f"https://www.renfaire.com/Sites/{nice(m.get('state', ''))}/{nice(m['title'])}.{m.get('id')}.html"
        out.append(_raw(source_id, m["title"], kind="ren faire", town=plain(m.get("city"), 80),
                        state=_state_code(m.get("stateabbr")), lat=_float(m.get("lat")), lon=_float(m.get("lng")),
                        link=page, summary=f"{m.get('theme') or 'Renaissance'} faire in the directory; dates not "
                                           "listed there"))
    return out


# ------------------------------------------------------------------ where he is (his own settings)


def _setting(context, key: str, default=None):
    """One of his settings (core/person_settings), or the default when it can't be read."""
    from core import person_settings

    try:
        return person_settings.get(context, key, default)
    except Exception:  # noqa: BLE001 - a setting that can't be read is the default
        return default


def is_on(context) -> bool:
    """Whether he has switched the finder on (`festival.on`, off by default: switching it on is the asking)."""
    return bool(_setting(context, "festival.on", False))


def area_of(context) -> dict:
    """Where he sells from, from his own settings: {town, state, lat, lon (None until he names his town), radius
    (miles), towns (his town and any he added, `festival.towns`), states (his and any added, `festival.states`),
    feeds (`festival.feeds`)}."""
    from core import weather

    where = None
    try:
        where = weather.place(context)
    except Exception:  # noqa: BLE001 - no town is no town
        where = None
    name = (where or {}).get("name", "")
    parts = [p.strip() for p in name.split(",")]
    config = getattr(context, "config", None)
    try:
        state = str(config.get("region.state", "") or "") if config is not None else ""
    except (AttributeError, TypeError):
        state = ""
    state = _state_code(state) or (_state_code(parts[-1]) if len(parts) > 1 else "")
    town = parts[0] if parts and parts[0] else ""
    try:
        radius = float(_setting(context, "festival.radius", DEFAULT_RADIUS) or DEFAULT_RADIUS)
    except (TypeError, ValueError):
        radius = float(DEFAULT_RADIUS)
    listed = lambda key: [str(x).strip() for x in (_setting(context, key, []) or []) if str(x).strip()]  # noqa: E731
    towns = list(dict.fromkeys(([town] if town else []) + listed("festival.towns")))
    states = list(dict.fromkeys(([state] if state else []) + [_state_code(s) for s in listed("festival.states")
                                                                if _state_code(s)]))
    return {"town": town, "state": state, "lat": (where or {}).get("lat"), "lon": (where or {}).get("lon"),
            "radius": radius, "towns": towns, "states": states, "feeds": listed("festival.feeds")}


def _slug(words: str) -> str:
    """Pure logic. A town as the sites write it in addresses ("St. Charles" -> "st-charles")."""
    return "-".join(re.findall(r"[a-z0-9]+", str(words or "").lower()))


# ------------------------------------------------------------------ the adapters (each: source, area -> raw items)


GetText = Callable[[str], str]


def _get(url: str) -> str:
    """One page or feed (core/world_sources.get: MIA's user agent, certifi, 20 seconds, at most 3 MB; SourceRefused
    on a 401, 403 or 429)."""
    from core import world_sources

    return world_sources.get(url)


def _refused_if_blocked(text: str, found: list, name: str) -> list:
    """Pure logic. The items read, or SourceRefused when the page held nothing readable and was a block page."""
    low = str(text or "")[:200000].lower()
    if not found and ("captcha" in low or "access denied" in low or "are you a robot" in low):
        raise SourceRefused(f"{name} showed a block page")
    return found


def fetch_calls(src: Source, area: dict, get_text: GetText = _get) -> list[dict]:
    """EntryThingy's calls, kept to his states (it's nationwide)."""
    found = parse_calls(get_text(src.url), src.source_id)
    return [i for i in found if not area["states"] or i.get("state") in area["states"]]


def fetch_ff_state(src: Source, area: dict, get_text: GetText = _get) -> list[dict]:
    """FairsAndFestivals.net's page for each of his states."""
    out = []
    for state in area["states"]:
        text = get_text(src.url.format(ST=state, st=state.lower(), town="", words=""))
        out += _refused_if_blocked(text, parse_ff_state(text, src.source_id), src.name)
    return out


def fetch_ff_rss(src: Source, area: dict, get_text: GetText = _get) -> list[dict]:
    """FairsAndFestivals.net's newest events, kept to his states."""
    found = parse_ff_rss(get_text(src.url), src.source_id)
    return [i for i in found if not area["states"] or i.get("state") in area["states"]]


def fetch_jsonld(src: Source, area: dict, get_text: GetText = _get) -> list[dict]:
    """A site's search pages near each of his towns (one a town and event word), their JSON-LD Events; ones that
    aren't selling events by their words (a job fair) are left out."""
    if not area["state"] or not area["towns"]:
        return []
    out = []
    for town in area["towns"]:
        for words in src.words:
            url = src.url.format(ST=area["state"], st=area["state"].lower(), town=quote(_slug(town)), words=words)
            text = get_text(url)
            found = _refused_if_blocked(text, parse_jsonld(text, src.source_id), src.name)
            out += [i for i in found if kind_of(f"{i['name']} {i.get('summary', '')}")
                    and "job fair" not in i["name"].lower() and "career fair" not in i["name"].lower()]
    return out


def fetch_renfaire(src: Source, area: dict, get_text: GetText = _get) -> list[dict]:
    """The ren faire directory (every faire; distance keeps the near ones)."""
    return parse_renfaire(get_text(src.url), src.source_id)


def fetch_search(src: Source, area: dict, search: Optional[Callable] = None) -> list[dict]:
    """His own SearXNG with generic event words and his town and state only (DEC-0053's scrub on top); each result's
    own site named in its summary."""
    from urllib.parse import urlparse

    if search is None or not area["towns"]:
        return []
    out = []
    for words in src.words:
        found = search(f"{words} {area['towns'][0]} {area['state']}".strip())
        for r in (found or {}).get("results", []):
            link = _web(r.get("url") or r.get("link"))
            title = plain(r.get("title"), 200)
            snippet = plain(r.get("snippet") or r.get("content"), 600)
            if not link or not title or not kind_of(f"{title} {snippet}"):
                continue
            start, end = date_range(snippet)
            out.append(_raw(src.source_id, title, start=start, end=end, link=link, site=urlparse(link).netloc
                            .removeprefix("www."), summary=snippet, **details_of(snippet)))
    return out


def read_any(text: str, source_id: str) -> list[dict]:
    """Pure logic. Whatever a link gave: an iCal calendar, an RSS or Atom feed (each item an event by its own words),
    or a page's JSON-LD Events."""
    from core.good_news import parse_feed

    head = str(text or "")[:3000]
    if "BEGIN:VCALENDAR" in head:
        return parse_ical(text, source_id)
    if "<rss" in head or "<feed" in head:
        out = []
        for item in parse_feed(text, source_id):
            start, end = date_range(item.get("summary", ""))
            out.append(_raw(source_id, item["title"], start=start, end=end, link=item["link"],
                            summary=item.get("summary", ""), **details_of(item.get("summary", ""))))
        return out
    return parse_jsonld(text, source_id)


def fetch_own(src: Source, area: dict, get_text: GetText = _get) -> list[dict]:
    """His own feeds (`festival.feeds`), each read as iCal, a feed or an event page."""
    out = []
    for url in area["feeds"]:
        if _web(url):
            out += read_any(get_text(url), src.source_id)
    return out


ADAPTERS = {"calls_rss": fetch_calls, "ff_state": fetch_ff_state, "ff_rss": fetch_ff_rss, "jsonld": fetch_jsonld,
            "renfaire_geo": fetch_renfaire, "search": fetch_search, "own": fetch_own}


def sources_for(area: dict, skip=()) -> list[Source]:
    """The sources a run reads: the catalog, the search, and his own feeds when he has some; refused ones left out."""
    chosen = list(CATALOG) + [SEARCH] + ([OWN] if area.get("feeds") else [])
    return [s for s in chosen if s.source_id not in skip]


def run_sources(sources: list, area: dict, fetchers: dict, now: datetime) -> dict:
    """One run: each source through its kind's fetcher. Returns {at, items, refused: [ids], failed: [ids]}; one
    source down never stops the rest."""
    items, refused, failed = [], [], []
    for src in sources:
        fetch = fetchers.get(src.kind)
        if fetch is None:
            continue
        try:
            items += fetch(src, area)
        except SourceRefused:
            refused.append(src.source_id)
        except Exception as problem:  # noqa: BLE001 - a source that doesn't answer is tried next run
            log.info("Festival finder: %s didn't answer (%s)", src.source_id, problem)
            failed.append(src.source_id)
    return {"at": now.isoformat(timespec="seconds"), "items": items, "refused": refused, "failed": failed}


def locate(items: list, cache: dict, geocode: Optional[Callable], limit: int = GEOCODE_PER_RUN) -> dict:
    """Map points for items that have a town and state but none of their own, through `geocode(town, state)` (at most
    `limit` new towns; each answer, found or not, kept in `cache` under "town|ST"). Changes the items; returns the
    new cache entries."""
    new: dict = {}
    for item in items:
        if item.get("lat") is not None or not item.get("town") or not item.get("state"):
            continue
        key = f"{item['town'].lower()}|{item['state']}"
        if key not in cache and key not in new and geocode is not None and len(new) < limit:
            try:
                new[key] = geocode(item["town"], item["state"])
            except Exception:  # noqa: BLE001 - a town not found is a distance unknown
                new[key] = None
        point = cache.get(key, new.get(key))
        if point:
            item["lat"], item["lon"] = point[0], point[1]
            item["located"] = "town"
    return new


def geocode_town(town: str, state: str, fetch_json: Optional[Callable] = None) -> Optional[list]:
    """A town's map point through Open-Meteo's geocoding (core/weather.GEOCODE), only when one of that name is in
    that US state ([lat, lon]); None otherwise: a town found elsewhere is never taken for it."""
    from core import weather

    fetch_json = fetch_json or weather._fetch_json
    raw = fetch_json(weather.GEOCODE + "?" + urlencode({"name": town, "count": 10, "language": "en"}))
    wanted = US_STATES.get(state, "").lower()
    for r in raw.get("results") or []:
        if str(r.get("country_code", "")).upper() == "US" and str(r.get("admin1", "")).lower() == wanted:
            return [float(r["latitude"]), float(r["longitude"])]
    return None


# ------------------------------------------------------------------ scoring (pure)


def families_of(goods: list[str]) -> dict:
    """Pure logic. His goods by family ({fantasy: ["Oak wand", ...], ...}), from the words in their names."""
    out: dict = {}
    for name in goods:
        words = set(re.findall(r"[a-z]+", str(name).lower()))
        for family, keys in FAMILIES.items():
            if words & set(keys):
                out.setdefault(family, []).append(name)
    return out


def profile_from(goods: list[str], sales: list[dict], area: dict) -> dict:
    """Pure logic. What scoring needs: his goods' families, his area, each event's money a selling day before (by its
    series, from core/sales_insights.by_place), and his typical selling day (the mean of his market and event days'
    money a day; None before he has any)."""
    from core import sales_insights

    places = [p for p in sales_insights.by_place(sales)
              if p["place"] not in (sales_insights.DIRECT, sales_insights.ETSY, sales_insights.ORDERS)]
    per_day = {series(p["place"]): p for p in places if series(p["place"])}
    typical = round(sum(p["per_day"] for p in places) / len(places), 2) if places else None
    return {"families": families_of(goods), "goods": list(goods), "area": area, "past": per_day,
            "typical": typical}


def _goods_fit(kind: str, families: dict, vendor_types: list) -> tuple[float, str]:
    """Pure logic. How well an event of this kind fits his goods: points and the reason."""
    def some(family: str) -> str:
        """Two of his goods of this family, for the reason."""
        return ", ".join(families.get(family, [])[:2])

    if not families:
        return 0.0, "I don't know your goods yet (add your recipes or products), so I can't say how it fits them"
    if kind == "ren faire":
        if "fantasy" in families:
            return 25.0, f"a ren faire, and you make fantasy goods ({some('fantasy')})"
        if "wood" in families:
            return 10.0, f"a ren faire: handmade woodwork ({some('wood')}) suits its crowd"
        return 3.0, "a ren faire: your goods aren't its usual fantasy or period wares"
    if kind == "holiday market":
        best = next((f for f in ("fantasy", "wood", "baked") if f in families), next(iter(families)))
        return 18.0, f"a holiday market: shoppers buy gifts, like your {FAMILY_WORDS[best]} ({some(best)})"
    if kind == "craft fair":
        if "wood" in families or "fantasy" in families:
            best = "wood" if "wood" in families else "fantasy"
            return 15.0, f"a craft fair, for handmade {FAMILY_WORDS[best]} ({some(best)})"
        return 8.0, "a craft fair: handmade goods sell there"
    if kind == "art fair":
        if "wood" in families:
            return 10.0, f"an art fair: fine woodwork ({some('wood')}) fits one, though most are juried"
        return 3.0, "an art fair: they look for fine art and fine craft"
    if kind == "farmers market":
        if "plants" in families or "baked" in families:
            best = "plants" if "plants" in families else "baked"
            return 18.0, f"a farmers market, for your {FAMILY_WORDS[best]} ({some(best)})"
        if "wood" in families:
            return 4.0, "a farmers market: some take a woodworker"
        return 0.0, "a farmers market: your goods aren't its usual"
    if kind == "festival":
        crafts = any(str(v).lower() in ("craft", "art") for v in vendor_types)
        return (10.0, "a festival that takes craft vendors") if crafts else (6.0, "a festival: crowds that shop")
    return 0.0, "its listing doesn't say what kind of event it is"


def score(f: Festival, prof: dict, today: date) -> tuple[float, list[str]]:
    """Pure logic. A find's score and its reasons, one a point: fits his goods, distance against his radius, time
    until the application deadline (or that it's passed), how soon it is, what a day there brought before, the booth
    fee against his typical day, and its size; each unknown said as unknown."""
    points, why = 0.0, []
    fit, reason = _goods_fit(f.kind, prof.get("families") or {}, f.vendor_types)
    points += fit
    why.append(reason)
    radius = float(prof.get("area", {}).get("radius") or DEFAULT_RADIUS)
    if f.distance is None:
        why.append("distance unknown (no map point for it" + (" or no town set for you)" if
                                                               prof.get("area", {}).get("lat") is None else ")"))
    elif f.distance <= radius:
        points += round(20 * (1 - f.distance / radius), 1)
        why.append(f"{f.distance:g} miles from home, inside your {radius:g}")
    else:
        points -= 15
        why.append(f"{f.distance:g} miles from home, beyond your {radius:g}")
    deadline = _date(f.deadline)
    if deadline is None:
        why.append("application deadline not listed")
    elif deadline < today:
        points -= 30
        why.append(f"the application deadline passed ({deadline.isoformat()})")
    else:
        days = (deadline - today).days
        points += 5 if days <= 14 else 2
        why.append(f"applications close in {days} day{'s' if days != 1 else ''}" + (": apply soon" if days <= 14
                                                                                      else ""))
    start = _date(f.start)
    if start is None:
        why.append("dates not listed")
    elif 0 <= (start - today).days < 7 and f.status == "new":
        points -= 10
        why.append("it's this week: too soon to apply for most")
    past = (prof.get("past") or {}).get(series(f.name))
    typical = prof.get("typical")
    if past:
        lift = past["per_day"] - (typical or 0)
        points += max(-10.0, min(20.0, round(lift / max(typical or 1, 1) * 10, 1))) + 5
        why.append(f"you made {_money(past['per_day'])} a day there before"
                   + (f" (your typical day {_money(typical)})" if typical else ""))
    if f.fee is not None:
        if typical:
            share = f.fee / typical
            if share <= 0.25:
                points += 8
            elif share <= 0.5:
                points += 3
            elif share > 1:
                points -= 10
            why.append(f"booth fee {_money(f.fee)}, {round(100 * share)}% of your typical day ({_money(typical)})")
        else:
            why.append(f"booth fee {_money(f.fee)} (no selling days yet to weigh it against)")
    else:
        why.append("booth fee not listed")
    if f.attendance:
        points += 5 if f.attendance >= 10000 else 3 if f.attendance >= 2000 else 0
        why.append(f"about {f.attendance:,} visitors, by its listing")
    if f.juried:
        why.append("juried: you'd send photos of your work")
    return round(points, 1), why


def _money(x: float) -> str:
    """An amount in his currency (core.region.money)."""
    from core.region import money

    return money(x)


def _date(text: str) -> Optional[date]:
    """Pure logic. A date from YYYY-MM-DD, or None."""
    try:
        return date.fromisoformat(str(text or "")[:10])
    except ValueError:
        return None


# ------------------------------------------------------------------ the store


class FestivalBook:
    """The household's selling-event finds (festivals.json, sealed, written atomically so undo can restore it), the
    sources that refused, when the sources were last read, and the towns already located, under the epistemic
    contract (EPISTEMIC)."""

    EPISTEMIC = {"record": Festival, "source": "source_name", "at": "first_seen", "how": "observed",
                 "checked": "last_seen"}

    def __init__(self, context, data_dir: Optional[Path] = None) -> None:
        """Points at the household's file (data/ by default) and loads it."""
        self.context = context
        self.data_dir = Path(data_dir) if data_dir is not None else _DATA_DIR
        self._file = self.data_dir / _FILE
        self._load()

    def _load(self) -> None:
        """Reads the finds (known fields only), refused sources, last run and located towns; an unreadable file is
        logged, reported and starts empty."""
        self.festivals: list[Festival] = []
        self.refused: list[str] = []
        self.last_run = ""
        self.located: dict = {}
        if not self._file.exists():
            return
        try:
            raw = json.loads(open_text(self._file))
            known = Festival.__dataclass_fields__
            self.festivals = [Festival(**{k: v for k, v in d.items() if k in known}) for d in raw.get("festivals", [])]
            self.refused = [str(s) for s in raw.get("refused", [])]
            self.last_run = str(raw.get("last_run", ""))
            self.located = dict(raw.get("located") or {})
        except (ValueError, OSError, TypeError, AttributeError):
            log.exception("festivals.json unreadable — starting empty.")
            notify_data_corruption(self.context, _FILE)

    def reload(self) -> None:
        """Reads the file again (after undo restored it)."""
        self._load()

    def _save(self) -> None:
        """Writes everything atomically, sealed (where the events he's going to be at say where he'll be)."""
        self.data_dir.mkdir(parents=True, exist_ok=True)
        atomic_write_text(self._file, seal(json.dumps({"festivals": [asdict(f) for f in self.festivals],
                                                       "refused": self.refused, "last_run": self.last_run,
                                                       "located": self.located}, indent=2)))

    def get(self, festival_id: str) -> Optional[Festival]:
        """The find with this id, or None."""
        return next((f for f in self.festivals if f.festival_id == festival_id), None)

    def find(self, words: str) -> Optional[Festival]:
        """The find a few words name: its id, else the only one whose name holds every word (the best scored one when
        several do and he's still deciding on only one)."""
        found = self.get(str(words or "").strip())
        if found is not None:
            return found
        wanted = set(series(words).split())
        if not wanted:
            return None
        some = [f for f in self.festivals if wanted <= set(series(f.name).split())]
        if len(some) == 1:
            return some[0]
        live = [f for f in some if f.status in OPEN + ("accepted",)]
        return live[0] if len(live) == 1 else None

    def set_status(self, festival_id: str, status: str, **fields) -> Festival:
        """Sets a find's status (and any of its other fields given); ValueError for an unknown find or status."""
        found = self.get(festival_id)
        if found is None:
            raise ValueError("That event isn't in your finds any more.")
        if status not in STATUSES:
            raise ValueError(f"An event is one of: {', '.join(STATUSES)}.")
        found.status, found.status_at = status, datetime.now().isoformat(timespec="seconds")
        for name, value in fields.items():
            if name not in Festival.__dataclass_fields__ or name in ("festival_id", "key"):
                raise ValueError(f"An event has no '{name}'.")
            setattr(found, name, value)
        self._save()
        return found

    def ingest(self, result: dict, prof: dict, now: Optional[datetime] = None) -> list[Festival]:
        """Takes a run's result into the store: each raw item a find (one per event: its series and start date, else
        its link; a second source's listing fills what the first didn't say and is named in `also_from`), its
        distance from home when both map points are known, scored; refused sources and the run's time kept, new
        located towns kept. Returns the finds that are new."""
        from core.world_intel import dedupe_key

        now = now or datetime.now()
        stamp = now.isoformat(timespec="seconds")
        area = prof.get("area") or {}
        self.refused = sorted(set(self.refused) | set(result.get("refused", [])))
        self.located.update(result.get("located") or {})
        self.last_run = result.get("at") or stamp
        by_key = {f.key: f for f in self.festivals}
        new = []
        for item in result.get("items", []):
            name = str(item.get("name") or "").strip()
            if not name:
                continue
            start = day_of(item.get("start"))
            key = f"{series(name)}|{start}" if start or not item.get("link") else dedupe_key(item)
            fest = by_key.get(key)
            if fest is None and item.get("link"):
                fest = next((f for f in self.festivals if f.link and dedupe_key({"link": f.link}) ==
                             dedupe_key(item)), None)
            if fest is not None:
                self._merge(fest, item, stamp)
                continue
            fest = Festival(uuid.uuid4().hex[:10], key, name[:200], first_seen=stamp, last_seen=stamp,
                            source_id=str(item.get("source", "")), source_name=source_name(item.get("source", "")))
            self._merge(fest, item, stamp)
            if item.get("site"):
                fest.source_name = f"{fest.source_name} ({item['site']})"
            self.festivals.append(fest)
            by_key[key] = fest
            new.append(fest)
        for fest in self.festivals:
            if fest.distance is None and fest.lat is not None and area.get("lat") is not None:
                fest.distance = miles(area["lat"], area["lon"], fest.lat, fest.lon)
        self.rescore(prof, now.date(), save=False)
        self._save()
        return new

    @staticmethod
    def _merge(fest: Festival, item: dict, stamp: str) -> None:
        """Fills a find's unknowns from a raw item (never overwrites what's known), its kind from its words when no
        source said, and notes the item's source when it's another."""
        fest.last_seen = stamp
        src = str(item.get("source", ""))
        if src and src != fest.source_id and source_name(src) not in fest.also_from:
            fest.also_from.append(source_name(src))
        for name in ("start", "end", "venue", "town", "state", "apply_link", "deadline", "summary", "link"):
            value = item.get(name)
            if value and not getattr(fest, name):
                setattr(fest, name, day_of(value) if name in ("start", "end", "deadline") else str(value)[:1500])
        for name in ("lat", "lon", "fee", "juried", "attendance"):
            if item.get(name) is not None and getattr(fest, name) is None:
                setattr(fest, name, item[name])
        if item.get("vendor_types") and not fest.vendor_types:
            fest.vendor_types = list(item["vendor_types"])
        if not fest.kind:
            fest.kind = item.get("kind") or kind_of(f"{fest.name} {fest.summary}")

    def rescore(self, prof: dict, today: date, save: bool = True) -> int:
        """Scores every find still open against his goods, area and sales as they are now. Returns how many changed."""
        changed = 0
        for f in self.festivals:
            if f.status not in OPEN:
                continue
            points, why = score(f, prof, today)
            if (points, why) != (f.score, f.why):
                f.score, f.why = points, why
                changed += 1
        if changed and save:
            self._save()
        return changed

    def sweep(self, today: date) -> int:
        """Events that are over: an open one becomes past; a past or set-aside one nobody accepted is let go after
        KEEP_PAST_DAYS. Returns how many changed; saves when any did."""
        changed = 0
        keep = []
        for f in self.festivals:
            last = _date(f.end) or _date(f.start)
            if last is not None and last < today and f.status in OPEN:
                f.status, f.status_at = "past", today.isoformat()
                changed += 1
            if last is not None and f.status in ("past", "not_for_me", "declined") and \
                    (today - last).days > KEEP_PAST_DAYS:
                changed += 1
                continue
            keep.append(f)
        self.festivals = keep
        if changed:
            self._save()
        return changed

    def due(self, now: datetime, hours: int = RUN_HOURS) -> bool:
        """Whether the sources should be read again: never read, or `hours` since the last read."""
        last = _parse(self.last_run)
        return last is None or now - last >= timedelta(hours=hours)

    def mark(self, offered=(), notes=(), now: Optional[datetime] = None) -> None:
        """Notes which finds were offered to the gate, and which deadline or day notes were given ((id, note)), so
        none goes twice."""
        stamp = (now or datetime.now()).isoformat(timespec="seconds")
        for f in self.festivals:
            if f.festival_id in set(offered):
                f.offered_at = stamp
        for festival_id, note in notes:
            f = self.get(festival_id)
            if f is not None and note not in f.noted:
                f.noted.append(note)
        if offered or notes:
            self._save()


def _parse(iso: str) -> Optional[datetime]:
    """Pure logic. A naive datetime from ISO text, or None."""
    try:
        when = datetime.fromisoformat(str(iso or "").replace("Z", "+00:00"))
    except ValueError:
        return None
    return when.astimezone().replace(tzinfo=None) if when.tzinfo is not None else when


# ------------------------------------------------------------------ telling him


def when_text(f: Festival) -> str:
    """Pure logic. Its dates in words ("2026-12-11 to 2026-12-13"), or that they aren't listed."""
    if not f.start:
        return "dates not listed"
    return f.start + (f" to {f.end}" if f.end and f.end != f.start else "")


def where_text(f: Festival) -> str:
    """Pure logic. Where it is and how far ("Springfield, IL, 42 miles"), each unknown said."""
    town = ", ".join(x for x in (f.town, f.state) if x) or "place not listed"
    return f"{town}, " + (f"{f.distance:g} miles" if f.distance is not None else "distance unknown")


def line_for(f: Festival) -> str:
    """Pure logic. One find in a sentence: name, kind, when, where, deadline and fee when listed, and its source."""
    bits = [f"{f.name} ({f.kind or 'event'}): {when_text(f)}, {where_text(f)}"]
    if f.deadline:
        bits.append(f"apply by {f.deadline}")
    if f.fee is not None:
        bits.append(f"booth {_money(f.fee)}")
    also = f", also {', '.join(f.also_from[:2])}" if f.also_from else ""
    return "; ".join(bits) + f" (from {f.source_name}{also})"


def _pending(book: FestivalBook, today: date, limit: int = 6) -> list[tuple]:
    """What's waiting to be said: (Candidate, festival_id or "", note or "") for strong new finds not offered yet
    (best first, at most `limit`), deadlines 14 and 3 days ahead on ones he marked interested, and the morning of an
    accepted one."""
    from core.communication_gate import TIMELY, Candidate

    out = []
    fresh = [f for f in book.festivals if f.status == "new" and not f.offered_at and f.score >= STRONG
             and (_date(f.start) is None or _date(f.start) >= today)]
    for f in sorted(fresh, key=lambda f: -f.score)[:limit]:
        reason = f.why[0] if f.why else ""
        out.append((Candidate(topic=TOPIC_FIND, title=f"Vendor spot: {f.name}"[:120],
                              message=f"{when_text(f)}, {where_text(f)}. From {f.source_name}. "
                                      f"{reason[:1].upper() + reason[1:]}.".strip(),
                              urgency=TIMELY, source="festivals", fingerprint=f"festival:{f.key}"), f.festival_id, ""))
    for f in book.festivals:
        deadline = _date(f.deadline)
        if f.status == "interested" and deadline is not None and deadline >= today:
            days = (deadline - today).days
            for n in DEADLINE_NOTES:
                note = f"deadline:{n}"
                if days <= n and note not in f.noted and (n == min(DEADLINE_NOTES) or days > min(DEADLINE_NOTES)):
                    out.append((Candidate(topic=TOPIC_DEADLINE, title=f"Apply to {f.name}"[:120],
                                          message=f"Vendor applications for {f.name} close in {days} day"
                                                  f"{'s' if days != 1 else ''} ({f.deadline})."
                                                  + (f" Apply: {f.apply_link or f.link}." if f.apply_link or f.link
                                                     else "") + f" From {f.source_name}.",
                                          urgency=TIMELY, source="festivals",
                                          fingerprint=f"festival-deadline:{f.key}:{n}"), f.festival_id, note))
                    break
        if f.status == "accepted" and f.start == today.isoformat() and "day" not in f.noted:
            out.append((Candidate(topic=TOPIC_DAY, title=f"Today: {f.name}"[:120],
                                  message=f"You're vending at {f.name} today. Open its market day when you set up, "
                                          "and tap what sells.", urgency=TIMELY, source="festivals",
                                  fingerprint=f"festival-day:{f.key}"), f.festival_id, "day"))
    return out


def offers(context, now: Optional[datetime] = None) -> list:
    """The communication gate's candidates now: strong new finds, application deadlines 14 and 3 days ahead on ones
    he marked interested, and the morning of one he was accepted to. Reads only; `tick` offers them and notes them."""
    book = getattr(context, "festivals", None)
    if book is None:
        return []
    return [c for c, _f, _n in _pending(book, (now or datetime.now()).date())]


# ------------------------------------------------------------------ his goods and sales (read only)


def goods_of(context) -> list[str]:
    """His goods' names: his craft recipes' (with their categories) and his products'."""
    out = []
    recipes = getattr(context, "craft_recipes", None)
    products = getattr(context, "products", None)
    try:
        for r in recipes.all_recipes() if recipes is not None else []:
            out.append(f"{r.name} {getattr(r, 'category', '') or ''}".strip())
        for p in products.all_products() if products is not None else []:
            out.append(f"{p.name} {getattr(p, 'category', '') or ''}".strip())
    except Exception:  # noqa: BLE001 - goods that can't be read are no goods known
        log.exception("Festival finder: his goods couldn't be read")
    return list(dict.fromkeys(out))


def profile(context, today: Optional[date] = None) -> dict:
    """Scoring's view of him now (profile_from): his goods, his area, and his sales over the last year."""
    from core import sales_insights

    today = today or date.today()
    try:
        sales = sales_insights.rows(context, today)
    except Exception:  # noqa: BLE001 - sales that can't be read never stop the finder
        log.exception("Festival finder: his sales couldn't be read")
        sales = []
    return profile_from(goods_of(context), sales, area_of(context))


# ------------------------------------------------------------------ the worker thread


class Runner:
    """Reads the sources on one worker thread that only reads the web (and locates towns); `collect()` hands the
    result back on the caller's thread, where the store is changed (World Intelligence's pattern)."""

    def __init__(self) -> None:
        """Nothing running."""
        self._lock = threading.Lock()
        self._thread: Optional[threading.Thread] = None
        self._done: Optional[dict] = None

    def busy(self) -> bool:
        """Whether a run is still going."""
        return self._thread is not None and self._thread.is_alive()

    def start(self, sources: list, area: dict, fetchers: dict, now: datetime, located: dict,
              geocode: Optional[Callable] = None) -> bool:
        """Starts a run over these sources for this area; False when one is already going or there's nothing to
        read."""
        if self.busy() or not sources:
            return False
        area, located = dict(area), dict(located)

        def work() -> None:
            """The thread: every source read, towns located; the result kept for collect()."""
            try:
                result = run_sources(sources, area, fetchers, now)
                result["located"] = locate(result["items"], located, geocode)
            except Exception:  # noqa: BLE001 - a run that fails tries again next time
                log.exception("Festival finder: the run failed")
                result = {"at": now.isoformat(timespec="seconds"), "items": [], "refused": [], "failed": []}
            with self._lock:
                self._done = result

        self._thread = threading.Thread(target=work, name="festival-finder", daemon=True)
        self._thread.start()
        return True

    def collect(self) -> Optional[dict]:
        """The finished run's result (once), or None while it runs or when there's none."""
        with self._lock:
            done, self._done = self._done, None
        return done


_runners: dict = {}


def runner_for(book: FestivalBook) -> Runner:
    """The one Runner for a household's folder."""
    return _runners.setdefault(str(book.data_dir), Runner())


def live_fetchers(context) -> dict:
    """The adapters wired to the real web; the search through his own SearXNG (core/online_lookup.search)."""
    from core import online_lookup

    def search(words: str) -> dict:
        """His SearXNG's results, or none when it isn't running."""
        try:
            return online_lookup.search(context, words, limit=10)
        except online_lookup.LookupUnavailable:
            return {"results": []}

    fetchers = {kind: fn for kind, fn in ADAPTERS.items() if kind != "search"}
    fetchers["search"] = lambda src, area: fetch_search(src, area, search=search)
    return fetchers


def _start(context, book: FestivalBook, now: datetime, fetchers: Optional[dict], geocode: Optional[Callable]) -> bool:
    """Starts a read of the sources on the worker thread (never online from a test run without its own fetchers)."""
    if fetchers is None and os.environ.get("PYTEST_CURRENT_TEST"):
        return False
    area = area_of(context)
    return runner_for(book).start(sources_for(area, skip=book.refused), area, fetchers or live_fetchers(context),
                                  now, book.located, geocode if fetchers is not None else (geocode or geocode_town))


def tick(context, now: Optional[datetime] = None, fetchers: Optional[dict] = None,
         geocode: Optional[Callable] = None) -> list[Festival]:
    """The job (core/background_jobs.py, every 10 minutes): when it's on, collect a finished read into the store
    (scored), let over events go past, re-score what's open, offer what's waiting through the gate (noted so nothing
    goes twice), then start the day's read on the worker thread when it's due. Returns the new finds collected."""
    book = getattr(context, "festivals", None)
    if book is None or not is_on(context):
        return []
    now = now or datetime.now()
    today = now.date()
    done = runner_for(book).collect()
    prof = profile(context, today)
    new = book.ingest(done, prof, now) if done else []
    book.sweep(today)
    book.rescore(prof, today)
    pending = _pending(book, today)
    gate = getattr(context, "communication", None)
    if pending and gate is not None:
        gate.offer_batch([c for c, _f, _n in pending], now)
        book.mark(offered=[f for c, f, n in pending if not n], notes=[(f, n) for c, f, n in pending if n], now=now)
    if book.due(now):
        _start(context, book, now, fetchers, geocode)
    return new


# ------------------------------------------------------------------ an event he shares


def add_shared(context, link: str, name: str = "", when: str = "", get_text: Optional[GetText] = None) -> Festival:
    """An event he shared (a Facebook event, an organizer's page, a ZAPP listing): the page read for JSON-LD or iCal
    when it lets a program read it, else what he typed (its name, and its date when he gave one) kept with the link,
    the rest said as unknown. ValueError without a web link, or with neither a readable page nor a name."""
    book = getattr(context, "festivals", None)
    if book is None:
        raise ValueError("The festival finder isn't on this MIA.")
    link = _web(link)
    if not link:
        raise ValueError("Share the event's web link (https://...).")
    found: list = []
    if get_text is not None or not os.environ.get("PYTEST_CURRENT_TEST"):
        try:
            found = read_any((get_text or _get)(link), SHARED.source_id)
        except SourceRefused:
            found = []
        except Exception as problem:  # noqa: BLE001 - a page that doesn't answer is a page not read
            log.info("Festival finder: %s didn't answer (%s)", link, problem)
            found = []
    item = dict(found[0]) if found else {}
    if not item and not str(name or "").strip():
        raise ValueError("I couldn't read that page (Facebook only shows events to people signed in): tell me the "
                         "event's name, and its date if you know it.")
    item["source"] = SHARED.source_id
    item["link"] = item.get("link") or link
    if str(name or "").strip():
        item["name"] = plain(name, 200)
    if day_of(when):
        item["start"] = day_of(when)
    result = {"at": datetime.now().isoformat(timespec="seconds"), "items": [item]}
    area = area_of(context)
    if item.get("lat") is None and item.get("town") and item.get("state") and get_text is None \
            and not os.environ.get("PYTEST_CURRENT_TEST"):
        result["located"] = locate(result["items"], book.located, geocode_town)
    new = book.ingest(result, profile(context), datetime.now())
    return new[0] if new else book.find(item["name"]) or book.festivals[-1]


# ------------------------------------------------------------------ asked


def _kind_asked(words: str) -> str:
    """Pure logic. The kind of event his words ask for ("ren faires near me" -> "ren faire"), or "" for any."""
    low = str(words or "").lower()
    for kind, pattern in (("ren faire", r"ren ?fair|renaissance|medieval"), ("holiday market", r"holiday|christmas"),
                          ("farmers market", r"farmers"), ("craft fair", r"craft"), ("art fair", r"art fair|art show")):
        if re.search(pattern, low):
            return kind
    return ""


def say(context, words: str = "", today: Optional[date] = None) -> str:
    """Answers "find festivals / ren faires / craft fairs near me" (the best open finds of that kind within his
    radius or of unknown distance, each with its source) and "any vendor deadlines coming up?" (ones he marked
    interested or applied to, deadlines in the next 30 days, soonest first). Starts a read when the last is old."""
    today = today or date.today()
    book = getattr(context, "festivals", None)
    if book is None:
        return "The festival finder isn't on this MIA."
    if not is_on(context):
        return ("The festival finder is off. Switch it on (say \"turn on the festival finder\") and I'll read the "
                "event listings and vendor calls once a day, sending only event words and your town.")
    area = area_of(context)
    low = str(words or "").lower()
    if "deadline" in low or "due" in low:
        mine = [f for f in book.festivals if f.status in ("interested", "applied", "new") and _date(f.deadline)
                and 0 <= (_date(f.deadline) - today).days <= 30]
        mine.sort(key=lambda f: (f.status == "new", f.deadline))
        if not mine:
            unknown = [f.name for f in book.festivals if f.status == "interested" and not f.deadline]
            extra = f" These don't list a deadline: {', '.join(unknown[:3])}." if unknown else ""
            return "No vendor application deadlines in the next 30 days on your events." + extra
        lines = [f"{f.name}: applications close {f.deadline} ({(_date(f.deadline) - today).days} days)"
                 + (", you marked it interested" if f.status == "interested" else ", you've applied"
                    if f.status == "applied" else ", a new find") + f" (from {f.source_name})" for f in mine[:5]]
        return "Vendor deadlines coming up: " + "; ".join(lines) + "."
    kind = _kind_asked(low)
    radius = area["radius"]
    near = [f for f in book.festivals if f.status in ("new", "interested") and (not kind or f.kind == kind)
            and (f.distance is None or f.distance <= radius)
            and (_date(f.start) is None or _date(f.start) >= today)]
    near.sort(key=lambda f: (f.distance is None, -f.score))
    started = ""
    if book.due(datetime.now(), ASK_HOURS) and not runner_for(book).busy():
        if _start(context, book, datetime.now(), None, None):
            started = " I'm reading the listings again now; ask me again in a few minutes for anything new."
    home = "" if area["lat"] is not None else (" I don't know your town yet, so distances are unknown: tell me your "
                                               "town for the weather and I'll use it.")
    what = f"{kind}s" if kind else "selling events"
    if not near:
        return f"No {what} found within {radius:g} miles yet." + started + home
    shown = near[:5]
    return (f"The best {what} within {radius:g} miles (or distance unknown): "
            + "; ".join(line_for(f) for f in shown) + "." + started + home
            + (f" {len(book.refused)} source{'s' if len(book.refused) != 1 else ''} turned me away and wait for "
               "you: switch the finder on again to retry." if book.refused else ""))
