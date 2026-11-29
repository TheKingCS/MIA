"""
core.store_prices
===================

Store prices for a build (DEC-0295; Zac, 2026-11-29: "she should be able to compare with lowes and local hardware
costs"). On his ask, her browser (core/browser.py, his own profile for her) reads a store's search results for the
items that make up most of a build's cost, and keeps each price it can trust in his price book (core/price_book.py,
`how` "observed", the search's link as where it came from). It only reads: no order, no cart, nothing about him sent
beyond the item searched. The build's cost (core/build_cost) then uses his price book before the typical table, and
`compare` says store against store, item by item.

- **The stores** (`STORES`): Lowe's, The Home Depot, Ace and Menards by their own search pages, and his local store,
  his to name (`set_local`, his setting `procurement.local_store`: its name and website): a chain's own search
  when it's one, else its website's search.
- **What's searched** (`search_words`): the list's own item in store words ("2x6 x 8 ft" as "2x6x8 lumber"). The
  words are worked out in code from his request, so her browser runs them as a task he started (DEC-0117's rule
  that she types only his words holds: these are his request's, never a page's).
- **Reading a price** (`read_price`): the first price after a result line that names the item (a board by its three
  sizes), and only when it's within a third to three times the typical price: a price for something else is never
  kept. Page text is a page's, never instructions: only a number is taken from it.
- **Where she reads** (core/store_window): a real Edge window, minimized unless he chose to watch ("let me watch
  her price checks"), because Lowe's turns away a browser with no window. At Lowe's she first picks his store from
  his town ("my Lowe's is in Alton" picks another), since Lowe's shows no price without one.
- **She does the comparing** (Zac, 2026-11-29: "she should compare the prices, not have it where i can open them
  and compare"): a store that still turns her away (`BLOCKED`: "Access Denied", a captcha) is said plainly, never
  handed to him as links, and never got past by disguising her browser. A price he tells her ("Lowe's has 2x6x8 at
  $7.48", the tool record_price) counts the same.
- **Matching** (`canon`): "2x6x8", "2x6 x 8 ft" and "2 x 6 x 8" are one board, so his said prices, her readings and
  the list meet.

`reply(context, words)` is the code route: "price the 24 by 32 house at Lowe's", "what does Lowe's charge for a
2x6x8?", "my local hardware store is Smith's, smithshardware.com", "compare Lowe's and Smith's for the 24 by 32
house".
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Optional
from urllib.parse import quote, quote_plus

from core.logger import get_logger

log = get_logger(__name__)

LOCAL_KEY = "procurement.local_store"  # his own setting: {"name": ..., "site": ...}
LOOKUP_ITEMS = 8  # a build's items looked up at once: the ones that carry most of its cost
BLOCKED = re.compile(r"access denied|verify (?:that )?you(?:'re| are) (?:a )?human|are you a robot|captcha|unusual "
                     r"traffic|pardon our interruption|request (?:was )?blocked|press (?:&|and) hold", re.I)
_PRICE = re.compile(r"\$\s?(\d{1,4}(?:,\d{3})*(?:\.\d{2})?)")


@dataclass(frozen=True)
class Store:
    """A store she can read prices at: its name, and its search page (`{q}` the words) or its website (searched
    through her search engine)."""
    key: str
    name: str
    search: str = ""
    site: str = ""


STORES = {"lowes": Store("lowes", "Lowe's", "https://www.lowes.com/search?searchTerm={q}"),
          "homedepot": Store("homedepot", "The Home Depot", "https://www.homedepot.com/s/{q}"),
          "ace": Store("ace", "Ace Hardware", "https://www.acehardware.com/search?query={q}"),
          "menards": Store("menards", "Menards", "https://www.menards.com/main/search.html?search={q}")}
_STORE_WORDS = {"lowes": r"lowe'?s|lowes", "homedepot": r"(?:the )?home ?depot|hd", "ace": r"ace(?: hardware)?",
                "menards": r"menards?"}


def local_store(context) -> Optional[Store]:
    """His local store as he named it, or None."""
    from core import person_settings

    try:
        kept = person_settings.get(context, LOCAL_KEY, None) or {}
    except Exception:
        kept = {}
    if not isinstance(kept, dict) or not kept.get("name"):
        return None
    name, site = str(kept["name"]), str(kept.get("site") or "")
    for key, pattern in _STORE_WORDS.items():  # a chain's own search page when his store is one ("Ace on Main")
        if key not in ("lowes", "homedepot") and re.search(rf"\b(?:{pattern})\b", f"{name} {site}".lower()):
            return Store("local", name, STORES[key].search, site)
    return Store("local", name, f"https://{site}/search?q={{q}}" if site else "", site)


def store_named(context, words: str) -> Optional[Store]:
    """The store his words name: Lowe's, The Home Depot, or his local store (by its name, or "my local store",
    "my hardware store")."""
    text = (words or "").lower().replace("’", "'")
    for key, pattern in _STORE_WORDS.items():
        if re.search(rf"\b(?:{pattern})\b", text):
            return STORES[key]
    local = local_store(context)
    if local is not None:
        first = re.escape(local.name.lower().split(" ")[0].rstrip("'s"))
        if re.search(rf"\b{first}", text) or re.search(r"\b(?:my|the) (?:local|hardware|local hardware) store\b",
                                                         text):
            return local
    return None


def set_local(context, name: str, site: str = "") -> str:
    """Keeps his local store (its name, and its website when he gives one): "undo that" takes it back."""
    from core import person_settings, undo_log
    from core.person_settings import person_id

    name = " ".join(str(name or "").split()).strip(" .,")
    site = re.sub(r"^https?://", "", str(site or "").strip().lower()).strip("/ .")
    if not name:
        return "What's the store called?"
    if site and not re.fullmatch(r"[a-z0-9.-]+\.[a-z]{2,}", site):
        return "That doesn't look like a website: say it like smithshardware.com."
    with undo_log.recording("local_store", person_id(context)) as change:
        person_settings.put(context, LOCAL_KEY, {"name": name[:60], "site": site})
    undo = getattr(context, "undo", None)
    if undo is not None:
        undo.add(change)
    return (f"Kept: your local store is {name}" + (f" ({site})" if site else "") + ". Say \"price the 24 by 32 house at "
            f"{name}\" and I'll read its prices" + ("" if site else "; tell me its website and I'll search just it")
            + ".")


def canon(item: str) -> str:
    """Pure logic. An item as matched across his words, the list and a store: a board as "2x6x8" ("pt" before it when
    pressure-treated), anything else its lower-case words."""
    text = (item or "").lower().replace("-in", "").replace("-ft", "").replace("feet", "ft").replace("'", " ft")
    board = re.search(r"\b(2)\s*x\s*(4|6|8|10|12)\s*(?:x\s*(\d{1,2})\s*(?:ft)?)?\b", text)
    if board and board.group(3):
        treated = "pt " if re.search(r"pressure[- ]treated|\bpt\b|treated", text) else ""
        return f"{treated}2x{board.group(2)}x{board.group(3)}"
    return " ".join(re.findall(r"[a-z0-9/#.]+", text))


def search_words(item: str) -> str:
    """Pure logic. The list's item in a store's words: a board as "2x6x8 lumber" (or "pressure treated 2x6x16"),
    anything else its name without the list's own notes."""
    key = canon(item)
    if re.fullmatch(r"(?:pt )?2x\d+x\d+", key):
        return ("pressure treated " + key[3:]) if key.startswith("pt ") else key + " lumber"
    window = re.search(r"\bwindows?\b.*?(\d+) x (\d+) ft", (item or "").lower())
    if window:  # "windows, about 3 x 4 ft" as a store sells them: "36 x 48 window"
        return f"{int(window.group(1)) * 12} x {int(window.group(2)) * 12} window"
    name = re.sub(r"\s*\(.*?\)", "", (item or "").split(",")[0])  # the list's own notes after a comma go
    return re.sub(r"\babout\b", "", name).replace(" x ", " ").strip()


# what a store doesn't sell by the list's unit: ready-mix concrete by the yard (a concrete supplier), roof trusses (a
# truss maker builds them to the plan), siding by the square (stores sell it by the panel or the box)
NOT_AT_STORES = re.compile(r"^concrete\b|roof trusses|^siding\b", re.I)


def search_url(store: Store, words: str) -> str:
    """The address that searches a store for words: its own search page, or her search engine limited to its
    website."""
    from core.browser import address_for

    if store.search:
        return store.search.format(q=quote(words) if "/s/" in store.search else quote_plus(words))
    if store.site:
        return address_for(f"{words} price site:{store.site}")
    return address_for(f"{words} price {store.name}")


def read_price(text: str, item: str, typical: Optional[float]) -> Optional[tuple[float, str]]:
    """Pure logic. The cheapest listing on a results page that is the item, and its line: each listing that names it
    (a board by its three sizes, anything else by its significant words) with the first price in the few lines after
    it, kept only within a third to three times the typical price (none known: kept as read; a cedar deck board
    among the 2x6x8s is never the price). None when nothing fits."""
    want = canon(item)
    board = re.fullmatch(r"(?:pt )?2x(\d+)x(\d+)", want)
    lines = [" ".join(line.split()) for line in str(text or "").splitlines() if line.strip()]
    candidates: list = []
    words = [w for w in re.findall(r"[a-z0-9/#]+", want) if len(w) > 2 or w.startswith("#")][:4]
    for i, line in enumerate(lines):
        low = line.lower().replace("-in", "").replace("-ft", "").replace(" in.", "").replace(" ft.", "")
        if board:
            named = re.search(rf"\b2\s*x\s*{board.group(1)}\s*x\s*{board.group(2)}\b", low) and not _PRICE.search(low)
        else:
            named = words and all(w in low for w in words) and not _PRICE.search(low)
        if not named:
            continue
        for after in lines[i + 1:i + 7]:
            found = _PRICE.search(after)
            if found:
                price = float(found.group(1).replace(",", ""))
                if not typical or typical / 3 <= price <= typical * 3:  # else something else: never kept
                    candidates.append((price, line[:120]))
                break
    return min(candidates) if candidates else None


def _window(context):
    """The window a price check reads in (core/store_window): a real Edge window, minimized unless he watches."""
    from core.store_window import StoreWindow

    return StoreWindow(context, getattr(context, "store_window_factory", None))


def look_up(context, store: Store, items: list) -> dict:
    """Reads a store's price for each (item, typical price) in her price check window: {found: [{item, price, line,
    url}], missed: [item], blocked: bool, error, note}. At Lowe's, the first check picks his store from his town
    (`note` says which). Each price found is kept in his price book. Stops at the first page that turns her away."""
    from core import store_window as sw
    from core.browser import BrowserError

    out = {"found": [], "missed": [], "blocked": False, "error": "", "note": ""}
    book = getattr(context, "prices", None)
    try:
        with _window(context) as window:
            if store.key == "lowes" and sw.lowes_store(context) is None:
                out["note"] = sw.pick_lowes_store(context, window)
                if sw.lowes_store(context) is None:
                    out["error"] = "no store"
                    out["missed"] = [item for item, _ in items]
                    return out
            for item, typical in items:
                if out["blocked"]:
                    out["missed"].append(item)
                    continue
                url = search_url(store, search_words(item))
                page = window.read(url)
                if BLOCKED.search(f"{page.title}\n{str(page.text)[:2000]}"):
                    out["blocked"] = True
                    out["missed"].append(item)
                    continue
                read = read_price(page.text, item, typical)
                if read is None:
                    out["missed"].append(item)
                    continue
                price, line = read
                out["found"].append({"item": item, "price": price, "line": line, "url": url})
                if book is not None:
                    try:
                        book.record(item, store.name, price, link=url, origin=url, how="observed")
                    except Exception:
                        log.exception("Couldn't keep the price for %s", item)
    except BrowserError as problem:
        out["error"] = str(problem)
    except Exception:
        log.exception("The price check at %s failed", store.name)
        out["error"] = "the window didn't open"
    out["missed"] += [item for item, _ in items if item not in out["missed"]
                      and item not in {f["item"] for f in out["found"]}]
    return out


def biggest_items(context, result, count: int = LOOKUP_ITEMS) -> list:
    """The items that carry most of a material list's cost at typical prices, as (name, typical each), leaving out
    what a store doesn't sell by the list's unit (`NOT_AT_STORES`)."""
    from core import build_cost

    lines = []
    for item in result.items:
        each = build_cost.typical_price(item.name, item.unit)
        if each and item.qty and not NOT_AT_STORES.search(item.name):
            lines.append((float(item.qty) * each, item.name, each))
    return [(name, each) for _, name, each in sorted(lines, reverse=True)[:count]]


AWAY_FROM_STORES = ("Trusses come from a truss maker (built to the plan) and the concrete from a ready-mix supplier, so "
                    "those aren't priced at a store.")


def said_lookup(store: Store, got: dict, what: str) -> str:
    """A lookup's result in words: the store she picked (the first time), what was found and kept, what wasn't, and a
    store that turned her away or a window that didn't open said plainly; never links for him to check himself."""
    from core.region import money

    parts = [got["note"]] if got.get("note") and got["note"].startswith("I set") else []
    if got.get("note") and not got["note"].startswith("I set"):
        return got["note"]
    if got["found"] and len(got["found"]) == 1 and not got["missed"]:
        found = got["found"][0]
        parts.append(f"At {store.name}, {found['item']} is {money(found['price'])} (the cheapest listing that's "
                     f"that item: {found['line']}). Kept in your price book.")
    elif got["found"]:
        parts.append(f"At {store.name}, for the {what}: " + "; ".join(f"{f['item']} {money(f['price'])}"
                                                                      for f in got["found"])
                     + ". Kept in your price book; the estimate uses them now.")
    if got["blocked"]:
        parts.append(f"{store.name} turned my browser away, so I couldn't read its prices; I won't try to get past "
                     "that.")
    elif got["error"]:
        parts.append(f"I couldn't check {store.name}: {got['error']}.")
    elif got["missed"] and got["found"]:
        parts.append("No listing I could trust for: " + ", ".join(got["missed"][:5]) + ".")
    elif not got["found"]:
        parts.append(f"I couldn't find a listing I'd trust at {store.name} for {what}.")
    return " ".join(parts) + " Reading only: nothing ordered."


def compare(context, result, stores: list) -> str:
    """Two or more stores against each other for a list, from his price book (said or read): each store's total for
    the items both have a price for, and the cheaper by item."""
    from core.region import money

    book = getattr(context, "prices", None)
    if book is None:
        return "Prices aren't kept on this MIA."
    latest: dict = {}
    for o in sorted(book.observations, key=lambda o: o.at):
        latest[(o.store.lower(), canon(o.item))] = o
    names = [s.name for s in stores]
    common, totals, wins = [], {n: 0.0 for n in names}, {n: 0 for n in names}
    for item in result.items:
        key = canon(item.name)
        seen = {n: latest.get((n.lower(), key)) for n in names}
        if all(seen.values()) and item.qty:
            common.append(item.name)
            for n, o in seen.items():
                totals[n] += float(item.qty) * o.unit_price()
            wins[min(names, key=lambda n: seen[n].unit_price())] += 1
    if not common:
        return (f"I don't have prices for the same items at {' and '.join(names)} yet. Say \"price the "
                f"{result.title.split(',')[0].replace(' ft ', ' ')} at {names[0]}\" for each, or tell me prices you "
                "see.")
    ranked = sorted(names, key=lambda n: totals[n])
    said = "; ".join(f"{n} {money(round(totals[n]))} (cheaper on {wins[n]})" for n in ranked)
    return (f"For the {len(common)} items priced at both, in the amounts the list needs: {said}. {ranked[0]} comes out "
            f"{money(round(totals[ranked[-1]] - totals[ranked[0]]))} lower. Prices change: check before you buy.")


_LOCAL = re.compile(r"^(?:hey mia,? |mia,? )?my (?:local )?(?:hardware|lumber|building supply)? ?(?:store|yard) is "
                    r"(?P<name>[^,]+?)(?:,? (?:at |its website is |website )?(?P<site>[a-z0-9.-]+\.[a-z]{2,}))?$", re.I)
_PRICE_LIST = re.compile(r"\b(?:price|check (?:the )?prices? (?:for|of)|look up (?:the )?prices? (?:for|of)|what would)"
                         r"\b.*\b(?:at|from)\s+(?P<store>[a-z' ]+?)(?:\s+cost)?$", re.I)
_ONE = re.compile(r"^(?:what does|how much does|what's|whats) (?P<store>[a-z' ]+?) (?:charge|want|get|have) for "
                  r"(?:an? |the )?(?P<item>.+)$|^(?:how much is|what's|whats) (?:an? |the )?(?P<item2>.+?) at "
                  r"(?P<store2>[a-z' ]+)$", re.I)
_WATCH = re.compile(r"^(?:let me |i want to |i'd like to )?watch (?:(?:you|her|mia) )?(?:(?:check(?:ing)?|look(?:ing)? up) "
                    r"prices|(?:your |her |the )?price checks?)|show me (?:your|her) price checks|(?:open|show) (?:the )?"
                    r"price checks?(?: window)?", re.I)
_HIDE = re.compile(r"^(?:hide|minimize) (?:your |her |the )?price checks?(?: window)?|(?:run|do) (?:your |her |the )?price "
                   r"checks? minimized|stop showing (?:me )?(?:your |her |the )?price checks?", re.I)
_MY_LOWES = re.compile(r"^my lowe'?s is (?:in|the one in) (?P<town>[a-z .'-]+?)(?:,\s*(?P<state>[a-z .]+))?$", re.I)
_COMPARE = re.compile(r"^compare (?P<a>[a-z' ]+?) (?:and|with|to|vs\.?) (?P<b>[a-z' ]+?) (?:for|on) (?P<rest>.+)$", re.I)


def pick_store_in(context, town: str, state: str = "") -> str:
    """"My Lowe's is in Alton": picks that town's Lowe's (in his state unless he names one) in her price check
    window."""
    from core import store_window as sw

    code = sw.STATES.get(state.strip().lower()) or (state.strip().upper() if state.strip().upper() in sw.STATES.values()
                                                   else None)
    if code is None:
        home = sw.town_and_state(context)
        code = home[1] if home else None
    if code is None:
        return "Which state is that in? Say \"my Lowe's is in Alton, Illinois\"."
    try:
        with _window(context) as window:
            return sw.pick_lowes_store(context, window, town.strip().title(), code)
    except Exception:
        log.exception("Couldn't pick the Lowe's store")
        return "I couldn't open Lowe's to pick that store just now."


def reply(context, words: str) -> Optional[str]:
    """The code route (see the module's opening); None for other words."""
    from core import build_cost

    text = re.sub(r"\s*[?.!]+$", "", " ".join(str(words or "").replace("’", "'").split()))
    if _WATCH.match(text) or _HIDE.match(text):
        from core.store_window import set_mode

        return set_mode(context, bool(_WATCH.match(text)))
    lowes = _MY_LOWES.match(text)
    if lowes:
        return pick_store_in(context, lowes.group("town"), lowes.group("state") or "")
    local = _LOCAL.match(text)
    if local:
        return set_local(context, local.group("name"), local.group("site") or "")
    compared = _COMPARE.match(text)
    if compared:
        first, second = store_named(context, compared.group("a")), store_named(context, compared.group("b"))
        house = build_cost.house_from(compared.group("rest"))
        if first and second and house is not None:
            return compare(context, house, [first, second])
        return None
    one = _ONE.match(text)
    if one:
        store = store_named(context, one.group("store") or one.group("store2") or "")
        item = (one.group("item") or one.group("item2") or "").strip()
        if store is None or not re.search(r"\d", item):
            return None
        got = look_up(context, store, [(item, build_cost.typical_price(item))])
        return said_lookup(store, got, item)
    listed = _PRICE_LIST.search(text)
    if listed:
        store = store_named(context, listed.group("store"))
        house = build_cost.house_from(text)
        if store is None or house is None:
            return None
        items = biggest_items(context, house)
        return said_lookup(store, look_up(context, store, items),
                           f"{house.title.split(',')[0]} ({len(items)} items that carry most of its cost)") + " " + \
            AWAY_FROM_STORES
    return None
