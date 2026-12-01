"""
core.heat_cost
================

"What's the cheapest way to heat my house?" worked out in code (a live sweep, 2026-12-01: the model said "Third one?
Natural gas." and once nothing at all; Zac's goal: self-sufficiency and off-grid living). Each fuel's cost for a
million BTU of heat delivered into the house, cheapest first:

- **The fuels** (`FUELS`): each one's heat in a unit (a therm of natural gas 100,000 BTU, a gallon of propane 91,500,
  a gallon of heating oil 138,500, a kWh 3,412, a cord of seasoned hardwood about 20 million, a ton of pellets about
  16.4 million: the US EIA's and the US Forest Service's figures), the share a typical modern appliance turns into
  heat (a condensing furnace 95%, an oil boiler 85%, a baseboard heater 100%, a heat pump about 2.5 times its power
  over a winter, less in hard cold, an EPA-certified wood stove 70%, a pellet stove 80%), and a typical late-2026 US
  price (`price` in each), said as typical.
- **His prices** where MIA has them: his electric rate from his bills and meter (core/utility_bills, only when it's a
  sensible rate), and any he's told her (`heat.price.<fuel>`, his own setting, set by "propane is $2.60 a gallon
  here": `price_said` places the fuel by its unit, and a price outside `PRICE_RANGE` is asked about, never kept).

`rows(context)` is the comparison; `say(context)` answers, and says that wood he cuts himself costs only his time and
saw fuel, the off-grid answer when he has the trees.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Optional

from core.logger import get_logger

log = get_logger(__name__)


@dataclass(frozen=True)
class Fuel:
    """One way to heat: its id, name, unit, BTU in a unit, the share an appliance delivers, and a typical price."""
    id: str
    name: str
    unit: str
    btu: float
    efficiency: float
    price: float


FUELS = (
    Fuel("natural_gas", "natural gas (95% furnace)", "therm", 100_000, 0.95, 1.50),
    Fuel("propane", "propane (95% furnace)", "gallon", 91_500, 0.95, 2.80),
    Fuel("heating_oil", "heating oil (85% boiler)", "gallon", 138_500, 0.85, 3.80),
    Fuel("electric", "electric baseboard or space heaters", "kWh", 3_412, 1.00, 0.17),
    Fuel("heat_pump", "a heat pump (about 2.5 times its power over a winter)", "kWh", 3_412, 2.50, 0.17),
    Fuel("wood", "bought firewood (EPA wood stove, 70%)", "cord", 20_000_000, 0.70, 250.0),
    Fuel("pellets", "wood pellets (pellet stove, 80%)", "ton", 16_400_000, 0.80, 350.0),
)
PRICE_KEY = "heat.price."


def cost_per_mmbtu(fuel: Fuel, price: float) -> float:
    """Pure logic. What a million BTU of delivered heat costs at that price."""
    return price / (fuel.btu * fuel.efficiency) * 1_000_000


def _his_price(context, fuel: Fuel) -> Optional[float]:
    """His own price for a fuel: one he's told MIA, or (for electricity) the rate from his bill and meter."""
    try:
        from core import person_settings

        said = person_settings.get(context, PRICE_KEY + fuel.id, None)
        if said not in (None, ""):
            return float(said)
    except (TypeError, ValueError, AttributeError):
        pass
    if fuel.unit == "kWh":
        try:
            from core import utility_bills

            budget = getattr(context, "budget", None)
            bills = utility_bills.monthly(budget.all_expenses() if budget is not None else [], "electric")
            if bills:
                latest = max(bills)
                used = utility_bills.kwh_used(context, latest)
                if used and utility_bills.RATE_SENSE[0] <= bills[latest] / used <= utility_bills.RATE_SENSE[1]:
                    return bills[latest] / used
        except Exception:  # noqa: BLE001 - the typical rate stands
            log.exception("Heat cost: his electric rate couldn't be read")
    return None


def rows(context) -> list[dict]:
    """Each way to heat, cheapest first: [{id, name, unit, price, mine, per_mmbtu}]."""
    out = []
    for fuel in FUELS:
        mine = _his_price(context, fuel)
        price = mine if mine is not None else fuel.price
        out.append({"id": fuel.id, "name": fuel.name, "unit": fuel.unit, "price": price, "mine": mine is not None,
                    "per_mmbtu": round(cost_per_mmbtu(fuel, price), 2)})
    return sorted(out, key=lambda r: r["per_mmbtu"])


def say(context) -> str:
    """For "what's the cheapest way to heat my house?": each way's cost for a million BTU of heat, cheapest first,
    at his prices where he has them and typical ones said as typical; then wood he cuts himself."""
    from core.region import money

    got = rows(context)
    parts = [f"{r['name']} {money(r['per_mmbtu'])} (at {money(r['price'])} a {r['unit']}"
             + ("" if r["mine"] else ", typical") + ")" for r in got]
    said = ("For a million BTU of heat delivered into the house, cheapest first: " + "; ".join(parts) + ". A typical "
            "house in a cold winter uses 40 to 80 million BTU.")
    if not any(r["mine"] for r in got):
        said += (" These are typical US prices: tell me yours (\"propane is $2.60 a gallon here\", \"I pay $200 a "
                 "cord\") and I'll redo it.")
    return said + (" Wood you cut from your own land costs only your time, saw fuel and a chain: the off-grid answer, "
                   "if you have the trees and a good stove.")


def _money_plain(value: float) -> str:
    """An amount in his currency (core/region.money)."""
    from core.region import money

    return money(value)


def set_price(context, fuel_id: str, price: float) -> str:
    """Keeps his price for a fuel (`heat.price.<fuel>`) and says the comparison again."""
    from core import person_settings
    from core.region import money

    fuel = next((f for f in FUELS if f.id == fuel_id), None)
    if fuel is None:
        return "Which fuel? Natural gas, propane, heating oil, electric, wood or pellets."
    low, high = PRICE_RANGE.get(fuel.id, (0.0, 10_000.0))
    if not low <= float(price) <= high:
        return (f"{_money_plain(float(price))} a {fuel.unit} for {fuel.name.split(' (')[0]} doesn't look right; "
                f"it's usually between {_money_plain(low)} and {_money_plain(high)}. Say it again?")
    person_settings.put(context, PRICE_KEY + fuel.id, float(price))
    return f"Kept: {fuel.name.split(' (')[0]} at {money(float(price))} a {fuel.unit}. " + say(context)


# each fuel's unit, the words that name it, and a sensible price range for that unit (a typo or a gasoline price is
# refused, never kept)
_BY_UNIT = {"therm": "natural_gas", "ccf": "natural_gas", "kwh": "electric", "cord": "wood", "ton": "pellets"}
_SAID_FUEL = {"propane": r"propane|lp", "heating_oil": r"heating oil|fuel oil|oil", "natural_gas": r"natural gas",
              "wood": r"(?:fire)?wood|a cord", "pellets": r"pellets?", "electric": r"electricity|power|electric"}
PRICE_RANGE = {"natural_gas": (0.3, 6.0), "propane": (0.8, 8.0), "heating_oil": (1.0, 9.0), "electric": (0.03, 1.0),
               "heat_pump": (0.03, 1.0), "wood": (50.0, 900.0), "pellets": (150.0, 900.0)}


def price_said(words: str) -> Optional[tuple]:
    """Pure logic. (fuel id, price) from "propane is $2.60 a gallon here", "I pay $200 a cord", "pellets run $340 a
    ton", "electricity is $0.15 a kWh", or None. The fuel must fit the unit: a gallon is propane's or heating oil's
    (named), never gasoline's ("$5 a gallon for gas"); a ton is pellets' only when pellets are named (never hay or
    feed); a face or half cord, or kindling, is never a cord."""
    import re

    said = str(words or "").lower()
    if re.search(r"\b(?:gas station|gasoline|diesel|kindling|face cord|half cord|rick|hay|feed)\b", said) or \
            re.search(r"\bgas\b(?! company| bill)", said) and "natural gas" not in said:
        return None
    found = re.search(r"\$\s?(\d+(?:\.\d+)?)\s*(?:a|per|/)\s*(gallon|gal|therm|ccf|cord|ton|kwh)\b", said)
    after = re.search(r"\b(?:a|per|one) (gallon|therm|cord|ton|kwh)\b(?: of [a-z ]+?)? (?:is|costs?|runs?|goes for) "
                      r"(?:about |around )?\$\s?(\d+(?:\.\d+)?)\b", said)  # "a ton of pellets is $340"
    if found:
        price, unit = float(found.group(1)), found.group(2)
    elif after:
        price, unit = float(after.group(2)), after.group(1)
    else:
        return None
    named = [fuel for fuel, pattern in _SAID_FUEL.items() if re.search(rf"\b(?:{pattern})\b", said)]
    if unit in ("gallon", "gal"):
        fuel = next((f for f in named if f in ("propane", "heating_oil")), None)
    elif unit == "ton":
        fuel = "pellets" if "pellets" in named else None
    else:
        fuel = _BY_UNIT[unit]
        if named and fuel not in named and not (fuel == "wood" and "wood" in named):
            fuel = None if any(f != fuel for f in named) else fuel
    return (fuel, price) if fuel else None


def _price_tool(context, arguments: dict) -> str:
    """Tool set_heat_price: his price for a fuel, from his words (`price_said`) or fuel and price, kept; anything it
    can't place is asked about, never guessed."""
    said = price_said(str(arguments.get("question") or ""))
    if said is not None:
        return set_price(context, said[0], said[1])
    fuel, price = str(arguments.get("fuel") or "").strip().lower().replace(" ", "_"), arguments.get("price")
    if fuel and isinstance(price, (int, float)) and not isinstance(price, bool):
        return set_price(context, fuel, float(price))
    return ("Which fuel is that for, and a gallon of what? Like \"propane is $2.60 a gallon\", \"I pay $200 a cord\" or "
            "\"electricity is $0.15 a kWh\".")


def _tool(context, arguments: dict) -> str:
    """Tool heat_cost: the comparison (read only)."""
    return say(context)


def register_heat_cost_actions(registry) -> None:
    """Registers heat_cost (the cheapest way to heat, read only) and set_heat_price (his own price for a fuel)."""
    from core.assistant_actions import AssistantAction

    registry.register(AssistantAction(
        name="heat_cost", domain="power",
        description="The cheapest way to heat a house: each fuel's cost for a million BTU of heat delivered (natural "
                    "gas, propane, heating oil, electric, heat pump, firewood, pellets), at his prices or typical ones.",
        parameters={"type": "object", "properties": {}, "required": []}, handler=_tool,
        trigger_phrases=("cheapest way to heat", "cheapest heat", "cost to heat", "heating costs", "compare heating",
                         "cheapest heating"),
    ))
    registry.register(AssistantAction(
        name="set_heat_price", domain="power",
        description="Keep his own price for a heating fuel (propane or heating oil a gallon, natural gas a therm, "
                    "electricity a kWh, firewood a cord, pellets a ton) for the heat comparison.",
        parameters={"type": "object", "properties": {
            "question": {"type": "string", "description": "his words saying the price"},
            "fuel": {"type": "string", "description": "natural_gas, propane, heating_oil, electric, wood or pellets"},
            "price": {"type": "number", "description": "his price per therm, gallon, kWh, cord or ton"}},
            "required": []},
        handler=_price_tool, prompt_arg="question",
        trigger_phrases=("a gallon for propane", "a cord for firewood", "pay for propane", "propane costs",
                         "a ton of pellets"),
    ))
