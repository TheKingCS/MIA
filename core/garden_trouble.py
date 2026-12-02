"""
core.garden_trouble
=====================

The garden's common pests and problems, each named and answered the least harmful way first, as the Gardening course
teaches it (core/gardening_path's "Pests and disease" lesson: know the pest, pick, block and encourage the insects
that eat it, and only then the least-toxic treatment that names it, used as its label says). A garden sweep, 2026-12-02:
"how do I get rid of aphids?", "why are my tomato leaves turning yellow?", "what causes blossom end rot?" and the like
went to the model.

`trouble(words)` finds the one his words name (`TROUBLES`, checked in order, the most exact first), or None so the
model or the course answers anything else. Usual extension guidance, said as such. Read only.
"""

from __future__ import annotations

import re
from typing import Optional

from core.logger import get_logger

log = get_logger(__name__)

# (what his words name, the answer), checked in order
TROUBLES = (
    (r"\bblossom[- ]end rot\b|\bblack (?:bottoms?|ends?)\b[^?]*\btomato|\btomato\w*\b[^?]*\bblack (?:bottoms?|ends?)\b",
     "Blossom end rot (a dark, sunken patch on the bottom of tomatoes, peppers or squash) is the fruit not getting "
     "enough calcium as it grows, nearly always from uneven watering rather than soil short of it: water deeply and "
     "evenly (an inch a week, more in heat), mulch to hold it, and go easy on nitrogen. The first fruits get it most and "
     "later ones usually don't. Get a soil test before adding lime or calcium."),
    (r"\b(?:split\w*|crack\w*)\b[^?]*\btomato|\btomato\w*\b[^?]*\b(?:split\w*|crack\w*)\b",
     "Tomatoes split when a lot of water comes after a dry spell: the inside swells faster than the skin. Water "
     "evenly, mulch to keep the soil moist, and pick ones that are starting to blush before a heavy rain to ripen "
     "indoors. Split fruit is fine to eat if you get to it before it molds."),
    (r"\b(?:yellow\w*)\b[^?]*\b(?:tomato|tomatoes)\b|\b(?:tomato|tomatoes)\b[^?]*\byellow\w*\b",
     "Yellowing tomato leaves, by where it starts: the lowest leaves yellowing with brown spots or rings is usually "
     "early blight or septoria leaf spot, so pull those leaves, mulch so soil doesn't splash up, water at the base in "
     "the morning and give them room. The whole plant pale is hungry for nitrogen. Yellow and wilting in wet ground is "
     "too much water. A few old bottom leaves going yellow late in the season is just age."),
    (r"\bwhat(?:'s| is) eating (?:my |the )?(?:tomato\w*|tomato leaves)\b|\b(?:horn ?worms?)\b",
     "Big bites gone from tomato leaves overnight, with dark droppings below, is usually tomato hornworms: big green "
     "caterpillars, hard to see. Look at dusk or with a UV flashlight and pick them off. Leave any carrying white "
     "cocoons: those are parasitic wasps that will take care of the rest. Bt (Bacillus thuringiensis) works on young "
     "ones if there are many."),
    (r"\baphids?\b",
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
    (r"\b(?:cabbage ?worms?|cabbage loopers?|white butterfl\w*)\b",
     "Cabbage worms (green caterpillars from the little white butterflies): row cover from planting keeps the "
     "butterflies off; otherwise pick them off and look for their tiny yellow eggs under the leaves. Bt kills them and "
     "nothing else."),
    (r"\bflea beetles?\b|\btiny holes\b[^?]*\bleaves\b",
     "Flea beetles (tiny holes, like shot, in eggplant, radish and brassica leaves): row cover right at planting, "
     "sealed at the edges, until the plants are big enough to shrug it off. A sticky trap or two shows how many."),
    (r"\b(?:slugs?|snails?)\b",
     "Slugs: lay boards or overturned melon rinds and scrape off what hides under them each morning, set shallow beer "
     "traps sunk to the rim, and water in the morning, not the evening. Iron phosphate bait is safe around pets and "
     "wildlife; keep mulch back from seedlings."),
    (r"\bpowdery mildew\b|\bwhite (?:powder|stuff|film)\b[^?]*\bleaves\b",
     "Powdery mildew (white powder on squash, cucumber and other leaves): give plants room for air, water at the base, "
     "pick off the worst leaves, and grow resistant varieties next time. As a preventive, a spray of 1 part milk to 9 "
     "parts water, or 1 tablespoon of baking soda with a few drops of soap in a gallon, weekly; sulfur works too, but "
     "never above about 85 F or near an oil spray."),
    (r"\bdeer\b[^?]*\b(?:out|garden|eating|eat|ate|plants?|crops?|beds?|fence|away|lettuce|beans|vegetables|veggies)\b|\b(?:garden|plants)\b[^?]*\bdeer\b",
     "Deer: only a fence really works. An 8 ft fence, or two 4 to 5 ft fences about 4 ft apart (deer won't jump into "
     "a narrow space), or an electric strand baited with peanut butter on foil so they learn it. Repellent sprays and "
     "soap help a little if you switch them every few weeks."),
    (r"\b(?:rabbits?|bunnies)\b[^?]*\b(?:out|garden|eating|eat|ate|plants?|crops?|beds?|fence|away|lettuce|beans|vegetables|veggies)\b|\b(?:garden|plants)\b[^?]*\b(?:rabbits?|bunnies)\b",
     "Rabbits: a fence of chicken wire or hardware cloth 2 to 3 ft tall, the bottom 6 in buried or bent outward along "
     "the ground; row cover on young plants until then. They come at dawn and dusk, so that's when to look."),
    (r"\b(?:groundhogs?|woodchucks?)\b(?![^?]*\b(?:day|hunting|eat|recipe)\b)",
     "Groundhogs: a fence 3 to 4 ft tall with the top foot left loose and floppy (they climb), and the bottom buried a "
     "foot or bent out 2 ft; an electric strand 4 to 5 in off the ground outside it stops them. Live-trapping is legal "
     "in some places, not others: check your state's rules."),
)
_ASK = re.compile(r"\b(?:get rid of|stop|control|kill|keep|deal with|prevent|treat|what(?:'s| is) (?:eating|causing)|"
                  r"what causes|why (?:are|is|do|does)|how (?:do|can|should) (?:i|we))\b", re.I)


def trouble(words: str) -> Optional[str]:
    """Pure logic. The garden trouble his words name (`TROUBLES`) when they ask what to do about it or why; None for
    anything else (another pest, or a question that isn't about dealing with one)."""
    said = str(words or "")
    if not _ASK.search(said):
        return None
    for pattern, answer in TROUBLES:
        if re.search(pattern, said, re.I):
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
