"""
core.inventions
=================

Homestead tech from his own ideas (docs/future/HOMESTEAD_TECH_PLAN.md; Zac, 2026-11-30, sending a sketch of a
collapsible per-plant greenhouse: "I want to be able to send MIA pictures like this and brainstorm, design and build
hardware and software for all kinds of homestead tech ... affordable and efficient smart tech"). An invention goes
idea, brainstorm, design, build, running; every fact in it (parts, prices, pins, wiring, power, code) is worked out
here from core/tech_blocks.py, and the model only phrases it.

- **The record** (`Invention`, `InventionBook`, the household's `inventions.json`; written through atomic_write_text
  so "undo that" works): its name, his need in his words, what MIA read from his sketch (`sketch_words`) and the
  sketch's file kept beside it in `inventions/` (his picture, kept because he sent it to keep), the blocks and how
  many of each, the rules' numbers, the stage, his notes.
- **Brainstorm** (`brainstorm`, pure logic): the blocks his words and his sketch's words point to
  (tech_blocks.blocks_for), with what every design needs (the board and power) and drip line where there's water;
  the cheaper or simpler choices beside them (a wax-cylinder opener instead of a motor; solar where there's no
  outlet); and the questions only he can answer (how many plants, a tank above or below them, an outlet nearby).
- **Design** (`design`, pure logic over the blocks): the parts list with a typical price each and the total (an
  estimate as of tech_blocks.PRICES_AS_OF, never a quote or an order), the ESP32's pins (tech_blocks.allocate, so a
  design that doesn't fit one board is said), the wiring, the power budget (`power_budget`: amps on each rail and
  whether the supply covers them, the watt-hours a day for solar), the firmware (`firmware`: a whole sketch with the
  rules in it), what to know, and the build steps.
- **The rules** (`RULES`, his numbers in `Invention.rules`): the fan on over `fan_above` °C; the coop door open
  when daylight passes `door_open_light`% and shut `door_close_delay_minutes` after it falls under
  `door_close_light`% (so the late hens are in), and shut at power-up (after a power cut at night the door's place
  isn't known, and shut is the safe one); water a zone when its soil is under `water_below`% for
  `water_seconds`, at most every `water_gap_minutes`, never with the water tank low; feed `dose_ml` during a watering
  every `dose_days`, never with the fertilizer tank low; open the cover over `open_above` °C and close it under
  `close_below`. Relays switch through RELAY_ON and RELAY_OFF (LOW and HIGH for most relay boards), each pin set off
  before it's made an output, so nothing switches on at power-up.
- **Why those blocks** (`why_ideas`): for "why?" after a brainstorm, the words of his that picked each block and
  what came along because the design needs it.
- **Built step by step** (`mission_steps`, `make_mission`, the action `invention.mission`): its build as a mission
  in Missions, the parts ordered, printed, each build step, then connected and watched, ticked off as he goes.
- **On the bench** (`project_files`): the design as a PlatformIO project (platformio.ini, src/main.cpp,
  src/secrets.h left for his Wi-Fi), the way core/esp32_lab.py writes a lab; flashing stays his to do.
- **Connected to MIA** (`connect`, POST /api/inventions/connect): each reading made a Lab sensor of his own, so the
  Lab graphs it and its findings notice it; the keys shown once in a secrets.h to paste, never kept; the firmware
  then sends each reading once a minute (`REPORT`).
- **Said when it needs him** (`findings`, through the daily check `unusual`): a tank low, a system gone quiet, a
  coop door still open at night, each once a day (the door once a night).
- **Its own screen** (`panel`): once connected, a live panel laid out from its blocks: each reading in words with its
  last day as a trend line, the cover's and the door's state, whether it's been heard from, and what needs him (a
  tank low, gone quiet). Every system built here gets one the same way.
- **Printed parts** (`PRINTS`, `printables`): the print catalog's items at the sizes a design needs (the board's
  box and standoffs, the sensor's box, the cover's film clips), each made with the catalog's Make It
  (printcatalog.make).
"""

from __future__ import annotations

import json
import math
import uuid
from dataclasses import asdict, dataclass, field
from datetime import datetime, timedelta
from pathlib import Path
from typing import Optional

from core.at_rest import open_text
from core.atomic_write import atomic_write_text
from core.logger import get_logger
from core.tech_blocks import BLOCKS, PRICES_AS_OF, allocate, blocks_for

log = get_logger(__name__)

STAGES = ("idea", "designing", "building", "running")
RULES = {"water_below": 35, "water_seconds": 60, "water_gap_minutes": 120, "dose_days": 7, "dose_ml": 20,
         "open_above": 27, "close_below": 22, "fan_above": 30, "door_open_light": 30, "door_close_light": 10,
         "door_close_delay_minutes": 25}
# The most of each block one design holds (one board, one set of rules): a cover, a door, a fan and a dosing pump are
# each one; soil sensors are bounded by the board's six ADC1 pins (`ANALOG_PINS`).
MAX_COUNT = {"track_motor": 1, "vent_servo": 1, "coop_door": 1, "fan": 1, "dosing_pump": 1, "air_temp": 1,
             "daylight": 1, "controller": 1, "power_12v": 1, "power_solar": 1, "tank_level": 2, "water_valve": 8,
             "water_pump": 8, "soil_moisture": 6, "drip_line": 64, "wax_opener": 64}
# Each rule's sensible range: never a negative time, a dose too long for the board's clock, or an impossible number.
RULE_LIMITS = {"water_below": (5, 90), "water_seconds": (5, 900), "water_gap_minutes": (10, 1440),
               "dose_days": (1, 30), "dose_ml": (1, 500), "open_above": (5, 45), "close_below": (0, 40),
               "fan_above": (10, 50), "door_open_light": (5, 95), "door_close_light": (1, 80),
               "door_close_delay_minutes": (0, 120)}


def check(blocks: dict, rules: dict) -> None:
    """Pure logic. ValueError for a design that can't be built safely: an unknown block, more of one than a design
    holds (`MAX_COUNT`), more analog sensors than the board's six ADC1 pins, a valve and a pump both (the firmware
    drives one), a pump with no tank float (it would run dry), dosing with nothing to dose into, a track motor and a
    servo both (one cover), a rule out of its range (`RULE_LIMITS`), or a pair of rules that would chase each other
    (open at or below close, the door's light levels crossed)."""
    unknown = [k for k in blocks if k not in BLOCKS]
    if unknown:
        raise ValueError(f"No block called {', '.join(unknown)}.")
    for b, c in blocks.items():
        if c > MAX_COUNT.get(b, 8):
            raise ValueError(f"One design holds at most {MAX_COUNT.get(b, 8)} of {BLOCKS[b].name.lower()}.")
    analog = sum(c for b, c in blocks.items() if "analog" in BLOCKS[b].needs)
    if analog > 6:
        raise ValueError("One ESP32 reads six analog sensors at most: let one soil sensor watch two or three plants "
                         "in the same bed, or use a second board.")
    if blocks.get("water_valve") and blocks.get("water_pump"):
        raise ValueError("A valve or a pump waters it, not both: a valve from a tank above the plants, a pump from "
                         "one below.")
    if blocks.get("water_pump") and not blocks.get("tank_level"):
        raise ValueError("A pump needs a tank float, so it never runs dry: add Tank low (float switch).")
    if blocks.get("dosing_pump") and not (blocks.get("water_valve") or blocks.get("water_pump")):
        raise ValueError("The fertilizer is dosed into the water as it runs: add a water valve or pump.")
    if blocks.get("track_motor") and blocks.get("vent_servo"):
        raise ValueError("One cover moves one way: a track motor or a servo, not both.")
    for key, value in (rules or {}).items():
        low, high = RULE_LIMITS.get(key, (None, None))
        if low is not None and not (low <= value <= high):
            raise ValueError(f"{key.replace('_', ' ').capitalize()} goes from {low:g} to {high:g}.")
    merged = {**RULES, **(rules or {})}
    if merged["open_above"] < merged["close_below"] + 2:
        raise ValueError("Open above must be at least 2 °C over close below, or the cover would open and shut all day.")
    if merged["door_open_light"] < merged["door_close_light"] + 5:
        raise ValueError("The door's open light must be at least 5 over its close light, or it would open and shut "
                         "at dusk.")


HOURS_A_DAY_ON = {"water_valve": 0.5, "water_pump": 0.5, "dosing_pump": 0.05, "vent_servo": 0.1, "track_motor": 0.05,
                  "controller": 24.0, "coop_door": 0.02, "fan": 4.0}


@dataclass
class Invention:
    """One idea of his on its way to running on the homestead (see the module docstring): where it came from
    (`made_from`), and once connected to MIA the Lab sensors its readings feed (`sensor_ids`)."""
    invention_id: str
    name: str
    need: str = ""
    sketch_words: str = ""
    sketch_file: str = ""
    blocks: dict = field(default_factory=dict)  # block id -> how many
    rules: dict = field(default_factory=dict)  # his numbers over RULES
    stage: str = "idea"
    notes: str = ""
    created_at: str = ""
    made_from: str = "words"  # "sketch" or "words": where the idea came from
    sensor_ids: list = field(default_factory=list)  # the Lab sensors its readings feed, once connected
    connected_keys: list = field(default_factory=list)  # their secrets.h names: only these are reported


class InventionBook:
    """The household's inventions (`inventions.json`), their sketches in `inventions/` beside it."""

    # DEC-0173: an invention comes from his words or his sketch (`made_from`); its design is computed from the blocks.
    EPISTEMIC = {"record": Invention, "source": "made_from", "at": "created_at", "how": "computed"}

    def __init__(self, context, data_dir: Optional[Path] = None) -> None:
        """Remembers where they live; reads nothing until asked (cheap at boot)."""
        self.context = context
        self.data_dir = Path(data_dir or getattr(context, "home_dir", None) or ".")
        self.path = self.data_dir / "inventions.json"
        self.inventions: list[Invention] = []
        self._load()

    def _load(self) -> None:
        """Reads the file (an unreadable one starts empty, logged)."""
        try:
            raw = json.loads(open_text(self.path)) if self.path.exists() else []
        except Exception:  # noqa: BLE001
            log.exception("Couldn't read the inventions")
            raw = []
        names = set(Invention.__dataclass_fields__)
        self.inventions = [Invention(**{k: v for k, v in r.items() if k in names}) for r in raw
                           if isinstance(r, dict) and r.get("invention_id") and r.get("name")]

    def _save(self) -> None:
        """Writes the file (atomic_write_text: undoable)."""
        self.data_dir.mkdir(parents=True, exist_ok=True)
        atomic_write_text(self.path, json.dumps([asdict(i) for i in self.inventions], indent=1))

    def get(self, invention_id: str) -> Optional[Invention]:
        """One invention by id, or None."""
        return next((i for i in self.inventions if i.invention_id == invention_id), None)

    def named(self, words: str) -> Optional[Invention]:
        """The invention his words name (its whole name in them, or them in its name), the newest first."""
        said = " ".join(str(words or "").lower().split())
        for inv in sorted(self.inventions, key=lambda i: i.created_at, reverse=True):
            name = inv.name.lower()
            if said and (name in said or said in name):
                return inv
        return None

    def add(self, name: str, need: str = "", sketch_words: str = "", sketch_file: str = "",
            plants: int = 1) -> Invention:
        """A new idea, its blocks from the brainstorm (each per-plant block one a plant). ValueError without a name."""
        name = " ".join(str(name or "").split())[:80]
        if not name:
            raise ValueError("An invention needs a name.")
        idea = brainstorm(need, sketch_words, plants)
        inv = Invention(invention_id=uuid.uuid4().hex[:10], name=name, need=need.strip(), sketch_words=sketch_words,
                        sketch_file=sketch_file, blocks=dict(idea["blocks"]), rules={}, stage="idea",
                        created_at=datetime.now().isoformat(timespec="seconds"),
                        made_from="sketch" if sketch_file else "words")
        self.inventions.append(inv)
        self._save()
        return inv

    def update(self, invention_id: str, **fields) -> Invention:
        """Changes an invention's fields (blocks and rules checked by `check`; its sensors set by `connect`).
        ValueError for one not there or a bad value."""
        inv = self.get(invention_id)
        if inv is None:
            raise ValueError("That invention isn't there.")
        if "blocks" in fields:
            try:
                blocks = {str(k): int(v) for k, v in dict(fields["blocks"]).items() if int(v) > 0}
            except (TypeError, ValueError, OverflowError):
                raise ValueError("Each block's count is a whole number.") from None
            fields["blocks"] = blocks
        if "rules" in fields:
            try:
                rules = {k: float(v) for k, v in dict(fields["rules"]).items() if k in RULES}
            except (TypeError, ValueError):
                raise ValueError("Each rule is a number.") from None
            fields["rules"] = {**inv.rules, **rules}
        if "blocks" in fields or "rules" in fields:
            check(fields.get("blocks", inv.blocks), fields.get("rules", inv.rules))
        if "stage" in fields and fields["stage"] not in STAGES:
            raise ValueError(f"A stage is one of {', '.join(STAGES)}.")
        for key, value in fields.items():
            if key in ("name", "need", "notes", "stage", "blocks", "rules", "sketch_words", "sketch_file",
                       "sensor_ids", "connected_keys"):
                setattr(inv, key, value)
        self._save()
        return inv

    def delete(self, invention_id: str) -> None:
        """Removes an invention (its sketch file stays, for undo)."""
        self.inventions = [i for i in self.inventions if i.invention_id != invention_id]
        self._save()


# ------------------------------------------------------------------ brainstorm


def brainstorm(need: str, sketch_words: str = "", plants: int = 1) -> dict:
    """Pure logic. {blocks {id: count}, alternatives [{use, instead_of, why}], questions} from his words and his
    sketch's (see the module docstring); how many plants is asked only when plants are in it and he didn't say: a
    fan or a cover brings the air's temperature, a coop door brings daylight,
    dosing brings a water valve, daylight alone (driving nothing) is left out, each count held to `MAX_COUNT`, and soil
    sensors to the board's analog pins left (with a question saying how many plants each one watches)."""
    plants = max(1, int(plants or 1))
    found = blocks_for(f"{need} {sketch_words}")
    chosen = [b for b in found if b not in ("wax_opener", "water_pump")]  # offered, not assumed
    if "track_motor" in chosen and "vent_servo" in chosen:
        chosen.remove("vent_servo")  # a cover on a track is the track motor's
    if any(b in chosen for b in ("water_valve", "dosing_pump")):
        for need_too in ("water_valve", "soil_moisture", "tank_level", "drip_line"):
            if need_too not in chosen:
                chosen.append(need_too)
    if any(b in chosen for b in ("track_motor", "vent_servo", "fan")) and "air_temp" not in chosen:
        chosen.append("air_temp")
    if "coop_door" in chosen and "daylight" not in chosen:
        chosen.append("daylight")
    if "daylight" in chosen and "coop_door" not in chosen and not any(
            b in chosen for b in ("track_motor", "vent_servo")):
        chosen.remove("daylight")  # light alone drives nothing yet
    if any(BLOCKS[b].needs for b in chosen):
        chosen += ["controller", "power_12v"]
    counts = {}
    tanks = 1 + (1 if "dosing_pump" in chosen else 0)
    for b in chosen:
        per = BLOCKS[b].per
        counts[b] = min(plants if per == "plant" else tanks if per == "tank" else 1, MAX_COUNT.get(b, 8))
    if "soil_moisture" in counts:  # the board's six ADC1 pins, less any other analog sensor
        others = sum(c for b, c in counts.items() if b != "soil_moisture" and "analog" in BLOCKS[b].needs)
        counts["soil_moisture"] = min(counts["soil_moisture"], 6 - others)
    alternatives = []
    if "track_motor" in counts or "vent_servo" in counts:
        alternatives.append({"use": "wax_opener", "instead_of": "track_motor" if "track_motor" in counts else "vent_servo",
                             "why": "a wax-cylinder opener opens a hinged lid on heat with no power and nothing to "
                                    "wire; the motor is for a cover that slides, or when you want MIA to decide"})
    if "water_valve" in counts:
        alternatives.append({"use": "water_pump", "instead_of": "water_valve",
                             "why": "a pump if the tank sits lower than the plants, or the run is long; a valve "
                                    "costs less and uses less power when the tank is above them"})
    if "power_12v" in counts:
        alternatives.append({"use": "power_solar", "instead_of": "power_12v",
                             "why": "solar where there's no outlet: the power budget says if a 20 W panel covers it"})
    questions = ["How many plants (or zones) does it cover?"] if any(
        BLOCKS[b].per == "plant" for b in counts) and plants == 1 else []  # only when plants are in it and unsaid
    if "soil_moisture" in counts and plants > counts["soil_moisture"]:
        questions.append(f"One board reads {counts['soil_moisture']} soil sensors: for {plants} plants, one sensor "
                         f"watches about {math.ceil(plants / counts['soil_moisture'])} plants in the same bed. "
                         "Enough, or a second board?")
    if "water_valve" in counts:
        questions.append("Will the water tank sit above the plants (gravity, a valve) or below them (a pump)?")
    if "power_12v" in counts:
        questions.append("Is there an outlet near it, or should it run on solar?")
    if "track_motor" in counts:
        questions.append("How far does the cover travel, and does it slide along the hoop or hinge open?")
    return {"blocks": counts, "alternatives": alternatives, "questions": questions}


# ------------------------------------------------------------------ design


def _units(inv: Invention) -> list[tuple[str, int]]:
    """Pure logic. Each powered block's units in order: (block id, index), the ones that need pins."""
    return [(b, n) for b in BLOCKS if b in inv.blocks and BLOCKS[b].needs for n in range(inv.blocks[b])]


def rules_of(inv: Invention) -> dict:
    """Pure logic. The rules' numbers: his over RULES, each held to its range (`RULE_LIMITS`), so even a record
    written before the checks never makes a negative time or a clock overflow."""
    out = dict(RULES)
    for k, v in (inv.rules or {}).items():
        if k in RULES:
            try:
                low, high = RULE_LIMITS[k]
                out[k] = min(max(float(v), low), high)
            except (TypeError, ValueError):
                pass
    return out


def power_budget(inv: Invention) -> dict:
    """Pure logic. {rails {rail: amps at most}, supply_ok, wh_a_day, solar_ok}: everything that could run at once on
    each rail, against the 12 V supply (5 A) and the buck (3 A); and a day's watt-hours against a 20 W panel's about
    60 on a clear day."""
    rails: dict = {}
    wh = 0.0
    for b, count in inv.blocks.items():
        block = BLOCKS.get(b)
        if block is None or not block.rail:
            continue
        rails[block.rail] = round(rails.get(block.rail, 0.0) + block.amps * count, 2)
        volts = {"12V": 12.0, "5V": 5.0, "3V3": 3.3}[block.rail]
        wh += volts * block.amps * count * HOURS_A_DAY_ON.get(b, 0.0)
    supply_ok = rails.get("12V", 0.0) <= 5.0 and rails.get("5V", 0.0) + rails.get("3V3", 0.0) <= 3.0
    return {"rails": rails, "supply_ok": supply_ok, "wh_a_day": round(wh, 1), "solar_ok": wh <= 60}


def parts_list(inv: Invention) -> list[dict]:
    """Pure logic. Every part with how many and its typical price: [{part, block, count, each, total}]."""
    rows = []
    for b in BLOCKS:
        count = inv.blocks.get(b, 0)
        for name, price in BLOCKS[b].parts if count else ():
            rows.append({"part": name, "block": BLOCKS[b].name, "count": count, "each": price,
                         "total": round(price * count, 2)})
    return rows


def design(inv: Invention) -> dict:
    """The whole design (see the module docstring), with its readings and whether they're connected to MIA (then the
    firmware reports them), and the parts his printer can make for it (`printables`). ValueError when it won't fit
    one board, or can't be built safely (`check`)."""
    check(inv.blocks, {})
    units = _units(inv)
    pins = allocate([(f"{b}:{n}", BLOCKS[b].needs) for b, n in units])
    rows = parts_list(inv)
    wiring = []
    for b, n in units:
        block = BLOCKS[b]
        fill = {f"pin{i}": p for i, p in enumerate(pins[f"{b}:{n}"])}
        label = block.name + (f" {n + 1}" if inv.blocks[b] > 1 else "")
        wiring += [f"{label}: " + line.format(**fill) for line in block.wiring]
    notes = [note for b in BLOCKS if b in inv.blocks for note in BLOCKS[b].notes]
    new = [r["label"] for r in readings_of(inv) if inv.sensor_ids and r["key"] not in (inv.connected_keys or [])]
    if new:
        notes.insert(0, f"Reconnect it to MIA to send {', '.join(new)} too: until then the firmware sends only the "
                        "readings it has keys for.")
    budget = power_budget(inv)
    if not budget["supply_ok"]:
        notes.insert(0, "Everything at once draws more than the 12 V 5 A supply or the 3 A buck: the rules never run "
                        "the pump and the motor together, or use a 10 A supply.")
    return {"name": inv.name, "parts": rows, "cost": round(sum(r["total"] for r in rows), 2),
            "prices_as_of": PRICES_AS_OF, "pins": {k: v for k, v in pins.items()}, "wiring": wiring,
            "power": budget, "rules": rules_of(inv), "firmware": firmware(inv, pins, bool(inv.sensor_ids)),
            "notes": notes, "readings": readings_of(inv), "connected": bool(inv.sensor_ids),
            "prints": printables(inv),
            "steps": build_steps(inv)}


# The parts his printer can make for a design (core/print_catalog.py's items at these sizes): block -> (item, sizes,
# how many: "one", or "per" of the block's count times the number, why).
PRINTS = {
    "controller": (("enclosure", {"length": 110, "width": 75, "height": 40}, ("one", 1),
                    "a box for the ESP32 and the relay board (cable glands drilled where the wires come in)"),
                   ("spacer", {"height": 8, "diameter": 7}, ("one", 4), "standoffs to lift the boards off the box's "
                                                                          "floor")),
    "track_motor": (("film-clip", {"pipe": 23.4, "width": 25, "wall": 3, "opening": 100}, ("one", 6),
                     "clips holding the cover's plastic to a 3/4 in EMT hoop (change the pipe size to yours)"),),
    "air_temp": (("enclosure", {"length": 40, "width": 30, "height": 25}, ("one", 1),
                  "a small box for the DHT22: drill vent holes on the sides and keep it out of direct sun"),),
}


def printables(inv: Invention) -> list[dict]:
    """Pure logic. What his printer can make for it, from the print catalog: [{item, name, sizes, count, why}]."""
    from core.print_catalog import BY_ID

    out = []
    for b, rows in PRINTS.items():
        if b not in inv.blocks:
            continue
        for item_id, sizes, (_how, many), why in rows:
            item = BY_ID.get(item_id)
            if item is not None:
                out.append({"item": item_id, "name": item.name, "sizes": dict(sizes), "count": many, "why": why})
    return out


def build_steps(inv: Invention) -> list[str]:
    """Pure logic. The order to build it in: on the bench first, then outside."""
    steps = ["Wire the board and the relay board on the bench from the 5 V buck, and flash the firmware; watch the "
             "serial monitor say each reading."]
    if "soil_moisture" in inv.blocks:
        steps.append("Calibrate each soil sensor: its reading in dry air and in a glass of water go in the code.")
    if "dosing_pump" in inv.blocks:
        steps.append("Run the dosing pump 60 s into a measuring cup and set DOSE_ML_PER_S.")
    if "track_motor" in inv.blocks:
        steps.append("Fit the track and the cover, set the switches at the open and closed ends, and time a full "
                     "travel for TRAVEL_MS (add a second).")
    if any(b in inv.blocks for b in ("water_valve", "water_pump", "drip_line")):
        steps.append("Plumb the tank, the check valves, the valve and the drip line; run water by hand first and "
                     "look for leaks.")
    steps.append("Put the electronics in a sealed box with cable glands, then set it up outside and watch a day of "
                 "its rules on the serial monitor before leaving it.")
    return steps


def _code(block, n: int, pins: list) -> tuple[str, str]:
    """Pure logic. A block's globals and setup with its pins and number filled."""
    fill = {"n": n, **{f"pin{i}": p for i, p in enumerate(pins)}}
    return block.code_globals.format(**fill), block.code_setup.format(**fill)


REPORT = """#include <WiFi.h>
#include <HTTPClient.h>
#include "secrets.h"   // WIFI_NAME, WIFI_PASSWORD, MIA_URL and each reading's SENSOR_KEY_...: from Connect To MIA

unsigned long lastReport[16] = {0};

void reportToMia(int slot, const char* key, float value) {   // each reading at most once a minute
  if (isnan(value)) return;
  if (lastReport[slot] != 0 && millis() - lastReport[slot] < 60000) return;
  lastReport[slot] = millis();
  if (WiFi.status() != WL_CONNECTED) return;
  HTTPClient http;
  http.setConnectTimeout(2000);   // a PC that's off never holds up the rules for long
  http.setTimeout(2000);
  http.begin(MIA_URL);
  http.addHeader("Content-Type", "application/json");
  http.addHeader("X-Sensor-Key", key);
  http.POST(String("{\\"value\\": ") + String(value, 1) + "}");
  http.end();
}
"""


def readings_of(inv: Invention) -> list[dict]:
    """Pure logic. Each reading its firmware makes: [{var, label, unit, key}], in the firmware's order: `var` the
    sketch's variable or expression (soil0), `label` the Lab series' words ("soil 1"), `key` its secrets.h name; then
    the states its rules keep (the cover open, the door open: 1 or 0, unit "state")."""
    out = []
    for b, n in _units(inv):
        block = BLOCKS[b]
        if block.reading:
            many = inv.blocks.get(b, 0) > 1
            out.append({"var": f"{block.reading_name}{n}",
                        "label": block.reading_name + (f" {n + 1}" if many else ""),
                        "unit": block.unit, "key": f"SENSOR_KEY_{block.reading_name.upper()}{n}"})
    if ("track_motor" in inv.blocks or "vent_servo" in inv.blocks) and "air_temp" in inv.blocks:
        out.append({"var": "(coverOpen ? 1 : 0)", "label": "cover open", "unit": "state", "key": "SENSOR_KEY_COVER"})
    if "coop_door" in inv.blocks and "daylight" in inv.blocks:
        out.append({"var": "(doorOpen ? 1 : 0)", "label": "door open", "unit": "state", "key": "SENSOR_KEY_DOOR"})
    return out[:16]


def firmware(inv: Invention, pins: dict, report: bool = False) -> str:
    """Pure logic. The whole ESP32 sketch: each block's globals and setup, its readings printed every 10 s, and the
    rules (see the module docstring); a cover and a coop door shut at power-up; with `report`, Wi-Fi joined in setup
    and each reading that has a key (`connected_keys`) sent to MIA as its own Lab sensor once a minute (`REPORT`, the
    keys in his secrets.h from Connect To MIA)."""
    rules = rules_of(inv)
    units = _units(inv)
    includes, head, setup, readings = ["#include <Arduino.h>"], [], [], []
    for b, n in units:
        g, s = _code(BLOCKS[b], n, pins[f"{b}:{n}"])
        if g.startswith("#include"):
            include, _, g = g.partition("\n")
            if include not in includes:
                includes.append(include)
        head.append(g.rstrip())
        if s:
            setup.append(s.rstrip())
        if BLOCKS[b].reading:
            readings.append((b, n, BLOCKS[b].reading.format(n=n), BLOCKS[b].reading_name, BLOCKS[b].unit))
    zones = inv.blocks.get("water_valve", 0) or inv.blocks.get("water_pump", 0)
    soils = inv.blocks.get("soil_moisture", 0)
    tanks = inv.blocks.get("tank_level", 0)
    if report:
        includes.append(REPORT.rstrip())
    lines = includes + [""] + head + [
                    "", f"// {inv.name}: made by MIA from its blocks (core/inventions.py). Change the numbers below.",
                    "const int RELAY_ON = LOW;    // most relay boards switch on LOW; if yours is the other way, swap",
                    "const int RELAY_OFF = HIGH;",
                    f"const float WATER_BELOW = {rules['water_below']:g};   // % soil moisture",
                    f"const unsigned long WATER_MS = {int(rules['water_seconds'] * 1000)}UL;",
                    f"const unsigned long WATER_GAP_MS = {int(rules['water_gap_minutes'] * 60000)}UL;",
                    f"const unsigned long DOSE_EVERY_MS = {int(rules['dose_days'] * 86400000)}UL;",
                    f"const float DOSE_ML = {rules['dose_ml']:g};",
                    f"const float OPEN_ABOVE = {rules['open_above']:g};   // degrees C",
                    f"const float CLOSE_BELOW = {rules['close_below']:g};",
                    "const unsigned long TRAVEL_MS = 20000UL;   // the cover's longest travel: time yours",
                    f"const float FAN_ABOVE = {rules['fan_above']:g};   // degrees C",
                    f"const float DOOR_OPEN_LIGHT = {rules['door_open_light']:g};   // % daylight",
                    f"const float DOOR_CLOSE_LIGHT = {rules['door_close_light']:g};",
                    f"const unsigned long DOOR_CLOSE_DELAY = {int(rules['door_close_delay_minutes'] * 60000)}UL;",
                    "const unsigned long DOOR_MS = 30000UL;   // the actuator's full stroke and a little more",
                    "bool doorOpen = false;", "unsigned long darkSince = 0;",
                    "unsigned long lastWater[8] = {0};", "unsigned long lastDose = 0;", "bool coverOpen = false;", ""]
    lines += ["bool tankOk(int tank) {   // tank 0 the water, tank 1 the fertilizer; true with no float switch"]
    lines += [f"  if (tank == {t}) return digitalRead(TANK_PIN_{t}) == LOW;" for t in range(tanks)]
    lines += ["  return true;", "}", ""]
    if "track_motor" in inv.blocks:
        lines += ["void moveCover(bool open) {",
                  "  int drive = open ? TRACK_OPEN_0 : TRACK_CLOSE_0;",
                  "  int stopAt = open ? AT_OPEN_0 : AT_CLOSED_0;",
                  "  unsigned long start = millis();",
                  "  digitalWrite(drive, HIGH);",
                  "  while (digitalRead(stopAt) == HIGH && millis() - start < TRAVEL_MS) delay(10);",
                  "  digitalWrite(drive, LOW);",
                  "  coverOpen = open;",
                  "  Serial.println(open ? \"MIA COVER OPEN\" : \"MIA COVER CLOSED\");", "}", ""]
    if "vent_servo" in inv.blocks:
        lines += ["void moveCover(bool open) {", "  servo_0.write(open ? 90 : 0);", "  coverOpen = open;",
                  "  Serial.println(open ? \"MIA VENT OPEN\" : \"MIA VENT CLOSED\");", "}", ""]
    joins = ["  WiFi.mode(WIFI_STA);", "  WiFi.begin(WIFI_NAME, WIFI_PASSWORD);"] if report else []
    if ("track_motor" in inv.blocks or "vent_servo" in inv.blocks) and "air_temp" in inv.blocks:
        setup += ["  moveCover(false);   // shut at power-up: after a power cut its place isn't known, and shut keeps "
                  "the frost out"]
    if "coop_door" in inv.blocks:  # after a power cut the door's place isn't known: shut is the safe one
        setup += ["  digitalWrite(DOOR_CLOSE_0, HIGH);   // shut at power-up (its limit switch stops it); dawn opens it",
                  "  delay(DOOR_MS);", "  digitalWrite(DOOR_CLOSE_0, LOW);"]
    lines += ["void setup() {", "  Serial.begin(115200);"] + joins + setup + ["}", "", "void loop() {",
                                                                              "  static unsigned long lastSaid = 0;"]
    for b, n, expr, name, unit in readings:
        lines.append(f"  float {name}{n} = {expr};")
    lines += ["  if (millis() - lastSaid > 10000) {", "    lastSaid = millis();"]
    for b, n, expr, name, unit in readings:
        lines += [f"    Serial.print(\"MIA {name.upper()}{n} \");", f"    Serial.println({name}{n});"]
    lines.append("  }")
    if report:
        sent = set(inv.connected_keys or [])
        lines += [f"  reportToMia({slot}, {r['key']}, {r['var']});" for slot, r in enumerate(readings_of(inv))
                  if r["key"] in sent]
    if soils and zones:
        for z in range(min(zones, 8)):
            mine = [i for i in range(soils) if i % zones == z]
            if not mine:
                continue
            avg = " + ".join(f"soil{i}" for i in mine)
            pin = f"VALVE_PIN_{z}" if inv.blocks.get("water_valve") else f"PUMP_PIN_{z}"
            lines += [f"  float zone{z} = ({avg}) / {len(mine)}.0;",
                      f"  if (zone{z} < WATER_BELOW && tankOk(0) && (lastWater[{z}] == 0 || "
                      f"millis() - lastWater[{z}] > WATER_GAP_MS)) {{",
                      f"    lastWater[{z}] = millis();",
                      f"    Serial.println(\"MIA WATER ZONE {z}\");",
                      f"    digitalWrite({pin}, RELAY_ON);"]
            if "dosing_pump" in inv.blocks and z == 0:
                lines += ["    if (tankOk(1) && (lastDose == 0 || millis() - lastDose > DOSE_EVERY_MS)) {",
                          "      lastDose = millis();",
                          "      Serial.println(\"MIA FEED\");",
                          "      digitalWrite(DOSE_PIN_0, RELAY_ON);",
                          "      delay((unsigned long)(DOSE_ML / DOSE_ML_PER_S_0 * 1000));",
                          "      digitalWrite(DOSE_PIN_0, RELAY_OFF);",
                          "    }"]
            lines += ["    delay(WATER_MS);", f"    digitalWrite({pin}, RELAY_OFF);", "  }"]
    if "fan" in inv.blocks and "air_temp" in inv.blocks:
        lines += ["  if (!isnan(air0)) digitalWrite(FAN_PIN_0, air0 > FAN_ABOVE ? RELAY_ON : RELAY_OFF);"]
    if "coop_door" in inv.blocks and "daylight" in inv.blocks:
        lines += ["  if (!doorOpen && light0 > DOOR_OPEN_LIGHT) {",
                  "    digitalWrite(DOOR_OPEN_0, HIGH); delay(DOOR_MS); digitalWrite(DOOR_OPEN_0, LOW);",
                  "    doorOpen = true; darkSince = 0;", "    Serial.println(\"MIA DOOR OPEN\");", "  }",
                  "  if (doorOpen && light0 < DOOR_CLOSE_LIGHT) {",
                  "    if (darkSince == 0) darkSince = millis();",
                  "    if (millis() - darkSince > DOOR_CLOSE_DELAY) {",
                  "      digitalWrite(DOOR_CLOSE_0, HIGH); delay(DOOR_MS); digitalWrite(DOOR_CLOSE_0, LOW);",
                  "      doorOpen = false;", "      Serial.println(\"MIA DOOR CLOSED\");", "    }",
                  "  } else if (light0 >= DOOR_CLOSE_LIGHT) {", "    darkSince = 0;", "  }"]
    if ("track_motor" in inv.blocks or "vent_servo" in inv.blocks) and "air_temp" in inv.blocks:
        lines += ["  if (!isnan(air0)) {",
                  "    if (!coverOpen && air0 > OPEN_ABOVE) moveCover(true);",
                  "    if (coverOpen && air0 < CLOSE_BELOW) moveCover(false);", "  }"]
    lines += ["  delay(2000);", "}", ""]
    return "\n".join(line for line in lines if line is not None)


def libraries(inv: Invention) -> list[str]:
    """Pure logic. The PlatformIO libraries its blocks need."""
    libs = []
    if "air_temp" in inv.blocks:
        libs += ["adafruit/DHT sensor library", "adafruit/Adafruit Unified Sensor"]
    if "vent_servo" in inv.blocks:
        libs.append("madhephaestus/ESP32Servo")
    return libs


def project_files(inv: Invention) -> dict:
    """The design as a PlatformIO project: {path: text} for platformio.ini and src/main.cpp (secrets.h is his); once
    it's connected to MIA, the firmware sends its readings."""
    got = design(inv)
    libs = libraries(inv)
    ini = ("[env:esp32dev]\nplatform = espressif32\nboard = esp32dev\nframework = arduino\nmonitor_speed = 115200\n"
           + (("lib_deps =\n" + "".join(f"  {lib}\n" for lib in libs)) if libs else ""))
    return {"platformio.ini": ini, "src/main.cpp": got["firmware"]}


def say_design(inv: Invention) -> str:
    """A design in a few sentences: what it costs, what it's made of, what to know first."""
    got = design(inv)
    from core.region import money

    blocks = ", ".join(f"{BLOCKS[b].name}{' x' + str(c) if c > 1 else ''}" for b, c in inv.blocks.items() if b in BLOCKS)
    power = got["power"]
    said = (f"{inv.name}: about {money(got['cost'])} in parts (typical prices, {PRICES_AS_OF}), made of {blocks}. "
            f"One ESP32 runs it on {sum(len(p) for p in got['pins'].values())} pins.")
    said += " The 12 V supply covers it." if power["supply_ok"] else " It draws more than one 12 V 5 A supply."
    if got["notes"]:
        said += " First thing to know: " + got["notes"][0]
    return said


def need_plants(words: str) -> int:
    """Pure logic. How many plants his words say ("for 12 plants", "6 tomato plants", "a tower with 12 pots"), 1 when
    none."""
    import re

    found = re.search(r"(\d{1,3})\s+(?:[a-z]+\s+){0,2}?(?:plants|pots|towers|beds|zones|holes|spots)\b",
                      str(words or "").lower())
    return max(1, min(64, int(found.group(1)))) if found else 1


def analog_needed(blocks: dict) -> int:
    """Pure logic. How many analog (ADC1) pins those blocks need."""
    return sum(c for b, c in blocks.items() if b in BLOCKS and "analog" in BLOCKS[b].needs)


def pins_needed(blocks: dict) -> int:
    """Pure logic. How many pins those blocks need in all (I2C counted once)."""
    total = sum(len([k for k in BLOCKS[b].needs if k != "i2c"]) * c for b, c in blocks.items() if b in BLOCKS)
    return total + (2 if any("i2c" in BLOCKS[b].needs for b in blocks if b in BLOCKS) else 0)


def boards_needed(blocks: dict) -> int:
    """Pure logic. ESP32 boards for those blocks: by all their pins (16 usable a board) and by their analog ones (six
    ADC1 pins a board), whichever needs more."""
    return max(1, math.ceil(pins_needed(blocks) / 16), math.ceil(analog_needed(blocks) / 6))


# ------------------------------------------------------------------ his sketch

SKETCH_PROMPT = ("This is a hand-drawn sketch of an invention for a homestead. First line: TITLE: and the sketch's own "
                 "title if one is written, else a short name for it. Then every word and label written on it, exactly "
                 "as written, one per line. Then THINGS: and each thing drawn (tanks, pipes, valves, plants, covers, "
                 "tracks, towers, sensors), one per line, with what the drawing shows it doing. Don't guess at what "
                 "isn't drawn or written.")
SKETCH_TYPES = {b"\xff\xd8\xff": ".jpg", b"\x89PNG": ".png", b"RIFF": ".webp"}
SKETCH_MAX = 15 * 1024 * 1024


def _sketch_dir(context) -> Path:
    """The household's sketches folder, beside its inventions."""
    book = getattr(context, "inventions", None)
    return Path(getattr(book, "data_dir", None) or getattr(context, "home_dir", None) or ".") / "inventions"


def keep_sketch(context, image: bytes) -> str:
    """Keeps his sketch in the household's `inventions/` folder by its content's hash (the same picture twice is one
    file) and returns its file name. ValueError for no picture, one too big, or not a JPEG, PNG or WebP."""
    import hashlib

    if not image:
        raise ValueError("No picture came through.")
    if len(image) > SKETCH_MAX:
        raise ValueError("That picture is over 15 MB.")
    suffix = next((s for head, s in SKETCH_TYPES.items() if image.startswith(head)), "")
    if not suffix:
        raise ValueError("Send it as a photo (JPEG, PNG or WebP).")
    name = hashlib.sha256(image).hexdigest()[:16] + suffix
    folder = _sketch_dir(context)
    folder.mkdir(parents=True, exist_ok=True)
    path = folder / name
    if not path.exists():
        path.write_bytes(image)
    return name


def sketch_path(context, name: str) -> Optional[Path]:
    """A kept sketch's file by its name, or None (only a plain name from keep_sketch, never a path)."""
    import re

    if not re.fullmatch(r"[0-9a-f]{16}\.(?:jpg|png|webp)", str(name or "")):
        return None
    path = _sketch_dir(context) / name
    return path if path.exists() else None


def read_sketch(context, image: bytes, ask=None) -> dict:
    """What his sketch says and shows, read by this PC's vision model (core/sight.py's, nothing leaves the PC):
    {title, words, file, plants, idea (the brainstorm)}. The picture is kept (`keep_sketch`). ValueError when it
    can't be read; the model's words only choose blocks in code, never a part or a wire."""
    from core import sight

    name = keep_sketch(context, image)
    config = getattr(context, "config", None)
    model = (config.get("sight.model", sight.MODEL) if config is not None else sight.MODEL) or sight.MODEL
    try:
        said = (ask or sight._ollama)(model, SKETCH_PROMPT, image)
    except Exception as problem:  # noqa: BLE001
        raise ValueError(f"My eyes ({model}) aren't answering on this PC: {problem}") from problem
    said = str(said or "").strip()
    if not said:
        raise ValueError("I couldn't make anything out in that sketch.")
    title = ""
    for line in said.splitlines():
        if line.strip().upper().startswith("TITLE:"):
            title = line.split(":", 1)[1].strip().strip("\"'*")[:80]
            break
    plants = need_plants(said)
    return {"title": title, "words": said, "file": name, "plants": plants, "idea": brainstorm("", said, plants)}


# ------------------------------------------------------------------ the page and the actions


STALE_MINUTES = 10  # a connected invention not heard from in this long is said to be quiet


def _said(label: str, unit: str, value: float) -> str:
    """Pure logic. One reading in words: a state as what it means, a tank as full enough or low, else the number."""
    if unit == "state":
        return f"{label.replace(' open', '').capitalize()} {'open' if value >= 0.5 else 'shut'}"
    if label.startswith("tank"):
        return f"{label.capitalize()} {'full enough' if value >= 0.5 else 'low: refill it'}"
    return f"{label.capitalize()} {value:g}{'' if unit in ('', 'ok') else ' ' + unit if unit != '%' else '%'}"


def panel(context, inv, now: Optional[datetime] = None) -> Optional[dict]:
    """A connected invention's live panel, laid out from its blocks: each reading's latest value in words, when it
    came, and the last day's values for a trend line (from the Lab series its sensors feed); whether it's been heard
    from in `STALE_MINUTES`; and anything needing him (a tank low; gone quiet, then only that, since its last readings
    are old). None when it isn't connected or the Lab isn't here."""
    from core.web_lab import resolve_series

    logger = getattr(context, "data_logger", None)
    if not inv.sensor_ids or logger is None:
        return None
    now = now or datetime.now()
    series_ids = logger.list_series()
    rows, newest, needs = [], None, []
    for r in readings_of(inv):
        series = resolve_series(series_ids, f"{inv.name} {r['label']}"[:60])
        got = sorted(logger.readings_for(series), key=lambda x: x.timestamp or "") if series in series_ids else []
        if not got:
            rows.append({"label": r["label"], "unit": r["unit"], "said": f"{r['label'].capitalize()}: no reading yet",
                         "value": None, "at": "", "trend": []})
            continue
        last = got[-1]
        at = datetime.fromisoformat(last.timestamp[:19]) if last.timestamp else None
        newest = max(newest, at) if newest and at else (at or newest)
        day = [g.value for g in got if g.timestamp and g.timestamp[:19] >= (now - timedelta(days=1)).isoformat()]
        rows.append({"label": r["label"], "unit": r["unit"], "said": _said(r["label"], r["unit"], last.value),
                     "value": last.value, "at": last.timestamp[:16], "trend": day[-96:]})
        if r["label"].startswith("tank") and last.value < 0.5:
            needs.append(f"{r['label'].capitalize()} is low: refill it.")
    quiet = newest is None or (now - newest) > timedelta(minutes=STALE_MINUTES)
    if quiet and newest is not None:  # its last readings are old: only that it's quiet is said, never a stale low
        needs = [f"Not heard from since {newest:%b %d %H:%M}: check its power and Wi-Fi."]
    return {"readings": rows, "heard": newest.isoformat(timespec="minutes") if newest else "", "quiet": quiet,
            "needs": needs}


NIGHT_HOURS = (22, 5)  # from 10 pm to 5 am, a coop door reading open is said


def _norm_key(text: str) -> str:
    """Pure logic. Words as a key: lowercase, letters and digits joined by dashes ("Tank 2" is "tank-2")."""
    import re

    return re.sub(r"[^a-z0-9]+", "-", str(text or "").lower()).strip("-") or "need"


def findings(context, now: Optional[datetime] = None) -> list[dict]:
    """What his connected inventions need, for the daily check `unusual` (core/unusual.findings): each panel's needs
    (a tank low, gone quiet) and a coop door still reading open at night, as {kind, title, text, key}; each key names
    its day (a night for the door), so the gate says it once, not every check."""
    book = getattr(context, "inventions", None)
    if book is None:
        return []
    now = now or datetime.now()
    out = []
    for inv in book.inventions:
        got = panel(context, inv, now)
        if not got:
            continue
        for need in got["needs"]:
            kind = "quiet" if need.startswith("Not heard from") else _norm_key(need.split(" is low")[0]) \
                if "refill" in need else "need"  # each tank its own key, so a second low tank isn't a repeat
            out.append({"kind": "invention", "title": f"{inv.name}: needs you", "text": f"{inv.name}: {need}",
                        "key": f"inv-{inv.invention_id}-{kind}-{now:%Y-%m-%d}"})
        door = next((r for r in got["readings"] if r["label"] == "door open"), None)
        night = now.hour >= NIGHT_HOURS[0] or now.hour < NIGHT_HOURS[1]
        if door and door["value"] is not None and door["value"] >= 0.5 and night and not got["quiet"]:
            dusk = (now - timedelta(hours=12)) if now.hour < NIGHT_HOURS[1] else now
            out.append({"kind": "invention", "title": f"{inv.name}: the coop door is open",
                        "text": f"{inv.name} says the coop door is still open at {now:%H:%M}: check it shut and "
                                "every hen is in.",
                        "key": f"inv-{inv.invention_id}-door-{dusk:%Y-%m-%d}"})
    return out


def page(context) -> dict:
    """The Inventions page: each invention with its choices (alternatives, questions), design (or why it won't fit
    one board) and, once connected, its live panel (`panel`), the blocks to choose from, the rules' defaults and the
    stages."""
    book = getattr(context, "inventions", None)
    if book is None:
        return {"available": False}
    rows = []
    for inv in sorted(book.inventions, key=lambda i: i.created_at, reverse=True):
        idea = brainstorm(inv.need, inv.sketch_words, 1)
        row = {**asdict(inv), "id": inv.invention_id, "alternatives": idea["alternatives"],
               "questions": idea["questions"], "rules": rules_of(inv)}
        try:
            row["design"], row["problem"] = design(inv), ""
        except ValueError as problem:
            row["design"], row["problem"] = None, str(problem)
        except Exception:  # noqa: BLE001 - one record that can't be designed never takes the page down
            log.exception("Couldn't design %s", inv.name)
            row["design"], row["problem"] = None, "Its design couldn't be worked out: change its blocks or rules."
        try:
            row["panel"] = panel(context, inv)
        except Exception:  # noqa: BLE001 - the page shows without its live panel
            log.exception("Couldn't read %s's readings", inv.name)
            row["panel"] = None
        rows.append(row)
    blocks = [{"id": b.id, "name": b.name, "role": b.role, "about": b.about, "cost": b.cost(), "per": b.per}
              for b in BLOCKS.values()]
    return {"available": True, "inventions": rows, "blocks": blocks, "rules": RULES, "stages": list(STAGES),
            "prices_as_of": PRICES_AS_OF}


def _book(context):
    """The household's inventions. ValueError when they aren't on this MIA."""
    book = getattr(context, "inventions", None)
    if book is None:
        raise ValueError("Inventions aren't on this MIA.")
    return book


def _one(context, params):
    """The invention the params name. ValueError when it isn't there."""
    inv = _book(context).get(str((params or {}).get("invention_id") or ""))
    if inv is None:
        raise ValueError("That invention isn't there.")
    return inv


def _add(context, params) -> str:
    """invention.add: a new idea from his words, or from his sketch (its kept file and what MIA read)."""
    p = params or {}
    sketch_file = str(p.get("sketch_file") or "")
    if sketch_file and sketch_path(context, sketch_file) is None:
        raise ValueError("That sketch isn't kept here.")
    words = str(p.get("sketch_words") or "")
    need = str(p.get("need") or "")
    try:
        plants = int(p.get("plants") or need_plants(f"{need} {words}"))
    except (TypeError, ValueError):
        raise ValueError("How many plants: a whole number.") from None
    inv = _book(context).add(str(p.get("name") or ""), need=need, sketch_words=words, sketch_file=sketch_file,
                             plants=max(1, min(64, plants)))
    try:
        said = say_design(inv)
    except ValueError as problem:
        said = str(problem)
    return f"Kept {inv.name} in your inventions, with a first design. " + said


def _update(context, params) -> str:
    """invention.update: his changes (name, need, notes, stage, blocks, rules)."""
    inv = _one(context, params)
    fields = {k: v for k, v in (params or {}).items() if k in ("name", "need", "notes", "stage", "blocks", "rules")}
    if not fields:
        raise ValueError("Nothing to change.")
    try:
        _book(context).update(inv.invention_id, **fields)
    except (TypeError, AttributeError):
        raise ValueError("Those changes aren't in a shape I can save.") from None
    return f"Updated {inv.name}."


def _delete(context, params) -> str:
    """invention.delete: takes an invention off the list."""
    inv = _one(context, params)
    _book(context).delete(inv.invention_id)
    return f"Took {inv.name} off your inventions."


def connect(context, profile_id: str, invention_id: str, mia_url: str = "") -> dict:
    """Connect To MIA: one Lab sensor for each of its readings ("Per-plant greenhouse soil 1"), made for this person
    (core/sensors.SensorStore.add: adding it is his say-so for every reading it sends), any it had before removed so
    their keys stop working; the invention keeps their ids, and its firmware reports from then on. Returns
    {sensors, secrets_h}: the keys are in secrets_h only, shown this once and never kept. Only this person's own
    earlier sensors are removed (the household shares inventions, never each other's sensors), and the invention
    holds no sensors while the new ones are made, so it never points at dead keys. ValueError when it can't."""
    store = getattr(context, "sensors", None)
    if store is None:
        raise ValueError("Sensors aren't on this MIA.")
    inv = _one(context, {"invention_id": invention_id})
    readings = readings_of(inv)
    if not readings:
        raise ValueError(f"{inv.name} has no readings to send: add a sensor block first.")
    for old in list(inv.sensor_ids):
        found = store.get(old)
        if found is not None and found.get("profile_id") == profile_id:  # never another person's sensor
            store.remove(old)
    _book(context).update(inv.invention_id, sensor_ids=[], connected_keys=[])  # none, until the new ones are made
    made, keys = [], []
    try:
        for r in readings:
            sensor, key = store.add(profile_id, f"{inv.name} {r['label']}"[:60], "lab",
                                    {"series": f"{inv.name} {r['label']}"[:60], "unit": r["unit"]})
            made.append(sensor)
            keys.append((r["key"], key))
    except ValueError:
        for sensor in made:  # all or none
            store.remove(sensor["id"])
        raise
    _book(context).update(inv.invention_id, sensor_ids=[s["id"] for s in made], connected_keys=[k for k, _ in keys])
    url = mia_url or "http://YOUR-PC-ADDRESS:8000/api/sensors/reading"
    secrets_h = "\n".join(['#pragma once', '#define WIFI_NAME "your wifi name"', '#define WIFI_PASSWORD "your wifi password"',
                           f'#define MIA_URL "{url}"'] + [f'#define {name} "{key}"' for name, key in keys]) + "\n"
    return {"sensors": made, "secrets_h": secrets_h}


def mission_steps(inv: Invention) -> list[str]:
    """Pure logic. An invention's build as a mission's objectives, in order: order the parts (with what they come to),
    print what prints, each build step, then connect it and watch a day of its rules. ValueError when it won't fit one
    board."""
    from core.region import money

    got = design(inv)
    steps = [f"Order the parts (about {money(got['cost'])} at typical prices; the list is on the Inventions page)"]
    if got["prints"]:
        steps.append("Print " + ", ".join(f"{p['count']} {p['name'].lower()}" for p in got["prints"]))
    steps += list(got["steps"])
    if got["readings"]:
        steps.append("Connect it to MIA and watch its live panel for a day")
    return steps


def make_mission(context, invention_id: str) -> str:
    """Its build as a mission of his own ("Build: Bed waterer"), each step an objective he ticks off, and the
    invention moved to building; one still open for it is said, never a second. ValueError when it can't be."""
    from core.person_settings import person_id

    missions = getattr(context, "missions", None)
    if missions is None:
        raise ValueError("Missions aren't on this MIA.")
    inv = _one(context, {"invention_id": invention_id})
    name = f"Build: {inv.name}"[:80]
    if any(m.name == name and m.status == "active" for m in missions.all_missions()):
        raise ValueError(f"\"{name}\" is already in your Missions.")
    steps = mission_steps(inv)
    mission = missions.add_mission(name, icon="\U0001F4A1", summary=f"Build {inv.name}, step by step: "
                                   f"{inv.need or 'his own design'}"[:300], profile_id=person_id(context))
    for step in steps:
        missions.add_objective(mission.mission_id, step[:200], "tally", 1)
    if inv.stage in ("idea", "designing"):
        _book(context).update(inv.invention_id, stage="building")
    return (f"Made the mission \"{name}\" with {len(steps)} steps, in Missions; first: {steps[0]}. Tick each off as "
            "you go, or tell me \"done with the next step\".")


def bench_folder(inv) -> Path:
    """Where an invention's PlatformIO project goes: his labs folder, `labs/inventions/<its name>`."""
    import re

    from core.esp32_lab import LABS_ROOT

    slug = re.sub(r"[^a-z0-9]+", "-", inv.name.lower()).strip("-")[:40] or inv.invention_id
    return LABS_ROOT / "inventions" / slug


def _bench(context, params) -> str:
    """invention.bench: writes its PlatformIO project in his labs folder (platformio.ini and src/main.cpp; his
    src/secrets.h is never touched); flashing is his."""
    inv = _one(context, params)
    files = project_files(inv)
    folder = bench_folder(inv)
    for rel, text in files.items():
        path = folder / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        atomic_write_text(path, text)
    return (f"Wrote {inv.name}'s firmware as a PlatformIO project in {folder}. Check the pins against your wiring, "
            "and upload it when you're ready.")


def _describe(what: str):
    """The approval sentence for each invention action (add, update, delete, bench, mission)."""
    def describe(context, params) -> str:
        p = params or {}
        if what == "add":
            if not str(p.get("name") or "").strip():
                raise ValueError("An invention needs a name.")
            return f"Keep {p.get('name')} in your inventions, with a first design"
        inv = _one(context, p)
        return {"update": f"Change {inv.name}", "delete": f"Take {inv.name} off your inventions",
                "bench": f"Write {inv.name}'s firmware into your labs folder",
                "mission": f"Make building {inv.name} a mission, step by step"}[what]
    return describe


def _wrap(do):
    """A describe or execute that turns a ValueError into the contract's ActionError."""
    def run(context, params):
        from core.actions import ActionError

        try:
            return do(context, params or {})
        except ValueError as problem:
            raise ActionError(str(problem)) from None
    return run


def _register() -> None:
    """Puts invention.add, .update, .delete, .bench and .mission on the action contract (core/actions.py imports
    this)."""
    from core.actions import ACTION_TYPES, ActionType

    for kind, label, doc, do in (
            ("add", "Keep It", {"name": "its name", "need": "what it's for", "sketch_file": "his kept sketch",
                                "sketch_words": "what MIA read from it", "plants": "how many plants"}, _add),
            ("update", "Save", {"invention_id": "the invention", "blocks": "{block: count}", "rules": "{rule: value}",
                                "stage": "idea, designing, building or running"}, _update),
            ("delete", "Remove", {"invention_id": "the invention"}, _delete),
            ("mission", "Make It A Mission", {"invention_id": "the invention"},
             lambda c, p: make_mission(c, str((p or {}).get("invention_id") or ""))),
            ("bench", "Put On My Bench", {"invention_id": "the invention"}, _bench)):
        ACTION_TYPES[f"invention.{kind}"] = ActionType(f"invention.{kind}", label, doc, _wrap(_describe(kind)),
                                                       _wrap(do))


_register()


def why_ideas(question: str) -> str:
    """For "why?" after a brainstorm: which of his words picked each block, the ones that came along for this idea
    because its design needs them (each with why), and where the prices come from."""
    from core.tech_blocks import WORDS, blocks_for

    import re

    text = " " + re.sub(r"[^a-z0-9/+ ]+", " ", str(question or "").lower()) + " "  # as blocks_for reads his words
    text = " " + " ".join(text.split()) + " "
    picked = blocks_for(question)
    said = [f"{BLOCKS[b].name} because you said \"{next(w for w in WORDS[b] if f' {w} ' in text)}\""
            for b in picked if any(f" {w} " in text for w in WORDS.get(b, ()))]
    out = "Your words picked the blocks: " + "; ".join(said) + "." if said else "No block came from your words alone."
    came = [b for b in brainstorm(question, "", need_plants(question))["blocks"] if b not in picked]
    because = {"soil_moisture": "to know when the soil is dry", "tank_level": "so nothing runs from an empty tank",
               "drip_line": "to carry the water to each plant", "water_valve": "to let the fertilizer into the water",
               "air_temp": "to know when to open or run it", "daylight": "to know dawn from dusk",
               "controller": "to run the rules", "power_12v": "to power the motors, valves and pumps"}
    if came:
        out += " Along with them, since the design needs them: " + "; ".join(
            f"{BLOCKS[b].name} {because.get(b, '')}".strip() for b in came) + "."
    return (out + f" The prices are typical US single-part prices as of {PRICES_AS_OF}, an estimate, never a quote; "
            "the cheaper choices are offered beside them.")
