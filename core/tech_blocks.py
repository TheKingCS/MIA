"""
core.tech_blocks
==================

The building blocks of homestead tech (docs/future/HOMESTEAD_TECH_PLAN.md; Zac, 2026-11-30: "brainstorm, design and
build hardware and software for all kinds of homestead tech ... affordable and efficient smart tech"). An invention
(core/inventions.py) is made of these blocks; each is written here, checked, never improvised by the model: a circuit
or a pin that could hurt a part or a board isn't something to guess.

**A block** (`Block`): what it does (`role`: sense, act, plumb, power, control, passive), its parts with a typical US
price each (`PRICES_AS_OF`; an estimate, never a quote), the ESP32 pins it needs (`needs`: an analog input, a digital
input, an output, or the shared I2C bus), what power it draws and from which rail (`rail`: 3V3, 5V or 12V; `amps`),
how it's wired (per pin, with what sits between: a relay, a MOSFET, a diode), its code (`code`: globals, setup and a
reading function, with `{pin}` placeholders filled by `inventions.firmware`), and what to know (`notes`: the thing
that goes wrong). A passive block (a wax-cylinder vent opener) needs no pin and no power at all: often the cheapest
and most reliable answer, so it's offered beside the powered one.

**Pins** (`allocate`, pure logic): an ESP32 DevKit's pins handed out by what each block needs, from pools that are
safe with Wi-Fi on: analog inputs only on ADC1 (GPIO 32 to 39: ADC2 stops reading while Wi-Fi runs), the input-only
pins (34 to 39) only for analog (they have no pull-up and can't drive a line, so a switch or a DHT22 never goes
there), digital inputs and outputs from the rest, never the strapping pins (0, 2, 5, 12, 15) nor GPIO 14 (it pulses
at boot, so a relay on it would click on), nor the flash (6 to 11) nor the serial (1, 3), and I2C on GPIO 21 and 22
shared by every I2C block. ValueError when a design needs more pins than the board
has, so a design that won't fit is said, never wired wrong.

**Words** (`WORDS`, `blocks_for`): the words in a need or a sketch that point to each block ("water", "fertilizer",
"open", "rollers on track", "temperature"), so a brainstorm starts from his words in code, and the model only phrases.
"""

from __future__ import annotations

from dataclasses import dataclass, field

PRICES_AS_OF = "late 2026"


@dataclass(frozen=True)
class Block:
    """One building block (see the module docstring)."""
    id: str
    name: str
    role: str
    about: str
    parts: tuple  # ((name, typical price in dollars), ...)
    needs: tuple = ()  # each "analog", "input", "output" or "i2c"
    rail: str = ""  # "3V3", "5V", "12V" or "" (passive)
    amps: float = 0.0  # the most it draws on that rail
    wiring: tuple = ()  # one line each; "{pin0}" and so on are its pins
    code_globals: str = ""
    code_setup: str = ""
    reading: str = ""  # a C++ expression for its reading, or "" when it has none
    reading_name: str = ""
    unit: str = ""
    notes: tuple = ()
    per: str = ""  # "plant" or "zone" when one is needed for each, "" for one in all
    alternative_to: tuple = field(default_factory=tuple)  # blocks this one can stand in for

    def cost(self, count: int = 1) -> float:
        """Pure logic. Its parts' typical price, for `count` of it."""
        return round(sum(price for _name, price in self.parts) * max(1, count), 2)


BLOCKS: dict[str, Block] = {b.id: b for b in (
    # ---- sensing
    Block("soil_moisture", "Soil moisture (capacitive)", "sense",
          "How wet the soil is at the roots, 0 (dry) to 100 (in water) after you calibrate it.",
          (("capacitive soil moisture sensor v1.2", 4.0),), ("analog",), "3V3", 0.01,
          ("sensor VCC to 3V3, GND to GND", "sensor AOUT to GPIO {pin0}"),
          "const int SOIL_PIN_{n} = {pin0};\nconst int SOIL_DRY_{n} = 2800;   // its reading in dry air: calibrate\n"
          "const int SOIL_WET_{n} = 1200;   // its reading in a glass of water: calibrate\n", "",
          "constrain(map(analogRead(SOIL_PIN_{n}), SOIL_DRY_{n}, SOIL_WET_{n}, 0, 100), 0, 100)", "soil", "%",
          ("Capacitive, never the two-prong resistive kind: those corrode in weeks.",
           "Seal the top edge and the board with nail polish or hot glue; only the marked part goes in the soil.",
           "Calibrate each one: its dry-air and in-water readings go in SOIL_DRY and SOIL_WET."), per="plant"),
    Block("air_temp", "Air temperature and humidity (DHT22)", "sense",
          "The air's temperature and humidity inside the cover, every couple of seconds.",
          (("DHT22 sensor", 8.0),), ("input",), "3V3", 0.002,
          ("DHT22 VCC to 3V3, GND to GND", "DHT22 DATA to GPIO {pin0} (the module's own 10k pull-up)"),
          "#include <DHT.h>\nDHT dht_{n}({pin0}, DHT22);\n", "  dht_{n}.begin();\n", "dht_{n}.readTemperature()",
          "air", "°C", ("Shade it from direct sun (a vented cap): a sensor in the sun reads 10 °C high.",
                        "Libraries: adafruit/DHT sensor library and adafruit/Adafruit Unified Sensor.")),
    Block("tank_level", "Tank low (float switch)", "sense",
          "Whether a tank has fallen to its low mark, so a pump never runs dry and you're told to refill.",
          (("vertical float switch", 3.0),), ("input",), "", 0.0,
          ("float switch between GPIO {pin0} and GND (the pin's own pull-up: LOW when the water's above it)",),
          "const int TANK_PIN_{n} = {pin0};   // tank 0 the water, tank 1 the fertilizer\n",
          "  pinMode(TANK_PIN_{n}, INPUT_PULLUP);\n",
          "(digitalRead(TANK_PIN_{n}) == LOW ? 1 : 0)", "tank", "ok",
          ("Mount it at the level you want to hear about; a float switch has no wear part to calibrate.",),
          per="tank"),
    Block("daylight", "Daylight (photoresistor)", "sense",
          "How bright it is outside, 0 (dark) to 100 (full sun): for a door at dawn and dusk.",
          (("photoresistor (LDR)", 0.5), ("10k resistor", 0.25)), ("analog",), "3V3", 0.001,
          ("the LDR from 3V3 to GPIO {pin0}, the 10k from GPIO {pin0} to GND",),
          "const int LIGHT_PIN_{n} = {pin0};\n", "", "map(analogRead(LIGHT_PIN_{n}), 0, 4095, 0, 100)", "light", "%",
          ("Face it at the sky, away from a porch light: a light at night reads as dawn.",
           "Watch a week of its readings at dusk before trusting the door's numbers.")),
    # ---- acting
    Block("water_valve", "Water valve (12 V solenoid, zero pressure)", "act",
          "Opens the water line to the drip emitters for as long as the rules say.",
          (("12 V direct-acting solenoid valve, 1/2 in, normally closed", 9.0), ("relay channel", 2.0),
           ("1N4007 diode", 0.1)), ("output",), "12V", 0.5,
          ("relay IN to GPIO {pin0}, relay VCC to 5V, GND to GND", "12 V + through the relay's COM and NO to the valve",
           "the 1N4007 across the valve's terminals, its stripe to + (it soaks up the coil's kick)"),
          "const int VALVE_PIN_{n} = {pin0};\n", "  digitalWrite(VALVE_PIN_{n}, RELAY_OFF);\n  pinMode(VALVE_PIN_{n}, OUTPUT);\n",
          "", "", "",
          ("Most 5 V relay boards switch on when their input is LOW: the code's RELAY_ON is LOW. If yours clicks on "
           "at power-up and off when it should water, set RELAY_ON to HIGH.",
           "A gravity tank gives almost no pressure: it must be a direct-acting (zero-pressure) valve; the common "
           "pilot-operated ones need about 3 psi and won't open from a tank.",
           "Raise the tank: every foot of height is about 0.43 psi at the emitters."), per="zone"),
    Block("water_pump", "Water pump (12 V diaphragm)", "act",
          "Pushes water from a tank that sits below the plants, or for long runs.",
          (("12 V diaphragm pump, self-priming", 12.0), ("relay channel", 2.0), ("1N4007 diode", 0.1)),
          ("output",), "12V", 1.5,
          ("relay IN to GPIO {pin0}", "12 V + through the relay's COM and NO to the pump", "the 1N4007 across the "
                                                                                             "pump, stripe to +"),
          "const int PUMP_PIN_{n} = {pin0};\n", "  digitalWrite(PUMP_PIN_{n}, RELAY_OFF);\n  pinMode(PUMP_PIN_{n}, OUTPUT);\n",
          "", "", "", ("Never run it dry: the rules stop it when the tank's float says low.",),
          alternative_to=("water_valve",)),
    Block("dosing_pump", "Fertilizer dosing (12 V peristaltic pump)", "act",
          "Measures liquid fertilizer into the water line: a peristaltic pump moves the same amount each second, so "
          "a dose is a time.",
          (("12 V peristaltic dosing pump", 12.0), ("relay channel", 2.0), ("1N4007 diode", 0.1),
           ("inline check valve, 1/4 in", 3.0)), ("output",), "12V", 0.3,
          ("relay IN to GPIO {pin0}", "12 V + through the relay to the pump, the 1N4007 across it",
           "the check valve after the pump, so water never runs back into the fertilizer"),
          "const int DOSE_PIN_{n} = {pin0};\nconst float DOSE_ML_PER_S_{n} = 1.5;   // measure yours: run 60 s into a "
          "cup\n", "  digitalWrite(DOSE_PIN_{n}, RELAY_OFF);\n  pinMode(DOSE_PIN_{n}, OUTPUT);\n", "", "", "",
          ("Dose while the water runs, downstream of the water valve, so it's diluted on the way.",
           "A check valve on each tank's line: without one, the two tanks mix through the tee.",
           "Calibrate it: time how long it takes to fill a measuring cup and set DOSE_ML_PER_S.")),
    Block("vent_servo", "Small lid or vent (servo)", "act",
          "Lifts a light lid or vent to an angle: open in the heat, closed in the cold.",
          (("MG996R metal-gear servo", 8.0),), ("output",), "5V", 1.5,
          ("servo signal (orange) to GPIO {pin0}", "servo + to the 5 V supply (never the board's 5V pin), - to GND",
           "the supply's GND joined to the board's GND"),
          "#include <ESP32Servo.h>\nServo servo_{n};\n", "  servo_{n}.attach({pin0});\n", "", "", "",
          ("Only for light lids: a servo holding weight all day buzzes and heats; for a cover on a track, the track "
           "motor.", "Library: madhephaestus/ESP32Servo.")),
    Block("track_motor", "Cover on a track (12 V gear motor and limit switches)", "act",
          "Rolls a cover open and shut along a track (rollers on the hoop): runs until it touches the open or the "
          "closed switch.",
          (("12 V geared DC motor, 30 to 60 rpm", 12.0), ("BTS7960 motor driver", 8.0), ("2 limit switches", 2.0),
           ("2 rollers and a track (printed or bought)", 6.0)), ("output", "output", "input", "input", "output"),
          "12V", 2.0,
          ("driver RPWM to GPIO {pin0}, LPWM to GPIO {pin1}, R_EN and L_EN together to GPIO {pin4} (held low until "
           "the board is ready, so the motor never twitches at power-up), its VCC to 3V3, GND to GND",
           "driver B+ and B- to 12 V, M+ and M- to the motor",
           "the open switch between GPIO {pin2} and GND, the closed switch between GPIO {pin3} and GND"),
          "const int TRACK_OPEN_{n} = {pin0};\nconst int TRACK_CLOSE_{n} = {pin1};\nconst int AT_OPEN_{n} = {pin2};\n"
          "const int AT_CLOSED_{n} = {pin3};\nconst int TRACK_EN_{n} = {pin4};\n",
          "  digitalWrite(TRACK_EN_{n}, LOW);\n  pinMode(TRACK_EN_{n}, OUTPUT);\n"
          "  digitalWrite(TRACK_OPEN_{n}, LOW);\n  pinMode(TRACK_OPEN_{n}, OUTPUT);\n"
          "  digitalWrite(TRACK_CLOSE_{n}, LOW);\n  pinMode(TRACK_CLOSE_{n}, OUTPUT);\n"
          "  pinMode(AT_OPEN_{n}, INPUT_PULLUP);\n  pinMode(AT_CLOSED_{n}, INPUT_PULLUP);\n"
          "  digitalWrite(TRACK_EN_{n}, HIGH);\n", "", "", "",
          ("The switches stop it, and a time limit (TRAVEL_MS) stops it if a switch fails.",
           "Wind can push a cover: a gear motor that holds when stopped (a worm gear) won't be blown open.")),
    Block("coop_door", "Coop door (12 V linear actuator)", "act",
          "Opens the coop's pop door at dawn and closes it at dusk: a linear actuator pushes it, its own limit "
          "switches stop it at each end.",
          (("12 V linear actuator, 8 in stroke, with built-in limit switches", 30.0), ("BTS7960 motor driver", 8.0)),
          ("output", "output", "output"), "12V", 3.0,
          ("driver RPWM to GPIO {pin0}, LPWM to GPIO {pin1}, R_EN and L_EN together to GPIO {pin2} (held low until "
           "the board is ready), its VCC to 3V3, GND to GND", "driver B+ and B- to 12 V, M+ and M- to the actuator"),
          "const int DOOR_OPEN_{n} = {pin0};\nconst int DOOR_CLOSE_{n} = {pin1};\nconst int DOOR_EN_{n} = {pin2};\n",
          "  digitalWrite(DOOR_EN_{n}, LOW);\n  pinMode(DOOR_EN_{n}, OUTPUT);\n"
          "  digitalWrite(DOOR_OPEN_{n}, LOW);\n  pinMode(DOOR_OPEN_{n}, OUTPUT);\n"
          "  digitalWrite(DOOR_CLOSE_{n}, LOW);\n  pinMode(DOOR_CLOSE_{n}, OUTPUT);\n"
          "  digitalWrite(DOOR_EN_{n}, HIGH);\n", "", "", "",
          ("A sliding door in a track is safest: a hen under a closing door is pushed, never pinned, when the "
           "actuator's force is under its weight (pick a 35 lb actuator, not a 200 lb one).",
           "Close it 20 to 30 minutes after dusk reads dark, so the late hens are in: DOOR_CLOSE_DELAY.",
           "A latch or a door that's heavy shut keeps a raccoon from lifting it.")),
    Block("fan", "Ventilation fan (12 V)", "act",
          "Moves hot air out when it's too warm inside.",
          (("12 V 120 mm fan", 8.0), ("relay channel", 2.0), ("1N4007 diode", 0.1)), ("output",), "12V", 0.3,
          ("relay IN to GPIO {pin0}", "12 V + through the relay to the fan's red wire, its black to GND",
           "the 1N4007 across the fan, stripe to +"),
          "const int FAN_PIN_{n} = {pin0};\n",
          "  digitalWrite(FAN_PIN_{n}, RELAY_OFF);\n  pinMode(FAN_PIN_{n}, OUTPUT);\n", "", "", "",
          ("Pull air out high and let it in low: one fan and a vent across from it.",)),
    Block("wax_opener", "Automatic vent opener (wax cylinder, no power)", "passive",
          "A wax cylinder that pushes a vent or lid open as it warms (from about 17 to 25 °C) and lets it close as it "
          "cools: no power, no board, nothing to fail.",
          (("solar vent opener (wax cylinder)", 28.0),), (), "", 0.0, ("bolt it between the frame and the lid",),
          notes=("Lifts about 15 lb: right for a light hinged lid, not a cover on a track.",
                 "Often the best answer for opening on heat: no wiring and it works through a power cut."),
          per="plant", alternative_to=("vent_servo", "track_motor")),
    # ---- plumbing
    Block("drip_line", "Drip line and emitters", "plumb",
          "1/4 in tubing from the main line to each plant, an emitter at each.",
          (("1/4 in tubing, 10 ft", 1.5), ("2 L/h emitter", 0.3), ("barbed tee", 0.2)), (), "", 0.0,
          ("one tee and emitter at each plant, the line's end capped",),
          notes=("Gravity drip wants pressure-compensating emitters only above about 10 psi; from a tank use plain "
                 "ones or open-flow bubblers.",), per="plant"),
    # ---- power and control
    Block("controller", "ESP32 board", "control", "The brain: reads the sensors, runs the rules, drives the rest.",
          (("ESP32 DevKit board", 8.0), ("4-channel 5 V relay board", 6.0)), (), "5V", 0.25,
          ("the board's 5V and GND from the buck converter",)),
    Block("power_12v", "12 V power (mains)", "power", "A 12 V supply and a buck converter down to 5 V for the board.",
          (("12 V 5 A power supply", 15.0), ("12 V to 5 V buck converter, 3 A", 3.0)), (), "", 0.0,
          ("supply + and - to the 12 V rail; the buck's input on the rail, its 5 V out to the board and servos",),
          notes=("Outdoors: everything in a sealed box, the supply's mains side indoors or in a weatherproof "
                 "outlet box; a GFCI outlet.",)),
    Block("power_solar", "12 V solar power", "power",
          "A small panel, a battery and a charge controller: runs where there's no outlet.",
          (("20 W 12 V solar panel", 35.0), ("12 V 7 Ah sealed lead-acid battery", 20.0), ("PWM charge controller", 12.0),
           ("12 V to 5 V buck converter, 3 A", 3.0)), (), "", 0.0,
          ("panel to the controller's PV, battery to BAT, the load terminals to the 12 V rail",),
          notes=("Sized by watt-hours a day (inventions.power_budget): a 20 W panel gives about 60 to 80 Wh on a "
                 "clear day.",), alternative_to=("power_12v",)),
)}

# The words in a need or a sketch that point to each block (lowercase, matched as whole words or phrases).
WORDS: dict[str, tuple] = {
    "soil_moisture": ("water", "watering", "dry", "moisture", "irrigate", "irrigation", "thirsty", "wet"),
    "air_temp": ("temperature", "temp", "heat", "hot", "cold", "frost", "humidity", "greenhouse"),
    "tank_level": ("tank", "h2o", "reservoir", "barrel", "refill"),
    "water_valve": ("water", "watering", "irrigate", "irrigation", "drip", "h2o", "valve"),
    "dosing_pump": ("fertilizer", "fertilize", "fertiliser", "nutrient", "nutrients", "liquid feed", "dose"),
    "vent_servo": ("vent", "lid", "flap", "open", "close", "open/close"),
    "track_motor": ("track", "rollers", "roller", "slide", "retract", "collapsible", "roll"),
    "wax_opener": ("vent", "lid", "open", "auto open", "temp", "temperature"),
    "drip_line": ("water", "watering", "drip", "per plant", "each plant", "tower", "h2o"),
    "daylight": ("dawn", "dusk", "sunrise", "sunset", "daylight", "dark"),
    "coop_door": ("coop door", "pop door", "chicken door", "hen door", "coop's door"),
    "fan": ("fan", "ventilation", "ventilate", "airflow", "exhaust", "too hot", "stuffy"),
}


def blocks_for(words: str) -> list[str]:
    """Pure logic. The blocks his words point to (`WORDS`), in `BLOCKS` order, each once; a coop door also when a
    coop (or chickens, hens) and a door are both said, apart ("a door for the chicken coop")."""
    import re

    text = " " + re.sub(r"[^a-z0-9/+ ]+", " ", (words or "").lower()) + " "
    found = [b for b in BLOCKS if any(f" {w} " in text for w in WORDS.get(b, ()))]
    coop = re.search(r" (?:coop|chickens?|hens?) ", text) and re.search(r" doors? ", text)
    if coop and "coop_door" not in found:  # "a door for the chicken coop": a coop and a door, said apart
        found.insert(list(BLOCKS).index("coop_door") - sum(1 for b in found if list(BLOCKS).index(b) >
                                                            list(BLOCKS).index("coop_door")), "coop_door")
    return found


# ESP32 DevKit pins safe with Wi-Fi on (see the module docstring), in the order they're handed out.
ANALOG_PINS = (34, 35, 36, 39, 32, 33)  # ADC1 only; the input-only ones first, since they're good for nothing else
GENERAL_PINS = (25, 26, 27, 13, 16, 17, 18, 19, 23, 4)
I2C_PINS = (21, 22)


def allocate(needs: list[tuple]) -> dict:
    """Pure logic. Pins for each (key, needs) in order: {key: [pin, ...]}, an analog need from ADC1, an input or an
    output from the general pins (after those, the analog pins that can drive a line, 32 and 33), I2C the shared
    pair. ValueError when they run out."""
    analog = list(ANALOG_PINS)
    general = list(GENERAL_PINS)
    out: dict = {}
    for key, kinds in needs:
        pins = []
        for kind in kinds:
            if kind == "i2c":
                pins.extend(I2C_PINS)
                continue
            pool = analog if kind == "analog" else (general or [p for p in analog if p in (32, 33)])
            if not pool:
                raise ValueError("That's more pins than one ESP32 has: split it across two boards, or use an I2C "
                                 "expander (PCF8574) for the switches.")
            pin = pool[0]
            for other in (analog, general):
                if pin in other:
                    other.remove(pin)
            pins.append(pin)
        out[key] = pins
    return out
