"""
core.water_sums
=================

The physics of moving water, worked out in code for improvising with salvaged parts (DEC-0310, docs/
SALVAGE_BUILDS_PLAN.md S1), so the model only phrases it. Pure functions in feet, gallons a minute, psi, rpm and
watts; usual figures, said as such by the callers (core/improvise.py).

- **How far a pump can pull water up** (`suction_limit`): air pressure holds up about 33.9 ft of water at sea level,
  and a real pump at the surface manages about 25 ft at best, a foot less for each 1,000 ft of elevation, less again
  for the suction pipe's friction. Deeper water needs the pump (or a cylinder) down in it.
- **Pipe friction** (`friction_ft`): the Hazen-Williams formula for plastic pipe (C 140) by gallons a minute, length
  and inside diameter.
- **Total head** (`total_head`): the climb plus the friction plus any pressure wanted at the end (1 psi = 2.31 ft).
- **Power** (`water_watts`): water horsepower (gpm times feet of head over 3,960) in watts, and what the motor or
  person must put in at a small salvaged pump's efficiency (`SALVAGE_EFFICIENCY`, about 40%).
- **Pulleys** (`pulley_rpm`, `driver_pulley_for`): the driven shaft's speed from the driver's, and the driver's
  pulley that gives a wanted speed.
- **A ram pump** (`ram_pump`): no power at all; a creek's fall drives some of its flow up higher (delivered = supply
  times fall over lift times about 60%).
- **A tank's pressure** (`gravity_psi`, `height_for_psi`) and **muscle** (`by_hand_gpm`: about 75 W a person keeps up,
  a bicycle about 100 W).
- **Water needed** (`daily_gallons`): per person and per animal a day, the usual figures.
- **Rain off a roof** (`roof_gallons`): 0.623 gallons per square foot per inch of rain, about 80% caught.
"""

from __future__ import annotations

FT_PER_PSI = 2.31
SEA_LEVEL_SUCTION_FT = 25.0  # what a surface pump manages at sea level at best (the theory's 33.9 less losses)
SALVAGE_EFFICIENCY = 0.40  # a small salvaged pump with improvised fittings, wire to water
HAND_WATTS = 75.0  # what a person keeps up for an hour
BIKE_WATTS = 100.0  # pedalling, a fit adult, for an hour
RAM_EFFICIENCY = 0.6
ROOF_GALLONS_PER_SQFT_INCH = 0.623
ROOF_CAUGHT = 0.8
# a pipe's nominal size (inches) to its inside diameter, schedule 40 PVC (what friction depends on)
PIPE_ID = {0.5: 0.622, 0.75: 0.824, 1.0: 1.049, 1.25: 1.380, 1.5: 1.610, 2.0: 2.067}

# gallons a day: (who, survival, everyday) for people; animals at their everyday need, more in heat or milking
PEOPLE_GALLONS = {"survival": 1.0, "basic": 5.0, "everyday": 50.0}
ANIMAL_GALLONS = {"chicken": 0.1, "duck": 0.25, "rabbit": 0.25, "goat": 3.0, "sheep": 2.0, "pig": 4.0,
                  "cow": 20.0, "horse": 10.0, "dog": 0.5}


def suction_limit(elevation_ft: float = 0.0) -> float:
    """Pure logic. How many feet a pump at the surface can pull water up, at best, at this elevation (before the
    suction pipe's own friction): `SEA_LEVEL_SUCTION_FT` less a foot per 1,000 ft up."""
    return max(0.0, SEA_LEVEL_SUCTION_FT - max(0.0, float(elevation_ft)) / 1000.0)


def friction_ft(gpm: float, length_ft: float, pipe_in: float, c: float = 140.0) -> float:
    """Pure logic. Feet of head lost to friction in `length_ft` of pipe of `pipe_in` inside diameter at `gpm`
    (Hazen-Williams; C 140 for plastic, about 100 for old steel or a rough hose)."""
    if gpm <= 0 or length_ft <= 0 or pipe_in <= 0:
        return 0.0
    per_100 = 0.2083 * (100.0 / c) ** 1.852 * gpm ** 1.852 / pipe_in ** 4.8655
    return per_100 * length_ft / 100.0


def inside(nominal_in: float) -> float:
    """Pure logic. A pipe's inside diameter from its nominal size (`PIPE_ID`, schedule 40 PVC), or the size as
    given when it isn't one of those."""
    return PIPE_ID.get(nominal_in, nominal_in)


def total_head(lift_ft: float, gpm: float = 0.0, length_ft: float = 0.0, pipe_in: float = 0.75,
               psi: float = 0.0) -> float:
    """Pure logic. The head a pump must make: the climb, the pipe's friction and the pressure wanted at the end."""
    return max(0.0, float(lift_ft)) + friction_ft(gpm, length_ft, pipe_in) + max(0.0, float(psi)) * FT_PER_PSI


def water_watts(gpm: float, head_ft: float, efficiency: float = SALVAGE_EFFICIENCY) -> tuple[float, float]:
    """Pure logic. (the water's own watts, the watts put in) to move `gpm` up `head_ft` at `efficiency`."""
    water = max(0.0, gpm) * max(0.0, head_ft) / 3960.0 * 745.7
    return water, water / max(efficiency, 0.05)


def gpm_for_watts(watts: float, head_ft: float, efficiency: float = SALVAGE_EFFICIENCY) -> float:
    """Pure logic. The gallons a minute `watts` put in can lift `head_ft` at `efficiency`."""
    if head_ft <= 0:
        return 0.0
    return max(0.0, watts) * efficiency / 745.7 * 3960.0 / head_ft


def by_hand_gpm(head_ft: float, watts: float = HAND_WATTS) -> float:
    """Pure logic. Gallons a minute a person (or a bicycle at `BIKE_WATTS`) keeps up lifting `head_ft`, through a
    hand or pedal pump at about 50%."""
    return gpm_for_watts(watts, head_ft, 0.5)


def pulley_rpm(driver_rpm: float, driver_in: float, driven_in: float) -> float:
    """Pure logic. The driven shaft's speed: the driver's times its pulley's diameter over the driven pulley's."""
    return driver_rpm * driver_in / driven_in if driven_in > 0 else 0.0


def driver_pulley_for(driver_rpm: float, want_rpm: float, driven_in: float) -> float:
    """Pure logic. The driver's pulley diameter (inches) that turns a `driven_in` pulley at `want_rpm`."""
    return want_rpm * driven_in / driver_rpm if driver_rpm > 0 else 0.0


def ram_pump(supply_gpm: float, fall_ft: float, lift_ft: float,
             efficiency: float = RAM_EFFICIENCY) -> float:
    """Pure logic. Gallons a minute a ram pump sends up `lift_ft` (above the pump) from `supply_gpm` falling
    `fall_ft` to it; 0 when the lift isn't above the fall (then the water just runs there)."""
    if supply_gpm <= 0 or fall_ft <= 0 or lift_ft <= fall_ft:
        return 0.0
    return supply_gpm * fall_ft / lift_ft * efficiency


def gravity_psi(height_ft: float) -> float:
    """Pure logic. The pressure at a tap `height_ft` below a tank's water."""
    return max(0.0, height_ft) / FT_PER_PSI


def height_for_psi(psi: float) -> float:
    """Pure logic. How high a tank's water must stand above a tap for `psi`."""
    return max(0.0, psi) * FT_PER_PSI


def daily_gallons(people: int = 0, animals: dict | None = None, level: str = "basic") -> float:
    """Pure logic. A day's water for `people` at `level` (survival, basic, everyday) and `animals` ({kind: count},
    kinds in `ANIMAL_GALLONS`)."""
    total = max(0, people) * PEOPLE_GALLONS.get(level, PEOPLE_GALLONS["basic"])
    for kind, count in (animals or {}).items():
        total += ANIMAL_GALLONS.get(kind, 0.0) * max(0, count)
    return total


def roof_gallons(roof_sqft: float, rain_in: float) -> float:
    """Pure logic. Gallons a roof's footprint catches from `rain_in` inches of rain, at about 80%."""
    return max(0.0, roof_sqft) * max(0.0, rain_in) * ROOF_GALLONS_PER_SQFT_INCH * ROOF_CAUGHT
