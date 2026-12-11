# Salvage builds and improvising (DEC-0310)

*Planned 2026-12-10 by Claude, on Zac's ask. Water side first.*

## What he asked

After watching *The Boy Who Harnessed the Wind*: "if I had to build a windmill out of pieces that I got from a
junkyard ... would mia be able to walk me through it and help me to do it right And safely", and "if I told her that
I could take the water pump out of an old truck to use for a well, I would want her to be able to help me rig up
devices and pull from other things. And be intelligent about how I could use different aspects of my environment".
He wants her to be a useful survival resource. On the plan: "yes build it, start with the water side".

## The idea

Not a list of projects: a way of thinking she has in code, the way decks and coops are worked out in
core/build_calcs.py rather than by the model.

1. **What a salvaged part is and can do** (`core/salvage_parts.py`): each common junkyard, farm and house part, by
   the names people call it: what it really is, what it needs to run (a drive, power, a prime), its limits in numbers
   (how far it can pull water up, how high it can push it, its flow, its speed, its volts), what it's good for, what
   it must never be used for, its dangers, and what has to be done to it first. A truck's "water pump" is a coolant
   circulator: no housing of its own (it bolts to the engine), belt-driven, not self-priming, can't pull water from a
   deep well, and its antifreeze residue keeps it off drinking water until it's cleaned.
2. **The physics** (`core/water_sums.py`, then power and wind): how far any surface pump can lift (about 25 ft at
   sea level, less up high), pipe friction, total head, the watts a flow at a head takes, a pulley's ratio, a ram
   pump's delivery, a tank's pressure by its height, what a person can pump by hand or bicycle, how much water a
   household and its animals need. Usual figures, said as such.
3. **Matching parts to the job** (`core/improvise.py`): "I have X, Y and Z; I need water from my 30 ft well" gives,
   for each part named, works / works if ... / won't, with the reason in numbers, what's missing, and what would work
   instead at that depth (a submersible, a hand cylinder pump down the well, a rope pump, a bucket; a ram pump on a
   creek with a fall; rain from the roof).
4. **His surroundings**: the water's depth and kind, the distance and climb to where it's used, a creek's fall, the
   roof's area and the rain, and (with the windmill) the wind and the sun. Later read from what MIA already knows of
   his land (core/property, the weather) rather than asked each time.
5. **Safety stops in code, said every time they apply**, never left to the model: electricity near water needs a
   GFCI; belts and pulleys need a guard and nothing loose; drinking water never through a fuel pump, a radiator or a
   chemical drum, and always tested or treated; never climb into a well; an engine never runs where its exhaust
   collects.
6. **Walking him through a build** (stage two): a staged build on the learning-path pattern (core/paths.py): plan,
   gather, bench test, install, first run; each stage checked by evidence (a photo, a reading, his word) before the
   next, with the stage's safety stops first.
7. **The offline library underneath**: Energypedia, Appropedia, Low-tech Magazine, the Army's field manuals and
   iFixit (core/offline_library.py) for the background, so it works without the internet.

## Stages

| Stage | What | State |
|---|---|---|
| S1 | Water: parts catalogue (pumps, tanks, drives), water sums, matching, the water safety stops; tools `salvage_part` and `rig_water` (tests/test_improvise.py) | built 2026-12-10 |
| S2 | Staged walkthroughs: "Rig water from salvage" (core/salvage_water_path.py, a learning-path program in Water and power: measure the water, choose by the numbers, bench test, plumb and guard, first run; depth and flow counted, the rest said); and "Build a windmill from salvage" (core/salvage_wind_path.py: know the wind and the spot, choose and gear the generator, blades balanced, brake, dump load and fuse, raise it and charge) | built 2026-12-10 |
| S3 | Power and wind: alternators, motors as generators, blades, tower, furling, brake and dump load, wire and fuses (core/wind_sums.py; generators and PVC blade stock in core/salvage_parts.py; the tool `rig_wind`: safety stops first, the rotor's power at his wind, the tower's height, each generator's cut-in and step-up, the wire to the battery) | built 2026-12-10 |
| S4 | His land read in: water depth, creek fall, roof area, wind, sun from MIA's own records (core/improvise.land_records: his well's water depth, creek's fall, average wind and battery volts, kept by set_preparedness, and his town's elevation from the forecast; filling only what his words leave out, said as his records. Roof area was already kept, water.roof_sqft; sun is S5's with solar heating) | built 2026-12-10 |
| S5 | More builds through the same frame: solar water heating, filters, rocket stove, pedal power | solar water heating built 2026-12-10 (core/solar_heat.py, the tool `rig_hot_water`: a batch heater from an old tank, a drum as a solar shower, a radiator or a glass door worked in; relief valve, scalding, weight, frost and tempered glass said first); pedal power built 2026-12-10 (core/pedal_power.py, `rig_pedal`: a bike turning a treadmill motor, washer motor, alternator or dynamo, its roller or pulley, an hour's watt-hours and what they run); a rocket cookstove built 2026-12-10 (core/rocket_stove.py, `rig_rocket`: cans, bricks or an old propane tank, its sizes and a boil's wood; outdoors only, nothing galvanized or concrete in the fire, a propane tank filled with water before it's cut); a gravity sand filter built 2026-12-10 (core/water_filter.py, `rig_filter`: a drum's or a bucket's layers, its flow at a slow sand filter's rate against his people's need, ripening; always boiled or bleached after) | built 2026-12-10 |
| S6 | Power from a creek: core/hydro_power.py, `rig_hydro` (half the creek taken; the pipe, a cup wheel, a pump run backwards or a water wheel for the fall; each generator at the wheel's speed; never unloaded, water rights, the pipe's pressure); his creek's flow kept with its fall | built 2026-12-10 |
| S7 | What his land could give: core/land_options.py, `land_options` (his well, creek, wind and roof from his records, each in numbers from the builds' own sums, the sun always, and what to measure for the rest) | built 2026-12-10 |
| S8 | On the screen too (DEC-0125): Power's Salvage tab (web/power.js, core/web_power.salvage, /api/power/salvage): each build answered from what he types in its voice tool's own words, and what his land could give | built 2026-12-10 |
| — | "Build a sand water filter" walkthrough (core/salvage_filter_path.py): water and container, wash and layer, outlet and flow (counted), ripening (days counted), disinfect and upkeep | built 2026-12-10 |
| — | "Build a rocket cookstove" walkthrough (core/salvage_rocket_path.py): safe spot and materials, size and cut, insulate and set the pot's gap, light it and boil a gallon (minutes counted) | built 2026-12-10 |
| — | "Build a solar water heater" walkthrough (core/salvage_solar_heat_path.py): spot and weight, strip and blacken the tank, box and tempered glass, relief and mixing valves and the day's rise (°F counted) | built 2026-12-10 |
| — | "Build a pedal generator" walkthrough (core/salvage_pedal_path.py): choose and test the generator (volts counted), stand and guarded roller, diode, fuse and meter, an hour's charge (amps counted) | built 2026-12-10 |
| — | "Build a creek generator" walkthrough (core/salvage_hydro_path.py): fall, flow (both counted) and the water's rights, screened intake and pipe, wheel with dump load, first run (amps counted) | built 2026-12-10 |
| — | "Build a ram pump" walkthrough (core/salvage_ram_path.py): fall (counted) and the water's rights, a straight rigid drive pipe, the ram from fittings tuned to beat, delivery to the tank (gallons a minute counted) | built 2026-12-10 |
| — | "Build a spring box" walkthrough (core/salvage_spring_path.py): the spring's gallons a minute in the dry season (counted) and what's uphill and whose water it is, digging to the eye (a trench never deeper than his waist without shoring, never alone) and a sealed box with a lid, screened overflow, clay or plastic seal, a ditch and a fence, shock-chlorinating and a lab test for coliform bacteria before anyone drinks it, then the line to the tank below frost (gallons a minute counted) | built 2026-12-10 |
| — | "Build a rainwater system to drink from" walkthrough (core/salvage_rain_path.py): a roof safe to drink from (no treated shakes, asbestos or lead) and its footprint (counted), screened gutters and a first-flush diverter sized at about 1 gallon per 100 sq ft (never under 2), a food-grade opaque screened tank on a solid pad and never entered, the first rain's gallons (counted), then filter, disinfect and a coliform lab test before anyone drinks | built 2026-12-10 |
| — | What he could build with what he's got: core/junk_pile.py, `salvage_from_parts` (Power, observe) and the Salvage tab's first entry: his parts from his words and his inventory matched to the builds, ready or one part short, with what each also needs, its walkthrough and its question, and his land's say. The parts finder now lets the longest match win ("windshield washer pump") | built 2026-12-10 |
| — | A solar food dryer: core/solar_dryer.py, `rig_dryer` (Power, observe): an old window or glass door over black roofing tin, screened vents, pallet frame; the water a food loses (fruit to about 20%, vegetables to 8%), its trays (1.5 lb a sq ft) and clear days (1,000 BTU a pound of water, about a quarter of 1,400 BTU a sq ft of glass); food-safe trays only, meat never dried raw (160°F first), screened vents, damp nights, insects' eggs, tempered glass, HT pallets, old lead paint said first. On the Salvage tab and in the junk pile. Its walkthrough, "Build a solar food dryer" (core/salvage_dryer_path.py): a sunny spot and food-safe trays, the collector (tempered glass, the absorber's paint cured and aired, an old window's lead paint wet-scraped), the drying box with screened vents and 1.5 lb a sq ft, then a first batch (the box's °F counted, at least 95), frozen 48 hours and jarred. A sweep of 20 drying questions: 18 reach code now (14 before): sizing and temperature questions, "dry my garden tomatoes with the sun", drying without electricity, a homemade dehydrator's trays, pallets for a food dryer; herbs are told to dry out of direct sun. "How do I sun dry tomatoes" and "how do I know when dried apples are done" stay the model's | built 2026-12-10 |
| — | A root cellar: core/root_cellar.py, `rig_cellar` (Power, observe): a buried 55-gallon drum, trash can or old chest freezer (a new part, its refrigerant and latch first); what it holds (gallons ÷ 7.48 over a bushel's 1.24 cu ft, half of it food in straw or sand), the depth for his frost line, each crop's keeping (University of Minnesota and Penn State tables: potatoes 38 to 40°F, carrots in damp sand, apples kept apart for ethylene, onions and squash never in one); 811, a trench never deeper than his waist alone, drainage and a vent said first. A bare "how do I build a root cellar?" or a walk-in one stays core/offgrid_rules'. On the Salvage tab and in the junk pile. Its walkthrough, "Build a root cellar" (core/salvage_cellar_path.py): a dry spot and the container made safe, digging safely below the frost, set on gravel, vented and covered, then filled (the cellar's °F after a week counted, 40 or under). A sweep of 20 root cellar questions (2026-12-11): 19 reach code (6 before, besides the course and the general answer): what goes in one, onions in it, apples beside potatoes, carrots all winter, potatoes without a basement, vegetables underground, sprouting potatoes, a cellar too warm and a buried freezer said plainly (core/root_cellar.keep_said) | built 2026-12-10 |
| — | Read more offline: each answer names the installed offline packs that cover the build (improvise.read_more) | built 2026-12-10 |

## Rules

- Numbers in code, never the model's. The model only phrases what the code worked out.
- A safety stop that applies is always said, before the how.
- Drinking water is the strictest case: anything that touched fuel, antifreeze, solder or chemicals isn't for it.
- Read only: these tools change nothing, so their tier is `observe`.

**Salvage sweep (2026-12-10).** Forty everyday salvage questions went through whole turns with a stubbed model. Ten that the code could answer went to the model and now reach it: two-sentence water questions, water with no power (which now names the ways that need none: a ram pump, a pitcher pump within about 20 ft, a deep-well hand pump or a bucket), power from pedalling, heating water with the sun, and asking about a part another way (cutting a propane tank open, old laptop batteries, an IBC tote, a whole washing machine). Car batteries in the plural are found too. `tests/test_salvage_sweep.py`. A second round routed the rest: blade, rotor and tower size and "is my place windy enough" (now with a verdict from his average wind: below 7 mph weak, 10 mph or more good), an alternator's speed or volts, a car-battery bank, a roof's rain, and progress on a build he started ("how far along am I with my windmill?").
