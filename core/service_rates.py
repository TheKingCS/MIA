"""
core.service_rates
====================

What a homestead's side jobs usually charge, typical late-2026 US rates, in code (a money sweep, 2026-12-02: "how much
can I charge for mowing a lawn?", "how much do people charge to split firewood?" and "how much should I charge per hour
for handyman work?" went to the model, which can only guess). `RATES` is the table: each job, the words that name it,
its usual rates, and a note; `rate(context, words)` says the one his words name, or None for a job it doesn't have.

Said as typical and as varying by region, never as his; what he charges is his to set from his costs and time
(core/goods_price). The farm goods' prices are core/farm_prices'. Read only.
"""

from __future__ import annotations

import re
from typing import Optional

from core.logger import get_logger

log = get_logger(__name__)

# (words that name the job, its name, ((low, high, the unit), ...), a note), most exact first
RATES = (
    (r"\b(?:split\w*|splitting) (?:fire ?wood|wood|logs|rounds)\b|\bwood ?splitting\b",
     "splitting firewood", ((50, 100, "an hour with your own splitter"), (60, 120, "a cord of the customer's rounds, split")),
     "delivered, seasoned firewood is a sale of its own: ask \"how much does a cord of firewood sell for?\""),
    (r"\b(?:bush|brush)[- ]?hog\w*\b|\bmow\w* (?:a |the )?(?:field|pasture|acres?)\b",
     "brush hogging a field", ((75, 150, "an hour, tractor and operator"), (50, 100, "an acre")),
     "rough, steep or brushy ground at the top; a minimum charge for the trip is usual"),
    # "mowing" alone is a lawn's (a whole-turn sweep, 2026-12-03: "how much do I charge for mowing?" went to the model)
    (r"\b(?:mow\w*|cut\w*) (?:a |the |his |her |their |someone'?s )?(?:lawns?|yards?|grass)\b|\blawn (?:mowing|care)\b|"
     r"\bmowing\s*[?.!]*\s*$",
     "mowing a lawn", ((30, 60, "a visit, a typical lot to a quarter acre"), (50, 100, "a visit, half an acre to an acre")),
     "trimming and blowing off the walks included; weekly customers get the steadier price"),
    (r"\b(?:plow\w*|clear\w*|shovel\w*) (?:a |the |his |her |their |someone'?s )?(?:snow|driveways?)\b|\bsnow "
     r"(?:plowing|removal)\b",
     "plowing a driveway", ((35, 75, "a push, a typical driveway"),), "a season's contract per driveway is common"),
    (r"\b(?:custom |portable )?saw ?mill\w* (?:someone'?s |other people'?s |their )?logs\b|\bcustom (?:saw ?)?milling\b",
     "custom sawmilling", ((0.40, 0.80, "a board foot"), (75, 125, "an hour")),
     "a blade charge for metal found in the log is usual"),
    (r"\btill\w* (?:a |the |his |her |their |someone'?s )?(?:garden|plot|ground)\b|\bgarden tilling\b",
     "tilling a garden", ((50, 100, "a typical garden"), (50, 90, "an hour")), "a trip charge past a few miles"),
    (r"\bhandy ?man\b|\bodd jobs\b|\bhome repairs?\b",
     "handyman work", ((40, 90, "an hour"),),
     "materials billed on top; a licensed electrician or plumber charges more, and wiring and gas work need one"),
    (r"\bwelding(?! (?:rods?|wire|supplies|machine|helmet))\b|\bweld(?:ing)? (?:jobs?|work|repairs?)\b",
     "welding", ((60, 125, "an hour, mobile"),), "a shop minimum of an hour is usual"),
    (r"\bsmall engine\w*\b|\bmower repair\b|\bchainsaw repair\b",
     "small engine repair", ((50, 100, "an hour"),), "plus parts; a flat tune-up price draws customers"),
    (r"\bhaul\w* (?:off|away|junk|trash|brush|scrap|stuff to the dump)\b|\bdump runs?\b|\bjunk removal\b",
     "hauling and dump runs", ((75, 150, "a pickup load"),), "plus the dump's own fee"),
    (r"\b(?:build\w*|put\w* up|install\w*|stretch\w*) (?:a |the |some )?(?:wire |barbed wire |woven wire |field )?fenc\w*\b|"
     r"\bfenc(?:e|ing) (?:building|installation|work|jobs?)\b",
     "fence building", ((3, 8, "a foot of wire fence, labor only"),), "posts, wire and gates billed on top"),
)

# a part, a permit or a thing to buy, never a job's rate (the review, 2026-12-02: fence posts, welding rod, hay)
_NOT_A_JOB = re.compile(r"\b(?:permits?|posts?|rods?|supplies|hay|gravel|a car|a truck|cattle|livestock)\b", re.I)
# a rate asked: "how much (should I|can I|do people) charge", "what's the going rate"
_ASKED = re.compile(r"\b(?:charge\w*|going rate|rate for|per hour|an hour for|pay (?:someone|somebody|a guy))\b", re.I)


def rate(context, words: str = "") -> Optional[str]:
    """For "how much can I charge for mowing a lawn?": the job his words name, its usual rates (`RATES`), or None
    when no rate is asked, the words ask about a part or a permit (`_NOT_A_JOB`), or the job isn't in the table; said
    as US figures where his country isn't the US (the review, 2026-12-02)."""
    from core.region import country_of, money

    said = str(words or "")
    try:
        where = "typical US figures" if country_of(context) != "US" else "typical figures that vary by region"
    except Exception:  # noqa: BLE001  no settings: the default region's
        where = "typical figures that vary by region"
    if not _ASKED.search(said) or _NOT_A_JOB.search(said):
        return None
    for pattern, name, rates, note in RATES:
        if re.search(pattern, said, re.I):
            def m(v):
                """A rate as money: whole dollars, or cents under ten."""
                return money(v, ",.2f") if v < 10 and v != int(v) else money(v, ",.0f")
            ranges = "; ".join(f"{m(low)} to {m(high)} {unit}" for low, high, unit in rates)
            return (f"For {name}, people usually charge about {ranges}: {where}; {note}. "
                    "Price from your own costs and time, and check what others near you ask.")
    return None


def register_service_rate_actions(registry) -> None:
    """Registers service_rate (the Business app's): read only, his own words."""
    from core.assistant_actions import AssistantAction

    registry.register(AssistantAction(
        name="service_rate", domain="business",
        description="What a side job usually charges: splitting firewood, brush hogging, mowing, plowing, custom "
                    "sawmilling, tilling, handyman work, welding, small engine repair, hauling, fencing.",
        parameters={"type": "object", "properties": {"question": {"type": "string", "description": "his words"}},
                    "required": []},
        handler=lambda c, a: rate(c, str(a.get("question") or "")) or (
            "Which job? I know mowing, splitting firewood, brush hogging, plowing, custom sawmilling, tilling, "
            "handyman work, welding, small engine repair, hauling and fencing."),
        prompt_arg="question", trigger_phrases=("charge for mowing", "charge per hour", "going rate for")))
