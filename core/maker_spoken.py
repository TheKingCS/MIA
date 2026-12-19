"""
core.maker_spoken
===================

The maker business's records he keeps by saying them, read in code (a day test, docs/HANDOFFS/H-0105: her answers
said "say 'the walnut bowl cures for 30 days'" and seven more like it, with no voice tool to do them, against
DEC-0125's both ways on every device). Each reader turns his sentence into the params of the screen's own action kind
(core/maker_extras_actions.py), or None when the sentence isn't one: `cure_params` ("the walnut bowl cures for 30
days"), `dry_params` ("start drying an osage stave, 2400 grams"), `consign_params` ("I left 4 walnut spoons at the
gallery, they take 30%"), `class_params` ("add a spoon carving class on 2027-01-16, 6 seats, $65"), `debrief_params`
("the market went well, sold out of spoons by noon"), `wood_params` ("log a walnut from the creek bank, cut in
March"), `experiment_params` ("start an experiment: 5 mushroom stakes for 30 days") and `brand_params` ("my business
name is Walnut Hollow, our colours are green and cream, never say cheap").

Pure logic: a product named is passed as its words (`product`) for the tool to find among his products; nothing
here reads or changes a record. The tools that use them are in core/assistant_maker_extras.py.
"""

from __future__ import annotations

import re
from datetime import date
from typing import Optional

_NUM = r"(\d+(?:\.\d+)?)"
_ART = r"(?:(?:an?|the|my|our|some|that|this)\s+)?"
_MONTHS = ("january", "february", "march", "april", "may", "june", "july", "august", "september", "october",
           "november", "december")


def _clean(text: str) -> str:
    """Pure logic. Words trimmed of spaces, quotes and a stop at either end."""
    return str(text or "").strip(" .,;:!?'\"")


_CURE = re.compile(r"^\s*(?:start curing |i (?:just )?(?:oiled|finished|waxed) )?" + _ART + r"(?P<name>[^?]+?)\s+"
                   r"(?:cures?|is curing|needs to cure|has to cure|will cure)\s+(?:for\s+)?(?P<days>\d+)\s+days?\b", re.I)
_CURE_START = re.compile(r"^\s*start curing\s+" + _ART + r"(?P<name>[^?]+?)(?:\s+for\s+(?P<days>\d+)\s+days?)?\s*[.!]*$",
                         re.I)


def cure_params(words: str) -> Optional[dict]:
    """Pure logic. "The walnut bowl cures for 30 days" or "start curing the cherry spoon for 14 days": {name, days}
    for `cure.start` (days left out when not said: the finish's label decides); None otherwise."""
    found = _CURE.search(str(words or "")) or _CURE_START.search(str(words or ""))
    if not found:
        return None
    out = {"name": _clean(found.group("name"))}
    if found.group("days"):
        out["days"] = found.group("days")
    return out if out["name"] else None


_DRY = re.compile(r"^\s*(?:start|begin) drying\s+" + _ART + r"(?P<name>[^?,]+?)(?:,?\s+(?:at\s+|it weighs\s+|weighing\s+|"
                  r"weighs\s+)?" + _NUM + r"\s*(?P<unit>g|grams?|kg|kilos?|oz|ounces?|lbs?|pounds?)\b)?\s*[.!]*$", re.I)
_TO_GRAMS = {"g": 1.0, "gram": 1.0, "grams": 1.0, "kg": 1000.0, "kilo": 1000.0, "kilos": 1000.0, "oz": 28.35,
             "ounce": 28.35, "ounces": 28.35, "lb": 453.6, "lbs": 453.6, "pound": 453.6, "pounds": 453.6}


def dry_params(words: str) -> Optional[dict]:
    """Pure logic. "Start drying an osage stave, 2400 grams": {name, weight (grams)} for `dry.start`; ounces, pounds
    and kilos turned to grams; None otherwise."""
    found = _DRY.search(str(words or ""))
    if not found:
        return None
    out = {"name": _clean(found.group("name"))}
    if found.group(2):
        out["weight"] = f"{float(found.group(2)) * _TO_GRAMS[found.group('unit').lower()]:g}"
    return out if out["name"] else None


_CONSIGN = re.compile(r"^\s*(?:i|we)\s+(?:left|dropped off|put|placed|took)\s+(?P<qty>\d+)\s+" + _ART +
                      r"(?P<product>[^?]+?)\s+(?:at|with|in)\s+(?:the\s+)?(?P<shop>[^?,]+?)(?:,|\s+and\s+|\s*$)"
                      r"(?P<rest>.*)$", re.I)
_CUT = re.compile(r"(?:take|takes|keep|keeps|cut(?: is)?|commission(?: is)?)\s+" + _NUM + r"\s*%|" + _NUM +
                  r"\s*%\s*(?:cut|commission)", re.I)
_PRICE = re.compile(r"(?:\$|£|€)\s*" + _NUM + r"|" + _NUM + r"\s*(?:dollars|each)\b", re.I)


def consign_params(words: str) -> Optional[dict]:
    """Pure logic. "I left 4 walnut spoons at the gallery, they take 30%": {product, quantity, shop, cut_pct, price}
    for `consign.place` (the cut and price when said); None otherwise, and None for a place at home (`_HOME_PLACE`:
    "I put 2 chickens in the freezer", sweep 210)."""
    found = _CONSIGN.search(str(words or ""))
    if not found:
        return None
    out = {"product": _clean(found.group("product")), "quantity": found.group("qty"), "shop": _clean(found.group("shop"))}
    rest = found.group("rest") or ""
    cut = _CUT.search(rest)
    if cut:
        out["cut_pct"] = cut.group(1) or cut.group(2)
    price = _PRICE.search(rest)
    if price:
        out["price"] = price.group(1) or price.group(2)
    if _HOME_PLACE.match(out["shop"]):
        return None  # "I put 2 chickens in the freezer" is his food, never goods left at a shop (sweep 210)
    return out if out["product"] and out["shop"] else None


# places at home, never a shop he leaves goods with: "I put 2 chickens in the freezer", "put 3 jars in the pantry"
_HOME_PLACE = re.compile(r"^(?:my |our )?(?:(?:chest |deep |upright )?freezer|fridge|refrigerator|pantry|cellar|root "
                         r"cellar|basement|garage|barn|shed|truck|car|kitchen|closet|attic|cabinet|cupboard|"
                         r"coop|oven|smoker|dehydrator|canner|jar|bucket|bin|house|mail|mailbox)\b", re.I)


_CLASS = re.compile(r"^\s*(?:add|set up|schedule|put on)\s+" + _ART + r"(?P<title>[^?,]+?\bclass)\b(?P<rest>.*)$", re.I)
_SEATS = re.compile(r"(\d+)\s*(?:seats?|spots?|students?|people)\b", re.I)
_CLOCK = re.compile(r"\bat\s+(\d{1,2})(?::(\d{2}))?\s*(am|pm|a\.m\.|p\.m\.)", re.I)
_WHERE = re.compile(r"\b(?:at|in)\s+(?:the\s+)?(?!\d)([a-z][^,$]*?)(?=,|$)", re.I)


def class_params(words: str, today: Optional[date] = None) -> Optional[dict]:
    """Pure logic. "Add a spoon carving class on 2027-01-16, 6 seats, $65" (or "on January 16 at 10am"): {title,
    date, seats, price, time, place} for `class.add`, the date read as core/event_intake reads one; None otherwise or
    when no day is said."""
    from core.event_intake import dates_in

    found = _CLASS.search(str(words or ""))
    if not found:
        return None
    rest = found.group("rest") or ""
    iso = re.search(r"\b(\d{4}-\d{2}-\d{2})\b", rest)
    on = iso.group(1) if iso else dates_in(rest, today or date.today())[0]
    if not on:
        return None
    out = {"title": _clean(found.group("title")), "date": on}
    seats = _SEATS.search(rest)
    if seats:
        out["seats"] = seats.group(1)
    price = _PRICE.search(rest)
    if price:
        out["price"] = price.group(1) or price.group(2)
    clock = _CLOCK.search(rest)
    if clock:
        hour = int(clock.group(1)) % 12 + (12 if clock.group(3).lower().startswith("p") else 0)
        out["time"] = f"{hour:02d}:{int(clock.group(2) or 0):02d}"
    where = _WHERE.search(re.sub(_CLOCK, " ", rest))
    if where and not re.match(r"^(?:\d|on\b)", where.group(1)):
        out["place"] = _clean(where.group(1))
    return out


_DEBRIEF = re.compile(r"^\s*(?:the |today'?s |yesterday'?s |(?:mon|tues|wednes|thurs|fri|satur|sun)day'?s |our |my )?"
                      r"(?:market|fair|craft fair|show|festival|market day|booth)\s+(?:went|was|did)\b[^?]*$", re.I)


def debrief_params(words: str) -> Optional[dict]:
    """Pure logic. "The market went well, sold out of spoons by noon": {words} for `debrief.add` (the latest market
    day); None otherwise. A question ("how did the market go?") is never one."""
    said = str(words or "").strip()
    return {"words": said} if _DEBRIEF.search(said) and "?" not in said else None


_WOOD = re.compile(r"^\s*(?:log|add|keep)\s+" + _ART + r"(?P<species>[a-z][a-z' -]*?)\s+(?:tree|log|logs)?\s*"
                   r"(?:from\s+(?P<where>[^,]+?))?(?:,?\s*(?:cut|felled|down|came down)\s+(?:on\s+|in\s+)?"
                   r"(?P<cut>[^,.]+))?\s*[.!]*$", re.I)


def _when_cut(text: str, today: date) -> str:
    """Pure logic. "March" as the latest March's first (YYYY-MM-01), an ISO day as itself, else his words."""
    text = _clean(text).lower()
    iso = re.search(r"\d{4}-\d{2}-\d{2}", text)
    if iso:
        return iso.group(0)
    for number, month in enumerate(_MONTHS, 1):
        if text.startswith(month[:3]):
            year = re.search(r"\b(\d{4})\b", text)
            year = int(year.group(1)) if year else (today.year if number <= today.month else today.year - 1)
            return date(year, number, 1).isoformat()
    return text


def wood_params(words: str, today: Optional[date] = None) -> Optional[dict]:
    """Pure logic. "Log a walnut from the creek bank, cut in March": {species, where, cut_on} for `wood.log` (a month
    is its latest first day); None otherwise."""
    found = _WOOD.search(str(words or ""))
    if not found or not found.group("where") and not found.group("cut"):
        return None  # "log a walnut" alone could be anything; a tree has a place or a day
    out = {"species": _clean(found.group("species"))}
    if found.group("where"):
        out["where"] = _clean(found.group("where"))
    if found.group("cut"):
        out["cut_on"] = _when_cut(found.group("cut"), today or date.today())
    return out


_EXPERIMENT = re.compile(r"^\s*(?:start|begin|run)\s+(?:an?\s+)?(?:small[- ]batch\s+|test\s+)?experiment\s*(?::|with|on|of)?"
                         r"\s*(?P<pieces>\d+)\s+(?P<product>[^?]+?)(?:\s+for\s+(?P<days>\d+)\s+days?)?\s*[.!]*$", re.I)


def experiment_params(words: str) -> Optional[dict]:
    """Pure logic. "Start an experiment: 5 mushroom stakes for 30 days": {product, pieces, days} for
    `experiment.start`; None otherwise."""
    found = _EXPERIMENT.search(str(words or ""))
    if not found:
        return None
    out = {"product": _clean(found.group("product")), "pieces": found.group("pieces")}
    if found.group("days"):
        out["days"] = found.group("days")
    return out


_BRAND_PARTS = (
    ("name", r"(?:my|our|the) (?:business|shop|brand|company)(?:'s)? name is|(?:we're|we are|i'm|my shop is|our shop is) "
             r"called"),
    ("colours", r"(?:my|our|the) (?:brand )?colou?rs are|(?:my|our|the) (?:brand )?colou?r is"),
    ("fonts", r"(?:my|our|the) fonts? (?:is|are)"),
    ("voice", r"(?:we|i) (?:sound|want to sound)|(?:my|our) (?:voice|tone) is"),
    ("banned", r"never (?:say|use)|don'?t ever (?:say|use)"),
    ("logo", r"(?:my|our|the) logo(?: file)? is"),
    ("mark", r"(?:my|our) maker'?s mark is"),
)


def brand_params(words: str) -> Optional[dict]:
    """Pure logic. His brand in his words, part by part ("my business name is Walnut Hollow, our colours are green
    and cream, never say cheap"): {name, colours, fonts, voice, banned, logo, mark} as said, for `brand.set`; None
    when no part is said. Each part is matched as whole words, so "how do I soundproof my shop?" says no voice."""
    said = str(words or "")
    keys = "|".join(f"(?P<{k}>\\b(?:{p})\\b)" for k, p in _BRAND_PARTS)  # whole words: "I soundproof" is no voice
    marks = list(re.finditer(keys, said, re.I))
    out = {}
    for i, found in enumerate(marks):
        end = marks[i + 1].start() if i + 1 < len(marks) else len(said)
        value = re.sub(r"\s*(?:,|;|\band\b)\s*$", "", said[found.end():end].strip())
        if _clean(value):
            out[found.lastgroup] = _clean(value)
    return out or None
