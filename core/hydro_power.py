"""
core.hydro_power
==================

Power from a creek with salvaged parts (DEC-0310; Zac, 2026-12-10: "be intelligent about how I could use different
aspects of my environment"): a pipe from higher up the creek to a nozzle on a homemade cup wheel, a centrifugal pump
run backwards, or an old-style water wheel, turning a salvaged generator. Worked out here, never by the model:

- **The water's power** (`watts`): 0.1886 W for each gallon a minute falling each foot (1,000 kg/m³ × 9.81 m/s²),
  times what a homemade machine keeps (`EFFICIENCY`: about 50% for a nozzle on a cup wheel, 40% for a pump run as a
  turbine, 25% for a water wheel).
- **Half the creek stays in it** (`SHARE`): only about half of what's measured is taken, so the creek and what lives
  in it keep their water, and a dry month doesn't stop it.
- **The pipe** (`pipe_for`): the smallest pipe that loses no more than a tenth of the fall to friction
  (core/water_sums.friction_ft, Hazen-Williams); its pressure at the bottom (core/water_sums.FT_PER_PSI) said.
- **The wheel's speed** (`wheel_rpm`): a jet's speed is √(2gH); a cup wheel runs best with its cups at about 0.46 of
  it, so its rpm follows from its size; a water wheel turns 5 to 15 rpm. A generator's cut-in is
  core/wind_sums.cut_in_rpm's.
- **All day** (`kwh_a_day`): unlike the sun or the wind, it runs day and night.

`rig_hydro(words, records)` is the whole answer: the safety stops first (`STOPS`: never run unloaded, the water's
rights and a permit, working in a creek, the pipe's pressure and the jet where there's a pipe, wire near water), what his fall and flow
give (from his words, else his records, `core/improvise.land_records`), the pipe, the machine for that fall, each
generator's verdict at the wheel's speed, and what's still to measure. Read only.
"""

from __future__ import annotations

import math
import re
from typing import Optional

from core import salvage_parts as sp
from core import water_sums as ws
from core import wind_sums as wd

W_PER_GPM_FT = 0.1886
EFFICIENCY = {"cups": 0.50, "pump": 0.40, "wheel": 0.25}
SHARE = 0.5
MAX_LOSS = 0.10  # of the fall, to the pipe's friction
CUP_SPEED = 0.46  # a cup wheel's rim speed over the jet's
CUP_WHEEL_IN = 8.0  # a homemade cup wheel's working diameter
WHEEL_RPM = (5, 15)
PIPES = (1.0, 1.25, 1.5, 2.0, 3.0, 4.0)
PIPE_ID_MORE = {3.0: 3.068, 4.0: 4.026}  # schedule 40, beyond core/water_sums.PIPE_ID

HYDRO = re.compile(r"\b(?:micro[- ]?hydro|hydro ?(?:power|electric\w*|generator|turbine)|water ?wheel|pelton|"
                   r"(?:power|electricity|energy)\b[^?]{0,30}\b(?:from|with|off|out of) (?:my |the |our |a )?"
                   r"(?:creek|stream|brook|river|spring)|(?:creek|stream|brook)\b[^?]{0,30}\b(?:power|electricity|"
                   r"generator|turbine))\b", re.I)
NOT_THESE = re.compile(r"\b(?:how much does[^?]{0,40}\bcost|buy|price|repair|fix|broke|broken|stopped|flood(?:ing|ed)? "
                       r"(?:the|my)|what is|what's a)\b", re.I)

# making one from salvage, never only how much a creek could give (core/power_sums.micro_hydro's rule of thumb)
BUILDING = re.compile(r"\b(?:build|building|built|homemade|home-made|diy|rig|rigging|salvag\w*|junk\w*|scrap|"
                      r"alternator|treadmill|washer|washing machine|smart ?drive|motor|generator|pump run backwards|"
                      r"cup wheel)\b", re.I)

STOPS = (
    "Never let it run with nothing connected: a dump load (a heater element through a charge controller) takes the "
    "power when the battery is full, or the wheel runs away, and the generator's voltage climbs high.",
    "The water isn't only yours: diverting a creek needs your state's water-rights office (and often a permit), a "
    "screen on the intake so fish stay out, and the water put back in the creek below.",
    "Working in a creek: never alone, never in fast or high water, and out before a storm; cold water takes your "
    "strength in minutes.",
    "A pipe with {head:g} ft of fall is at about {psi:.0f} psi at the bottom: pressure-rated pipe, every bend anchored, "
    "and nobody in front of the jet or an open valve.",
    "Wire near water: everything fused at the battery, the generator's housing grounded, and nothing mains-powered "
    "near the water without a GFCI.",
)


def watts(gpm: float, head_ft: float, kind: str = "cups") -> float:
    """Pure logic. What `gpm` falling `head_ft` gives at the generator through this kind of machine (`EFFICIENCY`)."""
    return W_PER_GPM_FT * max(gpm, 0) * max(head_ft, 0) * EFFICIENCY[kind]


def kwh_a_day(watts_made: float) -> float:
    """Pure logic. A day's energy from a steady `watts_made`, day and night."""
    return watts_made * 24 / 1000


def _inside(nominal: float) -> float:
    """Pure logic. A pipe's inside diameter from its nominal size (core/water_sums.PIPE_ID, and 3 and 4 in)."""
    return PIPE_ID_MORE.get(nominal) or ws.inside(nominal)


def pipe_for(gpm: float, length_ft: float, head_ft: float) -> tuple[Optional[float], float]:
    """Pure logic. The smallest pipe (`PIPES`, nominal inches) whose friction at `gpm` over `length_ft` is within a
    tenth of `head_ft` (`MAX_LOSS`), with the feet it loses; (None, the biggest's loss) when none is."""
    loss = 0.0
    for size in PIPES:
        loss = ws.friction_ft(gpm, length_ft, _inside(size))
        if loss <= head_ft * MAX_LOSS:
            return size, loss
    return None, loss


def wheel_rpm(net_head_ft: float, wheel_in: float = CUP_WHEEL_IN) -> float:
    """Pure logic. A cup wheel's best speed: the jet at √(2gH) ft/s (8.02 √H), the cups at `CUP_SPEED` of it, round
    a wheel `wheel_in` across."""
    jet = 8.02 * math.sqrt(max(net_head_ft, 0))
    return CUP_SPEED * jet * 60 / (math.pi * wheel_in / 12)


def _number(said: str, pattern: str) -> Optional[float]:
    """Pure logic. The first number in `said` that `pattern` (with one group) matches, or None."""
    found = re.search(pattern, said)
    return float(found.group(1)) if found else None


def _stops(head: Optional[float]) -> list[str]:
    """Pure logic. The safety stops (`STOPS`) for a fall of `head` feet: the pipe's pressure worked out for it, said
    in general when the fall isn't known, and left out under 10 ft, where a wheel in a channel needs no pipe."""
    said = []
    for stop in STOPS:
        if "{psi" in stop:
            if head is None:
                stop = ("A pipe down a fall is under pressure at the bottom (a psi for every 2.31 ft): "
                        "pressure-rated pipe, every bend anchored, and nobody in front of the jet or an open valve.")
            elif head < 10:
                continue
            else:
                stop = stop.format(head=head, psi=head / ws.FT_PER_PSI)
        said.append(stop)
    return said


def _generator(part: sp.Part, rpm: float, volts: int) -> str:
    """Pure logic. Whether this generator charges a `volts` battery when turned at `rpm`, and the step-up it needs."""
    name = part.name[0].upper() + part.name[1:]
    if part.key == "car_alternator":
        need = 1500
        ratio = need / max(rpm, 1)
        return (f"{name} needs about {need:,} rpm and current from the battery for its field: from a wheel at about "
                f"{rpm:,.0f} rpm that's a {ratio:.1f} to 1 step-up, and its field takes 30 to 50 W of what the water "
                f"gives. It works where there's plenty of fall and flow; otherwise a magnet motor is better.")
    per_rpm = part.extras.get("volts_per_rpm")
    if not per_rpm:
        return ""
    start = wd.cut_in_rpm(per_rpm, volts)
    if rpm >= start * 1.2:
        return f"{name} starts charging a {volts} V battery at about {start:,.0f} rpm: the wheel's {rpm:,.0f} rpm drives it direct."
    return (f"{name} starts charging a {volts} V battery at about {start:,.0f} rpm: from the wheel's {rpm:,.0f} rpm "
            f"it needs a step-up of about {start * 1.3 / max(rpm, 1):.1f} to 1 (a belt and pulleys).")


def rig_hydro(words: str, records: Optional[dict] = None) -> Optional[str]:
    """Pure logic. Power from a creek with the parts he named, or None when his words aren't about building one
    (`HYDRO` and `BUILDING`: a build word or a salvaged generator; how much a creek could give is
    core/power_sums.micro_hydro's) or are about cost, a repair or what one is (`NOT_THESE`): the safety stops first, what his fall and flow give (his words
    first, then `records`: `creek_fall_ft`, `creek_gpm`), the pipe, the machine for that fall, each generator's
    verdict at its speed, and what's still to measure."""
    said = str(words or "")
    if not HYDRO.search(said) or NOT_THESE.search(said) or not BUILDING.search(said):
        return None
    low = " " + said.lower().replace(",", "") + " "
    records = records or {}
    head = _number(low, r"(\d+(?:\.\d+)?)\s*(?:ft|feet|foot)\s*(?:of )?(?:fall|head|drop)") or \
        _number(low, r"(?:drops?|falls?|fall of|head of)\s*(?:about |around )?(\d+(?:\.\d+)?)\s*(?:ft|feet|foot)")
    gpm = _number(low, r"(\d+(?:\.\d+)?)\s*(?:gpm|gallons? (?:a|per) minute)")
    length = _number(low, r"(\d+(?:\.\d+)?)\s*(?:ft|feet|foot)\s*(?:of )?(?:pipe|penstock)") or \
        _number(low, r"(?:pipe|penstock)\s*(?:would be |is |of |about )*(\d+(?:\.\d+)?)\s*(?:ft|feet|foot)")
    volts = int(_number(low, r"\b(12|24|48)\s*-?\s*v(?:olts?)?\b") or records.get("battery_volts") or 12)
    used = []
    if head is None and records.get("creek_fall_ft"):
        head = float(records["creek_fall_ft"])
        used.append(f"your creek's {head:g} ft fall")
    if gpm is None and records.get("creek_gpm"):
        gpm = float(records["creek_gpm"])
        used.append(f"its {gpm:g} gallons a minute")
    out = ["Safety first: " + " ".join(_stops(head))]
    if used:
        out.append("From your records: " + " and ".join(used) + ".")
    if head is None or gpm is None:
        missing = []
        if head is None:
            missing.append("the fall: how many feet lower the creek is where the wheel would sit than where the pipe "
                           "would start (a level and a stick, or a hose full of water and a pressure gauge: each psi "
                           "is 2.31 ft)")
        if gpm is None:
            missing.append("the flow: block the creek into a bucket or a pipe and time a 5-gallon bucket filling, "
                           "in the driest month")
        out.append("Two numbers decide everything: " + "; and ".join(missing) + ".")
        if head is None and gpm is None:
            return " ".join(out)
    if head is not None and gpm is not None:
        take = gpm * SHARE
        length = length or max(head * 4, 50)
        size, loss = pipe_for(take, length, head)
        net = head - loss
        kind = "wheel" if head < 10 else "cups"
        made = watts(take, net if size else head * (1 - MAX_LOSS), kind)
        out.append(f"Taking half the creek ({take:g} of its {gpm:g} gallons a minute) down {head:g} ft gives about "
                   f"{made:,.0f} W, day and night: about {kwh_a_day(made):.1f} kWh a day, "
                   f"{kwh_a_day(made) * 30:.0f} a month (homemade figures).")
        if head < 10:
            pass  # a wheel in a channel: no pipe
        elif size:
            out.append(f"The pipe: about {length:g} ft of {size:g} in pipe loses about {loss:.1f} ft to friction"
                       + ("" if re.search(r"pipe|penstock", low) else " (I've guessed the run at four times the "
                                                                       "fall; tell me yours)") + ".")
        else:
            out.append(f"No pipe up to 4 in carries {take:g} gallons a minute {length:g} ft without losing more "
                       f"than a tenth of the fall: shorten the run or take less water.")
        if kind == "wheel":
            rpm = sum(WHEEL_RPM) / 2
            out.append(f"Under 10 ft of fall, a channel (a flume of boards or a split culvert) brings the water to a "
                       f"water wheel (an overshot wheel if the water can fall onto its top) or a low-head propeller: slow and big, turning about {WHEEL_RPM[0]} to "
                       f"{WHEEL_RPM[1]} rpm, so it needs a big step-up to any generator.")
        else:
            rpm = wheel_rpm(net if size else head * 0.9)
            out.append(f"With {head:g} ft of fall: a nozzle on a cup wheel (a disc with spoon-shaped cups, about "
                       f"{CUP_WHEEL_IN:g} in across) runs best at about {rpm:,.0f} rpm; or a centrifugal pump run "
                       f"backwards (the water in its outlet) as the turbine, about four-fifths as good.")
        for part in [p for p in sp.find(said) if p.kind == "generator" or p.extras.get("volts_per_rpm")]:
            out.append(_generator(part, rpm, volts))
    return " ".join(x for x in out if x)
