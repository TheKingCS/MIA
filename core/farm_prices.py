"""
core.farm_prices
==================

What homestead goods sell for, typical late-2026 prices, in code (a sweep, 2026-12-01: "how much is a jar of honey
worth?", "how much do microgreens sell for?", "how much could I sell a goat for?" all went to the model, which can
only guess). `GOODS` is the table: each good, the words that name it, and its usual selling units with a low to high
range from farmers markets, farm stands and local listings, said as typical and as varying by region and quality,
never as his.

`named(words)` finds the good his words name (None for anything else, so the route never answers a price it doesn't
have); `say(context, words)` gives its ranges, his own product's price beside them when he sells one by that name
(core/product_manager's base price), and his cost floor's question when he makes it from a recipe (core/goods_price:
"how should I price my jam?"). "How much can I make selling microgreens?" is `microgreens_income`: a tray's and a
rack's week from the table's own prices, less seed and soil, if it all sells. Read only.
"""

from __future__ import annotations

import re
from typing import Optional

# name: (words that name it, ((unit, low, high), ...), a note)
GOODS = {
    "honey": (r"honey", (("a 1 lb jar", 10.0, 16.0), ("a quart (3 lb)", 30.0, 45.0)),
              "raw, local and labeled with where it's from sells at the top; comb honey more"),
    "jam": (r"jams?|jelly|jellies|preserves", (("a half pint", 7.0, 10.0), ("a pint", 10.0, 14.0)),
            "most states' cottage food rules allow it from home with a label"),
    "salsa": (r"salsa", (("a pint", 8.0, 12.0),), "acidified foods need a tested recipe, and some states a permit"),
    "microgreens": (r"micro ?greens", (("a 2 oz clamshell", 4.0, 6.0), ("a pound to restaurants", 25.0, 40.0)),
                    "a 10 by 20 tray gives about 8 to 12 oz in 7 to 14 days"),
    "sourdough": (r"sourdough(?: bread)?|(?:a )?loa(?:f|ves) of bread|bread", (("a loaf", 8.0, 12.0),),
                  "cottage food rules usually allow it"),
    # never "does" the verb or his kids
    "goat": (r"goats?|goat kids?|dairy does|wethers?", (("a meat kid", 150.0, 350.0), ("a dairy doe", 250.0, 500.0),
                                             ("a registered dairy doe", 400.0, 900.0), ("a pet wether", 100.0, 200.0)),
             "breed, papers, age and whether she's in milk move it most"),
    # a bare "fryer" is a chicken or the appliance
    "rabbit": (r"rabbit meat|rabbits?|rabbit fryers?", (("a live fryer", 20.0, 35.0), ("a pound dressed", 8.0, 14.0),
                                     ("breeding stock", 40.0, 75.0)), "pedigreed meat breeds bring the top"),
    "pullet": (r"pullets?|laying hens?|started hens?", (("a started pullet", 20.0, 35.0),
                                                       ("a laying hen past her first year", 10.0, 20.0)), ""),
    "chicken": (r"pastured chickens?|whole chickens?|meat chickens?|broilers?", (("a pound, whole", 4.0, 6.0),),
                "a 4 to 5 lb pastured bird; state rules limit selling poultry you process yourself"),
    "duck eggs": (r"duck eggs?", (("a dozen", 8.0, 12.0),), "bakers seek them"),
    # a sweep, 2026-12-02: "how much is a gallon of raw milk worth?" went to the model
    "raw milk": (r"(?:raw |fresh |cow'?s? |goat'?s? |farm )+milk", (("a gallon", 8.0, 15.0), ("a half gallon", 5.0, 9.0)),
                 "selling raw milk is legal only in some states, and in some only through a herd share or at the farm: "
                 "check your state's rule before you sell a drop"),
    "eggs": (r"(?:farm |fresh |chicken |pastured )?eggs", (("a dozen", 5.0, 8.0),),
             "pastured and mixed colors bring the top; ask \"how much should I charge for eggs?\" for your floor"),
    "seedlings": (r"seedlings?|plant starts?|starts|transplants|tomato plants?|pepper plants?|vegetable plants?",
                  (("a plant in a 3 to 4 inch pot", 3.0, 5.0), ("a 4-pack", 4.0, 6.0)),
                  "spring's first warm weekends sell the most"),
    "tomatoes": (r"tomato(?:es)?", (("a pound, heirloom", 3.0, 5.0), ("a pound, slicers", 2.0, 3.5)), ""),
    "garlic": (r"garlic", (("a pound", 10.0, 16.0), ("a head", 1.5, 3.0)), "hardneck and seed garlic bring the most"),
    "maple syrup": (r"maple syrup", (("a pint", 12.0, 18.0), ("a quart", 18.0, 28.0)), ""),
    "soap": (r"(?:goat milk )?soap", (("a bar", 6.0, 10.0),), "goat milk and natural soaps at the top"),
    "candles": (r"(?:beeswax )?candles?", (("a beeswax candle", 8.0, 20.0),), ""),
    "flowers": (r"(?:cut )?flowers|bouquets?", (("a bouquet", 10.0, 20.0), ("a stem", 1.5, 3.0)), ""),
    "beef": (r"beef|(?:a )?half (?:a |of a )?(?:steer|beef|cow)|(?:a )?quarter (?:a |of a )?(?:beef|cow|steer)", (("a pound hanging, by the half or quarter", 4.0,
                                                                     7.0),), "the buyer pays the butcher's cut and wrap"),
    "pork": (r"pork|(?:a )?half (?:a |of a )?(?:hog|pig)|(?:a )?whole hog", (("a pound hanging, by the half or whole", 3.5, 5.5),),
             "the buyer pays the butcher's cut and wrap"),
    # live pigs and sawn lumber (a sweep, 2026-12-02: each went to the model); "a whole hog" stays pork's, the longer
    "pig": (r"pigs?|piglets?|feeder pigs?|hogs?|weaners?", (("a weaned feeder piglet", 75.0, 175.0),
                                                           ("a finished hog, live", 250.0, 450.0),
                                                           ("a registered breeding gilt", 300.0, 600.0)),
            "a finished hog is often sold as pork by the half instead, the buyer paying the butcher"),
    "lumber": (r"(?:rough[- ]sawn |rough[- ]cut |sawmill |sawn |air[- ]dried |kiln[- ]dried )?lumber|boards",
               (("a board foot, pine or other softwood, rough sawn", 0.75, 2.0),
                ("a board foot, oak and common hardwoods", 2.0, 4.0),
                ("a board foot, walnut, cherry and figured wood", 5.0, 12.0)),
               "air dried sells above green; live-edge slabs and beams by the piece bring the most"),
}
MADE =("honey", "jam", "salsa", "microgreens", "sourdough", "maple syrup", "soap", "candles")  # made from a recipe
_NOT_A_SALE = re.compile(r"(?<!farm )\bstores?\b|\b(?:walmart|costco|grocery|aldi|kroger|supermarket|safeway|target|whole "
                         r"foods|trader joe'?s|publix|wegmans|retail|in stores|stocks|shares|bitcoin|car|truck|house|home depot|lowe'?s|menards|lumber ?yards?|hardware stores?|84 lumber|for a fence|for a deck)\b",
                         re.I)  # "a farm store" is a sale; "breeding stock" is the rabbits'
# the words a good's name may follow ("a jar of honey", "raw local honey"), and the ones that may follow it ("worth",
# "sell for"): anything else makes the word describe another thing ("air fryer", "goat feed", "honey extractor")
_BEFORE = {"a", "an", "the", "my", "our", "of", "for", "some", "sell", "selling", "do", "does", "is", "are", "can",
           "could", "much", "many", "raw", "local", "fresh", "farm", "homemade", "pastured", "organic", "free-range",
           "dairy", "meat", "heirloom", "half", "whole", "quarter", "per", "jar", "jars", "pound", "pounds", "pint",
           "pints", "quart", "quarts", "bar", "bars", "loaf", "loaves", "dozen", "bouquet", "head", "heads", "tray",
           "clamshell", "started", "laying", "garden", "vegetable", "wildflower", "clover", "comb", "hardneck",
           "softneck", "seed", "grass-fed", "pasture-raised", "on", "at", "about", "what", "with", "these", "those",
           "cut", "beeswax", "goat", "milk", "chicken", "duck", "rabbit", "tomato", "pepper", "plant", "micro",
           "sourdough", "maple", "and", "or", "your", "his", "her", "their", "get", "charge", "ask", "oak", "pine",
           "walnut", "cherry", "cedar", "hardwood", "softwood", "dried"}
_AFTER = re.compile(r"\s*(?:$|[?.!,;]|(?:worth|sell|sells|selling|sold|go|goes|going|for|at|now|these|by|from|on|in|"
                    r"a|an|per|if|when|this|each|cost|costs|bring|brings|do|does|is|are|usually|typically|nowadays|"
                    r"today|right|around|near|locally|make|makes|earn|earns|profitable)\b)", re.I)


def named(words: str) -> Optional[str]:
    """Pure logic. The good his words name (the longest words said win: "duck eggs" over eggs, "goat milk soap" a
    soap), only where it's the thing itself: after a word in `_BEFORE` and before one `_AFTER` allows, so "air
    fryer", "cough syrup", "goat feed", "honey extractor", "Easter eggs" and "beef jerky" are never goods; or None, also
    for a store's price ("at the store", "Walmart", "the supermarket")."""
    said = str(words or "")
    if _NOT_A_SALE.search(said):
        return None
    best, longest = None, 0
    for name, (pattern, _units, _note) in GOODS.items():  # the longest words said win: "duck eggs" over eggs
        for found in re.finditer(r"\b(?:" + pattern + r")\b", said, re.I):
            before = re.findall(r"[a-z'-]+", said[:found.start()].lower())
            if (before and before[-1] not in _BEFORE) or not _AFTER.match(said[found.end():]):
                continue  # "air fryer", "goat feed", "honey extractor": another thing the word describes
            if len(found.group(0)) > longest:
                best, longest = name, len(found.group(0))
    return best


def product_good(product_name: str) -> Optional[str]:
    """Pure logic. The good one of his products is ("Wildflower Honey 1 lb": honey; "Duck Eggs": duck eggs, never
    eggs), by the longest of the goods' words in its name; a product's name is its own, so no sentence rules."""
    best, longest = None, 0
    for name, (pattern, _units, _note) in GOODS.items():
        found = re.search(r"\b(?:" + pattern + r")\b", str(product_name or ""), re.I)
        if found and len(found.group(0)) > longest:
            best, longest = name, len(found.group(0))
    return best


TRAY_OZ, TRAY_COST, TRAYS_A_RACK = (8, 12), (2.0, 4.0), 12  # a 10 by 20 tray's harvest and seed and soil; 4 shelves of 3


def microgreens_income(words: str = "") -> str:
    """Pure logic. What a tray of microgreens and a rack of them a week bring, from `GOODS`' clamshell and restaurant
    prices, less the seed and soil, for the trays a week his words say (a rack's 12 unless said, named a rack only
    then); never sales promised."""
    from core.region import money

    found = re.search(r"\b(\d{1,3})\s+trays?\b", str(words or ""), re.I)
    trays = int(found.group(1)) if found else TRAYS_A_RACK
    (_u, shell_lo, shell_hi), (_r, lb_lo, lb_hi) = GOODS["microgreens"][1]
    retail = (TRAY_OZ[0] / 2 * shell_lo - TRAY_COST[1], TRAY_OZ[1] / 2 * shell_hi - TRAY_COST[0])
    chefs = (TRAY_OZ[0] / 16 * lb_lo - TRAY_COST[1], TRAY_OZ[1] / 16 * lb_hi - TRAY_COST[0])
    m = lambda v: money(v, ",.0f")  # noqa: E731
    return (f"A 10 by 20 tray gives about {TRAY_OZ[0]} to {TRAY_OZ[1]} oz in 7 to 14 days for {money(TRAY_COST[0])} to "
            f"{money(TRAY_COST[1])} of seed and soil: about {m(retail[0])} to {m(retail[1])} a tray after those sold "
            f"in 2 oz clamshells ({money(shell_lo)} to {money(shell_hi)}), or {m(chefs[0])} to {m(chefs[1])} by the "
            f"pound to restaurants. {trays} trays a week"
            f"{' (a 4-shelf rack under lights)' if trays == TRAYS_A_RACK else ''} is about "
            f"{m(retail[0] * trays)} to {m(retail[1] * trays)} a week at retail, if it all sells: selling is the hard "
            "part, so line up a market stall or two chefs before you scale up. Lights and clamshells (about 30 cents "
            "each) come out of that; typical late-2026 prices.")


def say(context, words: str = "") -> str:
    """The good's typical ranges, each said price first ("$8 to $12 a loaf"; cents only when a price has them), its note, his own product's price
    by that name, and the cost-floor question; what growing microgreens brings when his words ask that."""
    from core.region import money

    name = named(words)
    if name is None:
        return "Which good? I have typical prices for " + ", ".join(GOODS) + "."
    if name == "microgreens" and re.search(r"\b(?:make|earn|net|profit\w*|worth it|side)\b", str(words or ""), re.I):
        return microgreens_income(words)
    _pattern, units, note = GOODS[name]
    # whole dollars without cents ("$150 to $350 a meat kid", not "$150.00", a goat sweep, 2026-12-13); cents kept
    # when either end has them ("$2.50 to $4.00 a pint")
    def pair(low, high):
        """Pure logic. A range as money, cents only when either end needs them."""
        spec = ",.0f" if float(low).is_integer() and float(high).is_integer() else ",.2f"
        return f"{money(low, spec)} to {money(high, spec)}"
    lines = "; ".join(f"{pair(low, high)} {unit}" for unit, low, high in units)  # "$8 to $12 a loaf"
    verb = "sell" if name.endswith("s") else "sells"  # "Eggs usually sell", "Honey usually sells"
    out = f"{name.capitalize()} usually {verb} for about {lines}" + (f": {note}" if note else "") + "."
    products = getattr(context, "products", None)
    try:
        mine = [p for p in (products.all_products() if products is not None else [])
                if product_good(str(getattr(p, "name", ""))) == name and float(getattr(p, "base_price", 0) or 0) > 0]
    except Exception:  # noqa: BLE001 - the typical prices stand
        mine = []
    if mine:
        out += " Yours: " + "; ".join(f"{p.name} at {money(float(p.base_price))}" for p in mine[:3]) + "."
    floor = (f" Ask \"how should I price my {name}?\" for your own cost floor when you make it." if name in MADE else "")
    return (out + " Typical late-2026 farmers market and farm stand prices; they vary a lot by region and quality, so "
            "price near the going rate where you sell." + floor)


def register_farm_price_actions(registry) -> None:
    """Registers farm_price (read only)."""
    from core.assistant_actions import AssistantAction

    registry.register(AssistantAction(
        name="farm_price", domain="business",
        description="What a homestead good usually sells for (honey, jam, microgreens, goats, rabbits, pullets, "
                    "seedlings, garlic, syrup, soap, beef and pork by the half...), typical prices, and his own.",
        parameters={"type": "object", "properties": {"question": {"type": "string", "description": "his words"}},
                    "required": []},
        handler=lambda c, a: say(c, str(a.get("question") or "")), prompt_arg="question",
        trigger_phrases=("sell for at the market", "farmers market price", "worth at the market", "going rate for")))
