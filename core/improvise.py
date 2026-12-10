"""
core.improvise
================

Matching the salvaged parts he has to the job, with the physics in code (DEC-0310, docs/SALVAGE_BUILDS_PLAN.md S1,
the water side). "I could take the water pump out of an old truck for my 30 ft well" gives, for each pump he names,
whether it works, works only if something is done, or won't, with the reason in numbers (core/water_sums.py), what
it still needs, and what works instead at that depth; the safety stops that apply come first, every time.

- `water_job(words)`: what his words say of the job: the source (a well, pond, creek, spring, cistern, rain), the
  feet down to the water, the climb, the distance, a creek's fall, the gallons a minute, the elevation, and whether
  it's for drinking. None of these are guessed: what isn't said is asked for or given as a range.
- `safety(parts, job)`: the stops that apply (`STOPS`), in code, said before the how.
- `rig_water(words)`: the whole answer, or None when the words aren't a water job with parts or a source.
- `part_said(words)`: one salvaged part's card (core/salvage_parts.card) for "what can I do with ...?".
- `register_improvise_actions(registry)`: the tools `rig_water` and `salvage_part` (the Power app's): read only.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Optional

from core import salvage_parts as sp
from core import water_sums as ws
from core.logger import get_logger

log = get_logger(__name__)

SOURCES = (("well", r"\bwells?\b"), ("pond", r"\b(?:pond|lake|dam)\b"), ("creek", r"\b(?:creek|stream|brook|river|"
           r"burn|branch)\b"), ("spring", r"\bspring\b(?! (?:clean|cleaning|planting|garden))"),
           ("cistern", r"\b(?:cistern|tank|tote|barrel)\b"), ("rain", r"\brain(?:water| barrel| catchment)?\b"))
_FEET = r"(\d+(?:\.\d+)?)\s*(?:ft|feet|foot|')"
DRINKING = r"\b(?:drink\w*|potable|cook\w*|for (?:the|my|our) house|household|kitchen|tap water)\b"
# rigging words: he means to use or rig up what he has, never how much his pump uses or why it stopped
RIGGING = (r"\b(?:can|could|would|will|should) (?:i|we|it|that|this)\b|\b(?:i|we) (?:have|got|'ve got)\b|\b(?:i'?ve|"
           r"we'?ve) got\b|\b(?:use|using|rig|set up|hook up|take|took|"
           r"pull|lift|get water|pump water|run (?:it|a|the)|work for|enough)\b|\bram pumps?\b")
NOT_RIGGING = (r"\bhow much (?:power|electricity|energy|does it cost)\b|\b(?:stopped|broke|broken|leak\w*|won'?t "
               r"(?:start|turn on|run)|isn'?t working|not working|keeps (?:running|cycling)|cost to run|watts does|"
               r"amps does|replace|repair|fix)\b")
DRIVE_PULLEY_IN = {"bicycle": 26.0, "small_engine": 3.0, "washer_motor": 2.5, "treadmill_motor": 2.0}
PUMP_PULLEY_IN = 6.0  # a truck coolant pump's own pulley, about


@dataclass
class Job:
    """What his words said of a water job; None where they said nothing."""

    source: Optional[str] = None
    depth_ft: Optional[float] = None
    climb_ft: Optional[float] = None
    distance_ft: Optional[float] = None
    fall_ft: Optional[float] = None
    gpm: Optional[float] = None
    elevation_ft: Optional[float] = None
    drinking: bool = False

    def said(self) -> bool:
        """Whether the words said anything of a water job at all."""
        return any(v is not None for v in (self.source, self.depth_ft, self.climb_ft, self.fall_ft, self.gpm))


def water_job(words: str) -> Job:
    """Pure logic. The water job his words describe: each number in feet is read by the words around it (down,
    deep or a well's depth; up, uphill or higher; away, long or to the house; a fall or drop; above sea level)."""
    said = " " + str(words or "").lower().replace(",", "") + " "
    job = Job()
    for name, pattern in SOURCES:
        if re.search(pattern, said):
            job.source = name
            break
    water_level = False
    for match in re.finditer(_FEET, said):
        feet = float(match.group(1))
        prev = said[max(0, match.start() - 25):match.start()]
        first = said[match.end():match.end() + 18]
        near = prev + " | " + first
        if re.match(r"\s*(?:of )?(?:elevation|above sea level|altitude|up in the mountains)\b", first) or \
                re.search(r"\b(?:elevation|altitude)(?: of| is| at)?\s*(?:about |around )?$", prev):
            job.elevation_ft = feet
        elif re.search(r"\bwater(?: level)?(?: is| sits| stands| comes up)?(?: at| about| around)?\s*$", prev):
            job.depth_ft, water_level = feet, True  # the water's own level wins over the well's depth
        elif re.match(r"\s*(?:of )?(?:falls?|drops?|fall|drop|head)\b", first) or \
                re.search(r"\b(?:falls?|drops?|fall of|drop of|head of)\s*(?:about |around |maybe )?$", prev):
            job.fall_ft = feet
        elif re.match(r"\s*(?:up|uphill|up hill|higher|above|of climb|of rise)\b", first) or \
                re.search(r"\b(?:uphill|climb of|rise of|up|higher by)\s*(?:about |around |maybe )?$", prev):
            job.climb_ft = feet
        elif re.match(r"\s*(?:away|long|of pipe|of hose|to the|from the|distance)\b", first) or \
                re.search(r"\b(?:distance of|away)\s*$", prev):
            job.distance_ft = feet
        elif re.match(r"\s*(?:deep|down|below|well)\b", first) or \
                re.search(r"\b(?:deep|depth of|down|water (?:is|level is|sits|stands)(?: at)?)\s*(?:about |around "
                          r"|maybe )?$", prev) or job.source == "well" and job.depth_ft is None:
            if not water_level:
                job.depth_ft = feet
    flow = re.search(r"(\d+(?:\.\d+)?)\s*(?:gpm|gallons? (?:a|per) minute)", said)
    if flow:
        job.gpm = float(flow.group(1))
    job.drinking = bool(re.search(DRINKING, said))
    return job


# the safety stops: (why it applies, what to say); each checked in code, never left to the model
STOPS = (
    ("mains", "Electricity and water: anything mains-powered near water goes through a GFCI outlet or breaker, and "
              "it's unplugged before you touch it, the pipe or the water."),
    ("submersible", "A pump in a well is lowered on a rope tied to it, never by its wire, and the wire is rated to be "
                    "under water."),
    ("belt", "Belts and pulleys: a guard over them before it runs, and no loose sleeves, hair or gloves near it; stop "
             "it before reaching in."),
    ("engine", "An engine runs only in the open air: never in a shed, a pit, a well house or near a window (carbon "
               "monoxide kills without a smell)."),
    ("battery", "A battery gets a fuse within a foot of its positive post; no sparks near it while it charges."),
    ("drinking", "Drinking water only through parts that never held fuel, antifreeze, chemicals or washer fluid, and "
                 "tested or treated before anyone drinks it (boil it a full minute, or 8 drops of plain unscented "
                 "6% bleach a gallon and wait 30 minutes)."),
    ("well", "Never climb down into a well or a pit: the air at the bottom can lack oxygen or hold gas and kill in "
             "seconds, and anyone going after you too. Work from the top, and keep the well capped so nothing falls "
             "in and surface water stays out."),
)


def safety(parts: list[sp.Part], job: Job) -> list[str]:
    """Pure logic. The safety stops (`STOPS`) these parts and this job call for, in their order."""
    mains = any(p.volts and "AC" in p.volts or p.key == "treadmill_motor" for p in parts)
    applies = {
        "mains": mains,
        "submersible": any(p.submersible for p in parts) and job.source == "well",
        "belt": any(p.key == "coolant_pump" or p.kind == "drive" and p.key != "car_battery" for p in parts),
        "engine": any(p.key == "small_engine" for p in parts),
        "battery": any(p.key == "car_battery" or (p.volts or "").startswith("12 V") for p in parts),
        "drinking": job.drinking,
        "well": job.source == "well",
    }
    return [text for key, text in STOPS if applies[key]]


def _options(depth: float, job: Job) -> str:
    """Pure logic. What lifts water from `depth` feet when a surface pump can't: by hand and by power, with the
    gallons a minute a person keeps up."""
    hand = ws.by_hand_gpm(depth + (job.climb_ft or 0))
    return (f"From {depth:g} ft down, the pump (or its cylinder) has to be down near the water: a submersible pump "
            f"hung in the water; a deep-well hand pump, its cylinder below the water and a rod up to the handle "
            f"(about {hand:.1f} gallons a minute by hand at that depth); a rope-and-washer pump you can make from "
            f"PVC pipe, rope and a bicycle wheel; or a well bucket (a narrow tube with a flap valve at the bottom) "
            f"on a rope. In a wide dug well a surface pump can be lowered on a frame to within its lift of the water, "
            f"worked from the top.")


def operating_point(part: sp.Part, static_ft: float, length_ft: float, pipe_in: float) -> tuple[float, float]:
    """Pure logic. (gallons a minute, feet of head) where this pump and this pipe balance: a centrifugal pump's
    flow falls in a straight line from its usual flow to none at its shut-off head, a diaphragm pump's barely
    falls, and the pipe's head is the static lift plus its friction at that flow."""
    top, shut = part.gpm or 0.0, part.head_ft or 0.0
    if not top or not shut:
        return top, static_ft
    diaphragm = part.key == "rv_pump"
    low, high = 0.0, top
    for _ in range(40):  # bisect on the flow where the pump's head meets the pipe's
        mid = (low + high) / 2
        pump = shut * (1 - mid / top) if not diaphragm else shut * (1 - 0.3 * mid / top)
        pipe = static_ft + ws.friction_ft(mid, length_ft, pipe_in)
        if pump > pipe:
            low = mid
        else:
            high = mid
    flow = (low + high) / 2
    return flow, static_ft + ws.friction_ft(flow, length_ft, pipe_in)


def _pump_verdict(part: sp.Part, job: Job, drives: list[sp.Part]) -> str:
    """Pure logic. Whether this pump does this job, why in numbers, what it still needs, and what drive (with the
    pulley it takes) turns it."""
    out = []
    depth = job.depth_ft
    reach = ws.suction_limit(job.elevation_ft or 0)
    name = part.name
    if part.extras.get("say_what"):
        out.append(f"Know first: {part.name} is {part.what}.")
    if part.extras.get("not_water"):
        out.append(f"Don't use it for {sp._list(part.never_for)}.")
        return " ".join(out)
    if depth is not None and not part.submersible and depth > min(part.suction_ft or 0, reach):
        lift = min(part.suction_ft or 0, reach)
        out.append(f"{name[0].upper()}{name[1:]} won't lift water from {depth:g} ft down: from the surface it pulls "
                   f"about {lift:g} ft at most" + ("" if part.suction_ft else " (it can't pull at all; it has to sit "
                                                     "in the water)")
                   + f", and no surface pump pulls more than about {reach:g} ft at your elevation (air pressure "
                     "only holds up so much water).")
        return " ".join(out)
    if not part.volts and not part.watts:  # worked by hand: the lift is all it does
        if depth is None:
            out.append(f"{name[0].upper()}{name[1:]} works if the water is within about "
                       f"{min(part.suction_ft or 0, reach):g} ft of it.")
        else:
            out.append(f"{name[0].upper()}{name[1:]} can do it: about {ws.by_hand_gpm(depth):.1f} gallons a minute "
                       f"by hand from {depth:g} ft.")
        left = tuple(part.needs)
        if left:
            out.append("Still to do: " + sp._list(left) + ".")
        return " ".join(out)
    if depth is None and job.source == "well" and not part.submersible:
        out.append(f"{name[0].upper()}{name[1:]} works only if the water is within about "
                   f"{min(part.suction_ft or 0, reach):g} ft of where it sits.")
        return " ".join(out)
    if depth is None and not job.climb_ft and not job.distance_ft:  # nothing to work the numbers from yet
        where = ("hung in the water" if part.submersible else
                 f"within about {min(part.suction_ft or 0, reach):g} ft above the water")
        out.append(f"{name[0].upper()}{name[1:]} can do it set {where}; it pushes water up to about "
                   f"{part.head_ft or 0:g} ft (the climb plus the pipe's friction) at up to about {part.gpm or 0:g} "
                   "gallons a minute.")
        if part.rpm and part.key == "coolant_pump" and not drives:
            out.append("It needs something to turn it at about 1,500 to 3,000 rpm: a small engine or an electric "
                       "motor through a belt (a bicycle manages only a trickle).")
        left = [need for need in part.needs if not need.startswith(("a belt drive", "12 V", "mains power"))]
        if left:
            out.append("Still to do: " + sp._list(tuple(left)) + ".")
        return " ".join(out)
    static = (depth or 0) + (job.climb_ft or 0) + (20 * ws.FT_PER_PSI if job.drinking else 0)
    pipe = 0.75 if (part.gpm or 0) < 15 else 1.25  # nominal; friction is worked on its inside diameter
    if part.head_ft and static >= part.head_ft:
        out.append(f"{name[0].upper()}{name[1:]} can't push it that far: the lift and climb"
                   + (" and 20 psi at the tap" if job.drinking else "") + f" come to about {static:.0f} ft and it "
                   f"stops at about {part.head_ft:g} ft.")
        return " ".join(out)
    flow, head = operating_point(part, static, job.distance_ft or 0, ws.inside(pipe))
    if flow < (part.gpm or 0) * 0.1:
        out.append(f"{name[0].upper()}{name[1:]} would barely move it: about {flow:.1f} gallons a minute against "
                   f"about {head:.0f} ft of head (the lift, the climb and {job.distance_ft or 0:g} ft of "
                   f"{pipe:g} in pipe). A bigger pipe, a shorter run or a stronger pump.")
        return " ".join(out)
    water, takes = ws.water_watts(flow, head)
    how = ("hung in the water" if part.submersible else "at the surface") if job.source == "well" else ""
    out.append(f"{name[0].upper()}{name[1:]} can do it{(' ' + how) if how else ''}: about {flow:.0f} gallons a "
               f"minute against about {head:.0f} ft of head, taking roughly {takes:,.0f} W to turn it (usual figures "
               f"for a salvaged pump).")
    if part.rpm and part.key == "coolant_pump":
        want = sum(part.rpm) / 2
        turned = []
        for drive in drives:
            if drive.kind != "drive" or not drive.rpm:
                continue
            spin = sum(drive.rpm) / 2
            size = DRIVE_PULLEY_IN.get(drive.key)
            give = drive.watts or 0
            if size:
                pump_rpm = ws.pulley_rpm(spin, size, PUMP_PULLEY_IN)
                pulley = ws.driver_pulley_for(spin, want, PUMP_PULLEY_IN)
                line = (f"{drive.name} at about {spin:,.0f} rpm turns its {PUMP_PULLEY_IN:g} in pulley at about "
                        f"{pump_rpm:,.0f} rpm" + (f" (a {pulley:.1f} in pulley on {drive.name} gives {want:,.0f})"
                                                  if abs(pump_rpm - want) > want * 0.3 else ""))
                if give and give < takes:
                    line += (f", but it gives only about {give:,.0f} W, so about "
                             f"{ws.gpm_for_watts(give, head):.1f} gallons a minute")
                turned.append(line)
        if turned:
            out.append("Turning it: " + "; ".join(turned) + ".")
        else:
            out.append("It needs something to turn it at about 1,500 to 3,000 rpm: a small engine or an electric "
                       "motor through a belt (a bicycle manages only a trickle).")
    left = [need for need in part.needs if not need.startswith(("a belt drive", "12 V", "mains power"))]
    if left:
        out.append("Still to do: " + sp._list(tuple(left)) + ".")
    if job.drinking and not part.potable:
        out.append(f"For drinking water: {sp._list(part.prep) if part.prep else 'not this one'}.")
    return " ".join(out)


def rig_water(words: str) -> Optional[str]:
    """Pure logic. The whole answer to a water job with the parts he named, or None when his words name neither a
    pump nor a water job, or aren't about using or rigging one (`RIGGING`, never what his pump uses or why it
    stopped: `NOT_RIGGING`): the safety stops first, then each pump's verdict, what works at that depth when nothing
    named does, a ram pump when a fall is given, and what's still unknown."""
    if not re.search(RIGGING, str(words or ""), re.I) or re.search(NOT_RIGGING, str(words or ""), re.I):
        return None
    parts = sp.find(words)
    job = water_job(words)
    pumps = [p for p in parts if p.kind == "pump"]
    drives = [p for p in parts if p.kind == "drive"]
    if not pumps and not job.said():
        return None
    out = []
    stops = safety(parts, job)
    if stops:
        out.append("Safety first: " + " ".join(stops))
    if job.source == "well" and job.depth_ft is None:
        out.append("How far down is the water (its level when it's resting, not the well's bottom)? That decides "
                   "almost everything.")
    working = False
    for pump in pumps:
        verdict = _pump_verdict(pump, job, drives)
        out.append(verdict)
        working = working or " can do it" in verdict
    if job.depth_ft is not None and job.depth_ft > ws.suction_limit(job.elevation_ft or 0) and not working:
        out.append(_options(job.depth_ft, job))
    elif job.depth_ft is not None and pumps and not working:
        reach = [p.name for p in sp.PARTS if p.kind == "pump" and not p.submersible and p.key != "fuel_pump"
                 and (p.suction_ft or 0) >= job.depth_ft]
        out.append(f"At {job.depth_ft:g} ft a surface pump that pulls further would: " + sp._list(tuple(reach))
                   + ". Or set this pump lower, within its lift of the water (on a frame in a wide dug well or a "
                   "pit beside it, worked from the top), or hang a submersible in the water.")
    elif not pumps and job.depth_ft is not None:
        out.append(f"From {job.depth_ft:g} ft down a pump at the surface can lift it: a hand pitcher pump, a primed "
                   "centrifugal pump (a truck's water pump with a drive), or a 12 V RV pump if it's within about "
                   "8 ft.")
    if job.fall_ft and job.source in ("creek", "spring", "pond"):
        supply = job.gpm or 10
        up = (job.climb_ft or job.fall_ft * 5)
        sent = ws.ram_pump(supply, job.fall_ft, up)
        out.append(f"A ram pump needs no power at all: with {supply:g} gallons a minute falling {job.fall_ft:g} ft "
                   f"into it, it sends about {sent:.1f} gallons a minute up {up:g} ft (about {sent * 1440:,.0f} a "
                   "day), the rest running back to the creek. It's built from pipe fittings, two check valves and an "
                   "air chamber.")
    if not pumps and job.source == "rain":
        out.append("Rain: each inch on 1,000 sq ft of roof gives about "
                   f"{ws.roof_gallons(1000, 1):,.0f} gallons (a little lost to splash and the first flush).")
    if job.distance_ft is None and job.climb_ft is None and pumps:
        out.append("How far is it to where you'll use it, and how much higher? That's what the pump pushes against.")
    return " ".join(out) or None


def part_said(words: str) -> Optional[str]:
    """Pure logic. The cards of the salvaged parts his words name (core/salvage_parts.card), or None."""
    parts = sp.find(words)
    return " ".join(sp.card(p) for p in parts[:3]) if parts else None


def register_improvise_actions(registry) -> None:
    """Registers rig_water and salvage_part (the Power app's, power domain): read only."""
    from core.assistant_actions import AssistantAction

    words = {"type": "object", "properties": {"question": {"type": "string", "description": "his words"}},
             "required": []}
    registry.register(AssistantAction(
        name="rig_water", domain="power",
        description="Rigging water from salvaged parts: whether a pump he has (a truck's water pump, an RV pump, a "
                    "sump pump...) can lift water from his well, pond or creek and push it where he needs it, why, "
                    "what it still needs and what works instead; a ram pump from a creek's fall; rain from a roof.",
        parameters=words,
        handler=lambda c, a: rig_water(str(a.get("question") or "")) or (
            "Tell me what you have (a pump, a motor, a bike, a battery) and where the water is: a well and how far "
            "down the water stands, a pond, a creek, rain."),
        prompt_arg="question",
        trigger_phrases=("truck water pump for", "pump water from my well with", "rig a pump", "ram pump")))
    registry.register(AssistantAction(
        name="salvage_part", domain="power",
        description="What a salvaged part really is and can do: its limits in numbers, what it needs, what it's good "
                    "and never for, its dangers and what to do to it first (pumps, tanks, drums, totes, radiators, "
                    "hoses, a bicycle, a car battery, motors, a small engine).",
        parameters=words,
        handler=lambda c, a: part_said(str(a.get("question") or "")) or (
            "Which part? Tell me what it is or what it came out of."),
        prompt_arg="question",
        trigger_phrases=("what can i do with a", "what can i use a", "salvaged", "junkyard")))
