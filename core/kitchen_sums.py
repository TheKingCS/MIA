"""
core.kitchen_sums
===================

The kitchen's and the dairy's everyday figures, in code (a kitchen sweep, 2026-12-02: each went to the model, and a
safe temperature is no place for a guess):

- **Safe temperatures** (`safe_temp`): the USDA's minimum internal temperatures by food (`SAFE_TEMPS`): poultry 165 F,
  ground meat 160, whole cuts of beef, pork, lamb and venison 145 with a 3 minute rest, fish 145, egg dishes 160,
  leftovers and casseroles 165.
- **Sauerkraut** (`kraut_salt`): salt at about 2% of the cabbage's weight in grams and tablespoons, beside the
  USDA recipe's 3 tablespoons of canning salt for 5 lb, for the weight his words give.
- **Jerky** (`jerky_time`): dried at 145 to 155 F for 4 to 6 hours after the meat is heated to 160 F (165 for
  poultry), as the USDA advises, and how to tell it's done.
- **Bread's yeast** (`bread_yeast`): a packet (2 1/4 teaspoons) a loaf of about 3 to 4 cups of flour, for the
  loaves his words give.
- **Cheese and butter from milk** (`from_milk`): about a gallon of milk a pound of most cheeses (a hard cheese
  about 10 lb of milk a pound), mozzarella about a pound a gallon, ricotta about 1 1/2 to 2 lb from a gallon of whole
  milk; butter at the milk's fat (about a third of a pound a gallon of Holstein milk, about a half of Jersey), a
  quart of heavy cream about a pound.
- **Honey from a frame** (`honey_a_frame`): a full, capped deep frame about 6 to 8 lb, a medium 4 to 5, a shallow
  about 3, for the frames his words count.

Figures are the usual ones, said as such. Read only.
"""

from __future__ import annotations

import math
import re
from typing import Optional

from core.logger import get_logger

log = get_logger(__name__)

# (what his words name, the food as said, its temperature and the note), checked in order, the most exact first
SAFE_TEMPS = (
    (r"\bground (?:chicken|turkey|poultry)\b|\bchicken sausage\b|\bturkey (?:burger|sausage)s?\b",
     "ground poultry", "165 F"),
    (r"\bground\b|\bhamburgers?\b|\bburgers?\b|\bmeat ?loaf\b|\bsausages?\b|\bmeatballs?\b",
     "ground meat (beef, pork, lamb, venison)", "160 F"),
    (r"\b(?:chicken|turkey|duck|goose|poultry|hens?|wings?|thighs?|drumsticks?|quail|pheasant|grouse)\b",
     "poultry (whole, pieces or stuffed)", "165 F"),
    (r"\b(?:leftovers?|casseroles?|reheat\w*)\b", "leftovers and casseroles", "165 F"),
    (r"\b(?:egg dish\w*|quiche|frittata|egg casserole|custards?)\b", "egg dishes", "160 F"),
    (r"\b(?:fish|salmon|trout|catfish|tilapia|bass|cod|halibut|shellfish)\b", "fish", "145 F, or until the flesh is "
     "opaque and flakes with a fork"),
    (r"\bham\b", "fresh ham (raw)", "145 F with a 3 minute rest; a precooked ham reheated to 140 F"),
    (r"\b(?:beef|steaks?|roasts?|pork|chops?|tenderloins?|loin|lamb|venison|veal|goat|elk|bison|rabbit)\b",
     "whole cuts of beef, pork, lamb, venison or veal (steaks, chops, roasts)", "145 F with a 3 minute rest"),
)


def safe_temp(context, words: str = "") -> str:
    """For "what temperature is chicken done?": the USDA's safe minimum internal temperature for the food his words
    name (`SAFE_TEMPS`), measured in the thickest part; the whole table when no food is named."""
    said = str(words or "")
    for pattern, food, temp in SAFE_TEMPS:
        if re.search(pattern, said, re.I):
            extra = (" Wild game birds and bear the same as their kind; bear and wild boar to 160 F for trichinella."
                     if re.search(r"\b(?:bear|boar|wild hog)\b", said, re.I) else "")
            return (f"Safe to eat (USDA): {food} at {temp}, measured with a thermometer in the thickest part, away from "
                    f"bone.{extra} Color isn't a test.")
    if re.search(r"\b(?:bear|boar|wild hog|wild pig)\b", said, re.I):
        return "Bear and wild boar: cook to 160 F for trichinella, measured in the thickest part."
    return ("Safe internal temperatures (USDA): poultry 165 F; ground meat 160 (ground poultry 165); whole cuts of "
            "beef, pork, lamb and venison 145 with a 3 minute rest; fish 145; egg dishes 160; leftovers 165.")


KRAUT_SALT_RATIO = 0.02  # salt by the cabbage's weight
TBSP_SALT_GRAMS = 18  # a tablespoon of canning (pickling) salt


def kraut_salt(context, words: str = "") -> str:
    """For "how much salt for 5 lb of cabbage?": salt at 2% of the cabbage's weight in grams and tablespoons of
    canning salt, beside the USDA recipe's figure (3 tablespoons for 5 lb); 5 lb when no weight is said, said as that."""
    said = str(words or "")
    found = re.search(r"(\d+(?:\.\d+)?)\s*(lbs?|pounds?|kg|kilos?|kilograms?|g|grams?)\b", said, re.I)
    if found:
        amount, unit = float(found.group(1)), found.group(2).lower()
        grams = amount * (1000 if unit.startswith("k") else 1 if unit.startswith("g") else 453.6)
        weight = f"{amount:g} {unit}"
    else:
        grams, weight = 5 * 453.6, "5 lb (the usual batch)"
    salt = grams * KRAUT_SALT_RATIO
    tbsp = salt / TBSP_SALT_GRAMS
    usda = f" (the USDA's recipe uses {grams / 453.6 * 0.6:.1f})" if grams > 0 else ""
    return (f"For {weight} of cabbage: about {salt:,.0f} g of salt, about {tbsp:.1f} tablespoons of canning or "
            f"pickling salt{usda}: 2 to 2.25% of the cabbage's weight, never iodized. Weigh the cabbage after coring and shredding, "
            "mix the salt in until it gives up its juice, pack it down under its brine, and keep it at 70 to 75 F: "
            "ready in 3 to 4 weeks.")


def jerky_time(context, words: str = "") -> str:
    """For "how long does it take to dehydrate jerky?": the USDA's way (heat to 160 F, 165 for poultry, then dry at
    145 to 155 F), the hours, and how to tell it's done."""
    poultry = re.search(r"\b(?:chicken|turkey|poultry)\b", str(words or ""), re.I)
    heat = "165 F" if poultry else "160 F"
    return (f"Jerky: slice the meat 1/4 inch thick (across the grain for tender), heat the strips to {heat} first (a "
            "simmer in the marinade or a hot oven), then dry at 145 to 155 F for about 4 to 6 hours. It's done when "
            "a cooled piece bends and cracks without snapping. Kept airtight: about 2 months on the shelf, longer "
            "frozen.")


def bread_yeast(context, words: str = "") -> str:
    """For "how much yeast for a loaf of bread?": a packet (2 1/4 teaspoons, 7 g) a loaf of 3 to 4 cups of flour, for
    the loaves his words give."""
    said = str(words or "").lower()
    found = re.search(r"\b(\d+|two|three|four|five|six)\s+loaves\b", said)
    loaves = ({"two": 2, "three": 3, "four": 4, "five": 5, "six": 6}.get(found.group(1)) or int(found.group(1))
              if found else 1)
    tsp = 2.25 * loaves
    many = f"{loaves} loaves" if loaves != 1 else "a loaf"
    return (f"For {many} (about 3 to 4 cups of flour{' each' if loaves != 1 else ''}): {tsp:g} teaspoons of active dry or instant yeast "
            f"({loaves} packet{'s' if loaves != 1 else ''}, about {7 * loaves} g). Less, with a longer, cooler rise, "
            "gives more flavor; sourdough uses about a cup of active starter a loaf instead.")


def from_milk(context, words: str = "") -> str:
    """For "how much butter from a gallon of milk?" or "how much milk to make a pound of cheese?": the usual yields
    (see the module's opening), for the gallons or pounds his words give."""
    said = str(words or "").lower()
    gallons = re.search(r"(\d+(?:\.\d+)?)\s*gallons?", said)
    gal = float(gallons.group(1)) if gallons else 1.0
    if re.search(r"\bbutter\b", said):
        if re.search(r"\bcream\b", said):
            quarts = re.search(r"(\d+(?:\.\d+)?)\s*quarts?", said)
            q = float(quarts.group(1)) if quarts else 1.0
            return (f"{q:g} quart{'s' if q != 1 else ''} of heavy cream makes about {q:g} lb of butter and about "
                    f"{2 * q:g} cups of buttermilk.")
        return (f"{gal:g} gallon{'s' if gal != 1 else ''} of whole milk: about {gal / 3:.1f} lb of butter from "
                f"Holstein milk to about {gal / 2:.1f} lb from Jersey or Guernsey (it's the cream: let the milk sit "
                "a day in the fridge and skim the top, about a pint a gallon from a Jersey). Goat milk's cream won't "
                "rise well without a separator.")
    if re.search(r"\bmozzarella\b", said):
        return f"About {gal:g} lb of mozzarella from {gal:g} gallon{'s' if gal != 1 else ''} of whole milk."
    if re.search(r"\bricotta\b", said):
        return (f"About {1.5 * gal:g} to {2 * gal:g} lb of ricotta from {gal:g} gallon{'s' if gal != 1 else ''} of whole "
                "milk (only about a cup from a gallon of leftover whey).")
    pounds = re.search(r"(\d+(?:\.\d+)?)\s*(?:lbs?|pounds?)", said)
    lb = float(pounds.group(1)) if pounds else (1.0 if re.search(r"\b(?:a|one) pound\b", said) else None)
    if lb:
        return (f"About {lb * 1.2:g} gallons of milk for {lb:g} lb of a hard cheese like cheddar (about 10 lb of milk a "
                f"pound), about {lb:g} gallon{'s' if lb != 1 else ''} for mozzarella; richer milk (Jersey, goat) "
                "gives a little more.")
    return (f"From {gal:g} gallon{'s' if gal != 1 else ''} of whole milk: about {gal:g} lb of mozzarella or a soft "
            f"cheese, about {gal * 0.85:.1f} lb of a hard cheese like cheddar, {1.5 * gal:g} to {2 * gal:g} lb of "
            "ricotta.")


FRAME_LB = {"deep": (6, 8), "medium": (4, 5), "shallow": (3, 3)}


def honey_a_frame(context, words: str = "") -> str:
    """For "how much honey from a frame?": a full, capped frame's honey by its depth (`FRAME_LB`), for the frames
    his words count; every size when none is named."""
    said = str(words or "").lower()
    found = re.search(r"\b(\d+|two|three|four|five|six|eight|nine|ten)\s+(?:deep |medium |shallow )?frames\b", said)
    count = ({"two": 2, "three": 3, "four": 4, "five": 5, "six": 6, "eight": 8, "nine": 9, "ten": 10}.get(found.group(1))
             or int(found.group(1))) if found else 1
    size = next((name for name in FRAME_LB if name in said), None)
    if size is None:
        return ("A full, capped frame: a deep about 6 to 8 lb of honey, a medium about 4 to 5, a shallow about 3; a "
                "10-frame medium super about 35 to 50 lb. Take only capped frames, and leave the bees their winter "
                "stores (about 60 to 90 lb in a cold place).")
    low, high = FRAME_LB[size]
    total = f"{low * count:g}" + (f" to {high * count:g}" if high != low else "")
    many = f"{count} {size} frames" if count != 1 else f"a {size} frame"
    return (f"From {many}, full and capped: about {total} lb of honey. Take only capped frames, and leave the bees "
            "their winter stores.")


def register_kitchen_sum_actions(registry) -> None:
    """Registers safe_temp, kraut_salt, jerky_time, bread_yeast, from_milk (the Kitchen's) and honey_a_frame (the
    bees'): read only, his own words."""
    from core.assistant_actions import AssistantAction

    words = {"type": "object", "properties": {"question": {"type": "string", "description": "his words"}},
             "required": []}
    for name, fn, description, phrases in (
        ("safe_temp", safe_temp, "The USDA's safe internal temperature for a meat, fish or dish.",
         ("safe temperature", "internal temperature", "temperature is chicken done")),
        ("kraut_salt", kraut_salt, "The salt for a batch of sauerkraut by the cabbage's weight.",
         ("salt for sauerkraut", "salt for cabbage", "sauerkraut salt")),
        ("jerky_time", jerky_time, "How to dry jerky safely and how long it takes.",
         ("dehydrate jerky", "make jerky", "jerky take")),
        ("bread_yeast", bread_yeast, "The yeast for a loaf or several of bread.",
         ("yeast for a loaf", "how much yeast")),
        ("from_milk", from_milk, "The butter or cheese a gallon of milk makes, or the milk a pound of cheese takes.",
         ("butter from a gallon", "cheese from a gallon", "milk to make cheese")),
        ("honey_a_frame", honey_a_frame, "The honey a full frame gives, by its depth.",
         ("honey from a frame", "honey per frame", "honey in a frame")),
    ):
        registry.register(AssistantAction(name=name, domain="kitchen", description=description, parameters=words,
                                          handler=lambda c, a, fn=fn: fn(c, str(a.get("question") or "")),
                                          prompt_arg="question", trigger_phrases=phrases))
