"""
core.land_options
===================

What his land could give him, from what MIA keeps of it (DEC-0310; Zac, 2026-12-10: "be intelligent about how I
could use different aspects of my environment"). One question ("what could my land give me?", "what can I do with
my creek and wind?") goes through each resource she knows and says what it could do, in numbers worked out in code by
the salvage builds' own sums, and what to measure for the ones she doesn't know yet:

- **The well** (`land.well_depth_ft`): whether a pump at the surface reaches it (core/water_sums.suction_limit at his
  elevation) or the pump has to go down, and what a hand pump gives at that depth.
- **The creek** (`land.creek_fall_ft`, `land.creek_gpm`): power from half its flow (core/hydro_power), and a ram pump
  sending water 50 ft up with no power at all (core/water_sums.ram_pump).
- **The wind** (`land.average_wind_mph`): a 6 ft homemade rotor's month (core/wind_sums.month_kwh), or that it isn't
  worth building below about 7 mph.
- **The roof** (`water.roof_sqft`): the gallons each inch of rain gives (core/water_sums.roof_gallons).
- **The sun**: always there, never measured here; a batch heater's summer day (core/solar_heat.rise_f).

`land_options(records, roof_sqft)` is pure logic; `say(context)` reads his records (core/improvise.land_records and
his roof) and answers. Read only.
"""

from __future__ import annotations

from typing import Optional

from core import water_sums as ws
from core import wind_sums as wd

RAM_LIFT_FT = 50.0  # an example lift up a hill to a tank
WIND_WORTH_MPH = 7.0  # below this average a homemade windmill makes little
ROTOR_FT = 6.0


def land_options(records: Optional[dict] = None, roof_sqft: float = 0.0) -> str:
    """Pure logic. What each resource in `records` (core/improvise.land_records' names) and his roof could give, a
    sentence each (a plain opening when none is known), then the sun, then what to measure for the ones not
    known."""
    from core import hydro_power, solar_heat

    records = records or {}
    said, measure = [], []
    elevation = records.get("elevation_ft") or 0.0
    depth = records.get("well_depth_ft")
    if depth:
        limit = ws.suction_limit(elevation)
        if depth <= limit:
            said.append(f"Your well's water is {depth:g} ft down: within a surface pump's reach (about {limit:.0f} ft "
                        f"where you are), so a pitcher pump, a jet pump or a primed salvaged pump at the top can lift "
                        f"it, about {ws.by_hand_gpm(depth):.1f} gallons a minute by hand.")
        else:
            said.append(f"Your well's water is {depth:g} ft down: beyond any surface pump (about {limit:.0f} ft where "
                        f"you are), so the pump goes down to it: a submersible, or a deep-well hand pump at about "
                        f"{ws.by_hand_gpm(depth):.1f} gallons a minute by hand.")
    else:
        measure.append("how far down your well's water stands")
    fall, flow = records.get("creek_fall_ft"), records.get("creek_gpm")
    if fall and flow:
        take = flow * hydro_power.SHARE
        kind = "wheel" if fall < 10 else "cups"
        power = hydro_power.watts(take, fall * (1 - hydro_power.MAX_LOSS), kind)
        lifted = ws.ram_pump(take, fall, RAM_LIFT_FT) * 60 * 24
        said.append(f"Your creek ({fall:g} ft of fall, {flow:g} gallons a minute): half of it through a homemade "
                    f"{'water wheel' if kind == 'wheel' else 'cup wheel'} gives about {power:,.0f} W day and night, "
                    f"about {hydro_power.kwh_a_day(power):.1f} kWh a day; or a ram pump sends about {lifted:,.0f} "
                    f"gallons a day {RAM_LIFT_FT:g} ft up with no power at all.")
    elif fall:
        said.append(f"Your creek falls {fall:g} ft: enough for a ram pump or power once its flow is known.")
        measure.append("your creek's flow in its driest month (time a 5-gallon bucket filling)")
    else:
        measure.append("your creek's fall and flow (if you have one)")
    wind = records.get("average_wind_mph")
    if wind:
        if wind < WIND_WORTH_MPH:
            said.append(f"Your wind averages {wind:g} mph: below about {WIND_WORTH_MPH:g} a homemade windmill makes "
                        f"little, so the sun or the creek is the better bet.")
        else:
            month = wd.month_kwh(ROTOR_FT, wind, elevation_ft=elevation)
            said.append(f"Your wind averages {wind:g} mph: a {ROTOR_FT:g} ft homemade rotor on a tall enough tower "
                        f"would put about {month:.0f} kWh a month into a battery.")
    else:
        measure.append("your average wind (an anemometer, or your area's wind map)")
    if roof_sqft:
        said.append(f"Your {roof_sqft:,.0f} sq ft roof catches about {ws.roof_gallons(roof_sqft, 1):,.0f} gallons from "
                    f"each inch of rain.")
    else:
        measure.append("the roof you'd catch rain from, in square feet")
    if not said:
        said.append("I don't know your land yet, so here's what I can already say.")
    rise = solar_heat.rise_f(40, solar_heat.BATCH_GLASS_SQFT)
    said.append(f"And the sun: an old water heater's tank in a glazed box warms 40 gallons about {rise:.0f}°F on a "
                f"clear summer day.")
    if measure:
        said.append("To say more, tell me " + (", ".join(measure[:-1]) + " and " + measure[-1] if len(measure) > 1
                                                else measure[0]) + ".")
    return " ".join(said)


def say(context) -> str:
    """His land's options from his own records (core/improvise.land_records, `water.roof_sqft`)."""
    from core import improvise

    roof = 0.0
    try:
        from core import person_settings

        roof = float(person_settings.get(context, "water.roof_sqft", 0) or 0)
    except (TypeError, ValueError, AttributeError):
        roof = 0.0
    return land_options(improvise.land_records(context), roof)
