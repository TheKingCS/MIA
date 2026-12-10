"""
core.salvage_wind_path
========================

Build a windmill from salvage, a staged build on core/paths.py's method (DEC-0310, docs/SALVAGE_BUILDS_PLAN.md S3;
Zac, 2026-12-10, after "The Boy Who Harnessed the Wind": a windmill from junkyard parts, built "right And safely").
Five stages, each finished by evidence before the next: know the wind and the spot, choose the generator and gear it,
make and balance the blades, wire the brake, dump load and fuse, then raise the tower and charge. The numbers are
core/improvise.py's (`rig_wind`: what the rotor catches at his wind, each generator's cut-in and step-up, the wire),
so each lesson tells him what to ask her.

Its checks are counted (his average wind in mph, the volts his generator makes spun at a known speed, the amps the
first charge puts into the battery) or said. The safety lines are written here, never left to the model: a tilt-up
tower raised from the ground and never climbed while the rotor can turn; nobody within one and a half times its
height while it goes up or down; a brake switch and a dump load before the rotor is ever raised (an unloaded rotor
runs away and throws blades); blades balanced and checked for cracks, nobody standing in their plane; a fuse within a
foot of the battery's post and no sparks near a charging battery; a tail that furls it out of strong wind or the
tower lowered before a storm.

Written from: the usual small-wind practice (Hugh Piggott's homebuilt turbine manuals, the US Department of Energy's
small wind guide: a tower 30 ft above anything within 300 ft, a year of wind measured or the area's wind map, a brake
and a diversion load controller), and battery safety guidance (hydrogen while charging, a fuse at the post). Its XP
goes to the Home Maintenance skill.
"""

from __future__ import annotations

from core.paths import Check, Lesson, Program, Stage, register

SKILL = "home_maintenance"  # her skill tree's Home Maintenance skill (data/skill_definitions.json)

STAGES: tuple[Stage, ...] = (
    Stage(1, "Know your wind and your spot", "how much wind there really is and where the tower goes", (
        Lesson("wind_measure", "How much wind you have", (
            "Power grows with the cube of the wind: twice the wind is eight times the power, so the site decides "
            "almost everything.",
            "Best is an anemometer on a pole where the turbine would go, for months; next best, your area's wind map "
            "at 30 m height, or the nearest airport's average.",
            "Tell MIA your average (\"average wind here is 9 mph\"): she keeps it and works every number from it."),
            "Below about 7 mph average, a homemade windmill makes little; better to know before building.",
            ("Judging the wind by a gusty afternoon.",)),
        Lesson("tower_spot", "Where the tower goes", (
            "The rotor about 30 ft above anything within 300 ft (trees, the house, barns): wind near the ground is "
            "slow and rough.",
            "Room around the base to lay the tower down in the direction it hinges, plus one and a half times its "
            "height clear all round.",
            "Close to the battery if you can: at 12 V a long wire wastes most of what it makes."),
            "A tower in the trees' wind shadow makes a fraction of what the same one in the open does.",
            ("Putting it where it could fall on the house, a road, a power line or a pen.",)),
    ), (
        Check("average_wind", "Find your average wind and tell MIA the mph", "counted", passes_at=1, unit="mph"),
        Check("spot_chosen", "Choose the tower's spot with room to lay it down, and tell MIA", "said"),
    )),
    Stage(2, "Choose the generator and gear it", "a generator that charges at the speed the rotor turns", (
        Lesson("generator_choice", "What makes the power", (
            "Tell MIA what you have: \"could I build a windmill out of a treadmill motor\". She works out the speed "
            "it needs and the step-up to reach it.",
            "Best from a junkyard: a direct-drive washing machine motor (no gears at all), or a permanent-magnet "
            "treadmill motor with a step-up. A car alternator needs about 1,500 rpm and battery current: a poor one.",
            "Spin it with a drill at a speed you know, put a meter on it, and read the volts: volts for each 1,000 "
            "rpm says where it starts to charge."),
            "A generator that needs ten times the rotor's speed won't charge, however good the blades.",
            ("Choosing by the label's watts instead of the speed it needs.",)),
        Lesson("step_up", "Gearing it", (
            "A pulley or a bike's chain and sprockets gives the step-up MIA works out: a big pulley on the rotor's "
            "shaft driving a small one on the generator.",
            "A blocking diode (or the rectifier's own) so the battery can't run it as a motor.",
            "Every belt and chain guarded before the first turn."),
            "The gearing decides the wind it starts charging in.",
            ("A belt or chain turning with no guard, or loose sleeves near it.",)),
    ), (
        Check("spin_volts", "Spin the generator at a speed you know and tell MIA the volts for each 1,000 rpm",
              "counted", passes_at=0.5, unit="volts at 1,000 rpm"),
        Check("generator_chosen", "Ask MIA whether it charges your battery, and tell her what you chose", "said"),
    )),
    Stage(3, "Make and balance the blades", "blades that are the right size, balanced, and sound", (
        Lesson("blades_made", "Making the blades", (
            "Three blades for a rotor MIA sizes for your wind: from 8 to 10 in PVC pipe cut lengthwise for a rotor "
            "up to about 6 ft, or carved from straight-grained wood.",
            "About a third of the pipe's circumference per blade, tapered toward the tip; all three cut alike.",
            "Bolted to a hub on the shaft, each at the same angle."),
            "Blades too big for the generator overspeed it; too small and it never starts.",
            ("PVC left for years in hard sun and frost: it goes brittle and blades shatter.",)),
        Lesson("balancing", "Balancing them", (
            "Hang the rotor on its shaft and let it turn freely: it should stop anywhere, not always with the same "
            "blade down.",
            "Add weight (a washer under a bolt) to the light side until it does.",
            "Check every blade for cracks before every raising."),
            "An unbalanced rotor shakes the tower and itself to pieces.",
            ("Standing in line with the blades' spin: a thrown blade flies far and fast.",)),
    ), (
        Check("blades_balanced", "Balance the rotor until it stops anywhere, and tell MIA", "said"),
    )),
    Stage(4, "Brake, dump load and fuse", "a way to stop it and somewhere for the power to go", (
        Lesson("brake_dump", "The brake and the dump load", (
            "A brake switch that shorts the generator's wires together: shorted, it should be hard to turn by hand.",
            "A charge controller with a dump load (a heater element or a big resistor) that takes the power when the "
            "battery is full, so the rotor is never left spinning free.",
            "Both wired and tested before the rotor is ever raised."),
            "An unloaded rotor runs away in a strong wind and throws its blades.",
            ("Disconnecting the battery from a turning windmill.",)),
        Lesson("fuse_wire", "The fuse and the wire", (
            "A fuse within a foot of the battery's positive post, sized for the wire.",
            "Wire sized for the run: ask MIA with your distance and volts; at 12 V a long run needs very thick wire.",
            "The battery in a ventilated spot: it gives off hydrogen while it charges, so no sparks or flame near it."),
            "A short in an unfused wire from a battery starts a fire.",
            ("Making the last connection at the battery's post (it sparks): make it at the fuse, with it out.",)),
    ), (
        Check("brake_works", "Short the generator with the brake switch, find it hard to turn by hand, and tell MIA",
              "said"),
        Check("dump_and_fuse", "Wire the dump load and the fuse at the battery, and tell MIA", "said"),
    )),
    Stage(5, "Raise it and charge", "the tower up safely and the first amps into the battery", (
        Lesson("tower_raised", "Raising the tower", (
            "A tilt-up tower on a hinge at the base, held by guy wires to anchors in at least three directions.",
            "Raised with the brake on, from the ground, with a winch or a vehicle on the gin pole's line; nobody "
            "within one and a half times its height.",
            "Never climb it while the rotor can turn: lower it to work on it."),
            "Raising and lowering is where most windmill injuries happen.",
            ("Raising it on a windy day, or with people standing in its fall line.",)),
        Lesson("first_run", "The first charge", (
            "Brake off in a moderate wind; watch it start, listen for shaking, and stop it if anything's wrong.",
            "A meter (or an ammeter in the line) reads the amps into the battery: tell MIA, with the wind at the time.",
            "A tail that swings the rotor out of strong wind (furling), or the tower lowered before a storm."),
            "What reaches the battery is what counts, not what the generator made on the bench.",
            ("Leaving it running unwatched through its first storm.",)),
    ), (
        Check("tower_guyed", "Raise the tower from the ground with its guy wires set, and tell MIA", "said"),
        Check("first_charge", "Read the amps going into the battery on its first run and tell MIA", "counted",
              passes_at=0.1, unit="amps"),
    )),
)

PROGRAM = register(Program(
    "salvage_wind", "Build a windmill from salvage", SKILL, "🌬️", "From knowing your wind and choosing a "
    "generator by the numbers, through balanced blades, a brake and a dump load, to a guyed tower charging your "
    "battery: a junkyard windmill, built safely.",
    ("build a windmill", "junkyard windmill", "homemade windmill", "homemade wind turbine", "build a wind turbine",
     "windmill from salvage", "salvage windmill", "diy wind turbine", "make a windmill",
     # plain words too, so "how far along am I with my windmill?" finds it (a sweep, 2026-12-10; no other course has them)
     "windmill", "wind turbine"), STAGES, plan=(30, 2)))
