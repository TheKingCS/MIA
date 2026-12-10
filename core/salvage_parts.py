"""
core.salvage_parts
====================

What a salvaged part really is and can do (DEC-0310, docs/SALVAGE_BUILDS_PLAN.md S1): the parts a junkyard, a farm
and a house are full of, each by the names people call it, with what it is, what it needs to run, its limits in
numbers, what it's good for, what it must never be used for, its dangers and what to do to it first. The water side
first: pumps, tanks and containers, pipe, and the drives that turn a pump (a bicycle, a car battery, motors, a small
engine); then power (S3): what makes power when it's spun (an alternator, a treadmill motor, a direct-drive washer
motor, a bike dynamo) and blade stock. core/improvise.py matches them to a job; the numbers here are usual figures for the common sizes, said as
such.

`find(words)` gives the parts his words name (longest names first, so "truck water pump" is the coolant pump, never
a "water pump" in general); `card(part)` says one as sentences.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from typing import Optional


@dataclass(frozen=True)
class Part:
    """One kind of salvaged part. `kind` is pump, drive, generator, panel, store, pipe or material. Numbers are None
    when they don't apply: `suction_ft` how far it pulls water up from below it (0 for one that must sit in the
    water), `head_ft` the highest it pushes water (its shut-off head), `gpm` its usual flow at low head, `rpm` the
    shaft speed it wants (low, high), `volts` and `watts` what it runs on (or, for a drive, what it gives). `potable`
    is whether it can carry drinking water as it comes (False: never, or not until the `prep` says). `extras` holds
    the rest: a store's "gallons" (and "cellar" for what can be buried as a root cellar), a hose's "inside_in", "say_what" when what it really is surprises (a truck's "water
    pump" is a coolant circulator), "not_water" when it must never pump water, "volts_per_rpm" and "generator" for
    what makes power when it's spun (a treadmill motor, a direct-drive washer motor), "blades" for blade stock,
    "glazing" for glass that can cover a solar collector, "danger_first" for a part whose dangers come before
    anything else (a microwave's transformer, lithium cells), "stove" for what a part is in a stove (a tube, the
    chamber, a body, or never inside the fire), "dryer" for what a part is in a solar food dryer (glazing, a vent's
    screen, the frame, the absorber, or never touching food)."""

    key: str
    name: str
    names: tuple[str, ...]
    kind: str
    what: str
    needs: tuple[str, ...] = ()
    good_for: tuple[str, ...] = ()
    never_for: tuple[str, ...] = ()
    dangers: tuple[str, ...] = ()
    prep: tuple[str, ...] = ()
    suction_ft: Optional[float] = None
    head_ft: Optional[float] = None
    gpm: Optional[float] = None
    rpm: Optional[tuple[int, int]] = None
    volts: Optional[str] = None
    watts: Optional[float] = None
    submersible: bool = False
    self_priming: bool = False
    potable: bool = False
    extras: dict = field(default_factory=dict)


PARTS: tuple[Part, ...] = (
    Part("coolant_pump", "a truck's or car's water pump (the engine's coolant pump)",
         ("truck water pump", "car water pump", "engine water pump", "coolant pump", "water pump (?:off|out of|from) "
          r"(?:a|an|my|the|an old) (?:old )?(?:truck|car|engine|pickup|van|tractor)", "truck'?s water pump",
          "tractor'?s water pump", "tractor water pump",
          "car'?s water pump", "automotive water pump"),
         "pump",
         "a centrifugal circulator made to push coolant round an engine's closed loop. Its impeller is open at the "
         "back: the engine block is its housing, so on its own it has none",
         needs=("a housing or backplate with an inlet in the middle, made and sealed (a plate of steel or thick "
                "plywood with a gasket, the inlet at the impeller's eye)",
                "a belt drive at about 1,500 to 3,000 rpm, roughly 1/2 to 1 hp (an engine, an electric motor, a "
                "bicycle only for a trickle)",
                "a prime (filled with water before it starts) and a foot valve at the bottom of the suction pipe",
                "a guard over the belt and pulleys"),
         good_for=("moving lots of water a short way at low lift: a pond, a cistern or a shallow well to a garden, "
                   "a stock tank or a higher barrel", "circulating water (a solar heater, a fish tank's pond)"),
         never_for=("a well deeper than about 10 to 15 ft below it", "high pressure or a long climb"),
         dangers=("a spinning belt and pulley take fingers, hair and loose clothes",
                  "antifreeze (ethylene glycol) left in it is poison"),
         prep=("flush it many times with hot soapy water and then clean water before any water you or animals "
               "drink goes through it; for drinking water a new pump or a food-safe one is better",
               "check the bearing and seal: a weeping hole under the pulley flange means the seal is gone"),
         suction_ft=10, head_ft=35, gpm=30, rpm=(1500, 3000), watts=500, extras={"say_what": True}),
    Part("washer_drain_pump", "a washing machine's drain pump",
         ("washing machine (?:drain )?pump", "washer (?:drain )?pump", "drain pump (?:from|off|out of) (?:a|the|an "
          "old) (?:washer|washing machine|dishwasher)", "dishwasher (?:drain )?pump"),
         "pump", "a small mains-powered centrifugal pump that empties a washer's tub",
         needs=("mains power (120 V, or 230 V outside North America) through a GFCI",
                "to sit below the water or be primed (not self-priming)"),
         good_for=("draining or emptying a barrel, a tub or a pit", "moving water a few feet up and a short way"),
         never_for=("lifting from a well", "running dry: it burns out"),
         dangers=("mains electricity next to water: always a GFCI",),
         prep=("rinse out the lint and soap",),
         suction_ft=0, head_ft=6, gpm=6, volts="120 V AC", watts=40),
    Part("rv_pump", "an RV's, boat's or sprayer's 12 V diaphragm pump",
         ("rv (?:water )?pump", "camper (?:water )?pump", "boat (?:water )?pump", "12 ?v(?:olt)? (?:water |diaphragm )?"
          "pump", "diaphragm pump", "sprayer pump", "shurflo", "seaflo"),
         "pump", "a self-priming 12 V diaphragm pump made to give a camper its tap pressure",
         needs=("12 V from a battery (5 to 8 A while it runs) with a fuse near the battery",
                "a strainer on its inlet (grit ruins its valves)"),
         good_for=("pressure from a barrel, tote or cistern to a tap, a hose or a drip line",
                   "pulling from a shallow cistern or a barrel", "running off a car battery and a small solar panel"),
         never_for=("lifting more than about 6 to 10 ft", "big flows"),
         dangers=("a car battery shorted through a wire starts fires: fuse it",),
         prep=("most are made for drinking water (look for NSF on its label)",),
         suction_ft=8, head_ft=120, gpm=3, volts="12 V DC", watts=80, self_priming=True, potable=True),
    Part("washer_pump_12v", "a car's windshield washer pump",
         ("windshield washer pump", "washer fluid pump", "windscreen washer pump"),
         "pump", "a tiny 12 V pump that squirts washer fluid for a few seconds at a time",
         needs=("12 V with a fuse", "to sit at or below the water's level"),
         good_for=("a little fountain, a drip for a few plants, topping up a small tank on a timer",),
         never_for=("running for long (it overheats)", "drinking water (washer fluid's methanol)"),
         dangers=("washer fluid left in it is poison",),
         suction_ft=0, head_ft=10, gpm=0.5, volts="12 V DC", watts=30),
    Part("sump_pump", "a sump pump",
         ("sump pump", "submersible (?:utility |sump )?pump", "basement pump", "utility pump"),
         "pump", "a mains-powered pump made to sit in water and push it up and out",
         needs=("to sit in the water (it's cooled by it)", "mains power through a GFCI", "a check valve above it"),
         good_for=("lifting from a pond, a cistern or a big dug well when it's lowered in on a rope",
                   "moving lots of water up 10 to 15 ft"),
         never_for=("pulling from below it (it can't suck)", "drinking water unless it's food-safe"),
         dangers=("mains electricity in water: GFCI, and unplug it before touching it or the water",),
         suction_ft=0, head_ft=22, gpm=35, volts="120 V AC", watts=400, submersible=True),
    Part("pool_pump", "a pool or hot tub pump",
         ("pool pump", "hot tub pump", "spa pump", "pool filter pump"),
         "pump", "a self-priming centrifugal pump with a strainer basket, made for big flows at low head",
         needs=("mains power (often 240 V) through a GFCI", "a prime in its basket the first time"),
         good_for=("big flows from a pond or a shallow cistern for irrigation", "filling a tank from a pond"),
         never_for=("a well deeper than about 10 ft", "a long climb"),
         dangers=("mains electricity near water: GFCI", "pool chemicals left in it"),
         suction_ft=10, head_ft=50, gpm=50, volts="120 or 240 V AC", watts=1100, self_priming=True),
    Part("jet_pump", "a shallow-well jet pump",
         ("jet pump", "shallow well pump", "shallow-well pump"),
         "pump", "a house's surface well pump for wells where the water stands within about 25 ft",
         needs=("mains power", "a prime, a foot valve and a sealed suction pipe (one air leak and it won't lift)",
                "a pressure tank and switch to run a house"),
         good_for=("a shallow well or a lake to a house's pressure",),
         never_for=("water more than about 25 ft down (a deep-well jet with two pipes reaches about 90 ft)",),
         dangers=("mains electricity: turn the breaker off before working on it",),
         suction_ft=25, head_ft=100, gpm=8, volts="120 or 240 V AC", watts=750, potable=True),
    Part("well_submersible", "a deep-well submersible pump",
         ("submersible well pump", "deep[- ]well submersible(?: pump)?", "deep well pump", "deep-well pump", "well pump",
          "submersible pump"),
         "pump", "a long thin pump that hangs down a drilled well in the water and pushes it all the way up",
         needs=("to hang below the water on its pipe with a safety rope", "its wire run (most are 240 V, a 3-wire "
                "one needs its control box)", "a check valve, and a pressure tank and switch for a house"),
         good_for=("a drilled well of any usual depth up to its rating",),
         never_for=("running dry", "being lowered by its wire"),
         dangers=("240 V: a fault in the well can shock anyone touching water", "dropping it down the well"),
         prep=("test it in a barrel first: it must be under water to run, and only for a few seconds",
               "its label gives its depth (its gpm at so many feet of head)"),
         suction_ft=0, head_ft=200, gpm=10, volts="240 V AC (some 120 V)", watts=750, submersible=True,
         potable=True),
    Part("pitcher_pump", "a hand pitcher pump",
         ("pitcher pump", "hand pump", "farm hand pump", "cast iron pump", "old hand pump"),
         "pump", "a cast-iron hand pump that lifts water by suction with a leather cup",
         needs=("a prime (a cup of water poured in) and a foot valve", "a sealed pipe down to the water",
                "a new leather cup if it's dried out"),
         good_for=("a shallow well, cistern or spring within about 20 ft", "water with no power at all"),
         never_for=("water deeper than about 20 to 25 ft (then a deep-well hand pump with its cylinder down in the "
                    "water)",),
         prep=("soak or replace the leather; old ones may have lead in them, so test the water",),
         suction_ft=22, head_ft=5, gpm=5, potable=True),
    Part("fuel_pump", "a car's electric fuel pump",
         ("fuel pump", "gas pump (?:from|off|out of) (?:a|the|my) (?:car|truck)", "electric fuel pump"),
         "pump", "a 12 V pump made to push gasoline, cooled and lubricated by the fuel running through it",
         needs=("fuel, not water: water rusts it and it runs hot without fuel",),
         never_for=("water: it rusts and runs hot without fuel cooling it", "drinking water, ever: fuel residue"),
         dangers=("gasoline residue", "a spark near fuel vapour"),
         suction_ft=1, head_ft=90, gpm=0.7, volts="12 V DC", watts=60, extras={"say_what": True, "not_water": True}),
    Part("water_heater_tank", "an old water heater tank",
         ("water heater", "hot water heater", "hot water tank", "water heater tank"),
         "store", "a steel tank rated for about 150 psi, 30 to 50 gallons, usually with a sacrificial anode",
         needs=("a pressure relief valve on anything it heats or pressurises",),
         good_for=("a solar batch heater (stripped of its jacket, painted black, in a glazed box)",
                   "a small storage tank"),
         never_for=("being sealed and heated with no relief valve: it can explode",),
         dangers=("a sealed, heated tank is a bomb without its relief valve", "old sediment and rust inside"),
         prep=("flush the sediment out", "keep or add a T&P relief valve"),
         extras={"gallons": 40}),
    Part("barrel", "a 55-gallon drum",
         ("55 ?gal(?:lon)? (?:drum|barrel)", "rain barrel", "plastic (?:drum|barrel)", "blue (?:drum|barrel)",
          "drums?", "barrels?"),
         "store", "a 55-gallon plastic (HDPE) or steel drum",
         needs=("to know what it held: food-grade only for drinking water (HDPE, recycling number 2, and it held "
                "food or soft drinks)",),
         good_for=("rain catchment off a roof", "a header tank up high for pressure", "a ram pump's air chamber "
                   "or a settling tank"),
         never_for=("drinking water if it held chemicals, oil or anything unknown",),
         dangers=("a full drum weighs about 460 lb: a stand up high must be built for it",),
         prep=("wash it with soap, then a little bleach, and rinse", "screen the inlet against mosquitoes",
               "keep it out of the sun or painted, so nothing grows in it"),
         extras={"gallons": 55, "cellar": "drum"}),
    Part("trash_can", "a plastic trash can",
         ("(?:plastic |rubbermaid |brute )?(?:trash|garbage) ?cans?",),
         "store", "a 32 to 45 gallon plastic can, often HDPE, with a loose lid",
         needs=("a tight lid and a screen over the inlet, or mosquitoes find it in a week",
                "a spigot fitted low with a bulkhead fitting and sealant"),
         good_for=("a rain barrel for the garden", "a settling tank or a feed bin"),
         never_for=("drinking water: it isn't food-grade unless the maker says so, and the lid isn't sealed",
                    "holding water up high: its thin walls bulge"),
         dangers=("a full 32-gallon can weighs about 270 lb: set it on a solid, level base",),
         prep=("wash it with soap and rinse it", "keep it in the shade or painted, so nothing grows in it"),
         extras={"gallons": 32, "cellar": "drum"}),
    Part("ibc_tote", "an IBC tote",
         ("ibc tote", "ibc", "tote tank", "275 ?gal(?:lon)? tote", "330 ?gal(?:lon)? tote", "totes?"),
         "store", "a 275 or 330 gallon plastic tank in a steel cage, with a valve at the bottom",
         needs=("to know what it held (food-grade only for drinking water)", "a level, solid base: 2,300+ lb full"),
         good_for=("rain catchment", "a stock-water tank", "a header tank on a stand or a hill"),
         never_for=("drinking water if it held chemicals",),
         dangers=("a full tote on a weak stand", "sunlight grows algae through its white plastic"),
         prep=("wash it out", "cover it or paint it dark against sun"),
         extras={"gallons": 275}),
    Part("radiator", "a car or truck radiator",
         ("radiator",),
         "store", "a heat exchanger of thin tubes and fins",
         good_for=("a heat exchanger for a solar or wood-stove water heater", "cooling water in a loop"),
         never_for=("drinking water (old ones have lead solder; antifreeze residue)",),
         dangers=("antifreeze left in it", "lead solder in old copper and brass ones"),
         prep=("flush it many times", "pressure-test it for leaks")),
    Part("garden_hose", "a garden hose",
         ("garden hose", "hose(?:pipe)?s?"),
         "pipe", "a 5/8 or 3/4 inch rubber or vinyl hose",
         good_for=("moving water at low pressure", "a siphon from a higher tank"),
         never_for=("a pump's suction (it collapses) unless it's a stiff suction hose",
                    "drinking water unless it says drinking-water safe (lead in the brass, plastics)"),
         extras={"inside_in": 0.625}),
    Part("bicycle", "a bicycle",
         ("bicycle", "bike", "push ?bike"),
         "drive", "a way to put a person's legs to work",
         needs=("a stand that holds the back wheel off the ground", "a belt or chain from the wheel to the pump"),
         good_for=("turning a pump or a small generator for a while", "about 75 to 100 W, the back wheel at about "
                   "200 to 300 rpm"),
         never_for=("a pump that needs half a horsepower or more for long",),
         dangers=("a spinning wheel and belt: a guard, and nothing loose near it",),
         rpm=(200, 300), watts=100),
    Part("car_battery", "a car battery",
         ("car batter(?:y|ies)", "truck batter(?:y|ies)", "12 ?v(?:olt)? battery", "battery"),
         "drive", "a 12 V lead-acid starting battery, about 50 amp-hours, made for short bursts",
         needs=("a fuse within a foot of its positive post", "charging (a solar panel and controller, or the "
                "vehicle)"),
         good_for=("running a 12 V pump for an hour or two", "storing a small solar panel's charge"),
         never_for=("being run flat every day (a starting battery dies in months; a deep-cycle one lasts)",),
         dangers=("a short circuit melts wire and starts fires", "hydrogen gas while charging: no sparks, air it",
                  "acid"),
         volts="12 V DC", watts=600, extras={"usable_wh": 300}),
    Part("washer_motor", "a washing machine's motor",
         ("washing machine motor", "washer motor", "washing machines?"),
         "drive", "an AC induction motor (about 1/3 to 1/2 hp, 1,725 rpm) in older machines; a direct-drive one in "
         "newer machines is a multi-pole motor that makes a good slow generator",
         needs=("mains power, wired with its start capacitor and a switch", "a pulley and a guard"),
         good_for=("turning a centrifugal pump through a pulley",),
         dangers=("mains electricity", "a spinning pulley"),
         rpm=(1725, 1725), volts="120 V AC", watts=400),
    Part("treadmill_motor", "a treadmill motor",
         ("treadmill motor", "treadmill"),
         "drive", "a permanent-magnet DC motor, about 90 to 130 V, 1 to 3 hp, 4,000 to 6,000 rpm",
         needs=("its controller board or a DC speed controller", "a pulley down to the speed the pump wants"),
         good_for=("turning a pump at a speed set by its controller",
                   "a wind or water generator: spun, its magnets make DC, about 1 V for every 40 rpm (read its label: "
                   "volts over rpm), so it charges a 12 V battery from about 600 rpm"),
         dangers=("mains-level DC voltage", "a heavy flywheel spinning fast",
                  "as a generator it motors the turbine from the battery without a blocking diode"),
         rpm=(4000, 6000), volts="90 to 130 V DC", watts=1500,
         extras={"volts_per_rpm": 0.026, "generator": "a permanent-magnet DC motor"}),
    Part("car_alternator", "a car or truck alternator",
         ("alternator",),
         "generator", "a 12 V generator made for an engine: its magnetism comes from a field coil the battery feeds, "
         "and it's geared to spin at 2,000 to 6,000 rpm",
         needs=("about 2 to 4 A from the battery into its field (the wire to its regulator) before it makes anything",
                "about 1,500 to 2,500 rpm on its shaft to charge (its own pulley is small: 2.5 in)",
                "a fuse on its output and a solid ground"),
         good_for=("charging a battery from a small engine, a water wheel with a big step-up, or a hard-pedalled "
                   "bicycle for a short while",),
         never_for=("a wind turbine driven directly: a rotor turns at a few hundred rpm, and in light wind its field "
                    "drains more from the battery than it gives back",),
         dangers=("its output stud is live whenever the battery is connected: disconnect the battery first",
                  "a spinning pulley and fan"),
         rpm=(1500, 2500), volts="12 V DC", watts=900,
         extras={"generator": "a field-wound alternator (needs battery current to excite)"}),
    Part("washer_direct_drive", "a direct-drive washing machine motor",
         ("direct[- ]drive (?:washer|washing machine)?\\s*motor", "smart ?drive", "fisher (?:&|and) paykel",
          "(?:lg|samsung) direct drive", "washer'?s (?:pancake|direct) motor"),
         "generator", "a flat motor with dozens of magnet poles that turns the drum directly, so spun slowly it makes "
         "three-phase AC at a useful voltage",
         needs=("a three-phase bridge rectifier (from an electronics supplier) to turn its output into DC",
                "a blocking diode or the rectifier's own, and a dump load controller for when the battery is full",
                "a shaft and hub to mount the blades straight onto"),
         good_for=("a direct-drive wind turbine (no gears or belts), the classic junkyard generator",
                   "a slow water wheel"),
         dangers=("its open-circuit voltage climbs high in strong wind: never disconnect it from its load while it "
                  "spins",),
         rpm=(150, 400), volts="three-phase AC, rectified to 12, 24 or 48 V", watts=500,
         extras={"volts_per_rpm": 0.1, "generator": "a many-pole permanent-magnet motor"}),
    Part("bike_dynamo", "a bicycle dynamo or hub generator",
         ("bike dynamo", "bicycle dynamo", "hub dynamo", "dynohub", "bottle dynamo"),
         "generator", "a 6 V, 3 W generator for a bicycle's lights",
         good_for=("a light, or slowly charging a phone through a USB regulator",),
         never_for=("charging a car battery or running a pump (3 W is tiny)",),
         volts="6 V AC", watts=3, extras={"generator": "a bicycle dynamo"}),
    Part("glass_door", "a sliding glass door's panel",
         ("sliding glass doors?", "patio doors?", "glass doors?", "storm doors?", "old windows?", "window glass",
          "storm windows?"),
         "material", "a big sheet of glass; a door's is tempered (marked in a corner) and often double-glazed",
         needs=("checking the corner for the tempered mark before it faces the weather",),
         good_for=("glazing a solar water heater, a cold frame or a greenhouse",),
         never_for=("plain window glass facing hail or kids: it breaks into knife-edged shards",),
         dangers=("a door panel weighs 50 to 100 lb and shatters if an edge is knocked: carry it upright, two people",),
         extras={"glazing": True, "dryer": "glazing"}),
    Part("steel_can", "steel cans (a #10 can, a coffee can, a paint can)",
         ("(?:#|number )10 cans?", "coffee cans?", "paint cans?", "tin cans?", "steel cans?"),
         "material", "thin plain steel, about 4 to 7 in across",
         needs=("burning or scrubbing off any coating or paint first, outdoors and upwind",),
         good_for=("a rocket cookstove's feed tube and riser, packed in a bigger can with insulation",),
         never_for=("a stove's inside if it's galvanized (a dull, crystal-patterned zinc coat)",),
         dangers=("cut edges are razor sharp: gloves, and fold or file them",),
         extras={"stove": "tube"}),
    Part("bricks", "bricks",
         ("fire ?bricks?", "red bricks?", "clay bricks?", "bricks?"),
         "material", "fired clay; firebrick (pale, light) is made for fire, ordinary red brick takes a cooking fire",
         needs=("firebrick, or ordinary clay brick, for the burn chamber; never concrete",),
         good_for=("a rocket stove's burn chamber, laid dry or with clay mortar",),
         never_for=("a wood-burning heater's firebox if they're ordinary hollow-core or cracked bricks",),
         dangers=("a dry-laid stack shifts: keep it low and level, on stone or dirt",),
         extras={"stove": "chamber"}),
    Part("cinder_block", "concrete or cinder blocks",
         ("cinder ?blocks?", "concrete blocks?", "cement blocks?", "breeze ?blocks?"),
         "material", "concrete: strong cold, but it cracks and can burst in a fire's heat",
         good_for=("a stand or a wind shield around a stove, outside the fire",),
         never_for=("the fire's own walls: concrete holds water and can crack or spall, throwing chips, in a hot "
                    "fire",),
         dangers=("flying chips when it bursts in a hot fire",),
         extras={"stove": "never_inside"}),
    Part("galvanized_steel", "galvanized steel (pipe, duct, a bucket)",
         ("galvani[sz]ed", "galvanised", "metal bucket", "duct ?work", "metal duct"),
         "material", "steel coated with zinc: dull grey with a crystal pattern",
         good_for=("a wind shield, a stand or anything kept away from the fire",),
         never_for=("anything that gets hot: heated zinc gives off fumes that cause metal fume fever",),
         dangers=("zinc fumes when it's heated or welded",),
         extras={"stove": "never_inside", "dryer": "never_food"}),
    Part("old_freezer", "an old chest freezer or refrigerator (its body)",
         ("chest freezers?", "old freezers?", "dead freezers?", "old (?:fridge|refrigerator)s?",
          "dead (?:fridge|refrigerator)s?", "broken (?:fridge|refrigerator|freezer)s?"),
         "store", "an insulated, sealed box; a chest freezer's lid opens on top",
         needs=("its refrigerant recovered by a certified technician before any line is cut",
                "its latch and lock taken off, or the door off",),
         good_for=("a buried root cellar for a few bushels, lid up, below the frost line",),
         never_for=("cutting its lines yourself: venting refrigerant is illegal and some are flammable",
                    "leaving it anywhere with a door or latch a child could close from outside",),
         dangers=("a child shut inside suffocates: latch off, door off or a lid that can't lock",),
         extras={"cellar": "freezer", "danger_first": True}),
    Part("window_screen", "window screen (fiberglass, aluminum or wire mesh)",
         ("window screens?", "screen doors?", "insect screens?", "fly screens?", "screen mesh", "hardware cloth"),
         "material", "a fine mesh: fiberglass or aluminum from a window, galvanized wire as hardware cloth",
         good_for=("a solar dryer's vents, keeping flies and wasps out of the cabinet",),
         never_for=("a tray that food lies on: window screen, aluminum and galvanized mesh aren't food-safe "
                    "(acidic fruit takes zinc and aluminum up)",),
         dangers=("cut wire mesh has sharp ends",),
         extras={"dryer": "vent"}),
    Part("pallet", "wooden pallets",
         ("pallets?", "pallet wood", "skids?"),
         "material", "rough hardwood or pine boards; the stamp says how it was treated (HT heat-treated, MB methyl "
                     "bromide)",
         needs=("an HT stamp, never MB, and no stains or spills on it",),
         good_for=("a dryer's or a cold frame's frame and legs, outside where food touches",),
         never_for=("anything food touches, and never burning an MB one",),
         dangers=("nails and splinters: pull the nails and wear gloves",),
         extras={"dryer": "frame"}),
    Part("roof_tin", "corrugated metal roofing (tin)",
         ("corrugated (?:metal|tin|steel|roofing)", "roofing tin", "roof(?:ing)? panels?", "metal roofing",
          "sheet metal", "tin roof(?:ing)?"),
         "material", "thin steel or aluminum sheet, often galvanized",
         needs=("painting black on the sun side with high-heat paint, cured and aired out for a few days",),
         good_for=("a solar dryer's or a solar heater's absorber, under the glass, out of the food's way",),
         never_for=("anything food touches",),
         dangers=("cut edges are razor sharp: gloves",),
         extras={"dryer": "absorber"}),
    Part("propane_tank", "an old propane tank (a 20 lb grill tank or bigger)",
         ("propane (?:tank|bottle|cylinder)s?", "(?:grill|bbq|lp) tanks?", "(?:20|30|100) ?lb tanks?"),
         "store", "thick steel, a good body for a stove or a heater once it's made safe",
         needs=("emptying, the valve removed by a professional or with it open outside for days, then filled to "
                "the brim with water before any cutting",),
         good_for=("a wood stove's or a forge's body, once made safe",),
         never_for=("cutting, drilling or heating before it's been emptied and filled with water: what's left in it "
                    "explodes",),
         dangers=("an 'empty' tank still holds enough gas to explode when cut",),
         extras={"stove": "body"}),
    Part("microwave_transformer", "a microwave oven's transformer (and the microwave itself)",
         ("microwave(?: oven)?(?:'s)? transformer", "\\bmot\\b", "microwave ovens?", "old microwaves?"),
         "material", "a heavy transformer that steps mains up to about 2,000 V for the magnetron, beside a capacitor "
         "that holds a deadly charge after it's unplugged",
         good_for=("its fan motor, turntable motor, switches and wire",
                   "the transformer's iron core, rewound with thick wire, for a spot welder, but only by someone "
                   "trained in mains work"),
         never_for=("running the transformer as it comes: its 2,000 V output kills at once, and many people have died "
                    "trying 'fractal burning' with one",),
         dangers=("the high-voltage capacitor can hold a lethal charge long after unplugging: never open one unless "
                  "you know how to discharge it safely",
                  "the magnetron's ceramic may contain beryllium oxide: never break or grind it"),
         extras={"danger_first": True}),
    Part("fridge_compressor", "a refrigerator or freezer compressor",
         ("(?:fridge|refrigerator|freezer|air ?conditioner|a/?c) compressor", "compressor from (?:a|an|the|my|old) "
          "(?:fridge|refrigerator|freezer)"),
         "pump", "a sealed motor-and-pump that moves refrigerant; out of the fridge it pumps air",
         needs=("the refrigerant recovered by a licensed technician before any line is cut (venting it is illegal in "
                "many places)", "its oil drained and a filter on its intake"),
         good_for=("a small vacuum pump (vacuum bagging, degassing, a vacuum chamber)",
                   "a quiet low-flow air pump, with a tank and a pressure switch"),
         never_for=("water: it's made for gas and oil, and water ruins it",
                    "high-pressure air without a rated tank and a relief valve"),
         dangers=("the pressure in a closed line or tank: a relief valve before any tank",
                  "oil mist from its outlet: a filter, and never breathe it"),
         volts="120 V AC"),
    Part("satellite_dish", "a satellite TV dish",
         ("satellite dish(?:es)?", "dish antenna", "tv dish"),
         "material", "a shallow metal or plastic dish that focuses whatever it catches onto a point",
         good_for=("a solar cooker or kettle heater once lined with mirror film (it focuses enough sun to boil "
                   "water)", "a rain collector or a parabolic microphone"),
         never_for=("leaving mirrored and pointed at the sun unattended: it starts fires and melts plastic",),
         dangers=("a mirrored dish's focus burns skin and blinds instantly: welding-dark glasses, and never look "
                  "into it or put a hand at its focus",)),
    Part("solar_panel", "an old solar panel",
         ("solar panels?", "pv panels?", "photovoltaic panels?", "solar modules?"),
         "panel", "a panel that makes DC in daylight: about 20 V open-circuit for a '12 V' panel, more for house "
         "panels (30 to 50 V)",
         needs=("a charge controller between it and any battery", "its watts and volts read from its label, then "
                "checked with a meter in full sun"),
         good_for=("charging a 12 V battery through a controller", "running a 12 V pump directly by day"),
         never_for=("wiring straight to a battery with no controller: it overcharges it",),
         dangers=("panels make power whenever light hits them: cover one before working on its wires",
                  "several in series reach dangerous DC voltages, which arc and don't let go"),
         volts="18 to 50 V DC", watts=100),
    Part("lithium_cells", "lithium cells from laptop, drill or e-bike batteries",
         ("18650s?", "lithium cells?", "laptop batter(?:y|ies)", "drill batter(?:y|ies)", "power tool batter(?:y|ies)",
          "e-?bike batter(?:y|ies)", "li-?ion batter(?:y|ies)"),
         "drive", "rechargeable lithium-ion cells, 3.6 V each, packed in series and parallel",
         needs=("a battery management board (BMS) for any pack you build", "every cell tested for voltage and "
                "capacity first, and one under 2.5 V thrown out"),
         good_for=("a small power bank or light with a bought BMS and charger", "reusing a whole tool pack on its "
                   "own tool"),
         never_for=("charging without a BMS, or mixing old and new cells",),
         dangers=("a shorted, punctured or overcharged cell burns fiercely and can't be put out with water: build "
                  "and charge on a non-flammable surface, never indoors unattended",
                  "spot-weld or use holders; never solder straight onto a cell"),
         extras={"danger_first": True}),
    Part("golf_cart_batteries", "golf-cart batteries",
         ("golf ?cart batter(?:y|ies)", "6 ?v(?:olt)? batter(?:y|ies)", "forklift batter(?:y|ies)",
          "deep[- ]cycle batter(?:y|ies)"),
         "drive", "6 V deep-cycle lead-acid batteries made to be drained and recharged daily",
         needs=("pairs in series for 12 V, fours for 24 V", "watering with distilled water, and a charge "
                "controller set for flooded lead-acid"),
         good_for=("an off-grid battery bank: far longer-lived than car batteries for daily use",),
         never_for=("being left flat: a lead-acid battery left discharged sulphates and dies",),
         dangers=("acid: goggles and gloves when watering", "hydrogen while charging: a vented box, no sparks",
                  "about 60 lb each: lift with your legs"),
         volts="6 V DC"),
    Part("starter_motor", "a car's starter motor",
         ("starter motors?", "(?:car|truck)(?:'s)? starters?"),
         "drive", "a powerful 12 V motor made to run for seconds, not minutes",
         good_for=("short, heavy jobs on a 12 V battery: a winch, a log splitter's quick pull",),
         never_for=("anything that runs for minutes: it overheats", "a generator: spun, it makes little"),
         dangers=("it draws 100 to 200 A: heavy cable and a fuse, and its gear and shaft snatch fingers",),
         volts="12 V DC", watts=1500),
    Part("pvc_pipe", "PVC pipe (for blades)",
         ("pvc pipe", "pvc", "drain pipe", "sewer pipe"),
         "material", "plastic pipe; cut lengthwise, a 6 to 10 in pipe gives curved blades already shaped like a "
                     "wing",
         needs=("about a third of the pipe's circumference per blade, tapered toward the tip",
                "balance the blades to the gram (a hanging rotor that stops anywhere is balanced)"),
         good_for=("blades for a rotor up to about 5 or 6 ft (6 in pipe for about 4 ft, 8 to 10 in for 5 to 6 ft)",),
         never_for=("big rotors, or years in hard sun and frost: PVC goes brittle and blades shatter",),
         dangers=("a blade thrown from a rotor flies far and fast: never stand in the rotor's plane",),
         extras={"blades": True}),
    Part("small_engine", "a small engine (a mower's or tiller's)",
         ("lawn ?mower engine", "mower engine", "small engine", "tiller engine", "go ?kart engine",
          "(?:3|5|6|6\\.5) ?hp engine", "lawn ?mower"),
         "drive", "a 3 to 6 hp gasoline engine that runs at about 3,000 to 3,600 rpm",
         needs=("a pulley and belt to the pump at the pump's speed", "a guard", "fuel, oil and a muffler"),
         good_for=("a centrifugal pump that moves a lot of water", "a pump where there's no power"),
         dangers=("carbon monoxide: never indoors, in a pit or near a window", "hot muffler and fuel",
                  "a spinning belt and pulley"),
         rpm=(3000, 3600), watts=2500),
)

BY_KEY = {part.key: part for part in PARTS}
# longest names first, so the most particular name wins ("truck water pump" before "water pump" or "pump")
_NAMES = sorted(((name, part) for part in PARTS for name in part.names), key=lambda item: -len(item[0]))


def find(words: str) -> list[Part]:
    """Pure logic. The parts his words name, in the order he names them, each once. Where names overlap, the one
    matching the most of his words wins ("windshield washer pump" is the windshield washer's, not a washer's drain
    pump; "battery" in "car battery" isn't counted again), whatever the length of the name's pattern."""
    said = str(words or "").lower()
    found = [(match.start(), match.end(), part) for name, part in _NAMES
             for match in re.finditer(rf"\b(?:{name})\b", said)]
    found.sort(key=lambda item: (item[0] - item[1], item[0]))  # the longest match first, then the earliest
    taken: list[tuple[int, int]] = []
    hits: list[tuple[int, Part]] = []
    for start, end, part in found:
        if any(start < t_end and end > t_start for t_start, t_end in taken):
            continue
        taken.append((start, end))
        if all(part is not seen for _, seen in hits):
            hits.append((start, part))
    return [part for _, part in sorted(hits, key=lambda item: item[0])]


def _list(items: tuple[str, ...]) -> str:
    """Pure logic. Items joined in a sentence: "a", "a and b", "a, b and c"; with semicolons ("a; b; and c") when an
    item has a comma of its own, so the list still reads."""
    items = tuple(i for i in items if i)
    if len(items) <= 1:
        return "".join(items)
    if any("," in item for item in items):
        return "; ".join(items[:-1]) + "; and " + items[-1]
    return ", ".join(items[:-1]) + " and " + items[-1]


def limits(part: Part) -> str:
    """Pure logic. A part's numbers in one sentence, or "" when it has none: a pump's lift, head and flow; a
    generator's volts for every 1,000 rpm when spun and what it gives up to; any other part's volts and watts."""
    said = []
    if part.kind == "pump":
        if part.submersible:
            said.append("it must sit in the water")
        elif part.suction_ft is not None:
            said.append("it can't pull water up from below it" if part.suction_ft == 0 else
                        f"it pulls water up about {part.suction_ft:g} ft at most"
                        + ("" if part.self_priming else " once primed"))
        if part.head_ft:
            said.append(f"pushes it up to about {part.head_ft:g} ft (where its flow stops)")
        if part.gpm:
            said.append(f"moves about {part.gpm:g} gallons a minute at low lift")
    if part.rpm:
        low, high = part.rpm
        said.append(f"{'wants' if part.kind == 'pump' else 'turns at'} about {low:,}"
                    + (f" to {high:,}" if high != low else "") + " rpm")
    if part.extras.get("volts_per_rpm"):
        said.append(f"spun, makes about {part.extras['volts_per_rpm'] * 1000:g} V for every 1,000 rpm")
    if part.volts:
        said.append(f"makes {part.volts}" if part.kind == "generator" else f"runs on {part.volts}")
    if part.watts and part.kind == "generator":
        said.append(f"gives up to about {part.watts:,.0f} W")
    elif part.watts and part.kind == "drive":
        said.append(f"gives about {part.watts:,.0f} W")
    elif part.watts:
        said.append(f"takes about {part.watts:,.0f} W")
    gallons = part.extras.get("gallons")
    if gallons:
        said.append(f"holds about {gallons} gallons")
    return ("Usual figures: " + "; ".join(said) + ".") if said else ""


def card(part: Part) -> str:
    """Pure logic. One part said whole: what it is, its numbers, what it needs, what it's good and never for, its
    dangers and what to do to it first; a part that can kill (`extras["danger_first"]`: a microwave's transformer,
    lithium cells) says its dangers right after what it is."""
    out = [f"{part.name[0].upper()}{part.name[1:]} is {part.what}."]
    if part.extras.get("danger_first") and part.dangers:
        out.append("Careful first: " + _list(part.dangers) + ".")
    numbers = limits(part)
    if numbers:
        out.append(numbers)
    if part.needs:
        out.append("It needs " + _list(part.needs) + ".")
    if part.good_for:
        out.append("Good for " + _list(part.good_for) + ".")
    if part.never_for:
        out.append("Not for " + _list(part.never_for) + ".")
    if part.dangers and not part.extras.get("danger_first"):
        out.append("Careful: " + _list(part.dangers) + ".")
    if part.prep:
        out.append("First: " + _list(part.prep) + ".")
    return " ".join(out)
