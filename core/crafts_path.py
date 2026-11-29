"""
core.crafts_path
==================

Homestead crafts, a learning program on core/paths.py's method (DEC-0112; Zac, 2026-11-29: "organize ...
Crafting skills ... structure them as missions"): candles, soap and leather, and making them to sell. The selling
check passes from the workshop's ledger (`SOURCES["sales"]`: sales since the stage opened); a recipe of his own is
kept in Crafting (core/craft_recipes.py), where its materials, builds and profit are counted.

Written from: the Handcrafted Soap and Cosmetic Guild's and soap-making references' lye safety (protection, lye into
water, ventilation, a lye calculator for every recipe, superfat and cure), candle makers' guidance (a double boiler,
the wax's own temperatures, wick testing, never leaving a burning candle), leatherworking basics (veg-tan leather,
saddle stitch, edges), and the US rules for selling soap (FDA: plain soap that only cleans is regulated by the CPSC;
a product claiming to moisturize or treat the skin is a cosmetic or drug under the FDA). Its XP goes to the Crafting
skill.
"""

from __future__ import annotations

from core.paths import Check, Lesson, Program, Stage, register

SKILL = "crafting"  # her skill tree's Crafting skill (data/skill_definitions.json)

STAGES: tuple[Stage, ...] = (
    Stage(1, "Candles", "beeswax and soy candles that burn clean and safely", (
        Lesson("melt_pour", "Melting and pouring", (
            "Melt wax in a pouring pitcher set in a pan of water (a double boiler), never straight on the burner: "
            "wax over direct heat can pass its flash point and catch fire.",
            "Use a thermometer and the wax maker's temperatures for adding fragrance and pouring; never leave melting "
            "wax alone.",
            "Keep a lid and a fire extinguisher (class B) by the stove; never put water on burning wax.",
            "Hold the wick centered with a wick bar while it sets; top up the sink hole once it's cool."),
            "Wax is fuel: it's safe while it's watched and kept off direct heat.",
            ("Melting wax straight in a pot on the burner.", "Water on a wax fire.")),
        Lesson("wick", "Wicks and the test burn", (
            "The wick size comes from the jar's diameter and the wax: start with the wick maker's chart, then test.",
            "Test-burn each new jar and wick for 3 to 4 hours: the melt pool should reach the edge without a tall "
            "flame or smoke.",
            "Trim the wick to about 1/4 in before each burn; burn within sight, away from anything that can catch."),
            "The wick, not the wax, decides whether a candle tunnels, smokes or burns too hot.",
            ("Selling a candle you haven't test-burned.",)),
    ), (
        Check("candle_batch", "Pour a batch of candles and test-burn one; tell MIA the wick and how it burned",
              "said"),
    )),
    Stage(2, "Soap", "cold-process soap made safely from a calculated recipe", (
        Lesson("lye_safe", "Lye, safely", (
            "Lye (sodium hydroxide) burns skin and eyes: goggles, gloves and long sleeves every time, with children "
            "and pets out of the room.",
            "Always add lye to water, never water to lye, in a well-ventilated place: it heats fast and gives off "
            "fumes.",
            "Use stainless steel or heavy plastic marked 5 (PP) or 2 (HDPE), never aluminium, which lye attacks.",
            "Mix lye in stainless steel or the plastics above, never glass (lye etches it, and a hot jar can break).",
            "Lye on the skin: take off what it soaked, rinse with running water for 15 to 20 minutes (never vinegar), "
            "and get medical help for more than a small splash. In the eyes: rinse for 15 minutes and get medical "
            "help. Swallowed: rinse the mouth, don't make them sick, and call poison control or emergency services.",
            "Raw batter and fresh soap stay caustic for a day or two: gloves on through the clean-up."),
            "Lye is the one dangerous ingredient; handled right it's routine.",
            ("Pouring water onto lye.", "An aluminium pot.")),
        Lesson("recipe", "The recipe and the cure", (
            "Run every recipe through a lye calculator by weight, with a superfat of about 5%, so no lye is left in "
            "the bar.",
            "Weigh everything on a scale in grams; never measure by volume.",
            "Mix oils and lye solution to trace, pour into the mould, and unmould after a day or two.",
            "Cure the bars 4 to 6 weeks in an airy place before using or selling them."),
            "A calculated, weighed, cured bar is mild; a guessed one can burn.",
            ("Changing an oil without re-running the calculator.", "Using soap before it's cured.")),
    ), (
        Check("soap_batch", "Make a batch from a lye-calculated recipe and tell MIA its superfat and cure date",
              "said"),
    )),
    Stage(3, "Leather", "cutting, stitching and finishing veg-tan leather", (
        Lesson("cut_stitch", "Cutting and stitching", (
            "Vegetable-tanned leather is the one to tool, shape and burnish; 2 to 4 oz suits wallets, 8 to 10 oz "
            "belts.",
            "Cut with a sharp knife against a steel rule on a cutting board, away from your other hand.",
            "Mark stitch holes with pricking irons, then saddle stitch with two needles on one thread: it holds if "
            "one stitch breaks.",
            "Bevel, sand and burnish the edges (water or gum tragacanth, then rub), and finish with a leather "
            "conditioner or sealer."),
            "Good edges and a saddle stitch are what make leatherwork last and look made.",
            ("A machine-style lock stitch by hand, which unravels when one stitch breaks.",)),
    ), (
        Check("leather_piece", "Make a stitched leather piece (a wallet, a strap, a sheath) and tell MIA", "said"),
    )),
    Stage(4, "Making to sell", "pricing, labels and the rules for what you sell", (
        Lesson("price_sell", "Pricing and selling", (
            "Price from materials plus your time at your rate, then a margin; Crafting keeps each recipe's costs so "
            "MIA can work it out.",
            "Label each product with what it is, what's in it, its weight, and your business's name and address.",
            "In the US, true soap (made mainly from fats and lye, not a detergent or a melt-and-pour base) sold only "
            "as soap is the Consumer Product Safety Commission's; say it moisturizes or deodorizes and it's a cosmetic "
            "under the FDA, and say it heals or treats the skin and it's a drug: check before you claim it.",
            "Candles carry the fire-safety warning (burn within sight, away from things that can catch, out of "
            "reach of children and pets)."),
            "Honest labels and the right price keep the hobby a business and out of trouble.",
            ("Calling a soap \"healing\".", "Pricing by what others charge without counting your own costs.")),
    ), (
        Check("sales_10", "Sell 10 things you made, recorded as sales", "recorded", passes_at=10, unit="sales",
              source="sales"),
    )),
)

PROGRAM = register(Program(
    "crafts", "Homestead crafts", SKILL, "🕯️", "Candles, soap and leather made well and safely, and made to "
    "sell: the crafts a homestead lives on.",
    ("crafting", "crafts", "homestead crafts", "candle making", "make candles", "soap making", "make soap",
     "leatherwork", "leather working", "leathercraft"), STAGES, plan=(30, 2)))
