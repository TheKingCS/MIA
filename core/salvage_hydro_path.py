"""
core.salvage_hydro_path
=========================

Build a creek generator from salvage, a staged build on core/paths.py's method (DEC-0310,
docs/SALVAGE_BUILDS_PLAN.md: staged walkthroughs for the smaller builds, and the creek's power, S6). Four stages,
each finished by evidence before the next: measure the creek's fall and flow and check the water's rights, screen
the intake and lay the pipe, build the wheel with its generator and dump load, then run it and read the amps. The
numbers are core/hydro_power.py's (`rig_hydro`: 0.1886 W for each gallon a minute falling each foot, about half of
that kept by a homemade cup wheel, only half the creek taken, the pipe that loses no more than a tenth of the fall),
so each lesson tells him what to ask her.

Its checks are counted (the fall in feet, the flow in gallons a minute, the amps into the battery) or said. The
safety lines are written here, never left to the model: the water isn't only his (the state's water-rights office,
often a permit, a screen so fish stay out, the water put back below); working in a creek never alone, never in fast
or high water; a pipe's pressure at the bottom (pressure-rated pipe, bends anchored, nobody in front of the jet); a
dump load so it never runs with nothing connected; and wire near water fused, grounded and kept from mains without a
GFCI.

Written from: the usual micro-hydro practice (Energypedia's and the US Department of Energy's micro-hydropower
guides: measuring head with a hose and a pressure gauge at 2.31 ft a psi, flow with a bucket and a watch, a
diversion load controller), and the usual creek safety guidance. Its XP goes to the Home Maintenance skill.
"""

from __future__ import annotations

from core.paths import Check, Lesson, Program, Stage, register

SKILL = "home_maintenance"  # her skill tree's Home Maintenance skill (data/skill_definitions.json)

STAGES: tuple[Stage, ...] = (
    Stage(1, "Measure the creek and ask about the water", "the fall, the flow, and whether you may take it", (
        Lesson("measure_fall", "How far it falls", (
            "Run a hose from a pool upstream down to where the wheel would go, fill it, and put a pressure gauge on "
            "the bottom end: every psi is 2.31 ft of fall.",
            "Or work down the bank with a level and a measured stick, adding up each step.",
            "Tell MIA: \"the creek drops 20 ft across the property\". She keeps it."),
            "Power is fall times flow: a few extra feet of fall can matter more than a bigger creek.",
            ("Guessing the fall by eye: creeks look steeper than they are.",)),
        Lesson("measure_flow", "How much flows", (
            "Where it narrows (or behind a board across it), time how long it takes to fill a bucket of known size, "
            "and work out the gallons a minute.",
            "Measure in the driest month you can: that's what it gives all year. Only about half of it is ever taken.",
            "Tell MIA: \"the creek runs about 20 gallons a minute\"."),
            "A creek in spring can be ten times the creek in late summer.",
            ("Measuring once after a rain.",)),
        Lesson("water_rights", "Whose water it is", (
            "Diverting a creek needs your state's water-rights office, and often a permit, even on your own land.",
            "A screen on the intake so fish stay out, and the water put back in the creek below."),
            "Asking first costs a phone call; building first can cost the whole build.",
            ("Damming the creek across its whole width.",)),
    ), (
        Check("creek_fall", "Measure the creek's fall and tell MIA the feet", "counted", passes_at=1, unit="ft"),
        Check("creek_flow", "Measure the creek's flow in its driest month and tell MIA the gallons a minute",
              "counted", passes_at=1, unit="gallons a minute"),
        Check("rights_asked", "Ask the water-rights office whether you may divert it, and tell MIA", "said"),
    )),
    Stage(2, "Screen the intake and lay the pipe", "water taken gently and carried down without bursting", (
        Lesson("intake", "The intake", (
            "A screened intake in a pool, taking no more than half the flow, with the rest left in the creek.",
            "Working in a creek: never alone, never in fast or high water, and out before a storm; cold water takes "
            "your strength in minutes."),
            "A good intake keeps leaves, sand and fish out of the pipe.",
            ("Working in the creek alone after rain.",)),
        Lesson("penstock", "The pipe down", (
            "Ask MIA which pipe: she picks the smallest that loses no more than a tenth of the fall to friction.",
            "Pressure-rated pipe for the pressure at the bottom (about 1 psi for every 2.31 ft of fall), every bend "
            "anchored, and nobody in front of the jet or an open valve.",
            "A valve at the bottom, closed slowly: slamming one shut can burst the pipe."),
            "The pipe carries all the power the wheel will ever make.",
            ("Using thin drain pipe for a long fall.",)),
    ), (
        Check("intake_piped", "Screen the intake and lay the pipe with its bends anchored, and tell MIA", "said"),
    )),
    Stage(3, "The wheel, the generator and the dump load", "power made, and somewhere for it to go", (
        Lesson("wheel_build", "The wheel", (
            "Over about 10 ft of fall, a nozzle on a cup wheel (cut pipe or spoons on a disc); with little fall and "
            "more water, a centrifugal pump run backwards or an old-style water wheel.",
            "Ask MIA: \"could I build a water wheel generator out of a washing machine motor\": she works out the "
            "wheel's speed and whether that generator charges at it."),
            "The wheel has to turn the generator at the speed it charges, or it makes nothing.",
            ("Choosing the wheel before measuring the fall.",)),
        Lesson("hydro_dump", "The dump load and the wiring", (
            "Never let it run with nothing connected: a dump load (a heater element through a charge controller) "
            "takes the power when the battery is full, or the wheel runs away and the voltage climbs high.",
            "Everything fused at the battery, the generator's housing grounded, and nothing mains-powered near the "
            "water without a GFCI."),
            "A creek runs day and night, so the battery fills: the dump load is what keeps it safe.",
            ("Disconnecting the battery while the water still runs.",)),
    ), (
        Check("dump_wired", "Fit the dump load, the fuse and the ground, and tell MIA", "said"),
    )),
    Stage(4, "Run it", "the first amps from the creek", (
        Lesson("hydro_run", "The first run", (
            "Open the valve slowly and watch the wheel come up to speed with the battery connected.",
            "Read the amps going into the battery: tell MIA, and she works out what it gives a day.",
            "Ten gallons a minute falling 20 ft on a cup wheel makes about 19 W, about 0.45 kWh a day: small, but "
            "it never stops, night or calm."),
            "A small, steady trickle adds up to more than it looks.",
            ("Leaving it unchecked after the first storm.",)),
    ), (
        Check("hydro_amps", "Read the amps going into the battery on its first run and tell MIA", "counted",
              passes_at=0.1, unit="amps"),
    )),
)

PROGRAM = register(Program(
    "salvage_hydro", "Build a creek generator", SKILL, "🌊", "From the creek's fall and flow measured and the water's "
    "rights asked, through a screened intake and a pressure-rated pipe, a wheel with a dump load, to the first amps: "
    "power from a creek, built safely.",
    ("creek generator", "water wheel generator", "build a water wheel", "micro hydro", "micro-hydro", "microhydro",
     "hydro generator", "power from my creek", "power from a creek", "pelton wheel"), STAGES, plan=(30, 2)))
