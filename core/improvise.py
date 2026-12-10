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
- `rig_water(words, records)`: the whole answer, or None when the words aren't a water job with parts or a source.
- `read_more(context, build)`: the packs on his offline shelf that cover a build, and what to ask her to look up.
- `land_records(context)`: his land as MIA keeps it (S4): the well's depth, the creek's fall, the average wind, the
  battery's volts and his town's elevation, filling only what his words left out, and said as such.
- `wind_job(words)` and `rig_wind(words, records)`: a homemade wind turbine from the parts named (S3): the safety stops first
  (`WIND_STOPS`), what the rotor catches at his wind (core/wind_sums.py), the tower's height, each generator's
  cut-in and the step-up it needs, and the wire to the battery.
- `part_said(words)`: one salvaged part's card (core/salvage_parts.card) for "what can I do with ...?".
- `register_improvise_actions(registry)`: the tools `rig_water`, `rig_wind` and `salvage_part` (the Power app's): read
  only.
"""

from __future__ import annotations

import math
import re
from dataclasses import dataclass
from typing import Optional

from core import salvage_parts as sp
from core import water_sums as ws
from core import wind_sums as wd
from core.logger import get_logger

log = get_logger(__name__)

SOURCES = (("well", r"\bwells?\b"), ("pond", r"\b(?:pond|lake|dam)\b"), ("creek", r"\b(?:creek|stream|brook|river|"
           r"burn|branch)\b"), ("spring", r"\bspring\b(?! (?:clean|cleaning|planting|garden))"),
           ("cistern", r"\b(?:cistern|tank|tote|barrel)\b"), ("rain", r"\brain(?:water| barrel| catchment)?\b"))
_FEET = r"(\d+(?:\.\d+)?)\s*(?:ft|feet|foot|')"
DRINKING = r"\b(?:drink\w*|potable|cook\w*|for (?:the|my|our) house|household|kitchen|tap water)\b"
# rigging words: he means to use or rig up what he has, never how much his pump uses or why it stopped
RIGGING = (r"\b(?:can|could|would|will|should) (?:i|we|it|that|this)\b|\b(?:i|we) (?:have|got|'ve got)\b|\b(?:i'?ve|"
           r"we'?ve) got\b|\b(?:use|using|rig|set up|hook up|take|took|build|building|make|making|"
           r"pull|lift|get water|pump water|run (?:it|a|the)|work for|enough)\b|\bram pumps?\b")
NO_POWER = r"\b(?:with no|without(?: any)?|no) (?:power|electricity)\b"
NO_POWER_WAYS = ("With no power: a ram pump lifts creek water uphill when the creek falls a few feet into it, day and "
                 "night (tell me the fall, the flow and how high); a hand pitcher pump draws water within about 20 ft "
                 "of it; a deep-well hand pump (a cylinder down in the water, worked by a handle at the top) or a "
                 "well bucket on a rope works at any depth; and a bicycle can drive a pump.")
NOT_RIGGING = (r"\bhow much (?:power|electricity|energy|does it cost|does (?:a|an|my|the|one)\b[^?]{0,40}\b(?:make|"
               r"produce|generate|give))\b|\b(?:stopped|broke|broken|leak\w*|won'?t "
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


LAND = {  # what MIA keeps of his land (core/person_settings, set by set_preparedness): name -> setting
    "well_depth_ft": "land.well_depth_ft",
    "creek_fall_ft": "land.creek_fall_ft",
    "creek_gpm": "land.creek_gpm",
    "average_wind_mph": "land.average_wind_mph",
    "battery_volts": "power.battery_volts",
}


def land_records(context) -> dict:
    """His land as MIA keeps it (S4): the well's water depth, the creek's fall and flow, the average wind and the
    battery bank's volts (`LAND`, his own settings), and his town's elevation in feet from the forecast kept with the weather
    (core/weather.card, never fetched for this). Only what's known; {} without a context."""
    if context is None:
        return {}
    got = {}
    try:
        from core import person_settings

        for name, key in LAND.items():
            value = person_settings.get(context, key, None)
            if value not in (None, ""):
                got[name] = float(value)
    except (TypeError, ValueError, AttributeError):
        pass
    try:
        from core import weather

        card = weather.card(context)
        if card.get("elevation") is not None:
            got["elevation_ft"] = float(card["elevation"]) * 3.28084
    except Exception:  # noqa: BLE001 - no town or no forecast yet: the elevation stays unknown
        pass
    return got


def _and(items: list) -> str:
    """Pure logic. "a", "a and b", "a, b and c"."""
    return items[0] if len(items) == 1 else ", ".join(items[:-1]) + " and " + items[-1]


def _from_records(job, records: Optional[dict], fields: dict) -> list:
    """Fills what his words left out from his records (`fields`: the job's field -> (record name, how it's said)),
    words always winning; returns what was filled, said, for "From your records: ...". """
    used = []
    for field, (name, saying) in fields.items():
        value = (records or {}).get(name)
        if getattr(job, field) is None and value is not None:
            setattr(job, field, int(value) if field == "battery_volts" else value)
            used.append(saying.format(value))
    return used


# each build's shelf in her offline library (core/offline_library.PACKS' keys) and what to look up there
READ_MORE = {
    "water": ("hand pump", ("zimgit-water_en", "armypubs_en_all", "energypedia_en_all")),
    "wind": ("small wind turbine", ("energypedia_en_all", "solar.lowtechmagazine.com_mul_all")),
    "creek": ("micro hydro", ("energypedia_en_all", "solar.lowtechmagazine.com_mul_all")),
    "hot_water": ("solar water heater", ("energypedia_en_all", "solar.lowtechmagazine.com_mul_all")),
    "pedal": ("pedal power", ("solar.lowtechmagazine.com_mul_all", "energypedia_en_all")),
    "rocket": ("rocket stove", ("energypedia_en_all", "solar.lowtechmagazine.com_mul_all")),
    "cellar": ("root cellar", ("solar.lowtechmagazine.com_mul_all", "armypubs_en_all")),
    "dryer": ("solar dryer", ("energypedia_en_all", "solar.lowtechmagazine.com_mul_all")),
    "filter": ("slow sand filter", ("zimgit-water_en", "armypubs_en_all")),
}
_PACK_NAMES = {"zimgit-water_en": "the water collection", "armypubs_en_all": "the Army's field manuals",
               "energypedia_en_all": "Energypedia", "solar.lowtechmagazine.com_mul_all": "Low-tech Magazine"}


def read_more(context, build: str) -> str:
    """Where to read more about a build in her offline library: the packs on his shelf that cover it
    (`READ_MORE`, only the ones installed, core/offline_library.installed) and what to ask her to look up; "" with
    none installed, no context, or an unknown build (never a pack he doesn't have)."""
    if context is None or build not in READ_MORE:
        return ""
    topic, keys = READ_MORE[build]
    try:
        from core import offline_library

        have = offline_library.installed(offline_library._root(context))
    except Exception:  # noqa: BLE001 - no library folder: nothing to point to
        return ""
    names = [_PACK_NAMES[k] for k in keys if k in have]
    if not names:
        return ""
    shelf = names[0] if len(names) == 1 else ", ".join(names[:-1]) + " and " + names[-1]
    verb = "covers" if len(names) == 1 else "cover"
    return f"To read more offline: {shelf} on your shelf {verb} it; ask me to look up \"{topic}\" offline."


def _with_more(answer: Optional[str], context, build: str) -> Optional[str]:
    """An answer with where to read more after it (`read_more`); None stays None."""
    if not answer:
        return answer
    more = read_more(context, build)
    return answer + (" " + more if more else "")


def rig_water(words: str, records: Optional[dict] = None) -> Optional[str]:
    """Pure logic. The whole answer to a water job with the parts he named, or None when his words name neither a
    pump nor a water job, or aren't about using or rigging one (`RIGGING`, never what his pump uses or why it
    stopped: `NOT_RIGGING`): the safety stops first, then what came from his records (`records`, `land_records`: a
    well's depth, a creek's fall, the elevation, only where his words gave none), each pump's verdict, what works at
    that depth when nothing named does, a ram pump when a fall is given, the ways with no power when he asks for
    them (`NO_POWER_WAYS`), and what's still unknown."""
    if not re.search(RIGGING, str(words or ""), re.I) or re.search(NOT_RIGGING, str(words or ""), re.I):
        return None
    parts = sp.find(words)
    job = water_job(words)
    pumps = [p for p in parts if p.kind == "pump"]
    drives = [p for p in parts if p.kind == "drive"]
    no_power = re.search(NO_POWER, str(words or ""), re.I)
    if not pumps and not job.said() and not no_power:
        return None
    used = _from_records(job, records, {
        **({"depth_ft": ("well_depth_ft", "the water {:g} ft down your well")} if job.source == "well" else {}),
        **({"fall_ft": ("creek_fall_ft", "your creek's {:g} ft fall")} if job.source == "creek" else {}),
        "elevation_ft": ("elevation_ft", "about {:,.0f} ft above sea level")})
    out = []
    stops = safety(parts, job)
    if stops:
        out.append("Safety first: " + " ".join(stops))
    if used:
        out.append("From your records: " + _and(used) + ".")
    if job.source == "well" and job.depth_ft is None:
        out.append("How far down is the water (its level when it's resting, not the well's bottom)? That decides "
                   "almost everything.")
    if no_power and not pumps:
        out.append(NO_POWER_WAYS)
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


WIND = r"\b(?:wind ?(?:mill|turbine|generator|charger|power)s?|windmills?|turbines?)\b"
# a windmill asked about by its size or the site, with no rigging word ("how big should windmill blades be?",
# "is my place windy enough for a windmill?"; a sweep, 2026-12-10)
WIND_SIZING = r"\bhow (?:big|long|wide|large|tall|high)\b[^?]{0,40}\b(?:blades?|rotor|tower)\b|\bwindy enough\b"
WIND_STOPS = (
    "The tower: raise it from the ground (a tilt-up tower on a hinge, held by guy wires) and never climb one while "
    "the rotor can turn; nobody stands within one and a half times its height while it goes up or comes down.",
    "Before it goes up: a brake switch that shorts the generator to stop it, and a dump load (a heater element through "
    "a charge controller) so a full battery never leaves it spinning free. An unloaded rotor runs away and throws "
    "blades.",
    "The blades: balanced and checked for cracks before every raising, and nobody ever stands in line with their "
    "spin.",
    "Storms: a tail that swings the rotor out of strong wind (furling), or it comes down before the storm.",
)


@dataclass
class WindJob:
    """What his words said of a wind job; None where they said nothing."""

    average_mph: Optional[float] = None
    diameter_ft: Optional[float] = None
    battery_volts: Optional[int] = None
    distance_ft: Optional[float] = None
    elevation_ft: Optional[float] = None


def wind_job(words: str) -> WindJob:
    """Pure logic. The wind job his words describe: the site's average wind (mph), the rotor's diameter (or its
    blades' length, doubled), the battery's volts, the run to the battery and the elevation."""
    said = " " + str(words or "").lower().replace(",", "") + " "
    job = WindJob()
    speed = re.search(r"(\d+(?:\.\d+)?)\s*(?:mph|miles an hour|miles per hour)", said)
    if speed:
        job.average_mph = float(speed.group(1))
    blade = re.search(r"blades?\s*(?:are |of |about )*(\d+(?:\.\d+)?)\s*(?:ft|feet|foot)\s*long|(\d+(?:\.\d+)?)\s*(?:ft|"
                      r"feet|foot)\s*(?:long )?blades?", said)
    rotor = re.search(r"(\d+(?:\.\d+)?)\s*(?:ft|feet|foot)\s*(?:wide |across |diameter )?(?:rotor|turbine|windmill|"
                      r"wind turbine)|(?:rotor|turbine|windmill)\s*(?:is |of |about )*(\d+(?:\.\d+)?)\s*(?:ft|feet|foot)",
                      said)
    if rotor:
        job.diameter_ft = float(rotor.group(1) or rotor.group(2))
    elif blade:
        job.diameter_ft = 2 * float(blade.group(1) or blade.group(2))
    volts = re.search(r"\b(12|24|48)\s*-?\s*v(?:olts?)?\b", said)
    if volts:
        job.battery_volts = int(volts.group(1))
    far = re.search(r"(\d+(?:\.\d+)?)\s*(?:ft|feet|foot)\s*(?:away|from the (?:house|battery|batteries|cabin|shed)|to "
                    r"the (?:house|battery|batteries|cabin|shed))", said)
    if far:
        job.distance_ft = float(far.group(1))
    high = re.search(r"(\d+(?:\.\d+)?)\s*(?:ft|feet)\s*(?:of )?(?:elevation|above sea level)", said)
    if high:
        job.elevation_ft = float(high.group(1))
    return job


def _mph_at_rpm(rpm: float, diameter_ft: float) -> float:
    """Pure logic. The wind at which a three-bladed rotor of `diameter_ft` turns at `rpm`."""
    if diameter_ft <= 0:
        return 0.0
    return rpm * math.pi * diameter_ft * wd.FT_TO_M / (60 * wd.TIP_SPEED["three_blade"] * wd.MPH_TO_MS)


def _generator_verdict(part: sp.Part, job: WindJob, diameter: float, volts: int) -> str:
    """Pure logic. Whether this part makes a wind turbine's generator: where it starts charging, the step-up it
    needs, and what's still to do."""
    name = part.name[0].upper() + part.name[1:]
    if part.key == "car_alternator":
        return (f"{name} is a poor wind generator: it needs about {part.rpm[0]:,} rpm and current from the battery to "
                f"excite it, while a {diameter:g} ft rotor turns about {wd.rotor_rpm(diameter, 10):.0f} rpm in a 10 mph "
                "wind; in light wind it drains more than it makes. Keep it for an engine or a water wheel.")
    if part.key == "bike_dynamo":
        return f"{name} makes about 3 W: enough for a light, not a battery bank."
    per = part.extras.get("volts_per_rpm")
    if not per:
        return ""
    cut_in = wd.cut_in_rpm(per, volts)
    starts = _mph_at_rpm(cut_in, diameter)
    out = [f"{name} starts charging a {volts} V battery at about {cut_in:,.0f} rpm"]
    if starts <= 9:
        out.append(f": on a {diameter:g} ft rotor straight onto its shaft, that's about a {starts:.0f} mph wind, so it "
                   "can drive direct, with no belt.")
    else:
        at10 = wd.rotor_rpm(diameter, 10)
        ratio = wd.step_up(cut_in, at10)
        out.append(f": straight onto a {diameter:g} ft rotor it wouldn't start until about {starts:.0f} mph, so it "
                   f"needs a step-up of about {ratio:.1f} to 1 (a pulley {ratio * 2:.0f} in on the rotor's shaft "
                   "driving a 2 in one on the motor, or a bike's chain and sprockets) to start charging at 10 mph.")
    left = [need for need in part.needs if "controller board" not in need]
    if part.key == "treadmill_motor":
        left = ["a blocking diode (or it runs as a motor off the battery and spins the blades)",
                "a dump load charge controller"]
    if left:
        out.append(" Still to do: " + sp._list(tuple(left)) + ".")
    return "".join(out)


def rig_wind(words: str, records: Optional[dict] = None) -> Optional[str]:
    """Pure logic. A homemade wind turbine from the parts he named, or None when his words aren't about rigging
    one (or asking its blades', rotor's or tower's size, or whether his place is windy enough: `WIND_SIZING`): the safety stops first (`WIND_STOPS`, the battery's fuse), what came from his records (`records`,
    `land_records`: his average wind, battery volts and elevation, only where his words gave none), what the rotor catches at the wind he has (or at
    10, 15 and 20 mph), whether that's windy enough when he asks (below junk_pile.LOW_WIND_MPH weak, 10 mph or more
    good), the tower's height, each generator's verdict, the wire to the battery, and what's still
    unknown."""
    said = str(words or "")
    if not re.search(WIND, said, re.I) or not (re.search(RIGGING, said, re.I) or re.search(WIND_SIZING, said, re.I)) or \
            re.search(NOT_RIGGING, said, re.I):
        return None
    parts = sp.find(said)
    job = wind_job(said)
    used = _from_records(job, records, {"average_mph": ("average_wind_mph", "an average wind of {:g} mph"),
                                        "battery_volts": ("battery_volts", "a {:g} V battery bank"),
                                        "elevation_ft": ("elevation_ft", "about {:,.0f} ft above sea level")})
    diameter = job.diameter_ft or 6.0
    volts = job.battery_volts or 12
    out = ["Safety first: " + " ".join(WIND_STOPS) + " " + dict(STOPS)["battery"]]
    if used:
        out.append("From your records: " + _and(used) + ".")
    if job.average_mph:
        watts = wd.wind_watts(diameter, job.average_mph, elevation_ft=job.elevation_ft or 0)
        cap = min((p.watts or 0) for p in parts if p.kind == "generator" or p.extras.get("volts_per_rpm")) \
            if any(p.kind == "generator" or p.extras.get("volts_per_rpm") for p in parts) else None
        month = wd.month_kwh(diameter, job.average_mph, cap, job.elevation_ft or 0)
        out.append(f"A {diameter:g} ft rotor at your {job.average_mph:g} mph average catches about {watts:,.0f} W in a "
                   f"steady wind and about {month:,.0f} kWh a month into the battery (homemade-rotor figures: about a "
                   "quarter of the wind's power caught; real wind's gusts carry about twice a steady wind's power, and "
                   "about half of it reaches the battery).")
    else:
        rows = ", ".join(f"{wd.wind_watts(diameter, mph):,.0f} W at {mph} mph" for mph in (10, 15, 20))
        out.append(f"A {diameter:g} ft rotor catches about {rows} (double the wind is eight times the power, so the "
                   "site decides almost everything). What's your average wind? A year of an anemometer on site, or "
                   "your area's wind map, says.")
    if re.search(r"\bwindy enough\b", said, re.I):  # asked whether his place is (a sweep, 2026-12-10)
        from core.junk_pile import LOW_WIND_MPH

        if not job.average_mph:
            out.append(f"Windy enough means an average of about {LOW_WIND_MPH:g} mph or more where the rotor sits; below "
                       "that a homemade turbine makes little, and 10 mph or more is good.")
        elif job.average_mph < LOW_WIND_MPH:
            out.append(f"At {job.average_mph:g} mph it's weak: below about {LOW_WIND_MPH:g} mph a homemade turbine makes "
                       "little, so sun or a creek would likely give you more for the work.")
        elif job.average_mph < 10:
            out.append(f"At {job.average_mph:g} mph it's workable for a small battery charger; 10 mph or more is good.")
        else:
            out.append(f"At {job.average_mph:g} mph it's good wind for a homemade turbine.")
    if not job.diameter_ft:
        out.append(f"I've used a {diameter:g} ft rotor (three PVC or carved blades about {diameter / 2:g} ft long); "
                   "tell me yours.")
    out.append("Put it about 30 ft above anything within 300 ft (trees, the house): wind near the ground is slow and "
               "rough, and a low turbine makes little.")
    generators = [p for p in parts if p.kind == "generator" or p.extras.get("volts_per_rpm")]
    for part in generators:
        verdict = _generator_verdict(part, job, diameter, volts)
        if verdict:
            out.append(verdict)
    if not generators:
        out.append("The best junkyard generators spin slowly with strong magnets: a direct-drive washing machine "
                   "motor (no gears at all), or a treadmill motor with a step-up. A car alternator is a poor one.")
    blades = next((p for p in parts if p.extras.get("blades")), None)
    if blades:
        out.append("PVC pipe makes " + sp._list(blades.good_for) + ". Cut " + sp._list(blades.needs) + ".")
    peak = max([min(p.watts or 0, wd.wind_watts(diameter, 25)) for p in generators] or
               [wd.wind_watts(diameter, 25)])
    amps = peak / volts
    run = job.distance_ft
    if run:
        awg = wd.wire_for(amps, run, volts)
        out.append(f"The wire: at up to about {amps:.0f} A over {run:g} ft, " + (
            f"{awg} AWG copper keeps the loss within 3%." if awg else
            f"no ordinary wire keeps the loss down at {volts} V: put the battery near the tower, or build it for "
            f"{48 if volts < 48 else volts} V."))
    else:
        out.append("How far is the tower from the battery? At 12 V a long run needs very thick wire.")
    return " ".join(out)


def part_said(words: str) -> Optional[str]:
    """Pure logic. The cards of the salvaged parts his words name (core/salvage_parts.card), or None."""
    parts = sp.find(words)
    return " ".join(sp.card(p) for p in parts[:3]) if parts else None


def register_improvise_actions(registry) -> None:
    """Registers rig_water, rig_wind, rig_hot_water (core/solar_heat.py), rig_pedal (core/pedal_power.py),
    rig_rocket (core/rocket_stove.py), rig_dryer (core/solar_dryer.py), rig_cellar (core/root_cellar.py), rig_filter (core/water_filter.py), rig_hydro
    (core/hydro_power.py), land_options (core/land_options.py), salvage_from_parts (core/junk_pile.py: what he
    could build with the parts he has) and salvage_part (the Power app's, power domain):
    read only; the water and wind rigging tools fill what his words leave out from his land records
    (`land_records`), and each build's answer ends with where to read more in his offline library (`read_more`)."""
    from core.assistant_actions import AssistantAction

    words = {"type": "object", "properties": {"question": {"type": "string", "description": "his words"}},
             "required": []}
    registry.register(AssistantAction(
        name="rig_water", domain="power",
        description="Rigging water from salvaged parts: whether a pump he has (a truck's water pump, an RV pump, a "
                    "sump pump...) can lift water from his well, pond or creek and push it where he needs it, why, "
                    "what it still needs and what works instead; a ram pump from a creek's fall; rain from a roof.",
        parameters=words,
        handler=lambda c, a: _with_more(rig_water(str(a.get("question") or ""), land_records(c)), c, "water") or (
            "Tell me what you have (a pump, a motor, a bike, a battery) and where the water is: a well and how far "
            "down the water stands, a pond, a creek, rain."),
        prompt_arg="question",
        trigger_phrases=("truck water pump for", "pump water from my well with", "rig a pump", "ram pump")))
    registry.register(AssistantAction(
        name="rig_wind", domain="power",
        description="A homemade wind turbine from salvaged parts: what a rotor catches at his wind, the tower, "
                    "whether a generator he has (a direct-drive washer motor, a treadmill motor, an alternator) "
                    "charges his battery and the step-up it needs, the wire, and the safety stops first.",
        parameters=words,
        handler=lambda c, a: _with_more(rig_wind(str(a.get("question") or ""), land_records(c)), c, "wind") or (
            "Tell me what you have for a generator and blades, your average wind if you know it, and how far the "
            "tower would be from the battery."),
        prompt_arg="question",
        trigger_phrases=("build a windmill", "build a wind turbine", "homemade wind turbine")))
    from core.solar_heat import rig_hot_water

    registry.register(AssistantAction(
        name="rig_hot_water", domain="power",
        description="Hot water from the sun out of salvaged parts: a batch heater from an old water heater's tank, a "
                    "black drum as a solar shower, a radiator or a glass door worked in: how warm it gets in summer "
                    "and winter, and the safety stops first (relief valve, scalding, weight, frost, tempered glass).",
        parameters=words,
        handler=lambda c, a: _with_more(rig_hot_water(str(a.get("question") or "")), c, "hot_water") or (
            "Tell me what you have (an old water heater tank, a drum, a radiator, a glass door) and how big."),
        prompt_arg="question",
        trigger_phrases=("solar water heater", "batch heater", "solar shower", "heat water with the sun")))
    from core.pedal_power import rig_pedal
    from core.rocket_stove import rig_rocket
    from core import land_options
    from core.hydro_power import rig_hydro

    registry.register(AssistantAction(
        name="land_options", domain="power",
        description="What his land could give him, from what MIA keeps of it: his well (a surface pump or one down "
                    "in it), his creek (power, a ram pump), his wind (a homemade windmill's month), his roof (rain), "
                    "the sun; and what to measure for the rest.",
        parameters={"type": "object", "properties": {}, "required": []},
        handler=lambda c, a: land_options.say(c),
        trigger_phrases=("what could my land give", "what can I do with my land", "use my creek and wind")))
    from core import junk_pile

    registry.register(AssistantAction(
        name="salvage_from_parts", domain="power",
        description="What he could build with what he's got: the salvage parts in his inventory and his words matched "
                    "against the salvage builds (a pedal generator, a windmill, a sand filter, a rocket stove, a solar "
                    "water heater, a creek generator, well water), what's ready and what's one part short, with what "
                    "each also needs, its walkthrough, and his land's say (too little wind, no creek measured).",
        parameters=words,
        handler=lambda c, a: junk_pile.say(c, str(a.get("question") or "")),
        prompt_arg="question",
        trigger_phrases=("what can I build with what I have", "what can I make from my junk", "what can I build with "
                         "my scrap")))
    from core.water_filter import rig_filter

    registry.register(AssistantAction(
        name="rig_hydro", domain="power",
        description="Power from his creek built from salvage: what its fall and flow give (half the creek left in "
                    "it), the pipe, a cup wheel, a pump run backwards or a water wheel for that fall, whether a "
                    "salvaged generator charges at the wheel's speed, and the safety stops first.",
        parameters=words,
        handler=lambda c, a: _with_more(rig_hydro(str(a.get("question") or ""), land_records(c)), c, "creek") or (
            "Tell me your creek's fall (feet) and flow (gallons a minute), and the generator you have."),
        prompt_arg="question",
        trigger_phrases=("build a water wheel", "homemade micro hydro", "creek generator")))

    registry.register(AssistantAction(
        name="rig_filter", domain="power",
        description="A gravity sand filter from a drum or a bucket: its layers, what it gives an hour and a day "
                    "against his people's need, the weeks it takes to ripen, and the safety stops first (always "
                    "boil or bleach what it gives; never water with fuel or chemicals).",
        parameters=words,
        handler=lambda c, a: _with_more(rig_filter(str(a.get("question") or "")), c, "filter") or (
            "Tell me what you'd build it in (a drum or a bucket) and how many people it's for."),
        prompt_arg="question",
        trigger_phrases=("sand filter", "make a water filter", "biosand filter", "filter creek water")))

    registry.register(AssistantAction(
        name="rig_rocket", domain="power",
        description="A rocket cookstove from salvage (steel cans, bricks, an old propane tank): the sizes for his "
                    "tube, what each part is for or why it stays out of the fire (galvanized steel, cinder blocks), "
                    "the wood a boil takes, and the safety stops first. Outdoors only.",
        parameters=words,
        handler=lambda c, a: _with_more(rig_rocket(str(a.get("question") or "")), c, "rocket") or (
            "Tell me what you have to build it from (cans, bricks, an old tank) and the pipe's size."),
        prompt_arg="question",
        trigger_phrases=("build a rocket stove", "make a rocket stove", "rocket stove out of")))

    from core.root_cellar import rig_cellar
    from core.solar_dryer import rig_dryer

    registry.register(AssistantAction(
        name="rig_cellar", domain="power",
        description="A root cellar from salvage (a buried 55-gallon drum, a trash can or an old chest freezer): what "
                    "it holds in bushels, how deep for his frost line, how to keep the crops he names (temperature, "
                    "dampness, months; apples apart; onions and squash never in one), and the safety stops first "
                    "(811, a trench never deeper than his waist alone, an old freezer's refrigerant and latch).",
        parameters=words,
        handler=lambda c, a: _with_more(rig_cellar(str(a.get("question") or "")), c, "cellar") or (
            "Tell me what you'd bury (a drum, a trash can, an old chest freezer) and what you want to keep."),
        prompt_arg="question",
        trigger_phrases=("build a root cellar", "bury a drum for storage", "root cellar out of")))

    registry.register(AssistantAction(
        name="rig_dryer", domain="power",
        description="A solar food dryer from salvage (an old window or glass door, roofing tin, window screen, "
                    "pallets): what each part is for or why it never touches food, the trays and clear days for the "
                    "food and pounds he says, and the food-safety stops first (food-safe trays, meat never dried raw, "
                    "screened vents, damp nights, insects' eggs).",
        parameters=words,
        handler=lambda c, a: _with_more(rig_dryer(str(a.get("question") or "")), c, "dryer") or (
            "Tell me what you'd build it from (an old window, roofing tin, screen) or what you want to dry and how "
            "many pounds."),
        prompt_arg="question",
        trigger_phrases=("build a solar dryer", "solar food dehydrator", "dry food with the sun")))

    registry.register(AssistantAction(
        name="rig_pedal", domain="power",
        description="Electricity from a bicycle and a salvaged generator (a treadmill motor, a direct-drive washer "
                    "motor, a car alternator, a bike dynamo): whether it charges his battery, the roller or pulley it "
                    "needs, what an hour of pedalling gives and runs, and the safety stops first.",
        parameters=words,
        handler=lambda c, a: _with_more(rig_pedal(str(a.get("question") or "")), c, "pedal") or (
            "Tell me the generator you have (a treadmill motor, a washer motor, an alternator) and your battery's "
            "volts."),
        prompt_arg="question",
        trigger_phrases=("bike generator", "bicycle generator", "pedal generator", "pedal power")))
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
