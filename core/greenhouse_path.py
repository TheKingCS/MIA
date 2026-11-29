"""
core.greenhouse_path
======================

Greenhouse growing, a learning program on core/paths.py's method (DEC-0112; Zac, 2026-11-29: "organize ...
gardening skills, greenhouse skills ... structure them as missions and orient the user on how to efficiently progress
and develop"): the climate under cover, growing through the seasons, pests and pollination in a closed space, winter
growing and safe heat, and aquaponics (his homestead system, homestead/). A harvest check passes from what he weighs
in the grow lab or the greenhouse node keeps (`SOURCES["harvest_lb"]`, core/life_milestones.produce_pounds).

Written from: land-grant extension greenhouse and high-tunnel guides (ventilation and temperature, shade, integrated
pest management, pollination), Eliot Coleman, The Winter Harvest Handbook (cold-hardy crops, row cover inside the
house), and extension aquaponics guides (cycling, water quality). Its XP goes to the Greenhouse Management skill.
"""

from __future__ import annotations

from core.paths import Check, Lesson, Program, Stage, register

SKILL = "greenhouse_management"  # her skill tree's Greenhouse Management skill (data/skill_definitions.json)

STAGES: tuple[Stage, ...] = (
    Stage(1, "The climate under cover", "keeping a greenhouse in the range plants grow in", (
        Lesson("heat_vent", "Heat and ventilation", (
            "A closed greenhouse on a sunny day can pass 100°F in an hour, even in winter: open the vents or roll-up "
            "sides once it's about 80 to 85°F inside.",
            "Hang a max/min thermometer at plant height, out of direct sun, and read it every day: the night low and "
            "the day high are what the plants felt.",
            "Close up in the late afternoon to hold the day's heat for the night.",
            "In high summer, 30 to 50% shade cloth keeps leaves from scorching."),
            "More greenhouse crops are lost to heat and stale, wet air than to cold.",
            ("Leaving the vents shut on a cold, sunny morning.", "A thermometer in the sun, which reads high.")),
        Lesson("air_water", "Air, humidity and watering", (
            "Keep air moving with a fan: still, humid air is where mildew and botrytis start.",
            "Water in the morning at the soil, so leaves are dry by night.",
            "Water by feel: push a finger in; water when the top inch is dry, deeply, until it drains."),
            "Wet leaves overnight in still air are the most common cause of disease under cover.",
            ("Watering every evening on a schedule.",)),
    ), (
        Check("week_logged", "Read the max/min thermometer for a week and tell MIA the highs and lows", "said"),
        Check("vent_rule", "Set your venting routine (when you open and close) and tell MIA what it is", "said"),
    )),
    Stage(2, "Growing through the seasons", "starts, succession and stretching the season at both ends", (
        Lesson("starts", "Starts and succession", (
            "Raise your garden's transplants in the greenhouse 6 to 8 weeks before your last frost (the Planner's "
            "dates).",
            "Sow quick crops (lettuce, radish, spinach) every 2 to 3 weeks rather than all at once, for a steady "
            "harvest instead of a glut.",
            "Grow tomatoes, peppers and cucumbers in the warm season and greens in the cool; follow one with the "
            "other in the same bed."),
            "A greenhouse earns its keep when something is always coming off it.",
            ("Planting a whole bed of lettuce on one day.",)),
        Lesson("beds_feed", "Beds and feeding under cover", (
            "Beds under cover get no rain to leach salts: top up with compost each season and water thoroughly now "
            "and then so it drains through.",
            "Rotate crop families between beds, as outside.",
            "Containers dry faster than beds: check them daily in summer."),
            "Soil under cover wears out faster than outside unless it's fed.",
            ("Growing tomatoes in the same bed year after year.",)),
    ), (
        Check("harvest_10", "Bring in 10 lb from the greenhouse or garden, weighed and logged", "recorded",
              passes_at=10, unit="lb", source="harvest_lb"),
        Check("succession", "Sow a crop in succession (three sowings two to three weeks apart) and tell MIA", "said"),
    )),
    Stage(3, "Pests and pollination", "a closed space's pests, found early, and flowers set without bees", (
        Lesson("ipm", "Pests in a closed space", (
            "Hang yellow sticky cards at plant height and look at them weekly: they show aphids, whitefly and fungus "
            "gnats before the plants do.",
            "Check the undersides of leaves, new growth first.",
            "Wash aphids off, remove bad leaves, and bring in beneficial insects (ladybugs, lacewings, parasitic "
            "wasps for whitefly) before reaching for a spray; any spray only one labelled for that pest, as its "
            "label says.",
            "With aquaponics in the same house, spray nothing without checking it's safe for fish: even soap and "
            "pyrethrin sprays kill them."),
            "Pests multiply fast with no rain or predators; caught early, they're a nuisance, not a loss.",
            ("Spraying with beneficial insects released.",)),
        Lesson("pollinate", "Pollination under cover", (
            "Tomatoes and peppers pollinate themselves but need shaking: tap or vibrate the flower trusses at "
            "midday when it's warm and dry.",
            "Squash and cucumbers (unless parthenocarpic) need a bee or your hand: move pollen from a male flower to "
            "the female (the one with a small fruit behind it) with a soft brush.",
            "Open the doors on warm days to let bees in."),
            "No pollination, no fruit: flowers that drop without setting usually weren't pollinated.",
            ("Blaming the plant when it's the pollination.",)),
    ), (
        Check("cards_read", "Read your sticky cards for four weeks and tell MIA what you found", "said"),
        Check("hand_pollinated", "Hand-pollinate a squash or cucumber and see the fruit set", "said"),
    )),
    Stage(4, "Winter growing and safe heat", "greens through the cold and heat that won't hurt you or the plants", (
        Lesson("cold_crops", "Growing through the cold", (
            "Cold-hardy greens (spinach, kale, mache, claytonia, lettuce varieties bred for winter) planted in late "
            "summer and early fall grow slowly but keep through freezes under cover.",
            "Add a layer of row cover over the beds inside the greenhouse on the coldest nights: two layers of cover "
            "are worth several degrees.",
            "Harvest winter greens when they've thawed, never frozen."),
            "Winter harvest is mostly growing done in the fall and kept alive through the cold.",
            ("Sowing winter greens in December, too late to grow before the short days.",)),
        Lesson("heat_safe", "Heat and thermal mass", (
            "Thermal mass (dark water barrels, stone) soaks up the day's heat and gives it back at night.",
            "Any fuel-burning heater must be vented outside and rated for the space: unvented propane or kerosene "
            "makes carbon monoxide and its moisture breeds disease. Put a carbon monoxide alarm in any greenhouse "
            "with a flame.",
            "Electric heaters on a GFCI outlet, with cords and plugs kept off the wet floor."),
            "A heater set up wrong is a danger to you before it's a danger to the plants.",
            ("An unvented heater in a closed greenhouse.",)),
    ), (
        Check("winter_crop", "Grow a crop through a hard freeze and harvest it", "said"),
        Check("harvest_25", "Bring in 25 lb more from the greenhouse or garden, weighed and logged", "recorded",
              passes_at=25, unit="lb",
              source="harvest_lb"),
    )),
    Stage(5, "Aquaponics", "fish and plants feeding each other: the cycle and the water", (
        Lesson("cycle", "The nitrogen cycle", (
            "Fish waste is ammonia; bacteria turn it to nitrite and then nitrate, which the plants take up.",
            "Tap water's chlorine or chloramine kills fish and the bacteria: dechlorinate it (let chlorine gas off "
            "for a day or two; chloramine needs a dechlorinator) before it goes in.",
            "A new system needs those bacteria first: cycle it for 4 to 6 weeks with a small ammonia source, "
            "testing until ammonia and nitrite read near zero and nitrate rises, before adding many fish.",
            "Test ammonia, nitrite, nitrate and pH weekly; keep pH around 6.8 to 7.2, the middle ground fish, plants "
            "and bacteria share."),
            "Nearly every early aquaponics loss is a system that wasn't cycled.",
            ("Stocking fish on the first day.",)),
        Lesson("balance", "Balance and the water", (
            "Feed the fish only what they eat in about five minutes; uneaten food fouls the water.",
            "Keep oxygen up with an air pump, and the water temperature in the range of your fish.",
            "Leafy greens and herbs suit a new system; fruiting crops need a mature one with more nutrients."),
            "Too many fish for the plants, or too much food, is the usual imbalance.",
            ("Overfeeding.",)),
    ), (
        Check("cycled", "Cycle a system (ammonia and nitrite near zero, nitrate rising) and tell MIA the readings",
              "said"),
    )),
)

PROGRAM = register(Program(
    "greenhouse", "Greenhouse growing", SKILL, "🏡", "The climate under cover, growing through the seasons, pests and "
    "pollination, winter greens and safe heat, and aquaponics: a greenhouse that's always producing.",
    ("greenhouse", "grow in a greenhouse", "greenhouse growing", "high tunnel", "hoop house", "aquaponics",
     "grow year round", "winter growing"), STAGES, plan=(15, 5)))
