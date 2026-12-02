"""
core.chickens_path
====================

Backyard chickens, a learning program on core/paths.py's method (DEC-0112; Zac, 2026-11-29: homesteading skills
"structure[d] as missions"): the coop and run, raising chicks, daily care and eggs, and the flock's health through the
year. The egg checks pass from the flock book (core/flock.py, `SOURCES["eggs"]`); the rest are said.

Written from: land-grant extension backyard poultry guides (space per bird, roosts and nest boxes, hardware cloth and
predators, brooding temperatures, layer feed and calcium, lighting and molt, mites and lice, biosecurity). Its XP goes
to the Animal Care skill.
"""

from __future__ import annotations

from core.paths import Check, Lesson, Program, Stage, register

SKILL = "animal_care"  # her skill tree's Animal Care skill (data/skill_definitions.json)

STAGES: tuple[Stage, ...] = (
    Stage(1, "Coop and run", "a home that keeps a flock dry, aired and safe from predators", (
        Lesson("space", "Space, roosts and nests", (
            "Inside the coop about 3 to 4 sq ft a bird; in the run about 8 to 10 sq ft a bird.",
            "8 to 10 in of roost per bird, higher than the nest boxes (or they'll sleep in the nests).",
            "One nest box about 12 in square for every 4 to 5 hens, low and dark.",
            "Ventilation high under the roof, above the birds' heads, so moisture leaves without a draft on them.",
            "Cold: grown hens handle well below freezing (cold-hardy breeds near 0 F and lower) in a dry, draft-free "
            "coop; damp air and drafts bring frostbite, not the cold alone. Skip heat lamps in the coop: they start "
            "fires and the birds can't acclimate. Keep their water from freezing."),
            "Crowded birds peck each other and get sick; a damp coop breeds disease and frostbite.",
            ("Roosts lower than the nest boxes.", "Sealing the coop tight for winter.")),
        Lesson("predators", "Keeping predators out", (
            "Cover every opening with 1/2 in hardware cloth, screwed on with washers, not stapled.",
            "Bury it 12 in down, or lay a 2 ft apron flat around the run, so diggers can't get under.",
            "Use latches a raccoon can't open (a carabiner or two-step latch), and close the coop every night at "
            "dusk."),
            "Raccoons, foxes, dogs and hawks take more backyard birds than anything else, mostly at night.",
            ("Chicken wire as protection: it keeps chickens in, not predators out.",)),
    ), (
        Check("coop_ready", "Build or ready a coop and run to these sizes, hardware cloth on every opening", "said"),
        Check("predator_check", "Walk the coop at dusk and check every opening and latch; tell MIA what you fixed",
              "said"),
    )),
    Stage(2, "Raising chicks", "the brooder through the first weeks to fully feathered", (
        Lesson("brooder", "The brooder", (
            "About 95°F under the heat source the first week, then 5°F less each week until they're feathered "
            "(about 6 weeks) or it matches the outside.",
            "Watch them, not just the thermometer: huddled under the heat is cold, spread to the edges and panting "
            "is hot.",
            "A heat plate is safer than a heat lamp; if you use a lamp, fasten it two ways so it can't fall into the "
            "bedding.",
            "Shallow waterers (marbles or pebbles in the tray so chicks can't drown) and chick starter feed."),
            "Chilling and overheating are the main losses in the first weeks.",
            ("A heat lamp hung by its own cord.",)),
        Lesson("chick_health", "Healthy chicks", (
            "Check vents daily for pasty butt (droppings stuck over the vent) and soak it off with warm water.",
            "Keep bedding dry; change it when it's damp.",
            "Coccidiosis kills chicks: raise them on medicated starter or buy vaccinated chicks, and ask the hatchery "
            "before using both (the medicine can undo the vaccine).",
            "Chicks and hens carry Salmonella even when healthy: wash your hands after handling them or anything in "
            "the brooder, and keep them out of the kitchen.",
            "Move them to the coop once fully feathered and the nights are mild."),
            "Small checks every day catch what kills chicks quickly.",
            ("Moving chicks outside before they're feathered.",)),
    ), (
        Check("chicks_raised", "Raise chicks to fully feathered and tell MIA how many made it", "said"),
    )),
    Stage(3, "Daily care and eggs", "feed, water, light and the eggs, every day", (
        Lesson("feed", "Feed and water", (
            "Chick starter until about 16 to 18 weeks, then a complete layer feed (about 16% protein) once they "
            "start laying or near 18 to 20 weeks.",
            "Oyster shell free-choice on the side for strong shells, and grit if they eat anything but feed (scraps, "
            "forage).",
            "Fresh, clean water every day; in freezing weather, a heated base or swapping waterers morning and "
            "evening.",
            "Scraps and treats no more than about a tenth of what they eat.",
            "How much: a laying hen eats about 1/4 lb (4 oz) of feed a day, more in cold weather; a 50 lb bag feeds "
            "about 6 hens a month."),
            "Layer feed is balanced; too many treats make thin shells and fewer eggs.",
            ("Feeding layer feed to growing chicks: its calcium can harm their kidneys.",)),
        Lesson("eggs", "Eggs", (
            "Collect every day (twice in heat or cold): clean, uncracked eggs keep best.",
            "Unwashed eggs keep on the counter a few weeks; once washed they go in the fridge. Wash only dirty ones, "
            "in water warmer than the egg (cold water pulls germs in through the shell).",
            "Laying slows with fewer than about 14 hours of light and during the fall molt; that's normal.",
            "Log the count in the flock book: it shows a problem (a sick bird, a predator, an egg eater) days before "
            "you'd notice."),
            "The daily count is the flock's health chart.",
            ("Washing eggs you'll keep on the counter: it removes the bloom that protects them.",)),
    ), (
        Check("eggs_100", "Log 100 eggs in the flock book", "recorded", passes_at=100, unit="eggs", source="eggs"),
        Check("routine_set", "Set your morning and dusk routine (feed, water, eggs, shut-in) and tell MIA", "said"),
    )),
    Stage(4, "Health and the flock's year", "spotting trouble early, mites, molt and biosecurity", (
        Lesson("checks", "Health checks", (
            "Once a month, handle each bird: part feathers under the wings and around the vent for mites and lice, "
            "check the feet for bumblefoot (a swollen pad with a dark scab), and the crop and weight.",
            "Red mites hide in roost cracks by day: check with a flashlight after dark.",
            "A bird that's hunched, off its feed or apart from the others gets separated, watched, and seen by a vet "
            "who treats poultry if it doesn't pick up.",
            "Treat only with products labelled for poultry, exactly as the label says (and its egg withdrawal "
            "time)."),
            "Birds hide illness; the monthly handling finds it.",
            ("Treating without reading the egg withdrawal time.",)),
        Lesson("biosecurity", "Biosecurity and new birds", (
            "Keep new birds apart for 30 days before they join the flock.",
            "Wild birds carry avian flu: keep feed and water where they can't reach, covered if you can.",
            "Report sudden deaths of several birds to your state veterinarian or extension office."),
            "Most flock disease comes in with new birds or wild ones.",
            ("Adding new birds straight into the flock.",)),
    ), (
        Check("monthly_check", "Do a monthly health check on every bird and tell MIA what you found", "said"),
        Check("eggs_500", "Log 500 more eggs", "recorded", passes_at=500, unit="eggs", source="eggs"),
    )),
)

PROGRAM = register(Program(
    "chickens", "Backyard chickens", SKILL, "🐔", "A coop and run that keeps them safe, chicks raised, daily care "
    "and eggs, and the flock's health through the year.",
    ("chickens", "backyard chickens", "raise chickens", "keep chickens", "laying hens", "a flock", "chicken keeping",
     "poultry"), STAGES, plan=(15, 7)))
