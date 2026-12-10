"""
core.salvage_spring_path
==========================

Build a spring box, a staged build on core/paths.py's method (DEC-0310, docs/SALVAGE_BUILDS_PLAN.md: staged
walkthroughs for the smaller builds, the water side first): a covered box dug in at a spring's eye that keeps
surface water, animals and leaves out, so the spring can feed a tank or the house by gravity. Four stages, each
finished by evidence before the next: find and measure the spring and look uphill of it, dig to the eye and build the
box, disinfect it and have the water tested, then run it to the tank. The one figure is plain arithmetic
(`gallons_a_day`: gallons a minute × 1,440, so a spring filling a 5-gallon bucket in 2 minutes gives 2.5 gallons a
minute, about 3,600 gallons a day), set against what his household needs (the water_to_store tool: "how much water
does a family of 4 need a day?").

Its checks are counted (the spring's gallons a minute at the eye, then at the tank) or said. The safety lines are
written here, never left to the model: nothing that fouls water uphill of it (a septic field, an outhouse, a barnyard
or a fuel tank within about 100 ft); the water isn't only his (the state's water-rights office); a trench never
deeper than his waist without shoring, and never dug alone; a ditch uphill that turns surface water away and a fence
that keeps animals off; the box shock-chlorinated by the county health department's sheet and the water lab-tested
for coliform bacteria (and again after heavy rain) before anyone drinks it; until it passes, boiled a full minute or
bleached; and the line drained or buried below frost.

Written from: the usual spring development guidance of US extension services and county health departments (dig to
where the water leaves rock or gravel, a clean gravel bed, a watertight box with a tight lid and screened overflow,
a clay or plastic seal over the gravel uphill, a diversion ditch, a yearly test), and the EPA's emergency water
disinfection figures (a full minute's boil; 8 drops of plain 6% bleach a gallon, 30 minutes). Its XP goes to the Home
Maintenance skill.
"""

from __future__ import annotations

from core.paths import Check, Lesson, Program, Stage, register

SKILL = "home_maintenance"  # her skill tree's Home Maintenance skill (data/skill_definitions.json)
MINUTES_A_DAY = 1440


def gallons_a_day(gallons_a_minute: float) -> float:
    """Pure logic. A spring's gallons a day from its gallons a minute (it runs day and night)."""
    return max(0.0, float(gallons_a_minute or 0)) * MINUTES_A_DAY


STAGES: tuple[Stage, ...] = (
    Stage(1, "Find and measure the spring", "its flow, in the driest month, and what's uphill of it", (
        Lesson("spring_measure", "How much it gives", (
            "Find the eye: where the water first comes out of the ground, usually where the wet ground starts on "
            "a slope.",
            "Dig a small pool below it, set a pipe so the water runs out of it, and time a 5-gallon bucket "
            "filling: a bucket in 2 minutes is 2.5 gallons a minute, about 3,600 gallons a day.",
            "Measure again late in the dry season: that's the flow you can count on.",
            "Ask MIA \"how much water does a family of 4 need a day?\" and set it against what the spring gives."),
            "A spring that runs all summer is worth boxing; one that dries up in August is a wet-season supply.",
            ("Measuring only in spring, when every hillside runs.",)),
        Lesson("spring_uphill", "What's uphill and whose water it is", (
            "Walk the ground uphill: no septic field, outhouse, barnyard or fuel tank within about 100 ft above "
            "it, or the spring carries them.",
            "The water isn't only yours: ask your state's water-rights office before you take it."),
            "The water is only as clean as the ground it soaked through.",
            ("Boxing a spring below the pasture or the septic field.",)),
    ), (
        Check("spring_flow", "Time a bucket at the eye in the dry season and tell MIA the gallons a minute",
              "counted", passes_at=0.1, unit="gallons a minute"),
        Check("spring_uphill_checked", "Walk the ground uphill and ask the water-rights office, and tell MIA",
              "said"),
    )),
    Stage(2, "Dig to the eye and build the box", "a sealed box only spring water can get into", (
        Lesson("spring_dig", "Digging back to the eye", (
            "Dig back into the slope until the water comes out of rock or gravel, not mud.",
            "A trench never deeper than your waist without shoring, and never dug alone: wet ground caves in.",
            "Lay clean washed gravel where the water comes out, to carry it into the box."),
            "Following the water back to where it leaves the rock is what keeps the box clean.",
            ("Digging a deep trench in wet ground with nobody there.",)),
        Lesson("spring_box", "The box and the seal", (
            "A watertight box: concrete, or a food-grade barrel or tote with holes only on its uphill side, set "
            "into the gravel.",
            "An outlet pipe near the bottom, a screened overflow just below the lid, a tight lid that sheds rain, "
            "and room to reach in and clean it.",
            "Cover the gravel uphill with clay or heavy plastic, then backfill, so rain can't soak straight in.",
            "Dig a ditch across the slope about 10 ft or more uphill to turn surface water away, and fence animals "
            "off."),
            "Only water that soaked through the ground should reach the box.",
            ("A box with an open top or an unscreened overflow: frogs and mice find it.",
             "A drum that held chemicals: only food-grade.")),
    ), (
        Check("spring_box_sealed", "Build the box with its lid, screened overflow, seal and ditch, and tell MIA",
              "said"),
    )),
    Stage(3, "Disinfect it and test the water", "a lab test that says it's safe to drink", (
        Lesson("spring_test", "Shock it, then test it", (
            "Shock-chlorinate the box and line by your county health department's sheet, then run it until the "
            "chlorine smell is gone.",
            "Take a sample to a state-certified lab (your county health department will name one) for coliform "
            "bacteria; test again after heavy rain, and every year.",
            "Until it passes: boil it a full minute, or 8 drops of plain 6% bleach a gallon and wait 30 minutes."),
            "Clear, cold spring water can still make you sick: only a test says it's safe.",
            ("Drinking it because it looks clean.",)),
    ), (
        Check("spring_tested", "Have the water lab-tested for coliform bacteria and tell MIA it passed", "said"),
    )),
    Stage(4, "Run it to the tank", "spring water where you use it, by gravity", (
        Lesson("spring_line", "The line and the first fill", (
            "Run the outlet pipe downhill to a tank or the house; it must fall all the way, or it needs a pump.",
            "Bury the line below frost, or drain it before freezing weather, so it doesn't split.",
            "Time a gallon at the tank and tell MIA the gallons a minute; check the box, lid and screen every "
            "spring and fall."),
            "What reaches the tank, all year, is the measure that counts.",
            ("A line that rises anywhere along the way: air gets trapped and it stops.",)),
    ), (
        Check("spring_delivered", "Time a gallon at the tank and tell MIA the gallons a minute", "counted",
              passes_at=0.1, unit="gallons a minute"),
    )),
)

PROGRAM = register(Program(
    "salvage_spring", "Build a spring box", SKILL, "🫗", "From a spring found, measured in the dry season and checked "
    "uphill, through a sealed box dug in at its eye with a ditch and a fence, and a lab test before anyone drinks, "
    "to spring water at your tank by gravity.",
    ("spring box", "springbox", "develop a spring", "developing a spring", "spring development", "box a spring",
     "box in a spring", "cap a spring", "water from a spring", "water from my spring"), STAGES, plan=(14, 2)))
