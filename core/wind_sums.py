"""
core.wind_sums
================

The physics of a small homemade wind turbine, in code, for improvising one from salvaged parts (DEC-0310,
docs/SALVAGE_BUILDS_PLAN.md S3), so the model only phrases it. Pure functions; usual figures, said as such by the
callers (core/improvise.py's `rig_wind`).

- **Power in the wind** (`wind_watts`): half the air's density times the swept area times the wind speed cubed,
  times how much a homemade rotor catches (`HOMEMADE_CP`, about a quarter; the theoretical best is 59%). Air thins
  with elevation (`air_density`). Double the wind is eight times the power; double the rotor's diameter is four.
- **The rotor for a power** (`rotor_for_watts`): the diameter that gives so many watts at a wind.
- **Its speed** (`rotor_rpm`): a rotor's tip runs at its tip-speed ratio times the wind (`TIP_SPEED`: about 5 for
  three carved or PVC blades, 1 to 2 for a many-bladed farm windmill), so a bigger rotor turns slower.
- **The gearing** (`step_up`): the ratio from the rotor's speed to the speed the generator needs.
- **When a generator starts charging** (`cut_in_rpm`): a permanent-magnet motor's volts rise with its speed; it
  charges once it beats the battery's charging voltage plus a diode's drop.
- **A month's energy** (`month_kwh`): the power at the average wind times the usual factor for gusty wind (`GUST`:
  the average of the cube is about 1.9 times the cube of the average), times the share that reaches the battery
  (`SYSTEM_SHARE`, about half: calm below cut-in, furled in storms, the rectifier, wire and battery), capped at what
  the generator can give. A 6 ft homemade rotor at a 12 mph average comes to about 40 kWh a month, in line with
  what such machines are reported to make.
- **The wire** (`wire_for`, `drop_percent`): the smallest copper wire (core/eng_calcs.AWG) whose voltage drop over
  the run there and back stays within the limit at the current.
"""

from __future__ import annotations

import math
from typing import Optional

HOMEMADE_CP = 0.25  # what a homemade rotor catches of the wind's power
TIP_SPEED = {"three_blade": 5.0, "farm_windmill": 1.5}
GUST = 1.9  # mean of v^3 over (mean v)^3 for ordinary (Rayleigh) wind
SYSTEM_SHARE = 0.5  # what reaches the battery: below cut-in, furled in storms, the rectifier, wire and battery
MPH_TO_MS = 0.44704
FT_TO_M = 0.3048
DIODE_DROP = 0.7
CHARGE_VOLTS = {12: 14.4, 24: 28.8, 48: 57.6}


def air_density(elevation_ft: float = 0.0) -> float:
    """Pure logic. Air's density in kg per cubic metre at an elevation (1.225 at sea level, thinning about 3% a
    thousand feet)."""
    return 1.225 * math.exp(-max(0.0, elevation_ft) * FT_TO_M / 8434.0)


def wind_watts(diameter_ft: float, mph: float, cp: float = HOMEMADE_CP, elevation_ft: float = 0.0) -> float:
    """Pure logic. Watts a rotor of `diameter_ft` catches from a steady `mph` wind at `cp`."""
    area = math.pi * (max(0.0, diameter_ft) * FT_TO_M / 2) ** 2
    speed = max(0.0, mph) * MPH_TO_MS
    return 0.5 * air_density(elevation_ft) * area * speed ** 3 * cp


def rotor_for_watts(watts: float, mph: float, cp: float = HOMEMADE_CP, elevation_ft: float = 0.0) -> float:
    """Pure logic. The rotor diameter in feet that gives `watts` in a steady `mph` wind."""
    if watts <= 0 or mph <= 0:
        return 0.0
    speed = mph * MPH_TO_MS
    area = watts / (0.5 * air_density(elevation_ft) * speed ** 3 * cp)
    return 2 * math.sqrt(area / math.pi) / FT_TO_M


def rotor_rpm(diameter_ft: float, mph: float, tip_speed: float = TIP_SPEED["three_blade"]) -> float:
    """Pure logic. A rotor's revolutions a minute in an `mph` wind at its tip-speed ratio."""
    if diameter_ft <= 0:
        return 0.0
    return tip_speed * mph * MPH_TO_MS / (math.pi * diameter_ft * FT_TO_M) * 60


def step_up(generator_rpm: float, rotor: float) -> float:
    """Pure logic. The gearing (or pulley ratio) from a rotor turning at `rotor` rpm to `generator_rpm`."""
    return generator_rpm / rotor if rotor > 0 else 0.0


def cut_in_rpm(volts_per_rpm: float, battery_volts: int = 12) -> float:
    """Pure logic. The rpm a permanent-magnet generator of `volts_per_rpm` starts charging a battery at (its
    charging voltage plus a blocking diode's drop)."""
    if volts_per_rpm <= 0:
        return 0.0
    return (CHARGE_VOLTS.get(battery_volts, battery_volts * 1.2) + DIODE_DROP) / volts_per_rpm


def month_kwh(diameter_ft: float, average_mph: float, cap_watts: Optional[float] = None,
              elevation_ft: float = 0.0) -> float:
    """Pure logic. A month's kWh into the battery from a rotor at a site's average wind (gusty wind gives about
    `GUST` times the average's power, about `SYSTEM_SHARE` of it reaching the battery), at most half of `cap_watts`
    round the clock when the generator caps it."""
    watts = wind_watts(diameter_ft, average_mph, elevation_ft=elevation_ft) * GUST * SYSTEM_SHARE
    if cap_watts:
        watts = min(watts, cap_watts * 0.5)  # a capped machine spends little of the month at its cap
    return watts * 730 / 1000


def drop_percent(amps: float, one_way_ft: float, awg: int, volts: float) -> float:
    """Pure logic. The voltage drop, in percent of `volts`, over `one_way_ft` of copper `awg` wire there and back at
    `amps`."""
    from core.eng_calcs import _ohms_per_ft

    return amps * _ohms_per_ft(awg) * 2 * max(0.0, one_way_ft) / volts * 100 if volts > 0 else 0.0


def wire_for(amps: float, one_way_ft: float, volts: float, max_percent: float = 3.0) -> Optional[int]:
    """Pure logic. The smallest copper AWG in core/eng_calcs.AWG that carries `amps` and keeps the drop over the
    run within `max_percent`, or None when even the biggest there doesn't."""
    from core.eng_calcs import AWG

    for awg in sorted(AWG, reverse=True):  # 14 first: smallest wire
        if AWG[awg][1] >= amps and drop_percent(amps, one_way_ft, awg, volts) <= max_percent:
            return awg
    return None
