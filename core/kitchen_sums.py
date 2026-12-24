"""
core.kitchen_sums
===================

The kitchen's and the dairy's everyday figures, in code (a kitchen sweep, 2026-12-02: each went to the model, and a
safe temperature is no place for a guess):

- **Safe temperatures** (`safe_temp`): the USDA's minimum internal temperatures by food (`SAFE_TEMPS`): poultry and
  ground poultry 165 F, ground meat 160, whole cuts of beef, pork, lamb and veal 145 with a 3 minute rest, wild game,
  rabbit and organ meats 160, fish 145, egg dishes 160, leftovers and anything stuffed 165; shellfish by how it
  looks; a dish eaten raw said as having no safe temperature. Never an oven's setting, a storage or an incubator's
  temperature (those are refused by its route).
- **Cooking times** (`cook_time`): a boiled egg, a turkey's roast and thaw by its weight (USDA's charts), a whole
  chicken and turkey a person, each done by its safe temperature (a sweep, 2026-12-02).
- **Sauerkraut** (`kraut_salt`): salt at about 2% of the cabbage's weight in grams and tablespoons, beside the
  USDA recipe's 3 tablespoons of canning salt for 5 lb, for the weight his words give.
- **Jerky** (`jerky_time`): dried at 145 to 155 F for 4 to 6 hours after the meat is heated to 160 F (165 for
  poultry), as the USDA advises, and how to tell it's done.
- **Bread's yeast** (`bread_yeast`; a brew's is `BREW_YEAST`): a packet (2 1/4 teaspoons) a loaf of about 3 to 4 cups of flour, for the
  loaves his words give.
- **Cheese and butter from milk** (`from_milk`): about a gallon of milk a pound of most cheeses (a hard cheese
  about 10 lb of milk a pound), mozzarella about a pound a gallon, ricotta about 1 1/2 to 2 lb from a gallon of whole
  milk; butter at the milk's fat (about a third of a pound a gallon of Holstein milk, about a half of Jersey), a
  quart of heavy cream about a pound.
- **Keeping** (`freezer_life`, `dried_life`, `root_cellar`): a food's best time in the freezer at 0 F (`FREEZER`,
  the USDA's FoodKeeper; cooked and cured before fresh, dairy before meat), the foods that freeze poorly said so, raw
  eggs never frozen in the shell; dried food's, jerky's and freeze-dried food's; a root cellar's temperature and
  humidity, and the crops that want it drier or warmer.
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

# (what his words name, the food as said, its temperature and the note), checked in order, the most exact first; the
# USDA's safe minimum internal temperatures (FoodSafety.gov's chart), the review of 2026-12-02 having found ground
# poultry said as ground beef's 160, a stuffed chop as a chop's 145, a tuna steak as beef
SAFE_TEMPS = (
    (r"\bjerky\b", "jerky (the meat heated to 160 F, 165 for poultry, before it's dried)", "160 F"),
    (r"\bstuff(?:ed|ing)\b", "anything stuffed, and the stuffing itself", "165 F"),
    (r"\b(?:chicken|turkey|duck|goose|poultry)\b[^?]*\b(?:burgers?|meat ?balls?|meat ?loaf|ground|sausages?|patt(?:y|ies)|"
     r"brats?)\b|\b(?:burgers?|meat ?balls?|meat ?loaf|ground|sausages?|patt(?:y|ies)|brats?)\b[^?]*\b(?:chicken|turkey|"
     r"duck|goose|poultry)\b",
     "ground poultry (burgers, meatballs, meatloaf, sausage)", "165 F"),
    (r"\b(?:liver|heart|kidneys?|tongue|organ meats?|giblets|offal)\b", "organ meats", "160 F"),
    (r"\b(?:venison|deer|elk|moose|bear|boar|wild hog|wild pig|squirrel|rabbit|hare|wild game|game meat)\b",
     "wild game and rabbit (the cautious figure; bear and wild boar for trichinella)", "160 F"),
    (r"\bground\b|\bhamburgers?\b|\bburgers?\b|\bmeat ?loaf\b|\bsausages?\b|\bmeat ?balls?\b|\bbrats?\b",
     "ground meat (beef, pork, lamb)", "160 F"),
    (r"\b(?:chicken|turkey|duck|goose|poultry|hens?|wings?|thighs?|drumsticks?|quail|pheasant|grouse|breasts?)\b",
     "poultry (whole, pieces, breasts or wings)", "165 F"),
    (r"\b(?:leftovers?|casseroles?|reheat\w*)\b", "leftovers and casseroles", "165 F"),
    (r"\b(?:egg dish\w*|quiche|frittata|egg casserole|custards?)\b", "egg dishes", "160 F"),
    (r"\beggs?\b", "eggs", "cooked until the yolk and white are firm (egg dishes to 160 F)"),
    (r"\b(?:shrimp|prawns?|lobsters?|crabs?|crawfish|scallops?)\b", "shrimp, lobster, crab and scallops",
     "cooked until the flesh is pearly and opaque (scallops milky white and firm)"),
    (r"\b(?:clams?|oysters?|mussels?)\b", "clams, oysters and mussels",
     "cooked until the shells open (throw out any that don't)"),
    (r"\b(?:fish|salmon|trout|catfish|tilapia|bass|cod|halibut|tuna|swordfish|mahi|walleye|perch|crappie|pike|bluegill)\b",
     "fish", "145 F, or until the flesh is opaque and flakes with a fork"),
    (r"\bham\b", "fresh ham (raw)", "145 F with a 3 minute rest; a precooked ham reheated to 140 F"),
    (r"\b(?:beef|steaks?|roasts?|pork|chops?|tenderloins?|loin|lamb|veal|goat|bison|brisket|ribs?|shoulder|butt)\b",
     "whole cuts of beef, pork, lamb or veal (steaks, chops, roasts, brisket, ribs)",
     "145 F with a 3 minute rest (brisket, ribs and shoulder are safe there, tender only at 195 to 205)"),
)
_DONENESS = re.compile(r"\b(?:medium[- ]rare|medium[- ]well|well[- ]done)\b|\brare\b[^?]*\b(?:steak|beef|lamb|roast)\b|"
                       r"\b(?:steak|beef|lamb|roast)\b[^?]*\b(?:rare|medium)\b", re.I)
_RAW = re.compile(r"\b(?:tartare|carpaccio|sushi|sashimi|ceviche|raw|rare)\b", re.I)


def safe_temp(context, words: str = "") -> Optional[str]:
    """For "what temperature is chicken done?": the USDA's safe minimum internal temperature for the food his words
    name (`SAFE_TEMPS`, the most exact first: stuffed, ground poultry and game before their kinds), measured in the
    thickest part; a steak's doneness (`_DONENESS`: "medium rare" isn't raw) by its temperatures; a dish eaten raw said
    as having none, but rare or pink game (venison, elk) is its doneness, kitchen_making's own row; the whole table when
    no food is named."""
    said = str(words or "")
    if _DONENESS.search(said):  # "medium rare" is a doneness, not raw (a grilling sweep, 2026-12-13)
        return ("Steak doneness by the thermometer, in the thickest part: rare 125 F, medium-rare 130 to 135, medium "
                "140 to 145, medium-well 150, well done 160. Take it off about 5 F early and rest it 5 minutes. The "
                "USDA's safe line for whole cuts is 145 F with a 3 minute rest; ground meat always 160.")
    if re.search(r"\b(?:rare|pink|medium[- ]rare)\b", said, re.I) and re.search(r"\b(?:venison|deer|elk|moose|game)\b", said, re.I):
        from core.kitchen_making import making_food  # rare game is a doneness, never raw (a food safety sweep, 2026-12-14)

        return making_food(context, said)
    if _RAW.search(said):
        return ("Eaten raw (tartare, sushi, carpaccio), there's no safe temperature: the risk is the meat's or fish's "
                "own, so only the freshest from a source you trust, kept cold, and never for small children, the "
                "pregnant or the old. Fish for sushi is frozen first to kill parasites.")
    for pattern, food, temp in SAFE_TEMPS:
        if re.search(pattern, said, re.I):
            measure = (", measured with a thermometer in the thickest part, away from bone" if re.match(r"\d", temp)
                       else "")
            joined = " at " if measure else ": "
            return f"Safe to eat (USDA): {food}{joined}{temp}{measure}. Color isn't a test."
    return ("Safe internal temperatures (USDA): poultry 165 F; ground meat 160 (ground poultry 165); whole cuts of "
            "beef, pork, lamb and veal 145 with a 3 minute rest; wild game 160; fish 145; egg dishes 160; leftovers "
            "and anything stuffed 165.")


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


BREW_YEAST = ("Brewing yeast for 5 gallons: one 11 g packet of dry ale yeast for an ale of average strength (a starting "
              "gravity under about 1.060), two packets or a starter for a stronger beer, and about twice that for a "
              "lager. Cider, wine or mead: one 5 g packet of wine or cider yeast does 1 to 6 gallons. Pitch it into "
              "cooled wort or juice (under about 75 F) and keep the ferment steady.")


def bread_yeast(context, words: str = "") -> str:
    """For "how much yeast for a loaf of bread?": a packet (2 1/4 teaspoons, 7 g) a loaf of 3 to 4 cups of flour, for
    the loaves his words give; asks how many when they give none at all ("0 loaves"); a brew's yeast (beer, cider,
    wine) is `BREW_YEAST`, never a loaf's, and a loaf named for one ("beer bread") stays a loaf's."""
    if re.search(r"\b(?:beer|ale|lager|brew\w*|wort|cider|wine|mead|kombucha)\b", str(words or ""), re.I) and not \
            re.search(r"\b(?:loaf|loaves|bread|rolls?|buns?|pizza|dough|biscuits?)\b", str(words or ""), re.I):
        return BREW_YEAST  # a brew's, never a loaf's (`BREW_YEAST`)
    said = str(words or "").lower()
    found = re.search(r"\b(\d+|two|three|four|five|six)\s+loaves\b", said)
    loaves = ({"two": 2, "three": 3, "four": 4, "five": 5, "six": 6}.get(found.group(1)) or int(found.group(1))
              if found else 1)
    if loaves < 1:
        return "How many loaves? A packet of yeast (2 1/4 teaspoons) makes one of about 3 to 4 cups of flour."
    tsp = 2.25 * loaves
    many = f"{loaves} loaves" if loaves != 1 else "a loaf"
    return (f"For {many} (about 3 to 4 cups of flour{' each' if loaves != 1 else ''}): {tsp:g} teaspoons of active dry or instant yeast "
            f"({loaves} packet{'s' if loaves != 1 else ''}, about {7 * loaves} g). Less, with a longer, cooler rise, "
            "gives more flavor; sourdough uses about a cup of active starter a loaf instead.")


def from_milk(context, words: str = "") -> str:
    """For "how much butter from a gallon of milk?" or "how much milk to make a pound of cheese?": the usual yields
    (see the module's opening), for the gallons or pounds his words give; a gallon of cream as 4 quarts of it."""
    said = str(words or "").lower()
    gallons = re.search(r"(\d+(?:\.\d+)?)\s*gallons?", said)
    gal = float(gallons.group(1)) if gallons else 1.0
    if re.search(r"\bbutter\b", said):
        if re.search(r"\bcream\b", said):
            quarts = re.search(r"(\d+(?:\.\d+)?)\s*quarts?", said)
            q = float(quarts.group(1)) if quarts else (gal * 4 if gallons or re.search(r"\b(?:a|one) gallon\b", said)
                                                        else 1.0)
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
    his words count; every size when none is named, for the frames counted ("10 frames") when they are."""
    said = str(words or "").lower()
    found = re.search(r"\b(\d+|two|three|four|five|six|eight|nine|ten)\s+(?:deep |medium |shallow )?frames\b", said)
    count = ({"two": 2, "three": 3, "four": 4, "five": 5, "six": 6, "eight": 8, "nine": 9, "ten": 10}.get(found.group(1))
             or int(found.group(1))) if found else 1
    size = next((name for name in FRAME_LB if name in said), None)
    if size is None and found and count > 1:
        return (f"From {count} full, capped frames: about {6 * count:g} to {8 * count:g} lb if they're deeps, "
                f"{4 * count:g} to {5 * count:g} if mediums, about {3 * count:g} if shallows. Take only capped frames, "
                "and leave the bees their winter stores.")
    if size is None:
        return ("A full, capped frame: a deep about 6 to 8 lb of honey, a medium about 4 to 5, a shallow about 3; a "
                "10-frame medium super about 35 to 50 lb. Take only capped frames, and leave the bees their winter "
                "stores (about 60 to 90 lb in a cold place).")
    low, high = FRAME_LB[size]
    total = f"{low * count:g}" + (f" to {high * count:g}" if high != low else "")
    many = f"{count} {size} frames" if count != 1 else f"a {size} frame"
    return (f"From {many}, full and capped: about {total} lb of honey. Take only capped frames, and leave the bees "
            "their winter stores.")


# a freezer's keeping at 0 F, for quality (safe as long as it stays frozen), the USDA's FoodKeeper times; checked in
# order, the most exact first (a keeping sweep, 2026-12-02; the review the same day: cooked and cured before fresh,
# dairy before meat, the foods that don't freeze well first of all)
POOR_FREEZERS = (r"\begg salad|\bdeviled eggs?|\bhard[- ]?(?:boiled|cooked) eggs?|\b(?:tuna|chicken|potato|pasta|egg) "
                 r"salad|\bmayo(?:nnaise)?\b|\bcream cheese|\bcottage cheese|\bsour cream|\byogh?urt\b|\blettuce|"
                 r"\bsalad greens|\bcustards?|\bcream pies?|\bmeringue")
FREEZER = (
    (r"\bbreast ?milk\b", "breast milk", "within 6 months, acceptable up to 12 (the CDC's guidance), kept at the back "
                                         "of the freezer"),
    (r"\b(?:corned beef|cured|salami|pepperoni|summer sausage|ham|hot ?dogs?|lunch meat|deli meat|jerky)\b",
     "cooked or cured meats (ham, corned beef, hot dogs, lunch meat)", "1 to 2 months"),
    (r"\b(?:broth|stock|bone broth)\b", "broth and stock", "2 to 3 months"),
    (r"\b(?:fried|rotisserie|smoked|cooked|roasted|grilled|baked|barbecued?|bbq|leftover)\s+(?:chicken|turkey|duck|"
     r"poultry)\b", "cooked poultry", "about 4 months"),
    (r"\b(?:cooked|leftovers?|casseroles?|soups?|stews?|chili|pulled pork|pulled|bbq|barbecue|pizza|lasagna|meals?)\b",
     "cooked dishes and leftovers", "2 to 3 months"),
    (r"\b(?:goat'?s? |cow'?s? |raw |whole )?milk\b", "milk", "about 3 months (thaw in the fridge and shake; better for "
                                                              "cooking)"),
    (r"(?<!peanut )(?<!apple )(?<!nut )\bbutter\b", "butter", "6 to 9 months"),
    (r"\b(?:hard |cheddar |parmesan |swiss )?cheese\b", "hard cheese", "about 6 months (crumbly after; best for "
                                                                       "cooking)"),
    (r"\bground\b|\bhamburger\b|\bburgers?\b", "ground meat", "3 to 4 months"),
    (r"\bbacon\b(?! grease| fat)|\bsausages?\b", "bacon and sausage", "1 to 2 months"),
    (r"\bwhole (?:chicken|turkey|duck|goose)\b", "a whole chicken or turkey", "about a year"),
    (r"\b(?:chicken|turkey|poultry|duck)\b", "raw poultry pieces", "about 9 months"),
    (r"\b(?:salmon|trout|mackerel|bluefish|tuna)\b", "fatty fish", "2 to 3 months"),
    (r"\b(?:fish|bass|catfish|cod|walleye|perch|crappie|bluegill|tilapia|pike)\b", "lean fish", "6 to 8 months"),
    (r"\b(?:venison|deer|elk|moose|beef|steaks?|roasts?|lamb|goat(?!'?s? milk)|rabbit)\b",
     "raw steaks and roasts (beef, venison, lamb)", "6 to 12 months"),
    (r"\b(?:pork|chops?)\b", "raw pork chops and roasts", "4 to 12 months"),
    (r"\b(?:vegetables?|veggies|beans|corn|peas|broccoli|greens|tomato(?:es)?|peppers?|squash|zucchini)\b",
     "vegetables (blanched first, except peppers and tomatoes)", "8 to 12 months"),
    (r"\b(?:fruit|berries|peach(?:es)?|apples?|strawberries|blueberries|pineapple|grapes|bananas?|cherries|mango)\b",
     "fruit", "8 to 12 months"),
    (r"\bbread\b", "bread", "about 3 months"),
)
_FREEZER_ANY = re.compile(r"\b(?:meat|meats|food|foods|everything|stuff)\b", re.I)
_DISH_EGGS = re.compile(r"\begg (?:salad|noodles?|rolls?|bites?|casseroles?)\b|\bdeviled\b|\bhard[- ]?(?:boiled|cooked)\b|"
                        r"\bquiche\b", re.I)


def freezer_row(words: str) -> Optional[tuple[str, str]]:
    """Pure logic. (the food, its time) for the first `FREEZER` row his words match, or None."""
    for pattern, food, time in FREEZER:
        if re.search(pattern, str(words or ""), re.I):
            return food, time
    return None


def freezer_known(words: str) -> bool:
    """Pure logic. Whether `freezer_life` has an answer for these words: a food it has a row for, one that freezes
    poorly, raw eggs, or food in general; never coffee, ice or a food it has no figure for."""
    said = str(words or "")
    return bool(freezer_row(said) or re.search(POOR_FREEZERS, said, re.I) or _FREEZER_ANY.search(said)
                or (re.search(r"\beggs?\b", said, re.I) and not _DISH_EGGS.search(said)))


def freezer_life(context, words: str = "") -> str:
    """For "how long can I keep venison in the freezer?": the USDA's quality time at 0 F for the food his words name
    (`FREEZER`, cooked and cured before fresh, dairy before meat), safe as long as it stays frozen; the foods that
    freeze poorly said so (`POOR_FREEZERS`: egg salad, deviled eggs, cream cheese...); raw eggs never in the shell;
    every kind when none is named."""
    said = str(words or "")
    if re.search(POOR_FREEZERS, said, re.I):
        return ("That one doesn't freeze well: mayonnaise dressings separate, hard-cooked egg whites turn rubbery, soft "
                "cheeses and sour cream go grainy, and lettuce goes limp. Keep it in the fridge and eat it within a few "
                "days.")
    if re.search(r"\beggs?\b", said, re.I) and not _DISH_EGGS.search(said):
        return ("Eggs freeze well out of the shell, never in it (the shell cracks): beat them with a pinch of salt or "
                "sugar, or freeze whites and yolks apart, and use within about a year. Thaw in the fridge and cook them "
                "through.")
    row = freezer_row(said)
    if row:
        food, time = row
        return (f"In a freezer at 0 F, the best quality for {food} is {time}; it stays safe as long as it stays "
                "frozen, only drier and tougher after. Wrap tight or vacuum seal against freezer burn, and label "
                "the date.")
    return ("At 0 F, for best quality (safe as long as frozen): ground meat 3 to 4 months, raw steaks and roasts 6 to "
            "12, raw poultry pieces 9 and whole birds a year, lean fish 6 to 8 and fatty fish 2 to 3, bacon, sausage, "
            "ham and other cured meats 1 to 2, cooked dishes 2 to 3, blanched vegetables and fruit 8 to 12.")


def dried_life(context, words: str = "") -> str:
    """For "how long does dehydrated food last?": dried fruit and vegetables, jerky and dried meat, freeze-dried food and
    (a sweep, 2026-12-03) dry staples stored long (rice, beans, wheat, oats, flour), each by how it's kept."""
    said = str(words or "")
    if re.search(r"\b(?:rice|beans|wheat|oats|flour|pasta|dry goods)\b", said, re.I) and not re.search(
            r"\b(?:cooked|cook|cooking|fridge|refrigerat\w*|freezer|soak\w*|leftover\w*|boil\w*)\b", said, re.I):  # a sweep
        return ("Dry staples stored long: white rice, dry beans, wheat berries, rolled oats and pasta keep 25 to 30 years "
                "sealed in mylar with oxygen absorbers (or #10 cans) in a cool, dark place, and about 2 to 5 years in "
                "the bag in a pantry; brown rice and whole-wheat flour only about 6 months to a year (their oils go "
                "rancid; freeze them to stretch it); white flour about a year; sugar and salt keep forever dry. Beans "
                "older than a few years cook slowly: soak them longer.")
    if re.search(r"\bfreeze[- ]?dried\b", said, re.I):
        return ("Freeze-dried food keeps far longer than dehydrated: sealed in mylar with an oxygen absorber or in cans, "
                "commercially 25 years or so and home freeze-dried about 15 to 25; once opened, about a month or two "
                "in a dry, sealed jar.")
    if re.search(r"\b(?:jerky|meat|beef|venison)\b", said, re.I):
        return ("Home-made jerky and dried meat keep about 1 to 2 months airtight at room temperature, longer in the "
                "fridge or freezer; fat goes rancid first, so lean meat keeps best.")
    return ("Home-dried fruit and vegetables keep about 6 to 12 months in airtight jars in a cool, dark place; vacuum "
            "sealed or with oxygen absorbers, dry vegetables a year or two or more. Dry them brittle (fruit leathery, "
            "with no moisture when torn), and if a jar shows beads of moisture in the first week, dry it more.")


def root_cellar(context, words: str = "") -> str:
    """For "what temperature should a root cellar be?": its temperature and humidity, and the crops that want it
    drier and warmer."""
    return ("A root cellar does best at 32 to 40 F and 85 to 95% humidity, dark, with an air vent low and one high. "
            "Potatoes, carrots, beets, cabbage and apples like it there (apples apart from the potatoes: their ethylene "
            "sprouts them); onions and garlic want it drier (60 to 70%) and winter squash and sweet potatoes warmer and "
            "dry (50 to 55 F). A thermometer and a hygrometer inside tell you.")


# a roast's hours at 325 F by its weight, unstuffed (USDA's turkey chart): (up to lb, low, high)
TURKEY_HOURS = ((12, 2.75, 3.0), (14, 3.0, 3.75), (18, 3.75, 4.25), (20, 4.25, 4.5), (24, 4.5, 5.0))
THAW_FRIDGE_LB = 4.5  # a day in the fridge for every 4 to 5 lb (USDA)
THAW_WATER_MIN_LB = 30  # in cold water, 30 minutes a pound, the water changed every 30 minutes (USDA)


def _lb(said: str) -> Optional[float]:
    """Pure logic. The pounds his words say ("a 14 lb turkey", "14-pound", "6 kg" as pounds), or None."""
    found = re.search(r"\b(\d+(?:\.\d+)?)\s*-?\s*(lbs?|pounds?|kg|kilos?|kilograms?)\b", said, re.I)
    if not found:
        return None
    return round(float(found.group(1)) * (2.2 if found.group(2).lower().startswith("k") else 1), 1)


# not a whole bird roasted: a cut, a burger, fried or smoked, how long it keeps, a season or eggs (the review)
_NOT_ROAST = (r"\b(?:breasts?|burgers?|ground|deli|legs?|wings?|thighs?|drumsticks?|tenders?|nuggets?|fry|fried|"
              r"frying|smoke\w*|grill\w*|last|keep|good|fridge|freezer|leftovers?|season|eggs?|hatch\w*|soup|pot pie|"
              r"slow cooker|crock ?pot|instant pot|pressure cooker|air fryer|stew|casserole|sandwich)\b")


def _hm(hours: float) -> str:
    """Pure logic. Hours said as hours and minutes ("3 hours 45 minutes", "45 minutes")."""
    whole, minutes = int(hours), round((hours - int(hours)) * 60)
    if minutes == 60:
        whole, minutes = whole + 1, 0
    parts = ([f"{whole} hour{'s' if whole != 1 else ''}"] if whole else []) + ([f"{minutes} minutes"] if minutes else [])
    return " ".join(parts) or "under a minute"


def cook_time(context, words: str = "") -> Optional[str]:
    """For the everyday cooking times (a sweep, 2026-12-02: each went to the model): a boiled egg by how it's wanted,
    a turkey's roast and its thaw by the pounds said (USDA's charts: `TURKEY_HOURS`, `THAW_FRIDGE_LB`,
    `THAW_WATER_MIN_LB`), a whole chicken's roast, turkey a person, a ham's time and ham a person (sweep 335), keeping a ham moist (sweep 366), and
    boiled potatoes (sweep 340); each done by its safe temperature, never by
    the clock alone. None when his words ask none of these. Never a cut, a burger, fried or smoked, leftovers, eggs or soup (`_NOT_ROAST`, the review); a turkey's kilograms read as pounds, one under 8 lb off USDA's chart said so, a hotter oven said as faster."""
    said = str(words or "")
    lb = _lb(said)
    if re.search(r"\b(?:boil\w*|hard[- ]?boiled?|soft[- ]?boiled?)\b[^?]*\beggs?\b|\beggs?\b[^?]*\bboil\w*\b", said, re.I) \
            and not re.search(r"\b(?:last|keep|good|fridge|store\w*|dye\w*|easter|peel\w*)\b", said, re.I):
        return ("Into boiling water from the fridge, then: 6 minutes for a runny yolk, 8 to 9 for jammy, 10 to 12 for "
                "hard; straight into ice water for 5 minutes, which also makes them peel. Fresh eggs peel badly: a "
                "week or two old peel best, or steam them instead.")
    if re.search(r"\bturkey\b", said, re.I) and re.search(r"\b(?:thaw|defrost)\w*\b", said, re.I):
        if lb:
            return (f"A {lb:g} lb turkey thaws in the fridge in about {math.ceil(lb / THAW_FRIDGE_LB)} days (a day for "
                    f"every 4 to 5 lb), or in cold water in about {_hm(lb * THAW_WATER_MIN_LB / 60)} (30 minutes a "
                    "pound, breast down in its wrap, the water changed every 30 minutes, then cooked straight away). "
                    "Never on the counter.")
        return ("In the fridge, a day for every 4 to 5 lb (a 16 lb bird takes about 4 days); in cold water, 30 minutes a "
                "pound with the water changed every 30 minutes, then cooked straight away. Never on the counter. Tell "
                "me its weight and I'll work it out.")
    if re.search(r"\bturkey\b", said, re.I) and not re.search(r"\b(?:breasts?|ground|deli)\b", said, re.I) and re.search(
            r"\b(?:per|a|each) (?:person|guest|head)\b|\bhow (?:big|much)\b[^?]*\bfor \d+ (?:people|guests)\b", said, re.I):
        people = re.search(r"\bfor (\d+) (?:people|guests)\b", said, re.I)
        n = int(people.group(1)) if people else 0
        more = (f" For {n} people, a {n:g} to {n * 1.5:g} lb bird." if n else "")
        return ("About 1 to 1.5 lb of whole turkey a person (bone in), the top of that for leftovers; a boneless breast, "
                "about half a pound a person." + more)
    if re.search(r"\bturkey\b", said, re.I) and re.search(r"\b(?:cook|roast|bake)\w*\b", said, re.I) and not re.search(
            _NOT_ROAST, said, re.I):
        done = " It's done at 165 F in the thickest part of the thigh and breast; rest it 20 to 30 minutes before carving."
        hotter = re.search(r"\bat (3[3-9]\d|4\d\d)\b", said)
        if hotter:  # USDA's chart is at 325 F (the review: 350 had been answered as 325)
            done += (f" At {hotter.group(1)} F it goes about 10 to 20% faster than these 325 F times: check the "
                     "temperature early.")
        if lb and lb < 8:
            return (f"A {lb:g} lb turkey is under USDA's chart, which starts at 8 lb: at 325 F, start checking at about "
                    "2 hours." + done)
        if lb:
            row = next((r for r in TURKEY_HOURS if lb <= r[0]), None)
            if row:
                return f"A {lb:g} lb turkey, unstuffed at 325 F: about {_hm(row[1])} to {_hm(row[2])}." + done + (
                    " Stuffed, add about 15 to 30 minutes, and the stuffing to 165 F too.")
            return f"A {lb:g} lb turkey at 325 F: about 5 hours or more; check it early and often." + done
        return ("At 325 F, unstuffed: about 13 to 15 minutes a pound (a 12 lb bird 2 3/4 to 3 hours, a 20 lb one 4 1/4 "
                "to 4 1/2)." + done + " Tell me its weight and I'll work it out.")
    if re.search(r"\bboil\w*\b[^?]*\bpotato(?:es)?\b|\bpotato(?:es)?\b[^?]*\bboil\w*\b", said, re.I):  # sweep 340
        return ("Potatoes go into cold, well-salted water, brought to a boil, then simmered: about 10 to 15 minutes cut in "
                "1 inch chunks, 15 to 20 for small whole ones, 20 to 25 for medium whole ones. They're done when a fork "
                "slides in with no push; drain and let them steam a minute before mashing.")
    if re.search(r"\bham\b", said, re.I) and not re.search(r"\b(?:hocks?|steaks?|slices?|deli|salad|leftover\w*|soup)\b",
                                                         said, re.I):  # sweep 335: a holiday ham (USDA's chart, 325 F)
        people = re.search(r"\b(\d+) (?:people|guests|adults)\b", said, re.I)
        if people or re.search(r"\b(?:how much|how big|per person|a person)\b", said, re.I):
            n = int(people.group(1)) if people else 0
            more = (f" For {n} people, about a {n * 0.75:g} lb bone-in ham or {n * 0.5:g} lb boneless." if n else "")
            return ("About 3/4 lb of bone-in ham a person, or 1/3 to 1/2 lb boneless; the top of that for leftovers." +
                    more)
        if re.search(r"\b(?:dry|drying|dried|moist|juicy)\b", said, re.I):  # sweep 366
            return ("To keep a ham moist: put it cut side down in the pan with about 1/2 cup of water, broth or juice, "
                    "cover it tightly with foil, and heat it low, at 325 F, only to 140 F in the middle; a spiral-cut one "
                    "dries fastest, so check it early. Glaze it uncovered only in the last 20 to 30 minutes, and let it "
                    "rest 10 to 15 minutes covered before slicing.")
        if re.search(r"\b(?:cook|roast|bake|heat|warm)\w*\b", said, re.I) and re.search(r"\bhow long\b", said, re.I):
            weight = (f" A {lb:g} lb fully cooked ham: about {_hm(lb * 10 / 60)} to {_hm(lb * 18 / 60)} at 325 F "
                      "(spiral-cut at the short end, a whole one at the long)." if lb else "")
            return ("Most store hams are fully cooked (the label says so): at 325 F, covered, about 10 to 14 minutes a "
                    "pound spiral-cut and 15 to 18 for a whole one, until 140 F in the middle." + weight + " One "
                    "labeled \"cook before eating\" (fresh or uncured) takes about 18 to 22 minutes a pound to 145 F, "
                    "then a 3 minute rest. Glaze it in the last 20 to 30 minutes.")
    if re.search(r"\b(?:whole |a )?chicken\b", said, re.I) and re.search(r"\b(?:roast|bake|cook)\w*\b", said, re.I) and \
            re.search(r"\bhow long\b", said, re.I) and not re.search(r"\bpieces?\b", said, re.I) and \
            not re.search(_NOT_ROAST, said, re.I):
        weight = f" A {lb:g} lb one, about {_hm(lb * 20 / 60)}." if lb else ""
        return ("A whole chicken at 350 F: about 20 minutes a pound (a 4 to 5 lb bird 1 1/4 to 1 3/4 hours), or at 425 F "
                "about 15 minutes a pound." + weight + " It's done at 165 F in the thickest part of the thigh, juices "
                "clear; rest it 10 minutes.")
    return None


def register_kitchen_sum_actions(registry) -> None:
    """Registers safe_temp, kraut_salt, jerky_time, bread_yeast, from_milk, freezer_life, dried_life, root_cellar,
    cook_time (the Kitchen's) and honey_a_frame (the bees'): read only, his own words."""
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
        ("freezer_life", freezer_life, "How long a food keeps in the freezer (USDA times at 0 F).",
         ("in the freezer", "freezer life", "can i freeze")),
        ("dried_life", dried_life, "How long dehydrated food and jerky keep.", ("dehydrated food last",)),
        ("root_cellar", root_cellar, "A root cellar's temperature and humidity.", ("root cellar temperature",)),
        ("cook_time", lambda c, w: cook_time(c, w) or "Ask how long to boil an egg, roast a turkey or a chicken, or "
         "thaw a turkey, or how much turkey a person.", "Everyday cooking times: a boiled egg, a turkey's roast and "
         "thaw by its weight, a whole chicken, turkey a person.", ()),
    ):
        registry.register(AssistantAction(name=name, domain="kitchen", description=description, parameters=words,
                                          handler=lambda c, a, fn=fn: fn(c, str(a.get("question") or "")),
                                          prompt_arg="question", trigger_phrases=phrases))
