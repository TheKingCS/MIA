"""
core.offgrid_path
===================

Off-grid water and power, a learning program on core/paths.py's method (docs/future/FULL_VISION_ROADMAP.md, the
self-reliance layer's "water and power's own course"; Zac's goal, 2026-12-01: "self sufficiency and off grid
living"). Four stages: know what you use, catch and store water, make and store power, keep it running. Each lesson
leans on what MIA already works out in code, so the course teaches with his own numbers: the water budget
(core/water_budget.py), roof catchment (core/rain_catchment.py), the power picture and solar sizing
(core/power_picture.py, core/solar_size.py) and the generator's days (core/power_ready.py).

Its checks are said, or passed from his records: storing water is passed once he's logged his tanks' levels
(`water_levels`, the data logger's `water:` series, core/paths.SOURCES). Safety lines are written here, never left
to the model: a generator outdoors and away from the house with a CO alarm inside, never back-fed into the house
without a transfer switch, a fuse at the battery, and a licensed electrician for anything tied to the grid.

Written from: the US Department of Energy's off-grid and solar guidance (sizing from daily watt-hours and peak sun
hours, a system loss allowance); the CDC's and the Consumer Product Safety Commission's generator safety guidance
(outdoors, at least 20 feet from the house, CO alarms); state extension rainwater harvesting guides (0.623 gallons
per square foot per inch, the first flush, screened and opaque storage); the EPA's emergency water disinfection
guidance (the dose is MIA's own calculation, core/eng_calcs). Its XP goes to the Home Maintenance skill.
"""

from __future__ import annotations

from core.paths import Check, Lesson, Program, Stage, register

SKILL = "home_maintenance"  # her skill tree's Home Maintenance skill (data/skill_definitions.json)

STAGES: tuple[Stage, ...] = (
    Stage(1, "Know what you use", "what the place drinks and what has to keep running", (
        Lesson("water_use", "What the place drinks", (
            "Count it before you build for it: people (a US household uses about 80 gallons a person a day; a "
            "careful off-grid one far less), the garden (about an inch a week over the beds' square feet), the "
            "flock (about a pint a hen a day), fruit trees in season.",
            "Ask MIA \"how much water do we use?\": she adds it up from your plans, trees and flock.",
            "The biggest saving is usually the house: low-flow fixtures and catching the garden's water first."),
            "A water system sized to a guess either runs dry in August or costs twice what it needed to.",
            ("Sizing storage for the wet months and running out in the dry ones.",)),
        Lesson("power_loads", "What has to keep running", (
            "List the essentials, each with its watts and hours a day: the well pump, the fridge and freezer, the "
            "aquaponics pumps, some lights. Watts times hours is watt-hours a day.",
            "Tell MIA yours (\"the well pump draws 1000 watts for an hour a day\"); her power picture adds them up.",
            "A motor's starting surge is two to three times its running watts: the inverter has to carry that."),
            "Every later choice, panels, battery, generator, is sized from this one number.",
            ("Sizing from the nameplate's maximum instead of what it really runs at.",)),
    ), (
        Check("loads_said", "Tell MIA your essential loads and their hours, and ask her what they add up to a day",
              "said"),
        Check("water_use_said", "Ask MIA what the place uses in water a day and a month, and tell her what surprised "
              "you", "said"),
    )),
    Stage(2, "Catch and store water", "a roof, gutters, a first flush and tanks you can count on", (
        Lesson("catchment", "Water off a roof", (
            "An inch of rain on a square foot of roof is 0.623 gallons; plan on keeping about 80% after gutters and "
            "splash. A 400 square foot roof gives about 200 gallons an inch.",
            "Measure the roof's footprint (the ground it covers), not its sloped surface.",
            "Ask MIA \"how much rain could I catch off a 400 square foot roof?\": with your rain gauge's readings she "
            "says what it would really have caught."),
            "It's the one water source that's free and needs no pump to fill.",
            ("Undersized gutters overflowing in the storms that bring most of the water.",)),
        Lesson("storage", "Storing it safely", (
            "A first-flush diverter dumps the first gallons off the roof (the dust and droppings) before the tank "
            "fills.",
            "Opaque tanks keep algae out; screen every inlet and the overflow against mosquitoes; set tanks on a level, "
            "solid pad (water weighs about 8.3 lb a gallon).",
            "Roof water is for the garden and the animals as it is; to drink it, filter it and disinfect it, and ask "
            "MIA for the bleach dose for your tank's size and bleach's strength.",
            "Log each tank's level now and then (\"the cistern is at 800 gallons\") so MIA can count your days."),
            "Stored water you can't trust or can't count isn't security.",
            ("Drinking untreated roof water.", "A clear tank turning green in the sun.")),
    ), (
        Check("catchment_sized", "Size your roof catchment with MIA against your water use, and tell her the plan",
              "said"),
        Check("tank_levels", "Log your tanks' levels at least four times", "recorded", passes_at=4, unit="readings",
              source="water_levels"),
    )),
    Stage(3, "Make and store power", "panels, a battery and an inverter sized to the essentials", (
        Lesson("solar_size", "Sizing solar", (
            "Panel watts = watt-hours a day / peak sun hours / about 0.75 (wiring, heat, dust and the inverter take "
            "the rest). Peak sun hours run about 3 to 6 across the US, least in winter.",
            "Size for the month you need it most, usually December, or plan the generator for those weeks.",
            "Ask MIA \"how much solar do I need?\": she works it from your loads."),
            "Panels sized to a summer day leave you short every winter.",
            ("Sizing to the yearly average and running dark in December.",)),
        Lesson("battery", "The battery and its wiring", (
            "Usable capacity is what matters: lithium iron phosphate gives most of its rated kWh; lead-acid lasts "
            "longest used to about half.",
            "Hours of backup = usable watt-hours / the essentials' watts; tell MIA your battery's usable kWh and she "
            "says it.",
            "A fuse or breaker right at the battery's positive terminal, sized to the cable; DC-rated breakers for DC.",
            "Anything tied to the house's wiring or the grid is a licensed electrician's job, and the inspector's."),
            "A battery bank holds enough current to start a fire through an unfused short.",
            ("No fuse at the battery.", "Running lead-acid flat and shortening its life.")),
    ), (
        Check("solar_sized", "Work out with MIA the panels and battery your essentials need, and tell her the plan",
              "said"),
    )),
    Stage(4, "Keep it running", "the generator, its fuel, and safety", (
        Lesson("generator", "The generator, safely", (
            "Only outdoors, at least 20 feet from the house, its exhaust pointed away from doors and windows; never in "
            "a garage, even with the door open.",
            "A battery-backed CO alarm on every sleeping floor.",
            "Never plug it into a house outlet: feeding the house takes a transfer switch, installed by an "
            "electrician, or it can kill a lineman down the road.",
            "Change its oil as its manual says (often every 50 to 100 hours of running), and stabilize stored "
            "gasoline."),
            "Carbon monoxide has no smell; most generator deaths are from running one too close to the house.",
            ("Running it in the garage.", "Back-feeding through a dryer outlet.")),
        Lesson("fuel_days", "Counting the days", (
            "Days of fuel = gallons / (its burn rate an hour x hours a day); tell MIA its burn rate and she counts it "
            "from the fuel in your records.",
            "Rotate stored gasoline every 6 to 12 months even with stabilizer; propane keeps.",
            "Ask MIA \"how's the homestead holding up?\": water, food, feed and fuel days, the lowest first."),
            "Knowing the lowest number is what tells you what to fix first.",
            ("Finding the fuel gone stale the day the power fails.",)),
    ), (
        Check("co_alarm", "Put a battery-backed CO alarm on each sleeping floor and tell MIA", "said"),
        Check("generator_plan", "Tell MIA your generator's burn rate and where it runs, at least 20 feet out", "said"),
    )),
)

PROGRAM = register(Program(
    "offgrid", "Off-grid water and power", SKILL, "⚡", "From knowing what the place uses, through catching and "
    "storing water and making and storing power, to keeping it running safely: the systems that keep a homestead "
    "going on its own.",
    ("off grid", "off-grid", "solar power", "rainwater", "rain catchment", "water and power", "battery bank",
     "off grid living"), STAGES, plan=(20, 3)))
