"""
core.pedal_power
==================

Electricity from a bicycle and a salvaged generator (DEC-0310, docs/SALVAGE_BUILDS_PLAN.md S5): a bike on a stand
turning a treadmill motor, a direct-drive washer motor, a car alternator or a bike dynamo to charge a battery. The
numbers are worked out here, never by the model:

- **A person's legs** (`PEDAL_WATTS`): about 75 W kept up for an hour by an ordinary adult, 100 to 150 W by a fit one;
  a sprint is more, but nobody keeps it up.
- **What reaches the battery** (`REACHES`): about 60% after the drive's friction, the generator and the battery's
  own losses, so an hour's easy pedalling puts about 45 Wh in.
- **The back wheel** (`WHEEL_RPM`, `WHEEL_IN`): about 250 rpm at an easy pace on a 26 in wheel, and the generator's
  speed is that times the wheel's size over a roller's on the tyre (or a pulley's on the rim).
- **Where it charges** (core/wind_sums.cut_in_rpm): the speed at which the generator's volts reach the battery's
  charging volts plus a diode, aimed about a third above so pedalling at an easy pace charges.
- **What an hour runs** (`USES`): a phone charge, an LED lamp, a laptop; and what it never will, a fridge.

`rig_pedal(words)` is the whole answer: the safety stops first (`STOPS`: a guard over the roller and chain, a
diode, a fuse at the battery, never overcharging, a treadmill motor's high voltage spun unloaded), then each
generator's verdict with the roller or pulley it needs, what an hour of pedalling gives and runs. `PEDAL` takes
"how much power can a person make pedaling?" with or without "by" (a bicycle and cart sweep, 2026-12-12: it had
reached the device's battery). A pump turned by a bike is core/improvise.rig_water's. Read only.
"""

from __future__ import annotations

import re
from typing import Optional

from core import salvage_parts as sp
from core import wind_sums as wd

PEDAL_WATTS = 75.0
REACHES = 0.6
WHEEL_RPM = 250.0
WHEEL_IN = 26.0
AIM = 1.3  # pedal at about a third above where it starts charging
USES = (("a phone charge", 15.0), ("an hour of a 5 W LED lamp", 5.0), ("a laptop charge", 50.0))
FRIDGE_WH_A_DAY = (1000.0, 2000.0)

PEDAL = re.compile(r"\b(?:pedal(?:led|ing)? (?:power(?:ed)?|generator|electricity)|(?:bike|bicycle|exercise bike) "
                   r"(?:generator|dynamo|power(?:ed)?|charger)|(?:generat\w+|make|making|charg\w+)[^?]{0,40}\b(?:with|"
                   r"on|by|from) (?:a|my|an old|the) (?:old )?(?:bike|bicycle|exercise bike)|pedal(?:ling)? to "
                   r"(?:charge|make power|make electricity)|(?:power|electricity|watts|energy)[^?]{0,40}\b(?:(?:from|by) )?"
                   r"(?:pedal(?:l?ing)?|riding (?:a|my|an old) (?:bike|bicycle)))\b", re.I)
NOT_THESE = re.compile(r"\b(?:pump|water|well|how much does[^?]{0,40}\bcost|buy|replace|repair|fix|broke|broken)\b",
                       re.I)

STOPS = (
    "The roller, chain and belt get a guard, with no loose laces, trousers or hair near them.",
    "A blocking diode (or a charge controller) between the generator and the battery, or the battery runs the "
    "generator as a motor and spins the wheel.",
    "A battery gets a fuse within a foot of its positive post; no sparks near it while it charges.",
    "Never past full: a {volts} V lead-acid battery stops at about {full:g} V (a meter on it, or a controller), or "
    "it boils and gives off hydrogen.",
)
TREADMILL_STOP = ("A treadmill motor spun with nothing connected can make 60 V or more at a sprint: never touch its "
                  "wires while the wheel turns.")


def roller_in(generator_rpm: float, wheel_rpm: float = WHEEL_RPM, wheel_in: float = WHEEL_IN) -> float:
    """Pure logic. The roller (on the tyre) or pulley (belted from the rim) that spins a generator at
    `generator_rpm` from the back wheel at `wheel_rpm`, in inches."""
    return wheel_in * wheel_rpm / max(generator_rpm, 1.0)


def hour_wh(watts: float = PEDAL_WATTS) -> float:
    """Pure logic. What an hour of pedalling at `watts` puts into the battery, in watt-hours (`REACHES`)."""
    return watts * REACHES


def _verdict(part: sp.Part, volts: int) -> str:
    """Pure logic. Whether this generator charges a `volts` battery from a pedalled wheel, and how it's driven."""
    per_rpm = part.extras.get("volts_per_rpm")
    if part.key == "bike_dynamo":
        return ("A bike dynamo gives about 3 W: a light, or a phone slowly through a USB regulator, never a "
                "battery bank.")
    if part.key == "car_alternator":
        return ("A car alternator is a poor pedal generator: it needs 2 to 4 A from the battery for its field (30 to "
                "50 W, half of what your legs give) and 1,500 rpm or more, so you'd pedal hard to make little.")
    if not per_rpm:
        return ""
    start = wd.cut_in_rpm(per_rpm, volts)
    aim = start * AIM
    size = roller_in(aim)
    name = part.name[0].upper() + part.name[1:]
    if size >= WHEEL_IN * 0.8:
        drive = f"straight off the back wheel's axle or chain, about {WHEEL_RPM / aim:.1f} to 1"
    elif size >= 6:
        drive = f"a belt from the rim (as a big pulley) to a pulley about {size:.0f} in on the motor"
    else:
        drive = f"a roller about {size:.1f} in across pressed on the back tyre"
    extra = " Its output needs a three-phase bridge rectifier." if part.key == "washer_direct_drive" else ""
    return (f"{name} starts charging a {volts} V battery at about {start:,.0f} rpm: aim for about {aim:,.0f} rpm "
            f"at an easy pace, with {drive}.{extra}")


def _runs(wh: float) -> str:
    """Pure logic. What `wh` watt-hours run (`USES`), said: "a phone charge 3 times, 9 hours of a 5 W LED lamp and a
    laptop charge about once"."""
    said = []
    for name, need in USES:
        times = wh / need
        if name.startswith("an hour of"):
            said.append(f"{times:.0f} hours of a 5 W LED lamp")
        elif times < 1.5:
            said.append(f"{name} about once")
        else:
            said.append(f"{name} {times:.0f} times")
    return ", ".join(said[:-1]) + " and " + said[-1]


def rig_pedal(words: str, volts: int = 12) -> Optional[str]:
    """Pure logic. Pedal power from the generator he named, or None when his words aren't about making electricity
    with a bike (`PEDAL`) or are about pumping water (core/improvise.rig_water's), cost or a repair (`NOT_THESE`): the
    safety stops first, each generator's verdict and drive (a treadmill motor's high voltage said when it's named),
    what an hour of pedalling gives, and what it runs and never will."""
    said = str(words or "")
    if not PEDAL.search(said) or NOT_THESE.search(said):
        return None
    battery = re.search(r"\b(12|24|48)\s*-?\s*v(?:olts?)?\b", said.lower())
    volts = int(battery.group(1)) if battery else volts
    parts = [p for p in sp.find(said) if p.kind == "generator" or p.extras.get("volts_per_rpm")]
    stops = [stop.format(volts=volts, full=wd.CHARGE_VOLTS[volts]) for stop in STOPS] + \
        ([TREADMILL_STOP] if any(p.key == "treadmill_motor" for p in parts) else [])
    out = ["Safety first: " + " ".join(stops)]
    for part in parts:
        out.append(_verdict(part, volts))
    if not parts:
        out.append("The best generators to pedal: a permanent-magnet treadmill motor, or a direct-drive washing "
                   "machine motor; a car alternator wastes half your effort on its own field.")
    if parts and all(p.key == "bike_dynamo" for p in parts):
        return " ".join(x for x in out if x)
    wh = hour_wh()
    out.append(f"An hour's easy pedalling (about {PEDAL_WATTS:.0f} W) puts about {wh:.0f} Wh in the battery: "
               f"{_runs(wh)}. A fridge needs {FRIDGE_WH_A_DAY[0] / 1000:g} to {FRIDGE_WH_A_DAY[1] / 1000:g} kWh a "
               f"day, {FRIDGE_WH_A_DAY[0] / wh:.0f} to {FRIDGE_WH_A_DAY[1] / wh:.0f} hours of pedalling: pedal power "
               f"is for small things, and solar does the rest.")
    return " ".join(x for x in out if x)
