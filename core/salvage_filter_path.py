"""
core.salvage_filter_path
==========================

Build a sand water filter from salvage, a staged build on core/paths.py's method (DEC-0310,
docs/SALVAGE_BUILDS_PLAN.md: staged walkthroughs for the smaller builds, the filter first because safe water matters
most). Five stages, each finished by evidence before the next: choose the water and the container, wash and layer
the gravel and sand, set the outlet and measure the flow, let the living layer ripen, then disinfect every glass and
keep it working. The numbers are core/water_filter.py's (`rig_filter`: the layers for a drum or a bucket, the gallons
an hour against his people's need, the weeks it takes to ripen), so each lesson tells him what to ask her.

Its checks are counted (the gallons an hour it gives, the days of daily use it has ripened) or said. The safety lines
are written here, never left to the model: everything it gives is boiled a full minute or bleached (8 drops of plain
6% bleach a gallon, 30 minutes) before anyone drinks it, before and after it ripens; no sand takes out fuel, farm
chemicals or metals, so never water from near a road, a dump, a mine, a sprayed field or a flood; a container that
held only food (number 2 plastic); the outlet above the sand so it never runs dry; and never running it faster than
it's made for.

Written from: the usual slow sand and biosand filter practice (the CAWST biosand filter manual, the WHO's slow sand
filtration guidance: about 0.1 m an hour, a standing layer of about 2 in, two to three weeks to ripen, cleaning by
stirring the top of the sand), and the US EPA's emergency disinfection guidance (boiling a minute; 8 drops of 6%
bleach a gallon, 30 minutes). Its XP goes to the Home Maintenance skill.
"""

from __future__ import annotations

from core.paths import Check, Lesson, Program, Stage, register

SKILL = "home_maintenance"  # her skill tree's Home Maintenance skill (data/skill_definitions.json)

STAGES: tuple[Stage, ...] = (
    Stage(1, "Choose the water and the container", "water a sand filter can help, in a container that's safe", (
        Lesson("water_source", "Which water", (
            "Rain off a clean roof, a spring, a creek or a pond above any farm or road: water that's only cloudy or "
            "has germs in it is what a sand filter is for.",
            "No sand takes out fuel, farm chemicals or metals: never filter water from near a road, a dump, a mine, "
            "a sprayed field or a flood, or water that smells of fuel; find other water.",
            "Tell MIA where it comes from and how many people drink it: she works out the size you need."),
            "The filter can only be as safe as the water you choose to put in it.",
            ("Trusting it because it runs clear: chemicals and germs can't be seen.",)),
        Lesson("container_choice", "The drum or the bucket", (
            "A food-grade drum (number 2 plastic) that held only food or drinking water, never chemicals: about 6 "
            "gallons an hour.",
            "A 5-gallon food bucket works too but has room for only about 8 in of sand: it mostly clears the water "
            "and gives under 2 gallons an hour.",
            "Ask MIA: \"how would I build a sand filter out of a 55 gallon drum for 4 people\"."),
            "A container that held chemicals keeps leaching them into the water, however well it's washed.",
            ("Using a drum without knowing what was in it.",)),
    ), (
        Check("source_chosen", "Choose water away from roads, fuel, farms and floods, and tell MIA", "said"),
        Check("container_ok", "Find a food-grade drum or bucket that held only food, and tell MIA", "said"),
    )),
    Stage(2, "Wash and layer it", "gravel and sand, washed clean, in the right order", (
        Lesson("washing", "Washing the gravel and sand", (
            "Rinse the gravel and the sand in a bucket of water, stirring and pouring off the muddy water, until it "
            "runs clear.",
            "Fine sand (like play sand or mortar sand), not beach sand full of salt and shells, and never sand from a "
            "dirty ditch.",
            "Charcoal from a fire helps the taste a little; it isn't activated carbon and takes out no chemicals."),
            "Dirt left in the sand clogs it within days and feeds the wrong things.",
            ("Skipping the washing because the sand looks clean.",)),
        Lesson("layering", "The layers, from the bottom", (
            "A tap or pipe out at the bottom, in about 2 in of washed coarse gravel.",
            "About 2 in of fine gravel on that, so the sand can't wash down.",
            "Then the sand: about 20 in in a drum, about 8 in a bucket, levelled.",
            "A plate or lid with small holes resting above the sand, so poured water doesn't dig it."),
            "Each layer keeps the one above from washing through the one below.",
            ("Putting the sand straight on the outlet: it pours out with the water.",)),
    ), (
        Check("layers_in", "Put in the washed gravel, fine gravel and sand in order, and tell MIA", "said"),
    )),
    Stage(3, "Set the outlet and measure the flow", "water always standing on the sand, and the flow it's made for", (
        Lesson("outlet_level", "The outlet above the sand", (
            "Run the outlet pipe up the outside so it ends just above the top of the sand.",
            "Then about 2 in of water always stands on the sand, even when nobody pours any: the living layer that "
            "does the cleaning stays wet and alive.",
            "Fill it and let it run until the water coming out is clear."),
            "If the sand ever runs dry, the living layer dies and the filter has to ripen again.",
            ("Putting the tap at the very bottom, so it drains dry overnight.",)),
        Lesson("flow_rate", "Measuring the flow", (
            "With it full, time how long the outlet takes to fill a gallon jug, and work out the gallons an hour.",
            "A drum should give about 6 gallons an hour, a bucket under 2: tell MIA what you measured.",
            "Much faster than that and it isn't cleaning: put in more or finer sand, or narrow the outlet."),
            "A slow sand filter works because it's slow.",
            ("Opening it up to run faster when you're thirsty.",)),
    ), (
        Check("filter_flow", "Time a gallon from the outlet and tell MIA the gallons an hour", "counted",
              passes_at=0.5, unit="gallons an hour"),
    )),
    Stage(4, "Let it ripen", "the living layer grown on the sand", (
        Lesson("ripening", "Two to three weeks", (
            "Pour water in every day, about the same amount, at the same time.",
            "A thin brownish living layer grows on the top of the sand: that is what takes out most of the germs.",
            "Until it has grown, about 2 to 3 weeks, the filter only clears the water.",
            "Tell MIA how many days it has been in use each day you pour."),
            "A new filter looks just like a ripe one; only the days tell you.",
            ("Drinking from a new filter as if it were ripe.",)),
    ), (
        Check("ripened", "Use it daily and tell MIA the days it has been ripening", "counted", passes_at=14,
              unit="days"),
    )),
    Stage(5, "Disinfect and keep it working", "every glass made safe, and the filter kept running", (
        Lesson("disinfecting", "Every glass, every time", (
            "Even a ripe sand filter never takes out everything: boil what it gives a full minute (3 minutes high up), "
            "or add 8 drops of plain unscented 6% bleach a gallon and wait 30 minutes, before anyone drinks it.",
            "Store it in a clean covered container with a tap, so hands and cups don't go in.",
            "Ask MIA for the bleach dose for any amount of water."),
            "The filter makes the water clear enough for disinfecting to work well; disinfecting makes it safe.",
            ("Skipping it because the water is clear and tastes fine.",)),
        Lesson("upkeep", "When it slows down", (
            "When the flow drops to a trickle, stir the top inch of sand in the standing water and pour that dirty "
            "water off.",
            "It ripens again in a few days: disinfect as always.",
            "Never let it dry out, and keep the lid on against leaves, birds and mosquitoes."),
            "A filter that's looked after runs for years.",
            ("Digging out and washing all the sand: it kills the living layer.",)),
    ), (
        Check("disinfected", "Boil or bleach a batch from the filter before drinking it, and tell MIA", "said"),
    )),
)

PROGRAM = register(Program(
    "salvage_filter", "Build a sand water filter", SKILL, "💧", "From choosing water a sand filter can help and a "
    "food-safe drum, through washed layers, the right flow and weeks of ripening, to disinfecting every glass: a "
    "salvage water filter, built safely.",
    ("sand filter", "sand water filter", "biosand filter", "bio-sand filter", "slow sand filter", "drum filter",
     "bucket filter", "build a water filter", "homemade water filter", "diy water filter", "make a water filter"),
    STAGES, plan=(21, 2)))
