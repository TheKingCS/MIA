"""
core.store_prices
===================

Store prices for a build (DEC-0295; Zac, 2026-11-29: "she should be able to compare with lowes and local hardware
costs"). On his ask, her price check window (core/store_window: a real Edge window, minimized unless he watches)
reads a store's search results for the items that make up most of a build's cost, and keeps each price it can trust
in his price book (core/price_book.py, `how` "observed", the search's link as where it came from). It only reads: no
order, no cart. Nothing about him leaves but the item searched (and, at Lowe's, his town to pick his store). The
build's cost (core/build_cost) then uses his price book before the typical table, and `compare` says store against
store, item by item, looking the prices up itself.

- **The stores** (`STORES`): Lowe's, The Home Depot, Ace and Menards by their own search pages, and his local store,
  his to name (`set_local`, his setting `procurement.local_store`: its name and website): a chain's own search when
  it's one, else its website's search.
- **What may be searched** (`searchable`): a build's item, never words the model composed: something with a size
  ("2x6x8", "2 by 6 by 8") or a material the typical table prices ("drywall"), short, with no long number or "@".
- **Reading a price** (`read_price`): the page as listings, each from its title to the next. A listing counts when its
  title is the item (a board by its sizes, pressure-treated or not as asked, never cedar or a deck board for framing;
  anything else by its words, never a fastener or tool for the material) and isn't a pack, bundle or per-foot price;
  its price is the first line that is only a price with cents (never a "was", "save" or review line), within a third
  to three times the typical price. The cheapest such listing wins. Only the number is taken from a page: its words
  never reach a reply or the model.
- **She does the comparing** (Zac, 2026-11-29: "she should compare the prices, not have it where i can open them
  and compare"): `compare` looks each store up, then compares; a store that turns her away (`BLOCKED`: "Access
  Denied", "verify you are human") is said plainly, never handed to him as links, and never got past by disguising
  her browser. A price he tells her ("Lowe's has 2x6x8 at $7.48", the tool record_price) counts the same.
- **Matching** (`canon`): "2x6x8", "2x6 x 8 ft", "2 by 6 by 8" are one board; pressure-treated and cedar or decking
  boards are their own.

`reply(context, words)` is the code route: "price the 24 by 32 house at Lowe's", "what does Lowe's charge for a
2x6x8?", "what does a 2x6x8 cost at Lowe's?", "compare Lowe's and Ace for the 24 by 32 house", "my local hardware
store is Smith's, smithshardware.com", "my Lowe's is in Alton", "let me watch her price checks".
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
FRESH_DAYS = 30  # a store's price counts in an estimate this long
BLOCKED = re.compile(r"access denied|verify (?:that )?you(?:'re| are) (?:a )?human|are you a robot|unusual traffic|"
                     r"pardon our interruption|request (?:was )?blocked|press (?:&|and) hold to confirm", re.I)
_PRICE_LINE = re.compile(r"^\$\s?(\d{1,4}(?:,\d{3})*\.\d{2})(?:\s*(?:/\s*)?(?:each|ea\.?))?$", re.I)
_NOT_EACH = re.compile(r"\b(?:\d+-?pack|pack of|bundle|case of|pallet|per (?:linear )?(?:ft|foot)|/\s*(?:lin|linear|sq|"
                       r"ft|foot)|box of|set of)\b", re.I)
_ACCESSORY = ("nails", "nail", "screws", "screw", "anchors", "anchor", "fasteners", "adhesive", "sealant", "cutter",
              "knife", "blade", "tool", "kit", "clips", "hangers", "trim", "stapler", "gun")
_STOP = {"about", "for", "with", "the", "and", "in", "ft", "x", "walls", "wall", "roof", "rigid", "common", "of", "to"}


@dataclass(frozen=True)
class Store:
    """A store she can read prices at: its key and name, and its search page (`{q}` the words), or its website."""
    key: str
    name: str
    search: str = ""
    site: str = ""


STORES = {"lowes": Store("lowes", "Lowe's", "https://www.lowes.com/search?searchTerm={q}"),
          "homedepot": Store("homedepot", "The Home Depot", "https://www.homedepot.com/s/{q}"),
          "ace": Store("ace", "Ace Hardware", "https://www.acehardware.com/search?query={q}"),
          "menards": Store("menards", "Menards", "https://www.menards.com/main/search.html?search={q}")}
_STORE_WORDS = {"lowes": r"lowe'?s|lowes", "homedepot": r"(?:the )?home ?depot", "ace": r"ace(?: hardware)?",
                "menards": r"menards?"}
_NAME_STOP = {"the", "my", "a", "store", "hardware", "lumber", "supply", "co", "company", "and", "of", "on", "inc"}


def store_key(name: str) -> str:
    """Pure logic. A store's name as compared: letters only ("Lowe's" and "Lowes" alike)."""
    return re.sub(r"[^a-z]", "", (name or "").lower())


def local_store(context) -> Optional[Store]:
    """His local store as he named it, or None: a chain's own search when it's one ("Ace on Main"), else its
    website's search."""
    from core import person_settings

    try:
        kept = person_settings.get(context, LOCAL_KEY, None) or {}
    except Exception:
        kept = {}
    if not isinstance(kept, dict) or not kept.get("name"):
        return None
    name, site = str(kept["name"]), str(kept.get("site") or "")
    for key, pattern in _STORE_WORDS.items():
        if key not in ("lowes", "homedepot") and re.search(rf"\b(?:{pattern})\b", f"{name} {site}".lower()):
            return Store("local", name, STORES[key].search, site)
    return Store("local", name, f"https://{site}/search?q={{q}}" if site else "", site)


def _name_words(name: str) -> list:
    """A store name's own words, without the generic ones ("Smith's Hardware" is "smith")."""
    words = re.findall(r"[a-z]+", re.sub(r"'s\b", "", (name or "").lower()))
    return [w for w in words if w not in _NAME_STOP and len(w) > 2]


def stores_named(context, words: str) -> list:
    """Every store his words name, in the order said: Lowe's, The Home Depot, Ace, Menards, or his local store (by its
    own name's words, or "my local store", "my hardware store"); a chain his local store is counts as his local
    store."""
    text = (words or "").lower().replace("’", "'")
    local = local_store(context)
    found = []
    for key, pattern in _STORE_WORDS.items():
        hit = re.search(rf"\b(?:{pattern})\b", text)
        if hit:
            store = local if local is not None and local.search == STORES[key].search and key not in (
                "lowes", "homedepot") else STORES[key]
            found.append((hit.start(), store))
    if local is not None and not any(s is local for _, s in found):
        own = _name_words(local.name)
        mine = re.search(r"\b(?:my|the) (?:local |local hardware |hardware )store\b", text)
        named = own and all(re.search(rf"\b{re.escape(w)}(?:'?s)?\b", text) for w in own)
        if mine or named:
            found.append(((mine or re.search(re.escape(own[0]), text)).start(), local))
    return [store for _, store in sorted(found, key=lambda pair: pair[0])]


def store_named(context, words: str) -> Optional[Store]:
    """The first store his words name, or None."""
    named = stores_named(context, words)
    return named[0] if named else None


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


_BOARD = re.compile(r"\b(2)\s*(?:x|by)\s*(4|6|8|10|12)\s*(?:x|by)\s*(\d{1,2})\b")
_TREATED = re.compile(r"\b(?:pressure[- ]?treated|treated|pt)\b")
_UNTREATED = re.compile(r"\b(?:untreated|non-?treated|not treated|kiln[- ]dried|kd)\b")
_SPECIAL = re.compile(r"\b(?:cedar|redwood|composite|deck ?boards?|decking|trex|premium appearance)\b")


def canon(item: str) -> str:
    """Pure logic. An item as matched across his words, the list and a store: a board as "2x6x8" ("pt " before it
    when pressure-treated, "cedar " for cedar, redwood, composite or decking boards), anything else its lower-case
    words."""
    text = (item or "").lower().replace("-in", "").replace("-ft", "").replace(" ft", "").replace("feet", "")
    text = re.sub(r"(\d)\s*'", r"\1", text)
    board = _BOARD.search(text)
    if board:
        tag = "cedar " if _SPECIAL.search(text) else "pt " if _TREATED.search(text) and not _UNTREATED.search(text) else ""
        return f"{tag}2x{board.group(2)}x{board.group(3)}"
    return " ".join(re.findall(r"[a-z0-9/#.-]+", text))


def typical_for(item: str) -> Optional[float]:
    """The typical price for an item as he says it: a board said "2x6x8" priced as the list's "2x6 x 8 ft"
    (pressure-treated as asked; none for cedar or decking), anything else as core/build_cost.typical_price reads it."""
    from core import build_cost

    key = canon(item)
    board = re.fullmatch(r"(pt |cedar )?2x(\d+)x(\d+)", key)
    if board:
        if board.group(1) == "cedar ":
            return None
        return build_cost.typical_price(("pressure-treated " if board.group(1) else "") + f"2x{board.group(2)} x "
                                        f"{board.group(3)} ft")
    return build_cost.typical_price(item)


def searchable(item: str) -> bool:
    """Pure logic. Whether words may go into a store's search: a build's item, never words the model made up: a size
    ("2x6x8", "36 x 48") or a material the typical table prices, at most 60 letters, with no long number (a phone,
    an account, a ZIP), "@" or "http"."""
    text = (item or "").strip()
    if not text or len(text) > 60 or re.search(r"\d{5,}|@|https?:|www\.", text, re.I):
        return False
    return bool(_BOARD.search(canon(text).replace("pt ", "").replace("cedar ", "") or "") or
                re.search(r"\b\d+(?:/\d+)?\s*(?:x|by)\s*\d+", text.lower()) or typical_for(text))


def search_words(item: str) -> str:
    """Pure logic. The list's item in a store's words: a board as "2x6x8 lumber" (or "pressure treated 2x6x16"), a
    window by its inches, anything else its name without the list's own notes."""
    key = canon(item)
    if re.fullmatch(r"(?:pt |cedar )?2x\d+x\d+", key):
        if key.startswith("pt "):
            return "pressure treated " + key[3:]
        return key[6:] + " cedar" if key.startswith("cedar ") else key + " lumber"
    window = re.search(r"\bwindows?\b.*?(\d+) x (\d+) ft", (item or "").lower())
    if window:
        return f"{int(window.group(1)) * 12} x {int(window.group(2)) * 12} window"
    name = re.sub(r"\s*\(.*?\)", "", (item or "").split(",")[0])
    return re.sub(r"\babout\b", "", name).replace(" x ", " ").strip()


NOT_AT_STORES = re.compile(r"^concrete\b|roof trusses|^siding\b", re.I)
AWAY_FROM_STORES = ("Trusses come from a truss maker (built to the plan) and the concrete from a ready-mix supplier, so "
                    "those aren't priced at a store.")


def search_url(store: Store, words: str) -> str:
    """The address that searches a store for words: its own search page, or her search engine limited to its
    website."""
    from core.browser import address_for

    if store.search:
        return store.search.format(q=quote(words) if "/s/" in store.search else quote_plus(words))
    if store.site:
        return address_for(f"{words} price site:{store.site}")
    return address_for(f"{words} price {store.name}")


def _flat(line: str) -> str:
    """A listing's title as compared: lower case, "2-in x 6-in x 8-ft" as "2x6x8", "36-in x 48-in" as "36x48"."""
    text = line.lower().replace("-in.", "").replace("-in", "").replace("-ft.", "").replace("-ft", "")
    text = re.sub(r"\b(\d+(?:/\d+)?)\s*(?:in\.?|inch(?:es)?|\")(?=\s|$|x)", r"\1", text)
    return re.sub(r"(\d)\s*x\s*(?=\d)", r"\1x", text)


def _want(item: str) -> tuple:
    """What a listing's title must hold for an item: (board key or None, the words, treated, special)."""
    key = canon(item)
    board = re.fullmatch(r"(pt |cedar )?(2x\d+x\d+)", key)
    if board:
        return board.group(2), [], board.group(1) == "pt ", board.group(1) == "cedar "
    words = []
    for token in re.findall(r"[a-z0-9/.-]+", _flat(search_words(item))):
        token = token.strip(".-")
        if not token or token in _STOP:
            continue
        if re.fullmatch(r"[a-z]{3,}", token):
            words.append(token[:-1] if token.endswith("s") and len(token) > 4 else token)
        elif re.fullmatch(r"\d+(?:/\d+)?x\d+|\d+/\d+|r-\d+", token):
            words.append(token)
    return None, words[:4], False, False


def _is_title(line: str) -> bool:
    """Whether a line reads as a product listing's title: long enough, with letters, and not a price, a rating or a
    button."""
    return (len(line) >= 14 and bool(re.search(r"[A-Za-z]{3}", line)) and not _PRICE_LINE.match(line)
            and not re.match(r"^(?:\$|\d+(?:\.\d)?$|add to cart|pickup|delivery|buy \d|save|was\b|find my store)", line,
                             re.I))


def read_price(text: str, item: str, typical: Optional[float]) -> Optional[tuple[float, str]]:
    """Pure logic. The cheapest listing on a results page that is the item (see the module's opening), as (price, its
    title); None when nothing fits, or when there's no typical price to check it against."""
    if not typical:
        return None
    board, words, treated, special = _want(item)
    lines = [" ".join(line.split()) for line in str(text or "").splitlines() if line.strip()]
    starts = [i for i, line in enumerate(lines) if _is_title(line)]
    found = []
    for n, start in enumerate(starts):
        title = lines[start]
        flat = _flat(title)
        if _NOT_EACH.search(title):
            continue
        if board:
            if board not in flat or re.search(rf"{re.escape(board)}\d", flat):
                continue
            if bool(_TREATED.search(flat)) != treated or bool(_SPECIAL.search(flat)) != special:
                continue
        else:
            if not words or not all(w in flat for w in words):
                continue
            if any(re.search(rf"\b{a}\b", flat) and a not in canon(item) for a in _ACCESSORY):
                continue
        end = starts[n + 1] if n + 1 < len(starts) else len(lines)
        for line in lines[start + 1:end]:
            if _NOT_EACH.search(line):
                break
            hit = _PRICE_LINE.match(line)
            if hit:
                price = float(hit.group(1).replace(",", ""))
                if typical / 3 <= price <= typical * 3:
                    found.append((price, title[:120]))
                break
    return min(found) if found else None


def _window(context):
    """The window a price check reads in (core/store_window): a real Edge window, minimized unless he watches."""
    from core.store_window import StoreWindow

    return StoreWindow(context, getattr(context, "store_window_factory", None))


def look_up(context, store: Store, items: list) -> dict:
    """Reads a store's price for each (item, typical price) in her price check window: {found: [{item, price}],
    missed: [item], blocked: bool, error, note, kept}. At Lowe's the first check picks his store from his town
    (`note` says which), and a page that still asks for a store has it picked again, once. Each price found is kept
    in his price book (`kept`: whether there was one). Stops at the first page that turns her away."""
    from core import store_window as sw

    out = {"found": [], "missed": [], "blocked": False, "error": "", "note": "", "kept": False}
    book = getattr(context, "prices", None)
    items = [(item, typical) for item, typical in items if searchable(item)]
    try:
        with _window(context) as window:
            if store.key == "lowes" and sw.lowes_store(context) is None:
                out["note"] = sw.pick_lowes_store(context, window)
                if sw.lowes_store(context) is None:
                    out["error"] = "no store"
                    return out
            repicked = False
            for item, typical in items:
                if out["blocked"]:
                    break
                url = search_url(store, search_words(item))
                page = window.read(url)
                if BLOCKED.search(f"{page.title} {str(page.text)[:300]}"):
                    out["blocked"] = True
                    break
                if store.key == "lowes" and sw.NEEDS_A_STORE.search(str(page.text)) and not repicked:
                    repicked = True  # the store didn't take: pick it again, once
                    sw.forget_lowes_store(context)
                    out["note"] = sw.pick_lowes_store(context, window)
                    page = window.read(url)
                read = read_price(page.text, item, typical)
                if read is None:
                    continue
                out["found"].append({"item": item, "price": read[0]})
                if book is not None:
                    try:
                        book.record(item, store.name, read[0], link=url, origin=url, how="observed")
                        out["kept"] = True
                    except Exception:
                        log.exception("Couldn't keep the price for %s", item)
    except Exception:
        log.exception("The price check at %s failed", store.name)
        out["error"] = "my price check window didn't open"
    got = {f["item"] for f in out["found"]}
    out["missed"] = [item for item, _ in items if item not in got]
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


def said_lookup(store: Store, got: dict, what: str) -> str:
    """A lookup's result in words: the store she picked (the first time), what was found and kept, what wasn't, and a
    store that turned her away said plainly; never a page's words, never links for him to check himself."""
    from core.region import money

    note = got.get("note") or ""
    if note and not note.startswith("I set"):
        return note
    parts = [note] if note else []
    kept = " Kept in your price book." if got.get("kept") else ""
    if len(got["found"]) == 1 and not got["missed"]:
        found = got["found"][0]
        parts.append(f"At {store.name}, {found['item']} is {money(found['price'])}, the cheapest listing that's "
                     f"that item.{kept}")
    elif got["found"]:
        parts.append(f"At {store.name}, for the {what}: " + "; ".join(f"{f['item']} {money(f['price'])}"
                                                                      for f in got["found"]) + f".{kept}")
    if got["blocked"]:
        parts.append(f"{store.name} turned my browser away, so I couldn't read its prices; I won't try to get past "
                     "that.")
    elif got["error"] and got["error"] != "no store":
        parts.append(f"I couldn't check {store.name}: {got['error']}.")
    elif got["missed"] and got["found"]:
        parts.append("No listing I could trust for: " + ", ".join(got["missed"][:5]) + ".")
    elif not got["found"]:
        parts.append(f"I couldn't find a listing I'd trust at {store.name} for {what}.")
    return " ".join(parts) + " Reading only: nothing ordered."


def latest_prices(book, days: int = FRESH_DAYS) -> dict:
    """His price book's latest price for each (store, item) in the last `days`, by `store_key` and `canon`; prices
    said per foot or per square foot left out (the list counts boards and sheets)."""
    from datetime import datetime, timedelta

    since = (datetime.now() - timedelta(days=days)).isoformat()
    latest: dict = {}
    for o in sorted(getattr(book, "observations", []) or [], key=lambda o: o.at):
        if o.at >= since and not re.search(r"\b(?:ft|foot|feet|lf|sq|square)\b", str(o.unit or "").lower()):
            latest[(store_key(o.store), canon(o.item))] = o
    return latest


def compare(context, result, stores: list, look: bool = True) -> str:
    """Two or more stores against each other for a list: each looked up first (`look`), then from his price book,
    each store's total for the items all have a price for, the cheaper by item, and by how much."""
    from core.region import money

    book = getattr(context, "prices", None)
    if book is None:
        return "Prices aren't kept on this MIA."
    troubles = []
    if look:
        items = biggest_items(context, result)
        for store in stores:
            got = look_up(context, store, items)
            if got["blocked"]:
                troubles.append(f"{store.name} turned my browser away")
            elif got["error"]:
                troubles.append(f"I couldn't check {store.name}" + (f" ({got['note']})" if got.get("note") and not
                                                                     got["note"].startswith("I set") else ""))
    latest = latest_prices(book)
    names = [s.name for s in stores]
    common, totals, wins = [], {n: 0.0 for n in names}, {n: 0 for n in names}
    for item in result.items:
        key = canon(item.name)
        seen = {n: latest.get((store_key(n), key)) for n in names}
        if all(seen.values()) and item.qty:
            common.append(item.name)
            for n, o in seen.items():
                totals[n] += float(item.qty) * o.unit_price()
            low = min(seen[n].unit_price() for n in names)
            for n in names:
                if seen[n].unit_price() == low:
                    wins[n] += 1
    trouble = (" " + "; ".join(troubles) + ".") if troubles else ""
    if not common:
        return f"I couldn't get prices for the same items at {' and '.join(names)} to compare.{trouble}"
    ranked = sorted(names, key=lambda n: totals[n])
    said = "; ".join(f"{n} {money(round(totals[n]))} (cheapest on {wins[n]})" for n in ranked)
    gap = round(totals[ranked[-1]] - totals[ranked[0]])
    verdict = f"{ranked[0]} comes out {money(gap)} lower." if gap >= 1 else "They come out the same."
    count = f"{len(common)} item{'s' if len(common) != 1 else ''}"
    return (f"For the {count} priced at {'both' if len(names) == 2 else 'all of them'}, in the amounts the list needs: "
            f"{said}. {verdict}{trouble} Prices change: check before you buy.")


def pick_store_in(context, town: str, state: str = "") -> str:
    """"My Lowe's is in Alton" (or "Alton Illinois"): lets the old store go and picks that town's Lowe's (in his state
    unless he names one) in her price check window."""
    from core import store_window as sw

    code = sw.state_code(state)
    if code is None:
        home = sw.town_and_state(context)
        code = home[1] if home else None
    if code is None:
        return "Which state is that in? Say \"my Lowe's is in Alton, Illinois\"."
    try:
        with _window(context) as window:
            sw.forget_lowes_store(context)
            return sw.pick_lowes_store(context, window, town.strip().title(), code)
    except Exception:
        log.exception("Couldn't pick the Lowe's store")
        return "I couldn't open Lowe's to pick that store just now."


_LOCAL = re.compile(r"^(?:hey mia,? |mia,? )?my (?:local )?(?:hardware|lumber|building supply) (?:store|yard) is "
                    r"(?P<name>[^,]+?)(?:,? (?:at |its website is |website )?(?P<site>[a-z0-9.-]+\.[a-z]{2,}))?$", re.I)
_ITEM = r"(?:an? |the |some )?(?P<item>[\w /.'-]+?)s?"
_LIST = re.compile(r"^(?:can you |please |mia,? )?(?:price|check (?:the )?prices? (?:for|of|on)|look up (?:the )?prices? "
                   r"(?:for|of|on)|what would|how much would) (?:the |a |an |my )?(?P<what>.+?) (?:cost |be )?(?:at|from) "
                   r"(?P<stores>.+?)(?: cost)?$", re.I)
_ONE = re.compile(r"^(?:what does|how much does|what do|how much do) (?P<store>[a-z' ]+?) (?:charge|want|get|ask) for "
                  + _ITEM + r"$|^(?:what does|what do|how much does|how much do|how much is|how much are|what's|whats|"
                  r"what is|what are) " + _ITEM.replace("item", "item2") + r" (?:cost |go for |run )?at "
                  r"(?P<store2>[a-z' ]+?)$", re.I)
_COMPARE = re.compile(r"^compare (?:the prices at )?(?P<a>[a-z' ]+?) (?:and|with|to|vs\.?) (?P<b>[a-z' ]+?) "
                      r"(?:for|on) (?P<rest>.+)$", re.I)
_WATCH = re.compile(r"(?:let me |i want to |i'd like to )?watch (?:(?:you|her|mia) )?(?:(?:check(?:ing)?|look(?:ing)? "
                    r"up) prices|(?:your |her |the )?price checks)|show me (?:your|her) price checks", re.I)
_HIDE = re.compile(r"(?:hide|minimize) (?:your |her |the )?price checks|(?:run|do) (?:your |her |the )?price checks "
                   r"minimized|stop showing (?:me )?(?:your |her |the )?price checks", re.I)
_MY_LOWES = re.compile(r"my lowe'?s is (?:in|the one in) (?P<town>[a-z.'-]+(?: [a-z.'-]+){0,3})", re.I)


def _split_town(words: str) -> tuple[str, str]:
    """Pure logic. "Alton Illinois", "Alton, IL" or "Alton" as (town, state words)."""
    from core import store_window as sw

    text = " ".join(words.replace(",", " ").split())
    for name in sorted(sw.STATES, key=len, reverse=True):
        if text.lower().endswith(" " + name):
            return text[:-len(name)].strip(), name
    tail = text.rsplit(" ", 1)
    if len(tail) == 2 and tail[1].upper() in sw.STATES.values():
        return tail[0], tail[1]
    return text, ""


def reply(context, words: str) -> Optional[str]:
    """The code route (see the module's opening): watching on or off, his Lowe's town, his local store (only with
    "hardware", "lumber" or "building supply" said), compare, one item, a list at one or more stores; None for other
    words ("my store is closed", "how much is 20 dollars at the bank")."""
    from core import build_cost

    text = re.sub(r"\s*[?.!]+$", "", " ".join(str(words or "").replace("’", "'").split()))
    if _WATCH.fullmatch(text) or _HIDE.fullmatch(text):
        from core.store_window import set_mode

        return set_mode(context, bool(_WATCH.fullmatch(text)))
    lowes = _MY_LOWES.fullmatch(text)
    if lowes and not re.search(r"\b(?:the|a|middle|closed|open|out|busy|remodel\w*)\b", lowes.group("town"), re.I):
        town, state = _split_town(lowes.group("town"))
        return pick_store_in(context, town, state)
    local = _LOCAL.match(text)
    if local:
        return set_local(context, local.group("name"), local.group("site") or "")
    compared = _COMPARE.match(text)
    if compared:
        stores = [s for s in (store_named(context, compared.group("a")), store_named(context, compared.group("b"))) if s]
        house = build_cost.house_from(compared.group("rest"))
        if len(stores) == 2 and house is not None:
            return compare(context, house, stores)
        return None
    one = _ONE.match(text)
    if one:
        store = store_named(context, one.group("store") or one.group("store2") or "")
        item = (one.group("item") or one.group("item2") or "").strip()
        if store is None or not searchable(item) or build_cost.house_from(item) is not None:
            return None
        got = look_up(context, store, [(item, typical_for(item))])
        return said_lookup(store, got, item)
    listed = _LIST.match(text)
    if listed:
        stores = stores_named(context, listed.group("stores"))
        house = build_cost.house_from(listed.group("what"))
        if not stores:
            return None
        if house is None:
            item = listed.group("what").strip()
            if not searchable(item):
                return None
            said = [said_lookup(s, look_up(context, s, [(item, typical_for(item))]), item) for s in stores]
            return " ".join(said)
        if len(stores) > 1:
            return compare(context, house, stores) + " " + AWAY_FROM_STORES
        items = biggest_items(context, house)
        return said_lookup(stores[0], look_up(context, stores[0], items),
                           f"{house.title.split(',')[0]} ({len(items)} items that carry most of its cost)") + " " + \
            AWAY_FROM_STORES
    return None
