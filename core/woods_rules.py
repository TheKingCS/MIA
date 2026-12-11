"""
core.woods_rules
==================

The woods, the wild and the hunt, in code (a woods sweep, 2026-12-02: each went to the model). `woods_rule` answers
by what his words ask (`RULES`, each needing its subject, safety and his state's rules said where they matter):
felling a tree and reading its lean, managing a woodlot and its cords an acre (the acres his firewood takes too), the
trees in a cord, when to cut firewood, tapping a maple,
wild plants to eat (the rules for foraging; never identifying a mushroom, which is an expert's in hand), ramps,
dandelion tea, cleaning a rabbit, field dressing a deer, a deer cartridge, the season, sharpening a knife, storing
ammunition, trapping and snares, and how long a person lasts without water. A field sweep (2026-12-11) added: hanging
a deer, mushrooms in general (no rule tells), dandelions, foraging by season, cattails, acorns, north without a compass,
sighting in a rifle, deer tallow, plucking a turkey, wild honey, camp knots, signaling for help, warm in a winter
camp, char cloth, smoking fish, a fish trap, catfish bait and a hook from scratch. An outdoors sweep (same day) added, first: lost in the
woods, not getting lost, a topo map, stranded in the cold, banking a stove, poison ivy, ticks, a bear bag, meeting a
bear or a mountain lion, a solar still, a cat hole and collecting rainwater.

Usual practice, said as such; his state's wildlife agency sets seasons, legal cartridges and traps. Read only.
"""

from __future__ import annotations

import re
from typing import Optional

from core.logger import get_logger

log = get_logger(__name__)

# (what his words ask, the answer), checked in order; each needs its subject
RULES = (
    # an outdoors sweep (2026-12-11: each went to the model); first, so older broad rows don't take them
    (r"^(?![^?]*\b(?:keep|avoid|not|prevent|stop)\b[^?]*\blost\b)[^?]*?\b(?:i'?m|i am|we'?re|we are|get|got|gets|getting) lost\b[^?]*\b(?:woods|forest|wild\w*|hik\w*|trail)\b|"
     r"\bwhat (?:should|do) (?:i|we|you) do if (?:i|we|you) (?:get|are|got) lost\b",
     "Lost in the woods: STOP. Stop moving (walking on is how people get more lost), Think about how you came, Observe "
     "(trail, sun, sounds of roads or water), Plan. If anyone knows where you went, stay put: you're far easier to find "
     "standing still. Call or text your emergency number if you have any signal (a text gets through when a call won't) "
     "and save the battery. Blow a whistle in threes. Before dark, make shelter: out of the wind, something between you "
     "and the ground, dry layers on. Stay with water but don't drink it untreated unless it's that or nothing."),
    (r"\b(?:keep|stop) (?:from )?(?:getting|being) lost\b|\b(?:avoid|not) (?:getting )?lost\b[^?]*\b(?:woods|forest|hik\w*|trail)\b",
     "Not getting lost: tell someone where you're going and when you'll be back, and stick to it. Carry a map and "
     "compass you know how to use, plus a phone with offline maps and a spare battery. At each trail junction look back, "
     "so you know it coming the other way. Note landmarks, check the time, set a turn-around time, and stay on the "
     "trail. A whistle and a headlamp in the pack, always."),
    (r"\b(?:read|use|understand)\w*\b[^?]*\b(?:topo(?:graphic(?:al)?)?|contour)\b[^?]*\bmaps?\b|\bcontour lines?\b",
     "Reading a topo map: contour lines join points at the same height. Lines close together mean steep, far apart mean "
     "gentle, small closed circles are hilltops. The contour interval (in the legend) is the height between lines; the "
     "bolder index lines are labeled. Where lines cross a stream they make a V pointing uphill (upstream). Check the "
     "scale, keep north at the top, and set the declination on your compass from the map's margin."),
    (r"\b(?:stranded|stuck|trapped|broke down|broken down)\b[^?]*\b(?:cold|snow\w*|winter|blizzard|freez\w*)\b|"
     r"\b(?:stay|keep) warm\b[^?]*\b(?:stranded|stuck)\b",
     "Stranded in the cold: call your emergency number if you can. With a vehicle, stay with it: it's shelter and easy "
     "to spot. Run the engine about 10 minutes an hour for heat, with the exhaust pipe dug clear of snow and a window "
     "cracked (carbon monoxide kills), and tie something bright to the antenna. Outdoors: get out of the wind, put "
     "something between you and the ground (it steals heat fastest), stay dry, add layers before you're cold, cover "
     "your head, and eat and drink to keep making heat. Shivering that stops, or confusion, is hypothermia: get help."),
    (r"\bbank\w*\b[^?]*\b(?:fire|stove|wood ?stove|coals)\b|\b(?:fire|stove)\b[^?]*\b(?:overnight|all night)\b",
     "Banking a wood stove for the night: rake the coals forward toward the door, load big hardwood splits tight to the "
     "back, and leave the air open 15 to 20 minutes until they char, then turn it down. Not all the way: a choked, "
     "smoldering fire makes creosote, which causes chimney fires. A campfire isn't banked: drown it, stir it and drown "
     "it again until it's cold to the touch before you sleep or leave."),
    (r"\b(?:identif\w*|recogni[sz]e|spot|tell|look like|know)\b[^?]*\bpoison (?:ivy|oak|sumac)\b|\bwhat does poison (?:ivy|oak|sumac) look like\b",
     "Poison ivy: \"leaves of three, let it be\": three leaflets, the middle one on a longer stalk, edges smooth or "
     "notched, shiny or dull, red in spring and fall. It grows as ground cover, a shrub or a vine; an old vine on a tree "
     "is fuzzy with hair-like roots (\"hairy vine, no friend of mine\"), and it has white berries. Touched it? Wash with "
     "soap and cool water within 30 minutes, and wash clothes, tools and the dog. Never burn it: the smoke harms lungs."),
    (r"^(?![^?]*\b(?:dogs?|cats?|pets?|horses?|cows?|cattle|chickens?|goats?|yard|lawn)\b)[^?]*?\b(?:avoid|prevent|keep|repel|protect\w*)\w*\b[^?]*\bticks?\b|\bticks?\b[^?]*\b(?:repel\w*|prevent\w*|avoid\w*)\b",
     "Keeping ticks off: permethrin on clothes and boots (not skin), DEET or picaridin on skin; long pants tucked into "
     "socks, light colors to spot them, the middle of the trail away from brush. After, check all over (behind knees, "
     "waist, armpits, scalp), shower within 2 hours, and tumble clothes on high heat 10 minutes. Remove a tick with fine "
     "tweezers close to the skin, pulling straight up. A rash or fever in the weeks after: see a doctor."),
    (r"\b(?:hang|store|protect)\w*\b[^?]*\b(?:bear (?:bag|canister)|food from bears)\b|\bbear (?:bag|hang)\b",
     "Hanging a bear bag: everything with a smell (food, trash, toothpaste) goes in, cooked and stored at least 200 ft "
     "from your tent. Throw a line over a branch 15 to 20 ft up and hang the bag about 12 ft off the ground, 6 ft out "
     "from the trunk and a few feet below the branch. Where it's required, or there are no good trees, a bear canister "
     "is better: many grizzly areas require one."),
    (r"\b(?:see|meet|encounter|run into|come across)\w*\b[^?]*\bbears?\b|\bbear (?:encounter|attack)\b|\bbears? (?:charg|attack)\w*\b",
     "Meeting a bear: don't run, and don't climb. Stay calm, speak in a low voice, look big, group up, and back away "
     "slowly, giving it a way out; have bear spray ready and use it if it comes close (a 2 to 3 second burst at its "
     "face). If a brown or grizzly bear makes contact defending itself, lie flat on your stomach, hands behind your neck, "
     "pack on, and stay still until it leaves. If a black bear attacks, or any bear stalks you or comes into your tent, "
     "fight back hard, at the face. Then call your emergency number."),
    (r"\b(?:see|meet|encounter|run into|come across)\w*\b[^?]*\b(?:mountain lions?|cougars?|pumas?|panthers?)\b|"
     r"\b(?:mountain lion|cougar|puma) (?:encounter|attack)\b",
     "Meeting a mountain lion: never run (it triggers a chase) and don't crouch. Pick up small children, face it, make "
     "eye contact, look big (arms up, jacket open), speak loud and firm, and back away slowly. Throw rocks or sticks if "
     "it comes closer. If it attacks, fight back with everything, stay on your feet, and protect your neck. Then call "
     "your emergency number."),
    (r"\b(?:make|build|dig)\w*\b[^?]*\bsolar still\b|\bsolar still\b",
     "A solar still: dig a pit about 3 ft across and 2 ft deep in damp ground, set a cup in the middle, pack green "
     "plants around it, stretch clear plastic over the top sealed with soil, and put a small stone in the middle so it "
     "dips over the cup. Sun-heated water condenses and drips in. It's a last resort: often under a cup a day, so don't "
     "sweat out more digging in the heat than you'll get. Dig in the cool hours."),
    (r"\b(?:dig|make|use)\w*\b[^?]*\bcat ?holes?\b|\bcat ?holes?\b|\bpoop\w*\b[^?]*\b(?:woods|outdoors|camping|trail)\b",
     "A cat hole: at least 200 ft (about 70 steps) from water, trails and camp, dig 6 to 8 in deep and 4 to 6 in "
     "across in dark, rich soil. Fill it in and cover it over so it looks untouched. Pack out the toilet paper in a bag "
     "where you can; some places (deserts, some rivers) want everything packed out."),
    (r"\b(?:collect|catch|harvest|gather|save)\w*\b[^?]*\brain ?water\b|\brain ?water\b[^?]*\b(?:collect\w*|catch\w*|harvest\w*)\b",
     "Collecting rainwater: off a roof, gutters to a covered barrel or tank with a screen against mosquitoes and "
     "leaves, and a first-flush diverter to dump the dirtiest first water; each inch of rain on 1,000 sq ft of roof "
     "is about 600 gallons. In camp, a tarp angled to a corner into a pot. For drinking, filter and boil or disinfect "
     "it first: roofs carry bird droppings. Some states limit rain catching, so check yours."),
    # a whole-turn sweep, 2026-12-03: it went to the model
    (r"(?![^?]*\b(?:log splitter|splitter)\b[^?]*\b(?:buy|rent|size|ton)\b)(?:\bhow (?:do|should|can|to) (?:i |we |you )?"
     r"(?:best )?|\b(?:best|easiest|fastest|safest|right) way to )(?:split|splitting) (?:fire ?wood|wood|logs?|rounds?)\b",
     "Splitting firewood: a splitting maul (6 to 8 lb) for big rounds, a splitting axe for smaller ones. Stand the "
     "round on a chopping block, read it for the checks (cracks) in its end and hit along them, near the edge rather "
     "than the middle, and work off slabs round the outside. Feet apart, the block low enough that the head strikes "
     "with your arms straight, and a clear swing. Wood splits easiest freshly cut or frozen hard; knots and crotches "
     "go to the splitter or the pile for the stove's big pieces. A hydraulic splitter (20 to 25 tons for a home) for "
     "more than a few cords a year; split before it seasons, it dries twice as fast."),
    # how to tell in general: no rule tells, said in code (a field sweep, 2026-12-11); this one, from words, stays the model's
    (r"\bhow (?:do|can|would|to) (?:i |we |you )?(?:tell|know)\b[^?]*\b(?:a |wild )?mushrooms?\b[^?]*\b(?:poison\w*|safe|edible|toxic)\b|"
     r"\bare (?:wild |any )?mushrooms? (?:safe|edible|poisonous)\b|\bhow to (?:identify|spot) (?:poisonous|toxic|edible) mushrooms?\b",
     "There's no rule of thumb that tells a poisonous mushroom from a safe one: not the smell, the taste, silver "
     "turning black, animals eating it, or a cap that peels. Some of the deadliest (death caps and destroying angels) "
     "look plain and taste fine, and the harm shows only a day or two later, once the liver is damaged. Eat a wild "
     "mushroom only when an experienced local forager or a mushroom club has identified it in hand; I'll never "
     "identify one from words or a picture. If someone ate one nobody identified, call Poison Control or your "
     "emergency number now, even if they feel fine."),
    # never these: a mushroom identified from words, or a tree that's down on a person or a line
    (r"\b(?:identif\w*|tell (?:if|whether)|safe to eat|edible|is (?:this|it) (?:a )?morel)\b[^?]*\bmushrooms?\b|\bmorels?\b[^?]*\b"
     r"(?:identif\w*|tell|safe|false)\b|\bmushrooms?\b[^?]*\b(?:identif\w*|edible|safe to eat)\b", None),
    (r"\b(?:fell\w*|cut(?:ting)? down|drop(?:ping)?)\b[^?]*\b(?:a |the |this |that )?trees?\b(?![^?]*\b(?:on (?:the|my|a) (?:house|"
     r"car|truck|line|roof)|power line)\b)",
     "Felling a tree safely: a helmet with a face screen and ear protection, chaps, boots and gloves, and never alone. "
     "Check the lean and the wind, clear brush around the trunk, and plan two escape paths about 45 degrees back from "
     "the fall. Cut a notch facing where it should fall, about a fifth to a quarter of the way into the trunk, then the "
     "back cut from the other side a little above the notch's floor, leaving a hinge about a tenth of the diameter to "
     "steer it; wedge it if it sits back. Walk away along an escape path as it goes, and watch overhead for falling "
     "limbs (widowmakers). A tree near a house or a power line, or hung up in another, is a pro's or the utility's."),
    (r"\b(?:which way|what direction|where)\b[^?]*\btrees?\b[^?]*\bfall\b|\btrees?\b[^?]*\blean\w*\b",
     "Reading which way a tree will fall: stand back two directions at right angles and look for its lean (a plumb "
     "line or an axe handle held loosely helps), then the weight of its crown (more limbs on one side pull it), the "
     "wind, and any rot or a split in the trunk (which makes it unpredictable: leave that one to a pro). A notch and "
     "hinge can steer a tree up to about 15 degrees off its natural lean, not more."),
    (r"\b(?:manag\w*|improv\w*|thin\w*|take care of)\b[^?]*\b(?:woodlot|woods|forest|timber|wood ?land)\b|\bwoodlot\b",
     "Managing a woodlot: a forest management plan from your state forester or a consulting forester comes first (it "
     "often lowers your taxes and opens cost-share money). Then: thin around the best trees you want to grow (crop "
     "trees), cutting the crooked, diseased and crowded ones for firewood; leave snags and some downed wood for "
     "wildlife; keep logging roads above wet ground; and cut on frozen or dry ground. A well-managed woodlot gives "
     "about a half to one cord an acre a year forever."),
    (r"\bhow many trees\b[^?]*\bcord\b",
     "Trees in a cord, by their width at chest height (the usual extension rule of thumb, hardwoods with a good "
     "trunk): about 10 to 12 trees 8 inches across, 5 or 6 at 12 inches, 2 or 3 at 16 inches, and 1 or 2 at 20 "
     "inches. A cord is 128 cubic feet stacked (4 by 4 by 8); crooked or forked trees give less."),
    (r"\bcords?\b[^?]*\b(?:per|an?|each) acre\b|\bhow many cords\b[^?]*\b(?:woods|woodlot|forest|acres?)\b|"
     r"\bhow many acres\b[^?]*\bfire ?wood\b",
     "Cords an acre: a hardwood woodlot holds about 15 to 30 cords standing an acre (more in old, well-stocked woods), "
     "and grows about a half to one cord an acre a year. So for 4 to 5 cords a winter, cut sustainably, about 5 to 10 "
     "acres of managed woods. Your state forester can cruise it for the real figure."),
    (r"\b(?:best|right|good)\b[^?]*\btime\b[^?]*\b(?:cut|fell|split)\w*\b[^?]*\b(?:fire ?wood|wood|trees?)\b|\bwhen (?:should|do) "
     r"(?:i|we) (?:cut|fell)\b[^?]*\b(?:fire ?wood|wood|trees?)\b",
     "The best time to cut firewood is late fall through winter, once the leaves are off: the sap is down, there are "
     "no bugs, the brush is easy to see through and frozen ground carries the truck. Cut and split it in winter or "
     "early spring to burn the next winter (it needs 6 to 12 months stacked, oak 1 to 2 years)."),
    (r"\btap\w*\b[^?]*\bmaples?\b|\bmaples?\b[^?]*\btap\w*\b",
     "Tapping a maple: when nights freeze and days thaw into the 40s (late winter, often February to March), drill a "
     "5/16 in hole about 1 1/2 to 2 in deep, slightly upward, on the sunny side about 3 ft up, in sound wood a few "
     "inches from last year's holes. Tap in the spout gently (don't split the bark), hang a bucket or run tubing. A "
     "tree 10 in across takes one tap, 18 in two (ask \"how many taps for a 16 inch tree?\"). About 40 gallons of sap "
     "boil to a gallon of syrup. Pull the taps when the buds swell (the sap turns bitter)."),
    # what to forage in a season (a field sweep, 2026-12-11), before the general rules
    (r"\b(?:forag\w*|wild (?:plants?|foods?|edibles?|greens))\b[^?]*\b(?:spring|summer|fall|autumn|winter)\b|\b(?:spring|summer|fall|"
     r"autumn|winter)\b[^?]*\bforag\w*\b|\bin season\b[^?]*\bforag\w*\b",
     "What to forage by season (the common, easier ones; your region shifts the timing): spring: dandelion, ramps, "
     "fiddleheads (ostrich fern only, cooked), stinging nettle (cooked), violets, chickweed. Summer: blackberries, "
     "raspberries, mulberries, elderberries (ripe and cooked; the stems, leaves and raw berries are toxic), purslane, "
     "lamb's quarters, plantain. Fall: black walnuts, hickory nuts, acorns (leached first), persimmons after a frost, "
     "rose hips, pawpaws. Winter: rose hips, wintergreen, white pine needle tea (never yew, which is deadly), cattail "
     "roots, and nuts kept from fall. Identify each for certain with a regional field guide before eating any, and "
     "never a wild mushroom from words or pictures."),
    (r"\bwild\b[^?]*\b(?:plants?|greens|foods?|edibles?|berries)\b[^?]*\b(?:eat|edible|forage|safe)\b|\b(?:forag\w*)\b|"
     r"\bwhat plants? (?:are|is) (?:edible|safe to eat)\b[^?]*\b(?:woods|forest|wild)\b",  # an outdoors sweep, 2026-12-11
     "Foraging safely: eat only what you've identified for certain, with a regional field guide and ideally someone "
     "who knows it in person; many edibles have deadly lookalikes (wild carrot and poison hemlock, for one). Easy, "
     "low-risk ones to start: dandelion, plantain, lamb's quarters, purslane, chickweed, wood sorrel, blackberries and "
     "raspberries, black walnuts and hickory nuts (wild grapes have a deadly lookalike, Canada moonseed, and cattails "
     "a toxic iris: learn them in person first). Avoid roadsides and sprayed ground, "
     "take a little from each patch, and never wild mushrooms from words or pictures alone."),
    (r"\bramps?\b",
     "Ramps (wild leeks) come up in early spring, often March to May, in rich, moist hardwood woods before the trees "
     "leaf out. Harvest them sustainably: one leaf per plant, or only a few bulbs from a big patch (they take 5 to 7 "
     "years to grow from seed, and some states protect them). Lily of the valley looks similar and is poisonous: ramps "
     "smell strongly of onion and garlic when crushed."),
    (r"\b(?:are|is) dandelions? (?:edible|safe)\b|\bcan (?:i|you|we|people) eat dandelions?\b",
     "Dandelions are edible from root to flower, and an easy first wild food (no deadly lookalike): young leaves "
     "raw in a salad or cooked like spinach (less bitter before it flowers), the flowers in fritters or wine, and the "
     "roots roasted as a coffee stand-in. Pick away from roads and lawns that were sprayed, and wash them well."),
    (r"\bdandelions?\b[^?]*\b(?:tea|coffee|wine|greens|salad|eat|edible)\b|\beat\w*\b[^?]*\bdandelions?\b",
     "Dandelion tea: a tablespoon of washed fresh leaves or flowers, or a teaspoon dried, steeped in a cup of hot water "
     "for 5 to 10 minutes. Roasted roots (dug in fall, chopped and roasted at about 350 F until brown) make a coffee "
     "stand-in. The young spring leaves are best in salads, less bitter before it flowers. Pick away from roads and "
     "sprayed lawns."),
    # a wild one, never his own raised or pet rabbit (the review, 2026-12-02)
    (r"^(?![^?]*\b(?:my|our|pet|raised|meat) (?:rabbits?|bunn(?:y|ies))\b)[^?]*?\b(?:clean|dress|skin|butcher|process)\w*\b[^?]*"
     r"\b(?:rabbits?|squirrels?)\b",
     "Cleaning a rabbit or squirrel: gloves on (wild rabbits can carry tularemia: skip one that's sluggish or easily "
     "caught, and check the liver for white spots). Pinch and cut the skin across the back, pull the two halves apart "
     "toward the head and feet, cut off the head, feet and tail; open the belly carefully without cutting the gut, "
     "remove the insides, and rinse and chill it. Cook wild rabbit to 160 F."),
    (r"\bfield dress\w*\b|\b(?:gut|clean|dress)\w*\b[^?]*\b(?:a |the |my )?(?:deer|buck|doe|elk)\b(?! (?:hide|skin))",
     "Field dressing a deer: gloves on. Roll it on its back, cut around the anus to free it (tie it off), then open the "
     "belly from the pelvis to the breastbone with the blade edge up and two fingers under it so the gut isn't cut. "
     "Cut the diaphragm, reach up to cut the windpipe, and roll the insides out; prop it open to cool. Get it to 40 F "
     "or below within a few hours (ask \"how do I process a deer?\" for after). Where chronic wasting disease is "
     "found, follow your state's testing and carcass rules."),
    # elk and bear are heavier game than a deer cartridge (the review, 2026-12-02)
    (r"\b(?:caliber|calibre|cartridge|round|rifle)\b[^?]*\b(?:elk|moose|bear)\b|\b(?:elk|moose|bear)\b[^?]*\b(?:caliber|calibre|"
     r"cartridge)\b",
     "Elk, moose and bear want more than a deer cartridge: .270 Win with heavy bullets at the light end, then 7mm "
     "magnum, .30-06 and .300 magnums with bonded or monolithic bullets built to penetrate, and a shot you can place "
     "at your range. A .243 is too light. Your state sets the legal minimums and any rules for bear country (where a "
     "sidearm or bear spray is often carried too)."),
    (r"\b(?:caliber|calibre|cartridge|round|rifle)\b[^?]*\b(?:deer|hogs?)\b|\b(?:deer|hogs?)\b[^?]*\b(?:caliber|calibre|"
     r"cartridge)\b",
     "A deer cartridge: most hunters use something from .243 up: .243 Win, 6.5 Creedmoor, .270, .308, .30-06 or the "
     "old .30-30 inside 150 yards, with bullets made for deer, not varmints. What matters most is a shot you can place "
     "every time at your range. Your state sets the legal minimum (some ban rifles in some counties or seasons, or "
     "allow straight-walled cartridges only): check its hunting regulations."),
    (r"\b(?:when|what)\b[^?]*\b(?:deer|turkey|hunting|duck|elk|bear) season\b|\bseason\b[^?]*\b(?:open|start|begin)\w*\b",
     "Seasons are set each year by your state's wildlife agency (the DNR, fish and game, or wildlife commission), by "
     "zone and weapon: archery usually opens first (often September or October), then muzzleloader and firearm "
     "seasons in fall and early winter. Its hunting regulations booklet or website has the dates, bag limits and "
     "license and tag rules, and hunter education is required for most first licenses."),
    (r"\bsharpen\w*\b[^?]*\b(?:axe|hatchet|maul)\b",
     "Sharpening an axe: clamp it, then a mill bastard file pushed from the edge back into the cheek (away from the "
     "edge, on the push stroke only), keeping the factory angle and a gentle curve, both sides evenly until a burr "
     "forms; finish with a puck stone in small circles. Gloves on, and a file guard. A splitting maul wants a blunter "
     "edge than a felling axe."),
    (r"\bsharpen\w*\b[^?]*\b(?:knife|knives|blade|machete)\b",
     "Sharpening a knife on a stone: hold the blade at a steady angle (about 15 to 20 degrees, about two stacked "
     "coins under the spine), push the edge across the stone as if slicing a thin layer off it, heel to tip, until a "
     "burr forms along the whole other side; then the same on that side, then finer grits, then a few light strokes "
     "alternating sides, and strop on leather or cardboard. Soak water stones first; oil an oil stone. A steel or "
     "honing rod realigns an edge between sharpenings."),
    (r"\bstor\w*\b[^?]*\b(?:ammo|ammunition|cartridges|shells)\b",
     "Storing ammunition: cool, dry and steady (under about 80 F, low humidity), in its box inside a sealed ammo can "
     "with a desiccant pack, off the floor and away from heat and solvents. Kept that way it lasts decades. Store it "
     "locked away from children and separately from the guns where you can, and check your local storage laws."),
    (r"\b(?:trap\w*|snar\w*|catch\w*)\b[^?]*\b(?:rabbits?|squirrels?|coons?|raccoons?|game|animals?)\b|\bset (?:a |up a )?snares?\b",
     "Trapping and snares are ruled by your state: most need a trapping license, set seasons, and limit or ban snares "
     "(and require checking traps every 24 hours). For pests at the coop, a live cage trap baited for the animal "
     "is legal in most places, then relocating or dispatching it by your state's rules. In a true survival "
     "situation, a simple wire snare on a rabbit run is the classic method; for food here and now, hunting in season "
     "is simpler and legal. Your state's trapping regulations have the details."),
    # a field sweep (2026-12-11): each went to the model, or to the wrong answer
    (r"\b(?:hang|hanging|age|aging)\b[^?]*\b(?:deer|venison|buck|doe|elk)\b",
     "Hanging (aging) a deer: only while it stays between about 34 and 40 F, day and night, for 3 to 7 days, skin on "
     "so it doesn't dry out, out of the sun and away from flies and animals. Above 40 F bacteria grow: butcher it, or "
     "quarter it into a fridge or a cooler on ice (kept drained), and skip the aging; a young deer needs little. A "
     "carcass that freezes and thaws over and over suffers too. The quarters can age the same week in a fridge."),
    (r"\bsight\w* in\b[^?]*\b(?:rifle|scope|gun)\b|\bzero\w*\b[^?]*\b(?:rifle|scope)\b",
     "Sighting in a rifle: at a safe range with a solid backstop, from a steady rest (sandbags or a bench rest), eyes "
     "and ears covered. Start at 25 yards (bore-sight a new scope first): three shots at the same spot, find the "
     "group's center, and turn the turrets the clicks it needs (a click is often 1/4 inch at 100 yards, so 1 inch at "
     "25). Then refine at 100 yards with three-shot groups, letting the barrel cool between them. Many deer hunters "
     "zero 1 to 3 inches high at 100 yards for a flatter reach; the cartridge's ballistics chart says how much. Check "
     "the zero before each season with the ammunition you'll hunt with."),
    (r"\b(?:find|tell|know)\w*\b[^?]*\b(?:north|direction|which way)\b[^?]*\bwithout (?:a )?(?:compass|gps|phone)\b|\bnavigat\w* "
     r"without (?:a )?(?:compass|gps)\b",
     "Finding north without a compass: the sun rises about east and sets about west, and at midday in the northern "
     "half of the world it's in the south, so your shadow points about north. A shadow stick: push a stick upright, "
     "mark the tip of its shadow, wait 15 minutes and mark it again; a line from the first mark to the second runs "
     "about west to east. At night, the two stars at the end of the Big Dipper's cup point to Polaris, the North "
     "Star. South of the equator, the Southern Cross points toward south. Moss on trees isn't reliable. Better: a "
     "compass and a map, and someone who knows where you went and when you'll be back."),
    (r"\brender\w*\b[^?]*\b(?:deer|venison|elk) (?:fat|tallow|suet)\b|\b(?:deer|venison) tallow\b",
     "Rendering deer fat (venison tallow): trim it clean of meat and blood, cut it small or grind it, and heat it low "
     "(a slow cooker, or a heavy pot at about 225 to 250 F) with a splash of water until the fat melts out and the "
     "bits brown, a few hours; strain it through cheesecloth into clean jars and chill. Venison tallow sets hard and "
     "waxy with a strong taste: better for soap, candles, leather and pemmican than cooking, though some like it "
     "mixed with pork fat. It keeps months in the fridge and a year frozen."),
    (r"\bpluck\w*\b[^?]*\bturkeys?\b|\bturkeys?\b[^?]*\bpluck\w*\b",
     "Plucking a turkey: scald it first, dunking and swishing it in water at about 140 to 150 F (a big pot or a stock "
     "tank, with a thermometer) for 30 to 60 seconds, until a wing or tail feather pulls out easily; hotter tears the "
     "skin. Pull the feathers against the grain in small handfuls, the big wing and tail feathers one at a time "
     "(pliers help), singe off the hairs, and chill the bird fast in ice water. A wild turkey is often skinned "
     "instead, which is quicker. Ask \"how do I process a chicken?\" for the rest."),
    (r"\b(?:find|get|harvest|take)\w*\b[^?]*\bwild hone(?:y|ybees?)\b|\bbee trees?\b",
     "Finding wild honey: honeybees nest in hollow trees; watch bees drinking at water and follow their straight line "
     "home, or draw them with sugar water and anise. Taking the honey means opening a tree of tens of thousands of "
     "defending bees: a full bee suit, smoke, and never if anyone with you is allergic to stings. The tree belongs "
     "to the landowner, so ask first. Better: a local beekeepers' club can often move the colony live into a hive, "
     "and a hive of your own gives honey every year."),
    (r"\bknots?\b[^?]*\b(?:camp\w*|know|learn|need|outdoors|survival|tarp|tent)\b|\b(?:camp\w*|survival)\b[^?]*\bknots?\b",
     "Knots worth knowing for camp: the bowline (a fixed loop that won't slip and still unties after a load), the "
     "clove hitch (quick to a post or pole), two half hitches (tying off to a tree), the taut-line hitch (an "
     "adjustable loop for tent and tarp lines), the trucker's hitch (cinching a load or a ridge line tight), the "
     "square knot (joining two ends of one rope, never for a load), and the sheet bend (joining two ropes of "
     "different sizes). Practice them at home until you can tie them cold and in the dark."),
    (r"\bsignal\w*\b[^?]*\b(?:help|rescue|rescuers|plane|helicopter|search\w*)\b",
     "Signaling for help when lost: stop and stay put (a person who stays put is found sooner), and if your phone "
     "has any signal, call your emergency number or text it; a text can get through when a call can't, and some "
     "phones can send an emergency message by satellite. Then signal in threes, the distress signal: three whistle "
     "blasts (they carry far farther than shouting), three fires in a triangle, or three of anything. Flash a "
     "mirror at aircraft, make big shapes in a clearing (an X or SOS in rocks or logs), and spread something "
     "bright. Smoke by day (green branches on a fire), firelight by night. Before going out, tell someone where "
     "you'll be and when you'll be back."),
    (r"\b(?:keep|stay|sleep)\w*\b[^?]*\bwarm\b[^?]*\b(?:sleep\w*|camp\w*|tent|outside|outdoors)\b[^?]*\b(?:winter|cold|snow|freezing)\b|"
     r"\bwinter (?:camping|sleeping)\b",
     "Staying warm sleeping out in winter: what's under you matters most (the ground pulls the heat out): two pads, "
     "a foam one under an inflatable, or a deep bed of boughs or dry leaves. A bag rated colder than the night, a "
     "dry hat, and dry clothes to sleep in (wet ones lose heat fast). Eat something fatty before bed, drink warm "
     "water, a sealed bottle of hot water in the bag helps, pee before sleeping, and vent the shelter so your "
     "breath's moisture leaves. Never a stove, heater or charcoal in a closed tent: carbon monoxide kills. "
     "Shivering that won't stop, clumsiness or confusion is hypothermia: get them warm now."),
    (r"\bchar ?cloth\b",
     "Char cloth: 100% cotton (an old t-shirt or jeans, nothing synthetic) cut in squares and packed loosely in a "
     "small metal tin with a nail hole in the lid. Set it in a fire, outdoors; smoke and flame jet from the hole as "
     "it chars. When the smoke stops, take it off and let it cool before opening (air makes it burn). It should be "
     "black all through and not crumble. A spark from flint and steel or a ferro rod catches on it as a glowing "
     "ember: fold it into a tinder bundle and blow it to flame."),
    (r"\bacorns?\b",
     "Acorns are food once leached: raw they're bitter with tannins that upset the stomach and, in quantity, the "
     "kidneys. Gather sound brown ones (throw out any with holes or mold), shell them, and grind or chop them. "
     "Cold leaching: soak in cold water, changed daily, until the bitterness is gone (days to a week or two); it "
     "keeps the starch for flour. Hot leaching: boil in changes of water until it runs clear and they taste mild; "
     "faster, but the meal won't bind as flour. Dry them for meal or flour. White oak acorns carry less tannin than "
     "red oak's. Horses and cattle shouldn't eat acorns in quantity."),
    (r"\bcattails?\b",
     "Cattails: young shoots in spring (peeled, raw or cooked), the green flower spikes boiled like corn, the pollen "
     "in early summer as flour, and the roots (rhizomes) in fall and winter for starch: wash and crush them in water, "
     "let the starch settle, pour off the water and dry it into flour. Only from clean water (they soak up "
     "pollution), and be certain it's a cattail: young irises look like them before flowering and are poisonous. "
     "Last year's brown seed heads are usually still standing in a true cattail stand."),
    (r"\bsmok\w*\b[^?]*\b(?:fish|trout|salmon|catfish|carp|mackerel|bluefish)\b",
     "Smoking fish (hot smoking): brine the fillets (about 1 cup of salt to a gallon of water, sugar if you like) in "
     "the fridge for a few hours to overnight, rinse, and air-dry them until a tacky skin forms, an hour or two. "
     "Smoke over a mild hardwood (alder, apple, cherry, hickory), starting low and finishing hot enough that the "
     "thickest part reaches 145 F and holds for 30 minutes. Cool it and refrigerate: hot-smoked fish keeps about 2 "
     "weeks in the fridge and longer frozen. Cold-smoked fish is a cure of its own and riskier: follow a tested "
     "recipe for it."),
    (r"\bfish ?traps?\b|\btrap\w*\b[^?]*\bfish\b",
     "A fish trap: most states ban or tightly limit traps, weirs and nets for game fish, so check your state's "
     "fishing rules first (minnow traps for bait are usually legal). The idea: a funnel mouth into a closed basket, "
     "or a plastic bottle cut with its neck turned inward, baited and set in a current or along a bank; fish find "
     "their way in and not out. In a true survival situation, a rock or stick wall in a shallow stream channels fish "
     "into a pool where they're easy to catch."),
    (r"\bbait\b[^?]*\bcat ?fish\b|\bcat ?fish\b[^?]*\bbait\b",
     "Catfish bait: channel cats take chicken livers, nightcrawlers, cut bait (shad or bluegill where that's legal), "
     "and stink or dough baits; blue cats like fresh cut bait; flatheads want live fish (where legal). Fish on the "
     "bottom near holes, channels and cover, best in the evening and at night. Tell me what you catch and on what, "
     "and your own log will say what works on your water."),
    (r"\b(?:make|carve|improvis\w*|homemade)\b[^?]*\b(?:fish ?hooks?|fishing hooks?)\b|\bhooks?\b[^?]*\bfrom scratch\b",
     "A fishing hook from scratch: a gorge, the oldest kind: a sliver of bone, hard wood or a thorn about an inch "
     "long, pointed at both ends and tied at its middle; buried lengthwise in the bait, it turns crosswise when "
     "swallowed, so let the fish take it before pulling. Or a thorn hook (hawthorn, blackthorn), or a safety pin, "
     "needle or wire bent around a nail and filed to a point. Tie it on with fishing line, dental floss or thread "
     "pulled from clothing. Check your state's rules before using one on game fish."),
    (r"\b(?:how long|days?)\b[^?]*\b(?:survive|live|last|go)\b[^?]*\bwithout (?:water|food)\b|\bwithout (?:water|food)\b[^?]*\bhow long\b",
     "The rule of threes: a person lasts about 3 minutes without air, 3 hours exposed in harsh cold or heat, about 3 "
     "days without water (less in heat or working hard), and about 3 weeks without food. So in an emergency: shelter "
     "and warmth first, then water, then food. Ask \"how do I purify water in the woods?\" for making it safe."),
)


def woods_rule(context, words: str = "") -> Optional[str]:
    """Pure logic. The woods' or the hunt's rule of thumb his words ask about (`RULES`, the first that matches; a row
    with no answer, like identifying a mushroom, stops, leaving it to the model's caution), or None."""
    said = str(words or "")
    for pattern, answer in RULES:
        if re.search(pattern, said, re.I):
            return answer
    return None


def register_woods_rule_actions(registry) -> None:
    """Registers woods_rule (the Knowledge app's, in its project_plans domain): read only, his own words."""
    from core.assistant_actions import AssistantAction

    registry.register(AssistantAction(
        name="woods_rule", domain="project_plans",
        description="The woods and the hunt: felling a tree and its lean, a woodlot and its cords an acre, when to cut "
                    "firewood, tapping maples, foraging's rules, ramps, dandelion tea, cleaning a rabbit, field "
                    "dressing a deer, a deer cartridge, seasons, sharpening a knife, storing ammunition, trapping, "
                    "the rule of threes.",
        parameters={"type": "object", "properties": {"question": {"type": "string", "description": "his words"}},
                    "required": []},
        handler=lambda c, a: woods_rule(c, str(a.get("question") or "")) or (
            "Which one? I know felling trees, woodlots, firewood timing, tapping maples, foraging, ramps, dandelions, "
            "rabbits and deer, cartridges and seasons, knives, ammunition, trapping and survival's rule of threes."),
        prompt_arg="question", trigger_phrases=("fell a tree", "field dress", "tap a maple")))
