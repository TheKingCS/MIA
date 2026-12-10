"""
core.salvage_ram_path
=======================

Build a ram pump, a staged build on core/paths.py's method (DEC-0310, docs/SALVAGE_BUILDS_PLAN.md: staged
walkthroughs for the smaller builds): a pump made from plumbing-store fittings that lifts some of a creek's water far
higher than it falls, with no power at all, day and night. Four stages, each finished by evidence before the next:
measure the fall, the flow and the lift and ask about the water, lay the drive pipe, build and tune the ram, then
run it to the tank. The numbers are core/water_sums.py's (`ram_pump`: delivered = supply × fall ÷ lift × about 60%,
so 10 gallons a minute falling 5 ft to the pump sends about 1 gallon a minute up 30 ft, about 1,440 gallons a day),
so each lesson tells him what to ask her.

Its checks are counted (the fall to the pump in feet, the gallons a minute it sends up) or said. The safety lines
are written here, never left to the model: the water isn't only his (the state's water-rights office, a screen so
fish stay out, the water put back); working in a creek never alone, never in fast or high water; the waste valve's
water and the drive pipe's hammer (pipe and fittings rated for the pressure, every joint clamped, hands clear of the
waste valve); the delivery pipe drained or buried below frost; and creek water disinfected before anyone drinks it.

Written from: the usual homebuilt ram pump practice (the "Clemson" or plumbing-fitting ram of US extension
services: a straight, rigid drive pipe about five to twelve times as long as its fall, a swing check as the waste
valve, a pressure tank of capped pipe with an air snifter), and the usual creek and drinking-water safety guidance.
Its XP goes to the Home Maintenance skill.
"""

from __future__ import annotations

from core.paths import Check, Lesson, Program, Stage, register

SKILL = "home_maintenance"  # her skill tree's Home Maintenance skill (data/skill_definitions.json)

STAGES: tuple[Stage, ...] = (
    Stage(1, "Measure the creek and ask about the water", "the fall to the pump, the flow and the lift", (
        Lesson("ram_measure", "Fall, flow and lift", (
            "The fall is from the water's surface at the intake down to the ram: a few feet is enough, and more "
            "is better.",
            "The flow is what the drive pipe can be fed (time a bucket filling where the creek narrows); the lift is "
            "from the ram up to where the water should go.",
            "Ask MIA: \"could I use a ram pump on my creek, it falls 5 ft and runs 10 gallons a minute, the tank is "
            "30 ft up\". About 10 gallons a minute falling 5 ft sends about 1 gallon a minute up 30 ft, about 1,440 "
            "gallons a day, with no power."),
            "A ram pump trades a lot of water falling a little for a little water lifted a lot.",
            ("Measuring the fall from the creek's top to the tank instead of to the ram.",)),
        Lesson("ram_rights", "Whose water it is", (
            "The water isn't only yours: your state's water-rights office (and often a permit), a screen on the "
            "intake so fish stay out, and the waste water put back in the creek below.",
            "Working in a creek: never alone, never in fast or high water, and out before a storm."),
            "Asking first costs a phone call.",
            ("Damming the whole creek.",)),
    ), (
        Check("ram_fall", "Measure the fall from the intake's water down to the ram and tell MIA the feet", "counted",
              passes_at=1, unit="ft"),
        Check("ram_rights_asked", "Ask the water-rights office whether you may take the water, and tell MIA", "said"),
    )),
    Stage(2, "Lay the drive pipe", "a straight, rigid pipe from the intake down to the ram", (
        Lesson("drive_pipe", "The drive pipe", (
            "Rigid pipe (galvanized or schedule 40 PVC), as straight as you can, about five to twelve times as long "
            "as its fall.",
            "A screened intake under the water, so no air gets in: air in the drive pipe stops the ram.",
            "Rated for the pressure: each time the waste valve slams, the water hammers back up the pipe."),
            "The drive pipe's moving water is the ram's whole engine; flexible pipe soaks up the push it needs.",
            ("Using hose or flexible pipe for the drive pipe.",)),
    ), (
        Check("drive_laid", "Lay the drive pipe straight and rigid from a screened intake, and tell MIA", "said"),
    )),
    Stage(3, "Build and tune the ram", "the waste valve beating steadily", (
        Lesson("ram_build", "The ram from fittings", (
            "A tee where the drive pipe ends; on one side a swing check valve upside down as the waste valve, on the "
            "other a spring check into a capped length of wider pipe as the pressure tank, with the delivery pipe out "
            "of its side.",
            "A small hole (a snifter) just below the pressure tank's check lets in a little air each beat, so its air "
            "cushion never runs out.",
            "Every joint clamped or threaded tight; hands clear of the waste valve while it beats."),
            "The waste valve slamming is what lifts the water: it's meant to splash.",
            ("A pressure tank with no air: it waterlogs and the pump hammers itself apart.",)),
        Lesson("ram_tune", "Tuning it", (
            "Push the waste valve open by hand a few times until it starts beating on its own.",
            "A longer stroke on the waste valve beats slower and lifts more; a shorter one faster and lifts less: "
            "adjust until the delivery is steady.",
            "It runs day and night once tuned; check the intake screen for leaves."),
            "A ram that stops usually has air in the drive pipe or a blocked intake.",
            ("Tuning it while standing in fast water.",)),
    ), (
        Check("ram_beating", "Get the waste valve beating steadily on its own, and tell MIA", "said"),
    )),
    Stage(4, "Run it to the tank", "water lifted to where you need it", (
        Lesson("ram_delivery", "The delivery and the first run", (
            "Run the delivery pipe up to the tank; it can be smaller and flexible, and drained or buried below frost "
            "so it doesn't split.",
            "Time how long it takes to fill a gallon at the top and tell MIA the gallons a minute.",
            "Creek water is for garden and animals as it comes; before anyone drinks it, filter it and boil it a "
            "full minute, or bleach it (8 drops of plain 6% bleach a gallon, 30 minutes)."),
            "What reaches the tank, all day and all night, is the measure that counts.",
            ("Drinking creek water straight from the tank.",)),
    ), (
        Check("ram_delivered", "Time a gallon at the tank and tell MIA the gallons a minute", "counted",
              passes_at=0.1, unit="gallons a minute"),
    )),
)

PROGRAM = register(Program(
    "salvage_ram", "Build a ram pump", SKILL, "💦", "From the creek's fall, flow and lift measured and the water's "
    "rights asked, through a straight drive pipe and a ram from plumbing fittings tuned to beat on its own, to water "
    "lifted to your tank with no power at all.",
    ("ram pump", "hydraulic ram", "hydram", "build a ram pump", "make a ram pump", "water ram",
     "pump water uphill without power"), STAGES, plan=(14, 2)))
