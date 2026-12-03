"""
core.build_cost
=================

What a build's materials cost, by phase (the house plan, step 2: docs/future/HOUSE_BUILD_AND_SAVINGS_PLAN.md; Zac,
2026-11-28: "be able to generate costs"). From a calculator's material list (core/build_calcs), each item priced:

1. his own price first: a Workshop material whose name is the item's own (spelling and spacing aside: "2x4x8" is
   "2x4 x 8 ft"), with a number for its `unit_cost`; never a material that only shares words with it, since a bag of
   concrete mix isn't a cubic yard of concrete;
2. else a store's price from his price book (one he said, or her browser read on his ask: core/store_prices,
   DEC-0295), the lowest of each store's latest in the last 30 days;
3. else a typical price from `TYPICAL` (US big-box and lumber-yard prices, `PRICES_AS_OF`), said as an estimate:
   prices move with the market and the region, so it's never a quote;
4. else named as unpriced, never guessed.

The total is said to the nearest hundred, broken down by phase (`PHASES`: foundation, framing, roof, outside,
insulation, inside), with a contingency (`CONTINGENCY`); it says what it assumed (foundation, roof, climate zone,
windows) and what isn't in it (permits and fees, labor, site work, the trades, finishes, tax and delivery).
`say_house(context, words)` answers "what would a 24 by 32 house cost to build?" and only that: every word of the
question has to be one a build-cost question uses (`_ALLOWED`), so "what does a 24x32 house cost to heat" or "a 12 by
16 dog house" isn't answered with a house's materials; a part named before the size ("cost to roof a 24 by 32 house",
"how much do trusses cost for ...") is a part's question, and "how much is a 24 by 32 house" without a build word a
price to buy; both are left to the rest of her. `house_from` and `total_with_contingency` give the same
estimate to a savings goal (core/savings_goals). `fence_per_foot` is a fence by the running foot, by kind, yourself
and built (typical figures, US dollars written as such outside the US). Read only.
"""

from __future__ import annotations

import re
from typing import Optional

PRICES_AS_OF = "late 2026"
CONTINGENCY = 0.10
# dollars a linear foot of framing lumber, by size; boards of 18 ft and longer cost more a foot, pressure-treated more
LUMBER_PER_FT = {"1x2": 0.45, "2x2": 0.6, "2x4": 0.55, "2x6": 0.85, "2x8": 1.15, "2x10": 1.55, "2x12": 2.00,
                 "4x4": 1.35, "6x6": 3.2}
LONG_FACTOR = 1.2
PT_FACTOR = 1.35
# (pattern on the item's name, price each unit as the list counts it)
TYPICAL = (
    (r"^concrete\b(?!\s+blocks?)(?!.*\b(?:mix|bags?)\b)", 185.0), (r"compactible gravel", 45.0), (r"#4 rebar", 14.0),
    (r"rebar chairs", 0.5), (r"form stakes", 1.5), (r"concrete block", 2.5), (r"type s mortar", 14.0),
    (r"6-mil poly", 60.0), (r"10-mil vapor", 150.0), (r"anchor bolts", 2.5), (r"sill seal", 12.0),
    (r"2 in rigid foam", 45.0), (r"1 in rigid foam", 35.0), (r"hurricane ties", 1.2), (r"h-clips", 0.15),
    (r"joist hangers", 1.75), (r"7/16 in (?:roof|wall) sheathing", 16.0), (r"1/2 in roof sheathing", 20.0),
    (r"3/4 in tongue-and-groove subfloor", 40.0), (r"t1-11 siding", 50.0), (r"construction adhesive", 6.0),
    (r"16d framing nails|8d nails|8d galvanized", 3.0), (r"header spacers", 2.0), (r"synthetic underlayment", 130.0),
    (r"ice and water shield", 120.0), (r"architectural shingles", 40.0), (r"starter strip", 45.0),
    (r"ridge cap", 60.0), (r"ridge vent", 3.0), (r"drip edge", 10.0), (r"roofing nails", 3.0), (r"fascia", 20.0),
    (r"soffit", 3.0), (r"house wrap", 170.0), (r"flashing tape", 25.0), (r"^siding\b", 250.0),
    (r"^exterior doors\b", 350.0), (r"^windows\b", 350.0), (r"^interior doors\b", 120.0),
    (r"^interior stairs\b", 400.0), (r"r-13 batts", 0.75), (r"r-19 batts", 1.0), (r"r-20 batts", 1.1),
    (r"r-30 batts", 1.45), (r"r-38 batts", 1.65), (r"blown-in attic insulation", 18.0), (r"5/8 in drywall", 29.0),
    (r"1/2 in drywall", 22.0), (r"joint compound", 20.0), (r"drywall tape", 5.0), (r"corner bead", 4.0),
    (r"drywall screws", 8.0),
    # the smaller structures' own (the chicken coop, sheds, cold frames: a live check, 2026-12-01, priced a coop
    # without its plywood, roof or hardware cloth)
    (r"3/4 in plywood", 55.0), (r"1/2 in plywood", 40.0), (r"roofing screws", 0.15),
    (r"\b80 lb bags? of concrete|concrete mix", 6.5), (r"polycarbonate screws", 0.3),
    (r"hardware cloth staples|screws with washers", 8.0), (r"^3 in exterior screws$", 0.1),
    (r"twinwall polycarbonate", 85.0), (r"automatic vent opener|lid prop", 35.0),
    (r"1/2 x \d+ in carriage bolts", 3.5), (r"3/8 x \d+ in carriage bolts", 1.25),
    (r"door hinges", 10.0), (r"\blatches\b", 10.0), (r"^hinges\b", 10.0),
)
METAL_PANEL_PER_FT = 3.75  # a 29-gauge ribbed metal roof panel, a foot of its length (typical, late 2026)
HARDWARE_CLOTH_PER_FT = 2.4  # 1/2 in galvanized hardware cloth, 3 ft wide, a foot of the roll (typical, late 2026)
TRUSS_PER_FT_OF_SPAN = 7.0
_LUMBER = re.compile(r"\b(1x2|2x(?:2|4|6|8|10|12)|4x4|6x6) x (\d+) ft\b")
PHASES = (  # (phase, pattern on the item's name, or on a board's use), the first that fits
    ("foundation", r"pressure-treated|\bconcrete\b|gravel|rebar|\bforms?\b|stakes|\bblock\b|mortar|vapor|\bpoly\b"
                   r"|anchor bolts|sill seal|2 in rigid foam"),
    ("roof", r"truss|rafter|ceiling joist|ridge|shingle|underlayment|ice and water|drip edge|roofing|roof panels|h-clips"
             r"|roof sheathing|fascia|soffit|hurricane"),
    ("outside", r"house wrap|siding|1 in rigid foam|flashing|^windows|exterior doors|wall sheathing|hardware cloth"
                r"|hinges|latches"),
    ("insulation", r"batts|blown-in"),
    ("inside", r"drywall|joint compound|corner bead|interior doors|interior stairs"),
    ("framing", r"."),
)
ORDER = ("foundation", "framing", "roof", "outside", "insulation", "inside")


# a fence a running foot, typical late-2026 US figures: (what, yourself low and high, a contractor's low and high)
FENCE_PER_FOOT = (("barbed wire, 4 strands on T-posts", 1.0, 2.0, 2.5, 5.0),
                  ("woven field fence on T-posts", 2.5, 4.5, 5.0, 10.0),
                  ("electric, 2 or 3 strands", 0.5, 1.5, 1.5, 4.0),
                  ("chain link, 4 ft", 8.0, 15.0, 18.0, 35.0),
                  ("wood privacy, 6 ft", 12.0, 20.0, 30.0, 55.0))


def fence_per_foot(context) -> str:
    """For "what does it cost to put up a fence per foot?": each kind's running foot (`FENCE_PER_FOOT`), yourself and
    by a contractor, in his currency in the US and US dollars written as such elsewhere (core/buying_prices)."""
    from core.buying_prices import _m, _where

    rows = "; ".join(f"{what} {_m(context, a)} to {_m(context, b)} yourself, {_m(context, c)} to {_m(context, d)} "
                     "built" for what, a, b, c, d in FENCE_PER_FOOT)
    return (f"A fence by the running foot ({_where(context)}): {rows}. Corners, braces and gates add the most; ask "
            "\"how many T-posts for a 300 foot barbed wire fence?\" and I'll list the whole run.")


def typical_price(name: str, unit: str = "") -> Optional[float]:
    """Pure logic. A typical price for one of what the list counts (a board, a sheet, a bag, a sq ft), or None. A
    board is priced by the foot, more for 18 ft and longer and for pressure-treated; a truss by its span; a metal roof
    panel and a roll of hardware cloth by their length."""
    text = (name or "").lower()
    lumber = _LUMBER.search(text)
    if lumber and lumber.group(1) in LUMBER_PER_FT:
        length = int(lumber.group(2))
        each = LUMBER_PER_FT[lumber.group(1)] * length * (LONG_FACTOR if length >= 18 else 1)
        return round(each * (PT_FACTOR if "pressure-treated" in text else 1), 2)
    truss = re.search(r"roof trusses.*?(\d+(?:\.\d+)?) ft span", text)
    if truss:
        return round(float(truss.group(1)) * TRUSS_PER_FT_OF_SPAN, 2)
    panel = re.search(r"metal roof panels? x (\d+) ft", text)
    if panel:  # by its length
        return round(int(panel.group(1)) * METAL_PANEL_PER_FT, 2)
    cloth = re.search(r"hardware cloth, 3 x (\d+) ft roll", text)
    if cloth:  # by the roll's length
        return round(int(cloth.group(1)) * HARDWARE_CLOTH_PER_FT, 2)
    return next((price for pattern, price in TYPICAL if re.search(pattern, text)), None)


def phase_of(name: str, note: str = "") -> str:
    """Pure logic. The phase an item belongs to. A plain board ("2x10 x 18 ft") goes by what it's for: rafters,
    ceiling joists and a ridge board are the roof; boards that are also plates or studs stay framing."""
    text = (name or "").lower()
    if _LUMBER.search(text) and not text.startswith("pressure-treated"):
        uses = (note or "").lower()
        if re.search(r"rafter|ceiling joist|ridge", uses) and not re.search(r"stud|plate", uses):
            return "roof"
        return "framing"
    return next(phase for phase, pattern in PHASES if re.search(pattern, text))


def _key(name: str) -> str:
    """A name as compared with his materials: lower case, "2x4x8" and "2x4 x 8 ft" alike, punctuation and spacing
    aside."""
    text = (name or "").lower().replace("feet", "ft").replace("'", " ft")
    text = re.sub(r"(?<=\d)\s*x\s*(?=\d)", "x", text)
    text = re.sub(r"\bft\b", "", text)
    return " ".join(re.sub(r"[^a-z0-9/#.-]+", " ", text).split())


def _cost_of(material) -> Optional[float]:
    """A material's own unit cost as a number above zero, or None (blank, zero, or not a number)."""
    try:
        value = float(getattr(material, "unit_cost", 0) or 0)
    except (TypeError, ValueError):
        return None
    return value if value > 0 else None


def own_price(name: str, stock: list) -> Optional[float]:
    """His own price for an item: a material of exactly that name (by `_key`) with a cost; None otherwise."""
    wanted = _key(name)
    return next((cost for m in stock or () if _key(getattr(m, "name", "")) == wanted
                 for cost in (_cost_of(m),) if cost is not None), None)


def store_price(name: str, book) -> Optional[tuple[float, str]]:
    """The lowest of each store's latest price in his price book (said by him or read by her browser,
    core/store_prices) for an item of the list, by `store_prices.canon` ("2x6x8" is "2x6 x 8 ft"; a cedar or treated
    board its own), from the last 30 days and never a per-foot price (`store_prices.latest_prices`): (price each,
    store), or None."""
    from core.store_prices import canon, latest_prices

    if book is None:
        return None
    want = canon(name)
    seen = [o for (store, item), o in latest_prices(book).items() if item == want]
    if not seen:
        return None
    best = min(seen, key=lambda o: o.unit_price())
    return best.unit_price(), best.store


def priced(result, stock: list, book=None) -> dict:
    """A material list priced: {lines: [{name, qty, unit, cost, how}], by_phase, mine, store, stores, typical,
    unpriced, total}, `how` being "yours" (his Workshop price), "store" (his price book: a store's price he said or her
    browser read, `store_price`), "typical" or "" (none)."""
    lines, by_phase, mine, typical, unpriced = [], {}, 0, 0, []
    at_store, stores = 0, []
    for item in result.items:
        qty = float(item.qty or 0)
        if not qty:
            continue
        each = own_price(item.name, stock)
        how = "yours" if each is not None else ""
        if each is None:
            seen = store_price(item.name, book)
            if seen is not None:
                each, how = seen[0], "store"
                at_store += 1
                if seen[1] not in stores:
                    stores.append(seen[1])
        if each is None:
            each = typical_price(item.name, item.unit)
            how = "typical" if each is not None else ""
        if how == "yours":
            mine += 1
        elif how == "typical":
            typical += 1
        elif how != "store":
            unpriced.append(item.name)
        cost = None if each is None else qty * each
        if cost is not None:
            phase = phase_of(item.name, getattr(item, "note", ""))
            by_phase[phase] = by_phase.get(phase, 0.0) + cost
        lines.append({"name": item.name, "qty": qty, "unit": item.unit, "cost": None if cost is None else round(cost, 2),
                      "how": how})
    return {"lines": lines, "by_phase": {k: round(v, 2) for k, v in by_phase.items()}, "mine": mine, "store": at_store,
            "stores": stores, "typical": typical, "unpriced": unpriced, "total": round(sum(by_phase.values()), 2)}


def _stock(context) -> list:
    """His Workshop materials, or [] without the store."""
    try:
        return list(getattr(getattr(context, "materials", None), "all_materials", lambda: [])())
    except Exception:
        return []


def _round(amount: float, to: int = 100) -> float:
    """An estimate rounded (to the nearest hundred by default): cents would claim a precision it hasn't got; a small
    one (under the step, like a $40 rack) to the nearest $5 instead, never "$0" (the review, 2026-12-02)."""
    if 0 < amount < to:
        return max(5, round(amount / 5) * 5)
    return round(amount / to) * to


def say(context, result, assumed: str = "") -> str:
    """A material list's cost in words: the total and its contingency, by phase, how it was priced, what it assumed
    (`assumed`), and what isn't in it."""
    from core.region import money

    found = priced(result, _stock(context), getattr(context, "prices", None))
    if not found["total"]:
        return f"I couldn't price the {result.title}: none of its materials has a price yet."
    whole = lambda amount, to=100: money(_round(amount, to), ",.0f")  # noqa: E731
    phases = "; ".join(f"{p} {whole(found['by_phase'][p], 10)}" for p in ORDER if found["by_phase"].get(p))
    said = (f"Materials for the {result.title}: about {whole(found['total'])}, or {whole(found['total'] * (1 + CONTINGENCY))}"
            f" with a {int(CONTINGENCY * 100)}% contingency. By phase: {phases}.")
    if assumed:
        said += f" {assumed}"
    how = []
    if found["mine"]:
        how.append(f"{found['mine']} item{'s' if found['mine'] != 1 else ''} at your own prices")
    if found["store"]:
        how.append(f"{found['store']} at store prices in your price book ({', '.join(found['stores'])})")
    if found["typical"]:
        how.append(f"{found['typical']} at typical {PRICES_AS_OF} prices, which vary by region and market")
    if how:
        said += " Priced: " + ", ".join(how) + "."
    if found["unpriced"]:
        said += " No price for: " + ", ".join(found["unpriced"][:5]) + "."
    said += (" Not in it: permits and fees, labor, site work and excavation, a well and septic, plumbing, electrical, "
             "heating and cooling, finishes, small hardware, and sales tax and delivery. It's an estimate to plan and "
             "save toward, never a quote.")
    return said


# Every word a "what would a house cost to build" question uses; any other word ("heat", "insure", "dog", "sell",
# "1990", "addition") means it's another question, left to the rest of her.
_ALLOWED = set("""
hey mia ok okay so please can could you tell me roughly about approximately approx just
how much what whats what's is would will does do it be the a an of for to cost costs costing price priced money
build building built make total estimate estimated materials material i ballpark
my us we our new small little simple basic are foundation gable that's thats wide long deep gonna going right now
if myself ourselves put up own diy actually today all ready shell
house home cabin ft feet foot by x
one two three single double story stories storey storeys level levels 1 2 3 1-story 2-story one-story two-story
on with and slab crawlspace crawl space crawl-space trusses truss rafters rafter stick framed roof zone climate in
windows window
""".split())
_COST_WORD = re.compile(r"\b(?:cost|costs|costing|price|priced|how much)\b")


_SIZE_AT = re.compile(r"\d+(?:\.\d+)?\s*(?:'|ft|feet|foot)?\s*(?:by|x)\s*\d")
# a part of the house named before its size: "cost to roof a 24 by 32 house", "how much do trusses cost for ..."
_PART = re.compile(r"\b(?:roof|roofing|trusses|truss|rafters?|windows?|slab|crawl ?space|crawl-space|foundation|siding"
                   r"|insulation|drywall|framing|lumber)\b")


def only_build_words(words: str) -> bool:
    """Pure logic. Whether every word of a house's description is one a build question uses: sizes and small
    numbers, never a year ("in 199", "in 1990") or a word like "dog", "tree", "heat" or "basement"."""
    text = (words or "").lower().replace("’", "'")
    if re.search(r"\bin (?:the )?(?:\d{3,}|'\d\d)\b", text):
        return False
    tokens = re.findall(r"[a-z0-9'.-]+", re.sub(r"(\d)(x)(\d)", r"\1 x \3", re.sub(r"(\d)\s*'", r"\1 ft", text)))
    for token in tokens:
        token = token.strip(".'-")
        if not token or token in _ALLOWED:
            continue
        if re.fullmatch(r"\d{1,3}(?:\.\d+)?", token):
            continue  # a size, a story count, a zone, a window count; never a year
        return False
    return True


def _words_are_a_build_cost(words: str) -> bool:
    """Pure logic. Whether the words ask what a whole house costs to build: a cost word, only build words
    (`only_build_words`), no part of the house named before its size (that's a part's cost), and "how much is a
    24 by 32 house" only with a build word (without one it's a price to buy)."""
    text = (words or "").lower().replace("’", "'")
    if not _COST_WORD.search(text) or not only_build_words(text):
        return False
    size = _SIZE_AT.search(text)
    if size and _PART.search(text[:size.start()]):
        return False
    if re.search(r"\bhow much (?:is|are)\b", text) and not re.search(r"\b(?:build|building|built|make|materials?)\b",
                                                                      text):
        return False
    return True


def house_from(words: str, size: str = ""):
    """The house calculator's list for words that name a house and its size ("a 28x40 two story house on a
    crawlspace with 10 windows"), or None: no size, no house word, or a size outside 12-60 by 12-120 ft."""
    from core import build_calcs
    from core.assistant_plan_actions import sizes_for

    text = words or ""
    found = re.search(r"(\d+(?:\.\d+)?)\s*(?:'|ft|feet|foot)?\s*(?:by|x)\s*(\d+(?:\.\d+)?)", size or text, re.I)
    if not found or not re.search(r"\b(?:house|home|cabin)\b", text, re.I):
        return None
    sizes = {k: v for k, v in sizes_for("house", {"structure": text, "size": found.group(0)}).items() if v is not None}
    if not sizes.get("width_ft") or not sizes.get("length_ft"):
        return None
    if not (12 <= sizes["width_ft"] <= 60 and 12 <= sizes["length_ft"] <= 120):
        return None  # a size no house this calculator works out
    windows = re.search(r"\b(\d{1,2}) windows?\b", text, re.I)
    if windows:
        sizes["windows"] = int(windows.group(1))
    return build_calcs.house(**sizes)


def assumptions(result) -> str:
    """What the estimate assumed, from its own list: the foundation, the roof framing, the climate zone and the
    windows; and a caution for a span past 40 ft or more than two stories."""
    names = " ".join(i.name.lower() for i in result.items)
    notes = " ".join(result.notes).lower()
    foundation = "a crawlspace" if "concrete block" in names else "a slab"
    roof = "trusses" if "roof trusses" in names else "rafters"
    zone = re.search(r"climate zone (\d)", notes)
    windows = next((int(i.qty) for i in result.items if i.name.lower().startswith("windows")), 0)
    said = (f"Worked out on {foundation}, with {roof}"
            + (f", for climate zone {zone.group(1)}" if zone else "")
            + (f" and {windows} windows" if windows else "") + "; say if yours differ.")
    span = re.search(r"(\d+(?:\.\d+)?) ft span", names)
    if (span and float(span.group(1)) > 40) or re.search(r"\b[3-9] stories\b", result.title):
        said += " A span past 40 ft or a third story needs an engineer's design, which can change these numbers."
    return said


def say_house(context, words: str) -> Optional[str]:
    """For "what would a 24 by 32 house cost to build?": the house calculator at that size (and his words' stories,
    foundation, roof, climate zone and windows), priced, with what it assumed; None when the words are any other
    question. A basement is said as not worked out yet, never priced as a slab."""
    text = re.sub(r"^\s*(?:hey\s+)?mia[,:]?\s+", "", words or "", flags=re.I)
    if re.search(r"\bbasement\b", text, re.I) and _COST_WORD.search(text.lower()) and house_from(text) is not None:
        return ("I can price a house on a slab or a crawlspace, not a basement yet: say which of those and I'll work "
                "it out.")
    if not _words_are_a_build_cost(text):
        return None
    house = house_from(text)
    return say(context, house, assumptions(house)) if house is not None else None


def total_with_contingency(context, result) -> float:
    """A list's priced total with the contingency, rounded to the nearest hundred, as `say` says it (his prices
    first)."""
    return float(_round(priced(result, _stock(context), getattr(context, "prices", None))["total"] * (1 + CONTINGENCY)))
