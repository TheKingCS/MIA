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
- **The rules** (`RULES`, his numbers in `Invention.rules`): water a zone when its soil is under `water_below`% for
  `water_seconds`, at most every `water_gap_minutes`, never with the water tank low; feed `dose_ml` during a watering
  every `dose_days`, never with the fertilizer tank low; open the cover over `open_above` °C and close it under
  `close_below`. Relays switch through RELAY_ON and RELAY_OFF (LOW and HIGH for most relay boards), each pin set off
  before it's made an output, so nothing switches on at power-up.
- **On the bench** (`project_files`): the design as a PlatformIO project (platformio.ini, src/main.cpp,
  src/secrets.h left for his Wi-Fi), the way core/esp32_lab.py writes a lab; flashing stays his to do.
"""

from __future__ import annotations

import json
import math
import uuid
from dataclasses import asdict, dataclass, field
from datetime import datetime
from pathlib import Path
from typing import Optional

from core.at_rest import open_text
from core.atomic_write import atomic_write_text
from core.logger import get_logger
from core.tech_blocks import BLOCKS, PRICES_AS_OF, allocate, blocks_for

log = get_logger(__name__)

STAGES = ("idea", "designing", "building", "running")
RULES = {"water_below": 35, "water_seconds": 60, "water_gap_minutes": 120, "dose_days": 7, "dose_ml": 20,
         "open_above": 27, "close_below": 22}
HOURS_A_DAY_ON = {"water_valve": 0.5, "water_pump": 0.5, "dosing_pump": 0.05, "vent_servo": 0.1, "track_motor": 0.05,
                  "controller": 24.0}


@dataclass
class Invention:
    """One idea of his on its way to running on the homestead (see the module docstring)."""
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
        """Changes an invention's fields (blocks and rules checked). ValueError for one not there or a bad value."""
        inv = self.get(invention_id)
        if inv is None:
            raise ValueError("That invention isn't there.")
        if "blocks" in fields:
            blocks = {str(k): int(v) for k, v in dict(fields["blocks"]).items() if int(v) > 0}
            unknown = [k for k in blocks if k not in BLOCKS]
            if unknown:
                raise ValueError(f"No block called {', '.join(unknown)}.")
            fields["blocks"] = blocks
        if "rules" in fields:
            rules = {k: float(v) for k, v in dict(fields["rules"]).items() if k in RULES}
            fields["rules"] = {**inv.rules, **rules}
        if "stage" in fields and fields["stage"] not in STAGES:
            raise ValueError(f"A stage is one of {', '.join(STAGES)}.")
        for key, value in fields.items():
            if key in ("name", "need", "notes", "stage", "blocks", "rules", "sketch_words", "sketch_file"):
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
    sketch's (see the module docstring)."""
    plants = max(1, int(plants or 1))
    found = blocks_for(f"{need} {sketch_words}")
    chosen = [b for b in found if b not in ("wax_opener", "water_pump")]  # offered, not assumed
    if "track_motor" in chosen and "vent_servo" in chosen:
        chosen.remove("vent_servo")  # a cover on a track is the track motor's
    if any(b in chosen for b in ("water_valve", "dosing_pump")):
        for need_too in ("soil_moisture", "tank_level", "drip_line"):
            if need_too not in chosen:
                chosen.append(need_too)
    if any(b in chosen for b in ("track_motor", "vent_servo")) and "air_temp" not in chosen:
        chosen.append("air_temp")
    if any(BLOCKS[b].needs for b in chosen):
        chosen += ["controller", "power_12v"]
    counts = {}
    tanks = 1 + (1 if "dosing_pump" in chosen else 0)
    for b in chosen:
        per = BLOCKS[b].per
        counts[b] = plants if per == "plant" else tanks if per == "tank" else 1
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
    questions = ["How many plants (or zones) does it cover?"]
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
    """Pure logic. The rules' numbers: his over RULES."""
    return {**RULES, **{k: v for k, v in (inv.rules or {}).items() if k in RULES}}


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
    """The whole design (see the module docstring). ValueError when it won't fit one board."""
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
    budget = power_budget(inv)
    if not budget["supply_ok"]:
        notes.insert(0, "Everything at once draws more than the 12 V 5 A supply or the 3 A buck: the rules never run "
                        "the pump and the motor together, or use a 10 A supply.")
    return {"name": inv.name, "parts": rows, "cost": round(sum(r["total"] for r in rows), 2),
            "prices_as_of": PRICES_AS_OF, "pins": {k: v for k, v in pins.items()}, "wiring": wiring,
            "power": budget, "rules": rules_of(inv), "firmware": firmware(inv, pins), "notes": notes,
            "steps": build_steps(inv)}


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


def firmware(inv: Invention, pins: dict) -> str:
    """Pure logic. The whole ESP32 sketch: each block's globals and setup, its readings printed every 10 s, and the
    rules (see the module docstring)."""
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
    lines += ["void setup() {", "  Serial.begin(115200);"] + setup + ["}", "", "void loop() {",
                                                                          "  static unsigned long lastSaid = 0;"]
    for b, n, expr, name, unit in readings:
        lines.append(f"  float {name}{n} = {expr};")
    lines += ["  if (millis() - lastSaid > 10000) {", "    lastSaid = millis();"]
    for b, n, expr, name, unit in readings:
        lines += [f"    Serial.print(\"MIA {name.upper()}{n} \");", f"    Serial.println({name}{n});"]
    lines.append("  }")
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
    """The design as a PlatformIO project: {path: text} for platformio.ini and src/main.cpp (secrets.h is his)."""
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


def pins_needed(blocks: dict) -> int:
    """Pure logic. How many pins those blocks need in all (I2C counted once)."""
    total = sum(len([k for k in BLOCKS[b].needs if k != "i2c"]) * c for b, c in blocks.items() if b in BLOCKS)
    return total + (2 if any("i2c" in BLOCKS[b].needs for b in blocks if b in BLOCKS) else 0)


def boards_needed(blocks: dict) -> int:
    """Pure logic. ESP32 boards for that many pins (16 usable a board here)."""
    return max(1, math.ceil(pins_needed(blocks) / 16))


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


def page(context) -> dict:
    """The Inventions page: each invention with its choices (alternatives, questions) and design (or why it won't
    fit one board), the blocks to choose from, the rules' defaults and the stages."""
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
    """The approval sentence for each invention action."""
    def describe(context, params) -> str:
        p = params or {}
        if what == "add":
            if not str(p.get("name") or "").strip():
                raise ValueError("An invention needs a name.")
            return f"Keep {p.get('name')} in your inventions, with a first design"
        inv = _one(context, p)
        return {"update": f"Change {inv.name}", "delete": f"Take {inv.name} off your inventions",
                "bench": f"Write {inv.name}'s firmware into your labs folder"}[what]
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
    """Puts invention.add, .update, .delete and .bench on the action contract (core/actions.py imports this)."""
    from core.actions import ACTION_TYPES, ActionType

    for kind, label, doc, do in (
            ("add", "Keep It", {"name": "its name", "need": "what it's for", "sketch_file": "his kept sketch",
                                "sketch_words": "what MIA read from it", "plants": "how many plants"}, _add),
            ("update", "Save", {"invention_id": "the invention", "blocks": "{block: count}", "rules": "{rule: value}",
                                "stage": "idea, designing, building or running"}, _update),
            ("delete", "Remove", {"invention_id": "the invention"}, _delete),
            ("bench", "Put On My Bench", {"invention_id": "the invention"}, _bench)):
        ACTION_TYPES[f"invention.{kind}"] = ActionType(f"invention.{kind}", label, doc, _wrap(_describe(kind)),
                                                       _wrap(do))


_register()
