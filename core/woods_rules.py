"""
core.woods_rules
==================

The woods, the wild and the hunt, in code (a woods sweep, 2026-12-02: each went to the model). A sugarbush and nut sweep (2026-12-12) put `SUGARBUSH` before all: maple sap boiled down, finished,
filtered, kept and canned, never boiled indoors, other trees to tap, hickory nuts, chestnuts stored and roasted (horse
chestnuts named poisonous), nuts dried, pecans shelled and nut butter. A navigation sweep (2026-12-12) put `NAV` after it: declination, a bearing followed, a map oriented,
triangulating, UTM, latitude and longitude, north by the stars, south below the equator, a watch and a shadow stick,
a pace count and ranger beads, signals for help (fire, mirror, threes, ground-to-air, a whistle), a trip plan, night
and fog, handrailing, aiming off, GPS and offline maps, the horizon, time and daylight by the sun, a river crossed
(or not) and a storm's distance. A tree sweep
(2026-12-12) put `TREEWORK` next: the felling notch and hinge, a hung-up tree, limbing, bucking, a widowmaker, a dead
or dangerous tree, one near a house, each carrying the saw gear and escape routes (`_SAW`) or an arborist. `woods_rule` answers
by what his words ask (`RULES`, each needing its subject, safety and his state's rules said where they matter):
(a foraging sweep, 2026-12-11, first: a spore print, morels and false morels, the deadliest Amanitas, chanterelles,
chicken and hen of the woods, cleaning mushrooms, each ending with an expert in hand (`ID`); the edibility test, nettle,
purslane, ramps taken sustainably, poisonous berries, raw elderberries, poison hemlock against wild carrot, tapping a
birch, black walnuts known and cracked, pine needle tea, plantain and foraging books)
felling a tree and reading its lean, managing a woodlot and its cords an acre (the acres his firewood takes too), the
trees in a cord, when to cut firewood, tapping a maple,
wild plants to eat (the rules for foraging; never identifying a mushroom, which is an expert's in hand), ramps,
dandelion tea, cleaning a rabbit, field dressing a deer, a deer cartridge, the season, sharpening a knife, storing
ammunition, trapping and snares, and how long a person lasts without water. A field sweep (2026-12-11) added: hanging
a deer, mushrooms in general (no rule tells), dandelions, foraging by season, cattails, acorns, north without a compass,
sighting in a rifle, deer tallow, plucking a turkey, wild honey, camp knots, signaling for help, warm in a winter
camp, char cloth, smoking fish, a fish trap, catfish bait and a hook from scratch. An outdoors sweep (same day) added, first: lost in the
woods, not getting lost, a topo map, stranded in the cold, banking a stove, poison ivy, ticks, a bear bag, meeting a
bear or a mountain lion, a solar still, a cat hole and collecting rainwater. A survival sweep two (same day, ahead
of all) added a ferro rod, the rule of threes, a survival knife, a quinzhee, water in the desert and a Faraday cage. A hunting and fishing sweep (same day) added,
first: skinning a deer, curing venison, setting up a fishing rod, bass and trout, ice thickness and ice fishing,
keeping fish fresh, cleaning a duck, a trail camera, tracking a hit deer, where to aim, tree stand safety, cleaning and
storing guns, a deer hide, chronic wasting disease, ticks from a deer and aging a deer by its teeth.
A fishing sweep (2026-12-12) puts `FISH` first: crappie, bluegill, hook sizes, casting, line weight, a pond, trotlines
and jug lines, worms dug, kept and raised, minnows, walking on ice, a coyote's trap, skinning a raccoon, stretching a
fur, crawfish and gigging frogs, each regulated way saying to check the state's rules.
A knots and rigging sweep (2026-12-12) adds `KNOTS` after it: the taut-line hitch, square knot, figure eight,
sheet bend, timber hitch, Prusik, joining ropes, a hammock, a slip knot, half hitches, a rope's end, the strongest
rope and knot, nylon against polyester, paracord, working load limit, coiling, a rope to a tree, a knot that won't
slip, and the rolling, cleat and butterfly (the bowline, clove and trucker's hitch stay core/bushcraft's lesson).

Usual practice, said as such; his state's wildlife agency sets seasons, legal cartridges and traps. Read only.
"""

from __future__ import annotations

import re
from typing import Optional

from core.logger import get_logger

log = get_logger(__name__)

# (what his words ask, the answer), checked in order; each needs its subject
ID = (" Eat a wild one only when an experienced local forager or a mushroom club has identified it in hand; I'll never "
      "identify one from words or a picture.")  # every wild mushroom answer ends with this

# Fishing and trapping, checked first (a fishing sweep, 2026-12-12: 18 of 40 went to the model). Each says to check
# the state's rules where they bind (licenses, set lines, gigging, live bait, traps).
FISH = (
    # a forty-sixth mixed sweep, 2026-12-15: fishing and hunting troubles said as they are
    (r"\bfish\b[^?]*\b(?:aren'?t|are not|not|won'?t|never) (?:biting|bite|hitting|taking)\b|\bnothing'?s? biting\b|\bno bites\b",
     "Fish not biting: change one thing at a time. Go deeper or shallower (in bright midday and in cold water they sit"
     " deep near cover), fish early morning and evening, slow down your retrieve in cold water, and downsize the line,"
     " hook and bait. Try a different color or live bait. A front coming through, high sun and calm clear water all "
     "slow them; a bit of chop and cloud cover help. Move spots after 20 minutes without a bite."),
    # sweep 534: setting the hook and spooling a reel (the model's)
    (r"^(?![^?]*\b(?:wall|door|coat|towel|picture|ceiling|hammock|crochet|rug)\b)[^?]*\b(?:set\w* (?:the |a )?hook|hook set)\b",
     "Setting the hook: when you feel the weight or the bobber goes under (not at the first nibble), reel up the slack "
     "and sweep the rod up or to the side, firm and fast, not a wild jerk. Circle hooks are the exception: don't jerk "
     "at all, just reel steadily and the hook slides to the corner of the mouth. A sharp hook sets easier than a hard "
     "swing: check the point on your thumbnail, and keep the line tight once it's set."),
    (r"\b(?:spool|put (?:new )?line on|load|fill|restring|re-?line)\w*\b[^?]*\b(?:reel|spinning reel|baitcaster)\b|\b(?:new )?line on (?:a |the |my )?reel\b",
     "Spooling a reel: tie the line to the spool with an arbor knot, then fill it with tension (run the line through a "
     "book or your fingers). On a spinning reel, lay the filler spool flat on the floor with the label up, so the line "
     "comes off the way the bail lays it on and doesn't twist; crank a few turns and flip it if it starts to twist. "
     "Fill to about an eighth of an inch below the lip: less casts short, more springs off in loops."),
    (r"\b(?:fishing )?line\b[^?]*\b(?:keeps? )?(?:tangling|tangles|twisting|twists|birds? ?nest\w*|knotting)\b|\b(?:reel|spool)\b[^?]*\b(?:bird'?s? ?nest|backlash\w*)\b",
     "Fishing line that keeps tangling: on a spinning reel, it's line twist. Don't overfill the spool (stop about 1/8 "
     "inch from the lip), close the bail by hand rather than by cranking, add a small swivel above lures that spin, "
     "and let out the line behind a moving boat to untwist it. Old line coils and tangles: replace mono every season. "
     "On a baitcaster, set the spool tension and brake so the lure falls slowly, and thumb the spool as it lands."),
    (r"\b(?:fishing )?reel\b[^?]*\b(?:jammed|stuck|won'?t (?:turn|crank|reel)|grinding|locked)\b",
     "A jammed fishing reel: first check the line isn't wrapped behind the spool or around the handle shaft, and that "
     "the anti-reverse switch is set. Loosen the drag, take the spool off, and look for line, sand or a burr. Grinding"
     " means dirt or dry gears: rinse in fresh water after saltwater, then a drop of reel oil on the moving parts and "
     "a little reel grease on the gears. Still stuck: a tackle shop repairs most for less than a new reel."),
    (r"\b(?:hook|lure|line|jig|sinker)\b[^?]*\b(?:keeps? )?(?:snagging|snags|getting snagged|hanging up|getting hung up)\b",
     "Hooks that keep snagging: you're on the bottom or in cover. Use a lighter sinker or a slip bobber set a foot off"
     " the bottom, reel a little faster, and fish weedless rigs (Texas-rigged plastics, weedless hooks) in brush. When"
     " snagged, don't yank: give slack, then pull from the other side, or snap the rod tip. Break off by wrapping the "
     "line around a stick, never your hand."),
    (r"\bbow ?string\b[^?]*\b(?:fray\w*|frayed|fuzzy|worn|separating|broken strands?)\b|\b(?:string|cable)s?\b[^?]*\bbow\b[^?]*\bfray\w*\b",
     "A frayed bowstring: don't shoot it. A broken string can dry-fire the bow, which can shatter the limbs and hurt "
     "you. Wax it every few weeks to keep it from fraying, and replace strings and cables about every two to three "
     "years or when strands are broken or the serving separates. A compound bow needs a bow press to restring: an "
     "archery shop does it, and checks the timing after."),
    (r"\barrows?\b[^?]*\b(?:fly(?:ing)?|going|hitting|kicking|grouping|veering)\b[^?]*\b(?:left|right|high|low|erratic\w*|all over)\b",
     "Arrows flying off one way: rule out form first (the same anchor point, a relaxed grip, not torquing the bow, "
     "following through). If they're consistent, move the sight pin the way the arrows go (arrows left, pin left). "
     "Erratic, fishtailing arrows point to the arrow rest or the nock height, the wrong arrow spine for the draw "
     "weight, or bent arrows: spin each one to check. A paper tune at an archery shop sorts it out."),
    (r"\btrail cam\w*\b[^?]*\b(?:isn'?t|is not|not|stopped|won'?t|doesn'?t)\b[^?]*\b(?:work\w*|taking|trigger\w*|record\w*|turn\w* on)\b|\btrail cam\w*\b[^?]*\b(?:blank|no pictures|black pictures)\b",
     "A trail camera that isn't working: fresh batteries first (lithium last far longer in the cold), then a memory "
     "card formatted in the camera itself (and the size and speed it takes), and the switch set to on, not setup. No "
     "pictures of animals but blank ones: it's triggering on moving branches or sun; clear the brush in front and face"
     " it north. No night pictures: weak batteries. Strap it 3 to 4 ft high, angled slightly down at a trail."),
    (r"\bdeer\b[^?]*\b(?:aren'?t|are not|not|won'?t|stopped) (?:coming|showing up|using)\b[^?]*\b(?:feeder|plot|stand|corn|bait)\b",
     "Deer that stopped coming to a feeder or plot: pressure is the usual cause, from too many visits, scent, and "
     "noise. Stay out except to refill, at midday, with rubber boots and the wind in your face. Acorns falling or "
     "crops harvested nearby draw them away for a few weeks; the rut moves bucks. Check your state's rules on baiting "
     "before you put out feed: it's banned or limited in many places, and spreads disease."),
    (r"\bhide\b[^?]*\b(?:slip\w*|hair (?:is )?(?:coming|falling) out|losing hair|going bad|rotting|smells?)\b",
     "A hide starting to slip (hair pulling out in patches) means bacteria are breaking it down: it got warm or sat "
     "too long. Flesh it now, then salt it heavily with non-iodized salt on the flesh side, rubbed into the edges, "
     "fold it flesh to flesh, and keep it cool; fresh salt the next day. Badly slipping hair won't stop, but the skin "
     "can still make leather (bark-tanned or brain-tanned without hair). Next time skin and cool it within a few "
     "hours."),
    (r"\bdecoys?\b[^?]*\b(?:tangl\w*|knotted|a mess)\b",
     "Tangled decoy lines: unwrap one at a time from the loose end, never pulling a knot tight. To stop it: wrap each "
     "line around the decoy's keel and hook the weight over the head, use strap or Texas-rigged weights, or switch to "
     "snap-on weights and carry the lines separately. A mesh decoy bag with dividers or a slotted bag keeps them "
     "apart."),
    (r"\bwaders?\b[^?]*\b(?:leak\w*|leaky|wet inside|hole)\b",
     "Leaking waders: find it by turning them inside out and spraying rubbing alcohol on the outside: the leak shows "
     "as a dark spot inside. Or fill them with water in the tub and look. Patch breathable waders with a urethane "
     "sealant like Aquaseal on the outside, rubber or neoprene with a patch kit, and let it cure overnight. Wet inside"
     " with no leak can be sweat: wear wicking layers."),
    (r"\b(?:boat|outboard|kicker|jon boat) motor\b[^?]*\b(?:won'?t|will not|doesn'?t) start\b|\boutboard\b[^?]*\b(?:won'?t|will not) start\b",
     "A boat motor that won't start: the kill switch lanyard clipped in (the usual one), in neutral, the tank vent "
     "open, the fuel line clipped on at both ends and the primer bulb squeezed until firm, and fresh fuel (old gas and"
     " water in it are common). Choke for a cold start. Then the battery and connections on an electric start, and the"
     " spark plugs. Never run it out of the water without water to the intake."),
    (r"\btrolling motor\b[^?]*\b(?:weak|slow|dying|losing power|won'?t (?:run|work)|cutting out)\b",
     "A weak trolling motor is nearly always the battery: charge it fully (a deep-cycle marine battery, not a starting"
     " battery) and check it holds about 12.7 volts at rest. Clean and tighten the terminals and the plug, and use "
     "wire heavy enough for the run. Weeds or fishing line wrapped behind the prop slow it too: take the prop off and "
     "clear it."),
    (r"\b(?:minnows|bait ?fish|shiners)\b[^?]*\b(?:dying|died|dead|keep dying)\b|\b(?:keep|store)\w*\b[^?]*\b(?:minnows|bait ?fish|shiners)\b[^?]*\balive\b",
     "Minnows dying: they need cool water and air. Keep the bucket in the shade, add ice in a sealed bag (never "
     "chlorinated ice or tap water straight in), and run a battery aerator. Don't crowd them; change some water every "
     "few hours with lake water. Pull out dead ones right away."),
    (r"\b(?:catch\w*|fish\w*) (?:for )?crappie\b|\bcrappie\b[^?]*\b(?:bait|catch|lures?)\b",
     "Crappie: they school around brush piles, fallen trees, docks and bridge pilings, shallow (2 to 8 ft) in spring "
     "when they spawn as the water nears 60 F, deeper in summer and winter. Small minnows under a bobber or a 1/16 to "
     "1/32 oz jig, light line (4 to 6 lb), a slow retrieve. Their mouths tear easily (\"papermouth\"): set the hook "
     "gently. Where you find one, stay: there are more."),
    (r"\b(?:catch\w*|fish\w*) (?:for )?(?:bluegill|bream|sunfish|panfish)\b|\b(?:bluegill|bream|sunfish)\b[^?]*\b(?:bait|catch)\b",
     "Bluegill (bream): the easiest fish to catch. A small hook (size 8 to 10), a piece of worm or a cricket, a small "
     "bobber 2 to 4 ft above it, near weeds, docks and shady banks. In late spring they spawn on round beds in "
     "shallow water and bite at nearly anything. A light rod and 4 to 6 lb line. Good eating, and usually liberal "
     "limits; check your state's."),
    (r"\bwhat size hooks?\b|\bhook sizes?\b|\b(?:which|what) hooks?\b[^?]*\b(?:use|for)\b",
     "Hook sizes run backward below 1 (a size 10 is smaller than a 2) and forward above it (1/0, 2/0, 3/0 get bigger). "
     "Rough guide: panfish (bluegill, perch) size 8 to 10; crappie and trout 4 to 8; bass 1 to 3/0 (bigger for "
     "plastic worms); catfish 2/0 to 6/0 (a circle hook for big ones). Match the hook to the bait and the fish's "
     "mouth; a smaller hook catches more fish, a bigger one fewer small ones."),
    (r"\bcast\w*\b[^?]*\b(?:spinning|spin cast|spincast|bait ?cast\w*)\b|\bhow (?:do|can|should) (?:i|we|you) cast\b",
     "Casting a spinning reel: with 8 to 12 inches of line hanging from the rod tip, hold the line against the rod "
     "with your index finger, open the bail, bring the rod back to about one o'clock, then flick it forward and let "
     "go of the line with your finger as it passes eleven o'clock. Close the bail by turning the handle. Aim with "
     "the rod tip. Practice in the yard with a plug, and look behind you for people and branches first."),
    (r"\b(?:pound|lb) (?:test )?line\b|\bwhat (?:pound|lb|weight) test\b|\b(?:what|which) (?:fishing )?line\b[^?]*\b(?:use|for|should)\b",
     "Line by the fish: 4 to 6 lb test for panfish and trout, 8 to 12 lb for bass and walleye in open water (15 to "
     "20 lb or braid in heavy weeds and wood), 15 to 30 lb for catfish, more for big flatheads. Monofilament is the "
     "easy start; fluorocarbon is near invisible underwater; braid is strong and thin with no stretch. Lighter line "
     "casts farther and gets more bites, at the cost of losing big fish. Respool once a season."),
    (r"\bhow (?:do|can|should) (?:i|we|you) fish (?:a |my |the |our )?(?:farm )?ponds?\b|\bpond fishing\b",
     "Fishing a pond: fish the edges first, where the shallows drop off, and anything that's cover: weed lines, "
     "fallen trees, docks, the dam's deeper water, and where a stream comes in. Early morning and evening are best; "
     "on hot days go deeper. Bluegill on worms and a bobber, bass on a plastic worm or a spinnerbait, catfish on the "
     "bottom with chicken liver at dusk. Walk the bank quietly. On someone's pond, ask first; a public one has the "
     "state's rules."),
    (r"\btrot ?lines?\b",
     "A trotline: a heavy main line strung across the water between two anchors (or a bank and a weight), with short "
     "drop lines (stagings) and hooks every 3 to 6 ft, baited for catfish (cut bait, liver, live fish), set near the "
     "bottom and run at least daily. Most states limit the hooks per line, require your name or ID tag on it, a set "
     "distance from dams, and checking it every 24 hours; some waters ban it. Check your state's rules first."),
    (r"\bjug (?:lines?|fishing)\b|\bjugging\b",
     "Jug fishing: sealed plastic jugs or pool noodles, each with a line 2 to 8 ft down to a baited circle hook (cut "
     "bait for catfish), set out to drift on a lake's flats or anchored. When one bobs, dances or moves off, a fish "
     "is on. Most states limit the number of jugs, require your name on each, and make you stay with them and pull "
     "them at day's end. Check your state's rules first, and wear a life jacket in the boat."),
    (r"\b(?:dig|find|catch|gather|get)\w*\b[^?]*\b(?:worms|nightcrawlers?|crawlers)\b(?![^?]*\b(?:alive|raise|farm|bed)\b)",
     "Getting worms: dig where the soil is moist and rich, under logs, boards, leaf piles and compost, a shovel's "
     "depth. Nightcrawlers come up on warm, wet nights after rain: go out with a dim or red light, step softly, and "
     "grab them fast at the hole end, pulling gently. Or water a patch of lawn well at dusk. Keep them cool and damp."),
    (r"\b(?:keep|store)\w*\b[^?]*\b(?:worms|nightcrawlers?|crawlers|bait)\b[^?]*\balive\b|\b(?:bait )?(?:worms|nightcrawlers?|crawlers)\b[^?]*\b(?:dying|died|dead)\b",
     "Keeping bait worms alive: in a foam box or container with damp (not wet) bedding (peat, shredded newspaper, or "
     "the soil they came in), cool, about 40 to 55 F: a fridge in a closed container, labeled (nightcrawlers), or a "
     "cool basement for red worms. Out of the sun on the water, in a cooler. Take out dead ones daily. They keep "
     "weeks this way."),
    (r"\b(?:rais\w*|farm\w*|breed\w*|grow\w*)\b[^?]*\b(?:nightcrawlers?|worms|crawlers|red wigglers?)\b",
     "Raising worms for bait: red wigglers are the easy ones, in a bin of shredded cardboard, leaves and kitchen "
     "scraps (no meat or citrus), kept damp and at 55 to 75 F: they breed fast and make compost too. Nightcrawlers "
     "breed slowly and want cooler soil (50 to 60 F) and deep bedding: a deep box in a cool basement with peat and "
     "leaves, fed a little cornmeal or leaves. Either way, a few holes for air and no flooding."),
    (r"\b(?:catch\w*|trap\w*|get)\b[^?]*\bminnows?\b|\bminnow traps?\b",
     "Catching minnows: a minnow trap (a wire or plastic funnel trap) baited with bread or crackers, set in shallow, "
     "slow water and checked in a few hours; or a small seine net pulled by two people along a creek's shallows; "
     "or a tiny hook with bread. Many states limit which species you may keep as bait, how many, and moving live bait "
     "between waters (to stop disease and invasive fish): check your state's rules. Keep them cool with air."),
    (r"\b(?:is|are)\b[^?]*\b(?:safe|ok|okay)\b[^?]*\b(?:walk|go|stand|skate)\w*\b[^?]*\bice\b|\bwalk\w* on (?:the )?ice\b",
     "Walking on ice: only on new, clear, hard ice 4 inches thick or more, checked with a spud bar or an auger every "
     "few steps (white or cloudy ice is about half as strong). Stay off near inlets, outlets, springs, docks and "
     "moving water, and off any ice that's slushy, cracked or dark. Never alone: carry ice picks round your neck, a "
     "rope and a phone. Ask \"how thick does ice need to be?\" for the full rule and what to do if you go through."),
    (r"\bcoyotes?\b[^?]*\btraps?\b|\btraps?\b[^?]*\bcoyotes?\b",
     "Trapping coyotes is regulated by your state (a trapping license, a season, and rules on trap type, size and "
     "checking every 24 hours; some states ban foothold traps or snares). Most trappers use a padded or offset-jaw "
     "foothold trap, about a #1.75 to #3, set at a dirt hole with lure, bedded firmly and staked or cabled. It's a "
     "skill to learn from a mentor or a state trapper education course. For a coyote after the stock: guard animals, "
     "electric fencing and a night pen come first."),
    (r"\bskin\w*\b[^?]*\b(?:raccoons?|coons?|muskrats?|beavers?|foxe?s?|furbearers?|possums?|opossums?)\b",
     "Skinning a raccoon (or a fox or muskrat) for the fur: gloves on (raccoons can carry rabies and roundworm). Cut "
     "around the hind feet and down the back of each hind leg to the vent, peel the hide down over the tail (split "
     "it and pull the bone), then pull it off inside out like a sock over the body, cutting carefully at the front "
     "legs, ears, eyes and nose. Then flesh it (scrape off all fat and meat) and stretch it on a board. Raccoon meat "
     "is eaten in places: cook it well done, to 165 F."),
    (r"\bstretch\w*\b[^?]*\b(?:fur|pelt|hide|skin)s?\b|\b(?:fur|pelt) (?:stretchers?|boards?)\b",
     "Stretching a fur: flesh it first (all fat and meat off, the fat wiped dry), then pull it fur side in over a "
     "stretcher board or wire stretcher sized for the animal, centered and snug but not overstretched, tacked or "
     "clipped. Dry it in a cool, shady, airy place (not by heat) for a few days until firm, turn it fur side out once "
     "half dry if your fur buyer wants (foxes, coyotes), then off the board. Fur buyers want them cased this way."),
    (r"\b(?:catch\w*|trap\w*|get)\b[^?]*\b(?:crawfish|crayfish|crawdads?)\b|\b(?:crawfish|crayfish|crawdad) traps?\b",
     "Catching crawfish: under rocks in a shallow creek, a small net held downstream while you lift the rock (they "
     "shoot backward), or a crawfish trap baited with fish heads or chicken, set overnight in slow water. Hold one "
     "behind the claws. Some states limit crawfish, and moving live ones between waters spreads invasive kinds: check "
     "your state's rules. Purge them in clean water a few hours, and boil them 3 to 5 minutes."),
    (r"\bgig\w*\b[^?]*\bfrogs?\b|\bfrog gigging\b|\bcatch\w*\b[^?]*\bbull ?frogs?\b",
     "Gigging bullfrogs: on a warm, dark summer night, by boat or wading a pond's edge, a bright light freezes the frog "
     "and its eyes shine; ease the gig (a pronged spear on a long pole) to within a few inches and strike quickly. "
     "Most states need a fishing or hunting license and set a season and a daily limit: check yours. Wear a life "
     "jacket in a boat. The hind legs are the meat: skinned, rolled in flour and fried, cooked through."),
)

# Knots and rope, checked after FISH (a knots and rigging sweep, 2026-12-12: 32 of 40 went to the model). The bowline,
# clove hitch and trucker's hitch are core/bushcraft's lesson; these are the rest. A knot is never for climbing or
# lifting a person: that's a course and rated gear.
KNOTS = (
    (r"\btaut[- ]?line hitch\b",
     "A taut-line hitch makes an adjustable loop for guy lines: run the end around the stake, then make two turns "
     "around the standing line inside the loop (toward the stake), then one more turn outside them, and pull snug. "
     "Slide the knot up to tighten the line, down to loosen; it holds under tension."),
    (r"\bsquare knot\b|\breef knot\b",
     "A square (reef) knot: right over left and under, then left over right and under (\"right over left, left over "
     "right\"); both ends come out on the same side. It's for tying a bundle or a bandage, not two ropes under load: "
     "it slips or capsizes. For joining ropes, a sheet bend or a double fisherman's."),
    (r"\bfigure[- ]?(?:of[- ])?(?:eight|8)\b",
     "A figure-eight knot: a loop in the rope, the end passed around the standing part and back down through the loop, "
     "making an 8: a stopper at a rope's end that won't jam. A figure-eight loop (on a bight, or the follow-through "
     "around an anchor) is a strong fixed loop. Dress it neat with a few inches of tail."),
    (r"\bsheet bend\b",
     "A sheet bend joins two ropes, even of different sizes: make a bight (a U) in the thicker rope, pass the thinner "
     "one's end up through it, around behind both legs of the bight, and tuck it under itself (not through the "
     "bight). Both short ends on the same side. Doubled (two turns) for slick or very different ropes."),
    (r"\btimber hitch\b",
     "A timber hitch grips a log or pole to drag or lift it: pass the rope around the log, around its own standing "
     "part, then twist the end around itself 3 to 5 times, and pull tight. It holds while pulled and falls loose "
     "when slack. A half hitch a little up the log toward the pull keeps it straight for dragging."),
    (r"\bprusik\b",
     "A Prusik knot is a friction hitch that slides on a rope when loose and grips when loaded: a loop of thinner cord "
     "wrapped around the main rope 3 times through itself. It's used for adjustable tarp ridgelines and holding loads "
     "on a rope. For climbing or holding a person, learn it in person with rated cord: never from words alone."),
    (r"\b(?:tie|join|connect)\w*\b[^?]*\btwo ropes\b|\b(?:join|connect)\w*\b[^?]*\bropes? together\b",
     "Joining two ropes: a sheet bend for different sizes or quick work; a double fisherman's (each end tied around "
     "the other rope in a double overhand) for a permanent join that won't slip; a figure-eight bend (a figure eight "
     "in one end, followed back through by the other) for strong, easy-to-check work. Not a square knot under load."),
    (r"\bknots?\b[^?]*\bhammocks?\b|\bhammocks?\b[^?]*\bknots?\b",
     "Hanging a hammock: wide tree straps (1 inch or more) around the trees to protect the bark, at about 6 ft up and "
     "15 ft apart, with the hammock hanging at about a 30 degree angle. On rope, a bowline or a timber hitch around "
     "the tree and a slipped buntline or marlin hitch to the hammock, or a carabiner. Test it low, close to the ground."),
    (r"\bslip ?knot\b",
     "A slip knot: a loop in the rope, a bight of the standing part pulled through it, and the knot snugged: it slides "
     "to close and pulls out when you tug the end. Handy to start a lashing or hold a bundle, never for a load or "
     "around any person's or animal's neck."),
    (r"\bhalf hitch(?:es)?\b",
     "A half hitch: pass the end around a post or the standing part and through its own loop. One alone slips; two "
     "half hitches in the same direction make a quick, secure finish (round turn and two half hitches is the classic "
     "way to tie a rope to a post or ring)."),
    (r"\bwhip\w*\b[^?]*\b(?:rope|end)\b|\b(?:keep|stop)\w*\b[^?]*\brope\b[^?]*\bfray\w*\b|\brope\b[^?]*\bfray\w*\b",
     "Keeping a rope from fraying: nylon and polyester ends melt with a lighter or a hot knife (careful: molten "
     "plastic burns) into a hard cap. Natural rope gets whipped: lay a loop of strong thread along the end, wrap it "
     "tightly over the loop toward the end for about the rope's width, pass the end through the loop, and pull it under "
     "the wraps; trim. Tape is the quick fix."),
    (r"\b(?:what|which)\b[^?]*\b(?:rope|cordage)\b[^?]*\bstrong\w*\b|\bstrongest rope\b",
     "Rope strength by fiber: Dyneema and Spectra (UHMWPE) are strongest for their size; nylon is strong and stretchy "
     "(shock loads, towing); polyester is nearly as strong with little stretch and resists sun (tie-downs, "
     "ridgelines); polypropylene is weak but floats; manila and sisal are weakest and rot. Use the working load "
     "limit, not the breaking strength (ask \"what is working load limit?\"), and knots cut strength 30 to 50%."),
    (r"\bnylon\b[^?]*\bpolyester\b|\bpolyester\b[^?]*\bnylon\b",
     "Nylon or polyester rope: nylon stretches (15 to 25%), so it absorbs shocks (towing, anchoring, a dropped load) "
     "but bounces and loses strength wet. Polyester barely stretches, keeps its strength wet and resists sun: better "
     "for tie-downs, tarps, ridgelines and pulleys. Both melt-seal at the ends."),
    (r"\bparacord\b",
     "Paracord (550 cord): a nylon kernmantle cord rated about 550 lb breaking (a working load far less), with 7 inner "
     "strands you can pull out for thread, fishing line or snares. Good for tarps, guy lines, bear bags, gear and "
     "repairs; it stretches, so not for tensioned ridgelines or loads, and never for climbing. Buy real 550 (type "
     "III); cheap \"paracord\" is weaker."),
    (r"\bworking load limit\b|\bwll\b|\bbreaking strength\b",
     "The working load limit (WLL) is the most a strap, chain, rope or shackle should ever carry in use, usually a "
     "quarter to a fifth (or less) of its breaking strength, by its tag. Never load past it, and for a load "
     "tie-down, the straps' working load limits together should add to at least half the load's weight (US DOT). "
     "Knots, sharp edges, angles and wear cut it further."),
    (r"\bcoil\w*\b[^?]*\brope\b",
     "Coiling a rope: hold the end in one hand, and with the other make even loops across your palm (a butterfly or "
     "over-under coil keeps it from kinking), leaving a long tail; wrap the tail around the coils a few times, push "
     "a bight through the top and over, and pull tight. Hang it dry, out of the sun."),
    (r"\b(?:tie|attach|secure)\w*\b[^?]*\brope\b[^?]*\b(?:to|around) (?:a |the )?trees?\b",
     "Tying a rope to a tree: a round turn and two half hitches (quick and holds well), a bowline around the trunk for "
     "a fixed loop, or a timber hitch for a pull. Pad the bark with a strap or a cloth (a tree strap is best) so the "
     "rope doesn't girdle it, and keep it low for a load."),
    (r"\bknot\b[^?]*\b(?:won'?t|doesn'?t|never|not) slip\b|\bnon[- ]?slip(?:ping)? knot\b",
     "A loop that won't slip: a bowline (back it up with a stopper), a figure-eight loop (the most secure and easy to "
     "check), or a double overhand (it jams). To a post: a round turn and two half hitches. A stopper knot on the "
     "end (figure eight) keeps any knot from pulling out."),
    (r"\bstrongest knot\b|\b(?:what|which) knot\b[^?]*\bstrong\w*\b",
     "The strongest common knots keep the most of a rope's strength: a figure-eight loop or bend (about 75 to 80%), "
     "the bowline (about 60 to 70%), the double fisherman's (about 65 to 70%). Any knot weakens a rope; a splice "
     "keeps about 90%. Choose for the job and for one you can tie right every time."),
    (r"\brolling hitch\b",
     "A rolling hitch grips a pole or another rope when pulled along it: two turns around the pole crossing over the "
     "standing part toward the pull, then a half hitch on the other side. It's for taking the load off a jammed line "
     "or pulling along a spar; a Prusik is its loop version."),
    (r"\bcleat hitch\b",
     "A cleat hitch ties a boat's line to a cleat: one full turn around the cleat's base, then a figure eight over "
     "the horns once or twice, then an underhand loop dropped over the last horn so the line lies parallel, pulled "
     "tight. It releases fast. Don't pile on extra wraps."),
    (r"\bbutterfly (?:knot|loop)\b|\balpine butterfly\b",
     "An alpine butterfly makes a fixed loop in the middle of a rope that takes a pull in any direction: wrap the rope "
     "around your hand three times, take the middle wrap over the others to the fingertips, then under all the others "
     "back to your palm, and pull it out as the loop. For a ridgeline's mid-points or isolating a damaged section."),
)

# Felling and bucking, checked first (a tree sweep, 2026-12-12: 31 of 40 tree questions went to the model). Felling
# kills more homesteaders than any other job: each answer carries the gear and escape routes (`_SAW`), and anything
# near a house, a line, or hung up says when to stop and call an arborist.
_SAW = ("Chaps, a helmet with a face screen and ear muffs, boots and gloves, never alone, and two escape routes about "
        "45 degrees back from the line of fall.")
# maple sap boiled, finished, filtered and kept, and nuts gathered, dried and cracked (a sugarbush and nut sweep,
# 2026-12-12: each went to the model), and a maple's size to tap and cloudy syrup (a side-project sweep, 2026-12-13); checked first, before tapping's and acorns' older rows (a birch keeps the
# foraging sweep's row)
FALL_WOODS = (  # a fall sweep (2026-12-13): getting the firewood in; kindling (a mixed sweep, 2026-12-14); wood too
    # wet to burn (a seventh)
    (r"^(?![^?]*\b(?:keep|cover|store|stack|kindling|from getting)\b)[^?]*?\b(?:fire ?wood|wood|logs?)\b[^?]*"
     r"\b(?:too wet|(?:is|are|still) (?:wet|green)|unseasoned|hiss\w*|sizzl\w*|won'?t burn|doesn'?t burn)\b",
     "Wood too wet to burn well: it hisses, smokes, gives little heat and coats the chimney in creosote. Check it: a "
     "moisture meter on a freshly split face reads under 20% when it's ready; seasoned wood is lighter, cracked at "
     "the ends and rings when two pieces knock. For now: split it small, stand it near (not against) the stove a "
     "day ahead, and mix it into a hot fire of dry wood rather than burning it alone, never smouldering with the air "
     "shut down. For next year: split, stack off the ground in the sun and wind, top covered, sides open, 6 to 12 "
     "months (oak about two years)."),
    (r"\b(?:split\w*|make|making|cut\w*)\b[^?]*\bkindling\b|\bkindling\b[^?]*\b(?:split\w*|best way|make)\b",
     "Splitting kindling: straight-grained, dry softwood (pine, cedar, spruce) or a knot-free piece of hardwood, cut "
     "about a foot long. Stand it on a block and split it with a hatchet, tapping the hatchet in and then striking the "
     "two down together, or use a kindling splitter (a fixed blade in a ring you strike with a mallet), which keeps "
     "your hands off the edge. Split it down to thumb thickness and finer, and keep a box of it dry by the stove. "
     "Never hold the stick with your hand under the blade."),
    (r"\bwhen\b[^?]*\b(?:get|bring|have|stack)\w*\b[^?]*\bfirewood\b[^?]*\b(?:in|ready|stacked|under cover)\b",
     "Getting firewood in: cut and split it by spring so it dries 6 to 12 months (oak more like two years); dry wood "
     "has cracked ends, is lighter, and sounds hollow knocked together, and a moisture meter reads under 20%. Have the "
     "winter's wood stacked under cover before the fall rains, off the ground on pallets with the sides open to the "
     "wind, at least 20 to 30 ft from the house against fire and bugs. Bring in a few days' worth at a time to a "
     "rack near the stove, never against it."),
)

SUGARBUSH = (
    # sweep 428: when the run ends (the model's)
    (r"\bwhen\b[^?]*\b(?:pull|take out|remove)\b[^?]*\b(?:taps|spouts?|spiles?)\b|\b(?:pull|remove)\w*\b[^?]*\b(?:maple )?(?:spouts?|spiles?)\b|"
     r"\b(?:sugaring|sap|tapping) season\b[^?]*\b(?:over|done|end\w*)\b",  # never a stripped thread tap
     "Pulling the taps: when the trees bud out. Sap turns cloudy, yellowish and \"buddy\" (it makes off-flavored, dark "
     "syrup), and the run slows as nights stop freezing, usually 4 to 6 weeks after it started. Pull each spout "
     "straight out (a spout puller or a claw hammer), don't plug the hole, and the tree seals it over within a season "
     "or two. Clean tubing, buckets and spouts in hot water and dry them before storing."),
    # a seventy-eighth mixed day (2026-12-15): sugaring and foraging, said as they are
    # sweep 401: maple sugaring (each went to the model or got another answer)
    (r"\bhow many taps\b[^?]*\b(?:a |one |each |per |the |my )?(?:maple )?trees?\b|\btaps? per (?:maple )?tree\b",
     "Taps on a maple go by its width at chest height: under 10 in across, none yet; 10 to 17 in, one tap; 18 to "
     "24 in, two; 25 in and up, three at most. Tell me a tree's width (\"a 20 inch tree\") and I'll say. Put each "
     "season's hole a hand's width to the side and above or below last year's, away from old scars."),
    (r"\b(?:drill\w*|tap) holes?\b[^?]*\b(?:deep|depth|size|big|wide)\b|\bhow deep\b[^?]*\btap\w*\b|\bwhat size (?:bit|drill)\b[^?]*\btap",
     "Drilling a tap hole: a 5/16 in bit for the small health spouts most use now (7/16 in for the old big ones), "
     "about 1.5 in deep into the white wood (2 in at most), angled slightly upward so the sap runs out. Go 2 to 4 "
     "ft up, on the side with a big root or limb below, and stop if the shavings come out brown: that's dead wood. "
     "Tap the spout in gently with a hammer until it's snug; driving it hard splits the bark."),
    (r"\b(?:drink\w*|safe to drink)\b[^?]*\b(?:maple |birch )?sap\b|\bsap\b[^?]*\b(?:drink\w*|safe to drink)\b",
     "Drinking maple sap: yes, fresh sap is a lightly sweet water, and many sugarers drink it straight from the "
     "bucket. Drink it the day it's collected and kept cold, from clean spouts and buckets; it sours like milk "
     "within a few days when it's warm. If it's cloudy, smells sour or feels slimy, don't drink it. Heating it to a "
     "simmer first makes it safe to keep in the fridge a few more days."),
    (r"\bwhen\b[^?]*\b(?:maple )?syrup\b[^?]*\b(?:done|ready|finished)\b|\bhow (?:do|can) (?:i|you) (?:know|tell)\b[^?]*\b(?:maple )?syrup\b[^?]*\b(?:done|ready)\b",
     "Maple syrup is done at 7 F above the temperature water boils where you are (about 219 F at sea level; boil "
     "water that day to find it, since it moves with the weather). Other signs: it sheets off a spoon in a curtain "
     "instead of dripping, and a hydrometer reads 66 to 67 Brix hot. Pull it right at the mark: thinner spoils, "
     "thicker crystallizes in the jar. Filter it hot and jar it hot, at 180 to 185 F."),
    (r"\bsap\b[^?]*\b(?:stopped|quit|isn'?t|is not|not|won'?t|slowed|slowing) (?:running|flowing|dripping|coming)\b|\bsap\b[^?]*\b(?:stopped|quit|slowed down)\s*[?.!]*\s*$",
     "Sap runs on a freeze and thaw swing, days around 40 F after nights in the 20s, so it stops when nights "
     "stay above freezing or days stay below it. A cold snap only pauses it: it runs again when it thaws. A "
     "long warm spell, with buds swelling on the maples, ends the season, and sap from budding trees makes off-"
     "tasting syrup, so that's the time to pull the taps. If it slows in good sugaring weather, the tap holes "
     "may be drying out or clogged with bacteria: keep spouts, buckets and lines clean, and boil sap within a "
     "few days."),
    (r"^(?![^?]*\b(?:simple|bees?|sugar water|elderberry|corn|pancake|cough)\b)[^?]*?\b(?:maple )?syrup\b[^?]*\b(?:crystalli[sz]\w*|crystals|sugared|turned to sugar)\b",
     "Crystals in a jar of maple syrup mean it was boiled a little too thick. It's still good: set the jar in "
     "hot water to melt them back in, or pour the syrup off and use the crystals as maple sugar candy. Next "
     "batch, finish at 7 F above the temperature water boils at that day (about 219 F at sea level), or check "
     "it with a hydrometer, and bottle it hot. Gritty grains on the bottom are sugar sand instead, which "
     "filtering hot takes out."),
    (r"^(?![^?]*\b(?:simple|bees?|sugar water|elderberry|corn|pancake|cough)\b)[^?]*?\b(?:maple )?syrup\b[^?]*\b(?:too thin|runny|watery)\b",
     "Thin maple syrup wasn't boiled quite long enough: it should finish at 7 F above the temperature water "
     "boils at that day (about 219 F at sea level; check water each day, since the weather moves it), or at the"
     " mark on a syrup hydrometer. Thin syrup can ferment or mold in the jar. Pour it back in a pot and boil it"
     " on, watching closely at the end, since it foams up and scorches fast; then filter it hot and bottle it "
     "at 180 to 185 F."),
    (r"\bsap (?:buckets?|bags?)\b[^?]*\b(?:froze|frozen)\b|\bsap\b[^?]*\b(?:froze|frozen)\b",
     "Frozen sap in the bucket is fine. Many sugarmakers throw the ice away: the first ice to form is mostly "
     "water, so the sap left behind is sweeter and boils down faster. Knock the ice out or let it thaw, collect"
     " what's liquid, and keep going; cold sap keeps better than warm. A spout frozen shut opens again when the"
     " day warms. Once it thaws, boil it within a few days."),
    (r"\b(?:evaporator|syrup|sap|flue|finishing) pans?\b[^?]*\b(?:scorch\w*|burn\w*|burnt)\b|\b(?:scorch\w*|burn\w*|burnt)\b[^?]*\b(?:evaporator|syrup|sap|flue|finishing) pans?\b",
     "A scorched evaporator pan: pull the fire first, and never pour cold sap into an empty red-hot pan, which "
     "can warp or crack it. Let it cool, then soak the burnt sugar with hot water for several hours or "
     "overnight, scrape gently with a wooden or plastic scraper, and finish with a vinegar soak or a cleaner "
     "made for maple pans; steel wool scratches stainless steel and leaves spots that scorch again. Syrup that "
     "tastes burnt should be thrown out. Next time keep the sap at least an inch to an inch and a half deep, "
     "feed sap in steadily, and never leave the pan while it boils."),
    (r"\bbuddy (?:sap|syrup)\b|\b(?:maple )?(?:sap|syrup)\b[^?]*\b(?:tastes? off|tastes? bitter|off[- ]flavor\w*|tastes? like (?:popcorn|cardboard))\b",
     "Buddy syrup: once the maples start to bud, late in the season, the sap makes syrup with a bitter, off "
     "taste (people call it buttered popcorn or cardboard), and it only gets worse, so that's the end of the "
     "season: pull the taps. Buddy syrup is safe to eat but not good to sell or give. A warm spell that swells "
     "the buds brings it on, and sap turning cloudy or yellowish is the warning."),
    (r"\b(?:how big|how old|what size|how (?:wide|thick|large))\b[^?]*\b(?:maple|tree)\b[^?]*\btap\w*\b",
     "A maple is big enough to tap at about 10 in across at chest height (about 31 in around the trunk), often 30 to "
     "40 years old: 10 to 17 in takes one tap, 18 to 24 in two, 25 in and up three. Skip a smaller tree, and skip one "
     "that's sick, damaged or stressed by drought. Measure about 4 1/2 ft up."),
    (r"\b(?:boil|cook|evaporat)\w*\b[^?]*\bindoors?\b|\bindoors?\b[^?]*\bboil\w*\b[^?]*\bsap\b|\bboil\w* sap (?:in|on) (?:the |my )?(?:kitchen|stove)\b",
     "Boiling sap indoors: not the main boil. A gallon of syrup drives about 39 gallons of water into the air as steam, "
     "enough to peel paint and wallpaper and grow mold. Boil outdoors or in an open shed (a sugar shack), and bring "
     "only the last few gallons, nearly syrup, into the kitchen to finish on the stove, with the hood running. A wood "
     "fire outside is never left alone, and a propane burner never goes in a closed space (carbon monoxide)."),
    (r"\bboil\w* (?:down )?(?:the |my )?(?:maple )?sap\b|\bsap\b[^?]*\bboil\w* (?:it )?down\b|\bevaporat\w*\b[^?]*\bsap\b",
     "Boiling down sap: outdoors, in the widest, shallowest pan you have (a steam table pan or a flat pan on blocks over "
     "a wood fire), sap about 1 to 2 in deep. Keep adding warm sap as it boils down so the pan never runs shallow "
     "(a dry pan scorches the syrup and warps the pan). When it's turned golden and thicker, draw it off and finish it "
     "in a smaller pot where you can watch it closely: it's done at 7 F above water's boiling point (ask \"how do I "
     "know when maple syrup is done?\"). Never leave a boiling pan; it foams and burns in minutes near the end."),
    (r"\b(?:maple )?syrup\b[^?]*\b(?:done|ready|finished)\b|\bwhen (?:is|to stop boiling) (?:maple )?syrup\b|\bsyrup\b[^?]*\bhydrometer\b",
     "Maple syrup is done at 7 F above the temperature water boils at where you are that day (about 219 F at sea level; "
     "boil plain water first to find your number, since it moves with the weather and height). Other signs: it "
     "\"aprons\" (sheets off a spoon instead of dripping), and a syrup hydrometer floats to the red line, 66 to 67 "
     "Brix. Under-boiled syrup ferments in the jar; over-boiled crystallizes."),
    (r"\bfilter\w*\b[^?]*\b(?:maple )?syrup\b|\bsugar sand\b|\bniter\b|\bsyrup\b[^?]*\b(?:cloudy|gritty|sandy|murky|hazy)\b",
     "Filtering maple syrup: filter it hot, about 180 F, through a thick wool or synthetic (Orlon) syrup filter, with a "
     "paper or felt pre-filter inside it to catch the most. The cloudy grit it removes is sugar sand (niter), minerals "
     "from the sap: harmless but gritty. A coffee filter clogs at once. Wash the filter in hot water only, never soap. "
     "Or let it settle a day in a tall jar and pour the clear syrup off the top."),
    (r"\b(?:store|keep|stor(?:e|ing))\b[^?]*\b(?:maple )?sap\b|\bsap\b[^?]*\b(?:spoil\w*|go bad|keep|last|cloudy)\b",
     "Keeping maple sap: it spoils like milk. Keep it cold, under about 38 F (in snow, shade, or clean food-grade "
     "buckets with lids), and boil it within 2 to 3 days, sooner on a warm day. Sap gone cloudy, yellowish or slimy "
     "makes dark, off-tasting syrup; dump it. Wash the buckets and spouts between runs."),
    (r"\btap\w*\b[^?]*\b(?:other trees?|trees? (?:besides|other than) maples?|box ?elder|walnuts?|sycamores?)\b",
     "Other trees to tap: any maple (sugar is sweetest; red, black, silver and Norway maples work, at more sap to the "
     "gallon), box elder (a maple), black walnut and butternut, sycamore, and birch, which runs after the maples, in "
     "early spring, and takes about 100 gallons of sap to a gallon of syrup (most drink birch sap fresh instead). "
     "The same 5/16 in spout and the same rule: no tap in a tree under about 10 in across."),
    (r"\b(?:can|jar|bottle|store)\w*\b[^?]*\bmaple syrup\b|\bmaple syrup\b[^?]*\b(?:last|keep|stor\w*|mold\w*)\b",
     "Canning maple syrup: heat the filtered syrup to 180 to 185 F, pour it into hot, clean jars or bottles to just "
     "below the top, cap, and lay or turn them on their side a few minutes so the hot syrup sterilizes the lid. Sealed, "
     "it keeps for years in a cool, dark place; opened, in the fridge for months. A little mold on top of a jar: skim "
     "it, reheat the syrup to a boil, refilter and rejar (many producers do), or toss it if unsure."),
    (r"\bhickory nuts?\b|\bhickor\w*\b[^?]*\bnuts?\b",
     "Hickory nuts: gather them off the ground in fall, once the husks split (shagbark and shellbark are the best "
     "eating; bitternut and pignut are bitter). Drop them in water: floaters are empty or wormy, so toss them. Dry the "
     "rest in the shell 2 weeks somewhere airy. Crack each on its end on a hard surface with a hammer (or a vise), and "
     "pick the meat with a nutpick; it's slow, so most boil cracked pieces and skim the meat (or make hickory milk)."),
    (r"\bchestnuts?\b[^?]*\b(?:store|keep|last|stor\w*)\b|\b(?:store|keep)\b[^?]*\bchestnuts?\b",
     "Storing chestnuts: they're fresh, not dry like other nuts, and mold fast at room temperature. Keep them in the "
     "fridge in a perforated bag, near freezing, for 1 to 3 months; a few days there turns their starch sweet. For "
     "longer, cook and peel them, then freeze. Only true chestnuts (a pointed tip with a little tassel, in a very spiny "
     "burr): horse chestnuts and buckeyes look alike and are poisonous."),
    (r"\broast\w* chestnuts?\b|\bchestnuts?\b[^?]*\broast\w*\b",
     "Roasting chestnuts: cut an X through the shell on the flat side of each (unscored, they burst), then roast at "
     "425 F for 15 to 20 minutes, or shake in a pan over a fire or burner, until the shells peel back. Wrap them in a "
     "towel 5 minutes to steam, then peel while warm (the thin inner skin comes off with the shell). Only true "
     "chestnuts: horse chestnuts and buckeyes are poisonous."),
    (r"\bdry(?:ing)? (?:my |the )?(?:nuts|walnuts|pecans|hickory nuts|hazelnuts)\b|\b(?:nuts|walnuts|pecans|hazelnuts)\b[^?]*\bdry\w*\b",
     "Drying nuts: in the shell, hulls off, in a single layer on screens or in mesh bags, somewhere airy, shaded and "
     "dry (a garage rafters, a shed), safe from squirrels and mice, for 2 to 4 weeks. They're dry when a kernel snaps "
     "cleanly instead of bending. A dehydrator works below about 100 F (hotter turns the oils rancid). Then store "
     "them cool in the shell, or shelled in the freezer."),
    (r"\b(?:shell|crack)\w*\b[^?]*\bpecans?\b|\bpecans?\b[^?]*\b(?:shell|crack)\w*\b",
     "Shelling pecans fast: soak them in hot water 10 to 15 minutes (or boil a few minutes) so the meat doesn't "
     "shatter, then crack each on its ends with a lever-style nutcracker (end to end, not on the side). The shell "
     "splits along its seams and the halves come out whole. Pick out the bitter woody membrane. A crank cracker "
     "speeds up a big pile."),
    (r"\b(?:make|making)\b[^?]*\b(?:nut|peanut|almond|walnut|pecan|hazelnut|hickory) butter\b",
     "Nut butter: roast the shelled nuts first (350 F for 8 to 12 minutes, until fragrant), then run them warm in a "
     "food processor for 10 to 15 minutes, scraping the sides, through crumbs, a ball, and finally smooth. A pinch of "
     "salt; honey or oil if you like. Keep homemade nut butter in the fridge (no stabilizers, so the oil goes rancid "
     "in weeks at room temperature)."),
)

# finding your way and being found (a navigation sweep, 2026-12-12: 33 of 40 went to the model); checked after
# `SUGARBUSH`, before older rows (topo maps, finding north without a compass and being lost keep theirs)
NAV = (
    (r"\bwhat(?:'s| is| does)\b[^?]*\b(?:magnetic )?declination\b",
     "Magnetic declination is the angle between true north (the map's north, toward the pole) and magnetic north (where "
     "a compass needle points). It depends on where you are, from 0 to 20 degrees or more across North America, east "
     "or west, and drifts a little each year; the map's margin or a declination website gives yours. Ignore it and "
     "every degree puts you about 90 ft off per mile. Set it on an adjustable compass once and forget it."),
    (r"\bfollow\w*\b[^?]*\bbearing\b|\bwalk\w*\b[^?]*\bbearing\b",
     "Following a bearing: set the bearing on the dial, hold the compass flat in front of you, and turn your whole "
     "body until the red needle sits in the orienting arrow (\"red in the shed\"). Look along the travel arrow, pick a "
     "landmark on that line (a tree, a rock), walk to it without looking at the compass, then repeat. Go around "
     "obstacles by stepping off at right angles, counting paces, and stepping back the same count."),
    (r"\borient\w*\b[^?]*\bmap\b|\bmap\b[^?]*\borient\w*\b",
     "Orienting a map: lay it flat, set the compass on it with its edge along a north-south grid line (corrected for "
     "declination), and turn the map and compass together until the needle sits in the orienting arrow. Now the map "
     "lines up with the land. Without a compass, turn the map until two landmarks you can see line up with them on "
     "the map."),
    (r"\btriangulat\w*\b|\bresection\b|\bfind\w*\b[^?]*\b(?:my|your|our) (?:position|location)\b[^?]*\b(?:map|compass)\b",
     "Finding your position (triangulating): pick two or three landmarks you can see and find on the map, as far "
     "apart in direction as you can (ideally 60 to 120 degrees). Take a bearing to each, convert it for declination, "
     "and add or subtract 180 to get the back bearing. Draw that line on the map from each landmark: where they cross "
     "is you; three lines make a small triangle, and you're inside it."),
    (r"\butm\b|\bmgrs\b|\bgrid (?:coordinates?|reference)\b",
     "Reading UTM coordinates: the map is divided into 1 km squares. Read right first, then up (\"along the hall, then "
     "up the stairs\"): the easting (the number of the vertical line left of you, plus how far across the square) then "
     "the northing (the line below you, plus how far up). A roamer on the compass measures within the square. Set "
     "your GPS to the same datum as the map (often NAD83 or WGS84)."),
    (r"\b(?:read|understand|use)\w*\b[^?]*\blatitude and longitude\b|\b(?:lat|latitude)\b[^?]*\b(?:long|longitude)\b[^?]*\b(?:read|mean|work)\b",
     "Latitude and longitude: latitude is how far north or south of the equator (0 to 90 degrees, N or S), longitude "
     "how far east or west of Greenwich, England (0 to 180, E or W). Written as degrees, minutes and seconds "
     "(45° 30' 15\" N) or decimal degrees (45.504 N; in the Americas longitude is negative, -122.6). One minute of "
     "latitude is about a nautical mile (1.15 miles). Say latitude first."),
    (r"\b(?:north|direction)\b[^?]*\b(?:stars?|polaris|north star|night sky)\b|\b(?:stars?|polaris)\b[^?]*\bnorth\b",
     "Finding north by the stars: find the Big Dipper, follow the two stars at the end of its cup (the pointers) about "
     "five times their distance, and you reach Polaris, the North Star, the brightest in that part of the sky and "
     "within a degree of true north. If the Dipper's low, Cassiopeia (a W) is across from it, with Polaris between. "
     "Face Polaris: that's north."),
    (r"\b(?:south|north)\b[^?]*\bsouthern hemisphere\b|\bsouthern cross\b",
     "Finding south in the southern hemisphere: find the Southern Cross (four bright stars in a kite), run a line "
     "along its long axis about four and a half times its length, then drop straight down to the horizon: that's "
     "about south. The two bright Pointer stars beside it help find the right cross. By day, the midday sun is in the "
     "north there, so your shadow points about south."),
    (r"\bwatch\b[^?]*\bcompass\b|\b(?:find|tell)\w*\b[^?]*\b(?:north|south|direction)\b[^?]*\bwatch\b",
     "A watch as a compass (an analog one, or draw one): in the northern hemisphere, point the hour hand at the sun; "
     "halfway between the hour hand and 12 is south (use 1 o'clock in daylight saving time). In the southern "
     "hemisphere, point 12 at the sun, and halfway between 12 and the hour hand is north. It's rough, worst near "
     "midday and in the tropics."),
    (r"\bshadow[- ]stick\b|\bshadow tip\b",
     "The shadow-stick method: push a straight stick upright in level, open ground and mark the tip of its shadow with "
     "a stone. Wait 15 to 30 minutes and mark the new tip. A line from the first stone to the second runs about west "
     "to east; stand with the first on your left and you face about north (anywhere in the world). Longer waits and "
     "a taller stick are more exact."),
    (r"^(?![^?]*\b(?:ranger|beads?)\b)[^?]*?(?:\bpace count\w*\b|\bcount\w*\b[^?]*\bpaces\b|\bestimat\w*\b[^?]*\bdistance\b[^?]*\b(?:walk\w*|hik\w*|foot)\b|\bhow far\b[^?]*\bwalked\b)",
     "A pace count measures distance on foot: count each time your left foot (or one foot) lands. Walk a measured 100 "
     "m (or 100 yd) and count: most people take 60 to 70 such paces. Count it again on a slope and in brush, where it "
     "rises, and with a pack. Keep track with ranger beads or knots. Without counting: about 2 to 3 miles an hour on "
     "a flat trail, 1 an hour or less in thick brush or climbing (add an hour for each 2,000 ft up)."),
    (r"\branger beads?\b|\bpace (?:counter|beads?)\b",
     "Ranger beads (a pace counter): a cord with two groups of beads that slide but hold: 9 below and 4 or 5 above, "
     "with a knot between. Pull down one lower bead each 100 m (your pace count); after the ninth, the next 100 m pulls "
     "down an upper bead and resets the lower ones: each upper bead is a kilometer. Paracord and pony beads make one."),
    (r"\bsignal fire\b",
     "A signal fire: build it in an open spot visible from the air or a ridge, ready but unlit, with dry tinder under "
     "it and green boughs or leaves nearby to make white smoke by day (rubber or oil makes black smoke against snow). At "
     "night a bright flame shows. Three fires in a triangle, about 100 ft apart, is the distress signal. Clear the "
     "ground around it so it can't spread, and keep it where you can watch it."),
    (r"\bsignal (?:mirror|with a mirror)\b|\bmirror\b[^?]*\bsignal\w*\b",
     "A signal mirror: hold it under one eye, stretch your other arm out with two fingers in a V toward the plane or "
     "searcher, and tilt the mirror until the spot of sunlight falls on your fingers, then flick it across the target. "
     "Its flash shows for miles. Sweep the horizon even when you can't see anyone. A phone screen, a CD or a polished "
     "can bottom works too."),
    (r"^(?![^?]*\b(?:ground[- ]to[- ]air|plane|aircraft|helicopter|mirror|whistle|fire)\b)[^?]*?(?:\bsignal\w*\b[^?]*\b(?:for help|rescue|searchers?)\b|\bhow (?:do|can) (?:i|we) get found\b)",
     "Signalling for help: threes mean distress anywhere: three whistle blasts, three shots, three fires, three of "
     "anything. Make yourself big and bright in the open: bright clothing or a tarp spread out, a signal mirror by "
     "day, a light or fire by night, and a big X or SOS on the ground. Stay in one place once you've signalled, and "
     "text your emergency number if there's any signal."),
    (r"\b(?:international|universal) distress signal\b|\bdistress signal\b",
     "The international distress signal is anything in threes: three whistle blasts, three flashes of light, three "
     "fires in a triangle, three shots. SOS (... --- ...) by light, whistle or written on the ground, and \"Mayday\" "
     "said three times on a radio mean the same. A rescuer answers with two."),
    (r"\bground[- ]to[- ]air\b|\bsignal\w*\b[^?]*\b(?:plane|aircraft|helicopter)\b",
     "Ground-to-air signals: make them big (letters at least 10 ft long, 3 ft wide) and in contrast: logs or rocks on "
     "snow, branches on sand, a trench in snow. V means \"need help,\" X \"need medical help,\" an arrow the direction "
     "you went, and SOS works anywhere. In open ground, away from trees. A plane rocking its wings has seen you."),
    (r"\bwhistle\b[^?]*\b(?:help|distress|signal|rescue|lost)\b",
     "A whistle for help: three long, loud blasts, then rest and listen, and repeat. It carries much farther than a "
     "voice and lasts when your voice is gone. Every person, child or adult, should carry one on a lanyard in the "
     "woods, and know to blow it and stay put if lost."),
    (r"\btrip plan\b|\b(?:tell|leave)\b[^?]*\b(?:someone|anyone)\b[^?]*\b(?:where|plan|route)\b",
     "A trip plan: leave it with someone who'll act: where you're going (trailhead, route and any side trips), who's "
     "with you, your vehicle and plate, what you're carrying (tent color, food, a satellite messenger), when you'll be "
     "back, and the time to call for help if you're not (\"if I'm not back by 8 pm, call the sheriff\"). Stick to the "
     "route, and tell them when you're back."),
    (r"\bnavigat\w*\b[^?]*\b(?:at night|in the dark)\b|\b(?:at night|in the dark)\b[^?]*\bnavigat\w*\b",
     "Navigating at night: better not to; you're safer staying put until dawn unless you're on a clear trail. If you "
     "must: a headlamp and spare batteries, a compass bearing walked to near landmarks, handrails like trails, "
     "streams and fences, Polaris for north, slower pace and shorter legs, and a pace count. Falls in the dark are the "
     "danger."),
    (r"\bnavigat\w*\b[^?]*\b(?:fog|whiteout|cloud|mist)\b|\b(?:fog|whiteout)\b[^?]*\bnavigat\w*\b",
     "Navigating in fog or a whiteout: trust the compass, not your sense of direction (people walk in circles). Walk a "
     "bearing in short legs, sending a partner ahead to the edge of sight as the landmark, and keep a pace count. Use "
     "handrails (a stream, a fence, a ridge) and aim off. On a ridge or near cliffs, stop and wait for it to lift."),
    (r"\bhandrail\w*\b",
     "Handrailing is following a long feature you can't miss, a stream, a trail, a fence, a ridge or a power line, "
     "toward where you're going, instead of walking a bearing through the woods. It's easier and harder to get "
     "lost. Pair it with a catching feature (a road or river you can't cross without noticing) that tells you you've "
     "gone too far."),
    (r"\baiming off\b|\baim(?:ing)? off\b",
     "Aiming off: when heading for a point on a long line (a bridge on a river, a car on a road), aim deliberately a "
     "few degrees to one side. When you hit the line, you know which way to turn. Aim straight at it and you won't "
     "know if you missed left or right."),
    (r"\bgps\b[^?]*\bwithout (?:cell|service|signal|internet|data)\b|\b(?:phone|gps)\b[^?]*\b(?:no|without) (?:cell )?(?:service|signal)\b",
     "GPS without cell service: your phone's GPS works with no signal, since it hears satellites, not towers, but "
     "the map won't load unless you downloaded it first (ask \"how do I download offline maps?\"). Airplane mode with "
     "location on saves the battery. A handheld GPS needs no service. Carry a spare battery pack, and a paper map and "
     "compass for when the battery dies."),
    (r"\b(?:download|save|get)\w*\b[^?]*\boffline maps?\b|\boffline maps?\b",
     "Offline maps: before you go, while on Wi-Fi, download the area: in Google Maps, search the place, tap your "
     "profile, then Offline maps and Select your own map; in a hiking app (Gaia, CalTopo, onX, AllTrails and the like) "
     "download the map layer for your route, topo included. Check it works in airplane mode before you leave. Bring a "
     "paper map too."),
    (r"\bhow far\b[^?]*\b(?:horizon|see)\b",
     "How far you can see to the horizon: about 1.2 × the square root of your eye height in feet gives miles. Standing "
     "on flat ground or the sea (about 6 ft) it's about 3 miles; from 100 ft up, about 12; from 1,000 ft, about 39. "
     "Something tall beyond the horizon shows farther, by adding its own distance."),
    (r"\b(?:tell|know)\w*\b[^?]*\btime\b[^?]*\bsun\b|\bsun ?dial\b",
     "Telling time by the sun: the sun is highest (due south in the northern hemisphere) at about solar noon, close to "
     "12 or 1 pm in daylight saving time. A shadow stick works as a sundial: at noon it's shortest. Rough is fine: a "
     "sun a quarter of the way up from the east horizon is mid-morning, and see \"how many hours of daylight are left "
     "by hand?\" for the end of the day."),
    (r"\b(?:daylight|sunlight|light)\b[^?]*\b(?:left|until (?:sunset|dark))\b[^?]*\b(?:hand|fingers?)\b|\b(?:hand|fingers?)\b[^?]*\b(?:sunset|daylight)\b",
     "Daylight left by hand: stretch your arm out, fingers together and flat, and stack them between the bottom of the "
     "sun and the horizon. Each finger is about 15 minutes, each hand about an hour. Rough, and less in the far north "
     "where the sun sets at a slant. Leave time to make camp: start when two hands are left."),
    (r"\bcross\w*\b[^?]*\b(?:river|creek|stream)s?\b",
     "Crossing a river: not if it's above your knees and fast, cloudy, rising or has floating debris; wait, find a "
     "wider, shallower spot (rippled water), or turn back. Moving water knee-deep knocks people down. To cross: unbuckle "
     "the pack's hip belt and chest strap, keep shoes on, face upstream with a pole or stick as a third leg, shuffle "
     "sideways moving one point at a time. In a group, link arms. Never cross above a fall or a strainer (logs). Never "
     "drive into flooded water."),
    (r"\bhow far\b[^?]*\b(?:storm|lightning|thunder)\b|\b(?:storm|lightning)\b[^?]*\bhow far\b",
     "How far away a storm is: count the seconds from the lightning flash to the thunder: every 5 seconds is about a "
     "mile (3 seconds a kilometer). Under 30 seconds (6 miles), you're within reach: get indoors or in a hard-topped "
     "vehicle, and wait 30 minutes after the last thunder. Caught outside: off peaks and ridges, away from lone trees "
     "and water, crouch low on your feet, and spread a group apart."),
)

TREEWORK = (
    (r"\bnotch\w*\b[^?]*\b(?:fell\w*|tree)\b|\b(?:face cut|open face|humboldt)\b",
     "The felling notch (face cut) faces where the tree will fall, about a fifth to a quarter of the way into the "
     "trunk: a top cut sloping down, then a level bottom cut meeting it exactly (a 70 degree open face, or the "
     "classic 45). Then the back cut, level, from the other side, an inch or two above the notch's point, stopping to "
     "leave a hinge about a tenth of the trunk's width. Wedges in the back cut before it closes. " + _SAW),
    (r"\bhinge\b",
     "The hinge is the strip of uncut wood between the notch and the back cut, about a tenth of the trunk's width "
     "thick and the full width across: it steers the tree and holds it to the stump as it falls. Never cut through "
     "it: a tree with no hinge can fall any way, or jump back off the stump. An uneven hinge (thicker on one side) "
     "pulls the fall toward the thick side."),
    (r"\bhung up\b|\bhang[- ]?up\b|\b(?:lodged|stuck)\b[^?]*\btree\b|\btree\b[^?]*\b(?:lodged|stuck|hung)\b",
     "A hung-up tree is one of the most dangerous things in the woods: never work under it, never fell another tree "
     "onto it, and never climb it. Pull it down from a distance with a come-along, winch or tractor and a long cable "
     "(stay out of the cable's line and twice the tree's height away), or roll it off with a cant hook or a "
     "felling lever at the butt. If you can't, mark it off and call an arborist or logger. " + _SAW),
    (r"\blimb\w*\b[^?]*\b(?:a |the )?(?:tree|log|trunk)\b|\b(?:de-?limb\w*)\b",
     "Limbing a downed tree: stand on the uphill side, the trunk between you and the saw, and work from the butt "
     "toward the top. Cut branches flush with the trunk; watch limbs holding the tree up or bent under load (they "
     "spring), and cut those last, in small pieces from the tension side. Keep the saw out of the kickback zone "
     "(the bar's upper tip). " + _SAW),
    (r"\bbuck\w*\b[^?]*\b(?:a |the )?(?:log|tree)s?\b",
     "Bucking a log: cut it into lengths from the uphill side. Read the tension: where the log is supported at both "
     "ends, the top is in compression, so cut a third down from the top, then finish from below; where it hangs "
     "over the end, cut from below first, then from the top. A wedge keeps the kerf open. Stop before the chain "
     "hits the dirt. " + _SAW),
    (r"\bwidow ?makers?\b",
     "A widowmaker is a dead or broken branch (or a whole top) hanging loose in a tree, ready to fall on whoever's "
     "under it, often shaken loose by the felling itself. Look up before you start and from every side; if one is "
     "over your work area, don't fell that tree yourself: call an arborist, or bring it down from a distance."),
    (r"\b(?:tell|know)\b[^?]*\btree\b[^?]*\b(?:dead|dying)\b|\b(?:is|if)\b[^?]*\btree\b[^?]*\bdead\b",
     "Telling a dead tree: no leaves in summer (or no buds in winter, the twigs dry and snapping), bark falling off, "
     "a scratch through the bark showing brown or grey instead of green, fungus on the trunk, and woodpecker "
     "holes. Dead wood is brittle and falls unpredictably: dead trees are dangerous to fell, a job for a pro "
     "near anything that matters."),
    (r"\b(?:tell|know)\b[^?]*\btree\b[^?]*\b(?:dangerous|hazard\w*|safe|fall)\b|\bhazard(?:ous)? tree\b",
     "Signs a tree is dangerous: a lean that's new or getting worse, cracks or soil heaving around the roots, a "
     "hollow or rotten trunk, mushrooms at the base, big dead limbs, a split crotch (two trunks with a crack "
     "between), or bark peeling off. If it can reach a house, a road or a power line, have a certified arborist look "
     "at it."),
    (r"\b(?:take|cut|bring)\w* down\b[^?]*\btree\b[^?]*\b(?:near|close to|next to|by)\b|\btree\b[^?]*\b(?:near|too close to|touching|growing into) (?:my |the )?(?:house|home|power ?lines?)\b",
     "A tree near a house or power lines isn't a job for felling it whole: hire an insured, certified arborist, who "
     "takes it down in pieces with ropes. Never work within 10 ft of a power line (the utility clears those for "
     "free). If you're experienced and it clearly has room to fall away, a pulling rope and a tractor set the "
     "direction; still, one wrong lean costs a roof."),
)

RULES = (
    # foraging and wild mushrooms (a foraging sweep, 2026-12-11: each went to the model), first; never a mushroom
    # identified from words: each mushroom answer ends with the expert in hand
    # a seventy-eighth mixed day (2026-12-15): sugaring and foraging, said as they are
    (r"\bmorels?\b[^?]*\b(?:aren'?t|are not|not|isn'?t|haven'?t|won'?t|no)\b[^?]*\b(?:up|coming|showing|out|found)\b|\b(?:can'?t|cannot|couldn'?t) find (?:any )?morels\b|\bmorels?\b[^?]*\b(?:are |is )(?:up|out|coming up)\b",
     "Morels come up in spring when the soil reaches about 50 F, often when lilacs bloom and oak leaves are the"
     " size of a squirrel's ear, after warm rain; a cold or dry spring holds them back, so keep looking for "
     "another week or two. Look near dead or dying elms, old apple orchards, ash and tulip poplar. Cut every "
     "one in half: a true morel is hollow from the tip down through the stem, while false morels, which can be "
     "deadly, are stuffed with cottony fiber or have caps hanging free like a skirt. Cook morels well; raw ones"
     " make people sick." + ID),
    (r"\b(?:wild )?(?:blackberr\w*|dewberr\w*|black ?caps|black raspberr\w*|wineberr\w*)\b[^?]*\b(?:are |is )(?:ripe|ready|in season|coming in)\b",
     "Blackberries are ripe when they're dull black (shiny ones are still sour) and come off with a gentle "
     "pull. Pick into a shallow container so they don't crush, in the cool of the morning. For wild ones, wear "
     "long sleeves and pants for the thorns, watch for poison ivy growing with them, check for ticks afterward,"
     " and pick away from roads and sprayed fields. Leave moldy berries behind. Refrigerate them unwashed and "
     "use within 2 or 3 days, or freeze them spread on a tray."),
    (r"\belderberr\w*\b[^?]*\b(?:are |is )(?:ripe|ready|in season|coming in|turning (?:purple|black|dark))\b",
     "Elderberries are ripe when the clusters are deep purple-black and droop, in late summer. Cut whole "
     "clusters, strip the berries off the stems (freezing the clusters first makes it easy) and throw out green"
     " berries, stems and leaves. Cook them before eating, because raw elderberries upset stomachs: syrup, jam "
     "or pie. Make sure it's black or American elder: red elderberries aren't safe, and water hemlock, which is"
     " deadly, can grow nearby with similar white flower clusters."),
    (r"\b(?:black )?walnuts?\b[^?]*\bstain\w*\b[^?]*\b(?:hands?|fingers?|skin)\b|\b(?:hands?|fingers?|skin)\b[^?]*\bstain\w*\b[^?]*\bwalnuts?\b",
     "Black walnut stain on the hands is in the skin and won't wash off completely; it wears off in one to two "
     "weeks, and it's harmless. Lemon juice rubbed in with salt or sugar, or a paste of baking soda, lightens "
     "it some, and a pumice stone or nail brush helps. Wear rubber gloves next time: cotton ones soak through."),
    (r"\bwild grapes?\b[^?]*\b(?:sour|tart|bitter|ripe|ready|pick\w*|safe|edible|eat)\b|\bmoonseed\b",
     "Wild grapes are often sour: pick them after a frost or two, when they're sweeter, and use them for jelly,"
     " juice or wine with sugar rather than eating them out of hand. The juice can irritate skin, so wear "
     "gloves for a big batch, and let strained juice sit overnight in the fridge so the gritty crystals settle "
     "out. Make sure they're grapes: Canada moonseed, a poisonous lookalike, has one flat crescent-shaped seed "
     "in each berry, smooth-edged leaves and no tendrils, while wild grapes have 2 to 4 teardrop seeds, toothed"
     " leaves and forked tendrils."),
    (r"\bfiddleheads?\b",
     "Fiddleheads: the ones to eat are the ostrich fern's, tightly coiled, about an inch across, with smooth "
     "green stems that have a deep U-shaped groove inside like celery, and thin brown papery scales that rub "
     "off. Pick no more than half from each crown, while they're still coiled and only a couple of inches tall."
     " Cook them well: boil 15 minutes or steam 10 to 12, and throw the water away; raw or undercooked "
     "fiddleheads have made people sick. Bracken and other ferns aren't the same and aren't safe."),
    (r"\brose ?hips?\b",
     "Rose hips are ready after the first frost, when they're bright red or orange and give a little when "
     "squeezed. Pick them from roses that weren't sprayed. Cut them open and scrape out the seeds and fine "
     "hairs, which irritate the mouth and gut, or simmer whole hips and strain the liquid twice through a cloth"
     " for tea, syrup or jelly. They're rich in vitamin C, which long boiling loses, so dry them or cook them "
     "gently."),
    (r"\b(?:stinging )?nettles?\b[^?]*\bstung\b|\bstung\b[^?]*\bnettles?\b|\bnettle (?:sting|rash)\b",
     "A nettle sting: don't rub or scratch, which pushes the tiny hairs in deeper. Press sticky tape on the "
     "spot and pull it off to lift the hairs out, then wash with soap and cool water. A cool cloth, a baking "
     "soda paste or an anti-itch cream eases it, and it fades within a day. Trouble breathing, a swelling face "
     "or lips, or a rash spreading far is an allergic reaction: get help now."),
    (r"^(?![^?]*\b(?:jackets?|coats?|vests?|sleeves?|skirts?|dress(?:es)?|pillows?)\b)[^?]*?\bpuff ?balls?\b",
     "Puffballs: a few are good eating, but only one that's pure white and solid all the way through when cut "
     "in half from top to bottom, like a marshmallow. Any yellow, brown, purple or black inside means it's past"
     " eating or an earthball, which is poisonous. Any outline of a cap, gills or a stem inside means it's a "
     "young Amanita still in its egg, which can be deadly, and that's why every one gets cut in half. Cook them"
     " well." + ID),
    (r"^(?![^?]*\bpoison sumac\b)[^?]*?(?:\bsumac\b[^?]*\b(?:berr\w*|red|ripe|lemonade|tea|drink|spice|edible|safe)\b|\bsumac(?:-ade| lemonade)\b)",
     "Red sumac berries in upright, fuzzy, cone-shaped clusters (staghorn and smooth sumac) are safe and make a"
     " lemony drink: steep the clusters in cold water an hour or so (hot water makes it bitter), strain through"
     " a cloth to catch the hairs, and sweeten. Pick in late summer before rain washes the flavor out; a sour "
     "taste means they're good. Dried and ground, it's the spice. Poison sumac is a different plant, with "
     "loose, hanging clusters of white or gray berries, growing in swamps and wet ground: don't touch it. "
     "Anyone allergic to cashews or mangoes should skip sumac."),
    (r"\bspore prints?\b",
     "A spore print: cut the stem off, set the cap gills-down on paper half white and half black (or on glass), cover "
     "it with a bowl and leave it 6 to 24 hours; the spores drop in the gills' pattern. Its color (white, cream, pink, "
     "brown, purple-brown, black) is one clue among many for an identifier, never proof that a mushroom is safe: the "
     "deadly death cap prints white, like many edibles." + ID),
    (r"^(?![^?]*\b(?:this|these|that|identif\w*|tell|false)\b)[^?]*\bmorels?\b[^?]*\b(?:safe|edible|eat)\b|"
     r"^(?![^?]*\b(?:this|these|that|identif\w*|false)\b)[^?]*\b(?:find|hunt\w*|where|when)\b[^?]*\bmorels?\b",
     "True morels are a prized spring mushroom, found from about when the lilacs bloom and the soil reaches 50 F, "
     "around dead and dying elms, old apple orchards, ash and tulip poplar, and the year after a forest fire. They must "
     "be cooked well (raw or undercooked ones make people sick), and some people react even to cooked ones, so try a "
     "little first and never with alcohol. False morels look much like them and can kill." + ID),
    (r"\bfalse morels?\b|\bgyromitra\b",
     "False morels (Gyromitra) look like morels but hold gyromitrin, which the body turns into a poison like rocket "
     "fuel: it damages the liver and nerves and has killed people, and even the cooking fumes can make someone sick. "
     "Boiling doesn't make them safe. Any morel-like mushroom is a reason to have an expert look at it in person." + ID),
    (r"\b(?:death caps?|destroying angels?|amanita\w*)\b|\b(?:most|deadliest|really) (?:poisonous|deadly|toxic) "
     r"mushrooms?\b|\bmushrooms? (?:that )?(?:can |could )?kill\b",
     "The deadliest mushrooms are the Amanitas: the death cap and the destroying angels cause most mushroom deaths. "
     "They often look plain and pleasant and taste fine; the poison (amatoxin) gives no sign for 6 to 24 hours, then "
     "vomiting and diarrhea, then seeming better, while it destroys the liver over days. Cooking, drying and freezing "
     "don't help. If anyone ate a wild mushroom nobody identified, call Poison Control or your emergency number now, "
     "even if they feel fine." + ID),
    (r"\bchanterelles?\b|\bjack[- ]?o[- ]?lanterns?\b[^?]*\bmushrooms?\b|\bjack[- ]?o[- ]?lantern\b[^?]*\bchanterelle",
     "Chanterelles are a prized summer and fall mushroom, but they have poisonous lookalikes, the jack-o'-lantern "
     "above all (it makes people very sick for a day or two), and the differences are learned with the mushroom in "
     "hand, beside someone who knows it, not from a list." + ID),
    (r"\b(?:chicken|hen) of the woods\b|\bmaitake\b|\blaetiporus\b",
     "Chicken of the woods (bright orange and yellow shelves on wood) and hen of the woods (maitake, a gray-brown "
     "rosette at the base of oaks) are among the better-known edible wild mushrooms, but not without care: chicken of "
     "the woods on yew, eucalyptus or conifers can make people sick, some people react to it even when cooked, both "
     "must be cooked well, and both have lookalikes. Try a small amount first." + ID),
    (r"\bclean\w*\b[^?]*\b(?:wild |foraged )?mushrooms?\b",
     "Cleaning mushrooms: brush off dirt with a soft brush or damp cloth and trim the stem's dirty end; a quick rinse "
     "just before cooking is fine, never a soak (they go soggy). Cut morels in half lengthwise to check for bugs and "
     "dirt, and soak them briefly in salt water if needed. Cook wild mushrooms well." + ID),
    (r"\buniversal edibility test\b|\bedibility test\b",
     "The universal edibility test (touching, then holding a plant on the lip and tongue, then eating a little and "
     "waiting hours) is a last resort from old military manuals, and a poor one: poison hemlock, water hemlock and "
     "others can kill from a small taste, some poisons take a day to show, and it never works for mushrooms. Far "
     "safer to learn ten common edible plants for certain before you need them."),
    (r"\bstinging nettles?\b|\bnettles?\b[^?]*\b(?:eat|cook|tea|harvest|pick)\b|\b(?:eat|cook|harvest|pick)\w*\b[^?]*\bnettles?\b",
     "Stinging nettle: pick the top 4 to 6 leaves of young plants in spring, before they flower, with gloves on. "
     "Cooking, steaming, blanching or drying takes away the sting in a minute; then use them like spinach (soup, "
     "pesto, pasta) or dry them for tea. They're rich in iron and calcium. Older plants, after flowering, get gritty."),
    (r"\bpurslane\b",
     "Purslane is a low, sprawling succulent weed with thick reddish stems and fat, paddle-shaped leaves, common in "
     "gardens and sidewalk cracks in summer. It's edible raw or cooked, lemony and crunchy, and high in omega-3s. Its "
     "lookalike, spurge, has thin stems that bleed white milky sap when broken: purslane's sap is clear. Pick it "
     "away from roads and sprayed ground."),
    (r"\b(?:harvest\w*|pick\w*|dig\w*)\b[^?]*\b(?:wild garlic|ramps?|wild leeks?|wild onions?)\b[^?]*\bsustainabl\w*\b|"
     r"\bsustainabl\w*\b[^?]*\b(?:wild garlic|ramps?|wild leeks?)\b",
     "Harvesting ramps or wild garlic sustainably: take one leaf per plant and leave the bulb (the leaf has the "
     "flavor), or dig no more than about 1 in 10 bulbs from a patch, and not the same patch every year; they spread "
     "slowly, taking years from seed. Some parks and states limit or ban it. Make sure of what you have: lily of the "
     "valley, a deadly lookalike, has no onion smell when crushed."),
    (r"\b(?:what|which)\b[^?]*\b(?:wild )?berr(?:y|ies)\b[^?]*\b(?:poison\w*|toxic|bad|deadly)\b|\bpoison\w* berr(?:y|ies)\b",
     "Poisonous berries are common, and no color rule is safe (most white and yellow berries are toxic, about half of "
     "red ones, but there are deadly blue and black ones too). Ones to know: pokeweed, nightshades, yew, holly, "
     "mistletoe, Virginia creeper, Canada moonseed (looks like wild grapes), baneberry and buckthorn. Eat only "
     "berries you've identified for certain, like blackberries and raspberries. If a child ate an unknown berry, "
     "call Poison Control now."),
    (r"\belderberr(?:y|ies)\b[^?]*\b(?:raw|uncooked|safe|poison\w*|toxic)\b|\b(?:raw|uncooked)\b[^?]*\belderberr",
     "Raw elderberries: no. Ripe black or blue elderberries are fine cooked, but raw (and any green ones, the stems, "
     "leaves and seeds) hold compounds that cause nausea, vomiting and diarrhea. Strip the berries off the stems, "
     "cook them (syrup, jam, pie), and never eat red elderberries. Make sure it's elder: water hemlock, which is "
     "deadly, can grow nearby with similar flower clusters."),
    (r"\b(?:what|how)\b[^?]*\b(?:poison|water) hemlock\b[^?]*\b(?:look|identify|tell|spot)\b|\b(?:wild carrot|queen "
     r"anne'?s lace)\b[^?]*\bhemlock\b|\bhemlock\b[^?]*\b(?:wild carrot|queen anne'?s lace)\b|\bwhat(?:'s| is) (?:poison|"
     r"water) hemlock\b",
     "Poison hemlock and water hemlock are among the deadliest plants in North America: a small bite can kill, and "
     "touching them can harm. Warning signs, to keep away from: poison hemlock grows tall (4 to 10 ft), with smooth, "
     "hollow, hairless stems blotched purple and a musty smell; water hemlock grows in wet ground with roots full of "
     "yellow oily liquid. Wild carrot (Queen Anne's lace) has hairy stems and smells of carrot, but every "
     "carrot-family plant with white umbrella flowers is one to leave alone unless an expert identified it in hand. "
     "If anyone ate one, call Poison Control or your emergency number now."),
    (r"\btap\w*\b[^?]*\bbirch\b|\bbirch (?:sap|syrup|water)\b",
     "Tapping a birch: yes, a few weeks after maple season, when the buds swell. Same spile and bucket, a tree 8 in or "
     "more across. Birch sap is thinner and less sweet: it takes about 100 to 150 gallons for one of syrup, which "
     "scorches easily, so most people drink the sap fresh (refrigerate it, it spoils in a few days) or make birch "
     "beer. Pull the tap and let the hole heal when the sap turns cloudy."),
    (r"\b(?:identif\w*|tell|know|spot)\b[^?]*\bblack walnuts?\b|\bblack walnut (?:trees? )?(?:look|leaves)\b",
     "A black walnut tree: compound leaves 1 to 2 ft long with 15 to 23 narrow, toothed leaflets (often the end one "
     "missing), dark, deeply furrowed bark in diamond ridges, and round green nuts 2 in across that fall in "
     "September and October, smelling of citrus when crushed. Cut a twig and the pith inside is chambered, tan. "
     "Its roots put out juglone, which stunts tomatoes and many garden plants nearby."),
    (r"\b(?:crack\w*|hull\w*|husk\w*|process\w*|shell\w*)\b[^?]*\bblack walnuts?\b|\bblack walnuts?\b[^?]*\b(?:crack|hull|husk)",
     "Black walnuts: gather them when the husks turn from green to yellowish, wear gloves (the husk stains black for "
     "weeks), and remove husks right away by rolling them under a boot or driving over them on gravel. Rinse the nuts, "
     "dry them in a single layer out of the sun for 2 to 3 weeks, then crack them with a hammer on their ends, a vise "
     "or a heavy nutcracker. Pick out the meats with a nut pick; discard any moldy or dark ones."),
    (r"\bpine needles?\b[^?]*\b(?:eat|tea|edible|safe)\b|\b(?:eat|tea)\b[^?]*\bpine needles?\b",
     "Pine needle tea: snip a handful of fresh green needles from a true pine (needles in bundles of 2 to 5), chop "
     "them and steep in hot, not boiling, water for 10 to 20 minutes; it's mild and has some vitamin C. Never yew "
     "(flat needles, red berries: deadly), and skip ponderosa, Norfolk Island pine and lodgepole, which can cause "
     "miscarriage; anyone pregnant should avoid pine tea entirely. The needles themselves are too tough to eat."),
    (r"\b(?:broadleaf )?plantain\b[^?]*\b(?:good for|use|used|edible|eat|for)\b|\bwhat(?:'s| is) (?:broadleaf )?plantain\b",
     "Plantain (the lawn weed, not the banana) has broad, ribbed leaves in a ground-level rosette. Young leaves are "
     "edible raw or cooked, and its old use is as a field poultice: crush or chew a clean leaf and lay it on a bee "
     "sting, bug bite or small scrape. Pick it from unsprayed ground. For a deep or dirty wound, or signs of "
     "infection, see a doctor."),
    (r"\b(?:good|best|recommend\w*)\b[^?]*\bforag\w* (?:books?|guides?|field guides?)\b|\bforag\w*\b[^?]*\b(?:books?|field guides?)\b",
     "Foraging books: Samuel Thayer's The Forager's Harvest, Nature's Garden and Incredible Wild Edibles (careful "
     "and thorough), a Peterson field guide to edible wild plants for your region, and for mushrooms a regional "
     "guide plus a local mushroom club, since no book alone is enough there. Best of all, a local foraging walk or "
     "class with someone who knows your area's plants."),
    # survival and bushcraft, a second round (a survival sweep, 2026-12-11: each went to the model), first
    (r"\bferro(?:cerium)? ?rods?\b|\bfire ?steel\b|\bmagnesium (?:rod|bar|block)\b",
     "A ferro rod (ferrocerium) throws sparks near 3,000 F when scraped hard with the spine of a knife or a striker: "
     "it works wet, cold and after years in a pack, thousands of strikes. Hold the striker still at a steep angle "
     "on the tinder and pull the rod back (so the tinder isn't knocked away). It needs fine, dry tinder: cotton balls "
     "with petroleum jelly, char cloth, birch bark, dry grass, fatwood shavings. Practice at home before you need it."),
    (r"\brule of (?:threes?|3s?)\b|\bsurvival (?:priorities|rule of)\b",
     "The survival rule of threes: you can live about 3 minutes without air (or in icy water), 3 hours without "
     "shelter in harsh weather, 3 days without water and 3 weeks without food. So the order is: first aid and "
     "safety, then shelter and warmth, then water, then signaling for help, and food last. They're rough guides, "
     "not limits: cold and heat kill much faster."),
    (r"\b(?:best|good|which)\b[^?]*\b(?:survival|bushcraft|camp\w*|outdoor) knife\b|\b(?:survival|bushcraft) knife\b[^?]*\b(?:best|good|which|buy)\b",
     "A good survival or bushcraft knife: a fixed blade 4 to 5 in long, full tang (the steel runs through the "
     "handle), a 90-degree spine to strike a ferro rod, a plain edge (no serrations: easier to sharpen), and carbon or "
     "a tough stainless steel. Mora knives are cheap and excellent; ESEE, Benchmade and Fallkniven make heavier ones. "
     "A sheath that holds it securely, and a small sharpener. Skip hollow handles and big 'Rambo' blades."),
    (r"\bquinzh?ee\b|\bsnow (?:cave|shelter|trench)\b",
     "A quinzhee is a snow shelter: pile snow about 6 ft high and 8 to 10 ft across (mixing layers so it sinters), "
     "let it set 2 hours, push 12 in sticks in all over as depth guides, then dig a low entrance and hollow it out "
     "until you hit the sticks, so the walls are about a foot thick. Make the sleeping bench higher than the door "
     "(cold air sinks), poke a fist-sized vent in the roof, and keep a shovel inside. Never seal it or use a stove "
     "without venting: carbon monoxide. Someone outside while you dig: they can collapse."),
    (r"\b(?:find\w*|get\w*|locat\w*)\b[^?]*\bwater\b[^?]*\b(?:desert|dry country|arid)\b|\bwater\b[^?]*\bin the desert\b",
     "Finding water in the desert: carry it (a gallon a person a day, more in heat): it's the one thing you can't "
     "count on finding. Otherwise look low: the outside bend of a dry wash, at the base of cliffs, under green "
     "plants such as cottonwoods, willows and reeds, and where birds and insects gather at dawn and dusk; dig a "
     "foot or two at those spots. Rock basins hold rain. A solar still gives very little. Rest in shade in the heat "
     "of the day and travel at dawn and dusk. Purify any water you find."),
    (r"\bfaraday (?:cage|bag|box)\b|\b(?:protect|shield|sav)\w*\b[^?]*\b(?:electronics|radios?|gear)\b[^?]*\b(?:emp|solar storms?|solar flares?)\b",
     "A Faraday cage is a closed metal enclosure that blocks electromagnetic fields, so electronics inside are shielded "
     "(from an EMP or a solar storm, or to block signals). A metal trash can with a tight lid, or a sealed ammo can, "
     "with the items wrapped in cardboard or foam so they don't touch the metal, and no gaps. Test it: a phone "
     "inside shouldn't ring. Store spare radios, a small solar charger, flashlights and copies of records there."),
    # a hunting and fishing sweep (2026-12-11: each went to the model); first, like the outdoors rows
    (r"\bhow (?:do|can|should) (?:i|we|you) (?:skin|hide off) (?:a |my |the )?deer\b|\bhow (?:do|can|should) (?:i|we|you) take the hide off (?:a |my |the )?deer\b",
     "Skinning a deer: soon, while it's warm, is easiest. Hang it head up or by the hind legs, gloves on. Cut around"
     " each leg above the knee, then a slit up the inside of each leg to the belly cut; pull the hide down, working "
     "a knife edge-out against the hide only where it sticks, so hair stays off the meat. Over the shoulders and nec"
     "k pull hard (a rope tied to a golf ball wrapped in the hide and a truck or come-along helps). Saw or cut off t"
     "he head and lower legs. Keep the meat clean and dry, trim any bloodshot or hair-covered meat, and get it cooli"
     "ng at 34 to 40 F."),
    (r"\bhow (?:do|can|should) (?:i|we|you) cure (?:venison|deer meat|deer)\b|\bhow (?:do|can|should) (?:i|we|you) make (?:venison )?(?:summer sausage|salami|pastrami|corned venison)\b",
     "Curing venison: venison is lean, so cured sausages usually get about 20 to 30 percent pork fat added. Anything"
     " smoked or dried low and slow needs curing salt: Cure #1 (pink salt) at 1 level teaspoon per 5 lb of meat, wei"
     "ghed or measured exactly, never more, and Cure #2 only for long dry-cured pieces. Corned venison: a brine of s"
     "alt, sugar, Cure #1 and spices, 5 to 7 days in the fridge, then simmered. For summer sausage cook to 160 F ins"
     "ide. Use a tested recipe for the amounts; curing salt in the wrong amount is poisonous."),
    (r"\bhow (?:do|can|should) (?:i|we|you) (?:set up|string|rig|spool) (?:a |my |the )?fishing (?:rod|pole|line|reel)\b",
     "Setting up a fishing rod: fit the reel in the seat and tighten it. Open the bail, run the line up through ever"
     "y guide from the reel to the tip (missing one is the usual mistake), and close the bail. Tie the hook or swive"
     "l on with an improved clinch knot, wet it and pull it tight. A bobber goes a foot or two above the hook to sta"
     "rt, a small split shot a few inches above the hook. Set the drag so a firm pull takes line out before the line"
     " could snap. Most states need a fishing license for anyone over a set age."),
    (r"\bwhat (?:bait|lures?|baits)\b[^?]*\b(?:for |catch )?(?:bass|largemouth|smallmouth)\b|\bwhat (?:should|do) (?:i|we) use (?:to catch|for) (?:bass|largemouth|smallmouth)\b",
     "Bass bait: live nightcrawlers or minnows work anywhere. Of lures, a plastic worm (Texas-rigged so it won't sna"
     "g weeds), a spinnerbait, a crankbait or a topwater popper early and late in the day. Fish near cover: weeds, l"
     "ogs, docks and drop-offs. In hot summer midday they go deep; in spring they're shallow near beds. Check your s"
     "tate's season and limits."),
    (r"\bhow (?:do|can|should) (?:i|we|you) catch (?:a )?trout\b|\bwhat (?:bait|lures?)\b[^?]*\btrout\b|\bwhat(?:'s| is) (?:the |a )?(?:best |good )?(?:bait|lures?) for (?:catching )?trout\b",  # the best: sweep 584
     "Trout: they like cold, clear, moving water: the head and tail of pools, behind rocks, under cut banks. Use lig"
     "ht line (4 to 6 lb) and a small hook. Baits: worms, salmon eggs or a bit of corn where it's allowed; lures: sm"
     "all spinners and spoons; flies where you fly fish. Approach quietly from downstream, keep your shadow off the "
     "water, and fish early or late. Many trout waters have special rules (artificials only, catch and release): che"
     "ck before you go."),
    (r"\bis it safe to (?:walk|go|skate|stand|drive) on (?:the )?(?:pond|lake|creek|river)? ?ice\b|"  # sweep 381
     r"\bhow thick (?:does|should|must) (?:the )?ice (?:be|need to be)\b|\bis (?:the )?ice (?:thick enough|safe)\b|\bhow (?:do|can|should) (?:i|we|you) (?:go )?ice fish\w*(?: safely)?\b|\bice fishing safety\b",
     "Ice: new, clear, hard ice only. Under 4 inches stay off. 4 inches holds a person on foot, 5 to 7 a snowmobile "
     "or ATV, 8 to 12 a car, 12 to 15 a pickup. White or cloudy ice is about half as strong, so double those; ice ne"
     "ar inlets, outlets, springs, docks, logs and moving water is thinner, and no ice is ever certain. Check it wit"
     "h a spud bar or auger every few steps as you go out. Go with someone, tell people where you'll be, carry ice p"
     "icks around your neck, a rope and a phone in a dry bag, and wear a life jacket or float suit. If you go throug"
     "h: don't take off your clothes, turn back the way you came, kick flat and pull out with the picks, then roll a"
     "way, don't stand."),
    (r"\bhow (?:do|can|should) (?:i|we|you) keep (?:a |my |the )?fish (?:fresh|cold|good)\b",
     "Keeping fish fresh: kill and bleed them right away (cut the gills and let them bleed in the water a minute), t"
     "hen onto ice in a cooler, not a stringer in warm water. Gut them the same day, keep them on ice with the meltw"
     "ater drained, and clean them within a few hours. In the fridge eat them within 1 to 2 days, or freeze them in "
     "water or vacuum sealed for up to 3 to 6 months."),
    (r"\bhow (?:do|can|should) (?:i|we|you) (?:clean|pluck|dress|skin|process) (?:a |my |the )?(?:wild )?(?:ducks?|geese|goose|pheasants?|grouse)\b",
     "Cleaning a duck or goose: pluck it while it's still warm (or dip it in hot wax for down), or skin it if you on"
     "ly want the breast. For the breast alone: pull the feathers off the breast, cut the skin along the breastbone "
     "and fillet each side off the bone. For the whole bird: plucked, cut off the head, wings at the first joint and"
     " feet, open below the vent and pull out the insides, and keep the heart, liver and gizzard if you like. Check "
     "for shot and feathers in the wounds, rinse cold and chill it. Migratory birds need a federal duck stamp and yo"
     "ur state's license, and one fully feathered wing kept on for transport where the rules ask."),
    (r"\bhow (?:do|can|should) (?:i|we|you) (?:use|set up|place|hang|put up) (?:a |my |the )?trail cam(?:era)?s?\b",
     "A trail camera: strap it to a tree about waist high (3 feet), facing north or south so the sun doesn't flash i"
     "t, aimed across a trail, scrape, field edge or water at about 10 to 20 feet. Clear branches and grass from in "
     "front (they set off false pictures). Fresh lithium batteries and a formatted card; photo burst or short video."
     " Check it every week or two, midday, so you leave little scent. On someone else's land or public land, check t"
     "he rules first."),
    (r"\bhow (?:do|can|should) (?:i|we|you) (?:track|trail|find|recover) (?:a |my |the )?(?:wounded|hit|shot) deer\b",
     "Tracking a hit deer: watch where it ran and listen, mark where you shot from and where it was standing, then w"
     "ait: about 30 minutes for a heart-lung hit, several hours for a liver hit, up to overnight for a gut hit (push"
     "ing it too soon makes it run far). Look at the blood: bright and frothy is lung, dark red is liver, with stoma"
     "ch matter is gut. Follow quietly, marking each blood spot with tape so you can see the line, and look low and "
     "wide when it stops. Get permission before following onto other land; some states allow tracking dogs."),
    (r"\bwhere (?:should|do) (?:i|we|you) (?:aim|shoot) (?:on |at )?(?:a |the )?deer\b|\bwhere(?:'s| is) the (?:best )?(?:shot|kill zone|vitals?) on a deer\b|\bdeer shot placement\b",
     "Where to aim on a deer: the heart and lungs. On a broadside deer, aim just behind the front leg, about a third"
     " of the way up the body (a little lower is the heart). Quartering away, aim so the shot comes out the far fron"
     "t shoulder. Pass on facing, quartering-toward-at-steep-angles, running or partly hidden deer, and on shots pas"
     "t the distance you've practiced. Be certain of what's behind it. A hunter education course covers it and most "
     "states require one."),
    (r"\bhow (?:do|can|should) (?:i|we|you) (?:hang|put up|set up|climb (?:into|up to)|use) (?:a |my |the )?(?:tree ?stand|deer stand|climbing stand|ladder stand)(?: safely)?\b|\btree ?stand safety\b",
     "Tree stand safety: falls from stands are the most common way hunters get hurt. Wear a full-body harness tied t"
     "o the tree from the moment you leave the ground to the moment you're back down, using a lifeline (a rope from "
     "the base to above the stand) to stay clipped while climbing. Use a live, straight tree, check the stand and st"
     "raps every season, and never climb with a gun or bow: haul it up unloaded on a rope, muzzle down. Keep three p"
     "oints of contact, tell someone where you are and carry a phone. A suspension relief strap lets you take weight"
     " off the harness if you fall; hanging still in a harness can turn dangerous within minutes."),
    (r"\bhow (?:do|can|should) (?:i|we|you) clean (?:a |my |the )?(?:rifle|gun|shotgun|pistol|handgun|firearm)\b",
     "Cleaning a gun: unload it and check the chamber and magazine twice, with the ammunition in another room. Follo"
     "w the maker's manual for taking it apart. Run a patch with solvent down the bore from the chamber end where yo"
     "u can, then a bore brush, then clean patches until they come out clean; a lightly oiled patch last, then a dry"
     " one. Wipe the action and outside with a lightly oiled cloth, put it back together, and check it works empty. "
     "Work in a ventilated place, and wash your hands after (lead)."),
    (r"\bhow (?:do|can|should) (?:i|we|you) (?:store|keep|lock up) (?:my |the |our )?(?:guns?|rifles?|shotguns?|firearms?)(?: safely)?\b|\bsafe (?:gun|firearm) storage\b",
     "Storing guns safely: unloaded, locked in a gun safe, lockbox or with a cable or trigger lock, with ammunition "
     "locked up separately, and the keys or code kept from anyone who shouldn't have them. Store them cool and dry, "
     "with a light coat of oil and a dehumidifier rod in a safe. Some states have storage laws, especially where chi"
     "ldren could get to them. Many police departments and gun shops give free cable locks."),
    (r"\bwhat (?:do|can|should) (?:i|we|you) do with (?:a |the |my )?(?:deer ?hide|deer ?skin|hide)\b|\bwhat to do with (?:a |the )?deer (?:hide|skin)\b",
     "A deer hide: if you'll use it, salt it the same day. Flesh off meat and fat, spread it hair down, rub in about"
     " 1 lb of plain non-iodized salt per pound of hide into every bit, fold it flesh to flesh and let it drain on a"
     " slope for a few days, then let it dry. Salted, it keeps until you tan it (brain or bark tanning at home, or a"
     " tannery), or sell it to a fur buyer. Or freeze it rolled in a bag. Some groups take donated hides for veteran"
     "s' gloves."),
    (r"\b(?:chronic wasting disease|cwd)\b",
     "Chronic wasting disease (CWD): health agencies advise never eating meat from a deer that tested positive, and "
     "in areas where CWD is found, testing every deer before you eat it (your state's wildlife agency runs testing, "
     "often free). Don't shoot or eat a deer that looks sick: thin, drooling, wobbly or unafraid. When processing: g"
     "loves, bone out the meat, don't cut through the spine or skull, and leave the brain, spinal cord, eyes, spleen"
     " and lymph nodes. Many states limit moving carcasses out of CWD areas; check before you drive one home."),
    (r"^(?![^?]*\b(?:dog|cat|horse|goat|cow|chicken)s?\b)[^?]*?(?:\bticks?\b[^?]*\bdeer\b|\bdeer\b[^?]*\bticks?\b)",
     "Deer and ticks: a deer you've shot often carries ticks, which leave the body as it cools and look for you. Wea"
     "r long sleeves and gloves while handling it, treat your hunting clothes with permethrin beforehand, and keep t"
     "he carcass away from where you sit. Afterwards check yourself all over (behind the knees, waist, armpits, scal"
     "p, behind the ears), shower within 2 hours and put your clothes in a hot dryer for 10 minutes. Pull a tick str"
     "aight out with tweezers close to the skin; watch the spot for a rash or fever over the next month."),
    (r"\b(?:how (?:do|can|should) (?:i|we|you) )?(?:age|tell the age of|tell how old) (?:a )?deer\b[^?]*\b(?:teeth|jaw)\b|\bhow old is (?:a |my |this )?deer\b",
     "Aging a deer by its teeth: look along the lower jaw's cheek teeth. Fewer than 6 teeth: a fawn. 6 teeth with th"
     "e third tooth having 3 cusps (a baby tooth): a yearling, 1.5 years. After that, by wear: at 2.5 the third toot"
     "h has 2 cusps and the molars' sharp ridges are still high; by 3.5 to 4.5 a dark line of dentin shows on the mo"
     "lars as wide as the enamel; by 5.5 and up the teeth wear down toward smooth. It's an estimate; your state's bi"
     "ologists often age deer at check stations."),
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
     r"\b(?:stay|keep) warm\b[^?]*\b(?:stranded|stuck)\b|\b(?:stay|keep) warm\b[^?]*\b(?:snow ?storm|blizzard)\b[^?]*\b(?:car|truck|vehicle)\b|"
     r"\b(?:snow ?storm|blizzard)\b[^?]*\b(?:stuck|stranded|in (?:my|the|a) (?:car|truck|vehicle))\b",
     "Stranded in the cold: call your emergency number if you can. With a vehicle, stay with it: it's shelter and easy "
     "to spot. Run the engine about 10 minutes an hour for heat, with the exhaust pipe dug clear of snow and a window "
     "cracked (carbon monoxide kills), and tie something bright to the antenna. Outdoors: get out of the wind, put "
     "something between you and the ground (it steals heat fastest), stay dry, add layers before you're cold, cover "
     "your head, and eat and drink to keep making heat. Shivering that stops, or confusion, is hypothermia: get help."),
    # sweep 473: a campfire put out, fatwood, and a fire kept outside all night (the model's; outside got the stove's)
    (r"\b(?:put\w* out|extinguish\w*|douse|kill)\b[^?]*\b(?:camp ?fire|fire pit|bonfire|outdoor fire)\b|\b(?:camp ?fire|bonfire)\b[^?]*\b(?:put out|out completely|dead out)\b",
     "Putting out a campfire: let it burn down to ash if you can, then drown it with water (not just a sprinkle), stir "
     "the ashes and embers with a stick or shovel, scrape burnt sticks, and drown it again. Feel with the back of your "
     "hand near it: if it's still warm, it isn't out. No water: stir in dirt or sand, not to bury it (buried coals "
     "smolder for hours). Never leave it until it's cold."),
    (r"\bfat ?wood\b|\b(?:lighter|light'?r) (?:wood|knot|pine)\b|\bfat lighter\b",
     "Fatwood is pine heartwood soaked with resin, and you find it rather than make it: in old pine stumps (dig into the "
     "stump where the roots meet it), knots and the base of dead limbs. It's amber, heavy, sticky and smells strongly of "
     "turpentine. Split it into sticks and shave curls off for tinder; it lights from a spark or a match even wet. "
     "Fresh-cut pine won't do: it takes years in a stump for the resin to concentrate."),
    (r"\b(?:camp ?fire|fire|bonfire)\b[^?]*\b(?:all night|overnight|through the night)\b[^?]*\b(?:outside|outdoors|camp\w*|in the woods)\b|"
     r"\bcamp ?fire\b[^?]*\b(?:all night|overnight|through the night)\b",
     "Keeping a fire going all night outdoors: a long-log fire (two or three thick logs laid side by side, or a "
     "\"star fire\" of logs pushed in from the ends as they burn) or a lean-to of big rounds against a reflector "
     "of rocks or a log wall burns for hours. Feed it before sleep, clear a 10 ft ring of anything that can catch, and "
     "keep water by it. In a dry spell or a burn ban, don't sleep with it lit: drown it."),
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
    (r"^(?![^?]*\b(?:dogs?|cats?|pets?|horses?|cows?|cattle|chickens?|goats?|yard|lawn)\b)[^?]*?\b(?:avoid|prevent|keep|repel|protect\w*)\w*\b[^?]*\bticks?\b|\bticks?\b[^?]*\b(?:repel\w*|prevent\w*|avoid\w*)\b|\bticks (?:are|have been) (?:bad|terrible|awful|everywhere)\b",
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
    # a whole-turn sweep, 2026-12-03: it went to the model; "a log" heard too (a fourth mixed sweep, 2026-12-14)
    (r"(?![^?]*\b(?:log splitter|splitter)\b[^?]*\b(?:buy|rent|size|ton)\b)(?:\bhow (?:do|should|can|to) (?:i |we |you )?"
     r"(?:best )?|\b(?:best|easiest|fastest|safest|right) way to )(?:split|splitting) (?:a |the |this |my )?(?:fire ?wood|wood|logs?|rounds?)\b",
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
    (r"\bsight\w* in\b[^?]*\b(?:rifle|scope|gun)\b|\bzero\w*\b[^?]*\b(?:rifle|scope)\b|"
     r"\b(?:scope|sights?)\b[^?]*\b(?:is |are )?(?:off|out|way off|not (?:on|zeroed))\b|\b(?:rifle|gun|scope)\b[^?]*\bshooting (?:high|low|left|right)\b",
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
    # sweep 564: the best tinder and a teepee fire (the model's)
    (r"\b(?:best|good|what)\b[^?]*\btinder\b(?![^?]*\b(?:app|date|dating|profile)\b)|\btinder (?:for|to start) (?:a )?fire\b",
     "Tinder, the best: birch bark (it lights even damp, from its oils), fatwood shavings, dry grass and cattail fluff, "
     "the fine dead twigs low on a pine or spruce, cedar bark rubbed into fibers, and from home, cotton balls with "
     "petroleum jelly or char cloth (which catches a spark). Gather a double handful, finer than you think, and keep "
     "it dry in a bag or pocket. Have pencil-thin kindling and thumb-thick sticks ready before you light it."),
    (r"\b(?:teepee|tipi|tepee|log ?cabin|lean[- ]to)\b (?:fire|fire lay)\b|\b(?:build|make|lay)\w*\b[^?]*\b(?:teepee|tipi|tepee|log ?cabin)\b[^?]*\bfire\b",
     "Teepee fire: a fist of tinder in the middle, pencil-thin kindling leaned around it in a cone with a gap on the "
     "windward side to light through, then thumb-thick sticks leaned over that. Light the tinder low, and add bigger "
     "sticks to the cone as it catches; when it falls in, you have a bed of coals to build on. It lights fast and "
     "throws heat up, good for boiling water. A log cabin (sticks stacked in a square around a small teepee) burns "
     "longer and steadier, for cooking on coals."),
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


# Camping and hiking (a camping sweep, 2026-12-13: 36 of 40 went to the model): a campsite, a tent, what to bring,
# food and bears, a day hike's pack, blisters, boots, water, packing a backpack and its weight, a sleeping bag's
# rating and a pad, rain, mosquitoes, a bathroom in the woods, Leave No Trace, cooking and dishes, a phone's charge,
# poison ivy, uphill, trekking poles, planning a backpacking trip, a tent's care, dry feet, car camping, a dog, the
# ten essentials, heat, a mile's time and finding a trail. After `RULES`, so the older answers stay theirs.
CAMP = (
    # a fifty-fourth mixed sweep, 2026-12-15: camping and the outdoors said as they are
    (r"\b(?:campfire|camp fire)\b[^?]*\b(?:won'?t|doesn'?t|will not) (?:stay lit|stay going|keep going|catch|stay burning)\b|\b(?:campfire|camp fire)\b[^?]*\bkeeps? going out\b",
     "A campfire that won't stay lit is short on dry small fuel or air. Build up in stages: a fist-sized ball of "
     "tinder (dry grass, birch bark, cotton with petroleum jelly), then pencil-lead twigs, pencil-thick, then thumb-"
     "thick, with each size burning well before the next. Lean them in a teepee with gaps for air, and blow gently at "
     "the base. Wet wood: split it to the dry inside, and feather sticks with a knife. Check fire bans first, keep it "
     "in a ring, and drown it cold before you leave."),
    (r"\bsleeping bag\b[^?]*\b(?:too cold|not warm|isn'?t warm|freezing|cold)\b|\bcold\b[^?]*\bin (?:my |the )?sleeping bag\b",
     "A cold night in a sleeping bag: most cold comes from the ground, so a pad with a good R-value (4 or more in "
     "winter, two pads stacked works) matters as much as the bag. Change into dry clothes (sweat-damp clothes chill), "
     "wear a warm hat and dry socks, eat something fatty before bed, and fill a bottle with hot water to tuck in. A "
     "liner adds 5 to 15 degrees. A bag's comfort rating, not its limit rating, is what you'll sleep at."),
    (r"\bcamp(?:ing)? stove\b[^?]*\b(?:won'?t|doesn'?t|will not) (?:light|start|ignite|stay lit)\b|\b(?:backpacking|propane|butane) stove\b[^?]*\bwon'?t light\b",
     "A camp stove that won't light: check there's fuel (shake the canister), that it's threaded on fully, and the "
     "valve is open. Cold canisters lose pressure: warm one in your jacket. A white-gas stove needs pumping (20 to 30 "
     "strokes) and priming. A dead piezo igniter is common: use a lighter or match. Clean a clogged jet with the "
     "stove's needle. Light it outside, never in a tent or closed vehicle: carbon monoxide."),
    (r"\b(?:lantern )?mantles?\b[^?]*\b(?:broke|broken|torn|fell apart|crumbled|has a hole)\b",
     "A broken lantern mantle won't burn right: a hole lets the flame through and can blacken the globe or crack it. "
     "Replace it: tie the new mantle on, burn it off (light it with the gas off so it ashes into shape), then light "
     "the lantern. Once burned, a mantle is fragile ash: don't touch it, and carry spares. Some older mantles contain "
     "thorium; wash your hands after handling."),
    (r"\b(?:backpack|pack)\b[^?]*\b(?:hurts?|hurting|killing|digging into) (?:my )?(?:shoulders?|back|hips?|neck)\b",
     "A backpack that hurts your shoulders: most of the weight belongs on your hips. Loosen everything, put the hip "
     "belt on the top of your hip bones and tighten it first, then snug the shoulder straps, then the load lifters (to"
     " about 45 degrees) and the sternum strap. Heavy gear goes close to your back and in the middle. If the torso "
     "length doesn't fit you, no adjusting fixes it: an outdoor shop can measure you."),
    (r"\btrails?\b[^?]*\b(?:washed out|is washed away|gone|flooded|blocked|collapsed)\b",
     "A washed-out trail: don't cross an unstable slope or a gully with loose ground, and never a fast stream above "
     "your knees. Turn back or find a way around on solid ground, and tell someone your new route. On your own land, "
     "rebuild it with water bars or rolling dips that turn water off the trail every so often, and stone or gravel "
     "where it stays wet."),
    (r"\b(?:kayak|canoe|boat|jon boat)\b[^?]*\b(?:is |are )?(?:leaking|leaks|taking on water|has a crack|cracked)\b",
     "A leaking kayak or canoe: find it by filling it with a little water on land and looking underneath, or soapy "
     "water on the outside. Check the drain plug, hatch seals and skeg or rudder fittings first. Plastic hulls take a "
     "plastic-welding repair or a flexible marine sealant; fiberglass and composite take an epoxy and cloth patch; "
     "aluminum seams can be sealed with a marine epoxy. Wear a life jacket until it's fixed."),
    (r"\b(?:canoe|kayak|boat)\b[^?]*\b(?:tipped|tip(?:ped)? over|flipped|capsized|rolled)\b",
     "A canoe or kayak that tipped over: stay with the boat (it floats and is easier to see) unless it's carrying you "
     "toward danger. Cold water takes your breath first: get your breathing under control for a minute, then get out "
     "of the water quickly. In cold water, get to shore and into dry clothes and warmth right away; shivering hard, "
     "confusion or slurred speech is hypothermia. Always wear the life jacket, not just carry it."),
    (r"\bhammocks?\b[^?]*\b(?:sag\w*|too low|touching the ground|bottoms out|keeps? sagging)\b",
     "A sagging hammock: hang it with about a 30-degree angle from the straps to the trees (a ridgeline or a hang-"
     "angle guide helps), straps around trees about 12 to 15 ft apart and high enough that you sit at chair height. "
     "Straps stretch when wet or new: use polyester tree straps, not rope. Lie diagonally in a gathered-end hammock to"
     " lie flat. Wide tree straps protect the bark."),
    (r"\b(?:air mattress|sleeping pad|air bed|inflatable pad)\b[^?]*\b(?:deflat\w*|leak\w*|going flat|goes flat|losing air|loses air)\b",
     "An air mattress deflating: new ones stretch the first night, and cold air shrinks, so it can feel soft without a"
     " leak. To find a leak, inflate it and wipe soapy water over it, valve first, and look for bubbles (or submerge a"
     " sleeping pad in the tub). Dry it, then patch with the kit's patch or a vinyl repair patch. Put a blanket under "
     "it: most leaks come from the ground."),
    (r"\b(?:headlamp|flashlight|lantern|torch)\b[^?]*\b(?:died|dead|won'?t turn on|stopped working|is dim|went dim)\b",
     "A headlamp that died: fresh batteries, put in the right way round, and clean the contacts with a pencil eraser. "
     "Many have a lockout so they don't switch on in the pack: hold the button 3 to 5 seconds. Rechargeable ones fade "
     "fast in the cold: keep it warm in a pocket. Carry a spare light or batteries, and lithium AAs last longest in "
     "the cold."),
    (r"\bcompass\b[^?]*\b(?:is off|seems off|wrong|pointing wrong|backwards|reversed|not pointing north)\b",
     "A compass that seems off: hold it level, away from metal, phones, knives, belt buckles and vehicles, which pull "
     "the needle. Set the declination for where you are (the map's margin shows it), or add it yourself: in parts of "
     "North America it's 10 to 20 degrees. A bubble in the capsule is from cold or altitude and doesn't stop it "
     "working. A needle pointing south was reversed by a magnet: replace it."),
    (r"\bmaps?\b[^?]*\b(?:got wet|is wet|soaked|ruined|fell apart)\b",
     "A map that got wet: lay it flat to dry, unfolded if you can, and don't rub it. Next time keep it in a zip-top "
     "bag or a map case, or print it on waterproof paper; folded so the part you need shows. Carry a backup: a photo "
     "on your phone or a downloaded offline map, and know your direction of travel and the handrails (streams, ridges)"
     " to get back."),
    (r"\b(?:raccoons?|bears?|animals?|critters?|mice|chipmunks?|squirrels?)\b[^?]*\b(?:got into|got in|raided|broke into|opened)\b[^?]*\b(?:cooler|food|tent|camp|pack|trash)\b",
     "Animals got into the camp food: clean up everything they scattered so they don't come back. Raccoons open "
     "coolers and zippers, so food, trash, toiletries and the cooler go in the car, a bear canister, or a bear box, "
     "never in the tent. In bear country, hang food or use a canister 200 ft from camp, and cook away from where you "
     "sleep. A bear that's gotten food comes back: tell the ranger."),
    (r"\btarps?\b[^?]*\b(?:flapping|flaps|keeps? flapping|noisy|sagging|pooling|collecting water)\b",
     "A tarp that keeps flapping: pull it tight with a ridgeline and tension the corners with taut-line hitches, so "
     "it's taut both ways, and pitch it low and angled into the wind. Tie off at every grommet or use loops sewn on, "
     "and pitch one side lower so rain runs off instead of pooling. Shock cord at the corners takes up slack as it "
     "gets wet."),
    (r"\b(?:tent )?stakes?\b[^?]*\b(?:won'?t|can'?t|doesn'?t) (?:go in|stay|hold)\b|\b(?:tent )?stakes?\b[^?]*\b(?:keep )?(?:bending|pulling out)\b",
     "Tent stakes that won't go in: rocky or hard ground. Angle them in at about 45 degrees away from the tent, use a "
     "rock to tap them, and move a few inches to miss a rock. Where they won't go in at all, tie the lines around big "
     "rocks, logs or a stick buried sideways (a deadman). In sand or snow, bury a stuff sack filled with sand or a "
     "stick sideways. Y-beam stakes bend less than thin wire."),
    (r"\bmatches\b[^?]*\b(?:got wet|are wet|soaked|damp|won'?t light)\b",
     "Wet matches: dry them by rubbing the heads through your hair (the oil and static help) or let them dry in a warm"
     " pocket. Keep matches and a lighter in a waterproof case or zip bag, carry a ferro rod (it works wet), and keep "
     "dry tinder like cotton balls with petroleum jelly. Strike-anywhere and stormproof matches are worth having."),
    (r"\b(?:hiking|trekking) poles?\b[^?]*\b(?:won'?t|doesn'?t|don'?t) (?:lock|stay|tighten|hold)\b|\b(?:hiking|trekking) poles?\b[^?]*\b(?:collaps\w*|slipping)\b",
     "Trekking poles that won't lock: twist-lock poles need the sections cleaned and dried, and the expander turned so"
     " it grips (twist it apart and clean grit out). Flick-lock poles have a small screw on the lever: tighten it a "
     "quarter turn at a time until it holds. Don't over-tighten in cold, when aluminum shrinks."),
    (r"\bwater (?:bottles?|bladders?|reservoirs?|jugs?)\b[^?]*\b(?:smells?|stinks?|tastes? (?:bad|funny|like plastic)|moldy|slimy)\b",
     "A water bottle that smells: wash it with hot soapy water and a bottle brush, then soak it in a teaspoon of "
     "baking soda or a splash of white vinegar in water overnight, rinse and dry it fully with the lid off. Black "
     "spots or slime is mold: a teaspoon of bleach in a liter of water for a few minutes, then rinse well. Hydration "
     "bladders need the hose brushed too, and storing them dry or in the freezer stops mold."),
    (r"\b(?:pick|choose|find)\w*\b[^?]*\bcamp ?site\b",
     "Picking a campsite: flat, high-ish ground that won't pool rain (not a dip or a dry streambed), at least 200 ft "
     "from water, with shade and wind cover. Look up for dead branches (\"widowmakers\") and away from game trails and "
     "ant nests. On a durable spot already used, in parks the marked sites."),
    (r"\b(?:set|put|pitch)\w* up\b[^?]*\btent\b|\bpitch\w*\b[^?]*\btent\b",
     "Setting up a tent: practice once at home. Clear the spot of rocks and sticks, lay the footprint or a tarp no "
     "bigger than the tent, then the tent on it with the door away from the wind. Poles into the sleeves or clips, "
     "stake the corners at 45 degrees, leaning away from the tent, then the rainfly, tight, and the guy lines out."),
    (r"\b(?:what|things)\b[^?]*\b(?:bring|pack|take)\b[^?]*\bcamping\b|\bcamping (?:checklist|list|gear)\b",
     "Camping checklist: tent, stakes and a footprint; sleeping bag and pad; a pillow; headlamp and spare batteries; "
     "stove, fuel, lighter, pot, utensils and a cooler; water and a way to treat it; food in a bear-safe box; layers "
     "and rain gear; first aid; sunscreen and bug spray; a knife; trash bags; toilet paper and a trowel; a map; and "
     "chairs. Check the site's fire and food rules."),
    (r"\b(?:keep|store|protect)\w*\b[^?]*\bfood\b[^?]*\bbears?\b|\bbear[- ](?:canister|box|proof)\b",
     "Food and bears: cook and store food at least 200 ft from the tent (downwind), and never keep food, trash or "
     "anything scented (toothpaste, deodorant) in the tent. Use the site's bear box, a hard-sided car with windows "
     "shut where allowed, a bear canister, or a hung bag. Clean up every crumb."),
    (r"\b(?:pack|bring|carry)\b[^?]*\bday hike\b",
     "A day hike's pack: water (about half a liter per hour, more in heat), food and snacks, a map and a phone with the "
     "route downloaded, a headlamp, a rain jacket and a warm layer, sun protection, a small first-aid kit with "
     "blister care, a knife, a fire starter, and an emergency blanket. Tell someone where you're going."),
    (r"\bblisters?\b",
     "Preventing blisters: boots that fit, broken in; wool or synthetic socks (never cotton), with liners if you're "
     "prone; dry feet (change socks when they're wet). At the first hot spot, stop and cover it with moleskin, tape or "
     "a blister bandage. A blister: leave it whole if you can; drain a big one with a clean needle at the edge and cover it."),
    (r"\b(?:choose|pick|buy|find)\w*\b[^?]*\bhiking (?:boots|shoes)\b",
     "Choosing hiking boots: try them on in the afternoon (feet swell) with your hiking socks. A thumb's width in front "
     "of the toes, a snug heel that doesn't lift, no pinching. Trail runners for light loads and good trails; "
     "mid boots for ankle support and rougher ground; waterproof for wet and cold, breathable mesh for heat."),
    (r"\bbreak\w* in\b[^?]*\b(?:boots|shoes)\b",
     "Breaking in hiking boots: wear them around the house, then on walks, then short hikes, over 1 to 3 weeks, with "
     "your hiking socks. Lace them snug at the ankle. Hot spots tell you where to tape or adjust the lacing. Never new "
     "boots on a long hike."),
    (r"\bhow much water\b[^?]*\b(?:hike|hiking|trail)\b",
     "Water for a hike: about half a liter (16 oz) per hour of moderate hiking, up to a liter an hour in heat or on "
     "steep climbs. Carry it all for short hikes; for long ones, a filter or tablets and the water sources on your "
     "map. Drink before you're thirsty, and salty snacks in heat."),
    (r"\bpack\w*\b[^?]*\b(?:backpack|pack)\b|\bhow (?:to|do i) load (?:a |my )?pack\b",
     "Packing a backpack: the sleeping bag at the bottom; the heaviest things (food, water, stove) in the middle, close "
     "to your back; lighter gear around them; the rain jacket, map, snacks, water and first aid in the top and pockets. "
     "Tighten the straps, the hip belt carrying most of the weight."),
    (r"\bhow heavy\b[^?]*\b(?:backpack|pack)\b|\b(?:backpack|pack) weight\b",
     "How heavy a backpack: about 20% of your body weight at most for a multi-day trip (10% for a day pack). Lighter is "
     "easier on knees and back: cut duplicates, and the big three (pack, shelter, sleep system) matter most."),
    (r"\bsleeping bag\b[^?]*\b(?:rating|temperature|warm)\b",
     "A sleeping bag's rating: the \"comfort\" rating, not the lower \"limit\" one, should be about 10 F below the "
     "coldest night you expect. Down is lighter, synthetic stays warmer when wet. A good pad matters as much: the "
     "ground takes heat fast."),
    (r"\b(?:choose|pick)\w*\b[^?]*\bsleeping pad\b|\bsleeping pad\b",
     "Choosing a sleeping pad: by its R-value (insulation from the ground): about 2 for summer, 3 to 4 for three "
     "seasons, 5 or more for winter (two pads stack). Foam is cheap and can't pop; air pads are comfier and pack small; "
     "self-inflating are in between."),
    (r"\b(?:stay|keep)\w*\b[^?]*\bdry\b[^?]*\b(?:camping|tent|rain)\b|\bcamping in the rain\b",
     "Camping in the rain: pitch on high ground with the door away from the wind, the rainfly tight and not touching "
     "the tent, and a footprint no bigger than the floor (bigger collects water). A tarp over the cooking area, gear in "
     "dry bags, wet clothes out of the tent, and dry sleep clothes kept for the bag only."),
    (r"\bmosquito\w*\b|\b(?:bugs|insects)\b[^?]*\bcamping\b",
     "Keeping mosquitoes away: repellent with DEET, picaridin or oil of lemon eucalyptus on skin, permethrin on clothes "
     "and the tent, long sleeves at dusk and dawn, a breezy campsite away from still water, and a closed tent door. "
     "Smoke helps a little; citronella candles little."),
    (r"\bbathroom\b[^?]*\b(?:woods|outdoors|camping|trail)\b|\b(?:poop|pee)\b[^?]*\b(?:woods|outdoors)\b|\bcathole\b",
     "Going to the bathroom in the woods: 200 ft (about 70 steps) from water, trails and camp. For poop, dig a cathole 6 "
     "to 8 in deep with a trowel, use it, and cover and disguise it; pack out the toilet paper in a bag (or use the "
     "site's toilet). Pee on rocks or bare ground, away from water."),
    (r"\bleave no trace\b",
     "Leave No Trace, seven principles: plan ahead and prepare; travel and camp on durable surfaces; dispose of waste "
     "properly (pack it in, pack it out); leave what you find; keep campfires small and where allowed; respect "
     "wildlife (never feed it); and be considerate of other visitors."),
    (r"\bcook\w*\b[^?]*\bcamping\b|\bcamp (?:cooking|stove|meals)\b",
     "Cooking while camping: a camp stove is the easiest (boil water for meals, coffee and dishes), cooking at least "
     "200 ft from the tent in bear country. Plan simple meals (foil packets on coals, one-pot pasta, eggs and bacon in "
     "a skillet), prep and chop at home, and keep raw meat cold and separate in the cooler."),
    (r"\b(?:clean|wash)\w*\b[^?]*\bdishes\b[^?]*\bcamping\b|\bcamping\b[^?]*\bdishes\b",
     "Washing dishes camping: scrape food into the trash first, then wash with hot water and a drop of biodegradable "
     "soap in a basin, 200 ft from any water, rinse, and strain the gray water and scatter it widely (pack out the bits). "
     "Let them air-dry. Never wash in a stream or lake."),
    (r"\b(?:phone|devices?)\b[^?]*\bcharged?\b[^?]*\bcamping\b|\bcharg\w*\b[^?]*\bcamping\b",
     "Keeping a phone charged camping: airplane mode or low-power mode, brightness down, the route downloaded; a power "
     "bank (10,000 mAh charges most phones 2 to 3 times); a small solar panel for long trips; the car's charger at a car "
     "camp. Keep it warm in your sleeping bag on cold nights."),
    (r"\bpoison (?:ivy|oak|sumac)\b",
     "Avoiding poison ivy: \"leaves of three, let it be\" (three leaflets, the middle on a longer stem; a hairy vine on "
     "trees). Long sleeves and pants, and wash skin with soap and cool water within an hour of contact, then the "
     "clothes and gear (the oil lingers). Never burn it: the smoke harms lungs. A spreading rash on the face or trouble "
     "breathing: a doctor."),
    (r"\buphill\b|\bhik\w*\b[^?]*\b(?:hills?|climbs?)\b[^?]*\btired\b",
     "Hiking uphill without wearing out: shorter steps at a pace you can keep talking at, a steady rhythm instead of "
     "bursts, rest-steps on steep pitches (pause a moment with the back leg straight), trekking poles, and snacks and "
     "water before you're hungry or thirsty. Leg strength at home helps most."),
    (r"\btrekking poles?\b|\bhiking poles?\b",
     "Using trekking poles: adjust them so your elbows are at 90 degrees on flat ground, shorter going up and longer "
     "going down. Hands up through the straps, planting each pole with the opposite foot. They save the knees most on "
     "descents."),
    (r"\bplan\w*\b[^?]*\bbackpacking trip\b",
     "Planning a backpacking trip: pick a route within your fitness (start with 5 to 8 miles a day), check permits, "
     "campsites, water sources and the weather, and share the plan with someone. Make a gear and food list (about 1.5 "
     "to 2 lb of food a day), shake down the pack weight, and test the gear on an overnight first."),
    (r"\bstor\w*\b[^?]*\btent\b",
     "Storing a tent: completely dry first (set it up at home if it came back damp, or it mildews), clean of dirt. Store "
     "it loosely in a big cotton bag or bin in a cool, dry place, not compressed in its stuff sack, with the poles "
     "assembled loosely or folded."),
    (r"\bclean\w*\b[^?]*\btent\b",
     "Cleaning a tent: shake out the dirt, then sponge it by hand with cool water and a little mild soap (or a tent "
     "cleaner), never a washing machine or dryer. Rinse and set it up to dry completely in the shade. Mildew: a mix of "
     "enzyme cleaner, then re-waterproof the fly."),
    (r"\bfeet dry\b|\bdry feet\b|\bwet feet\b",
     "Keeping feet dry hiking: waterproof boots or gaiters in rain and snow; wool socks, with a spare pair to change "
     "into at lunch; trail runners that dry fast for creek crossings in warm weather. Air your feet at breaks. Wet, cold "
     "feet for hours risk trench foot: dry them each night."),
    (r"\bcar camping\b",
     "Car camping: camping at a site you drive right up to (a campground or dispersed site), so you can bring heavier "
     "comfort gear: a big tent, a cooler, chairs, a two-burner stove and real bedding. The easiest way to start camping."),
    (r"\bcamp\w*\b[^?]*\bwith (?:a |my )?dogs?\b|\bdogs?\b[^?]*\bcamping\b",
     "Camping with a dog: check that the campground or trail allows dogs, and keep it leashed (wildlife, other people). "
     "Bring its food, water and a bowl, a bed or pad, a light for its collar, poop bags, and tick prevention. Never leave "
     "it alone at the site or in a hot car; watch for heat and sore paws."),
    (r"\bten essentials\b|\b10 essentials\b",
     "The ten essentials: navigation (map, compass, GPS); a headlamp; sun protection; first aid; a knife; fire (matches, "
     "lighter, starter); shelter (an emergency blanket or bivy); extra food; extra water; and extra clothes. Carried on "
     "every hike, even a short one."),
    (r"\b(?:stay|keep)\w*\b[^?]*\bcool\b[^?]*\bhik\w*\b|\bhik\w*\b[^?]*\bheat\b",
     "Hiking in the heat: start at dawn, rest in shade, wear light loose clothes and a hat, and drink often (a liter an "
     "hour) with salty snacks. Wet a bandana for the neck. Turn back early. Heat exhaustion (heavy sweat, dizziness, "
     "nausea): stop, shade, cool and drink. Hot skin, confusion or no sweat is heat stroke: call your emergency number "
     "and cool them fast."),
    (r"\bhow long\b[^?]*\bhike a mile\b|\bmile\b[^?]*\bhik\w*\b[^?]*\bhow long\b",
     "How long a mile takes hiking: about 20 to 30 minutes on flat, easy trail; add about 30 minutes for every 1,000 ft "
     "of climbing (Naismith's rule), and more with a heavy pack or rough ground."),
    (r"\bfind\w*\b[^?]*\bhiking trails?\b|\bgood (?:hiking )?trails?\b",
     "Finding a hiking trail: AllTrails or a local hiking club's site, your state or national park's website, and the "
     "local ranger station. Look at the distance, elevation gain and recent reviews (conditions change). Start with "
     "shorter loops under 5 miles and under 1,000 ft of climbing."),
)


HUNT_TWO = (  # a hundred-and-thirtieth mixed day (2026-12-17): hunting and fishing troubles said as they are; last,
    # so the older rows' answers stand
    (r"\bfish\b[^?]*\b(?:steal\w*|stole|taking|take|nibbl\w*|pick\w* off)\b[^?]*\bbait\b",
     "Fish stealing the bait: they're small fish, or the hook is too big for their mouths. Go to a smaller hook with "
     "the bait threaded on so the point is near its end, not dangling; use a tougher bait (a piece of worm threaded "
     "up the shank, a cut bait with skin, or a plastic); and set the hook at the first steady pull instead of waiting."),
    (r"\b(?:los\w*|lost)\b[^?]*\bfish\b[^?]*\b(?:net|boat|bank|shore|landing)\b|\bfish\b[^?]*\b(?:come|came|comes|coming) "
     r"(?:off|unhooked)\b",
     "Losing fish near the net: a dull hook (touch it up with a file; it should catch on a thumbnail), a slack line "
     "(keep the rod tip up and steady pressure), the drag set too tight (it should slip at about a third of the "
     "line's strength), or rushing it: tire the fish and lead it head-first into the net, never stab at its tail."),
    (r"\b(?:can'?t|cannot|couldn'?t|don'?t|didn'?t)\b[^?]*\b(?:find|see|seeing)\b[^?]*\bdeer\b|\bno deer\b|"
     r"\bdeer\b[^?]*\b(?:hard to find|nowhere|disappeared|aren'?t (?:moving|around|out))\b",
     "Finding deer: scout for fresh sign, not old: tracks, droppings, rubs, scrapes, and trails between where they bed "
     "(thick cover, south slopes in the cold) and where they eat (acorns, field edges, clover, browse). Hunt the "
     "first and last hour of light, sit the edges between, and watch the wind. Pressure pushes them to thick cover "
     "and into moving at night: go further in, or hunt midweek."),
    (r"\bdeer\b[^?]*\b(?:keep |keeps )?(?:seeing|spotting|smelling|winding|busting|bust|snort\w* at) me\b",
     "Deer seeing or smelling you: hunt with the wind in your face (check it with a puff of powder or milkweed), "
     "never with it at your back toward where they'll come from. Sit still against a tree or in cover rather than "
     "skylined, move only when their heads are down or behind cover, and get in early and quiet. Wash clothes in "
     "scent-free soap and keep them out of the kitchen and truck smells."),
    (r"\b(?:rifle|gun|scope|shotgun|muzzleloader)\b[^?]*\b(?:isn'?t|not|needs to be|needs) (?:sighted|zeroed)\b|"
     r"\bsight (?:my |the )?(?:rifle|gun|scope) in\b|\bsight\w* in (?:my |the |a )?(?:rifle|gun|scope)\b",
     "Sighting in a rifle: on a steady rest (sandbags), at 25 yards first to get on paper, then 100. Fire three shots "
     "slowly, look at the middle of the group, and turn the scope's dials toward where you want them to go (most are "
     "a quarter inch at 100 yards a click; at 25 yards it takes four times as many). Many sight 1.5 to 3 inches high "
     "at 100 for a deer rifle. A safe backstop behind the target, ear and eye protection, and the barrel cool between "
     "groups."),
    (r"\bscope\b[^?]*\b(?:fog\w*|frost\w*|steam\w*)\b",
     "A scope fogging on the outside: your breath or going from a warm truck to cold air. Keep it cold (case it "
     "outside, not in the cab), use lens covers until you shoot, breathe away from it, and an anti-fog wipe helps. "
     "Fog inside the tubes means the seal failed: it goes back to the maker (most have a lifetime warranty)."),
    (r"\b(?:i |we )?(?:missed|miss)\b[^?]*\b(?:deer|buck|doe|shot)\b",
     "After a miss: first go look where the deer stood for hair or blood: you may have hit it. Nothing after a "
     "careful look and a short way down its path is a clean miss. Then check the rifle at the range before the next "
     "hunt (a bumped scope is common), and practice from the positions you hunt from. Shooting at a moving or far deer, "
     "or through brush, is the usual cause."),
    (r"\bdeer\b[^?]*\b(?:ran off|ran away|took off|kept going|bolted)\b[^?]*\b(?:shot|hit|arrow|after)\b|"
     r"\b(?:shot|hit|arrowed)\b[^?]*\bdeer\b[^?]*\b(?:ran off|ran|took off|kept going)\b",
     "A deer that ran after the shot: note exactly where it stood and the last place you saw it, then wait. A hit "
     "through the lungs or heart usually falls within 100 yards; wait at least 30 minutes, and if the blood is dark "
     "or there's stomach matter (a gut shot), wait 6 to 8 hours or it runs further. Then follow the blood slowly, "
     "marking it, with a partner. Check your state's rules for using a tracking dog. Bright red frothy blood is lungs."),
    (r"\btree ?stand\b[^?]*\b(?:wobbl\w*|loose|shak\w*|mov\w*|unsafe|lean\w*)\b|\bladder stand\b[^?]*\b(?:wobbl\w*|loose|shak\w*)\b",
     "A wobbly tree stand: get down and don't use it until it's tight. Ratchet straps snug around a straight, live "
     "tree, a ladder stand's stabilizer bar and its own straps tied off at the top, and check them each season "
     "(straps rot in the sun). Always a full-body harness clipped to a lifeline from the ground up, never a waist belt, "
     "and pull the gun or bow up unloaded on a rope. Most hunting injuries are falls from stands."),
    (r"\bbuck fever\b|\b(?:shak\w*|nervous|tremble\w*)\b[^?]*\bwhen (?:a |the )?(?:deer|buck) (?:came|comes|shows)\b",
     "Buck fever is just adrenaline. Before the shot: decide ahead you'll take only a clear broadside or quartering-"
     "away shot, and when it comes, stop looking at the antlers and pick one spot behind the shoulder. Breathe out "
     "slowly, squeeze, and keep the gun on the spot after it fires. Practice the routine at the range; it fades with "
     "every season."),
    (r"\bturkeys?\b[^?]*\b(?:won'?t|aren'?t|don'?t|not) (?:come|coming|answer\w*|respond\w*)\b",
     "Turkeys not coming to a call: call less (a few soft yelps and purrs, then wait 15 minutes), set up where they "
     "want to go (between the roost and a field, not across a creek or fence), and use a decoy in the open. A gobbler "
     "with hens often won't leave them: call to the hens, or come back later in the morning when they've left him."),
    (r"\brabbits?\b[^?]*\b(?:hard to find|can'?t find|no rabbits|aren'?t around)\b|\b(?:can'?t|cannot) find (?:any )?rabbits\b",
     "Finding rabbits: brush piles, briars, fencerows, overgrown field edges and young clearcuts, near clover and "
     "grass. Hunt early and late, slowly, stopping often (a stop makes a hiding rabbit bolt), after a fresh snow "
     "to see tracks, or kick the brush piles. A beagle makes the most of it."),
    (r"\bhooks?\b[^?]*\b(?:rust\w*|corrod\w*)\b|\b(?:rusty|rusted) hooks?\b",
     "Rusting hooks: dry the tackle box after every trip (open it in the sun), drop in silica gel packs or a piece of "
     "chalk, keep used hooks apart from new, and rinse them with fresh water after salt water. A rusty hook is weak "
     "and dull: throw it out."),
    (r"^(?![^?]*\b(?:ice cream|ice cubes?|ice maker|iced|ice box|icebox|ice pack|ice tray)\b)[^?]*\bice\b[^?]*\b(?:too thin|"
     r"thin|thick enough|not thick|safe to (?:walk|fish|go|drive|cross|skate))\b",
     "Ice: stay off under 4 inches of clear, hard ice. 4 inches holds a person on foot, 5 to 7 a snowmobile or "
     "four-wheeler, 8 to 12 a car. White or cloudy ice is about half as strong, and ice near inlets, springs, docks "
     "and moving water is thinner. Check with a spud bar as you go, never alone, with ice picks around your neck and "
     "a rope; if you go through, face the way you came, kick and pull out flat, then roll away."),
    (r"\b(?:trap|traps|snare|snares)\b[^?]*\b(?:isn'?t|aren'?t|not|nothing|empty|came up empty|won'?t) ?(?:catching|catch|anything)?\b",
     "Traps or snares coming up empty: place them where the animal already travels (a trail, a gap in a fence, a "
     "den entrance, a narrow spot it has to pass) rather than baiting it somewhere new, keep your scent off them "
     "(gloves, boiled or waxed traps), and blend them in. Check them every day, as most places require, and know your "
     "state's trapping season, license and allowed traps first."),
    (r"\bbow\b[^?]*\b(?:shoot\w* (?:high|low|left|right)|hitting (?:high|low|left|right))\b",
     "A bow shooting high: move the sight pin up (follow the arrow: shooting high, pin up; low, pin down; left, pin "
     "left; right, pin right) in small steps, shooting a group of three each time. First make sure it's you: the "
     "same anchor point every shot, no dropped bow arm, a relaxed grip, and the right pin for the distance (a "
     "rangefinder helps)."),
    (r"\barrows?\b[^?]*\b(?:flying|fly|go|going) (?:sideways|crooked|wobbly)|\barrows?\b[^?]*\b(?:fishtail\w*|porpois\w*|wobbl\w*)\b",
     "Arrows flying sideways or wobbling: check the arrows first (a bent shaft, a loose or crooked point, torn "
     "fletching: spin each one on its point), then the spine (too stiff or weak for your draw weight and length), "
     "the nocking point (porpoising up and down) and the rest's center (fishtailing side to side). Paper tuning "
     "shows which: shoot through paper at 6 feet and read the tear. Torquing the grip causes it too."),
    (r"\b(?:need|get|buy|where do i get) (?:a |my )?(?:hunting|fishing|trapping) licen[cs]e\b",
     "A hunting or fishing license comes from your state's wildlife or natural resources agency: online, by phone, or "
     "at a sporting goods store. Most states need a hunter education course first if you were born after a set year "
     "(some offer an apprentice license to try it), and tags or permits for deer and turkey on top. The agency's "
     "regulations booklet has the seasons, limits and legal hours."),
)



def _hunt(start: str) -> str:
    """Pure logic. The `HUNT_TWO` answer that starts with `start`, so a later row says it without a copy."""
    return next(answer for _, answer in HUNT_TWO if answer.startswith(start))


HUNT_THREE = (  # a hundred-and-sixty-second mixed day (2026-12-18): the hunt and the catch said as they are; the smoked fish
    # and the rabbit's liver rows first (the how-to isn't the trouble, and the liver is a warning), the rest last
    (r"\bsmoked fish\b[^?]*\b(?:too )?(?:dry|tough|hard|leathery)\b",
     "Smoked fish too dry: it went too hot or too long. Hot smoke at about 150 to 175 F, never above 200, and pull it "
     "when it flakes and reaches 145 F inside (check from 2 hours). Brine it first (1 cup salt and 1/2 cup brown sugar "
     "to a gallon of water, 4 to 8 hours), let a tacky skin form, and choose oily fish (salmon, trout, mackerel) which "
     "stay moist. Dry fish is still good flaked into a dip or chowder."),
    (r"\b(?:rabbit|rabbit's|hare|squirrel)\b[^?]*\bliver\b[^?]*\b(?:spots?|spotted|white|yellow|specks?)\b|"
     r"\b(?:rabbit|rabbit's|hare)\b[^?]*\b(?:spots?|specks?)\b[^?]*\bliver\b|\bspots? on "
     r"(?:the |a |its )?(?:rabbit|rabbit's|hare)'?s? liver\b",
     "White or yellow spots on a wild rabbit's liver can be tularemia (rabbit fever), which people catch through the "
     "skin or by eating it. Don't eat it: bag the whole rabbit and bury it or put it in the trash, wash your hands "
     "and knife well, and wear gloves cleaning rabbits from now on. Hunt them after a few hard frosts, and pass on any "
     "that act sluggish. See a doctor if you get a fever or a sore on your hand in the next two weeks."),
    (r"\bfish\b[^?]*\b(?:tastes?|smells?) (?:muddy|like mud|dirty|earthy|fishy)\b",
     "Fish that tastes muddy: it's in the skin, the fat and the dark red strip along the side. Bleed the fish right "
     "away (cut the gills, into cold water), ice it, skin the fillets, and cut out the dark meat. Soaking fillets in "
     "milk or salt water a few hours helps. Fish from warm, still ponds in summer taste worse; spring and fall fish "
     "from cold water taste cleaner."),
    (r"\bdeer stand\b[^?]*\b(?:wobbl\w*|loose|shak\w*|unsafe|lean\w*)\b",
     _hunt("A wobbly tree stand")),
    (r"\bdecoys?\b[^?]*\b(?:aren'?t|not|don'?t|isn'?t) (?:working|pulling|bringing)\b",
     "Decoys not working: birds see them as wrong. Spread them out more with a landing hole upwind, use fewer in late "
     "season when birds are wary, add motion (a jerk cord, a spinning-wing decoy where legal, a kicker), and set up "
     "where they want to be already, which scouting shows. Hide better: faces and shiny guns flare more birds than "
     "bad decoys."),
    (r"\breels?\b[^?]*\b(?:slipping|slips|keeps slipping|giving line|drag)\b",
     "A reel slipping line: tighten the drag (the knob on top of a spinning reel's spool, the star on a baitcaster) "
     "until the line pulls out with steady pressure, about a quarter to a third of the line's strength. A drag that "
     "jerks or slips once tight needs its washers cleaned and lightly greased. Line slipping around the spool "
     "itself: start the spool with a wrap of tape or a backing knot."),
    (r"\bhooks?\b[^?]*\b(?:snag\w*|getting stuck|hang(?:ing)? up)\b",
     "Hooks snagging: fish weedless (a Texas-rigged worm with the point tucked in, or weedless hooks), move up off "
     "the bottom with a float or a lighter weight, and cast past cover and work it back along the edge. A snag: let "
     "the line go slack, then snap it, or walk to the other side and pull from the opposite angle before breaking off."),
    (r"\bdeer\b[^?]*\bhang\w*\b[^?]*\b(?:too long|long enough|how long)\b|\b(?:hanging|hung)\b[^?]*\bdeer\b[^?]*\btoo long\b",
     "How long a deer can hang: only while it's cold, 34 to 40 F, for 3 to 7 days to age (a young deer needs less). "
     "Above 40 F it's spoiling, not aging: cut it up and get it cold now. Sour smell, slime or green spots: trim deep "
     "and throw out anything that smells off; the surface darkening and drying is normal."),
    (r"\b(?:meat|venison|deer|quarters?|carcass)\b[^?]*\bhair\b",
     "Hair on the meat: pick it off with a damp paper towel or a towel wetted in vinegar water, or singe it with a "
     "small torch and wipe. Less next time: skin with the knife's edge out, cutting from inside the hide up toward "
     "the hair, and rinse the knife often. A quick cold-water rinse is fine; pat it dry after."),
    (r"\bfillets?\b[^?]*\bbones?\b|\b(?:y|pin)[- ]bones?\b",
     "Bones in fillets: pike and pickerel have a row of Y-bones above the ribs: cut the fillet into five boneless "
     "strips around them. Salmon and trout pin bones pull out with pliers, toward the head. Small bony fish fried "
     "crisp, scored every quarter inch, or pressure canned soften the bones."),
    (r"\bsquirrels?\b[^?]*\b(?:warbles?|bot ?fl(?:y|ies)|larvae|grubs?|wolves)\b",
     "Warbles in a squirrel (bot fly larvae under the skin, common in early season): they stay in the skin, so cut "
     "them out with a margin and the meat is fine to eat. Many hunters wait until after the first hard frost, when "
     "they're gone."),
    (r"\bdeer\b[^?]*\b(?:lump|lumps|abscess|knot|growth|tumou?r|warts?)\b",
     "A lump on a deer: most are harmless. Hairless warty growths (fibromas) stay in the skin: skin the deer and the "
     "meat is fine. A pocket of pus (an abscess): trim well around it with a clean knife and don't eat that area. A "
     "deer that was thin, drooling or acting oddly before you shot it: report it to your state's wildlife agency and "
     "ask about chronic wasting disease testing before eating it."),
    (r"\b(?:ground )?blind\b[^?]*\b(?:too )?(?:hot|stuffy)\b",
     "A ground blind too hot: open the windows on the shady side for air, set it in shade, and get in early before "
     "the sun's up. Dress in thin layers, carry water and a small battery fan, and keep the back windows closed so you "
     "stay a dark shape the animals can't see."),
    (r"\bcoolers?\b[^?]*\b(?:won'?t|doesn'?t|can'?t|not) (?:keep|hold)\w* (?:ice|cold)\b|\bice\b[^?]*\bmelt\w* (?:too )?fast\b",
     "A cooler that won't keep ice: chill it the night before with a sacrificial bag of ice, use block ice (lasts "
     "far longer than cubes), put everything in cold, and fill the empty space. Keep it shut, in the shade, off hot "
     "ground, with a towel over it; drain meltwater only if the meat's bagged (cold water keeps it cold). A "
     "frozen jug for game keeps meat dry."),
)


DEEP_COLD = (  # sweep 393: ice fishing and the woods in deep cold (each went to the model), checked just after
    # HUNT_THREE[:2]
    # sweep 431: on the ice (each went to the model); a live "the ice is cracking under me" stays the shelter floor's
    # sweep 435: the chainsaw and firewood (each went to the model)
    (r"\b(?:chaps|chainsaw pants|saw pants|protective pants)\b[^?]*\b(?:chain ?saw|saw|wear|buy|need)\b|\bwhat (?:should i wear|gear)\b[^?]*\bchain ?saw\b",
     "Chainsaw chaps: UL-rated or ASTM F1897 chaps (or saw pants) whose layers of long fibers jam the sprocket when "
     "the chain cuts in. Get them long enough to cover from the belt to 2 in above the ankle, and replace them once "
     "cut through, since the fibers are spent. With them: a helmet with face screen and ear muffs, steel-toed or "
     "cut-resistant boots, and gloves."),
    (r"\bhow long\b[^?]*\b(?:firewood|wood|logs?|splits?|rounds?)\b[^?]*\bcut\b|\bwhat length\b[^?]*\b(?:firewood|logs?|wood)\b",
     "Firewood length: 16 inches is the standard, and fits most stoves and fireplaces. Measure your firebox and cut "
     "about 3 inches shorter than its depth, so a split goes in at an angle and clears the door. A notched stick or a "
     "mark on the saw bar keeps each round the same; a face cord is a stack 4 ft high and 8 ft long of one row."),
    (r"^(?![^?]*\b(?:glue|stain|paint|finish|poly\w*|epoxy|caulk)\b)(?:[^?]*\b(?:cut|cutting|split\w*)\b[^?]*\b(?:fire)?wood\b|"
     r"[^?]*\b(?:run|use|start)\w*\b[^?]*\b(?:chain ?saw|log splitter|splitter)\b)[^?]*\b(?:below zero|subzero|sub-zero|in the cold|freezing|minus)\b",
     "Cutting below zero: frozen wood splits easily (often better than in summer), but the cold is hard on you and "
     "the saw. Warm the saw up a minute before cutting, use winter bar oil, and expect a dull chain sooner on frozen "
     "wood. Steel gets brittle, so don't strike a frozen axe or wedge hard on steel. Watch for ice under the snow, "
     "keep dry gloves handy, and stop before you're tired: most accidents come at the end of the day."),
    (r"^(?![^?]*\b(?:i'?m|we'?re|i am|we are|just|he|she|they|someone|my \w+) (?:fell|fall(?:ing)?|went|is going|are going|broke) through\b)"
     r"[^?]*\b(?:what (?:to|do|should)|how (?:do|to|can)|if)\b[^?]*\b(?:fall|go|break) through (?:the )?ice\b",
     "If you go through the ice: the cold shock makes you gasp for about a minute, so keep your head up and get your "
     "breathing under control. Turn back toward the way you came, where the ice held you. Get your arms up on the ice, "
     "drive the ice picks in (wear them round your neck), kick your legs flat behind you and pull yourself up onto it, "
     "then roll away, don't stand, until you're well back on thick ice. Then get to warmth and dry clothes fast. Never "
     "go out alone; if someone else goes in, reach or throw a rope from shore, don't run out to them."),
    (r"\b(?:gray|grey|white|black|dark|clear|slushy|honeycomb\w*|candled) ice\b[^?]*\b(?:safe|strong|ok|good|bad|mean)\b|\bwhat (?:color|colour) ice\b",
     "Ice by its look: clear blue or black ice is the strongest. White, snowy ice is about half as strong, so double the "
     "thickness rules. Gray ice means water in it, from a thaw or rain, and isn't safe at any thickness. Slushy, "
     "honeycombed or \"candled\" spring ice, ice near moving water, inlets, docks, reeds or pressure cracks are weak. "
     "Check every few steps with a spud bar."),
    (r"\bwhat(?:'s| is) a tip[- ]?ups?\b|\btip[- ]?ups?\b[^?]*\b(?:how|work|set|use)\b",
     "A tip-up: a frame that sits over an ice hole with a reel of line under the water and a flag on a spring above. "
     "Set a live minnow a foot or two off the bottom, bend the flag down under its trigger, and when a fish takes the "
     "bait and runs, the flag pops up. Walk over, let it run a moment, then set the hook by hand. Good for pike, "
     "walleye and bass; check your state's limit on how many lines you can fish."),
    (r"\b(?:keep|stop)\w*\b[^?]*\b(?:ice )?holes?\b[^?]*\bfreez\w*\b|\b(?:ice )?holes?\b[^?]*\bkeeps? freezing\b",
     "Keeping an ice hole open: skim it often with a slotted skimmer, before the skin thickens. Pack slush or snow "
     "around the rim (it insulates), cover tip-up holes with an insulated hole cover, and fish out of the wind or in a "
     "shelter, where a small heater keeps holes open. A spoon of vegetable oil on the water slows the freeze but "
     "fouls the line."),
    (r"\b(?:best|what) time(?: of day)?\b[^?]*\bice fish\w*\b|\bice fish\w*\b[^?]*\b(?:best time|time of day)\b",
     "Best time to ice fish: the first and last hour or two of daylight, when fish move to feed, especially for walleye "
     "(dusk into dark) and perch and panfish (morning). Midday can be good on cloudy days. The bite is often best "
     "early in the ice season and again just before ice-out, and slows in the dead of winter; a falling barometer "
     "before a storm tends to turn fish on."),
    (r"\bhow deep\b[^?]*\b(?:perch|crappie|bluegill|panfish|walleye|pike)\b[^?]*\b(?:winter|ice)\b|\b(?:perch|crappie|bluegill|panfish|walleye)\b[^?]*\b(?:winter|ice)\b[^?]*\bhow deep\b",
     "How deep in winter: perch stay near the bottom, often 15 to 30 ft over soft mud flats; fish your bait just off "
     "the bottom. Bluegill and crappie suspend: start a few feet under the ice over deeper water near weed edges and "
     "work down. Walleye hug the bottom along drop-offs at dawn and dusk. A flasher or fish finder shows where they "
     "are; otherwise drill several holes at different depths and move until you find them."),
    (r"\bhow long\b[^?]*\b(?:keep|last|good)\b[^?]*\bfish\b[^?]*\bon ice\b|\b(?:fish|catch)\b[^?]*\bon ice\b[^?]*\bhow long\b",
     "Keeping a catch: whole fish kept just above freezing, gutted and on ice, stay good about 1 to 2 days; cleaned "
     "fillets, 1 to 2 days in the fridge. Out on the ice in winter they keep themselves cold, but don't let them "
     "freeze and thaw over and over. To freeze, wrap fillets tightly or freeze them in water in a bag: lean fish like "
     "perch and walleye keep 6 to 8 months, oily fish 2 to 3."),
    # sweep 413: the wood stove (each went to the model)
    (r"\b(?:stove ?top|stove|wood ?stove|stove ?pipe|flue)\b[^?]*\b(?:temp\w*|thermometer)\b(?![^?]*\b(?:room|house|outside)\b)|\bhow hot\b[^?]*\b(?:wood ?stove|stove ?top|stove)\b[^?]*\b(?:get|run|be|burn)\b",
     "A wood stove's temperatures, on a magnetic stove-top thermometer: under about 250 F is too cool (smoke and "
     "creosote), 250 to 475 F the best burn, over about 600 F too hot, so close the air down. On a single-wall stove "
     "pipe read about half again lower than the stovetop; a probe thermometer in double-wall pipe reads the flue gas, "
     "with its own marked range. A glowing stove or pipe is overfired: air shut, no more wood."),
    (r"\b(?:chimney|flue)\b[^?]*\b(?:had|there was|after)\b[^?]*\bfire\b|\bafter (?:a |the )?chimney fire\b",
     "After a chimney fire: if it's still roaring, there are flames or sparks from the top, or the pipe or a wall is "
     "hot, get everyone out and call the fire department. Once it's out: don't light the stove again until a chimney "
     "sweep or inspector has looked inside. A chimney fire cracks flue tiles and warps liners, and the next fire can "
     "get into the walls. Feel the walls and the attic around the chimney for heat for the next few hours, and keep "
     "the smoke and carbon monoxide alarms working."),
    (r"\bwhat (?:do|should) (?:i|we) (?:need|bring|take)\b[^?]*\bice fish\w*\b|\bice fishing (?:gear|equipment|kit|supplies)\b",
     "Ice fishing gear: an auger (hand, gas or battery) and a skimmer to clear the slush; a short jigging rod and "
     "a tip-up or two; small jigs and spoons, bait, and a bucket to sit on and carry it in. Safety first: ice picks "
     "around your neck, a spud bar to test ahead, a rope, a phone in a dry bag, and someone who knows where you went. "
     "Warmth: insulated boots, layers, a windbreak or a shelter, hand warmers and a thermos."),
    (r"\b(?:bait|lure|jig)s?\b[^?]*\bice fish\w*\b|\bice fish\w*\b[^?]*\b(?:bait|lures?|jigs?)\b",
     "Ice fishing bait: live minnows on a tip-up for pike, walleye and bass; waxworms, spikes (maggots) or mousies on "
     "a small jig for panfish (bluegill, crappie, perch); a jigging spoon tipped with a minnow head for walleye and "
     "perch. Fish are slow in cold water: small baits and gentle jigging, with pauses. Check your state's rules on live "
     "bait and moving minnows between waters."),
    (r"\b(?:drill\w*|cut\w*|make|auger)\b[^?]*\b(?:ice )?holes?\b[^?]*\bice\b|\b(?:drill\w*|cut\w*)\b[^?]*\bice holes?\b|\bauger\b[^?]*\bice\b",
     "Drilling an ice hole: check the ice first (4 in of clear ice at least, tested with a spud bar as you walk). "
     "Stand the auger straight up, lean your weight on it and turn steadily (or let a power auger do the work), and "
     "pull it up a few times to clear the chips. Lift it out slowly as it breaks through so it doesn't drop, skim out "
     "the slush, and keep the blade guard on between holes. Mark or fill old holes so no one steps in."),
    (r"\b(?:hik\w*|walk\w*|snowshoe\w*)\b[^?]*\b(?:in the snow|in winter|winter|snowy)\b|\bwinter hik\w*\b",
     "Hiking in snow: yes, with more margin. Days are short: start early and turn back by midday. Layers you can "
     "shed before sweating, waterproof boots with gaiters, microspikes or snowshoes for the trail, and extra warm "
     "clothes, food, water kept from freezing (bottle upside down in a pack), a headlamp and a map, since snow hides "
     "trails. Tell someone your route and return time; avoid steep open slopes after a storm (avalanches)."),
)


def woods_rule(context, words: str = "") -> Optional[str]:
    """Pure logic. The woods' or the hunt's rule of thumb his words ask about (`FALL_WOODS`, getting the firewood in and splitting kindling, first, then `SUGARBUSH`, maple sap and nuts (sweep 401's first: taps a tree takes, the tap hole, drinking sap
    and when syrup is done; cloudy sap keeps the keeping answer), then `NAV`, finding your way and being found, then `TREEWORK`, felling and bucking, then
    `FISH`, fishing and trapping, then `KNOTS`, knots and rope, first, then `RULES`, then `CAMP`, camping and hiking,
    then `HUNT_TWO`, hunting and fishing troubles said as they are (sweep 130: bait stolen, fish lost, finding deer,
    being seen, sighting in, a fogged scope, a miss, a deer that ran, a wobbly stand, buck fever, turkeys, rabbits,
    rusty hooks, thin ice, empty traps, a bow's sight, arrows that wobble, a license), then `HUNT_THREE[2:]` (muddy
    fish, a deer stand wobbling, decoys, a slipping reel, snagging hooks, a deer hung too long, hair on the meat, bones
    in fillets, warbles, a lump on a deer, a hot blind, a cooler: sweep 162; its dry smoked fish and a rabbit's spotted
    liver, a tularemia warning, first of all; `DEEP_COLD` (the wood stove's temperatures and after a chimney fire first: sweep 413), ice fishing gear, bait and holes and hiking in snow, just after
    those: sweep 393), the first that matches; a row
    with no answer, like identifying a mushroom, stops, leaving it to the model's caution), or None."""
    said = str(words or "")
    for pattern, answer in HUNT_THREE[:2] + DEEP_COLD + FALL_WOODS + SUGARBUSH + NAV + TREEWORK + FISH + KNOTS + RULES + CAMP + HUNT_TWO + HUNT_THREE[2:]:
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
