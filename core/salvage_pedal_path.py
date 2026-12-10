"""
core.salvage_pedal_path
=========================

Build a pedal generator from salvage, a staged build on core/paths.py's method (DEC-0310,
docs/SALVAGE_BUILDS_PLAN.md: staged walkthroughs for the smaller builds). Four stages, each finished by evidence
before the next: choose the generator and test it, mount the bike and the roller, wire the diode, fuse and meter,
then pedal an hour into the battery. The numbers are core/pedal_power.py's (`rig_pedal`: about 75 W from an ordinary
adult, about 45 Wh reaching the battery in an hour, the roller worked out from the generator's speed), so each
lesson tells him what to ask her.

Its checks are counted (the generator's volts for each 1,000 rpm, the amps into the battery while pedalling) or
said. The safety lines are written here, never left to the model: a guard over the roller, chain and belt, with no
loose laces, trousers or hair; a blocking diode so the battery can't spin the generator; a fuse within a foot of the
battery's post and no sparks near it charging; never past full; and a treadmill motor's high voltage spun unloaded.

Written from: the usual pedal-generator practice (homebuilt bike-generator stands with a roller on the back tyre,
the human-power figures of about 75 W kept up for an hour), and battery safety guidance (hydrogen while charging, a
fuse at the post, stopping at full). Its XP goes to the Home Maintenance skill.
"""

from __future__ import annotations

from core.paths import Check, Lesson, Program, Stage, register

SKILL = "home_maintenance"  # her skill tree's Home Maintenance skill (data/skill_definitions.json)

STAGES: tuple[Stage, ...] = (
    Stage(1, "Choose and test the generator", "a generator that charges at a pace you can keep up", (
        Lesson("pedal_generator", "What makes the power", (
            "A permanent-magnet treadmill motor is the usual best; a direct-drive washer motor works; a bike dynamo "
            "only charges a phone; a car alternator needs too much speed and current for legs.",
            "Spin it with a drill at a speed you know, put a meter on it, and read the volts: tell MIA the volts for "
            "each 1,000 rpm, and she works out the roller it needs.",
            "Ask MIA: \"could I make a bike generator with a treadmill motor\"."),
            "The generator's speed has to match an easy pace, or it never charges or wears you out.",
            ("Touching a treadmill motor's wires while it spins: unloaded it can make 60 V or more.",)),
    ), (
        Check("pedal_volts", "Spin the generator at a speed you know and tell MIA the volts for each 1,000 rpm",
              "counted", passes_at=0.5, unit="volts at 1,000 rpm"),
    )),
    Stage(2, "Mount the bike and the roller", "the back wheel turning the generator, guarded", (
        Lesson("bike_stand", "The stand", (
            "A trainer stand, or a frame of wood or steel that lifts the back wheel off the ground and holds the bike "
            "steady.",
            "The generator on a hinged mount so its weight, or a spring, presses the roller on the tyre."),
            "A wobbly stand throws the roller off the tyre and you off the bike.",
            ("A stand that lets the bike tip when you stand on the pedals.",)),
        Lesson("roller_drive", "The roller and the guard", (
            "The roller (or a pulley belted from the rim) sized as MIA says from your generator's speed.",
            "A guard over the roller, the chain and any belt, with no loose laces, trousers or hair near them.",
            "Turn it by hand first and watch nothing rubs."),
            "Rollers and chains catch cloth and fingers faster than you can stop.",
            ("Riding it before the guard is on.",)),
    ), (
        Check("pedal_guarded", "Mount the generator with its roller and a guard over the drive, and tell MIA",
              "said"),
    )),
    Stage(3, "Wire it safely", "a diode, a fuse and a meter between the generator and the battery", (
        Lesson("pedal_wiring", "The diode, fuse and meter", (
            "A blocking diode (or a charge controller) between the generator and the battery, or the battery runs "
            "the generator as a motor and spins the wheel.",
            "A fuse within a foot of the battery's positive post; make the last connection at the fuse with it out, "
            "not at the post.",
            "A meter (or a cheap volt and amp meter) on the battery, so you can see the charge and stop at full: a "
            "12 V lead-acid battery stops at about 14.4 V, or it boils and gives off hydrogen."),
            "Each of these stops one way the battery hurts you or the build.",
            ("Charging a battery in a closed room with sparks near it.",)),
    ), (
        Check("pedal_wired", "Wire the diode, the fuse at the battery and a meter, and tell MIA", "said"),
    )),
    Stage(4, "Pedal an hour", "the battery charging from your legs", (
        Lesson("pedal_hour", "The first hour", (
            "Pedal at a pace you could keep up for an hour, and read the amps going into the battery.",
            "About 75 W from an ordinary adult puts about 45 Wh into the battery in an hour: about three phone "
            "charges, or a laptop.",
            "It will never run a fridge (1,000 to 2,000 Wh a day): use it for lights, phones and radios."),
            "Knowing what an hour gives tells you what it's worth pedalling for.",
            ("Pedalling past the battery's full volts.",)),
    ), (
        Check("pedal_amps", "Read the amps going into the battery while you pedal and tell MIA", "counted",
              passes_at=0.5, unit="amps"),
    )),
)

PROGRAM = register(Program(
    "salvage_pedal", "Build a pedal generator", SKILL, "🚲", "From a generator tested by the numbers, through a "
    "guarded roller on a steady stand and a diode, fuse and meter, to an hour's charge from your legs: a bike "
    "generator from salvage, built safely.",
    ("pedal generator", "bike generator", "bicycle generator", "pedal power", "pedal powered generator",
     "exercise bike generator", "build a bike generator", "make a pedal generator"), STAGES, plan=(7, 2)))
