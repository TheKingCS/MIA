"""
core.salvage_dryer_path
=========================

Build a solar food dryer from salvage, a staged build on core/paths.py's method (DEC-0310,
docs/SALVAGE_BUILDS_PLAN.md: staged walkthroughs for the smaller builds). Four stages, each finished by evidence
before the next: choose a sunny spot and food-safe materials, build the collector (an old window or glass door
over a black absorber), build the drying box with food-safe trays and screened vents, then dry a first batch. The
sizes and days are core/solar_dryer.py's (`rig_dryer`: about 1.5 lb of fresh slices a square foot of tray, fruit
dried to about 20% water and vegetables to 8%, 12 lb of apples in about 3 clear days under 8 sq ft of glass), so
each lesson tells him what to ask her.

Its checks are counted (the box's hottest temperature on the first day, °F) or said. The safety lines are written
here, never left to the model: food touches only food-safe trays (never window screen, galvanized hardware cloth,
aluminum mesh, old fridge racks, or painted or pressure-treated wood); meat and fish are never dried raw (heated to
160°F, poultry 165°F, first); vents screened and trays covered against flies; trays in at night and before rain,
and moldy food thrown out; insects' eggs killed after (48 hours at 0°F or 30 minutes at 160°F); tempered glass
facing the weather; pallets HT only, never MB; an old window's lead paint wet-scraped, never sanded or burned; the
absorber's black paint cured and aired before food goes in.

Written from: the usual solar dryer practice (an indirect cabinet dryer: a sloped collector feeding warm air up
through stacked trays, as in Appalachian State University's and the University of Florida IFAS extension's plans),
the USDA's and the National Center for Home Food Preservation's guidance on drying food and on jerky (heat meat to
160°F first), and the usual warnings on galvanized metal touching acidic food and on lead paint in old windows. Its
XP goes to the Home Maintenance skill.
"""

from __future__ import annotations

from core.paths import Check, Lesson, Program, Stage, register

SKILL = "home_maintenance"  # her skill tree's Home Maintenance skill (data/skill_definitions.json)

STAGES: tuple[Stage, ...] = (
    Stage(1, "A sunny spot and food-safe materials", "where it can dry and what may touch food", (
        Lesson("dryer_spot", "Where it goes", (
            "Full sun from mid-morning to mid-afternoon, out of the wind, with the collector's glass facing the "
            "midday sun (south in the northern half of the world).",
            "Near the house, so the trays can come in at night and before rain without a long walk."),
            "A dryer in shade for half the day takes twice as long, and slow drying molds.",
            ("Setting it where a tree shades it by afternoon.",)),
        Lesson("dryer_materials", "What may touch food", (
            "Food lies only on food-safe trays: stainless or plastic food-grade mesh, nylon netting, or untreated "
            "wood slats with cheesecloth.",
            "Never window screen, galvanized hardware cloth, aluminum mesh, old fridge racks, or painted or "
            "pressure-treated wood where food touches: acidic fruit takes zinc and aluminum up.",
            "Pallet wood is for the frame only: an HT stamp, never MB, and pull the nails.",
            "Tell MIA what you have: \"how would I build a solar dryer out of an old window and roofing tin\". She "
            "says what each part is for and what never touches food."),
            "The trays are the one part the food touches; everything else can be salvage.",
            ("Using an old window screen as a tray because it's the right size.",)),
    ), (
        Check("dryer_spot_ok", "Choose a spot in full sun from mid-morning to mid-afternoon, and tell MIA", "said"),
        Check("trays_safe", "Get food-safe trays or netting for the food to lie on, and tell MIA", "said"),
    )),
    Stage(2, "Build the collector", "warm air from the sun", (
        Lesson("collector", "The collector", (
            "A shallow box about 2 by 4 ft (8 sq ft of glass for a family's dryer), sloped toward the sun, its low "
            "end open as the air inlet and its high end opening into the bottom of the drying box.",
            "Inside, an absorber painted flat black (roofing tin or sheet metal), with an inch or two of air gap "
            "above it under the glass.",
            "Paint only the absorber black, with high-heat paint, and let it cure and air out for a few days before "
            "any food goes in.",
            "Tempered glass only facing the weather (the mark is in a corner); plain window glass breaks into "
            "knife-edged shards. Carry a door panel upright, two people.",
            "An old wooden window from before 1978 may have lead paint: wet-scrape it, never sand or burn it, and "
            "keep it where food never touches."),
            "The collector does the heating; the box only holds the food in the warm air.",
            ("Painting the inside of the drying box black where food touches.",)),
    ), (
        Check("collector_built", "Build the collector with the absorber painted, cured and aired out, and tell MIA",
              "said"),
    )),
    Stage(3, "Build the drying box", "trays in rising warm air, screened from flies", (
        Lesson("drying_box", "The box and trays", (
            "A box on the collector's high end with four trays on cleats, about 2 by 1 ft each, a few inches apart, "
            "and a door to load them.",
            "Screen the air inlet and the outlet at the top with window screen: that's where screen belongs, never "
            "under the food.",
            "About 1.5 lb of fresh slices a square foot of tray, one layer, a quarter inch thick: four 2 by 1 ft "
            "trays hold about 12 lb.",
            "Ask MIA \"could I make a solar food dehydrator for 10 lb of apples\" for the trays and days your batch "
            "needs."),
            "Air has to come in at the bottom and leave at the top, or the food sits in wet air.",
            ("Overloading the trays so the slices overlap.",)),
    ), (
        Check("box_built", "Build the box with food-safe trays and both vents screened, and tell MIA", "said"),
    )),
    Stage(4, "Dry a first batch", "a batch dried safely and stored", (
        Lesson("first_batch", "The first batch", (
            "Start with fruit: apples, pears or tomatoes sliced a quarter inch thick. Cover the trays with "
            "cheesecloth: flies lay eggs on drying food.",
            "Aim for 95 to 145°F in the box (a thermometer on the top tray); prop the door if it runs hotter, or the "
            "outside hardens and the inside stays wet.",
            "Bring the trays in or close the vents at night and before rain: food that stays damp more than a day "
            "molds, and moldy food is thrown out, never cut around.",
            "Meat and fish are never dried raw in a solar dryer: heat the strips to 160°F (poultry 165°F) first, "
            "then dry them, and only on a hot day; or use the oven.",
            "Fruit is done leathery with no beads of moisture when torn; vegetables brittle. When it's done, kill "
            "any insect eggs: 48 hours in a freezer at 0°F, or 30 minutes in a 160°F oven.",
            "Pack fruit loosely in a jar for a week, shaking it daily: if moisture beads inside, dry it more."),
            "Drying is slow and steady; the dangers are damp and flies, not heat.",
            ("Leaving the trays out overnight in the dew.",)),
    ), (
        Check("box_temp", "On a clear day, read the hottest temperature on the top tray and tell MIA the °F",
              "counted", passes_at=95, unit="°F"),
        Check("first_batch_done", "Dry a batch, freeze it 48 hours and jar it, and tell MIA", "said"),
    )),
)

PROGRAM = register(Program(
    "salvage_dryer", "Build a solar food dryer", SKILL, "🍎", "From a sunny spot and food-safe trays, through a "
    "collector from an old window and a screened drying box, to a first batch dried, freed of insects' eggs and "
    "jarred: a salvage solar dryer, built safely.",
    ("solar dryer", "solar food dryer", "solar dehydrator", "solar food dehydrator", "sun dryer",
     "build a solar dryer", "make a solar dryer", "dry food with the sun"), STAGES, plan=(7, 2)))
