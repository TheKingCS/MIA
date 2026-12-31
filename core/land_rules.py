"""
core.land_rules
=================

The land's rules of thumb, in code (a land sweep, 2026-12-02: each went to the model). A perennials sweep (2026-12-12) put `PERENNIAL`
after it: a strawberry bed renovated, asparagus planted and picked, rhubarb's leaves (poisonous), its stopping and
its flowers, horseradish (its fumes), artichokes, ginger, cranberries, hardy kiwi and a barren one, pawpaws and
persimmons grown and ripe, mulberries, hazelnuts, walnut trees planted (a side-project sweep, 2026-12-13), black walnuts gathered and juglone, pecans, chestnuts,
gooseberries, currants, honeyberries, serviceberries, sea buckthorn, aronia (not chokecherry), the easiest
perennial vegetables, sunchokes kept in, walking onions and a food forest. A propagation sweep (2026-12-12) put
`PROPAGATE` first: oysters on coffee grounds, white fuzz (mycelium) and what isn't, a still air box, fruiting humidity,
sprouting in a jar, the seeds for it (never nightshades), moldy sprouts, raw sprouts' risk, microgreens (their light,
falling over, harvest and the fastest; growing them is core/crop_growing's), whip and tongue and bud grafting, when to graft, collecting and storing scion
wood, blueberry and willow cuttings, willow water, air layering, dividing rhubarb, raspberry suckers, apple seeds not
true to type (a tree from seed keeps `TREES`'s row); the safety in each answer (`_NEVER_WILD`, `_RAW_SPROUTS`, `_GRAFT_KNIFE`). A tree sweep (2026-12-12)
put `TREES` first: planting a tree, staking, pruning cuts and wound paint, a big branch, stump sprouts,
identifying, growth rates, a windbreak, firewood trees, a hedgerow, coppicing, pollarding, seeds, cuttings, brown
leaves and deer. An aquaponics sweep (2026-12-12) put `AQUA` before `POND`: the nitrogen cycle, fish per gallon,
plants per fish, grow beds, deep water culture, NFT, a bell siphon, ammonia, gasping fish, testing, tilapia's feed,
warmth, harvest and breeding, oxygen, a pump's size and turnover, yellow plants and iron, fish food, black soldier
fly larvae, plants and tomatoes, a power cut and a clean tank, never soap or bleach where fish live (a pond's
aeration and harvest keep the pond sweep's rows). `land_rule` answers by what
his words ask (`RULES`, each needing its own subject): wood ash on the garden, testing the soil's pH, liming it, winter
cover crops and when they go in, grafting (a tree's spacing and years to fruit are core/orchard's), a swale, a pond's depth and
its fish, a greenhouse's size, and keeping the harvest (potatoes, sweet potatoes, squash, roots, apples: each its own
cure and keeping, ahead of the Gardening course's general lesson, core/lesson_answer). The orchard's care (2026-12-11): a fruit tree
that won't fruit, spraying, deer, thinning, fruit for a cold zone, pollinators, a bare-root tree, fire blight, brown
rot, sweet cider and grape cuttings. An orchard sweep two (same day, the first rows): pruning and growing grapes and
their trellis, pruning blueberries, elderberries, figs and their cuttings, currant cuttings, pears and picking them,
cherries, a lemon indoors, planting a fruit tree, early drop, rootstocks, rabbits and voles, dormant oil, apple scab,
birds on berries, watering and feeding trees, and starting an orchard. A fencing and pasture sweep (same day, the
first rows): rotational grazing, reseeding and mowing a pasture, thistles and weeds, frost seeding, a pasture's lime
and fertilizer, clearing brush and removing a stump. A lawn and yard sweep (same day, `LAWN`, checked first):
feeding, mowing and watering a lawn, crabgrass, dandelions, bare spots, grass for shade, aerating, thatch, a yellow
lawn, moss, grubs, weeds in gravel, edging, pruning shrubs and hedges, cutting a branch, planting trees and their depth,
mulch (never a volcano), grass seed, clippings, clover, leveling, a muddy yard, deer, a wildflower meadow, a rain
garden, raking and composting leaves.
A pond sweep (same day, `POND`, checked before them): what fish to stock and when, algae and green water, muddy
water, a fish kill, aerating a pond, feeding fish, raising catfish, tilapia, trout, crawfish and koi, aquaponics and
its fish, testing water, weeds, cattails and grass carp, a leak, liners, winter ice, herons, a stock tank pond,
swimming, an overflow pipe, duckweed, fertilizing, a pond's size and building one, and harvesting fish.
A field crop sweep (same day, `FIELD`, after the pond's): hay dried before baling, a hay fire, storing hay, bales
an acre, grass hay against alfalfa, moldy hay, haylage and silage, field corn and its nitrogen, wheat, oats and
barley, harvesting, threshing and winnowing by hand, sorghum, buckwheat, flax, popcorn, alfalfa and hemp, cover crops,
crop rotation, storing grain and weevils, no-till, a broadcast seeder, a grain drill and grain moisture.
A land and starting sweep (2026-12-12) puts `BUYING` first: what to check buying land, a perc test, mineral rights,
easements (and conservation ones), a survey, zoning, floods, water rights, deed restrictions, raw land, financing and
owner financing, a driveway's and power's cost (`_us_dollars`: US figures marked as such abroad), the first things
on a new homestead, its layout and permaculture zones, an acre, the hardest part, a full-time job, money from it and
land without restrictions.

Usual figures, said as such; a soil test, his county extension office and a tree's own rootstock come first. Read
only.
A tree and shrub sweep (2026-12-13) puts `SHRUBS` first: boxwoods, hydrangeas, roses, lilacs, crepe myrtles,
overgrown bushes, summer leaf drop, a dying tree, small trees and roots, distance from the house, fast shade and
privacy trees, arborvitae, moving and planting shrubs, feeding and wrapping trees, a split trunk, fungus, bagworms,
ivy, felling a small tree, wound paint and weeping willows.
A forty-second mixed sweep (2026-12-15) put at `ORCHARD`'s head blueberries that won't produce, rotting grapes,
black knot, a tree oozing sap, a young tree that died, yellow citrus leaves, a branch broken by fruit and a graft
that didn't take, and widened the older rows for chewed bark, a leaning young tree and apple scab.
"""

from __future__ import annotations

import re
from typing import Optional

from core.logger import get_logger

log = get_logger(__name__)

# (what his words ask, the answer), checked in order; each needs its own subject
# the farm pond and raising fish (a pond sweep, 2026-12-11: each went to the model), checked before LAWN; a pond's
# depth and its stocking numbers stay RULES' older rows

def _us_dollars(text: str):
    """Pure logic but for his country. An answer with US dollar figures: as written in the US, else each "$" written
    "US$" with a note that the figures are American, never his own sign on a US figure (core/buying_prices' rule)."""
    def say(context) -> str:
        """The US figures, said for where he is."""
        from core.region import country_of

        try:
            us = country_of(context) == "US"
        except Exception:  # noqa: BLE001  no settings: the default region's
            us = True
        return text if us else text.replace("$", "US$") + " (Typical US figures; ask locally for yours.)"
    return say


# Buying land and starting out, checked first (a land and starting sweep, 2026-12-12: 31 of 40 land and start-up
# questions went to the model). Rules vary by place: each says whose office has the answer.
BUYING = (
    (r"\b(?:look|check)\w* for\b[^?]*\bbuy\w*\b[^?]*\b(?:land|property|acreage|homestead)\b|\bbuy\w*\b[^?]*\b(?:land|"
     r"acreage)\b[^?]*\b(?:look for|check|watch out)\b|\bland buying checklist\b",
     "Buying land, what to check before you sign: water (a well's depth and yield nearby, water rights, a spring or "
     "creek), the soil (a soil map and a perc test for a septic), legal access by a recorded easement or a public "
     "road, a survey with marked corners, zoning and deed restrictions (animals, buildings, living in an RV while you "
     "build), flood zone, power's distance, the road in winter, property taxes, mineral and timber rights, and the "
     "neighbors' uses. Walk it in the wet season, and make the offer depend on the perc test, survey and title."),
    (r"\bperc(?:olation)? tests?\b",
     _us_dollars("A perc (percolation) test measures how fast water soaks into the soil where a septic drain field would go: holes "
     "are dug, soaked, and the water's drop timed. Too slow (clay) or too fast (gravel over rock) and a standard septic "
     "won't be permitted, or needs a costly mound or engineered system. It's done by a licensed tester or the health "
     "department, about $500 to $2,000 with the permit. On raw land with no sewer, make the purchase depend on it.")),
    (r"\bmineral rights?\b",
     "Mineral rights are the right to what's under the land (oil, gas, coal, gravel, metals). In parts of the US they "
     "can be sold apart from the surface, so the owner of them may be able to drill or mine with access across your "
     "land. Ask the title company to search them, and whether they were \"severed\" from the surface; buying land "
     "with them is worth more where drilling happens. Elsewhere the state often owns them."),
    (r"\bconservation easements?\b",
     "A conservation easement is a permanent legal limit on how land can be used, given or sold by an owner to a land "
     "trust or the government to protect it (often no subdividing and limited new building), usually for a tax benefit. "
     "It stays with the land forever, so read its terms before buying land under one: farming and a home are often "
     "allowed, but not always where you'd put them."),
    (r"\bwhat(?:'s| is| are)\b[^?]*\beasements?\b|\beasements?\b[^?]*\b(?:mean|work)\b",
     "An easement is someone's right to use part of your land for a purpose: a neighbor's driveway across it, power "
     "or pipeline lines, a utility's right of way. It stays with the land when it sells. Check the title search and "
     "survey for every recorded easement before buying, and make sure the land you're buying has its own recorded, "
     "legal access to a public road: landlocked land without one is hard to build on, finance or sell."),
    (r"\b(?:land )?surveys?\b[^?]*\b(?:what|need|why)\b|\bwhat(?:'s| is) (?:a )?(?:land |property |boundary )?survey\b",
     _us_dollars("A land survey by a licensed surveyor marks the property's corners and lines on the ground and shows them on a "
     "map, with easements, encroachments (a neighbor's fence or shed over the line) and the true acreage. Get a new one "
     "before buying rural land, about $500 to $3,000 or more by size and terrain: old fences are often not the line.")),
    (r"\bzon(?:ing|ed)\b[^?]*\b(?:land|property|check|allow\w*|animals?|chickens?)\b|\b(?:check|find|look up)\b[^?]*\bzoning\b",
     "Checking zoning: call or visit the county (or city) planning and zoning office with the parcel number, or look "
     "it up on the county's GIS map online. Ask what the zone allows: homes, animals (and how many), outbuildings, "
     "living in an RV or tiny house, a farm stand or home business, minimum lot size, and setbacks. Get answers in "
     "writing. Also read the deed and any HOA covenants, which can be stricter than zoning."),
    (r"\bflood\w*\b[^?]*\b(?:land|property|lot|acreage)\b|\b(?:land|property)\b[^?]*\bflood\w*\b|\bflood ?zones?\b",
     "Checking if land floods: look it up on FEMA's Flood Map Service Center by address (in the US), or your "
     "region's flood maps; ask the county and the neighbors; and walk it after heavy rain and in spring. Signs: debris "
     "lines on trees and fences, silt, sedge and cattails in low spots, a creek's high banks. Building in a mapped "
     "flood zone needs flood insurance with a mortgage and can limit where you build."),
    (r"\bwater rights?\b",
     "Water rights decide who may use a creek, spring, pond or groundwater. In the eastern US, owners along water "
     "usually may use it reasonably (riparian rights); in the West, it's first in time, first in right: a creek on "
     "the land may already belong to someone else's older right, and wells can need a permit. Check with the state's "
     "water resources office and the title search before buying. Rainwater collection is limited in a few states."),
    (r"\bdeed restrictions?\b|\b(?:covenants?|ccrs?|cc&rs?)\b[^?]*\b(?:land|property|what)\b",
     "A deed restriction (covenant) is a rule written into the deed that binds every owner after: no mobile homes, a "
     "minimum house size, no livestock or commercial use, fences of a certain kind. It can be stricter than zoning, "
     "and an HOA can enforce its own. Read the deed and the title report before buying; the title company can pull "
     "every recorded restriction."),
    (r"\b(?:should|is it (?:smart|wise|good) to)\b[^?]*\bbuy\b[^?]*\braw land\b|\braw land\b[^?]*\b(?:pros?|cons?|worth|good idea)\b",
     "Raw land is cheaper to buy, but everything costs extra: a driveway, power, a well, a septic, clearing, and a "
     "home, often as much again as the land, and loans for it are harder to get (bigger down payments, shorter terms). "
     "It's a good fit if you have time, cash or skills to build, and it lets you set it up your way. Land with a "
     "house, well and septic is usually cheaper in the end. Check access, water, perc and zoning first."),
    (r"\bfinanc\w*\b[^?]*\b(?:land|acreage|property|farm)\b|\b(?:land|farm) loans?\b",
     "Financing land: most banks want 20 to 50% down for raw land and shorter terms than a house; local banks and "
     "credit unions know rural land best. Other routes: a Farm Credit lender (rural land, farms), a USDA Farm Service "
     "Agency loan for beginning farmers, owner financing from the seller, or a construction loan once there's a "
     "plan to build. Paying cash for a small piece and building as you go keeps you out of debt."),
    (r"\bowner financ\w*\b|\bseller financ\w*\b",
     "Owner (seller) financing: the seller acts as the bank, you pay them monthly at an agreed rate and term, often "
     "with a smaller down payment and no bank's approval. Use a real estate attorney to write it, record the deed "
     "and note properly, and get a title search and survey anyway. Watch for a balloon payment, high rates, and a "
     "\"contract for deed\" where you don't own it until the last payment."),
    (r"\bdriveway\b[^?]*\b(?:cost|price|how much)\b|\b(?:cost|how much)\b[^?]*\bdriveway\b",
     _us_dollars("A gravel driveway in the country runs about $15 to $50 a linear foot built (clearing, a base of large stone, "
     "then crusher run on top, ditching and a culvert where it crosses a ditch, $500 to $3,000), more on slopes or "
     "soft ground. A permit for the road entrance is often needed. A rough figure: a quarter-mile drive, $20,000 to "
     "$65,000. Ask \"how much gravel for a driveway?\" for the stone.")),
    (r"\b(?:run|bring|get)\w*\b[^?]*\b(?:power|electric\w*)\b[^?]*\bto\b[^?]*\b(?:land|property|lot|acreage|site)\b|"
     r"\b(?:cost|how much)\b[^?]*\b(?:power|electric\w*)\b[^?]*\b(?:land|property|lot|acreage)\b",
     _us_dollars("Running power to land: call the electric co-op or utility first; they quote it. Roughly $10,000 to $30,000 "
     "for a few hundred feet, $15 to $50 or more a foot farther, more for underground; a new pole and transformer "
     "add more. Some co-ops pay for the first few hundred feet. Far from the line, off-grid solar can cost less: ask "
     "\"what does going off grid cost?\".")),
    (r"\bwhat (?:should|do) (?:i|we) do first\b[^?]*\b(?:homestead|land|farm|property)\b|\bfirst (?:year|steps?|things?)\b"
     r"[^?]*\b(?:homestead\w*|new land|new farm)\b",
     "On a new homestead, in order: watch the land through a season before big changes (sun, water, wind, wet spots, "
     "frost); set up water, a place to live and access; start a small garden and a few laying hens near the house; "
     "fence before animals; plant fruit trees early (they take years). One new thing at a time, finished before the "
     "next. Keep a notebook of what you see and what it cost."),
    (r"\b(?:plan|design|lay)\w*\b[^?]*\bhomestead\b[^?]*\b(?:layout|plan|out)\b|\bhomestead layout\b",
     "Laying out a homestead: what you visit daily goes closest to the house (the kitchen garden, herbs, hens, "
     "compost), weekly ones farther (the orchard, small livestock, the barn), and the pasture, woodlot and wild areas "
     "farthest. Keep the paths short between them, water by gravity where you can, buildings out of low frost pockets, "
     "the garden in full sun, and the barn downhill and downwind of the house and well (100 ft from the well at "
     "least). Draw it on a map before building."),
    (r"\bpermaculture zon\w*\b|\bpermaculture zones?\b",
     "Permaculture zones lay a homestead out by how often you go there: zone 0 the house; zone 1 daily (herbs, salad "
     "greens, seedlings) by the door; zone 2 near (the orchard, hens, compost, perennials); zone 3 the main crops and "
     "pasture; zone 4 semi-wild (woodlot, foraging); zone 5 left wild. The point is fewer steps for the work you do "
     "most."),
    (r"\bhomestead\w*\b[^?]*\b(?:one|1|an|half an?|1/2|two|2) acres?\b|\b(?:one|1|an) acre\b[^?]*\bhomestead\w*\b",
     "Homesteading on an acre is very doable: a big garden (a quarter acre feeds a family much of the year), a dozen "
     "hens, a few fruit trees and berries, bees, rabbits or meat birds, even 2 dwarf goats where zoning allows. What "
     "it won't do is pasture a cow or grow your hay and grain: those you buy. Check the zoning for animals first."),
    (r"\bhardest part\b[^?]*\bhomestead\w*\b|\bhomestead\w*\b[^?]*\b(?:hard|hardest|difficult|challeng\w*)\b",
     "The hardest parts of homesteading, by those who do it: the time (animals need care every day, twice, in all "
     "weather, so trips need a sitter), doing too much at once, money (it saves on food but rarely earns much early), "
     "losses (animals die, crops fail), and the physical work. What helps: start small, add one thing a year, keep "
     "records, and find neighbors and a mentor."),
    (r"\bhomestead\w*\b[^?]*\b(?:full[- ]time job|working full[- ]time|a (?:day )?job|while working)\b|\b(?:full[- ]time job|working full[- ]time)\b[^?]*\bhomestead\w*\b",
     "Homesteading around a full-time job: pick what runs itself between chores, morning and evening: hens with an "
     "automatic door and big feeders and waterers, a garden on drip irrigation with a timer and deep mulch, fruit "
     "trees and perennials, meat birds in a short batch. Leave daily milking and big projects for later. Batch the "
     "weekend work, and keep a simple chore list."),
    (r"\b(?:make|making|earn)\b[^?]*\bmoney\b[^?]*\bhomestead\w*\b|\bhomestead\w*\b[^?]*\b(?:income|make money|profit)\b",
     "Money from a homestead usually comes from a few small streams, not one: eggs, meat birds, a farm stand, "
     "baked goods or jams under cottage food law, plants and seedlings, honey, firewood, crafts, classes, or a "
     "skill (welding, small engines, sawmilling). Start with what you already make well and what neighbors ask for, "
     "track every cost, and price for your time. Ask \"what are the best bets for my homestead?\" for the figures."),
    (r"\bfind\w*\b[^?]*\bland\b[^?]*\b(?:no|without|few)\b[^?]*\b(?:restrictions?|zoning|codes?)\b|\bunrestricted land\b",
     "Land with few restrictions is usually rural, outside city limits and HOAs, in counties with little or no zoning "
     "(parts of the rural South, Missouri, Arkansas, Texas and the Mountain West, for example). Search listings for "
     "\"unrestricted\" or \"no HOA\", then confirm with the county planning office and read the deed: an ad's word "
     "isn't enough. Building and septic codes usually still apply, even with no zoning."),
)

# fish and plants on one water (an aquaponics sweep, 2026-12-12: 24 of 40 went to the model, and "what to do if the
# power goes out in aquaponics?" got the fridge's answer); checked before `POND`. The greenhouse course's lessons
# (cycling, pH, feeding) answer theirs first. Never soap or bleach where fish live.
AQUA = (
    # an eighty-fourth mixed day (2026-12-15): aquaponics and raising fish said as they are, each went to the model
    # an eighty-fourth mixed day (2026-12-15): a bell siphon that won't start or won't stop, said as it is
    (r"\bbell siphon\b[^?]*\b(?:won'?t|doesn'?t|isn'?t|not) (?:start\w*|kick\w* in|trigger\w*|drain\w*|prim\w*)\b",
     "A bell siphon that won't start: the water trickles over the standpipe instead of rushing, so there's too little "
     "flow. Turn the pump up, or add a funnel or a reducer at the standpipe's top so the water falls in a rush and "
     "seals it; check the bell's cap is airtight. Too much flow can also stop it, by keeping the water just level."),
    (r"\bbell siphon\b[^?]*\b(?:won'?t|doesn'?t|isn'?t|not|never) (?:stop\w*|break\w*|shut off|end\w*)\b|"
     r"\bbell siphon\b[^?]*\bruns? (?:constantly|all the time|nonstop)\b",
     "A bell siphon that won't stop: the pump fills the bed as fast as the siphon drains it, or air can't get in to "
     "break it. Turn the flow down, clear media and roots from the notches at the bell's base, and make sure the "
     "notches sit above the drain's water so air reaches them; a small hole or snorkel tube near the bell's base helps."),
    (r"\bnitrites?\b[^?]*\b(?:spik\w*|high|up|rising|climbing)\b|\b(?:high|spiking) nitrites?\b",
     "Nitrite spiking: the bacteria that turn nitrite into nitrate haven't caught up (a new system, or after "
     "overfeeding or a fish dying). Feed little or nothing for 2 or 3 days, change a third of the water with "
     "dechlorinated water, and test daily until it's back to 0. If the fish are struggling, a little non-iodized salt "
     "(about 1 lb per 120 gallons) stops nitrite getting into their blood; most plants take that much."),
    (r"^(?!.*\bponds?\b).*\b(?:fish|tilapia|catfish|trout|perch|bluegill|koi|goldfish|bass|crappie)\b[^?]*\b(?:stopped eating|won'?t eat|not eating|isn'?t eating|aren'?t eating|off (?:their|its) feed)\b",
     "Fish that stopped eating: check the water first. Too cold is the usual one (tilapia stop eating below about "
     "68 F, catfish below 60 F), then ammonia or nitrite up, or low oxygen. Stress after handling or a new tank puts "
     "them off for a few days, and a tilapia female holding eggs in her mouth won't eat. Scoop out food they leave, "
     "so it doesn't foul the water."),
    (r"\b(?:grow|media) beds?\b[^?]*\b(?:flood\w*|overflow\w*|won'?t drain|not draining|isn'?t draining)\b",
     "A grow bed flooding: the water's coming in faster than it drains. Look at the siphon or standpipe first: roots "
     "or gravel in the media guard, or a clogged drain; clear it. If the pump pushes more than the siphon can drain, "
     "turn the flow down. Watch the fish tank's level meanwhile: a bed overflowing onto the floor can pump the tank "
     "low, so turn the pump off if it drops."),
    (r"^(?!.*\bponds?\b).*\b(?:fish|tilapia|catfish|trout|perch|bluegill|koi|goldfish|bass|crappie)\b[^?]*\bwhite spots?\b|\bich\b(?![^?]*\b(?:itch|ichi)\w*\b)",
     "White spots like salt grains on fish: ich, a parasite. In aquaponics never use copper or most fish medicines: "
     "they kill the bacteria and end up in your food. Instead, raise the water slowly to about 86 F for 10 days if "
     "the fish can take it (tilapia and catfish can, trout can't), add salt at about 1 lb per 120 gallons, and vacuum "
     "the bottom; the parasite dies off the fish."),
    (r"^(?!.*\bponds?\b).*\b(?:fish|tilapia|catfish|trout|perch|bluegill|koi|goldfish|bass|crappie)\b[^?]*\b(?:dying|keep dying|died|are dead|dead)\b",
     "Fish dying: net out the dead ones now, and test the water: ammonia, nitrite, pH and temperature, and look for "
     "low oxygen (fish at the surface at dawn). Fix what's off: aerate, feed nothing for a day or two, and change a "
     "third of the water. Look at the dead ones for sores, white spots or ragged fins. One a month is normal; several "
     "a day is the water."),
    (r"\bpump\b[^?]*\b(?:sump tank|fish tank|aquaponics?|grow bed)\b[^?]*\b(?:stopped|died|quit|isn'?t working|not working)\b|"
     r"\baquaponics? pump\b[^?]*\b(?:stopped|died|quit|isn'?t working|not working)\b",
     "The aquaponics pump stopped: keep air in the fish tank first (an air pump, or a battery bubbler). Then check "
     "the power and the GFCI, and pull the pump to clear its intake and impeller of roots, snails and grit. Fish "
     "with air are fine for hours; the beds dry out first, so hand water them if it's a long fix."),
    (r"^(?!.*\b(?:fillets?|cook\w*|plate|dinner|eat|served|fry|fried)\b).*\b(?:fish tank|fish|aquaponics?|tilapia)\b[^?]*\btoo cold\b|\bwater\b[^?]*\btoo cold\b[^?]*\b(?:fish|tilapia)\b",
     "A fish tank too cold: it depends on the fish. Tilapia stop growing below about 70 F and die near 50 F; catfish "
     "slow below 60 F; trout, perch and bluegill are fine cold. Warm it with titanium aquarium heaters (about 3 to 5 "
     "watts a gallon), cover the tank, and wrap or insulate it; a greenhouse helps most."),
    (r"\b(?:fin rot|ragged fins|torn fins|fins? (?:are |is )?(?:rotting|frayed|ragged))\b",
     "Fin rot: a bacterial infection, almost always from poor water or a bite. Test the water and change a third of it, "
     "add salt at about 1 lb per 120 gallons, and look for a fin-nipper or sharp edges. Fins grow back once the water's "
     "right. Antibiotics only in a separate hospital tank, never in an aquaponics system."),
    (r"^(?!.*\b(?:boil\w*|pot|pan|beans|well|faucet|tap|toilet|washer|dishwasher|bath|tub|pool|hot tub|spa|soap)\b).*"
     r"\b(?:water|tank|fish tank)\b[^?]*\b(?:foamy|foaming|foam|bubbles won'?t pop)\b",
     "Foam on a fish tank that lingers is protein: too much feed, a dead fish somewhere, or a lot of waste. Look for "
     "and remove anything dead, feed less, and change a third of the water. Foam where water splashes in that pops "
     "within seconds is just the splash."),
    (r"^(?!.*\bponds?\b).*\b(?:fish|tilapia|catfish|trout|perch|bluegill|koi|goldfish|bass|crappie)\b[^?]*\bjump\w* out\b",
     "Fish jumping out: put a net or lid over the tank, which also keeps herons and cats off. A lot of jumping can mean "
     "the water's off (low oxygen or ammonia up): test it."),
    (r"\btrout\b[^?]*\b(?:too warm|too hot|overheating)\b(?![^?]*\b(?:oven|pan|grill|smoker|cook\w*|plate)\b)",
     "Trout too warm: they need water below about 65 F, stress above 70 F and can die near 75 F, because warm water "
     "holds little oxygen. Add aeration now, shade the tank, add cool water slowly, and stop feeding until it's "
     "cooler. A summer system in a warm spot suits tilapia better."),
    (r"^(?!.*\bponds?\b).*\b(?:fish|tilapia|catfish|trout|perch|bluegill|koi|goldfish|bass|crappie)\b[^?]*\b(?:floating sideways|floating upside down|on (?:its|their) sides?|swimming sideways|can'?t stay upright)\b",
     "A fish floating sideways: one fish is often its swim bladder: move it to a bucket or a net in the tank, and skip "
     "feeding 2 or 3 days. Several at once is the water: test ammonia, nitrite and oxygen and aerate now."),
    (r"\bfish (?:food|feed|pellets)\b[^?]*\b(?:moldy|mouldy|mold|clumpy|wet)\b",
     "Moldy fish food goes out: molds can make toxins that harm fish. Keep feed cool, dry and sealed, and buy only "
     "what they'll eat in about 3 months, since the vitamins fade."),
    (r"\b(?:fry|fingerlings|babies|baby fish)\b[^?]*\b(?:eaten|being eaten|disappearing)\b",
     "Fry being eaten: adults eat them. Move fry to a separate tank or a breeder net, or give them thick plants and "
     "hiding places. With tilapia, catch the female holding eggs in her mouth and let her release them apart."),
    (r"^(?!.*\b(?:mattress|tires?|bike|bicycle|ball|pool float|compressor)\b).*\bair pump\b[^?]*\b(?:died|dead|stopped|quit|broke|"
     r"isn'?t working|not working)\b",
     "The air pump died: oxygen matters most, so fix it today. Meanwhile, lower the fish tank's level a little so the "
     "return water splashes in, feed nothing, and keep a battery bubbler for next time."),
    (r"\b(?:fish tank|tank water|aquarium)\b[^?]*\bcloudy\b",
     "A cloudy fish tank: white is a bacterial bloom (a new tank or too much feed), green is algae (light), brown is "
     "fine solids or tannins. Feed less, don't do a big water change on a white bloom, and filter the solids out; it "
     "clears in days once the cause stops."),
    (r"\bcrayfish\b[^?]*\b(?:escap\w*|getting out|climbing out|leaving)\b",
     "Crayfish escaping: they climb hoses, cords and rough walls, mostly at night. Screen or lid the tank, keep the "
     "sides smooth above the water, and take away anything they can climb. Many leaving at once means the water's off."),
    (r"^(?!.*\bponds?\b).*\b(?:bluegill|perch|catfish|tilapia|fish)\b[^?]*\b(?:aren'?t growing|not growing|won'?t grow|stunted|stay small)\b",
     "Fish that aren't growing: usually too many for the food, water too cold, or a low-protein feed. Thin them out "
     "(eat the extras), feed a 32% protein pellet or more, as much as they clean up in 5 minutes, and keep the water "
     "in their growing range."),
    (r"\bph\b[^?]*\b(?:keeps? (?:dropping|falling|going down)|dropping|crash\w*)\b[^?]*\b(?:aquaponics?|fish tank|fish|system)\b|"
     r"\b(?:aquaponics?|fish tank)\b[^?]*\bph\b[^?]*\b(?:keeps? (?:dropping|falling|going down)|dropping|crash\w*)\b",
     "pH dropping in aquaponics is normal: the bacteria make acid as they work. Buffer in small steps, alternating "
     "calcium carbonate (crushed oyster shell or garden lime) and potassium bicarbonate, aiming for 6.8 to 7.0, and "
     "never move it more than about 0.2 a day."),
    (r"\bworms?\b[^?]*\b(?:grow|media) beds?\b[^?]*\b(?:died|dying|dead|gone)\b|\b(?:grow|media) beds?\b[^?]*\bworms?\b[^?]*\b(?:died|dying|dead)\b",
     "Worms dying in a grow bed: they drown where the bed never drains or goes airless, or cook in a hot bed. Keep the "
     "flood and drain working so the bed breathes, shade it in summer, and add more red wigglers to the top layer; "
     "they live on the solids and the roots."),
    (r"\bduckweed\b[^?]*\b(?:took over|taking over|everywhere|too much|covering)\b",
     "Duckweed taking over: skim it out with a net and feed it to the fish, chickens or ducks (it's rich in protein), "
     "and grow it on purpose in a separate tub. In the fish tank a thin layer is fine; a thick mat cuts light and "
     "oxygen."),
    (r"\b(?:grow|media) beds?\b[^?]*\b(?:clogged|full|packed|choked)\b[^?]*\broots?\b",
     "A media bed clogged with roots: pull the old root mats when you harvest, a section at a time, and let the worms "
     "and bacteria break down what's left. A bed with dead, smelly spots needs that patch dug out and rinsed."),
    (r"\b(?:rafts?|raft beds?|dwc)\b[^?]*\balgae\b",
     "Algae in raft beds: light is reaching the water. Cover every gap, put lids in empty net pot holes and make the "
     "rafts opaque. Algae steals nutrients and oxygen and clogs the pumps."),
    (r"\bnitrogen cycle\b",
     "The nitrogen cycle in aquaponics: fish give off ammonia (toxic to them); bacteria living on every wet surface turn "
     "it into nitrite (also toxic), and other bacteria turn that into nitrate, which plants take up as food. Cycling a "
     "new system means growing those bacteria first, 4 to 6 weeks, before stocking many fish. Test ammonia, nitrite "
     "and nitrate weekly while it settles."),
    (r"\b(?:how many|how much)\b[^?]*\bfish\b[^?]*\b(?:per|a|each) (?:gallon|liter|litre)\b|\bstocking density\b",
     "Fish per gallon in aquaponics: start light, about 1 lb of grown fish for every 5 to 10 gallons of tank (1 per 10 "
     "while you learn). So a 275-gallon tote tank grows about 25 to 50 lb of fish at harvest, which means far fewer "
     "fingerlings than people stock. More fish need more filtration and aeration; too many is the commonest way to "
     "lose them."),
    (r"\b(?:how many|ratio)\b[^?]*\bplants?\b[^?]*\bfish\b|\bfish to plants?\b|\bgrow bed\b[^?]*\bratio\b",
     "Balancing plants and fish: the simple rule is grow bed volume about equal to fish tank volume (1:1, up to 2:1 "
     "once it's running). Finer: about 40 to 50 grams of fish feed a day for each square yard of leafy greens, 50 to 80 "
     "for fruiting plants like tomatoes. Rising nitrate means room for more plants; yellowing plants, more fish or "
     "feed."),
    (r"\bwhat(?:'s| is)\b[^?]*\b(?:grow bed|media bed)\b|\bmedia bed\b",
     "A grow bed (media bed) is a container of gravel, expanded clay or lava rock that the fish water floods and drains "
     "through. Plants root in it and the media is home to the bacteria and the filter that catches solids. 10 to 12 "
     "in deep, flooded and drained by a timer or a bell siphon. The simplest, most forgiving kind of aquaponics."),
    (r"\bdeep water culture\b|\bdwc\b|\braft (?:system|beds?|aquaponics)\b",
     "Deep water culture (rafts): plants sit in holes in foam rafts floating on long troughs of fish water, roots "
     "hanging in it, with air stones bubbling below. Great for lettuce and leafy greens, and used by commercial "
     "growers. It needs a separate filter to take out solids and grow bacteria, since there's no media."),
    (r"\bnft\b|\bnutrient film\b",
     "NFT (nutrient film technique): plants sit in holes along gently sloped channels or pipes, and a thin stream of "
     "fish water runs past their roots and back to the tank. Good for lettuce, herbs and strawberries; light, and "
     "easy to harvest. It needs a good solids filter, and if the pump stops the roots dry fast."),
    (r"\bbell siphons?\b|\bauto[- ]?siphon\b",
     "A bell siphon drains a grow bed on its own once it fills, then stops, so the bed floods and drains without a "
     "timer. A standpipe through the bed's bottom, a wider capped pipe (the bell) over it with notches at its base, "
     "and a media guard around that. Water rises until it tops the standpipe, the falling water pulls a siphon and "
     "empties the bed, and air through the notches breaks it. The pump's flow has to be enough to start it and "
     "less than it drains; tune the standpipe height and the inflow."),
    (r"\bammonia\b[^?]*\b(?:toxic\w*|poison\w*|level|high|spike)\b|\b(?:toxic\w*|high)\b[^?]*\bammonia\b",
     "Ammonia is fish waste, and it burns their gills: above about 1 ppm fish suffer, worse in warm water and high pH. "
     "Signs: gasping at the surface, red gills, lying on the bottom, not eating. Act: stop feeding, change a third of "
     "the water with dechlorinated water of the same temperature, add aeration, and find why (overfeeding, a dead "
     "fish, too many fish, a new system not cycled)."),
    (r"\bfish\b[^?]*\bgasp\w*\b|\bgasp\w*\b[^?]*\bfish\b|\bfish\b[^?]*\bat the (?:surface|top)\b",
     "Fish gasping at the surface means too little oxygen or poisoned water. Now: add air (an air pump and stone, a "
     "fountain, splashing water in), stop feeding, and test ammonia and nitrite. Warm water holds less oxygen, so "
     "heat, a dead pump, an algae die-off or overstocking are the usual causes; in a pond it's worst at dawn on hot, "
     "still days. Change a third of the water if ammonia or nitrite is high."),
    (r"\btest\w*\b[^?]*\b(?:ammonia|nitrite|nitrate)\b|\bwater test kit\b",
     "Testing water for ammonia: a liquid test kit (the freshwater master kits test ammonia, nitrite, nitrate and pH) "
     "is far more accurate than strips. Fill the tube to the line, add the drops, shake, wait the time, compare the "
     "color in good light. Ammonia and nitrite should read 0 to 0.5 ppm in a settled system; nitrate rises and the "
     "plants use it. Test weekly, and any time fish act odd."),
    (r"\b(?:what|how)\b[^?]*\bfeed\b[^?]*\btilapia\b|\btilapia (?:food|feed)\b",
     "Feeding tilapia: a floating fish pellet of about 32 to 40% protein (smaller crumbles for fingerlings), as much as "
     "they clean up in 5 minutes, 2 or 3 times a day. They also eat duckweed, algae, black soldier fly larvae and "
     "garden greens, which stretch the feed. Feed less when the water's cool; they stop eating below about 60 F. "
     "Scoop out uneaten food."),
    (r"\b(?:temperature|temp|warm|cold)\b[^?]*\btilapia\b|\btilapia\b[^?]*\b(?:temperature|temp|warm|cold)\b",
     "Tilapia are tropical: best at 75 to 85 F, they slow below 70, stop eating near 60, and die around 50 to 55. So "
     "outdoors in most of the US they're a summer fish, or kept in a heated greenhouse or indoors in winter. Check "
     "your state's rules: some require a permit to keep live tilapia."),
    (r"\b(?:keep|stay)\w*\b[^?]*\bfish\b[^?]*\bwarm\b|\bfish\b[^?]*\b(?:in|through|over) (?:the )?winter\b|\bheat\w*\b[^?]*\bfish tank\b",
     "Keeping fish warm in winter: insulate the tank (foam board around and under it, a cover on top), keep it in the "
     "greenhouse or indoors, and use an aquarium heater sized at about 3 to 5 watts per gallon with a guard, or a "
     "water heater loop for big tanks. Or switch to cold-water fish for winter (trout, perch, bluegill) and keep "
     "tilapia for summer. Plug heaters into a GFCI outlet."),
    (r"^(?![^?]*\bponds?\b)[^?]*?(?:\b(?:add|more|increase)\b[^?]*\boxygen\b[^?]*\b(?:tank|fish|water)\b|\baerat\w*\b[^?]*\b(?:tank|fish)\b)",
     "Adding oxygen to a fish tank: an air pump with air stones (the easiest; size the pump to the tank and the depth), "
     "falling water from the grow bed's return, a fountain or a venturi on the pump outlet. Cooler water holds more "
     "oxygen. Keep a battery or USB air pump for power cuts: fish die of no oxygen within hours in warm water."),
    (r"\b(?:what )?size\b[^?]*\bpump\b|\bpump\b[^?]*\b(?:size|big|gph|flow)\b",
     "Pump size for aquaponics: aim to move the fish tank's whole volume about once an hour. Read the pump's chart at "
     "your head height (the height from the tank's water to the highest outlet), since flow drops fast with height: a "
     "pump rated 400 gallons an hour may give 250 at 4 ft. Pick one that gives the tank's volume at your head, with "
     "some to spare, and a valve to turn it down."),
    (r"\bhow often\b[^?]*\b(?:cycle|turn ?over|circulat\w*|pump)\b[^?]*\bwater\b|\bturnover rate\b",
     "How often to cycle the water: the whole fish tank's volume through the grow beds about once an hour, around the "
     "clock (or flood-and-drain cycles of about 15 minutes in and 45 out). Too slow and ammonia builds; much faster "
     "only wastes power. Top up evaporation with dechlorinated water."),
    (r"\b(?:yellow\w*|pale)\b[^?]*\b(?:aquaponic|aquaponics)\b|\baquaponics?\b[^?]*\b(?:plants?|leaves)\b[^?]*\b(?:yellow\w*|pale)\b",
     "Yellow aquaponics plants: usually iron (new leaves yellow with green veins) or a pH too high to take it up "
     "(above about 7.2). Bring pH toward 6.8 to 7.0, then add chelated iron (ask \"do I need to add iron to "
     "aquaponics?\"). Older leaves yellowing first means too little nitrogen: too few fish or too little feed for the "
     "plants. Potassium and calcium run short too; seaweed or calcium carbonate fix them."),
    (r"\biron\b[^?]*\baquaponics?\b|\baquaponics?\b[^?]*\biron\b|\bchelated iron\b",
     "Iron in aquaponics: yes, usually: fish feed gives little, and plants show it as yellow new leaves. Add chelated "
     "iron (DTPA, or EDDHA if your pH runs high) to about 2 ppm, every few weeks as the plants need it; it's safe for "
     "fish at that level. Plain iron sulfate locks up at aquaponics' pH, so use the chelated kind."),
    (r"^(?![^?]*\b(?:without killing|fish tanks?|tanks?)\b)[^?]*?(?:\bharvest\w*\b[^?]*\btilapia\b|\b(?:kill|butcher|dispatch)\w*\b[^?]*\btilapia\b)",
     "Harvesting tilapia: stop feeding 2 or 3 days first and move them to clean water if you can (it clears the gut "
     "and any muddy taste). Net them, then kill quickly: put them straight into an ice-water slurry, or a sharp blow "
     "to the top of the head, then cut the gills to bleed. Scale, gut and fillet, and chill at once. A 1 lb tilapia "
     "gives about a third of a pound of fillet."),
    (r"\bbreed\w*\b[^?]*\btilapia\b|\btilapia\b[^?]*\b(?:breed\w*|spawn\w*|fry)\b",
     "Breeding tilapia: they breed easily once the water stays above about 75 F and days are long. Keep a male with 3 "
     "or 4 females; the female holds the eggs and then the fry in her mouth for 2 to 3 weeks. Move the fry to their "
     "own tank or a net when she releases them, or the adults eat them; feed them powdered fish food. Too many fry "
     "fast is the usual problem. Some states require a permit to keep or breed live tilapia."),
    (r"\b(?:make|homemade|grow)\w*\b[^?]*\bfish (?:food|feed)\b",
     "Homemade fish food: the easy ones are grown: duckweed in a shallow tank, black soldier fly larvae from food "
     "scraps, earthworms or red wigglers from the worm bin, and garden greens. A paste of these, a little fish or meat "
     "and flour, dried and crumbled, works for small fish. A good commercial pellet still makes the base, since "
     "homemade food rarely gives fish all they need; stretch it with the grown foods."),
    (r"\bblack soldier fl(?:y|ies)\b|\bbsf larvae\b|\bbsfl\b",
     "Black soldier fly larvae: set up a bin (a tote or barrel) with drainage holes, a ramp up the side at about 35 to "
     "40 degrees into a bucket, and food scraps, spent grain or manure inside. Adult flies (harmless, they don't bite "
     "or come in the house) lay eggs on cardboard flutes hung over it. The larvae eat the waste, then crawl up the ramp "
     "to pupate and drop into the bucket: feed for chickens and fish. Keep it warm (70 to 90 F) and damp, not soggy."),
    (r"\b(?:what|which|best)\b[^?]*\bplants?\b[^?]*\baquaponics?\b|\baquaponics?\b[^?]*\b(?:best|what) (?:plants?|crops?|grows?)\b",
     "Plants for aquaponics: leafy greens do best (lettuce, kale, chard, bok choy), with herbs (basil, mint, cilantro, "
     "parsley) and watercress. Once the system is mature and well stocked, fruiting plants work: tomatoes, peppers, "
     "cucumbers, strawberries. Root crops struggle in rafts but grow in deep media beds. Avoid plants that want acid "
     "soil (blueberries)."),
    (r"\btomato\w*\b[^?]*\baquaponics?\b|\baquaponics?\b[^?]*\btomato\w*\b",
     "Tomatoes in aquaponics: yes, in a media bed at least 12 in deep, once the system has run several months and is "
     "well stocked (they're hungry), with a trellis and plenty of light. Watch for yellow leaves (iron) and blossom end "
     "rot (calcium; a little calcium carbonate buffer helps). Hand pollinate indoors by shaking the flower clusters."),
    (r"\bpower\b[^?]*\b(?:out|outage|fail\w*|cut)\b[^?]*\b(?:aquaponics?|fish|tank|pond)\b|\b(?:aquaponics?|fish tank)\b[^?]*\bpower\b[^?]*\b(?:out|outage)\b",
     "When the power goes out in aquaponics: oxygen first: run a battery or USB air pump (keep one charged), or stir "
     "and splash the water by hand every half hour. Stop feeding until power's back (less waste, less oxygen used). "
     "Fish can go hours without the filter but not without oxygen, least in warm water. A small generator or a 12 V "
     "air pump on a car battery covers long outages."),
    (r"\bclean\w*\b[^?]*\bfish tank\b|\bfish tank\b[^?]*\bclean\w*\b|\bwater change\b",
     "Cleaning a fish tank without killing the fish: never all at once and never with soap or bleach. Change 10 to 20% "
     "of the water, replacing it with dechlorinated water at the same temperature. Siphon solids from the bottom. In "
     "aquaponics, leave the grow media and filter mostly alone: the bacteria living there keep the fish alive; rinse a "
     "clogged filter in tank water, not tap water."),
)

POND = (
    # a sixty-seventh mixed sweep, 2026-12-15: the pond and the creek said as they are
    (r"\bpond liner\b[^?]*\b(?:hole|tear|torn|rip|ripped|puncture\w*|leak\w*)\b|\b(?:hole|tear|rip) in (?:the |my )?(?:pond )?liner\b",
     "A hole in a pond liner: drop the water just below it, clean and dry the area, and patch it with a kit "
     "made for that liner (EPDM rubber: primer and a peel-and-stick EPDM patch; PVC: a PVC patch and cement), "
     "the patch at least 2 in bigger than the hole all around and rounded at the corners. Let it cure as the "
     "kit says before refilling. Find a slow leak by letting the level drop until it stops: the leak is at that"
     " line."),
    (r"\bpond\b[^?]*\b(?:has |full of |breeding )?mosquito\w*\b|\bmosquito\w*\b[^?]*\b(?:in|breeding in) (?:the |my )?pond\b",
     "Mosquitoes in a pond: fish eat the larvae (minnows, bluegill or mosquitofish where they're allowed), and "
     "moving water from a pump, fountain or aerator keeps them from laying. Mosquito dunks or bits (Bti) kill "
     "only mosquito larvae and are safe for fish, pets and livestock. Clear the still, weedy shallows at the "
     "edges and dump buckets, tires and anything else holding water nearby, which breed more than a pond does."),
    (r"\bpond\b[^?]*\b(?:smells?|stinks?|reeks?)\b",
     "A smelly pond is short of oxygen: rotting leaves and muck on the bottom, an algae die-off, or too many "
     "fish and too much feed. A rotten-egg smell is muck with no oxygen. Run an aerator (bottom diffuser best) "
     "or a fountain, rake out leaves, stop feeding for a while, and use beneficial bacteria and muck pellets. "
     "Keep runoff from manure and fertilizer out of it. A sudden smell with dead fish is a fish kill: aerate "
     "right away."),
    (r"\bmuskrats?\b[^?]*\b(?:dig\w*|burrow\w*|tunnel\w*|in)\b[^?]*\b(?:dam|bank|pond|levee)\b|\bmuskrats?\b[^?]*\bpond\b",
     "Muskrats tunneling in a dam can leak it or wash it out, so act early. Trap them (body-grip traps set in "
     "the tunnel entrance underwater, or live traps, where your state's season and rules allow), then fill the "
     "burrows. Keep them out with riprap (rock) along the waterline or welded wire buried into the bank face, "
     "and keep the dam mowed so there's no cover. A dam with many holes needs the bank dug and recompacted."),
    (r"\bcreek ?bank\b[^?]*\b(?:erod\w*|washing away|caving in|falling in|collapsing)\b|\b(?:creek|stream|river)\b[^?]*\bbank\w*\b[^?]*\b(?:erod\w*|washing away|caving)\b",
     "A creek bank eroding: plant it. Willow and dogwood stakes (live cuttings pushed into the bank in late "
     "winter) root fast and hold soil; native grasses above them. Keep livestock off it with a fence and a "
     "hardened crossing. On an outside bend, rock (riprap) at the toe stops the worst. Don't straighten or dump"
     " fill in the creek: that's usually regulated and moves the erosion downstream. Your conservation district"
     " often helps and pays for some of it."),
    (r"\b(?:creek|stream|brook)\b[^?]*\b(?:dried up|dry|stopped running|quit running)\b",
     "A creek drying up in late summer is common for small streams: it comes back with fall rain. Meanwhile, "
     "give livestock other water (a tank or a pond), and dig nothing in the bed. If it's drying earlier each "
     "year, look upstream: new wells, ponds or clearing can lower the water table. A spring-fed creek that "
     "stops completely is worth reporting to your conservation district."),
    (r"\bbeavers?\b[^?]*\b(?:dammed|damming|dam|flood\w*|cutting|chewing|took down)\b",
     "Beavers damming a creek: tearing the dam out only works for a night, they rebuild. A pond leveler (a "
     "perforated pipe through the dam, caged so they can't hear or block the inflow) holds the water where you "
     "want it. Wrap the trees you want to keep with welded wire 3 to 4 ft high, or paint the trunks with latex "
     "paint mixed with sand. Trapping or removal is regulated in most states: check before you do it."),
    (r"\b(?:geese|ducks)\b[^?]*\b(?:messing up|mess\w*|pooping|droppings|ruining)\b[^?]*\bpond\b",
     "Geese messing up a pond: they like short grass running to open water, where they can see. Let a strip of "
     "tall grass and plants grow 10 to 20 ft wide around the edge, string a line or two of fishing line or wire"
     " across the pond, and chase them early in spring before they nest. A dog helps. Canada geese, their nests"
     " and eggs are protected, so don't harm them without checking the rules."),
    (r"\bsnapping turtles?\b|\bturtles?\b[^?]*\b(?:eating|ate|got|taking)\b[^?]*\b(?:ducklings|ducks|goslings|fish)\b",
     "A snapping turtle taking ducklings: keep the ducklings off the pond until they're bigger (a few weeks "
     "old). Trap the turtle with a turtle trap or hoop net baited with fish, check it daily, and move it to "
     "another water body if your state allows; snappers are protected or have seasons in some states. Handle "
     "one only by the back of the shell near the tail, never near the head: the bite is serious."),
    (r"\bpond\b[^?]*\b(?:has |full of )leech\w*\b|\bleech\w*\b[^?]*\bpond\b",
     "Leeches in a pond are normal and mostly harmless. To have fewer: keep the shallow, weedy edges cleared, "
     "rake out muck, and stock fish that eat them (bluegill, sunfish, bass). Pull one off by sliding a "
     "fingernail under the small end and then the big end; don't burn or salt it on. Wash the bite and keep it "
     "clean."),
    (r"\bpond\b[^?]*\b(?:too shallow|is shallow|filling in|silting in|full of silt|full of muck)\b",
     "A pond too shallow is usually filling with silt and muck. Fish need some of it 8 to 10 ft deep to get "
     "through summer heat and winter ice. Slow what fills it: grass and plants around the edge and a silt trap "
     "or small basin where the water comes in. To deepen it, drain or draw it down in late summer and dig out "
     "the muck with an excavator (spread it on a field, it's good soil), or dredge. Shallow edges are where "
     "weeds grow, so make the sides steep, 3 to 1."),
    (r"\bpond pump\b[^?]*\b(?:stopped|quit|won'?t|isn'?t|not)\b|\bfountain pump\b[^?]*\b(?:stopped|quit)\b",
     "A pond pump that stopped: check power first (a GFCI that tripped, a breaker), then pull the pump and "
     "clean the intake screen and impeller: string algae and leaves clog most of them. A hum with no flow is a "
     "stuck impeller (free it) or a dead one. Never run it dry. Unplug before you reach into the water."),
    (r"\b(?:pond )?fish\b[^?]*\b(?:aren'?t|are not|not|won'?t) (?:growing|getting bigger)\b|\bstunted (?:fish|bluegill|bass)\b",
     "Pond fish not growing: too many fish for the food. Lots of small bluegill and few big ones means too few "
     "bass: keep the bluegill you catch and put the bass back. Lots of skinny bass means too many bass: keep "
     "some small ones. Feed pellets for faster growth (what they clean up in 5 minutes), and fertilize only if "
     "the pond is clear and has no weed trouble."),
    (r"\b(?:the |my |our )?spring\b[^?]*\b(?:running dry|dried up|going dry|slowing|stopped (?:running|flowing))\b",
     "A spring running dry: most slow in late summer and drought and come back with fall and winter rain. "
     "Measure its flow (seconds to fill a bucket) monthly so you know its normal. Clean the spring box and "
     "pipe, since roots and sediment choke the flow. Store water when it runs strong (a cistern or tank). If it"
     " fails earlier every year, something upslope may have changed: a new well, logging or a pond."),
    (r"\bditch\b[^?]*\b(?:full of water|full|standing water|won'?t drain|not draining|flooded)\b",
     "A ditch full of water isn't draining: something downstream holds it (a plugged culvert, a beaver dam, "
     "silt or weeds in the bottom) or the ditch is flat. Clear the outlet and culvert first, then clean out "
     "silt and plants so it slopes the whole way. A ditch that holds water in wet weather and drains in a day "
     "or two is doing its job; one that stays full breeds mosquitoes."),
    (r"\b(?:what|which|best)\b[^?]*\bfish\b[^?]*\b(?:stock|put)\b|\bstock\w*\b[^?]*\bpond\b[^?]*\bwith\b|\bwhen\b[^?]*"
     r"\bstock\w*\b[^?]*\bpond\b",
     "Stocking a farm pond, the usual extension way: largemouth bass with bluegill (and redear sunfish) for a pond of "
     "an acre or more, stocked as fingerlings, the bluegill and redear in fall or early spring and the bass the "
     "following June so the bluegill have spawned for them to eat. Channel catfish suit a small pond or a "
     "catfish-only pond (they need feeding and restocking, rarely spawn in ponds). Buy from a licensed hatchery; never "
     "move wild fish in (it brings disease and unwanted species), and check your state's stocking rules."),
    (r"\b(?:algae|scum|green water|pond water (?:is )?green)\b[^?]*\bponds?\b|\bponds?\b[^?]*\b(?:algae|scum|green)\b|\bwhy\b"
     r"[^?]*\bpond\b[^?]*\bgreen\b",
     "Algae in a pond comes from nutrients (fertilizer, manure, leaves, septic runoff) plus sun. Green water is "
     "plankton bloom and is often fine for fish; stringy mats are filamentous algae. Cut the nutrients (a grass buffer "
     "strip 25 ft wide, cattle fenced out), rake out mats, add barley straw bales in spring, aerate, and use pond dye "
     "to shade it. Copper algaecides kill fish and invertebrates if overdone and a big kill-off of algae in summer can "
     "strip the oxygen: treat no more than a third of the pond at a time."),
    (r"\b(?:muddy|cloudy|murky|brown|turbid)\b[^?]*\bpond\b|\bpond\b[^?]*\b(?:muddy|cloudy|murky)\b",
     "Muddy pond water is clay held up by its electric charge, or by bottom-feeding fish and livestock stirring it. "
     "Fence out cattle, grass the bare banks, and remove carp or bullheads. To settle the clay: gypsum (about 250 to "
     "500 lb an acre-foot), agricultural lime where the water is acid, or bales of hay (two to three an acre) to "
     "rot and settle it. Clear water may take a few weeks; test a bucketful first."),
    (r"\bfish ?kills?\b|\b(?:fish|bass|bluegill|catfish)\b[^?]*\b(?:dying|died|dead|floating)\b[^?]*\bpond\b|\bpond\b[^?]*\b"
     r"fish\b[^?]*\b(?:dying|died|dead)\b",
     "A fish kill is almost always low oxygen: a hot, still, cloudy summer stretch, an algae bloom dying off, a pond "
     "turning over after a cold rain, or ice and snow cover blocking sunlight in winter. Fish gulping at the surface "
     "at dawn is the warning: run an aerator or a pump spraying water across the surface now. Other causes: runoff "
     "of pesticide or manure, or disease. Remove the dead fish, and your state's fisheries office can test the "
     "water."),
    (r"\baerat\w*\b[^?]*\bponds?\b|\bponds?\b[^?]*\baerat\w*\b",
     "Aerating a pond: a bottom diffuser (a compressor on shore pushing air through a line to diffusers on the "
     "bottom) aerates and mixes the whole pond and suits deep ponds; a surface fountain or paddlewheel works for "
     "shallow ones and emergencies. It prevents summer fish kills, cuts algae and muck, and keeps a hole in the ice. "
     "Start a new diffuser slowly (minutes the first day, adding a little daily over two weeks), so it doesn't turn "
     "the pond over and kill fish. Run it overnight in summer if nothing else."),
    (r"\b(?:feed\w*|food)\b[^?]*\b(?:pond )?fish\b(?![^?]*\btank\b)|\bwhat do\b[^?]*\b(?:bluegill|bass|catfish|sunfish|"
     r"crappie)\b[^?]*\beat\b",
     "Feeding pond fish: bass and bluegill ponds need no feeding (the pond's insects and small fish feed them), but "
     "floating pellet feed grows bluegill and catfish faster: about what they eat in 5 to 10 minutes, once a day, "
     "when the water's above about 60 F, none in winter. Uneaten feed fouls the water. Bluegill eat insects, larvae, "
     "small crustaceans and zooplankton; bass eat bluegill, minnows and frogs; catfish anything on the bottom."),
    (r"\b(?:raise|raising|grow\w*|farm\w*)\b[^?]*\b(?:catfish|tilapia|trout|crawfish|crayfish|koi|perch)\b",
     "Raising fish to eat, by kind: channel catfish in a warm pond, stocked 100 to 300 an acre (up to 1,000 with "
     "feeding and an aerator), fed pellets daily in summer, harvested at about a pound in 18 months. Tilapia need "
     "water above about 65 F (die below 50), so tanks indoors or a greenhouse in most of the US, and many states "
     "require a permit. Trout need cold, clear, well-oxygenated water below about 68 F: a spring-fed pond or "
     "raceway. Crawfish grow in shallow ponds with rice or forage planted for them. Koi are ornamental, long-lived and "
     "need clean filtered water. Check your state's rules before stocking any species."),
    (r"\bwhat(?:'s| is| are)\b[^?]*\baquaponics?\b|\b(?:best|which|what)\b[^?]*\bfish\b[^?]*\baquaponics?\b",
     "Aquaponics raises fish and vegetables together: fish waste in the tank becomes ammonia, bacteria in the grow bed "
     "turn it into nitrate, the plants take it up, and the cleaned water returns to the fish. Tilapia are the usual "
     "fish where it's warm (65 to 85 F), with catfish, bluegill, perch or trout for cooler water and goldfish or koi "
     "to start with. Leafy greens and herbs grow best; fruiting crops need a well-established system."),
    (r"\btest\w*\b[^?]*\b(?:pond|fish tank|aquaponics?) water\b|\b(?:ammonia|nitrite|nitrate|ph)\b[^?]*\b(?:fish|pond|"
     r"aquaponics?)\b",
     "Testing pond or tank water: dissolved oxygen (above 5 mg/L; below 3 stresses fish), pH (6.5 to 9 for a pond, "
     "6.8 to 7.2 in aquaponics), alkalinity (above 20 mg/L), and in tanks ammonia and nitrite (both near zero: above "
     "about 1 mg/L ammonia or 0.5 nitrite harms fish) and nitrate. A freshwater test kit with liquid reagents beats "
     "strips. Test in the morning, when oxygen is lowest."),
    (r"\b(?:cattails?|weeds?|plants?|lily pads|duckweed|watermeal)\b[^?]*\bponds?\b|\bponds?\b[^?]*\b(?:cattails?|duckweed|watermeal|weeds?|lily "
     r"pads)\b|\bgrass carp\b",
     "Weeds in a pond: keep the edges 2 to 3 ft deep (cattails and rushes need shallow water), cut cattails below the "
     "water line in late summer, rake out floating weeds, and shade with pond dye. Grass carp (sterile triploid ones, "
     "with a state permit) eat submerged weeds, about 5 to 15 an acre, but not cattails or algae mats. Herbicides "
     "must be labeled for water and used by the label (some states need a permit), never over the whole pond at once "
     "in summer. Duckweed for feed is another matter: grown in its own shallow tank, it doubles in days."),
    (r"\bpond\b[^?]*\b(?:leak\w*|won'?t hold water|losing water|seep\w*)\b|\b(?:pond )?dam\b[^?]*\b(?:is )?(?:leak\w*|seep\w*)\b|\b(?:stop|fix|seal)\w*\b[^?]*\bpond\b[^?]*\bleak\w*\b",
     "A leaking farm pond: first rule out evaporation (a bucket of pond water set in the pond's edge loses the same if "
     "it's only that). For a seeping bottom: drain or draw it down and spread sodium bentonite (about 1 to 3 lb a "
     "sq ft, mixed into the top inches and packed), or compact a clay liner, or a flexible liner for a small pond. "
     "Muskrat and crayfish burrows in the dam are another cause. A wet spot on the dam's back side is a pond engineer's "
     "job: a failing dam can wash out."),
    (r"\bpond liners?\b|\bliner\b[^?]*\bpond\b",
     "Pond liners: EPDM rubber (45 mil, fish-safe, flexible, lasts 20 years or more) or reinforced polyethylene "
     "(lighter, cheaper, tougher to puncture) for a backyard or small pond; preformed plastic shells for small water "
     "gardens. Size: length plus twice the depth plus 2 ft, the same for width. Lay it over sand or an underlayment "
     "fabric with stones and roots cleared, and keep the edge above the water line under stones."),
    (r"\bpond\b[^?]*\b(?:freez\w*|froze|ice|winter\w*)\b|\b(?:freez\w*|ice)\b[^?]*\bpond\b",
     "A pond in winter: fish need a hole in the ice for gas to escape and oxygen to get in, mostly in a small or "
     "shallow pond. A floating de-icer or a bubbler near the surface keeps one open; never break ice by pounding (the "
     "shock harms fish). Clear snow off part of clear ice so light reaches the plants. Stop feeding below about 50 F. "
     "Never walk on pond ice under 4 in of clear ice."),
    (r"\bherons?\b|\b(?:birds?|raccoons?|otters?)\b[^?]*\b(?:fish|pond)\b",
     "Keeping herons off a pond: they wade in from shallow edges, so steep sides and water at least 2 ft deep at the "
     "edge help; net small ponds, string fishing line a foot above the water around the edge, give fish hiding places "
     "(pipe, rock caves, plants), and use a motion-activated sprinkler. A decoy heron works only if moved often. Herons "
     "are protected by law: deter, never harm them."),
    (r"\bstock (?:tank|trough) ponds?\b|\bponds?\b[^?]*\bstock (?:tank|trough)\b",
     "A stock tank pond: a galvanized or poly tank set level, partly buried or on sand, filled and left a few days "
     "(dechlorinate city water). A small pump and filter or a solar fountain, a few water plants covering about half the "
     "surface, and goldfish or minnows for mosquitoes, about one small fish per 10 gallons. Shade in summer, a de-icer "
     "in winter, and a ramp or stone so wildlife can climb out."),
    (r"\bswim\w*\b[^?]*\bponds?\b|\bponds?\b[^?]*\bswim\w*\b",
     "Swimming in a farm pond: many do, but with care. Never alone, never diving (hidden stumps and shallow spots), "
     "life jackets for children and weak swimmers, and a throw ring on the bank. Stay out during an algae bloom with "
     "scum or blue-green streaks (some make toxins; keep dogs out too), after heavy rain or near livestock runoff, and "
     "with open cuts. In warm water in a hot summer, keep your head above water and wear nose clips (a rare "
     "amoeba in warm fresh water can enter through the nose)."),
    (r"\boverflow (?:pipe|spillway)\b|\bpond overflow\b|\boverflow\b[^?]*\bwash\w* out\b|\b(?:spillway|drop inlet|trickle tube)\b",
     "A pond's overflow pipe (principal spillway): a pipe through the dam, often with a riser, that carries normal "
     "flow out at the right water level so water never tops the dam. An emergency spillway, a wide grassed channel "
     "around one end, carries big storms. Both need sizing for the watershed; the NRCS (your local USDA office) "
     "designs farm ponds for free in many places."),
    (r"\bduckweed\b",
     "Duckweed for feed: grow it in a shallow tub or pond (6 to 12 in deep) with a little manure tea or compost "
     "water, in partial shade, and skim off half every few days; it can double in 2 to 3 days in warm weather and is "
     "about 25 to 35% protein, eaten fresh by chickens, ducks, pigs, fish and rabbits. Keep it out of ponds where you "
     "don't want it: it covers them and steals oxygen."),
    (r"\bfertili[sz]\w*\b[^?]*\bponds?\b|\bponds?\b[^?]*\bfertili[sz]\w*\b",
     "Fertilizing a pond grows plankton, the start of the food chain, and can triple a bass and bluegill pond's "
     "fish, but only in ponds with little water flowing through, clear water and no weed problem, and once started "
     "it must be kept up. Liquid or soluble pond fertilizer from spring when water hits 60 F, until visibility (a "
     "white disk on a stick) is 18 to 24 in. Never in a pond that's already green or weedy."),
    (r"\b(?:how big|what size|how large)\b[^?]*\bponds?\b|\b(?:build|dig|make)\w*\b[^?]*\b(?:farm |backyard |small |garden "
     r")?ponds?\b",
     "A pond's size and building one: a farm pond for fish at least half an acre (an acre or more for bass and "
     "bluegill), with a watershed of about 5 to 20 acres per surface acre in the east (more in dry country) and clay "
     "soil that holds water; the NRCS designs them free, and many places need a permit for a dam. A backyard pond: "
     "a level, partly sunny spot away from trees, at least 2 ft deep (3 for fish over winter), a liner over sand, "
     "shelves for plants, and a pump with a filter. Call 811 before digging."),
    (r"\bharvest\w*\b[^?]*\bfish\b|\b(?:catch|net|seine)\w*\b[^?]*\bfish\b[^?]*\bpond\b",
     "Harvesting pond fish: keep the balance in a bass and bluegill pond, about 4 to 5 lb of bluegill taken for each "
     "pound of bass, releasing bass of 12 to 15 in for the first years so they keep the bluegill thinned. Catfish come "
     "out by hook, trotline or seine net when they're a pound or more. Put them on ice at once; clean within a few "
     "hours. Your state's fishing rules may apply even on a private pond."),
)

# hay, grain and field crops (a field crop sweep, 2026-12-11: each went to the model), checked after POND and
# before LAWN; when to cut hay is core/hay_cut's, a garden crop's sowing core/crop_growing's
FIELD = (
    # an eighty-third mixed day (2026-12-15): seeds, grain and mushrooms said as they are, each went to the model
    (r"^(?!.*\b(?:bread|flour|dough|loaf|beer|cereal|bowl)\b).*\b(?:wheat|oats|barley|rye|grain)\b[^?]*\b(?:lodg\w*|fell over|fallen over|"
     r"knocked down|laying down|lying down)\b",
     "Lodged grain (fallen over): it's from wind and rain on tall stalks, often with too much nitrogen. You can't stand "
     "it back up. Cut it as soon as it's ripe, against the way it fell, before it sprouts or molds on the ground. "
     "Next year: less manure on the grain ground, a shorter variety, or a thinner seeding rate."),
    (r"\b(?:oats|wheat|barley|rye)\b[^?]*\b(?:ready|time) to (?:cut|harvest)\b|\bwhen\b[^?]*\b(?:cut|harvest)\b[^?]*\b(?:oats|wheat|barley|rye)\b",
     "Small grain ready to cut: the stalks gold, the heads nodding, and a kernel too hard to dent with a thumbnail "
     "(chewed, it cracks rather than squishing). Cut by hand a few days before full ripe so it doesn't shatter, bundle "
     "it, and stand the bundles in shocks to dry 1 to 2 weeks before threshing. Oats ripen from the top down; cut when "
     "the top two-thirds are gold."),
    (r"\b(?:wheat|oats|barley|grain|rye)\b[^?]*\b(?:won'?t|doesn'?t|will not|isn'?t) (?:thresh|come out|come loose|let go)\w*\b",
     "Grain that won't thresh is usually not dry enough: stand the sheaves in the sun or a dry barn a week more until "
     "the stalks are crisp and a kernel snaps. Beat it harder (a flail, or the heads whacked inside a barrel). Oats, "
     "barley and spelt keep their hulls by nature: hull-less kinds thresh clean at home."),
    (r"\bchaff\b[^?]*\b(?:won'?t|doesn'?t|isn'?t|not)\b[^?]*\b(?:blow\w*|come|separat\w*|lift\w*)\b",
     "Chaff that won't blow off: you need a steadier wind, so use a box fan on high and pour from higher, slowly, "
     "into a wide tub; three or four passes. Heavy bits the same weight as the grain need a screen: shake it through "
     "hardware cloth sized to let the grain fall and keep the trash. Grain still in its hull needs more threshing first."),
    (r"\b(?:wheat|oats|barley|corn|grain|rye|sorghum)\b[^?]*\bsmut\b|\b(?:corn|head|loose|covered|stinking) smut\b",
     "Smut in grain: the black, powdery heads are a fungus. Don't feed or eat badly smutted grain, and don't save seed "
     "from it: the spores ride on the seed. Pull and burn the smutted heads, plant certified clean seed next year, "
     "rotate the ground, and a hot water seed treatment (about 125 F for 10 minutes) cleans saved wheat seed. Corn "
     "smut (huitlacoche) is a different thing, and eaten young in Mexico."),
    (r"\bcorn\b[^?]*\b(?:moldy|mouldy|mold|rot\w*)\b[^?]*\b(?:cob|ear)s?\b|\b(?:cobs?|ears of corn)\b[^?]*\b(?:moldy|mouldy|mold)\b",
     "Moldy corn on the cob: throw out any moldy ears, and don't grind, feed or eat them: some molds make toxins "
     "(aflatoxin, vomitoxin) that cooking doesn't destroy and that harm people and animals, horses and pigs most. "
     "Dry the rest fast: pull the husks back, hang or rack the ears with air all round, and store them below 15% "
     "moisture. Next year: pick when the husks are dry, before fall rains."),
    (r"\b(?:dry|drying|dried) beans?\b[^?]*\b(?:split\w*|shatter\w*|popping open|opening)\b",
     "Dry beans splitting their pods: they're ready, and they'll drop beans if left. Pull the whole plants now, in "
     "the morning when the pods are less brittle, and hang them in a dry shed or lay them on a tarp to finish. Thresh "
     "them in a bag or on the tarp when the pods are crisp, winnow, and dry the beans until one shatters when hit."),
    (r"\bsorghum\b[^?]*\b(?:ready|harvest\w*|time)\b",
     "Sorghum is ready when the seeds are hard (they don't dent with a thumbnail) and the heads have colored, about "
     "30 to 40 days after flowering. Cut the heads with a foot of stem, dry them hanging or on a rack, then thresh. "
     "Sweet sorghum for syrup is cut when the seeds are at the milk to soft dough stage, for the most sugar in the cane."),
    (r"\bbuckwheat\b[^?]*\b(?:shatter\w*|dropping|falling|losing)\b",
     "Buckwheat shatters because it ripens unevenly: cut it when about three-quarters of the seeds are dark brown, "
     "in the morning dew, and let it finish drying in bundles or windrows. Waiting for every seed to ripen loses the "
     "first ones. A few dropped seeds will come up as a cover crop."),
    (r"\b(?:flint|dent|field|flour) corn\b[^?]*\b(?:won'?t|isn'?t|not|doesn'?t)\b[^?]*\bdry\w*\b",
     "Flint corn that won't dry: pull the ears with the husks still on, peel the husks back, braid or tie them, and "
     "hang them in a dry, airy place out of the rain (a shed or a warm room with a fan), not piled. It's dry when the "
     "kernels are hard and won't dent and a few shell off with a twist: then shell and store it in a sealed container."),
    (r"\bhay\b[^?]*\b(?:dry|drying|cure|curing)\b[^?]*\b(?:bal\w*)\b|\b(?:how long|how dry)\b[^?]*\bhay\b|\bhay\b[^?]*\bmoisture\b",
     "Drying hay before baling: usually 2 to 4 sunny days after cutting (grass faster, alfalfa slower), tedded the "
     "first day to spread it and raked into windrows when nearly dry. Bale small squares at 15 to 18% moisture, big "
     "rounds at 12 to 15% (a hay moisture meter tells, or a twisted handful that snaps, not bends). Wetter than 20% "
     "molds and can heat; too dry shatters the alfalfa leaves, so rake and bale in the morning dew if it's brittle."),
    (r"\bhay\b[^?]*\b(?:fire|catch\w* fire|combust\w*|heat\w* up|hot|smok\w*)\b|\bspontaneous combustion\b",
     "Wet hay catches fire because microbes feeding on it heat the bale, and above about 150 F chemical reactions "
     "carry it on until it can ignite, often 1 to 6 weeks after baling. Check new hay daily for two weeks with a probe "
     "thermometer pushed into the stack: 150 F, move it apart and watch; 175 F or a burning, caramel smell, call the "
     "fire department. Don't open or pull apart a hot stack yourself: air reaching it can make it burst into flame, "
     "and never walk on top of one (hollow burned spots collapse)."),
    # sweep 546: a bale's weight, bales to a ton, testing hay, the best hay for goats or horses (the model's)
    (r"\bhow much (?:does|do) (?:a |one |the )?(?:round|big round|square|small square|large square|big square) bales? (?:of hay )?weigh\b|\bhow heavy (?:is|are) (?:a )?(?:round|square) bales?\b|\bhow many (?:small )?(?:square |round )?bales\b[^?]*\b(?:in|to|per|make) (?:a|one) ton\b",
     "Bale weights: a small square bale is about 40 to 70 lb (50 is a common figure), so about 40 make a ton; a 4 by 5 "
     "ft round bale about 800 to 1,000 lb and a 5 by 6 about 1,200 to 1,500 lb, so two or three to a ton; a big "
     "square 3 by 4 by 8 ft about 1,000 to 1,400 lb. Alfalfa and wetter hay are heavier for their size. Ask the "
     "seller for a weight or weigh a few: price per ton compares fairly, price per bale doesn't."),
    (r"\bhow (?:do|can|should) (?:i|we|you) (?:test|get (?:a |my )?(?:hay|forage) test(?:ed)?)\b[^?]*\b(?:hay|forage)\b|\b(?:hay|forage) (?:test|analysis|testing)\b",
     "Testing hay: take a core sample with a hay probe (a bale corer on a drill) from 15 to 20 bales of one cutting "
     "and field, mixed in one bag, and send it to a forage lab (your county extension office has the kit, the "
     "address and the fee). It reports protein, energy (TDN or RFV) and fiber, and minerals on request. Test "
     "each cutting separately, and feed by the results: pretty hay can be poor."),
    (r"\b(?:what(?:'s| is) the )?best hay for (?:my )?(?:goats?|dairy goats?|sheep)\b|\bwhat (?:kind of |type of )?hay (?:do|does|should) (?:i give |i feed )?(?:my )?(?:goats?|sheep)\b",
     "Hay for goats and sheep: a good mixed grass or grass and legume hay, soft and leafy, cut early. Dairy does in "
     "milk and pregnant does late on do best with some alfalfa for the protein and calcium; wethers and bucks do "
     "better on grass hay, since too much alfalfa's calcium feeds urinary stones in males. Never moldy or dusty hay. "
     "A forage test tells you what you really have."),
    (r"\b(?:is|are) alfalfa\b[^?]*\b(?:good|ok|okay|safe|bad)\b[^?]*\b(?:horses?|pon(?:y|ies))\b|\b(?:horses?|pon(?:y|ies))\b[^?]*\b(?:eat|have|feed\w*)\b[^?]*\balfalfa\b",
     "Alfalfa for horses: yes, in its place. It's rich in protein, energy and calcium, which suits hard workers, "
     "pregnant and nursing mares, young growing horses and older ones keeping weight on, and it's often fed as part "
     "of the hay. Easy keepers and horses prone to laminitis do better on grass hay. Switch slowly over a week or "
     "two, and check it's free of blister beetles (they're deadly, mostly in late cuttings from the South)."),
    (r"\bstor\w*\b[^?]*\bhay\b|\bhay\b[^?]*\bstor\w*\b",
     "Storing hay: dry and off the ground, on pallets, gravel or old tires, under a roof or a tarp, never on bare "
     "dirt or concrete (it wicks moisture). Stack small squares on edge with gaps for air, round bales end to end in a "
     "row on a well-drained spot running north to south with space between rows. Store it away from the barn where "
     "animals live when it's fresh (it can heat), and keep it out of the rain: a quarter of an outdoor round bale can "
     "spoil in a year."),
    (r"\b(?:how many|number of)\b[^?]*\bbales?\b[^?]*\bacre\b|\bbales? (?:per|an|a) acre\b",
     "Bales an acre: a good grass hay field gives about 1.5 to 3 tons an acre a year over all cuttings, alfalfa 3 to "
     "6. A ton is about 40 small square bales (about 50 lb each) or 2 round bales (about 900 to 1,200 lb), so a "
     "good first cutting of grass gives roughly 40 to 80 small squares or 2 to 4 rounds an acre, later cuttings "
     "less. Rain, soil and fertility make the most difference."),
    (r"\bgrass hay\b[^?]*\balfalfa\b|\balfalfa\b[^?]*\b(?:grass hay|or|vs\.?|versus|difference)\b",
     "Grass hay against alfalfa: grass hay (timothy, orchard grass, brome, coastal) is lower in protein (about 8 to "
     "12%) and calcium, the everyday hay for horses, beef cattle and idle animals. Alfalfa is a legume: 15 to 22% "
     "protein and rich in calcium, for dairy animals, growing stock, does and ewes in milk, and rabbits; too rich for "
     "easy keepers, and its calcium is wrong for wethers and bucks (urinary stones). Many feed a mix."),
    (r"\b(?:moldy|mouldy|musty|bad|dusty)\b[^?]*\bhay\b|\bhay\b[^?]*\b(?:mold\w*|mould\w*|musty|dusty)\b",
     "Telling moldy hay: a musty or sour smell, white or gray dust when a flake is shaken, clumps that stick together, "
     "dark or black patches, or warmth inside a bale. Good hay smells sweet and is green to light tan. Never feed "
     "moldy hay to horses (colic, heaves) or to pregnant animals (listeria and abortion in goats and sheep); cattle "
     "tolerate a little better. Wear a mask handling it."),
    (r"\bhaylage\b|\bbaleage\b|\bsilage\b",
     "Haylage (baleage) and silage are forage stored wet, without air, so it ferments and keeps: haylage is grass or "
     "alfalfa baled at 40 to 60% moisture and wrapped airtight in plastic; silage is usually chopped whole corn "
     "packed tight in a silo or bag. Both are richer and less weather-bound than dry hay but must stay sealed: a "
     "puncture spoils it, and spoiled or moldy wraps can carry botulism and listeria (deadly to horses). Use an opened "
     "bale within a few days."),
    (r"\b(?:seed|seeds|plant\w*)\b[^?]*\bcorn\b[^?]*\b(?:per acre|an acre|a acre)\b|\bfield corn\b",
     "Field corn: plant when the soil is 50 F at 2 in deep (about two weeks after the last frost), 1.5 to 2 in deep, "
     "in 30 in rows, about 28,000 to 34,000 seeds an acre (one 80,000-seed bag does about 2.5 acres). It needs about "
     "1 lb of nitrogen per bushel of yield expected (about 150 to 200 lb an acre, by a soil test, less after a legume "
     "or manure), split between planting and knee-high. Harvest dry at 15 to 20% moisture for grain."),
    (r"\b(?:how much|how many lbs?|pounds)\b[^?]*\bnitrogen\b[^?]*\bcorn\b|\bcorn\b[^?]*\bnitrogen\b",
     "Nitrogen for corn: about 1 lb per bushel of the yield you expect, so 150 to 200 lb an acre for field corn, less "
     "the credit from a legume before it (about 40 to 100 lb after soybeans, alfalfa or clover) and from manure. Split "
     "it: some at planting, the rest as a sidedress at knee-high (V6). A soil test and a late-spring nitrate test "
     "refine it. In a garden, about 1/4 lb of actual nitrogen per 100 sq ft."),
    (r"\b(?:grow\w*|plant\w*|sow\w*)\b[^?]*\b(?:wheat|oats|barley|rye grain|winter wheat|spring wheat)\b|\bwinter wheat\b",
     "Growing small grains (wheat, oats, barley): winter wheat and barley are sown in fall, about 2 weeks after the "
     "Hessian fly-free date (late September to October in much of the US), spring wheat and oats in early spring as "
     "soon as the ground can be worked. Broadcast about 2 to 3 lb per 1,000 sq ft (90 to 120 lb an acre) or drill "
     "1 to 1.5 in deep, on well-drained soil, lightly fed. Harvest when the grain is hard and dry (a kernel cracks "
     "between your teeth), about 7 to 9 months after a fall sowing."),
    (r"\b(?:harvest\w*|cut\w*|reap\w*)\b[^?]*\b(?:wheat|oats|barley|grain)\b[^?]*\bby hand\b|\b(?:scythe|sickle)\b[^?]*\b"
     r"(?:wheat|grain|oats)\b",
     "Harvesting grain by hand: cut when the stalks are golden and the kernels firm (a thumbnail barely dents them) "
     "with a scythe with a grain cradle, a sickle or hedge shears, a little above the ground. Bundle the stalks into "
     "sheaves tied with a twist of straw, stand 6 to 10 heads-up together in a shock to dry for a week or two in dry "
     "weather, then thresh."),
    (r"\bthresh\w*\b|\bwinnow\w*\b",
     "Threshing and winnowing by hand: thresh by beating sheaves inside a barrel or on a tarp, with a flail, or by "
     "stomping on them on a clean floor, to knock the grain loose. Winnow by pouring it from one bucket to another in "
     "a steady breeze or in front of a box fan, letting the light chaff blow off and the grain fall; repeat 3 or 4 "
     "times. Oats and barley hold their hulls tight: hull-less kinds are far easier at home."),
    (r"\b(?:grow\w*|plant\w*|sow\w*)\b[^?]*\b(?:sorghum|milo|buckwheat|flax|hemp|popcorn|alfalfa)\b",
     "Growing these grain and field crops: sorghum (sweet for syrup, grain for feed) like corn but more drought-proof, "
     "sown after the soil is 65 F. Buckwheat sown after frost, about 1 to 2 lb per 1,000 sq ft, ready in 10 to 12 "
     "weeks, a great bee and smother crop. Flax sown early spring, thick, pulled for fiber at early bloom or cut for "
     "seed when the bolls rattle. Popcorn like sweet corn, kept 250 ft from it, dried on the stalk. Alfalfa sown on "
     "limed, well-drained soil in late summer or early spring, lasting 4 to 6 years. Hemp needs a state or tribal "
     "license in the US, even for a few plants."),
    (r"\bwhat(?:'s| is| are) (?:an? )?cover crops?\b|\b(?:plant|sow)\w*\b[^?]*\bclover\b[^?]*\bcover crop\b",
     "A cover crop is planted to protect and feed the soil instead of to harvest: it holds soil against erosion, "
     "smothers weeds, adds organic matter, and legumes (clover, vetch, peas) add nitrogen. Crimson or white clover "
     "is broadcast at about 1/4 to 1/2 lb per 1,000 sq ft in late summer or early fall (or frost-seeded in late "
     "winter), raked in lightly and kept moist; cut or till it under a few weeks before planting in spring."),
    (r"\bcrop rotation\b|\brotat\w*\b[^?]*\bcrops\b",
     "Crop rotation: not growing the same family in the same spot year after year, so its pests and diseases die "
     "out and the soil isn't drained of the same nutrients. A simple four-year garden rotation: legumes (beans, peas) "
     "to add nitrogen, then heavy feeders (corn, squash, tomatoes, cabbages), then roots (potatoes, carrots, onions), "
     "then a cover crop or rest. On a farm, corn after soybeans or a hay crop is the classic."),
    (r"\bstor\w*\b[^?]*\b(?:grain|wheat|corn|oats)\b|\b(?:weevils?|grain moths?|bugs)\b[^?]*\b(?:grain|wheat|flour|corn|"
     r"oats)\b",
     "Storing grain: dry first, below about 13% moisture for wheat and 15% for corn, cool and airtight. In buckets "
     "with gasket lids or a bin, with oxygen absorbers or dry ice for long storage; freeze small amounts 3 days (or "
     "heat at 140 F for 30 minutes) to kill weevil eggs before sealing. Keep it off concrete, check monthly for warmth, "
     "webbing or bugs, and clean out old grain before adding new. Diatomaceous earth (food grade) mixed in protects "
     "it."),
    (r"\bno[- ]till\b",
     "No-till farming plants straight into last year's stubble or a killed cover crop without plowing, with a no-till "
     "drill or planter. It saves soil, fuel and time and builds organic matter, earthworms and water infiltration. "
     "The weeds are handled by cover crops, crimping or herbicides instead of tillage; soils can be cooler and slower "
     "in spring. In a garden, the same idea is sheet mulching and permanent beds."),
    (r"\bbroadcast (?:seeder|spreader)\b|\b(?:calibrat\w*|set\w*)\b[^?]*\b(?:seed|seeder|spreader)\b",
     "A broadcast seeder: set it by the bag's chart, but calibrate it: weigh the seed, spread it over a measured area "
     "(1,000 sq ft), weigh what's left, and adjust the opening. Spread half the rate going one way and half crosswise "
     "for even coverage, walking at a steady pace, then rake or drag the seed in and press it down. Small seeds mix "
     "with sand to spread evenly."),
    (r"\bgrain drills?\b|\bseed drills?\b",
     "A grain drill opens rows with discs, drops seed at a set rate and depth, and closes them, for wheat, oats, "
     "beans, cover crops and pasture seed, giving better stands than broadcasting with less seed. Calibrate it by "
     "turning the drive wheel the turns for a known area and weighing the seed. Many conservation districts rent a "
     "no-till drill cheaply."),
    (r"\b(?:test\w*|check\w*|measur\w*)\b[^?]*\b(?:grain|corn|wheat|hay)\b[^?]*\bmoisture\b|\bmoisture\b[^?]*\b(?:grain|corn|"
     r"wheat)\b",
     "Testing grain moisture: a grain moisture meter (handheld, about the price of a few bushels) set for the grain; "
     "or the old way, a small sample weighed, dried in an oven at 220 F until its weight stops dropping, and weighed "
     "again (the lost weight over the first weight is the moisture). Store wheat below about 13%, corn below 15%."),
)

# the lawn, the yard and its trees (a lawn and yard sweep, 2026-12-11: each went to the model), checked before RULES;
# never a pasture, a hayfield or a garden bed's (theirs are RULES' and core/crop_growing's)
_NOT_PASTURE = r"^(?![^?]*\b(?:pastures?|hay ?fields?|paddocks?|fields?|garden beds?|vegetable garden|crops?)\b)"
LAWN = (
    # a ninety-third mixed day (2026-12-15): lawn and yard troubles said as they are, each went to the model
    (r"\bgrass seed\b[^?]*\b(?:didn'?t|won'?t|never|hasn'?t|isn'?t|not) (?:come up|grow\w*|sprout\w*|germinat\w*)\b",
     "Grass seed that didn't come up: it dried out (new seed must stay moist, a light watering once or twice a day "
     "until it's up), was buried too deep or not pressed into the soil, washed away, was eaten by birds, or went down "
     "in the wrong season. Rake the soil lightly, seed again in early fall (cool-season grass) or late spring "
     "(warm-season), roll or tread it in, cover thinly with straw, and keep it damp for 2 to 3 weeks."),
    (r"\b(?:new |fresh )?sod\b[^?]*\b(?:dying|turning brown|brown\w*|yellow\w*|shrinking|gaps)\b",
     "New sod dying: almost always water. It needs watering every day (enough to wet the soil under it) for the first "
     "2 weeks, then less as it roots; lift a corner: if roots aren't going down into the soil, it's still too dry or "
     "was laid on hard, unprepared ground. Gaps from shrinking mean it dried out; fill with soil and seed."),
    (r"\b(?:lawn|grass|yard)\b[^?]*\b(?:full of|all|covered in|overrun with) weeds\b",
     "A lawn full of weeds is a thin lawn: weeds fill bare space. Mow tall (3 to 4 in), overseed in early fall, feed it "
     "in fall, and water deeply but rarely. Pull or spot-treat the worst while it thickens up; a thick lawn shades out "
     "most weed seeds. Find out what the weeds are: they tell you if the soil is compacted, wet or poor."),
    (r"\b(?:grass|lawn)\b[^?]*\b(?:thin|thinning|sparse)\b",
     "Thin grass: shade, compacted soil, mowing too short, too little feed, or the wrong grass for the spot. Core "
     "aerate, overseed in early fall with a grass that suits the light, mow at 3 to 4 in, and feed in fall. Thin grass "
     "under trees may need a shade fescue or a mulched bed instead."),
    (r"\b(?:lawn|grass|yard|turf)\b[^?]*\bdollar spot\b|\bdollar spot\b[^?]*\b(?:lawn|grass|yard|turf)\b",
     "Dollar spot (small straw-colored spots the size of a coin that merge, often with a cobweb in the morning dew): a "
     "fungus of hungry lawns in humid weather. Feed with a little nitrogen, water deeply early in the morning rather than "
     "in the evening, and mow with a sharp blade. It usually grows out."),
    (r"\b(?:grass|lawn)\b[^?]*\bwhite (?:powder|dust|coating)\b|\bpowdery mildew\b[^?]*\b(?:grass|lawn)\b",
     "White powder on grass is powdery mildew, from shade, poor air flow and damp. It rarely kills the lawn. Thin "
     "branches overhead for more light and air, don't overwater, and overseed shady spots with a mildew-resistant fine "
     "fescue. It fades as the weather dries."),
    (r"\b(?:lawn|grass|yard|turf)\b[^?]*\bfairy rings?\b|\bfairy rings?\b[^?]*\b(?:lawn|grass|yard|turf)\b",
     "Fairy rings (a ring of dark green grass, sometimes with mushrooms or a dead band): a fungus feeding on buried "
     "wood or thatch. Mostly harmless. Hide the green ring by feeding the lawn evenly; where the band dies, spike the "
     "soil with a fork deeply and soak it, since the fungus makes the soil shed water."),
    (r"\b(?:lawn ?mower|mower)\b[^?]*\bscalp\w*\b|\bscalp\w*\b[^?]*\b(?:grass|lawn)\b",
     "The mower scalping the grass: it's set too low or the ground is uneven. Raise the deck a notch or two (3 to 4 in "
     "for most grass), check the tires are inflated evenly and the deck is level, mow bumps at an angle, and fill low "
     "spots with sandy topsoil. Never cut more than a third of the height at once."),
    (r"\b(?:grass|lawn)\b[^?]*\bgrow\w* (?:too |so |really )?fast\b",
     "Grass growing too fast: spring flush and too much nitrogen. Mow more often rather than lower (never more than a "
     "third off at once), leave the clippings, and skip spring feeding next year; feed in fall instead. It slows when "
     "the weather warms."),
    (r"\b(?:lawn|grass)\b[^?]*\b(?:patchy|patches|matted|crusty)\b[^?]*\bafter (?:the )?(?:winter|snow)\b",
     "A patchy lawn after winter is often snow mold (matted grey or pink patches where snow lay long). Rake the patches "
     "lightly to fluff the grass and let it dry, and most recovers; reseed what doesn't. Next year mow short in late "
     "fall, don't feed late, and spread snow piles out."),
    (r"\b(?:lawn|grass|yard)\b[^?]*\bant (?:hills?|mounds?|nests?)\b|\bant hills?\b[^?]*\b(?:lawn|grass|yard)\b",
     "Ant hills in the lawn: mostly harmless, and they eat pests. Rake the mounds flat when dry, and water deeply, "
     "since ants like dry, sandy soil. For fire ants (painful stings, in the South), use a bait over the mound in the "
     "evening and keep children and pets away from it."),
    (r"\bchinch bugs?\b",
     "Chinch bugs: tiny black bugs with white wings that suck grass dry in hot, sunny patches, which yellow and then "
     "brown. Check by pushing a can with both ends cut out into the edge of a patch and filling it with water: they float "
     "up. Water deeply, cut thatch, and grow an endophyte-rich fescue or rye; insecticidal soap on hot spots."),
    (r"\bzoysia\b[^?]*\b(?:brown\w*|dormant|yellow\w*|dying)\b|\b(?:bermuda|st\.? augustine|centipede)(?: grass)?\b[^?]*\b(?:brown\w*|dormant)\b",
     "Zoysia and other warm-season grass go brown and dormant when the weather cools in fall, and green up again in "
     "late spring. That's normal. Browning in summer is drought or a disease patch: water deeply once a week and look "
     "for a patch that spreads in rings (large patch: water in the morning only)."),
    (r"\b(?:grass|lawn)\b[^?]*\b(?:going|gone|went) dormant\b",
     "Grass going dormant: in a summer drought, cool-season grass goes brown and rests; it isn't dead, and comes back "
     "with rain. Either water deeply every week to keep it green, or let it rest and keep traffic off it. Don't switch "
     "back and forth, and water half an inch every 3 weeks to keep the crowns alive."),
    (r"\b(?:lawn|grass|yard|turf)\b[^?]*\bred thread\b|\bred thread\b[^?]*\b(?:lawn|grass|yard|turf)\b",
     "Red thread (pink or red threads on the leaf tips in tan patches): a fungus of hungry lawns in cool, damp "
     "weather. A light feed of nitrogen clears it, along with mowing with a sharp blade and bagging the clippings "
     "until it goes."),
    (r"\b(?:creeping charlie|ground ivy)\b",
     "Creeping Charlie (ground ivy, a low creeping mint with round scalloped leaves and purple flowers): it loves "
     "shade and damp. Pull it when the soil is moist, getting the runners, thicken the lawn and improve light and "
     "drainage. A broadleaf weed killer works best in fall. In shade it may be easier to accept it."),
    (_NOT_PASTURE + r"[^?]*\b(?:when|how often|what)\b[^?]*\bfertili[sz]\w*\b[^?]*\b(?:lawn|grass|yard)\b|"
     r"\b(?:lawn|grass|yard)\b[^?]*\bfertili[sz]\w*\b",
     "Fertilizing a lawn: cool-season grass (fescue, bluegrass, rye, in the north) mostly in fall, early September and "
     "again in late October or November, with a light feeding in late spring; warm-season grass (Bermuda, zoysia, St. "
     "Augustine, in the south) in late spring and summer while it grows, never in fall. About 1 lb of nitrogen a "
     "1,000 sq ft each time, slow-release, never on frozen or drought-brown grass, and swept off pavement. A soil test "
     "first; leaving the clippings gives about a quarter of what it needs."),
    (_NOT_PASTURE + r"[^?]*\b(?:how (?:high|short|tall|low)|what height)\b[^?]*\b(?:mow|cut)\b|\bmow\w*\b[^?]*\bheight\b",
     "Mowing height: about 3 to 4 in for cool-season grass (fescue, bluegrass) and 1 to 2 in for Bermuda and zoysia, "
     "2.5 to 4 for St. Augustine, higher in heat and shade. Never take more than a third of the blade at once, keep "
     "the blade sharp (a torn tip browns), and mow when it's dry. Taller grass shades out weeds and needs less water."),
    (_NOT_PASTURE + r"[^?]*\b(?:how (?:often|much|long)|when)\b[^?]*\bwater\w*\b[^?]*\b(?:lawn|grass|yard)\b",
     "Watering a lawn: about 1 inch a week, rain included, given in one or two deep soakings early in the morning, "
     "never a little every day (that keeps roots shallow). A tuna can on the lawn shows when an inch has fallen. A "
     "cool-season lawn can go dormant and brown in a summer drought and come back with the rain; water it about half "
     "an inch every 2 to 3 weeks to keep the crowns alive."),
    (r"\bcrab ?grass\b",
     "Crabgrass: it's an annual from seed, so stop the seed: a pre-emergent (or corn gluten meal, weaker) in spring "
     "when the soil reaches 55 F, about when forsythia finishes blooming, and a thick lawn mowed tall, which shades "
     "it out. Pull young plants before they seed; a post-emergent for crabgrass works on young plants only. Overseed "
     "bare spots in fall so it has nowhere to start."),
    (r"\bdandelions?\b[^?]*\b(?:lawn|yard|grass)\b|\b(?:lawn|yard|grass)\b[^?]*\bdandelions?\b",
     "Dandelions in a lawn: dig them with a forked weeder or a stand-up weed puller, getting most of the taproot, "
     "best when the soil is moist; a broadleaf weed killer works best in fall, when they pull it down to the roots. "
     "A thick lawn mowed tall and fed in fall crowds them out. Or let them be: they're edible and early food for bees."),
    (r"\b(?:bare|dead|thin|brown) (?:spots?|patch\w*)\b[^?]*\b(?:lawn|grass|yard)\b|\b(?:fix|repair|patch)\b[^?]*"
     r"\b(?:lawn|grass)\b[^?]*\b(?:spots?|patch\w*)\b",
     "Fixing bare spots: find the cause first (shade, foot traffic, dog urine, grubs, compacted soil). Rake out the "
     "dead grass, loosen the top inch or two, add a little compost, sow seed matching the lawn at the bag's rate, rake "
     "it in lightly, press it down, cover thinly with straw or peat moss, and keep it damp with light daily watering "
     "until it's up. Early fall is best for cool-season grass, late spring for warm-season."),
    (r"\b(?:grass|lawn)\b[^?]*\b(?:shade|shady)\b|\b(?:shade|shady)\b[^?]*\b(?:grass|lawn)\b",
     "Grass for shade: fine fescues (creeping red, chewings, hard fescue) and tall fescue for cool regions, St. "
     "Augustine or some zoysias in the south. Any grass needs about 4 hours of sun; with less, grow a ground cover "
     "(pachysandra, vinca, ajuga, moss) or mulch instead. Thin the lower tree branches to let light in, mow taller, "
     "and seed in fall when the leaves are down."),
    (r"^(?![^?]*\b(?:ponds?|tanks?|aquariums?|aquaponics|water|compost|wine|soil blocks?)\b)[^?]*\baerat\w*\b",
     "Aerating a lawn: with a core aerator (rent one) that pulls plugs, not spikes, which press the soil tighter. "
     "Do it when the grass is growing: early fall for cool-season grass, late spring for warm-season, with the soil "
     "moist. Mark sprinkler heads, go over it twice in a crisscross, leave the plugs to break down, then overseed and "
     "feed. Once a year for heavy clay or busy lawns, every few years otherwise."),
    (r"\bthatch\b|\bdethatch\w*\b",
     "Thatch is the layer of dead stems and roots between the grass and the soil; up to half an inch is healthy, "
     "more keeps water out and breeds disease. Check by cutting out a wedge. Dethatch with a thatch rake or a rented "
     "power rake in early fall (cool-season) or late spring (warm-season), then overseed. Clippings don't cause it; "
     "too much nitrogen and too much water do."),
    (r"\b(?:grass|lawn)\b[^?]*\b(?:yellow\w*|brown\w*|dying|dead)\b|\b(?:yellow|brown|dead) (?:grass|lawn)\b",
     "A lawn turning yellow or brown: most often drought or heat dormancy (it springs back), a dull mower blade, or "
     "dog urine (round spots with a green ring). Others: too much fertilizer (burn), poor drainage, grubs (the turf "
     "peels back like a carpet), or fungus (rings or spreading patches in humid weather). Water deeply, sharpen the "
     "blade, pull back the turf to look for grubs, and a soil test tells if it's iron or nitrogen."),
    (r"\bmoss\b[^?]*\b(?:lawn|grass|yard)\b|\b(?:lawn|grass|yard)\b[^?]*\bmoss\b",
     "Moss in a lawn means the grass is struggling: shade, acid soil, poor drainage, compacted ground or low "
     "fertility. Rake it out, fix the cause (lime by a soil test, aerate, thin the trees, feed), and overseed. Iron "
     "sulfate kills it for a while, but it returns until the cause changes. In deep shade, a moss lawn is a fine "
     "choice in itself."),
    (r"\bgrubs?\b",
     "Grubs (beetle larvae eating the grass roots): the lawn browns in patches that lift like a carpet, and skunks, "
     "raccoons and birds dig. Cut a square foot of turf: more than about 6 to 10 grubs is worth treating. Beneficial "
     "nematodes or milky spore (for Japanese beetles) are the gentle ways; a grub preventer is applied in early "
     "summer, before the eggs hatch. Water and overseed damaged spots in fall."),
    (r"\b(?:weeds?|grass)\b[^?]*\b(?:gravel|driveway|patio|pavers?|sidewalk|cracks?)\b",
     "Weeds in gravel or paving, the natural ways: pull them when the ground is wet, pour boiling water on them, or "
     "use a weed torch (never near dry grass, mulch or in a burn ban). Horticultural vinegar (20%, with gloves and "
     "goggles) burns the tops but most come back from the roots. For the long run, a thick layer of gravel over "
     "landscape fabric, and polymeric sand in paver joints."),
    (r"\bedg(?:e|ing)\b[^?]*\b(?:lawn|grass|flower beds?|beds?|sidewalk|driveway)\b",
     "Edging a lawn: along paving, a string trimmer turned on its side or a powered edger, every few mows. Along a "
     "bed, cut a crisp edge with a half-moon edger or flat spade, straight down about 3 to 4 in, and slope it back "
     "toward the bed; re-cut it a few times a season, or put in steel, aluminum or brick edging set flush with the "
     "soil so the mower runs over it."),
    (r"\bprun\w*\b[^?]*\b(?:hedges?|shrubs?|bush(?:es)?)\b|\b(?:trim|cut)\w*\b[^?]*\bhedges?\b",
     "Pruning shrubs and hedges: those that bloom in spring (lilac, forsythia, azalea) right after they flower; summer "
     "bloomers and evergreens in late winter before new growth. Trim a hedge wider at the bottom than the top so the "
     "light reaches the base, with sharp shears, taking no more than a third a year; never cut evergreens back into "
     "bare wood, it won't regrow. Check for nesting birds first."),
    (r"\b(?:trim|cut|prun|remov)\w*\b[^?]*\b(?:tree )?(?:branch|limb)e?s?\b(?![^?]*\b(?:power line|line|roof)\b)",
     "Cutting a tree branch properly: three cuts. Undercut about a foot out from the trunk, a third of the way "
     "through; cut down from the top just beyond that, so the branch falls without tearing the bark; then cut the "
     "stub just outside the branch collar (the swollen ring where it meets the trunk), never flush. No paint or "
     "sealer needed. Late winter is best. A branch near a power line or over a roof, or above shoulder height with a "
     "chainsaw, is a job for an arborist."),
    (r"^(?![^?]*\bfruit\b)[^?]*\b(?:when|what time of year|best time)\b[^?]*\bplant\w*\b[^?]*\btrees?\b",
     "Planting trees: fall is best in most places (warm soil grows roots while the top rests), from leaf drop until "
     "about six weeks before the ground freezes; early spring is next best. Bare-root trees go in while dormant, "
     "early spring. In the hot south, plant in late fall and winter. Avoid summer heat unless you can water it well."),
    (r"\bhow (?:deep|big|wide)\b[^?]*\b(?:plant|dig|hole)\b[^?]*\btrees?\b|\btrees?\b[^?]*\bhow (?:deep|big|wide)\b",
     "Planting depth for a tree: dig the hole only as deep as the root ball and 2 to 3 times as wide. Find the root "
     "flare (where the trunk widens into roots) and set it at or a little above the soil line, never buried; pull "
     "away burlap and wire, tease out circling roots, backfill with the soil you dug (no amendments), water deeply, "
     "and stake only if it can't stand."),
    (r"\bmulch\w*\b[^?]*\b(?:around |under )?(?:a |the |my )?trees?\b|\bmulch volcano\w*\b",
     "Mulching around a tree: 2 to 3 in of wood chips or shredded bark in a wide ring (out to the drip line if you "
     "can), pulled back 3 to 6 in from the trunk like a donut. Never a mulch volcano, mulch piled up against the "
     "trunk: it rots the bark, invites rodents and girdling roots, and slowly kills the tree. Top it up yearly, and "
     "rake out any piled-up old mulch."),
    (r"\b(?:plant\w*|sow\w*|spread\w*|put down)\b[^?]*\bgrass seed\b|\bseed\w*\b[^?]*\b(?:new )?lawn\b|\bgrass seed\b[^?]*\b"
     r"(?:how long|take|grow|germinat)\w*\b|\bhow long\b[^?]*\bgrass\b[^?]*\b(?:grow|germinat|come up)\w*\b",
     "Planting grass seed: early fall for cool-season grass (late spring for warm-season). Loosen the top inch or two, "
     "rake it smooth, spread the seed at the bag's rate in two passes crosswise, rake it in about 1/4 in, roll or "
     "press it, and cover thinly with straw. Keep the top damp with light watering once or twice a day until it's "
     "up, then water less often and deeper. Ryegrass sprouts in 5 to 10 days, fescue 7 to 14, bluegrass 14 to 30; "
     "first mow at about 3 to 4 in."),
    (r"\bclippings?\b|\bbag\b[^?]*\bmulch\b[^?]*\bgrass\b|\bbag (?:or|vs\.?) mulch\b",
     "Grass clippings: mulch them back into the lawn (grasscycling): they break down fast, add about a quarter of "
     "the lawn's nitrogen and don't cause thatch. Bag only when the grass is very long or wet (clumps smother it) or "
     "diseased. Bagged clippings make good garden mulch or compost greens, but not from a lawn treated with weed "
     "killer for a few mowings."),
    (r"\bclover\b[^?]*\b(?:lawn|yard|grass|rid|kill|good|bad)\b|\b(?:rid of|kill\w*)\b[^?]*\bclover\b|\b(?:lawn|yard)\b[^?]*\bclover\b|\bgrass\b[^?]*\bfull of clover\b",
     "Clover in a lawn: many keep it on purpose. It fixes its own nitrogen and feeds the grass, stays green in "
     "drought, needs little mowing and feeds bees (mind bare feet). It moves in where the soil is low in nitrogen, so "
     "a fall feeding and mowing tall thin it out; a broadleaf weed killer kills it but also the bees' flowers. "
     "Microclover can even be sown into a lawn."),
    (r"\b(?:level|even out|smooth)\w*\b[^?]*\b(?:yard|lawn)\b|\b(?:bumpy|uneven|lumpy)\b[^?]*\b(?:yard|lawn)\b|\b(?:yard|lawn)\b[^?]*\b(?:bumpy|uneven|lumpy)\b",
     "Leveling a yard: for small dips, top-dress with a sandy soil and compost mix no more than 1/2 in at a time, "
     "rake it into the grass so the blades poke through, water, and repeat after it grows through. For deep holes, "
     "cut and lift the sod, fill underneath, and lay it back. For grading the whole yard, slope it away from the "
     "house, about 6 in over the first 10 ft, before seeding; call 811 before digging deep."),
    (r"\bmuddy (?:yard|lawn|backyard|spots?)\b|\b(?:yard|lawn)\b[^?]*\b(?:muddy|soggy|wet|standing water|all mud)\b",
     "A muddy, soggy yard: find where the water comes from (downspouts, a low spot, clay soil). Run downspouts out "
     "10 ft or more, regrade low spots, core-aerate and top-dress clay with compost, and plant water-loving grass or "
     "a rain garden where it pools. For a path used daily, wood chips, gravel or stepping stones. A French drain "
     "carries away water that won't go."),
    (r"^(?![^?]*\b(?:orchard|fruit trees?|apple)\b)[^?]*\b(?:keep|stop|deter|get rid of)\b[^?]*\bdeer\b[^?]*\b(?:yard|"
     r"garden|flowers?|shrubs?|hostas?|plants?)\b",
     "Keeping deer out: a fence 8 ft tall is the only sure way (or two shorter fences 3 to 5 ft apart, which they "
     "won't jump); an electric fence baited with peanut butter teaches them too. Otherwise, rotate deterrents "
     "(egg-based repellent sprays reapplied after rain, motion sprinklers) before they settle into a habit, cover "
     "favorite plants with netting, and choose plants they avoid (boxwood, lavender, daffodils, salvia)."),
    (r"\b(?:wildflower|pollinator) (?:meadows?|gardens?|patch)\b|\b(?:start|plant|grow)\w*\b[^?]*\bwildflowers?\b",
     "Starting a wildflower meadow: pick a sunny spot and clear the grass and weeds completely first (smother it "
     "under cardboard or plastic for a season, or strip the sod): wildflowers lose to grass. Sow a native seed mix for "
     "your region in fall or early spring, mixed with sand for even spreading, pressed in, not buried. The first year "
     "is mostly weeds and annuals; mow it high (6 in) a few times; perennials show by year two or three. Mow once a "
     "year in late winter."),
    (r"\brain gardens?\b",
     "A rain garden is a shallow bowl, 4 to 8 in deep, planted with deep-rooted native plants that like both wet "
     "feet and dry spells, placed to catch runoff from a roof or driveway and let it soak in within a day or two. "
     "Put it at least 10 ft from the house, never over a septic field or where water already stands, about a fifth "
     "to a third the size of the roof area draining to it, and call 811 before digging."),
    (r"\b(?:should|do) (?:i|we) (?:rake|leave|pick up)\b[^?]*\bleaves\b|\brak\w*\b[^?]*\bleaves\b|\bleaves\b[^?]*\b(?:on "
     r"the )?(?:lawn|grass)\b[^?]*\b(?:leave|rake)\b",
     "Raking leaves: a light layer can be mowed into the lawn with a mulching mower, which feeds it. A thick, matted "
     "layer smothers the grass over winter, so rake or blow it off. Use them well: pile them in beds as mulch, around "
     "shrubs, or to make leaf mold. Leave some under shrubs and in corners for overwintering insects and toads."),
    (r"\b(?:compost\w*|leaf mold|leaf mould)\b[^?]*\bleaves\b|\bleaves\b[^?]*\b(?:compost|leaf mold)\b",
     "Composting leaves: shred them first (run the mower over them), which makes them break down several times faster. "
     "Mix about 3 parts leaves to 1 part greens (grass clippings, kitchen scraps, manure), keep the pile as damp as a "
     "wrung-out sponge, and turn it every few weeks. Or make leaf mold: pile shredded leaves alone in a wire ring, wet "
     "them, and leave them a year or two for a fine, crumbly mulch. Skip walnut leaves for the garden."),
)

# Trees and shrubs in the yard (a tree and shrub sweep, 2026-12-13: 26 of 40 went to the model, and "when should I
# prune shrubs/hydrangeas?" asked which fruit): boxwoods, hydrangeas, roses, lilacs, crepe myrtles, an overgrown bush,
# leaves dropping in summer, a dying tree, removing a small tree and roots, how close to the house, fast shade and
# privacy trees, a privacy hedge, arborvitae spacing, moving a shrub and when to plant one, feeding and wrapping trees,
# a split trunk, fungus, bagworms, ivy, felling a small tree, wound paint and a weeping willow. Checked first.
SHRUBS = (
    (r"\b(?:trim\w*|prun\w*|shap\w*)\b[^?]*\bboxwoods?\b",
     "Trimming boxwoods: late spring after the new growth hardens, and again in midsummer if you like it formal; "
     "never after late summer (new growth gets frost-burned). Shear lightly, a little wider at the bottom than the "
     "top so light reaches the base. Every few years, thin by cutting a few branches deep inside to let light in."),
    (r"\bhydrangeas?\b",
     "Pruning hydrangeas depends on the kind. Bigleaf and oakleaf (blue or pink mopheads, lacecaps) bloom on last "
     "year's wood: prune just after flowering, only dead stems and spent heads, never in fall or spring or you cut off "
     "the buds. Panicle and smooth (Limelight, Annabelle) bloom on new wood: cut back in late winter, by a third or "
     "to 18 in. Not sure: in spring, cut only what's dead."),
    (r"\bprun\w*\b[^?]*\broses?\b|\broses?\b[^?]*\bprun\w*\b",
     "Pruning roses: in late winter or early spring as the buds swell (when forsythia blooms). Dead, damaged and "
     "crossing canes out first, then open the middle; cut hybrid teas back to 12 to 24 in, each cut 1/4 in above an "
     "outward-facing bud, slanted. Shrub and landscape roses: shear back by a third. Climbers: only the side shoots, "
     "after flowering. Deadhead all summer, and stop in early fall."),
    (r"\bprun\w*\b[^?]*\blilacs?\b|\blilacs?\b[^?]*\bprun\w*\b",
     "Pruning lilacs: right after they flower (they set next year's buds by midsummer). Deadhead, then each year "
     "cut a third of the oldest, thickest stems to the ground; in three years the whole bush is renewed. A badly "
     "overgrown one can be cut to a foot high in late winter: no flowers for a year or two, then a full bush."),
    (r"\bcrepe myrtles?\b|\bcrape myrtles?\b",
     "Pruning a crepe myrtle: late winter. Take out suckers at the base, crossing and inward branches, and seed heads "
     "within reach; leave the main trunks. Never top it (\"crepe murder\"): it leaves knobby stubs and weak shoots. "
     "Too big for its spot: pick a smaller variety."),
    (r"\b(?:trim\w*|prun\w*|cut\w*)\b[^?]*\bovergrown (?:bush|shrub|hedge)\w*\b|\bovergrown (?:bush|shrub|hedge)\w*\b",
     "An overgrown shrub: renew it over three years: each late winter (after flowering for spring bloomers), cut a "
     "third of the oldest stems to the ground; it fills in from the base. Tough ones (privet, forsythia, dogwood, "
     "lilac, spirea) can be cut to 6 to 12 in at once. Evergreens like boxwood and yew take it slowly; junipers "
     "and arborvitae won't regrow from bare wood."),
    (r"\b(?:tree|maple|oak|birch)\b[^?]*\b(?:losing|dropping|shedding)\b[^?]*\bleaves\b[^?]*\b(?:summer|july|august|june)\b|\bleaves\b[^?]*\b(?:falling|dropping)\b[^?]*\bsummer\b",
     "A tree dropping leaves in summer: most often drought stress: it sheds leaves to save water. Water deeply, "
     "about 10 gallons per inch of trunk width, every week or two in dry spells, and mulch the root zone. Spots or "
     "holes on the leaves mean a fungus or insects; leaves dropping on one side only, or with peeling bark or mushrooms "
     "at the base, the roots or trunk: an arborist."),
    (r"\b(?:save|saving|help)\b[^?]*\b(?:dying|sick|struggling|declining)\b[^?]*\btrees?\b|\b(?:dying|sick) trees?\b",
     "Saving a dying tree: find the cause first: drought (water deeply weekly), soil piled or paved over its roots "
     "(clear it), mulch heaped against the trunk (pull it back), lawn mower or trimmer wounds, girdling roots at the "
     "base, or disease and pests (check the leaves and bark). Mulch the root zone, cut dead branches, and don't "
     "fertilize a stressed tree. A big tree near the house, cracks, or fungus at the base: a certified arborist."),
    (r"\b(?:remove|get rid of|dig (?:up|out))\b[^?]*\bsmall trees?\b|\bsmall trees?\b[^?]*\b(?:remove|dig)\b",
     "Removing a small tree (trunk under about 4 in): cut it at waist height so the trunk is a lever, dig around "
     "the root ball with a spade and cut the roots with loppers or a mattock, then rock it out. Smaller: a weed "
     "wrench pulls it. Fill the hole. Call your utility locate number before digging near lines."),
    (r"\btree roots?\b[^?]*\b(?:yard|lawn|get rid|remove|kill)\b|\b(?:get rid|remove|kill)\w*\b[^?]*\btree roots?\b",
     "Tree roots in a yard: on a living tree, don't cut big roots (over 2 in) within its drip line: it can kill or "
     "topple the tree. Cover surface roots with 2 to 3 in of mulch instead of soil, or a shade bed. After a tree's "
     "removed, its roots rot in a few years; grind the stump and shallow roots, or cut and dig out the ones in the way."),
    (r"\bhow (?:close|near|far)\b[^?]*\btrees?\b[^?]*\b(?:house|home|foundation|building)\b",
     "How close to plant a tree to a house: at least half its mature spread away, so its branches clear the roof: a "
     "small tree (under 30 ft) 10 to 15 ft, a medium one 15 to 20 ft, a large shade tree 20 ft or more, and farther from "
     "septic fields, sewer lines and power lines. Thirsty roots of willows and silver maples go after pipes: keep them "
     "50 ft away."),
    (r"\b(?:fast|quick)\w*\b[^?]*\b(?:shade )?trees?\b[^?]*\bshade\b|\bshade trees?\b[^?]*\bfast\b|\btrees?\b[^?]*\bfast\b[^?]*\bshade\b",
     "Fast shade trees (2 ft or more a year): red maple, tulip poplar, river birch, hybrid poplar, northern "
     "catalpa, London plane, and the oaks pin and willow oak. Avoid silver maple, Bradford pear and hybrid poplar "
     "near the house: weak wood and short lives. Check what's hardy in your zone and suits your soil."),
    (r"\b(?:trees?|shrubs?|plants?|bushes)\b[^?]*\bprivacy\b|\bprivacy\b[^?]*\b(?:trees?|hedge|screen|shrubs?)\b",
     "Privacy trees and hedges: evergreen ones: Green Giant arborvitae (fast, 3 ft a year, deer resistant), "
     "American arborvitae for narrow spots, Norway or white spruce and white pine for space, eastern red cedar for dry "
     "ground, holly and cherry laurel where it's mild. Plant a staggered double row for a fast screen, spaced to their "
     "mature width (Green Giants 5 to 6 ft), and mix kinds so one disease doesn't take them all."),
    (r"\barborvitae\b[^?]*\b(?:apart|spacing|space)\b|\bhow far apart\b[^?]*\barborvitae\b",
     "Spacing arborvitae: Emerald Green 2 to 3 ft apart (center to center) for a solid hedge, Green Giant 5 to 6 ft "
     "(they get 12 to 20 ft wide), American 3 to 4 ft; in a staggered double row, a little wider. At least 3 to 4 ft "
     "from a fence or house so air moves and you can reach them."),
    (r"\btransplant\w*\b[^?]*\b(?:shrubs?|bush(?:es)?)\b|\bmov\w*\b[^?]*\b(?:shrubs?|bush(?:es)?)\b",
     "Moving a shrub: in early spring or fall, on a cool cloudy day. Water it well the day before, tie it in, dig a "
     "root ball about a foot wide for every inch of stem thickness, lift it on a tarp, and replant at the same depth "
     "in a hole twice as wide. Water deeply, mulch, and keep it watered through its first year."),
    (r"\bwhen\b[^?]*\bplant\b[^?]*\b(?:shrubs?|bush(?:es)?|hedges?)\b",
     "The best time to plant shrubs: fall, 6 weeks or more before the ground freezes (warm soil grows "
     "roots, cool air spares the leaves), or early spring. Container plants can go in any time you can water them "
     "through summer. Bare-root only while dormant."),
    (r"^(?![^?]*\b(?:fruit|apple|pear|peach|plum|cherry|citrus|nut)\b)[^?]*(?:\bfertiliz\w*\b[^?]*\btrees?\b|\bfeed\w*\b[^?]*\btrees?\b)",
     "Fertilizing trees: most yard trees need none: their roots share the lawn's feeding and fallen leaves. Feed only "
     "when a soil test or pale, small leaves say so, in early spring or fall, spread over the whole root zone (out "
     "past the drip line), never right at the trunk. Never feed a stressed or newly planted tree; mulch helps more."),
    (r"\bwrap\w*\b[^?]*\btrees?\b[^?]*\bwinter\b|\btree wrap\b",
     "Wrapping a tree for winter: only young thin-barked trees (maple, linden, fruit trees) in their first few "
     "winters, against sunscald: wrap paper tree wrap from the ground up to the first branches in late fall, "
     "overlapping a third, and take it off in spring. A white plastic guard or hardware cloth keeps off rabbits and "
     "voles. Burlap screens shield evergreens from winter wind and salt."),
    (r"\bsplit\w*\b[^?]*\b(?:tree|trunk)\b|\b(?:tree|trunk)\b[^?]*\bsplit\w*\b",
     "A split tree trunk: a split where the trunk forks (a weak crotch) can fail and fall; keep people and cars clear "
     "and call a certified arborist, who may cable and brace it or advise removal. A young tree with a small, fresh "
     "split can be bolted through by an arborist. Never wrap or tie it tight; a big split on a big tree near the house "
     "is a priority."),
    (r"\bfung\w*\b[^?]*\btrees?\b|\btrees?\b[^?]*\b(?:fung\w*|mushrooms?|conks?|shelf)\b|\b(?:mushrooms?|conks?|shelf fung\w*)\b[^?]*\b(?:on|from|at) (?:the |my |our )?(?:tree|trunk|base of)\b",
     "Fungus on a tree: on the leaves (spots, powdery mildew), it's cosmetic: rake up the leaves. Shelf fungi (conks) "
     "or mushrooms on the trunk or at the base mean rot inside the wood or roots: the tree may be weaker than it "
     "looks. A big tree near anything: have a certified arborist check it. Lichen (crusty gray-green patches) is "
     "harmless."),
    (r"\bbagworms?\b",
     "Bagworms (little brown bags hanging on arborvitae, juniper and spruce): pick the bags off by hand from fall to "
     "spring before they hatch (each holds hundreds of eggs) and drop them in soapy water or bin them. In early "
     "summer, when the new bags are under 1/2 in, spray Bt (Bacillus thuringiensis), safe for most else."),
    (r"\bivy\b[^?]*\btrees?\b|\btrees?\b[^?]*\bivy\b",
     "Ivy on a tree: cut every vine at about shoulder height and again at the ground, and pull the vines away from "
     "the trunk in a ring a few feet wide at the base (\"life saver\" cut). Leave the upper vines to die and fall "
     "off; pulling them tears the bark. Keep the ring clear. Gloves: poison ivy looks similar (three leaflets)."),
    (r"\b(?:cut\w*|fell\w*) down\b[^?]*\bsmall trees?\b|\bfell\w*\b[^?]*\bsmall trees?\b",
     "Felling a small tree (under about 6 in): check where it will fall and that it's clear twice its height, plan "
     "two escape routes at 45 degrees back, and wear a helmet, eye and ear protection and chaps with a chainsaw. Cut "
     "a notch on the falling side a third through, then the back cut a little higher, leaving a hinge; step away. "
     "Anything leaning, near a house, a line or bigger: a professional."),
    (r"\b(?:paint|seal|tar)\w*\b[^?]*\b(?:tree )?(?:wounds?|cuts?)\b[^?]*\btrees?\b|\btree (?:wound|cut) (?:paint|sealer|dressing)\b|\bpaint\w*\b[^?]*\btree wounds?\b",
     "Painting a tree wound: no: research shows sealers trap moisture and decay. A clean cut just outside the branch "
     "collar heals best on its own. The exception: oaks pruned in spring and summer where oak wilt is around: a quick "
     "coat of latex paint keeps the beetles off; better still, prune oaks in winter."),
    (r"\bweeping willows?\b",
     "A weeping willow: full sun and plenty of water: they love wet ground (good for a soggy spot). At least 50 ft "
     "from the house, septic, sewer and water lines: their roots seek water. Prune dead and crossing branches in late "
     "winter, and lift the lower branches as it grows. Fast but short-lived (about 30 years) with brittle wood."),
)

# The orchard (an orchard sweep, 2026-12-13: 14 of 40 went to the model, worms in apples got storing them, and curling
# peach leaves got a drought's brown leaves), checked first: fruit for his zone, a pollinator tree, picking apples,
# codling moth and the worms in apples, peach leaf curl, and figs where winters are cold; and (a fruit tree sweep,
# 2026-12-13) black on apple leaves, fruit splitting and young trees through winter.
ORCHARD = (
    # a fruit tree sweep (2026-12-13): black on apple leaves, peaches splitting, young trees through winter
    # sweep 400: cankers on a fruit tree (the model's)
    (r"\bcankers?\b[^?]*\b(?:fruit|apple|pear|peach|plum|cherry|apricot) ?trees?\b|\b(?:fruit|apple|pear|peach|plum|cherry|apricot) "
     r"?trees?\b[^?]*\bcankers?\b",
     "Cankers on a fruit tree: sunken, cracked or discolored patches of bark, often oozing (gummy amber ooze on "
     "peaches, cherries and plums). Prune them out in dry weather, late winter for apples and pears, early summer "
     "for stone fruit: cut a branch canker 6 to 12 in below the edge of the dead bark, and wipe the pruners in "
     "rubbing alcohol between cuts. A canker on the trunk itself can only be cleaned to live bark and watched. Burn "
     "or bin what you cut, never compost it. Cankers get in through wounds, frost cracks and bad cuts, so prune clean "
     "just outside the branch collar and paint young trunks white against sunscald."),
    # a twenty-sixth mixed sweep (2026-12-14): orchard and berry troubles said as they are
    # a forty-second mixed sweep, 2026-12-15: orchard and fruit troubles said as they are
    # a hundred-and-second mixed day (2026-12-16): berries, grapes, rhubarb and asparagus said as they are
    (r"^(?!.*\b(?:muffins?|pancakes?|pies?|jam|jelly|juice|smoothies?|cakes?|bread|buns?|sauce|wine|soup|cobbler|crisp)\b).*\bstrawberr\w*\b[^?]*\bleaves\b[^?]*\b(?:red|purple|brown) (?:spots?|blotch\w*)\b",
     "Red or purple spots on strawberry leaves: a leaf spot fungus (common leaf spot, or leaf scorch when the spots "
     "run together). It rarely hurts the crop much. After harvest, mow or cut the old leaves off and rake them away "
     "(renovating the bed does it), water at the base in the morning, thin crowded plants for air, and choose "
     "resistant kinds when you replant."),
    (r"\bblueberr\w*\b[^?]*\bleaves\b[^?]*\b(?:turning |are |going )?(?:yellow\w*|pale)\b",
     "Yellow blueberry leaves: most often the soil isn't acid enough. Yellow between green veins is iron the plant "
     "can't take up above about pH 5.5. Test the pH; lower it with sulfur worked in around the bush (it takes months), "
     "feed with an acid fertilizer (ammonium sulfate, not nitrate), never lime, and mulch with pine needles, bark or "
     "sawdust. Pale all over is short of nitrogen; leaves going red and yellow in fall are normal."),
    (r"\bblueberr\w*\b[^?]*\b(?:bush\w*|plants?)\b[^?]*\b(?:dying|dead|died|declining)\b",
     "Blueberry bushes dying: usually the roots. They drown in wet clay (root rot) and starve in soil that isn't "
     "acid; they also die of drought in their first years, with shallow roots. Scratch a cane: green under the bark "
     "is alive. Cut dead canes back to green wood, check the drainage (replant in a raised bed of acid mix if it "
     "stays wet), test the pH, and water an inch a week. Canes wilting one at a time in summer is stem blight: cut "
     "them out well below."),
    (r"\braspberr\w*\b[^?]*\b(?:spreading|coming up|popping up)\b[^?]*\b(?:everywhere|all over|into)\b",
     "Raspberries spreading: they send up suckers from their roots, so a patch walks. Keep a row 12 to 18 in wide "
     "and mow or dig out every sucker outside it each spring (pot the good ones up to plant or give away). A strip of "
     "metal or plastic edging set 12 in deep along the row, or a mowed path on each side, holds them."),
    (r"\b(?:blackberr\w*|black raspberr\w*)\b[^?]*\b(?:orange (?:spots?|powder|dust|pustules)|orange rust)\b",
     "Orange spots or powder under blackberry leaves in spring is orange rust, and it can't be cured: the fungus "
     "lives through the whole plant and it will never fruit well. Dig the infected plant out, roots and all, and "
     "bag or burn it before the spores spread to the rest; check wild brambles nearby too. Red raspberries don't "
     "get it."),
    (r"\bgrapes?\b[^?]*\b(?:aren'?t|are not|not|won'?t|never) (?:ripening|ripen|getting ripe)\b|\bgrapes\b[^?]*\b(?:are |taste )?(?:still )?sour\b",
     "Grapes that won't ripen or stay sour: sugar comes from leaves in sun, so too much crop for the vine, a shady "
     "tangle of growth, or lost leaves (mildew, beetles) all leave them sour. Thin to one or two clusters per shoot, "
     "pull a few leaves around the clusters, and let them hang: color comes weeks before sugar, so taste before you "
     "pick, not by color. A late kind in a short, cool season may never ripen; plant an early one."),
    (r"^(?!.*\b(?:grubs?|lawn|grass)\b).*\bjapanese beetles?\b",
     "Japanese beetles: knock them into a can of soapy water early in the morning when they're slow, every day "
     "while they're out (about six weeks in summer); that does more than anything else. Skip the bag traps, which "
     "draw more beetles than they catch. Netting protects grapes and small bushes, and kaolin clay or neem make "
     "leaves less tasty. Milky spore or nematodes on the lawn cut the grubs next year. A grapevine can lose a fifth "
     "of its leaves without hurting the crop."),
    (r"^(?!.*\b(?:muffins?|pancakes?|pies?|jam|jelly|juice|smoothies?|cakes?|bread|buns?|sauce|wine|soup|cobbler|crisp)\b).*\bgooseberr\w*\b[^?]*\b(?:mildew|white (?:powder|fuzz|felt|coating))\b",
     "Mildew on gooseberries is American gooseberry mildew: white felt on the shoot tips and berries that turns "
     "brown. Prune for an open bush so air moves through, cut off the white tips as soon as you see them, go easy on "
     "nitrogen, and plant resistant kinds. Some gooseberry varieties are burned by sulfur sprays, so check yours "
     "before using it; potassium bicarbonate is the safer spray. Affected berries are still fine to eat once rubbed "
     "clean."),
    (r"\bcurrants?\b[^?]*\baphids?\b|\baphids?\b[^?]*\bcurrants?\b",
     "Aphids on currants: the red, puckered blisters on top of the leaves are the currant blister aphid, living "
     "underneath. It looks bad but rarely hurts the fruit. Hose them off, pinch off the worst leaves, and leave the "
     "ladybugs and lacewings to work; insecticidal soap works only early, before the leaves curl around them."),
    (r"^(?!.*\b(?:muffins?|pancakes?|pies?|jam|jelly|juice|smoothies?|cakes?|bread|buns?|sauce|wine|soup|cobbler|crisp)\b).*\brhubarb\b[^?]*\b(?:stalks?|stems?)\b[^?]*\b(?:thin|skinny|spindly|small)\b",
     "Thin rhubarb stalks: the crown is crowded (divide it every 5 to 8 years), too young, picked too hard (take no "
     "more than a third at a time, and stop by early summer), going to flower (cut the flower stalks off) or "
     "hungry. Spread a few inches of compost or rotted manure around it each spring and water in dry spells; the "
     "stalks thicken the year after."),
    (r"\braspberr\w*\b[^?]*\b(?:didn'?t|did not|won'?t|never) (?:fruit|bear|produce)\b|\braspberr\w*\b[^?]*\bno (?:fruit|berries)\b",
     "Raspberries that didn't fruit: summer-bearing kinds fruit on last year's canes, so cutting every cane down in "
     "winter took this year's crop (prune out only the canes that fruited). Winter can also kill the canes back. "
     "Fall-bearing kinds fruit on new canes in late summer, so wait. Shade, a crowded old patch, or drought at bloom "
     "cut the crop too."),
    (r"^(?!.*\b(?:muffins?|pancakes?|pies?|jam|jelly|juice|smoothies?|cakes?|bread|buns?|sauce|wine|soup|cobbler|crisp)\b).*\bblueberr\w*\b[^?]*\b(?:dropping|falling off|fall off|drop)\b",
     "Blueberries dropping before they ripen: drought while they swell (they're shallow-rooted: an inch of water a "
     "week, mulched), poor pollination (plant two kinds that bloom together), too heavy a crop on a young bush, or "
     "mummy berry (shriveled, tan berries: rake up and bury the fallen ones). Ripe ones drop easily; pick every few "
     "days."),
    (r"\bgrape\b[^?]*\bclusters?\b[^?]*\b(?:thin|loose|sparse|straggly|few)\b|\bgrape clusters?\b[^?]*\bberries\b",
     "Thin, loose grape clusters: poor fruit set, most often from cold, wet or windy weather while the vine "
     "bloomed, or a vine growing too hard (prune and feed less). Short on boron can cause it too: a soil test tells. "
     "Some varieties set loose clusters naturally, and loose clusters rot less."),
    (r"^(?!.*\b(?:muffins?|pancakes?|pies?|jam|jelly|juice|smoothies?|cakes?|bread|buns?|sauce|wine|soup|cobbler|crisp)\b).*\basparagus\b[^?]*\b(?:spears?|stalks?)\b[^?]*\b(?:thin|skinny|spindly|small)\b",
     "Thin asparagus spears: stop picking when most come up pencil-thin, it means the crowns are spent for the "
     "year. Let the ferns grow all summer to feed the roots. Thin spears come from a young bed, picking too long "
     "last year, weeds, too little feeding (compost each spring) or an old, crowded bed. A new bed is picked lightly "
     "only from its third year."),
    (r"\bblueberr(?:y|ies)\b[^?]*\b(?:aren'?t|are not|isn'?t|not|won'?t|don'?t|never) (?:producing|fruiting|bearing|making berries|setting fruit)\b|\bno blueberries\b",
     "Blueberries that won't produce, the usual reasons: too young (bushes bear well from year 3 or 4; pick off the "
     "flowers the first year or two), soil not acid enough (they want pH 4.5 to 5.5: test it, and lower it with "
     "sulfur), too little sun, no second variety for pollination (plant two or more kinds that flower together), birds"
     " getting the berries first, or old canes that need pruning out."),
    (r"\bgrapes?\b[^?]*\b(?:rotting|rotten|rot|shrivel\w*|mold\w*|mouldy)\b|\bblack rot\b[^?]*\bgrapes?\b|\bgrapes\b[^?]*\bblack spots?\b",
     "Grapes rotting on the vine: black rot (brown spots, then hard shriveled black mummies), bunch rot (gray mold in "
     "tight clusters in wet weather) or splitting after rain. Pick off and destroy every mummy and rotten bunch, open "
     "the canopy so air moves (pull leaves around the clusters), and keep weeds down under the vine. Next year, a "
     "fungicide spray from bud break to a few weeks after bloom if black rot is common where you are."),
    (r"\bblack knot\b|\b(?:plum|cherry) (?:trees?|branch\w*)\b[^?]*\bblack (?:lumps?|knots?|growths?|swellings?)\b",
     "Black knot on plum or cherry: a fungus that makes black, tarry, swollen knots on twigs and branches. In late "
     "winter, cut every knot out at least 4 inches below it, into clean wood, and burn or bag the cuttings (they "
     "spread spores if left lying). Clean the pruners between cuts. Wild cherries and plums nearby carry it: cut "
     "theirs too."),
    (r"^(?![^?]*\b(?:cherry|peach|plum|apricot|nectarine)\b)[^?]*\btrees?\b[^?]*\b(?:oozing|dripping sap|leaking sap|bleeding sap|weeping sap|sap (?:is )?(?:dripping|running|oozing))\b"
     r"|^(?![^?]*\b(?:cherry|peach|plum|apricot|nectarine)\b)[^?]*\bsap\b[^?]*\b(?:oozing|dripping|leaking|bleeding|running)\b[^?]*\b(?:from|out of|on) (?:the |my |our )?(?:tree|trunk|bark)\b",
     "A tree oozing or dripping sap: maples, birches and walnuts bleed sap from cuts in late winter and spring, which "
     "is normal and stops on its own. Sap with sawdust-like frass or small holes points to borers; sunken, cracked or "
     "dark wet bark with ooze can be canker or a bacterial infection; a sour-smelling ooze running down the trunk is "
     "slime flux. Keep mowers and string trimmers off the trunk, prune in dry weather, and a certified arborist for a "
     "big tree."),
    (r"\b(?:young|new|baby|little|fruit|apple|pear|peach|plum|cherry) trees?\b[^?]*\b(?:died|is dead|dying|didn'?t make it|never leafed out)\b",
     "A young tree that died, the usual reasons: too little water the first summer (it needs a deep soak weekly), "
     "planted too deep (the root flare should show at the soil), roots left circling from the pot, mulch piled against"
     " the trunk, rabbits or voles girdling it, or a wet spot that drowns the roots. Scratch the bark with a nail: "
     "green underneath means it's alive and may leaf out late; brown all the way down means it's gone. Dig it up and "
     "look at the roots before planting another in the same hole."),
    (r"\b(?:citrus|lemon|lime|orange|meyer|grapefruit)\b[^?]*\bleaves\b[^?]*\b(?:yellow\w*|pale)\b|\byellow\w* leaves\b[^?]*\b(?:citrus|lemon|lime|orange tree)\b",
     "Yellow citrus leaves: yellow between green veins is usually hunger for nitrogen, iron or magnesium: feed a "
     "citrus fertilizer with micronutrients. Leaves yellowing all over and dropping is most often too much water or a "
     "pot that doesn't drain (let the top inch or two dry between waterings). Cold drafts and a sudden move indoors do"
     " it too. Check under leaves for scale and mites."),
    (r"\bbranch\w*\b[^?]*\b(?:broke|broken|snapped|split|cracked)\b[^?]*\b(?:fruit|apples|peaches|plums|pears|weight)\b",
     "A branch broken by the weight of fruit: cut it back cleanly to just outside the branch collar or to a healthy "
     "side branch, so it heals, and pick the fruit on it. A branch split part way at a crotch can sometimes be bolted,"
     " but on a young tree a clean cut is better. Next year thin the fruit early (one fruit every 6 to 8 inches on "
     "apples and peaches) and prop heavy branches with a forked board before they bend."),
    (r"\bgrafts?\b[^?]*\b(?:failed|didn'?t take|did not take|died|dead|didn'?t grow|no growth)\b",
     "A graft that didn't take: the usual causes are the cambium layers not lined up on at least one side, the union "
     "drying out (seal every cut surface with grafting wax or tape), scion wood that wasn't dormant, or the graft "
     "moving in the wind. Cut back to clean wood and try again next spring with fresh dormant scions kept in the "
     "fridge; meanwhile let one rootstock shoot grow so the roots stay alive, or bud-graft in late summer."),
    (r"\b(?:apple|pear|fruit) trees?\b[^?]*\b(?:only )?(?:fruits?|bears?|produces?|crops?) every other year\b|\bbiennial bearing\b",
     "A fruit tree bearing every other year (biennial bearing): a heavy crop one year uses up the buds for the next. "
     "Break the cycle by thinning hard in the heavy year, 4 to 6 weeks after bloom, to one fruit every 6 to 8 inches, "
     "and feed and water it well. Some varieties (Honeycrisp, Baldwin) lean that way more than others."),
    (r"\b(?:apples|pears|peaches|plums|fruit)\b[^?]*\b(?:are |were |is )?(?:so |really |too )?(?:tiny|small|little)\b",
     "Small fruit on a tree: too many fruit for the leaves to feed, so thin to one every 6 to 8 inches about a month "
     "after bloom; dry weather while the fruit swells (water deeply every week or two in a drought); a tree too "
     "crowded or shaded, pruned too little; or poor soil. A young tree's first crops are often small."),
    (r"\bpears?\b[^?]*\b(?:rott\w*|rot)\b[^?]*\b(?:on the tree|on the branch)\b|\bpears?\b[^?]*\bbrown (?:inside|in the middle|at the core)\b",
     "Pears rotting on the tree: European pears ripen badly on the tree, going brown and mushy at the core. Pick them "
     "mature but hard (they lift off with a twist, the seeds dark), chill a few days, then ripen on the counter. Brown "
     "spots spreading on the skin are a rot fungus: pick off and bin rotting fruit, and clear the fallen ones."),
    (r"\b(?:cherry|peach|plum|apricot|nectarine) trees?\b[^?]*\b(?:oozing|leaking|bleeding)\b[^?]*\b(?:sap|gum|amber)\b|\b(?:cherry|peach|plum) trees?\b[^?]*\bgumm\w*\b",
     "A stone fruit tree oozing sap (gummosis): a little after an injury is normal. Look at where it comes from: "
     "sawdust-like frass mixed in at the base means peach tree borers; sunken, cracked bark with oozing is canker "
     "(cut out to clean wood in dry weather, prune only when it's dry); widespread oozing after drought or frost is "
     "stress. Keep the trunk clear of mower and trimmer cuts."),
    (r"\b(?:peach|plum|cherry|nectarine|apricot) trees?\b[^?]*\bholes? in (?:the |its )?(?:trunk|bark)\b|\bpeach tree borers?\b|\bholes? in (?:the |my )?(?:peach|plum|cherry) (?:tree|trunk)\b",
     "Holes in a peach or plum trunk: low down near the soil with gummy sap and sawdust is the peach tree borer, a "
     "grub under the bark. Dig them out with a wire or knife in fall or spring, keep the base clear of grass and mulch, "
     "and a trunk spray in midsummer where they're bad. Rows of small neat holes higher up are a sapsucker "
     "(a woodpecker), mostly harmless; a wrap of hardware cloth keeps it off."),
    (r"\b(?:fruit |apple |pear |young )?trees?\b[^?]*\bsuckers? (?:at|around|from) (?:the )?(?:base|bottom|roots?)\b|\brootstock suckers?\b|"
     r"\b(?:fruit |apple |pear |plum |cherry |young )?trees? (?:has|have|is (?:growing|sending up|putting out)) suckers\b",
     "Suckers at the base of a fruit tree come from the rootstock, never the variety you want: cut them off flush at "
     "the root or trunk as soon as they show, summer is best (pulling them off removes the dormant buds too). Keep "
     "mulch off the trunk. Lots of them can mean the top is stressed or dying back."),
    (r"\btent caterpillars?\b|\b(?:webs?|tents?) in (?:the |my )?(?:apple|cherry|fruit|wild cherry)? ?trees?\b",
     "Tent caterpillars: pull the silk tents out by hand or with a stick on a cool morning or evening, when they're "
     "all inside, and drop them in soapy water. Bt sprayed on the leaves while they're small kills them safely. A "
     "healthy tree regrows its leaves; in winter, scrape off the shiny egg masses circling the twigs."),
    (r"\b(?:young |new |little |fruit |apple |pear |peach |plum |cherry )trees?\b[^?]*\b(?:leaning|leans|tipping|tilted)\b",
     "A young tree leaning: straighten it while the ground is soft, after a rain. Drive a stake on the side the wind "
     "comes from, outside the root ball, and tie the trunk loosely with a wide, soft strap (never wire bare against "
     "the bark) so it can still sway a little. Take the stake off after a year, or it grows weak. A tree that "
     "starts leaning suddenly, with the soil heaving at its base, is a root failure: keep people away and call an "
     "arborist."),
    (r"\bblackberr\w*\b[^?]*\b(?:taking over|everywhere|spreading|out of control)\b|\b(?:get rid of|kill|clear)\b[^?]*\bblackberr\w*\b",
     "Blackberries taking over: cut the canes to the ground (thick gloves, loppers), then dig out the root crowns, or "
     "mow the regrowth every few weeks for a season or two until the roots give up. Goats love them. To keep a patch "
     "for berries, mow a wide path around it and cut out the canes after they fruit."),
    (r"\bblueberr(?:y|ies)\b[^?]*\b(?:are |were )?(?:so |really |too )?(?:tiny|small|little)\b",
     "Small blueberries: dry soil while the berries swell (they're shallow-rooted, so water an inch a week and mulch "
     "with pine needles or bark), soil not acid enough (pH 4.5 to 5.5), too much fruit on old bushes (prune out canes "
     "older than about 6 years), or a variety that just bears small ones (lowbush)."),
    (r"\b(?:raspberr\w*|blackberr\w*)\b[^?]*\b(?:crumbly|crumble|fall apart|falling apart)\b",
     "Crumbly raspberries (they fall apart when picked): poor pollination, often from cold or rain during bloom, or "
     "a virus (raspberry bushy dwarf) spread by pollen. Fruit that's crumbly year after year on one plant: dig it out "
     "and plant certified virus-free canes in a fresh spot."),
    (r"\bfigs?\b[^?]*\b(?:isn'?t|aren'?t|won'?t|not|never) (?:ripening|ripen)\b",
     "Figs that won't ripen: too little heat or summer (common up north; a warm, sunny wall helps), too much water "
     "or nitrogen (lush leaves, green fruit), or drought stress. A drop of olive oil on the eye of a nearly full-sized "
     "fig speeds it. Late figs that don't ripen before frost won't later: pinch the new tips in late summer."),
    (r"\b(?:raspberr\w*|blackberr\w*)\b[^?]*\b(?:didn'?t|did not|never) come back\b",
     "Raspberries that didn't come back: winter killed the canes (check for green under the bark), they were cut "
     "or mowed to the ground (summer-bearing ones fruit on last year's canes), or wet roots rotted them (they need "
     "drainage). New shoots from the roots in late spring mean they're alive; nothing by early summer, replant in "
     "a better-drained spot."),
    (r"\belderberr\w*\b[^?]*\b(?:isn'?t|aren'?t|won'?t|not|no|never) (?:flowering|blooming|fruiting|producing)\b",
     "An elderberry not flowering: it's young (most bloom in the second or third year), too shaded (it needs at "
     "least half a day of sun), or pruned wrong (they flower on new and second-year canes, so take out only canes "
     "3 years old and up). Too much nitrogen gives leaves instead of flowers."),
    (r"\b(?:lemon|lime|citrus|orange|meyer)\b[^?]*\b(?:dropping|losing|shedding) (?:its |her |all )?(?:the )?leaves\b",
     "A lemon tree dropping leaves is nearly always a change: moved indoors or out, a draft, a cold window, or "
     "watering. Water when the top inch or two of soil is dry, then soak it; never let it sit in water. Give it the "
     "brightest window or a grow light, keep it above about 55 F, and it regrows. Yellow leaves with green veins: "
     "a citrus fertilizer."),
    (r"\bblack\b[^?]*\b(?:apple|pear|crabapple)\b[^?]*\bleaves\b|\b(?:apple|pear|crabapple) trees?\b[^?]*\bblack spots? on (?:the |its )?leaves\b|\b(?:apple|pear) (?:tree )?leaves\b[^?]*\bblack\b|"
     r"\bsooty mold\b",  # apple scab asked by name keeps its own row
     "Black on apple leaves is usually apple scab: olive-green to black velvety spots in spring that blotch the "
     "leaves and leave corky black spots on the fruit, and leaves dropping by midsummer. It overwinters on fallen "
     "leaves: rake them up or mow them in fall, prune for open air, and plant scab-resistant varieties (Liberty, "
     "Enterprise, Freedom, Pristine). Sprays (sulfur, or captan) only prevent, from green tip through bloom every 7 to "
     "10 days in wet weather. A black film that wipes off is sooty mold, growing on the honeydew of aphids or scale: "
     "deal with the insects and it goes."),
    (r"\b(?:peach|peaches|nectarines?|plums?|cherr\w*|apples?)\b[^?]*\b(?:split\w*|crack\w*)\b|\bsplit pits?\b|"
     r"\bgrapes?\b[^?]*\b(?:split\w*|crack\w*)\b",
     "Fruit splitting: uneven water. After dry weather a heavy rain swells the fruit faster than its skin can stretch "
     "(cherries and plums worst, right before picking), and peaches can also split at the pit when fruit sizes up too "
     "fast early on. Water deeply every week or two in dry spells, mulch to even out the soil's moisture, and thin "
     "heavy crops. Pick ripe fruit before a forecast rain. Cracked fruit rots and draws wasps: pick it up."),
    (r"^(?![^?]*\b(?:deer|rabbits?|voles?|mice)\b)[^?]*?(?:\b(?:protect|winteriz\w*|wrap\w*|guard\w*|prepar\w*)\b[^?]*\b(?:young |new |fruit |baby )?(?:fruit )?trees?\b[^?]*\bwinter\b|"
     r"\bwinter\b[^?]*\b(?:young|new) (?:fruit )?trees?\b|\bsunscald\b|\bwhite (?:paint|wash)\b[^?]*\btrees?\b)",  # deer and gnawers keep theirs
     "Young fruit trees through winter: a cylinder of 1/4 in hardware cloth around the trunk, 2 in out and 2 ft high, "
     "pushed into the soil (voles and rabbits girdle trunks under snow); paint the trunk with white latex paint thinned "
     "half with water, or a light-colored tree guard, against sunscald on cold sunny days; pull mulch back a few inches "
     "from the trunk; water deeply before the ground freezes. A deer cage where deer roam. Don't prune or feed late in "
     "summer: soft new growth freezes."),
    (r"\b(?:what|which)\b[^?]*\bfruit (?:trees?|bushes)\b[^?]*\b(?:zone|grow here|my area|my climate)\b",
     "Fruit trees by hardiness zone, roughly: apples, pears, plums and sour cherries in zones 3 or 4 to 8 (cold-hardy "
     "varieties lower); peaches and sweet cherries 5 to 8; apricots 4 to 8 but bloom early and lose to frost; figs 7 to "
     "10 (8 and up in the ground); citrus 9 and up. Varieties matter as much as fruit: pick ones rated for your zone and "
     "your chill hours, and ask the county extension office's list for your area."),
    (r"\bpollinator tree\b|\bwhat\b[^?]*\bpollin\w*\b[^?]*\b(?:tree|variety|partner)\b",
     "A pollinator tree is a second variety of the same fruit, blooming at the same time, planted within about 50 to "
     "100 ft so bees carry pollen between them. Most apples, pears, sweet cherries and Japanese plums need one; a "
     "crabapple pollinates apples. Peaches, sour cherries, apricots and many European plums are self-fruitful. "
     "Nurseries list pollination groups."),
    (r"\bwhen\b[^?]*\b(?:pick|harvest)\b[^?]*\bapples?\b|\bapples?\b[^?]*\bready to (?:pick|harvest)\b",
     "Picking apples: when the background color (under the red) turns from green to yellow, the seeds are brown, the "
     "flesh tastes sweet, and an apple lifted and twisted upward comes off the spur easily. A few dropping on their own "
     "is a sign. Early varieties ripen in late summer, keepers into October; pick keepers a little firm."),
    (r"\bcodling moth\b|\bworms?\b[^?]*\b(?:apples?|pears?)\b|\b(?:apples?|pears?)\b[^?]*\bworms?\b",
     "Codling moth is the worm in the apple: a moth lays eggs on the young fruit after bloom and the larva tunnels to the "
     "core. Control: thin fruit and bag the keepers (paper or nylon footies) when they're marble-size; pheromone traps "
     "to time sprays; kaolin clay or a spinosad spray at egg-hatch, by the label; and pick up fallen fruit so larvae "
     "don't overwinter. Cardboard bands on the trunk catch larvae to destroy."),
    (r"\bpeach\b[^?]*\b(?:leaf curl|leaves curl\w*|curl\w*)\b|\bleaf curl\b",
     "Peach leaf curl: red, puckered, curling leaves in spring, from a fungus. Nothing cures it once leaves show it: "
     "the tree usually puts out new leaves. Prevent it with one copper or lime sulfur spray while fully dormant in late "
     "fall after leaf drop or late winter before the buds swell, by the label. Rake up the fallen leaves. Some "
     "varieties resist it."),
    (r"\bfigs?\b[^?]*\b(?:cold|winter|zone [5-7]|freez\w*)\b",
     "Figs where winters are cold: a hardy variety (Chicago Hardy, Celeste, Brown Turkey), the warmest spot by a "
     "south wall, and in zone 6 or 7 wrap or bury it for winter, or grow it in a big pot moved into a cool garage once "
     "it's dormant (water once a month). Hardy figs die back in hard cold and fruit on new wood the same year."),
)

# Planting and caring for trees, checked first (a tree sweep, 2026-12-12). Fruit trees keep core/orchard.
# growing more from what he has: mushrooms indoors, sprouts, microgreens, grafting, cuttings, layering and seeds
# (a propagation sweep, 2026-12-12: 33 of 40 went to the model), checked first; the safety in each answer
_NEVER_WILD = (" Eat only what you grew from spawn you bought and can name: anything else that comes up on the "
               "block or the bed, don't eat.")
_GRAFT_KNIFE = " Cut away from your hand and body with a sharp grafting knife: a dull one slips."
_RAW_SPROUTS = (" Sprouts grow in the warm, wet conditions germs like: young children, older people, anyone "
                "pregnant or with a weak immune system should eat them cooked, not raw.")
PROPAGATE = (
    (r"\bcoffee grounds?\b[^?]*\bmushrooms?\b|\bmushrooms?\b[^?]*\bcoffee grounds?\b",
     "Oyster mushrooms on coffee grounds: yes, for a small batch. Use grounds within a day of brewing (they're "
     "already pasteurized by the hot water), mix in oyster grain spawn at about 1 part spawn to 10 of grounds, pack "
     "it in a clean bag or bucket with a few small holes, and keep it dark at room temperature. In 2 to 4 weeks it "
     "turns white all through; then open a hole to the air and light, mist it, and mushrooms come in about a week. "
     "Grounds alone mold easily: a little straw or cardboard mixed in helps." + _NEVER_WILD),
    (r"\bwhite (?:fuzz|mold|stuff|threads?)\b[^?]*\b(?:mushroom|block|bag|log|substrate|jar)s?\b",
     "White fuzz on a mushroom block is almost always the mycelium itself: the mushroom growing through it, and "
     "what you want to see. Even, cottony or rope-like white is healthy. Worry about green, blue-green, black, pink "
     "or orange patches, a slimy or sour-smelling block, or fluffy grey fuzz that grows fast and collapses: those "
     "are molds or bacteria. A spotted block goes outside or in the compost, sealed, not opened indoors." + _NEVER_WILD),
    (r"\bstill air box\b",
     "A still air box: a clear plastic tote turned upside down with two arm holes about 4 in across cut in one "
     "long side (heat a tin can's edge to melt them clean). Wipe it inside with 70% rubbing alcohol, let it settle "
     "for a few minutes, and work slowly inside it so no air stirs: it keeps falling spores off your jars and bags "
     "while they're open. Keep flames away from the alcohol, and let it dry before you light anything."),
    (r"\b(?:humidity|moisture|fresh air|fruiting conditions?)\b[^?]*\bmushrooms?\b|\bmushrooms?\b[^?]*\b(?:humidity|fresh air)\b",
     "Oyster mushrooms fruiting: high humidity, about 85 to 95%, misting the air (not soaking the mushrooms) "
     "2 to 3 times a day or using a tent of plastic with holes; plenty of fresh air (long thin stems and small caps "
     "mean too little); indirect light like a bright room, never direct sun; 55 to 75 F depending on the strain. "
     "Pick them when the cap edges are still curled down, before they flatten and drop spores." + _NEVER_WILD),
    (r"\bsprout\w*\b[^?]*\b(?:jar|mason)\b|\b(?:jar|mason)\b[^?]*\bsprout\w*\b",
     "Sprouting in a jar: 1 to 2 tablespoons of small seed (alfalfa, broccoli) or about 1/2 cup of beans or "
     "lentils in a clean quart jar; soak in cool water 4 to 12 hours, then drain through a screen or cloth lid. "
     "Rinse and drain well 2 to 3 times a day, leaving the jar tipped upside down at an angle so it drains and "
     "breathes, out of direct sun. Ready in 3 to 6 days; a few hours of light at the end greens them. Rinse, dry "
     "them well and keep them in the fridge, eaten within a few days." + _RAW_SPROUTS),
    (r"\b(?:which|what|best|good)\b[^?]*\bseeds?\b[^?]*\bsprout\w*\b",
     "Seeds for sprouting: alfalfa, broccoli, radish, clover, mustard, mung beans, lentils, chickpeas, fenugreek and "
     "sunflower all sprout well. Buy seed sold for sprouting: garden seed can be treated with fungicide. Never "
     "sprout tomato, potato, pepper or eggplant seeds (their sprouts are toxic), and cook kidney and other big "
     "beans' sprouts: raw they carry a lectin that makes people sick." + _RAW_SPROUTS),
    (r"\bsprout\w*\b[^?]*\b(?:mold\w*|slim\w*|smell\w*|rot\w*)\b",
     "Keeping sprouts from going moldy: rinse with cool clean water 2 to 3 times a day, drain them really well "
     "(standing water is the trouble), keep the jar tipped so air moves, out of heat and sun, and start with a "
     "clean jar each batch. Fine white fuzz on the roots that vanishes when you rinse is root hairs, not mold. "
     "Sprouts that are slimy, smell sour or have fuzzy grey, green or black patches go in the compost, all of "
     "them." + _RAW_SPROUTS),
    (r"\b(?:raw )?sprouts?\b[^?]*\b(?:safe|raw|salmonella|e\.? ?coli|sick)\b",
     "Raw sprouts carry a real food-poisoning risk: alfalfa, mung bean, clover and radish sprouts have caused "
     "outbreaks of salmonella and E. coli, because seeds can carry the germs and sprouting's warm wet days grow "
     "them; rinsing doesn't remove it. Most healthy adults eat them without trouble, but cooking them until hot "
     "all through is the safe way." + _RAW_SPROUTS),
    (r"\bmicrogreens?\b[^?]*\b(?:fall\w* over|flop\w*|leggy|tall|thin|stretch\w*|dying|die|wilt\w*)\b",
     "Microgreens falling over: if they're tall, pale and thin, they're stretching for light: put them in the "
     "brightest window or 2 to 4 in under a grow light 12 to 16 hours a day. If they collapse at the soil line with "
     "a pinched, dark stem, it's damping off, a fungus: water from below, don't sow so thick, give them air (a "
     "small fan), and start the next tray in fresh mix and a cleaned tray."),
    (r"\b(?:harvest|cut|pick)\w*\b[^?]*\bmicrogreens?\b|\bmicrogreens?\b[^?]*\b(?:harvest|ready|cut)\w*\b",
     "Harvesting microgreens: most are ready in 7 to 21 days, when the first pair of leaves (the seed leaves) is "
     "open and before many true leaves come; radish and mustard about 7 to 10 days, peas and sunflower 10 to 14. "
     "Cut them with clean scissors just above the soil, rinse and dry, and keep them in the fridge for up to a "
     "week. Most don't regrow: the soil goes to the compost or the chickens."),
    (r"\bmicrogreens?\b[^?]*\b(?:fast\w*|quick\w*|easiest|best|which|what)\b|\b(?:fast\w*|quick\w*|easiest|best|which)\b[^?]*\bmicrogreens?\b",
     "Fastest microgreens: radish, mustard, cress and arugula (about 7 to 10 days), broccoli and kale (8 to 12), "
     "then pea shoots and sunflower (10 to 14, sweet and filling). Basil and cilantro are slow (3 to 4 weeks). Radish "
     "or broccoli is the best first tray."),
    (r"\bwhip(?:[- ]and[- ]| ?& ?)tongue\b",
     "Whip and tongue grafting joins a scion and a rootstock of the same thickness (pencil-thick). Cut each with one "
     "long smooth slanting cut about 1 to 1.5 in long, then a second cut down into each slant a third of the way "
     "from its tip (the tongue). Slide them together so the tongues lock and the green layer under the bark lines "
     "up on at least one side, wrap tightly with grafting tape or a rubber band, and seal the scion's top. It's "
     "done in late winter or early spring, with dormant scions." + _GRAFT_KNIFE),
    (r"\b(?:bud(?:ding)? graft\w*|chip bud\w*|t[- ]bud\w*|budding)\b",
     "Bud grafting (chip or T-budding), for peaches, plums, cherries and apples: in mid to late summer, when the "
     "bark slips, cut a plump bud from this year's growth of the variety you want with a shield of bark, set it into "
     "a matching cut low on the rootstock's stem, and wrap it firmly, the bud itself left uncovered or under one "
     "thin layer of budding tape. After 2 to 3 weeks a green bud means it took; next spring cut the rootstock off "
     "just above it so the bud grows into the tree." + _GRAFT_KNIFE),
    (r"\b(?:when|time|month|season)\b[^?]*\bgraft\w*\b|\bgraft\w*\b[^?]*\b(?:when|time|month|season)\b",
     "When to graft fruit trees: bench grafts (whip and tongue, cleft) in late winter to early spring with dormant "
     "scions, and on trees in the ground as the rootstock's buds start to swell, before full leaf; budding in mid "
     "to late summer when the bark slips. Scions must still be dormant when you graft them, so cut them in "
     "winter and keep them cold." + _GRAFT_KNIFE),
    (r"\b(?:stor\w*|keep\w*)\b[^?]*\bscions?\b|\bscions?\b[^?]*\b(?:stor\w*|keep\w*)\b",
     "Storing scion wood until spring: label each bundle, wrap it in a barely damp paper towel or sawdust inside a "
     "sealed plastic bag, and keep it in the fridge at 32 to 40 F for up to 2 to 3 months. Keep it away from "
     "apples, bananas and other ripening fruit, whose ethylene gas wakes the buds. Throw out any that dried, "
     "molded or whose buds started to swell."),
    (r"\bscions?\b",
     "Collecting scion wood: in mid to late winter, while the tree is fully dormant, cut pencil-thick shoots of last "
     "year's growth, 6 to 12 in long, from a healthy tree of the variety you want, from the sunny outside of the "
     "tree. Skip the fat fruiting buds and the water sprouts. Label them right away and store them cold and moist "
     "until you graft." + _GRAFT_KNIFE),
    (r"\bblueberr\w*\b[^?]*\bcuttings?\b|\bcuttings?\b[^?]*\bblueberr\w*\b|\b(?:root|propagat)\w*\b[^?]*\bblueberr\w*\b",
     "Rooting blueberry cuttings: in early summer, take 4 to 6 in softwood tips from new shoots that are firm but "
     "still bend; or in late winter take pencil-thick hardwood pieces 4 to 5 in long. Strip the lower leaves, dip "
     "the bottom in rooting hormone, and set them 2/3 deep in a mix of peat and perlite (blueberries want acid). "
     "Keep softwood cuttings humid under plastic in bright shade. Roots take 6 to 12 weeks; grow them on a year "
     "before planting out."),
    (r"\bair[- ]?layer\w*\b",
     "Air layering roots a branch while it's still on the plant: on a pencil to finger-thick branch, cut a ring of "
     "bark about 1 in wide all round and scrape the green layer, dust it with rooting hormone, wrap it in a "
     "handful of damp sphagnum moss, then wrap that in plastic tied at both ends and foil to keep the sun off. "
     "Roots show in the moss in 1 to 3 months; then cut the branch off below them and pot it. It works for figs, "
     "apples, citrus, magnolias and many shrubs."),
    (r"\b(?:divid\w*|split\w*)\b[^?]*\brhubarb\b|\brhubarb\b[^?]*\b(?:divid\w*|split\w*)\b",
     "Dividing rhubarb: in early spring as the buds show (or in fall), every 5 to 8 years or when the stalks get "
     "thin. Dig up the crown, cut it with a sharp spade or knife into pieces each with 1 to 3 buds and a good "
     "chunk of root, and replant them 3 ft apart with the buds just under the soil, in rich ground. Don't pick from "
     "the new plants the first year. Only the stalks are food: the leaves are poisonous to people and animals."),
    (r"\b(?:propagat\w*|more|divid\w*|transplant\w*)\b[^?]*\b(?:raspberr\w*|blackberr\w*)\b",
     "Propagating raspberries: they do it themselves. In early spring or fall dig the suckers (new canes coming up "
     "away from the row) with a good piece of root and replant them. Black raspberries and blackberries root at "
     "their tips: bury a cane's tip 2 to 4 in deep in late summer and dig the new plant next spring. Take them only "
     "from healthy plants with no virus (mottled, curled leaves), and plant them where no raspberries grew recently."),
    (r"\bwillow water\b",
     "Willow water as rooting hormone: yes, it helps. Willow holds natural rooting compounds (and salicylic acid). "
     "Cut young willow twigs into short pieces, about a cup of them, soak them in a quart or two of water for 1 to "
     "2 days (or pour boiling water over them and let it cool overnight), then stand your cuttings in it overnight "
     "or water them with it. It keeps a month or two in the fridge. It's gentler than store powder, not stronger."),
    (r"\b(?:root\w*|propagat\w*|grow\w*)\b[^?]*\bwillow\b[^?]*\bcuttings?\b|\bwillow cuttings?\b",
     "Rooting willow: the easiest tree there is. In late winter or early spring cut pencil to thumb-thick pieces "
     "from last year's growth, 8 to 12 in long (or poles several feet long, for a living fence), and push them "
     "2/3 into moist ground, right way up (buds pointing up), or stand them in a jar of water until roots show. "
     "Keep them watered the first summer. Keep willows at least 50 ft from wells, septic lines and pipes: their "
     "roots go after water."),
    (r"\btrue to (?:type|variety|seed)\b|\b(?:apple|pear|fruit|peach) (?:seeds?|pips?)\b[^?]*\b(?:grow|same|true)\b|"
     r"\b(?:apple|pear|peach) trees?\b[^?]*\bfrom (?:a |the )?(?:seeds?|pips?|cores?)\b",
     "Apple seeds don't grow true: every seed is a cross between its tree and whatever pollinated it, so the new "
     "tree's apples will be different and usually small and sour (good for cider or a rootstock, now and then a "
     "great new one), and a seedling apple takes 6 to 10 years to fruit. To get the same apple, graft it. Peaches "
     "and apricots come closer to their parents from seed, though still not exact."),
)


# the perennial fruits, nuts and vegetables (a perennials sweep, 2026-12-12: 35 of 40 went to the model, harvesting
# horseradish and hazelnuts got "which crop?" and walking onions got onions from seed), after `PROPAGATE`; the
# safety in each answer
PERENNIAL = (
    (r"\brenovat\w*\b[^?]*\bstrawberr\w*\b|\bstrawberr\w*\b[^?]*\b(?:renovat\w*|renew\w*|after harvest)\b"
     r"|\bstrawberr\w*\b[^?]*\b(?:plants|bed|patch)\b[^?]*\b(?:are|is) (?:old|getting old|worn out)\b",
     "Renovating a June-bearing strawberry bed, right after harvest: mow or cut the leaves to about 1 in above the "
     "crowns, narrow the rows to 6 to 12 in wide by tilling or hoeing out the edges, thin the plants to 4 to 6 in "
     "apart keeping the young ones, then fertilize lightly, weed, and water well. Replant a bed every 3 to 5 years, "
     "in new ground."),
    (r"\b(?:plant\w*|put in)\b[^?]*\basparagus\b|\basparagus crowns?\b",
     "Planting asparagus crowns: in early spring, as soon as the ground can be worked, in full sun and well-drained "
     "soil cleared of perennial weeds (it'll be there 20 years). Dig a trench 6 to 8 in deep, spread the crowns' "
     "roots over a ridge of compost 12 to 18 in apart, cover with 2 in of soil and fill the trench as the spears "
     "grow. Pick none the first year, a little the second, fully from the third."),
    (r"\b(?:harvest|pick|cut)\w*\b[^?]*\basparagus\b|\basparagus\b[^?]*\b(?:harvest|pick|cut)\w*\b",
     "Harvesting asparagus: cut or snap spears 6 to 8 in tall, before the tips loosen, just at or below the soil, "
     "every day or two in spring. In its third year pick for 2 to 3 weeks, then 6 to 8 weeks once settled; stop "
     "when most spears come up thinner than a pencil, and let the ferns grow all summer to feed the roots. Cut the "
     "dead ferns in late winter. The red berries on female plants are poisonous."),
    (r"\brhubarb\b[^?]*\b(?:leaves?)\b[^?]*\b(?:poison\w*|toxic|safe|eat)\w*\b|\b(?:poison\w*|toxic)\b[^?]*\brhubarb\b",
     "Rhubarb leaves are poisonous: they hold a lot of oxalic acid, enough to make people and animals sick. Eat "
     "only the stalks; cut the leaves off and put them on the compost (they're fine there), never feed them to "
     "livestock, and keep them from children and pets. After a hard freeze, stalks that go limp or mushy are best "
     "thrown out too."),
    (r"\b(?:stop|quit|when)\b[^?]*\b(?:pick\w*|harvest\w*|pull\w*)\b[^?]*\brhubarb\b|\brhubarb\b[^?]*\bstop\w*\b",
     "When to stop picking rhubarb: around early summer (late June or early July in most of the north), when the "
     "stalks get thin; take no more than a third to half of the stalks at a time, pulling them with a twist at the "
     "base. Then let it grow so the roots fill up for next year. Don't pick it the first year after planting, only "
     "a little the second. Only the stalks are food: the leaves are poisonous."),
    (r"\brhubarb\b[^?]*\b(?:flower\w*|bolt\w*|seed\w*)\b",
     "Rhubarb flowering is normal, often from heat, dry spells or an old crowded plant. Cut the flower stalk off at "
     "the base as soon as it shows, so the plant puts its strength into the leaves and roots; the stalks stay "
     "safe to eat. Water it in dry spells, feed it with compost, and divide a plant over 5 to 8 years old."),
    (r"\b(?:harvest|dig)\w*\b[^?]*\bhorseradish\b|\bhorseradish\b[^?]*\b(?:harvest|dig|ready)\w*\b",
     "Harvesting horseradish: dig the roots in late fall after a frost or two (that's when they're hottest) or in "
     "early spring; loosen the soil deeply and lift them. Keep the side roots pencil-thick for replanting. Store them "
     "unwashed in a bag in the fridge or in damp sand. Grate it outdoors or by an open window: the fumes sting eyes "
     "and nose hard."),
    (r"\bhorseradish\b",
     "Growing horseradish: plant a piece of root 8 to 10 in long at a slant, the thick end up and 2 to 3 in down, "
     "in early spring, in sun and deep loose soil. Plant it where it can stay: any bit of root left grows back, so "
     "a big pot or a corner bed works. It's ready the first fall."),
    (r"\bartichokes?\b(?![^?]*\bjerusalem\b)",
     "Growing globe artichokes: perennial in mild winters (zone 7 and warmer), grown as an annual elsewhere. Start "
     "seed indoors 8 to 10 weeks before the last frost, and set the plants out after 10 days or more below 50 F "
     "(that chill makes annual ones bud the first year). Full sun, rich soil, 3 to 4 ft apart, steady water. Cut "
     "the buds while tight, before the scales open. In cold places mulch heavily or grow them as annuals."),
    (r"\bginger\b[^?]*\b(?:grow\w*|plant\w*|root|rhizomes?)\b|\bgrow\w*\b[^?]*\bginger\b",
     "Growing ginger: buy plump organic ginger with bumpy buds, soak it overnight, and plant pieces with a bud or two "
     "an inch deep in a wide pot of rich, loose potting mix in early spring. Keep it warm (70 to 85 F) and just "
     "moist, in bright light without hot midday sun. It takes 8 to 10 months: dig some young ginger from 4 months, "
     "or all of it when the leaves die back. Bring it in before nights drop below 50 F."),
    (r"\bcranberr\w*\b",
     "Growing cranberries: they need very acid soil (pH 4 to 5.5), mostly peat and sand, steady moisture and full "
     "sun; a home bed is a lined area of peat and sand, flooded or watered with rainwater, not a bog. Plant rooted "
     "cuttings in spring, 1 ft apart; they spread by runners and fruit from year 3. Pick in fall when red. "
     "Lingonberries are an easier relative for an ordinary acid bed."),
    (r"\bkiwi\b[^?]*\b(?:not |isn'?t |won'?t |no )?(?:fruit\w*|produc\w*|bear\w*|flower\w*)\b",
     "A kiwi vine that won't fruit, the usual causes: there's no male (kiwis need a male plant within about 50 ft, one "
     "per 6 to 8 females); it's too young (hardy kiwis take 3 to 7 years, often longer); a late frost killed the "
     "flower buds; or it's pruned wrong: fruit comes on shoots from last year's wood, so cut back the long, leafy "
     "growth in summer and thin in winter without taking it all."),
    (r"\bkiwi\b",
     "Growing hardy kiwi (kiwiberry): hardy to about -25 F, with grape-sized fruit eaten skin and all. Plant at least "
     "one male for up to 8 females, 10 to 15 ft apart, in sun or part shade and well-drained soil, on a strong "
     "T-bar trellis or pergola: the vines grow 20 ft or more. Shelter them from late frosts. Fruit from 3 to 7 years."),
    (r"\bpawpaws?\b[^?]*\b(?:ripe|ready|pick\w*|harvest\w*)\b",
     "Ripe pawpaws: late summer to early fall; they give slightly when pressed, like a ripe peach, smell fruity, and "
     "many drop when you shake the tree gently. The skin may yellow or freckle. They keep 2 to 3 days at room "
     "temperature or a week in the fridge. Eat the soft yellow flesh and leave the skin and the large seeds, which "
     "are toxic; a few people get an upset stomach from them."),
    (r"\bpawpaws?\b",
     "Growing pawpaws: a native understory tree to about 15 to 25 ft, hardy to zone 5. Plant two different "
     "varieties for pollination, from potted trees (they hate root disturbance), in rich, moist, well-drained soil. "
     "Shade the young ones the first year or two, then full sun gives the most fruit, from 4 to 8 years. Flies "
     "pollinate them: a poor crop can be helped by hand with a small brush."),
    (r"\bpersimmons?\b[^?]*\b(?:ripe|ready|pick\w*|harvest\w*|puckery|pucker\w*|astringent|chalky)\b",
     "Ripe persimmons: American persimmons and astringent Asian kinds (Hachiya) are eaten only when fully soft, "
     "like jelly; unripe they pucker your mouth, and a frost isn't needed, just time. Non-astringent kinds (Fuyu) "
     "are eaten firm, like an apple, when fully orange. Pick with a bit of stem on and let the astringent ones soften "
     "indoors. Eating a lot of unripe astringent persimmon can form a hard mass in the stomach."),
    (r"\bpersimmons?\b",
     "Growing persimmons: American persimmon is hardy to about -25 F, Asian kinds to about 0 to 10 F. Plant a "
     "grafted tree in sun and well-drained soil, 15 to 20 ft apart; American ones usually need a male and female, "
     "most Asian ones fruit alone. Little pruning, few pests. Fruit from 3 to 6 years."),
    (r"\bmulberr\w*\b",
     "Growing mulberries: easy and fast, hardy to about zone 4 to 5. Full sun, any decent soil, 20 to 30 ft apart for "
     "full-size trees (a dwarf kind like Dwarf Everbearing fits a pot). Most fruit alone. The berries ripen over "
     "weeks in early summer: spread a sheet and shake the branches. Plant them away from paths and parking: the "
     "fruit stains. White mulberry is invasive in some places."),
    (r"\b(?:harvest|pick|gather)\w*\b[^?]*\bhazelnuts?\b|\bhazelnuts?\b[^?]*\b(?:harvest|ready|pick)\w*\b",
     "Harvesting hazelnuts: in late summer to early fall when the husks begin to brown at the edges and the nuts "
     "slip out of them easily; pick them a little early or rake them up quickly, before the squirrels and jays do. "
     "Dry them in their husks in an airy place 2 to 3 weeks, then husk and store them in the shell somewhere cool "
     "and dry, or shelled in the freezer."),
    (r"\bhazelnuts?\b|\bfilberts?\b",
     "Growing hazelnuts: shrubs 10 to 15 ft tall, hardy to about -30 F for American and hybrid kinds. Plant at least "
     "two different varieties for pollination, 10 to 15 ft apart, in sun and well-drained soil. They fruit from 3 to "
     "5 years. Eastern filbert blight kills European kinds in the East: choose resistant varieties there."),
    (r"^(?![^?]*\b(?:under|near|beside|around|next to|by)\b)[^?]*?(?:\b(?:plant\w*|grow\w*|start\w*)\b[^?]*\bwalnut "
     r"(?:trees?|seedlings?)\b|\bwalnut trees?\b[^?]*\bplant\w*\b)",
     "Planting walnut trees: black walnuts are easiest from the nut. In fall, plant fresh nuts (husk on or off) 2 to 3 "
     "in deep where the tree will stay, since they grow a long taproot and hate moving, with hardware cloth over the "
     "spot against squirrels; they sprout in spring after the winter's cold. Bare-root seedlings or grafted English "
     "(Persian) walnuts go in early spring. Full sun and deep, well-drained soil, 30 to 50 ft apart, and well away from "
     "the garden: their roots give off juglone (ask \"what won't grow under a walnut?\"). Nuts come in about 8 to 12 "
     "years from a seedling, 4 to 7 from a grafted tree."),
    (r"\b(?:harvest|gather|pick)\w*\b[^?]*\bblack walnuts?\b|\bblack walnuts?\b[^?]*\b(?:harvest\w*|falling|dropping|on the ground)\b",
     "Harvesting black walnuts: gather them in fall as soon as they drop, when the husks are still green to yellow "
     "and a thumb dents them, before they turn black and mushy (that darkens and spoils the nutmeat). Wear gloves: "
     "the husk stains skin black for weeks. Husk them within days, wash, and cure them in the shell 2 to 3 weeks "
     "in a dry, airy place out of reach of squirrels."),
    (r"\b(?:under|near|beside|around)\b[^?]*\bwalnut\b|\bwalnut\b[^?]*\b(?:juglone|toxic|kill\w*|won'?t grow|nothing grows)\b",
     "Nothing grows under a black walnut because of juglone, a natural chemical from its roots, leaves and hulls, "
     "which stunts and kills many plants out to the edge of its branches and beyond: tomatoes, potatoes, peppers, "
     "apples, blueberries, rhododendrons. Grow tolerant ones there instead (squash, beans, onions, beets, corn, "
     "raspberries, black raspberries) or use raised beds lined against the roots, and keep walnut leaves and hulls out "
     "of the compost for the garden. Walnut shavings are poisonous to horses' feet."),
    (r"\bpecans?\b[^?]*\b(?:how long|years?|produc\w*|bear\w*|nuts)\b",
     "A pecan tree takes about 6 to 10 years from planting a grafted tree to its first real crop (10 to 20 from "
     "seed), and full crops at 15 to 20. They often bear heavily one year and lightly the next. Plant two different "
     "kinds for pollination."),
    (r"\bpecans?\b",
     "Growing pecans: big trees, 70 to 100 ft, for long hot summers (zone 6 to 9). Plant two different grafted "
     "varieties 35 to 60 ft apart in deep, well-drained soil, with the tap root straight down; water deeply the first "
     "years. Northern varieties suit the edge of their range. Zinc is often short: yellow, small leaves."),
    (r"\bchestnuts?\b",
     "Growing chestnuts: Chinese and hybrid chestnuts resist the blight that wiped out the American chestnut. Plant "
     "two or more trees (they need a different tree to pollinate) 30 to 40 ft apart in sun and acid, well-drained "
     "soil; they die in wet ground. Nuts from 3 to 5 years. Gather the nuts daily in fall as the spiny burs open, "
     "with thick gloves, and cool them soon: they spoil and dry fast."),
    (r"^(?![^?]*\bcuttings?\b)[^?]*\bgooseberr\w*\b",
     "Growing gooseberries: a hardy, shade-tolerant bush to 3 to 5 ft. Plant in fall or early spring in part shade or "
     "morning sun, cool rich soil, 4 to 5 ft apart; mulch well. Prune in winter to an open bush, keeping stems under "
     "3 years old. Pick in early summer. Wear gloves: they're thorny. In some areas they host white pine blister "
     "rust and are restricted: check your state's rules."),
    (r"^(?![^?]*\bcuttings?\b)[^?]*\bcurrants?\b",
     "Growing currants: easy, hardy bushes for part shade, 4 to 5 ft apart in rich, moist soil with mulch. They fruit "
     "on 1 to 3 year old wood: each winter cut out the oldest canes at the base, keeping 8 to 12. Pick whole "
     "clusters in early to mid summer. Black currants are restricted in some states for white pine blister rust; "
     "choose resistant varieties."),
    (r"\bhoneyberr\w*\b|\bhaskap\b",
     "Growing honeyberries (haskap): very hardy (to about -40 F), early fruiting bushes 4 to 6 ft tall. Plant two "
     "different varieties that bloom together, 4 to 5 ft apart, in sun or part shade and moist soil. The berries "
     "look ripe (blue) before they are: wait until they're purple inside, about a week later. Net them from birds."),
    (r"\bserviceberr\w*\b|\bjuneberr\w*\b|\bsaskatoons?\b",
     "Growing serviceberries (Juneberries, saskatoons): native shrubs or small trees, very hardy, with blueberry-like "
     "fruit in June. Full sun for most fruit, most soils, 6 to 15 ft apart depending on the kind; most fruit alone. "
     "Net them from birds. Cedar-apple rust and fire blight can show up: prune out blackened shoots."),
    (r"\bsea buckthorn\b",
     "Growing sea buckthorn: a very hardy, drought- and salt-tolerant shrub that fixes its own nitrogen. Plant one "
     "male for every 6 to 8 females, in full sun and well-drained, even poor soil. Its sour orange berries come from "
     "year 3 to 4; cut whole fruiting branches and freeze them, then knock the berries off. It's very thorny and "
     "suckers widely: give it room or a mowed border."),
    (r"\baronia\b|\bchokeberr\w*\b",
     "Growing aronia (black chokeberry): a tough native shrub, 4 to 6 ft, for sun or part shade and almost any soil, "
     "wet or dry; it fruits alone. Plant 3 to 6 ft apart. The berries are ripe in late summer but best picked a few "
     "weeks later; very astringent fresh, they're used in juice, jam, baking and dried. Thin out the oldest stems "
     "after a few years. Don't confuse it with chokecherry, whose pits and leaves are poisonous."),
    (r"\b(?:easiest|best|easy|good)\b[^?]*\bperennial (?:vegetables|veggies|food|crops)\b|\bperennial (?:vegetables|veggies)\b",
     "The easiest perennial vegetables: asparagus, rhubarb (stalks only), sunchokes, walking onions, chives, "
     "Good King Henry, sorrel, horseradish, sea kale, perennial kale (in mild winters), and in warm places "
     "chayote and globe artichokes. Plant them where they can stay, at the garden's edge, with the spreaders "
     "(sunchokes, horseradish, mint) kept apart."),
    (r"\bsunchokes?\b[^?]*\b(?:spread\w*|contain\w*|invasive|taking over|get rid)\b|\bjerusalem artichokes?\b[^?]*\b(?:spread\w*|contain\w*|invasive)\b",
     "Keeping sunchokes from spreading: every tuber left behind grows, so plant them in their own bed away from the "
     "garden, or in a big container or a bed with a barrier 18 to 24 in deep. Dig thoroughly each fall and winter, "
     "and mow or pull any that come up where they shouldn't. To get rid of them, cut them down before they flower "
     "for a season or two so the tubers starve."),
    (r"\bsunchokes?\b|\bjerusalem artichokes?\b",
     "Growing sunchokes (Jerusalem artichokes): plant tubers 4 in deep, 12 to 18 in apart, in spring, in sun and any "
     "soil. They grow 6 to 10 ft tall with sunflowers in fall; dig the tubers after frost and through the winter, "
     "as needed (they keep best in the ground). They cause gas for many people at first: eat a little, cooked. They "
     "spread hard: plant them apart."),
    (r"\bwalking onions?\b|\begyptian (?:walking )?onions?\b|\btree onions?\b",
     "Growing walking (Egyptian) onions: plant the little top bulbs (bulbils) 1 to 2 in deep, 6 in apart, in late "
     "summer or fall, or divide a clump in spring. A perennial, it grows green onions early in spring; then it "
     "makes clusters of small bulbs on top of the stalks, which bend over and plant themselves a foot or two "
     "away (the walking). Pick the greens any time, and the bulbils for pickling; thin the clumps every few years."),
    (r"\bfood forests?\b|\bforest gardens?\b",
     "Planting a food forest: design it in layers on the land's sun: tall nut trees (chestnut, walnut, pecan) to the "
     "north, then fruit trees, then berry bushes, herbs and perennial vegetables, ground covers, vines and roots. "
     "Start with the trees and their spacing (as wide as they'll be grown), mulch each with wood chips, plant "
     "nitrogen fixers (sea buckthorn, goumi, clover) and pollinator flowers between, and fill in over years. Begin "
     "small, near the house, and water the young trees the first two summers. Keep black walnut away from the "
     "rest."),
)


TREES = (
    # a fifty-seventh mixed sweep, 2026-12-15: tree and woodlot troubles said as they are
    (r"\bmaples?\b[^?]*\b(?:black|tar) spots?\b|\btar spot\b",
     "Black spots on maple leaves are tar spot, a fungus that looks bad but rarely harms the tree: it drops the"
     " leaves a little early. Rake up and bag or burn the fallen leaves in the fall (the spores overwinter in "
     "them), and it gets lighter over a few years. No spraying is needed on a big tree."),
    (r"\bdead (?:branch|limb)\w*\b[^?]*\b(?:over|above|hanging over)\b|\b(?:branch|limb) is dead\b",
     "A dead branch over a driveway, a roof or where people walk is a hazard: it can drop without wind. Keep "
     "people and cars out from under it. A small one you can reach from the ground can be cut with a pole saw "
     "(three cuts: undercut, then top cut further out, then the stub at the branch collar). Anything big, high,"
     " over a building or near a power line is a job for an insured arborist, never a ladder and a chainsaw."),
    (r"\b(?:pine|spruce|fir|evergreen|hemlock)\b[^?]*\bneedles?\b[^?]*\b(?:turning |going |are )?(?:brown|yellow|red)\b|\b(?:brown|yellow) needles\b",
     "Pine needles turning brown: look at which ones. The older, inner needles yellowing and dropping in the "
     "fall is normal needle drop: every pine sheds its 2 to 4 year old needles. New needles at the tips "
     "browning points to drought or winter burn (water deeply before the ground freezes), road salt, or a "
     "needle blight or tip blight (brown bands or tiny black dots): cut out dead tips in dry weather. A whole "
     "tree browning from the top or all at once may be beetles or root trouble: an arborist should look."),
    (r"\b(?:cedar|arborvitae|juniper|thuja)\b[^?]*\b(?:yellow|brown)\w*\b[^?]*\b(?:inside|inner|in the middle|interior)\b",
     "A cedar or arborvitae turning yellow or brown inside in the fall is normal: it sheds its old inner "
     "foliage every year, and the outside stays green. Worry only if the outer tips brown (drought, winter "
     "burn, dogs, or bagworms: pick the little bags off) or it browns on one side."),
    (r"\b(?:tree|oak|maple|birch|pine|spruce|ash|elm|willow|cedar|sapling|walnut)\b[^?]*\bbark\b[^?]*\b(?:peel\w*|falling off|coming off|flaking|sloughing)\b|\bbark\b[^?]*\b(?:peel\w*|falling off|coming off) (?:the |my |our )?(?:tree|oak|maple|birch|pine|spruce|ash|elm|willow|cedar|sapling|walnut)\b",
     "Bark peeling off a tree: on a birch, sycamore, shagbark hickory, silver maple or river birch it's normal,"
     " as the bark sheds as the trunk grows. Bark falling off in patches with bare wood under it on other trees"
     " is a sign of trouble: sunscald or frost cracks on the southwest side, a lightning strike, or borers or "
     "canker underneath. Look for holes, sawdust, or the bark sounding hollow when tapped; bare wood all around"
     " the trunk means the tree will die."),
    (r"\b(?:tree )?roots?\b[^?]*\b(?:lifting|heaving|cracking|pushing up|raising)\b[^?]*\b(?:sidewalk|driveway|patio|path|walk|slab)\b",
     "Tree roots lifting a sidewalk: cutting a big root close to the trunk can kill the tree or make it fall, "
     "so call an arborist before cutting anything over 2 in thick or within about 5 times the trunk's width of "
     "it. Options: grind the raised edge flush, lift and reset the slab with a root barrier, or reroute the "
     "path around in gravel or mulch. Next time, plant trees at least 10 ft from paving."),
    (r"\bbirch\w*\b[^?]*\b(?:dying|dead|bare)\b[^?]*\b(?:top|crown)\b|\b(?:tree|birch|ash)\b[^?]*\bdying from the top\b",
     "A birch dying from the top down is often the bronze birch borer: look for D-shaped exit holes and ridges "
     "on the bark of the upper trunk. It attacks birches stressed by heat and drought, so water deeply in dry "
     "spells and mulch the roots. An arborist can treat a tree with less than about a third of the crown dead; "
     "past that it usually goes. River birch resists it, if you replant."),
    (r"\bwoodpeckers?\b[^?]*\b(?:holes?|pecking|drill\w*)\b[^?]*\b(?:in|on) (?:the |my |our |a )?(?:tree|trunk|tree|oak|maple|birch|pine|spruce|ash|elm|willow|cedar|sapling|walnut)\b|\brows of (?:small )?holes\b[^?]*\btree\b",
     "Woodpeckers making holes in a tree: rows of neat, small holes in lines around the trunk are a sapsucker "
     "drinking sap. A healthy tree usually lives with it; wrap the spot with burlap or hardware cloth for a "
     "season if it's a small or favorite tree. Ragged, bigger holes and digging mean they're after insects in "
     "the wood, a sign the tree may have borers or rot, so have it looked at. Woodpeckers are protected: never "
     "harm them."),
    (r"\bwillows?\b[^?]*\b(?:dropping|losing|shedding|breaking)\b[^?]*\b(?:branch\w*|limbs?|twigs)\b",
     "A willow dropping branches: willows have weak, brittle wood and shed twigs and small branches all the "
     "time, more after wind and storms, so some is normal. Big limbs falling, a lean, or rot and fungus at the "
     "base mean it's weakening (they're short-lived trees). Keep it away from where people sit, park or play, "
     "and have an arborist thin and check a big one near a building."),
    (r"\b(?:tree|oak|maple|birch|pine|spruce|ash|elm|willow|cedar|sapling|walnut)\b[^?]*\b(?:big |large |long |deep )?crack\w*\b[^?]*\b(?:trunk|bark)\b|\btrunk\b[^?]*\b(?:is )?(?:cracked|split\w*)\b",
     "A crack in a tree's trunk: a long vertical crack on the south or west side that opens in cold snaps is a "
     "frost crack; it often seals over and the tree lives. A crack that goes deep, runs through the trunk, sits"
     " where two big stems meet in a V, or comes with a lean, rot or fungus is a failure waiting to happen: "
     "keep people out from under it and have an arborist look soon, especially near a house. They can sometimes"
     " cable or brace it."),
    (r"\b(?:young |new |little )?(?:tree|sapling|seedling)\b[^?]*\b(?:i|we) (?:just )?planted\b[^?]*\b(?:wilt\w*|droop\w*|dying|brown\w*)\b|\bnew(?:ly)? planted (?:tree|sapling)\b[^?]*\b(?:wilt\w*|droop\w*|dying)\b",
     "A newly planted tree wilting: almost always water, too little or too much. Dig a finger in at the root "
     "ball, not just the soil around it: dry, soak it slowly (a hose trickling 20 minutes, or a bucket with a "
     "hole) about twice a week the first year; soggy, let it dry. Check it isn't planted too deep (the flare at"
     " the trunk's base should show) and the burlap, wire and twine are off the top. Some leaf drop is "
     "transplant shock and new leaves come."),
    (r"\bdeer\b[^?]*\b(?:rubbed|rubbing|stripped|scraped)\b[^?]*\b(?:bark|sapling|tree|trunk)\b|\b(?:buck|antler) rubs?\b",
     "A deer rubbing the bark off a sapling (bucks do it in the fall to mark and clean their antlers): bark "
     "stripped less than halfway around heals, so leave it alone, no wound paint. All the way around girdles "
     "it, and the top dies, though it may sprout from below. Protect young trees with a wire cage or a few "
     "stakes around them, or tree tubes or plastic guards, from late summer to winter."),
    (r"\bash trees?\b[^?]*\b(?:dying|dead|thinning|bare)\b|\bemerald ash borer\b",
     "Ash trees dying, thinning from the top, with bark splitting, woodpeckers flecking the bark and D-shaped "
     "exit holes: that's the emerald ash borer, which kills nearly every untreated ash. A healthy, valuable ash"
     " with under about a third of its crown gone can be saved by an arborist's trunk injections every couple "
     "of years. Dead ash turns brittle fast and drops limbs, so take down any near a house or path soon, by a "
     "pro. Don't move ash firewood far."),
    (r"\b(?:tree|trunk)\b[^?]*\b(?:is )?hollow\b|\bhollow (?:tree|trunk)\b",
     "A hollow tree: many live for decades with a hollow core, since the strength is in the outer shell. Rule "
     "of thumb: if the sound wood around the hollow is at least a third of the trunk's radius thick all the way"
     " around, and there's no crack, lean or big opening, it's likely sound. A thin shell, an opening over a "
     "third of the way around, or one near a house, road or play area needs an arborist's check. Don't fill it "
     "with concrete. Hollows are homes for owls and bats."),
    (r"\b(?:tree )?(?:seedlings?|saplings?|young trees)\b[^?]*\b(?:got |were |are being )?(?:eaten|chewed|browsed|nibbled)\b",
     "Tree seedlings eaten: look at the cut. A clean, angled cut low down is rabbits or voles (or bark chewed "
     "at the base); a ragged, torn tip up high is deer. Protect each with a tree tube or a wire cage (hardware "
     "cloth for rabbits, a taller cage for deer) until it's out of reach, keep grass mowed or mulched around "
     "them so voles don't hide there, and plant a few extra."),
    (r"^(?![^?]*\b(?:deep|depth|windbreak|hedge\w*|when|time)\b)[^?]*\bplant (?:a |the )?(?:new )?trees?\b",
     "Planting a tree: dig the hole 2 to 3 times as wide as the root ball but only as deep, so the root flare "
     "(where the trunk widens) sits at or just above the ground. Loosen circling roots, set it straight, backfill "
     "with the soil you dug out (no amendments), water deeply to settle it, then mulch 2 to 3 inches in a wide ring "
     "kept off the trunk. Call 811 before you dig."),
    (r"\bstak\w*\b[^?]*\btrees?\b",
     "Staking a new tree: usually not needed: trunks grow stronger swaying. Stake only a tall tree with a small root "
     "ball, a bare-root tree, or in strong wind: two stakes outside the root ball, soft wide straps loose enough "
     "to let it move, set low on the trunk, and taken off after one growing season."),
    (r"\b(?:how (?:do|should) (?:i|we|you) )?prune (?:a |the )?trees?\b|\bpruning cut\b|\bproper\b[^?]*\bcut\b[^?]*\b(?:branch|limb)\b",
     "A proper pruning cut: just outside the branch collar (the swollen ring where the branch joins the trunk), "
     "never flush with the trunk and never leaving a stub. Dead, damaged, diseased and crossing branches first, "
     "then thinning, never more than a quarter of the canopy a year. For a limb over about 2 inches, the three-cut "
     "method. Most trees in late winter while dormant; oaks never from April to July (oak wilt)."),
    (r"\bpaint\w*\b[^?]*\b(?:pruning )?cuts?\b|\b(?:wound|pruning) (?:dressing|sealer|paint)\b",
     "Don't paint pruning cuts: wound dressings trap moisture and slow the tree's own sealing. A clean cut just "
     "outside the collar heals best on its own. The one exception: oaks cut in spring or summer, where a light coat "
     "of latex paint keeps the beetles carrying oak wilt away."),
    (r"\b(?:remov|cut)\w*\b[^?]*\b(?:a )?(?:big|large|heavy) (?:branch|limb)\b|\bthree[- ]cut\b",
     "Removing a big branch (the three-cut method): first, an undercut about a third through, a foot or so out from "
     "the trunk; second, a top cut a little farther out, all the way through, so the weight drops without "
     "tearing the bark; third, the stub cut just outside the branch collar. Above head height or over anything that "
     "matters, rope it down or call an arborist; never cut from a ladder with a chainsaw."),
    (r"\bstump\b[^?]*\b(?:sprout\w*|suckers?|shoots?)\b|\b(?:sprout\w*|suckers?)\b[^?]*\bstump\b",
     "Stopping stump sprouts: cut them off as they appear and keep at it (it starves the roots), or paint the fresh "
     "cut face of the stump within minutes of cutting with a concentrated triclopyr or glyphosate stump killer, "
     "following the label. Grinding the stump stops most."),
    (r"\b(?:identify|id|tell what kind of)\b[^?]*\btrees?\b|\bwhat (?:kind of )?tree is (?:this|that)\b",
     "Identifying a tree: start with the leaves: needles or broad leaves; arranged opposite or alternate on the twig "
     "(maples, ashes, dogwoods and buckeyes are opposite, \"MAD Buck\"); simple or compound; lobed, toothed or smooth. "
     "Then bark, buds, fruit or nuts, and shape. A field guide for your region or a tree ID app, and your state "
     "forestry or extension office."),
    (r"\boak\b[^?]*\bmaple\b|\bmaple\b[^?]*\boak\b",
     "Oak or maple: maple leaves grow opposite each other on the twig, with points between the lobes, and its seeds "
     "are winged helicopters; oak leaves grow alternately, with rounded (white oak) or bristle-tipped (red oak) "
     "lobes, clustered at the twig's tip, and it bears acorns. In winter, maples' buds are opposite, oaks' clustered "
     "at the tip."),
    (r"\bhow fast\b[^?]*\btrees?\b[^?]*\bgrow\b|\b(?:fast(?:est)?[- ]growing|grow\w* fast\w*)\b[^?]*\btrees?\b|\btrees?\b[^?]*\b(?:grow\w* fast\w*|fast(?:est)?)\b",
     "How fast trees grow: slow ones (oaks, hickories, sugar maple) about a foot a year or less; medium (red maple, "
     "pines, spruce) 1 to 2 ft; fast (hybrid poplar, willow, silver maple, black locust) 3 to 5 ft or more. For a "
     "fast windbreak, hybrid poplar or willow for quick cover with a slower conifer row (Norway spruce, white pine, "
     "Eastern red cedar) behind for the long term."),
    (r"\b(?:plant\w*|make|build)\b[^?]*\b(?:windbreak|shelterbelt|wind ?block)\b|\bwindbreak\b",
     "A windbreak: plant it on the side the winter wind comes from (often north and west), 2 to 5 times its mature "
     "height away from the house or yard you're sheltering. Two to five rows, evergreens (spruce, pine, cedar) on "
     "the windward side and shrubs or deciduous trees inside, the trees staggered, 8 to 12 ft apart in the row, rows "
     "16 to 20 ft apart. Weed control and water for the first three years. Your NRCS or conservation district may "
     "cost-share and sell seedlings."),
    (r"\b(?:trees?|plant)\b[^?]*\bfor firewood\b|\bfirewood\b[^?]*\b(?:plant|grow)\w*\b",
     "Trees to plant for firewood: black locust (fast, dense, rot-resistant, coppices), osage orange, honey locust, "
     "red and silver maple, hybrid poplar and willow (fast but light wood), and oaks and hickories for the long "
     "game. A woodlot of about an acre or two of hardwood, coppiced in rotation, can heat a well-insulated house."),
    (r"\bhedgerow\b|\bliving fence\b|\bhedge\b[^?]*\bplant\w*\b|\bplant\w*\b[^?]*\bhedge\b",
     "A hedgerow: a double staggered row of native shrubs and small trees (hazelnut, elderberry, hawthorn, wild plum, "
     "serviceberry, dogwood, rose), about 18 inches apart in the row and the rows 18 inches apart, in well-weeded, "
     "mulched ground, with guards against rabbits and deer. Cut back hard in the first year or two so it thickens at "
     "the base; it feeds birds and pollinators and stops wind."),
    (r"\bcoppic\w*\b",
     "Coppicing: cutting a hardwood near the ground in winter so it regrows many straight stems from the stump, "
     "harvested again every few years (willow 1 to 3, hazel 7 to 10, oak and ash 15 to 25) for poles, firewood and "
     "fencing. Cut cleanly, sloping to shed water, a few inches above ground. Protect the regrowth from deer."),
    (r"\bpollard\w*\b",
     "Pollarding is coppicing above browsing height: cutting a young tree's branches back to the top of the trunk, "
     "6 to 10 ft up, every few years, so it sprouts a head of straight shoots out of reach of livestock and deer. "
     "Willow, lime, plane and mulberry take it well. Start young and keep the cycle going: a long-neglected "
     "pollard is risky to recut."),
    (r"\b(?:grow|start)\w*\b[^?]*\btrees?\b[^?]*\bfrom (?:a )?seeds?\b|\btree seeds?\b",
     "Growing trees from seed: collect ripe seeds in fall; many (oaks, maples, nuts, fruit) need a winter's cold "
     "(stratification): plant them outside in fall in a protected bed, or keep them in damp sand in the fridge 60 to "
     "120 days, then sow in spring. Acorns and nuts go in fresh, before they dry. Screen against squirrels."),
    (r"\b(?:grow|start|root)\w*\b[^?]*\btrees?\b[^?]*\bcuttings?\b|\bcuttings?\b[^?]*\btrees?\b",
     "Growing a tree from a cutting: willows and poplars root from a pencil-thick hardwood stick pushed into wet "
     "ground in late winter; most others from 6 to 8 inch softwood cuttings in early summer: leaves off the bottom "
     "half, dipped in rooting hormone, set in damp perlite and peat under plastic in shade, kept moist until roots "
     "form in weeks. Figs, elderberry and grapes root easily."),
    (r"\b(?:tree'?s?|maple'?s?|oak'?s?) leaves\b[^?]*\b(?:brown|turning|curl\w*|dying|scorch\w*)\b",
     "Brown leaves on a tree: most often drought or heat (scorched edges first, on the sunny side), or a new tree's "
     "roots not yet established. Also: too much water, root damage from digging or a mulch volcano, salt from "
     "roads, or a disease (anthracnose's blotches, oak wilt's fast browning, ash borer's thinning top). Water deeply in "
     "dry spells; if it spreads fast or the bark is damaged, call an arborist or your extension office."),
    (r"\b(?:protect|keep|stop)\w*\b[^?]*\b(?:young |new |small )?trees?\b[^?]*\bdeer\b|\bdeer\b[^?]*\b(?:young |new )?trees?\b",
     "Protecting young trees from deer: a cage of welded wire or fencing 5 ft tall around each one, staked, a foot "
     "or more out from the trunk; or tree tubes for seedlings; and a plastic spiral or hardware cloth guard against "
     "bucks rubbing antlers in fall. Repellents work for a while if changed often. Keep them until the leader is "
     "above about 6 ft."),
)

RULES = (
    # pasture and clearing land (a fencing and pasture sweep, 2026-12-11: each went to the model), first
    (r"\b(?:rotational|rotate\w*|management[- ]intensive|mob) graz\w*\b|\brotat\w*\b[^?]*\b(?:pastures?|paddocks?)\b",
     "Rotational grazing: split the pasture into paddocks (temporary electric polywire works) and move the animals "
     "to a fresh one every few days, so each rests and regrows for about 30 days in spring and 45 or more in summer. "
     "Move them in at about 8 in of growth and out at about 3 to 4 in, never grazed to the dirt. Grass grows back "
     "faster, the manure spreads, weeds and worms drop, and the same land carries more animals. Water in each paddock "
     "or a lane to it."),
    (r"\b(?:re-?seed\w*|overseed\w*|seed\w*|renovat\w*|improv\w*)\b[^?]*\bpastures?\b|\b(?:pastures?|hay ?fields?|fields?)\b[^?]*\b(?:has|have|got) bare (?:spots|patches)\b",
     "Reseeding a pasture: a soil test first, and lime and fertilizer by it. Graze or mow it short, then drill the "
     "seed or broadcast it and drag or roll it so seed meets soil, in early spring or late summer (early fall in the "
     "South). A mix suited to your region from the county extension office: commonly orchardgrass, fescue or "
     "timothy with clover. Keep animals off until the new plants hold when tugged, usually 6 to 8 weeks."),
    (r"\b(?:mow\w*|bush ?hog\w*|clip\w*|brush ?hog\w*)\b[^?]*\bpastures?\b",
     "Mowing a pasture: clip after the animals graze a paddock, to even it up and cut the weeds before they set "
     "seed, usually late spring and midsummer. Mow no lower than 4 in: grass regrows from its leaves, and scalping it "
     "lets weeds in. Mow before the weeds flower (thistles at the bud stage). Leave grass to grow tall going into fall "
     "so the roots can store food for winter."),
    (r"\bthistles?\b|\b(?:weeds?|brush)\b[^?]*\bpastures?\b|\bpastures?\b[^?]*\bweeds?\b",
     "Weeds in a pasture are a sign of bare or tired ground: a thick sward is what keeps them out. Without "
     "chemicals: mow before they flower (thistles at the bud stage, two or three years running), don't overgraze, "
     "lime and feed by a soil test, reseed bare spots, rotate the animals, and dig out thistles below the crown with "
     "a spade. Goats eat many weeds sheep and cattle won't. A herbicide, if you choose one, by the label and the "
     "extension office: some kill clover and some stay in manure and hay for years."),
    (r"\bfrost[- ]seed\w*\b",
     "Frost seeding: broadcasting clover seed (red clover is easiest, white too) on a pasture in late winter, on "
     "frozen ground, so the freezing and thawing works it into the soil. About 6 to 8 lb an acre of red clover, "
     "spread on a pasture grazed short the fall before, with some bare soil showing. It's the cheapest way to add "
     "legumes: they fix nitrogen and improve the feed."),
    (r"\b(?:lim\w*|fertili[sz]\w*|feed\w*|nitrogen)\b[^?]*\b(?:pastures?|hay ?fields?)\b|\b(?:pastures?|hay ?fields?)\b[^?]*\b(?:fertili[sz]\w*|lime)\b",
     "Lime and fertilizer for a pasture: by a soil test every 3 years, never a guess. Lime raises the pH to about 6 to "
     "6.5, where grass and clover grow best, and takes months to work, so spread it in fall. Grass pastures want "
     "nitrogen (about 40 to 60 lb an acre in early spring, again in late summer if growing); with a third or more "
     "clover, little or none. Phosphorus and potassium only as the test says. Manure from rotated animals does much "
     "of the feeding."),
    (r"\bclear\w*\b[^?]*\b(?:brush|underbrush|overgrown|scrub|land|lot|acre\w*|briars?|brambles?)\b",
     "Clearing brush: cut it first (a brush cutter or chainsaw for stems, a bush hog for smaller growth), stack or "
     "chip it, then keep it down: mow it two or three times a year, or graze goats, which eat brush and briars "
     "people won't. Dig or pull roots of small shrubs with a weed wrench, and treat or grind stumps that resprout. "
     "Leave some edge for wildlife. Burn piles only with a permit and the fire rules; never in wind or drought."),
    (r"\b(?:remov\w*|get rid of|pull\w*|dig\w* out|kill\w*|rot\w*|burn\w* out)\b[^?]*\bstumps?\b|\bstumps?\b[^?]*\b(?:remov\w*|rot\w*|out)\b",
     "Removing a stump: grind it (a rented stump grinder, or hire it; call 811 before you dig or grind), dig round it "
     "and cut the roots with an axe or a saw then lever it out, or pull it with a tractor and chain (never a truck "
     "with a strap: they snap back). Slow and free: drill deep holes in the top, keep it wet, and cover it so it "
     "rots in a year or two. Burning it out takes days and is risky near buildings or in dry weather."),
    # the orchard and the berries, a second round (an orchard sweep two, 2026-12-11: each went to the model), first
    (r"\bprun\w*\b[^?]*\bgrape\w*\b|\bgrape ?vines?\b[^?]*\bprun\w*\b|\bgrape ?vines?\b[^?]*\b(?:too big|overgrown|out of control|growing too (?:much|fast|big)|"
     r"gone wild|taking over|a tangle)\b",
     "Pruning grapes, in late winter while dormant: grapes fruit on this year's shoots from last year's wood, so cut "
     "hard, removing about 90% of last year's growth. On a trunk with two arms (cordons), cut each of last year's canes "
     "back to a spur of 2 or 3 buds, spaced about 6 in apart; or, for cane pruning, keep 2 to 4 good canes of 10 to 15 "
     "buds and a renewal spur by each, and cut away the rest. Bleeding sap is normal."),
    (r"\b(?:build\w*|make|making|put\w* up)\b[^?]*\bgrape (?:trellis|arbor)\b|\bgrape trellis\b",
     "A grape trellis: stout end posts (4 to 6 in treated, set 3 ft deep and braced like a fence corner), line posts "
     "every 20 to 24 ft, and one high-tensile wire at about 5 to 6 ft for a single trunk with arms along it (a second "
     "wire at 3 ft helps young vines). Plant vines 6 to 8 ft apart under it, and run each vine's trunk up a stake to the "
     "wire. An arbor works too, but it's harder to prune and spray."),
    (r"\b(?:grow\w*|plant\w*|rais\w*)\b[^?]*\bgrapes?\b|\bgrape ?vines?\b[^?]*\b(?:grow|plant|start)\w*\b",
     "Growing grapes: full sun, good airflow and well-drained soil; a variety for your zone (Concord and the hybrids "
     "for cold, others for warm). Plant dormant vines in spring, 6 to 8 ft apart on a trellis, cut back to 2 buds at "
     "planting. Train one trunk the first year or two, then prune hard every winter. Little fertilizer; too much "
     "nitrogen makes leaves, not fruit. First crop in about the third year. Net against birds as they ripen."),
    (r"\bprun\w*\b[^?]*\bblueberr\w*\b|\bblueberr\w*\b[^?]*\bprun\w*\b",
     "Pruning blueberries, in late winter: little for the first 3 years (pinch off flowers the first year or two so "
     "they grow). Then each year cut out the oldest, grayest canes (over about 6 years old) at the ground, plus dead, "
     "weak and crossing ones and low twiggy growth, leaving 6 to 8 strong canes of mixed ages. Fruit comes on last "
     "year's wood, so don't shear the tips."),
    (r"\b(?:grow\w*|plant\w*)\b[^?]*\belderberr\w*\b|\belderberr\w*\b[^?]*\b(?:grow|plant)\w*\b",
     "Growing elderberries: easy and hardy. Plant two varieties for better crops, 6 to 10 ft apart, in moist ground, sun "
     "or part shade; they like a wet spot. They fruit on 1 to 3 year old canes: each winter cut out canes over 3 years "
     "old. Harvest when the clusters are deep purple, in late summer. Cook the berries before eating: raw berries, "
     "stems, leaves and unripe fruit can make you sick."),
    (r"\b(?:grow\w*|plant\w*)\b[^?]*\bfigs?\b(?![^?]*\b(?:winter|cold|freez\w*)\b)|\bfig trees?\b[^?]*\b(?:grow|plant)\w*\b",
     "Growing figs: full sun and heat, well-drained soil, and shelter from the north (a south wall is ideal). In the "
     "ground where winters stay above about 10 F (Chicago Hardy and Celeste take colder, often dying back and "
     "regrowing); in a big pot elsewhere, wintered in a garage. Water deeply, feed lightly, and pick when soft and "
     "drooping on the stem: figs don't ripen off the tree. Self-fertile."),
    (r"\b(?:propagat\w*|root\w*|cutting\w*|start\w*)\b[^?]*\bfigs?\b|\bfig cuttings?\b",
     "Propagating a fig: in late winter, cut a dormant branch 6 to 10 in long and pencil-thick or thicker, with 3 or 4 "
     "buds. Stick it two-thirds deep in moist potting mix or straight in the ground, top bud just above, and keep it "
     "moist and warm (70 F roots it fastest). Leaves come first; roots in 4 to 8 weeks. Plant out after your last "
     "frost. Air layering a low branch works too."),
    (r"\bcuttings?\b[^?]*\b(?:currants?|gooseberr\w*)\b|\b(?:currants?|gooseberr\w*)\b[^?]*\b(?:cuttings?|propagat\w*)\b",
     "Currant and gooseberry cuttings: about the easiest to root. In late fall or winter, cut 8 to 10 in of last "
     "year's wood, pencil-thick, and push it into the ground or a pot with only 2 buds showing. Keep it moist; most "
     "root by spring. Plant out in fall, 4 to 5 ft apart. (Some places restrict currants because of white pine "
     "blister rust: check your state.)"),
    (r"\b(?:grow\w*|plant\w*)\b[^?]*\bpears?\b|\bpear trees?\b[^?]*\b(?:grow|plant)\w*\b",
     "Growing pears: full sun, well-drained soil, and two varieties that bloom together for pollination (Asian and "
     "European pears can pollinate each other). Plant on standard or semi-dwarf rootstock, prune lightly to a central "
     "leader in winter. Hardier and less fussy than apples, but watch for fire blight (blackened shoots like a "
     "shepherd's crook): cut it out well below, in dry weather. Fruit in 3 to 6 years."),
    (r"\b(?:pick|harvest)\w*\b[^?]*\bpears?\b|\bpears?\b[^?]*\b(?:ripe|pick|harvest)\w*\b",
     "Picking pears: European pears ripen off the tree. Pick them mature but hard, when they come away with a lift "
     "and twist and the skin goes a lighter green, then chill them (a couple of days to weeks by variety) and ripen at "
     "room temperature; ripe when the neck gives to a thumb. Tree-ripened ones go mealy and brown inside. Asian pears "
     "ripen on the tree: pick when they taste ripe."),
    (r"\b(?:grow\w*|plant\w*)\b[^?]*\bcherr(?:y|ies)\b|\bcherry trees?\b[^?]*\b(?:grow|plant)\w*\b",
     "Growing cherries: sour (pie) cherries are hardy, self-fertile and easy, a good first fruit tree. Sweet cherries "
     "want milder winters, often a second variety for pollination, and protection from rain cracking. Full sun, "
     "well-drained soil (they hate wet feet), dwarf rootstock to keep them netable: birds take most of the crop "
     "otherwise. Fruit in 3 to 5 years."),
    (r"\b(?:grow\w*|keep\w*|car\w*)\b[^?]*\b(?:lemon|lime|citrus|orange|meyer)\b[^?]*\b(?:indoors?|inside|pot|container)\b",
     "A lemon tree indoors (Meyer is the easiest): the sunniest window you have, or a grow light, 8 to 12 hours; a "
     "pot with drain holes and a fast citrus mix; water deeply when the top 2 in are dry, never soggy. Citrus feed "
     "spring to fall, humidity (a tray of pebbles and water), and outdoors in summer once nights stay over 50 F. "
     "Hand-pollinate the flowers with a small brush."),
    (r"\bplant\w*\b[^?]*\b(?:a |my |the )?(?:fruit|apple|peach|plum|cherry|pear) trees?\b(?![^?]*\b(?:apart|spacing|far)\b)",
     "Planting a fruit tree: dig a hole twice as wide as the roots and no deeper, in full sun and well-drained soil. "
     "Spread the roots (bare-root soaked a few hours first), set the graft union 2 to 3 in above the soil line, backfill "
     "with the native soil (no fertilizer in the hole), and water it in well. Mulch a wide ring, kept off the trunk, a "
     "guard against rabbits and voles, and a stake only in windy spots. Water weekly the first year."),
    (r"\b(?:apples?|fruit|pears?|peaches|plums)\b[^?]*\b(?:fall\w*|drop\w*)\b[^?]*\b(?:early|off|before)\b|\bjune drop\b|"
     r"\b(?:apple|pear|peach|plum|cherry|fruit)\s+trees?\b[^?]*\bdropp?(?:ed|ing|s)? (?:all )?(?:of )?(?:its|the|her|their) (?:fruit|apples|pears|peaches|plums|cherries)\b",
     "Fruit falling early: some drop in early summer is the tree thinning itself (\"June drop\") and nothing to worry "
     "about. More than that is usually poor pollination (no pollinator variety or bees), drought stress, too heavy a "
     "set, or pests: apples with a hole or tunnel are codling moth or apple maggot, and those need picking up and "
     "destroying. Water deeply in dry spells and thin heavy sets."),
    (r"\b(?:which|what)\b[^?]*\brootstocks?\b|\brootstocks?\b[^?]*\b(?:choose|pick|best|which|use)\b",
     "Choosing a rootstock: it sets the tree's size, hardiness and years to fruit. For apples: standard (seedling, "
     "Antonovka) is big, long-lived and hardy, for poor soil and no support; semi-dwarf (M111, MM106, M7) is about 15 "
     "ft, fruits in 4 to 5 years, the homestead's usual pick; dwarf (M26, M9, Bud 9) is 8 to 10 ft, fruits in 2 to 3 "
     "but needs staking and good soil. Hardy ones for cold zones: Bud 118, Antonovka. Your nursery's tag says which."),
    (r"\b(?:rabbits?|voles?|mice)\b[^?]*\b(?:chewed|girdled|gnawed|ate|stripped)\b[^?]*\bbark\b|\brabbits?\b[^?]*\b(?:chew\w*|eat\w*|girdl\w*|bark)\b[^?]*\btrees?\b|\b(?:protect|guard)\w*\b[^?]*\btrees?\b[^?]*\b(?:rabbits?|voles?|mice)\b",
     "Keeping rabbits and voles off young trees: a cylinder of 1/4 in hardware cloth around the trunk, 2 ft tall (above "
     "the snow line), set a couple of inches into the soil and loose enough for the trunk to grow; or white spiral "
     "plastic guards. Pull mulch back from the trunk in winter (voles nest in it). A tree girdled all the way round "
     "usually dies; bridge grafting can save a valuable one."),
    (r"\bwhat (?:is|are)\b[^?]*\bdormant (?:oil|spray)\b|\bdormant (?:oil|spray)\b",
     "Dormant oil is a refined horticultural oil sprayed on fruit trees while they're leafless in late winter, just "
     "before buds open, when it's over 40 F and dry for a day. It smothers overwintering scale, mite eggs and aphid "
     "eggs. Organic-friendly and low risk; follow the label's mix, and don't use it with sulfur or right before a hard "
     "freeze."),
    (r"\bapple scab\b|\bscab\b[^?]*\bapples?\b|\b(?:apples?|crabapples?)\b[^?]*\b(?:have|has|got|are covered in) (?:black |brown |dark |corky )?spots\b(?![^?]*\bleaves\b)",
     "Apple scab (olive-brown spots on leaves and fruit, corky fruit): it overwinters on fallen leaves, so rake and "
     "remove or mow them in fall, prune for airflow, and grow resistant varieties (Liberty, Enterprise, Freedom). In wet "
     "springs, a sulfur or copper spray from green tip through petal fall, by the label. Scabby apples are still fine "
     "to eat or juice."),
    (r"\b(?:keep|stop|protect)\w*\b[^?]*\bbirds?\b[^?]*\b(?:berr\w*|cherr\w*|fruit|grapes?|strawberr\w*)\b|"
     r"\bbirds? (?:are |keep )?(?:eating|getting|taking|stealing|pecking)\b[^?]*\b(?:\w*berr\w*|cherr\w*|fruit|grapes?|figs?|peach\w*)\b|\bnet\w*\b[^?]*\b(?:berr\w*|cherr\w*)\b",
     "Keeping birds off berries: netting is the one sure way: drape it over a frame of hoops or posts so it doesn't "
     "touch the fruit, and fasten it at the ground so birds can't get under (check daily for trapped birds or "
     "snakes). Put it on as the fruit starts to color. Scare tape and owl decoys work for a week or two, if moved "
     "often."),
    (r"\bwater\w*\b[^?]*\b(?:new|young|newly planted)\b[^?]*\btrees?\b|\bwater\w*\b[^?]*\bfruit trees?\b|\bhow much water\b[^?]*\btrees?\b",
     "Watering trees: a new one, about 10 gallons a week (or 1 to 2 for every inch of trunk width), slowly at the base "
     "so it soaks in, for the first 1 to 2 years, more in heat; a hose trickling 30 minutes or a bucket with a small "
     "hole works. Established fruit trees, a deep soak every 1 to 2 weeks in dry spells, especially as fruit sizes. "
     "Deep and seldom beats shallow and often. Mulch keeps it in."),
    (r"\bfertiliz\w*\b[^?]*\bfruit trees?\b|\bfruit trees?\b[^?]*\bfertiliz\w*\b|\bfeed\w*\b[^?]*\bfruit trees?\b",
     "Fertilizing fruit trees: often not much needed. Judge by growth: a young tree should put on 1 to 2 ft a year, a "
     "bearing one 8 to 12 in; less, feed in early spring with compost or a balanced fertilizer spread under the drip "
     "line, never against the trunk. Nothing after midsummer (late growth gets frost-killed). Too much nitrogen gives "
     "leaves and fire blight, not fruit. A soil test settles it."),
    (r"\b(?:start\w*|plan\w*|plant\w*|set\w* up)\b[^?]*\b(?:an |my |a |home |small )?orchards?\b",
     "Starting a home orchard: a sunny, well-drained spot, not a frost pocket (cold air pools in low ground). Test the "
     "soil first. Pick hardy, disease-resistant varieties for your zone, in pollinating pairs, on rootstocks sized to "
     "your room (semi-dwarf is the usual pick). Plant bare-root in early spring, guard every trunk, mulch, and water the "
     "first two years. Start with 4 to 6 trees of easy kinds (sour cherry, pear, a couple of apples, plums), and berries "
     "for fruit while they grow."),
    # a root cellar's depth (a sweep, 2026-12-02: it went to the model)
    # the cellar's own depth, never a frost line's, a water line's or a well's near it (the review)
    (r"^(?![^?]*\b(?:frost ?line|water ?line|lines?|pipes?|wells?|bury|buried)\b)[^?]*?(?:\b(?:how deep|depth)\b[^?]*\broot "
     r"?cellar\b|\broot ?cellar\b[^?]*\b(?:how deep|depth|underground)\b)",
     "A root cellar wants its floor about 10 ft down, where the ground stays near 50 F all year, or at least below "
     "your frost line with 2 to 3 ft of earth over its roof (a hillside dug into is easiest). It needs 32 to 40 F and "
     "85 to 95% humidity for most roots: a low intake vent and a high exhaust vent to move air, a dirt or gravel floor "
     "for damp, and shelves off the walls. Check for water first: a wet spot or high water table floods it."),
    # wood ash, never a loved one's or a pet's ashes (the review, 2026-12-02)
    (r"^(?![^?]*\b(?:spread\w*|scatter\w*|bury\w*|urn|cremat\w*|remains|dog|cat|mom|dad|mother|father|husband|wife|"
     r"grand\w*)\b)[^?]*?(?:\b(?:wood |fire ?place |stove )ash(?:es)?\b[^?]*\b(?:garden|beds?|soil|plants?|lawn|compost)\b|"
     r"\bash\b[^?]*\b(?:garden|beds?|soil|plants?|lawn|compost)\b)|\b(?:garden|beds?|"
     r"soil)\b[^?]*\b(?:wood |fire ?place |stove )ash(?:es)?\b",
     "Wood ash raises the soil's pH like lime and adds potash: about 5 to 10 lb (a 5 gallon bucket is about 10 to 15) per "
     "1,000 square feet a year at most, and only where a soil test says the pH is below about 6.5. Never on potatoes "
     "(it brings scab) or blueberries, never from treated or painted wood or charcoal briquets, spread thin and worked "
     "in, not in clumps. A little sprinkled through the compost pile is fine."),
    (r"\b(?:test\w*|check\w*|measur\w*|find out)\b[^?]*\b(?:soil'?s? )?ph\b|\bsoil ?tests?\b|\btest (?:my |the |our )?"
     r"(?:garden )?soil\b",
     "The best soil test is your county extension office's: a mailed kit for a small fee gives the pH, the "
     "nutrients and how much lime and fertilizer for what you'll grow. Take a cup of soil from 6 inches down in 10 to "
     "15 spots across the garden, mix it, let it dry. A home pH kit or meter gives a rough number in between; most "
     "vegetables want 6.0 to 7.0. Test every 2 to 3 years, in fall so lime has time to work."),
    (r"\b(?:how much|how many (?:pounds|lbs?|bags))\b[^?]*\blime\b|\blime\b[^?]*\b(?:how much|garden|soil|ph|lawn|"
     r"pasture)\b",
     "Lime by a soil test's numbers, never by guess: raising the pH one point usually takes about 25 to 50 lb of ground "
     "limestone per 1,000 square feet on sandy soil and 50 to 100 on loam or clay (about 1 to 2 tons an acre). Use "
     "dolomitic lime where the test shows low magnesium, calcitic otherwise; spread it in fall, worked in, no more "
     "than about 50 lb per 1,000 square feet at once, and retest in a year. It takes months to work."),
    (r"\bcover ?crops?\b",
     "Winter cover crops: cereal rye (the hardiest, sown up to about a month after your first frost) with hairy vetch "
     "or crimson clover for nitrogen; oats and field peas die over winter for an easy spring, sown 4 to 6 weeks before "
     "the first frost. Sow it as beds come empty in late summer and fall, and cut or crimp it 2 to 3 weeks before "
     "planting in spring (rye before it sets seed). Buckwheat is summer's quick one."),
    (r"\bgraft\w*\b",
     "Grafting a fruit tree, in outline: in late winter cut dormant scions (pencil-thick, last year's growth) from the "
     "variety you want and keep them cold and damp in the fridge; in early spring, as the rootstock's buds swell, make "
     "matching slanted cuts (a whip-and-tongue) on a rootstock or branch of the same thickness, line up the green "
     "cambium layer on at least one side, wrap it tight with grafting tape, and seal the top. Rootstocks and scions of "
     "the same kind take best (apple to apple). Your extension office often teaches it in March."),
    (r"\bswales?\b",
     "A swale is a level ditch dug along the contour with its soil piled on the downhill side as a berm, so rain soaks "
     "in instead of running off. Find the contour with an A-frame or a laser level, dig it level (never sloped), give "
     "it a spillway at the end onto rock or grass, and plant the berm (trees and shrubs). Keep them well away from the "
     "house, the septic and the top of steep or clay slopes, where the held water can slide the hill. Call 811 before "
     "digging."),
    (r"\b(?:how deep|depth)\b[^?]*\bponds?\b|\bponds?\b[^?]*\b(?:how deep|depth|deep (?:enough|should))\b",
     "A pond for fish: 8 to 12 ft deep over at least a quarter of it, so fish have cool water in summer and unfrozen "
     "water under the ice in winter; the edges slope down quickly to about 3 ft so weeds don't take the shallows. A "
     "quarter acre or more holds a steady population. Clay that holds water, or a liner; your county's conservation "
     "district designs them, often for free."),
    (r"\b(?:how many|stock\w*)\b[^?]*\b(?:fish|bass|bluegill|catfish|trout)\b[^?]*\bponds?\b|\bponds?\b[^?]*\bstock\w*\b",
     "Stocking a new pond, per surface acre (the usual extension rates for a warm-water pond): about 500 to 1,000 "
     "bluegill (or bluegill and redear) the first fall and 50 to 100 largemouth bass the next spring, or 100 to 200 "
     "channel catfish alone if you'll feed them; a cold pond takes trout instead. A quarter-acre pond takes a quarter "
     "of that. Let them spawn a year or two before fishing it, and take bass out by the rules your state's fish and "
     "game agency gives."),
    # keeping the harvest (a sweep, 2026-12-02: "the best way to store potatoes" got a lesson on drying herbs)
    # sweep 453: the root cellar (each went to the model)
    (r"\b(?:stor|keep)\w*\b[^?]*\bcabbages?\b|\bcabbages?\b[^?]*\b(?:root )?cellar\b",
     "Cabbage: late, firm heads keep best. Pull the whole plant, roots on, and hang it upside down in the cellar, or "
     "trim to the wrapper leaves and set heads apart on shelves, or wrap each in newspaper. Just above freezing (32 "
     "to 40 F) and humid (90 to 95%); it keeps 3 to 4 months. It smells, so keep it apart from apples (which it "
     "picks up the taste of) or in an outbuilding; peel off any outer leaves that rot."),
    (r"\b(?:root )?cellar\b[^?]*\b(?:too (?:humid|damp|wet)|moldy|mold\w*|condensation|sweating|wet)\b",
     "A root cellar too damp: most roots want 85 to 95% humidity, so damp is mostly fine; water dripping from the "
     "ceiling or mold on the walls isn't. Open the high vent more at night when the air outside is cold and dry (warm "
     "damp air rises out), keep produce off the floor and walls on slatted shelves, take out anything rotting at once, "
     "and lay sawdust or straw on a wet floor. Onions, garlic, squash and sweet potatoes want it drier: keep those "
     "upstairs."),
    (r"\bpotato(?:es)?\b[^?]*\b(?:froze|frozen|got frozen|freez\w*)\b(?![^?]*\bhow\b)|\bfrozen potato(?:es)?\b(?![^?]*\b(?:fries|cook|bake|recipe|hash|last|bag|tots)\b)",
     "Potatoes that froze in storage: they thaw watery, dark and soft and soon rot, so sort them now. Ones that are "
     "still firm after thawing can be cooked and eaten right away (they'll taste sweet), but won't keep; mushy or "
     "black ones go to the compost or the pigs. Keep the rest at 40 to 45 F: cover the bin with blankets or straw on a "
     "cold night, or move it in from a wall that gets frost."),
    (r"\b(?:stor|keep)\w*\b[^?]*\b(?:sweet potato(?:es)?|yams?)\b|\bcur\w*\b[^?]*\bsweet potato(?:es)?\b",  # curing: sweep 453
     "Sweet potatoes: cure them first, about 10 days at 80 to 85 F and humid (near a woodstove or furnace, in a box "
     "with a damp towel), then keep them at 55 to 60 F, never in the fridge or below 50 (they go hard and bitter). "
     "They keep 6 to 10 months that way."),
    (r"\b(?:stor|keep)\w*\b[^?]*\b(?:potato(?:es)?|spuds)\b|\bwash\w*\b[^?]*\bpotato(?:es)?\b[^?]*\bstor\w*\b",  # washing: sweep 453
     "Potatoes: cure them about two weeks at 50 to 60 F in the dark with good air, so the skins toughen and nicks heal, "
     "then keep them at 40 to 45 F, humid (85 to 95%) and dark, in crates or burlap, never washed. Away from apples "
     "and onions (they sprout them), never in light (it greens them: green is poison, cut it off), and not much "
     "below 40 F (they turn sweet). They keep 4 to 8 months; pick out any soft one as you go."),
    (r"\b(?:stor|keep)\w*\b[^?]*\b(?:winter squash|butternut|acorn squash|pumpkins?|squash)\b|"
     r"\b(?:stored |my |the )?(?:winter squash|butternut|squash|pumpkins?)\b(?! (?:vines?|plants?|leaves|patch|bugs?|stems?))[^?]*\b(?:rott\w*|soft spots?|going soft|mold\w*)\b(?![^?]*\b(?:vine|plant|garden|field)\b)",  # rotting: sweep 453
     "Winter squash and pumpkins: cure them in the sun or a warm room (80 to 85 F) for about 10 days, stems on, then "
     "keep them at 50 to 55 F and dry, not touching, off concrete (acorn squash skips the cure: heat spoils it). "
     "Butternut keeps 6 months or more, acorn 1 to 2. Summer squash just goes in the fridge, about a week."),
    (r"\b(?:stor|keep)\w*\b[^?]*\b(?:carrots|beets|parsnips|turnips|root vegetables)\b",
     "Carrots, beets, parsnips and turnips: cut the tops to an inch, don't wash them, and keep them just above freezing "
     "(32 to 40 F) and very humid (90 to 95%): in damp sand, sawdust or leaves in a bucket in a root cellar or cold "
     "garage, or in the fridge's crisper in bags with holes. Or leave carrots and parsnips in the ground under a foot "
     "of straw and dig them all winter. 4 to 6 months."),
    (r"\b(?:stor|keep)\w*\b[^?]*\bapples\b",
     "Apples: only unbruised ones, kept just above freezing (30 to 35 F) and humid, wrapped in newspaper or in a single "
     "layer, away from potatoes (they give off ethylene, which sprouts them). Late keepers like Fuji, Granny Smith and "
     "Arkansas Black keep 3 to 6 months; check them and use any bruised one first."),
    (r"\b(?:how big|what size|size of)\b[^?]*\bgreenhouses?\b|\bgreenhouses?\b[^?]*\b(?:how big|what size)\b",
     "A first greenhouse: about 10 by 12 to 12 by 20 ft for a family's starts and a few winter beds; buy the size up "
     "from what you think (everyone fills it), since a bigger one holds its heat better. Long side facing south, a door "
     "and vents at both ends, and a path down the middle with beds about 3 ft wide on the sides."),
    # the orchard's care (a bee and orchard sweep, 2026-12-11: each went to the model)
    (r"\b(?:apple|pear|peach|plum|cherry|apricot|fruit)\s+trees?\b[^?]*\b(?:not|no|never|won'?t|doesn'?t|isn'?t)\b[^?]*"
     r"\b(?:fruit\w*|produc\w*|bear\w*|bloom\w*|flower\w*|apples|pears|peaches)\b|"
     r"\b(?:apple|pear|peach|plum|cherry|apricot|fruit)\s+trees?\b[^?]*\bdidn'?t (?:fruit|bear|bloom|produce)\b|"
     r"\b(?:didn'?t|won'?t|doesn'?t|isn'?t)\b[^?]*\b(?:apple|pear|peach|plum|cherry|apricot|fruit)\s+trees? (?:fruit|bear|produce|producing|flower|bloom)\b",  # why didn't my: sweep 524
     "A fruit tree that won't fruit, the usual reasons in order: too young (apples on standard roots take 6 to 10 "
     "years, dwarfs 2 to 4: ask \"how long until apple trees bear?\"), no pollinator (most apples need another "
     "variety blooming at the same time within about 100 ft; a crabapple counts), too much nitrogen (lush green "
     "growth and no blossoms: stop feeding it, and the lawn fertilizer near it), too much shade (it needs 6 to 8 hours "
     "of sun), hard pruning that cut off the fruiting spurs, a late frost that killed the blossoms, or bearing every "
     "other year (thin the fruit in the heavy year)."),
    (r"\b(?:spray\w*)\b[^?]*\b(?:fruit|apple|pear|peach|plum|cherry)\s+trees?\b|\b(?:fruit|apple|peach)\s+trees?\b[^?]*\bspray\w*\b|"
     r"\bspray (?:schedule|calendar)\b",
     "Spraying fruit trees, the usual calendar (your extension office's spray guide has your area's, and the label "
     "rules every product): dormant oil in late winter before the buds break, for scale and mite eggs; copper or lime "
     "sulfur at bud swell where diseases need it; nothing while it's in bloom (it kills the bees); then after the "
     "petals fall, the insect and disease sprays every 7 to 14 days as the label says, stopping its listed days "
     "before harvest. Many backyard growers spray far less: resistant varieties, fallen fruit and leaves cleaned up, "
     "and apples bagged, which stops most pests without any spray."),
    (r"\bdeer\b[^?]*\b(?:fruit|apple|pear|peach|plum|cherry|young)\s+trees?\b|\b(?:fruit|apple|young)\s+trees?\b[^?]*\bdeer\b",
     "Protecting fruit trees from deer: a fence is the only sure way: 8 ft round the orchard (they jump lower), or a "
     "cage of welded wire 5 ft tall round each young tree, a few feet out from the trunk. Tree guards or spiral wraps "
     "stop bucks rubbing in the fall and rabbits and voles gnawing at the base. Repellents (egg-based sprays, soap) "
     "help a little and need renewing after rain. Once the lowest branches are above about 6 ft, deer mostly browse "
     "the low growth."),
    (r"\bthin\w*\b[^?]*\b(?:apples|pears|peaches|plums|fruit(?:lets)?)\b",
     "Thinning apples: about 4 to 6 weeks after bloom, when the fruitlets are marble to dime size, twist off all but "
     "one in each cluster (keep the biggest, best-shaped one), leaving about 6 to 8 inches between apples along a "
     "branch. It looks drastic, but it gives bigger, better apples, branches that don't break, and a crop every year "
     "instead of every other year. Pears the same; peaches about 6 to 8 inches apart."),
    (r"\b(?:fruit|apple|pear|peach|cherry|plum)\s+trees?\b[^?]*\bzone \d+\b|\bzone \d+\b[^?]*\bfruit\b",
     "Fruit for a cold-winter zone, around zone 5 or 6 (winters to about -10 F to -20 F): apples (almost any), pears "
     "(European and Asian), sour cherries and most sweet cherries, plums (European, Japanese and American), peaches "
     "and nectarines in the cold-hardy varieties (late frosts are their risk), apricots (their bloom often gets "
     "frosted), American persimmons, pawpaws, hardy kiwi, and figs only with winter protection. Choose varieties by "
     "chill hours and disease resistance; your extension office's fruit list for your area is the best guide."),
    (r"\b(?:apple|pear|cherry|plum|fruit)\s+trees?\b[^?]*\b(?:pollinat\w*|cross[- ]pollinat\w*|another tree|two trees|self[- ]"
     r"(?:fertile|pollinat\w*))\b|\bpollinat\w*\b[^?]*\b(?:apple|pear|cherry|plum)\s+trees?\b|"
     # "do I need two apple trees to get fruit?" (a fruit tree sweep, 2026-12-13)
     r"\bneed\b[^?]*\b(?:two|2|another|a second)\b[^?]*\b(?:apple|pear|plum|cherry|fruit)\s+trees?\b",
     "Most apple trees need a pollinator: another apple variety (or a crabapple) blooming at the same time, within "
     "about 50 to 100 ft, with bees around. A few are partly self-fertile, but even they crop better with a partner. "
     "Triploid varieties (Jonagold, Mutsu, Gravenstein) make poor pollen, so they need two others. Most pears and "
     "sweet cherries need a partner too; sour cherries, most peaches and some plums don't. A nursery's pollination "
     "chart shows which bloom together."),
    (r"\bbare[- ]?root\b",
     "Planting a bare-root tree, in early spring while it's dormant: soak the roots in water a few hours and never "
     "let them dry out. Dig a hole wider than the roots and only as deep as they are, make a cone of soil in the "
     "middle and spread the roots over it, so the graft union (the bump near the base) sits 2 to 3 inches above the "
     "ground. Backfill with the soil you dug, no fertilizer in the hole, firm it and water it in well. Mulch a wide "
     "ring kept a few inches off the trunk, water weekly the first year, and stake a dwarf."),
    (r"\bfire ?blight\b|"
     r"\b(?:pear|apple|quince) (?:tree )?(?:looks?|is|leaves (?:look|are)) (?:burnt|burned|scorched|blackened)\b",
     "Fire blight, a bacterial disease of apples and pears (shoots wilt into a shepherd's crook and blacken as if "
     "burned): cut the infected branches out 8 to 12 inches below the dead part, into healthy wood, in dry weather "
     "(best in winter); wipe the pruners with 70% alcohol or 10% bleach between every cut, and burn or bin the "
     "cuttings. To prevent it: no heavy nitrogen or hard pruning (soft new growth catches it), copper at bud break, "
     "and a bloom-time spray where your extension office advises it in warm, wet weather; resistant varieties for "
     "new trees."),
    (r"\b(?:peaches|plums|cherries|nectarines|apricots)\b[^?]*\b(?:rot\w*|mold\w*|brown spots?|mumm\w*)\b|\bbrown rot\b",
     "Stone fruit rotting on the tree is most often brown rot, a fungus: brown spots that spread with tan powdery "
     "tufts, then the fruit shrivels into a mummy. Pick off and destroy every rotten and mummified fruit, on the tree "
     "and the ground (it overwinters on them); prune to an open center so the tree dries fast; thin the fruit so none "
     "touch; and spray a fungicide labeled for brown rot at bloom and before harvest as your extension office's guide "
     "says. Insect damage lets it in, so keep fruit moths and curculio down too."),
    (r"\b(?:make|making|press\w*)\b[^?]*\b(?:apple )?cider\b(?![^?]*\bvinegar\b)",
     "Sweet apple cider: wash a mix of apples (sweet ones with some tart ones for flavor; no rotten ones, and "
     "windfalls only if clean and fresh), grind them to a pulp (a fruit grinder or a food processor), and press the "
     "pulp in a cider press or wrapped in cloth under weight; a bushel makes about 3 gallons. Keep it in the fridge "
     "and drink it within about a week, freeze it, or heat it to 160 F to pasteurize it: raw cider can carry E. "
     "coli, so children, older people and anyone pregnant should only have it pasteurized."),
    (r"\b(?:propagat\w*|root\w*|start\w*|grow\w*)\b[^?]*\bgrape(?:s|vines?)?\b[^?]*\b(?:cuttings?|from)\b|\bpropagat\w*\b[^?]*\bgrape",
     "Propagating grapes from hardwood cuttings: in late winter while dormant, cut pencil-thick canes from last "
     "year's growth into pieces with 3 or 4 buds, the bottom cut just below a bud and the top an inch above one (so "
     "you know which end is up). Keep them cold and damp until spring, then plant them in loose soil or pots with "
     "only the top bud above the surface and keep them moist; most root by summer. Plant out the next spring. "
     "Layering works too: bury a low cane still on the vine, and cut it free once it roots. Where phylloxera is a "
     "problem, grapes go on resistant rootstock: ask your extension office."),
)


_TREE_SPACING = re.compile(r"\b(?:how far apart|spacing|space)\b[^?]*\b(?:apple|pear|peach|plum|cherry|apricot|fig|fruit|"
                           r"nectarine)\s+trees?\b|\b(?:apple|pear|peach|plum|cherry|apricot|fig|fruit|nectarine)\s+trees?"
                           r"\b[^?]*\b(?:how far apart|spacing|apart)\b", re.I)


# The lawn, a second round (a lawn sweep, 2026-12-13: 20 of 40 went to the model): how often to mow, dandelions,
# when to water, dog spots, a greener lawn, starting one from seed, laying sod, mowing new grass, mushrooms, weeds
# without killing grass, getting it ready for winter, the last mowing, ants, how much seed, grass creeping into beds,
# grass for full sun and caring for a new lawn. After `LAWN` and `RULES`, so their answers stay theirs.
LAWN_TWO = (
    (r"\bhow often\b[^?]*\bmow\w*\b|\bmow\w*\b[^?]*\bhow often\b",
     "How often to mow: by growth, not the calendar: never cut more than a third of the blade at once, which means "
     "about every 5 to 7 days in spring's fast growth and every 10 to 14 in summer heat or drought. Keep it at 3 to "
     "4 in for cool-season grass, 1 to 2 for warm-season, with a sharp blade."),
    (r"\bdandelions?\b",
     "Dandelions: dig them out with a weeder when the soil's moist, getting the whole taproot (a piece left regrows). "
     "For many, a broadleaf weed killer for lawns (2,4-D or a triclopyr mix, by its label) in fall works best, when "
     "they pull it down to the roots. A thick lawn mowed tall shades out the seeds; pull flowers before they puff."),
    (r"\bwhat time\b[^?]*\bwater\w*\b[^?]*\b(?:grass|lawn)\b|\b(?:best|when)\b[^?]*\b(?:time|day)\b[^?]*\bwater\w*\b[^?]*\b(?:grass|lawn)\b",
     "When to water grass: early morning, about 4 to 10 a.m.: less lost to wind and heat, and the blades dry during the "
     "day. Evening watering leaves them wet all night and invites fungus. Water deeply, 1 inch a week, in one or two "
     "soakings, not a little every day."),
    (r"\bdog (?:urine|pee)\b|\b(?:urine|pee) (?:spots?|burns?)\b|\bdog spots?\b[^?]*\b(?:grass|lawn|yard)\b",
     "Dog urine spots: soak the spot with water soon after the dog goes (it dilutes the nitrogen that burns). Dead "
     "patches: rake out the dead grass, add a little topsoil, reseed or patch with a repair mix, and keep it moist. "
     "Train the dog to a mulched or gravel spot. Supplements that claim to fix it mostly don't; water does."),
    (r"\b(?:make|get)\w*\b[^?]*\b(?:lawn|grass)\b[^?]*\bgreener\b|\bgreener (?:lawn|grass)\b",
     "A greener lawn: feed it at the right time (fall for cool-season grass, late spring for warm), with iron added "
     "for a quick green; water deeply, 1 inch a week, in the morning; mow tall with a sharp blade (a dull one leaves "
     "brown, torn tips); leave the clippings; and test the soil for pH and lime or sulfur by its result."),
    (r"\b(?:start|grow|plant)\w*\b[^?]*\blawn\b[^?]*\bseed\b|\bnew lawn\b[^?]*\bseed\b|\bseed\w*\b[^?]*\bnew lawn\b",
     "A lawn from seed: early fall for cool-season grass (spring next best), late spring for warm-season. Kill or "
     "remove the old growth, loosen the top 4 to 6 in, rake level, add starter fertilizer, spread seed at the bag's "
     "rate in two passes crosswise, rake lightly and roll. Keep the top moist with light watering 2 or 3 times a day "
     "until it sprouts (1 to 3 weeks), then water less often and deeper."),
    (r"\b(?:lay|install|put down)\w*\b[^?]*\bsod\b",
     "Laying sod: prepare the soil like for seed (loosened, level, starter fertilizer), and lay it the day it arrives, "
     "starting along a straight edge, the seams staggered like bricks and pushed tight. Roll it, then water deeply "
     "right away (through to the soil under it) and daily for 2 weeks. Stay off it 2 to 3 weeks; mow when it's rooted "
     "and won't lift."),
    (r"\bhow long\b[^?]*\bafter\b[^?]*\bseed\w*\b[^?]*\bmow\b|\bmow\w*\b[^?]*\bnew (?:grass|lawn)\b",
     "Mowing new grass: when it's about a third taller than its mowing height (about 3 to 4 in for most), usually 3 "
     "to 4 weeks after sprouting. Sharp blade, dry grass and soil firm enough not to rut; take off no more than a third."),
    (r"\bmushrooms?\b[^?]*\b(?:lawn|yard|grass)\b|\b(?:lawn|yard|grass)\b[^?]*\bmushrooms?\b|\btoadstools?\b",
     "Mushrooms in a lawn: they come from fungus breaking down buried wood, roots or thatch after wet weather, and they "
     "don't hurt the grass. Knock them over or mow them, and pick them before kids or pets can eat any (some are "
     "poisonous). Less watering, aerating and dethatching make fewer."),
    (r"\b(?:kill|get rid of)\b[^?]*\bweeds\b[^?]*\bwithout\b[^?]*\b(?:grass|lawn)\b",
     "Killing weeds but not grass: a selective broadleaf weed killer made for lawns (by its label, for your grass type, "
     "on a calm day above about 60 F), never a non-selective one like glyphosate, which kills grass too. Spot-spray "
     "rather than blanket. A thick, tall lawn is the long fix; a pre-emergent in spring stops crabgrass."),
    (r"\b(?:prepare|get|ready)\w*\b[^?]*\blawn\b[^?]*\bwinter\b|\bwinteriz\w*\b[^?]*\blawn\b",
     "A lawn ready for winter: keep mowing until it stops growing, the last cut a little shorter (about 2 to 2 1/2 in); "
     "rake or mulch the leaves so they don't smother it; feed cool-season grass in fall; aerate and overseed thin spots "
     "early in fall; and water until the ground freezes if fall is dry. Store the mower clean and empty."),
    (r"\bwhen\b[^?]*\bstop mowing\b|\blast mow\w*\b",
     "When to stop mowing in fall: when the grass stops growing, usually after a few frosts once days stay under about "
     "50 F (late October to November in much of the US north). Lower the last cut to about 2 to 2 1/2 in to discourage "
     "snow mold."),
    (r"\bants?\b[^?]*\b(?:lawn|yard|grass)\b",
     "Ants in the lawn: most do no harm and even aerate. For mounds you don't want, rake them out and water deeply, "
     "or pour boiling water on a nest away from grass you want, or use an ant bait (they carry it to the colony). Fire "
     "ants, which sting: a bait made for them, on the whole yard."),
    (r"\bhow much\b[^?]*\bgrass seed\b|\bgrass seed\b[^?]*\bhow much\b",
     "How much grass seed: by the bag's rate for its type, roughly per 1,000 sq ft: tall fescue 6 to 8 lb for a new "
     "lawn (half for overseeding), Kentucky bluegrass 2 to 3, perennial ryegrass 5 to 8, Bermuda (hulled) 1 to 2. "
     "Measure the area (length times width) and divide by 1,000."),
    (r"\bgrass\b[^?]*\b(?:flower ?beds?|garden beds?|beds)\b|\bedging\b[^?]*\bbeds?\b",
     "Keeping grass out of flower beds: a deep edge (a spade cut 4 to 6 in deep, redone each spring, or a buried "
     "edging of metal, plastic or stone), cardboard or newspaper under 2 to 3 in of mulch, and pulling runners as they "
     "cross. Bermuda grass needs a deep barrier."),
    (r"\bbest grass\b[^?]*\b(?:sun|full sun)\b|\bgrass\b[^?]*\bfull sun\b",
     "Grass for full sun: in warm climates (the US South), Bermuda and zoysia (both drought-tough) or St. Augustine; in "
     "cool climates (the North), Kentucky bluegrass, tall fescue and perennial ryegrass, often blended; in between, "
     "tall fescue or zoysia. Pick by your area's climate and how much you'll water."),
    (r"\b(?:care|caring) for\b[^?]*\bnew lawn\b|\bnew lawn\b[^?]*\bcare\b",
     "Caring for a new lawn: keep the top inch moist until it's up (light watering 2 or 3 times a day), then water less "
     "often and deeper as it roots. Stay off it for 6 to 8 weeks. First mow at about a third taller than its height, "
     "with a sharp blade. Feed it lightly at about 6 weeks, and no weed killer until it's been mowed 3 or 4 times."),
)


SPRING_LAND = (  # a spring sweep (2026-12-13): fences after winter, a frost-heaved post, mud at the barn; checked first;
    # a loose fence post (a mixed sweep, 2026-12-14); a broken fence wire spliced (a fifth mixed sweep, 2026-12-14); a
    # gate that won't close, potholes in a gravel drive (a ninth); an electric fence shorting or weak (urgent household
    # problems, 2026-12-14)
    # a fifteenth mixed sweep (2026-12-14): troubles said like things done ("I put ...", "I bought ...")
    # a twenty-fourth mixed sweep (2026-12-14): yard troubles said as they are
    # a forty-seventh mixed sweep, 2026-12-15: fences, pasture, ponds and hay said as they are
    # a sixty-ninth mixed sweep, 2026-12-15: fences and gates said as they are
    # a seventy-sixth mixed day (2026-12-15): weather on the homestead, said as it happened
    # a seventy-seventh mixed day (2026-12-15): compost, mulch and soil, said as they are
    # a seventy-eighth mixed day (2026-12-15): sugaring and foraging, said as they are
    (r"\bchestnuts?\b[^?]*\b(?:worms?|weevils?|grubs?|larvae|maggots?|holes)\b",
     "Worms in chestnuts are chestnut weevil grubs, hatched from eggs laid in the nut on the tree. Gather the "
     "nuts every day or two as they fall, because the grubs crawl out into the soil after a couple of weeks and"
     " come back as weevils next year. Drop the nuts in water and toss the floaters. To kill grubs in the rest,"
     " hold them in water at about 120 F for 20 to 30 minutes, then dry and refrigerate them. Picking up every "
     "fallen nut, and letting chickens run under the trees, cuts them down over the years."),
    (r"\b(?:wild garlic|wild onions?|onion grass|crow garlic)\b[^?]*\b(?:taking over|everywhere|all over|in (?:the |my |our )?(?:lawn|yard|grass|garden)|get rid|kill)\b",
     "Wild garlic or wild onion in the lawn grows from bulbs and little bulblets, so pulling usually leaves "
     "some behind: dig clumps out with a trowel in early spring when the soil is moist, getting all the bulbs. "
     "Mowing low and often weakens it over a few years. Its leaves are waxy, so many weed killers run off: one "
     "labeled for wild garlic in lawns, put on in late fall and again in early spring, works best. Before "
     "eating any, crush a leaf: no onion or garlic smell means it isn't, and some lookalikes are poisonous."),
    (r"\b(?:topsoil|soil|dirt|garden)\b[^?]*\b(?:washed (?:away|out|off)|eroding|erod\w*|washing away)\b|\berosion\b[^?]*\b(?:garden|yard|slope|hill|field|beds?)\b",
     "Soil washing away: cover it, because bare soil is what erodes. Keep beds mulched or in a cover crop all "
     "year and plants growing on slopes. Slow the water: run beds and rows across a slope, not down it; on a "
     "steep spot, terrace it or stake logs or boards across; and dig a swale or ditch above the garden to carry"
     " runoff around it. Fill gullies with rock or brush, not just dirt. Put back what's gone with compost, not"
     " bought topsoil alone. And find where the water comes from: a downspout or a driveway sending water onto "
     "the garden is the usual cause."),
    (r"\b(?:drought|dry spell|no rain)\b[^?]*\b(?:pastures?|paddocks?|grass|hay ?fields?)\b|\b(?:pastures?|paddocks?)\b[^?]*\b(?:dried up|burned up|burnt up|turned brown|is brown|are brown|so dry|too dry|bone dry)\b",
     "A pasture in drought: take the animals off before it's grazed below 3 to 4 inches, because grazing it "
     "short kills the roots and it won't come back when the rain does. Keep them in one small sacrifice lot and"
     " feed hay there, so the rest of the pasture can rest. Buy hay early, before prices climb, and count how "
     "many days you have. Fresh water matters more than ever. Hungry animals eat plants they'd normally leave, "
     "some of them poisonous, and drought-stressed corn, sorghum and sudangrass can hold nitrates, so walk it "
     "and keep them off those. If the hay won't last, sell animals early rather than late. When the rain comes,"
     " give it two or three weeks of regrowth before grazing again."),
    (r"\b(?:rain|wind|storm|hail)\b[^?]*\b(?:flattened|knocked down|laid down|lodged)\b[^?]*\b(?:hay|alfalfa|oats|wheat|grain|barley|rye)\b|\b(?:hay|alfalfa|oats|wheat|grain|barley|rye)\b[^?]*\b(?:is |got )?(?:lodged|flattened|laid over|lying flat)\b",
     "Standing hay or grain flattened by rain (lodged): give it a few dry, sunny days, since much of it lifts "
     "partway, though it won't stand fully again. Cut it as soon as the ground carries the equipment, before "
     "mold starts in the bottom of the mat. Mow into the way it leans, with the heads pointing at the mower, so"
     " the cutter gets under it; go slower and set it low, and expect less hay with more trash and stones in "
     "it. Hay that lay wet for a week or more can be moldy: don't feed moldy hay to horses, and test it or use "
     "it for bedding or mulch. Too much nitrogen, tall weak varieties and cutting late make lodging more "
     "likely."),
    (r"^\s*(?:hey mia,? )?(?:the |our |my )?(?:ground|soil|dirt|garden) (?:is|got|'s) (?:frozen|froze)(?: solid| hard| too hard)?(?: to dig)?\s*[?.!]*\s*$|\b(?:ground|soil|dirt)\b[^?]*\bfrozen\b[^?]*\b(?:dig|post|plant|bury|hole)\w*\b|\b(?:dig|post|plant|bury)\w*\b[^?]*\b(?:frozen ground|ground is frozen)\b",
     "Frozen ground: nothing gets planted in it, but a hole can still be dug if you thaw the spot first, with a"
     " fire or a pile of hot coals on it overnight, or a metal tub of hot charcoal turned over it; dig the soft"
     " part and repeat. A digging bar breaks frozen soil a few inches at a time better than a shovel. Keep "
     "heavy equipment off when the top is thawing to mud over frozen soil underneath: that ruts and packs it "
     "badly. Straw bales or thick mulch laid over a spot in fall keep it diggable through winter."),
    (r"\bpigs?\b[^?]*\b(?:rooting|digging|getting|going) (?:under|out under|beneath) (?:the |our |my )?fence\b",
     "Pigs rooting under the fence: run an electric wire low on the inside, about 6 to 8 in off the ground "
     "(nose height), with a second at about 18 in for bigger pigs; pigs respect a hot wire better than any "
     "other fence once trained to it in a small pen. Woven wire or hog panels need the bottom pinned to the "
     "ground or a hot wire inside them, since they root up the bottom edge. Keep the low wire clear of grass so"
     " it doesn't short."),
    (r"\bfence\b[^?]*\b(?:is |got |went )?(?:down|knocked down|flattened|blown down)\b[^?]*\b(?:storm|wind|tree|flood)\b|\b(?:storm|tree|wind)\b[^?]*\b(?:took|knocked|brought) (?:down )?(?:the |our |my )?fence\b",
     "A fence down after a storm: get the animals into a safe pen or another field first. Walk the whole line "
     "before you start, so you know what's down. For a tree on the fence, cut it off carefully (the wire is "
     "under tension and can whip back, so cut the tree, not the wire, and stand to the side). Splice broken "
     "wires, straighten or replace posts, and patch with a temporary electric strand if a full repair waits. "
     "Charger off while you work."),
    (r"\b(?:cattle|cows|steers|horses|bulls?|they)\b[^?]*\b(?:are |keep )?(?:leaning|pushing|rubbing|reaching) (?:on|over|through|against) (?:the |our |my )?fence\b",
     "Cattle leaning on the fence: they're reaching for greener grass on the other side, or scratching. Run one"
     " electric offset wire about two-thirds of their height, 8 to 12 in in from the fence on offset brackets: "
     "they learn fast and the fence lasts. Keep their side grazed fairly, set out a scratching post or brush, "
     "and fix sags right away, since a low spot is where they push."),
    (r"\bt-?posts?\b[^?]*\b(?:are |is |got )?bent\b",
     "Bent T-posts: pull them with a T-post puller and straighten them over a pipe or in a vise, or use them "
     "for garden stakes and drive new ones. A slight bend near the ground can be straightened in place with a "
     "length of pipe slid over the top for leverage. Posts bend where animals lean or a tree falls: an offset "
     "hot wire stops the leaning."),
    (r"\bgate hinges?\b[^?]*\b(?:broke|broken|snapped|bent|came off|pulled out)\b|\bhinge\b[^?]*\bgate\b[^?]*\b(?:broke|broken|snapped)\b",
     "A broken gate hinge: prop the gate level on a block so it isn't hanging from the other hinge. For a pin-"
     "and-strap tube gate, a new screw or lag hinge pin (sized to the gate's eye) goes in the post: drill a "
     "pilot hole and turn the bottom pin up, the top pin down, so it can't be lifted off. Wood gates take heavy"
     " strap hinges with carriage bolts through, not screws. A gate that keeps breaking hinges is sagging: "
     "brace it."),
    (r"\bchain[- ]?link\b[^?]*\b(?:is |got )?(?:bent|crushed|pushed in|damaged|torn)\b",
     "Bent chain link: unhook the ties along the bent stretch, straighten the top rail or replace the bent "
     "section (it slips into the next one), then stretch the mesh back with a come-along and a stretcher bar "
     "and re-tie it every 2 ft. A small dent pushes out by hand. Torn mesh: weave in a new strip, unscrewing "
     "one wire at a time to join it."),
    (r"\bhorses?\b[^?]*\b(?:chewing|chew|eating|cribbing on) (?:the |our |my )?(?:fence|boards|rails|wood)\b",
     "Horses chewing the fence: usually boredom or not enough forage, sometimes cribbing. Give more hay and "
     "turnout (horses chew wood when they're short of long fiber), run an electric wire along the top board on "
     "offset brackets, and paint the boards with a bitter anti-chew product or cap them with metal edging. A "
     "horse that bites, arches and sucks air is cribbing: ask your vet, it's a habit that needs more than "
     "paint."),
    (r"\b(?:fence )?insulators?\b[^?]*\b(?:are |is )?(?:cracked|broken|missing|melted)\b",
     "Cracked insulators leak the fence's charge into the post, so the fence is weak. Walk the line with a "
     "fence tester or listen for a ticking and look for sparks at night. Replace each cracked or sun-rotted one"
     " (UV-stabilized ones last); keep the wire from touching wood or steel. Charger off and unplugged while "
     "you work."),
    (r"\bpoly ?(?:wire|tape|rope)\b[^?]*\b(?:is |got )?(?:tangled|knotted|a mess)\b|\btangled (?:poly ?wire|poly ?tape)\b",
     "Tangled polywire: a geared reel stops most of it. Unwind it in a long line on the ground, work the knots "
     "out from the loose end, and reel it on under light tension walking backward. Cut and tie out a hopeless "
     "knot with a polywire knot or a connector (a plain knot breaks the steel strands and makes a weak spot). "
     "Wind it in the same direction every time."),
    (r"\b(?:wooden|wood|fence|split|board) rails?\b[^?]*\b(?:are |is )?(?:broken|snapped|cracked|rotted|down)\b|\brails?\b[^?]*\b(?:broken|snapped|cracked)\b[^?]*\b(?:fence|paddock|corral|pasture)\b|\b(?:fence )?boards?\b[^?]*\b(?:broken|snapped|cracked|kicked out)\b[^?]*\bfence\b",
     "Broken wooden fence rails: take the broken one out (pull the nails or screws, or slide a split rail out "
     "of its mortise), cut a new one to length from treated lumber, and fasten it with exterior screws or ring-"
     "shank nails, two at each post, on the animal side so they push against the post, not the fasteners. A "
     "quick fix today: screw a 2x4 cleat behind the break."),
    (r"\bpastures?\b[^?]*\b(?:overgrazed|grazed (?:down|to the dirt|too short)|eaten down|bare|worn out)\b|\b(?:grass|pasture)\b[^?]*\b(?:isn'?t|is not|not|won'?t|stopped) (?:growing|coming back)\b",
     "An overgrazed pasture, or grass that won't grow back: take the animals off and let it rest until it's 6 to 8 "
     "inches (30 days or more in summer), feeding hay in one sacrifice area meanwhile. Then graze in paddocks, take "
     "half and leave half, never below 3 to 4 inches. A soil test tells you the lime and fertilizer it needs; reseed "
     "bare ground. Dry weather or summer heat also stops cool-season grass: rest is still the answer."),
    (r"\bhay\b[^?]*\b(?:got rained on|got wet|rained on|is rained on)\b|\brain\w*\b[^?]*\bon (?:the |my |our )?(?:cut )?hay\b",
     "Hay rained on in the windrow: let the top dry, then ted or turn it so the underside dries too, and bale only "
     "when it's down to 15 to 18 percent (small squares) or 12 to 15 (rounds). Rain leaches out sugars and protein, so"
     " it's lower-quality feed: fine for beef cows and idle animals, test it before feeding horses. Hay already baled "
     "and soaked: open the bales or set them apart in the sun, check them for heat, and feed it first."),
    (r"\b(?:hay )?bales?\b[^?]*\b(?:too wet|wet|damp|baled wet)\b",
     "Bales that are too wet (over about 20 percent moisture) can mold and heat, even catch fire. Don't stack them in "
     "the barn: set them apart, cut sides up, somewhere airy and off the ground, and check them with a probe "
     "thermometer daily for two weeks: 150 F, move them apart; 175 F or a burning smell, call the fire department and "
     "don't open them yourself. Moldy hay isn't for horses. A preservative (propionic acid) lets you bale a bit "
     "wetter."),
    (r"\bround bales?\b[^?]*\b(?:rott\w*|mold\w*|spoil\w*|wet)\b[^?]*\b(?:bottom|underneath|ground)\b|\bbales?\b[^?]*\brott\w* on the bottom\b",
     "Round bales rotting on the bottom are wicking water up from the ground: up to a third of a bale stored outside "
     "on the ground can be lost. Store them on pallets, gravel, old tires or railroad ties, in rows north to south "
     "with the flat ends butted together, on a well-drained spot, and a foot or more apart so they dry. Net-wrapped "
     "bales shed rain better; a tarp or roof best. Don't feed moldy parts to horses."),
    (r"\b(?:field|hay|ground|soil|garden)\b[^?]*\btoo wet to (?:cut|mow|bale|plant|plow|till|work|dig|get on)\b",
     "A field too wet to cut or work: wait. Driving on wet ground leaves ruts and packs the soil for years, and hay "
     "cut into wet ground won't dry. A handful that holds together and smears means wait; one that crumbles means go. "
     "Waiting a few days costs less quality than you'd think, and grass hay cut later is still good feed for beef "
     "cows. Look at drainage (a ditch or tile) where it's always the last to dry."),
    (r"\bponds?\b[^?]*\b(?:is |are )?(?:low|dropping|going down|drying up|down a lot)\b",
     "A pond going low: in summer most ponds lose 1/4 inch or more a day to evaporation, which is normal in a dry "
     "spell. To tell a leak, set a bucket of pond water on a step in the pond: if the pond drops faster than the "
     "bucket, it's leaking. Check the overflow pipe and around it, and for burrows (muskrats) in the dam. Keep animals"
     " out of the dam with a fence and give them a trough."),
    (r"\b(?:water )?troughs?\b[^?]*\b(?:green|algae|slimy|dirty|scum)\b|\bstock tanks?\b[^?]*\b(?:green|algae|slimy|dirty)\b",
     "A green water trough: scrub it out with a stiff brush and rinse; animals drink less from dirty water. Keep it in"
     " the shade if you can, a smaller trough refilled more often, and a few goldfish in a big tank eat the algae "
     "(take them out before cold weather). A splash of plain household bleach is safe at about 2 to 3 ounces per 50 "
     "gallons, only in a trough with no fish. Barley straw in a mesh bag slows algae too."),
    (r"\b(?:stock tank|water trough|trough|stock trough)s?\b[^?]*\b(?:leak\w*|leaky|cracked|hole)\b",
     "A leaking stock tank or trough: empty and dry it, find the leak (a rusted seam or a crack), clean the spot to "
     "bare metal or plastic and roughen it. Galvanized steel: a two-part epoxy, or a stock tank sealant on the inside "
     "seam. Poly tanks: a plastic-welding kit or a plastic epoxy. Check the float valve and drain plug first, often "
     "the actual leak. Use a sealant labeled safe for drinking water."),
    (r"\bcattle guards?\b[^?]*\b(?:full|filled|packed|clogged)\b",
     "A cattle guard full of dirt stops working: animals walk right over a packed one. Lift out the grid if it's "
     "removable, or shovel out the pit, and clear the cleanout or the drain. Keep road gravel graded away from it. A "
     "guard needs its pit open below the bars, about a foot deep, to turn animals."),
    (r"\bfence ?(?:line|row)s?\b[^?]*\b(?:overgrown|grown up|brushy|full of brush|weeds)\b",
     "An overgrown fence line: cut the brush and small trees back a few feet on each side with a brush cutter or "
     "loppers, keeping vines off the wire, and mow or graze it after so it doesn't come back. On an electric fence, "
     "weeds touching the hot wire drain it, so keep a strip clear under it. Check the posts and wire as you go: trees "
     "growing into a fence push it over."),
    (r"\bt-?posts?\b[^?]*\b(?:pulling out|pulled out|coming up|lifting|loose|leaning)\b",
     "T-posts pulling out are usually the wire pulling them up in a dip, or soft ground. Drive them back with a post "
     "driver (with the anchor plate fully below the ground, about 2 ft deep), set a wood post in each low spot or tie "
     "a deadman (a weight or buried anchor) to hold the wire down, and check the corners are braced so the line "
     "doesn't do the bracing. Wear eye and ear protection driving them."),
    (r"\bgate (?:latch|chain|hinge)\b[^?]*\b(?:broke|broken|busted|missing|won'?t (?:hold|stay|close))\b",
     "A broken gate latch: a chain with a snap or a slip hook works today, the clip end facing in so animals don't rub"
     " it open. Replace it with a gate latch that suits the animals: a spring latch or a two-way latch for a horse or "
     "goat that learns to open things, set where they can't reach. A sagging gate breaks latches: check the hinges and"
     " post first."),
    (r"\b(?:sprinklers?|sprinkler heads?)\b[^?]*\b(?:isn'?t|aren'?t|doesn'?t|don'?t|won'?t|not) (?:reach\w*|cover\w*|spray\w* far)\b",
     "A sprinkler that doesn't reach: low water pressure first (other taps or a hose running), then a clogged nozzle "
     "or screen (unscrew and rinse it), then the adjustment: on a rotor, the screw on top sets the distance (open it "
     "out); on a spray head, swap the nozzle for one with a longer throw. A head tilted or sunk in grass sprays short."),
    (r"\b(?:grass|lawn)\b[^?]*\b(?:won'?t|doesn'?t|will not|can'?t) grow\b[^?]*\bunder (?:the |a |my |our )?(?:trees?|oak|maple|pine)\b",
     "Grass under a tree: shade and roots win. Try a shade mix (fine fescues), thin the lower branches to let light "
     "in, water and feed it more than the open lawn, and mow it higher. In deep shade, give it up for mulch in a wide "
     "ring (not piled against the trunk) or a shade groundcover like ajuga, vinca or hostas."),
    (r"\bhedge\b[^?]*\b(?:bare|thin|brown|dead) (?:spots?|patches?|areas?)\b|\bbare spots? in (?:the |my |a )?hedge\b|\bhedge\b[^?]*\bbare (?:at the bottom|underneath|down low|below|at the base)\b",
     "Bare spots in a hedge: most often too little light low down, so trim it narrower at the top than the bottom. "
     "A brown patch can be a dog, road salt, a dead branch or blight: cut the dead wood back to green. Feed and water "
     "it, and many hedges (privet, yew, boxwood) fill in; conifers like arborvitae don't regrow from bare wood, so "
     "plant a new one in the gap."),
    (r"\btree\b[^?]*\bleaning (?:toward|towards|over|on) (?:the |my |our )?(?:house|roof|shed|barn|garage|power ?lines?|road)\b",
     "A tree leaning toward the house: a lean it has always had and that grew that way is usually fine; a new lean is "
     "trouble, especially with the soil heaved or cracked on the far side, or roots lifting. Don't cut it yourself: a "
     "leaning tree can split and swing when felled. Have an arborist look, and keep off that side of the house in a "
     "storm until they have. Near power lines, call the power company."),
    (r"\b(?:patio |walkway )?pavers?\b[^?]*\b(?:sinking|sunk|sunken|settl\w*|uneven|heav\w*)\b",
     "Sunken pavers: pry the low ones out (two flat screwdrivers), add and pack paver base sand under them a little "
     "high, tap them back with a rubber mallet, and sweep polymeric sand into the joints. A wide area sinking means "
     "the base underneath washed out: fix the drainage (a downspout dumping there) first."),
    (r"\bants?\b[^?]*\b(?:driveway|sidewalk|walkway|patio|pavers?)\b[^?]*\b(?:cracks?|joints?)\b|\bants?\b[^?]*\bin the (?:driveway|sidewalk|patio)\b",
     "Ants in the cracks of a driveway or patio: boiling water poured into the holes, then refill the joints with "
     "polymeric sand or seal the cracks so they can't move back. A borax bait (borax in sugar water) carried back "
     "kills the nest; keep it from pets. Outside they're mostly harmless, so the cracks are the real fix."),
    (r"\btoo much fertiliz\w*|\bover-? ?fertiliz\w*|\bfertilizer burn\w*",
     "Too much fertilizer: water deeply, an inch or more, and again over the next few days to wash the extra salts "
     "down past the roots. Scoop up any granules still on top. Brown, burnt leaf edges won't recover, but new growth "
     "will. Don't feed again for a month or two, and wait a couple of weeks before sowing seed into it."),
    (r"\b(?:electric fence|hot wire|fence charger|energi[sz]er)\b[^?]*\b(?:short\w*|weak|not (?:working|shocking|hot)|"
     r"isn'?t (?:working|shocking|hot)|won'?t shock|doesn'?t shock|ticking|clicking|arcing|snapping)\b",
     "An electric fence shorting or weak: with a fence tester, check the charger's own terminals with the fence "
     "unhooked. Weak there: the charger or its battery or solar panel. Strong there: walk the line, testing as you go, "
     "and look for a wire touching a post or a metal gate, broken or missing insulators, weeds or branches on the "
     "wire (it ticks or snaps where it arcs, loudest at night), and a broken splice. Then the ground: 3 rods, 6 to 8 "
     "ft deep and 10 ft apart, wet soil, tight clamps; a dry ground is the most common weak fence. Unplug it before "
     "you touch the wire to fix it."),
    (r"\bgates?\b[^?]*\b(?:won'?t|doesn'?t|will not) (?:close|shut|latch|stay (?:closed|shut))\b",
     "A gate that won't close or latch: see where it catches. Dragging on the ground or hitting the latch low: it has "
     "sagged, so tighten the hinges, add a diagonal brace (or a turnbuckle and cable) running from low on the hinge "
     "side to high on the latch side, and lift it back. The hinge post leaning: reset or brace that post (it carries "
     "the whole gate). The gate square but the latch misses: move the latch or the catch to meet it. Swollen wood in "
     "wet weather: plane a little off the edge. Frost heave can lift a post in winter; it often settles in spring."),
    (r"\bpot ?holes?\b|\b(?:gravel|dirt) (?:drive(?:way)?|road|lane)\b[^?]*\b(?:ruts?|rutted|washboard\w*|washing out|washed out)\b",
     "Potholes in a gravel drive: filling them alone doesn't last; the water that made them does it again. Rake or "
     "dig each hole out square to firm ground, fill it with crushed gravel with fines (crusher run, 'road base', not "
     "round pea gravel) in 2 to 3 in layers, tamping each hard, and mound it slightly. Then fix the shape: the drive "
     "should be crowned higher in the middle so water runs off to the sides, with ditches or a culvert to carry it "
     "away. Every year or two, grade it with a box blade or a drag. On asphalt: clean the hole out dry and pack in "
     "cold patch, tamping it hard (driving over it with a car finishes it)."),
    (r"\b(?:fix\w*|splic\w*|repair\w*|mend\w*|join\w*|broken|snapped)\b[^?]*\b(?:fence|barbed|high.tensile|electric fence) wires?\b|\b(?:fence |barbed )?wire\b[^?]*\brust\w* through\b",
     "Fixing a broken fence wire: an electric fence's charger off and unplugged first, gloves and eye protection on "
     "(a cut wire under tension whips). Pull the two ends together with a fence stretcher or come-along, add a short "
     "piece of new wire if they don't reach, and join them: crimp sleeves with a crimping tool for high-tensile wire, "
     "or a Western Union splice (overlap about 6 in, then wrap each end tightly around the other wire 5 or 6 turns) "
     "for barbed or smooth wire. Barbed wire also takes a wire splicing tool or a gripple. Bring it back to tension "
     "slowly, and for an electric fence check the voltage at the far end once it's on."),
    (r"\bloose\b[^?]*\b(?:fence )?posts?\b|\b(?:fence )?posts?\b[^?]*\b(?:loose|wobbl\w*|leaning|rocks)\b"
     r"|\bfences?\b[^?]*\b(?:is |are )?(?:leaning|leans|tipping)\b",  # a fence leaning (a ninth mixed sweep, 2026-12-14)
     "A loose fence post: dig around it a little, straighten it, and tamp dry gravel or crushed rock in thin layers "
     "with a bar or a 2x4, hard, all the way up; gravel locks it and drains. Rotted at the ground (push a screwdriver "
     "in), it needs replacing, or a steel post-repair spike driven beside it and bolted on. A wood post can also be "
     "braced with a short treated stake driven deep beside it and screwed on. On a corner post, check the brace too."),
    (r"\bfrost[- ]?heav\w*\b|\bposts?\b[^?]*\b(?:heav\w*|pushed up|popped up|lifted)\b[^?]*\bfrost\b|\bfrost\b[^?]*\bposts?\b[^?]*\b(?:heav\w*|pushed up|popped up|lifted)\b",
     "A post heaved by frost: wait until the ground has thawed, then dig around it and drive or reset it deeper. Frost "
     "lifts posts whose foot sits above the frost line, and concrete that mushrooms out at the surface gives it a lip "
     "to push on. Set the post below your frost depth (the local building office has the figure), with a few inches "
     "of gravel under its foot and the hole backfilled with gravel or soil tamped in thin layers so water drains "
     "away; if you use concrete, keep its top below ground or sloped away from the post. A post in tamped gravel "
     "heaves less than one in concrete in clay."),
    (r"\bfenc\w*\b[^?]*\b(?:after (?:the )?winter|in (?:the )?spring|this spring)\b|\b(?:walk|check)\w*\b[^?]*\bfence ?lines?\b",
     "Checking fences after winter: walk every line before the stock goes out. Push on each post for rot at the "
     "ground and frost heave, and look for trees and limbs down on the wire, sagging or broken wire, popped staples "
     "or clips, and washouts under the fence at low spots and creek crossings. On an electric fence, clear weeds and "
     "branches touching it, replace cracked insulators, and test the voltage at the far end: most farm guides want "
     "at least 2,000 to 3,000 volts for cattle and more for sheep and goats. Tighten wire once the ground has thawed "
     "and firmed up."),
    (r"\bmud\w*\b[^?]*\b(?:barns?|paddocks?|gates?|barnyards?|feeders?|waterers?|water troughs?|lots?|pens?|sacrifice areas?)\b"
     r"|\b(?:barns?|paddocks?|barnyards?|gates?)\b[^?]*\bmud\w*\b",
     "Mud around the barn: first move the water off it, with gutters and downspouts on the barn led away, the ground "
     "sloped away, and a swale or ditch uphill to catch runoff. Then make a hard surface where the animals stand and "
     "walk most (the gate, the feeder, the waterer): scrape off the muck, lay geotextile fabric, 4 to 6 inches of "
     "large crushed rock, then 2 to 3 inches of fine gravel or screenings, compacted; these heavy-use pads are what "
     "extension offices recommend. Move feeders and waterers you can't pad, keep the animals in one sacrifice lot in "
     "wet spells so the pasture isn't churned, and wood chips help in a pinch."),
)
FALL_LAND = (  # a fall sweep (2026-12-13): seed potatoes kept, hay put up for winter
    (r"\bseed potato\w*\b[^?]*\b(?:stor\w*|keep\w*|over winter)\b|\b(?:stor\w*|keep\w*)\b[^?]*\bseed potato\w*\b",
     "Keeping seed potatoes: pick sound, egg-sized ones from plants that grew well and weren't diseased, cure them "
     "like eating potatoes, then keep them dark, cool (about 38 to 40 F) and humid, away from apples. About 2 to 4 "
     "weeks before planting, bring them into light at 50 to 60 F so they grow short, stubby green sprouts "
     "(chitting). Grocery potatoes are often treated against sprouting and can carry disease; certified seed "
     "potatoes are the safe start, and saving your own works for a few years."),
    (r"\bput\w* up hay\b|\bhay\b[^?]*\b(?:for|through) (?:the )?winter\b(?![^?]*\bhow much\b)",
     "Putting up hay for winter: buy or cut it in summer, when it's cheapest and the choice is best, and ask to see "
     "and smell it: green, leafy, sweet-smelling, no dust, mold or weeds. A cow eats about 2 to 2.5% of her weight a "
     "day, a horse 1.5 to 2.5%, a goat or sheep 3 to 4%; add 10 to 20% for waste and a late spring. Store it dry, off "
     "the ground on pallets, under a roof or a good tarp, with air around it. Never stack hay put up wet (it heats "
     "and can catch fire): check a new stack's temperature for the first two weeks, and above about 150 F, call the "
     "fire department before moving it."),
)


LAND_THREE = (  # a hundred-and-twenty-sixth mixed day (2026-12-17): the yard's troubles said as they are
    (r"\b(?:moles?|mole hills|molehills|tunnels in the (?:yard|lawn))\b",
     "Moles in the yard: they're after grubs and earthworms, and they aerate the soil, so many people live with them "
     "and stamp the ridges down. To get rid of them, a scissor or harpoon trap set in an active tunnel (stamp a "
     "ridge down and the one raised again next day is active) works best; the spikes, vibrating stakes and castor oil "
     "rarely do. Poison baits put pets and wildlife at risk. Killing every grub doesn't reliably stop them: earthworms "
     "are most of what they eat."),
    (r"\bgravel\b[^?]*\b(?:wash\w* (?:out|away)|eroding|ruts?|runs? off)\b|\b(?:driveway|drive|lane)\b[^?]*\bwash\w* (?:out|away)\b",
     "Gravel washing out: the water is running down the drive instead of across and off it. Shape it with a crown "
     "(the middle a few inches higher) so water sheds to the sides, put ditches along the sides, and on a slope turn "
     "the water off with a water bar or a culvert every so often before it gathers speed. Then rebuild with crushed "
     "gravel with fines (it packs; round pea gravel rolls away), compacted in layers. Fill the ruts after rain, not "
     "dry."),
    (r"\bpoison (?:ivy|oak|sumac)\b[^?]*\b(?:along|on|in|by|around|growing|all over|taking over|near|up)\b[^?]*\b(?:fence|yard|"
     r"tree|trees|garden|barn|shed|house|woods|path|driveway|property)\b|\b(?:get rid of|kill|remove|clear)\b[^?]*\bpoison (?:ivy|oak|sumac)\b",
     "Getting rid of poison ivy: long sleeves, gloves (disposable ones over cloth), and wash everything after, tools "
     "and gloves included; the oil stays on them for a year. Never burn it: the smoke carries the oil into lungs. "
     "Pull or dig small plants after a rain, roots and all, bagging them; cut big vines at the base and paint the "
     "stump at once with a brush-killer (triclopyr or glyphosate, by its label), and leave a dead vine on a tree a "
     "few weeks before pulling it. Expect to go back for the shoots. Goats eat it without harm."),
)


def _shrub(start: str) -> str:
    """The `SHRUBS` answer that starts with `start`: one answer said two ways stays one answer (sweep 141)."""
    return next(answer for _, answer in SHRUBS if isinstance(answer, str) and answer.startswith(start))


YARD_FOUR = (  # a hundred-and-forty-first mixed day (2026-12-17): the yard said as it is, after everything older
    (r"\b(?:hedges?|shrubs?|bush(?:es)?)\b[^?]*\b(?:(?:are|is|got|have gotten) )?overgrown\b",
     _shrub("An overgrown shrub")),
    (r"\b(?:grass|lawn|yard|weeds?)\b[^?]*\btoo (?:long|tall|high|thick) (?:to|for (?:the|my) mower to) (?:mow|cut)\b",
     "Grass too long to mow: raise the deck to its highest and mow it at that, then lower it a notch and mow again in a "
     "few days (never more than a third off at once, or the grass browns). Go slow, take half-width passes, and keep "
     "the blade sharp. Knee-high or worse: a string trimmer or a scythe first, rake it off, then mow. Walk it first "
     "for rocks, sticks, wire and animals."),
    (r"\b(?:ground|soil|dirt|clay)\b[^?]*\b(?:too hard|hard as (?:a )?(?:rock|concrete|brick)) (?:to dig|for (?:a|the) shovel)\b|"
     r"\b(?:can'?t|cannot) (?:get (?:a|the|my) shovel in|dig)\b[^?]*\b(?:hard|ground|clay)\b",
     "Ground too hard to dig: soak it. Run a slow hose on the spot (or fill the started hole with water) and dig the "
     "next day, when it's damp but not mud. A digging bar or a mattock breaks hard clay and rock far better than a "
     "shovel; keep the shovel's edge sharp with a file. For a lot of holes, rent a power auger (two-person for "
     "big ones). Call 811 to have lines marked before you dig."),
)


ORCHARD_TWO = (  # a hundred-and-fifty-seventh mixed day (2026-12-17): the orchard said as it is; its empty pecans row
    # first (pecans growing isn't the trouble), the rest last
    (r"\b(?:pecans?|walnuts?|hickory nuts?|nuts)\b[^?]*\b(?:empty|hollow|no meat|nothing inside|shriveled|pops)\b",
     "Empty nuts (pecans, walnuts, hickories): poor pollination (pecans need a second variety nearby that sheds pollen "
     "at the right time), drought in late summer while the kernels fill (water deeply then), a heavy crop the tree "
     "couldn't fill, or insects like the pecan weevil or stink bugs. Crack a few in late summer to see when it starts, "
     "and thin a very heavy set."),
    (r"\b(?:apples?|apple trees?|crabapples?|pears?)\b[^?]*\bscab\b|\bscab\b[^?]*\b(?:apples?|pears?)\b",
     "Apple scab: olive-green to black velvety spots on leaves, then corky dark spots on the fruit; leaves drop by "
     "summer. It lives in last year's fallen leaves, so rake and destroy them (or mow them to shreds) in fall, prune "
     "for air, and spray sulfur or a copper fungicide from bud break through petal fall in wet springs. The fruit is "
     "fine to eat, peeled. For new trees, plant a scab-resistant variety (Liberty, Enterprise, Freedom)."),
    (r"\bfigs?\b[^?]*\b(?:froze|frozen|died back|winter ?kill\w*|dead (?:to|at) the ground)\b",
     "A fig frozen back: wait. Figs often die to the ground in a hard winter and grow back from the roots, and many "
     "varieties fruit on new wood the same year. Scratch the bark in late spring: green underneath is alive. Cut "
     "dead wood back to live wood once leaves appear. Protect it next winter: mulch the base deep, or wrap it, or "
     "grow a cold-hardy kind (Chicago Hardy, Celeste)."),
    (r"\b(?:blackberr\w*|raspberr\w*|bramble)\b[^?]*\bcanes?\b[^?]*\b(?:died|dying|dead|turned brown)\b",
     "Blackberry or raspberry canes dying after they fruited is normal: canes live two years, growing the first and "
     "fruiting the second, then die. Cut those old canes to the ground after harvest. Canes dying before fruiting "
     "point to cane borer (wilted tips: cut below the swelling), cane blight or winter kill: cut out and burn them."),
    (r"\b(?:tree|trees|branch\w*)\b[^?]*\b(?:too much|so much|loaded with|heavy with|lots of) (?:fruit|apples|peaches|pears|plums)\b",
     "Too much fruit: thin it, or the fruit stays small, branches break and the tree skips next year. When the fruit "
     "is about the size of a nickel, a month after bloom, pick off all but one per cluster: apples and pears 6 to 8 in "
     "apart, peaches 6 to 8 in, plums 3 to 4. Prop loaded branches with a forked stick. It feels wasteful; the fruit "
     "left is bigger and sweeter."),
    (r"\bcedar[- ]apple rust\b|\b(?:orange|rusty|yellow[- ]orange) spots\b[^?]*\bapple\b",
     "Cedar-apple rust: bright yellow-orange spots on apple leaves in late spring. It needs a red cedar (juniper) "
     "nearby to finish its life: orange jelly-like horns on galls on the cedars in wet spring weather. Remove galls "
     "you can reach, or cedars within a few hundred yards if they're yours, spray a fungicide from pink bud to a month "
     "after bloom, and plant resistant varieties. It weakens a tree, rarely kills it."),
    (r"\bwalnuts?\b[^?]*\b(?:dropping|falling|drop\w*)\b[^?]*\b(?:early|green|already)\b",
     "Walnuts dropping early: some drop in early summer is the tree shedding what it can't fill. Later, look at "
     "the husks: black, slimy husks with maggots are walnut husk fly (the nut is usually fine, just stained); dark "
     "spots on leaves and husks is anthracnose (rake up the leaves); a dry summer drops them too, so water a young "
     "tree deeply."),
    (r"\belderberr\w*\b[^?]*\b(?:aren'?t|not|won'?t|never) (?:ripening|ripen|turning)\b",
     "Elderberries not ripening: they ripen over several weeks in late summer, the clusters turning from green to "
     "red to deep purple-black; pick a cluster when nearly every berry is dark and it droops. Clusters that stay "
     "green are usually short of water or sun, or the birds take the dark ones first: net them. Never eat them green "
     "or raw in quantity: cook them, and leave out stems and leaves."),
)


POND_TWO = (  # a hundred-and-sixty-third mixed day (2026-12-18): the pond said as it is; its spillway and seeping dam rows first
    # (washing out isn't the overflow pipe's how-to, a seep isn't a leaking pond), the rest last
    (r"\bspillway\b[^?]*\b(?:erod\w*|washing (?:out|away)|washed out|cutting|gully\w*)\b",
     "A spillway eroding: fix it before a big storm, since a spillway that cuts back can take the dam. Shape it wide "
     "and shallow, well to one side of the dam on undisturbed ground, and keep a thick sod on it (seed and mulch bare "
     "spots, no traffic). Where it's cutting, line it with riprap (rock bigger than a fist) over landscape fabric, and "
     "keep trees and burrows off the dam. A big cut, or water through the dam itself: call your NRCS office."),
    (r"\bdam\b[^?]*\b(?:seep\w*|wet (?:spot|below)|weeping|soggy)\b",
     "A dam seeping: look at the back slope below the waterline. A damp spot with clear water that stays the same "
     "size is common: mark its edges with flags and watch it after rains. Muddy or cloudy water coming out, a spot "
     "that's growing, boils, or the slope slumping means water is carrying the dam away: lower the pond if you can "
     "and call your NRCS office or an engineer now. Keep trees and burrowing animals off the dam either way."),
    (r"\b(?:koi|goldfish|fish)\b[^?]*\b(?:jumping|jump\w*|flashing|rubbing)\b",
     "Fish jumping or flashing (rubbing against the sides or bottom): test the water first, since ammonia, nitrite or "
     "low oxygen makes them jump; add air and change a quarter of the water if anything reads high. Flashing with "
     "clamped fins or white spots is parasites (ich, flukes): a salt treatment works in a pond without plants that "
     "mind it. Koi also jump at spawning in late spring, which is normal. Net the pond if they land outside it."),
    (r"\b(?:snails?)\b[^?]*\b(?:everywhere|all over|taking over|too many|overrun)\b|\b(?:tank|pond)\b[^?]*\b(?:full of|has) snails\b",
     "Snails everywhere: they boom on leftover food, so feed less (only what the fish eat in 2 or 3 minutes). Pull "
     "them out by hand, or drop in a lettuce leaf or a blanched zucchini slice overnight and lift it out full of "
     "snails. In aquaponics snails are mostly harmless clean-up crew; never use copper snail killers, which kill fish "
     "and shrimp too."),
)


def land_rule(context, words: str = "") -> Optional[str]:
    """Pure logic. The rule of thumb his words ask about (`SPRING_LAND`, fences after winter, a frost-heaved post,
    a loose fence post and mud at the barn, a pasture, hay, pond, trough and fence troubles said as they are, and `FALL_LAND`, seed potatoes and hay put up, first; `SHRUBS`, trees and shrubs in the yard, next; `ORCHARD`, an
    orchard sweep's rows; `PROPAGATE`, mushrooms indoors, sprouts, microgreens,
    grafting, cuttings and seeds, first; `PERENNIAL`, the perennial fruits, nuts and vegetables; `TREES`, planting and caring for trees;
    `BUYING`, buying land and starting out; `AQUA`, aquaponics and fish tanks; `POND`, the
    pond and its fish, then `FIELD`, hay and
    grain, then `LAWN`, the lawn
    and yard's, then `RULES`, then `LAWN_TWO`, a lawn sweep's gaps, then `LAND_THREE`, moles, gravel washing
    out and poison ivy on the land: sweep 126, then `YARD_FOUR`, overgrown hedges, grass too long
    to mow and ground too hard to dig: sweep 141, then `ORCHARD_TWO[1:]`, apple scab, a frozen fig, dead
    bramble canes, too much fruit, cedar-apple rust, walnuts dropping early, elderberries not ripening: sweep 157;
    its empty nuts row first of all; then `POND_TWO[2:]`, fish jumping or flashing and snails everywhere: sweep
    163, its eroding spillway and seeping dam first of all), or None; a fruit tree's spacing from its own
    kind's row (core/orchard.say_kind, which says its spacing with the rest), or the sizes' rule for "fruit trees"."""
    said = str(words or "")
    if _TREE_SPACING.search(said):
        from core import orchard

        kind = orchard.kind_in(said)
        if kind is not None:
            return orchard.say_kind(said)
        return ("Fruit trees by their size (the rootstock on the tag): standard trees about 20 to 30 ft apart, "
                "semi-dwarf about 12 to 15, dwarf about 6 to 10. Name the fruit (\"how far apart should I plant "
                "peach trees?\") for its own.")
    for pattern, answer in ORCHARD_TWO[:1] + POND_TWO[:2] + SPRING_LAND + FALL_LAND + SHRUBS + ORCHARD + PROPAGATE + PERENNIAL + TREES + BUYING + AQUA + POND + FIELD + LAWN + RULES + LAWN_TWO + LAND_THREE + YARD_FOUR + ORCHARD_TWO[1:] + POND_TWO[2:]:  # trees, buying land, the pond, the field, the lawn first
        if re.search(pattern, said, re.I):
            return answer(context) if callable(answer) else answer  # a US dollar figure, said for where he is
    return None


def register_land_rule_actions(registry) -> None:
    """Registers land_rule (the Knowledge app's, in its project_plans domain): read only, his own words."""
    from core.assistant_actions import AssistantAction

    registry.register(AssistantAction(
        name="land_rule", domain="project_plans",
        description="The land's rules of thumb: wood ash, a soil test, lime, cover crops, fruit trees' spacing and "
                    "years to fruit, grafting, swales, a pond's depth and stocking, a greenhouse's size.",
        parameters={"type": "object", "properties": {"question": {"type": "string", "description": "his words"}},
                    "required": []},
        handler=lambda c, a: land_rule(c, str(a.get("question") or "")) or (
            "Which one? I know wood ash, soil tests, lime, cover crops, fruit tree spacing and years to fruit, "
            "grafting, swales, ponds and greenhouse size."),
        prompt_arg="question", trigger_phrases=("cover crop", "wood ash", "soil ph")))
