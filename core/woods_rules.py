"""
core.woods_rules
==================

The woods, the wild and the hunt, in code (a woods sweep, 2026-12-02: each went to the model). `woods_rule` answers
by what his words ask (`RULES`, each needing its subject, safety and his state's rules said where they matter):
felling a tree and reading its lean, managing a woodlot and its cords an acre (the acres his firewood takes too), the
trees in a cord, when to cut firewood, tapping a maple,
wild plants to eat (the rules for foraging; never identifying a mushroom, which is an expert's in hand), ramps,
dandelion tea, cleaning a rabbit, field dressing a deer, a deer cartridge, the season, sharpening a knife, storing
ammunition, trapping and snares, and how long a person lasts without water.

Usual practice, said as such; his state's wildlife agency sets seasons, legal cartridges and traps. Read only.
"""

from __future__ import annotations

import re
from typing import Optional

from core.logger import get_logger

log = get_logger(__name__)

# (what his words ask, the answer), checked in order; each needs its subject
RULES = (
    # a whole-turn sweep, 2026-12-03: it went to the model
    (r"(?![^?]*\b(?:log splitter|splitter)\b[^?]*\b(?:buy|rent|size|ton)\b)(?:\bhow (?:do|should|can|to) (?:i |we |you )?"
     r"(?:best )?|\b(?:best|easiest|fastest|safest|right) way to )(?:split|splitting) (?:fire ?wood|wood|logs?|rounds?)\b",
     "Splitting firewood: a splitting maul (6 to 8 lb) for big rounds, a splitting axe for smaller ones. Stand the "
     "round on a chopping block, read it for the checks (cracks) in its end and hit along them, near the edge rather "
     "than the middle, and work off slabs round the outside. Feet apart, the block low enough that the head strikes "
     "with your arms straight, and a clear swing. Wood splits easiest freshly cut or frozen hard; knots and crotches "
     "go to the splitter or the pile for the stove's big pieces. A hydraulic splitter (20 to 25 tons for a home) for "
     "more than a few cords a year; split before it seasons, it dries twice as fast."),
    # never these: a mushroom identified from words, or a tree that's down on a person or a line
    (r"\b(?:identif\w*|tell (?:if|whether)|safe to eat|edible|is (?:this|it) (?:a )?morel)\b[^?]*\bmushrooms?\b|\bmorels?\b[^?]*\b"
     r"(?:identif\w*|tell|safe|false)\b|\bmushrooms?\b[^?]*\b(?:identif\w*|edible|safe to eat)\b", None),
    (r"\b(?:fell\w*|cut(?:ting)? down|drop(?:ping)?)\b[^?]*\b(?:a |the |this |that )?trees?\b(?![^?]*\b(?:on (?:the|my|a) (?:house|"
     r"car|truck|line|roof)|power line)\b)",
     "Felling a tree safely: a helmet with a face screen and ear protection, chaps, boots and gloves, and never alone. "
     "Check the lean and the wind, clear brush around the trunk, and plan two escape paths about 45 degrees back from "
     "the fall. Cut a notch facing where it should fall, about a fifth to a quarter of the way into the trunk, then the "
     "back cut from the other side a little above the notch's floor, leaving a hinge about a tenth of the diameter to "
     "steer it; wedge it if it sits back. Walk away along an escape path as it goes, and watch overhead for falling "
     "limbs (widowmakers). A tree near a house or a power line, or hung up in another, is a pro's or the utility's."),
    (r"\b(?:which way|what direction|where)\b[^?]*\btrees?\b[^?]*\bfall\b|\btrees?\b[^?]*\blean\w*\b",
     "Reading which way a tree will fall: stand back two directions at right angles and look for its lean (a plumb "
     "line or an axe handle held loosely helps), then the weight of its crown (more limbs on one side pull it), the "
     "wind, and any rot or a split in the trunk (which makes it unpredictable: leave that one to a pro). A notch and "
     "hinge can steer a tree up to about 15 degrees off its natural lean, not more."),
    (r"\b(?:manag\w*|improv\w*|thin\w*|take care of)\b[^?]*\b(?:woodlot|woods|forest|timber|wood ?land)\b|\bwoodlot\b",
     "Managing a woodlot: a forest management plan from your state forester or a consulting forester comes first (it "
     "often lowers your taxes and opens cost-share money). Then: thin around the best trees you want to grow (crop "
     "trees), cutting the crooked, diseased and crowded ones for firewood; leave snags and some downed wood for "
     "wildlife; keep logging roads above wet ground; and cut on frozen or dry ground. A well-managed woodlot gives "
     "about a half to one cord an acre a year forever."),
    (r"\bhow many trees\b[^?]*\bcord\b",
     "Trees in a cord, by their width at chest height (the usual extension rule of thumb, hardwoods with a good "
     "trunk): about 10 to 12 trees 8 inches across, 5 or 6 at 12 inches, 2 or 3 at 16 inches, and 1 or 2 at 20 "
     "inches. A cord is 128 cubic feet stacked (4 by 4 by 8); crooked or forked trees give less."),
    (r"\bcords?\b[^?]*\b(?:per|an?|each) acre\b|\bhow many cords\b[^?]*\b(?:woods|woodlot|forest|acres?)\b|"
     r"\bhow many acres\b[^?]*\bfire ?wood\b",
     "Cords an acre: a hardwood woodlot holds about 15 to 30 cords standing an acre (more in old, well-stocked woods), "
     "and grows about a half to one cord an acre a year. So for 4 to 5 cords a winter, cut sustainably, about 5 to 10 "
     "acres of managed woods. Your state forester can cruise it for the real figure."),
    (r"\b(?:best|right|good)\b[^?]*\btime\b[^?]*\b(?:cut|fell|split)\w*\b[^?]*\b(?:fire ?wood|wood|trees?)\b|\bwhen (?:should|do) "
     r"(?:i|we) (?:cut|fell)\b[^?]*\b(?:fire ?wood|wood|trees?)\b",
     "The best time to cut firewood is late fall through winter, once the leaves are off: the sap is down, there are "
     "no bugs, the brush is easy to see through and frozen ground carries the truck. Cut and split it in winter or "
     "early spring to burn the next winter (it needs 6 to 12 months stacked, oak 1 to 2 years)."),
    (r"\btap\w*\b[^?]*\bmaples?\b|\bmaples?\b[^?]*\btap\w*\b",
     "Tapping a maple: when nights freeze and days thaw into the 40s (late winter, often February to March), drill a "
     "5/16 in hole about 1 1/2 to 2 in deep, slightly upward, on the sunny side about 3 ft up, in sound wood a few "
     "inches from last year's holes. Tap in the spout gently (don't split the bark), hang a bucket or run tubing. A "
     "tree 10 in across takes one tap, 18 in two (ask \"how many taps for a 16 inch tree?\"). About 40 gallons of sap "
     "boil to a gallon of syrup. Pull the taps when the buds swell (the sap turns bitter)."),
    (r"\bwild\b[^?]*\b(?:plants?|greens|foods?|edibles?|berries)\b[^?]*\b(?:eat|edible|forage|safe)\b|\b(?:forag\w*)\b",
     "Foraging safely: eat only what you've identified for certain, with a regional field guide and ideally someone "
     "who knows it in person; many edibles have deadly lookalikes (wild carrot and poison hemlock, for one). Easy, "
     "low-risk ones to start: dandelion, plantain, lamb's quarters, purslane, chickweed, wood sorrel, blackberries and "
     "raspberries, black walnuts and hickory nuts (wild grapes have a deadly lookalike, Canada moonseed, and cattails "
     "a toxic iris: learn them in person first). Avoid roadsides and sprayed ground, "
     "take a little from each patch, and never wild mushrooms from words or pictures alone."),
    (r"\bramps?\b",
     "Ramps (wild leeks) come up in early spring, often March to May, in rich, moist hardwood woods before the trees "
     "leaf out. Harvest them sustainably: one leaf per plant, or only a few bulbs from a big patch (they take 5 to 7 "
     "years to grow from seed, and some states protect them). Lily of the valley looks similar and is poisonous: ramps "
     "smell strongly of onion and garlic when crushed."),
    (r"\bdandelion\b[^?]*\b(?:tea|coffee|wine|greens|salad|eat)\b",
     "Dandelion tea: a tablespoon of washed fresh leaves or flowers, or a teaspoon dried, steeped in a cup of hot water "
     "for 5 to 10 minutes. Roasted roots (dug in fall, chopped and roasted at about 350 F until brown) make a coffee "
     "stand-in. The young spring leaves are best in salads, less bitter before it flowers. Pick away from roads and "
     "sprayed lawns."),
    # a wild one, never his own raised or pet rabbit (the review, 2026-12-02)
    (r"^(?![^?]*\b(?:my|our|pet|raised|meat) (?:rabbits?|bunn(?:y|ies))\b)[^?]*?\b(?:clean|dress|skin|butcher|process)\w*\b[^?]*"
     r"\b(?:rabbits?|squirrels?)\b",
     "Cleaning a rabbit or squirrel: gloves on (wild rabbits can carry tularemia: skip one that's sluggish or easily "
     "caught, and check the liver for white spots). Pinch and cut the skin across the back, pull the two halves apart "
     "toward the head and feet, cut off the head, feet and tail; open the belly carefully without cutting the gut, "
     "remove the insides, and rinse and chill it. Cook wild rabbit to 160 F."),
    (r"\bfield dress\w*\b|\b(?:gut|clean|dress)\w*\b[^?]*\b(?:a |the |my )?(?:deer|buck|doe|elk)\b(?! (?:hide|skin))",
     "Field dressing a deer: gloves on. Roll it on its back, cut around the anus to free it (tie it off), then open the "
     "belly from the pelvis to the breastbone with the blade edge up and two fingers under it so the gut isn't cut. "
     "Cut the diaphragm, reach up to cut the windpipe, and roll the insides out; prop it open to cool. Get it to 40 F "
     "or below within a few hours (ask \"how do I process a deer?\" for after). Where chronic wasting disease is "
     "found, follow your state's testing and carcass rules."),
    # elk and bear are heavier game than a deer cartridge (the review, 2026-12-02)
    (r"\b(?:caliber|calibre|cartridge|round|rifle)\b[^?]*\b(?:elk|moose|bear)\b|\b(?:elk|moose|bear)\b[^?]*\b(?:caliber|calibre|"
     r"cartridge)\b",
     "Elk, moose and bear want more than a deer cartridge: .270 Win with heavy bullets at the light end, then 7mm "
     "magnum, .30-06 and .300 magnums with bonded or monolithic bullets built to penetrate, and a shot you can place "
     "at your range. A .243 is too light. Your state sets the legal minimums and any rules for bear country (where a "
     "sidearm or bear spray is often carried too)."),
    (r"\b(?:caliber|calibre|cartridge|round|rifle)\b[^?]*\b(?:deer|hogs?)\b|\b(?:deer|hogs?)\b[^?]*\b(?:caliber|calibre|"
     r"cartridge)\b",
     "A deer cartridge: most hunters use something from .243 up: .243 Win, 6.5 Creedmoor, .270, .308, .30-06 or the "
     "old .30-30 inside 150 yards, with bullets made for deer, not varmints. What matters most is a shot you can place "
     "every time at your range. Your state sets the legal minimum (some ban rifles in some counties or seasons, or "
     "allow straight-walled cartridges only): check its hunting regulations."),
    (r"\b(?:when|what)\b[^?]*\b(?:deer|turkey|hunting|duck|elk|bear) season\b|\bseason\b[^?]*\b(?:open|start|begin)\w*\b",
     "Seasons are set each year by your state's wildlife agency (the DNR, fish and game, or wildlife commission), by "
     "zone and weapon: archery usually opens first (often September or October), then muzzleloader and firearm "
     "seasons in fall and early winter. Its hunting regulations booklet or website has the dates, bag limits and "
     "license and tag rules, and hunter education is required for most first licenses."),
    (r"\bsharpen\w*\b[^?]*\b(?:axe|hatchet|maul)\b",
     "Sharpening an axe: clamp it, then a mill bastard file pushed from the edge back into the cheek (away from the "
     "edge, on the push stroke only), keeping the factory angle and a gentle curve, both sides evenly until a burr "
     "forms; finish with a puck stone in small circles. Gloves on, and a file guard. A splitting maul wants a blunter "
     "edge than a felling axe."),
    (r"\bsharpen\w*\b[^?]*\b(?:knife|knives|blade|machete)\b",
     "Sharpening a knife on a stone: hold the blade at a steady angle (about 15 to 20 degrees, about two stacked "
     "coins under the spine), push the edge across the stone as if slicing a thin layer off it, heel to tip, until a "
     "burr forms along the whole other side; then the same on that side, then finer grits, then a few light strokes "
     "alternating sides, and strop on leather or cardboard. Soak water stones first; oil an oil stone. A steel or "
     "honing rod realigns an edge between sharpenings."),
    (r"\bstor\w*\b[^?]*\b(?:ammo|ammunition|cartridges|shells)\b",
     "Storing ammunition: cool, dry and steady (under about 80 F, low humidity), in its box inside a sealed ammo can "
     "with a desiccant pack, off the floor and away from heat and solvents. Kept that way it lasts decades. Store it "
     "locked away from children and separately from the guns where you can, and check your local storage laws."),
    (r"\b(?:trap\w*|snar\w*|catch\w*)\b[^?]*\b(?:rabbits?|squirrels?|coons?|raccoons?|game|animals?)\b|\bset (?:a |up a )?snares?\b",
     "Trapping and snares are ruled by your state: most need a trapping license, set seasons, and limit or ban snares "
     "(and require checking traps every 24 hours). For pests at the coop, a live cage trap baited for the animal "
     "is legal in most places, then relocating or dispatching it by your state's rules. In a true survival "
     "situation, a simple wire snare on a rabbit run is the classic method; for food here and now, hunting in season "
     "is simpler and legal. Your state's trapping regulations have the details."),
    (r"\b(?:how long|days?)\b[^?]*\b(?:survive|live|last|go)\b[^?]*\bwithout (?:water|food)\b|\bwithout (?:water|food)\b[^?]*\bhow long\b",
     "The rule of threes: a person lasts about 3 minutes without air, 3 hours exposed in harsh cold or heat, about 3 "
     "days without water (less in heat or working hard), and about 3 weeks without food. So in an emergency: shelter "
     "and warmth first, then water, then food. Ask \"how do I purify water in the woods?\" for making it safe."),
)


def woods_rule(context, words: str = "") -> Optional[str]:
    """Pure logic. The woods' or the hunt's rule of thumb his words ask about (`RULES`, the first that matches; a row
    with no answer, like identifying a mushroom, stops, leaving it to the model's caution), or None."""
    said = str(words or "")
    for pattern, answer in RULES:
        if re.search(pattern, said, re.I):
            return answer
    return None


def register_woods_rule_actions(registry) -> None:
    """Registers woods_rule (the Knowledge app's, in its project_plans domain): read only, his own words."""
    from core.assistant_actions import AssistantAction

    registry.register(AssistantAction(
        name="woods_rule", domain="project_plans",
        description="The woods and the hunt: felling a tree and its lean, a woodlot and its cords an acre, when to cut "
                    "firewood, tapping maples, foraging's rules, ramps, dandelion tea, cleaning a rabbit, field "
                    "dressing a deer, a deer cartridge, seasons, sharpening a knife, storing ammunition, trapping, "
                    "the rule of threes.",
        parameters={"type": "object", "properties": {"question": {"type": "string", "description": "his words"}},
                    "required": []},
        handler=lambda c, a: woods_rule(c, str(a.get("question") or "")) or (
            "Which one? I know felling trees, woodlots, firewood timing, tapping maples, foraging, ramps, dandelions, "
            "rabbits and deer, cartridges and seasons, knives, ammunition, trapping and survival's rule of threes."),
        prompt_arg="question", trigger_phrases=("fell a tree", "field dress", "tap a maple")))
