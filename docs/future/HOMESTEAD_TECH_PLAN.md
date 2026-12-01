# Homestead Tech: from a sketch to a working build

Zac, 2026-11-30, sending a sketch of a collapsible per-plant greenhouse: "I want to be able to send MIA pictures like
this and brainstorm, design and build hardware and software for all kinds of homestead tech. She should be able to
help me make affordable and efficient smart tech like this to make the homestead easier and operate better."

## What it is

An invention goes **idea → brainstorm → design → build → running**, on the Inventions page (in The Lab) and by
voice. The same rules as the rest of MIA hold: every part, price, pin, wire, power figure and line of firmware is
worked out in code from checked building blocks (core/tech_blocks.py), never improvised by the model; the model reads
his sketch and phrases the answers; buying and flashing stay his.

## Built (2026-11-30)

1. **His sketch in** (core/inventions.read_sketch, POST /api/inventions/sketch): a photo from the phone or the PC,
   kept in the household's `inventions/` folder by its content, read by the PC's own vision model (core/sight.py's;
   nothing leaves the PC): its title, every word written on it, and each thing drawn.
2. **Brainstorm** (inventions.brainstorm): the blocks his words and his sketch point to, what every design needs (the
   board, power, drip line where there's water, a tank float wherever a pump or valve draws), the cheaper or simpler
   choices (a wax-cylinder opener instead of a motor, a pump if the tank is low, solar without an outlet), and the
   questions only he can answer.
3. **Design** (inventions.design): the parts with typical prices and the total; the ESP32's pins (safe with Wi-Fi on,
   never shared, "won't fit one board" said); the wiring line by line; the power budget per rail and per day (solar or
   not); the rules with his numbers; the whole firmware; what goes wrong first; the build order.
4. **Build** (invention.bench): the firmware written as a PlatformIO project in his labs folder; the stage
   (idea, designing, building, running) his to set.

## The blocks (core/tech_blocks.py)

Sense: capacitive soil moisture (per plant), DHT22 air temperature, a float switch per tank. Act: a zero-pressure
12 V valve (a gravity tank can't open the common pilot valves), a 12 V diaphragm pump, a peristaltic dosing pump with a
check valve (so the water and fertilizer tanks never mix through the tee), a servo for a light lid, a gear motor on a
track with limit switches and a travel time limit (his "rollers on track"). Passive: a wax-cylinder vent opener (no
power, works through an outage). Plumb: drip line and emitters. Power: a 12 V supply with a buck to 5 V, or a 20 W
solar kit. Control: an ESP32 and a relay board (relays off at power-up; RELAY_ON for the common active-low boards).

## His first sketch, worked

A collapsible per-plant greenhouse, a water tank and a fertilizer tank on a tee, a tower planter: soil sensors for
the plants, the air temperature, a float in each tank, one water valve, a dosing pump, the cover on a track, drip
line, an ESP32 and 12 V power. For four plants, about $126 in parts at typical prices; 16 pins on one board; under
3 A at 12 V; about 34 Wh a day, so a 20 W panel covers it. The firmware waters when the plants' soil averages under 35%
(never from a low tank), feeds 20 ml once a week during a watering (never from a low fertilizer tank), and rolls the
cover open over 27 °C and shut under 22 °C.

Also built the same day:
- **Connect To MIA** (inventions.connect): each reading made a Lab sensor of his, the keys shown once as a secrets.h
  to paste; the firmware then sends each reading once a minute, so the Lab graphs them.
- **Print these** (inventions.printables): the board's box and standoffs, the DHT22's box, the cover's film clips,
  each at sizes the print catalog takes, made with its Make It.
- **More blocks**: daylight (a photoresistor), a coop door on a linear actuator (open at dawn, shut 25 minutes after
  dusk, shut at power-up so a power cut at night never leaves it open), and a 12 V fan.

Then, from a review of all of it (12 findings, each fixed): the cover shut at power-up as the door is; every
motor driver's enable held low until the board is ready; a design refused that can't be built safely (a valve and a
pump both, a pump with no tank float, dosing with nothing to dose into, two ways to move one cover, more of a block
than one design holds); every rule held to a sensible range and the open and close numbers kept apart; many plants
sharing the board's six soil sensors; "feed" and a bare "door" no longer pick a fertilizer pump or a coop door; only
the readings that have keys reported; a sketch's upload stopped at 15 MB as it comes in; and Connect never removing
another person's sensors. And **its own screen**: once connected, a live panel laid out from its blocks (each
reading in words with its last day as a trend line, the cover's and door's state, anything needing him).

The print catalog gained a **hoop house cross connector**: two halves bolted crossed hold a purlin to each hoop,
sized from his words ("pipe connectors for the purlin on 3/4 inch EMT").

## Next

- MIA noticing from those readings (a plant drying faster than the others, a tank falling, a door that didn't close)
  through the gate; per-plant watering (a valve per plant) when the blocks allow it.
- The cover's track and rollers and the tower's pots as new printed parts at his sizes.
- More blocks as ideas need them: a tank level in liters (a waterproof ultrasonic sensor), a frost cloth on a timer,
  a camera on a plant; heat mats stay a ready-made thermostat (MIA's designs never wire mains). Checks of each design
  in the ESP32 simulator (core/esp32_sim.py) before it's built, and a compile on the PC once PlatformIO is installed.
- Sketches by voice and on the glasses: "look at this idea" opening the sketch flow from Talk.
