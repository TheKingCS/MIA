"""
core.salvage_cellar_path
==========================

Build a root cellar from salvage, a staged build on core/paths.py's method (DEC-0310,
docs/SALVAGE_BUILDS_PLAN.md: staged walkthroughs for the smaller builds). Four stages, each finished by evidence
before the next: choose a dry spot and make the container safe, dig safely to below the frost line, set and cover
it with drainage and a vent, then fill it and keep it through the winter. The numbers are core/root_cellar.py's
(`rig_cellar`: a 55-gallon drum holds about 3 bushels and a 15 cu ft chest freezer about 6, half of each food once
it's layered in straw or sand; each crop's temperature, dampness and months), so each lesson tells him what to ask
her.

Its checks are counted (the cellar's temperature after a week, °F, which passes at 40 or under) or said. The
safety lines are written here, never left to the model: 811 before digging; never digging alone, and never
standing in a hole deeper than his waist without shoring or the sides sloped back; an old freezer's refrigerant
recovered by a certified technician and its latch and lock off so no child is ever shut inside; never in a low spot
where water stands; a screened vent and hardware cloth against rodents; apples and pears kept apart, and onions,
garlic and squash never in one.

Written from: the usual buried-container root cellar practice (a drum or chest freezer set in gravel, its top
mounded with soil and straw), the University of Minnesota and Penn State extension storage tables, OSHA's trenching
rule (protection for a trench 5 ft or deeper, and the advice never to enter an unprotected one alone), and the US
CPSC's warnings on children trapped in old refrigerators and freezers. Its XP goes to the Home Maintenance skill.
"""

from __future__ import annotations

from core.paths import Check, Lesson, Program, Stage, register

SKILL = "home_maintenance"  # her skill tree's Home Maintenance skill (data/skill_definitions.json)

STAGES: tuple[Stage, ...] = (
    Stage(1, "A dry spot and a safe container", "where water won't stand and a container that can't trap anyone", (
        Lesson("cellar_spot", "Where it goes", (
            "High ground or a slope where water never stands after rain, shaded if you can (the north side of a "
            "building or a hill), close enough to reach in snow.",
            "Call 811 (or your country's dig-safe line) a few days before digging, so buried power, gas and water "
            "lines are marked."),
            "A cellar in a wet spot floods, and a sealed drum in wet ground can float up out of the hole.",
            ("Digging where the yard puddles because the soil is soft there.",)),
        Lesson("cellar_container", "The container", (
            "A 55-gallon drum or a plastic trash can that held food or nothing, washed; or an old chest freezer.",
            "An old freezer or fridge: its refrigerant recovered by a certified technician before anything is cut, "
            "and its latch and lock taken off (or the door off) so no child can ever be shut inside. A child shut "
            "in one suffocates.",
            "Tell MIA what you have: \"could I make a root cellar out of an old chest freezer\". She says what it "
            "holds and what comes first."),
            "The container is the cellar; the soil around it is the insulation.",
            ("Leaving an old freezer in the yard with its latch on while you dig.",)),
    ), (
        Check("cellar_spot_ok", "Choose a spot where water never stands, have 811 mark the lines, and tell MIA",
              "said"),
        Check("container_safe", "Make the container safe (a freezer's refrigerant recovered and latch off), and tell "
              "MIA", "said"),
    )),
    Stage(2, "Dig safely", "a hole deep enough for the frost, dug safely", (
        Lesson("frost_depth", "How deep", (
            "The food has to sit below your frost line: look up your county's frost depth (12 in in the warm south, "
            "4 ft or more in the far north).",
            "Bury the container deep enough, or mound soil and straw over its lid until that much cover sits above "
            "the food.",
            "Ask MIA \"could I bury a 55 gallon drum to store potatoes, my frost line is 36 inches\" for yours."),
            "Below the frost, the ground stays cold but never freezes.",
            ("Burying it shallow and losing the crop to the first hard freeze.",)),
        Lesson("safe_digging", "Digging safely", (
            "Never dig alone, and never stand in a hole deeper than your waist without shoring or the sides sloped "
            "back: a cave-in of wet soil weighs like a car and can pin you before you can shout.",
            "Keep the dug soil 2 ft back from the edge, and stay out of the hole after rain.",
            "A drum on its side needs a wider, shallower hole than one standing up, which is safer to dig."),
            "Trench collapses kill people every year in holes not much deeper than a grave.",
            ("Climbing into the hole to square the bottom while nobody's around.",)),
    ), (
        Check("hole_dug", "Dig the hole to depth with someone there and the sides safe, and tell MIA", "said"),
    )),
    Stage(3, "Set and cover it", "drained, vented and covered", (
        Lesson("setting_it", "Setting it in", (
            "Six inches of gravel under it for drainage; a freezer's drain plug left open over the gravel.",
            "A drum on its side, its opening a little above ground and facing away from the wind; a freezer lid-up "
            "at ground level.",
            "A screened vent pipe for air, and hardware cloth round anything a rodent could chew into.",
            "Mound soil and straw over the top, and a bale of straw or foam board over the lid in the deep cold."),
            "Drainage under it and cover over it are what keep it cold and dry enough.",
            ("Sealing it airtight: the crops breathe and need some air.",)),
    ), (
        Check("set_covered", "Set it on gravel, vent and screen it, cover it, and tell MIA", "said"),
    )),
    Stage(4, "Fill it and keep it", "a cellar at temperature, filled and checked", (
        Lesson("filling", "What goes in and how", (
            "Potatoes cured a week or two first, unwashed and in the dark; carrots, beets and turnips unwashed in "
            "damp sand or sawdust, tops cut an inch above the root; cabbage with its outer leaves on.",
            "Apples or pears in a separate container: the gas they give off sprouts potatoes and makes carrots and "
            "cabbage bitter.",
            "Onions, garlic, winter squash and sweet potatoes never go in a root cellar: they want it dry and "
            "warmer.",
            "Store only sound, unbruised crops; check every couple of weeks and take out anything soft or rotting, "
            "since one bad one spreads."),
            "A cellar keeps what goes in sound; it never saves what went in bruised.",
            ("Putting the apples in with the potatoes.",)),
    ), (
        Check("cellar_temp", "After a week covered, read the temperature inside and tell MIA the °F", "counted",
              passes_at=40, unit="°F"),
        Check("filled", "Fill it with sound crops, apples apart, and tell MIA", "said"),
    )),
)

PROGRAM = register(Program(
    "salvage_cellar", "Build a root cellar", SKILL, "🥔", "From a dry spot and a container made safe, through a hole "
    "dug safely below the frost and a drained, vented cover, to a cellar at 40°F or under, filled with sound crops: a "
    "salvage root cellar, built safely.",
    ("root cellar", "build a root cellar", "make a root cellar", "buried freezer root cellar",
     "drum root cellar", "trash can root cellar", "underground food storage"), STAGES, plan=(7, 2)))
