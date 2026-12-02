"""
core.kitchen_swaps
====================

A kitchen's weights and substitutions, in code (a kitchen sweep, 2026-12-02: each went to the model). `cup_weight`
answers "how many grams in a cup of flour?" or "how many cups in a pound of sugar?" from `CUP_GRAMS` (the usual weight
of a cup of each ingredient, spooned and levelled); `kitchen_swap` answers "what can I use instead of buttermilk?"
from `SWAPS`, each needing its ingredient named.

Usual figures, said as such: a scale beats a cup, and a recipe's own weights come first. Read only.
"""

from __future__ import annotations

import re
from typing import Optional

from core.logger import get_logger

log = get_logger(__name__)

GRAMS_A_POUND = 453.6
GRAMS_AN_OUNCE = 28.35

# (what his words name, its name, grams in a US cup), most exact first, so bread flour is never plain flour and brown
# sugar never white
CUP_GRAMS = (
    # what the plainer rows would take wrongly (the review, 2026-12-02): its own row, or None for one it doesn't know
    (r"\b(?:rice|almond|oat|soy|coconut|cashew|evaporated) milk\b|\brice vinegar\b|\bsea salt\b|\bsugar[- ]free\b|"
     r"\bmilk replacer\b|\bbutternut\b", None, None),
    (r"\b(?:peanut|almond|nut|cashew|sunflower) butter\b", "peanut or nut butter", 258),
    (r"\bcream cheese\b", "cream cheese", 232),
    (r"\b(?:cottage cheese|ricotta)\b", "cottage cheese or ricotta", 225),
    (r"\b(?:powdered|dry|dried|nonfat dry) milk\b", "powdered milk", 68),
    (r"\b(?:sweetened )?condensed milk\b", "sweetened condensed milk", 306),
    (r"\bcooked rice\b", "cooked rice", 158),
    (r"\b(?:brown |white )?rice flour\b", "rice flour", 158),
    (r"\boat flour\b", "oat flour", 92),
    (r"\bcoconut flour\b", "coconut flour", 112),
    (r"\bwhole[- ]wheat flour\b", "whole wheat flour", 120),
    (r"\bbread flour\b", "bread flour", 127),
    (r"\bcake flour\b", "cake flour", 114),
    (r"\brye flour\b", "rye flour", 102),
    (r"\b(?:corn ?meal)\b", "cornmeal", 138),
    (r"\b(?:almond flour|almond meal)\b", "almond flour", 96),
    (r"\b(?:all[- ]purpose |ap |white |plain )?flour\b", "all-purpose flour", 120),
    (r"\bbrown sugar\b", "packed brown sugar", 213),
    (r"\b(?:powdered|confectioners'?|icing) sugar\b", "powdered sugar", 120),
    (r"\b(?:white |granulated |cane )?sugar\b", "granulated sugar", 200),
    (r"\bhoney\b", "honey", 340),
    (r"\bmaple syrup\b", "maple syrup", 312),
    (r"\bmolasses\b", "molasses", 337),
    (r"\bbutter\b", "butter", 227),
    (r"\blard\b", "lard", 205),
    (r"\b(?:cooking |vegetable |olive |canola )?oil\b", "oil", 218),
    (r"\b(?:rolled |old[- ]fashioned )?oats\b", "rolled oats", 90),
    (r"\b(?:white |brown |uncooked |dry )?rice\b", "uncooked rice", 185),
    (r"\b(?:dry |dried )?beans\b", "dry beans", 180),
    (r"\b(?:cocoa|cocoa powder)\b", "cocoa powder", 85),
    (r"\b(?:kosher salt)\b", "kosher salt (Diamond Crystal; Morton's is about 240)", 140),
    (r"\b(?:table |fine )?salt\b", "table salt", 290),
    (r"\b(?:whole |raw |goat )?milk\b", "milk", 240),
    (r"\bwater\b", "water", 237),
    (r"\b(?:chocolate chips)\b", "chocolate chips", 170),
    (r"\b(?:shredded |grated )?cheese\b", "shredded cheese", 113),
)

# a cup's weight asked one way or the other
_GRAMS_IN = re.compile(r"\b(?P<unit>grams?|g|ounces?|oz)\b[^?]*\b(?:in|is) (?:a|one|1) cup\b|\b(?:a|one|1) cup of\b[^?]*\b"
                       r"(?:weigh|in (?:grams?|ounces?))\b|\bhow (?:much does|heavy (?:does|is)) (?:a|one|1) cup\b", re.I)
# ("how much is a cup of rice?" may be its price: never this, the review)
_CUPS_IN = re.compile(r"\bcups?\b[^?]*\bin (?:an? )?(?P<count>one|\d+(?:\.\d+)?)?[- ]?(?P<unit>pounds?|lbs?|kilos?|kilograms?|"
                      r"kg)\b", re.I)
# a flour, a sugar or the like, levelled in the cup; a liquid or butter is never "scooped from the bag"
_DRY = ("flour", "cornmeal", "sugar", "oats", "rice", "beans", "cocoa", "salt", "chips", "shredded cheese",
        "powdered milk")
_WET = ("cooked",)  # cooked rice is never levelled from a bag (the review)


def _dry(name: str) -> bool:
    """Pure logic. Whether a cup of it is spooned and levelled (`_DRY`), never cooked rice or cream cheese."""
    return any(word in name for word in _DRY) and not any(word in name for word in _WET)


def _ingredient(said: str):
    """The (name, grams a cup) his words name from `CUP_GRAMS`, or None (also for one it knows not to answer)."""
    for pattern, name, grams in CUP_GRAMS:
        if re.search(pattern, said, re.I):
            return (name, grams) if name else None
    return None


def _plain(n: float) -> str:
    """A figure as it's said: 4, 3.5, never 4.0."""
    return f"{n:.0f}" if abs(n - round(n)) < 0.05 else f"{n:.1f}"


def cup_weight(context, words: str = "") -> Optional[str]:
    """For "how many grams in a cup of flour?" or "how many cups in a pound of sugar?": the usual weight of a cup of
    it, from `CUP_GRAMS`, or None when no ingredient or no weight is named, or for one it knows
    not to answer (rice milk, sea salt); a liquid, butter or cooked rice is never "levelled"."""
    said = str(words or "")
    found = _ingredient(said)
    if not found:
        return None
    name, grams = found
    ounces = grams / GRAMS_AN_OUNCE
    cups = _CUPS_IN.search(said)
    if cups:
        unit = cups.group("unit").lower()
        count = cups.group("count")
        many = float(count) if count and count.lower() != "one" else 1.0
        kilos = unit.startswith(("kilo", "kg"))
        weight = many * (1000 if kilos else GRAMS_A_POUND)
        each = "kilogram" if kilos else "pound"
        amount = f"{_plain(many)} {each}s" if many != 1 else f"a {each}"
        levelled = " Spooned and levelled; a scale is the sure way." if _dry(name) else ""
        return (f"About {_plain(weight / grams)} cups of {name} in {amount} (a cup is about {grams} g, "
                f"{_plain(ounces)} oz).{levelled}")
    if _GRAMS_IN.search(said):
        if _dry(name):
            return (f"A cup of {name} is about {grams} g ({_plain(ounces)} oz), spooned into the cup and levelled; "
                    f"scooped straight from the bag it can be 15 to 20% more. A scale is the sure way.")
        return f"A cup of {name} is about {grams} g ({_plain(ounces)} oz)."
    return None


# (his words, the answer), checked in order; each names its ingredient. The first row is what the plainer rows would
# take wrongly (the review, 2026-12-02): nut butters, plant milks, egg whites, sugar-free, yeast nutrient, never
# answered with a baking swap
SWAPS = (
    (r"\b(?:peanut|almond|nut|cashew|sunflower|apple) butter\b|\b(?:coconut|almond|oat|soy|rice|condensed|evaporated) "
     r"milk\b|\begg ?whites?\b|\begg yolks?\b|\bsugar[- ]free\b|\byeast nutrient\b|\bnutritional yeast\b", None),
    (r"\bbuttermilk\b",
     "For a cup of buttermilk: 1 tablespoon of white vinegar or lemon juice in a measuring cup, topped up with milk to "
     "1 cup; let it sit 5 to 10 minutes until it curdles. Plain yogurt or sour cream thinned with milk (3/4 cup to 1/4 "
     "cup) works too."),
    (r"\beggs?\b",
     "For one egg in baking: 1 tablespoon of ground flax (or chia) stirred into 3 tablespoons of water and left 5 "
     "minutes; or 1/4 cup of applesauce or mashed banana (sweet things); or 3 tablespoons of aquafaba (the liquid from "
     "a can of chickpeas). Up to 2 eggs swap well; a recipe built on eggs (custard, quiche, a souffle) won't."),
    (r"\bbaking powder\b",
     "For 1 teaspoon of baking powder: 1/4 teaspoon of baking soda and 1/2 teaspoon of cream of tartar. Mix it right "
     "before using: it starts working as soon as it's wet."),
    (r"\bbaking soda\b",
     "For 1 teaspoon of baking soda: about 3 teaspoons of baking powder (and cut the recipe's salt a little). It rises "
     "less browned and a little more cakey; baking soda can't stand in the other way without an acid."),
    (r"\bself[- ]rising flour\b",
     "For a cup of self-rising flour: 1 cup of all-purpose flour, 1 1/2 teaspoons of baking powder and 1/4 teaspoon of "
     "salt, whisked together."),
    (r"\bcake flour\b",
     "For a cup of cake flour: 1 cup of all-purpose flour less 2 tablespoons, with 2 tablespoons of cornstarch whisked "
     "in, sifted twice."),
    (r"\bbrown sugar\b",
     "For a cup of brown sugar: 1 cup of white sugar with 1 tablespoon of molasses worked in (2 for dark brown)."),
    (r"\b(?:powdered|confectioners'?|icing) sugar\b",
     "For a cup of powdered sugar: 1 cup of white sugar and 1 tablespoon of cornstarch, blended fine in a blender."),
    (r"\bsour cream\b",
     "For sour cream: plain whole-milk yogurt, cup for cup (Greek yogurt is closest)."),
    (r"\bheavy cream\b",
     "For a cup of heavy cream in cooking or baking: 2/3 cup of whole milk and 1/3 cup of melted butter (it won't "
     "whip)."),
    (r"\bbutter\b",
     "For a cup of butter in baking: 7/8 cup of lard or 3/4 cup of oil (oil makes it denser), or a cup of shortening; "
     "in quick breads and brownies, half applesauce works too."),
    (r"\bcornstarch\b",
     "For 1 tablespoon of cornstarch to thicken: 2 tablespoons of flour (cook it a minute longer), or 1 tablespoon of "
     "arrowroot or potato starch."),
    (r"^(?:white |granulated |cane )?sugar\b",
     "For a cup of white sugar: packed brown sugar cup for cup (a little moister and deeper tasting), or 3/4 cup of "
     "honey or maple syrup, with 1/4 cup less of the recipe's liquid and the oven 25 F lower (it browns faster)."),
    (r"\bhoney\b",
     "For a cup of honey: 1 1/4 cups of sugar and 1/4 cup more of the recipe's liquid; or maple syrup cup for cup. "
     "Using honey for sugar the other way: 3/4 cup for each cup, 1/4 cup less liquid, and the oven 25 F lower."),
    (r"\b(?:milk)\b",
     "For a cup of milk in baking: 1/2 cup of evaporated milk and 1/2 cup of water, or 1/3 cup of powdered milk in a "
     "cup of water, or a cup of water with a tablespoon of butter."),
    (r"\b(?:yeast)\b",
     "Instant and active dry yeast swap one for one (active dry wants proofing in warm water first and rises a little "
     "slower); for a packet, 2 1/4 teaspoons. A cup of active sourdough starter can stand in for a packet: take about "
     "3/4 to 1 cup of flour and 1/2 cup of water out of the recipe and give it longer to rise."),
)

# what he's out of: the words after "instead of", "substitute for", "out of", "don't have" or "no"
_MISSING = re.compile(r"\b(?:substitut\w* (?:for|of)|instead of|in place of|replacement for|replace|swap(?: out| for)?|"
                      r"stand[- ]in for|out of|don'?t have(?: any)?|ran out of|have no|no)\s+(?:any |the |my |a |an )?"
                      r"(?P<what>[^?]+)", re.I)
# an animal's food or a thing, never the kitchen's (the review, 2026-12-02)
_NOT_KITCHEN = re.compile(r"\b(?:hummingbirds?|bees?|beehives?|hives?|feeders?|calf|calves|lambs?|kids?|chicks?|piglets?|"
                          r"puppy|puppies|kittens?|dogs?|cats?|chickens?|hens?|goats?|pigs?|horses?|cows?|incubators?|"
                          r"cartons?|filters?|paint|jugs?|lids?|pails?|churns?|dish|extractors?|sunburn|skin|hair|face|"
                          r"clean\w*|replacer|wash|soap|garden|plants?|compost|fertili[sz]\w*|bait|trap)\b", re.I)
_SWAP_ASKED = re.compile(r"\b(?:substitut\w*|instead of|in place of|replace\w*|swap|stand[- ]in|out of|don'?t have|"
                         r"ran out|have no|no)\b", re.I)


def kitchen_swap(context, words: str = "") -> Optional[str]:
    """For "what can I use instead of buttermilk?": the usual kitchen substitution for the ingredient he's out of
    (`SWAPS`, matched on the words after "instead of", "out of" and the like, so "honey instead of sugar" is sugar's
    and "butter instead of oil" nobody's, or on the word before "substitute"), or None; never for an animal's food or
    a thing (`_NOT_KITCHEN`: a hummingbird feeder, milk replacer, an egg incubator)."""
    said = str(words or "")
    if not _SWAP_ASKED.search(said) and not re.search(r"\bhow (?:do|can|would) (?:i|you|we) make\b[^?]*\b(?:buttermilk|"
                                                      r"self[- ]rising|cake flour|brown sugar|powdered sugar|"
                                                      r"confectioners'? sugar|icing sugar)\b", said, re.I):
        return None
    if _NOT_KITCHEN.search(said):
        return None  # a hummingbird's feeder, a calf's milk replacer, an egg incubator: never a baking swap (the review)
    missing = _MISSING.search(said)
    # what he's out of, when said, is the only place looked: "butter instead of oil" is never butter's (the review)
    texts = [missing.group("what").strip() if missing else said]
    named = re.search(r"\b([a-z' -]{2,30}?) (?:substitute|replacement)\b", said, re.I)
    if missing and named:  # "egg substitute for baking": the egg's, named before the word
        texts.append(named.group(1))
    for text in texts:
        for pattern, answer in SWAPS:
            if re.search(pattern, text, re.I):
                return answer
    return None


def register_kitchen_swap_actions(registry) -> None:
    """Registers cup_weight and kitchen_swap (the Kitchen's): read only, his own words."""
    from core.assistant_actions import AssistantAction

    words = {"type": "object", "properties": {"question": {"type": "string", "description": "his words"}},
             "required": []}
    for name, fn, description, phrases, missing in (
        ("cup_weight", cup_weight, "The usual weight of a cup of flour, sugar, butter and the like, or the cups in a "
         "pound.", ("grams in a cup", "cups in a pound"),
         "Which ingredient? I know the usual cup weights of flours, sugars, butter, oil, oats, rice, salt and more."),
        ("kitchen_swap", kitchen_swap, "A kitchen substitution: buttermilk, eggs, baking powder or soda, self-rising "
         "or cake flour, brown or powdered sugar, cream, butter, cornstarch, honey, milk, yeast.",
         ("substitute for", "instead of buttermilk", "egg substitute"),
         "Which ingredient are you out of? I know buttermilk, eggs, baking powder and soda, the flours, the sugars, "
         "cream, butter, cornstarch, honey, milk and yeast."),
    ):
        registry.register(AssistantAction(
            name=name, domain="kitchen", description=description, parameters=words,
            handler=lambda c, a, fn=fn, missing=missing: fn(c, str(a.get("question") or "")) or missing,
            prompt_arg="question", trigger_phrases=phrases))
