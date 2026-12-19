"""
core.home_trouble
===================

The house's trouble that can't wait but isn't a call to the emergency number (brainstorm round 15, 2026-11-25): a
burst or frozen pipe and a flooded basement, answered in fixed words, the first thing first, the same idea as the
emergency floor (core/first_aid_floor.py, which has a fire, a gas leak and carbon monoxide): the first words never
wait on a model that may be slow or wrong. Water and electricity together are the danger, so the power comes first
wherever water may reach it.

How: `reply(words)` (pure) gives the steps for the trouble the words say is happening ("a pipe burst in the
basement", "water's pouring from the ceiling", "my pipes are frozen", "the basement is flooding"), or None for
anything else, a question about the topic ("how do I keep pipes from freezing?") included, which is the library's or
the model's. Written from the American Red Cross's flood safety, FEMA's Ready.gov, and plumbers' and insurers' common
burst-pipe steps. And no water from the well ("the well pump quit"): the water on hand first, then the breaker, the
pressure gauge and switch (never opened live), and when it's a well pro's job; a pump that won't stop, its own (the
leak, the gauge, a waterlogged tank). And a freezer failing (the
meat in it first: the door kept shut, USDA's 48 and 24 hours, then the fans, the coils and the compressor);
a fridge only noisy and still cold starts with the fans (sweep 213); a freezer's noise keeps the meat first.
"""

from __future__ import annotations

import re
from typing import Optional

_POWER = ("If water is near outlets, cords, appliances or the electrical panel, don't walk into it: switch that power "
          "off at the breaker only if you can reach the panel standing somewhere dry; if you can't, stay out and call "
          "the power company.")
TROUBLE = (
    # a water pipe only: a power line is the emergency floor's, a brake or fuel line the shop's (the Fable review)
    ("burst", re.compile(r"\b(?:water )?pipes?\b(?!\s+tobacco).{0,20}\b(?:burst|bursted|broke|broken|split|cracked|"
                         r"leaking badly)\b|\b(?:water|supply|main) (?:line|main)s?\b.{0,20}\b(?:burst|broke|broken|split|"
                         r"cracked)\b|\bburst (?:water )?(?:pipe|main)s?\b|\bwater(?:'s| is)? (?:pouring|spraying|gushing|"
                         r"shooting|everywhere)\b|\bwater(?:'s| is)? (?:coming|leaking|dripping|pouring) (?:through|from|"
                         r"out of) (?:the )?(?:ceiling|wall|light|floor)\b|\b(?:washing machine|washer|dishwasher|water "
                         r"heater|ice maker|fridge|toilet|well|supply) (?:hose|line)s?\b.{0,15}\b(?:burst|broke|split|"
                         r"cracked)\b|\bwater heater\b.{0,15}\b(?:burst|broke|split|leaking everywhere|is leaking|"
                         r"flooding)\b|\btoilet (?:is |'s )?(?:overflowing|flooding|won'?t stop running over)\b|"
                         r"\b(?:sink|tub|bathtub) (?:is |'s )?overflowing\b"),
     "Shut off the water at the main valve first: usually where the water line comes into the house, by the meter or "
     "the water heater (turn it clockwise, or the lever across the pipe); a well's is at the pressure tank, and switch "
     "off the well pump's breaker too. " + _POWER + " Then open a faucet at the lowest point to drain the lines, "
     "move what you can out of the water, take photos for insurance, and call a plumber."),
    ("frozen", re.compile(r"\bfroze (?:the |our |my )?(?:water )?pipes?\b|\b(?:pipes?|(?:water|kitchen|well|bathroom|supply) lines?|faucets?)\b.{0,15}\b(?:are |is )?"
                          r"froze(?:n)?\b(?!\s+(?:yogurt|food|"
                          r"pizza|treat|dinner))|\bno water\b.{0,30}\b(?:froze|frozen|freezing)\b|\bwhat (?:do|should) (?:i|we) do (?:if|when) (?:my |the |our )?(?:pipes?|water lines?) freeze\b|\bfrozen (?:pipes?|"
                          r"water lines?)\b"),
     "Open the faucet the frozen pipe feeds, so water can move as it thaws. Warm the pipe slowly, from the faucet end "
     "back: a hair dryer, a heating pad, towels soaked in hot water, or a space heater kept well away from anything that "
     "burns. Never an open flame or a torch. If it's split or you can't reach it, shut off the main and call a "
     "plumber."),
    ("flooding", re.compile(r"\b(?:basement|cellar|crawl ?space|house|garage|shop)'?s?\s+(?:is |'s )?(?:flooding|flooded|"
                            r"filling (?:up )?with water|under water|underwater|full of water)\b(?!\s+with\s+(?!water))|"
                            r"\b(?:basement|cellar|crawl ?space)\b.{0,40}\bit'?s (?:flooding|filling)\b|\b(?:water|inches of water|a foot of "
                            r"water)\s+in (?:the |my |our )?(?:basement|cellar|crawl ?space)\b|\bsump pump\b.{0,25}"
                            r"\b(?:failed|died|stopped|isn'?t working|not working|quit)\b"),
     _POWER + " Stay out of water that could be touching anything electrical, and out of floodwater outside: it can "
     "carry sewage and hide what's under it. Then find the source: a burst pipe (shut off the main), a sump pump (check "
     "its breaker and float), or water coming in from outside (move what you can up high). Take photos for insurance "
     "before you clean up."),
    # a pump that won't stop, its own: there's water, and a pump running dry or nonstop burns out (a sweep, 2026-12-02:
    # it had been told to fill jugs from the tank as if the water were gone)
    # a well's pump named as one: a bare "the pump" in the basement is a sump pump keeping the water out (the review)
    ("well_running", re.compile(r"(?:\b(?:the|my|our) well(?: pump)?|\bwell pump)\b.{0,20}\b(?:keeps? (?:running|"
                                r"cycling|clicking|kicking on)|won'?t (?:shut off|stop|turn off)|runs? (?:all the time|"
                                r"nonstop|constantly|and runs)|never (?:shuts|turns) off)\b"),
     "A pump that won't stop can burn itself out, so if no one's using water and it runs on, switch off its breaker "
     "(a double breaker marked well or pump) and look. Then, in order: a leak (a running toilet, an outside hose, a "
     "wet spot in the yard over the line); the pressure gauge by the tank (if it never reaches the cut-out, often 50 or "
     "60 psi, the pump is worn or the well is drawing down); a pump that clicks on and off at every glass is a "
     "waterlogged pressure tank (check its pre-charge, power off and drained). The pressure switch's box is live: "
     "never opened with the breaker on. A pump down the well, or a well running dry, is a well pro's job."),
    # no water from the well (the ninth live sweep, 2026-12-01: "the well pump quit" got "do you have a backup plan?")
    # a waterlogged tank still gives water, so it's water_system's fix, not this (a water sweep, 2026-12-14)
    ("well", re.compile(r"^(?!(?!.*\b(?:died|quit|stopped|failed|went out|is out|isn'?t working|not working|won'?t|"
                        r"broke)\b)(?:.*\b(?:backup|back-up|plan|prepare|prep|ready)\b.*\b(?:if|when|in case|ever)\b|"
                        r".*\bin case\b))"
                        r"(?:.*?)(?:\b(?:the|my|our) well(?: pump)?|"
                        r"\bwell pump)\b.{0,20}\b(?:quit|died|dies|stopped|stops working|isn'?t working|not working|won'?t (?:turn on|run|"
                        r"start|kick on|shut off)|keeps? (?:running|cycling|clicking)|failed|is out|went out)\b|\bno water"
                        r"\b(?!.{0,30}\b(?:froze|frozen|freezing)\b).{0,30}\b(?:well|from the well|in the house|at the "
                        r"taps?|faucets?)\b|\bpressure tank\b.{0,20}\b(?:empty|not working)\b"),
     "First, fill what you can from the pressure tank's drain and the water heater for drinking and flushing. Then: "
     "check the well pump's breaker (a double breaker, often marked well or pump) and reset it once; if it trips again, "
     "leave it off and call a well pro, it's a short or a seized pump. Look at the pressure gauge by the tank: if it's "
     "below the pump's cut-in (often 30 or 40 psi) and nothing clicks, a tap on the pressure switch's box can free "
     "stuck contacts, but never open that box with the breaker on: it's live. A pump that runs and runs, or clicks on "
     "and off at every glass, is a waterlogged tank or a leak; one that runs with no water may be a dry well or a broken "
     "pipe. A submersible pump down the well is a well pro's job."),
    # a fridge only noisy, still cold (sweep 213: "the fridge is making a buzzing noise" had opened with how long food
    # keeps in an outage); a freezer's noise stays the meat first (the twentieth sweep: a freezer full of meat may be
    # failing), and one that's warm or stopped is the row after
    ("freezer noise", re.compile(r"^(?![^?]*\b(?:warm|thaw\w*|not (?:cold|cooling|freezing)|stopped|quit|died)\b)[^?]*\b"
                                 r"(?:garage |basement |kitchen )?(?:fridge|refrigerator)"
                                 r"(?: (?:in|out in|down in) the (?:garage|basement|barn|shop|kitchen))? (?:is |'s |keeps? )?"
                                 r"(?:(?:making|started making) (?:a |an )?(?:weird|loud|strange|funny|odd|new|grinding|"
                                 r"rattling|buzzing|clicking|humming)? ?(?:noise|sound)|(?:really |very |so )?(?:loud|"
                                 r"noisy)(?! for)|buzzing|rattling|grinding|clicking|squealing|humming)\b"),
     "A noisy fridge that's still cold: most often a fan. The one inside (behind the back panel in the "
     "freezer) catching on ice, or the condenser fan at the bottom back catching on dust or wearing out. Unplug it, clear "
     "the ice or dust, and listen again. Then check it's level and not touching the wall, and vacuum the condenser "
     "coils. A steady low hum is normal; a loud buzz with clicking on and off every few minutes, and it starts to warm "
     "up, is the compressor's starter, a repair shop's job. Check a thermometer inside: 37 F in the fridge and 0 F in "
     "the freezer are right."),
    # a freezer (or fridge) failing, with the meat in it (the twentieth live sweep: "the freezer is making a weird
    # noise" got "have you checked its contents?"); USDA's food safety in a power outage and appliance makers' checks
    ("freezer", re.compile(r"\b(?:chest |upright |deep |big |garage |basement )?(?:freezer|deep freeze|fridge|"
                           r"refrigerator)(?: (?:in|out in|down in) the (?:garage|basement|barn|shop|kitchen))? (?:is |'s "
                           r"|has |keeps? )?(?:(?:making|started making) (?:a |an )?(?:weird|loud|strange|funny|odd|new|"
                           r"grinding|rattling|buzzing|clicking)? ?(?:noise|sound)|(?:really |very |so )?(?:loud|noisy)(?! "
                           r"for)|buzzing|rattling|grinding|clicking|squealing|not (?:cold|freezing|cooling|working|"
                           r"running)|(?:isn'?t|won'?t) (?:cold|freezing|cooling|working|running|run|start|cool|freeze)|"
                           r"warm(?:ing up)?(?![\w-])|thawing|(?:stopped|quit) (?:working|running|cooling|freezing|"
                           r"keeping things (?:cold|frozen))|(?:stopped|quit|died|went out)(?=\s*[.!?]*\s*$))"),
     "Keep the door shut first: a full freezer holds food safe about 48 hours, a half-full one about 24, a fridge "
     "about 4 (USDA), so don't open it to look. Check a thermometer inside when you do: 0 F is right; food with ice crystals, or at 40 F "
     "or below, can be refrozen. A noise is most often a fan: the one inside (behind the back panel) catching on ice, or "
     "the condenser fan at the bottom back catching on dust or failing; unplug it, clear ice or dust, and listen again. "
     "Then check that it's level and not touching the wall, that the door seal closes on a dollar bill, and vacuum the "
     "condenser coils. If it's warm and the compressor (the black tank at the bottom back) isn't running or clicks on "
     "and off, call a repair shop; move the meat to another freezer or coolers with ice meanwhile."),
)
# a question about the topic, or one about later, is the library's or the model's
_ABOUT = re.compile(r"^\s*(?:how (?:do|can|should) (?:i|you|we) (?:keep|stop|prevent|avoid|protect)|how to (?:keep|"
                    r"prevent|avoid)|how much|what (?:causes|happens|does)|why do|is it (?:normal|bad)|is (?:water|a|"
                    r"it)\b.{0,30}\bcovered|can pipes|remind me|add\b|note\b)\b|\bprevent\b|\bwinteriz|\binsurance\b|"
                    r"\bcost\b|\blast (?:year|week|month|winter)\b|\b(?:my |a )?neighbou?r\b|\bbought\b|\bused to\b|"
                    r"^\s*is (?:my|the|our) (?:freezer|fridge)\b",
                    re.I)
# happening now, whatever the question's opening: "how do I keep it from flooding? it's flooding right now"
_NOW = re.compile(r"\bright now\b|\bit'?s (?:flooding|pouring|spraying)\b|\bhelp\b|!|\b(?:is|are|'s) (?:pouring|"
                  r"spraying|gushing|flooding|overflowing)\b", re.I)


def reply(words: str) -> Optional[str]:
    """Pure logic. The fixed steps for the house's trouble his words say is happening, the first said (a burst pipe
    and a flooded basement together: the pipe's steps, which end with the power), or None (see the module's
    opening).
    A question about the cost, insurance or a neighbor's is the model's, unless it's happening right now."""
    said = " ".join(str(words or "").lower().replace("’", "'").split())
    if not said or (_ABOUT.search(said) and not _NOW.search(said)):
        return None
    return next((steps for _kind, pattern, steps in TROUBLE if pattern.search(said)), None)
