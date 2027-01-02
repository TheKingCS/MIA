"""
core.unit_conversion
======================

The unit converter's tables and math (moved from
modules/toolbox/calculators/unit_converter.py so the web Toolbox and the
convert_units voice tool can use them without Qt; the module re-exports
them). Thirteen categories (length, area, volume, weight, temperature,
speed, pressure, energy, power, time, data storage, angle, fuel economy).

Each unit maps to a (to_base, from_base) function pair, where "base" is
that category's reference unit. Converting A -> B goes through the base:
to_base(value_in_A), then from_base(that) for B. That covers pure ratios,
offsets (temperature) and reciprocals (mpg vs L/100km) the same way.

Pure logic: no I/O.
"""

from __future__ import annotations

from typing import Optional


def _linear(factor: float):
    """Pure logic. A unit that's a fixed multiple of its category's base: (to base, from base)."""
    return (lambda v: v * factor, lambda v: v / factor)


LENGTH_UNITS = {
    "Meters (m)": _linear(1.0),
    "Feet (ft)": _linear(0.3048),
    "Yards (yd)": _linear(0.9144),
    "Inches (in)": _linear(0.0254),
    "Centimeters (cm)": _linear(0.01),  # sweep 184: "how many inches is 30 cm" had no unit to find
    "Millimeters (mm)": _linear(0.001),
    "Kilometers (km)": _linear(1000.0),
    "Miles (mi)": _linear(1609.344),
}

WEIGHT_UNITS = {
    "Kilograms (kg)": _linear(1.0),
    "Pounds (lb)": _linear(0.45359237),
    "Grams (g)": _linear(0.001),
    "Ounces (oz)": _linear(0.028349523125),
    "US Tons (ton)": _linear(907.18474),  # the short ton, 2,000 lb (sweep 614: "how many pounds in a ton")
}

# US customary volume/cooking measurements. Base unit is liters. All
# factors derive from the exact US gallon <-> liter conversion (1 gal
# = 3.785411784 L, NIST Handbook 44) down through the standard US
# liquid-volume hierarchy (1 gal = 4 qt = 8 pt = 16 cup = 128 fl oz =
# 256 tbsp = 768 tsp), so every unit here stays exactly consistent
# with every other, not just with liters.
VOLUME_UNITS = {
    "Liters (L)": _linear(1.0),
    "Milliliters (mL)": _linear(0.001),
    "US Gallons (gal)": _linear(3.785411784),
    "US Quarts (qt)": _linear(0.946352946),
    "US Pints (pt)": _linear(0.473176473),
    "US Cups (cup)": _linear(0.2365882365),
    "US Fluid Ounces (fl oz)": _linear(0.0295735295625),
    "US Tablespoons (tbsp)": _linear(0.01478676478125),
    "US Teaspoons (tsp)": _linear(0.00492892159375),
    "Cubic Feet (ft\u00b3)": _linear(28.316846592),  # exact: 12 in cubed (sweep 614: "gallons in a cubic foot")
}

TEMPERATURE_UNITS = {
    "Celsius (°C)": (lambda c: c, lambda c: c),
    "Fahrenheit (°F)": (lambda f: (f - 32) * 5 / 9, lambda c: c * 9 / 5 + 32),
    "Kelvin (K)": (lambda k: k - 273.15, lambda c: c + 273.15),
}

AREA_UNITS = {
    "Square Meters (m²)": _linear(1.0),
    "Square Feet (ft²)": _linear(0.09290304),
    "Square Yards (yd²)": _linear(0.83612736),
    "Acres": _linear(4046.8564224),
    "Hectares": _linear(10000.0),
    "Square Kilometers (km²)": _linear(1_000_000.0),
    "Square Miles (mi²)": _linear(2_589_988.110336),
}

SPEED_UNITS = {
    "Meters/Second (m/s)": _linear(1.0),
    "Kilometers/Hour (km/h)": _linear(1000.0 / 3600.0),
    "Miles/Hour (mph)": _linear(0.44704),
    "Feet/Second (ft/s)": _linear(0.3048),
    "Knots (kn)": _linear(1852.0 / 3600.0),
}

PRESSURE_UNITS = {
    "Pascals (Pa)": _linear(1.0),
    "Kilopascals (kPa)": _linear(1000.0),
    "Bar": _linear(100_000.0),
    "PSI": _linear(6894.757293168),
    "Atmospheres (atm)": _linear(101_325.0),
    "mmHg": _linear(133.322387415),
}

ENERGY_UNITS = {
    "Joules (J)": _linear(1.0),
    "Kilojoules (kJ)": _linear(1000.0),
    "Calories (cal)": _linear(4.184),
    "Kilocalories (kcal)": _linear(4184.0),
    "Watt-hours (Wh)": _linear(3600.0),
    "Kilowatt-hours (kWh)": _linear(3_600_000.0),
    "BTU": _linear(1055.05585262),
}

POWER_UNITS = {
    "Watts (W)": _linear(1.0),
    "Kilowatts (kW)": _linear(1000.0),
    "Horsepower (hp)": _linear(745.6998715822702),
    "BTU/Hour": _linear(1055.05585262 / 3600.0),
}

TIME_UNITS = {
    "Seconds (s)": _linear(1.0),
    "Minutes (min)": _linear(60.0),
    "Hours (hr)": _linear(3600.0),
    "Days": _linear(86400.0),
    "Weeks": _linear(604800.0),
}

# Binary (1024-based) interpretation, matching how an OS reports file/
# storage sizes — not the decimal (1000-based) interpretation drive
# manufacturers use for marketed capacity.
DATA_STORAGE_UNITS = {
    "Bytes (B)": _linear(1.0),
    "Kilobytes (KB)": _linear(1024.0),
    "Megabytes (MB)": _linear(1024.0 ** 2),
    "Gigabytes (GB)": _linear(1024.0 ** 3),
    "Terabytes (TB)": _linear(1024.0 ** 4),
}

ANGLE_UNITS = {
    "Degrees (°)": _linear(1.0),
    "Radians (rad)": _linear(180.0 / 3.14159265358979323846),
    "Gradians (grad)": _linear(0.9),
}

# Fuel economy doesn't fit a pure ratio: mpg and L/100km are inversely
# related (a more efficient vehicle has a HIGHER mpg but a LOWER
# L/100km), not proportionally related. The (to_base, from_base) model
# doesn't require linearity though — it just requires a function pair —
# so this works the same way temperature's offset-based conversion does.
# Base unit: kilometers per liter (km/L).
_MPG_TO_KM_PER_L = 1.609344 / 3.785411784  # 1 mile / 1 US gallon, in km / L


def _l_per_100km_to_base(l_per_100km: float) -> float:
    """Pure logic. Litres per 100 km as km per litre (fuel economy's base)."""
    return 100.0 / l_per_100km


def _base_to_l_per_100km(km_per_l: float) -> float:
    """Pure logic. Km per litre as litres per 100 km."""
    return 100.0 / km_per_l


FUEL_ECONOMY_UNITS = {
    "Kilometers/Liter (km/L)": _linear(1.0),
    "Miles/Gallon (mpg)": _linear(_MPG_TO_KM_PER_L),
    "Liters/100km (L/100km)": (_l_per_100km_to_base, _base_to_l_per_100km),
}

UNIT_CATEGORIES = {
    "Length": LENGTH_UNITS,
    "Area": AREA_UNITS,
    "Volume": VOLUME_UNITS,
    "Weight": WEIGHT_UNITS,
    "Temperature": TEMPERATURE_UNITS,
    "Speed": SPEED_UNITS,
    "Pressure": PRESSURE_UNITS,
    "Energy": ENERGY_UNITS,
    "Power": POWER_UNITS,
    "Time": TIME_UNITS,
    "Data Storage": DATA_STORAGE_UNITS,
    "Angle": ANGLE_UNITS,
    "Fuel Economy": FUEL_ECONOMY_UNITS,
}


def convert(category: str, from_unit: str, to_unit: str, value: float) -> float:
    """Convert `value` in `from_unit` to `to_unit`, both within `category`."""
    units = UNIT_CATEGORIES[category]
    to_base, _ = units[from_unit]
    _, from_base = units[to_unit]
    return from_base(to_base(value))


def resolve_unit_key(units: dict, text: str) -> Optional[str]:
    """Matches free-form unit text (as an LLM tool call would send it,
    e.g. 'miles' or 'mi') against one of `units`' exact display-string
    keys (e.g. 'Miles (mi)') — core.application.py's convert_units
    Assistant action needs this since the model can't be expected to
    know these exact key strings verbatim. Matches the name part before
    the parenthesis, the abbreviation inside it, or a substring of the
    name part, case-insensitively: a whole name, abbreviation or plural
    first, a part of a name only after ("grams" is Grams, never
    Kilograms), and the aliases people say ("f", "c", "lbs")."""
    text = " ".join(text.strip().lower().split())
    text = _ALIASES.get(text, text)
    parts = []
    for key in units:
        paren_start = key.find("(")
        name_part = (key[:paren_start] if paren_start != -1 else key).strip().lower()
        abbrev_part = key[paren_start + 1 : key.find(")")].strip().lower() if paren_start != -1 else ""
        parts.append((key, name_part, abbrev_part))
    # a whole name or abbreviation first, a plural or singular as the same, and only then a part of a name: "grams"
    # is never Kilograms, "f" never Feet (the Fable review, 2026-11-25)
    for key, name_part, abbrev_part in parts:
        if text in (name_part, abbrev_part, abbrev_part.lstrip("\u00b0")) or text.rstrip("s") == name_part.rstrip("s"):
            return key
    for key, name_part, _abbrev in parts:
        if text in name_part:
            return key
    return None


# what people say for a unit that the names don't hold ("f" and "c" for the temperatures)
_ALIASES = {"f": "fahrenheit", "degrees f": "fahrenheit", "deg f": "fahrenheit", "c": "celsius", "degrees c": "celsius",
            "deg c": "celsius", "centigrade": "celsius", "k": "kelvin", "gram": "grams", "g": "grams", "lb": "pounds",
            "lbs": "pounds", "pound": "pounds", "ounce": "ounces", "foot": "feet", "inch": "inches",
            "square foot": "square feet", "cubic foot": "cubic feet", "ton": "us tons", "tons": "us tons"}  # "foot" was no unit (a sweep, 2026-12-02)
