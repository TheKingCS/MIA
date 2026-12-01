"""
core.home_urgent
==================

The home's urgent water troubles, answered in fixed words before the model (docs/future/JARVIS_BRAINSTORM.md: "a
frozen or burst pipe (the main shutoff first) ... flooding in the basement (the breaker), each in fixed words"). They
aren't a 911 call the way a fire or a gas leak is (core/first_aid_floor.py), so they don't open with one; the one
danger that is, water reaching the wiring, is said first, and 911 only when something is sparking.

- **A pipe burst or leaking** (`burst`): the water off first (a sink's or toilet's own valve, else the main: where it
  usually is, and which way), the well
  pump's breaker on a well, never standing in water near the wiring, then drain the lines, save what's on the floor,
  and a plumber.
- **A frozen pipe** (`frozen`): the faucet open, warmth from the faucet end back (a hair dryer, a heating pad, warm
  towels), never a flame; the main off and a plumber when it's cracked or out of reach.
- **The basement flooding** (`basement`): never into the water while it could reach outlets, cords or the panel; the
  power off at the panel only from a dry spot, else the power company (911 if sparking); out on a gas smell; then the
  source, pumping out, photos for insurance, and drying within a day or two against mold.

Written from the American Red Cross's and FEMA's home flooding guidance, and plumbing trade guidance on frozen and
burst pipes (never a torch on a pipe). `respond(prompt)` is the words, or None when the words aren't one of these.
"""

from __future__ import annotations

import re
from typing import Optional

BURST = re.compile(r"\bburst(?:ed)? (?:water )?pipes?\b|\b(?:water |supply |main )?pipes?\b.{0,25}\b(?:burst\w*|broke|"
                   r"broken|split|cracked|is leaking|are leaking|leaking|spraying|gushing|blew)\b|\b(?:water|supply|main)"
                   r" lines?\b.{0,20}\b(?:burst\w*|broke|broken|split|leaking|spraying)\b|\bwater (?:is )?(?:spraying|"
                   r"gushing|pouring) (?:out|from|everywhere)\b")
FROZEN = re.compile(r"\bfrozen (?:water )?pipes?\b|\bpipes?\b.{0,20}\b(?:froze|frozen|freezing up)\b|\bno water\b.{0,30}"
                    r"\b(?:froze|frozen|freez\w*)\b")
BASEMENT = re.compile(r"\b(?:basement|cellar|crawl ?space)\b.{0,25}\b(?:flood\w*|under water|full of water|filling (?:up )?"
                      r"with water|taking on water)\b|\bwater (?:is )?(?:in|coming into|pouring into|rising in) (?:the |my |"
                      r"our )?(?:basement|cellar|crawl ?space)\b|\bflooded (?:basement|cellar|crawl ?space)\b")
# never these: a fishing line, a pipe dream, "flood the market", a pipe for smoking
NOT_THIS = re.compile(r"\bfishing line\b|\bpipe dream\b|\b(?:tobacco|smoking) pipe\b|\bflood (?:the|a) market\b|"
                      r"\bfiled? a claim\b.{0,10}\blast (?:year|month)\b")

_WIRING = ("If water is anywhere near outlets, cords, appliances or the electrical panel, don't touch them or stand "
           "in the water. Turn the power off at the panel only if you can reach it from a dry spot; if you can't, "
           "stay out and call the power company, or 911 if anything is sparking.")

WORDS = {
    "burst": ("Shut the water off now. Under a sink or at a toilet, its own valve right there does it (clockwise); "
              "otherwise the main water valve. It's usually where the water line comes into the house (the "
              "basement, a crawl space, by the water heater) or at the meter; turn it clockwise until it stops. On a "
              "well, also turn off the well pump's breaker. " + _WIRING + " Then open a faucet low in the house to "
              "drain the lines, move what you can off the wet floor, and call a plumber."),
    "frozen": ("Open the faucet it feeds, so water can run as it thaws. Warm the pipe from the faucet end back toward "
               "the frozen part with a hair dryer, a heating pad or towels soaked in warm water; never a torch or any "
               "open flame. If you can't find or reach the frozen spot, or the pipe is cracked, shut off the main water "
               "valve and call a plumber. To keep it from happening again: on the coldest nights let that faucet drip "
               "and open the cabinet doors under the sink."),
    "basement": (_WIRING + " If you smell gas, leave and call from outside. Once the power's off: find where it's "
                 "coming from (a burst pipe: shut off the main water valve; a sump pump that stopped: check its breaker "
                 "and float), pump or wet-vac it out, photograph everything for insurance before you throw anything "
                 "away, and get it dry within a day or two to keep mold out."),
}


def kind_of(prompt: str) -> Optional[str]:
    """Pure logic. Which of the urgent water troubles the words say ("burst", "frozen", "basement"), or None."""
    text = " ".join(str(prompt or "").lower().replace("’", "'").split())
    if NOT_THIS.search(text):
        return None
    if BASEMENT.search(text):
        return "basement"
    if FROZEN.search(text) and not re.search(r"\bburst\w*|\bsplit\b|\bcracked\b", text):
        return "frozen"
    if BURST.search(text):
        return "burst"
    return None


def respond(prompt: str) -> Optional[str]:
    """Pure logic. The fixed words for an urgent water trouble, or None."""
    kind = kind_of(prompt)
    return WORDS[kind] if kind else None
