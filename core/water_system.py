"""
core.water_system
===================

A well's and a house's water system, the usual figures, in code (a water sweep, 2026-12-02: each went to the
model). `water_rule` answers by what his words ask (`RULES`, each needing its own subject: a pressure tank, the
pressure switch, the house's gallons a minute, a long water line's pipe size, a pump for a well's depth, shocking a
well, testing well water, a hose's flow, weak pressure). A buried line's depth is core/homestead_estimates'.

Usual figures, said as such; a well's own pump curve and the state's extension guide come first. Read only.
"""

from __future__ import annotations

import re
from typing import Optional

from core.logger import get_logger

log = get_logger(__name__)

# (what his words ask, the answer), checked in order
RULES = (
    (r"\bpressure tank\b[^?]*\b(?:size|big|gallons?)\b|\b(?:size|big|gallons?)\b[^?]*\bpressure tank\b",
     "Size a pressure tank so the pump runs at least a minute each time it starts (a short-cycling pump burns out): its "
     "drawdown should be about 1 to 2 times the pump's gallons a minute. A 10 gpm pump wants about 10 to 20 gallons of "
     "drawdown, which at a 40/60 switch is roughly a 40 to 80 gallon tank (drawdown is about a quarter to a third of the "
     "tank's size). Bigger is gentler on the pump."),
    (r"\bpressure switch\b|\bcut[- ]?(?:in|out)\b|\b(?:30/50|40/60|50/70)\b|\bpre-?charge\b|\bair (?:pressure )?in (?:the |my )?"
     r"(?:pressure )?tank\b",
     "Most well pressure switches are set 30/50 or 40/60 (on at the first, off at the second). The tank's air "
     "pre-charge is 2 psi below the cut-in (28 for 30/50, 38 for 40/60), checked at the tank's valve with the power off "
     "and the water drained out. Don't raise the cut-out past what the switch and pump are rated for; above 60 most "
     "systems need a 50/70 switch and a pump that can reach it."),
    (r"\b(?:gpm|gallons? (?:a|per) minute)\b[^?]*\b(?:house|home|household|need)\b|\b(?:house|home|household)\b[^?]*\b(?:gpm|"
     r"gallons? (?:a|per) minute)\b",
     "A house needs about 1 gallon a minute for each fixture that might run at once: 6 to 12 gpm for most, 10 a "
     "comfortable target. A well that makes less can still serve one with a storage tank and a booster pump; watering "
     "a garden or animals on top adds to it."),
    # a water line's, never a drain's, a gas line's, a stove pipe's or a conduit's (anchored over the whole question)
    (r"^(?![^?]*\b(?:drain\w*|sewer|septic|gas|propane|vent\w*|stove ?pipe|chimney|conduit|exhaust|air|culvert|"
     r"downspout)\b)[^?]*?(?:\b(?:size|diameter|big)\b[^?]*\b(?:pipe|water line|line)\b[^?]*\b\d+ ?(?:ft|feet|foot)\b|"
     r"\b\d+ ?(?:ft|feet|foot)\b[^?]*\b(?:pipe|water line|line)\b[^?]*\b(?:size|diameter|big)\b|\bwhat size (?:pipe|water "
     r"line)\b)",
     "For a water line at about 10 gpm: 3/4 in is fine to about 50 to 100 ft, 1 in to about 300 ft, 1 1/4 in past "
     "that; a bigger pipe loses less pressure, and the difference in cost is small next to digging it twice. Run it "
     "below your frost line, in pipe rated for buried potable water (PE or PEX)."),
    (r"^(?![^?]*\b(?:pool|spa|hot tub|sump|bilge|aquarium|pond|fountain)\b)[^?]*?(?:\b(?:size|hp|horsepower|big)\b[^?]*"
     r"\bpump\b[^?]*\bwell\b|\bpump\b[^?]*\b\d+ ?(?:ft|feet|foot)\b[^?]*\bwell\b)",
     "A well pump is sized by the total lift, not the well's depth: the depth down to the water level when it's "
     "pumping, plus the height to the house, plus 2.31 ft for every psi of pressure you want (60 psi is about 139 ft), "
     "plus friction. At about 10 gpm, a rough guide: 1/2 hp to about 100 ft of lift, 3/4 hp to about 200, 1 hp to "
     "about 300; the pump's own curve at your gpm is the real answer, and the well driller's log gives the water level."),
    (r"\bshock\w*\b[^?]*\bwell\b|\bwell\b[^?]*\bshock\w*\b|\bchlorinat\w*\b[^?]*\bwell\b|\bdisinfect\w*\b[^?]*\bwell\b",
     "Shocking a well, in outline: unscented household bleach in the well (roughly 2 quarts of 6% bleach for a 6 in "
     "well with up to about 100 ft of water; your state extension's guide has the table for yours), recirculated with "
     "a hose back down the casing until you smell chlorine, then run each faucet until it smells of it too and let it "
     "sit 12 to 24 hours. Flush it out to the ground, not into the septic or a garden, until the smell is gone, and test "
     "for bacteria a week or two later. Bypass a water softener and filters first."),
    (r"\b(?:test|testing|tested)\b[^?]*\bwell\b|\bwell\b[^?]*\b(?:test|testing|tested)\b",
     "Test a well every year for coliform bacteria and nitrates (in spring, or after the ground thaws), and after a "
     "flood, any repair to the well, or a change in taste, color or smell; every 3 to 5 years for minerals, hardness "
     "and what's common in your area (arsenic, uranium, manganese). Your county health department or extension office "
     "has the kits and a certified lab."),
    (r"\b(?:hose|spigot|faucet)\b[^?]*\b(?:gpm|gallons?|put out|flow|how much water)\b|\b(?:gpm|flow|how much water)\b[^?]*"
     r"\b(?:hose|spigot)\b",
     "A 5/8 in garden hose at house pressure puts out about 9 to 17 gallons a minute, a 1/2 in about 6 to 10, less on a "
     "long hose or a weak well. Yours exactly: time how many seconds it takes to fill a 5 gallon bucket; 300 divided by "
     "those seconds is your gallons a minute."),
    (r"\b(?:water pressure|pressure)\b[^?]*\b(?:low|weak|better|improve|increase|drops?|bad)\b|\b(?:low|weak|bad|better|"
     r"improve|increase)\b[^?]*\bwater pressure\b",
     "Weak water pressure on a well, in the order to check: a clogged sediment filter (change it), clogged faucet "
     "aerators and showerheads, the pressure switch's setting (30/50 can go to 40/60 if the pump can reach it), a "
     "waterlogged pressure tank (it clicks on and off fast: check its pre-charge), then the pipe size and the pump "
     "itself. A sudden drop everywhere can be the pump or a leak in the line."),
)


def water_rule(words: str) -> Optional[str]:
    """Pure logic. The water-system figure his words ask about (`RULES`), or None."""
    said = str(words or "")
    for pattern, answer in RULES:
        if re.search(pattern, said, re.I):
            return answer
    return None


def register_water_system_actions(registry) -> None:
    """Registers water_rule (the Garage's, in its maintenance domain): read only."""
    from core.assistant_actions import AssistantAction

    registry.register(AssistantAction(
        name="water_rule", domain="maintenance",
        description="A well's or a house's water system: pressure tank, pressure switch, the house's gpm, a long "
                    "line's pipe size, a pump for a well's depth, shocking or testing a well, a hose's flow, weak "
                    "pressure.",
        parameters={"type": "object", "properties": {"question": {"type": "string", "description": "his words"}},
                    "required": []},
        handler=lambda c, a: water_rule(str(a.get("question") or "")) or (
            "Which part? I know pressure tanks and switches, the house's gpm, pipe size for a long line, well pumps, "
            "shocking and testing a well, a hose's flow and weak pressure."),
        prompt_arg="question", trigger_phrases=("pressure tank", "pressure switch", "shock my well")))
