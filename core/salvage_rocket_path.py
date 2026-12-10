"""
core.salvage_rocket_path
==========================

Build a rocket cookstove from salvage, a staged build on core/paths.py's method (DEC-0310,
docs/SALVAGE_BUILDS_PLAN.md: staged walkthroughs for the smaller builds, after the sand filter). Four stages, each
finished by evidence before the next: choose a safe spot and safe materials, size and cut the tube, tunnel and
riser, insulate the riser and set the pot's gap, then light it and boil water. The sizes and the fuel are
core/rocket_stove.py's (`rig_rocket`: one tube size all through, the tunnel twice the tube, the riser twice the
tunnel, a gap of a quarter of the tube under the pot; about half a pound of dry wood to boil a gallon, a third of
what an open fire takes), so each lesson tells him what to ask her.

Its checks are counted (the minutes a gallon takes to boil) or said. The safety lines are written here, never left
to the model: outdoors only, for its carbon monoxide; nothing galvanized where it gets hot (zinc fumes); no concrete,
cinder block or river rock in the fire's walls; an old propane tank emptied, its valve out and filled with water
before it's cut; cut steel's sharp edges; a steady stand on bare ground, 10 ft cleared, water at hand and never left
burning unwatched.

Written from: the usual rocket stove practice (Aprovecho Research Center's design principles: an insulated
combustion chamber, one cross-section all through, a riser about three times the tube or more, a gap under the pot),
the US CPSC's warnings on carbon monoxide from burning fuel indoors, and the usual guidance on welding or heating
galvanized steel and on making an old gas cylinder safe before cutting. Its XP goes to the Home Maintenance skill.
"""

from __future__ import annotations

from core.paths import Check, Lesson, Program, Stage, register

SKILL = "home_maintenance"  # her skill tree's Home Maintenance skill (data/skill_definitions.json)

STAGES: tuple[Stage, ...] = (
    Stage(1, "A safe spot and safe materials", "where it can burn and what it can be made of", (
        Lesson("stove_spot", "Where it goes", (
            "Outdoors only: it gives off carbon monoxide, which kills without a smell. Never on a porch, in a "
            "garage, a shed or a tent.",
            "On stone or bare dirt, level, with 10 ft cleared all round of dry grass and anything that burns.",
            "Water or a shovel of dirt at hand whenever it's lit."),
            "Most of what goes wrong with a fire is where it was lit.",
            ("Moving it under cover when it rains.",)),
        Lesson("stove_materials", "What it can be made of", (
            "Steel cans (#10 food cans), firebrick or old red clay bricks, or an old propane tank made safe.",
            "Nothing galvanized anywhere it gets hot: heated zinc gives off fumes that cause metal fume fever.",
            "No concrete, cinder block or river rock for the fire's own walls: they hold water and can crack or "
            "burst in the heat.",
            "An old propane tank is emptied, its valve taken out, and filled to the brim with water before anything "
            "cuts or drills it: an 'empty' one still holds enough gas to explode.",
            "Tell MIA what you have: \"could I build a rocket stove out of #10 cans\". She says what each part is for."),
            "The wrong metal or block turns a cookstove into a hazard.",
            ("Cutting into a gas tank because it seems empty.",)),
    ), (
        Check("stove_spot_ok", "Choose a spot outdoors on bare ground with 10 ft cleared, and tell MIA", "said"),
        Check("materials_safe", "Gather materials with nothing galvanized and no concrete in the fire, and tell MIA",
              "said"),
    )),
    Stage(2, "Size and cut it", "a feed tube, burn tunnel and riser all one size", (
        Lesson("stove_sizes", "The sizes", (
            "One tube size all the way through: the feed tube, the burn tunnel and the riser the same across, 4 in "
            "for a family's pot.",
            "The burn tunnel about twice the tube long (8 in for a 4 in tube), the riser at least twice the tunnel "
            "(16 in), the feed tube shorter than the riser.",
            "Ask MIA: \"how would I build a rocket stove with a 6 inch tube\" for other sizes."),
            "A tall, hot riser is what pulls the air through and makes it burn clean.",
            ("Making the riser short: it smokes and won't draw.",)),
        Lesson("stove_cutting", "Cutting and joining", (
            "Cut the holes slightly small and open them out; tin snips for cans, a grinder or a hacksaw for a tank.",
            "Cut steel is razor sharp: gloves while cutting, and fold or file the edges.",
            "Eye protection on a grinder, and no grinder sparks near anything that burns."),
            "Most stove-building injuries are hands on cut metal.",
            ("Cutting with bare hands to feel the edge.",)),
    ), (
        Check("tubes_cut", "Cut and fit the feed tube, tunnel and riser to MIA's sizes, and tell her", "said"),
    )),
    Stage(3, "Insulate it and set the pot", "a hot riser and room for the fire to breathe", (
        Lesson("insulating", "Insulating the riser", (
            "Pack round the riser with wood ash, perlite or vermiculite, or a clay and sawdust mix, inside a bigger "
            "can or a ring of bricks.",
            "Never leave the riser bare: the hotter it stays, the harder it draws and the less it smokes."),
            "Insulation is the difference between a rocket stove and a tin can fire.",
            ("Packing it with sand or dirt: they soak up heat instead of keeping it in.",)),
        Lesson("pot_gap", "The pot stand", (
            "A level, steady stand that holds the pot about a quarter of the tube above the riser's top (1 in for a "
            "4 in tube), with that gap all round.",
            "A skirt round the pot (a bigger can with the bottom out) keeps the hot gas against its sides."),
            "Too close and it chokes; too far and the heat goes past the pot.",
            ("A wobbly stand under a pot of boiling water.",)),
    ), (
        Check("insulated", "Insulate the riser and set the pot stand's gap, and tell MIA", "said"),
    )),
    Stage(4, "Light it and boil", "a clean fire and a gallon boiled", (
        Lesson("first_fire", "The first fire", (
            "Dry sticks about a thumb thick, fed in from the top of the feed tube and pushed in as they burn.",
            "Light paper and twigs at the bottom of the riser first to warm it: once it's drawing, the flame is "
            "pulled sideways down the tunnel.",
            "Good burning shows little smoke; a lot means wet wood or too much at once.",
            "A gallon takes about half a pound of dry wood, a third of what an open fire would."),
            "Small, dry fuel fed steadily is the whole trick.",
            ("Leaving it burning unwatched, or lifting it while hot.",)),
    ), (
        Check("first_boil", "Boil a gallon of water on it and tell MIA how many minutes it took", "counted",
              passes_at=1, unit="minutes"),
    )),
)

PROGRAM = register(Program(
    "salvage_rocket", "Build a rocket cookstove", SKILL, "🔥", "From a safe spot and safe materials, through one "
    "tube size cut to MIA's numbers and an insulated riser, to a gallon boiled on a handful of sticks: a salvage "
    "rocket stove, built safely.",
    ("rocket stove", "rocket cookstove", "rocket cook stove", "build a rocket stove", "make a rocket stove",
     "tin can stove", "brick rocket stove", "propane tank stove"), STAGES, plan=(7, 2)))
