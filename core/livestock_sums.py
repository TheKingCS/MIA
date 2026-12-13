"""
core.livestock_sums
=====================

Livestock's land, water and a steer's cost, in code (a stubbed sweep, 2026-12-01: "how many acres for a cow?", "how
many chickens can I keep on half an acre?", "how much water does a cow drink a day?" and "how much does it cost to
raise a steer?" all went to the model). Typical figures from extension guides, said as typical, never as his:

- **Land** (`land_for`): pasture an animal needs (`ANIMALS`: a beef cow with her calf 1.5 to 2 acres of good pasture
  where it rains, far more in dry country; goats 6 to 8 an acre of browse; sheep 4 to 6; pigs rotated 10 to 20;
  free-ranging hens 100 to 200, said in square feet when it's under a quarter acre; a horse 1.5 to 2), for the count
  his words say, how many fit the acres he says ("how many cows on 5 acres?"), or whether his count fits his acres
  ("can I keep 3 cows on 5 acres?"); winter hay said for the grazers only.
- **Water** (`water_for`): what each drinks a day, for the count his words say, his own flock's for "my chickens",
  else said as each one's; and a month of it.
- **A steer** (`steer_cost`): a weaned calf to about 1,150 lb on grass and hay in 12 to 14 months, its hay, the
  butcher's kill fee and cut and wrap by hanging weight, and the beef to take home a pound; for the count he says.
  A dairy goat's or a family cow's year (`dairy_keep`, `DAIRY`: hay, grain on the milk stand, minerals and the vet,
  breeding) is the same tool's (a sweep, 2026-12-01: "how much does a dairy goat cost to keep?" went to the model).
- **What they give** (`yield_of`): a dairy goat's and a family cow's milk a day and a year, a sheep's fleece; and **meat
  chickens' cost** (`broiler_cost`): the chick, the breed's feed, bedding and processing, a bird, a pound and a batch
  (a sweep, 2026-12-01: both went to the model); a turkey's the same way (`turkey_cost`, `TURKEY`: a broad-breasted
  poult to about 18 weeks on about 80 lb of feed).
- **The best layers** (`best_layers`): the common laying breeds, eggs a year, egg color and what each is good for.
- **What a bird lays** (`lay_rate`): a duck's, a hen's, quail's, a turkey's, a goose's or a guinea's eggs a year;
  and (`bird_feed`, a sweep 2026-12-03) a duck's, quail's, turkey's or goose's feed, quail for a family's eggs and
  when quail and ducks start laying.

Read only.
"""

from __future__ import annotations

import math
import re
from typing import Optional

# name: (words that name it, acres each (low, high) or None, an acre carries (low, high) or None, gallons a day)
ANIMALS = {
    "cow": (r"cows?|cattle|steers?|heifers?|beef|calf|calves", (1.5, 2.0), None, (10, 20)),
    "horse": (r"horses?|pon(?:y|ies)|donkeys?|mules?", (1.5, 2.0), None, (5, 12)),
    "goat": (r"goats?", None, (6, 8), (1, 3)),
    "sheep": (r"sheep|lambs?|ewes?", None, (4, 6), (1, 3)),
    "pig": (r"pigs?|hogs?|swine", None, (10, 20), (2, 5)),
    "hen": (r"chickens?|hens?|layers?|birds?", None, (100, 200), (0.12, 0.25)),
    "rabbit": (r"rabbits?", None, None, (0.12, 0.25)),
}
PLURAL = {"cow": "cows", "horse": "horses", "goat": "goats", "sheep": "sheep", "pig": "pigs", "hen": "hens",
          "rabbit": "rabbits"}
GRAZERS = ("cow", "horse", "goat", "sheep")  # the ones fed hay through the winter
SQFT_ACRE = 43560
_COUNT = {"a": 1, "an": 1, "one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "six": 6, "seven": 7, "eight": 8,
          "nine": 9, "ten": 10, "twelve": 12, "twenty": 20, "a dozen": 12, "a couple of": 2, "a couple": 2, "a few": 3}
_NUMBER = r"(\d[\d,]{0,7}|a couple(?: of)?|a few|a dozen|an?|one|two|three|four|five|six|seven|eight|nine|ten|twelve|twenty)"
STEER = {"calf": (1500, 2200), "hay_tons": 2.5, "hay_ton": (120, 200), "vet": (100, 200), "kill": 100,
         "cut_lb": (1.00, 1.25), "hanging": 700, "home": 475}


def animal_in(words: str) -> Optional[str]:
    """Pure logic. The animal his words name ("cow", "goat", "hen"...), or None."""
    said = str(words or "").lower()
    return next((name for name, (pattern, *_r) in ANIMALS.items() if re.search(rf"\b(?:{pattern})\b", said)), None)


def count_in(words: str, animal: str) -> Optional[int]:
    """Pure logic. How many of the animal his words say ("2 cows", "1,000 hens", "a dozen hens", "ten goats"), or
    None."""
    pattern = ANIMALS[animal][0]
    found = re.search(rf"\b{_NUMBER}\s+(?:\w+\s+)?(?:{pattern})\b", str(words or ""), re.I)
    if not found:
        return None
    raw = found.group(1).lower().replace(",", "")
    return int(raw) if raw.isdigit() else _COUNT.get(raw)


def acres_in(words: str) -> Optional[float]:
    """Pure logic. The land his words say ("5 acres", "half an acre", "1.5 acres", "an acre"), or None."""
    said = str(words or "").lower()
    if re.search(r"\bhalf an? acre\b", said):
        return 0.5
    if re.search(r"\b(?:a|an|one|per) acre\b", said):
        return 1.0
    found = re.search(r"\b(\d+(?:\.\d+)?)\s*acres?\b", said)
    return float(found.group(1)) if found else None


def _fmt(value: float) -> str:
    """Pure logic. A figure as said: two places under 1, one under 10, whole above."""
    if value < 1:
        return f"{value:.2f}".rstrip("0").rstrip(".")
    return f"{value:,.1f}".rstrip("0").rstrip(".") if value < 10 else f"{value:,.0f}"


def _range(low: float, high: float, unit: str = "") -> str:
    """Pure logic. "2 to 3 acres", "about 5 gallons"."""
    said = f"about {_fmt(low)}" if _fmt(low) == _fmt(high) else f"{_fmt(low)} to {_fmt(high)}"
    return said + (f" {unit}" if unit else "")


def _flock_count(context) -> Optional[int]:
    """His hens, from his flock, or None."""
    book = getattr(context, "flock", None)
    hens = sum(int(getattr(f, "hens", 0) or 0) for f in (getattr(book, "flocks", None) or []))
    return hens or None


def _his_count(context, words: str, animal: str) -> tuple[Optional[int], bool]:
    """(how many, whether it's his own): the count his words say; for "my chickens" his flock's; else None."""
    said = count_in(words, animal)
    if said is not None:
        return said, False
    if animal == "hen" and re.search(r"\b(?:my|our)\s+(?:chickens|hens|flock|layers|birds)\b", str(words), re.I):
        mine = _flock_count(context)
        if mine:
            return mine, True
    return None, False


def _area(acres_low: float, acres_high: float) -> str:
    """Pure logic. Land as said: square feet under a quarter acre, else acres."""
    if acres_high < 0.25:
        return f"{_range(acres_low * SQFT_ACRE, acres_high * SQFT_ACRE, 'square feet')} of ground"
    return f"{_range(acres_low, acres_high, 'acres')} of pasture"


def _capacity(animal: str, acres: float) -> tuple[int, int]:
    """Pure logic. How many of the animal an area carries, (low, high)."""
    _p, each, per_acre, _w = ANIMALS[animal]
    if each:
        return math.floor(acres / each[1]), math.floor(acres / each[0])
    return math.floor(acres * per_acre[0]), math.floor(acres * per_acre[1])


def _land_words(acres: float) -> str:
    """Pure logic. "half an acre", "an acre", "5 acres"."""
    return "half an acre" if acres == 0.5 else "an acre" if acres == 1 else f"{acres:g} acre{'s' if acres != 1 else ''}"


def land_for(context, words: str = "") -> str:
    """For "how many acres for a cow?", "how many goats on 2 acres?" or "can I keep 3 cows on 5 acres?": the land for
    the count his words say, how many fit his acres, or whether his count fits; a question back when no animal is
    named."""
    animal = animal_in(words)
    if animal is None or animal == "rabbit":
        return "Which animal? Like \"how many acres for 2 cows?\" or \"how many goats on 2 acres?\""
    acres = acres_in(words)
    many, mine = _his_count(context, words, animal)
    name = PLURAL[animal]
    steer = bool(re.search(r"\bsteers?\b", str(words), re.I))
    if acres is not None and many is not None and not re.search(r"\bhow many\b", str(words), re.I):
        low, high = _capacity(animal, acres)
        fits = "fits" if many <= low else "is at the edge of what fits" if many <= high else "is more than fits"
        said = (f"{many:,} {name if many != 1 else animal} on {_land_words(acres)} {fits}: it carries about "
                f"{_range(low, high)} {name}")
    elif acres is not None:
        low, high = _capacity(animal, acres)
        if high == 0:
            said = f"{_land_words(acres)[:1].upper() + _land_words(acres)[1:]} is less than one {animal} needs on pasture"
        elif low == 0:
            said = f"On {_land_words(acres)}: about 1 {animal}" + (", 2 on the best pasture" if high > 1 else "")
        else:
            said = f"On {_land_words(acres)}: {_range(low, high)} {name}"
    else:
        _p, each, per_acre, _w = ANIMALS[animal]
        shown = many or 1
        if each:
            low, high = each[0] * shown, each[1] * shown
        else:
            low, high = shown / per_acre[1], shown / per_acre[0]
        who = ("your " if mine else "") + (f"{shown:,} {name}" if shown != 1 else ("a steer" if steer else f"a {animal}"))
        said = f"{who[:1].upper() + who[1:]}: {_area(low, high)}" + ("" if many else " each")
    rule = {"cow": "a steer or a beef cow with her calf needs 1.5 to 2 acres of good pasture where it rains well, 10 "
                   "or more in dry country",
            "horse": "a horse needs 1.5 to 2 acres of good pasture",
            "goat": "goats browse brush more than they graze: 6 to 8 an acre",
            "sheep": "4 to 6 sheep an acre of good pasture",
            "pig": "pigs rotated through paddocks: 10 to 20 an acre, moved before they root it bare",
            "hen": "free-ranging hens: 100 to 200 an acre, moved around so the ground recovers; a fixed run is 10 "
                   "square feet a bird"}[animal]
    winter = ", and you still feed hay through the winter" if animal in GRAZERS else ""
    return f"{said} ({rule}). That's typical, from extension guides: your rain, soil and grass decide it{winter}."


def water_for(context, words: str = "") -> str:
    """For "how much water does a cow drink a day?": each animal's day, for the count his words say (his flock for "my
    chickens", else each one's), and a month."""
    animal = animal_in(words)
    if animal is None:
        return "Which animal? Like \"how much water do 2 cows drink a day?\""
    many, mine = _his_count(context, words, animal)
    low, high = ANIMALS[animal][3]
    if many is None:
        head = f"Each {animal} drinks"
        many = 1
    else:
        head = (f"Your {many} {PLURAL[animal]} drink" if mine else
                f"{'A' if many == 1 else many} {PLURAL[animal] if many != 1 else animal} drink{'s' if many == 1 else ''}")
    out = (f"{head} {_range(low * many, high * many, 'gallons')} a day, "
           f"{_range(low * many * 30, high * many * 30, 'gallons')} a month")
    extra = " and when milking or nursing" if animal in ("cow", "goat", "sheep") else ""
    return out + f". More in the heat{extra}; keep it from freezing in winter. Typical figures, from extension guides."


# a dairy animal's year: (hay lb a year, grain lb a year on the milk stand, grain price a lb (low, high), minerals,
# worming, hooves and the vet (low, high), breeding (low, high), buying one (low, high)); extension figures
DAIRY = {
    "dairy goat": (1_400, 300, (0.30, 0.45), (75, 200), (50, 100), (250, 500)),
    "family cow": (8_000, 1_800, (0.25, 0.40), (200, 500), (75, 150), (1_500, 3_000)),
}


def dairy_keep(words: str = "") -> str:
    """Pure logic. A dairy goat's or a family cow's year (the one his words name): hay (on dry lot, less on pasture),
    grain on the milk stand, minerals and the vet, breeding, at the steer's hay prices; for the count his words say.
    Goats are said in pairs: one alone cries and frets."""
    from core.region import money

    said = str(words or "")
    kind = "family cow" if re.search(r"\b(?:cows?|heifers?|jerseys?)\b", said, re.I) else "dairy goat"
    hay_lb, grain_lb, grain_price, care, breed, buy = DAIRY[kind]
    many = count_in(said, "cow" if kind == "family cow" else "goat") or 1
    hay = (hay_lb / 2000 * STEER["hay_ton"][0], hay_lb / 2000 * STEER["hay_ton"][1])
    grain = (grain_lb * grain_price[0], grain_lb * grain_price[1])
    low, high = hay[0] + grain[0] + care[0] + breed[0], hay[1] + grain[1] + care[1] + breed[1]
    m = lambda v: money(v, ",.0f")  # noqa: E731
    out = (f"A {kind} a year: about {hay_lb:,} lb of hay ({m(hay[0])} to {m(hay[1])}; pasture or browse half the year "
           f"cuts it near half), {grain_lb:,} lb of grain on the milk stand ({m(grain[0])} to {m(grain[1])}), minerals, "
           f"worming, hooves and the vet ({m(care[0])} to {m(care[1])}), and breeding ({m(breed[0])} to {m(breed[1])}): "
           f"about {m(low)} to {m(high)} a year, {m(low / 12)} to {m(high / 12)} a month.")
    if many > 1:
        out += f" For {many}: about {m(low * many)} to {m(high * many)} a year."
    if kind == "dairy goat":
        out += (f" Buying a doe runs {m(buy[0])} to {m(buy[1])}; keep two at least, since a lone goat frets. A good "
                "doe gives about 1,800 lb (210 gallons) over a 10-month lactation.")
    else:
        out += (f" Buying one runs {m(buy[0])} to {m(buy[1])}; a Jersey gives 4 to 6 gallons a day at her peak, so "
                "plan for what you can't drink (a calf, pigs, cheese, butter).")
    return out + " Typical late-2026 prices; your hay's price is the biggest part."


def steer_cost(context, words: str = "") -> str:
    """For "how much does it cost to raise a steer?": a weaned calf to about 1,150 lb, its hay, the butcher, and the
    beef to take home a pound, for the count he says, at typical prices said as typical; a dairy goat's or a family
    cow's year to keep is `dairy_keep` (dairy words with no steer or beef named)."""
    from core.region import money

    said = str(words or "")
    if re.search(r"\b(?:dairy|milk(?:ing)?|goats?|family cow|jerseys?)\b", said, re.I) and \
            not re.search(r"\b(?:steers?|beef)\b", said, re.I):  # never a steer kept a year, a dairy steer (the review)
        return dairy_keep(words)

    s = STEER
    many = count_in(words, "cow") or 1
    hay = (s["hay_tons"] * s["hay_ton"][0], s["hay_tons"] * s["hay_ton"][1])
    cut = (s["kill"] + s["hanging"] * s["cut_lb"][0], s["kill"] + s["hanging"] * s["cut_lb"][1])
    low = s["calf"][0] + hay[0] + s["vet"][0] + cut[0]
    high = s["calf"][1] + hay[1] + s["vet"][1] + cut[1]
    m = lambda v: money(v, ",.0f")  # noqa: E731
    total = (f" For {many}: about {m(low * many)} to {m(high * many)}, for about {s['home'] * many:,} lb of beef."
             if many > 1 else "")
    return (f"A steer from a weaned calf (about 500 lb, {m(s['calf'][0])} to {m(s['calf'][1])}) to about 1,150 lb on "
            f"grass and hay takes 12 to 14 months: about {s['hay_tons']:g} tons of hay for the winter ({m(hay[0])} to "
            f"{m(hay[1])}), minerals and the vet ({m(s['vet'][0])} to {m(s['vet'][1])}), and the butcher's kill fee "
            f"and cut and wrap on about {s['hanging']} lb hanging ({m(cut[0])} to {m(cut[1])}): about {m(low)} to "
            f"{m(high)} a steer, for about {s['home']} lb of beef to take home, {money(low / s['home'])} to "
            f"{money(high / s['home'])} a pound.{total} Typical late-2026 prices; cattle prices swing a lot, so price "
            "the calf locally. Selling halves or quarters to neighbors pays for yours.")


# laying breeds: (name, eggs a year (low, high), egg color, what it's good for); extension and hatchery figures
LAYERS = (
    ("ISA Brown, Golden Comet and other sex-link hybrids", (280, 320), "brown",
     "the most eggs, gentle, but they lay hard for 2 to 3 years and slow down sooner"),
    ("White Leghorn", (250, 300), "white", "light eaters, flighty, do well in heat"),
    ("Australorp", (250, 300), "brown", "calm, cold-hardy, keeps laying in winter better than most"),
    ("Rhode Island Red", (200, 280), "brown", "tough, cold-hardy, good foragers"),
    ("Plymouth Rock (Barred Rock)", (200, 280), "brown", "friendly, cold-hardy, a dual-purpose bird for meat too"),
    ("Orpington (Buff)", (180, 250), "brown", "very calm, cold-hardy, broody, a good dual-purpose bird"),
    ("Easter Egger", (200, 250), "blue or green", "hardy, colorful eggs that sell well at a stand"),
)


# a bird's eggs a year (low, high) and how they come; hatchery and extension figures
LAYS = {
    "duck": (r"ducks?", (150, 340), "a Khaki Campbell or a Runner near the top, a Pekin about 150 to 200; ducks lay "
                                    "early in the morning and keep on through winter better than hens"),
    "chicken": (r"chickens?|hens?", (200, 300), "a good layer's first two years; less each year after and in short "
                                               "winter days"),
    "quail": (r"quail|coturnix", (250, 300), "coturnix, laying from about 7 weeks old"),
    "turkey": (r"turkeys?", (80, 100), "mostly spring and summer"),
    "goose": (r"geese|goose", (30, 60), "in spring only"),
    "guinea": (r"guineas?|guinea fowl|guinea hens?", (80, 100), "spring to fall, often in hidden nests"),
}


# a bird's feed a day in lb, its own layer or grower ration (the usual extension figures), free range less
BIRD_FEED = {"duck": (0.33, 0.4, "a waterfowl or layer ration, with water deep enough to dunk their heads"),
             "quail": (0.045, 0.055, "a game bird ration, 20 to 24% protein (layer feed is too low for them)"),
             "turkey": (0.5, 1.0, "a game bird or turkey ration, 28% protein while they're young"),
             "goose": (0.3, 0.6, "mostly grass when they can graze, a waterfowl ration on top")}
QUAIL_EGG_SHARE = 5  # about five quail eggs to a hen's


def bird_feed(words: str) -> Optional[str]:
    """Pure logic. For "how much do ducks eat?", "how many quail do I need?" or "how long do quail take to lay?": a
    duck's, quail's, turkey's or goose's feed a day (`BIRD_FEED`, for the birds his words count), quail for a family's
    eggs (`QUAIL_EGG_SHARE`), or quail's and ducks' start of lay; None for anything else."""
    said = str(words or "")
    bird = next((b for b, rx in (("duck", r"\bducks?\b"), ("quail", r"\b(?:quail|coturnix)\b"), ("turkey", r"\bturkeys?\b"),
                                 ("goose", r"\b(?:goose|geese)\b")) if re.search(rx, said, re.I)), None)
    if bird is None:
        return None
    # when they start: never how long they lay, when they stop, or again after a molt (the review)
    if bird in ("quail", "duck") and not re.search(r"\b(?:stop\w*|again|molt\w*|each year|a year|for)\b", said, re.I) \
            and re.search(r"\bhow (?:long|old|soon)\b[^?]*\b(?:take to|until|till|before|start|begin)\w*\b[^?]*\blay|\bwhen "
                          r"(?:do|will|does|should)\b[^?]*\b(?:start|begin)\w*\s+(?:to\s+)?lay", said, re.I):
        return ("Coturnix quail start laying at about 6 to 8 weeks old, and lay about an egg a day with 14 hours of light."
                if bird == "quail" else "Ducks start laying at about 5 to 7 months old (Khaki Campbells and Runners "
                "sooner, Pekins later), often in the early morning; keep them in till midmorning to find the eggs.")
    # eggs asked: the eggs' answer, never the feed's or a family's quail (the review)
    if re.search(r"\beggs?\b|\blay(?:s|ing)?\b", said, re.I):
        return None
    if bird == "quail" and re.search(r"\bhow many quail (?:do|should|would|will) (?:i|we) (?:need|get|keep)\b", said,
                                     re.I) and not re.search(r"\b(?:cage|coop|pen|hutch|space|room|recipe)\b", said, re.I):
        family = re.search(rf"\b({_WORD_NUM})\s+(?:people|of us)\b|\bfamily of ({_WORD_NUM})\b", said, re.I)
        people = _as_number(family.group(1) or family.group(2)) if family else 0
        week = people * 7 if people else 12  # a hen's egg a person a day, else a dozen a week
        quail = math.ceil(week * QUAIL_EGG_SHARE / 6)  # a quail lays about 6 a week
        whose = f"for {people} people at a hen's egg each a day" if people else "for about a dozen hen's eggs a week"
        return (f"Quail eggs are about a fifth of a hen's, so {whose} it takes about {week * QUAIL_EGG_SHARE} quail eggs: "
                f"about {quail} laying quail at about 6 a week each, plus a male for every 4 or 5 hens only if you want "
                "fertile eggs. A cage of about 1 sq ft a bird, 14 hours of light, and they're laying 7 weeks from "
                "hatching.")
    if not re.search(r"\b(?:eat|eats|feed|food)\b", said, re.I):
        return None
    low, high, ration = BIRD_FEED[bird]
    count = re.search(rf"\b({_WORD_NUM})\s+(?:\w+\s+)?(?:ducks?|quail|turkeys?|geese|goose)\b", said, re.I)
    many = max(1, _as_number(count.group(1))) if count else 1
    name = {"duck": "duck", "quail": "quail", "turkey": "turkey", "goose": "goose"}[bird]
    many_name = {"duck": "ducks", "quail": "quail", "turkey": "turkeys", "goose": "geese"}[bird]
    who = f"{many} {many_name}" if many > 1 else f"a grown {name}"
    day = (low * many, high * many)
    week = f", {_lb(day[0] * 7)} to {_lb(day[1] * 7)} lb a week" if re.search(r"\ba week\b|\bweekly\b", said, re.I) else ""
    return (f"{who[0].upper()}{who[1:]} eat{'s' if many == 1 else ''} about {_lb(day[0])} to {_lb(day[1])} lb of feed a day"
            f"{week} (about {day[0] * 30:,.0f} to {day[1] * 30:,.0f} lb a month): {ration}. Free-ranging cuts it, and they "
            "eat more in the cold.")


_WORD_NUM = r"\d{1,4}|a dozen|two dozen|one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|fifteen|twenty"
_NUM_WORDS = {"a dozen": 12, "two dozen": 24, "one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "six": 6, "seven": 7,
              "eight": 8, "nine": 9, "ten": 10, "eleven": 11, "twelve": 12, "fifteen": 15, "twenty": 20}


def _as_number(word: str) -> int:
    """Pure logic. A count said in digits or words ("a dozen" is 12)."""
    return int(word) if word.isdigit() else _NUM_WORDS.get(word.lower(), 0)


def _lb(value: float) -> str:
    """Pure logic. Pounds as a person says them: two places under 10 without trailing zeros, whole above."""
    return f"{value:.2f}".rstrip("0").rstrip(".") if value < 10 else f"{value:,.0f}"


def lay_rate(context, words: str = "") -> str:
    """For "how many eggs does a duck lay?": a bird's eggs a year, about a week (only for a bird laying 3 or more a
    week at best: a turkey's, goose's or guinea's come in a season), and how they come (`LAYS`); a bird's
    feed, quail for a family and when they start laying are `bird_feed`'s (a sweep, 2026-12-02); for a
    flock counted ("12 hens") its eggs a week, dozens and a day; a day's share when asked by the day; typical figures,
    never his flock's (his own are get_eggs')."""
    fed = bird_feed(words)
    if fed:
        return fed
    said = str(words or "")
    best, longest = None, 0
    for name, (pattern, _rate, _note) in LAYS.items():
        found = re.search(rf"\b(?:{pattern})\b", said, re.I)
        if found and len(found.group(0)) > longest:
            best, longest = name, len(found.group(0))
    if best is None:
        return "Which bird? I know a duck's, a hen's, quail's, a turkey's, a goose's and a guinea's."
    _pattern, (low, high), note = LAYS[best]
    # a week's share only when it's a few or more: a turkey's or goose's few a year read "about 2 to 2 a week" (a sweep,
    # 2026-12-13), and theirs come in a season, not spread over the year
    weekly = f", about {low / 52:.0f} to {high / 52:.0f} a week" if high / 52 >= 3 else ""
    said_out = (f"A laying {best} gives about {low} to {high} eggs a year{weekly}: {note}. Typical figures from "
                f"hatcheries and extension guides.")
    flock = re.search(r"\b(\d{1,4})\s+(?:laying\s+)?(?:\w+\s+)?(?:ducks?|hens?|chickens?|quail|coturnix|turkeys?|geese|"
                      r"guineas?|birds?|layers)\b", said, re.I)
    if flock and int(flock.group(1)) > 1:
        n = int(flock.group(1))
        week = (low * n / 52, high * n / 52)
        said_out = (f"{n} laying {best if best not in ('quail', 'goose') else ('quail' if best == 'quail' else 'geese')}"
                    f"{'s' if best not in ('quail', 'goose') else ''} give about {week[0]:,.0f} to {week[1]:,.0f} "
                    f"eggs a week ({week[0] / 12:,.1f} to {week[1] / 12:,.1f} dozen), {low * n / 365:,.1f} to "
                    f"{high * n / 365:,.1f} a day, at their best; " + said_out[0].lower() + said_out[1:])
    elif re.search(r"\b(?:a|per|each) day\b", said, re.I):
        said_out = f"About {low / 365:.1f} to {high / 365:.1f} eggs a day from each, at best. " + said_out
    return said_out


def best_layers(context, words: str = "") -> str:
    """For "what's the best breed of chicken for eggs?": the common laying breeds, eggs a year and what each is good
    for, the most first, with how to choose (cold winters, selling eggs, a bird that lasts)."""
    lines = "; ".join(f"{name}: about {low} to {high} {color} eggs a year, {note}" for name, (low, high), color, note
                      in LAYERS)
    return ("For eggs: " + lines + ". For the most eggs, the sex-link hybrids; for cold winters and years of laying, "
            "Australorps or Rhode Island Reds; for selling at a stand, a mix of colors (Easter Eggers' blue and green "
            "with brown) sells well. Every breed lays less in its second year and after, and less in short winter "
            "days without added light. Typical figures from hatcheries and extension guides.")


# a meat bird's typical late-2026 costs: the chick, feed a pound, bedding and grit, a processor's fee a bird
BROILER = {"chick": (2.5, 4.5), "feed_lb": (0.35, 0.55), "other": (0.5, 1.5), "processor": (4.0, 7.0)}
_BIRDS = re.compile(r"\b(\d{1,4})\s+(?:\w+\s+){0,2}(?:chickens?|birds?|broilers?|chicks?|cornish|rangers?)\b", re.I)


TURKEY = {"poult": (8.0, 15.0), "feed_lb": 80, "other": (2.0, 5.0), "processor": (15.0, 30.0), "dressed": 20.0}


def turkey_cost(words: str = "") -> str:
    """For "how much does it cost to raise a turkey?": a broad-breasted bird to about 18 weeks, its poult, about 80
    lb of feed at the broiler's feed price, bedding (its own figure), and processing, a pound of the meat, and the flock's for the
    count his words say (one unless said)."""
    from core.region import money

    found = re.search(r"\b(\d{1,3})\s+(?:\w+\s+){0,2}turkeys?\b", str(words or ""), re.I)
    birds = int(found.group(1)) if found else 1
    t, feed = TURKEY, BROILER["feed_lb"]
    low = t["poult"][0] + t["feed_lb"] * feed[0] + t["other"][0]
    high = t["poult"][1] + t["feed_lb"] * feed[1] + t["other"][1]
    m = lambda v: money(v, ",.2f")  # noqa: E731
    out = (f"A broad-breasted turkey raised to about 18 weeks: the poult {m(t['poult'][0])} to {m(t['poult'][1])}, "
           f"about {t['feed_lb']} lb of feed ({m(t['feed_lb'] * feed[0])} to {m(t['feed_lb'] * feed[1])}) and bedding "
           f"({m(t['other'][0])} to {m(t['other'][1])}): about {m(low)} to {m(high)} a bird if you process it yourself, {m(low + t['processor'][0])} to "
           f"{m(high + t['processor'][1])} at a processor, about {m(low / t['dressed'])} to "
           f"{m((high + t['processor'][1]) / t['dressed'])} a pound for about {t['dressed']:g} lb dressed.")
    if birds > 1:
        out += f" For {birds}: about {money(low * birds, ',.0f')} to {money((high + t['processor'][1]) * birds, ',.0f')}."
    return out + (" Heritage breeds take 6 to 7 months and more feed for a smaller bird. Poults need a 95 F brooder "
                  "the first week and more protein than chicks (a 28% starter). Typical late-2026 prices; your feed "
                  "bag's price is the biggest part.")


def broiler_cost(context, words: str = "") -> str:
    """For "how much does it cost to raise chickens for meat?": a bird's chick, feed (the breed's pounds, from
    core/broiler_batch.BREEDS), bedding and processing, done yourself or by a processor, a pound of the meat, and the
    batch's for the count his words say (25 unless said); a turkey's is `turkey_cost`."""
    from core.broiler_batch import BREEDS, breed_of
    from core.homestead_sums import BROILER_DRESSED_LB
    from core.region import money

    if re.search(r"\bturkeys?\b", str(words or ""), re.I):
        return turkey_cost(words)

    breed = breed_of(words) or "cornish cross"
    weeks, feed_lb, _heat = BREEDS[breed]
    found = _BIRDS.search(str(words or ""))
    birds = int(found.group(1)) if found else 25
    b = BROILER
    low = b["chick"][0] + feed_lb * b["feed_lb"][0] + b["other"][0]
    high = b["chick"][1] + feed_lb * b["feed_lb"][1] + b["other"][1]
    dressed = BROILER_DRESSED_LB if breed == "cornish cross" else 4.0
    m = lambda v: money(v, ",.2f")  # noqa: E731
    return (f"A {breed.title()} raised to about {weeks} weeks: the chick {m(b['chick'][0])} to {m(b['chick'][1])}, about "
            f"{feed_lb} lb of feed ({m(feed_lb * b['feed_lb'][0])} to {m(feed_lb * b['feed_lb'][1])}), bedding and grit: "
            f"about {m(low)} to {m(high)} a bird if you process them yourself, {m(low + b['processor'][0])} to "
            f"{m(high + b['processor'][1])} at a processor. That's about {m(low / dressed)} to "
            f"{m((high + b['processor'][1]) / dressed)} a pound for about {dressed:g} lb dressed. For {birds}: about "
            f"{money(low * birds, ',.0f')} to {money((high + b['processor'][1]) * birds, ',.0f')}, plus the brooder, "
            "feeders and a tractor once. Typical late-2026 prices; your feed bag's price is the biggest part, and a "
            "few die young, so start a couple extra.")


# what an animal gives: (a day at its peak (low, high) or None, a year (low, high), the unit, the note); a year's
# milk from breed averages (a Nubian about 1,800 lb, an Alpine 2,400, a Nigerian Dwarf 700, a Jersey 17,000 to 20,000:
# 8.6 lb a gallon)
YIELDS = {
    ("goat", "milk"): ((0.75, 1.5), (150, 300), "gallons", "for a full-size dairy goat (Nubian, Alpine, LaMancha) "
                       "milked about 10 months; she kids each year to keep milking"),
    ("dwarf", "milk"): ((0.25, 0.5), (50, 100), "gallons", "for the small dairy breed, milked "
                        "about 10 months; richer milk, good for cheese"),
    ("cow", "milk"): ((4.0, 8.0), (1000, 2300), "gallons", "for a family Jersey or Guernsey milked twice a day (once a "
                      "day, or sharing with her calf, about half), a Holstein far more; she calves each year and is "
                      "dried off two months before"),
    ("sheep", "wool"): (None, (5.0, 10.0), "lb", "a wool breed's fleece, shorn each spring (hair sheep shed and give "
                        "none)"),
}
_GIVES = re.compile(r"\b(?P<what>milk|wool|fleece)\b", re.I)
_DWARF = re.compile(r"\b(?:nigerian(?: dwarf)?|dwarf goats?|mini(?:ature)? goats?)\b", re.I)


def yield_of(context, words: str = "") -> str:
    """For "how much milk does a goat give?": a day at her peak and a year, for the count his words say ("my goats":
    each), a Nigerian Dwarf's own; a sheep's fleece a year. Typical figures, said as typical."""
    words = str(words or "")
    animal = animal_in(words)
    found = _GIVES.search(words)
    what = "wool" if found and found.group("what").lower() in ("wool", "fleece") else "milk"
    key = ("dwarf", "milk") if animal == "goat" and what == "milk" and _DWARF.search(words) else (animal, what)
    if animal is None or key not in YIELDS:
        return ("Which animal and what it gives? I know a dairy goat's and a family cow's milk and a sheep's wool, "
                "like \"how much milk does a goat give?\"")
    peak, (ylow, yhigh), unit, note = YIELDS[key]
    many = count_in(words, animal) or 1
    name = "Nigerian Dwarf" if key[0] == "dwarf" else animal
    if many > 1:
        who, gives = f"{many} {PLURAL[animal]}", "give"
    elif re.search(r"\b(?:my|our)\s+(?:\w+\s+)?" + PLURAL[animal] + r"\b", words, re.I) and PLURAL[animal] != animal:
        who, gives = f"Each {name}", "gives"  # "my goats", no count: each one's
    else:
        who, gives = f"A {name}", "gives"
    if peak is None:
        return (f"{who} {gives} about {_range(ylow * many, yhigh * many, unit)} of {what} a year: {note}. Typical "
                "figures, from extension guides.")
    return (f"{who} {gives} about {_range(peak[0] * many, peak[1] * many, unit)} of {what} a day at the peak, {note}. "
            f"Over a year that's about {_range(ylow * many, yhigh * many, unit)}. Typical figures, from extension "
            "guides.")


def register_livestock_actions(registry) -> None:
    """Registers livestock_land, livestock_water, steer_cost (a dairy animal's year too), livestock_yield, lay_rate,
    best_layers and broiler_cost (a turkey's too) (read only); lay_rate answers a bird's feed too (`bird_feed`)."""
    from core.assistant_actions import AssistantAction

    words = {"type": "object", "properties": {"question": {"type": "string", "description": "his words"}},
             "required": []}
    for name, fn, description, phrases in (
        ("livestock_land", land_for, "How much pasture an animal needs, or how many fit his acres.",
         ("acres for a cow", "acres for cows", "how many goats on", "how many cows on", "how much land for")),
        ("livestock_water", water_for, "How much water his animals drink a day and a month.",
         ("water does a cow", "water do cows", "water does a goat", "water do chickens", "water do goats")),
        ("steer_cost", steer_cost,
         "What raising a steer for beef costs, and the beef a pound; or keeping a dairy goat or family cow a year.",
         ("raise a steer", "cost to raise a steer", "raise a beef", "raising a steer", "cost to keep a dairy goat")),
        ("livestock_yield", yield_of, "How much milk a dairy goat or a family cow gives, or a sheep's wool a year.",
         ("milk does a goat", "milk does a cow", "milk do goats", "wool does a sheep")),
        ("lay_rate", lay_rate, "How many eggs a duck, hen, quail, turkey, goose or guinea lays a year and a week; a "
                               "duck's, quail's, turkey's or goose's feed; quail for a family; when they start laying.",
         ("eggs does a duck lay", "eggs do ducks lay", "eggs does a quail lay", "how much do ducks eat")),
        ("best_layers", best_layers, "The best laying chicken breeds: eggs a year, egg color and what each is good "
                                     "for.",
         ("best breed for eggs", "best laying hens", "best egg layers", "best chickens for eggs")),
        ("broiler_cost", broiler_cost, "What raising meat chickens costs a bird, a pound and a batch.",
         ("raise chickens for meat", "raise meat chickens", "cost to raise broilers", "meat birds cost")),
    ):
        registry.register(AssistantAction(name=name, domain="flock", description=description, parameters=words,
                                          handler=lambda c, a, fn=fn: fn(c, str(a.get("question") or "")),
                                          prompt_arg="question", trigger_phrases=phrases))
