"""
core.salvage_water_path
=========================

Rig water from salvage, a staged build on core/paths.py's method (DEC-0310, docs/SALVAGE_BUILDS_PLAN.md S2; Zac,
2026-12-10, on a truck's water pump for his well: "I would want her to be able to help me rig up devices and pull from
other things"). Five stages, each finished by evidence before the next: measure the water, choose the pump by the
numbers, bench test it, plumb it and guard it, first run. The numbers are core/improvise.py's (`rig_water`: whether a
pump he has can lift from his depth and push to where he uses it, and what works instead), so each lesson tells him
what to ask her.

Its checks are counted (the depth to his water in feet, the gallons a minute timed into a bucket) or said. The safety
lines are written here, never left to the model: never climb into a well and never lean over an open one; a GFCI for
anything mains-powered near water, unplugged before it's touched; a guard over every belt and pulley before the first
turn; an engine only in the open air; drinking water only through clean, food-safe parts, tested by a lab and treated
until it is.

Written from: state extension and health department private-well guidance (measuring the static level after the
pump has rested, a sanitary cap, testing yearly for bacteria and nitrate, shock chlorination), the CDC's confined-space
and carbon monoxide guidance, the EPA's emergency disinfection figures, and the usual pump practice for suction lines
(a foot valve with a screen, a pipe that rises steadily to the pump, every joint sealed). Its XP goes to the Home
Maintenance skill.
"""

from __future__ import annotations

from core.paths import Check, Lesson, Program, Stage, register

SKILL = "home_maintenance"  # her skill tree's Home Maintenance skill (data/skill_definitions.json)

STAGES: tuple[Stage, ...] = (
    Stage(1, "Know your water", "how far down it is, how fast it comes back and whether it's safe", (
        Lesson("water_depth", "How far down the water is", (
            "What a pump fights is the water's resting level, not the well's bottom: measure it after the well has "
            "rested (nothing pumped) for several hours.",
            "Lower a weighted string or a tape until it's wet, from the top, and measure what's wet against what "
            "isn't; or lower a weight until you hear it touch.",
            "Note how deep the well itself is too: it says how much water stands in it.",
            "Tell MIA the depth; ask her \"what pump can lift water from 30 ft?\" with your number."),
            "Every choice after this depends on it: from the surface no pump pulls water up more than about 25 ft.",
            ("Never climb down into a well or a pit: the air at the bottom can lack oxygen or hold gas and kill in "
             "seconds, and the next person in too.",
             "Never lean over an open dug well, and cover it whenever you step away.")),
        Lesson("water_safe", "Whether it's safe to drink", (
            "Have a lab test it for bacteria (coliform and E. coli) and nitrate before anyone drinks it; your county "
            "health department or extension office says where.",
            "Until it's tested: boil it a full minute, or 8 drops of plain unscented 6% bleach a gallon and wait 30 "
            "minutes.",
            "Keep surface water out: a cap on the well, the ground sloping away, no livestock or septic near it."),
            "Water that looks clear can still carry what makes people sick.",
            ("Trusting a well that's sat unused for years without testing it.",)),
    ), (
        Check("depth_measured", "Measure the depth to your water at rest and tell MIA the feet", "counted",
              passes_at=1, unit="ft"),
        Check("water_tested", "Have the water tested (or set it aside for livestock and the garden only) and tell "
              "MIA what you decided", "said"),
    )),
    Stage(2, "Choose the pump by the numbers", "a pump and a drive that can really do this job", (
        Lesson("pump_choice", "What can lift it", (
            "Tell MIA what you have and the job: \"I have a truck water pump and a mower engine; the water is 12 ft "
            "down and the garden is 100 ft away and 15 ft up.\" She works out each pump's lift, push and flow.",
            "Within about 20 ft: a pump at the surface works (a hand pitcher pump, a primed centrifugal pump like a "
            "truck's water pump, a jet pump).",
            "Deeper: the pump or its cylinder goes down in the water (a submersible, a deep-well hand pump, a rope "
            "pump, a well bucket).",
            "On a creek with a fall, a ram pump needs no power at all."),
            "A pump that can't lift from your depth won't, however well it's built; better to know before building.",
            ("Choosing by the pump's biggest number (its gallons a minute) instead of whether it lifts from your "
             "depth.",)),
        Lesson("drive_choice", "What turns it", (
            "A belt-driven pump (a truck's water pump) wants about 1,500 to 3,000 rpm: ask MIA the pulley sizes for "
            "your engine or motor.",
            "A bicycle gives about 100 W: enough for a trickle, not a garden hose's flow.",
            "A 12 V pump runs off a car battery with a fuse at the battery, and a small solar panel can keep it "
            "charged."),
            "The drive decides the flow as much as the pump does.",
            ("Running a mains motor or a battery without its fuse.",)),
    ), (
        Check("pump_chosen", "Ask MIA whether your pump and drive do the job, and tell her what you chose", "said"),
    )),
    Stage(3, "Bench test it", "the pump proven in a bucket before it goes near the well", (
        Lesson("bench_test", "Testing it in a bucket", (
            "Set the pump beside a full bucket or barrel with a short suction pipe; prime it (fill the pump and pipe "
            "with water) unless it self-primes.",
            "Run it into a second bucket of known size and time how long it takes to fill: gallons over minutes is "
            "its flow.",
            "Listen for grinding and watch for a leak at the shaft seal: a drip there means the seal is going.",
            "A truck's water pump needs its backplate made and sealed first: it has no housing of its own."),
            "Ten minutes in a bucket finds what a day at the well would.",
            ("A mains pump tested without a GFCI: test the GFCI's button first.",
             "Belts and pulleys turning with no guard: guard them before the first turn, nothing loose near them.",
             "An engine run inside a shed or a garage: carbon monoxide kills without a smell.")),
    ), (
        Check("bench_flow", "Time the pump filling a bucket and tell MIA its gallons a minute", "counted",
              passes_at=0.5, unit="gallons a minute"),
    )),
    Stage(4, "Plumb it and guard it", "a suction line that holds its prime and a drive nobody can catch", (
        Lesson("suction_line", "A suction line that holds", (
            "A foot valve with a screen at the bottom, a foot or more below the water's lowest level and clear of the "
            "bottom's silt.",
            "Rigid pipe (or stiff suction hose) rising steadily to the pump: no high spots where air collects.",
            "Every joint sealed (thread tape and sealant); one pinhole of air and it won't lift.",
            "A priming tee with a plug at the pump, and a check valve on the outlet."),
            "Almost every surface pump that \"won't pump\" has an air leak on its suction side.",
            ("Using a garden hose for suction: it collapses.",
             "Drinking water through a hose or pipe that isn't rated for it.")),
        Lesson("guard_drive", "Guarding the drive", (
            "A cover over every belt and pulley, solid or mesh too fine for fingers.",
            "The drive bolted down so it can't walk or tip; the engine out in the open air.",
            "A switch or kill cord within reach of where you stand."),
            "A belt takes a sleeve, a glove or hair faster than anyone can let go.",
            ("Reaching in to adjust a belt while it turns.",)),
    ), (
        Check("prime_holds", "Prime it and tell MIA it held its prime for ten minutes standing", "said"),
        Check("guard_on", "Fit the guard and the switch, and tell MIA", "said"),
    )),
    Stage(5, "First run", "water where you need it, and kept safe", (
        Lesson("first_run", "The first run", (
            "Prime it, start it, and watch the first minutes: the flow, any leak, the drive's noise and heat.",
            "Time a bucket at the far end: that's what it really delivers there.",
            "Stop it before the water's level falls to the foot valve: note how long that takes."),
            "What it delivers at the far end is what counts, not what it did on the bench.",
            ("Leaving it running unwatched the first day.",)),
        Lesson("keep_safe", "Keeping the water safe", (
            "Cap the well again, with the pipe through a sealed opening.",
            "Test the water yearly (bacteria and nitrate), and after a flood or any change.",
            "Treat drinking water until the test says it's safe."),
            "A rig that brings dirty water in is worse than none.",
            ("Leaving the well open around the pipe.",)),
    ), (
        Check("delivered_flow", "Time a bucket where you use the water and tell MIA its gallons a minute", "counted",
              passes_at=0.5, unit="gallons a minute"),
        Check("well_capped", "Cap the well around the pipe and tell MIA", "said"),
    )),
)

PROGRAM = register(Program(
    "salvage_water", "Rig water from salvage", SKILL, "💧", "From measuring the water, through choosing a pump by the "
    "numbers and testing it in a bucket, to a plumbed, guarded rig delivering water where you need it: a salvaged "
    "pump made to work, safely.",
    ("rig a pump", "rig up a pump", "salvage pump", "salvaged pump", "pump from salvage", "truck water pump",
     "junkyard pump", "rig water", "rig up a well pump", "rig water from salvage"), STAGES, plan=(30, 2)))
