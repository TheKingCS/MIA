"""
core.land_rules
=================

The land's rules of thumb, in code (a land sweep, 2026-12-02: each went to the model). `land_rule` answers by what
his words ask (`RULES`, each needing its own subject): wood ash on the garden, testing the soil's pH, liming it, winter
cover crops and when they go in, grafting (a tree's spacing and years to fruit are core/orchard's), a swale, a pond's depth and
its fish, a greenhouse's size, and keeping the harvest (potatoes, sweet potatoes, squash, roots, apples: each its own
cure and keeping, ahead of the Gardening course's general lesson, core/lesson_answer).

Usual figures, said as such; a soil test, his county extension office and a tree's own rootstock come first. Read
only.
"""

from __future__ import annotations

import re
from typing import Optional

from core.logger import get_logger

log = get_logger(__name__)

# (what his words ask, the answer), checked in order; each needs its own subject
RULES = (
    # a root cellar's depth (a sweep, 2026-12-02: it went to the model)
    # the cellar's own depth, never a frost line's, a water line's or a well's near it (the review)
    (r"^(?![^?]*\b(?:frost ?line|water ?line|lines?|pipes?|wells?|bury|buried)\b)[^?]*?(?:\b(?:how deep|depth)\b[^?]*\broot "
     r"?cellar\b|\broot ?cellar\b[^?]*\b(?:how deep|depth|underground)\b)",
     "A root cellar wants its floor about 10 ft down, where the ground stays near 50 F all year, or at least below "
     "your frost line with 2 to 3 ft of earth over its roof (a hillside dug into is easiest). It needs 32 to 40 F and "
     "85 to 95% humidity for most roots: a low intake vent and a high exhaust vent to move air, a dirt or gravel floor "
     "for damp, and shelves off the walls. Check for water first: a wet spot or high water table floods it."),
    # wood ash, never a loved one's or a pet's ashes (the review, 2026-12-02)
    (r"^(?![^?]*\b(?:spread\w*|scatter\w*|bury\w*|urn|cremat\w*|remains|dog|cat|mom|dad|mother|father|husband|wife|"
     r"grand\w*)\b)[^?]*?(?:\b(?:wood |fire ?place |stove )ash(?:es)?\b[^?]*\b(?:garden|beds?|soil|plants?|lawn|compost)\b|"
     r"\bash\b[^?]*\b(?:garden|beds?|soil|plants?|lawn|compost)\b)|\b(?:garden|beds?|"
     r"soil)\b[^?]*\b(?:wood |fire ?place |stove )ash(?:es)?\b",
     "Wood ash raises the soil's pH like lime and adds potash: about 5 to 10 lb (a 5 gallon bucket is about 10 to 15) per "
     "1,000 square feet a year at most, and only where a soil test says the pH is below about 6.5. Never on potatoes "
     "(it brings scab) or blueberries, never from treated or painted wood or charcoal briquets, spread thin and worked "
     "in, not in clumps. A little sprinkled through the compost pile is fine."),
    (r"\b(?:test\w*|check\w*|measur\w*|find out)\b[^?]*\b(?:soil'?s? )?ph\b|\bsoil ?tests?\b|\btest (?:my |the |our )?"
     r"(?:garden )?soil\b",
     "The best soil test is your county extension office's: a mailed kit for a small fee gives the pH, the "
     "nutrients and how much lime and fertilizer for what you'll grow. Take a cup of soil from 6 inches down in 10 to "
     "15 spots across the garden, mix it, let it dry. A home pH kit or meter gives a rough number in between; most "
     "vegetables want 6.0 to 7.0. Test every 2 to 3 years, in fall so lime has time to work."),
    (r"\b(?:how much|how many (?:pounds|lbs?|bags))\b[^?]*\blime\b|\blime\b[^?]*\b(?:how much|garden|soil|ph|lawn|"
     r"pasture)\b",
     "Lime by a soil test's numbers, never by guess: raising the pH one point usually takes about 25 to 50 lb of ground "
     "limestone per 1,000 square feet on sandy soil and 50 to 100 on loam or clay (about 1 to 2 tons an acre). Use "
     "dolomitic lime where the test shows low magnesium, calcitic otherwise; spread it in fall, worked in, no more "
     "than about 50 lb per 1,000 square feet at once, and retest in a year. It takes months to work."),
    (r"\bcover ?crops?\b",
     "Winter cover crops: cereal rye (the hardiest, sown up to about a month after your first frost) with hairy vetch "
     "or crimson clover for nitrogen; oats and field peas die over winter for an easy spring, sown 4 to 6 weeks before "
     "the first frost. Sow it as beds come empty in late summer and fall, and cut or crimp it 2 to 3 weeks before "
     "planting in spring (rye before it sets seed). Buckwheat is summer's quick one."),
    (r"\bgraft\w*\b",
     "Grafting a fruit tree, in outline: in late winter cut dormant scions (pencil-thick, last year's growth) from the "
     "variety you want and keep them cold and damp in the fridge; in early spring, as the rootstock's buds swell, make "
     "matching slanted cuts (a whip-and-tongue) on a rootstock or branch of the same thickness, line up the green "
     "cambium layer on at least one side, wrap it tight with grafting tape, and seal the top. Rootstocks and scions of "
     "the same kind take best (apple to apple). Your extension office often teaches it in March."),
    (r"\bswales?\b",
     "A swale is a level ditch dug along the contour with its soil piled on the downhill side as a berm, so rain soaks "
     "in instead of running off. Find the contour with an A-frame or a laser level, dig it level (never sloped), give "
     "it a spillway at the end onto rock or grass, and plant the berm (trees and shrubs). Keep them well away from the "
     "house, the septic and the top of steep or clay slopes, where the held water can slide the hill. Call 811 before "
     "digging."),
    (r"\b(?:how deep|depth)\b[^?]*\bponds?\b|\bponds?\b[^?]*\b(?:how deep|depth|deep (?:enough|should))\b",
     "A pond for fish: 8 to 12 ft deep over at least a quarter of it, so fish have cool water in summer and unfrozen "
     "water under the ice in winter; the edges slope down quickly to about 3 ft so weeds don't take the shallows. A "
     "quarter acre or more holds a steady population. Clay that holds water, or a liner; your county's conservation "
     "district designs them, often for free."),
    (r"\b(?:how many|stock\w*)\b[^?]*\b(?:fish|bass|bluegill|catfish|trout)\b[^?]*\bponds?\b|\bponds?\b[^?]*\bstock\w*\b",
     "Stocking a new pond, per surface acre (the usual extension rates for a warm-water pond): about 500 to 1,000 "
     "bluegill (or bluegill and redear) the first fall and 50 to 100 largemouth bass the next spring, or 100 to 200 "
     "channel catfish alone if you'll feed them; a cold pond takes trout instead. A quarter-acre pond takes a quarter "
     "of that. Let them spawn a year or two before fishing it, and take bass out by the rules your state's fish and "
     "game agency gives."),
    # keeping the harvest (a sweep, 2026-12-02: "the best way to store potatoes" got a lesson on drying herbs)
    (r"\b(?:stor|keep)\w*\b[^?]*\b(?:sweet potato(?:es)?|yams?)\b",
     "Sweet potatoes: cure them first, about 10 days at 80 to 85 F and humid (near a woodstove or furnace, in a box "
     "with a damp towel), then keep them at 55 to 60 F, never in the fridge or below 50 (they go hard and bitter). "
     "They keep 6 to 10 months that way."),
    (r"\b(?:stor|keep)\w*\b[^?]*\b(?:potato(?:es)?|spuds)\b",
     "Potatoes: cure them about two weeks at 50 to 60 F in the dark with good air, so the skins toughen and nicks heal, "
     "then keep them at 40 to 45 F, humid (85 to 95%) and dark, in crates or burlap, never washed. Away from apples "
     "and onions (they sprout them), never in light (it greens them: green is poison, cut it off), and not much "
     "below 40 F (they turn sweet). They keep 4 to 8 months; pick out any soft one as you go."),
    (r"\b(?:stor|keep)\w*\b[^?]*\b(?:winter squash|butternut|acorn squash|pumpkins?|squash)\b",
     "Winter squash and pumpkins: cure them in the sun or a warm room (80 to 85 F) for about 10 days, stems on, then "
     "keep them at 50 to 55 F and dry, not touching, off concrete (acorn squash skips the cure: heat spoils it). "
     "Butternut keeps 6 months or more, acorn 1 to 2. Summer squash just goes in the fridge, about a week."),
    (r"\b(?:stor|keep)\w*\b[^?]*\b(?:carrots|beets|parsnips|turnips|root vegetables)\b",
     "Carrots, beets, parsnips and turnips: cut the tops to an inch, don't wash them, and keep them just above freezing "
     "(32 to 40 F) and very humid (90 to 95%): in damp sand, sawdust or leaves in a bucket in a root cellar or cold "
     "garage, or in the fridge's crisper in bags with holes. Or leave carrots and parsnips in the ground under a foot "
     "of straw and dig them all winter. 4 to 6 months."),
    (r"\b(?:stor|keep)\w*\b[^?]*\bapples\b",
     "Apples: only unbruised ones, kept just above freezing (30 to 35 F) and humid, wrapped in newspaper or in a single "
     "layer, away from potatoes (they give off ethylene, which sprouts them). Late keepers like Fuji, Granny Smith and "
     "Arkansas Black keep 3 to 6 months; check them and use any bruised one first."),
    (r"\b(?:how big|what size|size of)\b[^?]*\bgreenhouses?\b|\bgreenhouses?\b[^?]*\b(?:how big|what size)\b",
     "A first greenhouse: about 10 by 12 to 12 by 20 ft for a family's starts and a few winter beds; buy the size up "
     "from what you think (everyone fills it), since a bigger one holds its heat better. Long side facing south, a door "
     "and vents at both ends, and a path down the middle with beds about 3 ft wide on the sides."),
)


_TREE_SPACING = re.compile(r"\b(?:how far apart|spacing|space)\b[^?]*\b(?:apple|pear|peach|plum|cherry|apricot|fig|fruit|"
                           r"nectarine)\s+trees?\b|\b(?:apple|pear|peach|plum|cherry|apricot|fig|fruit|nectarine)\s+trees?"
                           r"\b[^?]*\b(?:how far apart|spacing|apart)\b", re.I)


def land_rule(context, words: str = "") -> Optional[str]:
    """Pure logic. The rule of thumb his words ask about (`RULES`), or None; a fruit tree's spacing from its own
    kind's row (core/orchard.say_kind, which says its spacing with the rest), or the sizes' rule for "fruit trees"."""
    said = str(words or "")
    if _TREE_SPACING.search(said):
        from core import orchard

        kind = orchard.kind_in(said)
        if kind is not None:
            return orchard.say_kind(said)
        return ("Fruit trees by their size (the rootstock on the tag): standard trees about 20 to 30 ft apart, "
                "semi-dwarf about 12 to 15, dwarf about 6 to 10. Name the fruit (\"how far apart should I plant "
                "peach trees?\") for its own.")
    for pattern, answer in RULES:
        if re.search(pattern, said, re.I):
            return answer
    return None


def register_land_rule_actions(registry) -> None:
    """Registers land_rule (the Knowledge app's, in its project_plans domain): read only, his own words."""
    from core.assistant_actions import AssistantAction

    registry.register(AssistantAction(
        name="land_rule", domain="project_plans",
        description="The land's rules of thumb: wood ash, a soil test, lime, cover crops, fruit trees' spacing and "
                    "years to fruit, grafting, swales, a pond's depth and stocking, a greenhouse's size.",
        parameters={"type": "object", "properties": {"question": {"type": "string", "description": "his words"}},
                    "required": []},
        handler=lambda c, a: land_rule(c, str(a.get("question") or "")) or (
            "Which one? I know wood ash, soil tests, lime, cover crops, fruit tree spacing and years to fruit, "
            "grafting, swales, ponds and greenhouse size."),
        prompt_arg="question", trigger_phrases=("cover crop", "wood ash", "soil ph")))
