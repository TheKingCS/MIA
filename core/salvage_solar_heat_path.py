"""
core.salvage_solar_heat_path
==============================

Build a solar water heater from salvage, a staged build on core/paths.py's method (DEC-0310,
docs/SALVAGE_BUILDS_PLAN.md: staged walkthroughs for the smaller builds). Four stages, each finished by evidence
before the next: plan the spot and the load, strip and blacken an old water heater's tank, box and glaze it facing
the sun, then plumb it safely and measure the rise. The heat is core/solar_heat.py's (`rig_hot_water`: a 40-gallon
tank behind about 16 sq ft of glass rises about 40°F on a clear summer day and about 20°F in winter), so each lesson
tells him what to ask her.

Its checks are counted (the °F the water rose in a day) or said. The safety lines are written here, never left to
the model: a temperature-and-pressure relief valve on any tank under pressure, piped down, and never a sealed tank in
the sun; a mixing valve because sun-heated water passes 140°F and burns above 120°F; the weight (about 8.3 lb a
gallon) on the ground or a stand built for it, never a roof that wasn't framed for it; drained before a hard frost;
only tempered glass facing the weather; and no old tank's insulation or paint sanded without a mask.

Written from: the usual batch (breadbox) heater practice (the US Department of Energy's guide to batch and passive
solar water heaters, Build It Solar's homebuilt designs), US plumbing codes' rules on relief valves and tempering
valves, and the usual scald guidance (water heaters set at 120°F). Its XP goes to the Home Maintenance skill.
"""

from __future__ import annotations

from core.paths import Check, Lesson, Program, Stage, register

SKILL = "home_maintenance"  # her skill tree's Home Maintenance skill (data/skill_definitions.json)

STAGES: tuple[Stage, ...] = (
    Stage(1, "Plan the spot and the load", "where the sun is, and what can hold the weight", (
        Lesson("sun_spot", "Where the sun is", (
            "Facing south (north below the equator), clear of shade from about 9 in the morning to 3 in the "
            "afternoon, tilted about as steep as your latitude.",
            "Close to where the hot water is used, so it doesn't cool in a long pipe.",
            "Ask MIA: \"could I build a solar water heater out of an old water heater tank\" for the warmth you'd get."),
            "Shade for even part of the day cuts what it gives more than anything else.",
            ("Building it first and looking for sun after.",)),
        Lesson("heater_weight", "The weight", (
            "Water weighs about 8.3 lb a gallon: a 40-gallon tank full is over 330 lb before the tank and the box.",
            "It goes on the ground or a stand built for the load, never on a roof that wasn't framed for it."),
            "A full tank is as heavy as two people standing in one spot.",
            ("Putting it on a shed roof because the sun is good there.",)),
    ), (
        Check("heater_spot", "Find a spot in full sun from 9 to 3 that can hold the weight, and tell MIA", "said"),
    )),
    Stage(2, "Strip and blacken the tank", "a bare tank, painted black, that holds water", (
        Lesson("stripping", "Stripping the old heater", (
            "Drain it, take off the outer jacket and pull out the insulation: wear gloves, long sleeves and a dust "
            "mask, as old foam and fiberglass irritate and some old heaters have older insulation in them.",
            "Keep the fittings; plug the burner or element openings.",
            "Fill it and leave it a day: any leak shows before you build round it."),
            "An old tank is often thrown out for a burned-out element or burner, not a leak: test it to know.",
            ("Sanding old paint without a mask.",)),
        Lesson("blackening", "Painting it black", (
            "Flat black high-temperature paint (barbecue or stove paint) on the clean, bare tank.",
            "Flat, not gloss: gloss reflects some of the sun away."),
            "Black takes in the sun's heat; everything else about the box keeps it in.",
            ("Painting over rust and grease: it peels within a summer.",)),
    ), (
        Check("tank_holds", "Strip the tank, paint it flat black, fill it and find no leak after a day, and tell MIA",
              "said"),
    )),
    Stage(3, "Box and glaze it", "an insulated box with tempered glass facing the sun", (
        Lesson("heater_box", "The box", (
            "A plywood box insulated on every side but the glass, lined with foil or painted white inside, big enough "
            "to leave a few inches round the tank.",
            "Reflectors (foil-faced board) at the sides throw more sun on the tank."),
            "The box is what keeps the heat the tank catches.",
            ("Leaving gaps where the wind can blow through.",)),
        Lesson("glazing", "The glass", (
            "Only tempered glass faces the weather: a sliding door's or a storm door's, marked in a corner.",
            "Plain window glass breaks into knife-edged shards; clear polycarbonate works too.",
            "Seal it all round with weatherstrip so rain stays out."),
            "Glass lets the sun in and keeps the heat from leaving.",
            ("Using an old window because it was free.",)),
    ), (
        Check("glazed", "Box the tank with tempered glass facing the sun, and tell MIA", "said"),
    )),
    Stage(4, "Plumb it safely and measure", "hot water that can't burst, scald or freeze", (
        Lesson("heater_plumbing", "Plumbing it safely", (
            "A tank on the house's water pressure keeps a temperature-and-pressure relief valve, piped down to where "
            "its water can't hurt anyone; never seal a tank and let the sun heat it: it can burst like a bomb.",
            "Sun-heated water can pass 140°F on a summer afternoon, and above 120°F it burns skin in seconds: a "
            "mixing (tempering) valve after it.",
            "Feed it ahead of your regular heater, so on a cloudy day the regular one takes over.",
            "A drain valve at the bottom: drain it before a hard frost, or water freezes and splits it."),
            "Each of these stops one way a hot tank hurts someone.",
            ("Leaving out the relief valve because the tank 'never gets that hot'.",)),
        Lesson("heater_rise", "Measuring what it gives", (
            "Fill it with cold water in the morning and note the temperature; read it again mid-afternoon.",
            "A 40-gallon tank behind about 16 sq ft of glass rises about 40°F on a clear summer day and about 20°F "
            "in winter; tell MIA what yours did.",
            "Use the hot water in the afternoon and evening: a batch heater loses much of its heat overnight."),
            "The rise tells you whether the spot, the box and the glass are working.",
            ("Testing the water with your hand straight from the tank.",)),
    ), (
        Check("relief_valve", "Fit the relief valve, mixing valve and drain, and tell MIA", "said"),
        Check("water_rise", "Measure how many °F the water rose in a day and tell MIA", "counted", passes_at=5,
              unit="°F"),
    )),
)

PROGRAM = register(Program(
    "salvage_solar_heat", "Build a solar water heater", SKILL, "🌞", "From a sunny spot that can hold the weight, "
    "through an old heater's tank stripped and blackened and a tempered-glass box, to a relief valve, a mixing valve "
    "and the day's rise measured: hot water from the sun, built safely.",
    ("solar water heater", "batch heater", "batch water heater", "breadbox heater", "solar shower",
     "build a solar water heater", "make a solar water heater", "heat water with the sun"), STAGES, plan=(14, 2)))
