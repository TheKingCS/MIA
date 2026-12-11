"""
core.making_facts
===================

Making things from the homestead: the usual figures, in code (a producing sweep, 2026-12-02: each went to the
model). `making_rule` answers by what his words ask: a batch of wine's, mead's or hard cider's sugar or honey for the
gallons said (`brew_sugar`), and from `RULES` a sourdough starter's days, mushrooms on logs (and spawn), how many plants to save
seed from, a hive's beeswax, a hog's lard. Each row asks for its own subject with a quantity or how-to word, so "are
the mushrooms on my firewood poisonous?" (a safety question), "lard vs butter", "beeswax wraps" or "is there sugar in
wine?" are never these answers (the review, 2026-12-02). Maple syrup's sap and taps are core/maple_syrup's, a sheep's
wool core/livestock_sums'.

Usual figures, said as such. Read only.
"""

from __future__ import annotations

import math
import re
from typing import Optional

from core.logger import get_logger

log = get_logger(__name__)

SUGAR_POINTS_A_LB = 46  # gravity points a pound of sugar adds to a gallon
_GALLONS = re.compile(r"\b(\d+(?:\.\d+)?|a|one|two|three|four|five|six|ten)\s*(?:-\s*)?gallons?\b", re.I)
_WORDS = {"a": 1, "one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "six": 6, "ten": 10}


def _gallons(said: str) -> float:
    """Pure logic. The gallons his words give ("5 gallons", "a gallon"), 1 when none."""
    found = _GALLONS.search(said)
    if not found:
        return 1.0
    word = found.group(1).lower()
    return float(_WORDS.get(word) or word)


def _lb(value: float) -> str:
    """Pure logic. Pounds as said: "1.5", "8", "12.5"."""
    return f"{value:.1f}".rstrip("0").rstrip(".")


def brew_sugar(words: str) -> Optional[str]:
    """Pure logic. For "how much sugar for 5 gallons of wine?": hard cider's (juice alone, at most about half a pound
    a gallon more), mead's honey (about 3 lb a gallon for a dry one) or fruit wine's sugar (about 1 1/2 to 2 lb a gallon
    with the fruit, for a starting gravity near 1.085 to 1.095, each pound adding about 46 points), scaled to the
    gallons said; None unless a batch is asked about."""
    said = str(words or "")
    if not re.search(r"\bhow much (?:sugar|honey)\b[^?]*\b(?:for|to make|per|a|in (?:a |my )?(?:batch|gallon|\d))\b",
                     said, re.I) or re.search(r"\b(?:glass|bottle|serving|calories|is there)\b", said, re.I):
        return None
    gallons = _gallons(said)
    many = f"{gallons:g} gallon{'s' if gallons != 1 else ''}"
    if re.search(r"\bcider\b", said, re.I):
        return (f"Hard cider is usually just the juice: good apple juice ferments to about 5 to 7% alone (a starting "
                f"gravity of about 1.045 to 1.060). For a stronger one, up to about {_lb(0.5 * gallons)} lb of sugar for "
                f"{many} (about half a pound a gallon, to about 8%); much more makes apple wine.")
    if re.search(r"\b(?:mead|honey)\b", said, re.I):
        return (f"Mead: about {_lb(3 * gallons)} lb of honey for {many} for a dry one (about 3 lb a gallon), "
                f"{_lb(3.5 * gallons)} to {_lb(4 * gallons)} lb for a sweeter one; check it with a hydrometer.")
    if not re.search(r"\b(?:wine|wines)\b", said, re.I):
        return None
    return (f"For {many} of fruit wine at about 11 to 12%: about {_lb(1.5 * gallons)} to {_lb(2 * gallons)} lb of sugar "
            f"with the fruit (about 1 1/2 to 2 lb a gallon), aiming for a starting gravity near 1.085 to 1.095 on a "
            f"hydrometer; the fruit's own sugar counts, so measure the must first and add sugar to reach it (each pound "
            f"in a gallon adds about {SUGAR_POINTS_A_LB} points). Past about 1.110 most wine yeasts stall.")


# (what his words ask, the answer), checked in order; each asks for its subject with a quantity or how-to word
RULES = (
    # a whole-turn sweep, 2026-12-03: these went to the model
    (r"\bhard cider\b|^(?![^?]*\b(?:vinegar|mulled|donuts?|doughnuts?|bread|cake)\b)[^?]*\b(?:brew\w*|ferment\w*)\b"
     r"[^?]*\bcider\b",  # "hard cider" said is always hard cider (the twelfth review)
     "Hard cider: fresh-pressed juice or store cider with no preservatives (sorbate or benzoate stop the yeast) into a "
     "sanitized carboy or bucket, a 5 g packet of cider or wine yeast for up to 6 gallons, an airlock, and 60 to 70 F. "
     "It ferments in 1 to 3 weeks; it's done when a hydrometer reads the same two days apart (about 1.000). Rack it "
     "off the sediment, let it clear a month or more, then bottle. To make it fizzy, add about 1 oz of corn sugar a "
     "gallon at bottling, only once it's fully fermented, in bottles made for pressure: too early, and they burst."),
    (r"\bpectin\b",
     "Pectin goes by its kind and its own tested recipe, so use the insert in its box: one box or pouch makes one "
     "batch, about 4 to 6 cups of prepared fruit with the sugar it lists. Regular pectin needs its full sugar to set; "
     "low- or no-sugar pectin is made for less. Never double a batch (it won't set), measure the fruit and sugar "
     "exactly, and process the jars in a water bath for the time the recipe gives at your altitude."),
    (r"(?=[^?]*\b(?:make|making|made|age|aging|aged|ageing)\b)(?:\bhow long\b[^?]*\b(?:cheese|cheddar|mozzarella|"
     r"ricotta)\b|\b(?:cheese|cheddar)\b[^?]*\bhow long\b)",
     "Cheese's time: fresh cheeses (queso blanco, ricotta, paneer, farmer's cheese) take about an hour and are eaten "
     "within a week; mozzarella 1 to 2 hours; a hard cheese like cheddar 4 to 6 hours to make, pressed overnight, then "
     "aged in a cool, damp place (50 to 55 F): at least 60 days if made from raw milk (the US rule), and 3 to 12 months "
     "or more for flavor. Parmesan-style cheeses age a year or longer."),
    (r"(?![^?]*\b(?:poison\w*|safe|edible|eat|identify|toxic|wild)\b)(?:\b(?:grow\w*|plug\w*|inoculat\w*|spawn)\b[^?]*"
     r"\bmushrooms?\b|\bmushrooms?\b[^?]*\b(?:grow\w*|plug\w*|inoculat\w*|spawn)\b|\bgrow\w* (?:shiitake|oyster mushrooms?)\b|"
     r"\bshiitake\b[^?]*\blogs?\b|\blogs?\b[^?]*\bshiitake\b|\binoculat\w*\b[^?]*\b(?:shiitake|oysters?)\b)",
     "Mushrooms on logs (shiitake the easiest): fresh-cut hardwood, oak best, 3 to 6 in across and 3 to 4 ft long, cut "
     "in late winter and inoculated within a few weeks. Drill holes 5/16 in (or the plug's size) about 6 in apart in "
     "rows 2 to 3 in apart, staggered; tap in plug spawn and seal each with wax. Stack them in shade, keep them moist "
     "(soak a dry log a day); they fruit in 6 to 18 months, then for 3 to 5 years. Oyster mushrooms prefer poplar or "
     "willow and come sooner. Spawn is the mushroom's living mycelium on a carrier (wooden plug dowels, sawdust or "
     "grain), bought from a supplier and kept cool until used. Eat only what you grew from known spawn."),
    (r"\b(?:how long|how many days)\b[^?]*\bsourdough\b[^?]*\bstarter\b|\bsourdough starter\b[^?]*\b(?:how long|days|"
     r"ready)\b|\bhow (?:do|can|should|would) (?:i|we|you) (?:start|make|begin)\b[^?]*\bsourdough starter\b",
     "A sourdough starter takes about 5 to 7 days to be ready, sometimes up to two weeks: equal weights of flour and "
     "water, fed once or twice a day (discard all but a spoonful or so, then feed), at room temperature. It's ready when "
     "it doubles within 4 to 8 hours of a feeding and smells pleasantly sour. Whole wheat or rye flour gets it going "
     "faster."),
    (r"(?![^?]*\b(?:packets?|store|storing|where)\b)\bhow many (?:plants|seeds)\b[^?]*\bsave\b|\bsave seeds? from how many\b",
     "How many plants to save seed from: for self-pollinators (tomatoes, beans, peas, lettuce) a few good plants keep "
     "the variety; for crops that cross by wind or insects, more: squash 5 or more and kept apart from other squash of "
     "the same species, and corn 100 plants or more or it weakens. Hybrids (F1) don't come true from seed, so save "
     "from open-pollinated kinds; biennials (carrots, beets, cabbage, onions) only set seed in their second year. Save "
     "from the best plants and dry seed well before storing it cool and dark."),
    # a whole-turn sweep, 2026-12-03: "how do I save seeds from tomatoes?" went to the model
    (r"(?![^?]*\b(?:how many|how long|packets?|money|time|file|photo|game)\b)\b(?:save|saving|collect\w*|keep)\b[^?]*"
     r"\b(?:tomato|pepper|bean|pea|squash|pumpkin|cucumber|melon|lettuce)s?\b[^?]*\bseeds?\b|\b(?:save|saving|collect\w*)"
     r"\b[^?]*\bseeds?\b[^?]*\b(?:tomato(?:es)?|peppers?|beans?|peas|squash|pumpkins?|cucumbers?|melons?|lettuce)\b",
     "Saving seed, by the kind (open-pollinated only; a hybrid's seed doesn't come true): tomatoes and cucumbers are "
     "fermented: squeeze the seeds and gel from a fully ripe fruit into a jar with a little water, leave it 2 to 4 "
     "days until a mold skims the top, then rinse, keep the seeds that sink, and dry them on a plate (never paper "
     "towel, they stick) for a week or two. Peppers: from a fully ripe, colored pepper, scrape the seeds out and dry "
     "them. Beans and peas: leave the pods on the plant until they're dry and rattle, then shell them. Squash, "
     "pumpkins and melons: from a ripe fruit left a few weeks after picking, scoop, rinse and dry. Lettuce: let a plant "
     "bolt, and shake the fluffy heads into a bag. Store them dry in a sealed jar, cool and dark, with the kind and "
     "year written on it."),
    (r"(?![^?]*\b(?:wraps?|candles?|polish|lip|balm)\b)\bhow much (?:bees ?)?wax\b[^?]*\b(?:hives?|colony|bees)\b",
     "A hive gives about 1 to 2 lb of beeswax a year, mostly from the cappings cut off at harvest (about 1 to 2 lb "
     "of wax for every 100 lb of honey) and old comb rendered down. Melt it in water, strain it through cloth, and "
     "let it set into a block."),
    (r"(?![^?]*\b(?:vs|versus|or butter|instead of|candles?|soap)\b)\bhow much lard\b|\bhow (?:do|can|should) (?:i|we|you) "
     r"(?:make|render) (?:lard|tallow|fat|leaf fat|pork fat|suet)\b",
     "A 250 lb hog gives about 20 to 30 lb of fat to render (more from a lard breed like a Mangalitsa or Berkshire), "
     "about 15 to 25 lb of lard: the leaf fat around the kidneys (2 to 4 lb) makes the finest, for pastry; back fat "
     "the rest. Render it slowly over low heat, strain it, and keep it cool; beef suet renders to tallow the same way."),
    # the making sweep's next (2026-12-02: each went to the model)
    (r"\b(?:make|making|made)\b[^?]*\bbiochar\b|\bbiochar\b[^?]*\b(?:make|making|how)\b",
     "Biochar is charcoal made for the soil: burn dry wood scraps or brush in a cone-shaped pit or a steel kiln from the "
     "top down, adding wood as each layer turns to glowing coals, then quench it with water before it turns to ash. "
     "Crush it, and charge it before it goes in the garden (soak it in compost tea or urine, or mix it into the "
     "compost for a few weeks): fresh, it soaks up nutrients the plants need. About 5 to 10% of the soil's volume. "
     "Check for burn bans, and keep water and a shovel by it."),
    # charcoal made from wood, never a drawing or the grill's briquets (the review)
    (r"^(?![^?]*\b(?:draw\w*|sketch\w*|art|pencils?|grill\w*|briquet\w*|filter|face mask|activated)\b)[^?]*?(?:\b(?:make|"
     r"making|made)\b[^?]*\bcharcoal\b|\bcharcoal\b[^?]*\b(?:make|making|how)\b)",
     "Charcoal is wood heated without air: pack dry hardwood pieces into a steel drum or can with a small hole or two "
     "in the lid, set it in a hot fire, and when the smoke and gas jetting from the holes burns out (a few hours), "
     "pull it, plug the holes and let it cool shut overnight before opening (opened hot, it bursts into flame). Do it "
     "outside, away from buildings and with burn bans checked; the gas is flammable and the smoke is carbon monoxide."),
    # a hide's, never his own skin in the sun (the review, 2026-12-02)
    (r"^(?![^?]*\b(?:sun\w*|tanning bed|my skin|face|legs|spray|lotion|tan lines?)\b)[^?]*?\b(?:tan|tanning|tanned)\b"
     r"[^?]*\b(?:hides?|skins?|pelts?|deer ?skin|leather)\b|\b(?:hides?|pelts?|deer ?skin)\b[^?]*"
     r"\b(?:tan|tanning)\b|\bmak\w+ (?:my own |our own |some )?leather(?: (?:from|out of) [^?]{2,30}?)?\s*[?.!]*\s*$",
     # "how do I make leather?" (2026-12-03), never "leather soft again" or a conditioner (the eleventh review)
     "Tanning a hide, in outline: flesh it (scrape every bit of fat and meat off on a beam), then either salt it to "
     "keep while you gather what you need, or go on: for buckskin, take the hair and grain off, soak it in a brain or "
     "egg-yolk solution, wring it, and work it soft by hand as it dries, then smoke it so it stays soft after a "
     "wetting. A hair-on pelt is done with a tanning kit's solution and worked soft the same way. It's a few days' "
     "work; gloves for anything raw, and a hide from a sick animal isn't worth it."),
    (r"\bhow long\b[^?]*\bcandles?\b[^?]*\b(?:cure|set|sit|before)\b|\bcandles?\b[^?]*\bcur(?:e|ing)\b",
     "Let candles cure before burning: soy wax about 1 to 2 weeks (scented ones throw their scent best after 2), "
     "paraffin about 3 days, beeswax a day or two (it's ready once it's fully set and cooled). Keep them covered and "
     "out of the sun while they cure."),
    # the tomatoes for a jar of sauce, never the sauce for spaghetti or in a can (the review)
    (r"\b(?:how many|how much)\b[^?]*\b(?:pounds?|lbs?|bushels?) of tomato(?:es)?\b[^?]*\bsauce\b|\b(?:how many|how "
     r"much)\b[^?]*\btomato(?:es)?\b[^?]*\b(?:for|to make|per|in) (?:a|one|each) (?:quart|pint|jar)\b[^?]*\bsauce\b",
     "For canned tomato sauce (the National Center for Home Food Preservation): about 5 lb of tomatoes a quart for a "
     "thin sauce and about 6 1/2 lb a quart for a thick one, cooked down by a third to a half; a bushel (53 lb) makes "
     "about 10 to 12 quarts of thin. Paste tomatoes like Roma cook down fastest. Add 2 tablespoons of bottled lemon "
     "juice a quart before canning."),
)


def making_rule(words: str) -> Optional[str]:
    """Pure logic. The figure his words ask about: a batch's sugar (`brew_sugar`), else the first of `RULES` that
    matches; None otherwise."""
    said = str(words or "")
    brewed = brew_sugar(said)
    if brewed:
        return brewed
    for pattern, answer in RULES:
        if re.search(pattern, said, re.I):
            return answer
    return None


def register_making_fact_actions(registry) -> None:
    """Registers making_rule (the Kitchen's, beside canning and soap; wine, mead and cider by the batch): read only."""
    from core.assistant_actions import AssistantAction

    registry.register(AssistantAction(
        name="making_rule", domain="kitchen",
        description="Making things on the homestead: wine's, mead's or cider's sugar, a sourdough starter, mushrooms "
                    "on logs, saving seed, a hive's beeswax, a hog's lard.",
        parameters={"type": "object", "properties": {"question": {"type": "string", "description": "his words"}},
                    "required": []},
        handler=lambda c, a: making_rule(str(a.get("question") or "")) or (
            "Which one? I know wine's, mead's and cider's sugar, a sourdough starter, mushrooms on logs, saving seed, "
            "beeswax and lard."),
        prompt_arg="question", trigger_phrases=("sourdough starter", "mushrooms on logs", "how much lard")))
