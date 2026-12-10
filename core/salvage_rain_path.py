"""
core.salvage_rain_path
========================

Build a rainwater system you can drink from, a staged build on core/paths.py's method (DEC-0310,
docs/SALVAGE_BUILDS_PLAN.md: staged walkthroughs for the smaller builds, the water side first). The Off-grid water
and power course (core/offgrid_path.py) catches roof water for the garden and the animals; this one takes it the rest
of the way to a glass of water: the right roof, a first-flush diverter sized to it, a sealed food-grade tank, then
filtering, disinfecting and a lab test before anyone drinks. Four stages, each finished by evidence before the next.

The figures are plain arithmetic, in code: a roof's gallons an inch come from core/rain_catchment.py's `gallons`
(0.623 gallons a square foot an inch, 80% kept), so a 400 square foot roof gives about 199 gallons an inch; the first
flush dumps `first_flush_gallons` (the usual rule of about 1 gallon for each 100 square feet of roof, never less than
2), so that roof's diverter holds about 4 gallons.

Its checks are counted (the roof's footprint, then the gallons the tank caught from its first rain) or said. The
safety lines are written here, never left to the model: no drinking water off a roof of treated or tarred wood
shakes, asbestos, lead flashing or lead paint, or under overhanging trees full of birds; only food-grade tanks, never
a drum that held chemicals; opaque, sealed, every inlet and the overflow screened; a tank on a level, solid pad (water
weighs about 8.3 lb a gallon); never climbing into a tank to clean it (a confined space: no air); the roof work never
alone and never near a power line; and the water filtered, disinfected and lab-tested for coliform bacteria before
anyone drinks it, and until then boiled a full minute or 8 drops of plain 6% bleach a gallon, 30 minutes.

Written from: the usual rainwater harvesting guidance of US extension services and state rainwater manuals (roof
materials, first-flush sizing of about 1 to 2 gallons per 100 square feet, opaque screened food-grade storage, a
sediment filter then disinfection for potable use, yearly testing), and the EPA's emergency water disinfection
figures. Its XP goes to the Home Maintenance skill.
"""

from __future__ import annotations

from core.paths import Check, Lesson, Program, Stage, register

SKILL = "home_maintenance"  # her skill tree's Home Maintenance skill (data/skill_definitions.json)
FLUSH_PER_100_SQFT = 1.0  # gallons dumped for each 100 square feet of roof (the low end of the usual 1 to 2)
FLUSH_LEAST = 2.0  # a diverter never smaller than this


def first_flush_gallons(roof_sqft: float) -> float:
    """Pure logic. The gallons a first-flush diverter should dump before the tank fills: about 1 gallon for each 100
    square feet of roof footprint, never less than 2."""
    return round(max(FLUSH_LEAST, max(0.0, float(roof_sqft or 0)) / 100 * FLUSH_PER_100_SQFT), 1)


STAGES: tuple[Stage, ...] = (
    Stage(1, "Pick the roof and size it", "a roof safe to drink from, and what it gives", (
        Lesson("rain_roof", "Which roof", (
            "Metal, slate or tile roofs are best for drinking water; asphalt shingles are fine for the garden but "
            "shed grit and are a poorer choice to drink from.",
            "Never drink water off a roof of treated or tarred wood shakes, asbestos, lead flashing or lead paint.",
            "Trees full of birds over the roof foul it: trim them back.",
            "Measure the roof's footprint (the ground it covers), not its sloped surface, and ask MIA \"how much "
            "rain could I catch off a 400 square foot roof?\": about 199 gallons an inch."),
            "The water is only as clean as the roof it ran off.",
            ("Catching drinking water off an old shake or asbestos roof.",)),
    ), (
        Check("rain_roof_measured", "Measure the roof's footprint and tell MIA the square feet", "counted",
              passes_at=1, unit="square feet"),
    )),
    Stage(2, "Gutters and the first flush", "the dirty first water dumped before the tank fills", (
        Lesson("rain_flush", "The first-flush diverter", (
            "Screen the gutters against leaves, and slope them toward the downpipe so they drain dry.",
            "A first-flush diverter is a capped standpipe on the downpipe: it fills with the first, dirtiest water "
            "off the roof (dust and droppings) before the rest runs on to the tank.",
            "Size it at about 1 gallon for each 100 square feet of roof, never less than 2: a 400 square foot "
            "roof needs about 4 gallons, about 6 ft of 4-inch pipe (it holds about 0.65 gallons a foot).",
            "A small hole or a valve at its foot lets it drain slowly between rains, so it's empty for the next one.",
            "Roof work never alone, the ladder footed and tied, and never near a power line."),
            "The first few gallons carry most of what's on the roof.",
            ("A diverter that never drains, so every rain goes straight to the tank.",)),
    ), (
        Check("rain_flush_built", "Fit the gutter screens and a first-flush diverter sized to the roof, and tell MIA",
              "said"),
    )),
    Stage(3, "The tank", "sealed, dark, screened and solid underfoot", (
        Lesson("rain_tank", "Storing it to drink", (
            "Only a food-grade tank or tote, never a drum that held chemicals or fuel.",
            "Opaque, or painted or wrapped, so no light reaches it and algae can't grow.",
            "A tight lid, and every inlet and the overflow screened against mosquitoes and mice; the overflow "
            "carried away from the foundation.",
            "Draw water from a few inches above the bottom, so the settled sludge stays behind.",
            "Set it on a level, solid pad: water weighs about 8.3 lb a gallon, so a 275-gallon tote is over a ton.",
            "Never climb into a tank to clean it: it's a confined space with no air. Clean it from outside."),
            "A tank that keeps light, animals and sludge out keeps the water you caught.",
            ("A clear tank in the sun turning green.", "An unscreened overflow: the mosquitoes find it in a week.")),
    ), (
        Check("rain_tank_set", "Set a food-grade, opaque, screened tank on a level pad, and tell MIA", "said"),
        Check("rain_caught", "After the first good rain, tell MIA how many gallons the tank caught", "counted",
              passes_at=1, unit="gallons"),
    )),
    Stage(4, "Make it safe to drink", "filtered, disinfected and tested", (
        Lesson("rain_treat", "Filter, disinfect, test", (
            "A sediment filter first, then disinfect: a UV light, a fine ceramic filter, or chlorine at the tap.",
            "Have it lab-tested for coliform bacteria at a state-certified lab (your county health department will "
            "name one) before anyone drinks it, then every year and after any change to the roof or tank.",
            "Until it passes: boil it a full minute, or 8 drops of plain 6% bleach a gallon and wait 30 minutes.",
            "Check the gutters, screens and diverter every spring and fall, and log the tank's level now and then "
            "(\"the cistern is at 800 gallons\")."),
            "Clean-looking rainwater can still make you sick: only a test says it's safe.",
            ("Drinking it because it looks clear.", "A UV light with a dead bulb or a dirty sleeve.")),
    ), (
        Check("rain_tested", "Have the water lab-tested for coliform bacteria and tell MIA it passed", "said"),
    )),
)

PROGRAM = register(Program(
    "salvage_rain", "Build a rainwater system to drink from", SKILL, "🌧️", "From a roof safe to drink from, measured "
    "and sized, through screened gutters and a first-flush diverter, a sealed food-grade tank on a solid pad, to "
    "water filtered, disinfected and lab-tested before anyone drinks it.",
    # each program's words are its own (tests/test_hobby_programs.py), so plain "rainwater" stays the Off-grid
    # course's; a drinking question here matches a phrase and the longer one inside it, outscoring Off-grid's one
    ("drink rain", "drink rainwater", "drinking rain", "drinking rainwater", "rainwater safe",
     "rainwater safe to drink", "rain water safe", "rain water safe to drink", "rainwater to drink",
     "rain water to drink", "drinkable rainwater", "potable rainwater", "first flush", "first-flush",
     "first flush diverter", "rainwater catchment system"), STAGES, plan=(14, 2)))
