"""
core.making_facts
===================

Making things from the homestead: the usual figures, in code (a producing sweep, 2026-12-02: each went to the
model). `making_rule` answers by what his words ask (`RULES`): a gallon of wine's sugar, a sourdough starter's days,
mushrooms on logs, how many plants to save seed from, a hive's beeswax, a hog's lard. Maple syrup's sap and taps are
core/maple_syrup's, a sheep's wool core/livestock_sums'.

Usual figures, said as such. Read only.
"""

from __future__ import annotations

import re
from typing import Optional

from core.logger import get_logger

log = get_logger(__name__)

# (what his words ask, the answer), checked in order
RULES = (
    (r"\bsugar\b[^?]*\b(?:wine|mead|cider)\b|\b(?:wine|mead|cider)\b[^?]*\bsugar\b|\bhoney\b[^?]*\bmead\b",
     "For a gallon of fruit wine at about 11 to 12% alcohol: about 2 to 2 1/2 lb of sugar with 3 to 5 lb of fruit "
     "(a starting gravity near 1.090 on a hydrometer, which is the real measure: sweeter fruit needs less). Mead: about "
     "3 lb of honey a gallon for a dry one. Dissolve it in, add the yeast, and let it ferment out under an airlock."),
    (r"\bsourdough\b[^?]*\bstarter\b|\bstarter\b[^?]*\bsourdough\b",
     "A sourdough starter takes about 5 to 7 days to be ready, sometimes up to two weeks: equal weights of flour and "
     "water, fed once or twice a day (discard all but a spoonful or so, then feed), at room temperature. It's ready when "
     "it doubles within 4 to 8 hours of a feeding and smells pleasantly sour. Whole wheat or rye flour gets it going "
     "faster."),
    (r"\bmushrooms?\b[^?]*\blogs?\b|\blogs?\b[^?]*\bmushrooms?\b|\bshiitake\b|\boyster mushrooms?\b",
     "Mushrooms on logs (shiitake the easiest): fresh-cut hardwood, oak best, 3 to 6 in across and 3 to 4 ft long, cut "
     "in late winter and inoculated within a few weeks. Drill holes 5/16 in (or the plug's size) about 6 in apart in "
     "rows 2 to 3 in apart, staggered; tap in plug spawn and seal each with wax. Stack them in shade, keep them moist "
     "(soak a dry log a day); they fruit in 6 to 18 months, then for 3 to 5 years. Oyster mushrooms prefer poplar or "
     "willow and come sooner."),
    (r"\b(?:save|saving|saved)\b[^?]*\bseeds?\b|\bseeds?\b[^?]*\b(?:save|saving)\b",
     "How many plants to save seed from: for self-pollinators (tomatoes, beans, peas, lettuce) a few good plants keep "
     "the variety; for crops that cross by wind or insects, more: squash 5 or more and kept apart from other squash of "
     "the same species, and corn 100 plants or more or it weakens. Save from the best plants, never the first or last "
     "fruit alone, and dry seed well before storing it cool and dark."),
    (r"\bbees ?wax\b",
     "A hive gives about 1 to 2 lb of beeswax a year, mostly from the cappings cut off at harvest (about 1 to 2 lb "
     "of wax for every 100 lb of honey) and old comb rendered down. Melt it in water, strain it through cloth, and "
     "let it set into a block."),
    (r"\blard\b|\b(?:render\w*)\b[^?]*\b(?:fat|tallow)\b|\btallow\b",
     "A 250 lb hog gives about 20 to 30 lb of fat to render (more from a lard breed like a Mangalitsa or Berkshire), "
     "about 15 to 25 lb of lard: the leaf fat around the kidneys (2 to 4 lb) makes the finest, for pastry; back fat "
     "the rest. Render it slowly over low heat, strain it, and keep it cool; beef suet renders to tallow the same way."),
)


def making_rule(words: str) -> Optional[str]:
    """Pure logic. The figure his words ask about (`RULES`), or None."""
    said = str(words or "")
    for pattern, answer in RULES:
        if re.search(pattern, said, re.I):
            return answer
    return None


def register_making_fact_actions(registry) -> None:
    """Registers making_rule (the Kitchen's, beside canning and soap): read only."""
    from core.assistant_actions import AssistantAction

    registry.register(AssistantAction(
        name="making_rule", domain="kitchen",
        description="Making things on the homestead: wine's sugar, a sourdough starter, mushrooms on logs, saving seed, "
                    "a hive's beeswax, a hog's lard.",
        parameters={"type": "object", "properties": {"question": {"type": "string", "description": "his words"}},
                    "required": []},
        handler=lambda c, a: making_rule(str(a.get("question") or "")) or (
            "Which one? I know wine's sugar, a sourdough starter, mushrooms on logs, saving seed, beeswax and lard."),
        prompt_arg="question", trigger_phrases=("sourdough starter", "mushrooms on logs", "how much lard")))
