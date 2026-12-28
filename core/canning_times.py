"""
core.canning_times
====================

"How long do I process quarts of green beans?" (Jarvis brainstorm, round 12; canning is one of his skills): processing
times from the USDA's Complete Guide to Home Canning (2015), with the pressure or the time adjusted for his altitude,
worked out in code and never from the model's memory. A food not in the table is never guessed: he's pointed to a
tested recipe.

- **Pressure canning** (`PRESSURE`: low-acid foods: vegetables, meat, poultry, fish, stock, beans): the minutes don't
  change with altitude; the pressure does (`pressure_for`): a weighted gauge at 10 lb up to 1,000 ft and 15 lb above;
  a dial gauge at 11 lb up to 2,000 ft, 12 to 4,000, 13 to 6,000, 14 to 8,000.
- **Boiling-water canning** (`WATER_BATH`: acid foods): each food's own minutes at each altitude band (0-1,000,
  1,001-3,000, 3,001-6,000, above 6,000 ft), as the USDA's tables give them.
- **His altitude**: the feet he says, else his town's elevation from the weather service (core/weather.card, kept
  with the forecast), else asked for.

Always with: follow a tested recipe for how the food is prepared and its headspace, and vent the canner 10 minutes
before pressure. Read-only.

**Checked** 2026-11-24 against the National Center for Home Food Preservation's pages of the USDA guide
(nchfp.uga.edu/how/can/...: each food's page, all 16 tables and both gauge tables matched). Their notes kept here:
potatoes, beets, dried beans, ground meat and stock are hot pack only; the fish time is tested only for fatty fish
(salmon, trout, steelhead, mackerel, bluefish), so a lean fish like bass or catfish gets no time; never white-flesh
peaches in a water bath; crushed tomatoes always acidified, and whole or halved tomatoes packed in water too (added
2026-12-02 from the same guide; tomatoes packed raw without liquid or in their own juice, sauce, juice and stewed
tomatoes have other times and get none here).
Foods are matched as whole words, a near miss of a tested food gets no time (NOT_THESE), and a bare number is an
altitude only when his town's elevation isn't known (`bare_feet`).

**A water bath asked of a low-acid food** (a sweep and its two reviews, 2026-12-02: botulism): `bath_no` answers first,
a plain no naming every low-acid food said (`low_acid_named`: the pressure table's own words and the others, after the
tested acid recipes are taken out as phrases, `_ACID_RECIPES`), with its cautions (`_cautions`: dairy and eggs never
home canned at all) and a mixed jar's rule, then a time only for one exact tested food (`_pressure_foods`, `_MIXED`:
never a near miss's or the shortest of several); `LOW_ACID_BATH` is the same test for the lessons to stand aside, and
core/assistant_turn._lesson_reply asks `bath_no` first so every way of asking reaches it. A canning way never safe
(open kettle, the oven, a dishwasher) is a plain never, and a steam canner is for acid foods only (`method_no`, the
third review). A
pressure asked alone is the gauges' at his altitude; an Instant Pot is no canner; jam asked of pressure is a water
bath's.
"""

from __future__ import annotations

import re
from typing import Optional

# food: (words that name it, pints minutes, quarts minutes or None when quarts aren't tested, the pack it's for)
PRESSURE = {
    "green beans": (("green bean", "snap bean", "string bean", "wax bean"), 20, 25, "raw or hot pack"),
    "corn": (("corn",), 55, 85, "whole kernel, raw or hot pack"),
    "carrots": (("carrot",), 25, 30, "sliced or diced"),
    "potatoes": (("potato",), 35, 40, "cubed, hot pack"),
    "beets": (("beet",), 30, 35, "hot pack"),
    "peas": (("green pea", "english pea", "pea"), 40, 40, "green or English, shelled, raw or hot pack"),
    "dry beans": (("dry bean", "dried bean", "pinto", "kidney bean", "navy bean", "black bean", "dried pea",
                   "dry pea", "chickpea", "garbanzo"), 75, 90, "beans or peas, dried: soaked and boiled first"),
    "meat": (("beef", "venison", "pork", "lamb", "meat", "stew meat", "ground"), 75, 90,
             "strips or cubes, hot or raw pack; ground, hot pack"),
    "chicken": (("chicken", "poultry", "turkey", "rabbit"), 75, 90, "boneless; bone-in is 65 minutes for pints and 75 for quarts"),
    "stock": (("stock", "broth", "chicken stock", "chicken broth", "beef stock", "beef broth", "bone broth",
               "turkey stock", "venison stock"), 20, 25, "beef or chicken"),
    "fish": (("trout", "salmon", "steelhead", "mackerel", "bluefish"), 100, None,
             "salmon, trout, steelhead, mackerel or bluefish, raw pack, pints only"),
}
# food: (words, {jar: (0-1000, 1001-3000, 3001-6000, above 6000 ft) minutes}, the pack)
WATER_BATH = {
    "crushed tomatoes": (("crushed tomato",), {"pints": (35, 40, 45, 50), "quarts": (45, 50, 55, 60)},
                         "crushed, with 1 tablespoon bottled lemon juice a pint (2 a quart)"),
    # whole or halved, packed in water (a kitchen sweep, 2026-12-02: "how long to water bath tomatoes?" had no time)
    "whole tomatoes": (("whole tomato", "halved tomato", "tomato"), {"pints": (40, 45, 50, 55),
                                                                      "quarts": (45, 50, 55, 60)},
                       "whole or halved, packed in water, raw or hot pack, with 1 tablespoon bottled lemon juice a "
                       "pint (2 a quart)"),
    "peaches": (("peach",), {"pints": (20, 25, 30, 35), "quarts": (25, 30, 35, 40)},
                "yellow, hot pack in syrup or water; never white-flesh peaches"),
    "applesauce": (("applesauce", "apple sauce"), {"pints": (15, 20, 20, 25), "quarts": (20, 25, 30, 35)},
                   "hot"),
}
# Foods whose names come close to a tested one but whose times differ (review 2026-11-24: sweet potatoes got the
# potatoes' 35/40 against the USDA's 65/90, acorn squash and corned beef corn's, smoked salmon salmon's 100 against
# 110, whole tomatoes the crushed ones'): never a time; the tested-recipe answer instead.
NOT_THESE = re.compile(r"\b(sweet potato\w*|yams?|acorn|butternut|squash|pumpkins?|split peas?|black.?eyed|"
                       r"field peas?|cream.?style|corned|smoked|soups?|chili|salsa|pie filling|jams?|jelly|pickl\w*|"
                       r"ground cherr\w*|tomato (?:sauce|juice|paste)|stewed|ketchup|green tomato\w*|"
                       r"(?:raw|packed|pack) without liquid|in (?:their own )?juice|"
                       # tomatoes with anything else, or cut or cooked another way, are other tested recipes (the
                       # review, 2026-12-02); white-flesh peaches are never water-bath canned
                       r"peppers?|onions?|garlic|okra|zucchini|celery|corn and tomato\w*|roasted|sun[- ]?dried|diced|"
                       r"chopped|seasoned|herbs?|basil|spaghetti|pizza|marinara|white(?:[- ]flesh(?:ed)?)? peach\w*|"
                       # tested vinegar recipes and beans with pork are their own times (the review, 2026-12-02)
                       r"relish|chow[- ]?chow|baked beans|pork and beans|beans with pork|"
                       # creamed corn is cream-style's own 85 minutes, pints only; corn on the cob has no tested
                       # canning (the third review)
                       r"creamed corn|creamed|on the cob|corn cobs?)\b",
                       re.I)
# A water bath asked of a low-acid food (a sweep and its two reviews, 2026-12-02): every low-acid food named is a plain
# no first, for botulism. A tested acid recipe named is taken out of the sentence as a phrase first ("pepper jelly",
# "pickled beets", "corn salsa", "three bean salad"), so it's never a no and a low-acid food beside it still is; a bare
# "vinegar" is no recipe.
_LOW_ACID_OTHER = (r"pumpkins?|winter squash|squash\w*|butternut|zucchini|sweet potato\w*|yams?|mushrooms?|okra|"
                   r"asparagus|spinach|greens|cabbage|onions?|peppers?|celery|turkey|rabbit|lamb|poultry|\w*fish|tuna|"
                   r"trout|clams?|crab|shrimp|seafood|soups?|stews?|chili|beans?|chickpeas?|garbanzo\w*|lentils?|"
                   r"vegetables?|veggies|bone broth|ham|sausages?|bacon|hamburger|meatballs?|elk|moose|duck|goose|"
                   r"pheasant|edamame|garlic|broccoli|cauliflower|brussels sprouts|kale|chard|turnips?|parsnips?|"
                   r"rutabagas?|artichokes?|eggplants?|hominy|milk|butter|cheese|eggs?|rice|pasta|noodles|collards?")
# tested acid recipes, as the phrase that names them: taken out before the low-acid foods are found
_ACID_RECIPES = re.compile(
    r"\b(?:pickled|pickle|dilly|marinated|fermented|brined) (?:(?:green|string|wax|snap|yellow|hot|sweet|red|baby|"
    r"bread and butter) )?\w+|\b\w+ (?:relish|salsa|chutney|jelly|"
    r"jam|preserves|pickles?|kraut)\b|\b(?:hot )?pepper (?:jelly|sauce)\b|\bchili sauce\b|\bthree[- ]bean salad\b|"
    r"\b(?:apple|pear|peach|plum) butter\b|\b(?:jelly|vanilla|coffee|cocoa) beans?\b|\b(?:relish|salsa|chutney|"
    r"sauerkraut|kimchi|chow[- ]?chow|pickles)\b", re.I)
_BATH = re.compile(r"\bwater[- ]?bath\w*\b|\bboiling[- ]water(?: (?:bath|canner|canning|method))?\b|\bin boiling water\b|"
                   r"\bboil(?:ing)? the jars\b", re.I)
_ACID_FOOD = re.compile(r"\b(?:tomato\w*|peach\w*|pears?|apples?|applesauce|fruit|berr\w*|jams?|jelly)\b", re.I)
# a sterilizing or a dessert's water bath is no canning question
_NOT_CANNING_BATH = re.compile(r"\b(?:sterili\w*|cheesecake|sous vide|custard|creme brulee|flan)\b", re.I)


def _low_acid_words() -> str:
    """The words that name a low-acid food: the pressure table's own and the others (`_LOW_ACID_OTHER`)."""
    own = sorted({re.escape(w) for ws, *_r in PRESSURE.values() for w in ws}, key=len, reverse=True)
    return "|".join(f"{w}(?:e?s)?" for w in own) + "|" + _LOW_ACID_OTHER


def low_acid_named(words: str) -> list:
    """Pure logic. The low-acid foods his words name, in the order said, after the tested acid recipes are taken out
    (`_ACID_RECIPES`: "salsa and green beans" is green beans); words said together are one food ("pinto beans",
    "ground beef", "vegetable soup")."""
    said = _ACID_RECIPES.sub(" ", str(words or ""))
    hits = list(re.finditer(r"\b(?:" + _low_acid_words() + r")\b", said, re.I))
    names, last_end = [], None
    for m in hits:
        if names and last_end is not None and said[last_end:m.start()].strip() == "":
            names[-1] = names[-1] + " " + m.group(0).lower()  # "pinto" + "beans" is pinto beans
        else:
            names.append(m.group(0).lower())
        last_end = m.end()
    return names


# canning ways that are never safe (open kettle, the oven, a dishwasher, the sun), and the steam canner, tested for
# acid foods only (the third review); a dishwasher only with a canning word (a cleaning sweep, 2026-12-11: "how do I
# clean a dishwasher?" got canning's never)
# "can I proof bread in the oven" is the verb "can", never canning (sweep 443): a "can" before i/we/you/it is skipped;
# so is "can cast iron go in the oven" or "can glass be put in the microwave", a thing going in (sweep 479)
_NEVER_METHOD = re.compile(r"\b(?:open[- ]kettle|oven[- ]?(?:can\w*)|(?!can (?:i|we|you|it|they|my|the)\b)(?!can (?:\w+ ){0,3}(?:go|goes|be|stay|sit)\b)"
                           r"can\w* (?:\w+ ){0,3}in "
                           r"(?:the |an |my )?oven|dishwasher[- ]?can\w*|microwave can\w*|(?!can (?:i|we|you|it|they|my|the)\b)"
                           r"(?!can (?:\w+ ){0,3}(?:go|goes|be|stay|sit)\b)can\w* (?:\w+ ){0,3}in (?:the |a |my )?(?:dishwasher|microwave)|solar can\w*)\b", re.I)
_STEAM = re.compile(r"\b(?:atmospheric )?steam(?:[- ]can\w*| canner)\b|\bsteam can\b", re.I)


def method_no(words: str) -> Optional[str]:
    """Pure logic. For a canning way that's never safe ("can I open kettle can green beans?", "oven canning") a plain
    never, and for a steam canner its rule (acid foods only, in a water bath's place; a low-acid food never); None
    otherwise."""
    said = str(words or "")
    if _NEVER_METHOD.search(said):
        return ("Never: open-kettle, oven, dishwasher, microwave and sun canning are unsafe for any food (the USDA): "
                "the jars never reach a known heat for a known time, and botulism or spoilage follows. Use a "
                "boiling-water canner for acid foods and a pressure canner for low-acid ones. " + TESTED)
    if _STEAM.search(said) and re.search(r"\bcan\w*\b", said, re.I):
        low = low_acid_named(said)
        if low:
            return (f"No: an atmospheric steam canner is tested only for acid foods, in a water bath's place, and "
                    f"{' and '.join(dict.fromkeys(low))} {'are' if len(low) > 1 or low[0].endswith('s') else 'is'} "
                    "low-acid: pressure canned only, for botulism. " + TESTED)
        return ("An atmospheric steam canner is tested for acid foods only (fruit, tomatoes with their added acid, "
                "pickles, jams), in a boiling-water bath's place, for times up to 45 minutes, by a tested recipe; "
                "never low-acid foods. " + TESTED)
    return None


class _BathAsked:
    """The test core/lesson_answer and the turn share with `bath_no`: a water bath asked of a low-acid food (its
    `search` is truthy exactly when `bath_no` answers), so a lesson never stands aside for a question nothing then
    answers (the second review)."""

    def search(self, text: str) -> bool:
        """Whether these words ask a water bath of a low-acid food, or a canning way never safe or a steam canner's."""
        said = str(text or "")
        return bool(method_no(said)) or bool(_BATH.search(said) and not _NOT_CANNING_BATH.search(said)
                                              and low_acid_named(said))


LOW_ACID_BATH = _BathAsked()


def _cautions(names: list) -> str:
    """Pure logic. The cautions the low-acid foods named carry: pumpkin and squash in cubes only, soup without its
    thickeners, fish by its own tested recipe, dairy, eggs, rice and pasta never home canned ("" when none applies)."""
    out = ""
    if any(re.search(r"pumpkin|squash|butternut", n) for n in names):
        out += " Pumpkin and winter squash only in 1-inch cubes, never mashed or pureed, in any canner."
    if any(re.search(r"soup|stew|chili", n) for n in names):
        out += (" Soup only by a tested recipe in a pressure canner, with no flour, cream, milk, rice or noodles "
                "(add those when you serve it).")
    if any(re.search(r"fish|tuna|trout|clam|crab|shrimp|seafood|salmon", n) for n in names):
        out += " Fish and seafood only by a tested recipe, each its own time."
    if any(re.search(r"\b(?:milk|butter|cheese|eggs?|rice|pasta|noodles)\b", n) for n in names):
        out += " Milk, butter, cheese, eggs, rice and pasta have no tested home canning at all: freeze them instead."
    return out


def _pressure_foods(words: str) -> list:
    """Pure logic. The distinct pressure-table foods his words name, in the order said, none when a near miss of a
    tested food is named (`NOT_THESE`: black-eyed peas, cream-style corn, corned beef, pork and beans)."""
    said = str(words or "")
    if NOT_THESE.search(said):
        return []
    found = []
    for name, (ws, *_r) in PRESSURE.items():
        for w in ws:
            hit = re.search(rf"\b{re.escape(w)}(?:e?s)?\b", said, re.I)
            if hit:
                found.append((hit.start(), name))
                break
    return list(dict.fromkeys(name for _at, name in sorted(found)))


_MIXED = ("A jar of more than one low-acid food takes a tested recipe's time (the USDA's mixed vegetables: 75 minutes "
          "for pints and 90 for quarts), never its shortest food's.")


def bath_no(context, words: str) -> Optional[str]:
    """For "can I water bath green beans?", "...tomatoes and green beans together?" or "...salsa and green beans?": a
    plain no first, naming every low-acid food asked (a boiling bath never reaches 240 F, the heat that kills botulism
    spores), with its cautions and a mixed jar's rule, then a pressure time only for one exact tested food (never a
    near miss's, nor the shortest of several: the second review); a canning way never safe or a steam canner is
    `method_no`'s answer first (the third); None when none of these is asked."""
    said = str(words or "")
    if not LOW_ACID_BATH.search(said):
        return None
    method = method_no(said)  # open kettle, the oven, a steam canner: their own answer first (the third review)
    if method:
        return method
    names = list(dict.fromkeys(low_acid_named(said)))
    many = len(names) > 1 or names[0].endswith("s")
    what = " and ".join(names) if len(names) < 3 else ", ".join(names[:-1]) + " and " + names[-1]
    never = r"(?:milk|butter|cheese|eggs?|rice|pasta|noodles)"
    if all(re.fullmatch(never, n) for n in names):  # never home canned at all, in any canner (the review)
        return (f"No: {what} {'have' if many else 'has'} no safe home canning at all, water bath or pressure: freeze "
                f"{'them' if many else 'it'} instead. A boiling-water bath never reaches 240 F, the heat that kills "
                "botulism spores, and no home method is tested for these.")
    out = (f"No: {what} {'are' if many else 'is'} low-acid, and a boiling-water bath never reaches 240 F, the heat "
           f"that kills botulism spores: {'they' if many else 'it'} must be pressure canned, or frozen instead.")
    out += _cautions(names)
    if _ACID_FOOD.search(_ACID_RECIPES.sub(" ", said)):
        out += " In one jar with tomatoes or fruit, the low-acid food decides: pressure canned, never a bath."
    tested = _pressure_foods(said)
    if len(names) > 1:
        return out + " " + _MIXED + " " + TESTED
    if len(tested) == 1:
        # asked again in his own word ("salmon"), which the table's row knows, never its key (the review)
        return out + " " + say(context, f"how long do I pressure can {names[0]} {_feet_words(words)}".strip())
    return out + " " + TESTED


def _feet_words(words: str) -> str:
    """Pure logic. The altitude his words said ("at 3,000 ft"), carried into a follow-on question; "" when none."""
    found = re.search(r"\b(?:at\s+)?\d[\d,]*\s*(?:feet|foot|ft|meters?|metres?|m)\b", str(words or ""), re.I)
    return found.group(0) if found else ""


BANDS = ((1000, "up to 1,000 ft"), (3000, "1,001 to 3,000 ft"), (6000, "3,001 to 6,000 ft"), (None, "above 6,000 ft"))
DIAL = ((2000, 11), (4000, 12), (6000, 13), (8000, 14))
# the altitude rule with no food or altitude said (a whole-turn sweep, 2026-12-03: it went to the model), from the
# National Center for Home Food Preservation's general table and the gauges above (`pressure_for`)
ALTITUDE = ("Above 1,000 ft water boils cooler, so canning changes two ways. A water bath runs longer: the National "
            "Center for Home Food Preservation's general rule adds 5 minutes at 1,001 to 3,000 ft, 10 at 3,001 to "
            "6,000, 15 at 6,001 to 8,000 and 20 at 8,001 to 10,000 (a food's own tested table comes first). A pressure "
            "canner keeps its time but needs more pressure: a weighted gauge at 15 lb above 1,000 ft (10 lb below), a "
            "dial gauge at 11 lb to 2,000 ft, 12 to 4,000, 13 to 6,000 and 14 to 8,000. Tell me your altitude and a "
            "food (\"green beans at 3,000 feet\") and I'll give its time and pressure.")
# the rule asked with nothing else in it: never a food's question, known or not (the review, 2026-12-03)
ALTITUDE_ASK = re.compile(r"(?:hey mia,? )?(?:(?:what(?:'s| is| are) )?(?:the )?(?:altitude|elevation) adjustments? (?:for|in|"
                          r"when) (?:home )?canning|(?:and |what about |how about )(?:the |my )?(?:altitude|elevation)|how (?:does|do) (?:altitude|elevation) (?:change|affect) (?:home )?canning|"
                          r"how (?:do|should) (?:i|we|you) adjust (?:canning|processing) (?:times? )?for (?:altitude|"
                          r"elevation)|do (?:i|we) (?:need to )?adjust (?:canning|processing) (?:times? )?for (?:altitude|"
                          r"elevation)|what (?:altitude|elevation) adjustments? (?:do|should) (?:i|we) (?:need|make|use) for "
                          r"(?:home )?canning)\s*[?.!]*", re.I)  # the last, a putting-by sweep (2026-12-11)


def pressure_for(feet: float) -> tuple:
    """Pure logic. (weighted gauge lb, dial gauge lb or None above 8,000 ft) at an altitude."""
    weighted = 10 if feet <= 1000 else 15
    dial = next((lb for top, lb in DIAL if feet <= top), None)
    return weighted, dial


def band(feet: float) -> int:
    """Pure logic. Which water-bath altitude column (0 to 3)."""
    return next(i for i, (top, _w) in enumerate(BANDS) if top is None or feet <= top)


def food_in(words: str) -> Optional[tuple]:
    """Pure logic. ("pressure" or "water", the food's name) for the food his words name first (a follow-up's own words
    first: "and corn? (after: ...green beans?)"), as whole words, the longer name where two start together ("chicken
    stock" over "chicken", "crushed tomatoes" over whole); None for a food not in the table, a near miss of one
    (`NOT_THESE`: tomatoes with peppers or onions, roasted, diced or sun-dried, white peaches), or tomatoes said raw
    or raw-packed unless "packed in water" (raw without liquid is 85 minutes, not in the table)."""
    text = str(words or "").lower()
    own, _sep, before = text.partition(" (after:")
    for said in (own, before):
        packed_in_water = re.search(r"\b(?:packed|pack|covered) (?:in|with) (?:hot |boiling )?water\b", said)
        if NOT_THESE.search(said) or ("tomato" in said and re.search(r"\braw[- ]?pack|\bpacked raw\b|\braw\b", said)
                                      and not packed_in_water):  # raw-packed without liquid is 85 minutes: not here
            # (the review: a "water bath" question always says "water", so only "packed in water" counts)
            return None  # a near miss of a tested food (tomato sauce, juice, stewed): no time from this table
        found = []
        for how, table in (("water", WATER_BATH), ("pressure", PRESSURE)):
            for name, (ws, *_rest) in table.items():
                for w in ws:  # whole words, a plural allowed ("potatoes", "peas"), never inside another
                    hit = re.search(rf"\b{re.escape(w)}(?:e?s)?\b", said)
                    if hit:
                        found.append((hit.start(), -len(w), how, name))
        if found:
            _at, _n, how, name = min(found)
            return how, name
    return None


def jar_in(words: str) -> str:
    """Pure logic. "pints" or "quarts" (half-pints count as pints), else "" when not said: which to say first."""
    said = str(words or "").lower()
    return "quarts" if "quart" in said else "pints" if "pint" in said else ""


def feet_in(words: str) -> Optional[float]:
    """Pure logic. An altitude he said with its unit ("at 1,200 feet", "2500 ft elevation", "800 m"), in feet, or None.
    A bare number is `bare_feet`'s, used only when his town's elevation isn't known."""
    got = re.search(r"(\d[\d,]*)\s*(feet|foot|ft|meters?|metres?|m)\b", str(words or ""), re.I)
    if got:
        value = float(got.group(1).replace(",", ""))
        return value * 3.28084 if got.group(2).lower().startswith("m") else value
    return None


def bare_feet(words: str) -> Optional[float]:
    """Pure logic. A bare number of three to five digits read as feet (the model passes "chicken, 1500": live check
    2026-11-24); never a year (1900 to 2099), a temperature ("240 degrees"), a count of jars, minutes or pounds."""
    for hit in re.finditer(r"(?<![\d.])(\d{1,2},\d{3}|\d{3,5})(?![\d.]|\s*(?:%|°|degrees?|lb|pounds?|minutes?|min|"
                           r"jars?|quarts?|pints?))", str(words or ""), re.I):
        value = float(hit.group(1).replace(",", ""))
        if not 1900 <= value <= 2099:
            return value
    return None


def _altitude(context, words: str) -> tuple:
    """(feet, where it came from) from an altitude he said with its unit, else his town's elevation, else a bare
    number (`bare_feet`), else (None, ""): a bare number never overrides a known elevation (review 2026-11-24:
    "in my 921" gave 10 lb where a town at 5,000 ft needs 15)."""
    said = feet_in(words)
    if said is not None:
        return said, "the altitude you said"
    try:
        from core import weather

        got = weather.card(context)
        if got.get("elevation") is not None:
            return float(got["elevation"]) * 3.28084, f"{got.get('place') or 'your town'}'s elevation"
    except Exception:  # noqa: BLE001 - no forecast: a bare number, else asked
        pass
    bare = bare_feet(words)
    return (bare, "the altitude you said") if bare is not None else (None, "")


TESTED = ("Follow a tested recipe (the USDA's or the National Center for Home Food Preservation's) for preparing the "
          "food and its headspace.")


def say(context, words: str) -> str:
    """The answer for what he said (see the module's opening).
    A lean fish (bass, catfish) isn't in the USDA's tested fish time, so it gets the tested-recipe answer, never 100
    minutes.
    The altitude: one he said with its unit, else his town's, else a bare number. A food it has no time for gets
    the list of the foods it has (whole tomatoes in water among them).
    A sweep, 2026-12-02: a pressure asked with no food ("what pressure for canning at 3000 feet?") is the gauges'
    pressure at his altitude; a low-acid food asked of a water bath ("can I water bath green beans?", "tomatoes and
    green beans together", pumpkin, soup) is `bath_no`'s plain no first, for botulism; an Instant Pot is no canner,
    whatever food is named; several pressure foods in one jar never get the first one's time (`_MIXED`); a pressure
    asked of a low-acid food the table hasn't carries its cautions, and of jam or fruit is a water bath's. The altitude rule asked by itself (`ALTITUDE_ASK`, nothing else in it)
    is `ALTITUDE` (a sweep, 2026-12-03); a food it doesn't know asked at altitude keeps the tested-recipe answer."""
    no = bath_no(context, words)  # a water bath asked of a low-acid food: a plain no first, before any time
    if no:
        return no
    if re.search(r"\b(?:instant ?pot|pressure cooker|multi[- ]?cooker|electric pressure)\b", str(words or ""), re.I):
        # whatever food is named: an Instant Pot is no canner (the second review: it had been given canner times)
        return ("An Instant Pot or an electric pressure cooker isn't a canner: none is tested for canning (they don't "
                "hold a known pressure or cool down the way the times assume). Use a stovetop pressure canner, one "
                "big enough to hold at least 4 quart jars. " + TESTED)
    if ALTITUDE_ASK.fullmatch(str(words or "").split(" (after:")[0].strip()):  # the rule itself, asked alone
        return ALTITUDE
    if len(_pressure_foods(words)) > 1:  # carrots and chicken: never the carrots' 25 minutes (the second review)
        return _MIXED + " " + TESTED
    found = food_in(words)
    asks_pressure = re.search(r"\b(?:what|how much|how many) (?:pressure|psi|pounds?(?: of pressure)?)\b|\bpressure "
                              r"(?:for|at|should)\b", str(words or ""), re.I)
    if found is None and asks_pressure and low_acid_named(words):  # a low-acid food the table hasn't: its cautions
        return ("That food is low-acid, so a pressure canner, by a tested recipe for its time; the pressure is your "
                "altitude's (a weighted gauge at 10 lb up to 1,000 ft, 15 above; a dial gauge 11 lb up to 2,000 ft, "
                "more above)." + _cautions(list(dict.fromkeys(low_acid_named(words)))) + " " + TESTED)
    if found is None and asks_pressure and _ACID_FOOD.search(str(words or "")):
        return ("Jam, fruit and tomatoes are acid foods (tomatoes with their added lemon juice or citric acid): they "
                "go in a boiling-water canner by a tested recipe, no pressure needed; ask \"how long do I water bath "
                "peaches?\" for one I have. " + TESTED)
    if found is None and not low_acid_named(words) and not _ACID_FOOD.search(str(words or "")) and \
            not NOT_THESE.search(str(words or "")) and re.search(
            r"\b(?:what|how much|how many) (?:pressure|psi|pounds?(?: of pressure)?)\b|\bpressure (?:for|at|should)\b",
            str(words or ""), re.I):
        feet, source = _altitude(context, words)
        if feet is None:
            return ("The pressure depends on your altitude (USDA): a weighted gauge at 10 lb up to 1,000 ft, 15 lb "
                    "above; a dial gauge at 11 lb up to 2,000 ft, 12 to 4,000, 13 to 6,000, 14 to 8,000. The minutes "
                    "don't change with altitude. Tell me your elevation and I'll say yours.")
        weighted, dial = pressure_for(feet)
        return (f"At {feet:,.0f} ft ({source}): {weighted} lb on a weighted gauge" + (
            f", or {dial} lb on a dial gauge" if dial else "; above 8,000 ft, check your canner's manual for a dial "
            "gauge") + " (USDA). The processing minutes don't change with altitude; vent the canner 10 minutes first. "
            + TESTED)
    if found is None:
        return ("I only give processing times I have from the USDA's tested tables (green beans, corn, carrots, "
                "potatoes, beets, green peas, dried beans or peas, meat, chicken, stock, salmon or trout, crushed "
                "tomatoes, whole tomatoes in water, peaches, applesauce). "
                "For anything else, use a tested recipe from the National Center for Home Food Preservation; never "
                "guess a time.")
    how, name = found
    jar = jar_in(words)
    feet, source = _altitude(context, words)
    if how == "pressure":
        _ws, pints, quarts, pack = PRESSURE[name]
        never = ""  # a water bath asked is bath_no's, answered before this
        # both sizes always (the model names a jar he never said: live check 2026-11-24), the one asked first
        times = (f"{pints} minutes for pints" + (f" and {quarts} for quarts" if quarts else ", pints only: quarts "
                                                 "aren't tested"))
        if jar == "quarts" and quarts:
            times = f"{quarts} minutes for quarts and {pints} for pints"
        out = never + f"{name.capitalize()} ({pack}) go in the pressure canner: {times}."
        if feet is None:
            out += (" The pressure depends on your altitude: a weighted gauge at 10 lb up to 1,000 ft, 15 above; a "
                    "dial gauge at 11 lb up to 2,000 ft, more above. Tell me your elevation and I'll say yours.")
        else:
            weighted, dial = pressure_for(feet)
            out += (f" At {feet:,.0f} ft ({source}): {weighted} lb on a weighted gauge"
                    + (f", or {dial} lb on a dial gauge." if dial else "; above 8,000 ft, check your canner's manual "
                       "for a dial gauge."))
        out += " Vent the canner 10 minutes before you bring it to pressure, and let it come down on its own."
        return out + " " + TESTED
    _ws, table, pack = WATER_BATH[name]
    jars = sorted(table, key=lambda j: j != jar)  # both sizes, the one asked first
    if feet is None:
        said = "; ".join(f"{j}: {table[j][0]} minutes up to 1,000 ft, {table[j][1]} to 3,000, {table[j][2]} to "
                         f"6,000, {table[j][3]} above" for j in jars)
        return f"{name.capitalize()} ({pack}) go in a boiling-water canner: {said}. " + TESTED
    i = band(feet)
    said = " and ".join(f"{table[j][i]} minutes for {j}" for j in jars)
    return (f"{name.capitalize()} ({pack}) go in a boiling-water canner: at {feet:,.0f} ft ({source}, "
            f"{BANDS[i][1]}), {said}, counted from when the water's at a full boil over the jars. " + TESTED)


def _tool(context, arguments: dict) -> str:
    """Tool canning_time: `say` on his words."""
    return say(context, " ".join(str(arguments.get(k) or "") for k in ("question", "food", "jar", "altitude")))


def register_canning_time_actions(registry) -> None:
    """Registers canning_time.
    Reached by "what pressure to can...", never a bare "what pressure" (tires).
    His own words, never the model's (`prompt_arg`)."""
    from core.assistant_actions import AssistantAction

    registry.register(AssistantAction(
        name="canning_time", domain="kitchen",
        description="How long to process home-canned jars and at what pressure, from the USDA's tested tables, "
                    "adjusted for his altitude: pressure canning (green beans, corn, meat, chicken, stock...) or a "
                    "boiling-water bath (tomatoes, peaches, applesauce). Logging jars he put up is put_up_jars.",
        parameters={"type": "object", "properties": {
            "question": {"type": "string", "description": "his words: the food, pints or quarts, any altitude"}},
            "required": ["question"]},
        handler=_tool, prompt_arg="question",  # his own words, never the model's (live check 2026-11-25: it sent the tool's description)
        trigger_phrases=("how long do i process", "how long to process", "processing time",
                                        "process time", "pressure can", "pressure canner", "water bath",
                                        "water-bath", "how long to can", "how long do i can", "canning time",
                                        "pressure to can", "pressure for canning", "pressure should i can",
                                        "pressure do i can", "pounds of pressure for"),
    ))
