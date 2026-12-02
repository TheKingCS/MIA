"""
core.butchering
=================

The meat side of raising and hunting it, in code (a sweep, 2026-12-01: "how much meat will I get from a 250 pound
hog?", "how long do I smoke a pork butt?" and "how long should I let a deer hang?" went to the model). Typical
figures from extension meat-science guides, said as typical, never as his animal's:

- **What an animal gives** (`meat_yield`, `YIELDS`): its live weight (his words, else a typical one) to its hanging
  (carcass) weight by its dressing share, then the meat to take home by the cutting share (bone, fat and trim left),
  and the freezer room it takes (about 25 lb a cubic foot). A deer's "hanging" is its field-dressed weight, and its
  meat is boned out. These agree with the steer's and the pig's costs (core/livestock_sums.STEER,
  core/homestead_estimates.PIG).
- **Smoking** (`smoke_time`): each cut's pit temperature, its hours a pound (for the weight his words give) and the
  internal temperature it's done at, which is what decides it; "what's the best wood for smoking pork?" the woods
  that meat takes (`smoke_wood`, `WOODS`) and the ones never to burn for food.
- **Hanging** (`hang_time`): how long a carcass ages and at what temperature, and what to do when it's too warm.
"""

from __future__ import annotations

import re
from typing import Optional

LB_A_CUBIC_FOOT = 25  # meat packed in a freezer
# animal: (the words that name it, typical live weight, dressing share (low, high), cutting share (low, high), note)
YIELDS = {
    "hog": (r"hogs?|pigs?|porkers?|feeder pigs?", 250, (0.70, 0.74), (0.70, 0.78), ""),
    "steer": (r"steers?|beef|cows?|heifers?|cattle", 1150, (0.60, 0.63), (0.62, 0.70), ""),
    "lamb": (r"lambs?|sheep", 110, (0.48, 0.52), (0.70, 0.78), ""),
    "goat": (r"goats?|kids?|wethers?", 80, (0.45, 0.52), (0.70, 0.78), ""),
    # "doe", never "does": the verb would make a pig's question a deer's
    "deer": (r"deer|bucks?|doe|venison|whitetail", 150, (0.75, 0.80), (0.40, 0.50),
             "field-dressed weight, then boned-out meat"),
    "chicken": (r"chickens?|broilers?|meat birds?|roosters?|cornish", 6, (0.72, 0.75), (1.0, 1.0), "whole birds"),
    "turkey": (r"turkeys?", 25, (0.75, 0.80), (1.0, 1.0), "whole birds"),
    "rabbit": (r"rabbits?|fryers?", 5, (0.50, 0.58), (1.0, 1.0), "whole fryers"),
}
_WEIGHT = re.compile(r"(\d{1,3}(?:,\d{3})+|\d{1,4}(?:\.\d+)?)\s*(?:-\s*)?(?:lb|lbs|pounds?|pound)\b", re.I)
# a count of animals, never an age or a weight ("a 6 month old pig", "250 pound hog")
_COUNT = re.compile(r"\b(\d{1,3}|two|three|four|five|six|ten|twenty)\s+(?!(?:months?|weeks?|years?|days?|old|lbs?|"
                    r"pounds?)\b)(?=[a-z]+)", re.I)
_WORDS = {"two": 2, "three": 3, "four": 4, "five": 5, "six": 6, "ten": 10, "twenty": 20}


def animal_in(words: str) -> Optional[str]:
    """Pure logic. The animal his words name, the longest words winning ("meat birds" over birds), or None."""
    best, longest = None, 0
    for name, (pattern, *_rest) in YIELDS.items():
        found = re.search(rf"\b(?:{pattern})\b", str(words or ""), re.I)
        if found and len(found.group(0)) > longest:
            best, longest = name, len(found.group(0))
    return best


def meat_yield(context, words: str = "") -> str:
    """For "how much meat will I get from a 250 pound hog?": live to hanging to take-home, for the count his words
    say (never an age: "a 6 month old pig" is one), with the freezer room; a weight with its comma read whole ("1,150
    pound"); a typical live weight when he gives none, said as typical."""
    said = str(words or "")
    animal = animal_in(said)
    if animal is None:
        return "Which animal? I know a hog's, a steer's, a lamb's, a goat's, a deer's, a chicken's, a turkey's and a rabbit's."
    _pattern, typical, dress, cut, note = YIELDS[animal]
    weight = _WEIGHT.search(said)
    live = float(weight.group(1).replace(",", "")) if weight else typical
    counted = _COUNT.search(said)
    many = 1
    if counted and not (weight and counted.start() == weight.start()):
        raw = counted.group(1).lower()
        many = int(raw) if raw.isdigit() else _WORDS.get(raw, 1)
    hang = (live * dress[0] * many, live * dress[1] * many)
    home = (hang[0] * cut[0], hang[1] * cut[1])
    who = f"{many} {animal}s" if many > 1 else f"A {live:,g} lb {animal}" if weight else f"A typical {live:,g} lb {animal}"
    hung = "field dressed" if animal == "deer" else "dressed" if cut == (1.0, 1.0) else "hanging"
    out = f"{who} give{'' if many > 1 else 's'} about {hang[0]:,.0f} to {hang[1]:,.0f} lb {hung}"
    if cut != (1.0, 1.0):
        out += f" and about {home[0]:,.0f} to {home[1]:,.0f} lb of meat to take home"
    out += f" ({note})" if note else ""
    room = home[1] / LB_A_CUBIC_FOOT
    out += f": about {room:.1f} cubic feet of freezer."
    if animal in ("steer", "hog", "lamb", "goat"):
        out += " Butchers charge by the hanging weight; more fat and bone-in cuts mean more to take home."
    return out + " Typical figures from extension meat guides."


# cut: (the words that name it, pit temperature, hours a pound (low, high) or None, hours whole (low, high), done at)
SMOKE = {
    "pork butt": (r"pork butts?|pork shoulders?|boston butts?|pulled pork", "225 to 250 F", (1.5, 2.0), None,
                  "195 to 203 F inside, when a probe slides in like butter"),
    "brisket": (r"briskets?", "225 to 250 F", (1.0, 1.5), None, "about 200 F inside, probe tender"),
    "ribs": (r"(?:pork |spare |baby back )?ribs", "225 to 250 F", None, (5.0, 6.0),
             "when they bend and crack on the bark (about 195 to 203 F between the bones)"),
    "chicken": (r"(?:whole )?chickens?", "250 to 275 F", None, (3.0, 4.0), "165 F in the thickest part of the thigh"),
    "turkey": (r"turkeys?", "240 to 275 F", (0.5, 0.75), None, "165 F in the breast and thigh"),
    "sausage": (r"sausages?|brats?", "225 to 250 F", None, (2.0, 3.0), "160 F (165 F for poultry sausage)"),
    "salmon": (r"salmon|trout|fish", "175 to 225 F", None, (2.0, 4.0), "145 F, flaking"),
}


def _named(table: dict, words: str) -> Optional[str]:
    """Pure logic. The table's entry his words name, the longest words winning, or None."""
    best, longest = None, 0
    for name, (pattern, *_rest) in table.items():
        found = re.search(rf"\b(?:{pattern})\b", str(words or ""), re.I)
        if found and len(found.group(0)) > longest:
            best, longest = name, len(found.group(0))
    return best


# the woods each meat takes well (the cut's or the meat's name), from the same guides; beef first, so "beef ribs"
# is beef's (the review)
WOODS = (
    (r"beef|briskets?|steaks?|venison|deer|elk", "oak or hickory, with mesquite only in small amounts (it turns bitter)"),
    (r"pork|butts?|shoulders?|ribs|ham|bacon|sausages?|brats?", "hickory, apple or cherry (hickory strongest)"),
    (r"chickens?|turkeys?|ducks?|birds?|poultry", "apple, cherry or pecan, light woods that don't overpower it"),
    (r"salmon|trout|fish", "alder, or apple"),
)


ASKS_WOOD = re.compile(r"\b(?:what|which|best|kind of|type of)\b[^?]{0,30}\bwoods?\b", re.I)


def smoke_wood(words: str = "") -> str:
    """Pure logic. The woods for the meat his words name, and the woods never to burn for food."""
    said = str(words or "")
    good = next((woods for pattern, woods in WOODS if re.search(rf"\b(?:{pattern})\b", said, re.I)), None)
    head = (f"For that: {good}." if good else "Pork: hickory, apple or cherry. Beef: oak or hickory. Poultry: apple or "
            "cherry. Fish: alder.")
    return (head + " Any seasoned fruit or nut hardwood works; never pine, cedar or other softwoods (resin and soot), "
            "and never treated, painted or moldy wood. Chunks for a long smoke, chips for a short one, and thin blue "
            "smoke, not thick white.")


def smoke_time(context, words: str = "") -> str:
    """For "how long do I smoke a pork butt?": its pit temperature, hours (a pound, for the weight his words give, a
    comma'd one read whole, or whole) and the internal temperature it's done at; "what wood?" is `smoke_wood`, never
    a time asked with a wood named ("with hickory wood", `ASKS_WOOD`)."""
    said = str(words or "")
    if ASKS_WOOD.search(said):  # "what wood?", never "how long ... with hickory wood" (the review)
        return smoke_wood(said)
    cut = _named(SMOKE, said)
    if cut is None:
        return "Which cut? I have " + ", ".join(SMOKE) + "."
    _pattern, pit, per_lb, whole, done = SMOKE[cut]
    weight = _WEIGHT.search(said)
    if per_lb and weight:
        pounds = float(weight.group(1).replace(",", ""))
        hours = f"about {pounds * per_lb[0]:g} to {pounds * per_lb[1]:g} hours for {pounds:g} lb ({per_lb[0]:g} to {per_lb[1]:g} a pound)"
    elif per_lb:
        hours = f"about {per_lb[0]:g} to {per_lb[1]:g} hours a pound (say its weight and I'll add it up)"
    else:
        hours = f"about {whole[0]:g} to {whole[1]:g} hours"
    return (f"{cut.capitalize()}: smoke at {pit}, {hours}; done: {done}, not by the clock. A stall around 150 to "
            "170 F is normal; wrap it to push through. Rest it before cutting.")


# carcass: (the words that name it, days (low, high), the temperature it hangs at, a note)
HANG = {
    "deer": (r"deer|venison|bucks?|doe|elk", (3, 7), "34 to 40 F", "skin on keeps it from drying"),
    "beef": (r"beef|steers?|cows?", (10, 21), "34 to 38 F in a cooler", "a butcher's cooler; most hang beef 14 days"),
    "lamb": (r"lambs?|sheep|mutton|goats?", (3, 7), "34 to 38 F", ""),
    "pork": (r"pork|hogs?|pigs?", (0, 2), "34 to 38 F", "pork is cut within a day or two, never aged long"),
    "birds": (r"chickens?|turkeys?|ducks?|geese|birds?", (1, 2), "34 to 40 F, in the fridge", "rest them a day so rigor passes before "
              "freezing, or they're tough"),
}


def hang_time(context, words: str = "") -> str:
    """For "how long should I let a deer hang?": the days a carcass ages and at what temperature, and what to do when
    it's warmer than that."""
    carcass = _named(HANG, str(words or ""))
    if carcass is None:
        return "Which animal? I have " + ", ".join(HANG) + "."
    _pattern, (low, high), temp, note = HANG[carcass]
    days = f"{low} to {high} days" if low else f"no more than {high} days"
    return (f"{carcass.capitalize()}: {days} at {temp}" + (f" ({note})" if note else "") + ". Above 40 F, meat "
            "spoils: butcher it within a day or quarter it into a cooler on ice, kept drained.")


def register_butchering_actions(registry) -> None:
    """Registers meat_yield, smoke_time and hang_time (read only)."""
    from core.assistant_actions import AssistantAction

    words = {"type": "object", "properties": {"question": {"type": "string", "description": "his words"}},
             "required": []}
    for name, fn, description, phrases in (
        ("meat_yield", meat_yield, "How much meat an animal gives: live to hanging to take-home, and the freezer room.",
         ("how much meat", "meat will i get", "hanging weight", "take home meat")),
        ("smoke_time", smoke_time, "How long to smoke a cut: the pit temperature, the hours and the internal "
                                   "temperature it's done at.",
         ("how long do i smoke", "how long to smoke", "smoke a pork butt", "smoke a brisket")),
        ("hang_time", hang_time, "How long a carcass should hang and at what temperature.",
         ("let a deer hang", "how long to hang", "age a deer", "hang a deer")),
    ):
        registry.register(AssistantAction(name=name, domain="flock", description=description, parameters=words,
                                          handler=lambda c, a, fn=fn: fn(c, str(a.get("question") or "")),
                                          prompt_arg="question", trigger_phrases=phrases))
