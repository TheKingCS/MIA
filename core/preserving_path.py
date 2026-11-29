"""
core.preserving_path
======================

Food preservation, a learning program on core/paths.py's method (DEC-0112; Zac, 2026-11-29: homesteading skills
"structure[d] as missions"): water-bath canning, pressure canning, fermenting and pickling, and drying, freezing and
cold storage. The jar checks pass from the canning shelf (core/canning_shelf.py's `canned` events,
`SOURCES["jars"]`). Canning follows tested recipes only.

Written from: the USDA Complete Guide to Home Canning (2015) and the National Center for Home Food Preservation
(acidity and the 4.6 pH line, headspace, altitude, pressure canner gauges and venting, blanching for the freezer,
jerky temperatures), and extension guides on fermenting and storing produce. Its XP goes to the Preserving skill.
"""

from __future__ import annotations

from core.paths import Check, Lesson, Program, Stage, register

SKILL = "preserving"  # her skill tree's Preserving skill (data/skill_definitions.json)

STAGES: tuple[Stage, ...] = (
    Stage(1, "Water-bath canning", "high-acid food canned safely from tested recipes", (
        Lesson("acid", "Why acid decides the method", (
            "Food at pH 4.6 or below (most fruit, jams, pickles, tomatoes with the lemon juice or citric acid the "
            "recipe adds) can be canned in a boiling-water canner.",
            "Anything less acid (vegetables, beans, meat, soups) can only be canned in a pressure canner.",
            "Use only tested recipes: the USDA guide, the National Center for Home Food Preservation, or a current "
            "Ball book. Never change the amounts of acid, vegetables or thickener."),
            "Botulism grows in sealed low-acid food and can't be seen, smelled or tasted; the method is what stops "
            "it.",
            ("An untested family recipe.", "Adding extra onions or peppers to a salsa recipe.")),
        Lesson("water_bath", "The water bath, step by step", (
            "Jars covered by at least 1 in of water at a full rolling boil before the timing starts.",
            "Leave the headspace the recipe says, wipe the rims clean, new lids, rings fingertip tight.",
            "Add time for your altitude as the recipe's table says.",
            "Let jars sit 12 to 24 hours, then check every seal: a lid that flexes goes in the fridge to eat soon."),
            "Each step is there because skipping it is how jars fail.",
            ("Starting the timer before the water boils.", "Reusing old lids.")),
    ), (
        Check("jars_6", "Put up 6 jars from a tested recipe and log them on the canning shelf", "recorded",
              passes_at=6, unit="jars", source="jars"),
        Check("seals_checked", "Check every seal after 24 hours and tell MIA how many sealed", "said"),
    )),
    Stage(2, "Pressure canning", "low-acid food: vegetables, beans and meat", (
        Lesson("canner", "The pressure canner", (
            "Vent the canner: let steam flow from the open vent for 10 minutes before closing it, or air left inside "
            "lowers the temperature.",
            "Bring it to the recipe's pressure for your altitude, then start timing; if the pressure drops below, "
            "bring it back up and start the time again from zero.",
            "Weighted gauge: 10 lb at 1,000 ft or below, 15 lb above. Dial gauge: 11 lb up to 2,000 ft, more above "
            "by the recipe's table, and tested for accuracy every year (many extension offices do it).",
            "An electric pressure cooker or multicooker (an Instant Pot) is not a pressure canner: it can't be "
            "trusted to hold the temperature, and the USDA advises against canning in one.",
            "Never can pumpkin or squash puree, dairy, or anything thickened with flour, in any canner: there's no "
            "tested way. Can pumpkin in cubes, or freeze the puree.",
            "Never taste a jar you're unsure of: a bulging lid, a broken seal, spurting or an off smell means throw "
            "it away, still closed, where nothing can eat it.",
            "Let it come down to zero on its own; never force it, and wait before opening the lid."),
            "240°F, which only pressure reaches, is what kills botulism spores in low-acid food.",
            ("Water-bathing green beans.", "An untested dial gauge.")),
    ), (
        Check("pressure_batch", "Pressure-can a batch of a low-acid food from a tested recipe and tell MIA how it "
              "sealed", "said"),
    )),
    Stage(3, "Fermenting and pickling", "sauerkraut, brined vegetables and pickles", (
        Lesson("ferment", "Fermenting", (
            "Follow a tested recipe and weigh the vegetables and salt: about 2 to 2.5% salt by weight for sauerkraut; "
            "whole vegetables and cucumbers take the stronger brine their recipe gives.",
            "Keep everything under the brine with a weight; what's above it molds.",
            "Ferment at about 60 to 75°F; taste after a week or two, then move it somewhere cold to slow it.",
            "Fuzzy or colored mold, a slimy texture or an off smell means throw it out."),
            "The right salt and keeping it under brine let the good bacteria win; a tested recipe is what keeps it "
            "safe.",
            ("Guessing the salt instead of weighing.",)),
        Lesson("pickle", "Pickles", (
            "Vinegar pickles for the shelf use vinegar of 5% acidity, in the recipe's ratio; never dilute it more "
            "than it says.",
            "Refrigerator pickles skip the canner but stay in the fridge.",
            "Pickled eggs, fish and meat are refrigerator-only: there's no tested way to keep them at room "
            "temperature, and pickled eggs on the counter have caused botulism.",
            "Use pickling salt (no iodine or anti-caking agents) for clear brine."),
            "The vinegar's acid is what keeps a shelf pickle safe.",
            ("Homemade vinegar of unknown strength in a canning recipe.",)),
    ), (
        Check("ferment_made", "Make a fermented food by weight and tell MIA the salt percentage and how it turned out",
              "said"),
    )),
    Stage(4, "Drying, freezing and cold storage", "the rest of the pantry, kept through the winter", (
        Lesson("freeze_dry", "Freezing and drying", (
            "Blanch most vegetables before freezing (boiling water for the time the guide gives, then ice water): "
            "it stops the enzymes that ruin flavor and color.",
            "Freeze flat in bags with the air pressed out; label what and when.",
            "Dry herbs and fruit in a dehydrator. Jerky: heat the meat to 160°F (poultry 165°F) before drying, as "
            "the USDA advises; if it wasn't, heat the dried strips in a 275°F oven for 10 minutes."),
            "Blanching and the right temperatures are what keep frozen and dried food good and safe.",
            ("Freezing vegetables unblanched.",)),
        Lesson("store", "Cold storage", (
            "Potatoes cured, then dark at 38 to 45°F and humid; onions cured and dry at 32 to 40°F; winter squash "
            "cured warm, then 50 to 55°F and dry; carrots and beets in damp sand at 32 to 40°F.",
            "Only sound, unbruised produce goes into storage; check it monthly and use the soft ones first.",
            "Rotate the pantry: oldest jars to the front, and eat home-canned food within about a year."),
            "Each crop keeps in its own conditions; matched, a harvest lasts until the next.",
            ("Storing apples with potatoes.",)),
    ), (
        Check("winter_store", "Put away a winter's store (canned, frozen, dried or cellared) and tell MIA what's in it",
              "said"),
        Check("jars_50", "Put up 50 more jars, logged on the canning shelf", "recorded", passes_at=50, unit="jars",
              source="jars"),
    )),
)

PROGRAM = register(Program(
    "preserving", "Food preservation", SKILL, "🫙", "Water-bath and pressure canning from tested recipes, fermenting "
    "and pickling, drying, freezing and cold storage: the harvest kept through the winter.",
    ("canning", "food preservation", "preserve food", "preserving", "put food by", "pressure canning", "fermenting",
     "pickling", "can my harvest", "root cellar"), STAGES, plan=(30, 2)))
