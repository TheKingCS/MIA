"""
core.garden_trouble
=====================

The garden's common pests and problems, each named and answered the least harmful way first, as the Gardening course
teaches it (core/gardening_path's "Pests and disease" lesson: know the pest, pick, block and encourage the insects
that eat it, and only then the least-toxic treatment that names it, used as its label says). A garden sweep, 2026-12-02:
"how do I get rid of aphids?", "why are my tomato leaves turning yellow?", "what causes blossom end rot?" and the like
went to the model.

`trouble(words)` finds the one his words name (`TROUBLES`, checked in order, the most exact first, each needing its
own subject in the garden; a squash family vine wilting and what's eating the cabbage family were added by a garden
sweep, 2026-12-10), or None so the model or the course answers anything else. Usual extension guidance, said as such. Read only.
"""

from __future__ import annotations

import re
from typing import Optional

from core.logger import get_logger

log = get_logger(__name__)

# (what his words name, the answer), checked in order; each needs its own subject in the garden, so a pet rabbit not
# eating, tomato sauce splitting, yellow jackets, aquarium snails or slugs for the hens are never these (the review,
# 2026-12-02)
_PLANTS = r"(?:garden|beds?|plants?|crops?|seedlings?|lettuce|beans|peas|carrots|kale|cabbage|vegetables|veggies|hostas?|apple trees?|fruit trees?|orchard|strawberr\w*|corn|squash|tomato\w*)"
TROUBLES = (
    (r"\bblossom[- ]end rot\b|\b(?:black|rot\w*|brown|sunken)\b[^?]*\b(?:bottoms?|ends?)\b[^?]*\b(?:tomato\w*|peppers?|"
     r"squash|zucchini)\b|\b(?:tomato\w*|peppers?|squash|zucchini)\b[^?]*\b(?:black|rot\w*|brown|sunken)\b[^?]*\b(?:bottoms?|"
     r"ends?)\b|\b(?:bottoms?|ends?)\b[^?]*\b(?:tomato\w*|peppers?|squash|zucchini)\b[^?]*\b(?:black|rot\w*|brown|sunken)\b",
     "Blossom end rot (a dark, sunken patch on the bottom of tomatoes, peppers or squash) is the fruit not getting "
     "enough calcium as it grows, nearly always from uneven watering rather than soil short of it: water deeply and "
     "evenly (an inch a week, more in heat), mulch to hold it, and go easy on nitrogen. The first fruits get it most and "
     "later ones usually don't. Get a soil test before adding lime or calcium."),
    (r"(?![^?]*\b(?:sauce|soup|juice|cages?|stems?|plants?|vines?|stakes?)\b)(?:\btomato(?:es)? (?:are |keep )?(?:splitting|"
     r"cracking|split|cracked)\b|\b(?:split|cracked|splitting|cracking) tomato(?:es)?\b)",
     "Tomatoes split when a lot of water comes after a dry spell: the inside swells faster than the skin. Water "
     "evenly, mulch to keep the soil moist, and pick ones that are starting to blush before a heavy rain to ripen "
     "indoors. Split fruit is fine to eat if you get to it before it molds."),
    (r"(?![^?]*\b(?:jackets?|pear|inside|cherry|varieties|variety|sungold)\b)(?:\btomato(?:es)? (?:leaves|plants?)\b[^?]*"
     r"\byellow\w*\b|\byellow\w* (?:leaves|plants?)\b[^?]*\btomato|\byellow\w*\b[^?]*\btomato (?:leaves|plants?)\b)",
     "Yellowing tomato leaves, by where it starts: the lowest leaves yellowing with brown spots or rings is usually "
     "early blight or septoria leaf spot, so pull those leaves, mulch so soil doesn't splash up, water at the base in "
     "the morning and give them room. The whole plant pale is hungry for nitrogen. Yellow and wilting in wet ground is "
     "too much water. A few old bottom leaves going yellow late in the season is just age."),
    # a whole-turn sweep, 2026-12-03: "what's eating my tomatoes?" (the fruit) went to the model
    (r"\bwhat(?:'s| is) (?:eating|biting|chewing|getting (?:to|into)) (?:my |the |our )?(?:ripe |green )?tomatoes\b|"
     r"\b(?:holes|bites|chunks)\b[^?]*\bin (?:my |the |our )?tomatoes\b",
     "Bites out of the tomatoes themselves, by the marks: a big ragged chunk out of a ripening fruit, often with the "
     "rest left on the vine, is a squirrel, chipmunk, rat or raccoon (netting or a wire cage, and pick at first blush "
     "to ripen indoors); small round holes going deep, often near the stem, are tomato fruitworms (the corn earworm: "
     "Bt spray while they're small, pick off the damaged ones); shallow pecks are birds, which also want the water "
     "(a bird bath nearby helps); slimy shallow holes on the low fruit are slugs (beer traps, fruit up off the "
     "ground). Leaves stripped overnight with big droppings below: hornworms."),
    (r"\bwhat(?:'s| is) eating (?:my |the )?tomato (?:leaves|plants?)\b|\b(?:tomato )?horn ?worms?\b",
     "Big bites gone from tomato leaves overnight, with dark droppings below, is usually tomato hornworms: big green "
     "caterpillars, hard to see. Look at dusk or with a UV flashlight and pick them off. Leave any carrying white "
     "cocoons: those are parasitic wasps that will take care of the rest. Bt (Bacillus thuringiensis) works on young "
     "ones if there are many."),
    (r"(?![^?]*\b(?:inside|indoors|houseplants?|house plants?)\b)\baphids?\b",
     "Aphids: knock them off with a hard spray of water every few days, and let ladybugs, lacewings and hoverflies "
     "(and flowers that draw them) do the rest; ants farm aphids, so ants on the plant mean more of them. For a bad "
     "patch, insecticidal soap on the undersides of the leaves, in the cool of the day, repeated in a week. Lots of "
     "nitrogen makes the soft growth they love."),
    (r"\bsquash bugs?\b",
     "Squash bugs: every few days check the undersides of the leaves for clusters of bronze eggs and scrape them off; "
     "lay a board by the plants and squash the bugs hiding under it each morning; cover young plants with row cover "
     "until they bloom (then uncover for the bees). Clear the old vines and boards in fall so they don't overwinter."),
    (r"\bjapanese beetles?\b",
     "Japanese beetles: knock them into a bucket of soapy water in the cool morning when they're slow, every day while "
     "they're out. Skip the bag traps near the garden: they draw in more than they catch. Their grubs live in lawns, "
     "so milky spore or beneficial nematodes in the grass cut next year's."),
    (r"\b(?:cabbage ?worms?|cabbage loopers?|white butterfl\w*)\b|\bwhat(?:'s| is) eating (?:my |the |our )?(?:cabbages?|"
     r"broccoli|kale|collards?|cauliflower|brussels sprouts)\b",
     "Cabbage worms (green caterpillars from the little white butterflies): row cover from planting keeps the "
     "butterflies off; otherwise pick them off and look for their tiny yellow eggs under the leaves. Bt kills only "
     "caterpillars (so keep it off plants that feed butterflies you want) and is harmless to people, pets and bees."),
    # a squash family vine wilting (a garden sweep, 2026-12-10)
    (r"\b(?:squash|zucchini|pumpkins?|cucumbers?|melons?)\b[^?]*\bwilt\w*\b",
     "A squash or cucumber wilting, by what you find: a sawdust-like mush at the base of the stem and a hole is the "
     "squash vine borer: slit the stem lengthwise, take the grub out, and bury the cut stem in soil so it roots again; "
     "next year, row cover until bloom. Cucumbers and melons wilting from the tips with no hole is bacterial wilt, "
     "spread by cucumber beetles: pull the plant, and control the beetles early. Plants that wilt in afternoon heat "
     "and perk up by evening are only hot: water deeply in the morning and mulch."),
    (r"\bflea beetles?\b|\btiny holes\b[^?]*\bleaves\b",
     "Flea beetles (tiny holes, like shot, in eggplant, radish and brassica leaves): row cover right at planting, "
     "sealed at the edges, until the plants are big enough to shrug it off. A sticky trap or two shows how many."),
    (r"(?![^?]*\b(?:aquariums?|fish ?tanks?|tanks?|fish|chickens?|hens?|ducks?|coop|flock)\b)\b(?:slugs?|snails?)\b",
     "Slugs: lay boards or overturned melon rinds and scrape off what hides under them each morning, set shallow beer "
     "traps sunk to the rim, and water in the morning, not the evening. Iron phosphate bait is far safer than the old "
     "metaldehyde kind, though keep any bait away from pets; keep mulch back from seedlings."),
    (r"\bpowdery mildew\b|\bwhite (?:powder|stuff|film)\b[^?]*\bleaves\b",
     "Powdery mildew (white powder on squash, cucumber and other leaves): give plants room for air, water at the base, "
     "pick off the worst leaves, and grow resistant varieties next time. As a preventive, a spray of 1 part milk to 9 "
     "parts water, or 1 tablespoon of baking soda with a few drops of soap in a gallon, weekly. Sulfur works on many "
     "plants but can burn some squash and melons, and never above about 85 F or within two weeks of an oil spray."),
    (r"\bdeer\b[^?]*\b" + _PLANTS + r"\b|\b" + _PLANTS + r"\b[^?]*\bdeer\b",
     "Deer: only a fence really works. An 8 ft fence, or two 4 to 5 ft fences about 4 ft apart (deer won't jump into "
     "a narrow space), or an electric strand baited with peanut butter on foil so they learn it. Repellent sprays and "
     "soap help a little if you switch them every few weeks."),
    (r"(?![^?]*\b(?:my rabbits?|our rabbits?|pet|hutch|kits?|does?|bucks?)\b)(?:\b(?:rabbits?|bunnies)\b[^?]*\b" + _PLANTS +
     r"\b|\b" + _PLANTS + r"\b[^?]*\b(?:rabbits?|bunnies)\b)",
     "Rabbits: a fence of chicken wire or hardware cloth 2 to 3 ft tall, the bottom 6 in buried or bent outward along "
     "the ground; row cover on young plants until then. They come at dawn and dusk, so that's when to look."),
    (r"(?![^?]*\b(?:day|hunting|eat|cook\w*|recipe)\b)\b(?:groundhogs?|woodchucks?)\b",
     "Groundhogs: a fence 3 to 4 ft tall with the top foot left loose and floppy (they climb), and the bottom buried a "
     "foot or bent out 2 ft; an electric strand 4 to 5 in off the ground outside it stops them. Live-trapping is legal "
     "in some places, not others: check your state's rules."),
)
_ASK = re.compile(r"\b(?:get rid of|stop|control|kill|keep|deal with|prevent|treat|what(?:'s| is) (?:eating|causing)|"
                  r"what causes|why (?:are|is|do|does)|how (?:do|can|should) (?:i|we)|"
                  # a trouble said as it is ("my squash plants are wilting": a garden sweep, 2026-12-10)
                  r"(?:are|is|keep) wilting)\b", re.I)


def _whole(pattern: str) -> str:
    """Pure logic. A row's pattern with its leading "(?!...)" exclusion made to look at the whole question: "^(?!...)"
    then anywhere after, so "why is my aquarium full of snails" is excluded wherever "snails" falls (the review)."""
    if not pattern.startswith("(?!"):
        return pattern
    depth, i = 0, 0
    while i < len(pattern):
        if pattern[i] == "\\":
            i += 2
            continue
        if pattern[i] == "(":
            depth += 1
        elif pattern[i] == ")":
            depth -= 1
            if depth == 0:
                break
        i += 1
    return "^" + pattern[:i + 1] + "[^?]*?(?:" + pattern[i + 1:] + ")"


def trouble(words: str) -> Optional[str]:
    """Pure logic. The garden trouble his words name (`TROUBLES`, each row's exclusion over the whole question:
    `_whole`) when they ask what to do about it or why; None for anything else (another pest, a pet rabbit, an
    aquarium's snails, or a question that isn't about dealing with one; a wilting plant said as it is counts)."""
    said = str(words or "")
    if not _ASK.search(said):
        return None
    for pattern, answer in TROUBLES:
        if re.search(_whole(pattern), said, re.I):
            return answer
    return None


def register_garden_trouble_actions(registry) -> None:
    """Registers garden_trouble (the Knowledge app's, beside the garden's numbers): read only."""
    from core.assistant_actions import AssistantAction

    registry.register(AssistantAction(
        name="garden_trouble", domain="project_plans",
        description="A common garden pest or problem by name (aphids, squash bugs, hornworms, blossom end rot, "
                    "powdery mildew, deer, rabbits...) and the least harmful way to deal with it.",
        parameters={"type": "object", "properties": {"question": {"type": "string", "description": "his words"}},
                    "required": []},
        handler=lambda c, a: trouble(str(a.get("question") or "")) or (
            "Which pest or problem? Tell me what you see (the plant, the damage, any bugs) and I'll say what it is "
            "and the gentlest way to deal with it first."),
        prompt_arg="question", trigger_phrases=("get rid of aphids", "squash bugs", "blossom end rot")))
