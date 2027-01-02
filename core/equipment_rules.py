"""
core.equipment_rules
======================

The homestead's machines, in code (an equipment sweep, 2026-12-02: each went to the model). A winter sweep
(2026-12-13) put `WINTER_GEAR` ahead of all, and a spring sweep (2026-12-13) `SPRING_GEAR` (a mower, tiller or camper out of storage) ahead of that: a camper, a boat, a car battery in the cold, a generator. A bicycle and cart sweep
(2026-12-12) put `BIKE` first: a flat, a patched tube, a tire on the rim, a valve, tire pressure, brakes adjusted,
squeaking and their pads (each ending with a test before riding, `_BRAKE_TEST`), a derailleur, a chain's care, wear and
replacing, truing, spokes, a bent rim, seat height, a bike's size, squeaks, a tool kit, a trailer, groceries, a lock,
winter storage and snow; a wheelbarrow's tire, rust, handle and loading, a garden cart, a cart's bearing and a wagon
wheel. Each bike row needs a bike in the words, so a chainsaw's chain keeps its own. `equipment_rule` answers by
what his words ask (`RULES`, each needing its subject, safety first where a machine can hurt): a tractor's size for the
acres and its attachments, a brush hog's horsepower, PTO horsepower, a 3-point hitch's lift, greasing, a diesel's
white smoke and cold starts, gas against diesel, bleeding a diesel's fuel, storing a mower for winter, sharpening a
mower blade, bar oil, checking transmission fluid, a check engine light, changing oil, changing a serpentine belt, a
tractor tire, and a hydraulic leak. A shop sweep (2026-12-11) added diesel gelling, the two-stroke mix, hydraulic
fluid, a PTO shear pin, fuel stabilizer, chain tension, a pull cord, a small engine's smoke, spark plugs, a dead
tractor battery, tractor grease, a wheelbarrow's flat, sharpening a shovel, and an axe handle. A hand tools sweep (2026-12-12)
added `TOOLCARE`, after `RIGGING`: a plane iron, pruners, whetstones and angles, stropping, a scythe, an axe head, a shovel
handle, a loose hammer head, a hand saw, a drawknife, froe, shaving horse and spokeshave, a homestead's hand tools,
storing and oiling them, a bench grinder, and files. A shop sweep two (same
day) added, first: a generator's safety, a tractor's hydraulic fluid and safety, what a PTO is, hooking up and
sharpening a brush hog, a riding mower's tire, a tractor tire's patch, a surging engine, smoke by its color and a block
heater; the gas-oil mix by its everyday words. An equipment sweep two (same day, ahead of all) added a three-point
hitch, a bush hog's height, a loader, a box blade, a rear blade, tilling, a disc harrow, plowing, cleaning a
carburetor, restringing a trimmer, a log splitter that won't split and its size, a snowblower starting and not
throwing, and ethanol-free gas. A tractor sweep (2026-12-13) added `TRACTORS`, checked last (hitch categories, 2WD
or 4WD, a loader, first implements, rollovers, ROPS and seatbelts, hills, hydrostatic drive, winter storage, brands,
tires and ballast, snow, augers, plowing depth, subsoiling, trailers, speed, the road, the hydraulic filter), and
hooking up an implement ahead of what a three-point hitch is.
A small engine sweep (2026-12-12) puts `ENGINE` first: a chainsaw's carburetor, a mower's oil, an air filter, a fuel
line, an engine that starts then dies, a primer bulb, compression, a flooded engine, a riding mower's belt, one that
won't move, jumping one, its deck height, a log splitter's and a snowblower's upkeep, tiller tines, a generator's oil
and monthly run, two-stroke against four-stroke, and a leaking carburetor. A fortieth mixed sweep (2026-12-15) put at
its head a stuck pull cord, a small engine running rough, dying when hot or hard to start, old gas and a dull brush
cutter blade.
The same sweep's knots and rigging round adds `RIGGING` after it: a ratchet strap, a come-along, pulleys, mechanical
advantage, moving something heavy alone, a chain binder, chain grades, a carabiner, a winch and a tarp tied down.

The usual practice, said as such; the machine's own manual and a dealer come first. Intervals are
core/maintenance_said's. Read only.
"""

from __future__ import annotations

import re
from typing import Optional

from core.logger import get_logger

log = get_logger(__name__)

# (what his words ask, the answer), checked in order, the dangerous first; each needs its subject
# Small engines, checked first (a small engine sweep, 2026-12-12: 20 of 40 went to the model). Each starts safe: the
# engine off and the spark plug wire off before hands go near a blade, belt or chain.
# Bicycles, carts and wheelbarrows (a bicycle and cart sweep, 2026-12-12: 37 of 40 went to the model); checked first.
# A bike's brakes are its safety: each brake answer ends with a test before riding (`_BRAKE_TEST`).
_BRAKE_TEST = " Squeeze both levers hard and push the bike forward before you ride: the wheels must lock and the levers stop short of the bars."
BIKE = (
    (r"\bpatch\w*\b[^?]*\b(?:bike|bicycle) (?:inner )?tubes?\b|\bpatch\w*\b[^?]*\binner tubes?\b",
     "Patching a tube: pump it up and find the hole by listening, or by holding it under water and watching for "
     "bubbles. Rough the rubber around it with sandpaper, spread a thin layer of patch glue a bit wider than the "
     "patch, wait until it goes dull (a few minutes), press the patch on hard and hold it for a minute. Feel inside "
     "the tire for the thorn or glass that made the hole before you put it back."),
    # sweep 496: a bike chain's tension, a rusty chain, a loose kickstand (the model's)
    (r"\b(?:tight|tension\w*|loose|slack)\b[^?]*\b(?:bike|bicycle)(?:'s)? chain\b|\b(?:bike|bicycle)(?:'s)? chain\b[^?]*\b(?:tight|tension\w*|slack|loose)\b",
     "A bike chain's tension: a bike with gears (a derailleur) sets it itself, so there's nothing to tighten; a "
     "saggy chain there means the derailleur spring or a worn chain. A single-speed or a coaster-brake bike: about "
     "1/2 inch of up-and-down play at the middle of the chain. Loosen the rear axle nuts, slide the wheel back until "
     "it's right and the wheel sits straight, and tighten the nuts firmly."),
    (r"\b(?:bike|bicycle)(?:'s)? chain\b[^?]*\brust\w*\b|\brust\w*\b[^?]*\b(?:bike|bicycle)(?:'s)? chain\b",
     "A rusty bike chain: surface rust cleans up. Scrub it with a rag and degreaser (or a stiff brush and dish soap), "
     "work the stiff links loose by bending them, dry it, and oil each roller, then wipe off the extra. Pitted, "
     "orange all through, links that stay stiff or a chain that skips: replace it, about $15 to $30, and it's worth "
     "checking the cogs too. Keep the bike out of the rain after."),
    (r"\bkickstand\b[^?]*\b(?:loose|wobbl\w*|won'?t (?:stay|hold)|falls?|keeps falling)\b",
     "A loose kickstand: most bolt on near the back wheel with one bolt through a plate, or two at the rear axle. "
     "Tighten that bolt firmly with a hex key or wrench (thread locker if it keeps working loose). A bike that falls "
     "over with it tight: the leg is too long or bent for that bike; most cut down or adjust to length."),
    # sweep 511: tires (the model's; an inner tube and a wheelbarrow's are older rows'): a bead, sealant, a sidewall, cracking
    (r"\b(?:seat|reseat|set)\w*\b[^?]*\btire beads?\b|\b(?:seat|reseat)\w*\b[^?]*\bbeads?\b[^?]*\b(?:tire|rim)\b|"
     r"\b(?:tire )?beads?\b[^?]*\b(?:won'?t|didn'?t|not) (?:seat|seal)\b[^?]*\b(?:tire|rim)?\b(?![^?]*\bweld)",
     "Seating a tire bead: soap the bead and the rim (dish soap and water), take the valve core out so air rushes in "
     "fast, and center the tire on the rim. A ratchet strap around the tread squeezes the beads out toward the rim; "
     "air it up, and loosen the strap as they pop on. Never over the tire's rated pressure (on its sidewall), and "
     "stand to the side; never use a flammable spray and a flame to seat one."),
    (r"\btire slime\b|\bslime\b[^?]*\btires?\b|\btire sealant\b|^\s*(?:what(?:'s| is)|does) slime(?: work)?\s*[?.!]*\s*$",
     "Tire sealant (Slime and the like): a liquid squirted in through the valve that seals small punctures from the "
     "inside as the tire turns. Good for wheelbarrows, mowers, ATVs and bikes, and for slow leaks at the bead; it won't "
     "fix a sidewall cut or a big hole. On car and truck tires it's a roadside stopgap only: tell the shop, since it "
     "makes a proper plug messy."),
    (r"\b(?:patch|plug|fix|repair)\w*\b[^?]*\bsidewalls?\b|\bsidewalls?\b[^?]*\b(?:patch|plug|cut|bulge|bubble|hole|damage)\w*\b",
     "A sidewall can't be safely patched or plugged on a car or truck tire: it flexes too much, and a damaged one can "
     "blow out at speed. A cut, a bulge or a bubble in the sidewall means a new tire; put the spare on now. On a "
     "wheelbarrow or lawn tire, a tube inside is fine."),
    (r"\btires?\b[^?]*\b(?:cracking|cracked|cracks|dry ?rot\w*|weather cracked)\b",
     "Cracked tires (dry rot) come from age and sun more than miles: tires age out at about 6 years whatever the "
     "tread (the date is the last four digits of the DOT code, week then year). Fine surface crazing is cosmetic; "
     "cracks you can fit a fingernail into, or any in the grooves or at the sidewall, mean replacing the tire, "
     "especially on a trailer or a truck that sits. Covers and parking out of the sun slow it."),
    (r"\b(?:fix|repair)\w*\b[^?]*\bflat\b[^?]*\b(?:bike|bicycle)\b|\b(?:bike|bicycle)\b[^?]*\bflat\b",
     "A flat bike tire: open the brake if it's a rim brake, take the wheel off (quick release or the axle nuts; "
     "shift to the smallest gear first on a back wheel), and lever one side of the tire off the rim with two tire "
     "levers. Pull the tube out, pump it up and find the hole (ask \"how do I patch a bike tube?\"), or fit a new "
     "tube. Run your fingers carefully round the inside of the tire for the thorn or glass, put a little air in the "
     "tube so it holds its shape, tuck it in, push the tire back on with your thumbs, and pump it to the pressure "
     "printed on the tire's side."),
    (r"\b(?:put|get|fit|mount)\w*\b[^?]*\btire\b[^?]*\b(?:back )?on\b[^?]*\brim\b",
     "Getting a tire back on the rim: start opposite the valve and push the bead on with your thumbs, working both "
     "ways toward the valve. Squeeze the beads already on into the rim's deep middle channel all the way round: that "
     "gives the slack for the last tight part. Push the valve up into the tire so the tube isn't pinched, and roll "
     "the last bit on with the heels of your hands. Use a lever only if you must, and gently, or it pinches the tube."),
    (r"\b(?:fix|repair|replace)\w*\b[^?]*\b(?:bike |bicycle )?(?:tire|tube) valve\b",
     "A leaking valve: on a Schrader valve (like a car's), tighten the core with a valve core tool, or swap the "
     "core; on a Presta (the thin one), make sure the little nut at the top is screwed closed after pumping. A valve "
     "torn at its base can't be fixed: the tube needs replacing. Bent valves usually come from riding soft, so keep "
     "the tires pumped."),
    (r"\b(?:how much|what) (?:air|pressure|psi)\b[^?]*\b(?:bike|bicycle)\b",
     "Bike tire pressure: the range is printed on the tire's side. Roughly, road tires 80 to 110 psi, hybrid and "
     "city tires 50 to 70, mountain bike tires 25 to 35, fat tires 8 to 15. Go toward the low end for comfort, grip "
     "and soft ground, and the high end for heavy loads and smooth roads. Check them weekly: tubes lose air slowly."),
    (r"\breplac\w*\b[^?]*\b(?:bike|bicycle) brake pads?\b",
     "New brake pads: rim brake pads come off with an Allen key; fit the new ones so they meet the rim squarely, "
     "fully on the braking surface and never touching the tire, with the front of the pad a hair closer to the rim "
     "than the back (toe-in) so it doesn't squeal. Disc brake pads slide out of the caliper after the wheel and the "
     "retaining pin come out; keep oil and fingers off them." + _BRAKE_TEST),
    (r"\b(?:bike|bicycle)\b[^?]*\bbrakes?\b[^?]*\b(?:squeak|squeal)\w*\b|\b(?:squeak|squeal)\w*\b[^?]*\b(?:bike|bicycle)\b[^?]*\bbrakes?\b",
     "Squeaky bike brakes: on rim brakes, clean the rims and pads with rubbing alcohol, sand the glazed shine off the "
     "pads, and toe them in (the front edge touching first). On disc brakes, oil on the rotor or pads is the usual "
     "cause: clean the rotor with rubbing alcohol, and replace pads that got oil on them. Never oil a squeaky "
     "brake." + _BRAKE_TEST),
    (r"\badjust\w*\b[^?]*\b(?:bike|bicycle) brakes?\b",
     "Adjusting bike brakes: if the lever pulls nearly to the bar, turn the barrel adjuster at the lever (or the "
     "caliper) out a turn or two to take up the cable; if that isn't enough, loosen the cable's pinch bolt, pull it "
     "tighter and retighten. Center the pads so both hit the rim at once and sit about 1 to 2 mm from it. Frayed "
     "cable or worn pads get replaced, not adjusted." + _BRAKE_TEST),
    (r"\badjust\w*\b[^?]*\bderailleur\b|\b(?:bike|bicycle) (?:gears?|shifting)\b[^?]*\b(?:skip\w*|slip\w*|won'?t shift)\b|"
     r"\badjust\w*\b[^?]*\b(?:bike|bicycle) (?:gears?|shifting)\b|\b(?:bike|bicycle) chain\b[^?]*\bskip\w*\b",
     "Adjusting a rear derailleur: shift to the smallest cog. If it's skipping or slow to climb to bigger cogs, turn "
     "the barrel adjuster (where the cable enters the derailleur, or at the shifter) a quarter turn counterclockwise "
     "at a time, shifting up and down between turns, until each click moves one cog cleanly. If it's slow coming "
     "back down, turn it clockwise. The two small limit screws (H and L) stop it throwing the chain off either end; "
     "set those only if it does. A bent hanger makes it all wrong, and a bike shop can straighten it."),
    (r"\b(?:bike|bicycle) chain\b[^?]*\b(?:keep\w* )?(?:fall\w*|com\w*) off\b",
     "A chain that falls off: on the front, the front derailleur's limit screws need setting; on the back, the rear "
     "derailleur's (ask \"how do I adjust a bike derailleur?\"). Other causes: a worn or stretched chain, a stiff "
     "link (turn the cranks backward and watch for one that jumps), a bent chainring tooth, or a chain too long. "
     "Check the chain's wear first."),
    (r"\b(?:clean|degrease)\w*\b[^?]*\b(?:bike|bicycle) chain\b",
     "Cleaning a bike chain: wipe it with a rag while turning the cranks backward. For a dirty one, scrub it with "
     "a brush and degreaser (or hot soapy water), rinse, and dry it completely. Then oil it: one drop on each roller, "
     "turn the cranks a few times, and wipe off what's left on the outside; oil belongs inside the rollers, and oil on "
     "the outside only gathers grit."),
    (r"\b(?:oil|lube|lubricate)\b[^?]*\b(?:bike|bicycle) chain\b",
     "Oil a bike chain every 100 to 200 miles, after any ride in the rain, or when it squeaks or looks dry. Use bike "
     "chain lube (wet lube for rain and mud, dry lube for dust), not WD-40, which cleans but doesn't last. One drop "
     "per roller, turn the cranks, and wipe off the extra."),
    (r"\b(?:worn|stretch\w*|wear)\b[^?]*\b(?:bike|bicycle) chain\b|\b(?:bike|bicycle) chain\b[^?]*\b(?:worn|stretch\w*)\b"
     r"|\b(?:how often|when)\b[^?]*\breplac\w*\b[^?]*\b(?:bike|bicycle) chain\b",  # how often: sweep 575
     "Checking chain wear: a chain checker tool is easiest; at 0.5% (on 11 and 12 speed) or 0.75% (on fewer gears) "
     "it's due, often every 2,000 to 3,000 miles. With a ruler: 12 links should measure 12 inches pin to pin; at 12 1/16 in, replace it. Replacing a "
     "chain in time saves the cogs and chainrings; leave it too long and they wear with it and skip on a new chain."),
    (r"\breplac\w*\b[^?]*\b(?:bike|bicycle) chain\b",
     "Replacing a bike chain: buy one for your number of gears (8, 9, 10, 11 or 12 speed). Break the old one with a "
     "chain tool or open its quick link, and count its links, or size the new one by wrapping it round the biggest "
     "cog and biggest chainring plus one inch. Thread it through the derailleur the same way the old one ran, and "
     "join it with the quick link or the tool's joining pin. Check no link is stiff."),
    (r"\btrue\w*\b[^?]*\b(?:bike |bicycle )?wheel\b|\b(?:bike|bicycle) wheel\b[^?]*\b(?:wobbl\w*|out of true)\b",
     "Truing a wheel: flip the bike over and spin the wheel, watching where the rim wobbles past a brake pad or a "
     "zip tie on the frame. Where it swings to the left, tighten (a quarter turn) the spokes there going to the right "
     "side of the hub and loosen the left ones a quarter turn; and the other way round. Small turns, and check again "
     "after each. A spoke wrench that fits is the one tool; a rim with a kink can't be trued."),
    (r"\b(?:broken|snapped|replac\w*|fix\w*)\b[^?]*\b(?:bike |bicycle )?spokes?\b",
     "A broken spoke: get one the same length (measure an old one or count the shop chart), thread it through the "
     "hub's hole the same way as its neighbors, weave it over and under the crossing spokes like the others, and "
     "screw it into the nipple. Tighten until it feels like its neighbors, then true the wheel. Back-wheel spokes "
     "on the gear side need the cassette off, which takes a tool."),
    (r"\b(?:bent|dented|taco\w*)\b[^?]*\b(?:bike|bicycle) (?:rim|wheel)\b",
     "A bent rim: a small wobble trues out with the spokes (ask \"how do I true a bike wheel?\"). A rim that's "
     "dented on the braking edge, cracked, or folded (tacoed) is done: it can fail under you, so replace the rim or "
     "the wheel. A badly tacoed wheel can sometimes be pushed back by hand, but only to get home slowly."),
    (r"\b(?:raise|lower|adjust)\w*\b[^?]*\b(?:bike|bicycle) (?:seat|saddle)\b|\b(?:bike|bicycle) (?:seat|saddle) is too (?:low|high)\b"  # too low: sweep 496
     r"|\bhow (?:high|tall|low)\b[^?]*\b(?:bike|bicycle) (?:seat|saddle)\b",  # how high: sweep 575
     "Seat height: loosen the seat post clamp, set it so that with your heel on the pedal at the bottom of the "
     "stroke your leg is straight; riding on the ball of your foot, that leaves a slight bend. Keep the post's "
     "minimum insert line hidden in the frame, line the seat up straight, and tighten the clamp."),
    (r"\bwhat size\b[^?]*\b(?:bike|bicycle)\b|\b(?:bike|bicycle)\b[^?]*\bsize\b",
     "Bike size goes by your height and inseam: roughly, 5'0\" to 5'4\" small (frame 13 to 15 in on mountain bikes, "
     "48 to 51 cm on road bikes), 5'4\" to 5'9\" medium (15 to 17 in, 52 to 55 cm), 5'9\" to 6'1\" large (17 to 19 in, "
     "56 to 58 cm), over 6'1\" extra large. Stand over it: an inch or two of clearance on a road bike, two or three on "
     "a mountain bike. The maker's size chart comes first, and a test ride beats any chart."),
    (r"\b(?:squeak\w*|creak\w*|click\w*)\b[^?]*\b(?:bike|bicycle)\b|\b(?:bike|bicycle)\b[^?]*\b(?:squeak\w*|creak\w*|click\w*)\b",
     "A squeaky or creaky bike: oil the chain first (that's the usual squeak). Then a drop of oil at the brake and "
     "derailleur pivots, and check the pedals are tight and the seat post and its clamp are clean and greased. A "
     "creak only when you push hard on the pedals is usually the pedals, the crank bolts or the bottom bracket. A "
     "squeak when braking is the brakes (ask \"why do my bike brakes squeak?\"), and those never get oil."),
    (r"\bwhat tools\b[^?]*\b(?:fix|repair|work on)\b[^?]*\b(?:bike|bicycle)s?\b|\b(?:bike|bicycle) (?:repair )?tools?\b",
     "A home bike kit: a floor pump with a gauge, tire levers, a patch kit and a spare tube, a set of Allen keys (4, "
     "5 and 6 mm do most), a 15 mm wrench for axle nuts and pedals, a chain tool and a quick link, chain lube and "
     "rags, a spoke wrench, and a Phillips screwdriver for the derailleur screws. A multi-tool and a mini pump go on "
     "the bike."),
    (r"\b(?:make|build)\w*\b[^?]*\b(?:bike|bicycle) trailer\b",
     "A bike trailer: a frame of steel tube or square tube (or wood for a light one) about 2 by 3 ft, two "
     "bike wheels on a straight axle or stub axles, and a hitch arm that clamps low to the bike's back axle or "
     "chainstay with a joint that swivels both ways (a universal joint or a rubber hitch). Keep the load low and over "
     "the axle, the hitch arm long enough that the trailer clears the back wheel on turns, and a flag and lights on "
     "it. Brakes on the bike matter more with weight behind."),
    (r"\bhow much\b[^?]*\b(?:bike|bicycle) trailer\b[^?]*\b(?:carry|hold|pull|haul)\b",
     "A bike trailer: most store-bought cargo trailers are rated 70 to 100 lb, heavy-duty ones 150 to 300 lb. The "
     "limit is the trailer's rating and your brakes, not your legs: on hills and downgrades, keep it under what you "
     "can stop. Go slow on the first loaded ride."),
    (r"\b(?:carry|haul)\w*\b[^?]*\b(?:groceries|shopping|loads?|cargo)\b[^?]*\b(?:bike|bicycle)\b",
     "Carrying groceries on a bike: a rear rack with panniers (bags that clip on the sides) carries the most and "
     "rides best, keeping the weight low; a front basket is handy for light things; a backpack works but tires your "
     "back. Heavy items go at the bottom, the load balanced both sides, nothing hanging near the wheels. A trailer "
     "takes a big shop."),
    (r"\block\w*\b[^?]*\b(?:bike|bicycle)\b|\b(?:bike|bicycle)\b[^?]*\b(?:stolen|theft)\b",
     "Locking a bike: a solid U-lock through the frame and the back wheel to something fixed that can't be lifted "
     "over or cut (not a sign post that unbolts), with a cable through the front wheel. Lock it where people pass, "
     "keep the lock off the ground, and take lights and the seat if they come off quickly. Write down the frame's "
     "serial number (under the pedals) and keep a photo."),
    (r"\bstor\w*\b[^?]*\b(?:bike|bicycle)\b[^?]*\bwinter\b|\bwinter\w*\b[^?]*\b(?:bike|bicycle)\b",
     "Storing a bike for winter: clean it, dry it and oil the chain, pump the tires up, and keep it indoors, dry and "
     "out of the sun, hanging or with the tires off the floor so they don't flat-spot. Shift to the smallest cogs to "
     "ease the cables. In spring, pump the tires, check the brakes and oil the chain again."),
    (r"\b(?:ride|riding|cycl\w*)\b[^?]*\b(?:snow|ice|icy)\b",
     "Riding in snow: wider tires let down to their low pressure, or studded tires for ice; slow down, brake early "
     "and gently with both brakes, and don't lean into turns. Lights front and back and bright clothing, because the "
     "days are short and drivers don't expect bikes. Clean the salt off the chain and oil it after each ride. On "
     "glare ice, walk it."),
    # wheelbarrows and carts
    (r"\bwheelbarrow\b[^?]*\b(?:won'?t hold|keeps? (?:going|losing)|los\w* air|leak\w*)\b|\bwon'?t\b[^?]*\bwheelbarrow\b[^?]*\bhold air\b",
     "A wheelbarrow tire that won't hold air: if it's tubeless, the bead is usually leaking where it meets the rim. "
     "Clean the rim, wire-brush the rust, and reseat the bead (a strap round the tire squeezes the bead out to the "
     "rim while you pump). A slow leak takes tire sealant through the valve. If it has a tube, the tube's holed: "
     "patch or replace it. Cracked, dry rubber means a new tire or a flat-free one."),
    (r"\breplac\w*\b[^?]*\bwheelbarrow\b[^?]*\b(?:tire|wheel)\b",
     "A new wheelbarrow tire: measure the old one (the size is on its side, like 4.80/4.00-8) and the axle's "
     "length and diameter. Unbolt the axle brackets from under the tray, slide the old wheel off the axle, and fit the "
     "new one with its spacers in the same order. A complete wheel with its own bearings and axle is the easiest "
     "swap."),
    (r"\bflat[- ]free\b|\bsolid\b[^?]*\bwheelbarrow\b[^?]*\btire\b",
     "A flat-free wheelbarrow tire (solid foam) never goes flat, which on a homestead with thorns and nails is worth "
     "a lot. It rolls a little harder and cushions less under a heavy load than a pumped tire. For one that sits "
     "between uses and keeps going flat, a flat-free one is usually the better buy."),
    (r"\brust\w*\b[^?]*\bwheelbarrow\b|\bwheelbarrow\b[^?]*\brust\w*\b",
     "A rusty wheelbarrow: wire-brush or sand off the loose rust, wipe it clean, and coat it with a rust-converting "
     "primer, then a good outdoor enamel. Small holes take a patch of sheet metal or fiberglass and epoxy from "
     "inside. Store it tipped up or under cover so rain doesn't sit in the tray. A tray rusted through is cheaper to "
     "replace than to patch."),
    (r"\breplac\w*\b[^?]*\bwheelbarrow\b[^?]*\bhandles?\b|\bwheelbarrow handles?\b",
     "A new wheelbarrow handle: buy one the same length (wood or steel, usually 54 to 60 in), unbolt the tray, the "
     "legs and the wheel brackets from the old one, and drill the new one through the old one's holes as a pattern. "
     "Bolt it all back up, with the carriage bolts' heads up so they don't catch your hands. Seal a wooden one with "
     "linseed oil."),
    (r"\bload\w*\b[^?]*\bwheelbarrow\b",
     "Loading a wheelbarrow: put the heavy part of the load over the wheel, at the front of the tray, so the wheel "
     "carries the weight and not your arms; fill it level, never heaped at the back. Lift with your legs, back "
     "straight, and keep it balanced. On a slope, go down backwards so it can't run away, and push up straight."),
    (r"\b(?:make|build)\w*\b[^?]*\b(?:garden|yard|hand|pull) ?cart\b",
     "A garden or hand cart: a box or a frame of 2x4s and plywood about 2 by 4 ft, an axle (a length of steel rod "
     "or pipe through pillow block bearings, or two wheels with stub axles) set a little behind the middle so it "
     "balances, two bicycle or wheelbarrow wheels, and a handle or a T-bar at the front. Pneumatic wheels ride better "
     "over rough ground; flat-free ones never go flat. Seal the wood and keep it under cover."),
    (r"\bgrease\w*\b[^?]*\bbearings?\b[^?]*\b(?:cart|wagon|wheelbarrow)\b",
     "Greasing a cart's wheel bearing: if there's a grease fitting, pump wheel bearing grease in until fresh grease "
     "shows. If not, take the wheel off, clean the bearing in solvent, pack it with grease (push grease in from one "
     "side until it comes through the other), and refit it. A bearing that grinds, rattles or has play after "
     "greasing is worn: replace it."),
    (r"\b(?:fix|repair)\w*\b[^?]*\bwagon wheel\b|\bwagon wheel\b",
     "A wagon wheel: a garden wagon's plastic or steel wheel usually just needs a new wheel with the same axle size "
     "(measure the axle's diameter and the hub's width), held on by a cotter pin or a push-on cap. A wooden spoked "
     "wheel with loose spokes or a loose iron tire needs a wheelwright: soaking it only swells it for a while."),
)

ENGINE = (
    # a fortieth mixed sweep, 2026-12-15: small engines and yard machines said as they are
    (r"\bpull (?:cord|rope|start\w*)\b[^?]*\b(?:stuck|won'?t (?:pull|budge|move)|jammed|locked)\b|\b(?:can'?t|won'?t) pull (?:the|my) (?:cord|rope|starter)\b",
     "A pull cord that won't pull: pull the spark plug wire off first. On a mower, the blade is usually jammed by "
     "grass or a stick: tip it with the air filter side up and clear under the deck. The brake lever has to be held on"
     " most mowers. If it still won't turn, take the spark plug out and pull: if it turns now, oil or gas got into the"
     " cylinder (it was tipped the wrong way) and needs cranking out with the plug out. If it doesn't, the recoil is "
     "broken, or the engine is seized from running without oil: a small engine shop can tell."),
    (r"^(?![^?]*\b(?:car|truck|van|suv|diesel)\b)[^?]*\b(?:engine|mower|chain ?saw|trimmer|weed ?eater|tiller|generator|blower)\b[^?]*\b(?:runs?|running) (?:rough|bad|poorly|ragged|lumpy)\b",
     "A small engine running rough: in order, fresh gas (old gas is the usual cause), a clean or new air filter, a new"
     " spark plug gapped to the manual, the choke fully off once warm, and then the carburetor: carburetor cleaner, or"
     " the bowl off and the main jet cleared. Water in the gas makes it stumble too: drain the bowl. Still rough: a "
     "loose blade or a valve out of adjustment, which a shop sets."),
    (r"^(?=[^?]*\b(?:engine|mower|chain ?saw|trimmer|weed ?eater|tiller|generator|blower|tractor)\b)[^?]*\b(?:dies|stalls|quits|cuts out|shuts off|stops)\b[^?]*\b(?:when|once|after) (?:it )?(?:gets |is )?(?:warms? up|warm|hot)\b",
     "An engine that dies once it's hot: a failing ignition coil is the most common cause on a small engine (it sparks"
     " cold and quits hot; it restarts once it cools). Also a gas cap vent that's blocked (try it with the cap loose),"
     " old gas boiling in the carburetor, cooling fins packed with grass and dirt, or low oil on one with a low oil "
     "switch. Check the oil and clean the fins first: those are free."),
    (r"^(?![^?]*\b(?:car|truck|van|suv|diesel|tractor)\b)[^?]*\b(?:small engine|engine|mower|chain ?saw|trimmer|weed ?eater|tiller|blower|snow ?blower|pressure washer)\b[^?]*\bhard to start\b",
     "A small engine that's hard to start, in order: fresh gas (gas older than a month or two gums it), the choke on "
     "for a cold start and off for a warm one, a clean air filter, a clean spark plug with the right gap, and the "
     "primer pushed 3 to 5 times if it has one. If it starts and dies, the carburetor needs cleaning. A pull that's "
     "very easy can mean low compression. Run it dry or use stabilizer before storing it."),
    (r"\b(?:gas|gasoline|fuel)\b[^?]*\b(?:is|got|went) (?:old|stale|bad)\b|\bold (?:gas|gasoline)\b[^?]*\b(?:do|use|get rid|dispose|toss)\b|\bwhat (?:do i|to) do with (?:old|stale) (?:gas|gasoline)\b",
     "Old gas: ethanol gas starts going stale in about a month and gums carburetors in a few. A little that's only a "
     "few months old can be mixed in small amounts into a full tank of a car or truck. Gas that's dark, smells sour or"
     " varnish-like, or has water separated in it goes to your town's household hazardous waste drop-off; never down a"
     " drain or on the ground. Drain it from the machine into an approved can, outdoors, away from any flame. "
     "Stabilizer in fresh gas keeps it a year."),
    (r"\b(?:brush ?cutter|trimmer|weed ?eater|clearing saw|brush blade)\b[^?]*\bblade\b[^?]*\b(?:dull|blunt|sharpen\w*)\b|\bsharpen\w*\b[^?]*\bbrush ?cutter\b",
     "A dull brush cutter blade: engine off and the plug wire off, gloves on. Take the blade off (lock the shaft with "
     "the pin), clamp it, and file each tooth on the same angle with a flat or round file to match the tooth, the same"
     " number of strokes on each so it stays balanced. A blade with cracked or missing teeth is replaced, never used: "
     "a tooth that flies off is dangerous. Put it back on the right way round with the nut tight."),
    (r"\b(?:adjust|tune|set)\w*\b[^?]*\bchain ?saw\b[^?]*\bcarb\w*\b|\bchain ?saw\b[^?]*\bcarb\w*\b[^?]*\b(?:adjust|tun|set)\w*\b|\b(?:adjust|tune|set)\w*\b[^?]*\bcarb\w*\b[^?]*\bchain ?saw\b",
     "Adjusting a chainsaw carburetor: clean the air filter first, warm it up 3 minutes. Screws: H (high speed), L "
     "(low speed), T or LA (idle). Idle: turn T until the chain stops moving at idle but the engine runs steady. L: "
     "turn it slowly for the fastest smooth idle and a clean pickup when you hit the throttle, then back a hair rich "
     "(counterclockwise). H: best set with a tachometer to the maker's top rpm, a little rich; too lean (too high, "
     "screaming) burns up the engine. Many newer saws have limiter caps or none to turn: then it's a dealer job."),
    (r"\b(?:what|which) (?:kind of |type of )?oil\b[^?]*\b(?:mower|small engine|tiller|generator|snow ?blower|push mower)\b|"
     r"\b(?:mower|small engine)\b[^?]*\b(?:what|which) oil\b",
     "Oil for a four-stroke mower or small engine: SAE 30 for warm weather (above about 40 F) is the classic; 10W-30 "
     "works across temperatures (it may burn a little more); 5W-30 synthetic for cold starts and generators that work "
     "hard. About 15 to 20 oz for a push mower, 48 to 64 oz for a riding mower, by the manual and the dipstick. "
     "Never two-stroke oil in a four-stroke, and never straight motor oil in the gas of a two-stroke."),
    (r"\b(?:clean|replace|change)\w*\b[^?]*\bair (?:filter|cleaner)\b|\bair (?:filter|cleaner)\b[^?]*\b(?:clean|dirty)\b",
     "A small engine's air filter: a paper one, tap it on a hard surface to knock the dust out (dirt side down) and "
     "hold it to light; if you can't see light through it, or it's oily or torn, replace it (never wash paper). A "
     "foam one: wash it in warm soapy water, rinse, squeeze dry, then work in a little clean engine oil and squeeze "
     "out the extra. Check it every 25 hours, more in dust. A dirty filter makes it run rich, smoke and lose power."),
    (r"\b(?:replace|change|fix)\w*\b[^?]*\bfuel lines?\b|\bfuel lines?\b[^?]*\b(?:crack\w*|leak\w*|replace)\b",
     "Replacing a small engine's fuel line: drain or pinch off the tank, spark plug wire off, no flame near. Note how "
     "it's routed (a photo), slide the clamps back, twist the old line off, and cut the new line to the same length "
     "(the same inside diameter, usually 1/4 or 3/16 inch, rated for fuel and ethanol). Push it on fully, clamps "
     "back, and check for leaks. On a chainsaw or trimmer, the lines inside the tank are pulled out through the hole "
     "with a hooked wire, and the filter goes back on the end."),
    (r"\b(?:runs?|starts?)\b[^?]*\bthen (?:dies?|stops?|quits?|stalls?)\b|\b(?:dies|stalls|quits)\b[^?]*\bafter (?:it )?starts?\b",
     "An engine that starts then dies is almost always starved of fuel: old or stale gas, a clogged carburetor jet or "
     "fuel filter, a blocked gas cap vent (try it with the cap loose), or a choke left on or stuck. Also a dirty air "
     "filter. Fresh gas first, then clean the carburetor (ask \"how do I clean a carburetor?\")."),
    (r"\bprimer bulbs?\b",
     "A primer bulb is the soft bubble you press to push fuel into the carburetor before a cold start: usually 3 to 5 "
     "pushes, until you see fuel in it. Don't prime a warm engine. A cracked or stiff bulb that won't fill leaks air "
     "and won't prime: they're cheap to replace, matched to the carburetor."),
    (r"\b(?:check|test)\w*\b[^?]*\bcompression\b|\bcompression test\b",
     "Checking a small engine's compression: a compression gauge in the spark plug hole (plug wire grounded), "
     "throttle and choke open, pull or crank it 5 to 6 times. Most small four-strokes read about 60 to 90 psi with a "
     "compression release (some higher); two-strokes 90 to 150. Low means worn rings, a valve or a head gasket. "
     "Without a gauge: a strong pull that bounces back is good; one that pulls with no resistance is low."),
    (r"\bflood\w*\b[^?]*\b(?:engine|mower|chain ?saw|trimmer|weed ?eater|generator|tiller)\b|\b(?:engine|mower)\b[^?]*\bflooded\b",
     "A flooded small engine (smells of gas, won't fire): choke off (open), throttle wide open, and pull it 5 to 10 "
     "times to clear it; or pull the spark plug, dry it, pull the engine over a few times with the plug out to blow "
     "the gas out of the cylinder, refit it and start with no choke. Wait 15 minutes if it's soaked."),
    (r"\b(?:change|replace)\w*\b[^?]*\b(?:riding mower|lawn tractor|deck|drive|mower) belts?\b|\b(?:riding mower|deck) belt\b",
     "Changing a riding mower's deck belt: engine off, key out, parking brake on, plug wire off. Lower the deck, take "
     "off the belt covers, and photograph or print the belt's routing diagram (often on a sticker). Pull the idler "
     "pulley back with a breaker bar to slip the old belt off, route the new one (the exact part number) the same "
     "way, and let the idler take up the tension. Check the pulleys spin freely without wobble. The drive belt is the "
     "same idea, usually from underneath with the deck off."),
    (r"\b(?:riding mower|lawn tractor|zero[- ]turn)\b[^?]*\b(?:won'?t|doesn'?t|not)\b[^?]*\b(?:move|go|drive|pull)\b|"
     r"\b(?:won'?t|doesn'?t)\b[^?]*\b(?:riding mower|lawn tractor|zero[- ]turn)\b[^?]*\b(?:move|go|drive|pull)\b",
     "A riding mower that won't move: first the bypass (freewheel) lever on a hydrostatic one, which may be pushed in; "
     "the parking brake fully off; then the drive belt (worn, broken or off its pulleys), and its tension. On a "
     "hydrostatic, low or old transmission fluid, or a whine with no movement, means the transaxle. On a zero-turn, "
     "the two bypass levers at the back and the hydraulic oil."),
    (r"\bjump\w*\b[^?]*\b(?:riding mower|lawn tractor|mower)\b|\b(?:riding mower|lawn tractor)\b[^?]*\b(?:battery|jump)\b",
     "Jumping a riding mower: it's a 12 volt battery, so another mower or a car (engine OFF, which is enough and "
     "keeps from frying the mower's charging) works. Red to the dead battery's +, red to the good +, black to the "
     "good -, black to bare metal on the mower's frame, away from the battery. Start it, then remove the cables in "
     "reverse. A battery that keeps dying needs a charger, or a new battery."),
    (r"\b(?:adjust|raise|lower|level|set)\w*\b[^?]*\bdeck (?:height|heights)\b|\bdeck height\b|\b(?:level|adjust)\w*\b[^?]*\b(?:riding mower|mower) deck\b",
     "A riding mower's deck height: the lift lever by the seat (or a dial) sets it, usually 1 to 4 inches. Mow most "
     "grass at 3 to 4 inches, never cutting off more than a third. To level the deck (uneven cut): tires at the right "
     "pressure on flat ground, measure the blade tips side to side and front to back (the front about 1/8 to 1/4 "
     "inch lower), and turn the adjusting nuts on the hanger links by the manual."),
    (r"\b(?:maintain|maintenance|service|take care of)\b[^?]*\blog splitters?\b|\blog splitters?\b[^?]*\b(?:maintenance|maintain)\b",
     "A log splitter's upkeep: the engine's oil changed each season (the first after 5 hours), the air filter "
     "checked, and the hydraulic fluid level checked each use and the fluid and filter changed about every 100 hours "
     "or yearly. Grease the beam and wedge, keep the beam clean, check hoses for cracks and leaks (never feel for a "
     "leak with a hand: hydraulic fluid under pressure can pierce skin), and keep the tire pressure up."),
    (r"\b(?:change|replace)\w*\b[^?]*\btiller tines?\b|\btiller tines?\b",
     "Changing tiller tines: engine off, plug wire off, the tiller tipped back and propped safely. Gloves (they're "
     "sharp). Note the direction (a photo: the sharp edges lead into the soil) and the order, remove the clevis or "
     "hitch pin holding each tine assembly on the shaft, slide them off (penetrating oil if rusted on), and put the "
     "new ones on the same way, left and right sides matched, with new pins."),
    # sweep 406: putting a snowblower away for summer (the model's)
    (r"\b(?:store|storing|put away|summer)\b[^?]*\bsnow ?blowers?\b|\bsnow ?blowers?\b[^?]*\b(?:storage|for (?:the )?summer|off[- ]season)\b",
     "Storing a snowblower for summer: run it dry, or fill the tank with fresh gas and stabilizer and run it 5 "
     "minutes so treated fuel reaches the carburetor. Change the oil while it's warm, pull the plug and put a "
     "teaspoon of oil in the cylinder, then pull the cord slowly a few times. Clean off salt and rust spots, spray the "
     "auger and chute with a little oil, check the belts and shear pins for next fall, and keep it covered somewhere "
     "dry."),
    (r"\b(?:maintain|maintenance|service|take care of|ready)\b[^?]*\bsnow ?blowers?\b|\bsnow ?blowers?\b[^?]*\b(?:maintenance|maintain|ready for winter)\b",
     "Snowblower upkeep before winter: fresh oil, a new spark plug, fresh gas with stabilizer, check the shear pins "
     "(and keep spares), the auger and drive belts, and the scraper bar and skid shoes for wear; grease the auger "
     "shaft and chute. Run it monthly. At winter's end, run it dry or add stabilizer and run it. Never clear a jam "
     "with hands: engine off, then the clearing tool."),
    (r"\b(?:change|check)\w*\b[^?]*\bgenerator(?:'s)? oil\b|\bgenerator\b[^?]*\boil change\b",
     "Changing a generator's oil: the first change after 20 to 25 hours of running (the break-in), then every 50 to "
     "100 hours or yearly, more in long outages. Run it a few minutes to warm the oil, shut it off, put it level, and "
     "drain it into a pan; refill to the full mark with the oil the manual names (usually 10W-30 or 5W-30). Check "
     "the level every 8 hours of running, and never run it indoors or in a garage."),
    (r"\bhow often\b[^?]*\b(?:run|exercise|start)\b[^?]*\bgenerator\b|\bexercise (?:a |my |the )?generator\b",
     "Run a portable generator once a month for about 20 to 30 minutes, with a load on it (a heater or a few lights) "
     "so it warms up, outside and well away from doors and windows. A standby generator exercises itself weekly. "
     "Keep fresh, stabilized gas in it, or run it dry for storage; check the oil before each run."),
    (r"\bwhat(?:'s| is)\b[^?]*\b(?:two|2)[- ]?(?:stroke|cycle)\b|\b(?:two|2)[- ]?(?:stroke|cycle) (?:engines?|motors?)\b[^?]*\b(?:what|mean|work)\b",
     "A two-stroke engine fires every turn of the crank, with no valves and no oil sump: it's light and strong for "
     "its size (chainsaws, trimmers, leaf blowers), and its oil is mixed into the gas, usually 50:1 (2.6 oz of "
     "two-stroke oil per gallon). A four-stroke fires every other turn, has valves and its own oil in a crankcase, "
     "like a car: heavier but quieter, cleaner and easier on fuel. Ask \"how much 2 stroke oil per gallon?\" for the mix."),
    (r"\b(?:tell|know)\b[^?]*\b(?:two|2)[- ]?(?:stroke|cycle)\b[^?]*\b(?:four|4)[- ]?(?:stroke|cycle)\b",
     "Telling two-stroke from four-stroke: a four-stroke has an oil fill cap and dipstick on the engine and takes "
     "straight gas; a two-stroke has no oil fill, and its gas cap or the tank usually says a ratio like 50:1 or \"mix "
     "fuel\". Most chainsaws, trimmers and blowers are two-stroke; most mowers, tillers and generators four-stroke. "
     "When unsure, check the manual before fueling: the wrong one ruins the engine."),
    (r"\bcarb\w*\b[^?]*\bleak\w*\b|\bleak\w*\b[^?]*\bcarb\w*\b|\bgas (?:leaking|leaks)\b[^?]*\b(?:mower|engine)\b",
     "A carburetor leaking gas is usually a stuck float or needle valve (the float bowl overfills): tap the bowl "
     "lightly with a screwdriver handle, and if it keeps leaking, clean the carburetor and replace the needle and seat "
     "or the float bowl gasket. Turn the fuel off between uses if it has a valve. Gas in the oil (the oil level rising, "
     "smelling of gas) means change the oil too. Fix it before running: a gas leak by a hot engine is a fire."),
)

# Rigging: straps, come-alongs, pulleys, chains, winches (a knots and rigging sweep, 2026-12-12: each went to the
# model). Never under a raised load, never past a working load limit.
RIGGING = (
    (r"\b(?:use|tighten|release|loosen|thread)\w*\b[^?]*\bratchet straps?\b|\bratchet straps?\b[^?]*\b(?:how|use|thread)\b",
     "A ratchet strap: open the ratchet, feed the strap's loose end up through the slot in the middle spool (the "
     "mandrel) from below, pull the slack through by hand, then crank the handle until it's tight and close it flat to "
     "lock. To release: pull the release tab and open the handle all the way flat. Hook to rated anchor points, "
     "strap over the load (not around sharp edges without a sleeve), and check them after the first few miles."),
    (r"\bcome[- ]?alongs?\b|\bcable pullers?\b",
     "A come-along (cable puller): hook it to a solid anchor (a tree with a strap, never a hitch ball), pull out cable "
     "to the load, hook on, and work the handle to ratchet it in. Never extend its handle with a pipe (the handle "
     "bends at its safe load on purpose), never stand in line with the cable (a break whips), and drape a jacket or "
     "blanket over the middle of the cable. Rated loads drop when you use it doubled."),
    (r"\bpulley systems?\b|\bblock and tackle\b|\b(?:make|rig|build)\w*\b[^?]*\bpulleys?\b",
     "A pulley system: a fixed pulley only changes the direction; moving pulleys add advantage. Rope tied to the "
     "moving pulley's anchor, up through a fixed one and back down through the moving one gives 2 to 1; add a pulley "
     "at each end for 3 to 1 or 4 to 1. Each doubling means pulling twice as much rope. Real pulleys lose 5 to 10% "
     "to friction each. Rated blocks and rope, and never stand under the load."),
    (r"\bmechanical advantage\b",
     "Mechanical advantage is how much a tool multiplies your force: a 4 to 1 pulley lets 50 lb of pull lift about "
     "200 lb (less friction), but you pull 4 ft of rope for each foot it rises. Levers work the same way: the longer "
     "your side of the pivot, the more force at the short side. Count the rope segments holding the moving block for "
     "a pulley's advantage."),
    (r"\b(?:lift|move)\w*\b[^?]*\bheavy\b[^?]*\b(?:alone|by myself|by yourself|on my own)\b",
     "Moving something heavy alone: don't lift it, move it. A lever (a pry bar or a long board on a block) to raise "
     "one edge a little at a time, cribbing (blocks) stacked under it as it rises, then rollers (pipes) or a dolly, "
     "a come-along or pulleys to pull it, and a ramp. Lift what you must with your legs, the load close, no "
     "twisting. Never put a hand or foot under a load that's only on a jack or bar."),
    (r"\bchain binders?\b|\b(?:load ?binders?|boomers?)\b",
     "A chain binder (boomer) tightens a tie-down chain: hook each end to the chain, then pull the handle over (lever) "
     "or crank it (ratchet, safer). A lever binder snaps back hard: keep your body out of its arc, never use a cheater "
     "pipe, and tie the handle down with wire or a strap once closed. Release a lever binder by pushing, not pulling, "
     "the handle, standing clear. Binder and chain rated for the load."),
    (r"\b(?:grade|which|what)\b[^?]*\bchains?\b[^?]*\b(?:use|grade|tow|tie|haul)\w*\b|\bgrade (?:30|43|70|80|100) chain\b",
     "Chain grades, by the stamp on the links: grade 30 (proof coil) is light duty, never for tie-downs on the road; "
     "grade 43 (high test) for towing and logging; grade 70 (transport, gold) is the standard for load tie-downs; "
     "grade 80 and 100 (alloy) are the only ones for overhead lifting. The working load limit goes by grade and "
     "size, stamped or tagged. A 3/8 grade 70 chain carries about 6,600 lb working load."),
    (r"\bcarabiners?\b",
     "A carabiner's rating is stamped on its spine in kN: along the spine with the gate closed (often 20 to 25 kN, "
     "about 4,500 to 5,600 lb breaking), less across or with the gate open (7 to 10 kN). That's breaking strength, "
     "not a working load. Cheap keychain carabiners have no rating and hold little. Only rated ones for anything that "
     "matters; climbing and holding a person need climbing gear and training."),
    (r"\bwinch\w*\b[^?]*\bsaf\w*\b|\bsaf\w*\b[^?]*\bwinch\w*\b|\bhow (?:do|can|should) (?:i|we|you) use (?:a |my |the )?winch\b",
     "Winching safely: gloves, a tree saver strap round a solid anchor (never the tree with the cable itself), "
     "at least 5 wraps of cable on the drum, a winch damper or a heavy jacket over the middle of the line, and everyone "
     "clear, 1.5 times the line's length away. Pull straight, in short pulls to keep the motor from overheating, with "
     "the engine running. Never step over a loaded line, never hook it back on itself, and use a snatch block to "
     "double its pull. Spool it back on evenly under a little tension."),
    (r"\b(?:tie|strap|secure)\w*\b[^?]*\btarp\b[^?]*\bdown\b|\btarp\b[^?]*\b(?:tie|strap|secure)\w*\b[^?]*\bdown\b",
     "Tying a tarp down over a load: fold it so its open edges face back (the wind gets under the front), bungee or "
     "rope through every grommet to the rails, and a few straps or rope with trucker's hitches over the top to stop "
     "it from flapping and tearing. Ask \"how do I tie a trucker's hitch?\" for that knot. Check it after a few miles."),
)

# Hand tools and sharpening, checked after `RIGGING` (a hand tools sweep, 2026-12-12: 26 of 40 went to the model).
# The axe, knife and shovel's sharpening and an axe's handle keep their older rows (core/woods_rules, `RULES` below).
TOOLCARE = (
    # sweep 389: sharpening day in the shop (each went to the model)
    (r"\bhon(?:e|ing)\b[^?]*\bknife\b|\bknife\b[^?]*\bhon(?:e|ing)\b|\bhoning (?:rod|steel)\b|\bsharpening steel\b",
     "Honing a knife: a honing rod (steel or ceramic) doesn't remove much metal; it straightens an edge that's rolled "
     "over. Hold the rod upright, tip on a towel, and draw the blade down and across it heel to tip at the knife's "
     "angle (about 15 to 20 degrees), alternating sides, 5 or 6 light strokes each. Hone every few uses; when honing "
     "no longer brings it back, it needs a stone."),
    (r"\bclean\w*\b[^?]*\b(?:saw ?blades?|blades?\b[^?]*\bsaw|router bits?)\b|\b(?:pitch|resin|gunk)\b[^?]*\b(?:saw ?blades?|blades?|bits?)\b",
     "Cleaning saw blades: pitch and resin build up and make a blade cut hot and burn. Unplug the saw and take the "
     "blade off, soak it 5 to 10 minutes in a blade cleaner or a simple green-type degreaser (oven cleaner works but "
     "can harm the carbide's brazing), scrub the teeth with a brass or nylon brush, never steel, rinse, dry at once "
     "and wipe with a light coat of dry lubricant. Router bits get the same, bearings off first."),
    (r"\bwax\w*\b[^?]*\b(?:table ?saw|saw|jointer|planer|bandsaw|cast iron)\b[^?]*\b(?:top|table|bed)?\b|\b(?:table ?saw|cast iron) "
     r"(?:top|table)\b[^?]*\b(?:wax|rust\w*|clean\w*)\b",
     "Waxing a table saw top: clean the cast iron first (mineral spirits, and a gray Scotch-Brite pad for any rust), "
     "then rub on a thin coat of paste wax with no silicone in it (silicone ruins finishes on the wood), let it haze "
     "a few minutes and buff it off. Wood slides more easily and it keeps rust away. Redo it every month or two, more "
     "in a damp shop."),
    # keeping tools from rusting in a shed (a mixed sweep, 2026-12-14); a knife that won't hold an edge, a tool battery
    # that won't charge (a seventh)
    (r"\bknife\b[^?]*\b(?:won'?t|doesn'?t|will not|can'?t) (?:hold|keep|stay) (?:an |its |a )?(?:edge|sharp)\b"
     r"|\bknife\b[^?]*\b(?:dulls?|goes dull|gets dull) (?:so |too )?(?:fast|quickly)\b",
     "A knife that won't hold an edge: most often the edge was never fully sharpened. A wire edge (burr) left on it "
     "folds over on first use; finish by stropping on leather or cardboard, a few light alternating strokes. Hold "
     "one steady angle (about 20 degrees a side for a working knife; too thin an edge rolls). Cut on wood or plastic, "
     "never on glass, stone or a plate, and hone it lightly on a steel before each use. If it still dulls in minutes, "
     "it's soft steel, and no sharpening fixes that."),
    (r"\b(?:drill|tool|saw|impact|cordless|power tool)'?s? batter(?:y|ies)\b[^?]*\b(?:won'?t|doesn'?t|will not|isn'?t|not) "
     r"(?:charge|charging|hold a charge|take a charge)\b",
     "A cordless tool battery that won't charge: read the charger's light (the code on its label or manual: a "
     "blinking light often means too hot or too cold, so let it sit indoors at room temperature an hour). Clean the "
     "contacts on the battery and charger. A lithium pack drained flat and stored can drop too low for the charger "
     "to wake it; some chargers recover it if left on, and a pack that won't is done. Swollen, cracked, hot or "
     "smelling: stop, keep it outside on concrete, and take it to battery recycling, never the trash."),
    (r"^(?![^?]*\b(?:off|remove|removing|clean\w*|get rid)\b)[^?]*?(?:\btools?\b[^?]*\bfrom rust\w*\b|\b(?:keep|prevent|stop)\w*\b[^?]*\brust\w*\b[^?]*\btools?\b)",
     "Keeping tools from rusting: wipe them clean and dry after each use and give them a light coat of oil (a rag "
     "with 3-in-1 or boiled linseed oil, or a bucket of sand mixed with a little oil to plunge shovels and hoes into). "
     "Hang them off the floor and away from the walls in a damp shed, and keep the shed's air moving. A few bags of "
     "silica gel or a moisture absorber in a toolbox help, and a rust-inhibiting spray before winter storage."),
    # sweep 605: storing kitchen knives (it went to the model)
    (r"^(?![^?]*\b(?:sharp|dishwasher|sink|soak\w*)\b)[^?]*\b(?:store|storing|keep|put)\b[^?]*\b(?:kitchen )?knives\b",
     "Storing kitchen knives: a wall-mounted magnetic strip (wood-faced is gentlest on the edge; put the spine on "
     "first and roll the blade down), a knife block, or an in-drawer block; loose in a drawer they dull, chip and cut "
     "fingers, so use edge guards there. Store them clean and fully dry, and out of children's reach."),
    # keeping kitchen knives sharp (a mixed sweep, 2026-12-14)
    (r"\bkeep\w*\b[^?]*\bknives?\b[^?]*\bsharp\b|\bknives?\b[^?]*\b(?:stay|staying) sharp\b|\b(?:knife|knives)\b[^?]*\bdishwasher\b|"
     r"\bdishwasher\b[^?]*\b(?:knife|knives)\b",  # the dishwasher: sweep 463
     "Keeping knives sharp: hone them on a steel every few uses (it straightens the edge, and sharpening is only "
     "needed a few times a year, on a whetstone or a guided sharpener). Cut on wood or plastic, never glass, stone or "
     "a plate. Hand wash and dry them right away (the dishwasher dulls and chips them), and keep them in a block, on a "
     "magnetic strip or in edge guards, not loose in a drawer."),
    (r"\bsharpen\w*\b[^?]*\b(?:hand )?plane (?:blade|iron)\b|\bplane iron\b",
     "Sharpening a plane iron: flatten the back on a coarse stone first (only the first inch matters), then hone the "
     "bevel at 25 degrees (a honing guide keeps it steady) through the grits, 1000 to 6000 or so, until a burr forms; "
     "add a small 30 degree micro-bevel, then lap the back on the finest stone to take the burr off. A smoother's "
     "iron gets its corners eased slightly so they don't leave tracks."),
    (r"\bsharpen\w*\b[^?]*\b(?:pruning shears|pruners|secateurs|loppers|hedge shears)\b|"
     r"\b(?:pruners|pruning shears|secateurs|loppers)\b[^?]*\b(?:won'?t cut|don'?t cut|aren'?t cutting|dull|crush\w*|tear\w*)\b",  # won't cut: sweep 471
     "Sharpening pruners: open them (or take the pivot bolt out), clean off sap with alcohol, then sharpen only the "
     "bevelled cutting blade, following its angle with a diamond file or a small stone, pushing toward the edge, "
     "until a burr forms; take the burr off with one flat stroke on the back. The flat anvil or hook blade just "
     "gets cleaned. Oil the pivot and reassemble."),
    # sweep 474: changing a jigsaw blade (the model's)
    (r"\b(?:chang|replac|put|swap|install|load)\w*\b[^?]*\bjig ?saw blades?\b|\bjig ?saw blades?\b[^?]*\b(?:won'?t (?:come out|go in|stay|lock)|falls? out|keeps? falling out)\b",
     "Changing a jigsaw blade: unplug it or pull the battery first. Most saws are tool-free: push or twist the lever by "
     "the blade clamp, the old blade drops out (it's hot after cutting), slide the new T-shank blade in teeth forward "
     "until it clicks, and tug to check it's locked. Seat its back in the guide roller's groove. Older saws with a "
     "setscrew take a hex key, and some take U-shank blades only. A blade that falls out isn't pushed in fully, or "
     "is the wrong shank."),
    # sweep 471: sticky pruners, putting tools away for winter, a rake missing teeth, a leaking hose nozzle (the model's)
    (r"\b(?:pruners|pruning shears|secateurs|loppers|shears)\b[^?]*\b(?:sticky|stick\w*|gummed|sap|stiff|hard to (?:open|close))\b",
     "Sticky pruners: sap, mostly. Wipe the blades with rubbing alcohol (or a little mineral spirits for old, hard sap; "
     "steel wool for the worst), open and close them while wet, then dry and oil the pivot and spring with a light oil. "
     "Stiff at the pivot: loosen the pivot nut a quarter turn. Wiping them after each day of pruning keeps it off."),
    (r"\b(?:store|storing|put\w*(?: away)?|winteriz\w*|clean\w*)\b[^?]*\b(?:garden |hand |yard )?tools\b[^?]*\b(?:winter|fall|end of (?:the )?season)\b|"
     r"\b(?:oil|oiling|wax|protect)\b (?:my |the |our )?(?:garden|yard|hand) tools\b",  # oil them: sweep 527
     "Putting garden tools away for winter: knock the soil off and wash them, dry them well, wire-brush any rust, "
     "sharpen the edges now so they're ready in spring, and wipe the metal with an oily rag (a bucket of sand with a "
     "little oil works for plunging shovels in). Oil wooden handles with boiled linseed oil, and hang them in a dry "
     "shed or garage off the floor. Drain sprayers and hoses, and empty fuel from small engines or add stabilizer."),
    (r"\brake\b[^?]*\b(?:missing|broke\w*|bent|lost)\b[^?]*\b(?:teeth|tines)\b|\b(?:teeth|tines)\b[^?]*\b(?:missing|broke\w*|bent)\b[^?]*\brake\b",
     "A rake missing teeth: a steel bow rake's bent tines bend back with pliers or in a vise; a snapped one can't be "
     "welded well, so a few gaps are fine for leveling. A leaf rake's broken tines: some have replaceable heads that "
     "bolt onto the same handle, which is cheaper than a new rake. Bent spring tines straighten by hand."),
    (r"\b(?:hose )?nozzle\b[^?]*\b(?:leak\w*|drip\w*|spray\w* (?:back|everywhere))\b|\b(?:leak\w*|drip\w*)\b[^?]*\bhose nozzle\b",
     "A leaking hose nozzle: at the hose end, it's the rubber washer inside the coupling, worn or missing; a new one "
     "costs pennies, and wrap nothing on a hose thread, just snug it by hand. Leaking from the nozzle body itself, "
     "or dripping when shut: its inner O-rings are worn, and on a cheap one a new nozzle is the fix. Bring it in "
     "before a freeze, since water left inside cracks it."),
    (r"\b(?:should|do|does|must|have to)\b[^?]*\bsoak\w*\b[^?]*\b(?:whet ?stones?|water ?stones?|sharpening stones?)\b|"  # soaking: sweep 562
     r"\bwhetstones?\b[^?]*\b(?:grit|use|using)\b|\b(?:use|using)\b[^?]*\bwhetstones?\b|\bgrit\b[^?]*\bwhetstones?\b|\bsharpen\w*\b[^?]*\bknife\b[^?]*\bwhetstone\b",
     "Using a whetstone: soak a water stone 10 minutes (or use oil on an oil stone, and never swap them), set it "
     "on a damp towel, and hold the knife at its angle (15 to 20 degrees). Push edge-first across the stone in "
     "sweeping strokes, heel to tip, until you feel a burr along the whole other side, then do that side. Grits: "
     "about 1000 for a dull knife, 3000 to 6000 to refine and polish; 200 to 400 only for chips or a ruined edge. "
     "Finish with light alternating strokes and a strop."),
    (r"\b(?:what )?angle\b[^?]*\bsharpen\w*\b|\bsharpen\w*\b[^?]*\bangle\b",
     "Sharpening angles (each side): about 15 degrees for Japanese kitchen knives, 17 to 20 for most Western kitchen "
     "and pocket knives, 20 to 25 for hunting and outdoor knives, 25 to 30 for chisels and plane irons, and 30 to "
     "35 for an axe or a machete that chops. Two stacked coins under a kitchen knife's spine is about 15 to 20. "
     "Keeping one steady angle matters more than the exact number."),
    # sweep 434: sharpening grits (they got the sandpaper grits)
    (r"\b(?:what|which) grits?\b[^?]*\b(?:sharpen\w*|whet ?stones?|water ?stones?|stones?|hon(?:e|ing)|knife|knives|chisels?)\b|"
     r"\b(?:sharpen\w*|whet ?stones?|stones?)\b[^?]*\b(?:what|which) grits?\b",
     "Sharpening grits: about 220 to 400 to repair a chipped or very dull edge or set a new bevel, 800 to 1,000 for "
     "everyday sharpening (most knives need only this), and 3,000 to 6,000 to polish and refine; 8,000 and up is for "
     "razor-fine edges. A 1,000/6,000 combination water stone covers most kitchen knives and chisels. Diamond plates "
     "are labeled by microns or mesh: coarse, fine, extra fine. Finish with a few passes on a strop."),
    (r"\bflatten\w*\b[^?]*\b(?:whet ?stone|stone|water ?stone)s?\b|\b(?:whet ?stone|stone)\b[^?]*\b(?:dish\w*|flatten\w*)\b",
     "Flattening a whetstone: draw a pencil grid on its face, then rub it on a flattening plate, a coarse diamond "
     "plate, or wet-dry sandpaper (120 to 220) on glass, in figure eights, until the pencil is gone everywhere. "
     "Do it every few sharpenings, or a dished stone rounds your edges."),
    (r"\bstrop\w*\b",
     "Stropping: a leather strop (or cardboard, or denim on a board), with or without a fine polishing compound. "
     "Lay the blade nearly flat at its sharpening angle and pull it spine-first, edge trailing, away from the edge, "
     "alternating sides, 10 to 20 light strokes. It takes off the last of the burr and polishes the edge. Never "
     "push edge-first into a strop: it cuts it."),
    (r"\bsharpen\w*\b[^?]*\bscythes?\b|\bhon\w*\b[^?]*\bscythes?\b",
     "Keeping a scythe sharp: hone it every 10 to 15 minutes of mowing with a whetstone carried wet in a holster, "
     "in light, alternating strokes along the edge, top then bottom, following the bevel. Gloves, the blade's back "
     "away from you, and the snath held so the blade can't swing. When honing no longer brings it back, it needs "
     "peening."),
    (r"\bpeen\w*\b",
     "Peening a scythe: drawing out the edge thin by hammering it on a peening anvil or a peening jig, a "
     "little at a time along the whole edge, so the steel thins and hardens. A jig (with its two caps) is easiest "
     "to learn on. Then hone. It's done every few hours of mowing, or each season for a light user."),
    (r"\b(?:hang\w*|fit\w*|mount\w*|put\w* on)\b[^?]*\b(?:axe|hatchet|maul) head\b",
     "Hanging an axe head: fit a straight-grained hickory handle, the grain lines running in line with the head. Shave "
     "the top until the eye slips on tight for its last inch, drive it home by rapping the handle's butt down on a "
     "stump, saw off all but about 1/8 inch above the head, then drive a glued hardwood wedge into the kerf and a "
     "steel wedge across it. Soak it in linseed oil. Never use one with a loose head: it can fly off."),
    (r"\b(?:replac\w*|new|fix\w*)\b[^?]*\b(?:shovel|spade|rake|hoe|fork|pitchfork) handles?\b"
     r"|\b(?:shovel|spade|rake|hoe|fork|pitchfork) handle (?:broke|snapped|cracked|is (?:broken|cracked|snapped))\b",
     "Replacing a shovel handle: drill out or grind off the rivet, pull the old handle (heat the socket a little "
     "if it's stuck, never near anything flammable), shape the new handle's end with a rasp to fill the socket "
     "snugly with the grain in line with the blade, tap it in, drill through and fit a new rivet or a bolt with a "
     "lock nut. Oil the wood."),
    (r"\bloose\b[^?]*\b(?:hammer|sledge ?hammer|axe|hatchet|maul) ?head\b|\b(?:hammer|axe) head\b[^?]*\bloose\b"
     r"|\b(?:hammer|axe|hatchet|maul)'?s? handle\b[^?]*\bloose\b",  # its handle loose (a sixth mixed sweep, 2026-12-14)
     "A loose hammer head: drive a steel wedge across the old wooden one, or a new wood wedge with glue if it's "
     "missing. A soak in water only swells it for a while. If the handle is cracked or the head still moves, "
     "replace the handle: a flying head can kill. Don't use it until it's fixed."),
    (r"\b(?:restor|clean)\w*\b[^?]*\b(?:old )?hand ?saws?\b",
     "Restoring a hand saw: take the handle off, remove rust with a sanding block and oil, or a soak in vinegar "
     "(then neutralize with baking soda and dry), keep the etch if there is one, straighten any kink, then joint, "
     "set and sharpen the teeth, oil the handle and wax the plate."),
    (r"\bsharpen\w*\b[^?]*\bhand ?saws?\b|\b(?:set|setting)\b[^?]*\bteeth\b[^?]*\bsaw\b|\bsaw\b[^?]*\bteeth\b[^?]*\bset\b",
     "Sharpening a hand saw: clamp it in a saw vise, run a flat file lightly along the tops of the teeth to even "
     "them (jointing), set every other tooth with a saw set to the same side, then the rest the other way, then "
     "file each tooth with a triangular saw file: straight across (90 degrees) for a rip saw, angled about 15 to 20 "
     "for crosscut, the same strokes on every tooth. Hard-tooth (impulse) saws can't be filed; replace them."),
    (r"\b(?:use|using)\b[^?]*\bdraw ?knife\b",
     "Using a drawknife: hold the work in a shaving horse or vise, grip both handles and pull it toward you, bevel "
     "down for control over curves or bevel up for straight cuts, with the grain (downhill on the fibres), skewing "
     "the blade for a slicing cut. Keep it sharp, and your body out of its line if it slips."),
    (r"\bfroe\b",
     "Using a froe: stand the bolt of wood on end on a stump, set the blade across the end grain where you want the "
     "split, strike its back with a wooden club (never a steel hammer), then lever the handle to work the split "
     "down, pushing toward the thicker side to steer it. Split halves, then halves again, for even pieces."),
    (r"\bshaving horse\b",
     "A shaving horse: a bench you sit astride, with a sloped work table in front and a pivoting head worked by a "
     "foot bar, so your foot clamps the work while your hands use a drawknife or spokeshave. Build it from a split "
     "log or a plank, a 2 by 6 ramp, and a frame through a slot for the head, pinned at a height to fit you."),
    (r"\bspoke ?shave\b",
     "Using a spokeshave: set the blade for a fine cut, even across, hold both handles with your thumbs behind the "
     "blade, and push (or pull) it with the grain, rolling it to keep the sole on curves. For shaping chair "
     "legs, handles and curves."),
    (r"\bhand tools?\b[^?]*\b(?:homestead|need|basic|essential|should i (?:have|own))\b|\b(?:homestead|essential|basic)\b[^?]*\bhand tools?\b",
     "Hand tools for a homestead: an axe, a splitting maul and wedges, a bow saw and a pruning saw, loppers and "
     "pruners, a shovel, spade, hoe, garden fork and rake, a pick or mattock, a post-hole digger, a sledge and a "
     "claw hammer, pry bars, hand saws, chisels, a brace or hand drill, files and a whetstone, wrenches, pliers and "
     "screwdrivers, a level, square and tape, a come-along, and a wheelbarrow. Good used ones beat cheap new ones."),
    (r"\bstor\w*\b[^?]*\bhand tools?\b|\b(?:organi[sz]\w*)\b[^?]*\btools\b",
     "Storing hand tools: dry, up off the floor, on a wall (pegboard, French cleats) or in a chest, edges covered, "
     "cleaned and wiped with oil before they go away. A bucket of sand with a little oil keeps garden tools clean. "
     "A silica pack or a light in a closed cupboard keeps damp off."),
    (r"\boil\w*\b[^?]*\b(?:wood|wooden|tool) handles?\b|\bhandles?\b[^?]*\boil\b",
     "Oiling wooden handles: sand off any varnish and splinters, then wipe on boiled linseed oil (or tung oil), "
     "let it soak in 20 minutes, wipe off the excess, and repeat yearly. Spread the oily rags flat outdoors to dry "
     "before throwing away: bunched up they can catch fire on their own."),
    (r"\bgrind(?:ing|er)? wheels?\b[^?]*\b(?:safe\w*|use|using)\b|\bbench grinder\b[^?]*\bsafe\w*\b",
     "Using a bench grinder safely: safety glasses and a face shield, the eye shields and tool rest set about 1/8 "
     "inch from the wheel, no gloves (they can catch), stand to the side while it spins up, a wheel rated for the "
     "grinder's speed and rung for cracks before mounting, grind on the face not the side, and cool the work in "
     "water. Never on aluminum: it clogs the wheel."),
    (r"\bdress\w*\b[^?]*\bgrind\w*\b|\bgrind\w*\b[^?]*\bdress\w*\b",
     "Dressing a grinding wheel: with the grinder unplugged, set the tool rest close; then, face shield on, run a "
     "star-wheel or diamond dresser across the face, resting on the tool rest, with light pressure until the face "
     "is flat, clean and true. It removes glazing and grooves."),
    (r"\b(?:use|using)\b[^?]*\b(?:a )?(?:metal |mill )?files?\b",
     "Using a file: always with a handle on its tang. Push it across the work with steady pressure, lifting it on "
     "the return stroke (it cuts only one way); for flat work, cross-file at an angle, then draw-file (both hands, "
     "pulled sideways) to finish. Use the whole length and clamp the work."),
    (r"\bclean\w*\b[^?]*\bfiles?\b",
     "Cleaning a file: a file card (a short-bristled wire brush) brushed along the teeth's rows, and a brass or "
     "copper pick for clogged bits. Rub chalk on it before filing soft metal to keep it from clogging. Store files "
     "apart so the teeth don't dull each other."),
)

RULES = (
    # tractors, implements and small engines, a second round (an equipment sweep, 2026-12-11: each went to the
    # model), first
    # hooking an implement up, ahead of what the hitch is (a tractor sweep, 2026-12-13)
    (r"\b(?:hook\w*|hitch\w*|attach\w*|connect\w*|mount\w*) (?:up )?(?:a |an |my |the )?(?:implement|(?:three|3)[- ]point(?: hitch)?)\b|"
     r"\bhook\w* up\b[^?]*\b(?:three|3)[- ]point\b",
     "Hooking up to a three-point hitch: engine running at idle, back straight up to the implement with the lower "
     "arms low. Shut off, set the brake, and attach the left lower arm first (it usually doesn't adjust), then the "
     "right (its leveling crank lines it up), each with its linch pin. Then the top link, lengthened or shortened "
     "to fit, pinned. Raise it slowly, level it side to side and front to back, set the check chains or sway blocks, "
     "and hook up the PTO shaft last, locked on. Nobody between the tractor and the implement while it moves."),
    (r"^(?![^?]*\b(?:weight|lift capacity|how much\b[^?]*\blift|category|cat [0-3])\b)(?:[^?]*\b(?:three|3)[- ]point (?:hitch|linkage)\b)|\bwhat(?:'s| is) (?:a )?(?:3|three) ?pt\b",
     "A three-point hitch is the tractor's rear lifting linkage: two lower arms and a top link that mount an "
     "implement and raise or lower it hydraulically. Category 0 to 1 on small and compact tractors, 2 on mid-size, "
     "3 and up on big ones: the pins and spacing must match the implement. The top link's length sets the "
     "implement's tilt; the check chains or sway blocks stop side sway. Many implements also run off the PTO behind it."),
    (r"\b(?:adjust\w*|set\w*|raise|lower)\b[^?]*\b(?:brush ?hog|bush ?hog|rotary cutter)\b[^?]*\b(?:height|higher|lower)\b|"
     r"\b(?:brush ?hog|bush ?hog|rotary cutter)\b[^?]*\b(?:height|how high|how low)\b",
     "Setting a bush hog's height: the tail wheel sets it (holes in its arm or a stack of spacers), with the "
     "three-point hitch lowered until the cutter's deck is level front to back, or a touch lower in front, and the "
     "top link adjusted to suit. Usually 4 to 6 in for pasture (never below 4: it scalps grass and hits rocks), "
     "higher for rough ground. The hitch's position control or a stop holds it there. PTO off and the engine off "
     "before you reach under it."),
    (r"\bwhat(?:'s| is) (?:a )?(?:front[- ]end )?loader(?: bucket)?\b|\bloader buckets?\b[^?]*\b(?:what|use|for)\b",
     "A front loader is the hydraulic arms and bucket on the front of a tractor: it moves dirt, gravel, mulch, "
     "manure, snow, bales (with a spear or forks) and logs, and is the attachment most homesteads use most. Carry "
     "loads low, add rear ballast (a box blade or ballast box on the three-point) so the rear wheels stay down, and "
     "never lift people or walk under a raised bucket."),
    (r"\b(?:use|using|run|running)\b[^?]*\bbox (?:blade|scraper)\b|\bbox (?:blade|scraper)\b[^?]*\b(?:level\w*|grad\w*|driveway|how)\b|"
     r"\blevel\w*\b[^?]*\bdrive ?way\b[^?]*\bbox blade\b",
     "Using a box blade: set the blade level with the top link (adjust it so the front and rear cutting edges sit "
     "evenly), drop the scarifier teeth only to break up hard ground or potholes, then raise them. Drive slowly "
     "with the box just touching, so it carries a load of material and drops it in the low spots; float it (the "
     "hitch down, no pressure) for the final passes. Leveling a gravel drive: rip the high spots, then make passes "
     "the whole length, crowning the middle so water runs off both sides."),
    (r"\b(?:rear|grader|landscape) blade\b",
     "A rear blade (grader blade) is a single angled blade on the three-point: it pushes snow, grades and crowns a "
     "gravel drive, cleans ditches, spreads gravel and backfills. It angles, tilts and offsets, and turns around to "
     "push backward. A box blade carries and spreads material better; a rear blade cuts ditches and moves snow better."),
    (r"\btill\w*\b[^?]*\b(?:with|behind) (?:a |my |the )?tractor\b|\btractor\b[^?]*\b(?:tiller|rototill\w*)\b",
     "Tilling with a tractor: a PTO-driven rotary tiller about as wide as the rear tires' track, on dry enough soil "
     "(a handful crumbles, not smears). PTO on at idle, lower it to work, then throttle up to the PTO speed (540 "
     "rpm) and drive slowly in a low gear, overlapping passes. Lift it before you turn, back up or cross "
     "anything. Stones and roots: go slowly, and check the shear bolt or slip clutch. Never step near it turning."),
    (r"\bdis[ck] (?:harrow|plow|plough)s?\b|\bdis[ck](?:ing|ed)?\b[^?]*\b(?:field|ground|soil)\b",
     "A disc harrow is gangs of concave steel discs dragged behind a tractor that cut and break up soil and crop "
     "residue, after plowing or instead of it. Set the gang angle steeper to cut deeper, shallower to smooth. "
     "Two passes at angles give a good seedbed. Discing wet ground or too often makes a hard pan and destroys soil "
     "structure, so work it only when it crumbles."),
    (r"\bplow\w*\b[^?]*\b(?:field|ground|garden|sod|pasture)\b|\bmoldboard\b",
     "Plowing a field: a moldboard or chisel plow on the three-point, the soil dry enough to crumble. Set the depth "
     "with the hitch (6 to 8 in), level the plow side to side and front to back with the lift arm and top link, then "
     "open a straight first furrow along a marked line. Work back and forth throwing furrows the same way, then "
     "disc or harrow it to a seedbed. Many homesteads skip plowing now: discing, a tiller or no-till keep soil healthier."),
    (r"\bclean\w*\b[^?]*\bcarb(?:urett?or)?s?\b|\bcarb(?:urett?or)?s?\b[^?]*\bclean\w*\b",
     "Cleaning a small engine's carburetor: fuel off and drained, spark plug wire off, a photo before you take "
     "anything apart. Remove the air filter, then the carburetor (note the throttle and governor links). Take off "
     "the bowl, then the float and needle, then the main jet; spray carb cleaner through every passage and push a "
     "thin wire (not a drill) through the jet's hole till you can see light. Reassemble, new gaskets if they tear "
     "(a rebuild kit), fresh gas. A cheap replacement carburetor is often easier than a stubborn clean."),
    # "change the string on a weed eater" (went to the model): sweep 616
    (r"\b(?:re-?string\w*|re-?spool\w*|re-?load\w*|replac\w*|put\w* (?:new )?line|chang\w* (?:the )?(?:string|line))\b[^?]*\b(?:weed ?eater|weed ?wacker|"
     r"string trimmer|trimmer|weed whip)\b|\btrimmer line\b",
     "Restringing a string trimmer: engine off, spark plug wire off. Pop the head apart (squeeze the tabs) or use "
     "the head's threading holes. Cut the line the manual says (often 10 to 20 ft) of the right diameter (0.065 or "
     "0.080 in usually), fold it in half, hook the middle in the spool's slot and wind both halves the way the arrow "
     "shows, tight and even, without crossing. Clip the ends in the notches, thread them through the eyelets and "
     "snap it together. Soaking line in water overnight makes it less brittle."),
    (r"\blog splitter\b[^?]*\b(?:won'?t|doesn'?t|not|weak|slow|stall\w*|stops?|stuck)\b[^?]*\b(?:split\w*|push\w*|move)\b|"
     r"\blog splitter\b[^?]*\b(?:weak|slow|no power)\b",
     "A log splitter that won't split: first the hydraulic fluid level (low fluid gives weak, jerky pushing), then "
     "the engine's speed (running slow gives little pressure), the pump's coupler (a sheared spider or key), the "
     "relief valve's setting, and a sticking valve. Check for leaks at the hoses and the cylinder. Some wood just "
     "won't go: a knotty or twisted round needs turning to split along a crack. Never put your hand near the wedge "
     "while it moves, and one person runs it."),
    (r"\b(?:what size|how many tons?|how big)\b[^?]*\blog splitter\b|\blog splitter\b[^?]*\b(?:tons?|size)\b",
     "Log splitter size: about 20 to 22 tons for most firewood up to about 24 in across in softwoods and straight "
     "hardwoods; 25 to 27 tons for knotty or bigger oak, hickory and elm; 30 tons or more for big, gnarly rounds "
     "and daily use. A faster cycle time (under about 15 seconds) saves hours. Rent one first to see what you need."),
    (r"\bhow (?:do|can|should) (?:i|we|you) start (?:a |my |the )?snow ?blower\b|\bsnow ?blower\b[^?]*\b(?:won'?t|doesn'?t|will not) start\b",
     "Starting a snowblower: fuel in (fresh), the fuel valve on, the choke on (full for a cold engine), the throttle "
     "up, and the key in if it has one. Electric start: plug it into an outlet and press the button for a few "
     "seconds; recoil: pull steadily. Prime 2 or 3 times if it has a primer bulb. As it runs, ease the choke off. "
     "Won't start: old gas is the usual cause. Never run it in a closed garage: carbon monoxide."),
    (r"\bsnow ?blower\b[^?]*\b(?:won'?t|doesn'?t|not|stopped)\b[^?]*\b(?:throw\w*|blow\w*|discharg\w*|clear\w*)\b|"
     r"\bsnow ?blower\b[^?]*\bthrow\w* (?:snow )?(?:weak\w*|short|poorly|barely)\b|\b(?:clogged|jammed|plugged) (?:snow ?blower )?chute\b|"
     r"\bsnow ?blower (?:chute )?(?:is )?(?:clogged|jammed|plugged)\b|\bshear ?pins?\b[^?]*\bsnow ?blower\b|\bsnow ?blower\b[^?]*\bshear ?pins?\b|"
     r"\b(?:won'?t|doesn'?t|isn'?t)\b[^?]*\bsnow ?blower\b[^?]*\b(?:throw\w*|blow\w*|discharg\w*)\b",
     "A snowblower not throwing snow: shut it off and wait for everything to stop, then clear the chute and auger "
     "with a clearing tool or stick, never your hand: most snowblower injuries are hands in a jammed chute. Then "
     "check the auger's shear pins (snapped ones let the engine run but the auger stop), the drive belt (worn or "
     "loose), and ice in the chute. Wet heavy snow clogs: go slower, take narrower passes."),
    (r"\bethanol[- ]free\b|\bnon[- ]?ethanol\b|\bpure gas\b|\brec(?:reational)? (?:fuel|gas)\b|\be10\b",
     "Ethanol-free gas (pure gas, rec fuel) is gasoline with no ethanol in it. Ethanol draws water and breaks down "
     "in weeks to months, gumming small engines' carburetors and eating old fuel lines. Ethanol-free keeps longer "
     "and is best for small engines, boats, generators and anything stored, usually at marina or farm stations. E10 "
     "is up to 10% ethanol: fine in most small engines if fresh and stabilized; never use E15 or E85 in them."),
    # chainsaw safety (a firewood sweep, 2026-12-11: each went to the model)
    (r"\bchain ?saw\b[^?]*\bkickback\b|\bkickback\b[^?]*\bchain ?saw\b",
     "Chainsaw kickback: when the upper quarter of the bar's tip (the kickback zone) touches wood or the chain pinches "
     "in a cut, the saw throws the bar up and back toward you in a split second. Avoiding it: never cut with the "
     "tip, keep the chain sharp and the chain brake working, both hands on the saw with thumbs wrapped round, stand "
     "to the side of the bar's line, cut below shoulder height and at full throttle, and watch for the cut closing. "
     "A low-kickback chain and a tip guard help. A chainsaw cut is an emergency: pressure on it and call your emergency number."),
    (r"\bchain ?saw\b[^?]*\b(?:safety gear|ppe|protective (?:gear|clothing)|gear|chaps|what (?:should|do) i wear)\b|"
     r"\b(?:safety gear|ppe|protective gear)\b[^?]*\bchain ?saw\b",
     "Chainsaw safety gear: chaps or chainsaw trousers (their fibers jam the chain), a helmet with a face screen and "
     "ear muffs (a forestry helmet has all three), safety glasses under the screen, sturdy gloves, and boots with "
     "steel toes, ideally cut-resistant. No loose clothes or scarves. Work with someone in earshot, a phone on you "
     "and a first aid kit with a tourniquet at hand."),
    # a shop sweep two (2026-12-11: each went to the model), first so older broad rows don't take them
    (r"\bgenerators?\b[^?]*\b(?:safe\w*|indoors|inside|garage|carbon monoxide|co)\b|\b(?:safe\w*)\b[^?]*\bgenerators?\b",
     "Running a generator safely: outdoors only, at least 20 ft from the house, exhaust pointed away from doors, windows "
     "and vents; never in a garage, shed or basement, even with the door open. Its carbon monoxide kills without a "
     "smell; have working CO alarms inside. Never plug it into a house outlet (backfeeding can kill a line worker): use "
     "heavy cords to the things you need, or a transfer switch or interlock an electrician installs. Keep it dry, shut "
     "it off and let it cool before refueling, and store the gas away from it."),
    (r"\b(?:check\w*|top\w* off|add\w*|fill\w*)\b[^?]*\bhydraulic (?:fluid|oil)\b|\bhydraulic (?:fluid|oil) (?:level|check)\b",
     "Checking a tractor's hydraulic fluid: on level ground, engine off, the loader and 3-point all the way down (raised "
     "arms hold fluid out of the tank). Most compact tractors share it with the transmission: a dipstick or sight glass "
     "at the rear housing, the manual says where. Read it, and add only the fluid the manual names (universal tractor "
     "fluid, the maker's own), never engine oil. Milky fluid has water in it."),
    (r"\b(?:use|run|drive|operat\w*)\b[^?]*\btractors?\b[^?]*\bsafe\w*\b|\btractor safety\b|\bsafe\w*\b[^?]*\btractors?\b",
     "Tractor safety: rollovers kill the most, so keep the rollover bar (ROPS) up and the seatbelt on; take slopes "
     "straight up and down, never across, with loads carried low and the bucket down. Hitch only to the drawbar, never "
     "higher (a high hitch flips it backward). Never step over or near a turning PTO, keep its shields on and wear "
     "nothing loose. No riders. Before you get off: implements down, brake set, engine off, key out."),
    (r"^(?:hey mia,? )?what(?:'s| is) (?:a |the )?p\.?t\.?o\.?\b(?! (?:hp|horsepower))|\bwhat does (?:a |the )?pto do\b",
     "A PTO (power take-off) is the splined shaft at a tractor's rear (some mid-mount too) that spins at 540 rpm (or "
     "1,000 on big tractors) to drive implements: a brush hog, tiller, post hole digger, wood chipper. A driveshaft "
     "joins it to the implement; a shear bolt or slip clutch saves it from a hit. It's the most dangerous part of a "
     "tractor: never step over a turning shaft, keep its shields on, and wear nothing loose near it."),
    (r"\b(?:hook\w*|attach\w*|connect\w*|mount\w*|put on)\b[^?]*\b(?:brush ?hog|rotary cutter|bush ?hog|finish mower|tiller)\b",
     "Hooking up a brush hog (or other 3-point implement): engine off, back up square. Lower arms first, the left, then "
     "the right (the right has the leveling crank), pins and linch pins in; then the top link, adjusted so the deck "
     "sits level or a little nose-down. Slide the PTO driveshaft on until the collar clicks, check it's long enough to "
     "overlap at least a third yet doesn't bottom out when raised (a new cutter's shaft often needs cutting to fit), "
     "and hook the shield chains. Lift it slowly the first time, and check the check chains or sway bars."),
    (r"\bsharpen\w*\b[^?]*\b(?:brush ?hog|bush ?hog|rotary cutter)\b[^?]*\bblades?\b|\b(?:brush ?hog|bush ?hog|rotary cutter) blades?\b[^?]*\bsharpen\w*\b",
     "Sharpening a brush hog blade: PTO off, key out, the cutter blocked up solid. Take the blades off (the nut is "
     "tight: a big breaker bar or an impact), grind on the top of the cutting edge keeping its angle, about 30 degrees, "
     "and stop at butter-knife sharp: a razor edge chips on rocks. Take the same off each so they stay balanced, and "
     "put them back with the swing direction right and new bolts if they're worn."),
    (r"\b(?:change|replace|fix|patch|remove)\w*\b[^?]*\b(?:riding mower|lawn tractor|garden tractor|mower) (?:tires?|wheels?)\b|"
     r"\b(?:riding mower|lawn tractor|mower)\b[^?]*\b(?:flat|tire)\b|\b(?:tires?|flat)\b[^?]*\b(?:riding mower|lawn tractor)\b",
     "A riding mower's tire: park on level ground, brake set, key out, and block the other wheels. Jack it under the "
     "frame and set a jack stand. Front: pry off the cap and clip and slide the wheel off; rear: a lug bolt or a clip and "
     "key on the axle (don't lose the key). Most are tubeless: a plug kit or sealant fixes a small hole; a leaking bead "
     "or a cracked tire wants a tube or a new tire, which a small engine shop mounts cheap."),
    (r"\b(?:patch\w*|plug\w*|fix\w*|repair\w*)\b[^?]*\btractor (?:tires?)\b",
     "Patching a tractor tire: a small hole in a tubeless front or compact tire takes a plug kit. A big rear tire is "
     "often filled with liquid ballast (calcium chloride or beet juice, it'll spray out) and weighs hundreds of pounds: "
     "a farm tire service fixes it on site, and is the safe call. A tire with a tube: patch the tube or replace it."),
    (r"^(?![^?]*\bgenerators?\b)[^?]*?(?:\b(?:small|mower|lawn ?mower|chain ?saw)\b[^?]*\b(?:surg\w*|hunt\w*|revs? up and down|"
     r"rpm goes up and down)\b|\b(?:surg\w*|hunt\w*)\b[^?]*\b(?:engine|mower)\b)",  # a generator's is offgrid_rules' own
     "A small engine surging (revving up and down) is running lean, usually a dirty carburetor: a tiny jet partly "
     "plugged by old gas. Start with fresh gas and a clean air filter; then carburetor cleaner, or take the bowl off and "
     "clear the main jet with a wire. An air leak at the carburetor's gasket or a sticking governor does it too. On a "
     "mower it's often fixed for good by fresh, stabilized fuel."),
    (r"^(?![^?]*\b(?:chimney|wood ?stove|stove|fireplace|fire ?pit|smoker|grill)\b)[^?]*?\b(?:black|blue|gr[ae]y)\b[^?]*\bsmoke\b|\bwhy (?:does|is) (?:my |the )?(?:diesel|engine|tractor|truck) smok\w*\b(?![^?]*\bwhite\b)",
     "Engine smoke by its color: black means too much fuel or too little air (a clogged air filter, a bad injector, "
     "lugging under load); blue means it's burning oil (worn rings or valve seals, or overfilled oil in a small "
     "engine); white that clears when warm is normal on a cold diesel, but white that stays, with a sweet smell, can be "
     "coolant from a head gasket. Check the air filter and the oil level first."),
    # sweep 414: the truck in winter (each went to the model)
    (r"^(?![^?]*\b(?:bike|bicycle|tractor|mower)\b)(?:[^?]*\btire pressure\b[^?]*\b(?:winter|cold|snow)\b|[^?]*\b(?:winter|cold)\b[^?]*\btire pressure\b)",
     "Tire pressure in winter: the same number as always, the one on the sticker inside the driver's door (not the "
     "maximum on the tire). Cold drops it about 1 psi for every 10 F, so check it once a month cold, before driving, "
     "and top it up; a tire low in the cold wears and grips worse. Never let air out for snow: it doesn't add grip."),
    (r"\b(?:need|get|worth|should i (?:get|buy|put on))\b[^?]*\b(?:snow|winter) tires\b|\b(?:snow|winter) tires\b[^?]*\b(?:worth it|need|vs|or all[- ]season)\b",
     "Snow tires: worth it where winter means regular snow, ice or temperatures under about 45 F, even with 4WD (4WD "
     "helps you go, not stop or turn). Their soft rubber and deep siping grip on cold roads where all-seasons harden. "
     "Put on all four, from late fall to spring, on their own wheels if you can, and look for the mountain-snowflake "
     "mark. Mild winters with plowed roads: good all-weather tires (with the same mark) will do."),
    (r"\b(?:winter|#1|no\.? ?1|number (?:1|one)|blended) diesel\b(?![^?]*\bgell?\w*\b)",
     "Winter diesel: yes, in the cold. Stations sell a winter blend (number 2 cut with number 1 or treated) from about "
     "October; it's the easiest fix, a little less power and mileage. For farther below zero, or a tank filled in "
     "summer, add an anti-gel additive before the fuel gets cold (it can't undo gel once it's formed), keep the tank "
     "full and drain the water separator."),
    (r"\bblock heaters?\b",
     "A block heater is a small electric heater in the engine block (or the lower hose) that warms the coolant, so a "
     "diesel or gas engine starts easier in the cold and wears less. Plug it in 2 to 4 hours before starting when it's "
     "below about 20 F; a cheap outlet timer saves power. Use a heavy, outdoor extension cord, and check the cord for "
     "cracks before winter."),
    # a whole-turn sweep, 2026-12-03: it went to the model
    (r"\bchain ?saw'?s?\b[^?]*\bchain\b[^?]*\b(?:coming off|comes off|came off|jump\w*|throw\w*|thrown|fall\w* off|"
     r"derail\w*)\b|\b(?:throw\w*|thrown|jump\w*)\b[^?]*\bchain\b[^?]*\bchain ?saw\b",
     "A chainsaw chain that comes off: first the tension: with the bar nuts just loose, hold the nose up and turn the "
     "tensioner until the chain sits snug on the bar's underside but still pulls round by hand (gloves on), then "
     "tighten the nuts with the nose still up; check it again after the first few cuts, since a new chain stretches. "
     "Still coming off: a worn bar (rails splayed or uneven: file them flat, or replace it), a worn drive sprocket "
     "(grooves in its teeth: replace it with every second or third chain), a chain on backwards or the wrong pitch, "
     "or cutting with the bar pinched or twisted. Never run it loose: a thrown chain is how hands get cut."),
    (r"\bhydraulic\b[^?]*\b(?:leak\w*|drip\w*|spray\w*|pinhole|burst|blew|split)\b|\b(?:leak\w*|drip\w*)\b[^?]*\bhydraulic\b",
     "A hydraulic leak: never feel for it with a hand. A pinhole jet can inject fluid under the skin, which looks "
     "like a small prick and is a surgical emergency (go to the ER at once if it happens). Lower everything to the "
     "ground, shut off the engine and work the levers to release pressure, then find it with a piece of cardboard "
     "held near the lines. Most leaks are a loose fitting (snug it) or a worn hose (replace it with one made to the "
     "same pressure rating, a hydraulic shop crimps them while you wait)."),
    (r"\b(?:sharpen\w*|replac\w*|chang\w*|remov\w*)\b[^?]*\bmower blades?\b|\bmower blades?\b[^?]*\bsharpen\w*\b|"
     r"\bmower blades? (?:is|are|got) (?:dull|blunt|nicked|bent)\b",
     "Sharpening a mower blade: pull the spark plug wire first (a blade turned by hand can start the engine). Tip a "
     "walk-behind mower with the air filter and carburetor up; block the blade with wood and loosen the bolt "
     "(usually lefty-loosey). File or grind the cutting edges at their original angle (about 30 degrees), the same "
     "amount on each end, then balance it on a nail or a cone: grind the heavy side until it hangs level (an unbalanced "
     "blade shakes the engine apart). Put it back cutting edge toward the grass, bolt tight. Gloves."),
    # the tractor itself sized, never its shed or the truck that pulls it (the review, 2026-12-02)
    (r"^(?![^?]*\b(?:shed|barn|garage|trailer|cover|truck|pull|tow|haul)\b)[^?]*?(?:\b(?:what size|how big(?: of)?(?: a)?|how "
     r"much horsepower|how many horsepower|what hp) (?:of )?(?:a )?tractor\b|\b(?:what|how much) (?:horsepower|hp) tractor\b|\btractor\b[^?]*\b(?:for|on) (?:\d+|a few|five|"
     r"ten|twenty) acres?\b)",
     "A tractor by the land and the jobs: up to about 5 acres of mowing and a garden, a subcompact (about 20 to 25 hp) "
     "with a loader; 5 to 20 acres with fencing, hauling and brush, a compact (about 25 to 45 hp, four-wheel drive, a "
     "loader); bigger fields or hay, a utility tractor (45 to 75 hp or more). The heaviest implement you'll run decides "
     "it more than the acres. Every tractor needs its rollover bar (ROPS) up and the seatbelt on, and slow on slopes: "
     "rollovers are the leading cause of farm deaths."),
    (r"\b(?:horsepower|hp)\b[^?]*\b(?:brush ?hog|bush ?hog|rotary cutter|finish mower|tiller|post hole digger|backhoe|"
     r"baler)\b|"
     r"\b(?:brush ?hog|bush ?hog|rotary cutter)\b[^?]*\b(?:horsepower|hp)\b|"
     r"\bwhat size (?:brush ?hog|bush ?hog|rotary cutter|tiller)\b[^?]*\btractor\b",
     "PTO horsepower for an implement, roughly: a rotary cutter (brush hog) about 5 to 6 PTO hp per foot of width (a 5 "
     "ft one wants about 25 to 30 PTO hp), a tiller about 5 to 7 per foot, a post hole digger about 20 or more, a small "
     "square baler about 35 to 45. The implement's own spec sheet gives the range; and the tractor's weight has to "
     "carry it on a slope."),
    (r"\bpto (?:horsepower|hp)\b|\bwhat(?:'s| is) (?:a |the )?pto\b",
     "PTO horsepower is the power at the tractor's rear power take-off shaft, which spins implements: about 75 to 85% of "
     "the engine's horsepower once the gears and hydraulics take their share. Implements are rated by it. Never step "
     "over a turning PTO shaft or work near it in loose clothes: it wraps you up in a second. Keep its shield on."),
    (r"\b(?:3|three)[- ]point (?:hitch )?\b[^?]*\b(?:lift|capacity|weight|hold)\b|\blift capacity\b",
     "A 3-point hitch's lift is on the tractor's spec sheet, usually two figures: at the lift arm ends, and the lower, "
     "real one 24 in behind them (where an implement's weight sits). A compact tractor's often lifts about 1,000 to "
     "2,500 lb at the ends. Count the implement's weight and how far back it hangs; and a heavy rear load lightens the "
     "front, so add front weights or a loaded loader to keep steering."),
    (r"\b(?:attachments?|implements?)\b[^?]*\btractor\b|\btractor\b[^?]*\b(?:attachments?|implements?)\b",
     "The tractor attachments most homesteads use most: a front loader (moves everything), a box blade or rear blade "
     "(driveways and leveling), a rotary cutter (brush and pasture), a post hole digger (fencing), pallet forks on the "
     "loader, and a grapple for brush and logs. A tiller and a snowblower by your land and winters. Buy for the jobs "
     "you'll do every month, rent the rest, and check each one's PTO horsepower and the hitch's category against the "
     "tractor."),
    (r"^(?![^?]*\b(?:what|which) (?:kind of |type of )?grease\b)[^?]*?\bgreas\w*\b[^?]*\b(?:tractor|loader|equipment|implement)\b",
     "Greasing a tractor: clean each zerk (grease fitting) first, push the grease gun on straight and pump until fresh "
     "grease pushes the old out of the joint, then wipe the extra (it collects grit). The loader pins, the front axle "
     "pivot, steering ends, the 3-point arms and the PTO shaft's U-joints: most every 8 to 10 hours of work, by the "
     "manual's chart. Engine off and the loader down on the ground first."),
    (r"\bwhite smoke\b|\bsmok\w* white\b",
     "White smoke (from a gas engine that keeps it up, it's most often coolant burning: a head gasket, stop and have "
     "it checked). From a diesel: at a cold start that clears in a minute or two, it's normal (unburned fuel); if it "
     "lasts, it's a weak glow plug or grid heater, water in the fuel (drain the water separator), or low compression. "
     "White smoke that smells sweet and coolant going down is a head gasket or cracked head: stop and have it checked. "
     "Blue smoke is oil burning; black smoke is too much fuel or a clogged air filter."),
    # a shop sweep (2026-12-11): each went to the model, or to the wrong answer (diesel gelling to storing gasoline)
    (r"\bgel\w*\b[^?]*\bdiesel\b|\bdiesel\b[^?]*\bgel\w*\b",
     "Keeping diesel from gelling: its paraffin waxes out in the cold (number 2 diesel often clouds around 10 to 20 F). "
     "Buy winter-blend fuel in season, add an anti-gel additive at the bottle's dose before the cold comes (it can't "
     "undo gel), keep the tank full so less water condenses, and drain the water separator. A block heater helps the "
     "start. Already gelled: get the machine somewhere warm, use a product made to re-liquefy gelled fuel, and change "
     "the fuel filter, usually what's plugged. Never an open flame near a tank or a fuel line."),
    (r"\b(?:2|two)[- ]?(?:stroke|cycle)\b[^?]*\b(?:ratio|mix\w*|oil)\b|\b(?:gas|fuel) to oil ratio\b|\b(?:oil|fuel) mix(?:ture)? ratio\b"
     r"|\b(?:gas|fuel)[- ](?:and |to )?oil mix\w*\b|\bmix\w*\b[^?]*\b(?:gas|fuel)\b[^?]*\boil\b[^?]*\b(?:chain ?saw|trimmer|weed ?eater|blower)\b",
     "Two-stroke fuel mix: whatever the engine's manual or its label says, most often 50:1 for modern saws, trimmers "
     "and blowers (2.6 oz of two-stroke oil to a gallon of gas) or 40:1 (3.2 oz a gallon); older equipment can want "
     "32:1 (4 oz a gallon). Air-cooled two-stroke oil for saws and trimmers (outboard oil is for water-cooled "
     "engines), fresh gas, ideally ethanol-free or stabilized, mixed in a clean can and shaken. Too little oil scores "
     "the piston; too much smokes and fouls the plug. Never mix in a four-stroke, or straight gas in a two-stroke."),
    (r"\b(?:chang\w*|replac\w*|drain\w*|flush\w*)\b[^?]*\bhydraulic (?:fluid|oil)\b",
     "Changing a tractor's hydraulic fluid: the manual's interval and fluid (most use a universal tractor fluid, often "
     "one sump shared with the transmission; use one that meets the maker's spec). Warm it up, park level, lower the "
     "loader and every implement to the ground and shut it off, then drain the plugs into a big pan, change the "
     "filters and clean the suction screen, refill to the dipstick or sight glass, run it, work every cylinder a few "
     "times to push the air out, lower everything and top it up. Take the old fluid to a recycling center."),
    (r"\bshear (?:pin|bolt)s?\b",
     "A PTO shear pin is the driveline's fuse: a soft bolt that snaps when the implement hits a rock or a stump, so the "
     "gearbox and the tractor aren't wrecked. Replace it with the same grade pin or bolt (usually grade 2, or the "
     "maker's own), never a harder grade 5 or 8, which makes the gearbox the weak link. PTO off, engine off and the "
     "key out before touching a driveline: a turning shaft wraps clothing in an instant. Keep spares on the implement."),
    (r"\bfuel stabili[sz]er\b|\bstabil\b",
     "Fuel stabilizer: add it to fresh gas at the bottle's dose (commonly about an ounce to 2.5 gallons: check the "
     "label), ideally as you fill the can so it mixes. Run the engine 5 to 10 minutes so treated fuel reaches the "
     "carburetor, and store the tank nearly full. It keeps gas good about a year or two, but can't rescue gas already "
     "stale (a varnish smell, a dark color): drain that and take it to a hazardous waste drop-off."),
    # sweep 495: a chainsaw that bogs down, a chain that won't move (the model's)
    (r"\bchain ?saws?\b[^?]*\b(?:bog\w*(?: down)?|loses power|losing power|dies (?:in|when) (?:the )?cut\w*|stalls? (?:in|when) (?:the )?cut\w*)\b",
     "A chainsaw bogging down: in the cut, it's nearly always a dull chain (it should throw chips, not dust) or "
     "forcing it; let the saw's weight do the work. Bogging when you open the throttle: a clogged air filter (tap "
     "and wash it), a plugged spark arrestor screen in the muffler (brush it clean), old or wrong-mix fuel, or a "
     "dirty fuel filter in the tank. Still bogging after those, the carburetor needs cleaning or adjusting."),
    (r"\bchain ?saw(?:'s)? chain\b[^?]*\b(?:won'?t (?:move|turn|spin)|doesn'?t (?:move|turn|spin)|not (?:moving|turning|spinning)|stuck)\b|"
     r"\bchain ?saw\b[^?]*\b(?:runs|revs)\b[^?]*\bchain (?:won'?t|doesn'?t) (?:move|turn|spin)\b",
     "A chainsaw chain that won't move: engine off first. Check the chain brake: push the front hand guard back "
     "toward you to release it (it's the usual cause). Then the tension (too tight binds it) and sawdust packed "
     "under the side cover. If the engine revs but the chain still sits, the clutch springs or the sprocket bearing "
     "are worn or broken, a shop job or a cheap clutch kit."),
    (r"\b(?:tight|tension\w*|loose|snug)\b[^?]*\bchain ?saw chain\b|\bchain ?saw chain\b[^?]*\b(?:tight|tension\w*|loose)\b|"
     r"\bchain tension\b",
     "A chainsaw chain's tension: engine off, gloves on. Loosen the bar nuts, hold the bar's nose up, and turn the "
     "tensioning screw until the chain sits snug against the bottom of the bar but still pulls round by hand easily; a "
     "link pulled out at the middle should come about 1/8 inch and snap back. Tighten the bar nuts with the nose still "
     "up. A new chain stretches, so check it often, and re-check once it cools: a chain tensioned hot is too tight cold."),
    (r"\bpull (?:cord|rope|start\w*)\b|\brecoil (?:starter|spring)\b|\bstarter (?:cord|rope)\b",
     "Replacing a small engine's pull cord: plug wire off, safety glasses on (the spring is under tension). Take the "
     "recoil housing off and note how the spring sits. Cut new cord of the same diameter about the old one's length "
     "and melt the ends. Wind the pulley against the spring until it's tight, back it off a turn or two so its hole "
     "lines up with the housing's eyelet, hold it there with a clamp or a screwdriver, thread the cord through and "
     "knot it, fit the handle, and let it wind in slowly."),
    (r"\bwhy\b[^?]*\b(?:small engine|mower|weed ?eater|trimmer|chain ?saw|tiller|snow ?blower|leaf blower|pressure washer|"
     r"log splitter|(?:2|two|4|four)[- ]stroke)\b[^?]*\b(?:smok\w*|smoke)\b",
     "A small engine smoking: blue or blue-white smoke is oil burning: often a mower tipped the wrong way or oil "
     "overfilled (it clears in a few minutes once the extra burns off or is drained), otherwise worn rings or valve "
     "seals. Black smoke is running rich: a dirty air filter, the choke stuck on, or the carburetor. On a two-stroke, "
     "lots of smoke is often too much oil in the mix. Flames, or a smell of burning plastic or wiring: shut it off, "
     "step back, and use an extinguisher; a fire that spreads is a call to your emergency number."),
    (r"\bspark ?plugs?\b",
     "Checking a spark plug: engine cool, plug wire off, out with a plug socket. A good one is light tan or gray at "
     "the tip. Black and sooty means running rich (air filter, choke); wet and oily means oil reaching the cylinder; "
     "white and blistered means running hot or lean. Clean light deposits with a brass brush, or replace it. Gap it "
     "to the manual's figure with a gap gauge, bending only the side electrode (small engines are often 0.020 to "
     "0.030 inch). Thread it in by hand first, then snug it, about a quarter turn past finger-tight for a new one."),
    (r"\b(?:dead|flat|charg\w*|jump\w*)\b[^?]*\btractor (?:battery|batteries)\b|\btractor\b[^?]*\b(?:dead battery|jump ?start\w*)\b|"
     r"\btractor'?s? battery (?:is|went|has gone) (?:dead|flat)\b|\bbattery is (?:dead|flat) (?:on|in) (?:my|our|the) tractor\b",
     "A dead tractor battery: clean and tighten the terminals first (baking soda and water takes corrosion off). "
     "Charge it with a battery charger (several hours at about 10 amps, or a smart charger overnight), or jump it: "
     "both machines off, red to the dead battery's +, red to the donor's +, black to the donor's -, and the last "
     "black to bare metal on the tractor's engine or frame, away from the battery (it can vent hydrogen). Start the "
     "donor, then the tractor, and take the cables off in reverse. Some old tractors are 6 volt or positive ground: "
     "check before jumping. One that won't hold a charge: a free load test at a parts store."),
    (r"\b(?:what|which|kind of|type of)\b[^?]*\bgrease\b[^?]*\b(?:tractor|loader|equipment|implement)\b",
     "Grease for a tractor: a multipurpose lithium complex EP grease, NLGI #2 (sold for farm and wheel bearings), "
     "suits most fittings; use what the manual names where it differs (some loader pins and heavy-load points want a "
     "moly grease). Don't mix grease types in one fitting where you can help it. Pump each zerk until a little fresh "
     "grease shows, by the manual's hours (loader pins often every 8 to 10 hours of hard work)."),
    (r"\bwheel ?barrow\b[^?]*\b(?:tire|tyre|flat|tube)\b|\b(?:tire|tyre|flat)\b[^?]*\bwheel ?barrow\b",
     "A wheelbarrow's flat: find the leak (soapy water, watch for bubbles). With a tube: wheel off, break the bead, "
     "patch or replace the tube. Tubeless: a plug kit for a puncture in the tread, or sealant through the valve. A "
     "bead that won't seat: a ratchet strap round the tread pushes it out to the rim as you inflate (never over the "
     "pressure on the sidewall). For good: a flat-free solid tire for the same axle size."),
    (r"\bsharpen\w*\b[^?]*\b(?:shovel|spade|hoe)\b",
     "Sharpening a shovel or a hoe: clamp it, and file the working edge with a mill bastard file (or a grinder used "
     "gently, so it doesn't overheat) on the top face, at about a 45 degree bevel, back to bright metal; then a light "
     "pass on the back takes off the burr. Gloves and eye protection. Wipe it with oil after so it won't rust."),
    (r"\b(?:replac\w*|new|fix\w*|hang\w*|install\w*)\b[^?]*\b(?:axe|hatchet|maul|hammer|sledge ?hammer) handles?\b",
     "Replacing an axe handle: saw the old one off under the head and drive the rest out of the eye from the top (a "
     "drill helps). Fit a new straight-grained hickory handle, the grain in line with the head, shaving the top until "
     "the eye fits snug; drive the head on by striking the handle's butt down on a stump, saw off all but about 1/8 "
     "inch above the head, then drive a glued wooden wedge into the slot and a steel wedge across it. Oil it with "
     "linseed oil. Never use a cracked handle or a loose head: a head that flies off kills."),
    (r"\b(?:diesel|tractor)\b[^?]*\b(?:hard to start|won'?t start|cold start\w*|in the cold|in winter)\b",
     "A diesel hard to start in the cold: use the glow plugs or grid heater fully (wait for the light, sometimes twice), "
     "plug in a block heater 2 to 3 hours before (a timer helps), keep the battery strong (cold cuts it nearly in half), "
     "and use winter-blend diesel or an anti-gel additive before it gets cold (diesel gels around 10 to 15 F). Never "
     "starting fluid on an engine with glow plugs or a grid heater: it can blow the engine apart."),
    (r"\bdifference\b[^?]*\b(?:gas|gasoline)\b[^?]*\bdiesel\b|\b(?:gas|gasoline) (?:vs|versus|or)\b[^?]*\bdiesel\b|\bdiesel (?:vs|"
     r"versus|or)\b[^?]*\b(?:gas|gasoline)\b",
     "Gas against diesel for a homestead machine: diesel has more low-end pulling torque, uses about a third less fuel "
     "for the work, lasts far longer, and its fuel stores a year (gas 3 to 6 months), but costs more up front, starts "
     "harder in the cold and newer ones need DEF. Gas engines are cheaper and simpler to fix for light work. Tractors "
     "and trucks that pull hard are diesel; mowers and light machines are gas."),
    (r"\bbleed\w*\b[^?]*\b(?:diesel|fuel (?:system|lines?|filter)|injectors?)\b",
     "Bleeding air from a diesel's fuel system (after running dry or changing a filter): fill the new filter with clean "
     "fuel, then open the bleed screw on the filter head and work the hand primer until fuel without bubbles comes out, "
     "close it, then the injection pump's bleed screw the same way. If it still won't start, crack an injector line nut "
     "a turn and crank briefly until fuel spurts, then snug it (older mechanical-pump diesels only). On a common-rail "
     "diesel (most trucks since the mid-2000s, many newer tractors) never crack an injector line, it runs at 20,000 psi "
     "or more: prime it by the manual, often by cycling the key for the lift pump. Rags under every screw, eye "
     "protection, engine off between steps, and hands away from any pressurized line."),
    # a two-stroke's own first: no oil to change, its bar and chain (the review, 2026-12-02)
    (r"\b(?:stor\w*|winteriz\w*|put away)\b[^?]*\b(?:chain ?saws?|leaf blowers?|string trimmers?|weed ?eaters?)\b",
     "Storing a chainsaw or other two-stroke for winter: run it dry (or fill it with ethanol-free or stabilized "
     "premix and run it a few minutes), empty and wipe the bar oil tank, clean the bar groove and oil holes, the air "
     "filter and the cooling fins, file the chain sharp, and put the scabbard on. There's no crankcase oil to change. "
     "Keep it dry, hanging or on its side as the manual shows, away from a flame."),
    # sweep 506: fuel stabilizer, asked (the model's)
    (r"\bstabiliz\w*\b[^?]*\b(?:gas|gasoline|fuel|generators?|mowers?|small engines?|chain ?saws?|snowblowers?)\b"
     r"|\b(?:add|put|use|need)\b[^?]*\b(?:fuel |gas )stabiliz\w*\b",
     "Fuel stabilizer: yes, for any gas that will sit more than a month (a generator kept for outages, the mower over "
     "winter). Fresh gas goes stale in 1 to 3 months and gums the carburetor, ethanol gas fastest. Add it to fresh "
     "gas when you fill the can, at the bottle's rate (about an ounce for 2 1/2 gallons), then run the engine 5 "
     "minutes so treated gas reaches the carburetor. Treated gas keeps about a year; ethanol-free gas keeps longer. "
     "Rotate stored cans into the truck every few months and refill."),
    (r"\b(?:stor\w*|winteriz\w*|put away)\b[^?]*\b(?:lawn ?mowers?|mowers?|tillers?|small engines?|generators?)\b"
     r"(?![^?]*\bbattery\b)",
     "Storing a mower or small engine for winter: either run it dry (or add fuel stabilizer to a full tank and run it "
     "5 minutes so it reaches the carburetor), change the oil while it's warm, clean the deck and the cooling fins, "
     "pull the spark plug and put a teaspoon of oil in the cylinder, and sharpen the blade so it's ready. Charge and "
     "store the battery inside on a riding mower. Keep it dry, away from a furnace or water heater's flame."),
    (r"\bbar (?:and chain )?oil\b|\bchain ?saw\b[^?]*\boil\b[^?]*\b(?:bar|chain)\b|\b(?:what|which) oil\b[^?]*\b(?:in|for) (?:the |my |a )?chain ?saw\b(?![^?]*\b(?:gas|fuel|mix)\b)",  # sweep 530
     "Bar and chain oil is its own tacky oil that clings to the chain at speed: winter weight (thinner) below about "
     "40 F, summer weight above. Never motor oil or used oil in its place (motor oil flings off, used oil wears the "
     "bar and pump). The two-stroke mix for the engine is separate: ask \"what's the mix for a chainsaw?\"."),
    (r"\b(?:check\w*|read\w*|add|top off|top up)\b[^?]*\btransmission fluid\b|\btransmission fluid\b[^?]*\b(?:check\w*|level)\b",
     "Checking transmission fluid: on vehicles with a dipstick, by the manual's way (most warm and running in park on "
     "level ground, some in neutral, some engine off; a manual gearbox at its fill plug), pull it, wipe, push it in, "
     "and read it between the marks; red and sweet-smelling is good, brown or burnt-smelling "
     "is due for service. Many newer cars have no dipstick (a shop checks them). A tractor's is often the hydraulic "
     "fluid too, checked engine off with the loader down, by the manual."),
    (r"\bcheck engine light\b|\bengine light\b",
     "A check engine light: a flashing one is a misfire that can overheat and ruin the catalytic converter, so stop "
     "driving it when you safely can and have it checked right away; a steady one is less urgent. First check the gas cap is tight. Then read the code: most parts "
     "stores read it free, or a cheap OBD2 reader plugs in under the dash. The code (like P0420) points to the "
     "system; tell me the code and what it's doing."),
    (r"\b(?:change|chang\w*|replac\w*)\b[^?]*\bserpentine belt\b",
     "Changing a serpentine belt: engine off and cool. Photo or find the routing diagram (often on a sticker under the "
     "hood) first. Put a breaker bar or belt tool on the tensioner, swing it to slack the belt, slip it off, then route "
     "the new one around every pulley except the easiest, swing the tensioner, slip the last on, release it slowly, "
     "and check it sits in every groove. Start it and watch a minute."),
    (r"\b(?:how (?:do|can|should) (?:i|we|you) )(?:change|do) (?:my |the |our )?(?:own )?oil\b|\boil change\b[^?]*\bhow\b",
     "Changing oil: the engine warm (not hot), on level ground, parked with the brake on and blocked (never under a "
     "vehicle held only by a jack: use ramps or stands). Drain plug out over a pan, let it drain, plug back in with a "
     "new washer, snug; the filter off (a filter wrench), the new one's gasket wiped with oil, hand-tight plus about "
     "three quarters of a turn (the filter's own label says); fill with the manual's oil and amount, run it a minute, check for leaks and the dipstick. Take the "
     "old oil to a parts store to recycle."),
    (r"\b(?:change|chang\w*|replac\w*|fix\w*)\b[^?]*\btractor tires?\b|\btires?\b[^?]*\bon (?:a |my |the )?tractor\b|\btractor tires?\b[^?]*\b(?:change|replac\w*|fix\w*)\b",
     "A tractor tire: rear tires are very heavy and often filled with liquid ballast (calcium chloride or beet juice), "
     "so a big one is a tire shop's or a mobile service's job. A front or small one: block the wheels, loosen the lug "
     "nuts, jack it at the axle or frame and put a stand under it (never just the jack), swap it, and torque the nuts "
     "in a star. Never inflate a split-rim tire without a cage."),
)


# Bicycles, a second round (a bike sweep, 2026-12-13: 24 of 40 went to the model): a dropped chain, shifting, a
# helmet's fit, rain, traffic, an adult learning, a ride's kit, a front wheel, a car rack, washing, a bike that's hard
# to pedal, handlebars and their tape, tubeless tires, hills, clipless pedals, commuting, cadence, servicing and a
# check before a ride. After `RULES`, so the older answers stay theirs; anything that takes off a wheel or touches
# the bars ends with the brake test.
BIKE_TWO = (
    (r"\bput\w*\b[^?]*\bchain back on\b|\bchain back on\b[^?]*\b(?:bike|bicycle)\b",
     "Putting a chain back on: shift to the smallest front ring if you can. Hook the chain onto the rear cog first, "
     "then lay it over the bottom of the front ring's teeth and turn the pedals slowly forward (by hand, the back wheel "
     "lifted): it climbs on. Keep fingers away from where the chain meets the rings. If it keeps coming off, the "
     "derailleur's limit screws need setting."),
    (r"\bfit\w*\b[^?]*\b(?:bike |bicycle )?helmet\b|\bhelmet\b[^?]*\bfit\b",
     "Fitting a bike helmet: level on your head, two finger-widths above the eyebrows. Tighten the dial at the back until "
     "it doesn't rock; the side straps form a V just under each ear; the chin strap snug, one finger fitting under it. "
     "Replace it after any crash, even with no visible crack."),
    (r"\b(?:change|shift)\w* gears\b[^?]*\b(?:bike|bicycle)\b|\bhow (?:to|do i) shift\b[^?]*\b(?:bike|bicycle)\b",
     "Shifting gears on a bike: shift while pedaling lightly, never when stopped or mashing uphill. The left shifter "
     "changes the front rings (big jumps), the right the back cogs (small steps). Shift to an easier gear before a hill or "
     "a stop, and avoid crossing the chain (big ring front with the biggest cog back, or small with small)."),
    (r"\bride\w*\b[^?]*\b(?:bike|bicycle)\b[^?]*\brain\b|\bcycling in the rain\b",
     "Riding in the rain: brakes take longer (start braking earlier and gently, rim brakes most of all), and paint lines, "
     "metal covers, leaves and the first rain on oily roads are slick: ride upright through turns. Lights front and back "
     "even by day, fenders and a rain jacket. Dry and oil the chain after."),
    (r"\bride\w*\b[^?]*\b(?:bike|bicycle)\b[^?]*\btraffic\b|\b(?:bike|bicycle)\b[^?]*\bsafe\w*\b[^?]*\b(?:road|street)s?\b",
     "Riding safely in traffic: ride with traffic, predictably and in a straight line, about a door's width from parked "
     "cars. Take the lane where it's too narrow to share. Signal turns, make eye contact at junctions, and watch for "
     "cars turning across your path. Lights front and back, bright clothes, and a helmet. Follow your local "
     "traffic laws: a bike is a vehicle."),
    (r"\bteach\w*\b[^?]*\badult\b[^?]*\bride\b|\blearn\w*\b[^?]*\bride a (?:bike|bicycle)\b[^?]*\badult\b",
     "Teaching an adult to ride: lower the seat so both feet are flat on the ground, take the pedals off (or ignore them) "
     "on a gentle grassy or paved slope, and scoot and glide until balancing is easy. Then the pedals back on, one pedal "
     "up to push off, eyes ahead, not down. Practice braking early. A helmet; most adults get it in an hour or two."),
    (r"\bwhat\b[^?]*\b(?:carry|bring|take)\b[^?]*\b(?:bike|bicycle) rides?\b",
     "What to carry on a bike ride: water, a spare tube and tire levers, a mini pump or CO2, a multitool, your phone, ID "
     "and some money, a snack, and lights if you could be out at dusk. A small saddle bag holds the repair kit."),
    (r"\b(?:take|get)\w*\b[^?]*\b(?:front |back |rear )?wheel off\b[^?]*\b(?:bike|bicycle)\b|\bremov\w*\b[^?]*\b(?:bike|bicycle) wheel\b",
     "Taking a bike's front wheel off: open the rim brake's quick release if it has one (disc brakes need nothing; don't "
     "squeeze the lever with the wheel out). Open the quick-release lever or unscrew the thru-axle, or loosen the axle "
     "nuts, and lift the bike off the wheel. Putting it back: seated fully in the dropouts, the lever closed firmly "
     "(it should leave a mark on your palm), and the brake closed again." + _BRAKE_TEST),
    (r"\b(?:put|load|mount)\w*\b[^?]*\b(?:bike|bicycle)\b[^?]*\b(?:car |bike )?rack\b",
     "Putting a bike on a car rack: follow the rack's own instructions and its weight limit. On a hitch or trunk rack, the "
     "heaviest bike closest to the car, frames padded so they don't rub, the wheels strapped, and every strap tight. Shake "
     "it before you drive, check it at the first stop, and mind the height of a roof rack at garages and drive-throughs."),
    (r"\b(?:clean|wash)\w*\b[^?]*\b(?:my |the |a )?(?:bike|bicycle)\b(?!\s*chain)",
     "Washing a bike: a bucket of warm soapy water and a soft brush or sponge, top to bottom, and a gentle rinse (never a "
     "pressure washer: it pushes water into the bearings). Degrease the chain and gears with a brush, rinse, dry it all "
     "with a rag, and oil the chain."),
    (r"\b(?:bike|bicycle)\b[^?]*\bhard to pedal\b|\bhard to pedal\b",
     "A bike hard to pedal: tires low (pump them to the pressure on the sidewall), a brake rubbing (spin each wheel: it "
     "should turn freely), a dry or rusty chain, a wheel not seated straight, the seat too low, or simply too hard a gear. "
     "If the wheel turns stiffly with the brake open, its hub bearings need a shop."),
    (r"\btighten\w*\b[^?]*\bhandlebars?\b|\bhandlebars?\b[^?]*\bloose\b",
     "Tightening handlebars: a bar that twists is held by the stem's front bolts; a stem that turns apart from the wheel "
     "by the side bolts on the stem (or the top bolt on old quill stems). Line the bar up with the front wheel, then "
     "tighten bolts evenly, a little at a time in a cross pattern, to the torque printed on the stem (often 4 to 6 Nm on "
     "carbon). Check the headset doesn't rattle." + _BRAKE_TEST),
    (r"\bwrap\w*\b[^?]*\bhandlebar tape\b|\bhandlebar tape\b",
     "Wrapping handlebar tape: start at the bar end, overlapping a third of the tape's width, wrapping outward (away from "
     "the bike's center) on top, and pulling it snug. Around the brake hoods, a figure eight with the little extra piece "
     "behind. Finish near the stem with a clean angled cut and the finishing tape, and push the end plugs in."),
    (r"\btubeless\b",
     "Tubeless tires: no inner tube; the tire seals to the rim with a rim tape and a valve, and a liquid sealant inside "
     "closes small punctures as you ride. Lower pressure, fewer flats and better grip; more fuss to set up, and the "
     "sealant needs topping up every few months. Carry a plug kit and a spare tube for a big cut."),
    (r"\b(?:ride|bike|cycl\w*)\b[^?]*\bup (?:a )?hills?\b|\bclimb\w*\b[^?]*\bhills?\b[^?]*\b(?:bike|bicycle)\b",
     "Riding up hills: shift to an easier gear before it gets steep, not halfway up. Keep a steady cadence, sit and "
     "pedal smoothly, standing only for short steep bits. Breathe, look a little ahead, and don't race the bottom. It "
     "gets easier fast with regular rides."),
    (r"\bclipless\b",
     "Using clipless pedals: set the release tension low to start. Practice clipping in and out on grass or holding a "
     "wall: the heel twists outward to unclip. Unclip one foot well before every stop, and expect one slow fall; most "
     "people do. Shoes and cleats must match the pedal system (SPD, Look and so on)."),
    (r"\b(?:start|begin)\w*\b[^?]*\b(?:bike|bicycle) commut\w*\b|\bcommut\w*\b[^?]*\bby (?:bike|bicycle)\b",
     "Starting bike commuting: ride the route on a weekend first, choosing quieter streets and bike paths over the "
     "fastest route. Lights, a lock, fenders and a rack or bag for your things; a change of clothes or a slower pace if "
     "there's no shower. Start with a day or two a week, and keep a flat kit on the bike."),
    (r"\bcadence\b",
     "A good cycling cadence: about 80 to 90 pedal turns a minute for most riders, lower on steep climbs. Spinning an "
     "easier gear faster is easier on the knees than mashing a hard one; shift to keep the cadence steady."),
    (r"\bhow often\b[^?]*\bservice\b[^?]*\b(?:bike|bicycle)\b|\b(?:bike|bicycle) (?:service|tune[- ]?up)\b",
     "Servicing a bike: a check before each ride, the chain wiped and oiled every 100 to 200 miles, a home look-over "
     "(brakes, gears, bolts, tire wear) each month, and a full tune-up yearly (or every 1,000 to 2,000 miles): cables, "
     "bearings, wheels trued and the chain measured."),
    (r"\bcheck\w*\b[^?]*\b(?:bike|bicycle)\b[^?]*\bbefore (?:a |each |every |my )?rides?\b|\bpre[- ]?ride check\b",
     "A check before a ride (the ABC): Air, the tires pumped to the pressure on the sidewall; Brakes, both levers "
     "squeezed hard, pads meeting the rim or rotor; Chain, clean, oiled and shifting. Then the quick releases closed, "
     "and lift and drop the bike a few inches: nothing should rattle." + _BRAKE_TEST),
)


# Tractors, a third round (a tractor sweep, 2026-12-13: 29 of 40 went to the model): hitch categories, 2WD or
# 4WD, a loader, first implements, box blades and rotary cutters, rollovers, ROPS and seatbelts, hills,
# hydrostatic drive, winter storage, brands, tires and ballast, snow, augers, plowing and subsoiling, trailers,
# speed, the road, and the hydraulic filter. Checked last, so the older rows keep theirs.
TRACTORS = (
    # a ninety-eighth mixed day (2026-12-16): the tractor said as it is, each went to the model
    (r"\bhydraulics?\b[^?]*\b(?:slow|sluggish|weak|jerky)\b|\b(?:front end )?loader\b[^?]*\b(?:slow|jerky|weak|chattering)\b",
     "Slow or jerky tractor hydraulics: check the hydraulic fluid level first (on many tractors it's the transmission "
     "fluid), then a clogged hydraulic filter or suction screen, cold fluid (warm it up first in winter), the wrong "
     "fluid, or air in the system (foamy fluid: a loose suction line). Run the engine at higher RPM when using the "
     "loader."),
    (r"\bpto\b[^?]*\b(?:won'?t|doesn'?t|not|isn'?t) (?:engage|turn|work|spin)\w*\b",
     "A PTO that won't engage: the safety switches first (seat switch, PTO switch off at start, the parking brake on "
     "some), then the PTO clutch adjustment or a worn clutch, a blown fuse or bad switch on an electric PTO, or low "
     "hydraulic fluid on a hydraulic one. Engine off and the PTO shaft still before you touch anything."),
    (r"\btractor\b[^?]*\b(?:won'?t|doesn'?t) (?:go|shift) (?:into|in) gear\b|\bgears? (?:grind\w*|won'?t engage)\b",
     "A tractor that won't go into gear: the clutch isn't fully releasing. Push the pedal to the floor, wait a "
     "second for the gears to stop, and try again. If it still grinds, the clutch pedal needs adjusting (free play), "
     "or the clutch is worn. Low transmission fluid matters on hydrostatic ones."),
    (r"\btractor\b[^?]*\bclutch\b[^?]*\b(?:slipp\w*|slips|burning)\b|\bclutch\b[^?]*\b(?:slipp\w*|slips)\b[^?]*\btractor\b",
     "A slipping clutch (the engine revs but the tractor doesn't pull, a hot smell): first check the pedal's free "
     "play (no free play holds it partly open), then oil or hydraulic fluid on the disc from a leaking seal, or a worn "
     "disc. Don't ride the clutch; a worn one needs replacing (the tractor gets split)."),
    (r"\b(?:tractor|diesel|fuel)\b[^?]*\b(?:has|got|getting) water in (?:the |its )?(?:fuel|tank|diesel)\b|\bwater in (?:the |my )?(?:tractor'?s? )?(?:fuel|diesel)(?: tank)?\b(?![^?]*\b(?:is fine|can)\b)",
     "Water in the fuel: drain the water separator bowl (the clear one under the fuel filter) until clean fuel runs, "
     "change the fuel filters, and keep the tank full overnight so less air condenses. A lot of water means draining "
     "the tank. In a diesel, water ruins injectors: don't keep running it."),
    (r"\bglow ?plugs?\b",
     "Glow plugs: a diesel that's hard to start cold, smokes white at first and runs rough until warm often has bad "
     "glow plugs or a bad relay. Test each plug with a meter (about 0.5 to 2 ohms; open means dead), check the relay "
     "clicks and the plugs get 12 volts during preheat. Hold the preheat 10 to 20 seconds in the cold."),
    (r"\btractor\b[^?]*\b(?:losing power|lost power|no power|bogg\w*|weak)\b",
     "A tractor losing power: fuel first: a clogged fuel filter, water in the fuel or a dirty tank screen; then a "
     "dirty air filter, a plugged exhaust, or a sticking governor. Under load, black smoke means air or overfueling; "
     "white means fuel or cold. Change the filters before anything else."),
    (r"\btiller\b[^?]*\b(?:bounc\w*|jump\w*|hopping|walking)\b",
     "A tiller bouncing or jumping forward: the ground is too hard or the tines spin the wrong way for it. Set the "
     "depth bar (drag stake) deeper so it holds the tiller back, take shallow passes, till when the soil is moist but "
     "not wet, and hold the handles down rather than pushing."),
    (r"\btractor (?:tires?|wheels?)\b[^?]*\b(?:spin\w*|slipping|no traction)\b|\btires\b[^?]*\bspinning\b[^?]*\btractor\b",
     "Tractor tires spinning: add weight (liquid ballast in the rear tires, wheel weights, or a loaded implement on "
     "the three-point), use 4WD and the diff lock if it has them, and turn the tires so the lugs face the right way "
     "(the V points forward on top). Never ballast with the loader up."),
    (r"\btractor\b[^?]*\bhard to steer\b|\bsteering\b[^?]*\b(?:hard|stiff|heavy)\b[^?]*\btractor\b",
     "A tractor hard to steer: check the power steering fluid (often the hydraulic fluid), front tire pressure, a "
     "heavy loader load (lower it), grease the front axle and kingpins, and look for a bad steering cylinder or pump. "
     "Turning a 4WD tractor on pavement is always heavy."),
    (r"\btractor\b[^?]*\bfuel filter\b|\bfuel filter\b[^?]*\btractor\b",
     "A clogged tractor fuel filter: replace it (often two on a diesel, a primary and secondary), drain the water "
     "separator, and bleed the air out of the fuel system after (open the bleed screws, pump the primer, close them). "
     "Clean fuel cans and a filter on the fuel transfer keep it from happening again."),
    (r"\btractor\b[^?]*\b(?:shuts? off|dies|stalls|cuts out)\b[^?]*\b(?:seat|get off|stand up|let go)\b",
     "A tractor shutting off when you leave the seat is the seat safety switch doing its job (the PTO or mower "
     "running, or the tractor in gear). Set the parking brake, PTO off and neutral before standing. If it cuts out "
     "while you're seated, the switch or its wire is loose: fix it, never bypass it."),
    (r"\bbucket\b[^?]*\b(?:won'?t|doesn'?t) (?:curl|dump|tilt)\b",
     "A loader bucket that won't curl or dump: check the hydraulic fluid, the quick couplers are fully seated (a "
     "half-seated coupler blocks flow), the joystick linkage, and the curl cylinder hoses for a kink or leak. One "
     "function working and not the other is often the coupler or a valve."),
    (r"\btractor\b[^?]*\bsurg\w*\b|\b(?:engine|diesel)\b[^?]*\bsurg\w*\b[^?]*\btractor\b",
     "A surging tractor engine: fuel starvation is most common: a clogged filter, air in the fuel line (bleed it), a "
     "blocked tank vent (loosen the cap: if it stops, that's it). On a gas tractor, a dirty carburetor. A sticking "
     "governor linkage also surges."),
    (r"\btractor\b[^?]*\bstarter\b[^?]*\bclick\w*\b|\btractor\b[^?]*\bclick\w*\b[^?]*\bstart\w*\b",
     "A tractor starter that only clicks: a weak battery or bad connections first: clean and tighten both battery "
     "cables and the ground strap to the frame, and charge or test the battery. If the battery's good, the starter "
     "solenoid or the starter itself is failing. Check the neutral and clutch safety switches too."),
    (r"\bcategory (?:0|1|one|2|two)\b[^?]*\bhitch\b|\bcat(?:egory)? ?[012] hitch\b",
     "Three-point hitch categories, by pin size: Category 0 on small subcompacts (about up to 20 hp, 5/8 in "
     "pins); Category 1, the usual compact and small utility hitch (about 20 to 50 hp: 7/8 in lower pins, 3/4 "
     "in top pin, lower arms about 26 in apart); Category 2 on bigger tractors (about 40 to 100 hp, 1-1/8 in "
     "lower pins). An implement has to match, or use bushings to step between them."),
    (r"\b(?:2|two)[- ]?wd\b[^?]*\b(?:4|four)[- ]?wd\b|\b(?:2|two)[- ]wheel drive\b[^?]*\btractors?\b|\b(?:4|four)[- ]?wd\b[^?]*\btractors?\b",
     "2WD or 4WD in a tractor: four-wheel drive gives far more traction for loader work, hills, mud and snow, "
     "and most compact tractors sold now have it. Two-wheel drive is cheaper, turns tighter and does fine "
     "mowing and pulling on flat, dry ground. With a front loader, get 4WD."),
    (r"\b(?:do|should)\b[^?]*\b(?:i|we)\b[^?]*\b(?:need|get)\b[^?]*\b(?:a )?(?:front[- ]end |front )?loader\b",
     "A front loader: on a homestead, it's usually the most used thing on the tractor: moving manure, compost, "
     "gravel, mulch, firewood and bales, and clearing snow. Get one with the tractor if you can (adding one "
     "later costs more). Use rear ballast with it, and carry loads low."),
    (r"\bwhat\b[^?]*\bimplements?\b[^?]*\b(?:first|start|begin\w*|need)\b|\bfirst implements?\b",
     "First tractor implements: a rotary cutter (brush hog) for pasture and brush, a box blade for grading "
     "driveways and moving dirt, and the front loader. Then by the jobs you actually have: pallet forks, a "
     "grapple, a post hole digger, a tiller for a big garden. Borrow or rent the ones you'd use once a year."),
    (r"\bwhat\b[^?]*\bbox (?:blade|scraper)\b[^?]*\b(?:for|used|do)\b|\bwhat(?:'s| is) a box (?:blade|scraper)\b",
     "A box blade is a three-sided steel box on the 3-point with a cutting edge and ripper teeth (scarifiers): "
     "it levels and grades driveways and pads, spreads gravel, fills ruts and holes, and drags dirt short "
     "distances. Drop the teeth to break up hard ground first, then raise them and drag the material level."),
    (r"\bwhat(?:'s| is) a (?:rotary cutter|brush ?hog|bush ?hog)\b|\b(?:rotary cutter|brush ?hog|bush ?hog)\b[^?]*\b(?:for|used|do)\b",
     "A rotary cutter (often called a brush hog, after a brand) is a heavy PTO-driven mower on the 3-point with"
     " swinging blades: it cuts tall grass, weeds and brush up to about 1 to 2 in thick, for pasture and "
     "clearing. It throws rocks and sticks: keep its chains or guards on and people far away, and PTO off "
     "before you get off."),
    (r"\btiller\b[^?]*\b(?:vs\.?|versus|or)\b[^?]*\bdisc\w*\b|\bdisc\w*\b[^?]*\b(?:vs\.?|versus|or)\b[^?]*\btiller\b",
     "A tiller or a disc: a PTO tiller's spinning tines make a fine seedbed in one or two passes, best for a "
     "garden or small plots, but it needs more horsepower per foot of width. A disc harrow is pulled, cuts up "
     "sod and clods and covers big ground fast, but takes several passes and leaves it rougher. Gardens, a "
     "tiller; fields, a plow or disc."),
    (r"\b(?:keep|stop|prevent)\w*\b[^?]*\btractors?\b[^?]*\b(?:tip\w*|roll\w*|flip\w*)\b|\btractors?\b[^?]*\b(?:tip|roll|flip)\w* over\b",
     "Keeping a tractor from rolling over: the rollover bar (ROPS) up and the seatbelt on, always. Go straight "
     "up and down slopes, never across them; stay off steep banks and ditch edges; carry the loader low; use "
     "rear ballast with a loader. Hitch only to the drawbar, never the top link or axle, or it can flip "
     "backward. Slow down on turns. If it tips, hold the wheel and stay in the seat under the ROPS."),
    (r"\bwhat(?:'s| is) (?:a |the )?rops\b|\brops\b[^?]*\btractors?\b",
     "ROPS is the rollover protective structure: the roll bar or frame over a tractor's seat. With the seatbelt"
     " on, it keeps you inside a safe zone if the tractor rolls over, which is the most common way tractors "
     "kill people. Fold it down only to fit under something low, then put it straight back up."),
    (r"\bseat ?belts?\b[^?]*\btractors?\b|\btractors?\b[^?]*\bseat ?belts?\b",
     "A seatbelt on a tractor: yes, whenever the rollover bar (ROPS) is up: it holds you inside the bar's "
     "protection if it rolls. With the ROPS folded down (only to pass under something low), the belt comes off "
     "too, since being held to a tractor without one is worse."),
    (r"\bmow\w*\b[^?]*\b(?:steep|hill\w*|slopes?|banks?)\b[^?]*\btractors?\b|\btractors?\b[^?]*\bmow\w*\b[^?]*\b(?:steep|hills?|slopes?)\b",
     "Mowing a hill with a tractor: go straight up and down, never across. If it's too steep to back up "
     "comfortably, it's too steep to mow: check your manual's slope limit (often about 15 degrees). Low gear, "
     "4WD on, wheels set wide, rear ballast, no sudden turns. Mow very steep banks with a walk-behind or a "
     "string trimmer instead."),
    (r"\bhydrostatic\b",
     "A hydrostatic transmission (hydro) drives the tractor with a hydraulic pump and motor instead of gears: "
     "foot pedals for forward and reverse set the speed, with no clutch. It's easy for loader work and mowing "
     "around things; a gear drive uses a bit less power and suits long, steady pulling like plowing."),
    (r"\bstor\w*\b[^?]*\btractors?\b[^?]*\bwinter\b|\bwinteriz\w*\b[^?]*\btractors?\b|\btractors?\b[^?]*\bwinter storage\b",
     "Storing a tractor for winter: change the oil and filter, grease every fitting, fill the fuel tank with "
     "stabilizer (winter diesel or an anti-gel for diesel), check the coolant's freeze protection, keep the "
     "battery on a maintainer or take it inside, set the tire pressures, lower the loader and 3-point, and park"
     " it under cover with mice kept out."),
    (r"\b(?:good|best|reliable)\b[^?]*\b(?:used )?tractor brands?\b|\bused tractor\b[^?]*\bbrands?\b|\bbrands?\b[^?]*\btractors?\b",
     "A used tractor's brand: Kubota, John Deere, Massey Ferguson and New Holland are the usual safe picks, and"
     " old Fords and Fergusons are simple to fix. A dealer for parts near you matters more than the brand. "
     "Check the hours, leaks, blue or white smoke, the PTO, the 3-point lifting under load and the loader, and "
     "bring someone who knows tractors."),
    (r"\btire pressures?\b[^?]*\btractors?\b|\btractors?\b[^?]*\btire pressures?\b|\b(?:psi|pressure)\b[^?]*\btractor tires?\b",
     "Tractor tire pressure: go by the tire's sidewall and your manual. Rear ag (lugged) tires commonly run "
     "about 12 to 18 psi, fronts more; turf and industrial tires and loader work run higher. Use a low-pressure"
     " gauge, and on liquid-filled tires check with the valve at the top so the fluid doesn't get into the "
     "gauge."),
    (r"\b(?:fill|ballast)\w*\b[^?]*\btractor tires?\b|\btractor tires?\b[^?]*\b(?:fill\w*|ballast|liquid)\b|\bliquid ballast\b",
     "Liquid ballast in tractor tires: it adds weight low and keeps a loader tractor steady and pulling. Beet "
     "juice (Rim Guard) is the common choice, non-corrosive; calcium chloride is heavy but rusts rims; "
     "windshield washer fluid works in a pinch. Filled to about 75%, valve at the top. Wheel weights or a "
     "ballast box do the same job."),
    (r"\bballast box\b",
     "A ballast box is a box on the 3-point hitch filled with concrete, stone or weights: it counterweights a "
     "front loader so the rear wheels stay down and steer and stop well. Use one (or another rear implement or "
     "weights) whenever you run the loader."),
    (r"\b(?:plow|push|clear|move)\w*\b[^?]*\bsnow\b[^?]*\btractors?\b|\btractors?\b[^?]*\bsnow\b",
     "Snow with a tractor: yes: a rear blade, a front blade, the loader bucket or a 3-point snowblower. Chains "
     "on the rear tires and rear ballast make all the difference. Mark the edges, rocks and drains before the "
     "snow so you don't catch them."),
    (r"\bpost hole digger\b|\bauger\b[^?]*\btractors?\b",
     "A post hole digger is a PTO-driven auger on the 3-point (6 to 12 in bits) that digs fence post holes in "
     "seconds. It's one of the most dangerous attachments: it can wrap a sleeve or pant leg in an instant. "
     "Stand clear while it turns, never reach near it, lower it slowly, and stop the PTO when it grabs a rock "
     "or root."),
    (r"\bhow deep\b[^?]*\bplow\w*\b|\bplow\w*\b[^?]*\bhow deep\b",
     "Plowing depth: about 6 to 8 in with a moldboard plow for a garden or field, no deeper than the topsoil, "
     "so you don't bring up subsoil. Vary it a little each year so a hard plow pan doesn't form; a subsoiler "
     "breaks one up."),
    (r"\bsubsoil\w*\b",
     "A subsoiler (ripper) is a single heavy shank pulled 12 to 24 in deep that breaks up a hardpan without "
     "turning the soil over: it lets water drain and roots go down. Run it when the soil is dry enough to "
     "shatter, every few years, and it takes plenty of pull."),
    (r"\bhitch\w*\b[^?]*\btrailer\b[^?]*\btractors?\b|\btrailer\b[^?]*\b(?:to|behind) (?:a |my |the )?tractor\b",
     "Hitching a trailer to a tractor: to the drawbar only (or a 3-point receiver hitch set low), with a hitch "
     "pin and a safety clip, and safety chains. Never hitch to the top link or above the axle: the tractor can "
     "flip backward. Keep the trailer's weight within what the tractor can stop, and go slow on hills."),
    (r"\bhow fast\b[^?]*\btractors?\b|\btractors?\b[^?]*\btop speed\b",
     "A tractor's speed: most compact and utility tractors top out around 10 to 20 mph in their highest road "
     "gear, big farm tractors about 25 to 30. Anything under 25 mph on a public road needs a slow-moving "
     "vehicle sign."),
    (r"\blicen[cs]e\b[^?]*\btractors?\b|\btractors?\b[^?]*\b(?:on|down) the road\b",
     "Driving a tractor on the road: the rules are set by each state (or country), and many US states don't "
     "require a driver's license for farm use, but some do, and age limits vary: check with your state's motor "
     "vehicle office. Either way you need a slow-moving vehicle sign, working lights or flashers, and to stay "
     "to the right."),
    (r"\bslow[- ]moving[- ]vehicle\b|\bsmv (?:sign|emblem)\b",
     "A slow-moving vehicle sign is the orange triangle with a red border: required on the back of anything "
     "going under 25 mph on a public road, tractors and farm equipment included. Mount it point up, centered or"
     " a little left, about 2 to 10 ft off the ground, and replace it when it fades."),
    (r"\b(?:change|replace)\w*\b[^?]*\bhydraulic filters?\b",
     "Changing a tractor's hydraulic filter: engine off and cool, loader and 3-point down, the area wiped "
     "clean. Unscrew the old filter into a pan, wipe the base, oil the new filter's gasket, and screw it on "
     "hand-tight plus about 3/4 turn. Top up with the fluid the manual names, run it, work the hydraulics, "
     "check for leaks and the level again. Often first at 50 hours, then every 300 to 400: see your manual."),
)


SPRING_GEAR = (  # a spring sweep (2026-12-13): machines out of winter storage, checked before `WINTER_GEAR`; a mower
    # smoking (a sixth mixed sweep, 2026-12-14); a tractor that won't start, not said to be in the cold (an eighth);
    # urgent machinery problems (a twelfth, 2026-12-14), the ones that hurt people first
    # a fifteenth mixed sweep (2026-12-14): troubles said like things done ("I put ...", "I bought ...")
    # a twenty-fourth mixed sweep (2026-12-14): yard troubles said as they are
    # a sixty-first mixed sweep, 2026-12-15: ATV, trailer and implement troubles said as they are
    (r"\b(?:atv|four[- ]?wheeler|quad|utv|side[- ]by[- ]side|dirt bike)\b[^?]*\b(?:bog\w*(?: down)?|hesitat\w*|sputter\w*|loses power|no power)\b",
     "An ATV bogging down: most often a dirty air filter (ATVs eat dust; clean or replace it) or a partly "
     "clogged carburetor jet from old fuel (clean it, or run fresh fuel with a cleaner for a mild case). Then a"
     " fouled spark plug, a pinched fuel line or plugged tank vent (it bogs after a few minutes, better with "
     "the cap loose), or a slipping CVT belt. Bogging only at full throttle, a too-lean or too-rich jet after a"
     " change."),
    (r"\b(?:utv|atv|side[- ]by[- ]side|cvt|drive) belt\b[^?]*\b(?:slipping|slips|squeal\w*|burn\w*|smell\w*|glaz\w*)\b|\b(?:utv|side[- ]by[- ]side)\b[^?]*\bbelt\b[^?]*\bslip\w*\b",
     "A slipping UTV belt: look at it with the engine off and cooled: glazed, cracked or narrower than spec "
     "means replace it. Clean the clutches of belt dust, and check for water in the belt housing (drain plug), "
     "which makes it slip until it dries. Use low range for heavy loads, towing, mud and slow crawling, and let"
     " it warm up before working hard: high range under load is what burns belts. A burnt smell is the first "
     "warning."),
    (r"\b(?:atv|utv|side[- ]by[- ]side|truck|jeep)? ?winch\b[^?]*\b(?:won'?t (?:pull|work|spool|reel)|weak|slow|just clicks|isn'?t pulling)\b",
     "A winch that won't pull: check the battery and connections first (a winch draws huge current: run the "
     "engine while winching), then the solenoid or contactor (a click with no turn is often that), and that the"
     " clutch lever is engaged. A weak pull with a full drum is normal: pull is highest on the first layer, so "
     "spool out more line. Rig a snatch block to double the pull, and lay a blanket or damper over the line. "
     "Never step over a line under load."),
    (r"\btrailer brakes?\b[^?]*\b(?:aren'?t|not|won'?t|don'?t|isn'?t) (?:working|work|grabbing|stopping)\b|\b(?:electric )?brake controller\b[^?]*\b(?:not working|no output|says? (?:no connection|nc))\b",
     "Trailer brakes not working: check the brake controller first (its display, the gain turned up enough to "
     "lock a wheel at low speed on gravel when you use the manual lever). Then the plug: clean the pins, check "
     "the blue wire carries power when braking, and the white ground is solid at both ends (most trailer brake "
     "trouble is a bad ground). Then the breakaway switch pin is in. With a magnet worn or a wire broken at an "
     "axle, one wheel stops working: a meter at each magnet finds it. Surge brakes: fluid and the actuator."),
    (r"\b(?:trailer |tongue |a-frame )?jack\b[^?]*\b(?:stuck|won'?t (?:crank|turn|go (?:up|down))|seized|frozen)\b",
     "A stuck trailer jack: take the weight off it first (another jack under the tongue, or the trailer "
     "hitched). Spray penetrating oil in the top grease port or down the tube, work it back and forth, and "
     "grease it through the zerk on top. A stripped or broken one gets replaced: it bolts or welds on. Never "
     "crank against the load with a wrench or cheater bar: a jack that lets go drops the tongue."),
    (r"\b(?:brush ?hog|bush ?hog|rotary cutter|finish mower)\b[^?]*\b(?:vibrat\w*|shak\w*|wobbl\w*|rattl\w*)\b",
     "A brush hog vibrating: stop, PTO and engine off, everything stopped. Usually a blade is missing, bent, or"
     " worn uneven (replace blades in pairs, and they should swing free on their bolts), or the stump jumper is"
     " bent. Then the gearbox bearings (wiggle the shaft for play), the PTO shaft (bent, a worn U-joint, or the"
     " halves not phased), and the slip clutch. Running it with a heavy vibration wrecks the gearbox fast."),
    (r"\btiller\b[^?]*\b(?:tines?\b[^?]*)?\b(?:wrapped|tangled|wound)\b|\btines?\b[^?]*\bwrapped (?:with|in|up)\b",
     "Tiller tines wrapped with grass or vines: engine off and spark plug wire off (or the tractor's PTO off "
     "and key out) before touching them. Cut the wrap off with a hooked knife or shears, working around the "
     "shaft. Mow the grass short and let it dry first, till when the soil's not wet, go shallower on the first "
     "pass, and run slower; long, wet grass and vines always wrap."),
    (r"\bbox blade\b[^?]*\b(?:digging in|digs in|gouging|won'?t (?:cut|dig|level))\b",
     "A box blade digging in: adjust the top link. Shorten it to tip the blade forward and dig, lengthen it to "
     "lift the teeth and level; the box should sit flat for spreading. Raise the scarifier teeth unless you're "
     "breaking ground. Set the lift arms level side to side, drive slower, and carry it a little high, floating"
     " it with the 3-point control. Pull it in reverse with the blade's back edge to smooth."),
    (r"\bhay rake\b[^?]*\b(?:won'?t (?:turn|spin)|isn'?t turning|not turning|stopped)\b|\b(?:wheel |rotary )?rake\b[^?]*\bwheels? (?:won'?t|don'?t) turn\b",
     "A hay rake that won't turn: on a wheel rake, the wheels have to touch the ground lightly to spin, so "
     "lower it (adjust the springs or the tine height), and check the hubs turn freely (grease, or a seized "
     "bearing). A rotary rake: its PTO shaft, slip clutch or a sheared pin, and broken tines. Rake when the hay"
     " is dry enough but not so dry the leaves shatter."),
    (r"\bbaler\b[^?]*\b(?:missing knots|miss\w* (?:ties|knots)|won'?t tie|not tying|knots? (?:fail|break)|broken bales)\b|\bknotter\b[^?]*\b(?:miss\w*|won'?t tie)\b",
     "A baler missing knots: twine first, the right kind and weight for the knotter, fed straight with no "
     "snags, the tension right at the twine box. Then clean the knotter of chaff and dried leaves, look for a "
     "worn or rough billhook, a dull twine knife, and a twine disk holder set too loose or too tight. Hay too "
     "dry or too heavy a charge can break them. Engine off, PTO off and the flywheel stopped before touching "
     "the knotter: it can trip and fire."),
    (r"\b(?:disc|disk)(?: harrow)?\b[^?]*\b(?:clogg\w*|plugg\w*|balling up|bunching|dragging trash)\b",
     "A disc harrow clogging: trash and wet soil build up between the blades. Wait for drier ground, mow or "
     "shred heavy residue first, and drive a little faster so it throws the soil. Check the scrapers are set "
     "close to each blade (and not missing), the gangs set at enough angle, and the bearings turning freely: a "
     "seized gang plows dirt instead of cutting."),
    (r"\b(?:fertilizer |seed |broadcast |drop )?spreader\b[^?]*\b(?:clump\w*|clogg\w*|uneven|strip\w*|won'?t spread)\b",
     "A spreader clumping or spreading unevenly: the fertilizer took on moisture, so break it up and sift it, "
     "keep bags dry, and never leave product in the hopper overnight. Clean and dry the hopper and gate after "
     "each use (fertilizer corrodes it), and check the spinner turns freely. Uneven strips: overlap each pass "
     "to the edge of the last one's throw, and calibrate the opening for the product."),
    (r"\b(?:garden |field |boom |backpack |pump |tank )?sprayer\b[^?]*\b(?:dripping|drips|leaking|leaks|won'?t (?:shut off|stop))\b",
     "A sprayer dripping: a worn or dirty nozzle, its check valve or the shutoff valve's seal. Clean nozzles in"
     " water with a soft brush (never your mouth or a wire), and replace worn tips and O-rings; a sprayer kit "
     "is cheap. Drips at the tank or pump: tighten the fittings and replace cracked hoses. Wear gloves, rinse "
     "it with water after each use, and keep it away from wells and creeks."),
    (r"\bplow\b[^?]*\b(?:skipping|riding up|won'?t (?:stay in|go in|dig)|comes out of the ground|popping out)\b",
     "A plow skipping out of the ground: the share is worn or dull (a rounded point won't bite; replace or "
     "sharpen it), or the hitch is set wrong. Shorten the top link so the point tips down, set the lift arms "
     "level, and use the 3-point's position control set low so it can float to depth. Dry, hard ground fights "
     "any plow: plow after a rain. A tractor that's too light for the plow spins rather than pulls."),
    (r"\b(?:three|3)[- ]?point(?: hitch)?\b[^?]*\b(?:won'?t (?:lift|raise|go up|hold)|isn'?t lifting|drops?|slowly drops|leaks? down)\b",
     "A three-point hitch that won't lift: check the hydraulic fluid (with the arms down, on level ground), and"
     " that the position or draft control lever isn't set to draft or a lock or flow valve isn't closed. A "
     "clogged hydraulic filter or suction screen starves it, especially cold. Lifts empty but not loaded: worn "
     "pump or a relief valve. Drops slowly when held up: worn lift cylinder seals. Never get under a raised "
     "implement; lower it first."),
    (r"\bloader\b[^?]*\b(?:bucket\b[^?]*)?\b(?:leak\w* down|drift\w*(?: down)?|creep\w*|won'?t hold|drops?)\b",
     "A loader bucket leaking down: a little drift over hours is normal. Faster than that is worn piston seals "
     "in a lift or tilt cylinder, or a leaking control valve. Find which: raise it, shut off, and watch which "
     "cylinders move. A cylinder reseal kit fixes most. Never work or stand under a raised bucket: lower it to "
     "the ground before getting off."),
    (r"\bgrease gun\b[^?]*\b(?:won'?t pump|not pumping|isn'?t pumping|won'?t work|air ?lock\w*|losing prime)\b",
     "A grease gun that won't pump: it's air-locked. Loosen the head a turn, pull the plunger rod back, push it"
     " in to burp the air out the threads until grease shows, then tighten and pump. With a bulk refill, pack "
     "it without gaps. Check the coupler isn't worn or clogged (it should click onto the zerk) and the zerk "
     "itself isn't plugged: a new zerk costs little."),
    (r"\bstump grinder\b[^?]*\b(?:teeth|cutters?)\b[^?]*\b(?:dull|worn|broken)\b|\bstump grinder\b[^?]*\b(?:won'?t cut|isn'?t cutting)\b",
     "Dull stump grinder teeth: carbide teeth get turned to a fresh edge or replaced; most are bolted on with "
     "pockets, so rotate them a third turn if they're the round kind. Rocks and dirt dull them fastest: dig "
     "around the stump and rinse it first. Work slowly in shallow sweeps, and wear a face shield and chaps: "
     "chips fly, and keep others well back."),
    (r"\b(?:weed ?eater|string trimmer|weed ?wacker|weed whacker|trimmer)(?:'s)? line\b[^?]*\b(?:break\w*|snap\w*)\b|"
     r"\bline\b[^?]*\b(?:keeps? (?:breaking|snapping))\b[^?]*\b(?:weed ?eater|trimmer)\b",
     "Trimmer line that keeps breaking: old line goes brittle, so soak the spool in water overnight or buy fresh; use "
     "the diameter your trimmer's head says (too thin snaps); wind it tight and even, without crossing; and cut with "
     "the tip of the line, not against fences, rocks or the edge of a walk. A twisted or square line lasts longer."),
    (r"\bmower\b[^?]*\b(?:leav\w*|leaves) (?:strips|stripes|rows|tufts|patches) of (?:uncut|long) grass\b|\buncut strips\b|\bmower\b[^?]*\b(?:leav\w*|leaves) (?:strips|tufts)\b|"
     r"\bmower\b[^?]*\b(?:cut\w*|mow\w*) (?:uneven\w*|crooked|choppy|ragged)\b|\buneven (?:cut|mowing)\b",  # uneven: sweep 515
     "A mower leaving strips of uncut grass: overlap each pass by a third, slow down in thick grass, and mow it dry. "
     "Strips on one side: a dull or bent blade (sharpen or replace it), a deck that isn't level (check the tire "
     "pressures and the height settings on every wheel), or grass packed under the deck. Pull the plug wire before "
     "reaching under."),
    # sweep 515: a mower's belt off (the model's)
    (r"^(?![^?]*\b(?:serpentine|timing|truck|car|engine fan|dryer|washer|treadmill|sander)\b)[^?]*?\b(?:mower|deck|drive)\b[^?]*\bbelts?\b[^?]*\b(?:came off|comes off|coming off|keeps (?:coming|slipping|falling) off|fell off|off the pulley|slipping|broke)\b|"
     r"\bbelts?\b[^?]*\b(?:came|keeps coming|fell) off\b[^?]*\bmower\b|\bbelt back on\b[^?]*\b(?:mower|deck)\b",
     "A mower belt off: key out, spark plug wire off, PTO off, parking brake set. Lower the deck to its lowest, take "
     "off the belt covers, and route the belt by the diagram on the deck (or under the seat), around the idler last, "
     "pulled by the tensioner arm, never by hand near a pulley. If it keeps coming off: a stretched or glazed belt, a "
     "worn idler or pulley bearing (spin each: it should be quiet and not wobble), a weak tensioner spring, a bent "
     "belt guide, or grass packed around the pulleys. Clean the deck top and replace the belt with the exact part "
     "number."),
    (r"\bpressure washer\b[^?]*\b(?:no|low|lost|losing|weak) pressure\b|\bpressure washer\b[^?]*\b(?:pulsing|surging)\b",
     "A pressure washer with no pressure: the water supply first, a hose with full flow and the inlet screen clean; "
     "then the nozzle (a clogged tip or the wide soap tip on), air in the pump (run it with the trigger held and no "
     "nozzle for a minute), and the unloader valve. Pulsing is usually air or a clogged nozzle. A pump that froze "
     "with water in it may be cracked."),
    (r"\b(?:wrong (?:fuel|gas)|diesel|straight gas|e85)\b[^?]*\bin (?:my|the|our) (?:generator|mower|lawn ?mower|"
     r"chainsaw|tiller|weed ?eater|trimmer|leaf blower|log splitter|pressure washer)\b",
     "Wrong fuel in a small engine: don't start it (if it's running, shut it off). Drain the tank and the "
     "carburetor bowl (most have a drain screw), get rid of that fuel properly, and refill with the right one. Diesel "
     "in it: change the spark plug too. A two-stroke run on gas with no oil can seize in minutes: if it ran, have it "
     "checked for compression before trusting it."),
    (r"\bwrong oil\b[^?]*\b(?:mower|generator|tiller|tractor|engine|chainsaw|splitter|pressure washer)\b",
     "The wrong oil in a small engine: a different weight (10W-30 for SAE 30) for a short while is fine, change it "
     "at the next service. Two-stroke oil, gear oil, hydraulic fluid, or it's overfilled: drain it and refill to the "
     "full mark with what the manual says before running it. Smoke, a knock, or it ran low on oil: stop and get it "
     "checked."),
    (r"\btractors?\b[^?]*\b(?:leaning|tipping|tilting|sliding|tippy)\b[^?]*\b(?:hill|slope|bank|side ?hill|ditch|grade)\b|"
     r"\btractors?\b[^?]*\b(?:feels? like it'?s going to|about to|going to) (?:tip|roll|flip)\b",
     "A tractor leaning on a slope: don't turn uphill (that's how they roll) and don't jump off. Lower any raised "
     "loader or implement slowly to the ground, then turn the front downhill gently and drive straight down in low "
     "gear, or back straight down the way you came. Wear the seatbelt with the roll bar up, always: it's what saves "
     "you if it goes over. Mow steep banks across the slope only with wide-set wheels, or not at all."),
    (r"\btractors?\b[^?]*\b(?:stuck|buried|bogged|mired)\b(?! in (?:gear|neutral|park|reverse|first|high|low))",
     "A tractor stuck: don't chain anything to the rear axle, the seat or the top link and pull forward: the tractor "
     "flips backward over the hitch in a second, and it kills people every year. Hitch only to the drawbar, set "
     "low, and pull straight. Back out the way you came first, with the front-wheel drive in and the differential "
     "lock on. Being pulled out: chain to the front frame or the drawbar of the stuck one, pull slow and steady, "
     "and everyone stands clear of the chain."),
    (r"\b(?:baler|chopper|combine|mower|bush ?hog|brush ?hog|rotary cutter|tiller|snow ?blower|auger|grinder|mixer|(?:wood )?chipper)\b"
     r"[^?]*\b(?:keeps? (?:jamming|plugging|clogging)|is (?:jamming|plugging|clogging)|jammed|plugged|clogged)\b",
     "Before clearing any jam: PTO off, engine off, key in your pocket, and wait for everything to stop turning. "
     "Most farm hand injuries are someone pulling a jam out with the machine running; a roller stopped by the jam "
     "lunges once it's free. Then clear it with a stick. A baler that keeps plugging: drive slower or make the "
     "windrows even, hay too wet or too dry, dull knives, or the shear bolt and the pickup timing."),
    (r"\b(?:pto|power take ?off)(?: shaft)?\b[^?]*\b(?:wobbl\w*|bent|whipping|vibrat\w*|shaking|guard (?:is )?(?:broken|missing|cracked))\b",
     "A PTO shaft wobbling or whipping: stop now, PTO off, engine off. A bent shaft or a worn U-joint can come apart "
     "and fly. Check the shaft is the right length (not bottoming out or nearly pulling apart when you turn), the "
     "U-joints for play, and the guard spins freely and is whole: a bare shaft wraps clothing and hair at 540 turns "
     "a minute. Never step over a turning shaft."),
    (r"\b(?:post ?hole digger|auger)\b[^?]*\b(?:stuck|jammed|caught|won'?t come out)\b",
     "An auger stuck in the ground: PTO off and engine off first. Don't try to lift it out with the 3-point while "
     "it's caught: it can pull the tractor's back end up or snap the shaft. Unhook the PTO shaft, then turn the "
     "auger backward by hand with a big pipe wrench or a bar on the gearbox input, and lift as it comes. Dig around "
     "it with a spade if it's a root or a rock."),
    (r"\b(?:grinder|cutoff|cut-off) wheel\b[^?]*\b(?:cracked|chipped|broken|wobbl\w*)\b|\b(?:cracked|chipped) "
     r"(?:grinding|grinder|cutoff) wheel\b",
     "A cracked or chipped grinding wheel: don't run it again, even once. It can burst at full speed and throw "
     "pieces like shrapnel. Unplug it, take the wheel off and throw it away. Before mounting a new one, check its "
     "speed rating beats the grinder's, ring-test it (tap it hanging: a clear ring is sound, a dull thud is "
     "cracked), keep the guard on and stand to the side when you start it."),
    (r"\btable ?saw\b[^?]*\b(?:kick\w* ?back|kicking|threw|throwing|shot)\b",
     "A table saw kicking back: stop using it until it's set up right. The riving knife or splitter goes on behind "
     "the blade, every cut. Rip with the fence, crosscut with the miter gauge, never both and never freehand. Stand "
     "to the side of the blade, not behind it, use a push stick and featherboards, and keep the blade sharp, clean "
     "and parallel to the miter slot (a fence toed in pinches the wood)."),
    (r"\btractors?\b[^?]*\bhydraulics?\b[^?]*\b(?:stopped|quit|not working|won'?t (?:work|lift)|slow|weak|dead)\b|"
     r"\bhydraulics?\b[^?]*\btractors?\b[^?]*\b(?:stopped|quit|not working|won'?t (?:work|lift))\b",
     "Tractor hydraulics stopped: lower anything raised first, and never work under a loader or implement held up "
     "by hydraulics alone (block it). Then check the fluid level (most share it with the transmission: check with "
     "the loader down), a clogged filter (often the cause when it's slow and whines), a leak at a hose or a fitting "
     "(never feel for it with your hand), and the remote valve lever. Cold fluid is slow until it warms."),
    (r"\bchain ?saw\b[^?]*\b(?:stuck|pinched|bound|jammed) in\b",
     "A chainsaw stuck in the log: stop the saw. Don't yank it or try to rev it out. Drive a plastic wedge into the "
     "cut behind the bar to open it, or lift the log end with a bar, and the saw comes free. A second saw cutting "
     "nearby frees it too, well away from the stuck one. Next time, read which side is under compression and cut "
     "that side last, with wedges in the back of the cut."),
    (r"\bchain ?saw\b[^?]*\b(?:keeps? (?:stalling|dying|cutting out)|stalls|dies (?:when|under))\b",
     "A chainsaw that keeps stalling: the air filter first (clogged with dust), then the fuel: fresh gas mixed at "
     "the right ratio, the fuel filter in the tank, a cracked fuel line. Stalling at idle: the idle screw (T or LA) "
     "turned up a little. Stalling when you cut: a dull chain makes it bog, or the carburetor needs adjusting or "
     "cleaning, and the spark arrestor screen in the muffler clogged."),
    (r"\bchain ?saw\b[^?]*\bsmok\w*\b",
     "A chainsaw smoking: from the bar and chain, it's running dry: check the bar oil tank and that oil flings off "
     "the tip onto a stump, and clean the oiler hole. From the cut: a dull chain burns rather than cuts (fine dust "
     "instead of chips). Blue smoke from the exhaust is too much oil in the mix. Stop if it's the bar, or it seizes."),
    (r"\b(?:mower|deck)\b[^?]*\b(?:vibrat\w*|shak\w*|wobbl\w*)\b",
     "A mower vibrating: stop the engine and pull the plug wire before you look under. Usually a blade bent or out "
     "of balance (hit a rock or a stump): balance it on a nail after sharpening, or replace it. Then a spindle "
     "bearing (wobble in the blade), a worn belt or idler pulley, or grass caked under the deck. Don't keep mowing "
     "with a hard vibration: a blade can break off."),
    (r"\btractor\b[^?]*\b(?:tire|tyre)\b[^?]*\b(?:flat|low|leak\w*)\b",
     "A flat tractor tire: rear tires are often filled with liquid ballast (calcium or beet juice) and weigh a lot, "
     "and old split-rim wheels can blow apart: call a farm tire service that comes to you. Never inflate a split "
     "rim without a cage. A front tire or a small one: block the wheels, jack under the axle on solid ground, and "
     "a tire shop can plug or tube it."),
    (r"\btractors?\b[^?]*\bbrakes?\b[^?]*\b(?:weak|soft|don'?t (?:hold|stop|work)|won'?t (?:hold|stop))\b",
     "Tractor brakes weak: on the road, lock the two pedals together so it doesn't swerve. Check the adjustment "
     "(free play at the pedal; each side is adjusted to match), the brake fluid if it has hydraulic brakes, and "
     "wet brakes in the axle housing mean the transmission oil is right or contaminated. Don't drive it on a slope "
     "or with a load until they hold."),
    (r"\btractors?\b[^?]*\b(?:won'?t|doesn'?t|will not) (?:go (?:in|into) )?(?:reverse|back up)\b",
     "A tractor that won't go in reverse: on a hydrostatic, check the fluid level and the linkage from the pedal "
     "(a pin out or a rod bent), and that the parking brake is fully released. On a shuttle or gear drive, the "
     "clutch isn't releasing fully (adjust the free play) or the shift linkage. Grinding means the clutch."),
    (r"\b(?:air )?compressor\b[^?]*\b(?:won'?t|doesn'?t|isn'?t|not) (?:build|building|make|making|hold|holding)(?: up)? "
     r"(?:pressure|air)\b",
     "An air compressor that won't build pressure: listen for a leak (soapy water on the fittings, the hose and the "
     "tank drain), and drain the tank (water takes up room). Then the intake filter, and a failed check valve "
     "(air hissing back out the unloader when it stops) or worn piston rings or reed valves (it runs and runs). "
     "Never let a tank stay rusty: drain it after each use, and replace one that's rusted through."),
    (r"^(?![^?]*\b(?:cold|winter|freez\w*|below zero)\b)[^?]*?\btractors?\b[^?]*\b(?:won'?t|doesn'?t|will not) (?:start|crank|turn over)\b",
     "A tractor that won't start, in order: the safety switches (in neutral, the clutch pushed in, the PTO off, "
     "someone in the seat; a bad seat or clutch switch stops it cranking); the battery and its cables (clean, "
     "tight, over about 12.4 V; a slow crank is the battery); the fuel (enough of it, a clogged filter, water in it, "
     "and on a diesel, air in the lines after running dry: bleed them at the filter and injection pump); and on a "
     "diesel, the glow plugs or grid heater (wait for the light). Never jump the starter across its terminals with "
     "it in gear: a tractor that starts in gear runs over people."),
    (r"^(?![^?]*\bwhite smoke\b)[^?]*?\b(?:lawn ?mowers?|mowers?|weed ?eaters?|string trimmers?|tillers?)\b[^?]*\bsmok\w*\b",
     "A mower smoking, by the color: blue or white puffs right after it was tipped on its side (or overfilled) is oil "
     "in the cylinder or on the muffler, and burns off in a few minutes; tip it with the spark plug up next time, and "
     "check the dipstick isn't over full. Blue smoke that never stops means worn rings or a valve: a shop job, or a "
     "new mower. Black smoke is too much fuel: a dirty air filter (clean or replace it), the choke left on, or the "
     "carburetor. Smoke from under the deck with a burning smell: grass packed on the muffler or a belt slipping, so "
     "stop it, pull the plug wire, and clean it out once it's cool."),
    (r"\b(?:mowers?|tillers?|rototillers?|small engines?|weed ?eaters?|string trimmers?)\b[^?]*\b(?:after (?:the )?winter|for spring|in (?:the )?spring|this spring)\b"
     r"|\b(?:after (?:the )?winter|in (?:the )?spring|for spring)\b[^?]*\b(?:mowers?|tillers?|rototillers?)\b",
     "Getting a mower or tiller going in spring: disconnect the spark plug wire first, before touching a blade or "
     "tines. Drain gas left in it over winter without stabilizer (stale gas is the usual reason it won't start) and "
     "fill with fresh, fit a new spark plug or clean and gap the old one, clean or replace the air filter, and change "
     "the oil. Sharpen or replace the mower blade; on a tiller check the tines and the gearbox oil if it has a fill "
     "plug. Grease the fittings and check the belts. Still won't start on fresh gas with a good spark: the "
     "carburetor is gummed, so clean its bowl and jet or fit a new one."),
    (r"\b(?:de-?winteriz\w*)\b|\b(?:camper|rv|travel trailer|motorhome|fifth wheel)\b[^?]*\b(?:in (?:the )?spring|for spring|after (?:the )?winter|out of storage)\b",
     "De-winterizing a camper: set the water heater bypass back to normal and run fresh water through every faucet, "
     "the shower and the toilet, hot and cold, until the antifreeze is gone. Sanitize the fresh tank and lines with "
     "about 1/4 cup of household bleach per 15 gallons, let it stand 4 to 12 hours, then drain and flush until there's "
     "no bleach smell. Put the water heater's drain plug or anode back and fill the heater before turning it on (run "
     "empty, its element burns out). Then look for leaks, charge or put back the batteries, check the propane joints "
     "with soapy water, test the smoke, carbon monoxide and propane alarms, check the tires' pressure and age, and "
     "look over the roof seals for cracks."),
)

WINTER_GEAR = (  # a winter sweep (2026-12-13): a camper, a boat, a battery in the cold, the generator, checked first
    # a seventy-sixth mixed day (2026-12-15): weather on the homestead, said as it happened
    (r"\bgenerators?\b[^?]*\b(?:won'?t|can'?t|doesn'?t|will not|hard to) start\b[^?]*\b(?:cold|winter|freezing|frozen)\b|\b(?:cold|winter|freezing)\b[^?]*\bgenerators?\b[^?]*\b(?:won'?t|doesn'?t|will not) start\b",
     "A generator that won't start in the cold: check the oil first. Thick summer oil drags in the cold, and a "
     "low-oil sensor stops many from starting at all, so use the cold-weather weight the manual gives (often "
     "5W-30) and fill it to the line. Choke fully on, and expect a few more pulls than usual. Old gas is the "
     "next cause: gas a month or two old without stabilizer, or water in it that freezes in the line or "
     "carburetor, so drain it and use fresh. A battery start may be too weak in the cold: charge the battery or"
     " pull-start it. Store it somewhere sheltered and start it once a month, and once it's running, outdoors "
     "only, 20 ft from the house."),
    (r"\bwinteriz\w*\b[^?]*\b(?:camper|rv|travel trailer|motorhome|fifth wheel|pop-?up)\b|\b(?:camper|rv|travel trailer)\b[^?]*\bwinter\w*\b",
     "Winterizing a camper: drain the fresh, gray and black tanks (dump and flush the black first), open the low-point "
     "drains and every faucet, and drain the water heater (power off, cold, then the plug or anode out). Then put the "
     "water heater on bypass and either blow the lines out with compressed air (under about 40 psi) or pump pink RV "
     "antifreeze through until it runs pink at every faucet, toilet and the outside shower, and pour a cup down each "
     "drain. Battery out or on a maintainer, propane off, food out, rodent-proof the gaps, and a cover that breathes."),
    (r"\bwinteriz\w*\b[^?]*\bboats?\b|\bboats?\b[^?]*\b(?:winteriz\w*|for (?:the )?winter|over ?winter)\b",
     "Winterizing a boat: fill the tank about 95% with stabilizer and run it through; change the engine oil and "
     "filter while warm, and the lower unit gear oil (milky oil means water got in); fog the cylinders; flush the "
     "cooling system and drain it (or pump in non-toxic antifreeze) so no water freezes in the block; grease the "
     "fittings; battery out or on a maintainer; clean, dry and cover it, and store it off the water and slightly "
     "bow-up so rain drains. Your engine's manual has its own steps."),
    (r"^(?![^?]*\b(?:solar|bank|household|aa|aaa|lithium|power station|phone|laptop)\b)[^?]*?\b(?:car |truck |vehicle )?"
     r"batter(?:y|ies)\b[^?]*\b(?:cold|winter|freez\w*)\b",
     "A car battery and the cold: a battery has about a third less power at freezing and half at 0 F, while the "
     "engine needs more to turn, so a weak one fails on the first cold morning. Have it load tested in the fall "
     "(free at parts stores) and replace one over 4 or 5 years old; clean the terminals; keep it charged with a "
     "battery maintainer (trickle charger) if the vehicle sits or only takes short trips; a block heater eases the "
     "load. A fully charged battery won't freeze until about -70 F; a dead one can freeze near 20 F."),
    (r"\bgenerators?\b[^?]*\b(?:winter|cold|ready|storm season)\b|\b(?:winter|cold)\b[^?]*\bgenerators?\b",
     "Getting a generator ready for winter: fresh fuel with stabilizer (or run it dry for storage), an oil change to "
     "the weight the manual gives for the cold (often 5W-30), a clean air filter and spark plug, and a test run under "
     "load once a month. Keep a battery start on a maintainer. Run it only outdoors, 20 ft from the house with the "
     "exhaust away from doors and windows (carbon monoxide kills), under a canopy or cover made for it in snow, never "
     "in the garage. A transfer switch or interlock, never a backfeed cord."),
)


EQUIP_TWO = (  # a hundred-and-twenty-sixth mixed day (2026-12-17): outdoor gear's troubles said as they are
    (r"\bchain\b[^?]*\b(?:dull|not cutting|won't cut|smok\w*|sawdust|cuts crooked|cutting crooked)\b|"
     r"\b(?:dull|sharpen\w*)\b[^?]*\bchainsaw\b|\bchain ?saw\b[^?]*\b(?:dull|won't cut|not cutting|cuts crooked|(?:cuts|pulls|is pulling|cutting) (?:to (?:one|the) side|to the (?:left|right)|at an angle))\b",  # pulls: sweep 552
     "A dull chainsaw chain: it makes fine dust instead of chips, you have to push it, or it smokes or cuts crooked. "
     "Sharpen it with a round file of the chain's size (on the chain's box or the bar) in a file guide, at the angle "
     "marked on the cutters (usually 30 degrees), the same number of strokes on every tooth, pushing away from you; "
     "file the depth gauges down every few sharpenings. Saw off and engine stopped, gloves on. Hitting dirt or a rock "
     "dulls it in a second: keep the tip out of the ground. A chain filed past the wear line, or with broken teeth, "
     "is a new chain. One that cuts crooked when it's sharp was filed more on one side (even the cutters up, left "
     "and right, to the shortest), or the bar's rails are worn uneven: file them flat or flip the bar."),
    (r"\bchain\b[^?]*\b(?:keeps? (?:coming|falling|jumping|throwing) off|came off|comes off|falls off|jumped off|"
     r"thrown)\b[^?]*\b(?:chainsaw|saw|bar)\b|\bchainsaw\b[^?]*\bchain\b[^?]*\b(?:coming|falling|jumping|came|comes) off\b",
     "A chainsaw chain that keeps coming off: almost always too loose. With the saw off and cool, loosen the bar nuts, "
     "lift the bar's nose and turn the tensioner until the chain sits snug on the bar's underside but still pulls "
     "around by hand (gloves), then tighten the nuts with the nose held up. Check it again after a few cuts; a new "
     "chain stretches. If it still throws: a worn bar (a groove spread or a burr on its edges: file the burr, flip the "
     "bar), a worn drive sprocket, or a chain that doesn't match the bar. Never cut with a loose chain: a thrown one "
     "can hit you."),
    (r"\b(?:log ?splitter|wood ?splitter|splitter)\b[^?]*\b(?:leak\w*|dripping|losing (?:oil|fluid))\b|"
     r"\b(?:leak\w*)\b[^?]*\b(?:log ?splitter|wood ?splitter)\b",
     "A leaking log splitter: shut it off and let the pressure off before touching anything; a pinhole leak in a "
     "hydraulic hose can inject oil through skin (that's an emergency room visit at once), so feel for leaks with "
     "cardboard, never a hand. Then find where it drips: a fitting (snug it, don't crank it), a hose (replace it with "
     "one of the same pressure rating), the cylinder's rod seal (oil on the rod: it needs a seal kit), or the pump's "
     "shaft seal. Top up with the hydraulic fluid its manual names, and check the filter."),
)


EQUIP_THREE = (  # a hundred-and-fifty-ninth mixed day (2026-12-17): farm machines said as they are; its disc harrow row
    # first (a harrow that won't cut isn't told what a harrow is), the rest last
    (r"\b(?:disc|disk)(?: harrow)?\b[^?]*\b(?:isn'?t|not|won'?t|doesn'?t) (?:cutting|cut|digging|dig|going in|penetrat\w*)\b",
     "A disc harrow not cutting in: add weight (it needs it, especially in hard or dry ground: blocks or a weight "
     "tray), set the gangs to a steeper angle, and check the blades: dull, worn-small discs ride on top, so measure "
     "them against new (replace when an inch or two smaller). Go slower in sod. Ground too dry or too wet won't work "
     "either: wait a few days after a rain."),
    (r"\b(?:front end )?loader\b[^?]*\b(?:won'?t|doesn'?t|can'?t|not) (?:lift|raise|go up|hold|work)\w*\b",
     "A loader that won't lift: check the hydraulic fluid first, with the bucket down (low fluid, or milky from "
     "water, is the usual cause), then the quick couplers (fully seated; a half-seated coupler blocks flow), the "
     "filter, and a load past its rated weight. Slow and weak when cold is thick fluid: let it warm up. Never get "
     "under a raised loader; lower it or block it."),
    (r"\b(?:mower|deck)\b[^?]*\bscalp\w*\b",
     "A mower scalping: raise the deck a notch, mow bumpy spots at an angle, and slow down on uneven ground. Check the "
     "tire pressure on both sides (a low tire tilts the deck) and that the deck is level side to side and a little "
     "lower in front than in back (about 1/4 in). Worn or missing anti-scalp wheels let it dig in at the edges."),
    (r"\b(?:zero[- ]?turn|ztr|mower)\b[^?]*\b(?:pulls?|pulling|drifts?|drifting|veers?|tracks?) (?:to )?(?:one side|the left|the right|left|right)\b",
     "A zero-turn pulling to one side: check both rear tires' pressure first (they must match). Then the steering "
     "levers' tracking adjustment (a bolt or knob at each lever, or at the pump) so both wheels turn the same speed "
     "with the levers full forward. On a hydrostatic, low or old fluid in one side's pump, or the bypass lever left "
     "half open, does it too."),
    (r"\btrailer\b[^?]*\b(?:tire|tyre)\b[^?]*\b(?:blew|blown|blowout|exploded)\b|\btrailer\b[^?]*\bblow ?out\b",
     "A trailer tire that blew: pull well off the road, hazards on, chock the wheels. Jack the frame (never the axle "
     "unless the manual says so) or run the good tire on the same side up onto a ramp or block, swap the spare on, "
     "and torque the lug nuts in a star pattern, then again after 50 miles. Trailer tires blow from underinflation, "
     "overloading, heat and age: run them at the pressure on the sidewall, and replace them every 5 or 6 years "
     "however much tread is left (the date is on the sidewall)."),
    (r"\bbaler\b[^?]*\b(?:isn'?t|not|won'?t|doesn'?t) (?:tying|tie|knotting)\b|\bbaler\b[^?]*\bknott?er\b|\bmiss(?:ing|ed) (?:ties|knots)\b",
     "A square baler not tying: look at what the twine does. Twine in the bale but no knot: the billhook isn't "
     "turning or the twine disk isn't holding (tighten the twine holder spring a little). Twine broken: the tension "
     "is too tight, or a burr on the needle or billhook. Use the twine made for your baler, thread it by the manual's "
     "diagram, and grease the knotter. Shut it off and wait for the flywheel to stop before reaching in."),
    (r"\btractor\b[^?]*\b(?:hard|tough|won'?t|grinds?|grinding) (?:to )?(?:shift|go into gear|get into gear)\b|\btractor\b[^?]*\bgears? (?:grind|clash)\w*\b",
     "A tractor hard to shift: stop completely before shifting gears (most older tractors aren't synchronized), and "
     "push the clutch all the way down. Grinding or no gear at all is a clutch that isn't fully releasing: adjust the "
     "pedal's free play to the manual (often about an inch). Stiff in the cold is thick oil in the transmission. A "
     "worn clutch, or linkage that's bent or loose, needs a mechanic."),
)


def equipment_rule(context, words: str = "") -> Optional[str]:
    """Pure logic. The machine's rule of thumb or first steps his words ask about (`SPRING_GEAR`, a mower, tiller or
    camper out of winter storage and urgent trouble, a tractor on a slope or a jam, first; `WINTER_GEAR`, a camper, a boat,
    a battery in the cold and the generator for winter, next; `BIKE`, bicycles and carts, then
    `ENGINE`, small engines, then
    `RIGGING`, straps, chains and winches, then `TOOLCARE`, hand tools and sharpening, first, then `RULES`, then `BIKE_TWO`, a
    second round of bicycles, then `TRACTORS`, a third round of tractors, then `EQUIP_TWO`, a dull or thrown chainsaw
    chain and a leaking log splitter: sweep 126, then `EQUIP_THREE[1:]`, a loader that won't lift, a mower
    scalping, a zero-turn pulling, a trailer tire that blew, a baler not tying, a tractor hard to shift: sweep 159;
    its disc harrow not cutting first of all), or None."""
    said = str(words or "")
    for pattern, answer in EQUIP_THREE[:1] + SPRING_GEAR + WINTER_GEAR + BIKE + ENGINE + RIGGING + TOOLCARE + RULES + BIKE_TWO + TRACTORS + EQUIP_TWO + EQUIP_THREE[1:]:
        if re.search(pattern, said, re.I):
            return answer
    return None


def register_equipment_rule_actions(registry) -> None:
    """Registers equipment_rule (the Garage's, in its maintenance domain): read only, his own words."""
    from core.assistant_actions import AssistantAction

    registry.register(AssistantAction(
        name="equipment_rule", domain="maintenance",
        description="The homestead's machines: a tractor's size and attachments, implement and PTO horsepower, a "
                    "3-point hitch's lift, greasing, a diesel's white smoke, cold starts and bleeding, gas or diesel, "
                    "storing a mower, a mower blade, bar oil, transmission fluid, a check engine light, an oil change, "
                    "a serpentine belt, a tractor tire, a hydraulic leak.",
        parameters={"type": "object", "properties": {"question": {"type": "string", "description": "his words"}},
                    "required": []},
        handler=lambda c, a: equipment_rule(c, str(a.get("question") or "")) or (
            "Which machine and job? I know tractors and implements, diesels, mowers, chainsaw oil, fluids, the check "
            "engine light, oil changes, belts, tires and hydraulic leaks."),
        prompt_arg="question", trigger_phrases=("check engine light", "sharpen a mower blade", "hydraulic leak")))
