"""
core.house_fixes
==================

The house's everyday fixes, in code (a house sweep, 2026-12-02: each went to the model). A winter sweep (2026-12-13)
put `WINTER_HOUSE` first (after a spring sweep's `SPRING_HOUSE`, 2026-12-13: spring cleaning, the roof, outdoor water back on): drafts under doors, ice on the steps, salt on concrete. `house_fix` answers by what
his words ask (`RULES`, each needing its own subject, with the danger said first where there is one): a running or
weak toilet, a clogged drain or toilet, a dripping faucet, a tripped or tripping breaker, a GFCI that won't reset, a
hole in drywall, a squeaky or sticking door, a water heater with no hot water, a pilot light, a furnace that won't
come on, a leaking roof, a drafty window, mold, mice, ants, a dryer vent, a jammed garbage disposal, a weak shower,
and (a sweep, 2026-12-03) a tub or shower recaulked; and (a home-repair sweep, 2026-12-10) a smelly sink or drain,
clicking in the walls, finding a stud, bleeding a radiator and a well pump that won't stop. And (a cleaning
sweep, 2026-12-10, `CLEANING`) never mixing bleach, rust off tools, cast iron, fruit flies, a carpet stain, the
washing machine, sharpening knives, descaling a coffee maker, skunk smell on a dog, hard water stains, grease off
hands, sap off a vehicle, spiders and a musty basement. A home-systems sweep (2026-12-11) added what never goes in a
septic system, finding the tank and its failing signs (and `SEPTIC`, a second round checked first: its
leach field, trees over it, additives, bleach, a sewage smell outside), flushing a water heater, its noises and elements, a furnace
short cycling, cleaning a chimney, a sump pump, a well's pressure switch and tank, finding a water leak, a door knob,
a light fixture, a ceiling fan and a humid house. A second cleaning sweep (2026-12-11, the last `CLEANING` rows)
added mice cleaned up safely (the CDC's way, ahead of keeping them out), blood, grease, sweat and other stains,
musty towels, an oven, grout, a mattress, pet hair, mud in carpet, a microwave, homemade cleaner, streak-free
windows, stink bugs, wool, a dishwasher, smoke smell, laundry detergent, bed bugs, a smelly drain and candle wax. A repair sweep
(2026-12-11, the first `RULES` rows) added a faucet cartridge, low water pressure, a toilet's wax ring, a dripping
shower head, regrouting, a squeaky floor, cleaning gutters, a window that won't stay up, rescreening, weatherstripping,
insulating an attic, a furnace filter and a leaking pipe. A home-repair sweep two (same day, ahead of those) added
a door that won't latch, a nail pop, old caulk, painting a room and its finish, a loose stair railing, a shingle, a
sagging gutter, a cracked concrete step, sealing a driveway and peeling paint. A laundry and cleaning sweep (same day) added, first in
`CLEANING`: grass, red wine, coffee, ink and mud stains, a down jacket, shrinking, wash temperature, whitening without
bleach, drying in winter, ironing, wrinkles without an iron, a smell in a car, a stained toilet, a glass stove top,
disinfecting without bleach and a cast iron sink (never the pan's answer). A heating and cooling sweep (same day,
`HEATING`, first after the exclusion) added furnace filters' MERV, a furnace blowing cold or smelling of burning,
thermostat settings, an AC not cooling or freezing up, cleaning a condenser and a window unit, sizing a room AC, a
heat pump, SEER, a lower heating bill, R-values (window and door drafts widened on their older rows), smart thermostats, indoor humidity,
condensation, cooling without AC, a ceiling fan in winter, a mini-split, heating a garage or a room cheaply and
radiant floors. Sweep 213 (2026-12-19) added a leak under a sink (the trap, the supply lines, the faucet) and let a
furnace that "isn't kicking on" reach its row. A plumbing sweep (same day, `PLUMBING`, after those) added a drain snake, a toilet's water level,
sweating and rocking, a fill valve and flapper, replacing a faucet, a P-trap, the main shutoff (a running outdoor spigot
widened on core/water_system's leaking-faucet row), push-fit fittings, PEX, low hot water pressure, a water heater's life and size, tankless, a shower valve, cleaning a
shower head and a backflow preventer (banging pipes and a slow sink widened on their older rows).
An electrical sweep (same day, `ELECTRIC`, after those, `DEAD` the breaker-off rule each repair says) added what a
GFCI and an AFCI are, flickering lights (several rooms: an electrician today), 20 A against 15 A, outlets on a
circuit, a light to a fan, testing an outlet and reversed polarity, a voltage tester, ground wires and two-prong
outlets, adding an outlet, a subpanel or power to a shed, labeling a panel, extension cords, surge protectors, smoke
alarms placed and chirping, a junction box, a loose outlet and knob-and-tube.

The usual first fixes, said as such; a gas smell is core/first_aid_floor's (get out), and wiring past the breaker,
gas lines and a roof's height are a pro's. Read only.
A thirty-sixth mixed sweep (2026-12-14) puts plumbing troubles at the top of `FIXTURES`: a loose toilet seat, a
gurgling drain, a faucet handle, a dripping shower, a sink sprayer, sweating pipes, an outside faucet.
A thirtieth mixed sweep (2026-12-14) adds heating and electrical troubles to the top of `HEATING`: a blank
thermostat, a heat pump or AC, vents, a boiler, a dry house, a space heater, an attic fan, a dehumidifier, a
wobbling fan, a bulb burning out and a doorbell.
An interior finishing sweep (2026-12-13) puts `INTERIOR` first after the exclusion: taping drywall,
bathroom board, a ceiling crack, primer, covering a dark color, cabinets, cutting in, a house's outside, stripping house
paint and lead paint (by country, `_lead_paint`), laminate and vinyl plank, hardwood, tile and a backsplash, baseboard,
a door, crown molding, a heavy mirror, shelves, a basement wall, a new window, popcorn ceiling and wallpaper.
An appliance sweep (2026-12-13) adds `APPLIANCES`, checked before the exclusion and never for a hair dryer's or a
camper's (`_NOT_APPLIANCE`): a dishwasher, a washer, a dryer and its belt, a freezer, fridge coils, leaks, filters and
the ice maker, an oven, a gas burner, a microwave, a range hood, a dehumidifier, and how long appliances last.
A home safety sweep (2026-12-13) adds `SAFETY`, checked first: smoke alarms, fire extinguishers, an escape plan, a
first aid kit, locks and doors, cameras, a sliding door, childproofing, a space heater, a flood, a hurricane, radon,
the gas shutoff, stairs, bathroom slips, chemicals, and old paint and batteries.
An energy sweep (2026-12-13) adds `ENERGY` after `SAFETY`: thermostats, air leaks, windows, vents, fans, LEDs, the
biggest users, the water heater, heat pumps, solar's first questions, the meter, phantom loads, curtains, the attic,
an energy audit, outlets, the water bill and a drip's waste, and pipe insulation.
A wildlife sweep (2026-12-13) adds `CRITTERS` after `ENERGY`: raccoons, squirrels and bats, wasps and carpenter bees,
snakes, mice in a car, termites, carpenter and fire ants, ticks, fleas, cockroaches, mosquitoes, nesting birds,
woodpeckers, chipmunks, bears, possums and gophers.
A household pest sweep (2026-12-13) adds `CRITTERS_TWO` just before it: rats (never at the chickens' feed), pantry
moths, silverfish, house flies, the best mouse trap, ladybugs, drain flies, centipedes and keeping bugs out.
A second cleaning sweep (2026-12-13) adds `CLEANING_TWO` before `CLEANING`: soap scum, stainless, hardwood, a burnt
pot, a mug, baseboards, fans, blinds, a couch, pet odor, vomit and gum, a car's inside and seats, walls, a stove top, a
garbage can, a fridge, a deep-cleaned kitchen, a tub, a fireplace, a humidifier, a vacuum filter, pillows, sheets and
a kettle.
A second laundry sweep (2026-12-13) adds `LAUNDRY_TWO` before the cleaning rows: rust, paint and deodorant marks,
fading jeans, a weighted blanket, static, whites, workout clothes, towels, detergent, cold water, care symbols, a hat,
sneakers, pilling, a no-sew hem, a fitted sheet, winter clothes, moths and washing by hand.
A forty-fourth mixed sweep (2026-12-15) put at `APPLIANCES`' head a dryer running too hot (stop and unplug it), a
fridge or freezer too cold, a range hood that isn't pulling, a vacuum without suction, a full dehumidifier, a small
appliance that won't turn on and a softener's brine tank.
"""

from __future__ import annotations

import re
from typing import Optional

from core.logger import get_logger

log = get_logger(__name__)

_GAS = "If you smell gas (rotten eggs) at any point, don't light anything or flip switches: get out and call the gas company from outside."

# (what his words ask, the answer), checked in order; each needs its own subject
RULES = (
    # a home-repair sweep two (2026-12-11: each went to the model, and a house door's latch got a car's), first
    (r"^(?![^?]*\b(?:cabinet|cupboard)\b)(?:[^?]*\bdoors?\b[^?]*\b(?:won'?t|doesn'?t|will not|not) (?:latch|catch|stay (?:shut|closed))\b|[^?]*\b(?:latch|strike plate)\b[^?]*\b(?:miss\w*|line up|doesn'?t (?:catch|line))\b)",  # a cabinet's is its hinges' (sweep 469)
     "A door that won't latch: watch where the latch bolt hits the strike plate as you close it slowly. A few "
     "millimeters off: file the strike plate's opening wider with a metal file, or move the plate. Further: tighten "
     "the hinge screws (a 3 in screw through the top hinge into the stud pulls a sagging door back up). A door that "
     "springs back open needs a thinner weatherstrip or the strike moved in. A latch that doesn't spring out: a "
     "spray of dry graphite or replace the latch."),
    (r"\bnail pops?\b|\b(?:popped|popping) (?:drywall )?(?:nails?|screws?)\b",
     "Fixing a nail pop: drive a drywall screw into the stud about 1.5 in above and below the popped nail to pull "
     "the board tight, then either set the old nail below the surface or pull it and screw that spot too. Dimple each "
     "screw just below the paper without tearing it, cover with two or three thin coats of joint compound, sand, "
     "prime and paint."),
    (r"\b(?:remov\w*|get\w* (?:rid of|off)|strip\w*|scrap\w*)\b[^?]*\b(?:old )?(?:caulk|silicone)\b",
     "Removing old caulk: soften it with a caulk remover gel (or a hair dryer for silicone), then cut along both edges "
     "with a utility knife or a plastic caulk tool and peel it out. Scrape the rest with a plastic scraper, wipe the "
     "residue with mineral spirits (silicone) or rubbing alcohol, and clean any mold with a bleach solution. Let it dry "
     "fully, a day for a shower, before new caulk: new over old won't stick."),
    (r"\bhow (?:do|should|can) (?:i|we|you) paint (?:a |my |the |our )?(?:room|bedroom|wall|walls|ceiling|kitchen|bathroom|living room)\b",
     "Painting a room: move or cover the furniture, drop cloths down, outlet covers off, holes filled and sanded, "
     "walls washed if greasy, and painter's tape on trim. Prime patches and stains. Then the order: ceiling first, "
     "then cut in the walls' edges with a 2 to 2.5 in angled brush, then roll the walls in a W pattern while the cut "
     "edge is wet, top to bottom, two coats with the dry time between. Trim last. Pull the tape while the paint's "
     "still soft."),
    (r"\b(?:paint )?(?:finish|sheen)\b[^?]*\b(?:bathroom|kitchen|trim|ceiling|bedroom|living room|walls?|doors?)\b|"
     r"\b(?:flat|matte|eggshell|satin|semi-?gloss|gloss)\b[^?]*\b(?:or|vs\.?|versus)\b",
     "Paint finishes: flat or matte for ceilings and low-traffic walls (hides flaws, hard to wash); eggshell for "
     "living rooms and bedrooms; satin for kitchens, hallways and kids' rooms (washable); semi-gloss for bathrooms, "
     "trim and doors (resists moisture and scrubbing). A bathroom wants satin or semi-gloss, ideally a paint labeled "
     "for bathrooms with a mildewcide, and the fan run during and after showers."),
    (r"\b(?:loose|wobbl\w*|shaky)\b[^?]*\b(?:stair |hand ?)?rail(?:ing)?s?\b|\b(?:stair |hand ?)?rail(?:ing)?s?\b[^?]*\b(?:loose|wobbl\w*|shaky)\b",
     "Fixing a loose stair railing: find what moves. Brackets on the wall: their screws must reach a stud; move a "
     "bracket to a stud (a stud finder) or use a toggle bolt, with longer screws. A wobbly newel post at the bottom: "
     "a newel post fastener kit or a lag bolt through it into the framing, glued. Loose balusters: glue and a "
     "finishing nail, or a screw at an angle. A rail must hold a fall: if it won't stay solid, a carpenter."),
    (r"\b(?:replac\w*|fix\w*|repair\w*)\b[^?]*\b(?:shingles?|asphalt shingles?)\b|\bshingles?\b[^?]*\b(?:blew off|missing|torn|cracked|lifted)\b",
     "Replacing a shingle: on a dry, mild day (warm enough for shingles to bend, not so hot they tear), a harness "
     "or someone footing the ladder. Lift the shingle above with a flat bar to break its seal, pull the four nails of "
     "the damaged one (and the row above's nails through it), slide it out, slide the new one in, nail it under the "
     "flap above with roofing nails, and dab roofing cement under the tabs to seal them. Steep, high or wet: a roofer."),
    (r"\bgutters?\b[^?]*\b(?:sag\w*|pull\w* away|loose|falling|droop\w*)\b|\b(?:sag\w*|loose)\b[^?]*\bgutters?\b",
     "Fixing a sagging gutter: clean it out first (the weight of wet leaves is often the cause), then replace the old "
     "spikes and ferrules with hidden hangers screwed into the fascia every 2 ft (every 18 in where snow is heavy), "
     "into solid wood. Check its slope with a level: about 1/4 in down every 10 ft toward the downspout. Rotted "
     "fascia behind it gets replaced first. Ladder safety: level footing, three points of contact."),
    (r"\b(?:crack\w*|chipped|broken|crumbling)\b[^?]*\bconcrete (?:steps?|stairs?|stoop)\b|\bconcrete (?:steps?|stairs?|stoop)\b[^?]*\b(?:crack\w*|chip\w*|crumbl\w*)\b",
     "Fixing a cracked concrete step: chisel the crack or broken edge back to sound concrete, brush and vacuum it, "
     "and wet it. Small cracks: a concrete crack filler or polyurethane sealant. A broken corner or edge: a vinyl "
     "concrete patch or a repair mortar, built up in layers against a board clamped as a form, and troweled smooth. "
     "Keep it damp and off it for a day or two. Wide, moving or sunken steps: the base has failed; a mason."),
    (r"\bseal\w*\b[^?]*\b(?:drive ?way|asphalt|blacktop)\b|\b(?:drive ?way|asphalt|blacktop) seal\w*\b",
     "Sealing an asphalt driveway: every 2 to 3 years, on a dry day over about 50 F with no rain for a day after. "
     "Clean it (sweep, pull weeds, wash oil stains with a degreaser), fill cracks with a crack filler first, then "
     "pour sealer and spread it thin with a squeegee, edges with a brush; two thin coats beat one thick. Keep cars off "
     "24 to 48 hours. A new driveway waits 6 to 12 months; concrete takes a concrete sealer instead."),
    (r"\b(?:peel\w*|flak\w*|chipping|blister\w*)\b[^?]*\bpaint\b|\bpaint\b[^?]*\b(?:peel\w*|flak\w*|chipping|blister\w*)\b",
     "Fixing peeling paint: moisture is usually the cause, so find and fix it (a leak, gutters, wood touching soil). "
     "Then scrape off everything loose, sand the edges smooth, wash and let it dry fully, prime bare wood with an "
     "exterior primer, and give it two coats of exterior paint (porch floor paint for a floor). Paint on a dry, mild "
     "day, out of direct sun. In a house built before 1978, assume lead paint: wet scraping, no dry sanding, and test "
     "it first."),
    # a repair sweep (2026-12-11: each went to the model), first so older broad rows don't take them
    (r"\b(?:replac\w*|chang\w*|remov\w*|pull\w*)\b[^?]*\b(?:faucet|tap|shower|valve) cartridge\b|\bcartridge\b[^?]*\b(?:faucet|tap|shower)\b",
     "Replacing a faucet cartridge: shut the valves under the sink (or the main), open the faucet to drain it, and plug "
     "the drain so nothing falls in. Pry off the handle's cap, unscrew the handle, then the retaining nut or clip, and "
     "pull the cartridge straight out (a stuck one wants the maker's puller). Take it to the store to match it exactly, "
     "grease the new one's O-rings with plumber's silicone grease, line it up the way the old one sat (hot and cold), and "
     "put it all back."),
    (r"^(?![^?]*\b(?:shower|faucet|sink|tap|hose|toilet)\b)[^?]*?(?:\blow water pressure\b|\bwater pressure\b[^?]*\b(?:low|weak|bad|"
     r"dropped)\b)",  # one fixture's is its own row
     "Low water pressure: one fixture only, unscrew its aerator or shower head and soak it in vinegar to clear the "
     "scale; the whole house, check the main valve is all the way open, then the pressure regulator by the meter (city "
     "water) or the well's pressure switch and tank (a well, about 40 to 60 psi). A sudden drop everywhere can be a "
     "leak: watch the meter with everything off. Old galvanized pipes clog inside and need replacing."),
    (r"\b(?:replac\w*|chang\w*|new|install\w*)\b[^?]*\bwax ring\b|\btoilet\b[^?]*\bleak\w*\b[^?]*\b(?:base|floor|bottom)\b",
     "Replacing a toilet's wax ring: shut the water at the valve, flush and sponge the tank and bowl dry, and disconnect "
     "the supply line. Pop the bolt caps, take the nuts off, rock the toilet loose and lift it straight up onto "
     "cardboard. Scrape off the old wax, stuff a rag in the drain against sewer gas, check the flange isn't broken, set "
     "new bolts and a new ring, pull the rag, and lower the toilet straight down. Press it down evenly, snug the nuts a "
     "little at a time (overtightening cracks it), reconnect, and check for leaks."),
    (r"\bshower ?head\b[^?]*\b(?:drip\w*|leak\w*)\b|\b(?:drip\w*|leak\w*)\b[^?]*\bshower ?head\b",
     "A dripping shower head: a drip at the head with the water off is a worn cartridge or washer in the shower valve "
     "(the handle), not the head: shut the water, pull the handle and replace the cartridge to match. A leak where the "
     "head screws on: unscrew it, wrap the arm's threads with plumber's tape (clockwise), and replace the head's rubber "
     "washer."),
    (r"\bre-?grout\w*\b|\b(?:replac\w*|redo\w*|fix\w*)\b[^?]*\bgrout\b|\bgrout\b[^?]*\b(?:crumbl\w*|cracking|cracked|falling out|missing|coming out)\b",
     "Regrouting tile: rake the old grout out to at least 1/8 in deep with a grout saw or oscillating tool, careful of "
     "the tile edges, and vacuum it clean. Mix the new grout (sanded for joints over 1/8 in), press it in with a rubber "
     "float held at 45 degrees across the joints, and wipe the haze with a damp sponge after about 15 to 30 minutes. "
     "Let it cure (the bag says, often 2 to 3 days), then seal it. In a shower, caulk the corners and the tub joint, "
     "not grout."),
    # sweep 567: a loose or squeaky stair tread (the model's)
    (r"\b(?:loose|wobbly|squeak\w*|creak\w*|rocking)\b[^?]*\b(?:stair ?treads?|treads?|stairs?|steps?)\b(?![^?]*\b(?:porch|deck|outside|outdoor|concrete|brick|ladder)\b)"
     r"|\b(?:stair ?treads?|stairs?)\b[^?]*\b(?:loose|wobbl\w*|squeak\w*|creak\w*|mov\w*)\b(?![^?]*\b(?:porch|deck|outside|outdoor|concrete|brick|ladder)\b)",
     "A loose or squeaky stair tread: from below, if the underside is open, glue and screw wood blocks where the tread "
     "meets the riser, and tap glued shims into any gaps under the tread. From above: drill pilot holes and drive two "
     "or three trim-head screws (or ring-shank nails) at an angle through the tread into the stringer on each side, "
     "and into the riser below; countersink, fill and touch up. Powdered graphite or talc worked into the joint quiets "
     "a squeak for a while. A cracked or split tread gets replaced, not screwed: someone can fall through it."),
    (r"\b(?:squeak\w*|creak\w*)\b[^?]*\bfloor\w*\b|\bfloor\w*\b[^?]*\b(?:squeak\w*|creak\w*)\b",
     "A squeaky floor: from below, if you can reach it, drive a shim with wood glue into the gap between the joist and "
     "the subfloor, or screw a block alongside. From above: find the joist, then drive a trim-head screw (or a squeak-fix "
     "kit's breakaway screw) through the carpet or the board into it, and fill the hole on hardwood. Talc or powdered "
     "graphite worked into the joints quiets a board rubbing its neighbor."),
    (r"\bclean\w*\b[^?]*\bgutters?\b|\bgutters?\b[^?]*\b(?:clean\w*|overflow\w*|spill\w* over)\b",  # overflowing: a sixth mixed sweep
     "Cleaning gutters, in spring and late fall: a sturdy ladder on level ground at a 4 to 1 angle, someone holding it, "
     "never leaning out past the rails, and never near power lines. Scoop the debris into a bucket, then flush with a "
     "hose from the far end toward the downspout; a clogged downspout clears with the hose from the bottom or a plumber's "
     "snake. Guards cut the job. Too high or steep: a gutter service is cheap next to a fall."),
    (r"\bwindows?\b[^?]*\b(?:won'?t stay up|falls? (?:down|shut)|keeps falling|slides? down)\b",
     "A window that won't stay up: older wood windows hang on sash cords and weights; a broken cord is replaced by "
     "pulling the stop molding and the sash, tying on new cord, and setting it back. Newer windows use a spring or "
     "spiral balance in the side track: match it by the number stamped on it and swap it. Meanwhile, a block or stick "
     "props it, never a hand under a heavy sash."),
    (r"\b(?:replac\w*|rescreen\w*|fix\w*|repair\w*|patch\w*)\b[^?]*\b(?:window|screen door|door) screens?\b|"
     r"^(?![^?]*\b(?:phone|tv|television|laptop|computer|monitor|tablet|ipad|cracked)\b)[^?]*?\b(?:hole|tear|rip)\b[^?]*\bscreen\b|"
     r"\brescreen\w*\b|\b(?:window|screen door|porch|patio door) screens?\b[^?]*\b(?:torn|ripped|has a (?:hole|tear))\b",
     "Rescreening a window or screen door: pry out the rubber spline, lift off the old screen, and lay new screening "
     "over the frame a little bigger than it. Press the spline back in the groove over it with a spline roller, one "
     "side then the opposite, keeping it taut without bowing the frame, and trim the excess with a utility knife. A "
     "small hole: a stick-on screen patch or a square of screen glued on."),
    (r"\bweather ?strip\w*\b|\b(?:draft|drafty)\b[^?]*\bdoors?\b|\bseal\w*\b[^?]*\baround (?:a |the |my )?(?:front |back )?doors?\b|\bdoors?\b[^?]*\bdraft\w*\b",
     "Weatherstripping a door: with it shut, look for daylight and feel for drafts. Pull off the old strip, clean the "
     "jamb, and press in or nail new foam, V-strip or a compression strip along the top and sides so the door squeezes "
     "it lightly when closed. At the bottom, a new door sweep or the threshold's rubber insert, raised until it "
     "touches. The door should still close and latch without a shove."),
    (r"\binsulat\w*\b[^?]*\battic\b|\battic\b[^?]*\binsulat\w*\b",
     "Insulating an attic: seal the air leaks first (around the chimney with metal and fire caulk, light fixtures, pipes "
     "and the hatch), keep insulation 3 in from recessed lights not rated for contact and from the chimney, and baffles "
     "at the eaves so the soffit vents still breathe. Then blown-in cellulose or fiberglass (rent the blower) or batts "
     "across the joists to the depth your climate wants, often R-49 to R-60 (about 16 to 20 in) in the north. Wear a "
     "mask, goggles and long sleeves, and step only on joists."),
    # sweep 338: "what size furnace filter do I need" (the model's): it's printed on the one in there
    (r"\b(?:what|which) (?:size|kind of|type of) (?:furnace|hvac|air|ac|a/c) filters?\b|\b(?:furnace|hvac|air) filters?\b[^?]*"
     r"\b(?:size|merv)\b",
     "The size is printed on the edge of the filter in there now, as three numbers in inches (like 16x25x1: width, "
     "height, thickness); buy that exact size, since a loose one lets dust past it. Its nominal size can be a little "
     "bigger than it measures, so go by the print, not a tape. MERV 8 to 11 is right for most homes; higher can choke "
     "an older furnace's airflow. If there's no filter or no print, measure the slot and round to the nearest inch."),
    (r"\b(?:replac\w*|chang\w*|new)\b[^?]*\b(?:furnace|hvac|air) filters?\b|\bfurnace filters?\b",
     "Replacing a furnace filter: the furnace off at the thermostat. It sits in a slot by the blower or behind a return "
     "grille; note the size printed on its edge (like 16x25x1) and the arrow. Slide the new one in with the arrow "
     "pointing toward the furnace (the way the air flows). Every 1 to 3 months for a 1-inch filter, more often with "
     "pets, dust or the wood stove going."),
    (r"\b(?:fix\w*|repair\w*|stop\w*|patch\w*)\b[^?]*\bleak\w*\b[^?]*\bpipes?\b|\bpipes?\b[^?]*\bleak\w*\b",
     "A leaking pipe: shut the water off at the nearest valve or the main, and catch the drip. A pinhole or crack on "
     "copper or PVC: a repair clamp (a rubber pad and a clamp) or a push-fit coupling over a cut-out section holds "
     "for good; epoxy putty for a stopgap. A leak at a fitting: tighten it a quarter turn, or redo its threads with tape. "
     "Water near wiring: the breaker off first. Leaking inside a wall or ceiling: a plumber, and dry it out to stop mold."),
    # a whole-turn sweep, 2026-12-03: these went to the model; household wiring's own rules, safety first
    (r"^(?![^?]*\b(?:covers?|plates?|drain|tub|sink|stopper)\b)[^?]*\b(?:replace|replacing|change|changing|swap|install\w*|"
     r"wire|wiring)\b[^?]*\b(?:outlets?|receptacles?)\b",
     "Replacing an outlet: turn its breaker off and check with a non-contact tester that it's dead (both outlets, and "
     "the box). Note or photograph where each wire goes. Black (hot) to the brass screw, white (neutral) to the silver, "
     "bare or green (ground) to the green; wrap them clockwise and tighten, never the push-in holes. Kitchens, baths, "
     "outdoors, garages and basements want a GFCI. Aluminum wire, no ground, scorch marks or anything you're unsure of: "
     "an electrician. Your local code and permit rules apply."),
    (r"^(?![^?]*\b(?:covers?|plates?|pressure|furnace|pump|float|limit|well|thermostat|ignition|transfer|toggle on)\b)"
     r"[^?]*\b(?:wire|wiring|replace|replacing|install\w*|change|changing)\b[^?]*\b(?:light |wall |dimmer )?switch(?:es)?\b",
     "Wiring a single-pole light switch: breaker off and tested dead first. The two hot wires (usually black, or a "
     "white one marked with black tape as a hot) go on the switch's two brass screws, either way round; the bare or "
     "green ground to its green screw; neutrals stay joined in the back of the box. Two switches for one light is a "
     "3-way and wires differently: take a photo of the old one first. Unsure, aluminum wire, or no ground: an "
     "electrician. Your local code and permit rules apply."),
    (r"^(?![^?]*\b(?:trip\w*|keeps?|won'?t|not working|stopped|broke\w*|burn\w*|smell\w*)\b)(?:[^?]*\b(?:breaker|wire|wiring|"
     r"circuit|amp\w*)\b[^?]*\bdryer\b|[^?]*\bdryer\b[^?]*\b(?:breaker|wire|circuit|amp\w*)\b)",
     "An electric dryer: a 30 A double-pole breaker, 10 AWG copper (10/3 with ground, four wires) to a NEMA 14-30 "
     "receptacle, the US code's standard for a new install; an older three-prong 10-30 is grandfathered but not for "
     "new work. A gas dryer just needs a 120 V 15 or 20 A outlet. A 240 V circuit is an electrician's or a permit job "
     "in most places; your local code applies."),
    # a tub or shower recaulked (a sweep, 2026-12-03: it went to the model)
    # recaulking, never mold on it (the mold row says fix the water first: the review)
    (r"^(?![^?]*\b(?:mo(?:ld|uld)\w*|mildew\w*|black)\b)[^?]*?(?:\b(?:re)?caulk\w*\b[^?]*\b(?:bath ?tubs?|tubs?|showers?|"
     r"sinks?|bathroom)\b|\b(?:bath ?tubs?|tubs?|showers?)\b[^?]*\b(?:re)?caulk\w*\b)",
     "Recaulking a tub: cut out all the old caulk with a utility knife or caulk remover (new over old peels), clean the "
     "joint with rubbing alcohol and let it dry fully. Fill the tub with water first so it sits at its heaviest. Run "
     "blue painter's tape along both sides of the joint, cut the tube's tip small at an angle, and lay one steady bead "
     "of 100% silicone or a kitchen-and-bath caulk with mildewcide; smooth it with a wet finger, pull the tape while "
     "it's wet, and keep it dry 24 hours (silicone) before a shower. Drain the tub after it cures."),
    (r"\btoilet\b(?! paper)[^?]*\b(?:keeps? running|runs? (?:all the time|constantly|on and off)|won'?t stop running|running)\b|"
     r"\brunning toilet\b",
     "A running toilet is almost always the flapper or the fill valve. Lift the tank lid: if water trickles into the "
     "overflow tube, lower the float (screw or clip on the fill valve) until the water stops about an inch below the "
     "top of the tube. If the tank slowly empties, the flapper's leaking: shut the valve behind the toilet, flush, and "
     "swap the flapper (a few dollars, no tools; take the old one to the store). Check the chain has a little slack."),
    (r"\btoilet\b[^?]*\b(?:not flushing|won'?t flush|weak flush|doesn'?t flush|flush(?:es)? (?:weak|slow|poorly))\b",
     "A weak or failed flush: the chain too slack or off the handle, the water in the tank too low (raise the float "
     "so it sits about an inch below the overflow tube), a flapper closing too soon, or a partial clog in the bowl or "
     "the rim's holes (clean them with a wire and vinegar). A toilet that won't flush at all with a full tank is "
     "clogged: plunge it with a flange plunger."),
    (r"\bunclog\w*\b[^?]*\btoilet\b|\btoilet\b[^?]*\b(?:clogged|clog|backed up|overflow\w*)\b",
     "Unclogging a toilet: stop it overflowing first (lift the tank lid and push the flapper down, or shut the valve "
     "behind it). Then a flange plunger (the bell kind), sealed over the hole and pushed slowly, then hard, 15 to 20 "
     "times. No plunger: a squirt of dish soap and a bucket of hot (not boiling) water poured from waist height, left "
     "15 minutes; then a toilet auger for anything stuck. Never chemical drain cleaner in a toilet. On a septic "
     "system, a toilet that clogs often can mean the tank needs pumping."),
    (r"\bslow[- ]drain\w* (?:sinks?|tubs?|drains?|showers?|bathtubs?)\b|\bunclog\w*\b[^?]*\b(?:drains?|sinks?|tubs?|showers?)\b|\b(?:drains?|sinks?|tubs?|showers?)\b[^?]*\b(?:clogged|clog|"
     r"backed up|won'?t drain|draining slow\w*|drains? slow\w*|slow (?:to )?drain\w*)\b|\bdrains? (?:is|are) (?:really |so |very )?slow\b(?! to heat)",
     "A clogged drain, gentlest first: pull the stopper and hair out (a cheap plastic barbed strip does a tub or "
     "bathroom sink), then a plunger with the overflow hole covered, then a hand snake (drain auger) down the pipe. "
     "Under a sink, a bucket under the P-trap and unscrew it to clean it out. Very hot tap water and dish soap help "
     "grease in a kitchen sink (never boiling: it can soften PVC and crack porcelain). Skip chemical drain cleaners, "
     "above all on a septic system; if one's already in the pipe, don't plunge or snake it (it splashes back and "
     "burns): goggles and gloves, never mix cleaners, and tell a plumber what's in there. "
     "Every drain in the house slow at once is the main line or the septic: a plumber."),
    # a leak under a sink (sweep 213: "there's a leak under the bathroom sink" went to the model)
    (r"\b(?:leak\w*|drip\w*|water|wet|puddle)\b[^?]*\bunder (?:the |my |our )?(?:kitchen |bathroom |bath |vanity )?sink\b|"
     r"\b(?:kitchen |bathroom )?sink\b[^?]*\bleak\w* (?:underneath|under it|below)\b",
     "A leak under a sink: towel it up and put a pan under it, then dry everything and run the water to watch where it "
     "starts. At the drain (the curved trap and its slip nuts): hand-tighten the nuts a quarter turn; still dripping, "
     "take the trap off over a bucket and replace its washers or the trap. At the supply lines or shutoff valves: snug "
     "the nut a little with a wrench; a braided line that's old or bulging gets replaced (cheap, a few minutes, both "
     "valves shut first). Water coming down from the faucet's base or sprayer hose is the faucet, not the pipes. A "
     "valve that weeps at its stem: a small turn on its packing nut. Swollen or soft cabinet floor: let it dry out "
     "before you close it up."),
    (r"\b(?:leak\w*|drip\w*)\b[^?]*\bfaucets?\b|\bfaucets?\b[^?]*\b(?:leak\w*|drip\w*)\b|\brunning faucets?\b|\bfaucets? (?:is |keeps )?running\b",
     "A dripping faucet: shut the valves under the sink, plug the drain, and take the handle off (a screw under the "
     "cap). A two-handle faucet drips from a worn washer or seat; a single-handle one has a cartridge (or a ball) with "
     "O-rings: take the old part to the hardware store and match it, or the brand's replacement. Grease the O-rings "
     "with plumber's grease going back together. A drip at the base, not the spout, is the O-ring."),
    # a home-repair sweep, 2026-12-10: each went to the model
    (r"^(?![^?]*\b(?:musty|mildew\w*|damp|moldy|mouldy)\b)[^?]*\b(?:sinks?|drains?|bathroom|showers?|tubs?)\b[^?]*\b(?:smells?|stinks?|odou?r|sewer gas|rotten)\b",  # musty: its own row (sweep 491)
     "A sink or drain that smells: most often gunk in the drain or the overflow hole: pull the stopper and clean it, "
     "pour a kettle of hot (not boiling, for plastic pipe) water, then a half cup of baking soda and a cup of vinegar, "
     "wait 15 minutes and flush. A sewer smell from a drain that's rarely used is a dry trap: run water in it for a "
     "minute. A sewer smell everywhere can be a blocked vent on the roof or a failed wax ring under a toilet. Rotten-egg "
     "smell from the hot water only is the water heater's anode."),
    # sweep 483: pipes banging got the clicking-in-the-walls answer first
    (r"^(?![^?]*\b(?:radiators?|steam|boiler|heat(?:ing)?)\b)(?:[^?]*\b(?:water )?pipes?\b[^?]*\b(?:bang\w*|hammer\w*|knock\w* when|shak\w*|thump\w*)\b|"
     r"[^?]*\bwater hammer\b)",
     "Banging pipes when a tap or the washer shuts off is water hammer: the water stops fast and slams. Fix it with a "
     "water hammer arrester (a small screw-on or sweat-in cylinder) at the fixture that bangs, or on the washer's "
     "hoses. Also: lower very high pressure (over 80 psi; a gauge on a hose bib tells you) with a pressure-reducing "
     "valve, and strap loose pipes to the joists with padded clamps. An old house with air chambers: shut the main, "
     "open the top and bottom taps to drain the lines, then refill to put air back in them."),
    (r"\b(?:click\w*|tick\w*|knock\w*|bang\w*|creak\w*|popp\w*)\b[^?]*\b(?:walls?|pipes?|ceiling|ducts?)\b|"
     r"\bpipes?\b[^?]*\b(?:bang\w*|knock\w*|hammer\w*)\b|\bwater hammer\b",
     "Clicking or ticking in the walls is most often pipes or ducts expanding and shrinking as hot water or warm air "
     "runs (worst when the heat comes on, and harmless); padding where a pipe rubs a stud quiets it. A loud bang when a "
     "tap shuts off is water hammer: a water hammer arrester at that fixture fixes it. Clicking near an outlet or "
     "switch, a buzz, or a burning smell is electrical: breaker off and an electrician. Steady scratching or chewing at "
     "night is mice."),
    (r"\b(?:find|locate)\w*\b[^?]*\bstuds?\b",
     "Finding a stud: a stud finder, or knock and listen for the solid sound; studs are usually 16 in apart, center to "
     "center (some 24), starting from a corner. Outlets and switches are mounted on one side of a stud, and drywall "
     "screws or nail pops show where they are. Confirm with a small nail where the hole will be covered. Keep clear "
     "above and below outlets and switches: wires and pipes run there."),
    (r"\bbleed\w*\b[^?]*\bradiators?\b|\bradiators?\b[^?]*\b(?:cold at the top|bleed\w*)\b",
     "Bleeding a hot-water radiator: turn the heating off and let it cool, hold a rag and a cup under the bleed valve "
     "at the top corner, and open it a quarter turn with a radiator key or flat screwdriver. Air hisses out; close it "
     "the moment water comes. Do each radiator, starting with the one nearest the boiler, then check the boiler's "
     "pressure gauge (usually 12 to 15 psi cold) and top it up if it dropped. A steam radiator has no bleed valve: its "
     "air vent does that on its own."),
    (r"\bwell pump\b[^?]*\b(?:running (?:constantly|all the time|nonstop|non-stop)|won'?t (?:shut|turn) off|keeps? "
     r"running|cycl\w*|short[- ]cycl\w*)\b|\bpressure tank\b[^?]*\b(?:short[- ])?cycl\w*\b",  # the tank's: sweep 412
     "A well pump that won't stop or keeps cycling: first a leak, a running toilet or an outside tap (watch the meter "
     "or listen with everything off). Short-cycling (on and off every few seconds) is usually a waterlogged pressure "
     "tank: with the pump off and a tap open, check its air at the valve on top: about 2 psi below the pump's cut-in "
     "pressure (38 for a 40/60 switch). A pump that runs and never reaches cut-off can be a worn pump, a low well, or "
     "a broken pipe down the well: turn it off at its breaker so it doesn't burn out, and call a well service."),
    # a dead outlet, and a dryer that won't start or heat (a whole-turn sweep, 2026-12-03: each went to the model)
    (r"\b(?:outlets?|receptacles?)\b[^?]*\b(?:not "
     r"working|stopped working|quit working|dead|no power|won'?t "
     r"work|doesn'?t work|isn'?t working|(?:does|do) not work|not work|won'?t turn on)\b|\bno power\b[^?]*\b(?:outlets?|receptacles?)\b",  # does not work: sweep 609
     "An outlet with no power, easiest first: see if a wall switch controls it; press reset on every GFCI outlet "
     "nearby (kitchen, bath, garage, outdoors and basement; one GFCI can feed others downstream); look in the panel for "
     "a breaker sitting in the middle (push it fully off, then on). Still dead: a loose wire, often a push-in "
     "connection, at that outlet or the one before it on the circuit; that's breaker off and tested before opening the "
     "box, or an electrician. Warm, buzzing, scorched or a burning smell: breaker off now and call one."),
    (r"\bdryer\b[^?]*\b(?:won'?t (?:start|turn on|run|spin|heat\w*|dry)|not (?:starting|heating|drying|spinning)|isn'?t "
     r"(?:heating|drying|starting|spinning)|doesn'?t (?:heat|dry|start|spin)|no heat|takes forever)\b",
     "A dryer that won't start or won't heat: unplug it (and shut the gas) before opening it. Won't start: both halves "
     "of its double breaker, the door latch and its switch, the start switch, then the thermal fuse (a clogged vent "
     "blows it). Spins but no heat: an electric dryer's heating element or thermal fuse, or one half of its breaker "
     "tripped (the drum runs on 120 V, the heat needs 240); a gas dryer's igniter or valve coils. Takes forever: a "
     "clogged vent or lint duct, so clean it all the way outside first; lint is a fire risk. A gas smell: leave and call "
     "the gas company."),
    (r"\bbreakers?\b[^?]*\b(?:keeps? tripping|(?:is|are) tripping|tripping|trips? (?:a lot|often|every|when|again)|won'?t (?:stay|reset))\b|\bkeeps? "
     r"tripping (?:the |my |a |its )?breakers?\b|\btrips? (?:the |my |its )?breakers?\b",
     "A breaker that keeps tripping is protecting something: an overload (too much on one circuit: a heater, a hair "
     "dryer and a microwave together; move a load to another circuit), a short (it trips the moment it's reset, or "
     "when one thing is plugged in: unplug that thing), or a ground fault. Don't keep resetting it or swap it for a "
     "bigger one. Burning smells, warm outlets or a breaker that trips with nothing on are an electrician's, soon."),
    (r"\b(?:reset|flip)\w*\b[^?]*\bbreakers?\b|\b(?:tripped|tripped a) breakers?\b",
     "Resetting a tripped breaker: open the panel and find the one sitting in the middle (or showing orange or red), "
     "push it fully OFF until it clicks, then back ON. Turn off or unplug what was running on it first. If it trips "
     "again right away, leave it off: something's shorted. Stand on a dry floor, and never open the panel's inner "
     "cover."),
    (r"\bgfci\b|\bgfi\b|\bground fault\b[^?]*\boutlets?\b|\boutlets?\b[^?]*\b(?:reset button|won'?t reset)\b",
     "A GFCI outlet that won't reset: it may have no power (another GFCI upstream, often in a bathroom, garage, "
     "outdoors or the kitchen, controls it: reset that one first, and check the breaker). If it has power and trips "
     "the moment it's reset, something plugged in or wet on the circuit has a ground fault: unplug everything and try "
     "again. Old GFCIs fail after 10 to 15 years; replacing one is a breaker-off job (confirm it's dead with a "
     "tester), or an electrician's if you're not sure of the wiring."),
    (r"\b(?:patch|fix|repair)\w*\b[^?]*\b(?:hole|crack|dent)\b[^?]*\b(?:drywall|wall|sheetrock)\b|\bdrywall\b[^?]*\b(?:hole|"
     r"patch)\b|\b(?:patch|fix|repair)\w*\b (?:the |my |a |some )?(?:drywall|sheetrock)\b(?![^?]*\b(?:ceiling|sag\w*)\b)"
     r"|\bhole in (?:the |my |our )?(?:drywall|sheetrock|wall)\b",
     "Patching drywall: a nail hole takes spackle and a putty knife, sanded flush once dry. Up to about 4 in: a "
     "self-adhesive mesh patch, then 2 or 3 thin coats of joint compound feathered out wider each time, sanded "
     "between. Bigger: cut the hole square, screw a board behind it as backing, screw in a matching piece of drywall, "
     "tape and mud the seams. Prime before painting or it shows. Check for wires and pipes before cutting."),
    (r"\b(?:squeak\w*|creak\w*)\b[^?]*\b(?:doors?|hinges?)\b|\b(?:doors?|hinges?)\b[^?]*\b(?:squeak\w*|creak\w*)\b",
     "A squeaky door: tap each hinge pin up and out with a nail and a hammer (one at a time, door closed), wipe it, "
     "coat it with white lithium grease or petroleum jelly, and tap it back. A spray of silicone lubricant works in a "
     "pinch; skip WD-40 alone, which wears off and collects dust."),
    # sweep 489: a sliding glass door, a window that won't open, a garage opener beeping, a stiff lock (the model's,
    # and a patio slider got the barn door's answer)
    (r"\b(?:sliding glass|patio|glass slider|slider|sliding) doors?\b(?![^?]*\b(?:barn|shed)\b)[^?]*\b(?:stuck|sticks|sticking|hard to (?:open|slide|move|close)|won'?t "
     r"(?:slide|open|close|move)|drags?|grind\w*|heavy|jumps? (?:the|off))\b|\b(?:patio|sliding glass) doors?\b[^?]*\b(?:slide|track|rollers?)\b",
     "A sliding glass door that's hard to move: vacuum the track and scrub it with a stiff brush and soapy water (grit "
     "is most of it), then a dry silicone spray, not oil. Still heavy: the rollers. Turn the adjusting screws at the "
     "bottom of each end of the door (behind small caps) to lift it off the track evenly. Rollers that are worn, flat "
     "or cracked lift out with the door (two people, it's heavy) and are cheap to replace."),
    (r"\bwindows?\b[^?]*\b(?:won'?t (?:open|go up|slide|budge|move)|stuck (?:shut|closed)|painted shut|hard to (?:open|lift|raise))\b|\bunstick\b (?:a |my |the )?windows?\b",  # unstick: sweep 586
     "A window that won't open: painted shut is most common. Run a utility knife or a paint zipper along every seam "
     "between the sash and the frame, inside and out, then tap the sash upward with the heel of your hand or a block. "
     "Once free, clean the tracks, rub on candle wax or dry silicone, and check the locks are open and no screw or nail "
     "is holding it. Vinyl windows: clean the tracks and check the tilt latches are seated."),
    (r"\bgarage door opener\b[^?]*\b(?:beep\w*|chirp\w*)\b|\b(?:beep\w*|chirp\w*)\b[^?]*\bgarage door\b",
     "A garage door opener beeping: on many newer ones it's the backup battery running low or dead (in the opener "
     "itself, behind the light cover): replace it, usually a 12 V battery, and it stops. It can also beep when the "
     "door is closed from an app or a timer (a warning, normal), or after a power outage while it runs on battery."),
    (r"\b(?:key|lock)\b[^?]*\b(?:won'?t (?:turn|go in|unlock|work)|hard to turn|stiff|sticks?|sticking|frozen)\b(?![^?]*\b(?:car|truck|ignition)\b)",
     "A key that won't turn: blow out the lock, then puff in dry graphite or a dry PTFE lock spray, and work the key "
     "in and out a few times. Not oil or WD-40 (it gathers dust and gums it up). Frozen in winter: a lock de-icer or "
     "the key warmed with a lighter. Still stiff: try a spare (a worn copy fails first), and a door that's sagged can "
     "bind the bolt: lift the door and see. A lock that won't turn at all with the right key: a locksmith."),
    (r"\bdoors?\b(?! sticker| seal)[^?]*\b(?:stick(?:s|ing|y)?|stuck|rubs|rubbing|won'?t (?:close|latch|shut))\b|\b(?:sticking|stuck|swollen) doors?\b",
     "A sticking door: tighten every hinge screw first (a loose top hinge makes it sag and rub); a stripped hole takes "
     "a 3 in screw into the stud. Rubbing at the top latch side: a longer screw in the top hinge pulls it back. Swelled "
     "in damp weather: sand or plane the rubbing edge a little and seal it with paint. Won't latch: move the strike "
     "plate or file its opening."),
    (r"\bwater heater\b[^?]*\b(?:no hot water|not (?:making|heating|getting)|(?:isn'?t|is not|aren'?t) (?:making|heating|getting)|"
     r"won'?t heat|cold|lukewarm)\b|\b(?:no hot water)\b"
     r"(?! in (?:the |my )?(?:dishwasher|washer|camper|rv))",
     "No hot water: electric, check its breaker (a double one), then the reset button behind the upper access panel "
     "(power off first); if it trips again, an element or thermostat has failed. Gas, check the pilot light through "
     "its window and relight it by the label's steps; a pilot that won't stay lit is usually the thermocouple. "
     "Lukewarm only: the thermostat setting (120 F), a failed lower element, or a tank full of sediment (flush it). "
     "Water on the floor around it is a tank that's leaking: shut its cold valve and the power or gas. " + _GAS),
    (r"\b(?:light|relight\w*)\b[^?]*\bpilot(?: light)?\b|\bpilot (?:light )?(?:is )?(?:out|won'?t (?:light|stay lit)|keeps going out)\b|\bpilot(?: light)? (?:went|blew|goes|has gone) out\b",
     _GAS + " Relighting a pilot: follow the steps on the label on the appliance. Usually: turn the control to OFF and "
     "wait 5 minutes for gas to clear, turn it to PILOT, hold the knob down and press the igniter (or hold a long "
     "lighter to the pilot), keep holding about 30 to 60 seconds after it lights, release, and turn it to ON. If it "
     "won't stay lit, the thermocouple is the usual part; a gas line or valve is a pro's."),
    (r"\bfurnace\b[^?]*\b(?:(?:not|isn'?t|is not|ain'?t) (?:turning on|working|coming on|heating|kicking on)|won'?t (?:turn on|start|come on|heat|kick "
     r"on)|no heat)\b|"  # "kick on" (a sixth mixed sweep, 2026-12-14)
     r"\bwon'?t (?:my |the |our )?furnace (?:turn on|start|come on|heat|kick on)\b|"
     r"\b(?:house|home|my place)\b[^?]*\bno heat\b|\bno heat\b[^?]*\b(?:in|at) (?:the |my |our )?(?:house|home)\b",
     "A furnace that won't come on, in order: the thermostat (set to HEAT, a few degrees above the room, fresh "
     "batteries), the furnace's switch (a light switch on or near it) and its breaker, the filter (a clogged one shuts "
     "it down on heat), the front panel seated (a safety switch), and on gas, the pilot or the igniter and the gas "
     "valve on. Blinking lights on the board are a code: the chart is inside the panel. " + _GAS + " Past that, an HVAC "
     "tech. Keep the house from freezing meanwhile (drip the faucets, safe heat only)."),
    # sweep 370: the furnace's everyday troubles (each went to the model), after its won't-come-on row; a vehicle, a
    # heat pump, the water heater, a coop or a tank are their own rows, and a bare "heater" may be a car's (sweep 71: the
    # model's)
    (r"^(?![^?]*\b(?:car|truck|van|suv|jeep|pickup|vehicle|heat pump|water heater|camper|rv|greenhouse|coop|brooder|tank)\b)[^?]*\b(?:furnace|heat|vents?)\b[^?]*\b(?:blow\w* (?:cold|cool)|(?:isn'?t|is not|not|won'?t|"
     r"doesn'?t) (?:blow\w*|put\w* out|get\w*) (?:hot|warm|heat|any heat))\b|^(?![^?]*\b(?:car|truck|van|suv|jeep|pickup|vehicle|heat pump|water heater|camper|rv|greenhouse|coop|brooder|tank)\b)[^?]*\b(?:house|home|"
     r"place)\b[^?]*\b(?:won'?t|doesn'?t|can'?t|isn'?t) (?:get|getting|warm|warming|stay)\w* (?:up|warm)\b",
     "Heat running but not warm, in order: the thermostat on HEAT, not COOL, and its fan on AUTO (on ON it blows "
     "unheated air between cycles). Then the filter: a clogged one overheats the furnace and it shuts its burner off. "
     "Then every vent and return open and clear of furniture. On gas, a burner that lights and then goes out is "
     "usually a dirty flame sensor (a small rod in the flame; cleaned with fine steel wool, power off). Blinking "
     "lights on the board are a code, with the chart inside the panel. " + _GAS + " Past that, an HVAC tech."),
    (r"\b(?:furnace|ducts?|heat|vents?)\b[^?]*\b(?:bang\w*|boom\w*|popp\w*|pops|clank\w*|squeal\w*|rattl\w*|loud)\b",
     "Furnace noises: a pop or bang from the ducts as it starts or stops is metal expanding and is usually harmless. A "
     "loud bang or boom from the furnace itself as it lights is delayed ignition, gas building up before it catches: "
     "turn it off at the thermostat and call an HVAC tech, and don't keep running it. A squeal is usually the blower's "
     "belt or motor; a rattle a loose panel or screw. " + _GAS),
    (r"\bwhat\b[^?]*\b(?:set|keep)\b[^?]*\bthermostat\b|\bthermostat\b[^?]*\bwhat (?:temp\w*|setting|degrees?)\b|\bwhat "
     r"(?:temp\w*|setting)\b[^?]*\b(?:keep|set)\b[^?]*\b(?:the house|my house|our house|heat)\b|\b(?:good|best|ideal|right) (?:indoor |house |inside )?"
     r"temp\w*\b[^?]*\b(?:at night|for sleeping|overnight)\b"  # at night: sweep 456
     r"|\b(?:how warm|what temp\w*|what)\b[^?]*\b(?:keep|set|leave)\b[^?]*\b(?:the house|the heat|heat)\b[^?]*\b(?:gone|away|leave|out of town|on vacation|traveling)\b",  # away: sweep 531
     "A thermostat in winter: about 68 F while you're home and awake, and 7 to 10 degrees lower while you sleep or are "
     "out, which saves about 10% a year. Never below 55 F in a cold snap, so pipes in outside walls don't freeze; "
     "leave cabinet doors under sinks open. Older people, babies and anyone sick may need it warmer."),
    (r"\b(?:smells?|smelling|odor)\b[^?]*\b(?:burn\w*|dust\w*)\b[^?]*\b(?:heat|furnace|heater|vents?)\b|\b(?:heat|furnace|"
     r"heater|vents?)\b[^?]*\b(?:smells?|smelling)\b[^?]*\b(?:burn\w*|dust\w*)\b|\bbaseboard (?:heaters?|heat)\b[^?]*\bsmell",  # baseboard: sweep 531
     "A burning-dust smell the first times the heat runs each fall is dust burning off the heat exchanger or a baseboard "
     "heater, and it fades in an hour or a day. A smell of burning plastic, rubber or electrical, or smoke, is not: "
     "turn the furnace off at its switch and call an HVAC tech. A rotten-egg smell is gas: " + _GAS),
    (r"\b(?:one|a|the|my|our|this) (?:room|bedroom|bathroom|office)\b[^?]*\b(?:colder|cold|won'?t (?:heat|get warm)|doesn'?t get "
     r"warm)\b(?![^?]*\b(?:fridge|freezer|cooler|drink|beer)\b)",
     "One room colder than the rest: its vent and the return all the way open and not under furniture or a rug, and the "
     "other rooms' vents not wide open while it's starved (closing some a little pushes air to the far one). A room "
     "far from the furnace, over a garage or with big windows loses heat fastest: weatherstrip and thermal curtains "
     "help. A space heater with tip-over shutoff, never left running alone, fills the gap."),
    (r"\bfurnace\b[^?]*\b(?:leak\w*|dripp\w*|water (?:on|under|around))\b|\bwater\b[^?]*\b(?:under|around|by) (?:the |my |our )?"
     r"furnace\b",
     "Water under the furnace: a high-efficiency furnace makes water and drains it through a small plastic pipe; a "
     "clogged or cracked drain line or trap, or a failed condensate pump, puts it on the floor. Turn it off, clear the "
     "line (a wet vac on its end), check the pump's float. A humidifier on the furnace or the air conditioner's coil "
     "can leak too. Rusty water from the heat exchanger area is a tech's."),
    (r"\b(?:leak\w*)\b[^?]*\broofs?\b|\broofs?\b[^?]*\b(?:leak\w*|drip\w*)\b",
     "A leaking roof: if water is near a light, an outlet or wiring, shut that circuit's breaker first and don't touch "
     "the fixture. Inside, a bucket and poke a small hole in a bulging ceiling to drain it. Find it from the attic "
     "in daylight or with a flashlight, following the water stain uphill (water runs along rafters): the usual spots "
     "are around a chimney, vent pipes (cracked rubber boots), skylights and valleys, and missing or lifted shingles. "
     "A tarp over it until a dry day; roofing cement and a new shingle or boot for a small spot. Work on a roof only "
     "dry, with a harness on a steep one, or call a roofer."),
    (r"\b(?:drafty|cold air|leaky|leaking)\b[^?]*\bwindows?\b|\bseal\w*\b[^?]*\bwindows?\b[^?]*\b(?:winter|cold|drafts?|fall|autumn)\b|\binsulat\w*\b[^?]*\bwindows?\b|\bdrafts?\b[^?]*\b(?:around|from|in|by) (?:my |the |a )?windows?\b|"
     r"\bwindows?\b[^?]*\b(?:drafty|drafts?|drafting|cold air|air leak\w*)\b"
     r"(?! (?:the|a|my) (?:letter|essay|email|paper))|\binsulat\w*\b[^?]*\bwindows?\b",  # insulating them (2026-12-13)
     "A drafty window: feel for the air or hold a lit incense stick around the edges. Caulk the gaps outside between "
     "the trim and the siding and inside around the trim; weatherstripping (foam or V-strip) where the sash closes; "
     "rope caulk on cracks you won't open till spring. For winter, a shrink-film kit inside the frame stops most of "
     "it, and heavy curtains at night help more than you'd think."),
    # a house's mold, never a loaf's or a jar's (a sweep, 2026-12-02)
    (r"^(?![^?]*\b(?:bread|cheese|food|fruit|jam|jelly|jars?|canned|compost|soil|plants?|garden|seeds?|syrup|honey|leftovers|fridge food|"
     r"hay|feed|silage|grain|starter|sourdough|hive|bees?|coop|coffee|firewood|soap|candle|concrete|silicone|resin|pavers?|"
     r"chocolate|cake|ice|cast|casting|mold for)\b)[^?]*?\bmo(?:ld|uld)\b",
     "Mold: fix the water first (a leak, condensation, humidity over about 60%: a dehumidifier and fans), or it comes "
     "back. Small patches on hard surfaces: scrub with detergent and water, dry it fully (bleach isn't needed and "
     "never mix it with ammonia). Moldy drywall, insulation or carpet gets cut out and bagged. More than about 10 "
     "square feet, mold in the HVAC, or anyone with asthma or a weak immune system in the house: a mold pro (EPA "
     "guidance). An N95 and gloves while cleaning."),
    (r"\b(?:get rid of|keep out|kill|trap\w*)\b[^?]*\b(?:mice|rats|rodents?)\b|\bkeep\b[^?]*\b(?:mice|rats|rodents)\b[^?]*\bout\b|\b(?:get rid of|trap\w*) (?:a |the )?(?:mouse|rat)\b|\b(?:mice|mouse|rats?)\b[^?]*\bin "
     r"(?:the|my|our) (?:house|home|kitchen|walls?|attic|basement|garage|pantry)\b|"
     r"\bmouse[- ]?proof\w*\b|\bseal\w*\b[^?]*\b(?:mouse|mice|rat) ?holes?\b|\b(?:mice|mouse|rats?)\b[^?]*\bout of (?:the |my |our )?(?:shed|garage)\b",  # sweep 476 (a camper's never the house's)
     "Mice: seal the way in first (a mouse fits through a dime-sized gap): steel wool and caulk or foam around pipes, "
     "vents and the foundation, door sweeps. Snap traps baited with peanut butter, set along walls where you see "
     "droppings, a few every few feet, checked daily; skip poison inside (they die in the walls, and pets and owls eat "
     "them). Store feed and food in metal or thick plastic. Clean droppings wet, never swept or vacuumed dry "
     "(hantavirus): air the room out 30 minutes first, then spray with disinfectant or 1 part bleach to 10 of water, "
     "wait 5 minutes, and wipe up with gloves on (the CDC's steps)."),
    (r"^(?![^?]*\b(?:garden|beds?|compost|hive|beehive|peon\w*|plants?|yard|lawn|feeder|feed|trees?|orchard|"
     r"outside|outdoors)\b)[^?]*?\b(?:get rid of|kill|stop|keep out)\b[^?]*\bants?\b|\bants?\b[^?]*\bin (?:the|my|our) (?:house|home|kitchen|bathroom)\b",
     "Ants inside: wipe their trail with soapy water or vinegar (it carries their scent), keep food sealed and "
     "crumbs up, and set slow bait stations (borax or the store kind) where they travel so they carry it home: it "
     "takes a week or two, so don't spray the trail. Seal where they come in. Big black ants inside in spring, with "
     "sawdust, are carpenter ants, a sign of damp wood: find it."),
    (r"\bdryer vents?\b|\b(?:clean\w*)\b[^?]*\b(?:clothes dryer|dryer (?:duct|lint|hose))\b|\b(?:clean\w*)\b[^?]*\bthe dryer\b",
     "Cleaning a dryer vent, once a year (lint is a fire risk): unplug the dryer (and shut the gas valve on a gas "
     "one), pull it out, take the duct off the back, and run a dryer-vent brush kit (on a drill) through the duct "
     "and from outside through the wall hood; vacuum the lint trap's slot. Replace foil or vinyl duct with rigid or "
     "semi-rigid metal, as short and straight as it can go. Clothes taking two cycles is the sign it's due."),
    # sweep 490: a smelly disposal got the jammed one's answer
    (r"\b(?:garbage )?disposal\b(?! (?:of|options|site|area|fee))[^?]*\b(?:smell\w*|stink\w*|odou?r\w*|reeks?)\b|\b(?:smell\w*|stink\w*)\b[^?]*\bgarbage disposal\b",
     "A smelly garbage disposal: power off, then scrub inside the rubber splash guard with an old toothbrush and dish "
     "soap (that's where most of it lives). Grind a handful of ice cubes with a cup of salt or a few lemon peels, then "
     "pour in 1/2 cup baking soda and a cup of vinegar, let it foam 10 minutes, and flush with hot water. Run cold "
     "water 15 seconds after each use so nothing sits in it."),
    (r"\b(?:garbage disposal|disposer)\b|\bdisposal\b(?! (?:of|options|site|area|fee))[^?]*\b(?:jam\w*|hum\w*|stuck|"
     r"leak\w*|reset|won'?t|isn'?t|not working|broken)\b|\b(?:fix|unjam|reset)\w*\b[^?]*\b(?:the |my )?disposal\b(?! of)",
     "A garbage disposal that hums but won't turn is jammed: power off (unplug it under the sink or flip its "
     "breaker), put the hex wrench in the hole on the bottom center and work it back and forth until it turns freely, "
     "pull out anything stuck with tongs (never a hand), then press the red reset button on the bottom and try it. "
     "Silent: the reset button and the breaker. Leaking from the bottom: the unit's cracked, replace it."),
    # sweep 491: a fogged mirror, a loud fill, a loose towel bar, a musty bathroom (the model's)
    (r"\bmirrors?\b[^?]*\b(?:fog\w*|steam\w*)\b|\b(?:fog\w*|steam\w*)\b[^?]*\bmirrors?\b",
     "A bathroom mirror that fogs: the real fix is the fan, running during the shower and 20 minutes after (a fan "
     "that won't hold a square of toilet paper up needs cleaning or a duct check). Quick fixes: a thin film of shaving "
     "cream or dish soap wiped on and buffed off keeps it clear for a few weeks; a cracked door or window helps too."),
    (r"\btoilet\b[^?]*\b(?:loud|noisy|whistl\w*|screech\w*|hiss\w*|squeal\w*|vibrat\w*)\b[^?]*\b(?:fill\w*|refill\w*|flush\w*)\b|"
     r"\b(?:fill\w*|refill\w*)\b[^?]*\btoilet\b[^?]*\b(?:loud|noisy|whistl\w*|hiss\w*)\b",
     "A toilet loud while it fills: an old ballcock or a worn fill valve whistles or shrieks. Shut the water, flush, "
     "and lift off the fill valve's cap to rinse grit out; if it still sings, replace the fill valve (about $10, it "
     "screws in, no tools for most). A partly closed supply valve can whistle too: open it all the way. Hissing that "
     "never stops is water leaking through: the flapper."),
    (r"\b(?:towel (?:bar|rack|ring|hook)|toilet paper holder|grab bar)s?\b[^?]*\b(?:loose|wobbl\w*|fell|falling|pulled out|came off)\b|"
     r"\b(?:loose|wobbly)\b[^?]*\b(?:towel (?:bar|rack|ring|hook)|toilet paper holder|grab bar)s?\b",
     "A loose towel bar: most hang on a mounting bracket held by a small set screw underneath each end. Loosen it, "
     "lift the bar off, and tighten the bracket's screws. If they spin in the drywall, take out the anchors and use "
     "toggle bolts or self-drilling anchors (or move it to a stud). A grab bar is different: it must go into studs or "
     "blocking, never drywall anchors, since someone's weight will be on it."),
    (r"\bbathroom\b[^?]*\b(?:smells? (?:musty|damp|moldy|mouldy|like mildew)|musty|mildew\w*|damp)\b",
     "A musty bathroom: it's damp air. Run the fan during showers and 20 minutes after (check it pulls: hold toilet "
     "paper to it), wipe the shower down or squeegee it, hang towels open and wash the bath mat and shower curtain. "
     "Look for mildew in the grout and caulk (bleach or oxygen cleaner) and a slow leak under the sink or around the "
     "toilet base. Under 50% humidity is the aim; a small dehumidifier helps a bathroom with no fan."),
    (r"^(?![^?]*\bblood pressure\b)[^?]*?(?:\bshowers?\b[^?]*\b(?:low|weak|bad|poor|no)\b[^?]*\bpressure\b|\b(?:low|weak|"
     r"bad|poor)\b[^?]*\bpressure\b[^?]*\bshowers?\b)",
     "Weak pressure at one shower: soak the showerhead in a bag of white vinegar overnight (mineral scale clogs it) "
     "and clean its screen; many have a flow restrictor behind the screen, which you can check. Both hot and cold weak "
     "is that, or the valve's cartridge; only hot weak, the water heater's sediment or its valve. The whole house "
     "weak: ask \"how do I make my water pressure better?\"."),
    # a home-systems sweep (2026-12-11): septic, water heaters, the well's tank and switch, chimneys, fans and fixtures
    (r"\b(?:what|which|things?)\b[^?]*\b(?:can'?t|cannot|shouldn'?t|not|never)\b[^?]*\b(?:go|put|flush\w*)\b[^?]*\bseptic\b|\bseptic\b[^?]*\b(?:safe|bad for|kill\w*)\b",
     "What never goes in a septic system: wipes (even \"flushable\" ones), paper towels, diapers, feminine products, dental floss, cat litter, grease and cooking oil, coffee grounds, paint, solvents, motor oil, pesticides and medicines; go easy on bleach, drain cleaners and antibacterial soaps, which kill the bacteria that do the work, and on the garbage disposal. Spread the laundry over the week so the drain field isn't flooded, fix running toilets, and keep roof water, sump pumps, vehicles and trees' roots off the drain field."),
    (r"\b(?:find|locate|where(?:'s| is))\b[^?]*\bseptic (?:tank|lid|system)\b",
     "Finding the septic tank: the county or health department often has the permit drawing with its location; otherwise find where the main sewer pipe leaves the basement or crawl space and probe the ground in that line with a thin steel rod, usually 10 to 25 ft out, about 1 to 3 ft down, or look for a spot where snow melts first or the grass grows differently. A septic pumper can find it too. Never go into a tank or lean into an open one: its gases kill in minutes, and an open hole is a fall risk; cover it."),
    (r"\bseptic\b[^?]*\b(?:fail\w*|bad|backing up|backed up|signs?|problems?|smell\w*|soggy|wet)\b|\bsigns?\b[^?]*\bseptic\b",
     "Signs a septic system is failing: slow drains and gurgling all over the house, sewage backing up into the lowest drains, a sewage smell outside, wet, soggy or spongy ground or standing water over the drain field, unusually green grass there in a dry spell, or bacteria or nitrates in a nearby well test. Use as little water as you can and call a septic pro: it may only need pumping, or the drain field may be failing. Keep people, pets and vegetables away from wet sewage ground."),
    (r"\b(?:flush\w*|drain\w*)\b[^?]*\bwater heater\b",
     "Flushing a tank water heater, once a year: power off at the breaker (electric) or the gas valve to pilot or vacation (gas). Close the cold supply valve on top, open a hot faucet in the house, hook a hose to the drain valve at the bottom and run it outside or to a floor drain (the water is scalding), and open the drain. When it's empty, open the cold supply in bursts to stir up and flush the sediment until it runs clear. Close the drain, fill the tank fully until the hot faucet runs steady (an electric one powered empty burns out its elements), then power back on."),
    (r"\bwater heater\b[^?]*\b(?:noise|nois\w*|popping|rumbl\w*|bang\w*|crackl\w*|knock\w*)\b",
     "A water heater that pops or rumbles has sediment on the bottom: water trapped under it boils as it heats. Flush it (ask \"how do I flush a water heater?\"). A screaming or hissing one, water near the relief valve, or a rotten-egg smell from it needs a closer look: a relief valve that discharges means too much pressure or heat (call a plumber); a gas smell near a gas heater means get out and call the gas company from outside."),
    (r"\bwater heater elements?\b|\b(?:replac\w*|chang\w*|test\w*)\b[^?]*\belements?\b[^?]*\bwater heater\b",
     "Replacing a water heater element: power off at the breaker and tested dead at the element's wires with a meter (both thermostats can be live). Shut the cold supply, open a hot faucet and drain the tank below the element. Take off the cover and insulation, test the element with a multimeter (about 10 to 30 ohms is good; open or zero is bad), unscrew it with an element wrench, and put in the same wattage and voltage with a new gasket. Fill the tank fully, faucet running steady, before the power goes back on."),
    (r"\bfurnace\b[^?]*\b(?:short[- ]?cycl\w*|turns? (?:on and off|off and on)|keeps? (?:turning|shutting) off|keeps? (?:turning|"
     r"going|cutting) (?:on and off|off and on)|cycles?|cycling)\b",  # "keeps turning on and off": sweep 370; "cycling": 487
     "A furnace short cycling (starting and stopping every few minutes): first the filter (a clogged one makes it overheat and shut off), then the thermostat (near a heat source or a draft, or its heat anticipator set wrong), blocked vents or returns, and a dirty flame sensor (gas furnaces: it lights and goes out after a few seconds; the rod can be cleaned gently with fine steel wool, power off). Beyond that, an oversized furnace or a failing limit switch: an HVAC tech. A carbon monoxide alarm in the house, and any CO alarm going off means get out."),
    (r"\bclean\w*\b[^?]*\b(?:chimney|stove ?pipe|flue)\b|\bsweep\w*\b[^?]*\b(?:chimney|flue)\b",
     "Cleaning a chimney yourself: the stove cold, a drop cloth and the stove's door taped or the damper closed, a brush sized and shaped to the flue (round or square) on flexible rods, worked up and down in sections from the roof or from below, then the soot vacuumed with a shop vac with a fine filter (never warm ash). Look for glazed, shiny creosote (it needs a pro and a chemical treatment), cracks in the liner, or loose bricks: a certified sweep's inspection once a year. On a roof: dry, with a harness on a steep one, or leave it to a sweep."),
    (r"\bsump pumps?\b",
     "Checking a sump pump, every few months and before the wet season: look that it's plugged in and the GFCI isn't tripped, then pour a bucket of water into the pit until the float lifts: it should start, empty the pit and shut off on its own. Clear the pit of debris, check the discharge pipe outside isn't frozen, buried or blocked and drains well away from the house, and listen for grinding. A battery backup pump or a water alarm saves a basement when the power is out in a storm."),
    (r"\b(?:adjust\w*|set\w*|chang\w*)\b[^?]*\bpressure switch\b",
     "Adjusting a well's pressure switch: power off at the breaker and tested dead (the terminals inside are live at full voltage), then the cover off. The big nut on the taller spring raises both the cut-in and cut-out together (turn it clockwise for higher, a turn is about 2 to 3 psi); the small nut changes the gap between them. Most are 30/50 or 40/60. Keep the tank's air pressure 2 psi below the cut-in (tank empty, measured at its valve), and never set it above what the tank and pipes are rated for. Watch it cycle on the gauge after."),
    (r"\b(?:replac\w*|install\w*|chang\w*)\b[^?]*\bpressure tanks?\b",
     "Replacing a well pressure tank: power off to the pump at the breaker, open a faucet to drain the pressure to zero, then close the valve to the house if there is one. Disconnect the old tank (it's heavy if waterlogged: drain it first). Set the new tank's air pressure 2 psi below the pressure switch's cut-in, with a tire gauge at its air valve, before installing it, then connect it with thread sealant or tape, turn the power on and check for leaks and that the pump starts and stops at the switch's settings. Sizing: ask \"what size pressure tank do I need?\"."),
    (r"\b(?:find|locate|track down|detect)\b[^?]*\b(?:water )?leaks?\b(?![^?]*\b(?:roof|tire|gas|air|radiator|coolant)\b)",
     "Finding a water leak: turn off every tap and water-using appliance and read the water meter (or, on a well, watch if the pump runs with nothing on); if it moves over an hour, there's a leak. Food coloring in a toilet tank shows a leaking flapper within 15 minutes. Then look and feel: under sinks, behind the toilet and the washer, around the water heater, and for stains, bubbled paint, warped floors or a musty smell. Shut the main valve if water is coming through a ceiling, and keep clear of wet electrics."),
    (r"\b(?:replac\w*|install\w*|chang\w*)\b[^?]*\b(?:door ?knobs?|door ?handles?|door locks?|deadbolts?)\b",
     "Replacing a door knob: unscrew the two screws on the inside rose (or press the release with a small pin on a hidden-screw knob) and pull both halves off, then the two screws on the latch plate in the door's edge and slide the latch out. Fit the new latch first (its angled side toward the strike, where the door closes), then the two knob halves through it, screws snug. Check the latch catches the strike plate; adjust the strike if it doesn't."),
    (r"\b(?:replac\w*|install\w*|chang\w*|hang\w*)\b[^?]*\b(?:light fixtures?|ceiling lights?|chandeliers?)\b",
     "Replacing a light fixture: the breaker off and the wires tested dead with a non-contact tester (a switch off isn't enough). Take the old one down, note which wire went where, and mount the new fixture's bracket to the box, which must be rated for the weight. Connect like to like with wire nuts: black (hot) to black, white (neutral) to white, bare or green (ground) to ground, then fold them in and fit the fixture. If the wiring is aluminum, old cloth, or doesn't look like that, an electrician."),
    (r"\bceiling fans?\b",
     "Installing a ceiling fan: breaker off and tested dead. The box must be rated for a fan (marked for it, braced to a joist): an ordinary light box can't hold a fan's weight and wobble, so swap it for a fan-rated box or brace if it isn't. Mount the fan's bracket, hang the motor on its hook, and wire like to like (black to black, white to white, ground to ground; the blue to the second switched wire if there is one), then the canopy, the blades with all screws snug, and the light kit. Blades at least 7 ft off the floor. A wobble: balance kit from the box."),
    (r"\b(?:lower\w*|reduc\w*|bring down|too much|high|control\w*)\b[^?]*\bhumidity\b|\bhumid(?:ity)?\b[^?]*\b(?:house|home|basement)\b",
     "Lowering humidity in a house (30 to 50% is healthy; over about 60% grows mold): a dehumidifier sized to the space (set to 45 to 50%, drained to a floor drain), bathroom and kitchen fans run during and 20 minutes after showers and cooking (vented outside), the dryer vented outside, air conditioning in summer, gutters and the ground sloped away from the foundation, and leaks fixed. A cheap hygrometer tells you where you stand."),
)


# never the house's: a vehicle, an appliance's own door, an animal or its gear, feed, a craft's mold, a camper, a
# generator's breaker, a body (the review, 2026-12-02: a car door, moldy hay, a soap mold, the brooder's heat, the
# disposal of a dead goat had each got a house answer)
# septic, a second round (a well and septic sweep, 2026-12-11: each went to the model): checked before `_NOT_HOUSE`,
# which keeps "septic field" out of the house's own fixes
SPRING_HOUSE = (  # a spring sweep (2026-12-13): spring cleaning, the roof after winter, the outdoor water back on; a
    # mixed sweep (2026-12-14): sap on your hands (the older sap row is a vehicle's), a hose's leaky connection; a second
    # mixed sweep (2026-12-14): pitch on clothes, muddy boots, a clogged downspout; a third: a wobbly table, the stove's
    # glass, stains on a work shirt, leveling a shed; a fifth (2026-12-14): a leaky toilet, sorted by where it leaks; a
    # sixth: a garage door that won't close, one faucet's low pressure; a seventh: fog between a window's panes; a
    # ninth: a dryer slow to dry, an oven's hot spots, a musty house, a slippery deck, a light that won't go off, a hot
    # attic, a stain on the ceiling, a sump pump that keeps running, a sliding door stuck; a swelling battery; a tenth
    # (urgent household problems, 2026-12-14): a sewer backing up, a furnace that booms, a dishwasher leaking, a garage
    # door's spring snapped, a chimney leaking, a freezer or fridge that died, a water heater's relief valve dripping
    # a fifteenth mixed sweep (2026-12-14): troubles said like things done ("I put ...", "I bought ...")
    # a seventeenth mixed sweep (2026-12-14): house troubles said as they are
    # a twenty-fourth mixed sweep (2026-12-14): yard troubles said as they are
    # a fifty-third mixed sweep, 2026-12-15: the roof and the outside of the house said as they are
    # a seventy-fourth mixed sweep, 2026-12-15: plumbing and wiring said as they are
    (r"^(?![^?]*\b(?:faucet|tap|spigot|hose bib|valve|pressure washer|sink)\b)[^?]*?\b(?:washing machine|washer)\b[^?]*\b(?:is )?(?:leak\w*|leaving water|puddl\w*)\b|\bwater (?:on|under) (?:the )?floor\b[^?]*\b(?:washer|washing machine)\b",
     "A washing machine leaking: unplug it and shut the two valves behind it, then find where. Under the back "
     "while filling: the fill hoses (replace rubber ones with braided steel every 5 years, and check the "
     "washers in their ends). From the drain hose or standpipe while draining: a loose hose or a clogged drain "
     "overflowing. Under the front of a front-loader: the door seal (clean out lint and socks, look for tears) "
     "or too much soap. From underneath during the wash: the tub seal or pump, a repair call. Level it so it "
     "doesn't walk."),
    (r"\bshingles?\b[^?]*\b(?:curl\w*|cupp\w*|buckl\w*|lifting|losing (?:their )?granules|bald)\b",
     "Curling or cupped shingles mean the roof is near the end of its life, or the attic runs too hot and damp (poor "
     "ventilation cooks them from below). A few can be glued down with roofing cement on a mild day; widespread "
     "curling, bald spots and granules in the gutters mean it's time to plan a new roof before it leaks. Check the "
     "attic vents and insulation either way. Look from the ground or a ladder, not by walking on a steep or old roof."),
    (r"\b(?:roof |chimney |step |drip edge )?flashing\b[^?]*\b(?:loose|lifting|bent|pulled up|came off|rusted|gap)\b",
     "Loose flashing lets water into the roof around the chimney, vents and walls. Press it back and fasten it with "
     "roofing nails or screws with neoprene washers into solid wood, then seal the nail heads and edges with roofing "
     "sealant (not plain caulk). Rusted or torn flashing should be replaced, and chimney flashing that's tucked into "
     "the mortar may need the joint repointed. On a steep or high roof, have a roofer do it."),
    (r"\b(?:vinyl |wood )?siding\b[^?]*\b(?:loose|came off|blew off|falling off|flapping|pulled away)\b",
     "Loose vinyl siding: it's hung, not nailed tight, so a panel that's come unhooked can be snapped back with a "
     "siding zip tool (unlock the panel above, hook the loose one's lip into the one below, press it home). Nails go "
     "in the center of the slots, not tight, so it can move with the heat. Wood siding: nail it back with galvanized "
     "or stainless nails into the studs, and caulk and paint the gaps."),
    (r"\bvinyl siding\b[^?]*\b(?:warp\w*|wavy|buckl\w*|melt\w*|rippl\w*)\b",
     "Warped vinyl siding: waves or buckles usually mean it was nailed too tight to move with the heat; melted spots "
     "come from a grill or reflected sun off a low-e window. Nailed too tight: unlock the panel, back the nails off a "
     "little (centered in the slots), and it can lie flat again. Melted or badly buckled panels need replacing, and "
     "move the grill at least 10 ft away."),
    (r"\bsoffits?\b[^?]*\b(?:hole|holes|torn|missing|damaged|gap|open)\b",
     "A hole in the soffit is an open door for squirrels, bats, birds and wasps into the attic. Check nothing is "
     "living there first (watch at dusk; bats are protected in many places, so they must leave on their own before you"
     " seal it). Then patch it with a matching soffit panel, or a piece of plywood or aluminum, and cover vent holes "
     "with hardware cloth, never solid, so the attic still breathes."),
    (r"\bwindow ?sills?\b[^?]*\b(?:rott\w*|soft|punky|decayed)\b|\brott\w* window ?sills?\b",
     "A rotted window sill: probe it with a screwdriver to find how far it goes. Small soft spots: dig out the rot, "
     "let it dry, soak it with a wood hardener, fill with exterior epoxy wood filler, sand and paint. Rot across most "
     "of the sill means replacing it. Then find why: missing caulk, peeling paint, or a sill that slopes in. Seal and "
     "paint every face, and keep water running off it."),
    (r"^(?![^?]*\b(?:car|truck|van|suv|jeep|tractor|camper|rv|phone|screen|crank|latch|lock)\b)[^?]*?(?:\b(?:windows?|glass|panes?) (?:is |are |got )?(?:cracked|broken|shattered)\b|\b(?:cracked|broken) (?:window|glass|pane)\b)",
     "A cracked window: put clear packing tape over the crack on both sides for now (it keeps it from spreading and "
     "keeps out drafts), and plastic over it if it's broken through. Wear gloves and eye protection near broken glass."
     " A single pane in an old wood sash can be reglazed yourself; a double-pane unit is ordered by size from a glass "
     "shop or the window maker (often under warranty)."),
    (r"\bstorm doors?\b[^?]*\b(?:broke\w*|won'?t (?:close|latch|stay)|slams?|sagging|closer|closes? (?:too )?(?:fast|hard|quick\w*))\b",  # too fast: sweep 489
     "A storm door that's broken: most trouble is the closer, the tube at the top. If it slams or won't close, adjust "
     "the screw on the end of the closer, or replace the closer (cheap, two pins). If it won't latch, adjust or move "
     "the strike plate; if it sags, tighten the hinge screws into the frame. A wind chain stops it from blowing open "
     "and bending."),
    (r"\b(?:porch|outdoor|outside|front door|back door|garage) lights?\b[^?]*\b(?:won'?t|doesn'?t|isn'?t|not) (?:turn on|come on|work\w*)\b",
     "A porch light that won't turn on: try a new bulb first (outdoor bulbs wear faster in cold and heat). Check the "
     "switch, any dusk-to-dawn sensor (cover it to test) or motion sensor and its setting, and the breaker and GFCI "
     "(outdoor circuits are often on a GFCI in the garage, bathroom or basement). If it's still dead, shut off the "
     "breaker before opening the fixture: water inside and corroded connections are common."),
    (r"\bfoundations?\b[^?]*\b(?:crack\w*|has a crack)\b|\bcrack\w*\b[^?]*\bfoundations?\b",
     "A crack in the foundation: hairline cracks (narrower than 1/8 inch) from concrete shrinking are common and "
     "mostly cosmetic: seal them against water with masonry caulk or epoxy injection. Watch for cracks wider than 1/4 "
     "inch, ones that are growing (mark the ends and date it), horizontal cracks or a bowed wall, stair-step cracks in"
     " block, or doors and windows sticking: those mean movement, and a structural engineer should look. Fix gutters "
     "and grading so water drains away first."),
    (r"\b(?:concrete |front |back |porch |cement )?steps? (?:is |are )?(?:crumbl\w*|flak\w*|spall\w*|falling apart|broken|cracked)\b(?![^?]*\bstool\b)",
     "Crumbling concrete steps (spalling) are freeze-thaw and salt at work. Chip off the loose concrete down to sound,"
     " clean it, and rebuild with a bonding agent and a patching or vinyl concrete repair mix, shaping the edge with a"
     " form board; cure it slowly. Badly broken steps are safer replaced. Meanwhile, mark the bad edge. Use sand, not "
     "salt, on concrete in its first winter, and seal it every few years."),
    (r"\bbricks?\b[^?]*\b(?:crumbl\w*|flak\w*|spall\w*|falling apart|chipping)\b",
     "Crumbling brick (the face flaking off) is water getting in and freezing, often from a leaking gutter or "
     "downspout, or hard modern mortar or sealer that traps moisture. Fix the water first. Badly spalled bricks can be"
     " chiseled out and replaced with matching ones, and joints repointed with a soft mortar (Type N or O, or lime for"
     " old brick), never harder than the brick. Never pressure-wash or seal old brick with a non-breathable coating."),
    (r"\bgarage doors?\b[^?]*\b(?:won'?t|doesn'?t|will not|isn'?t) (?:open|go up|lift|come up)\b",
     "A garage door that won't open: check the remote batteries and the wall button, that the opener has power, and "
     "the lock switch on the wall panel. A loud bang, then the door won't lift, is usually a broken torsion spring: "
     "don't try to lift it or touch the springs or cables, they hold enormous force and can kill. Leave it closed and "
     "call a garage door technician. If the opener hums but the door doesn't move, the manual release may be pulled, "
     "or the spring's broken."),
    # sweep 488: pressure-washing siding (the model's; a rotting deck and a leaking skylight are core/shop_facts')
    (r"\b(?:pressure|power)[- ]?wash\w*\b[^?]*\b(?:siding|the house|house|vinyl|brick)\b",
     "Pressure washing siding: vinyl takes a low setting (a 25 or 40 degree tip, 1,300 to 1,600 psi) with a siding "
     "cleaner, aimed down and straight on, never up under the laps (water gets behind it), from 3 feet away. Cover "
     "outlets, lights and plants, and keep off windows. Wood and old brick: a garden hose and a soft brush instead, "
     "since pressure gouges wood and blows out mortar. A ladder and a pressure washer don't mix: use an extension wand."),
    (r"\bdeck boards?\b[^?]*\b(?:cupp\w*|cupp?ed|curl\w*|warp\w*)\b",
     "Cupping deck boards: the underside is wetter than the top, usually from poor airflow under a low deck or a board "
     "laid bark-side up. Let them dry through a warm spell, then screw them down firmly (two screws at each joist); a "
     "light sanding flattens a small cup. Badly cupped ones flip or replace. Clear plants and debris from underneath "
     "and seal all sides of new boards."),
    (r"\bmoss\b[^?]*\b(?:on|growing on) (?:the |my |our )?roof\b|\broof\b[^?]*\bmoss\b",
     "Moss on the roof: never pressure-wash shingles, it strips the granules. Spray a moss killer made for roofs (or "
     "a zinc sulfate mix) on a dry day, wait for it to die, and brush off what's loose gently from the top down. Trim "
     "branches for more sun, keep the gutters clear, and a strip of zinc or copper along the ridge keeps it off. Work "
     "from a ladder or with a harness: wet moss is slick."),
    (r"\b(?:fridge|refrigerator|freezer)\b[^?]*\b(?:smells?|stinks?|odou?r)\b|\b(?:smell|stink|odou?r)\b[^?]*\b(?:in|out of) (?:the |my |our )?(?:fridge|refrigerator|freezer)\b",
     "A smelly fridge: take everything out and throw away what's off (check the back of every shelf and the crisper "
     "drawers, where things hide). Wash the shelves and drawers in warm water with a spoon of baking soda per quart, "
     "and wipe the door gaskets. Empty and wash the drip pan underneath if you can reach it. Leave an open box of "
     "baking soda or a bowl of dry coffee grounds inside. A smell that comes back with nothing spoiled is often the "
     "drain hole at the back blocked: flush it with warm water."),
    (r"\b(?:washing machine|washer)\b[^?]*\b(?:won'?t|doesn'?t|isn'?t|not) drain\w*\b|\b(?:water|clothes)\b[^?]*\bleft in "
     r"(?:the )?(?:washing machine|washer)\b",
     "A washer that won't drain: unplug it first. Most front-loaders have a coin trap or drain filter behind a small "
     "panel at the bottom front: put towels and a shallow pan down and unscrew it slowly (socks and coins are the usual "
     "jam). Then check the drain hose for a kink or clog, and that the standpipe it goes into isn't blocked. If the "
     "pump hums but nothing moves it's jammed or failed; a top-loader that won't drain or spin can be its lid switch."),
    (r"\b(?:porch|deck|front|back) (?:steps?|stairs?|boards?)\b[^?]*\b(?:rott\w*|soft|spongy|rotting|broken)\b",
     "Rotten porch steps: block them off until fixed, a soft tread gives way underfoot. Poke the wood with a "
     "screwdriver: where it sinks in, it's rot. A rotten tread alone: replace it with pressure-treated lumber, screwed "
     "down. Rot in the stringers (the notched boards under the treads) or where they rest on the ground means "
     "replacing them too, set on concrete or gravel off the soil. Find the water causing it, often a gutter or a "
     "downspout dumping on them."),
    (r"\bconcrete\b[^?]*\b(?:flaking|spalling|chipping|pitting|crumbling|scaling)\b",
     "Concrete flaking after salt is scaling: rock salt drives freeze and thaw damage into the surface, worst while "
     "it's young. Stop using rock salt there (sand for grip, or calcium magnesium acetate), and never a fertilizer or "
     "ammonium melter. Sweep off what's loose, wash it, let it dry and seal it with a penetrating silane or siloxane "
     "sealer. Deep spots can be patched with a concrete resurfacer."),
    (r"\bwater\b[^?]*\b(?:out of|in) (?:my|the|our) basement\b|\bbasement\b[^?]*\b(?:flooded|flooding|full of water)\b",
     "Water in the basement: stay out of it if it's near outlets, cords, the furnace or the panel until the power to "
     "the basement is off (at the panel only if you can reach it on dry ground; otherwise call the power company). "
     "Then a submersible pump or a wet/dry vac, windows open, fans and a dehumidifier; pull wet carpet, boxes and "
     "drywall within a day or two before mold starts. Find where it came from: a burst pipe (shut the main), a sump "
     "that stopped, or gutters and grading."),
    (r"\b(?:bought|moved into|have|got) (?:a |the |our )?(?:new )?(?:house|home|place|property) with (?:a |the )?"
     r"septic\b|\bfirst time with (?:a )?septic\b",
     "Living with a septic system: have the tank pumped every 3 to 5 years (find the lid, and ask the last owner for "
     "the records); spread out laundry and long showers; nothing down the drains but toilet paper and waste (no "
     "wipes, grease, paint or medicines, and go easy on bleach and the disposal); keep vehicles, animals and trees "
     "off the drain field. Warning signs: slow drains everywhere, gurgling, a sewage smell, or soggy, bright green "
     "grass over the field."),
    (r"\b(?:sewer|sewage|drains?)\b[^?]*\b(?:backing up|backed up|coming up)\b|"
     r"\bwater\b[^?]*\b(?:backing up|backs up|coming up)\b[^?]*\b(?:tub|shower|floor drain|basement drain|toilet)\b",
     "Sewage backing up: stop using water now (no flushing, showers, laundry or dishwasher), since everything you run "
     "comes up at the lowest drain. Keep people and pets away from it: it carries germs, so gloves and boots if you "
     "must go near. If it's near outlets or appliances, shut the power to that area off at the panel only if you're "
     "dry. Then a plumber or drain service to clear the main line (often roots or a clog at the cleanout), and on a "
     "city line, call the city first: a blocked main in the street is theirs. Clean up with bleach water and throw "
     "out anything soft it soaked."),
    (r"\b(?:furnace|boiler|heater)\b[^?]*\b(?:boom\w*|bang\w* when it (?:starts|lights|kicks on)|puffs?|whoomp\w*|"
     r"small explosion)\b",
     "A furnace that booms as it lights is gas building up before it catches (delayed ignition), and it can crack the "
     "heat exchanger, which leaks carbon monoxide. Turn it off at its switch now and call a heating technician; "
     "usually it's dirty burners or a weak igniter. Make sure your carbon monoxide alarm works meanwhile. If you "
     "smell gas, get out and call the gas company from outside."),
    (r"\bdishwasher\b[^?]*\b(?:leak\w*|water (?:on|under) the floor|puddle)\b",
     "A dishwasher leaking: turn it off and shut its water valve (under the sink) and towel up. Under the door is "
     "usually the door gasket (wipe it, check for tears) or too much or the wrong soap (only dishwasher detergent). "
     "Under the machine or the floor: the drain hose clamp, the inlet valve or the pump, so pull the kick plate and "
     "look with a flashlight while it fills. Water under the flooring needs drying out fast to stop mold."),
    (r"\bgarage door\b[^?]*\bspring\b[^?]*\b(?:snapped|broke|broken|popped|came off)\b",
     "A garage door with a broken spring: don't use the opener or lift it by hand, since the door is now its full "
     "weight (often 150 pounds or more) and can drop. Unplug the opener, and if the door's down, leave it down. "
     "Replacing a torsion spring (the one above the door) is a job for a garage door technician: it's wound under "
     "enough tension to break bones. Side extension springs need their safety cables, and both are replaced as a pair."),
    (r"\bchimney\b[^?]*\b(?:leak\w*|water (?:coming|dripping|running))\b",
     "A chimney letting water in: look from the ground or a safe ladder at, in order, the cap (a missing one lets rain "
     "straight down), the crown (the concrete top, cracked), the flashing where it meets the roof (lifted or rusted), "
     "and the brick or mortar (soaks water like a sponge, and needs a breathable masonry sealer once repointed). "
     "Flashing is the most common. Don't light a fire with water in the flue until it's dry."),
    (r"\b(?:freezer|fridge|refrigerator)\b[^?]*\b(?:died|quit|stopped (?:working|cold|cooling)|stopped|isn'?t cold|warm)\b"
     r"[^?]*\b(?:meat|food|everything|overnight|full)\b",
     "Food in a freezer or fridge that died: keep the door shut; a full freezer holds about 48 hours, half full about 24. Food "
     "with ice crystals or at 40 F or below can be refrozen. Fridge food above 40 F for more than 2 hours (meat, milk, "
     "eggs, leftovers, soft cheese) goes in the trash: when in doubt, throw it out. Move meat to a cooler with ice or "
     "a neighbor's freezer. Then check the plug, the breaker, and that the coils and fan aren't blocked."),
    (r"\b(?:pressure relief|relief|t ?& ?p|temperature and pressure)\b[^?]*\bvalve\b[^?]*\b(?:drip\w*|leak\w*|"
     r"running|spraying)\b",
     "A water heater's relief valve dripping is a safety valve doing its job: the tank is too hot or the pressure too "
     "high. Never cap or plug it. Turn the temperature down to 120 F. If you have a check valve or a pressure "
     "regulator, you need an expansion tank (they fail too: tap it, a full one sounds solid). A valve that keeps "
     "dripping after that is worn and is replaced, a cheap part. Spraying or the tank rumbling hot: turn off its gas "
     "or power and call a plumber now."),
    (r"\b(?:phone|laptop|tablet|vape|power bank|lithium|tool|drill|e-?bike|scooter)(?:'?s)? batter(?:y|ies)\b[^?]*\b(?:swell\w*|swollen|puff\w*|bulg\w*)\b"
     r"|\b(?:swollen|swelling|puffy|bulging) (?:phone |laptop |lithium )?batter(?:y|ies)\b",
     "A swelling lithium battery can catch fire, so act now. Stop using and charging it, and unplug it. Don't press, "
     "puncture or try to flatten it. If you can do it safely, set the device on a non-flammable surface away from "
     "anything that burns (concrete outside, or a metal pan), and keep it out of the bedroom. Then take it to a "
     "battery recycling drop-off or a repair shop, never the trash. A phone or laptop with a swollen battery needs it "
     "replaced. If it hisses, smokes or gets hot: get away from it, and call your emergency number if it catches."),
    (r"\bdryer\b[^?]*\b(?:takes? (?:forever|too long|so long|two cycles)|(?:doesn'?t|won'?t|not) dry\w*(?: (?:well|all the way))?|slow to dry|still damp)\b",
     "A dryer slow to dry is nearly always the vent: lint packed in the duct and the outside hood. That's a fire risk "
     "too, so deal with it now. Clean the lint screen (wash it if it's waxy from dryer sheets), then unplug it (shut "
     "the gas on a gas one), pull it out and brush the whole duct to the outside, and check the outside flap opens "
     "when it runs. Replace a crushed foil or plastic duct with rigid metal, as short as you can. If air blows "
     "strongly outside and it's still slow, it isn't heating fully: a heating element, thermostat or the gas valve."),
    (r"\boven\b[^?]*\b(?:doesn'?t|won'?t|not) (?:heat|cook|bake) evenly\b|\boven\b[^?]*\b(?:isn'?t|is not) (?:heating|cooking|baking) evenly\b|\boven\b[^?]*\b(?:hot spots?|uneven\w*|burns? (?:one side|the bottom))\b",
     "An oven that bakes unevenly: put an oven thermometer in the middle and compare it to the dial after 20 minutes; "
     "most ovens can be recalibrated a few degrees in their settings (the manual). Every oven has hot spots, so turn "
     "the pan halfway through, bake on the middle rack, leave a couple of inches around pans for air, and don't line "
     "the racks or floor with foil. One side always burns, or it suddenly changed: a failing bake or broil element "
     "(a bubble or break in it), a bad igniter on gas, or a door seal that's torn."),
    (r"^(?![^?]*\b(?:basement|crawl ?space|washer|washing machine|towels?|car|truck|fridge|dishwasher)\b)[^?]*?(?:\b(?:house|home|room|"
     r"closet|cabin|place)\b[^?]*\b(?:smells? musty|musty|smells? (?:like )?mildew|smells? damp)\b|\b(?:musty|mildew) (?:smell|odou?r)\b[^?]*\b(?:"
     r"house|home|room|closet|cabin|place)\b)"  # "a musty smell in the closet": sweep 493
     r"|^\s*(?:hey mia,? )?how (?:do|can) (?:i|we) get rid of (?:a |the |that )?(?:musty|mildew|mildewy) (?:smell|odou?r)\s*[?.!]*\s*$",  # sweep 613
     "A musty-smelling house is damp somewhere: mold or mildew growing on something wet. Find it by nose: under "
     "sinks, behind the toilet, closets on outside walls, the basement or crawl space, carpet, and the window sills. "
     "Fix the water (a leak, a dryer vented indoors, firewood stored inside, no bath fan), then keep the humidity "
     "under 50% (a cheap hygrometer tells you; a dehumidifier or fans if it's higher). Clean small moldy patches with "
     "soap and water and dry them; throw out wet cardboard and anything moldy and soft. Mold bigger than about 10 sq "
     "ft, or someone getting sick, is a job for a pro."),
    (r"^(?![^?]*\b(?:ice|icy|snow\w*|frost\w*|sleet)\b)[^?]*?\b(?:deck|porch|patio|steps|boardwalk|ramp)\b[^?]*\b(?:slippery|slick|slimy)\b",
     "A deck slippery when it isn't icy is algae, moss or mildew growing in damp shade. Scrub it with a deck cleaner "
     "made with oxygen bleach (sodium percarbonate) and a stiff brush, rinse, and let it dry; a pressure washer on a "
     "wide fan tip and low pressure only, or it tears the wood. Trim back branches to let in sun and air, and keep "
     "leaves off it. Once dry, a penetrating stain with a little grit mixed in, or grit strips on the steps, keeps "
     "feet from sliding."),
    (r"\b(?:porch|outdoor|outside|yard|security|flood) lights?\b[^?]*\b(?:won'?t|doesn'?t|will not) (?:turn off|shut off|go off)\b"
     r"|\b(?:porch|outdoor|outside|yard) lights?\b[^?]*\b(?:stays? on|on all day)\b",
     "An outdoor light that won't turn off, by its kind: one with a dusk-to-dawn sensor (a small eye on the fixture "
     "or bulb) stays on if the eye is dirty, shaded or failed: wipe it, or test it by shining a flashlight on it "
     "(off) and covering it (on); a new sensor or fixture fixes a failed one. A motion light stuck on: set its "
     "switch to auto, turn it off at the switch for 30 seconds to reset it, and check the sensitivity dial. A plain "
     "light on a wall switch that won't go off: the switch has failed; breaker off, then replace the switch."),
    (r"\battic\b[^?]*\b(?:too hot|so hot|hot|heat\w* up)\b",
     "A hot attic: in summer it can reach 140 F, which heats the house below and cooks shingles. Ventilate it: air "
     "should come in low at the soffit vents (check insulation isn't blocking them; baffles keep a channel open) "
     "and leave high at a ridge vent or gable vents, about 1 sq ft of vent for every 150 sq ft of attic floor. Add "
     "insulation on the attic floor (R-38 to R-60 in most places) so the heat doesn't come down, and seal gaps around "
     "lights, pipes and the hatch. A solar or powered attic fan helps only if the soffit vents can feed it."),
    (r"\b(?:water |brown |yellow )?stains?\b[^?]*\bceiling\b|\bceiling\b[^?]*\b(?:water )?stains?\b",
     "A water stain on the ceiling means water came through from above: find the source before painting. Under a "
     "bathroom: the toilet's wax ring, a tub or shower drain, or failed caulk. Under the attic or roof: a roof leak "
     "(often at flashing, a vent boot or a chimney; look in the attic in a rain with a flashlight), or condensation "
     "from a bath fan venting into the attic. Under a pipe run: a slow drip. Once it's fixed and dry, a soft or "
     "sagging spot needs cutting out and patching; a dry, firm one takes a stain-blocking primer (oil or shellac "
     "based), then ceiling paint. A bulging, water-filled ceiling: breaker off below it, bucket under, and pierce it."),
    (r"\bsump pump\b[^?]*\b(?:keeps? running|run(?:s|ning)? (?:all the time|constantly|nonstop|non-stop)|won'?t (?:stop|shut off)|"
     r"(?:keeps? )?(?:cycling|turning on and off)|runs? every (?:few )?minutes?)\b",
     "A sump pump that keeps running: look in the pit. Water still pouring in after rain: a high water table, and it's "
     "doing its job (have a backup pump or battery backup). Pit empty and it runs: the float switch is stuck up, "
     "tangled in its cord or on the pit's side; free it (unplug first). It runs, stops, and runs again every minute "
     "or two: the check valve on the discharge pipe has failed, so water runs back into the pit; replace it. Also "
     "check the discharge outside isn't frozen or draining right back toward the house."),
    # sweep 620: a sliding glass (patio) door that sticks, placed first; a bare "sliding door" stays the barn door's
    # (sweep 489 decided it on a homestead)
    (r"\b(?:sliding (?:glass|patio) |glass sliding |patio |slider )doors?\b(?![^?]*\b(?:barn|shed|closet)\b)[^?]*\b(?:stuck|sticks|sticking|jammed|won'?t (?:slide|open|close|move)|hard to (?:open|slide))\b",
     "A sliding glass door that sticks: vacuum the bottom track, then scrub out the grit with a stiff brush and wipe it "
     "(no oil or grease, it holds dirt; a little silicone spray is fine). Still dragging: the rollers. There's an "
     "adjusting screw behind a small cap at each bottom corner of the door; turn it to raise the door off the track "
     "evenly (a quarter turn at a time, both sides). Worn or broken rollers: lift the door out (two people, it's heavy "
     "glass) and replace them; take one to the hardware store to match it. Bent track: a block of wood and a hammer."),
    (r"\b(?:barn|sliding|slider|shed) doors?\b[^?]*\b(?:stuck|sticks|sticking|jammed|won'?t (?:slide|open|close|move)|hard to (?:open|slide))\b",
     "A sliding barn door stuck: look at the track first. Clean dirt, bird nests and ice out of it, and check it "
     "hasn't sagged or pulled loose from the wall (tighten or re-anchor it into the framing). Check the rollers turn "
     "freely (a little dry lubricant or graphite, not grease, which collects dirt), and that the door hasn't swollen "
     "or dropped so its bottom drags on the floor or the guide; lift it on its hangers' adjusters. In winter, frozen "
     "ground at the bottom heaves up: clear it and chip away ice."),
    (r"\b(?:fog\w*|cloud\w*|condensation|moisture|haz\w*|wet)\b[^?]*\bbetween (?:the )?(?:panes|glass)\b",
     "Fog between a window's panes means the seal of the double-glazed unit has failed: the insulating gas has "
     "leaked out and damp air got in, so it won't clear by wiping or by lowering the room's humidity. It's a cold "
     "spot more than an emergency. The fix is a new sealed glass unit (an insulated glass unit, IGU) fitted into the "
     "old frame: a glass shop measures and makes it, far cheaper than a new window; check the window's warranty "
     "first, as seals are often covered for 10 to 20 years. Defogging services drill and dry it, but the seal stays "
     "broken."),
    (r"\bgarage doors?\b[^?]*\b(?:won'?t|doesn'?t|will not|isn'?t) (?:close|shut|go down|stay (?:down|closed))\b"
     r"|\bgarage doors?\b[^?]*\b(?:goes|comes|bounces|reverses) back up\b",
     "A garage door that won't close (it starts down, then goes back up, or the opener's light blinks): it's almost "
     "always the safety sensors, the two little eyes a few inches up each side of the door. Check nothing's in the "
     "way, wipe their lenses, and line them up so both lights glow steady (a bumped one blinks or goes dark); tighten "
     "the bracket. Closes from the wall button held down but not the remote: same thing. If it still reverses, the "
     "close-force or travel limit on the opener needs setting (its manual). A broken spring (a loud bang, a gap in "
     "the coil above the door, the door suddenly heavy): don't run it or lift it, and call a garage door company, "
     "since those springs hold enough force to kill."),
    (r"^(?![^?]*\b(?:shower|hot water|whole house|everywhere|well)\b)[^?]*?(?:\b(?:faucet|tap|sink)\b[^?]*\b(?:low|weak|"
     r"poor|bad|no)\b[^?]*\bpressure\b|\b(?:low|weak|poor) (?:water )?pressure\b[^?]*\b(?:faucet|tap|sink)\b)",
     "Low pressure at one faucet: unscrew the aerator on the spout's tip (pliers wrapped in a rag) and rinse out the "
     "grit, or soak it in vinegar overnight; that's the usual fix. Still low: check both shutoff valves under the sink "
     "are fully open, then the cartridge (shut the valves, take the handle off and pull it: grit sits under it). Low "
     "on hot only, at every tap: the water heater (flush it). Low everywhere: the house's pressure, not the faucet."),
    (r"^(?![^?]*\b(?:base|floor|wax ring|running|runs|keeps? running|ghost|flush\w*|clog\w*)\b)[^?]*"
     r"(?:\b(?:leak\w*|leaky|dripp\w*)\b[^?]*\btoilets?\b|\btoilets?\b[^?]*\b(?:leak\w*|leaky|dripp\w*)\b)",
     "A leaky toilet, by where the water is: put a few drops of food coloring in the tank and wait 20 minutes. Color "
     "in the bowl without flushing: the flapper leaks, so replace it (shut the water, flush, unhook the chain and the "
     "old one, fit the new to match). Water on the floor at the base: the wax ring, which means lifting the toilet "
     "and fitting a new one. Drips under the tank: snug the tank bolts a quarter turn at a time (porcelain cracks if "
     "forced), or replace their rubber washers. At the supply line or its valve: tighten the nut gently, or replace a "
     "braided line for a few dollars. Shut the valve behind the toilet first for any of it."),
    (r"\b(?:wobbl\w*|rock\w*|uneven)\b[^?]*\b(?:tables?|chairs?|desks?|benches?)\b|\b(?:tables?|chairs?)\b[^?]*\bwobbl\w*\b",
     "A wobbly table: first see whether it's the floor or the table. On a flat floor, a short leg takes an adjustable "
     "glide or a felt pad; on an uneven floor, a folded shim under the short leg. Wobbling at the joints means loose "
     "legs: tighten the bolts or corner brackets underneath, or for a glued joint, work wood glue in, clamp it square "
     "overnight, and add a corner block screwed in for strength."),
    (r"\b(?:wood ?stove|stove|fireplace|insert)\b[^?]*\b(?:glass|window)\b|\b(?:glass|window)\b[^?]*\b(?:wood ?stove|stove door)\b",
     "Woodstove glass: clean it cold with a damp paper towel dipped in the fine white ash from the stove, rubbed in "
     "circles, then wiped clean, which takes the black off without scratching; or a stove glass cleaner. Never "
     "abrasive pads or water on hot glass. It stays clean with dry wood (under 20%) and a hot fire with the air open: "
     "black glass every day means wet wood or the air turned down too far, which also builds creosote in the "
     "chimney."),
    (r"^(?![^?]*\b(?:grease|oil|sweat|rust|blood|grass|wine|ink|coffee|paint|tar|mud)\b)[^?]*?\bstains? (?:out of|off|from) (?:a |my |the )?(?:work shirts?|work clothes|work pants|overalls)\b",
     "Stains out of work clothes, by kind, before the dryer sets them: grease and oil, dish soap rubbed in and left 10 "
     "minutes, then the hottest wash the label allows; grass, an enzyme laundry detergent or a little rubbing "
     "alcohol; sweat and yellow collars, a paste of baking soda and water or a soak in oxygen bleach; blood, cold "
     "water only, then hydrogen peroxide on white. Check it's gone before drying, and treat it again if not."),
    (r"\blevel\w*\b[^?]*\b(?:shed|outbuilding|coop|playhouse)\b|\b(?:shed|coop)\b[^?]*\b(?:not level|out of level|leaning|sinking)\b",
     "Leveling a shed: find the low corner with a long level or a string line. A small shed on blocks: jack the low "
     "corner a little (a bottle jack on a board, beside the block), add solid concrete pavers or composite shims on "
     "the block, then lower it. Doors that bind usually free up once it's level. For a new or sinking shed, the fix is "
     "a base of 4 inches of compacted gravel a foot wider than the shed, or concrete blocks on firm, dug-down ground, "
     "never on topsoil."),
    (r"\b(?:sap|pine pitch|pitch|resin)\b[^?]*\b(?:clothes|shirt|pants|jeans|jacket|coat|fabric|gloves)\b",
     "Sap or pitch on clothes: scrape off what you can, then dab rubbing alcohol or hand sanitizer on it with a cloth, "
     "working from the outside in until it lifts (test a hidden spot on delicate fabric first). Rub a little dish soap "
     "in and wash it on the warmest the label allows. Check it before drying, since the dryer sets what's left; "
     "repeat if needed. Hardened pitch lifts more easily after a few minutes in the freezer and a scrape."),
    (r"\bmud(?:dy)?\b[^?]*\b(?:boots|shoes)\b|\b(?:boots|shoes)\b[^?]*\bmud(?:dy)?\b",
     "Cleaning muddy boots: let the mud dry, knock it off outside and brush off the rest with a stiff brush, then wipe "
     "or rinse with a damp cloth or the hose (no soaking for leather). Stuff wet boots with newspaper and let them "
     "dry at room temperature, never by the stove or a heater, which cracks leather and melts glue. Leather boots "
     "then get a coat of conditioner or waterproofing; rubber boots just a rinse inside and out."),
    (r"\b(?:unclog|clear|clean|clogged)\w*\b[^?]*\bdown ?spouts?\b|\bdown ?spouts?\b[^?]*\b(?:clogged|blocked|unclog\w*)\b",
     "Unclogging a downspout: start at the bottom, pulling off the elbow or extension and pulling out what's there. "
     "Then run a hose up from the bottom, or down from the top with the nozzle on jet, to push the clog loose; a "
     "plumber's snake or a long stick works for a stubborn one. Tap along the pipe to hear where it's packed. Clear the "
     "gutter above it first, and a leaf strainer in the gutter's outlet keeps it from filling again. Ladder steady, "
     "someone holding it."),
    (r"\b(?:sap|pine sap|tree sap|pitch|resin)\b[^?]*\b(?:hands?|skin|fingers?|arms?)\b|\b(?:hands?|skin)\b[^?]*\bsap\b",
     "Sap off your hands: rub in a little oil first (cooking oil, butter, peanut butter or baby oil), work it in a "
     "minute until the sap softens, then wash with dish soap and warm water. Rubbing alcohol or hand sanitizer works "
     "too. A pumice or gritty hand cleaner takes the last of it. Gloves, or a rub of oil on your hands before "
     "the job, make the next time easier."),
    # sweep 499: a stuck hose reel (the model's)
    (r"\bhose reel\b[^?]*\b(?:stuck|won'?t (?:turn|wind|reel|spin|crank)|jammed|hard to (?:turn|crank)|leak\w*)\b",
     "A stuck hose reel: shut the water and drain the hose (the weight of water makes it hard to turn), then check "
     "the hose isn't jammed or crossed under itself on the drum. A crank that's stiff wants silicone spray on the "
     "axle and the swivel; rust or grit there means taking the crank off and cleaning it. A reel leaking at the "
     "hub: the O-rings in the swivel, sold as a kit for most."),
    (r"\b(?:leak\w*|drip\w*)\b[^?]*\bhose\b[^?]*\b(?:connection|connector|fitting|coupling|spigot|faucet|end)\b"
     r"|\bhose\b[^?]*\b(?:connection|connector|fitting|coupling)\b[^?]*\bleak\w*\b"
     r"|^(?![^?]*\b(?:drain|washer|washing machine|dishwasher|radiator|dryer|heater|coolant|car|truck|fuel|air|vacuum|hydraulic|tractor)\b)[^?]*?\bhose\b[^?]*\bleak\w*\b[^?]*\b(?:at|from|by) the (?:connection|connector|fitting|coupling|spigot|faucet|end)\b",  # sweep 499
     "A leaky hose connection: the usual fix is a new rubber washer inside the female end (they're cheap in a pack, "
     "and the old one goes hard and flat). Thread it on straight and hand-tight. Still dripping: wrap the faucet's "
     "threads with plumber's tape, or check the end for a crushed or split coupling, which a clamp-on hose mender "
     "replaces after cutting the bad end off. A leak at the faucet's handle is its packing nut: snug it a quarter "
     "turn."),
    (r"\bspring[- ]?clean\w*\b(?![^?]*\b(?:coops?|barns?|campers?|rv|hives?|garage|shop)\b)",
     "Spring cleaning, a room at a time, top to bottom: ceiling fans, light fixtures and high shelves first, then "
     "windows and screens, walls and baseboards, and the floors last. Once a year pull out the furniture and "
     "appliances to clean behind them, wash the curtains and bedding, turn the mattress, clean the oven, the "
     "fridge's coils and the dryer vent, and change the furnace filter. Test the smoke and carbon monoxide alarms "
     "while you're at it, and declutter as you go: a box to give away and a bag for the trash."),
    (r"\broofs?\b[^?]*\b(?:after (?:the )?winter|in (?:the )?spring|this spring)\b|\b(?:after (?:the )?winter|in (?:the )?spring)\b[^?]*\broofs?\b",
     "Checking the roof after winter: from the ground first, with binoculars, for missing, cracked or curled shingles, "
     "lifted flashing at the chimney, vents and skylights, sagging lines and moss, and granules piled in the gutters "
     "or at the downspouts. Then in the attic on a sunny day: light through the boards, stains, damp insulation or "
     "mold mean a leak, often from an ice dam. Clear the gutters. Use a ladder only on a dry, calm day with someone "
     "holding it; walking a steep or wet roof is a roofer's job, since falls from roofs are a common way people get "
     "badly hurt."),
    (r"\b(?:outdoor|outside|garden|hose)\b[^?]*\b(?:water|faucets?|spigots?|hose bibs?)\b[^?]*\bback on\b"
     r"|\bturn\w* on\b[^?]*\b(?:outdoor|outside) (?:water|faucets?|spigots?|hose bibs?)\b",
     "Turning the outdoor water back on, once nights stay above freezing: close the outdoor faucet's drain cap or "
     "the bleed screw on the inside valve, open the shutoff inside (usually in the basement or crawlspace where the "
     "pipe goes through the wall) slowly, then open the faucet outside until the air spits out and it runs smoothly. "
     "Watch the valve and the pipe inside for drips for a few minutes: a pipe split in a freeze often leaks only once "
     "the water is back on, and a frost-free faucet split inside the wall shows up as a damp spot or wet floor when "
     "you run it."),
)

FALL_HOUSE = (  # a fall sweep (2026-12-13): the furnace before winter
    (r"\b(?:furnace|boiler|heat pump|heating system)\b[^?]*\b(?:before (?:the )?winter|for (?:the )?winter|in (?:the )?fall|for fall|tune[- ]?up|check\w*)\b",
     "Checking the furnace before winter: change the filter (and every 1 to 3 months through the season), clear "
     "anything stored within 3 ft of it, make sure the vents and returns in the rooms aren't blocked, and test the "
     "carbon monoxide and smoke alarms. Turn it on before the first cold night: a burning-dust smell the first hour "
     "is normal; a smell of gas, soot, or a flame that's yellow instead of blue is not. A yearly service by a heating "
     "technician (burner, heat exchanger cracks, the flue) is worth it for gas, oil and propane. Smell gas: leave the "
     "house and call the gas company from outside."),
)

WINTER_HOUSE = (
    # sweep 462: ice and snow around the place (each went to the model; sand on ice is sweep 424's row)
    (r"\bshovel\w*\b[^?]*\b(?:the |my |our )?(?:deck|porch)\b|\b(?:deck|porch)\b[^?]*\bshovel\w*\b|\bsnow off (?:the |my |our )?(?:deck|porch)\b",
     "Shoveling a deck: yes, once snow gets deep or heavy (a deck is built for about 40 lb per sq ft, and wet snow can "
     "reach that at a foot or two). Use a plastic shovel and push along the boards, not across, leaving a thin layer "
     "rather than scraping. No rock salt on wood or composite (calcium magnesium acetate if you must), and no metal "
     "blade or ice chopper on the boards."),
    (r"\bicicles?\b(?![^?]*\b(?:lights?|decorations?|ornaments?)\b)",
     "Icicles: knock big ones down from the ground with a roof rake or a long pole, standing to the side, never under "
     "them, and keep people and animals out from under the eaves meanwhile (a big one can kill). Lots of icicles "
     "along the roof's edge usually mean an ice dam: heat leaking into the attic melts snow that refreezes at the "
     "cold eaves. The lasting fix is air sealing and insulation in the attic, and attic ventilation."),
    # sweep 456: pipes in a crawlspace (it went to the model)
    (r"\b(?:insulat\w*|protect\w*|keep\w*)\b[^?]*\bpipes?\b[^?]*\bcrawl ?space\b|\bcrawl ?space\b[^?]*\bpipes?\b[^?]*\b(?:freez\w*|froze|insulat\w*)\b",
     "Pipes in a crawlspace: wrap them in foam pipe sleeves (the split kind, seams taped), and on the coldest runs put "
     "thermostatic heat cable under the foam (made for pipes, UL-listed, plugged into a GFCI). Close the crawlspace "
     "vents for winter and cover them with foam, skirt a mobile home, and seal gaps in the walls. On a hard freeze, "
     "drip the faucets those pipes feed and open the cabinet doors under the sinks."),
    # sweep 445: the pump house (it went to the model)
    (r"\b(?:insulat\w*|heat\w*|keep\w*|warm\w*)\b[^?]*\b(?:pump ?house|well ?house|pump shed|well pit|pressure tank)\b",
     "Insulating a pump house: rigid foam board (1 to 2 in) on the walls, ceiling and inside of the door, every gap "
     "sealed with spray foam, and a tight door. On the coldest nights a small heat source: a well-house heater or "
     "thermostatic heat-tape on the exposed pipes (made for pipes, UL-listed, with a built-in thermostat), or a "
     "plain incandescent bulb kept clear of anything that burns. A cheap thermometer inside shows if it nears "
     "freezing."),
    # sweep 432: laundry in winter (each went to the model)
    (r"\b(?:hang|line[- ]?dry|dry)\w*\b[^?]*\b(?:clothes|laundry|wash)\b[^?]*\b(?:outside|outdoors|on the line)\b[^?]*\b(?:winter|cold|freez\w*)\b|"
     r"\b(?:winter|freezing)\b[^?]*\b(?:clothes ?line|line[- ]?dry\w*)\b",
     "Line-drying in winter: yes, even below freezing. The water freezes in the cloth, then goes straight off as vapor "
     "in sun and wind (freeze-drying); it takes most of a day. Hang them early on a dry, breezy day, shake stiff ones "
     "loose, and finish anything still damp indoors for an hour. Skip it in rain, snow or fog."),
    (r"\b(?:dry|drying)\b[^?]*\b(?:clothes|laundry)\b[^?]*\bwithout (?:a |the )?dryer\b|\bno dryer\b",
     "Drying clothes without a dryer: spin them as hard as the washer goes (an extra spin cycle helps a lot), then "
     "hang them on a rack or a line with space between, in a warm room with moving air: a fan, an open door, or near "
     "(not on) a heater. Hang shirts on hangers, lay sweaters flat. Indoors in winter it also adds welcome humidity; "
     "if windows run with water, open one a crack."),
    (r"\b(?:wood ?stove|stove|fireplace|heater|furnace)\b[^?]*\bdry\w*\b[^?]*\b(?:clothes|laundry|socks|gloves|boots)\b|"
     r"\bdry\w*\b[^?]*\b(?:clothes|laundry|socks|gloves|boots)\b[^?]*\b(?:wood ?stove|stove|fireplace|heater)\b",
     "Drying clothes by the wood stove: on a rack at least 3 feet away, never on the stove, the pipe or a hot surface, "
     "and never left hanging overnight or while you're out: cloth that falls on it catches fire. Socks and gloves on a "
     "rack well back from it, boots on a boot dryer or stuffed with newspaper. Keep the 3 ft clear zone around any "
     "heater."),
    (r"\b(?:clothes|laundry|load)\b[^?]*\b(?:still|soaking|dripping|too) wet\b[^?]*\bwash\w*\b|"
     r"\bwash\w*\b[^?]*\b(?:still|soaking|dripping) wet\b",  # "won't spin" stays sweep 44's
     "Clothes still soaking after the wash: the washer didn't spin out. Usually the load is unbalanced (one heavy towel "
     "or blanket to one side: spread it and spin again) or too small to balance, or the drain is clogged (clean the "
     "pump filter, low on the front of most front-loaders) or the drain hose kinked. If it won't spin or drain at all "
     "with any load, it's the lid switch, belt or pump: unplug it before you look."),
    (r"\b(?:cheaper|save|less)\b[^?]*\b(?:run|use)\w*\b[^?]*\b(?:dryer|washer|dishwasher|laundry)\b[^?]*\b(?:at night|night|off[- ]?peak|evening|morning)\b",
     "Running the dryer at night is cheaper only if your power company charges time-of-use rates (cheaper off-peak, "
     "often late evening and night): check your bill or account for \"time of use\" or \"peak hours\". On a flat "
     "rate it costs the same any time. Either way: clean the lint screen each load, dry full loads back to back while "
     "it's warm, and don't run it while you're asleep or out, since lint fires start in dryers."),
    # sweep 421: a winter's heating bill (each went to the model)
    (r"^(?![^?]*\b(?:car|truck|van|vehicle|greenhouse|coop|camper|rv|tint\w*)\b)(?:[^?]*\b(?:plastic|film|shrink wrap|insulation kit)\b[^?]*"
     r"\bwindows?\b|[^?]*\bwindows?\b[^?]*\b(?:plastic|insulation film|shrink (?:wrap|film))\b)",
     "Plastic on the windows: worth it on old single-pane or drafty windows. A shrink-film kit costs a few dollars a "
     "window and can cut the heat lost there by a quarter or more. Clean the frame, put the double-sided tape on the "
     "inside trim, stretch the film over it, then shrink it tight with a hair dryer. On newer double-pane windows that "
     "don't leak, it saves little; thermal curtains closed at night do about as much. Peel it off in spring."),
    (r"^(?![^?]*\b(?:blow\w*|nois\w*|ic(?:e|ed|ing)|frozen|leak\w*|smell\w*|won'?t|not heating|broke\w*|trip\w*)\b)(?:[^?]*\bheat pumps?\b"
     r"[^?]*\b(?:cold|winter|below (?:zero|freezing))\b|[^?]*\b(?:cold|winter)\b[^?]*\bheat pumps?\b)",  # never one in trouble
     "A heat pump in the cold: a cold-climate heat pump (look for the NEEP listing or \"hyper-heat\") keeps heating "
     "well to about 5 F and keeps working to around -13 F or lower, still two to three times cheaper per unit of heat "
     "than resistance heat. Older ones fade below about 25 to 30 F and lean on backup strips. In a hard-cold place keep "
     "a backup (a furnace, wood stove or the strips), keep the outdoor unit clear of snow and ice, and expect it to "
     "run long and steady, which is normal."),
    # sweep 412: the well and water lines in winter (each went to the model)
    (r"\b(?:well pump|pressure (?:tank|switch)|well (?:line|pipe)s?|pump house|well house)\b[^?]*\bfro(?:ze|zen)\b|\bfro(?:ze|zen)\b[^?]*\bwell pump\b",
     "A frozen well: turn the pump's breaker off first, so it doesn't run dry and burn out. Find the freeze: usually "
     "the pressure switch's small tube, the pressure tank or the pipe in the well house or where it comes into the "
     "house. Warm it slowly with a hair dryer or a space heater kept well back, never a torch or open flame. Once "
     "it's thawed, breaker on, check for leaks and split pipe, then insulate and add heat for next time (\"how do I "
     "keep my well from freezing\")."),
    (r"\bfrost[- ]?(?:free|proof) (?:hydrant|spigot|faucet|bib)\b[^?]*\b(?:won'?t|doesn'?t|not|isn'?t) drain\w*\b|\b(?:hydrant)\b[^?]*\b(?:fro(?:ze|zen)|won'?t drain)\b",
     "A frost-free hydrant that won't drain: it empties through a weep hole at the bottom, below the frost line, when "
     "the handle's shut all the way down. Take the hose off every time (a hose left on keeps it full and it freezes). "
     "If water still stands in it, the weep hole's clogged with clay or the gravel around it's silted up: pump it "
     "out with a hand pump or a small tube, and in spring dig to the base and pack a few buckets of gravel there. A "
     "leaking plunger seal also keeps it wet: a rebuild kit fixes that."),
    (r"\bheat (?:tape|cable|trace)\b[^?]*\b(?:pvc|plastic|pex|cpvc|poly)\b|\b(?:pvc|plastic|pex|poly) (?:pipes? )?\b[^?]*\bheat (?:tape|cable)\b",
     "Heat tape on plastic pipe: yes, if it's the self-regulating kind and its label says it's for plastic pipe. "
     "Plastic doesn't spread heat like metal, so wrap aluminum foil tape over the pipe first, then the cable, run "
     "straight or spiraled as its instructions say. Never overlap or cross the cable on itself, plug it into a GFCI "
     "outlet, put insulation over it, and check it each fall: a cracked or worn one starts fires."),  # a winter sweep (2026-12-13): drafts under doors, ice on the steps, salt and concrete
    # a frozen outside spigot, a frozen drain, and a toilet that won't fill (sweep 359: each went to the model)
    (r"\b(?:outside |outdoor |hose )?(?:spigot|hose ?bib|sillcock|outdoor faucet|outside faucet|garden hose faucet)s?\b[^?]*\bfro"
     r"(?:zen|ze)\b|\bfrozen (?:outside |outdoor )?(?:spigot|hose ?bib|sillcock)\b",
     "A frozen outside spigot: unhook the hose first (a hose left on traps water and splits the pipe inside the wall). "
     "Open the spigot, then warm it and the pipe just inside with a hair dryer or a heat lamp held clear, never an open "
     "flame. When water runs, look inside the wall or basement for a leak: a split often shows only once it thaws. "
     "For the rest of the winter: shut its indoor valve, open the spigot to drain it, and put a foam cover on it, or "
     "fit a frost-free one."),
    (r"\b(?:drain|sink drain|tub drain|shower drain|drain line|septic line)s?\b[^?]*\bfro(?:zen|ze)\b|\bfrozen drain\b",
     "A frozen drain: stop using that sink or tub so nothing backs up. Pour a pot of hot (not boiling) water down it "
     "with a handful of salt, and warm the trap under the sink and any pipe on an outside wall with a hair dryer or a "
     "space heater set well back. Never an open flame, and never chemical drain cleaner on ice: it can't work and "
     "sits in the pipe. A drain line frozen outside or in a crawlspace needs heat tape once it's clear; if water's "
     "coming back up out of other drains, call a plumber."),
    (r"\btoilet\b[^?]*\b(?:won'?t|isn'?t|doesn'?t|not) (?:fill|filling|refill\w*)\b|\btoilet (?:tank )?(?:is )?(?:not|never) "
     r"fill\w*\b",
     "A toilet that won't fill: first make sure the shutoff valve on the wall behind it is all the way open "
     "(counterclockwise), and that the rest of the house has water; in a freeze, the supply line may be frozen, so warm "
     "it with a hair dryer. Then lift the tank lid: a float stuck low or a fill valve clogged with grit is the usual "
     "cause. Shut the water off, unscrew the fill valve's cap, and flush it out by turning the water on briefly into a "
     "cup; a worn fill valve is about a $10 part that screws right in."),
    # the Christmas tree (sweep 353: the model's): keeping a cut one fresh, and the fire risk of a dry one
    (r"\b(?:take|taking|get) (?:the |my |our )?(?:christmas )?tree down\b|\bwhen\b[^?]*\b(?:christmas )?tree\b[^?]*\b(?:come |"
     r"comes |go |goes )?down\b",  # sweep 367: after Christmas
     "Taking the tree down: there's no set day; many wait until after New Year's or Epiphany (January 6). A cut tree is "
     "safe while it still drinks and its needles bend instead of snapping; once it's dry and dropping needles, take it "
     "down soon, since a dry tree catches fire fast. Unplug the lights first, and lay an old sheet under it to catch "
     "needles."),
    # sweep 379: a live (balled or potted) tree kept to plant (the model's)
    (r"\b(?:live|living|potted|balled|root.?ball\w*)\b[^?]*\b(?:christmas )?tree\b[^?]*\b(?:plant\w*|store|keep|after)\b|\bplant\w*\b[^?]*"
     r"\b(?:live|living|potted|balled) (?:christmas )?tree\b",
     "A live Christmas tree to plant: keep it indoors only 7 to 10 days, in the coolest room, the root ball kept moist "
     "(not soggy). Then move it to an unheated garage or porch for a week to harden off, root ball mulched or wrapped "
     "so it doesn't freeze solid. Dig the hole in fall, before the ground freezes, and keep the soil in the garage; "
     "plant it on a mild day, burlap loosened and twine cut, water it in and mulch deep. Spruce and fir do best."),
    (r"\bchristmas tree\b[^?]*\b(?:compost\w*|woods|chickens?|goats?|hens|pond|brush pile|mulch|chip\w*|dispose|get rid|throw "
     r"(?:it )?out|burn\w*|recycl\w*)\b|\b(?:compost|woods|chickens?|goats?|pond|burn|recycl\w*|dispose of|get rid of|throw out)\b[^?]*"
     r"\b(?:old |the |our |my )?christmas tree\b|\bdo with\b[^?]*\bchristmas tree\b",  # sweep 379: "where do I recycle the christmas tree";
    # sweep 405: "what do I do with the christmas tree after christmas"
     "An old Christmas tree on a homestead, with every bit of tinsel, hook and light off: lay it in the woods or a brush "
     "pile for bird and rabbit cover, sink it in a pond for fish (tied to a cinder block), cut the branches as mulch "
     "around acid-loving plants, or chip it. Goats and chickens may pick at an untreated pine or fir, a little at a time, "
     "but not one sprayed with flocking, colorant or fire retardant, and never a yew. Don't burn it in the wood stove: "
     "its sap pops and coats the flue with creosote; burn it outdoors only where it's allowed."),
    (r"\bdo with\b[^?]*\b(?:wrapping paper|gift wrap)\b|\b(?:burn|burning)\b[^?]*\b(?:wrapping paper|gift wrap|wrapping)\b|\b(?:wrapping paper|gift wrap)\b[^?]*\b(?:stove|"
     r"fireplace|burn\w*|compost\w*|recycl\w*)\b|\b(?:compost|recycle)\b[^?]*\b(?:wrapping paper|gift wrap)\b",  # compost: sweep 405
     "Don't burn wrapping paper in the wood stove or fireplace: it flares up hot and fast, can start a chimney fire, and "
     "foil, glossy or glittered paper gives off chemicals. Plain paper and cardboard can go in the recycling or compost "
     "(no foil, glitter, tape or ribbon), and a sheet or two of plain newspaper is fine to start a fire."),
    # sweep 405: a poinsettia after Christmas (the model's)
    (r"\bpoinsettias?\b[^?]*\b(?:live|last|keep\w*|alive|care|rebloom\w*|bloom\w* again|turn red|dying|dropping|drop\w*)\b",
     "A poinsettia after Christmas: kept in bright light away from drafts and heaters, watered only when the top inch "
     "is dry (never left standing in water), it stays colorful into February or March and can live for years as a "
     "houseplant. To make it turn red again next December: cut it back to about 6 in in spring, put it outside for "
     "the summer, and from about October 1 give it 14 hours of total darkness every night (a closet or a box) for 8 "
     "to 10 weeks. Dropping leaves means too cold, too dry or too wet."),
    # sweep 502: after the holidays (the model's): taking the tree down, the needles, the ornaments
    (r"\b(?:take|taking|get|getting) (?:down|out|apart) (?:the |my |our )?(?:christmas |xmas |holiday )?tree\b|"
     r"\b(?:take|taking) (?:the |my |our )?(?:christmas |xmas |holiday )?tree (?:down|out|apart)\b",
     "Taking the tree down: ornaments and lights off first, top to bottom, straight into their boxes. A real tree: "
     "siphon or sponge the water out of the stand, then slide a tree bag or an old sheet under it before lifting it "
     "out, so the needles go with it. An artificial one: fluff the dust off outside, take it apart by section, and "
     "keep the sections in the same order in the box (marked tape helps next year)."),
    (r"\b(?:clean\w*|pick\w*|get\w*|vacuum\w*|sweep\w*)\b[^?]*\b(?:pine|tree|christmas tree|fir|spruce) needles\b",
     "Pine needles off the floor: sweep or use the vacuum's hose without the brush roll (needles jam and dull it), "
     "and empty it often. In carpet, a lint roller or a rubber broom or rubber glove pulls them up; sap on the floor "
     "comes off with a little rubbing alcohol or vegetable oil on a rag. Bag the tree before you carry it out and "
     "there are far fewer."),
    (r"\b(?:store|storing|put away|pack|packing|wrap\w*|box\w*)\b[^?]*\b(?:christmas |xmas |holiday |glass )?ornaments?\b",
     "Storing ornaments: wrap glass and heirloom ones each in tissue paper (never newspaper; the ink rubs off), and "
     "set them in egg cartons, plastic cups glued into a box, or a divided ornament box, heaviest at the bottom. Keep "
     "them somewhere that stays cool and dry, like a closet, not a hot attic or a damp basement, which melts glue and "
     "fades paint. Label the box."),
    (r"\b(?:store|storing|put away|pack|packing|wrap|tangle\w*)\b[^?]*\b(?:christmas |holiday )?lights\b",
     "Storing Christmas lights: check each string and throw out any with cut or cracked wire. Wind each one loosely around "
     "a piece of cardboard, a hanger or a reel, plug end first, and label it (indoor, outdoor, length). Keep them in a "
     "box or tote somewhere dry and out of the heat, not a hot attic, so the wire doesn't go brittle."),
    (r"\b(?:candle )?wax\b[^?]*\b(?:off|out of|from|on)\b[^?]*\b(?:table|wood|wooden|counter|floor|dresser|mantel)\b",
     "Candle wax: let it harden, or harden it with an ice cube in a bag, then lift it off with a plastic card, never a "
     "knife. Rub what's left off wood with a little furniture polish on a soft cloth, or warm it with a hair dryer on "
     "low and wipe it as it softens; then polish the spot."),
    (r"\bchristmas tree\b[^?]*\b(?:dry|drying|dried|fresh|needles?|water|alive|last)\b|\b(?:keep|make)\b[^?]*\bchristmas "
     r"tree\b|\b(?:tree|christmas tree)\b[^?]*\b(?:dropping|losing|shedding) (?:its |all its )?needles\b|\bwater\b[^?]*"
     r"\bchristmas tree\b",
     "A cut Christmas tree: saw an inch off the trunk's base before it goes in the stand (a fresh cut drinks; one "
     "sealed with sap doesn't), and keep the stand full of plain water every day, a quart per inch of trunk width: "
     "never let it go dry, or the cut seals again. Keep it away from the fireplace, heaters and vents. A tree that "
     "drops handfuls of needles when you touch it is dry and a fire risk: turn its lights off, and take it out soon. "
     "Lights off when you're asleep or away."),
    # how cold freezes pipes, and salt or sand (a hundred-and-seventy-sixth mixed sweep, 2026-12-18: each went to the
    # model)
    (r"\bhow cold\b[^?]*\bpipes?\b[^?]*\bfreez\w*\b|\bwhat temperature\b[^?]*\bpipes?\b[^?]*\bfreez\w*\b|\bpipes?\b"
     r"[^?]*\bfreez\w* at what temperature\b",
     "Pipes freeze when the air around them stays at or below about 20 F for several hours (the usual rule from the "
     "Red Cross and insurers), and sooner where wind reaches them: in an outside wall, a crawl space, an attic or an "
     "unheated garage. Water itself freezes at 32 F, so an exposed pipe can go at a few hours just under it. On those "
     "nights let the faucets on outside walls drip, open the cabinet doors under the sinks, keep the heat at 55 F or "
     "more even when away, and wrap or heat-tape the pipes that froze before."),
    (r"\b(?:salt|ice melt\w*)\b[^?]*\bor\b[^?]*\b(?:sand|kitty litter|ash(?:es)?)\b|\b(?:sand|kitty litter|ash(?:es)?)\b"
     r"[^?]*\bor\b[^?]*\b(?:salt|ice melt\w*)\b|\b(?:wood )?ash(?:es)?\b[^?]*\b(?:on|for) (?:the |my )?ice\b|"  # wood ash on ice: sweep 424
     r"\b(?:use|put|spread|throw)\b[^?]*\bsand\b[^?]*\b(?:on|for) (?:the )?(?:ice|icy)\b|"  # sand alone: sweep 462
     r"\b(?:salt|ice melt\w*|rock salt)\b[^?]*\b(?:on|hurt|damage|ruin)\w* (?:the |my |new )?concrete\b|"
     r"\b(?:safe|best)\b[^?]*\b(?:melt\w* ice|ice melt\w*|de-?icer)\b[^?]*\b(?:near|around|by) (?:the |my )?(?:plants?|lawn|grass|garden|shrubs?)\b",  # sweep 505
     "Salt or sand: salt (or an ice melt) melts the ice, sand only gives grip on top of it. Rock salt works down to "
     "about 15 F; calcium or magnesium chloride far colder, and they're easier on concrete. Sand or chicken grit is "
     "better when it's too cold for salt to work, on concrete under a year old, near plants and lawns, and where "
     "animals walk (salt burns paws and hooves). It gets tracked inside, so a mat at the door. Many use both: a melt "
     "on the steps to the house, sand on the paths and the drive. Wood ash gives grip too, but it's messy."),
    (r"\bdrafts?\b[^?]*\b(?:under|bottom of|around) (?:the |a |my )?doors?\b|\bdoors?\b[^?]*\b(?:drafty|drafts?|cold air)\b",
     "Drafts under a door: a door sweep screwed to the bottom of the door (adjust it to just brush the threshold), or "
     "raise an adjustable threshold to meet it; new weatherstripping (foam or V-strip, or a kerf-in seal) around the "
     "jamb where you can see daylight; a fabric draft stopper laid against it for a quick fix. Hold a lit incense "
     "stick along the edges to find what's left."),
    (r"^(?![^?]*\b(?:roof|gutters?|dams?|windshield|car|truck)\b)[^?]*?\b(?:ice|icy|slippery)\b[^?]*\b(?:steps?|stairs?|porch|"
     r"walk\w*|driveway|sidewalk|deck|path)\b|\b(?:de-?ice|melt ice)\b[^?]*\b(?:steps?|stairs?|porch|walk\w*|driveway)\b|"
     r"\b(?:steps?|stairs?|porch|walkway|sidewalk|deck|path)\b[^?]*\b(?:covered in ice|iced over|a sheet of ice|slick with ice)\b|"
     r"\b(?:steps?|stairs?|porch|walk\w*|driveway|sidewalk|path)\b[^?]*\bfrom (?:icing|getting icy|icing up)\b",  # sweep 424
     "Keeping ice off the steps: shovel before it's packed down, then spread an ice melt before the storm or right "
     "after: calcium chloride or magnesium chloride work far colder (to about -20 F) than rock salt (about 15 F) and "
     "are easier on concrete and plants. Sand, kitty litter or wood ash give grip without melting. A rubber mat or "
     "stair treads, and a handrail, for the steps everyone uses. Fix the gutter or downspout that drips there."),
    (r"\b(?:rock salt|salt|ice melt\w*|de-?icer)\b[^?]*\b(?:concrete|driveway|sidewalk|pavers?|steps?)\b[^?]*\b(?:safe|damage|hurt|bad|ok|ruin)\w*\b|"
     r"\b(?:safe|damage|hurt|bad|ok|ruin)\w*\b[^?]*\b(?:rock salt|ice melt\w*)\b[^?]*\bconcrete\b|"
     r"\b(?:rock salt|ice melt\w*|de-?icer)\b[^?]*\b(?:safe|ok|bad)\b[^?]*\b(?:concrete|driveway|pavers?)\b",
     "Rock salt and concrete: salt itself doesn't eat sound concrete, but it lets more water soak in and freeze and "
     "thaw, which flakes the surface (spalling), worst on concrete under a year old or poorly finished. Don't salt new "
     "concrete its first winter; use sand for grip. Calcium magnesium acetate (CMA) is the gentlest, calcium chloride "
     "next; a sealer every few years protects a driveway. Salt is hard on plants, pets' paws and metal too."),
)


SEPTIC = (
    # an eighty-second mixed day (2026-12-15): sanitation and drains, each went to the model
    (r"\b(?:septic|lift|effluent|grinder|sewage|ejector|pump tank)(?: pump| tank| system)? alarms?\b|"
     r"\balarm\b[^?]*\b(?:septic|lift pump|effluent pump|grinder pump|pump tank)\b",
     "A septic or lift pump alarm means the water in the pump tank is too high: the pump isn't keeping up or has "
     "stopped. Press the silence button on the alarm box, then cut water use right away (no laundry, dishes or "
     "showers, flush as little as you can); the tank holds roughly a day's use before it backs up. Check the pump's "
     "breaker, and call your septic service. After heavy rain it can be groundwater getting in, and it clears as the "
     "pump catches up. Never open or climb into the tank: its gas can kill in seconds."),
    (r"\b(?:drain|leach|septic) field\b[^?]*\b(?:soggy|wet|spongy|squishy|mushy|puddl\w*|standing water|swampy|greener)\b|"
     r"\b(?:soggy|wet|spongy|greener|puddles?)\b[^?]*\b(?:over|on) (?:the |my |a )?(?:drain|leach|septic) field\b",
     "Soggy ground or greener grass over the drain field: the field isn't taking the water, so it's surfacing. It's "
     "raw sewage, so keep children, pets and animals off it. Cut water use, make sure roof and sump water run away "
     "from it, and have the tank pumped and the field checked: an overfull tank sending solids out, a broken pipe or "
     "a clogged field. Caught early, resting it or fixing a pipe can save it; a field that keeps surfacing needs "
     "replacing."),
    (r"\bseptic(?: tank| system)?\b[^?]*\b(?:needs? (?:to be )?pump(?:ed|ing)|(?:get|getting|got|be) (?:it )?pumped|"
     r"pump(?:ed|ing) out|due for (?:a )?pump\w*|last pumped)\b|\b(?:pump(?:ing)? out|get(?:ting)? pumped)\b[^?]*\bseptic\b|"
     r"\bhow often\b[^?]*\bseptic\b",
     "Pumping the septic tank: every 3 to 5 years for most households (sooner with a small tank, a big family or a "
     "garbage disposal). Call a licensed pumper, find and uncover the lid first to save the digging fee, and have them "
     "pump through the main lid, not just the small inspection port, and check the baffles and the outlet filter "
     "while it's open. Write down the date and what they said. Slow drains, gurgling or a smell mean it's overdue."),
    (r"\b(?:sewer|sewage|septic)\b[^?]*\b(?:smells?|smelling|stinks?|odou?rs?)\b[^?]*\b(?:basement|house|inside|"
     r"laundry room|crawl ?space)\b|\b(?:basement|house|crawl ?space)\b[^?]*\b(?:smells?|stinks?) (?:like |of )"
     r"(?:sewage|sewer|septic)\b",
     "A sewer smell in the basement: most often a dry floor drain trap. Pour a gallon of water into each floor drain "
     "and the laundry standpipe, then a spoon of cooking oil on top to slow the drying. Then look for a missing "
     "cleanout cap on the drain pipes, a toilet rocking on a failed wax ring, or a sump pit without a sealed lid; "
     "in cold weather, a roof vent frozen shut. If it smells of rotten eggs near the furnace, water heater or gas "
     "meter, treat it as a gas leak: leave and call the gas company from outside."),
    (r"^(?!.*\b(?:furnace|dryer|stove|boiler|water heater|fan|hood|chimney)\b).*\b(?:plumbing vent|vent stack|"
     r"sewer vent|roof vent|vent pipe)s?\b[^?]*\b(?:froze|frozen|freez\w*|iced(?: up| over)?|ice|frost\w*)\b",
     "A frozen plumbing vent: in hard cold the steam from the drains frosts the roof vent shut, so drains gurgle, "
     "toilets bubble and sewer smell comes inside. It thaws when it warms up; don't climb an icy roof for it. Running "
     "hot water down the drains helps. For good: an insulated sleeve on the pipe above the roof, or a wider pipe up "
     "through it (3 or 4 in) that frost can't close."),
    (r"\b(?:what(?:'s| is) (?:a |the )?(?:leach|drain|septic) field|how (?:does|do) (?:a |the )?(?:leach|drain) field work)\b",
     "A leach field (drain field) is the second half of a septic system: perforated pipes in gravel trenches under the "
     "lawn that spread the liquid from the tank so the soil can filter and clean it. Keep it working: no driving or "
     "parking on it, no building, pool or patio over it, roof and sump water directed away from it, grass only on "
     "top, and the tank pumped on time so solids never reach it. A failed field is the expensive part to replace."),
    (r"\b(?:trees?|shrubs?|bushes|garden|vegetables?|plant\w*)\b[^?]*\b(?:over|on|near) (?:a |my |the )?(?:septic|leach|drain) (?:field|system|tank)\b",
     "Over a septic field, grass only: tree and shrub roots go looking for the water and clog or break the pipes. Keep "
     "trees at least as far from the field as they'll grow tall (willows, maples and poplars 50 ft or more), shrubs "
     "about 10 ft. Shallow-rooted flowers are fine, but not a vegetable garden: the soil can carry pathogens, and "
     "digging and watering harm the field."),
    (r"\bseptic\b[^?]*\b(?:additives?|treatments?|enzymes?|bacteria|yeast|rid-?x)\b|\b(?:additives?|enzymes?|rid-?x|yeast)\b[^?]*\bseptic\b",
     "Septic additives: the EPA and most extension services say a healthy system doesn't need them; the bacteria "
     "come from what you flush. Some do harm: chemical ones can push solids into the leach field. None replaces "
     "pumping the tank every 3 to 5 years. Save your money for the pumping and an inspection."),
    (r"\b(?:bleach|cleaners?|antibacterial|drain cleaner)\b[^?]*\bseptic\b",
     "Bleach and household cleaners on a septic system: normal amounts are fine (a load of laundry with bleach, "
     "cleaning a bathroom); the tank is big enough to dilute them. What harms it is a lot at once: gallons of bleach, "
     "daily antibacterial toilet tablets, chemical drain cleaners, or long-term antibiotics in the house. Spread "
     "laundry over the week, and never pour paint, solvents or chemicals down a drain."),
    (r"\b(?:yard|lawn|outside|ground)\b[^?]*\b(?:smells?|smelling|stinks?) (?:like |of )?(?:sewage|sewer|septic)\b|\bsewage smell\b[^?]*\b(?:yard|outside|lawn)\b",
     "A sewage smell in the yard: usually the septic system: a lid not sealed, a full tank, or a failing leach field "
     "(look for wet, spongy or greener ground over it), sometimes the roof's plumbing vent on a still day. Keep "
     "children and animals off any wet patch: it's raw sewage. Check the tank lid, then call a septic pumper to "
     "pump and inspect it. Never go into a septic tank: the gas in it can kill in seconds."),
    (r"\bwhat (?:can|should) (?:i|we|you) (?:put|flush|pour) (?:down|in|into) (?:a |my |the )?septic(?: tank| system)?\b",
     "On a septic system, only three things go down: water, human waste and toilet paper (septic-safe or not, most "
     "breaks down). Never wipes (even \"flushable\"), paper towels, diapers, feminine products, floss, cat litter, "
     "grease or cooking oil, coffee grounds, paint, solvents, medicines or chemicals. Go easy on the garbage "
     "disposal, spread laundry loads over the week, and fix running toilets: too much water flushes solids into the field."),
)
# heating, cooling and keeping the house's air (a heating and cooling sweep, 2026-12-11: each went to the model),
# checked after `_NOT_HOUSE` (a car's AC is the truck's) and before RULES
HEATING = (
    # a thirtieth mixed sweep (2026-12-14): heating, cooling and the electrics' everyday troubles
    (r"\bthermostat\b[^?]*\b(?:is |went |gone |screen is |display is )?(?:blank|dead|black)\b|"
     r"\bthermostat\b[^?]*\b(?:won't|will not|doesn't|does not) (?:turn on|light up|come on)\b",
     "A blank thermostat: first its batteries (many keep their own AA or AAA even when wired). Then the furnace's "
     "power: the switch on or near it (it looks like a light switch), its breaker, and the door on the blower "
     "compartment pushed fully shut, since a safety switch there cuts power. A wired one with no batteries can go "
     "blank when the furnace's low-voltage fuse blows (a small fuse on its control board) or the AC's drain pan "
     "float switch trips on a backed-up drain. Still blank: the thermostat or its wiring, an HVAC call."),
    # sweep 487: ice on a heat pump (the model's)
    (r"\b(?:ice|frost|frozen|icing|iced)\b[^?]*\bheat ?pump\b|\bheat ?pump\b[^?]*\b(?:ice|iced|icing|icy|frost\w*|frozen|froze)\b",
     "Ice on a heat pump: a light coat of frost in cold, damp weather is normal; it should melt off in a defrost cycle "
     "(the fan stops and the unit steams) every 30 to 90 minutes. A thick block of ice that stays, or ice on the top: "
     "clear snow and leaves from around it, check gutters aren't dripping on it, and pour warm (not boiling) water "
     "over it to thaw, power off, never chipping at the fins. Ice that comes back means a failed defrost control, a "
     "fan or low refrigerant: an HVAC call; run the emergency heat until then."),
    (r"\bheat pump\b[^?]*\b(?:blow\w*|blasting|putting out|giv\w* off) (?:cold|cool) air\b|"
     r"\b(?:cold|cool) air\b[^?]*\bheat pump\b",
     "A heat pump blowing cool air: on a cold day its air is warm, not hot (about 90 F), so it can feel cool on your "
     "hand; check the thermostat says HEAT and that the house is warming. Every hour or so it defrosts for a few "
     "minutes, blowing cooler air while the outside unit steams: normal. Cold air that keeps up: a dirty filter, the "
     "outside unit blocked by snow, ice or leaves (clear it gently, never chip ice off with anything sharp), or its "
     "breaker off with only the backup heat or nothing running. Iced solid for hours or never warm: an HVAC call."),
    (r"\b(?:ac|a/c|air condition\w*)\b[^?]*\bleak\w*\b[^?]*\b(?:inside|in the house|indoors|ceiling|floor|closet)\b|"
     r"\bwater\b[^?]*\b(?:around|under|by|near) (?:the|my|our) (?:ac|a/c|air handler|furnace)\b",
     "An AC leaking water inside: it's usually the condensate drain clogged with algae, so the pan overflows. Turn "
     "the AC off, mop up, then find the drain line (a PVC pipe from the indoor unit) and clear it: a wet-dry vacuum on "
     "its outside end for a minute, then a cup of vinegar poured in at the access tee. Also check a dirty filter or a "
     "frozen coil (melting ice drips too) and that the drain pan isn't cracked. A pump on the line that hums but won't "
     "drain needs cleaning or replacing."),
    (r"\bbaseboard (?:heater|heat)s?\b[^?]*\b(?:click\w*|tick\w*|ping\w*|crack\w*|nois\w*|loud)\b",
     "A baseboard heater clicking: a tick as it warms and cools is the metal expanding, and normal. A loud click "
     "now and then is its thermostat or a limit switch turning it on and off. Make sure the fins aren't bent or "
     "touching the cover, and that it's level and secure on the wall. Dust and anything within a foot of it (curtains, "
     "furniture) out of the way, power off at the breaker before cleaning. Buzzing, a hot smell or sparks: leave the "
     "breaker off and call an electrician."),
    (r"\b(?:ceiling fans?|(?:the|my|our) fan(?! belt| blade on))\b[^?]*\b(?:wobbl\w*|shak\w*|sway\w*|rock\w*)\b|"
     r"\bwobbly (?:ceiling )?fan\b",
     "A wobbling ceiling fan: turn it off and tighten every screw, the blades to their brackets, the brackets to the "
     "motor, and the canopy up top. Measure from each blade's tip to the ceiling: one off is a bent bracket, bend it "
     "back gently. Then a balancing kit (a clip slid along one blade at a time until it steadies, then a weight stuck "
     "on there). Wipe the dust off too, it adds weight. A wobble from a loose box or mount: breaker off, it needs a "
     "fan-rated box screwed to a joist or brace."),
    (r"\b(?:vents?|registers?)\b[^?]*\b(?:not|isn't|aren't|barely|hardly|weak)\b[^?]*\b(?:blow\w*|air|flow)\b|"
     r"\b(?:weak|low|poor) air ?flow\b",
     "Weak air from the vents, easiest first: a dirty filter (the usual cause), vents closed or blocked by furniture "
     "and rugs, and the return grilles clear. On cooling, a frozen coil chokes the air: fan only for a few hours to "
     "thaw. Then the ducts: a disconnected or crushed run in the attic or crawl space, and on one room only, its "
     "damper turned shut. A blower that hums and barely turns, or air weak everywhere with a clean filter: an HVAC call."),
    (r"\b(?:upstairs|second floor|top floor|bedrooms?)\b[^?]*\b(?:too|so|really|way|very|unbearably) (?:hot|warm)\b",
     "An upstairs that's too hot: heat rises, so a little warmer is normal. Close some downstairs vents part way to "
     "push more air up, run the fan on (not auto) to mix the house, and keep the upstairs returns clear. Blinds closed "
     "on sunny windows, and check the attic: 10 to 14 inches of insulation, vents not blocked. Still 5 F or more "
     "warmer: a ductless mini-split upstairs, or an HVAC tech to check the ducts and whether it needs zoning."),
    (r"\bboiler\b[^?]*\b(?:bang\w*|knock\w*|kettl\w*|rumbl\w*|nois\w*|loud)\b",
     "A banging boiler: in a hot-water system, often air (bleed the radiators), low pressure (12 to 15 psi cold on "
     "its gauge, top it up at the fill valve), or scale on the heat exchanger making it kettle, which wants a flush "
     "and descale. In steam heat, water hammer: pipes sagging so water pools (re-pitch them back to the boiler) or "
     "a radiator tilted wrong. Pressure over 30 psi, water from the relief valve, or a hot smell: turn it off and "
     "call a heating tech."),
    (r"\b(?:house|home|air|room)\b[^?]*\b(?:is|feels|gets|getting|so|too|really|very) dry\b[^?]*\b(?:winter|heat\w*|cold)\b|"
     r"\b(?:winter|heat\w*)\b[^?]*\b(?:house|home|air)\b[^?]*\b(?:is|feels|gets|getting|so|too|really|very) dry\b",
     "A dry house in winter: aim for 30 to 40% indoors on a hygrometer (lower when it's very cold out, or windows "
     "fog and drip). A humidifier, cleaned weekly and filled with distilled water in hard water areas; a pot of "
     "water on the woodstove; drying laundry inside; houseplants. Seal drafts too: cold outside air leaking in is "
     "what dries a house. Windows streaming with water or mold in the corners: too much, turn it down."),
    (r"\b(?:ac|a/c|air condition\w*|heat pump|outside unit|condenser)\b[^?]*\b(?:loud|nois\w*|bang\w*|rattl\w*|"
     r"buzz\w*|hum\w*|squeal\w*|grind\w*|scream\w*)\b",
     "A noisy AC: rattling is usually a loose panel, a twig in the outside unit's fan, or a loose screw (power off at "
     "the outdoor disconnect before you look). A hum without the fan turning is often a failed capacitor. Squealing "
     "or grinding is the fan motor's bearings, and buzzing that won't stop can be a contactor or electrical fault. "
     "Banging or clanking, or a scream: turn it off now, it can be a loose part inside the compressor or a pressure "
     "problem, an HVAC call."),
    (r"\bspace heaters?\b[^?]*\b(?:keeps? |is )?(?:shut\w* off|turn\w* off|cut\w* out|stop\w*)\b",
     "A space heater shutting itself off: that's its safety switches. A tip-over switch (stand it on a hard, level "
     "floor, not a rug), or overheating: dust in its grilles (unplug, let it cool, vacuum them) or something within "
     "3 ft of it blocking the air. Plug it straight into a wall outlet, never an extension cord or power strip, and "
     "nothing else on that circuit. If the plug or outlet is hot, unplug it and stop using that outlet. Still "
     "shutting off: replace it, since that's the switch that stops a fire."),
    (r"\b(?:attic|whole house|gable|roof) fans?\b[^?]*\b(?:isn't|is not|won't|doesn't|does not|not|stopped|quit)\b",
     "An attic fan that's stopped: most run on a thermostat set to about 100 to 110 F, so on a mild day it won't "
     "come on. Turn its thermostat (in the attic, by the fan) down to test it. If it still won't run, check its "
     "breaker or switch, and spin the blade by hand with the power off: stiff or grinding means a seized motor. A "
     "solar one needs its panel clean and facing the sun. A motor that hums but won't turn: replace the motor or the "
     "fan."),
    (r"\bdehumidifiers?\b[^?]*\b(?:isn't|is not|not|won't|doesn't|does not|stopped)\b[^?]*\b(?:collect\w*|fill\w*|"
     r"pick\w* up|pull\w*|work\w*)\b",
     "A dehumidifier not collecting water: first the room, since below about 40 to 45% humidity there's little to "
     "pull. Set it lower than the room's humidity, and keep the room above 65 F, since a cold room ices its coil "
     "(frost on the coils means warm the room or use one rated for basements). Clean the filter and keep it away "
     "from walls. If the fan runs but the coils stay room temperature, the compressor isn't starting: a repair or a "
     "new one."),
    (r"\b(?:light ?)?bulbs?\b[^?]*\b(?:keeps? |always |constantly )?burn(?:ing|s|ed|t)? out\b",
     "A bulb that keeps burning out: in a ceiling light, heat trapped in an enclosed globe kills bulbs (use LEDs "
     "rated for enclosed fixtures, and nothing over the fixture's wattage). Vibration from a ceiling fan or a door "
     "slamming does too, and a loose bulb flickers and fails. With the breaker off, see the brass tab in the socket "
     "touches the bulb's base (pry it up a hair). On every light in the house, or bulbs bright then dim: an electrician "
     "should check the voltage."),
    (r"\bdoorbell\b[^?]*\b(?:isn't|is not|won't|doesn't|does not|not|stopped|quit|dead|broke\w*)\b",
     "A doorbell that doesn't work: a wireless one needs a battery in its button and its chime plugged in or fresh "
     "batteries. A wired one: take the button off (two screws) and touch its two wires together with a screwdriver; "
     "if it chimes, the button's bad. No chime: check the chime's wires are tight, then the transformer (on a junction "
     "box near the panel or furnace) with a meter for 10 to 24 V. No voltage: its breaker, then a new transformer. A "
     "video doorbell often needs a 16 V or stronger one."),
    (r"\bmerv\b|\b(?:what|which)\b[^?]*\b(?:furnace|air|hvac) filters?\b[^?]*\b(?:use|buy|best|get)\b",
     "Furnace filters: MERV 8 to 11 suits most homes, catching dust, pollen and pet dander without choking the air "
     "flow; MERV 13 helps with allergies or smoke if your system can push air through it (check the furnace's "
     "manual, or ask the HVAC tech). Higher isn't always better: too fine a filter strains the blower. Change a 1 in "
     "filter every 1 to 3 months, a 4 to 5 in one every 6 to 12, with the arrow pointing toward the furnace."),
    (r"\bfurnace\b[^?]*\b(?:blow\w*|blasting) (?:cold|cool) air\b|\b(?:cold|cool) air\b[^?]*\bfurnace\b",
     "A furnace blowing cold air: check the thermostat is on HEAT and the fan on AUTO, not ON (ON blows air between "
     "cycles). Then a dirty filter (it overheats and shuts the burners off), the furnace's own switch and breaker, "
     "the gas valve open, and a pilot or igniter that won't light (the error light on the board blinks a code; the "
     "chart is inside the panel door). A clogged condensate line stops many high-efficiency furnaces. If you smell "
     "gas, leave the house and call the gas company from outside."),
    (r"\b(?:what|which)\b[^?]*\b(?:temp\w*|degrees?)\b[^?]*\bthermostat\b|\bthermostat\b[^?]*\b(?:what|which)\b[^?]*\b(?:temp\w*|"
     r"degrees?|set)\b|\bthermostat\b[^?]*\b(?:winter|summer|night|sleep|away)\b",
     "Thermostat settings that save money: in winter about 68 F while you're home and awake, 7 to 10 degrees lower "
     "at night and while away (about 10% off the heating bill); in summer about 78 F at home, higher when away. Never "
     "below about 55 F in a cold snap (pipes freeze), and keep an older or sick person, or a baby, warmer. A heat "
     "pump wants smaller setbacks, or its backup strips kick on."),
    (r"\b(?:ac|a/c|air conditioner|air conditioning|central air)\b[^?]*\b(?:not|isn'?t|won'?t|doesn'?t) (?:cool\w*|blowing "
     r"cold)\b|\b(?:ac|air conditioner)\b[^?]*\bwarm air\b",
     "An AC not cooling: check the thermostat is on COOL and set below the room, the breakers (indoor and the outdoor "
     "disconnect), and a clogged filter. Outside, the condenser must be running and clear: clean leaves and grass "
     "off its fins and keep 2 ft open around it. Ice on the lines or coil means low airflow or low refrigerant: turn "
     "it off to thaw. A humming outdoor unit with a still fan is often a failed capacitor. Refrigerant leaks and "
     "electrical parts are for a licensed HVAC tech."),
    (r"\b(?:ac|a/c|air conditioner|central air|evaporator|coil|(?<!water )lines?)\b[^?]*\b(?:freez\w*|frozen|ic(?:e|ing) up|iced)\b",  # water lines: sweep 555
     "An AC freezing up: turn the cooling off and run only the fan for a few hours to thaw it (put towels down). The "
     "usual causes are low airflow (a dirty filter, closed or blocked vents, a dirty coil or a weak blower) or low "
     "refrigerant from a leak, and running it when it's below about 60 F outside. Change the filter and open the "
     "vents; if it freezes again, call an HVAC tech for the refrigerant."),
    (r"\bclean\w*\b[^?]*\b(?:ac|a/c|air conditioner|central air)\b[^?]*\b(?:condenser|outside unit|outdoor unit|coils?)\b|"
     r"\bclean\w*\b[^?]*\b(?:condenser|condensing unit)\b",
     "Cleaning an AC condenser: turn off the power at the outdoor disconnect and the breaker. Clear leaves and "
     "debris, brush the fins gently with a soft brush, straighten bent fins with a fin comb, then spray a coil "
     "cleaner and rinse with a garden hose from the inside out (never a pressure washer). Keep 2 ft clear around it, "
     "and do it each spring."),
    (r"\bclean\w*\b[^?]*\bwindow (?:ac|a/c|air conditioner|unit)\b",
     "Cleaning a window air conditioner: unplug it. Wash the front filter in warm soapy water monthly in summer and "
     "let it dry. Each season, take off the front grille, vacuum the coil fins with a soft brush, spray them with a "
     "no-rinse coil cleaner, and clear the drain hole or channel at the back. Mold smell means a deeper clean or a "
     "new unit; never run it with the filter out."),
    (r"\b(?:what size|how big|how many btus?|btus?)\b[^?]*\b(?:ac|a/c|air conditioner|window unit|mini[- ]?split)\b|"
     r"\b(?:ac|air conditioner)\b[^?]*\b(?:size|btus?)\b",
     "Sizing a room air conditioner, about 20 BTU a square foot: 150 to 250 sq ft about 6,000 BTU, 250 to 350 about "
     "8,000, 350 to 450 about 10,000, 450 to 550 about 12,000. Add 10% for a sunny room, 600 BTU a person past two, "
     "and 4,000 for a kitchen; take 10% off for a shady one. Too big cools fast but leaves it clammy. A whole house "
     "wants a load calculation (Manual J) from an HVAC contractor."),
    (r"\bwhat(?:'s| is| are)\b[^?]*\bheat pumps?\b|\bheat pumps?\b[^?]*\b(?:how|work)\b",
     "A heat pump is an air conditioner that also runs in reverse: in winter it pulls heat from the outside air (or "
     "the ground) into the house, using about a third of the electricity of resistance heat. Modern cold-climate "
     "models keep heating to about -5 to -15 F, with backup heat strips or a furnace for the coldest days. Ducted or "
     "ductless (mini-split). Federal and utility rebates often cover part of one."),
    (r"\bseer2?\b|\bhspf2?\b",
     "SEER (now SEER2) is an air conditioner's or heat pump's cooling efficiency over a season: higher uses less "
     "power. New ones are at least 13.4 to 14.3 SEER2 by region; 16 to 20 pays back in hot climates. HSPF2 is a heat "
     "pump's heating efficiency (7.5 or more is good). The gain from a higher number shrinks if you don't run it "
     "much."),
    (r"\b(?:lower|cut|reduce|save on)\b[^?]*\b(?:heating|electric|gas|energy|utility) (?:bill|costs?)\b",
     "Lowering a heating bill, in order of what pays: seal air leaks (attic, around chimneys and pipes, doors and "
     "windows), turn the thermostat down at night and while away, insulate the attic, change the furnace filter, "
     "close the fireplace damper, use the sun (curtains open on sunny south windows by day, closed at night), and "
     "have the furnace tuned. Many utilities do a free or cheap energy audit."),
    (r"\bwhat\b[^?]*\br[- ]?values?\b|\br[- ]?values?\b[^?]*\b(?:need|walls?|attic|floors?|crawl)\b|\bhow much\b[^?]*\b"
     r"(?:attic )?insulation\b",
     "Insulation R-values (the US Energy Star guide): attics R-30 to R-49 in the south, R-49 to R-60 in the north "
     "(about 10 to 20 in of blown insulation); 2x4 walls R-13 to R-15, 2x6 walls R-19 to R-21; floors over a "
     "crawlspace or garage R-13 to R-30; basement walls R-10 to R-15. Seal air leaks before adding any: they matter "
     "as much. Your local code sets the minimum."),
    (r"\bwhat(?:'s| is| are)\b[^?]*\b(?:programmable|smart) thermostats?\b|\binstall\w*\b[^?]*\b(?:smart|programmable|new) "
     r"thermostat\b",
     "A programmable or smart thermostat turns the heat down and up on a schedule (a smart one learns it and works "
     "from a phone), saving about 8 to 10% a year. Installing one: turn the furnace's power off at its switch or "
     "breaker, photograph the old wires and their letters, label them, move them to the same letters on the new base, "
     "and check whether it needs a C (common) wire for power; most kits include an adapter. Never on a line-voltage "
     "(120 or 240 V) baseboard heater without one rated for it. A heat pump has its own wiring: follow its guide."),
    (r"\b(?:house|home|room|basement)\b[^?]*\b(?:humid|muggy|damp|sticky)\b|\b(?:need|get|buy)\b[^?]*\bdehumidifier\b|"
     r"\bdehumidifier\b[^?]*\b(?:need|worth|size)\b|\bwhat\b[^?]*\bhumidity\b[^?]*\b(?:house|home|winter|summer|inside)\b",
     "Indoor humidity: about 30 to 50%, lower (30 to 40%) in a cold winter so windows don't sweat, under 50% in "
     "summer against mold and dust mites. A cheap hygrometer tells you. A house that feels humid: run bath and kitchen "
     "fans, check that the dryer vents outside, fix leaks and grade water away, and run the AC (it dehumidifies). A "
     "dehumidifier helps a basement over about 60%, sized by pints a day (35 to 50 for a damp basement) with its hose "
     "to a drain."),
    (r"^(?![^?]*\bbetween (?:the )?(?:panes|glass)\b)[^?]*?(?:\bcondensation\b[^?]*\bwindows?\b|\bwindows?\b[^?]*\b(?:condensation|"
     r"sweat\w*|foggy|wet inside)\b|\b(?:frost|ice)\b[^?]*\b(?:inside|on the inside) (?:of )?(?:the |my |our )?windows?\b)"
     r"|^(?![^?]*\b(?:truck|car|van|windshield|between)\b)[^?]*\bwindows?\b[^?]*\bfog\w*",  # fogging up: sweep 531  # between the panes is a failed seal (a seventh mixed sweep, 2026-12-14)
     "Condensation on windows means the air inside is too humid for the cold glass. Lower the humidity (bath and "
     "kitchen fans, fewer houseplants and open pots, no drying laundry inside, a dehumidifier), keep air moving over "
     "the glass (blinds open a little, a ceiling fan), and add a storm window or film so the inner pane is warmer. "
     "Fog between double panes means the seal failed: that pane needs replacing."),
    (r"\bfurnace\b[^?]*\b(?:smell\w*|burning|smok\w*)\b|\b(?:smell\w*|burning)\b[^?]*\bfurnace\b",
     "A furnace smelling of burning: the first run each fall often burns off dust for 30 minutes to an hour, which "
     "is normal. If it lasts, smells of electrical burning or plastic, or there's smoke, turn the furnace off at its "
     "switch, change the filter, and call a technician. If you smell gas (rotten eggs), leave the house now, don't "
     "flip switches, and call the gas company or your emergency number from outside. Keep a carbon monoxide alarm "
     "near the bedrooms."),
    (r"\b(?:keep|stay|make)\w*\b[^?]*\b(?:cool|cooler)\b[^?]*\bwithout (?:ac|a/c|air conditioning|air)\b|\bcool\b[^?]*\b"
     r"(?:room|house)\b[^?]*\bwithout (?:ac|a/c|air)\b",
     "Cooling a room without AC: close blinds and curtains on sunny windows by day (outside shades work best), open "
     "windows at night and early morning with a box fan blowing out of one window and cool air drawn in another, run "
     "a ceiling fan counterclockwise, skip the oven and dryer by day, and use a damp cloth or cool shower for you. In "
     "a heat wave, check on anyone old or sick; above about 95 F, a fan alone won't prevent heat illness."),
    (r"\bceiling fans?\b[^?]*\b(?:winter|direction|clockwise|counter[- ]?clockwise|summer|which way)\b",
     "A ceiling fan's direction: in summer, counterclockwise (looking up), on high, blowing down for a cooling breeze. "
     "In winter, clockwise on low, pulling air up and pushing the warm air at the ceiling down the walls, without a "
     "draft. The switch is on the fan's body; turn it off and let it stop before you change it. A fan cools people, "
     "not rooms: turn it off when you leave."),
    (r"\bwhat(?:'s| is| are)\b[^?]*\bmini[- ]?splits?\b|\bductless\b|\bmini[- ]?splits?\b[^?]*\b(?:work|worth|cost)\b",
     "A mini-split is a ductless heat pump: an outdoor unit joined by a small line through the wall to one or more "
     "indoor heads, each with its own control. It heats and cools efficiently, suits additions, garages and old houses "
     "without ducts, and cold-climate models heat well below zero. One head serves about 300 to 1,000 sq ft. DIY kits "
     "exist, but the refrigerant lines and the electric circuit are often best left to a licensed installer."),
    (r"\bheat\w*\b[^?]*\b(?:garage|shop|workshop|shed)\b",
     "Heating a garage or shop: insulate and seal it first, the door above all (an insulated door or a kit). Then a "
     "ceiling-hung electric heater on its own 240 V circuit, a vented gas or propane heater, a mini-split, or a wood "
     "stove installed to code with its clearances. Never an unvented propane or kerosene heater with fumes or "
     "finishes, never one near gasoline or sawdust, and a carbon monoxide alarm whatever burns fuel."),
    (r"\bheat\w*\b[^?]*\b(?:room|bedroom|house|home)\b[^?]*\b(?:cheap\w*|cheapest|less|cost|save|budget)\b|\b(?:cheap\w*|cheapest)\b"
     r"[^?]*\bheat\w*\b[^?]*\b(?:room|house)\b",
     "Heating a room cheaply: keep the heat where you are. An electric space heater (any kind costs the same per watt; "
     "1,500 W runs about the price of 1.5 kWh an hour) in the room you're in, with the rest of the house turned down; "
     "seal that room's drafts, close its door, hang heavy curtains, and warm yourself (layers, an electric blanket for "
     "pennies a night). Plug it straight into the wall, 3 ft clear of anything that burns, and off when you sleep or "
     "leave."),
    (r"\bradiant (?:floor )?heat\w*\b|\bheated floors?\b|\bin[- ]floor heat\w*\b",
     "Radiant floor heating warms the floor itself, by hot water in PEX tubing (in a slab or under the subfloor, from a "
     "boiler or water heater) or electric mats under tile. It's quiet, even and comfortable at a lower thermostat "
     "setting, with no ducts or dust. Hydronic is cheaper to run for a whole house; electric mats suit a bathroom. "
     "It's slow to warm up, so it wants steady settings rather than big setbacks."),
)

# More plumbing (a plumbing sweep, 2026-12-13: 13 of 40 went to the model, "where is my water shut off valve?" looked in
# his inventory, and installing a garbage disposal got the jammed one's fix), checked before `PLUMBING`: installing a
# disposal, a wax ring, push-to-connect fittings, gluing PVC, a shower head, a dripping shower valve, cleaning a P-trap,
# hot water that runs out, and when to call a plumber. Outdoor faucets, a cabin's winterizing and a well's
# pressure tank and switch are the water system's (core/water_system.py).
FIXTURES = (
    # a thirty-sixth mixed sweep (2026-12-14): plumbing troubles said as they are (went to the model, or a seat got the rocking toilet's answer)
    (r"\btoilet seat\b[^?]*\b(?:loose|wobbl\w*|slid\w*|shift\w*|moves?|keeps moving)\b|\b(?:loose|wobbly) toilet seat\b",  # said first: sweep 579
     "A loose toilet seat: pop open the little caps at the back of the seat, hold the nut under the bowl (or it may "
     "be a plastic wing nut) and tighten the bolt with a screwdriver, snug, not hard, since the china cracks. Ones "
     "that keep loosening: rubber washers or a seat with top-tightening, expanding bolts. If the whole toilet rocks, "
     "that's the floor bolts and the wax ring, not the seat."),
    (r"\b(?:drains?|sinks?|toilets?|tub|shower)\b[^?]*\b(?:gurgl\w*|glug\w*)\b",
     "A gurgling drain: air being pulled through the trap because the water can't flow freely. One drain: a partial "
     "clog below it, so clear it (a plunger or a drain snake). A toilet gurgling when the sink or tub drains: the "
     "vent on the roof blocked (leaves, a nest, ice) or a clog further down the line. Gurgling at every drain, or "
     "water coming up in the lowest one: the main line or the septic, so stop using water and call a plumber."),
    (r"\b(?:faucet|tap|sink)\b[^?]*\bhandle\b[^?]*\b(?:loose|wobbl\w*|spins?|spinning|fell off|came off)\b|"
     r"\b(?:loose|wobbly) (?:faucet|tap) handle\b",
     "A loose faucet handle: pry off the little cap on top or the front (a flat screwdriver), tighten the screw "
     "under it, or on many kitchen faucets a small hex set screw on the side (an Allen key). A handle that spins "
     "without turning the water off has stripped splines on it or the stem: take the handle to a hardware store "
     "to match it, and shut the valves under the sink if it won't turn off."),
    (r"\b(?:shower|shower ?head|tub spout|tub faucet|bath faucet)\b[^?]*\b(?:drip\w*|leak\w*|won'?t (?:stop|shut off))\b"
     r"|\b(?:dripping|leaking|leaky|drippy) shower\b(?! ?(?:head|valve|cartridge|arm|door|pan|drain))",  # "fix a dripping shower": sweep 566
     "A dripping shower: a little after you turn it off is water draining from the head, which is normal for a "
     "minute. A steady drip is a worn cartridge or washer in the valve: shut the water (a valve behind an access "
     "panel, or the main), pull the handle and trim, and replace the cartridge, matched by its brand and model "
     "(take the old one to the store). A tub spout that drips with the shower on: a new diverter spout."),
    (r"\b(?:sink|kitchen|faucet|side) sprayers?\b[^?]*\b(?:doesn'?t|won'?t|isn'?t|not|weak|barely|stopped)\b",
     "A kitchen sink sprayer not working: unscrew its head and clean the aerator or screen (soak it in vinegar). Weak "
     "or nothing: the hose kinked or pinched under the sink, or on older faucets the diverter valve inside the faucet "
     "is stuck with scale. On a pull-down faucet, check the quick-connect under the sink is clicked in and the hose's "
     "weight slides freely. A leaking hose: a new hose matched to the faucet."),
    (r"\b(?:pipes?|water lines?|cold water pipes?)\b[^?]*\b(?:sweat\w*|dripping with condensation|condensation)\b",
     "Sweating pipes: cold water pipes in warm, humid air, the same as a cold glass. Wrap them in foam pipe "
     "insulation (slit tubes, taped at the seams), and dry the air with a dehumidifier in a basement or crawl space "
     "(under about 50%). A pipe that's wet with no condensation anywhere else, or wet in dry weather, is a leak: "
     "feel along it for where the water starts."),
    (r"\b(?:outside|outdoor|garden|hose) (?:faucet|spigot|tap)\b[^?]*\b(?:leak\w*|drip\w*)\b|\bhose bibb?\b[^?]*\b(?:leak\w*|drip\w*)\b|"
     r"\bspigot\b[^?]*\b(?:leak\w*|drip\w*)\b",
     "A leaking outside faucet: dripping at the handle is the packing nut under it: tighten it a quarter turn. "
     "Dripping from the spout when off: a new washer on the stem (shut its inside valve first). Water inside the "
     "wall or basement when you run a hose, after a frost: the pipe split from freezing, shut it off and replace it "
     "with a frost-free sillcock, sloped down to drain. Always take the hose off before a freeze."),
    (r"\binstall\w*\b[^?]*\b(?:garbage )?disposal\b|\b(?:garbage )?disposal\b[^?]*\binstall\w*\b",
     "Installing a garbage disposal: power off at the breaker, the old one or the sink strainer out. Fit the new mounting "
     "ring in the sink with plumber's putty under the flange, hang the disposal and turn its ring till it locks. If it "
     "drains a dishwasher, knock the plug out of its inlet first. Connect the drain to the P-trap, wire it (or plug it "
     "into a switched outlet), run water and check every joint for leaks."),
    (r"\bwax ring\b|\btoilet\b[^?]*\bleak\w* at the (?:base|floor)\b",  # a rocking toilet is its own row's: sweep 483
     "Replacing a toilet's wax ring: shut the water, flush and sponge the tank and bowl dry, disconnect the supply line, "
     "take off the nuts at the base, and lift the toilet straight up. Scrape off the old wax, check the flange isn't "
     "broken (a repair ring fixes it), set the new ring on the flange (wax or a wax-free foam one), lower the toilet "
     "straight down onto the bolts, press it down, and tighten the nuts evenly and gently: too tight cracks the china."),
    (r"\bshark ?bite\b|\bpush[- ]to[- ]connect\b|\bpush[- ]fit\b",
     "A SharkBite (push-to-connect) fitting joins copper, PEX or CPVC without solder or tools: cut the pipe square, "
     "deburr it, mark the insertion depth, and push it in to the mark. A release tool takes it off. Good for repairs "
     "and tight spots; they cost more than crimp fittings, and some codes don't allow them buried or behind walls."),
    (r"\bglue\w*\b[^?]*\b(?:pvc|abs|cpvc)\b|\b(?:pvc|abs|cpvc)\b[^?]*\b(?:glue|cement)\w*\b",
     "Gluing PVC pipe: cut square, deburr inside and out, dry-fit and mark it. Purple primer on the pipe end and inside "
     "the fitting, then PVC cement on both, push it in with a quarter turn and hold it 30 seconds so it doesn't push "
     "back out. Let it cure before water (often 2 hours for drains, longer for pressure and in cold). ABS uses its own "
     "cement, no primer. Good airflow: the fumes are strong."),
    (r"\b(?:replace|change|install)\w*\b[^?]*\bshower ?head\b",
     "Replacing a shower head: unscrew the old one counterclockwise (a wrench with a rag over it to protect the finish), "
     "clean the arm's threads, wrap them with 2 or 3 turns of plumber's tape clockwise, and screw the new one on hand "
     "tight plus a little more. Run it and check for drips at the joint."),
    (r"\bshower\b[^?]*\b(?:valve|faucet|handle)\b[^?]*\bdrip\w*\b|\bdrip\w*\b[^?]*\bshower (?:valve|faucet|handle|cartridge)\b",
     "A dripping shower valve: shut the water at the house main (or the valve's own stops), take off the handle and trim, "
     "and pull the cartridge (note its make; a cartridge puller helps on stuck ones). Take it to the store to match, or "
     "replace its seals or washers on an older two-handle valve. Grease the new O-rings with silicone plumber's grease."),
    (r"\bclean\w*\b[^?]*\bp[- ]?trap\b|\bp[- ]?trap\b[^?]*\bclean\w*\b",
     "Cleaning a P-trap: a bucket underneath, unscrew the two slip nuts by hand (or with channel locks), take the trap "
     "off and empty it, scrub it out with a bottle brush, check the washers, and put it back hand tight plus a quarter "
     "turn. Run water and check for drips."),
    (r"\bhot water\b[^?]*\b(?:runs? out|running out)\b",
     "Hot water running out fast: sediment filling the tank (flush it), a failed lower element on an electric heater "
     "(only the top heats, so a third of the tank), a broken dip tube (cold water mixing at the top), the thermostat set "
     "low, or simply a tank too small for the house. Test elements with a meter, power off."),
    (r"\b(?:call|hire|need)\w*\b[^?]*\bplumber\b",
     "Call a plumber for: a gas line or a smell of gas (get out and call the gas company first), a sewer backup or a main "
     "line clog, water you can't shut off, a burst pipe inside a wall, new lines that need a permit, a water heater "
     "replacement where code needs it, or no water at all on a well you can't trace. Shut the water off first while you "
     "wait."),
)

# plumbing, a second round (a plumbing sweep, 2026-12-11: each went to the model), after HEATING and before RULES
PLUMBING = (
    (r"\b(?:use|using|run)\b[^?]*\b(?:drain )?(?:snake|auger)\b|\bdrain (?:snake|auger)\b",
     "Using a drain snake: pull the stopper or take off the P-trap under a sink (a bucket under it), feed the cable "
     "in until it stops, tighten the lock, and crank clockwise while pushing gently; when it gives, work it back and "
     "forth, pull it out slowly (wipe it as it comes, it's filthy), and run hot water. Gloves and goggles, never "
     "after a chemical drain cleaner, and a toilet auger (not a sink snake) for a toilet so the porcelain isn't "
     "scratched."),
    (r"\b(?:water level|float)\b[^?]*\btoilet\b|\btoilet\b[^?]*\b(?:water level|float)\b",
     "A toilet tank's water level: about an inch below the top of the overflow tube (or at the line marked inside the "
     "tank). On a modern fill valve, turn the screw on top or squeeze the clip on the float cup and slide it; on an "
     "old ball float, bend the rod gently or turn its screw. Flush and check; too high runs into the overflow, too low "
     "gives a weak flush."),
    (r"\btoilet\b[^?]*\b(?:tank )?(?:sweat\w*|condensation)\b|\b(?:sweat\w*|condensation)\b[^?]*\btoilet\b",
     "A sweating toilet tank is cold water in a warm, humid room. Run the bath fan during and after showers, lower "
     "the room's humidity, fit a foam tank liner kit, or put in an anti-sweat valve that mixes in a little hot water. "
     "A drip tray catches it meanwhile. Check it's not really a leak: dry it and see if water appears at the bolts."),
    (r"\b(?:replac|chang|install)\w*\b[^?]*\b(?:fill valve|ballcock|flapper)\b|\b(?:fill valve|flapper)\b[^?]*\b(?:replac|"
     r"chang)\w*\b",
     "Replacing a toilet fill valve or flapper: shut the supply valve, flush and sponge the tank dry. A flapper unhooks "
     "from two pegs and its chain; match the size (2 or 3 in) and leave the chain a little slack. A fill valve: undo "
     "the supply line, the nut under the tank, lift it out, set the new one's height so its critical-level mark is an "
     "inch above the overflow tube, hand-tighten the nut plus a quarter turn, clip the refill tube to the overflow, "
     "and turn the water on slowly."),
    (r"^(?![^?]*\b(?:cartridges?|washers?|aerators?|o[- ]?rings?)\b)[^?]*\b(?:replac|install|chang|put in)\w*\b[^?]*"
     r"\b(?:kitchen |bathroom |sink )?faucets?\b",
     "Replacing a faucet: shut the valves under the sink and open the old faucet to drain it, take a photo, undo the "
     "supply lines and the nuts under the deck (a basin wrench reaches them), and lift it out. Clean the sink, set the "
     "new faucet with its gasket (or a bead of plumber's putty if it says), tighten from below, connect new braided "
     "supply lines hand-tight plus a quarter turn, run the water with the aerator off to flush grit, and check for drips "
     "with a dry paper towel."),
    (r"\bp[- ]?traps?\b",
     "A P-trap is the U-shaped bend under a sink or tub: it holds a plug of water that keeps sewer gas out of the "
     "house. A leaking one: tighten the slip nuts by hand (plastic) or a quarter turn with pliers, and if it still "
     "drips, take it apart (a bucket under it), clean it, and replace the worn slip washers or the whole trap kit for "
     "a few dollars. A dry, rarely used trap lets in sewer smell: run water in it."),
    (r"\b(?:shut|turn)\w* off\b[^?]*\b(?:water|main)\b[^?]*\b(?:house|home|whole)\b|\bmain (?:water )?(?:shut ?off|valve)\b|"
     r"\bwhere\b[^?]*\b(?:water )?(?:shut ?off|main valve)\b",
     "The main water shutoff: usually where the water line enters the house, near the water meter or the water "
     "heater, often in a basement, crawl space, utility room or garage, at the front wall facing the street; on a "
     "well, after the pressure tank. Turn a round handle clockwise, or a lever a quarter turn across the pipe. There "
     "is also a valve at the street's meter box, which needs a meter key. Find it and label it before you need it."),
    (r"\b(?:sharkbite|shark bite|push[- ]?(?:fit|to[- ]connect))\b",
     "A push-fit (SharkBite) fitting: cut the pipe square with a tubing cutter, deburr the edge inside and out, mark "
     "the insertion depth with the gauge, and push it straight in until it reaches the mark. It works on copper, PEX "
     "and CPVC (PEX needs its stiffener, usually inside). Turn the water on and check. They're quick and good for "
     "repairs, though costly; some codes don't allow them buried in walls."),
    (r"\bpex[- ]?a\b[^?]*\bpex[- ]?b\b|\bpex[- ]?b\b[^?]*\bpex[- ]?a\b|\b(?:connect|join|crimp|cinch|expand)\w*\b[^?]*\bpex\b",
     "PEX A and B: PEX-A is the most flexible and joins with expansion fittings (an expansion tool, the strongest "
     "joint, and a kink can be fixed with a heat gun); PEX-B is stiffer, cheaper and joins with crimp or cinch rings "
     "over barbed fittings, the usual DIY choice. Crimp: slide the ring on, push the fitting in fully, center the ring "
     "1/8 to 1/4 in from the pipe's end, and squeeze with the tool; check each with the go/no-go gauge. Keep PEX out of "
     "sunlight."),
    (r"\b(?:low|weak|poor)\b[^?]*\bhot water pressure\b|\bhot water\b[^?]*\b(?:low|weak) pressure\b",
     "Low pressure on the hot side only: sediment in the water heater or its outlet (flush the tank), a partly closed "
     "valve on the heater's cold inlet or hot outlet, or, at one faucet, a clogged aerator or cartridge. If it's low "
     "everywhere, hot and cold, it's the house's pressure (a pressure regulator, a well's switch, or old galvanized "
     "pipe)."),
    (r"\b(?:how long|life\w*)\b[^?]*\bwater heaters?\b|\bwater heaters?\b[^?]*\b(?:last|life)\b",
     "A water heater lasts about 8 to 12 years for a tank (gas toward the shorter end), 20 or more for a tankless "
     "one. Flushing it yearly and changing the anode rod every 3 to 5 years stretches it. Signs it's ending: rusty "
     "hot water, rumbling, or water around its base; a leaking tank can't be fixed. The date is in the serial number "
     "on its label."),
    (r"\b(?:what size|how big)\b[^?]*\bwater heater\b|\bwater heater\b[^?]*\b(?:size|gallons?)\b",
     "Sizing a tank water heater: about 30 to 40 gallons for 1 to 2 people, 40 to 50 for 3 to 4, 50 to 80 for 5 or "
     "more, by the first-hour rating on its label (how much hot water it gives in a busy hour). A tankless one is sized "
     "by flow: add the gallons a minute of the fixtures you'd run at once (a shower about 2) and the temperature rise "
     "your groundwater needs."),
    (r"\btankless\b",
     "Tankless water heaters: endless hot water, about 20 years of life and some savings (more with gas), and no tank "
     "taking space. But they cost much more to buy and install, gas ones need venting and a big gas line, whole-house "
     "electric ones need heavy circuits (often 120 to 150 A), there's a wait at the tap, and hard water needs yearly "
     "descaling. Worth it when you use a lot of hot water or the tank is in a tight spot; a heat pump water heater "
     "saves more on electric."),
    (r"\b(?:install|replac|chang)\w*\b[^?]*\bshower (?:valve|mixing valve|faucet)\b",
     "A new shower valve means opening the wall behind it (or the access panel), shutting off the water, and soldering, "
     "crimping or push-fitting the new valve body to the supply lines at the right depth for its trim, with a pressure "
     "balancing or thermostatic valve to prevent scalding. It's a real plumbing job: many places need a permit, and "
     "a plumber is wise if you haven't sweated pipe. Swapping only the cartridge inside is the easy fix for a drip."),
    (r"\bclean\w*\b[^?]*\bshower ?heads?\b|\bshower ?heads?\b[^?]*\b(?:clean|clog\w*|scale|calcium)\b",
     "Cleaning a shower head: tie a plastic bag of white vinegar over it with a rubber band, so the nozzles are under, "
     "and leave it a few hours or overnight; then run hot water and rub the rubber nozzles with your finger or an old "
     "toothbrush to push the scale out. For a removable one, soak it in a bowl of vinegar and clean the screen at its "
     "inlet. Not on gold or brass finishes for long: check the maker."),
    (r"\btoilet\b[^?]*\b(?:rock\w*|wobbl\w*|loose|moves?)\b|\b(?:wobbl\w*|loose|rocking) toilet\b(?! (?:seat|lid|handle|paper))",  # said first: sweep 579
     "A rocking toilet: tighten the two nuts at its base a little at a time, alternating (too much cracks the "
     "porcelain), then slip plastic shims under the low side, cut them off and caulk around the base (leaving the back "
     "open so a leak shows). If it rocked a long time, the wax ring may be broken: replace it, and check the floor "
     "around it isn't soft."),
    (r"\bbackflow\b",
     "A backflow preventer is a valve that stops dirty water flowing backward into the drinking water: from a sprinkler "
     "system, a boiler, a hose left in a bucket or a stock tank. Hose bibs need a cheap vacuum breaker; irrigation "
     "systems need a tested device (many places require a yearly test by a certified tester). Never connect a hose to "
     "a chemical sprayer or tank without one."),
)

def _bury_depth(context) -> str:
    """How deep to bury electrical wire: the US code's depths where his country is the US, else his own country's
    wiring code to look up (an electrical sweep, 2026-12-13: the depths are the US code's)."""
    from core.region import country_of

    try:
        country = country_of(context)
    except Exception:  # noqa: BLE001  no settings: the general pointer
        country = ""
    if country == "US":
        return ("How deep to bury electrical wire (US code, residential): direct-burial cable (UF-B) 24 in; PVC conduit "
                "18 in; rigid metal conduit 6 in; a 120 V, 20 A or less GFCI-protected circuit 12 in. Deeper under "
                "driveways. Call your utility locate line before digging, and lay warning tape about a foot above. "
                "Local code may differ.")
    return ("How deep to bury electrical wire is set by your country's wiring code (the building or electrical "
            "inspector's office has it): usually about 45 to 60 cm (18 to 24 in) for cable in conduit, deeper under "
            "driveways, with warning tape above. Have the buried services located before digging, and use cable or "
            "conduit rated for burial.")


# More wiring (an electrical sweep, 2026-12-13: 16 of 40 went to the model, a GFCI's install got adding an outlet, a
# three-way switch and a dimmer got a single-pole switch, and a 240 V outlet got replacing an ordinary one), checked
# before `ELECTRIC`: a GFCI, a three-way switch, a dimmer, a 240 V outlet, a new circuit, burying
# wire and the wire to bury, outdoor and motion lights, a doorbell, a permit, and when to call an electrician. A barn's
# wiring is the shop's (core/shop_facts.RULES): the house's exclusion leaves barns out.
def _lead_paint(context) -> str:
    """The lead paint answer: the year lead house paint was banned in the US when he lives there, else his
    country's own (it differs), with the same testing and safe-work rule either way."""
    from core.region import country_of
    try:
        country = country_of(context)
    except Exception:  # no context (a test, a bare call): the default
        country = "US"
    when = ("A house built before 1978 (the US ban) may have lead paint under newer coats. "
            if country == "US" else
            "A house painted before your country banned lead house paint (often the 1970s or 1980s) may have it under "
            "newer coats. ")
    return (when + "Test before you sand, scrape or strip: a lead test swab from the hardware store (the "
            "EPA-recognized kind where you can) gives a quick answer, or send paint chips to a lab, or hire a certified "
            "inspector for a whole house. If it's lead: never dry-sand, power-sand, burn or heat-gun it; mist it and "
            "scrape wet, plastic sheeting down, a P100 respirator, and HEPA-vacuum and wet-wipe the cleanup. Keep "
            "children and pregnant people away from the work. Painting over sound lead paint is often the safest choice.")


# Walls, paint, floors and trim (an interior finishing sweep, 2026-12-13: 25 of 40 went to the model): taping drywall,
# bathroom board, a ceiling crack, primer, covering a dark color, cabinets, cutting in trim, the outside of the house,
# stripping house paint, lead paint, laminate and vinyl plank, refinishing hardwood, tile and a backsplash, baseboard,
# hanging a door, crown molding, a heavy mirror, shelves, a basement wall's insulation, a new window, popcorn ceiling
# and wallpaper. Checked first after the exclusion.
INTERIOR = (
    # a sixty-second mixed sweep, 2026-12-15: floors, walls, doors and windows inside said as they are
    # a ninety-seventh mixed day (2026-12-16): concrete, masonry, paint and drywall said as they are, each went to the model
    (r"^(?!.*\bposts?\b)(?!.*\bpost ?hole\b)[^?]*\bconcrete\b[^?]*\b(?:didn'?t|won'?t|hasn'?t|isn'?t|not) (?:set\w*|harden\w*|cure\w*)\b",
     "Concrete that didn't set: too much water in the mix, freezing before it cured, or old, damp-caked cement. Give "
     "it time first: in cold weather it can take days to harden, so keep it above 50 F under blankets. If it stays soft "
     "and crumbly after a week, break it out and pour again with a stiffer mix and fresh bags."),
    (r"\b(?:concrete|slab|block|brick|wall|patio)\b[^?]*\bwhite (?:powder|stuff|deposit|crust|residue)\b",
     "White powder on concrete or brick is efflorescence: salts carried up by water as it dries. It's harmless. Brush "
     "it off dry, then wash with water (a mild vinegar solution for stubborn spots, rinsed well), and fix where the "
     "water comes from. New slabs often bloom once and stop."),
    (r"\bmortar\b[^?]*\b(?:crumbl\w*|falling out|loose|sandy|cracking)\b",
     "Crumbling mortar needs repointing: rake out the loose mortar about 3/4 in deep, brush and dampen the joints, "
     "and pack new mortar in layers, tooling it to match. On old soft brick use a lime mortar (type N or O), never a "
     "hard cement mortar, which cracks the brick instead."),
    (r"\b(?:block|brick|retaining|stone|concrete) wall\b[^?]*\b(?:leaning|tilting|bowing|bulging)\b",
     "A leaning block or retaining wall is being pushed by soil and water behind it. Keep people and vehicles back "
     "from it, and get a structural engineer or a wall contractor to look before it moves more. Drainage behind it "
     "(gravel and a perforated pipe), weep holes, and tiebacks are the usual fixes; a tall wall must be rebuilt right."),
    (r"\bconcrete\b[^?]*\btoo wet\b|\bbleed water\b",
     "Concrete too wet to finish: wait until the bleed water has gone and the shine is off the surface before you "
     "float or trowel; working water back in makes a weak, dusty surface. Never sprinkle dry cement on it. In cool "
     "weather this can take hours. Next pour, a stiffer mix."),
    (r"\b(?:post ?hole|fence post|post)\b[^?]*\bconcrete\b[^?]*\b(?:won'?t|didn'?t|not) (?:harden|set|cure)\b",
     "Post-hole concrete that won't harden: fast-setting mix needs the right water (about a gallon per 50 lb bag); "
     "too much or too little leaves it soft. Give it a day in cool weather. If it's still mush, dig it out and redo it "
     "with mixed concrete; a post can be braced and gravel tamped round it meanwhile."),
    (r"\bpaint\b[^?]*\b(?:won'?t|doesn'?t|isn'?t|not) cover\w*\b|\bpaint\b[^?]*\b(?:see|showing) through\b",
     "Paint that won't cover: going over a dark or strong color, or a cheap or thin paint. Prime first with a tinted "
     "primer (grey under reds and deep colors), then two coats, letting each dry fully. Rolled thick enough, a good "
     "paint covers in two."),
    (r"\bpaint\b[^?]*\b(?:still )?(?:tacky|sticky|gummy)\b",
     "Paint still tacky: too thick, too cold or humid, latex over oil without a bonding primer, or a cheap paint. Give "
     "it more time with heat and moving air (days in humid weather). If it stays tacky for weeks, it's a bonding "
     "problem: sand, prime and repaint."),
    (r"\bpaint\b[^?]*\bdried (?:a )?(?:different|wrong|darker|lighter) colou?r\b",
     "Paint drying a different color: most paint dries a shade darker, and the sheen changes how it looks. Paint a "
     "test patch and look at it dry, in daylight and lamplight. Stir well, use one batch (box the cans together) for a "
     "wall, and a store can adjust the tint."),
    (r"\broller\b[^?]*\b(?:lines|marks|streaks|lap)\b|\blap marks\b",
     "Roller lines: the edge of the roller leaving ridges, or rolling over paint that's started to dry. Keep a wet "
     "edge, load the roller fully, roll in a W then fill in, don't press hard, and finish each wall top to bottom in "
     "one go. A thicker nap and good paint help."),
    (r"\b(?:primer|stain|water stain|knots?|marker|tannin)\b[^?]*\b(?:bleed\w*|com\w* through|show\w* through)\b[^?]*\bpaint\b|\b(?:primer|stain)\b[^?]*\bbleed\w* through\b",
     "A stain coming through the paint needs a stain-blocking primer: shellac-based (the best for water stains, knots "
     "and smoke) or an oil-based one. Fix the leak first, let the stain dry, prime the spot, then repaint. Latex paint "
     "alone never stops it."),
    (r"\bdrywall\b[^?]*\b(?:seams?|joints?|tape)\b[^?]*\b(?:show\w*|visible|bubbl\w*|blister\w*|peel\w*|lifting)\b",
     "Drywall seams showing or tape bubbling: the tape wasn't bedded in enough mud. For a bubble, cut it out, bed new "
     "tape in mud, press it flat, then feather two thin coats wider each time and sand. For a showing seam, skim it "
     "wider (10 to 12 in) and prime before painting."),
    (r"\b(?:drywall|joint|taping) (?:mud|compound)\b[^?]*\bcrack\w*\b|\bdrywall\b[^?]*\bmud\b[^?]*\bcrack\w*\b|\bmud\b[^?]*\bcrack\w*\b[^?]*\bdrywall\b",
     "Cracking drywall mud: put on too thick or dried too fast. Use thin coats and let each dry; scrape out cracked "
     "mud, fill with setting-type compound for deep spots, then a thin topping coat. Cracks along a corner can be "
     "movement: use paper tape and flexible corner bead."),
    (r"\bscrews?\b[^?]*\bpopp\w*\b[^?]*\b(?:drywall|wall|ceiling|sheetrock)\b|\bscrew pops?\b",
     "Screws or nails popping out of drywall: the framing moved as it dried. Drive a new screw an inch or two away "
     "into the stud, pulling the board tight, then set the old one or take it out, fill both with compound, sand and "
     "paint."),
    (r"\bdrywall\b[^?]*\bcorners?\b[^?]*\b(?:dent\w*|dinged|damag\w*|crack\w*|broken)\b|\bcorner bead\b[^?]*\b(?:dent\w*|bent|crack\w*)\b",
     "A dented drywall corner: if the metal bead is bent, cut out the damaged piece and put in a new one (or a "
     "paper-faced bead), screwing or nailing it on, then mud it. A small ding fills with setting compound and a "
     "feathered coat."),
    (r"\bcaulk\w*\b[^?]*\b(?:crack\w*|split\w*|peel\w*|shrink\w*)\b",
     "Cracking caulk: wrong caulk for the joint or the joint moves. Cut and scrape the old caulk out, clean and dry "
     "the joint, and use a flexible one: silicone in wet areas (it can't be painted), a siliconized acrylic or "
     "polyurethane where you'll paint. Use backer rod in wide gaps."),
    (r"^(?!.*\b(?:cast|of paris|mold|figurine|statue)\b)[^?]*\bplaster\b[^?]*\b(?:crack\w*|crumbl\w*|falling)\b",
     "Cracking plaster: fine cracks are settling; fill with setting compound over mesh tape. Plaster coming loose "
     "from the lath (it gives when pressed) needs plaster washers screwed through to pull it back, then fill. Old "
     "plaster may contain asbestos or lead paint: test before sanding."),
    (r"\b(?:wall|ceiling|drywall|patch|knockdown|orange peel|popcorn)\b[^?]*\btexture\b[^?]*\b(?:doesn'?t|won'?t|not) match\w*\b|^\s*(?:the |my |our )?texture (?:doesn'?t|won'?t) match\s*[.!?]*\s*$",
     "Texture that doesn't match: practice on cardboard first. Orange peel and knockdown come from spray texture "
     "(a can for small patches, adjusting the nozzle and distance); thin the mud for a finer pattern. Prime and paint "
     "the whole wall so the patch blends."),
    (r"\bspray paint\b[^?]*\b(?:runn\w*|run|dripp\w*|sagg\w*)\b",
     "Spray paint running: too close or too heavy a coat. Hold the can 8 to 12 in away, keep it moving in light "
     "passes, start and stop off the piece, and build several thin coats. For a run, let it dry fully, sand it flat "
     "and recoat."),
    (r"\b(?:hardwood|wood) floors?\b[^?]*\b(?:scratch\w*|gouged?|scuff\w*|dent\w*)\b|\bscratch\w*\b[^?]*\b(?:hardwood|wood) floors?\b",
     "A scratched hardwood floor: a light scratch only in the finish buffs out with a little floor polish or a "
     "scratch-repair marker or wax stick in the floor's color. A deeper one into the wood: a wood filler or a "
     "color-matched wax crayon, rubbed in and buffed. A floor scratched all over gets a screen-and-recoat "
     "(lightly sanding the finish and adding a new coat) long before it needs a full sanding. Felt pads under "
     "furniture and a mat at each door prevent most of it."),
    (r"\b(?:laminate|floating|vinyl plank|lvp) (?:floor\w*|planks?)\b[^?]*\b(?:lifting|buckl\w*|peaking|bulging|separating|gaps?|swell\w*)\b",
     "A laminate floor lifting or buckling: it's a floating floor that needs room to move, so look first at the"
     " edges: a gap of about 1/4 in is needed all around under the baseboard, and anything pinning it (a "
     "cabinet, a nailed baseboard, tight transitions) makes it peak. Trim the edge or the trim back. Swelling "
     "at the joints is water: find and stop the source; swollen boards don't shrink back and get replaced. Let "
     "new flooring sit in the room 2 days before laying it."),
    (r"\b(?:floor |wall |kitchen |bathroom )?tiles?\b[^?]*\b(?:is |are )?(?:cracked|broken|chipped|loose|hollow)\b",
     "A cracked tile: one tile can be replaced. Scrape out the grout around it, score an X across it and break "
     "it out with a hammer and chisel from the center (safety glasses), scrape the old thinset off, butter the "
     "new tile and set it level, then grout after a day. Several cracks in a line mean the floor under it is "
     "moving: the subfloor or a slab crack, which needs fixing first or the new ones crack too. A hollow-"
     "sounding tile has lost its bond and will crack."),
    (r"\bvinyl (?:floor\w*|tiles?|sheet)\b[^?]*\b(?:peel\w*|lifting|coming up|curl\w*|bubbl\w*)\b",
     "A vinyl floor peeling up: clean under the lifted edge, warm it with a hair dryer so it's flexible, spread"
     " a vinyl flooring adhesive (or a seam sealer for a seam), press it down and weight it overnight with "
     "books on wax paper. A bubble: slit it along a pattern line with a utility knife, push glue in with a "
     "syringe, press flat and weight it. Lifting all over usually means moisture coming up from below."),
    (r"\bpaint\b[^?]*\b(?:bubbl\w*|blister\w*|peeling off the wall)\b",
     "Paint bubbling on a wall: moisture or a bad surface under it. In a bathroom or an outside wall, find the "
     "damp first (a leak, steam with no fan). Otherwise it went over dirt, grease, a glossy finish without "
     "sanding, or a fresh patch without primer. Scrape the bubbles off, sand the edges smooth, clean and let it"
     " dry, prime the spot (a stain-blocking primer over water marks), and repaint."),
    (r"\bwallpaper\b[^?]*\b(?:coming off|peeling|lifting|loose|coming loose|bubbl\w*)\b",
     "Wallpaper coming off at a seam or edge: lift it gently, brush wallpaper seam repair adhesive behind it, "
     "press it down with a damp sponge or seam roller from the middle out, and wipe off any glue. A bubble: "
     "slit it with a sharp knife, glue behind it with a syringe, and smooth it flat. Peeling everywhere in a "
     "bathroom is steam: run a fan. To take it all off, that's a stripping job."),
    # "fix a loose door knob" (the adjective first, went to the model): sweep 620
    (r"\b(?:door ?knob|door handle|door lever)s?\b[^?]*\b(?:is |are )?(?:loose|wobbly|wobbl\w*|falling off|came off|spins)\b"
     r"|\b(?:loose|wobbly) (?:door ?knob|door handle|door lever)s?\b",
     "A loose doorknob: most have two screws on the plate on the inside side (or under the trim ring, which "
     "twists or pops off): tighten them. An old knob with a set screw on its neck: tighten that onto the "
     "spindle. A knob that spins without opening the latch has a broken latch mechanism inside: replace the "
     "latch or the whole set (bring the old one, and measure the backset, 2 3/8 or 2 3/4 in)."),
    (r"\b(?:closet|bifold|bi-fold|sliding|bypass|pocket) doors?\b[^?]*\b(?:came off|off (?:the|its) track|fell off|jumped the track|won'?t (?:slide|close))\b",
     "A closet door off its track: a bifold lifts at the pivot end so the top pin slides back into the track, "
     "then the bottom pin goes in its bracket; tighten the bracket if it slid. A bypass (sliding) door: tilt "
     "the bottom out, hook its top rollers onto the track, then lower it into the floor guide (add one if it's "
     "missing). It keeps jumping: a worn roller, a bent track or a loose floor guide; the parts are cheap."),
    (r"\b(?:cabinet|cupboard) doors?\b[^?]*\b(?:sagg\w*|droop\w*|crooked|uneven|won'?t (?:close|shut|stay (?:closed|shut))|"
     r"(?:keeps?|swings?) (?:coming |falling |swinging )?open|rubbing)\b",  # won't stay closed, a cupboard: sweep 469
     "A sagging cabinet door: most cabinets have European hinges with adjusting screws. The one nearest the "
     "door edge moves it side to side, the deeper one moves it in and out, and the slotted one (or loosening "
     "the mounting screws) moves it up and down. Turn them a little at a time. Stripped screw holes: glue in "
     "toothpicks or a dowel and redrive. A cracked hinge just snaps out and gets replaced. One that won't stay "
     "closed: the hinge's spring is worn or the cabinet leans; turn the in-and-out screw so the door pulls shut, "
     "or add a magnetic catch inside."),
    # sweep 385: a loud bathroom fan (the model's)
    (r"\b(?:bathroom|exhaust|vent|ceiling) fan\b[^?]*\b(?:loud|noisy|rattl\w*|hum\w*|grind\w*|buzz\w*|squeal\w*)\b|\b(?:loud|noisy) "
     r"(?:bathroom|exhaust|vent) fan\b",
     "A loud bathroom fan: power off at the breaker, drop the cover (two spring clips) and vacuum the dust off the "
     "blades and housing; dust is the usual cause of the roar. A rattle is a loose cover, motor screw or the damper "
     "flap in the duct; a grinding or squealing hum is worn motor bearings: a drop of light oil if the motor has an oil "
     "port, else a new motor or fan (a quiet one is rated about 1 sone or less)."),
    (r"\bdrawers?\b[^?]*\b(?:stick\w*|stuck|won'?t (?:open|close|slide)|hard to (?:open|close)|catching)\b|\bstick\w* drawers?\b",
     "A sticking drawer: wood runners get rubbed with a candle or bar of soap (paraffin) or paste wax. Humidity"
     " swells wood in summer: sand the tight spot a little. Metal slides: clean out crumbs and debris, check "
     "the screws are tight and the slide isn't bent, and a little dry lubricant helps. A drawer that drops or "
     "tilts has a broken or loose runner or slide to replace."),
    (r"\bbaseboards?\b(?! (?:heater|heat))[^?]*\b(?:pulling away|coming off|loose|gap|separat\w*)\b",
     "A baseboard pulling away: drive finish nails through it into a wall stud (find studs with a stud finder, "
     "16 in apart) and into the bottom plate along the floor, then set the heads and fill. A small gap at the "
     "top: run a bead of paintable caulk. If the floor or wall settled, a gap shows; if it's a floating floor, "
     "nail the baseboard to the wall only, never down into the floor."),
    (r"\bcaulk\w*\b[^?]*\b(?:mold\w*|mildew\w*|black)\b|\b(?:tub|shower|bathtub)\b[^?]*\bcaulk\w*\b[^?]*\b(?:mold\w*|black|peel\w*)\b",
     "Moldy caulk around the tub: mold grows into silicone, so scrubbing rarely gets it out. Cut the old bead "
     "out with a utility knife or caulk remover, wipe the joint with rubbing alcohol or a little bleach "
     "solution, and let it dry completely (a day). Fill the tub with water first so the joint opens, and run a "
     "new bead of mildew-resistant silicone, smoothed with a wet finger. Run the fan 20 minutes after showers "
     "to keep it clean."),
    (r"\b(?:tape|mud|finish)\w*\b[^?]*\bdrywall\b|\bdrywall\b[^?]*\b(?:tape|mud|joint compound)\b",
     "Taping and mudding drywall: bed paper tape in a thin coat of joint compound over each seam (mesh tape with "
     "setting compound is easier for beginners), squeeze it flat with a 6 in knife, and cover the screw heads. Let it "
     "dry, then a second coat with a 10 in knife, feathered wider; then a third with a 12 in. Sand lightly between "
     "with a 120 to 150 grit sponge, prime, then paint. Thin coats and patience beat one thick coat."),
    (r"\b(?:drywall|sheetrock|board)\b[^?]*\b(?:bathroom|shower|tub)\b|\b(?:green ?board|cement ?board|moisture[- ]resistant drywall)\b",
     "Drywall in a bathroom: moisture-resistant (green or purple board, or mold-resistant paper-faced) for the walls and "
     "ceiling, never inside a shower or around a tub where water hits it: there, cement board (or foam board) with a "
     "waterproofing membrane under the tile. Good fan ventilation matters as much as the board."),
    (r"\bcrack\w*\b[^?]*\bceiling\b|\bceiling\b[^?]*\bcrack\w*\b",
     "A crack in the ceiling: a hairline crack along a seam is the drywall tape loosening, cosmetic: cut out loose "
     "tape, re-tape with mesh and setting compound, feather it, prime and paint. A crack that is wide, growing, "
     "sagging, or with a water stain needs its cause found first: a leak above, or a truss or joist problem (call a "
     "builder or structural engineer)."),
    # sweep 485: paint on your hands, over wallpaper, drying, brushes, trim (the model's)
    (r"\bpaint\b[^?]*\boff (?:of )?(?:my |your |the )?(?:hands?|skin|arms?|fingers?|face)\b|\b(?:hands?|skin)\b[^?]*\bpaint\b[^?]*\boff\b",
     "Paint off your hands: latex (water-based) comes off with warm soapy water while it's wet, and dried with a "
     "rub of cooking oil or baby oil, then soap. Oil-based: rub in vegetable oil or a dab of dish soap and sugar, then "
     "wash; avoid paint thinner on skin, or wash it off quickly after. Rub lotion on first next time, or wear gloves."),
    (r"\bpaint\w*\b[^?]*\bover (?:the |old )?wallpaper\b|\bwallpaper\b[^?]*\bpaint (?:over|on)\b",
     "Painting over wallpaper: better to strip it, since the water in latex paint can loosen the paste and bubble the "
     "seams. If it's tight to the wall and stripping would ruin the drywall: glue down any loose seams, prime with an "
     "oil-based or shellac primer (not water-based), skim the seams with joint compound and sand, then paint."),
    (r"\bhow long\b[^?]*\bpaint\b[^?]*\b(?:dry|cure|between coats|recoat)\b|\bpaint\b[^?]*\b(?:dry time|drying time|to dry)\b|"
     r"\bwhen (?:can|should) (?:i|we) (?:do the |put on the )?(?:second|next) coat\b",
     "Paint drying: latex is dry to the touch in about an hour and ready for a second coat in 2 to 4 hours; oil-based "
     "takes 6 to 8 hours to touch and 24 to recoat. Cold, damp or humid air slows it down. It takes weeks to fully cure "
     "(latex 2 to 4, oil about a week), so go gently on scrubbing and don't push furniture against it for a few days."),
    (r"^(?![^?]*\b(?:dog|cat|horse|hair|teeth|tooth|toilet|wire|grill|bottle|makeup|brake|carbon)\b)(?:[^?]*\bclean\w*\b[^?]*\b(?:paint ?)?(?:brushes|brush|rollers?)\b|"
     r"[^?]*\b(?:paint ?brushes?|paint rollers?)\b[^?]*\bclean\w*\b)",
     "Cleaning paint brushes: latex, rinse in warm water with a little dish soap, working the bristles with your "
     "fingers or a brush comb until it runs clear, then spin or shake it out and hang it or put it back in its keeper. "
     "Oil-based, mineral spirits in a jar, then soap and water. Never down a septic: rinse into a bucket and let the "
     "solids settle. Between coats the same day, wrap the brush or roller tight in plastic instead of washing."),
    (r"^(?![^?]*\b(?:tape|taping)\b)[^?]*\bpaint\w*\b[^?]*\b(?:trim|baseboards?|door frames?|window frames?|casing|molding|moulding)\b",  # tape: the cutting-in row's
     "Painting trim: clean it (a degreaser on kitchen trim), fill nail holes and caulk the gaps where it meets the "
     "wall, sand lightly, then two thin coats of semi-gloss with a good 2 in angled brush, in long strokes with the "
     "grain. Trim first, then walls, cutting in to the trim (or tape it if you'd rather). Glossy old oil-based trim "
     "needs a bonding primer before latex."),
    (r"\b(?:do|should) (?:i|we|you) (?:need|use) (?:a )?primer\b|\bwhen (?:do|should) (?:i|we|you) (?:use )?prime\w*\b|\bprimer before paint\w*\b",
     "Primer: yes for new drywall or bare wood, patched spots, stains (water, smoke, marker: a stain-blocking primer), "
     "glossy surfaces, going from oil to latex, and big color changes. Not needed repainting a clean, sound wall in a "
     "similar color: two coats of a paint-and-primer will do."),
    (r"\bpaint\w*\b[^?]*\bover (?:a )?dark\w*\b|\bcover\w*\b[^?]*\bdark (?:paint|colou?r|wall)\b",
     "Painting over a dark color: wash the wall, then one coat of a good primer, tinted gray (or toward the new "
     "color), then two coats of the new paint. Without primer, a light color over dark can take three or four coats."),
    (r"\bpaint\w*\b[^?]*\b(?:kitchen )?cabinets?\b",
     "Painting cabinets: take the doors and drawer fronts off (label them and the hinges), degrease everything "
     "(TSP substitute or a degreaser), scuff-sand with 220 grit, wipe clean, then a bonding primer. Two thin coats of "
     "a cabinet enamel (urethane-modified alkyd or acrylic), lightly sanded between, sprayed or with a fine foam roller "
     "and good brush. Let it cure a week or more before heavy use."),
    (r"\bpaint\w*\b[^?]*\btrim\b[^?]*\bwithout (?:painter'?s )?tape\b|\bcut\w* in\b[^?]*\b(?:trim|paint|edge|ceiling)\b",
     "Cutting in without tape: a good 2 to 2.5 in angled brush, loaded only on the bottom third, tapped not wiped. "
     "Start a little away from the edge, then draw the brush slowly along it, letting the bristles fan to the line. "
     "Work in short sections, keep a wet edge, and keep a damp rag for slips. Steady hands and a good brush beat tape."),
    (r"\bpaint\w*\b[^?]*\b(?:outside|exterior)\b[^?]*\b(?:house|home|siding)\b|\bpaint\w*\b[^?]*\b(?:my |the )?(?:house'?s )?siding\b",
     "Painting a house's outside: wash it (a garden sprayer and house wash, or a gentle pressure washer), let it dry, "
     "scrape loose paint, sand edges, test for lead first on an older house, fix rot, caulk gaps, prime bare wood, then "
     "two coats of 100 percent acrylic exterior paint. Work from top to bottom, in the shade, between 50 and 90 F, "
     "with no rain due for a day. Ladders on firm, level ground; stay off ladders in wind."),
    (r"\bstrip\w*\b[^?]*\b(?:old )?paint\b[^?]*\b(?:house|wall|siding|trim|door|window)\b|\bstrip\w* (?:old )?paint\b(?![^?]*\b(?:furniture|table|chair|dresser)\b)",
     lambda context: ("Stripping old house paint: " + _lead_paint(context)
                      + " Without lead: scrape loose paint, then a chemical stripper (a slower, safer citrus or "
                        "soy kind), an infrared or carefully used heat gun, or sanding with dust collection.")),
    (r"\blead (?:based )?paint\b",
     _lead_paint),
    (r"\b(?:install|lay|put down)\w*\b[^?]*\b(?:laminate|vinyl plank|lvp|luxury vinyl|floating floor)\w*\b",
     "Laying laminate or vinyl plank: the floor flat within about 3/16 in over 10 ft, clean and dry; acclimate the "
     "boxes for 48 hours. Underlayment (unless the planks have it) and a vapor barrier over concrete. Start along the "
     "longest straight wall with a 1/4 to 3/8 in gap at every wall (spacers), click the rows together, staggering the "
     "end joints at least 6 to 12 in. Undercut the door jambs, and baseboard or quarter round covers the gap. Vinyl "
     "plank is waterproof (kitchens, baths, basements); laminate isn't."),
    (r"\brefinish\w*\b[^?]*\b(?:hardwood|wood) floors?\b|\bsand\w*\b[^?]*\b(?:hardwood|wood) floors?\b",
     "Refinishing hardwood floors: a dull but sound finish just needs a screen and recoat (buff, vacuum, one coat). "
     "Deep scratches or bare wood: sand with a rented drum or orbital sander, 36 or 40 grit, then 60, then 100, with "
     "the grain, keeping the drum moving; an edger for the sides. Vacuum and tack, stain if you like, then three "
     "coats of polyurethane (water-based dries fast and stays clear). Check the wood's thickness first: an engineered "
     "floor may take only one sanding."),
    (r"\bhow (?:do|can|should) (?:i|we|you) (?:lay|install|set|put down) (?:floor |wall )?tiles?\b|\btile (?:a|the) (?:floor|wall)\b",
     "Laying tile: a solid, flat base (cement board screwed down on a floor, an uncoupling membrane over concrete). "
     "Dry-lay a line from the room's center so the edge cuts are at least half a tile. Spread thinset with the notched "
     "trowel the tile calls for, comb it in one direction, set the tile with a little twist, and use spacers; check "
     "it's level as you go. Let it set a day, grout (sanded for gaps over 1/8 in), wipe the haze with a damp sponge, "
     "and seal cement grout after a few days."),
    (r"\b(?:install|put up|tile)\w*\b[^?]*\bbacksplash\b|\bbacksplash\b[^?]*\b(?:install|tile|put up)\b",
     "A tile backsplash: power off and outlet covers off (outlet box extenders bring the outlets out to the tile). "
     "Clean and scuff the wall, mark a level line (don't trust the countertop), and start from the center or a "
     "focal point. Mastic or thinset with a small notched trowel, spacers, and a 1/8 in gap at the counter left for "
     "caulk, not grout. Grout after a day, then caulk the counter joint and the corners."),
    (r"\b(?:install|put up|put on|nail)\w*\b[^?]*\bbaseboards?\b",
     "Installing baseboard: find and mark the studs; measure each wall. Inside corners coped (cut the profile with a "
     "coping saw to fit over the other piece) or mitered at 45; outside corners mitered at 45. Long walls joined with "
     "a scarf joint over a stud. Nail with 2 in finish nails into the studs and the bottom plate, fill the holes, caulk "
     "the top edge, and paint."),
    (r"\bhang\w* (?:a |an |the )?(?:new )?(?:interior |exterior |prehung |pre-hung )?door\b|\binstall\w* (?:a |an )?(?:new )?(?:interior |prehung |pre-hung )door\b",
     "Hanging a door: a prehung door is easiest. Check the rough opening (about 2 in wider and 2.5 in taller than the "
     "door). Set it in, shim behind the hinges first so the hinge side is plumb, nail through the shims, then shim the "
     "latch side for an even 1/8 in gap all round. Check it opens and closes, put one long screw through a top hinge "
     "into the stud, then trim off the shims and put up the casing."),
    (r"\b(?:install|put up|cut|hang)\w*\b[^?]*\bcrown mou?lding\b",
     "Crown molding: cut it upside down and backwards on a miter saw (the saw's table is the ceiling, its fence the "
     "wall), with the spring angle held by a stop block, or use compound settings; cope the inside corners. Find the "
     "studs and ceiling joists; nail into both (a nailer, 2 in brads), glue the outside corners, then fill, caulk and "
     "paint. Practice on scraps first."),
    # sweep 474: which drywall anchor (the model's)
    (r"\b(?:what|which|best)\b[^?]*\b(?:size |kind of |type of )?(?:drywall |wall |plastic )?anchors?\b[^?]*\b(?:drywall|sheetrock|plaster|wall)\b|"
     r"\b(?:what|which)\b[^?]*\bdrywall anchors?\b",
     "Drywall anchors by weight, in 1/2 in drywall: a plastic expansion anchor holds about 5 to 10 lb (a small picture; "
     "match it to the screw size on its package, usually #6 or #8, and drill the hole it names); a threaded "
     "self-drilling anchor about 25 to 50 lb; a molly bolt about 25 to 50 lb; a toggle or snap toggle 50 lb or more. "
     "Anything heavy or pulled outward (a TV mount, a grab bar, a shelf of books) goes into a stud. In plaster, drill "
     "first and use toggles or plastic anchors made for plaster."),
    # sweep 508: an anchor that won't hold, and nails that bend (the model's)
    (r"^(?![^?]*\b(?:anchor bolts?|concrete|boat|ship|kayak|canoe|tent|hoop ?house|greenhouse)\b)[^?]*?\b(?:wall |drywall |plastic )?anchors?\b[^?]*\b(?:won'?t hold|doesn'?t hold|keeps? (?:pulling|coming|spinning) "
     r"(?:out|loose)|pulled out|spins?|spinning)\b",
     "A wall anchor that won't hold: the hole is too big, or the anchor's too small for the load. Pull it out and "
     "step up: a threaded self-drilling anchor, or a toggle bolt, which grips the back of the drywall and holds 50 lb "
     "or more. For a hole now too big for anything, patch it and move over an inch. A plastic anchor that spins needs "
     "a snug hole drilled at the size on its package. Anything heavy or pulled on goes into a stud."),
    (r"\bnails?\b[^?]*\b(?:keeps? bending|bend\w*|bent over|folding over)\b(?![^?]*\b(?:roof|shingle|nail gun|toe ?nail|fingernail)\b)",
     "Nails that keep bending: hit squarely, with the hammer's face flat to the nail head, and let the hammer's "
     "weight do it from the elbow rather than the wrist. Hold the hammer near the end of the handle. A bigger or "
     "thicker nail for hardwood, or drill a small pilot hole (a little thinner than the nail) in oak, near an end, or "
     "in old dry lumber; rubbing the tip on wax or soap helps. Pull a bent one with the claw over a scrap block."),
    # sweep 586: a picture hung level (it went to the model); a heavy one keeps the row after
    (r"^(?![^?]*\bheavy\b)[^?]*\bhang\w*\b (?:a |my |the |some )?(?:pictures?|frames?|photos?|paintings?|art)\b[^?]*\b(?:level|straight|even)\b",
     "Hanging a picture level: the middle of it about 57 in off the floor (eye level; a little lower over a couch, "
     "about 8 to 10 in above its back). Pull the wire taut to its peak and measure from there to the top of the frame: "
     "the nail goes that far below where the top should be. Two nails or hooks a few inches apart, marked with a level "
     "on painter's tape, keep it from tipping; a picture hook goes in at its own angle. A bit of putty or a bumper on "
     "the bottom corners stops it sliding crooked."),
    (r"\bhang\w*\b[^?]*\bheavy (?:mirror|picture|art|frame|tv|shelf)\b",
     "Hanging something heavy: into a stud with wood screws when you can. Between studs in drywall: toggle bolts "
     "(snap toggles hold 50 lb or more each in 1/2 in drywall); never plastic anchors for weight. A French cleat (two "
     "45-degree strips) spreads a mirror's weight and keeps it level. Use two points, check the mirror's own hanging "
     "hardware, and keep heavy mirrors off the wall above a bed."),
    (r"\bhang\w*\b[^?]*\bshel(?:f|ves)\b|\b(?:put up|install)\w*\b[^?]*\bshel(?:f|ves)\b",
     "Hanging shelves: find the studs, and screw the brackets or standards into them with 2.5 in screws, level. "
     "Floating shelves need a bracket screwed to at least two studs. Between studs, snap toggles for light loads "
     "only. Books weigh a lot: span no more than about 32 in for 3/4 in plywood or pine before it sags."),
    (r"\binsulat\w*\b[^?]*\bbasement (?:walls?|foundation)\b|\binsulat\w* (?:my |the |our |a )basement\s*[?.!]*$",  # the whole basement: sweep 456
     "Insulating a basement wall: fix water first (gutters, grading); a wet wall rots anything you put on it. Then "
     "rigid foam board (XPS or foil-faced polyiso, 1 to 2 in) glued tight to the concrete with the seams taped (it's "
     "the vapor barrier too), then a stud wall in front, with no plastic sheeting. Never fiberglass straight against "
     "the concrete: it traps moisture and molds."),
    (r"\breplac\w* (?:a |an |the |my |old |that )?windows?\b(?! (?:screens?|glass|panes?|seals?|latch\w*|cranks?|locks?|sills?|well))|\binstall\w*\b[^?]*\b(?:new |replacement )windows?\b",
     "Replacing a window: an insert (replacement) window fits inside the old frame if it's sound: measure the "
     "opening's width and height in three places and order to the smallest. Take out the old sash and stops, set the "
     "new one in on shims, level and plumb, screw it through the side jambs, fill the gap with low-expansion foam, "
     "and caulk outside. A rotted frame needs a full new-construction window, flashed into the wall's weather barrier."),
    (r"\bpopcorn ceiling\b|\bacoustic ceiling\b|\bcottage cheese ceiling\b",
     "A popcorn ceiling: test it for asbestos first (common in ceilings sprayed before the mid-1980s; send a sample to "
     "a lab). If it's clear: plastic over everything, spray a small area with water, wait 15 minutes and scrape with a "
     "wide knife, then skim coat, prime and paint. If it has asbestos: leave it, or paint over it, or hire an "
     "abatement contractor. A small patch: popcorn patch in a can."),
    (r"\b(?:remov|strip|take off|get off)\w*\b[^?]*\bwallpaper\b",
     "Removing wallpaper: try peeling a corner (strippable kinds come off dry). Otherwise score it with a scoring "
     "tool, soak it with hot water and a little fabric softener or a wallpaper remover (or a steamer), wait 15 "
     "minutes, and scrape gently with a wide knife. Wash off all the old paste, let it dry, then prime before painting."),
)


WIRING = (
    (r"\binstall\w*\b[^?]*\bgfci\b|\b(?:put in|replace|wire)\w*\b[^?]*\bgfci (?:outlet|receptacle)\b",
     "Installing a GFCI outlet: breaker off and tested dead. Find which cable brings power in (the line: test it with "
     "the breaker on, carefully, then off again) and put it on the GFCI's LINE terminals (black to brass, white to "
     "silver, bare to green). Wires going on to other outlets go on LOAD, and those outlets get GFCI protection too; "
     "with nothing on LOAD, leave its tape on. Power on, press TEST then RESET. Needed in kitchens, baths, garages, "
     "outdoors, basements and barns."),
    # sweep 526: a bigger bulb than the fixture's rating (the model's)
    (r"\b\d{2,3}[- ]?(?:watt|w)\b[^?]*\b(?:bulb|light)\b[^?]*\b(?:in|into)\b[^?]*\b\d{2,3}[- ]?(?:watt|w)\b[^?]*\b(?:fixture|lamp|socket|light)\b|"
     r"\b(?:bigger|higher|stronger) (?:watt(?:age)?|bulb)\b[^?]*\b(?:than|in)\b[^?]*\b(?:fixture|lamp|socket)\b|\bover (?:the )?(?:fixture'?s?|lamp'?s?) (?:wattage|rating)\b",
     "A fixture's watt rating is about heat: an old incandescent bulb over it can scorch the socket and the wires, a "
     "fire risk, so not a 100 watt incandescent in a 60 watt fixture. An LED is fine: a \"100 watt equivalent\" LED "
     "draws about 13 to 16 watts, well under 60, so it's the bulb's real watts on its base or box that count. In a "
     "closed globe use an LED rated for enclosed fixtures."),
    (r"\bthree[- ]way switch\w*\b|\b3[- ]way switch\w*\b",
     "Wiring a three-way switch (two switches for one light): breaker off and tested dead. Each three-way switch has a "
     "dark COMMON screw and two lighter TRAVELER screws. At the first switch, the incoming hot goes on COMMON; at the "
     "second, the wire to the light goes on COMMON; the two travelers (usually the red and black of a 3-wire cable) "
     "join the traveler screws of both switches. Whites join through to the light, grounds to every switch. Before "
     "taking an old one off, tape-label which wire was on COMMON."),
    (r"\bdimmer\b",
     "Installing a dimmer switch: breaker off and tested dead. Buy a dimmer rated for the bulbs (LED-compatible for "
     "LEDs) and the watts, single-pole or three-way to match. Take the old switch out, connect the dimmer's wires to "
     "the same wires (for single-pole, either black lead to either black wire; the dimmer's green to ground; a neutral "
     "lead, if it has one, to the white bundle), with wire nuts. Fold the wires in, screw it in, power on and test."),
    (r"\b240[- ]?(?:v|volt)\w*\b[^?]*\b(?:outlet|receptacle|circuit)\b|\b(?:outlet|receptacle)\b[^?]*\b240[- ]?(?:v|volt)\w*\b",
     "A 240 V outlet (a dryer, welder, range or shop tool) needs a double-pole breaker and wire sized for its amps "
     "(30 A on 10 gauge, 50 A on 6), and the receptacle type that matches the plug (a NEMA number like 6-50 or 14-30). "
     "Two hots go on the brass screws, ground to green, and a neutral only on a 4-wire 14- receptacle. It's a fatal "
     "voltage and a fire risk if undersized: in most places it needs a permit, and an electrician is the safe choice."),
    (r"\b(?:run|add|install)\w*\b[^?]*\bnew circuit\b|\bnew circuit\b[^?]*\b(?:run|add|install)\w*\b",
     "Running a new circuit: a permit in most places and the panel's main off (the service wires above it stay live). "
     "Breaker sized to the wire (15 A on 14 gauge, 20 A on 12), AFCI or GFCI where code asks, cable stapled within 8 "
     "in of each box and every 4.5 ft, boxes big enough for the wires in them. Hot to the breaker, white to the neutral "
     "bar, bare to ground. If you haven't worked in a panel before, this is an electrician's job."),
    (r"\bhow deep\b[^?]*\b(?:bury|burie|wire|cable|conduit)\w*\b|\bbury\w*\b[^?]*\b(?:wire|cable|conduit)\b[^?]*\bdeep\b",
     _bury_depth),
    (r"\b(?:what|which)\b[^?]*\b(?:wire|cable)\b[^?]*\b(?:underground|buried|bury)\b|\bunderground (?:wire|cable)\b",
     "Wire for underground: UF-B cable, rated for direct burial, buried 24 in; or THWN wire pulled through gray PVC "
     "electrical conduit (18 in deep), easier to replace later and better protected. Never ordinary indoor NM (Romex) "
     "underground, even in conduit: conduit fills with water. Bring it up in conduit where it leaves the ground."),
    (r"\binstall\w*\b[^?]*\b(?:outdoor|outside|landscape|porch|yard) light\w*\b",
     "Installing outdoor lighting: fixtures rated for wet locations, on a GFCI-protected circuit, in a weatherproof box "
     "sealed around the edge (caulk the top and sides, leave the bottom open to drain). Low-voltage landscape lights "
     "are the easy way: a transformer plugged into an outdoor outlet and cable laid shallow. Line voltage runs need "
     "buried cable at code depth."),
    (r"\bmotion (?:sensor|detector|activated) light\w*\b",
     "Installing a motion sensor light: breaker off and tested dead, the old fixture off, the new one's black to black, "
     "white to white, ground to ground, on a sealed weatherproof box. Aim the sensor across the path people walk (it "
     "senses side-to-side best), set the timer and range, and test at dusk. Solar motion lights need no wiring."),
    (r"\bdoorbell\b",
     "Installing a doorbell: the wired kind runs on 10 to 24 V from a small transformer (often near the panel or the "
     "chime). Breaker off to change the transformer; the button and chime wires are low voltage. Button wires to the "
     "chime's FRONT and TRANS terminals; a video doorbell needs the transformer's voltage it asks for (often 16 to 24 V). "
     "Or a battery wireless doorbell: no wiring."),
    (r"\bpermit\b[^?]*\belectric\w*\b|\belectric\w*\b[^?]*\bpermit\b",
     "An electrical permit: most places need one for new circuits, a panel or subpanel, a service change, wiring a "
     "new building or addition, and often a generator hookup; replacing a switch, outlet or light like for like usually "
     "doesn't. Rules differ by county: call the building department. Unpermitted work can void insurance."),
    (r"\b(?:call|hire|need)\w*\b[^?]*\belectrician\b",
     "Call an electrician for: a panel, service or subpanel, new circuits, aluminum wiring, a burning smell, scorched "
     "or warm outlets, breakers that trip as soon as they're reset, anything after water got in, a generator hookup, "
     "or any job you'd have to guess at. Electricity kills and starts fires; a guess isn't worth it."),
)

# the house's wiring, a second round (an electrical sweep, 2026-12-11: each went to the model), after PLUMBING and
# before RULES: what a part is and when to call, never wiring past what a homeowner may do
DEAD = "Breaker off, and test the wires dead with a non-contact tester (check the tester on a live outlet first)."
_DEAD = "the breaker off and the wires tested dead with a non-contact tester (checked first on a live outlet)."  # after a colon
ELECTRIC = (
    (r"^(?![^?]*\b(?:reset\w*|won'?t|tripp\w*|keeps?|no power)\b)[^?]*(?:\bwhat(?:'s| is| are)\b[^?]*\b(?:gfci|gfi|ground[- ]fault)\b|"
     r"\bwhere\b[^?]*\b(?:gfci|gfi)\b|\b(?:gfci|gfi)\b[^?]*\b(?:required|needed|need)\b)",
     "A GFCI (ground-fault) outlet or breaker cuts the power in a split second when current leaks to ground, through "
     "water or a person, which stops a deadly shock. The US code wants them in bathrooms, kitchens (all counter "
     "outlets), laundry areas, garages, unfinished basements and crawl spaces, outdoors, and within 6 ft of any sink. "
     "One GFCI protects the outlets wired after it (marked \"GFCI protected\"). Press TEST monthly; it should click "
     "off, then RESET."),
    (r"\bafci\b|\barc[- ]fault\b",
     "An AFCI (arc-fault) breaker senses the crackling arcs of a damaged cord, a loose connection or a nail through "
     "a wire, and cuts power before they start a fire. The US code wants them on most living-area circuits in new "
     "work (bedrooms, living rooms, kitchens, laundry). A dual-function breaker does both AFCI and GFCI. If one trips "
     "often, unplug things on that circuit one at a time to find a bad cord or device; if it still trips with nothing "
     "plugged in, call an electrician."),
    (r"\b(?:lights?|power)\b[^?]*\bflicker\w*\b|\bflicker\w*\b[^?]*\blights?\b",
     "Flickering lights: one fixture is usually a loose bulb, a bulb near its end, or an LED on a dimmer not made for "
     "it. Lights dimming when a big appliance starts is common and small. But flickering in several rooms, lights that "
     "go bright and dim, or flickering with a buzz, warmth or burning smell is a loose connection or a failing neutral "
     "(at the panel or the utility's line): turn off what you can and call an electrician, or the power company for "
     "the whole house, today. Those start fires."),
    (r"\b20[- ]?amp\b[^?]*\b(?:outlet|receptacle)\b[^?]*\b15[- ]?amp\b|\b15[- ]?amp\b[^?]*\b20[- ]?amp\b",
     "A 20 A outlet (the one with a sideways T slot) belongs only on a 20 A circuit with 12 gauge wire. On a 15 A circuit "
     "with 14 gauge wire, use 15 A outlets; putting a 20 A one there invites a 20 A load the wire can't carry. 15 A "
     "outlets on a 20 A circuit are allowed when there's more than one. Check the breaker and the wire's gauge (printed "
     "on the cable) before choosing."),
    (r"\bhow many\b[^?]*\b(?:outlets|receptacles|lights)\b[^?]*\bcircuit\b",
     "Outlets on a circuit: the US code sets no number for houses, but a common rule is about 8 to 10 on a 15 A circuit "
     "and 10 to 13 on a 20 A, by load: plan on 80% of the breaker's rating for steady use (about 1,440 W on 15 A, "
     "1,920 W on 20 A). Kitchens need two 20 A counter circuits, and a bathroom, laundry or garage its own 20 A. Big "
     "loads (a microwave, space heater, freezer) are best on their own."),
    (r"\b(?:light|fixture)\b[^?]*\bto (?:a )?(?:ceiling )?fan\b|\breplac\w*\b[^?]*\blight\b[^?]*\bwith (?:a )?(?:ceiling )?fan\b",
     "Changing a ceiling light to a fan: the box is what matters. An ordinary light box can't hold a fan's weight and "
     "wobble; it must be marked for fan support and fixed to a joist or a brace (a retrofit fan brace slips through the "
     "hole and expands between joists). " + DEAD + " Then hang the fan's bracket, match the wires (black to black, white "
     "to white, ground to green or bare), and balance the blades. A fan with a light on one switch is fine; separate "
     "control needs a second hot wire or a remote kit."),
    (r"\bhot[- ](?:and[- ])?neutral (?:reverse\w*|swapp\w*)\b|\breverse(?:d)? polarity\b|\b(?:test|check)\w*\b[^?]*\b(?:outlets?|"
     r"receptacles?)\b|\boutlet tester\b",
     "Testing an outlet: a plug-in outlet tester (a few dollars) lights a pattern for each fault. \"Hot/neutral "
     "reverse\" (reversed polarity) means the black and white wires are swapped at that outlet or upstream: lamps "
     "then have a live socket shell. \"Open ground\" means no ground. To fix one: " + _DEAD + " Black goes on the brass "
     "screw, "
     "white on silver, bare or green on the green screw. If the outlet is wired right, the fault is upstream: an "
     "electrician."),
    (r"\b(?:non[- ]?contact|voltage) (?:voltage )?(?:tester|pen|detector)\b|\bmultimeter\b",
     "A non-contact voltage tester (a pen that beeps near a live wire): check it first on an outlet you know is live, "
     "then hold its tip to each wire, the outlet's slots or a cord; it beeps or lights when there's voltage. A silent "
     "pen can mean a dead battery, so test it again on a live outlet afterward. It says live, not safe: wiring is "
     "treated live until the breaker's off and it's tested. A multimeter set to AC volts reads the voltage itself "
     "(about 120 between the slots), probes held by their grips."),
    (r"\bwhat(?:'s| is| are)\b[^?]*\b(?:ground(?:ing)? wires?|grounding)\b|\b(?:two|2)[- ]prong(?:ed)? outlets?\b|\bungrounded\b",
     "The ground wire (bare or green) gives stray current a safe path back to the panel, tripping the breaker instead "
     "of shocking someone. Two-prong outlets mean an older ungrounded circuit. Don't just fit a three-prong outlet "
     "(that's a false ground). The fixes: run a new grounded circuit, add a ground wire where the code allows, or "
     "replace the outlet with a GFCI marked \"No equipment ground,\" which protects people though not electronics. A "
     "surge strip won't work properly without a ground."),
    (r"\b(?:add|install|put in)\w*\b[^?]*\b(?:an? )?(?:new |extra )?(?:outlets?|receptacles?)\b",
     "Adding an outlet: the easiest is to extend from an existing outlet on the same wall that's at the end of its "
     "run, if the circuit has room for the load. " + DEAD + " Cut an old-work box in, fish 14 gauge cable on a 15 A "
     "circuit (12 on 20 A), connect it at the old outlet, and wire the new one. Kitchens, baths and outdoors need GFCI "
     "and a new circuit from the panel is an electrician's job; most places want a permit."),
    (r"\bsub[- ]?panels?\b|\b(?:run|bring|get)\w*\b[^?]*\b(?:power|electric\w*)\b[^?]*\b(?:shed|barn|workshop|outbuilding|"
     r"garage)\b",
     "Power to a shed or a subpanel: a buried feeder in conduit (18 in deep in rigid conduit or 24 in for direct-burial "
     "cable in the US, call 811 first), a GFCI on the circuit, and at the outbuilding its own disconnect, with a subpanel "
     "for more than one circuit and its own ground rod (neutral and ground kept separate in a subpanel). Size the wire "
     "for the load and the distance. It needs a permit and an inspection, and an electrician for the panel work."),
    (r"\blabel\w*\b[^?]*\b(?:breaker|panel|circuits?)\b|\b(?:breaker|panel)\b[^?]*\blabel\w*\b",
     "Labeling a breaker panel: with a helper and a phone, or a plug-in circuit tracer, switch off one breaker at a "
     "time and walk the house noting every outlet, light and appliance that went off (don't forget outdoor outlets, the "
     "furnace and the well pump). Write clear room names (\"Kitchen counter left\", not \"Misc\") on the panel's "
     "directory, and keep a copy in a phone note."),
    (r"\bextension cords?\b[^?]*\b(?:permanent\w*|all the time|long[- ]term|safe|under (?:a )?rugs?)\b",
     "Extension cords are for temporary use only: never as permanent wiring, under rugs or through walls, doors or "
     "windows, or daisy-chained. Use one rated above what's plugged in (12 or 14 gauge for heaters, tools and "
     "appliances), unroll it fully, and keep outdoor ones rated for outdoors. Needing one daily means you need an "
     "outlet there; a space heater or fridge plugs straight into the wall."),
    (r"\bsurge (?:protector|suppressor|strip)s?\b|\bwhole[- ]house surge\b",
     "A surge protector absorbs voltage spikes from lightning or the grid before they reach electronics. A power strip "
     "isn't one unless it says so with a joule rating (1,000 or more for computers and TVs) and a UL 1449 listing; "
     "replace it after a big hit or every few years. A whole-house surge protector at the panel (installed by an "
     "electrician) guards the furnace, well pump and appliances; use both, since neither stops a direct lightning "
     "strike."),
    (r"\b(?:smoke|co|carbon monoxide) (?:alarms?|detectors?)\b[^?]*\b(?:install\w*|put|mount|place|where)\b|\b(?:install\w*|"
     r"where)\b[^?]*\bsmoke (?:alarms?|detectors?)\b",
     "Smoke alarms: one inside every bedroom, outside each sleeping area and on every level, basement included; on a "
     "ceiling at least 4 in from the wall, or high on a wall 4 to 12 in below the ceiling, and 10 ft from a stove (to "
     "stop nuisance alarms). Interconnected ones all sound together. Replace any alarm 10 years old (the date is on "
     "the back), test monthly, and add a carbon monoxide alarm near the bedrooms if anything burns fuel. Hard-wired "
     "ones: " + _DEAD),
    (r"\b(?:smoke|co|carbon monoxide) (?:alarms?|detectors?)\b[^?]*\b(?:chirp\w*|beep\w*)\b|\b(?:chirp\w*|beep\w*)\b[^?]*\bsmoke\b",
     "A smoke alarm chirping every minute or so is a low battery: replace it (even hard-wired ones have a backup), then "
     "hold the test button. Still chirping: it's at the end of its life (10 years) and must be replaced, or dust "
     "inside needs blowing out. A continuous alarm with no smoke can be steam or dust; a carbon monoxide alarm "
     "sounding steadily means get everyone out and call your emergency number from outside."),
    (r"\bjunction box\w*\b|\bwhat(?:'s| is) (?:an? )?(?:electrical )?box\b",
     "A junction box is a closed metal or plastic box where wires are joined, so a loose connection's heat or spark "
     "stays inside. Every splice must be in one, with its cover on and reachable (never buried in a wall or ceiling), "
     "the cable clamped where it enters, and no more wires than the box is rated for."),
    (r"\b(?:loose|wobbly|sagging)\b[^?]*\b(?:outlets?|receptacles?|switch(?:es)?)\b|\b(?:outlets?|receptacles?)\b[^?]*\b(?:loose|"
     r"wobbl\w*|falls? out)\b",
     "A loose outlet: " + _DEAD + " Take the cover off, and if the box sits too deep, add plastic outlet spacers behind "
     "the mounting ears until it's flush, then tighten. Check the wires on the screws are tight; if the box itself is "
     "loose, fit a box support or replace it with an old-work box. An outlet that won't hold a plug is worn: replace "
     "it."),
    (r"\bknob[- ](?:and|&)[- ]tube\b",
     "Knob-and-tube wiring (porcelain knobs and tubes, cloth-covered wires, before about 1940) has no ground, its "
     "insulation turns brittle, and it was meant to shed heat in open air, so buried in insulation it can overheat. "
     "Many insurers won't cover it. Don't add to it or bury it; have an electrician inspect it and plan to replace "
     "it, starting with the busiest circuits."),
)

# The kitchen and laundry appliances (an appliance sweep, 2026-12-13: 24 of 40 went to the model): a dishwasher that
# won't drain, leaves dishes dirty or a white film, and its filter; a washer that won't spin, smells, shakes or needs
# leveling, and repair or replace; a slow or squeaking dryer and its belt; a freezer frosting up or to defrost,
# fridge coils, a leak, its water filter and ice maker; an oven that won't heat, a gas burner that won't light, a
# microwave that won't heat, a range hood filter, a dehumidifier that stops, and how long appliances last. Checked
# before the exclusion (which keeps a fridge's or oven's words off the house's rows); a fridge or freezer warm or
# noisy is core/home_trouble's, first.
APPLIANCES = (
    # a forty-fourth mixed sweep, 2026-12-15: kitchen and laundry appliances said as they are
    (r"\bdryer\b[^?]*\b(?:too hot|really hot|very hot|so hot|overheat\w*|hot to the touch)\b",
     "A dryer running too hot: stop it and unplug it, because heat with nowhere to go is how dryer fires start. Clean "
     "the lint screen, then the vent duct and the outside flap: lint packed in the duct is the usual cause, and a "
     "crushed foil or plastic duct behind the dryer does it too (rigid or semi-rigid metal is safer). If it's still "
     "hot with a clear vent, a stuck thermostat or a failed high-limit fuse needs a repair person. A burning smell: "
     "unplug it and don't use it until it's checked."),
    (r"\bfreezer\b[^?]*\b(?:too cold|freezing everything|so cold)\b|\b(?:fridge|refrigerator)\b[^?]*\b(?:too cold|freezing (?:the |my )?(?:food|milk|lettuce|vegetables|everything))\b",
     "A fridge or freezer too cold: check the dial first (a fridge should be about 37 F, a freezer 0 F; put a "
     "thermometer in a glass of water on the middle shelf). Food freezing at the back of a fridge means it's packed "
     "against the cold air vent: move it forward. A freezer far below zero with the dial right, or a fridge freezing "
     "everything, is a stuck thermostat or damper, worth a repair call."),
    (r"\b(?:range ?hood|vent ?hood|stove ?hood|exhaust fan|kitchen fan)\b[^?]*\b(?:isn'?t|not|doesn'?t|won'?t|barely) (?:pulling|drawing|venting|sucking|working well)\b|\b(?:range ?hood|vent ?hood)\b[^?]*\bweak\b",
     "A range hood that isn't pulling: clean or replace the grease filters first (soak metal ones in hot water and "
     "dish soap), run it on high for a few minutes before you start cooking, and check the outside flap opens (it can "
     "stick with grease or a bird's nest). Many hoods only recirculate through a charcoal filter instead of venting "
     "outside: those need the filter changed and never pull smoke well."),
    (r"\bvacuum(?: cleaner)?\b[^?]*\b(?:lost (?:its )?suction|no suction|not sucking|won'?t (?:suck|pick up)|isn'?t (?:sucking|picking up)|weak suction)\b",
     "A vacuum that lost suction, in order: empty the bin or change the bag (they lose suction well before full), "
     "clean or replace the filters, then unplug it and look for a clog in the hose, the wand and where the hose meets "
     "the floor head (a broom handle pushes it out). Cut hair and string off the brush roll and check its belt isn't "
     "broken or slipping."),
    (r"\bdehumidifier\b[^?]*\b(?:is |bucket is |tank is )?(?:full|full light)\b|\bdehumidifier\b[^?]*\b(?:keeps? )?(?:filling|fills) (?:up )?(?:fast|quickly|every day)\b",
     "A dehumidifier that's full: empty the bucket and push it all the way back in (it shuts off when the float or "
     "switch thinks it's full, so a bucket sitting a little out keeps the light on). Filling fast means a damp space: "
     "run a hose from its drain port to a floor drain or sump, or one with a pump to a sink, so it never needs "
     "emptying. A full light with an empty bucket is a stuck float: clean it."),
    (r"\b(?:toaster|blender|mixer|kettle|coffee maker|microwave|slow cooker|crock ?pot|air fryer|instant pot|food processor)\b[^?]*\b(?:won'?t|will not|doesn'?t|does not) (?:turn on|start|work|power on)\b|\b(?:toaster|blender|air fryer|slow cooker|crock ?pot)\b[^?]*\b(?:isn'?t|is not|stopped) working\b",
     "A small kitchen appliance that won't turn on: try it in another outlet, then press the reset on any GFCI outlet "
     "in the kitchen (one can cut power to several outlets) and check the breaker. Blenders and food processors won't "
     "run unless the jar or lid is locked fully in place. Many have a thermal cutout that resets after 20 to 30 "
     "minutes cool. A cord that's frayed, hot, or smells burnt: throw it out rather than fix it."),
    (r"\b(?:water )?softener\b[^?]*\b(?:full of water|full|brine tank (?:is )?full|salt (?:isn'?t|not) (?:going down|dissolving)|salt bridge)\b|\bbrine tank\b[^?]*\b(?:full|water)\b",
     "A water softener's salt tank full of water, or salt that won't go down: usually a salt bridge (a hard crust with"
     " an empty space under it): push a broom handle down through the salt to break it, and don't fill it more than "
     "half full. A tank full of water means it isn't drawing brine: check the brine line and the small screen or "
     "injector in the control head for grit, and that the drain line isn't kinked. Then run a manual regeneration."),
    (r"\bdishwasher\b[^?]*\b(?:not|isn'?t|won'?t|doesn'?t)\b[^?]*\bdrain\w*\b|\bwater\b[^?]*\bbottom of (?:the |my )?dishwasher\b",
     "A dishwasher that won't drain: unplug it or switch off its breaker. Take out the bottom rack, twist out the "
     "filter at the bottom and clean it (the usual cause), and clear anything in the sump. Check the drain hose isn't "
     "kinked, and run the garbage disposal (a new disposal's knockout plug, or a clog there, stops it draining). "
     "Still standing water: the drain pump may be jammed by glass or a seed; then a repair."),
    (r"\bdish(?:es)?\b[^?]*\b(?:still )?dirty\b[^?]*\bdishwasher\b|\bdishes\b[^?]*\b(?:aren'?t|are not|not) (?:getting |coming out )?clean\b|\bdishwasher\b[^?]*\b(?:not|isn'?t|doesn'?t) (?:clean\w*|wash\w*)\b",
     "A dishwasher leaving dishes dirty: clean the filter, then check the spray arms spin freely and their holes are "
     "clear (pick them out with a toothpick). Run the kitchen tap hot before starting it, don't block the arms with "
     "big pans, use fresh detergent (pods go stale in damp), and scrape but don't rinse (enzymes need something to "
     "work on). Run an empty hot cycle with a cup of white vinegar on the top rack monthly."),
    (r"\bclean\w*\b[^?]*\bdishwasher (?:filter|trap)\b|\bdishwasher filter\b",
     "Cleaning a dishwasher filter, once a month: pull out the bottom rack, twist the cylinder filter a quarter turn "
     "and lift it out with the flat mesh under it, rinse both under hot water with a soft brush and a drop of dish "
     "soap, and lock them back in until they click. Some older machines have a self-cleaning grinder instead."),
    (r"\bdishwasher\b[^?]*\b(?:white|cloudy|film|residue|spots)\b|\b(?:white|cloudy) (?:film|residue|spots)\b[^?]*\b(?:dishes|glasses)\b",
     "White film from a dishwasher: usually hard water. Fill the rinse aid, use a detergent with a hard-water "
     "additive or a booster like citric acid, and run an empty cycle with a cup of vinegar to clear the machine. A "
     "film that wipes off with vinegar is minerals; one that doesn't (etching) is soft water and too much detergent: "
     "use less."),
    (r"\b(?:washer|washing machine)\b[^?]*\b(?:not|isn'?t|won'?t|doesn'?t)\b[^?]*\bspin\w*\b"
     r"|\b(?:won'?t|doesn'?t|isn'?t)\b[^?]*\b(?:washer|washing machine)\b[^?]*\bspin\w*\b",  # "why won't my washer spin": sweep 609
     "A washer that won't spin: most often an unbalanced load (spread it out, or a heavy item alone) or water not "
     "draining: clean the pump filter (front-loaders, behind a small panel at the bottom front, with a towel down) and "
     "check the drain hose for a kink. A top-loader's lid switch must click when the lid shuts. Then the drive belt or "
     "motor coupler: a repair."),
    (r"\b(?:washer|washing machine)\b[^?]*\b(?:smell\w*|stink\w*|musty|mildew\w*|odou?r)\b"
     r"|\b(?:smell|stink|odou?r)\b[^?]{0,20}\bout of (?:my |the |our )?(?:washer|washing machine)\b",  # sweep 573
     "A smelly washer (front-loaders mostly): wipe the door gasket and the folds under it dry after each wash, and "
     "leave the door and detergent drawer open to dry. Clean the pump filter. Run a hot cleaning cycle monthly with "
     "washer cleaner or a cup of bleach (never mixed with vinegar). Use HE detergent, and less of it: too much leaves "
     "the residue mold grows on."),
    (r"\b(?:washer|washing machine)\b[^?]*\b(?:shak\w*|walk\w*|bang\w*|vibrat\w*|jump\w*)\b|\blevel\w*\b[^?]*\b(?:washer|washing machine)\b",
     "A washer shaking or walking: on a new one, the shipping bolts in the back must be out. Then level it: a level "
     "on top, front to back and side to side; turn the front feet's legs and tighten their lock nuts; tip it to let a "
     "top-loader's self-leveling back legs settle. Spread loads evenly, and an anti-vibration pad on a wood floor."),
    (r"\b(?:repair\w*\b[^?]*\breplac\w*|repair or replace)\b[^?]*\b(?:appliances?|washer|washing machine|dryer|"
     r"dishwasher|fridge|refrigerator|freezer|stove|range|oven|microwave)\b",
     "Repair or replace: a rule of thumb is to replace when the repair costs more than half the price of a new one, or "
     "when it's past about two-thirds of its usual life (washers and dryers 10 to 13 years, dishwashers about 10, "
     "fridges 12 to 15, ranges 15 or more). Cheap fixes (a belt, a pump filter, a door switch, a heating element) are "
     "worth doing yourself at any age."),
    (r"\bdryer\b[^?]*\b(?:taking|takes|take) (?:so |too )?long\b|\bdryer\b[^?]*\b(?:not drying|won'?t dry|doesn'?t dry)\b",
     "A dryer taking too long: almost always the vent. Clean the lint screen (wash it if it's waxy from dryer "
     "sheets), then the vent duct from the dryer to the outside wall: a lint-clogged vent is slow and a fire risk. "
     "Use rigid or semi-rigid metal duct, as short and straight as you can, never plastic foil. Check the outside flap "
     "opens when it runs. Still slow with a clear vent: the heating element or gas valve coils."),
    (r"\bdryer\b[^?]*\b(?:squeak\w*|squeal\w*|thump\w*|rumbl\w*|nois\w*)\b",
     "A squeaking dryer: unplug it. Usually worn drum rollers, the idler pulley or the drum's glides; a thump is a "
     "flat spot on a roller. Take the front or top off (the model's manual or a repair video), spin each roller by "
     "hand, and replace any that wobble or squeal; a kit with rollers, belt and idler is cheap."),
    (r"\b(?:replac\w*|change|fix)\b[^?]*\bdryer belt\b|\bdryer belt\b",
     "Replacing a dryer belt: unplug it (and shut the gas). Take the top or front panel off, reach under the drum to "
     "release the idler pulley, and lift the drum out or support it. Put the new belt round the drum ribbed side in, "
     "then loop it under the idler and around the motor pulley so it's tight. Turn the drum by hand to check before "
     "closing it up."),
    (r"\bfreezer\b[^?]*\b(?:frost\w*|ice build ?up|icing up|ice up)\b|\bdefrost\w*\b[^?]*\bfreezer\b|^(?![^?]*\b(?:meat|food|chicken|beef|pork|fish|bread|burn\w*|ice ?cream|packages?)\b)[^?]*\b(?:frost|ice)\b[^?]*\bin (?:the |my |our )?freezer\b",  # frost in the freezer: sweep 535
     "A freezer frosting up: the door seal (close it on a dollar bill; if it slides out easily, clean or replace the "
     "gasket), a door left ajar, or warm food going in. A frost-free one frosting at the back has a failed defrost "
     "heater or timer. To defrost: move the food to coolers, unplug it, prop the door open with towels and a pan "
     "underneath, a bowl of hot water inside to speed it, never a knife or a heat gun on the coils. Dry it, plug it "
     "in, and wait until it's 0 F again before reloading."),
    (r"\bclean\w*\b[^?]*\b(?:fridge|refrigerator|freezer|condenser) coils\b|\b(?:fridge|refrigerator) coils\b"
     r"|\bcoils (?:on|of|under|behind) (?:my |the |a |our )?(?:fridge|refrigerator|freezer)\b",
     "Cleaning fridge coils, once or twice a year (more with pets): unplug it. The coils are under the front (behind "
     "the kick plate) or on the back. Brush them with a long coil brush and vacuum the dust; clear the fan blades too. "
     "Clean coils let it cool with less running, and last longer."),
    (r"\b(?:fridge|refrigerator)\b[^?]*\b(?:leak\w*|water (?:under|on the floor|in the bottom|inside))\b|\bwater under (?:the |my )?(?:fridge|refrigerator)\b",
     "A fridge leaking water: inside on the bottom, the defrost drain at the back of the fridge or freezer is "
     "clogged: thaw it and flush it with warm water and a baster. Under it: the drain pan cracked or out of place, or "
     "the water line to the ice maker or dispenser leaking at the back (shut its valve). Tilting it slightly back "
     "(front legs up) helps the doors close and water drain."),
    (r"\b(?:change|replac\w*)\b[^?]*\b(?:fridge|refrigerator) (?:water )?filter\b|\b(?:fridge|refrigerator) water filter\b",
     "Changing a fridge water filter, about every 6 months: buy the one for your model (the number's on the old one "
     "or in the manual). Most twist a quarter turn out from inside the top right, the grille at the bottom, or the "
     "back; push the new one in and turn until it locks. Run 2 to 4 gallons through the dispenser to clear air and "
     "carbon dust, and reset the filter light."),
    (r"\bice maker\b[^?]*\b(?:not|isn'?t|won'?t|doesn'?t|stopped)\b",
     "An ice maker not working: the arm (or switch) must be down or on; the freezer at 0 to 5 F; check for a jam of "
     "ice at the outlet and break it out. Then the water: a kinked line behind the fridge, its valve shut, or a "
     "clogged filter (change it). A frozen fill tube: thaw it with a hair dryer on low. A new one takes a day to make "
     "ice; throw out the first few batches."),
    (r"\boven\b[^?]*\b(?:not|isn'?t|won'?t|doesn'?t)\b[^?]*\b(?:heat\w*|hot|bak\w*|work\w*)\b",
     "An oven not heating: electric, look at the bake element on the bottom: a break or a bubble means it's burnt "
     "out (unplug or breaker off, two screws, a new one pushes in); the broiler working but not bake points there too. "
     "Gas: a glow-bar igniter that glows but doesn't light the gas for over 90 seconds is weak and needs replacing. "
     "Check it isn't on a delay or Sabbath mode. A smell of gas: off, out, and call the gas company."),
    (r"\b(?:gas )?burner\b[^?]*\b(?:not|isn'?t|won'?t|doesn'?t)\b[^?]*\blight\w*\b|\b(?:won'?t|doesn'?t|not)\b[^?]*\b(?:gas |stove |stovetop )?burner\b[^?]*\blight\b|\bburner (?:keeps )?click\w*\b",
     "A gas burner that won't light: if you smell gas strongly, turn everything off, open windows, leave, and call "
     "the gas company from outside. Otherwise: let it cool, take the cap and grate off, make sure the cap sits "
     "flat, clean the burner ports and the igniter with a dry toothbrush and a pin (no water on the igniter), and dry "
     "it if it got wet (clicking without lighting is often damp). You can light it with a long match meanwhile."),
    # sweep 490: a dishwasher that won't start (the model's; here, past the appliance exclusion)
    (r"\bdishwasher\b[^?]*\b(?:won'?t (?:start|turn on|run|come on)|doesn'?t (?:start|turn on)|not (?:starting|turning on)|dead|no power)\b",
     "A dishwasher that won't start: latch the door firmly (a loose latch stops it), check for a child lock or "
     "control lock (often held 3 seconds), and that it isn't on delay start. Then power: the breaker, a GFCI under "
     "the sink, the switch by the sink if it has one. Some reset by cutting power for a minute at the breaker. Lights "
     "but no wash: the door switch or the control board, a repair call."),
    (r"\bmicrowave\b[^?]*\b(?:not|isn'?t|won'?t|doesn'?t)\b[^?]*\b(?:heat\w*|work\w*|warm\w*)\b|\bmicrowave\b[^?]*\bstopped (?:heat\w*|warm\w*|working)\b",  # stopped: sweep 490
     "A microwave that runs but won't heat: never open its case: the capacitor inside holds a lethal charge even "
     "unplugged. Check it isn't on a defrost or low power setting and the door shuts firmly (a door switch fault). "
     "Otherwise it's the magnetron or diode: for most over-the-counter microwaves, replacing it costs less than the "
     "repair."),
    (r"\bclean\w*\b[^?]*\b(?:range ?hood|hood|vent ?hood|exhaust fan) (?:filter|filters)\b|\brange hood filter\b",
     "Cleaning a range hood filter, monthly if you fry: pop it out, soak it in very hot water with a squirt of dish "
     "soap and a few spoonfuls of baking soda for 10 to 15 minutes, scrub with a soft brush, rinse and dry. Metal mesh "
     "and baffle filters can go in the dishwasher; charcoal filters can't be washed: replace them every 3 to 6 months."),
    (r"\bdehumidifier\b[^?]*\b(?:stop\w*|shut\w* off|turn\w* off|not work\w*|won'?t run|keeps)\b",
     "A dehumidifier that keeps stopping: the bucket's full or not seated (the float switch), it's reached the "
     "humidity you set (set 45 to 50 percent), or the coils froze: most stop below about 65 F, so in a cold basement "
     "pick one rated for low temperatures. Clean its filter, and give it space for air."),
    (r"\bhow long do (?:appliances|(?:a |my )?(?:washers?|dryers?|dishwashers?|fridges?|refrigerators?|freezers?|stoves?|ranges?|water heaters?)) (?:usually )?last\b",
     "How long appliances usually last: a fridge 12 to 15 years, a freezer about 15 to 20, a washer and dryer 10 to "
     "13, a dishwasher about 10, a range or oven 15 or more (gas a little longer), a microwave about 9, a tank water "
     "heater 8 to 12 (longer flushed yearly). Cleaning coils, vents and filters adds years."),
)


# The house's safety (a home safety sweep, 2026-12-13: 22 of 40 went to the model, a fire escape plan got a bushcraft
# lesson on making fire, security cameras got "there are no cameras", and a space heater's extension cord got a tool's
# cord gauge): smoke alarms' testing, places and life, fire extinguishers, an escape plan, a first aid kit, locks and
# doors, cameras, a sliding door, childproofing, a space heater's distance and cord, a flood, a hurricane, radon, the
# gas shutoff, stairs, bathroom slips, chemicals, and getting rid of paint and batteries. Checked before the
# exclusion. A fire, smoke, gas or carbon monoxide happening is the emergency floor's, before any of this.
SAFETY = (
    (r"\bhow often\b[^?]*\b(?:test|check)\b[^?]*\bsmoke (?:alarms?|detectors?)\b|\b(?:test|check)\w* (?:my |the )?smoke (?:alarms?|detectors?)\b",
     "Smoke alarms: press the test button once a month (it should sound loudly), change batteries once a year unless "
     "it's a sealed 10-year kind, vacuum the vents, and replace the whole alarm at 10 years old (the date is on the "
     "back). Interconnected alarms (one sounds, all sound) are worth it."),
    (r"\bwhere\b[^?]*\b(?:put|place|install|mount)\b[^?]*\bsmoke (?:alarms?|detectors?)\b|\bsmoke (?:alarms?|detectors?)\b[^?]*\bwhere\b",
     "Where smoke alarms go: inside every bedroom, outside each sleeping area (the hallway), and on every floor "
     "including the basement (at the bottom of the stairs). On the ceiling, or high on a wall within 12 in of it; not "
     "within 10 ft of the stove (false alarms), nor by a bathroom door, a window, a fan or a vent."),
    (r"\bhow long (?:do|does|will) (?:a |my |the )?smoke (?:alarms?|detectors?) last\b|\bwhen\b[^?]*\breplace\b[^?]*\bsmoke (?:alarms?|detectors?)\b",
     "Smoke alarms last about 10 years: replace the whole unit then (the date is on the back), whatever the battery. "
     "Carbon monoxide alarms last 5 to 10 years, by the maker. Many beep at the end of life with a pattern different "
     "from the low-battery chirp."),
    (r"\b(?:what|which) (?:kind|type|class) of (?:fire )?extinguisher\b|\bbest (?:fire )?extinguisher\b",
     "Fire extinguishers: an ABC dry chemical one (at least 2-A:10-B:C, about 5 lb) covers most of a house, one per "
     "floor, by an exit, plus one in the garage and the shop. For a kitchen, an ABC one near (not beside) the stove; "
     "for a deep fryer, a class K (class F in Europe and Australia). Never water on a grease or electrical fire."),
    (r"\bhow (?:do|can|should) (?:i|we|you) use (?:a |an |the )?(?:fire )?extinguisher\b",
     "Using a fire extinguisher: only on a small fire, with your exit behind you; if it's spreading, get out and "
     "call. PASS: Pull the pin, Aim at the base of the fire (not the flames), Squeeze the handle, Sweep side to side. "
     "Stand 6 to 8 ft back. Most empty in 10 to 20 seconds. When it's out, watch for it relighting, and get out if it "
     "doesn't go out."),
    (r"\bhow often\b[^?]*\b(?:check|inspect|replace)\b[^?]*\b(?:fire )?extinguishers?\b|\bextinguishers?\b[^?]*\b(?:expire|last)\b",
     "Checking a fire extinguisher, monthly: the gauge needle in the green, the pin and tamper seal in place, no dents, "
     "rust or a clogged nozzle. Turn a dry chemical one upside down and shake it a few times a year so the powder "
     "doesn't pack. Replace a disposable one after about 12 years or any use; rechargeable ones get serviced."),
    (r"\b(?:make|plan|have)\b[^?]*\b(?:fire )?escape plan\b|\bfire (?:escape|evacuation) plan\b",
     "A fire escape plan: draw the house, two ways out of every room (a door and a window; an escape ladder for "
     "upstairs bedrooms), a meeting place outside in front (a tree, a mailbox), and who helps whom (children, the "
     "elderly, pets last). Practice it twice a year, at night once, crawling low. Once out, stay out, and call your "
     "emergency number from outside."),
    (r"\bwhat (?:should|goes|do (?:i|we) need)\b[^?]*\b(?:home |house |family )?first aid kit\b|\bfirst aid kit\b[^?]*\b(?:what|list)\b",
     "A home first aid kit: adhesive bandages in sizes, gauze pads and rolls, medical tape, an elastic wrap, "
     "antiseptic wipes, an antibiotic ointment, tweezers, scissors, gloves, a thermometer, an instant cold pack, "
     "pain and fever reliever, an antihistamine, hydrocortisone cream, burn gel, a CPR face shield, a tourniquet, "
     "your own medicines and a list of them, and emergency numbers. Check the dates twice a year."),
    (r"\brekey\w*\b",
     "Rekeying a lock: buy a rekey kit for its brand (Kwikset, Schlage), with the right key. Take the cylinder out, "
     "push it out of its housing with the follower tool so the pins stay put, dump the old pins, put the new key in, "
     "and drop in the pins the kit's chart gives for its cuts until they're all flush with the top. Many Kwikset "
     "SmartKey locks rekey with just the tool and the new key. A locksmith does it for little."),
    (r"\binstall\w*\b[^?]*\bdeadbolt\b|\bput (?:in|on) (?:a )?deadbolt\b",
     "Installing a deadbolt: use the template in the box: a 2 1/8 in hole through the door (hole saw, from both "
     "sides to stop splitting) and a 1 in hole in the edge for the bolt, chisel the faceplate flush, then mark and "
     "drill the strike in the jamb. Use 3 in screws through the strike plate into the stud: that's what stops a kick."),
    (r"\b(?:make|making)\b[^?]*\bdoors?\b[^?]*\b(?:more )?secure\b|\b(?:secure|reinforce)\w* (?:my |the |a )?(?:front |back )?doors?\b",
     "Making a door more secure: a grade 1 or 2 deadbolt with a full 1 in throw; 3 in screws in the strike plate and "
     "hinges, into the stud; a steel strike reinforcement plate or jamb kit; a solid-core or metal door; a wide-angle "
     "peephole or video doorbell; and lights outside on a motion sensor. Most break-ins are a kicked door, splitting "
     "the jamb at the strike."),
    (r"\bwhere\b[^?]*\b(?:put|place|install|mount)\b[^?]*\bsecurity cameras?\b|\bsecurity cameras?\b[^?]*\bwhere\b",
     "Where security cameras go: the front door (most break-ins), the back and side doors, the driveway and garage, "
     "and ground-floor windows out of sight of the street. About 8 to 10 ft high, out of reach, angled down, not into "
     "the sun; one inside covering the main hallway. Don't aim them into a neighbor's windows or yard, and check "
     "your local rules on recording sound."),
    (r"\bsecur\w*\b[^?]*\bsliding (?:glass )?doors?\b|\bsliding (?:glass )?doors?\b[^?]*\b(?:secure|lock|safe)\b",
     "Securing a sliding door: a bar or a cut dowel in the bottom track, a secondary lock (a pin through both frames, "
     "or a foot lock), screws in the top track so it can't be lifted out, security film on the glass, and a sensor "
     "on an alarm. Close the curtains at night."),
    (r"\bchild ?proof\w*\b|\bbaby ?proof\w*\b",
     "Childproofing: latches on the cabinets with cleaners, medicines and knives (or move them up high), outlet covers, "
     "gates at the top and bottom of stairs, furniture and TVs strapped to the wall, cords for blinds out of reach, "
     "the water heater at 120 F, the toilet lid locked, and the poison control number posted. Get down at a child's "
     "height and look around."),
    (r"\bhow far\b[^?]*\bspace heaters?\b|\bspace heaters?\b[^?]*\b(?:how far|distance|clearance)\b",
     "A space heater: 3 ft from anything that burns (curtains, bedding, furniture, paper), on a hard level floor, "
     "never left on asleep or out of the room, with tip-over and overheat shutoff, a testing lab's mark, and away from "
     "where people walk."),
    # sweep 484: how much on one outlet, half the house out, a buzzing dimmer (the model's)
    (r"\bhow many (?:things|devices|appliances|plugs)\b[^?]*\b(?:outlet|receptacle|circuit|power strip)\b|\bhow much (?:can (?:i|we) )?(?:plug|put)\b[^?]*\b(?:outlet|circuit)\b|"
     r"\boverload\w*\b[^?]*\b(?:outlet|circuit)\b",
     "How much on one outlet: it's the circuit that counts, not the outlet. A 15 A circuit carries about 1,440 watts "
     "steady and a 20 A one about 1,920 (80% of the breaker). Add up the watts on the label of everything on that "
     "circuit: a space heater, hair dryer, microwave or toaster is 1,000 to 1,500 alone, so give each its own circuit. "
     "Lamps, chargers and a TV together are fine. Never plug a power strip into a power strip, and a warm plug or "
     "outlet means too much: unplug things."),
    (r"\b(?:half|part|some) (?:of )?the (?:house|home|lights|outlets)\b[^?]*\b(?:out|off|no power|dead|dim)\b|"
     r"\b(?:power|lights?|electricity)\b[^?]*\b(?:out|off|dead)\b[^?]*\b(?:half|part) (?:of )?the (?:house|home)\b|"
     r"\blights? (?:are |go )?(?:dim|bright)\b[^?]*\b(?:other|half|some)\b",
     "Half the house without power: check the panel for a tripped breaker first, the main too, and reset it firmly "
     "(off, then on). If nothing's tripped, or some lights are dim while others glow too bright, it's likely a lost "
     "leg or a loose neutral at the meter or the service: that can damage electronics and is dangerous. Turn off "
     "sensitive things, don't open the panel, and call the power company (it's often their side, and they come "
     "for free), then an electrician if it's yours."),
    (r"\bdimmer\b[^?]*\b(?:buzz\w*|hum\w*|hot|warm|flicker\w*)\b|\b(?:buzz\w*|hum\w*)\b[^?]*\bdimmer\b",
     "A buzzing dimmer: most often LED or CFL bulbs on an old dimmer made for incandescents. Use a dimmer marked "
     "LED-compatible (C-L or ELV), bulbs marked dimmable, and set its low-end trim if it has one. Some hum at mid "
     "settings is normal; a loud buzz, a hot faceplate (warm is normal), a burning smell or flicker that came on "
     "suddenly: breaker off, and replace it, since a loose wire may be arcing."),
    (r"\bspace heaters?\b[^?]*\b(?:extension cords?|power strips?)\b|\b(?:extension cords?|power strips?)\b[^?]*\bspace heaters?\b",
     "A space heater never goes on an extension cord or power strip: it draws up to 12.5 amps and can melt one and "
     "start a fire. Plug it straight into a wall outlet, with nothing else big on that circuit, and feel the plug: "
     "warm means a loose outlet: stop using it."),
    (r"\bwhat (?:do|should) (?:i|we) do\b[^?]*\b(?:house|home|basement) (?:floods?|flooded|is flooding)\b|\bafter (?:a|the) flood\b",
     "If the house floods: never walk through water near outlets or the panel; switch the power off at the breaker "
     "only from somewhere dry, else call the power company. Get out if the water's rising. Afterwards: photographs for "
     "insurance before cleaning, boots and gloves (flood water carries sewage), everything wet out within 48 hours to "
     "stop mold, drywall and insulation cut out above the waterline, an electrician before the power goes back on."),
    (r"\bprepar\w*\b[^?]*\bhurricane\b|\bhurricane\b[^?]*\b(?:prepar\w*|ready)\b",
     "Getting ready for a hurricane: know your evacuation zone and route, and go when told. Water (a gallon a person a "
     "day for a week), food, medicines, flashlights, batteries, a radio, cash, fuel and a full tank. Board or shutter "
     "the windows, bring in or tie down everything outside, clear the gutters, trim dead branches, move valuables up, "
     "photograph the house for insurance. A generator outside only, 20 ft from windows."),
    (r"\bradon\b",
     "Testing for radon: a short-term test kit (2 to 7 days) from a hardware store or your health department, set on "
     "the lowest lived-in floor, doors and windows shut, then mailed to its lab. The US acts at 4 pCi/L (about 150 "
     "Bq/m3); the World Health Organization suggests 100 Bq/m3. A high result: a long-term test, then a mitigation "
     "system (a fan drawing air from under the slab), usually a contractor's day's work."),
    (r"\b(?:turn|shut)\w* off (?:the |my )?gas\b|\bgas shut ?off\b|\bgas (?:meter )?valve\b",
     "Turning off the gas: at the meter, the valve on the pipe coming up from the ground; a quarter turn with a "
     "12 in wrench so the tab is crosswise to the pipe is off. Only if you smell gas and can do it on the way out; "
     "if the smell is strong, just leave and call the gas company from outside. Never turn it back on yourself: the "
     "gas company relights the pilots. Keep a wrench by the meter."),
    (r"\b(?:make|making)\b[^?]*\bstairs?\b[^?]*\bsafer\b|\bstairs?\b[^?]*\b(?:safe|safety|slip\w*)\b",
     "Safer stairs: a handrail on both sides, solid enough to hold a fall, running the full length; bright light with "
     "a switch at the top and bottom; non-slip treads or tape; nothing stored on them; loose carpet fixed; and a "
     "contrasting strip on each step's edge for failing eyes."),
    (r"\b(?:prevent|stop|avoid)\w*\b[^?]*\b(?:slip\w*|falls?)\b[^?]*\b(?:bathroom|shower|tub)\b|\bbathroom\b[^?]*\bslip\w*\b",
     "Stopping falls in the bathroom: non-slip strips or a mat in the tub or shower, grab bars screwed into studs (a "
     "towel bar isn't one), a rug with a rubber back, a night light, a shower chair or a handheld shower for anyone "
     "unsteady, and water wiped up straight away."),
    (r"\bstor\w*\b[^?]*\b(?:chemicals|cleaners|cleaning products|pesticides|poisons)\b(?! for)",
     "Storing chemicals: in their own labeled containers (never a drink bottle), up high or locked away from children "
     "and pets, cool and dry, bleach and ammonia or acids kept apart, pool chemicals and fuels away from each other "
     "and the house, and lids tight. Keep the poison control number posted."),
    (r"\b(?:dispos\w*|get rid|throw\w* (?:out|away))\b[^?]*\b(?:old |leftover )?paint\b",
     "Getting rid of old paint: latex (water-based) can usually dry out (lid off, or mix in kitty litter or a paint "
     "hardener) and go in the household trash with the lid off. Oil paint, stains and thinners are hazardous waste: "
     "take them to your area's hazardous waste day or drop-off. Better still, give usable paint away."),
    (r"\b(?:dispos\w*|get rid|throw\w* (?:out|away)|recycl\w*)\b[^?]*\b(?:old |dead |used )?batter(?:y|ies)\b",
     "Getting rid of old batteries: lithium-ion (phones, laptops, tools) and button cells never go in the trash: "
     "they start fires in garbage trucks. Tape their ends and take them to a battery drop-off (hardware and "
     "electronics stores have them). Car and lead-acid batteries go back to where you buy one. Plain alkaline AA "
     "and AAA can go in the trash in many places; recycling is better."),
)


# Using less energy and water (an energy sweep, 2026-12-13: 25 of 40 went to the model, air leaks got finding a water
# leak and "are ceiling fans worth it?" installing one): a programmable thermostat, air leaks, sealing windows, closed
# vents, ceiling fans, LEDs, the biggest users, heat left on, the water heater's blanket and setting, heat pumps,
# solar's first questions, the meter, phantom loads, unplugging, curtains, the attic, an energy audit, old windows,
# outlets, the water bill, a drip's waste and pipe insulation. Checked before the exclusion (which keeps "solar" off
# the house's rows).
ENERGY = (
    (r"\bprogrammable thermostat\b|\bsmart thermostat\b[^?]*\b(?:worth|save)\b",
     "A programmable or smart thermostat is worth it if you use its schedule: setting the heat back 7 to 10 F for 8 "
     "hours a day (asleep or out) saves up to about 10 percent a year on heating and cooling. With a heat pump, use "
     "small setbacks (a big one can bring on the costly backup heat)."),
    (r"\b(?:find|finding|detect|locat)\w*\b[^?]*\b(?:air leaks?|drafts?)\b|\bair leaks?\b[^?]*\b(?:house|home)\b",
     "Finding air leaks: on a cold, windy day, hold a lit incense stick or a damp hand around windows, doors, outlets "
     "on outside walls, the attic hatch, plumbing and wiring holes, the fireplace damper and baseboards; the smoke "
     "streams in at a leak. A cheap infrared thermometer finds cold spots. The biggest leaks are usually in the attic "
     "floor and basement rim joists. A blower door test (an energy audit) finds them all."),
    (r"\bseal\w*\b[^?]*\baround (?:the |my )?windows?\b|\bcaulk\w*\b[^?]*\bwindows?\b",
     "Sealing around windows: outside, cut out cracked caulk and run exterior silicone or polyurethane caulk where the "
     "trim meets the siding (leave the bottom weep holes open). Inside, take the trim off and fill the gap between the "
     "window and the framing with low-expansion window foam, or caulk the trim to the wall. Weatherstrip the sashes; "
     "shrink film for winter on old single panes."),
    # sweep 509: dry winter air and a smelly humidifier (the model's)
    (r"^(?![^?]*\b(?:skin|lips?|eyes?|hair|cough|nose|throat|wood|lumber|firewood|soil|cake|bread|meat|turkey|chicken|dough|"
     r"paint|glue|clothes|laundry)\b)[^?]*?(?:\b(?:house|home|air|room|bedroom|inside)\b[^?]*\b(?:too dry|so dry|very dry|dry air)\b|"
     r"\b(?:add|raise|increase|get more|put)\b[^?]*\bhumidity\b(?:[^?]*\b(?:house|home|rooms?|winter|air|inside)\b|\s*[?.!]*\s*$)|\bstatic (?:shocks?|electricity)\b[^?]*\b(?:house|winter|everything)\b)",
     "Dry winter air: aim for 30 to 40% (a cheap hygrometer tells you). A humidifier is the easy way: a cool-mist "
     "one cleaned weekly, or one on the furnace. Without one: a pan of water on the wood stove, houseplants, air-dry "
     "laundry inside, leave the bath water until it cools, and simmer a pot on the stove. Stop if the windows start "
     "sweating: that's too much for the glass, and it rots sills."),
    (r"\bhumidifier\b[^?]*\b(?:smells?|stinks?|musty|moldy|mouldy|slimy|pink|white dust|clean\w*)\b",
     "Cleaning a humidifier: empty it daily and let it dry, and once a week soak the tank and base in white vinegar "
     "(30 minutes, scrub the slime off), rinse, then a cap of bleach in a gallon of water for 20 minutes and rinse "
     "well. Use distilled water if white dust settles on everything (that's the minerals in tap water), and change "
     "the wick or filter each season. A musty one that won't come clean gets replaced: it's growing mold."),
    (r"\bclos\w*\b[^?]*\bvents?\b[^?]*\b(?:unused|empty|spare|rooms?)\b",
     "Closing vents in unused rooms: usually not: a central furnace or AC moves the same air either way, so closed "
     "vents raise duct pressure, push more air out of leaky ducts, and can freeze an AC coil or overheat a furnace. "
     "Shut no more than about one in five, and keep the door open. Sealing the ducts saves more."),
    (r"\bceiling fans?\b[^?]*\b(?:worth|save|saving|cost|efficient)\b",
     "Ceiling fans are worth it: a fan uses about as much as a light bulb, and its breeze feels about 4 F cooler, so "
     "you can set the AC higher. They cool people, not rooms: turn them off when you leave. In winter, slow and "
     "reversed, they push warm air down from the ceiling."),
    (r"\b(?:led|leds|led bulbs?|led lights?)\b[^?]*\b(?:save|worth|cost|cheaper)\b",
     "LED bulbs save money: they use about 75 to 85 percent less power than old bulbs and last 15 to 25 times longer. "
     "A 9 W LED gives the light of a 60 W bulb. Start with the lights on the most hours."),
    (r"\bwhat\b[^?]*\b(?:uses?|draws?|costs?)\b[^?]*\bmost (?:electricity|power|energy)\b",
     "What uses the most electricity in most houses: heating and cooling (often half the bill), then the water "
     "heater, then the clothes dryer, the fridge and freezers, the oven and stove, and lighting; a well pump, a hot "
     "tub, a heated shop or a pool pump can top the list where there is one. A plug-in watt meter or a whole-house "
     "monitor shows yours."),
    (r"\b(?:cheaper|better|save)\b[^?]*\b(?:leave|keep)\b[^?]*\bheat\w* on\b|\bheat\w* on all day\b",
     "Leaving the heat on all day isn't cheaper: a house loses heat faster the warmer it is inside, so a lower "
     "setting while you're out or asleep saves energy, even with the warm-up. The exception is a heat pump: use small "
     "setbacks, since a big one can bring on the electric backup heat. And never so low that pipes freeze."),
    (r"\binsulat\w*\b[^?]*\bwater heater\b|\bwater heater (?:blanket|jacket)\b",
     "Insulating a water heater: worth it on an older tank that feels warm to the touch (a newer one is well "
     "insulated). A fitted blanket, cut to keep the controls, the label and the pressure relief valve uncovered; on a "
     "gas heater, never cover the top or the burner door. Insulate the first 6 ft of the hot and cold pipes too."),
    (r"\bwhat temperature\b[^?]*\bwater heater\b|\bwater heater\b[^?]*\b(?:temperature|set (?:at|to))\b",
     "Water heater temperature: 120 F (about 50 C) is the usual setting: hot enough for washing and safer against "
     "scalding, and each 10 F lower saves 3 to 5 percent. Many health bodies advise storing at 140 F (60 C) against "
     "Legionella, with mixing valves at the taps, for anyone elderly, ill or immune-weakened. Check it with a "
     "thermometer at the tap nearest the heater."),
    (r"\bheat pump\b[^?]*\b(?:worth|save|cost|good idea|should)\b|\bshould (?:i|we) get a heat pump\b",
     "A heat pump is worth it in most climates: it moves heat rather than making it, so it gives 2 to 4 units of "
     "heat for each unit of electricity, and it's the air conditioner too. Cold-climate models heat well below 0 F. "
     "It pays best replacing electric, oil or propane heat, or with old AC due anyway; ask about rebates and tax "
     "credits, and get the house sealed first so a smaller one will do."),
    (r"^(?![^?]*\b(?:greenhouse|barn|shed|camper|rv|boat|cabin|pump|fence|coop|trailer)\b)[^?]*(?:"
     r"\bshould (?:i|we) (?:get|buy|put (?:up|in)|install|go) (?:solar|solar panels?)\b|\bsolar panels?\b[^?]*\bworth\b)",
     "Whether solar pays: a sunny, unshaded roof or yard facing south (north in the southern hemisphere), a roof "
     "with 10 or more years left, your power price, and what your utility pays for power you send back (net "
     "metering), plus any rebates. Sizing starts from the kWh on your bill (ask \"how many solar panels do I need?\"). "
     "Get two or three quotes; off grid needs batteries, and grid-tied systems shut off in an outage without them."),
    (r"\bread\w*\b[^?]*\b(?:electric|power|electricity) meter\b",
     "Reading an electric meter: a digital one shows the total kWh (it may cycle through screens: the total is the "
     "one without decimals or labeled kWh). An older dial meter: read the dials left to right, each the number the "
     "hand has just passed (they alternate direction). Write it down, read again a week later: the difference is that "
     "week's use."),
    (r"\bphantom\b|\bvampire (?:power|loads?|draw)\b|\bstandby power\b",
     "Phantom loads: things drawing power while off (TVs, game consoles, cable boxes, chargers, computers). Find them "
     "with a plug-in watt meter, or by reading the meter with everything off at night. Put the worst on a power "
     "strip or smart plug to switch off; they can be 5 to 10 percent of a bill."),
    (r"\bshould (?:i|we) unplug\b|\bunplug\w*\b[^?]*\b(?:save|not in use)\b",
     "Unplugging: worth it for things that draw power while off: TVs and entertainment centers, game consoles, "
     "desktop computers, chargers, and anything with a glowing light or a remote (a power strip makes it one switch). "
     "Not worth it for lamps, toasters and the like with plain on/off switches."),
    (r"\b(?:thermal|insulated|blackout) (?:curtains|drapes)\b|\b(?:clos\w*|draw\w*)\b[^?]*\b(?:curtains|blinds|drapes)\b[^?]*\bheat\b",
     "Curtains do keep heat in: closed at night in winter, insulated or thermal curtains cut a window's heat loss by "
     "about a quarter or more, best floor-length and close to the wall at the top. Open them on sunny winter days to "
     "let the sun in, and close them on summer days against it."),
    (r"\battic\b[^?]*\b(?:efficient|efficiency|energy)\b",
     "A more efficient attic: seal the air leaks in its floor first (around lights, pipes, wires, the chimney with "
     "metal and fire caulk, the hatch weatherstripped and insulated), then insulation to about R-49 to R-60 in cold "
     "climates, baffles to keep the soffit vents open, and ventilation working. Ducts in the attic: sealed and "
     "wrapped."),
    (r"\benergy (?:audit|assessment)\b",
     "An energy audit: a trained auditor tests the house (a blower door that finds air leaks, an infrared camera for "
     "missing insulation, checks of the furnace, ducts and water heater) and gives a list of fixes, cheapest payback "
     "first. Many utilities offer one free or cheap. A do-it-yourself version: the air leak hunt, the attic's "
     "insulation depth, and the bill's use by month."),
    (r"\bshould (?:i|we) replace (?:my |our |the )?(?:old )?windows\b|\b(?:new|replac\w*) windows\b[^?]*\bworth\b",
     "Replacing old windows rarely pays back on energy alone (it can take decades). Seal and weatherstrip them, add "
     "storm windows or interior inserts, and use curtains first. Replace when they're rotten, broken, painted shut, "
     "single-pane in a cold climate, or you're remodeling anyway: then double-pane low-E."),
    (r"\binsulat\w*\b[^?]*\b(?:outlets?|switch(?:es)?|receptacles?)\b",
     "Insulating outlets on outside walls: switch the breaker off, take off the cover plate, press a foam gasket on "
     "(cut to fit the outlet or switch), and screw the plate back. Child-safety plugs in unused outlets stop more "
     "draft. A big gap around the box: fill it with fire-rated caulk or low-expansion foam."),
    (r"\b(?:reduce|lower|cut|save on)\b[^?]*\bwater bill\b",
     "Lowering a water bill: fix leaks first (a running toilet can waste 200 gallons a day; check with food coloring "
     "in the tank), low-flow shower heads and faucet aerators, full loads in the washer and dishwasher, shorter "
     "showers, watering the garden early in the morning with drip lines, and a rain barrel for the garden. Read the "
     "meter with nothing running: if it moves, there's a leak."),
    (r"\bhow much water\b[^?]*\bdrip\w*\b|\bdrip\w*\b[^?]*\b(?:waste|wastes|wasting)\b",
     "A dripping faucet wastes more than it seems: one drip a second is about 3,000 gallons (11,000 liters) a year. "
     "It's usually a worn washer or cartridge, a cheap fix (ask \"how do I fix a dripping faucet?\")."),
    (r"\binsulat\w*\b[^?]*\b(?:hot water |water |copper |pex )?pipes?\b(?![^?]*\bfreez\w*\b)",
     "Insulating hot water pipes: foam pipe sleeves sized to the pipe (1/2 or 3/4 in), slit side down, joints taped, "
     "mitered at corners; at least the first 6 ft from the water heater, and every run you can reach in a basement "
     "or crawl space. Keep foam 6 in from a gas heater's flue (use fiberglass wrap there). Hot water arrives faster "
     "and a few degrees warmer."),
)


# Critters in and around the house (a wildlife sweep, 2026-12-13: 26 of 40 went to the model, and fire ants and
# carpenter ants got "ants inside"): raccoons, squirrels and bats in the attic, wasps, yellow jackets, hornets and
# carpenter bees, snakes, mice in a car, termites, carpenter and fire ants, ticks, fleas, cockroaches, mosquitoes,
# nesting birds, woodpeckers, chipmunks, bears, possums and gophers. Checked before the exclusion (which keeps a car's
# or a cat's words off the house's rows). Livestock predators are core/animal_facts'.
CRITTERS = (
    (r"\braccoons?\b(?![^?]*\b(?:chickens?|hens?|coop|ducks?|poultry|birds|livestock|corn|sweet corn)\b)",
     "Raccoons: take away what draws them: trash in cans with locking lids or bungee cords (or kept in the garage "
     "until pickup day), no pet food outside, bird feeders in at night, fallen fruit picked up, compost in a closed bin. "
     "Close gaps into the attic, chimney (a cap) and under the porch with hardware cloth. In an attic with young in "
     "spring, wait until they leave or call a wildlife removal service. Never corner one; they can carry rabies."),
    (r"\bsquirrels?\b[^?]*\b(?:attic|roof|walls?|house|soffit|eaves|chimney)\b",
     "Squirrels in the attic: find their hole (chewed soffit, roof vent, gable vent). In spring there may be young: "
     "wait until they're grown, or call a wildlife service. Put a one-way exclusion door over the hole for a few days "
     "until nothing's going in, then close it with hardware cloth or metal flashing, and close every other gap. Trim "
     "branches 6 to 8 ft back from the roof."),
    (r"^(?![^?]*\b(?:baseball|softball|cricket|wiffle)\b)[^?]*(?:\bbats?\b[^?]*\b(?:house|home|room|bedroom|attic|walls?|roof|chimney|inside)\b|\b(?:attic|walls?|chimney)\b[^?]*\bbats\b)",
     "A bat in the house: close interior doors, open a window or outside door in that room, turn off the lights, and "
     "let it fly out. If it lands, put a box over it, slide card under, and release it outside. Never touch it "
     "bare-handed. If it was in a room with someone asleep, a child, or anyone who can't say whether they were "
     "touched, keep it (safely) and call your health department about rabies. Bats in the attic: many are protected; "
     "seal them out with one-way exclusion devices only after the young can fly (late summer to fall)."),
    (r"\b(?:wasps?|hornets?|paper wasps?|yellow ?jackets?)\b(?! (?:sting|stung|bite))",
     "Wasps, hornets and yellow jackets: leave a nest alone if it's out of the way; they die off in fall. To remove "
     "one: at night (they're all home and slow), long sleeves, gloves and a face cover, a wasp and hornet spray that "
     "reaches 15 to 20 ft, then leave and check the next day. Yellow jackets in a ground hole: dust or spray into the "
     "hole at night, never block it or pour gasoline. A big nest, one in a wall, or anyone allergic: a pest control "
     "service. A sting with swelling of the face or trouble breathing is an emergency."),
    (r"\bcarpenter bees?\b",
     "Carpenter bees drill neat round 1/2 in holes in bare wood (eaves, decks, fascia). Puff an insecticide dust "
     "into each hole in spring or late summer (or wait until fall), then plug the holes with wood dowels or caulk "
     "and paint or stain the wood: they avoid painted wood. Males hover and bluff but can't sting. Bee traps help."),
    (r"^(?![^?]*\b(?:drains?|toilets?|pipes?|plumb\w*|sinks?|tubs?|augers?|plants?|cameras?|lines?|cords?)\b)[^?]*(?:"
     r"\bsnakes?\b[^?]*\b(?:house|home|yard|garage|basement|porch|away)\b|\bsnakes?\b[^?]*\b(?:venomous|poisonous)\b|\b(?:venomous|poisonous) snakes?\b)",
     "Snakes: treat any snake you can't name as venomous, and keep back (a snake strikes about half its length). "
     "One in the house: keep pets and children out, close the room, and open an outside door; or sweep it gently "
     "into a bin with a broom, or call animal control. You can't reliably tell a venomous one by eye pattern or head "
     "shape: learn your area's few venomous kinds from a local guide. To keep them away: cut grass short, remove wood "
     "and rock piles near the house, seal gaps under doors and foundations, and control mice. A bite: keep still and "
     "calm, the limb at heart level, and call your emergency number."),
    (r"\b(?:mice|mouse|rats?|rodents?)\b[^?]*\b(?:car|truck|engine|vehicle)\b",
     "Keeping mice out of a car: no food or wrappers inside, the car moved or driven often, and the hood propped open "
     "overnight (they like the warm dark engine bay). Peppermint oil, dryer sheets or a rodent repellent tape on the "
     "wires help a little; snap traps around the tires work better. Check the cabin air filter for nests, and the "
     "wiring: they chew soy-based insulation."),
    (r"\btermites?\b",
     "Termites: look for mud tubes (pencil-wide) up the foundation, wood that sounds hollow or crumbles, discarded "
     "wings by windows in spring, and tiny pellets (drywood termites). If you see signs, get a pest control "
     "inspection: treatment is a soil barrier (liquid termiticide) or bait stations, a job for a licensed company. "
     "Prevent them: no wood touching soil, firewood away from the house, gutters and grading keeping the foundation "
     "dry, and a yearly inspection where they're common."),
    (r"\bcarpenter ants?\b",
     "Carpenter ants: big black ants and little piles of sawdust (frass) mean a nest in damp wood. Find and fix the "
     "moisture (a leak, a rotted sill), replace the soft wood, and use slow-acting bait (sweet and protein) along "
     "their trails so they carry it back; follow them at night to find the nest and dust it. Keep branches off the "
     "house and firewood away from it."),
    (r"\bfire ants?\b",
     "Fire ants: a broadcast bait spread over the whole yard in spring or fall (when they're foraging, ground warm, "
     "no rain due), then a mound treatment for any that remain; the bait is carried to the queen. Don't disturb a mound "
     "first. Boiling water kills one mound but kills grass too. Stings: wash, cold pack; swelling of the face or "
     "trouble breathing is an emergency."),
    (r"\bticks?\b[^?]*\b(?:yard|lawn|property)\b",
     "Fewer ticks in a yard: keep the grass short, clear leaf litter and brush, a 3 ft strip of wood chips or gravel "
     "between the lawn and the woods, no wood piles near the house, and fence out deer. Chickens and guinea fowl eat "
     "them. A yard spray in late spring helps. Check yourself, children and pets after time outside, and shower."),
    (r"\bfleas?\b[^?]*\b(?:house|home|carpet|rugs?|bed)\b",
     "Fleas in the house: treat every pet with a vet's flea product first, the same day. Vacuum daily for two weeks "
     "(floors, rugs, furniture, under cushions) and throw the bag out; wash pet bedding hot; then a flea spray with an "
     "insect growth regulator for carpets. Eggs keep hatching for weeks, so keep at it for a month."),
    (r"\b(?:cockroach\w*|roaches)\b",
     "Cockroaches: take away food and water: dishes done at night, food in sealed containers, crumbs swept, leaks "
     "fixed. Gel baits in small dots under sinks, behind appliances and in cracks, and boric acid dust in wall voids; "
     "no sprays near the baits. Seal gaps around pipes. A big infestation: a pest control service."),
    # sweep 601: spiders and squirrels at the bird feeder (each went to the model)
    (r"\bspiders?\b[^?]*\b(?:good|helpful|useful|keep around|leave|harmless|bad)\b|\bshould (?:i|we) (?:kill|leave) (?:the )?spiders?\b",
     "Spiders: mostly good to have. They eat flies, mosquitoes, moths and other pests, and almost all are harmless to "
     "people. Leave the ones in the garden, the barn and quiet corners; put one outside in a cup if it bothers you. "
     "The two to know in the US are the black widow (shiny black, red hourglass underneath; in woodpiles, sheds and "
     "outhouses) and the brown recluse (brown, a violin shape on its back; in closets and boxes in the South and "
     "Midwest): wear gloves in those spots, and shake out boots and clothes left in the garage. Fewer indoors: seal "
     "gaps, cut clutter, and vacuum webs and egg sacs."),
    (r"\bsquirrels?\b[^?]*\b(?:bird ?feeders?|feeders?|bird ?seed)\b|\b(?:bird ?feeders?)\b[^?]*\bsquirrels?\b",
     "Squirrels off a bird feeder: hang it at least 5 ft off the ground and 8 to 10 ft from anything they can jump "
     "from (a branch, the roof, a fence), on a pole with a baffle (a cone or tube) under it, or from a wire with "
     "spinners. A weight-triggered feeder shuts when a squirrel climbs on. Seed mixed with hot pepper (safflower or "
     "seed sold as hot) doesn't bother birds but squirrels leave it. Or give them their own corn far from the feeder."),
    (r"\bmosquito\w*\b[^?]*\b(?:yard|outside|garden|property|porch|house|home|everywhere)\b(?![^?]*\b(?:bites?|bitten)\b)|"
     r"\b(?:keep|keeps|get rid of|repel|repels)\b[^?]*\bmosquito\w*\b(?:[^?]*\baway)?(?![^?]*\b(?:bites?|bitten|chickens?|horses?|goats?|pond|tank)\b)",  # sweep 482; keeps: 601
     "Fewer mosquitoes in a yard: tip out standing water weekly (buckets, tires, gutters, plant saucers, birdbaths: "
     "change it twice a week); mosquito dunks (BTi) in rain barrels and ponds, safe for animals; keep grass short; and "
     "a fan on the porch (they're weak fliers). Repellent with DEET, picaridin or oil of lemon eucalyptus on people."),
    (r"\bbirds?\b[^?]*\bnest\w*\b[^?]*\b(?:porch|house|eaves|light|gutter|roof)\b",
     "Keeping birds from nesting on a porch: remove nests before any eggs (in many places active nests of wild birds "
     "are protected), then block the spot: netting, a sloped board, or bird spikes on ledges, and keep at it in "
     "spring. Shiny tape or a fake owl helps a little. Once there are eggs, wait until the young have flown."),
    (r"\bwoodpeckers?\b",
     "Woodpeckers on the house: they drum to call or dig for insects (check for carpenter bees or ants in the "
     "siding), so treat the insects and fill the holes. Hang bird netting from the eaves over the spot, or shiny "
     "tape or pinwheels; a suet feeder away from the house can draw them off. Many are protected: scare, never harm."),
    (r"\bchipmunks?\b",
     "Chipmunks: take the bird feeder away or catch the seed, keep plantings, wood and rock piles away from the "
     "foundation, and put L-shaped hardware cloth under patios and walls. Live traps baited with peanut butter work "
     "where it's legal to release them; a bucket trap where it isn't. They rarely do real harm."),
    (r"\bbears?\b[^?]*\b(?:away|out|house|yard|property|trash|garbage|feeders?)\b(?![^?]*\b(?:see|meet|encounter)\b)",
     "Keeping bears away: no food outside: trash in a bear-resistant can or the garage until pickup, bird feeders "
     "down from spring to late fall, grills cleaned, pet food in, compost without meat or fish, fallen fruit picked up. "
     "An electric fence around chickens, bees and the garden. Never feed one: a fed bear becomes a problem bear."),
    (r"\b(?:possums?|opossums?)\b(?![^?]*\b(?:chickens?|hens?|coop|eggs?)\b)",
     "Possums: they're harmless and eat ticks and slugs, and move on in a few days. Take away what draws them (pet "
     "food, trash, fallen fruit) and close gaps under porches and sheds with hardware cloth after they've left for the "
     "night (sprinkle flour at the hole: tracks going out mean it's empty)."),
    (r"\bgophers?\b",
     "Pocket gophers (fan-shaped mounds, plugged holes): trapping works best: find the main tunnel with a probe "
     "between the mound and the next, and set two traps facing opposite ways, covered. Line raised beds and new tree "
     "planting holes with 1/2 in hardware cloth. Repellents and flooding rarely work."),
)


# Critters in the house, a second round (a household pest sweep, 2026-12-13: 15 of 30 went to the model, and rats got
# the mice answer): rats, pantry moths, silverfish, house flies, the best mouse trap, ladybugs, drain flies,
# centipedes and keeping bugs out. Checked just before `CRITTERS`.
CRITTERS_TWO = (
    (r"^(?![^?]*\b(?:chickens?|hens?|coop|feed|pet rats?|my rat)\b)[^?]*?\b(?:get rid of|keep|kill|trap|catch|stop)\w*\b[^?]*\brats?\b",
     "Rats: they need bigger measures than mice. Seal holes with hardware cloth, metal flashing or concrete "
     "(they chew through foam and steel wool alone): a rat fits through a quarter-sized gap. Take away food: "
     "bird seed, pet and chicken feed in metal cans, compost closed, woodpiles off the ground. Set rat-size "
     "snap traps along walls, trigger toward the wall, baited with peanut butter, several at once. Skip poison "
     "where pets, owls or children could reach it or a dead rat. A big infestation is a pest control company's "
     "job."),
    (r"\bpantry moths?\b|\b(?:moths?|bugs|weevils)\b[^?]*\b(?:pantry|flour|rice|cereal|grains?)\b|"
     r"\bpantry\b[^?]*\b(?:has|have|got|is full of) (?:moths?|bugs|weevils|webbing)\b",
     "Pantry moths: throw out anything with webbing, larvae or holes (check flour, grains, cereal, nuts, dried "
     "fruit, pet food and birdseed). Vacuum the shelves and every crack, wipe them with soapy water or vinegar,"
     " and store food in glass or tight plastic containers. Freezing new flour and grains for 4 days kills "
     "eggs. A pheromone trap shows whether they're gone."),
    (r"\bsilverfish\b",
     "Silverfish: they live on damp and paper. Dry the house out: a dehumidifier to under 50%, leaks fixed, the"
     " bathroom and basement aired. Clear out old cardboard, papers and books from damp places, seal cracks "
     "along baseboards, and set sticky traps. Food-grade diatomaceous earth, dusted dry into cracks, finishes "
     "them."),
    (r"\bhouse ?flies\b|(?<!fruit )\b(?:flies)\b[^?]*\b(?:in|inside) (?:my |the |our )?(?:house|home|kitchen)\b",
     "House flies: they breed in garbage, compost and manure outside, so keep trash cans closed and emptied, "
     "manure and compost away from the house, and pet waste picked up. Keep screens whole and doors shut, wipe "
     "up food, and use fly strips, a swatter or a fly trap baited outside, away from the door."),
    # sweep 476: mothballs, and peppermint oil for mice (the model's)
    (r"\bmoth ?balls?\b",
     "Mothballs: not safe as a mouse or snake repellent, and using them that way is against the label (it's a "
     "pesticide). They give off naphthalene or paradichlorobenzene fumes that cause headaches and nausea, are "
     "poisonous to children and pets who eat them, and don't drive mice off anyway. For clothes, use them only in a "
     "sealed container; cedar and freezing a wool item for a few days are safer ways to stop moths."),
    (r"\bpeppermint (?:oil|spray)\b[^?]*\b(?:mice|mouse|rats?|rodents?)\b|\b(?:mice|mouse|rats?)\b[^?]*\bpeppermint\b",
     "Peppermint oil for mice: it smells strong to them for a day or two, but they get used to it, and studies find it "
     "doesn't keep them out. It's fine as a nice smell in a cupboard; it isn't a fix. What works: seal the gaps "
     "(steel wool and caulk), store food and feed in metal or thick plastic, and snap traps along the walls."),
    (r"\bbest\b[^?]*\bmouse ?traps?\b|\bmouse ?traps?\b[^?]*\b(?:best|work|which)\b|\bwhat\b[^?]*\bmouse ?traps?\b",
     "The best mouse trap: the plain wooden snap trap: cheap, quick and sure. Set several along walls where you"
     " see droppings, trigger end toward the wall, baited with a dab of peanut butter. Enclosed snap traps or "
     "electric traps are safer around pets and children. Skip glue traps (cruel and slow) and poison indoors "
     "(they die in the walls). Live traps work only if you release them miles away."),
    (r"\b(?:lady ?bugs?|ladybirds?|asian lady beetles?)\b[^?]*\b(?:house|home|inside|indoors|windows?)\b|\b(?:get rid of|keep)\b[^?]*\b(?:lady ?bugs?|asian lady beetles?)\b",
     "Ladybugs in the house (usually Asian lady beetles, coming in to winter): vacuum them up (a stocking "
     "inside the hose lets you empty them outside); don't crush them, they stain and smell. They don't breed "
     "indoors. Seal gaps around windows, doors, siding and vents in late summer to keep the next ones out."),
    (r"\bdrain (?:flies|fly|gnats?)\b|\b(?:flies|gnats)\b[^?]*\b(?:drains?|sinks?|showers?)\b",
     "Drain flies: they breed in the slime inside a drain. Find which drain (tape over each overnight; flies "
     "stuck on the tape show it), then scrub inside it with a stiff drain brush, flush with very hot water, and"
     " use an enzyme drain cleaner for a week. Fix any leak or standing water they could breed in. Bleach alone"
     " flows past the slime."),
    (r"\bcentipedes?\b",
     "House centipedes: they're harmless to people and eat other bugs, but they mean damp. Run a dehumidifier "
     "in the basement, fix leaks, clear clutter and boxes off the floor, seal cracks and gaps by the "
     "foundation, and set sticky traps. Fewer other bugs means fewer centipedes."),
    (r"\b(?:keep|stop)\b[^?]*\b(?:bugs|insects|pests)\b[^?]*\b(?:out|from coming in)\b[^?]*\b(?:house|home)\b|\bbug[- ]?proof\b[^?]*\b(?:house|home)\b",
     "Keeping bugs out of the house: seal the gaps (caulk around windows, pipes and wires, door sweeps, "
     "weatherstripping, whole screens), keep it dry (fix leaks, a dehumidifier in the basement), keep food "
     "sealed and crumbs and trash cleaned up, and keep firewood, mulch and shrubs back from the walls. Yellow "
     "bug lights by the doors draw fewer insects."),
)


def _tax_records(context) -> str:
    """How long to keep tax records: the IRS's rule when he lives in the US, else his tax agency's (it differs), with
    the same what-to-keep either way."""
    from core.region import country_of
    try:
        country = country_of(context)
    except Exception:  # no context (a test, a bare call): the default
        country = "US"
    rule = ("Keeping tax records (the IRS): 3 years from the date you filed for most returns; 6 years if income was "
            "underreported by more than a quarter; 7 for a bad debt or worthless security claim; and records for a "
            "house or investments until 3 years after you sell it and report the sale. "
            if country == "US" else
            "Keeping tax records: your country's tax agency sets how long (often 4 to 7 years after the year it covers); "
            "check its website. ")
    return rule + ("Keep returns themselves for good, plus W-2s or pay statements, 1099s, receipts for deductions and "
                   "anything showing what you paid for property. Scanned copies count; a fireproof box or encrypted "
                   "backup for the originals.")


# Organizing and decluttering at home (an organizing sweep, 2026-12-13: 39 of 40 went to the model): starting,
# closets, the garage, a small kitchen, the pantry, under the sink, a desk and a home office, paperwork and what to
# keep, tax records (a country's own), cables, a junk drawer, the bathroom, a linen closet, daily tidying and a cleaning
# schedule, motivation, folding, seasonal decorations, a shed's tools, a chest freezer, spices, letting go, donating and
# selling, a small bedroom and a small house, the car, keeping clutter away, shoes, packing and labeling for a move,
# and KonMari. Your week, recipes, inbox and photos stay with her own tools and the model. Checked before the
# exclusion, with the cleaning rows.
ORGANIZE = (
    (r"\b(?:start|begin)\w*\b[^?]*\bdeclutter\w*\b|\bdeclutter\w*\b[^?]*\b(?:start|where to begin)\b|^\s*(?:hey mia,? )?how do (?:i|we) declutter(?: (?:the|my|our) (?:house|home|place|stuff))?\s*[?.!]*\s*$",  # the house: sweep 525
     "Starting to declutter: one small spot at a time (a drawer, a shelf), 15 to 30 minutes, so it's done today. Take "
     "everything out, then sort into keep, donate or sell, trash, and belongs elsewhere. Keep only what you use or love "
     "and have room for; bag donations and put them in the car right away. Easy rooms first, photos and keepsakes last."),
    (r"\bdeclutter\w*\b[^?]*\bcloset\b|\bcloset\b[^?]*\bdeclutter\w*\b",
     "Decluttering a closet: take everything out. Keep what fits, you've worn in the last year and like wearing; "
     "donate or sell the rest, toss what's stained or broken. Turn all hangers backward, and flip each one when you "
     "wear it: in 6 months, the backward ones show what you don't wear. Same hangers, sorted by type and color."),
    (r"\borgani[sz]\w*\b[^?]*\bgarage\b",
     "Organizing a garage: empty it on a dry weekend and sort into keep, donate, sell and trash. Get things off the "
     "floor: wall shelving, pegboard or slatwall for tools, ceiling racks for seasonal bins, hooks for bikes, ladders and "
     "hoses. Zones by use (car care, garden, tools, sports, storage), clear labeled bins, heavy things low. Chemicals "
     "high and away from heat."),
    (r"\borgani[sz]\w*\b[^?]*\b(?:small )?kitchen\b",
     "Organizing a small kitchen: clear the counters of anything not used daily; keep things where you use them (pots by "
     "the stove, cups by the sink). Use the walls and doors: a magnetic knife strip, rails and hooks, a pot rack, racks "
     "on the cabinet doors, shelf risers and a lazy Susan in corners. One of each tool; donate the duplicates."),
    (r"\borgani[sz]\w*\b[^?]*\bpantry\b",
     "Organizing a pantry: empty it, toss what's expired, wipe the shelves. Group like with like (baking, breakfast, "
     "canned, snacks, pasta and grains), the everyday things at eye level, heavy and bulk ones low. Clear containers for "
     "flour, sugar and cereal, labeled with the date; risers for cans; oldest in front."),
    (r"\borgani[sz]\w*\b[^?]*\bunder (?:the |my |a )?(?:kitchen |bathroom )?sink\b",
     "Organizing under the sink: empty it and check for leaks or damp first. A tray or mat to catch drips, a two-tier "
     "sliding organizer that fits around the pipes, a tension rod to hang spray bottles, and door hooks for gloves and "
     "brushes. Keep only cleaning supplies you use; a child lock if little ones visit."),
    (r"\borgani[sz]\w*\b[^?]*\b(?:desk|home office|office)\b",
     "Organizing a desk or home office: only today's work on the desk; drawers for supplies, a tray for incoming paper, "
     "and a shelf or file for the rest. Cables clipped and bundled. A small closing routine at the end of the day: clear "
     "the desk, file the paper, set tomorrow's first task. Good light and the screen at eye level."),
    (r"\borgani[sz]\w*\b[^?]*\b(?:paperwork|papers|documents|mail)\b",
     "Organizing paperwork: one inbox for all incoming paper, sorted weekly into act now, file and shred. A simple file "
     "box with folders: home, car, medical, taxes (by year), insurance, bank and bills, warranties. Vital papers (birth "
     "certificates, passports, deeds, wills) in a fireproof box. Go paperless where you can and scan what you keep long."),
    (r"\bhow long\b[^?]*\b(?:keep|save)\b[^?]*\btax\b|\btax (?:records|returns|papers)\b[^?]*\bkeep\b",
     _tax_records),
    (r"\bwhat (?:papers|documents|records)\b[^?]*\bkeep\b|\b(?:papers|documents)\b[^?]*\b(?:keep|throw (?:away|out)|shred)\b",
     "Papers to keep: forever, birth and marriage certificates, passports, Social Security cards, wills, deeds and car "
     "titles, and tax returns; while it lasts, insurance policies, warranties and receipts for big things, loan papers "
     "and the car's records; about a year, bank and pay statements (after checking them against the year-end ones); "
     "a month, receipts once they match the statement. Shred anything with account numbers or your ID."),
    (r"\borgani[sz]\w*\b[^?]*\b(?:cables|cords|wires)\b|\bcable management\b",
     "Organizing cables: unplug and label each (bread-bag tags or masking tape), bundle the extra length with Velcro "
     "ties, run them along the desk's back with adhesive clips or a cable tray under it, and hide the power strip in a "
     "box. Spare cables: coiled, tied, in a labeled bin; recycle the ones that fit nothing you own."),
    (r"\bjunk drawer\b",
     "A junk drawer: empty it, toss the broken and unknown, move what belongs elsewhere, and keep only small everyday "
     "things (tape, scissors, pens, batteries, a tape measure, rubber bands). Small trays or boxes keep each kind in its "
     "place. Clear it out every few months."),
    (r"\borgani[sz]\w*\b[^?]*\bbathroom\b",
     "Organizing a bathroom: toss expired medicine (a pharmacy take-back) and old makeup and products. Daily things in "
     "reach; extras in a labeled bin. Over-the-toilet shelves, drawer dividers, a caddy in the shower, hooks on the back "
     "of the door, and a tray on the counter for what lives there."),
    (r"\blinen closet\b|\borgani[sz]\w*\b[^?]*\b(?:towels|sheets|linens)\b",
     "A linen closet: two sets of sheets per bed and two or three towels per person; donate or give the rest to an "
     "animal shelter. Store each sheet set folded inside its own pillowcase; towels by size, stacked spine out; labels "
     "on the shelves."),
    (r"\bkeep\w*\b[^?]*\bhouse\b[^?]*\bclean\b|\bclean\w*\b[^?]*\bevery day\b|\bdaily (?:cleaning|tidy\w*)\b",
     "Keeping a house clean every day: small habits: make the bed, wipe the kitchen and run or empty the dishwasher "
     "after dinner, a quick bathroom wipe in the morning, and a 10 to 15-minute reset in the evening putting things back. "
     "One load of laundry start to finish. A bigger chore each day by a schedule."),
    (r"\bcleaning (?:schedule|routine|plan|chart)\b",
     "A cleaning schedule: daily, the dishes, kitchen counters, a quick tidy and the bed; weekly, one room or chore a "
     "day (Monday bathrooms, Tuesday dusting, Wednesday floors, Thursday sheets and towels, Friday the fridge and trash); "
     "monthly, the oven, baseboards, windows and vents; twice a year, deep cleaning and the closets. Write it where you'll see it."),
    (r"\bmotivat\w*\b[^?]*\bclean\w*\b",
     "Getting motivated to clean: set a timer for 15 minutes and stop when it rings; put on music or a podcast; start "
     "with the most visible spot for a quick win; and pair it with something you do every day (a load of laundry with the "
     "morning coffee). Done is better than perfect."),
    (r"\bfold\w*\b[^?]*\b(?:save space|space|drawers?)\b",
     "Folding to save space: file-fold shirts, pants and pajamas into small rectangles and stand them upright in the "
     "drawer like files, so you see everything. Roll t-shirts and underwear for travel or small drawers; socks in pairs, "
     "folded, not balled. Bins or dividers keep them standing."),
    (r"\bstor\w*\b[^?]*\b(?:seasonal |holiday |christmas )?decorations\b",
     "Storing seasonal decorations: sort and toss broken ones first. Clear plastic bins with lids, labeled by holiday "
     "and room; ornaments in egg cartons or divided boxes; lights wrapped around cardboard; wreaths in a wreath bag. "
     "Store high or in the garage, the next holiday's in front."),
    (r"\borgani[sz]\w*\b[^?]*\btools?\b[^?]*\b(?:shed|garage|workshop)\b|\btools?\b[^?]*\bshed\b[^?]*\borgani[sz]\w*\b",
     "Organizing tools in a shed: get them off the floor. Pegboard or slatwall for hand tools (trace their outlines "
     "to see what's missing), wall racks for long-handled garden tools, a shelf for power tools in their cases, small "
     "parts in labeled clear drawers, and a hook for the hose. Most-used by the door."),
    (r"\bchest freezer\b",
     "Organizing a chest freezer: baskets or reusable shopping bags by kind (beef, chicken, vegetables, bread), each a "
     "color, so you can lift a layer out. Freeze food flat in labeled bags with the date, stacked like files. Keep a list "
     "on the lid of what's in it and cross off as you go; defrost when ice gets a quarter inch thick."),
    (r"\borgani[sz]\w*\b[^?]*\bspices?\b",
     "Organizing spices: toss what's lost its smell. Same-size jars, labeled on the lid and the side, alphabetical or by "
     "use (baking, everyday, ethnic). A drawer insert, a tiered shelf, a door rack or a lazy Susan; away from the stove's "
     "heat."),
    (r"\bget rid of\b[^?]*\b(?:stuff|things|clutter|junk)\b|\blet(?:ting)? go of\b[^?]*\b(?:stuff|things)\b",
     "Getting rid of things you don't need: a donate box always open, and anything you haven't used in a year (outside "
     "seasonal and emergency things) goes in it. Sell the valuable (online marketplaces), donate the usable, recycle "
     "electronics and toss the broken. Keepsakes: keep a few and photograph the rest. Take the box out the same day."),
    (r"\bdonat\w*\b[^?]*\b(?:clothes|clothing|furniture|stuff)\b",
     "Donating clothes: thrift stores (Goodwill, the Salvation Army, local charity shops), shelters, churches and "
     "clothing drives, women's shelters for work clothes, and buy-nothing groups online. Worn or stained clothes: a "
     "textile recycling bin. Ask for a receipt if you itemize taxes."),
    (r"\bsell\w*\b[^?]*\b(?:things|stuff|items|clutter)\b",
     "Selling things you don't need: Facebook Marketplace or Craigslist for furniture and bigger things (local pickup), "
     "eBay or Mercari for things to ship, consignment shops for clothes and furniture, and a yard sale for lots of small "
     "things. Clean it, good photos in daylight, an honest description, and price by looking at what sold. Meet in public "
     "for local sales."),
    (r"\borgani[sz]\w*\b[^?]*\bsmall bedroom\b|\bsmall bedroom\b",
     "A small bedroom: a bed with drawers or bins under it (risers help), wall shelves above the desk or bed, hooks on "
     "the back of the door, a tall narrow dresser, and a mirror to make it feel bigger. Keep the floor clear; only what "
     "belongs there in the room."),
    (r"\b(?:more|make)\b[^?]*\bspace\b[^?]*\b(?:small )?(?:house|home|apartment)\b|\bsmall (?:house|home|apartment)\b[^?]*\bspace\b",
     "More space in a small house: declutter first (the cheapest square feet). Then go vertical (tall shelves, wall "
     "hooks, over-door racks), use furniture that stores (a storage ottoman, a bed with drawers, a bench with bins), "
     "fold-down tables, and under-bed and under-stair storage. Light colors and mirrors make it feel bigger."),
    (r"\borgani[sz]\w*\b[^?]*\b(?:my |the )?car\b",
     "Organizing a car: empty the trash every time you get gas. A small trash can, a back-seat organizer, a trunk "
     "organizer or crate for groceries, and a glove box with only the registration, insurance, manual, a pen and a "
     "tire gauge. An emergency kit: jumper cables, a flashlight, first aid, water and a blanket."),
    (r"\b(?:stop|keep|prevent)\w*\b[^?]*\bclutter\b",
     "Keeping clutter from building up: a home for everything, and put it there each time; one in, one out for clothes, "
     "toys and kitchen things; deal with mail the day it comes; a 10-minute reset every evening; a donate box always "
     "open; and think before buying (do I have a place for it?)."),
    (r"\borgani[sz]\w*\b[^?]*\bshoes\b|\bshoe (?:storage|rack)\b",
     "Organizing shoes: keep only what you wear. Daily pairs on a rack by the door, the rest on shelves or in clear "
     "boxes in the closet (an over-door organizer for flats and sneakers), seasonal ones stored away. Boots stay upright "
     "with a rolled magazine or boot shaper inside."),
    (r"\bpack\w*\b[^?]*\b(?:move|moving)\b|\bmoving\b[^?]*\bpack\w*\b",
     "Packing for a move: declutter first (less to pack and pay to move). Start 3 to 4 weeks out with what you don't use "
     "(books, seasonal), a room at a time. Heavy things in small boxes, light in big ones; no box over about 50 lb; fill "
     "gaps with towels or paper. Pack an open-first box (sheets, toiletries, chargers, medicine, tools, a few dishes) and "
     "keep important papers and valuables with you."),
    (r"\blabel\w*\b[^?]*\b(?:moving )?boxes\b",
     "Labeling moving boxes: on the top and two sides, the room it goes to and what's inside (\"Kitchen: pots and "
     "pans\"), a color for each room (tape or stickers, with the same color on the new room's door), \"fragile\" or "
     "\"this side up\" where needed, and a number with a list on your phone of what's in each."),
    (r"\bkon ?mari\b|\bmarie kondo\b",
     "The KonMari method (Marie Kondo): declutter by category, not room, in order: clothes, books, papers, miscellaneous, "
     "then sentimental items. Gather every item of a category in one place, hold each one and keep only what \"sparks "
     "joy\", thanking the rest as you let them go. Then give everything a home. Clothes file-folded upright."),
)


# Laundry and clothes, a second round (a laundry sweep, 2026-12-13: 23 of 40 went to the model, and deodorant marks
# got a recipe for making deodorant): rust and paint stains, deodorant marks, fading jeans, a weighted blanket,
# static, whites, workout clothes, smelly and stiff towels, how much detergent, cold water, the care symbols, a hat,
# sneakers, pilling, a no-sew hem, a fitted sheet, storing winter clothes, moths and washing by hand. Checked before
# the exclusion, with the cleaning rows.
LAUNDRY_TWO = (
    # a twenty-third mixed sweep (2026-12-14): laundry troubles said as they are
    # a wool sweater that shrank is craft_rules' unshrinking row, never this one
    (r"\b(?:shirt|jeans|pants|clothes|dress|hoodie)\b[^?]*\bshr[au]nk\b(?![^?]*\b(?:sweater|wool)\b)",
     "Clothes that shrank: cotton can often be stretched back. Soak it 30 minutes in lukewarm water with a "
     "big squirt of hair conditioner or baby shampoo, press the water out without wringing, then gently stretch it to "
     "size and let it dry flat (pinned or weighted). Next time cold water and low heat or hang to dry; a shrunk "
     "synthetic won't come back."),
    (r"\bwhites?\b[^?]*\b(?:turned|went|came out|are) (?:pink|blue)\b",  # gray and dingy are the keeping-white row's: sweep 486
     "Whites that picked up color from a red or a new dark: don't dry them, the heat sets it. Rewash right away in "
     "cold with a color run remover (or an oxygen bleach soak for a few hours, chlorine bleach for all-cotton whites "
     "only). Keep new darks and reds apart for their first few washes."),
    (r"\b(?:wool|sweater)\b[^?]*\bfelted\b",
     "A wool sweater felted: the fibers have locked, so it won't fully come back, but a soak in lukewarm water with "
     "hair conditioner, then gentle stretching while damp and drying flat, can win back a size. Otherwise it's good "
     "felt for mittens, a hat or pot holders. Wool washes cold on a wool cycle or by hand, and dries flat."),
    (r"\b(?:washer|washing machine|dryer)\b[^?]*\blint (?:on|all over) everything\b|\blint all over (?:my |the )?(?:clothes|laundry)\b",
     "Lint all over the laundry: wash towels and fleece apart from darks, don't overload, clean the dryer's lint "
     "screen every load (and the washer's filter if it has one, often behind a small door at the bottom front). A "
     "half cup of white vinegar in the rinse loosens lint, and a short tumble with no heat takes it off after."),
    (r"\bmildew on (?:the |my |a )?shower curtain\b|\bshower curtain\b[^?]*\b(?:mildew\w*|moldy|mold)\b",
     "A mildewed shower curtain or liner: wash it in the machine on warm with a couple of towels (they scrub it), "
     "detergent and a half cup of baking soda, then a half cup of vinegar in the rinse; hang it back to dry spread "
     "out. Spread it wide after each shower and run the fan, and it stays clean longer."),
    (r"\bclothes\b[^?]*\bcome out (?:of the dryer )?wrinkled\b",
     "Clothes coming out wrinkled: take them out as soon as the dryer stops and hang or fold them warm. Don't "
     "overload it, and use permanent press for shirts (it cools down at the end). Wrinkled already: toss them back in "
     "with a damp towel for 10 minutes."),
    (r"\bdryer sheets?\b[^?]*\b(?:spots?|stains?|marks?)\b",
     "Greasy spots from dryer sheets: the softener melted onto the clothes, usually on a hot load that wasn't full. "
     "Rub the spot with a bar of soap or dish soap and rewash warm. Use them on a fuller load and lower heat, or "
     "switch to wool dryer balls."),
    (r"\brust (?:stains?|marks?)\b[^?]*\b(?:clothes|shirt|fabric|laundry|jeans|whites?)\b|\brust\b[^?]*\bout of (?:clothes|fabric)\b",
     "Rust stains on clothes: never bleach (it sets rust). Lemon juice and salt rubbed in, laid in the sun for an "
     "hour or two, then washed; or a rust remover made for fabric (oxalic acid kind, like Whink), following its "
     "label. Check the stain's gone before drying."),
    (r"\bpaint\b[^?]*\b(?:out of|off)\b[^?]*\b(?:clothes|shirt|jeans|fabric|pants)\b",
     "Paint on clothes: act while it's wet. Latex (water-based): scrape off the excess, flush from the back with warm "
     "water, then dish soap worked in and rinsed; dried latex softens with rubbing alcohol. Oil-based: blot, then "
     "paint thinner or turpentine on the back (test first, ventilate), then dish soap and wash. Don't dry it until "
     "it's gone."),
    (r"\bdeodorant (?:marks?|stains?|streaks?)\b|\bdeodorant\b[^?]*\boff (?:my |the )?(?:clothes|shirt|dress)\b",
     "Deodorant marks: rub the white streak with a dry sock, a nylon stocking, a foam dryer sheet or the clothing's "
     "own fabric; a baby wipe for stubborn ones. Built-up stains wash out with a soak in white vinegar and water "
     "(1 to 4) for an hour. Let deodorant dry before dressing."),
    (r"\bjeans\b[^?]*\b(?:fad\w*|keep (?:the )?colou?r|bleed\w*)\b|\b(?:fad\w*)\b[^?]*\bjeans\b",
     "Keeping jeans from fading: wash them less (spot clean between), inside out, in cold water, on a gentle cycle "
     "with a detergent for darks, then hang to dry out of direct sun. A cup of white vinegar in the first wash or two "
     "helps set the dye."),
    (r"\bweighted blankets?\b",
     "Washing a weighted blanket: read its tag. Most have a removable cover: wash that alone, cold, gentle. The "
     "insert: under about 15 lb, a large front-loader on gentle with cold water and mild detergent, then dry flat or "
     "on low (heavier ones need a laundromat machine or spot cleaning). Glass bead fills take low heat; plastic "
     "pellets, no heat."),
    (r"\bstatic\b[^?]*\b(?:clothes|laundry|dryer|cling)\b|\bstatic cling\b|\b(?:clothes|laundry)\b[^?]*\bfull of static\b",
     "Static in clothes: take things out of the dryer while very slightly damp (overdrying causes it), dry synthetics "
     "on low or hang them, use wool dryer balls or a ball of foil in the dryer, or a dryer sheet. A quick fix: a metal "
     "hanger run over the clothes, or a little lotion on your hands."),
    (r"\bkeep\w*\b[^?]*\bwhites? white\b|\bdingy whites\b|\bwhites?\b[^?]*\b(?:turned|went|came out|are|look|getting) (?:grey|gray|dingy|yellow\w*)\b",
     "Keeping whites white: wash them only with whites, in the warmest water the label allows, with an oxygen "
     "bleach (like OxiClean) added; dry in the sun when you can (it bleaches). Don't overload the machine or "
     "overdose detergent (both leave them gray). Dingy ones: soak overnight in hot water with oxygen bleach."),
    (r"\bwash\w*\b[^?]*\b(?:workout|gym|athletic|exercise|running) (?:clothes|gear|shirts?)\b",
     "Washing workout clothes: soon after use (sweat sitting breeds smell), inside out, cold or warm on gentle, with "
     "a sport detergent or a half cup of white vinegar in the rinse. No fabric softener and no high heat: they "
     "clog and ruin the stretch and wicking. Hang them to dry."),
    (r"\b(?:smell\w*|stink\w*|musty|mildew\w*)\b[^?]*\btowels?\b|\btowels?\b[^?]*\b(?:smell\w*|stink\w*|musty)\b",
     "Smelly towels: wash them hot with a cup of white vinegar and no detergent, then again hot with half a cup of "
     "baking soda (separately, not mixed), then dry completely. After that, less detergent, no softener, and hang them "
     "spread out to dry between uses. Never leave wet towels in the washer."),
    (r"\btowels?\b[^?]*\b(?:not absorbent|don'?t absorb|stiff|scratchy|rough)\b",
     "Towels that won't absorb: fabric softener and dryer sheets coat the fibers: stop using them. Strip them with "
     "a hot wash with a cup of vinegar, then another with half a cup of baking soda, and use less detergent from now "
     "on. Wool dryer balls fluff them."),
    (r"\bhow much (?:laundry )?detergent\b",
     "How much detergent: less than the cap's line suggests: for a normal load in a high-efficiency machine about "
     "1 to 2 tablespoons of liquid (a pod for a full load); more only for very dirty loads or hard water. Too much "
     "leaves residue, stiffness, smell and dull colors, and is hard on the machine."),
    (r"^(?![^?]*\b(?:dishes|dish|car|truck|hair|face|hands|vegetables|produce|chicken|meat|rice)\b)(?:[^?]*\b(?:wash|washing)\b[^?]*\bcold water\b|[^?]*\bcold water\b[^?]*\b(?:wash|laundry)\b)",
     "Washing in cold water: yes, for most loads: today's detergents work in cold, it saves most of a wash's energy, "
     "and colors last longer and shrink less. Use warm or hot for sheets, towels, underwear, very dirty or greasy "
     "work clothes, and illness in the house."),
    (r"\blaundry (?:symbols?|tags?|labels?)\b|\bcare (?:symbols?|labels?)\b",
     "Laundry symbols: a tub is washing (dots for heat: one cold, two warm, three hot; a hand for hand wash; a line "
     "underneath for gentle, two for very gentle); a triangle is bleach (an empty one any, striped non-chlorine only, "
     "crossed none); a square with a circle is tumble dry (dots for heat); a plain square with lines, line or flat dry; "
     "an iron with dots for heat; a circle is dry cleaning. An X over any means don't."),
    (r"\b(?:wash|clean)\w*\b[^?]*\b(?:a |my |the )?(?:hats?|baseball caps?|ball caps?)\b",
     "Washing a hat: a cotton or polyester cap by hand in a sink of cool water with a little detergent, scrubbing "
     "the sweatband with a soft toothbrush, rinsed, then dried on a bowl or a towel roll to keep its shape. Wool or "
     "cardboard-brimmed hats: spot clean only. Never a dryer."),
    (r"\bclean\w*\b[^?]*\b(?:sneakers|tennis shoes|running shoes|trainers|canvas shoes|white shoes)\b",
     "Cleaning sneakers: laces and insoles out; brush off dry dirt; scrub with warm water and a little dish soap or "
     "laundry detergent and a soft brush (a magic eraser on white rubber soles). Canvas ones can go in the washer in "
     "a pillowcase on cold and gentle. Stuff with paper and air dry, never in the dryer."),
    (r"\bpill(?:ing|s|ed)\b[^?]*\b(?:sweaters?|clothes|fabric|shirts?)\b|\b(?:sweaters?|fabric)\b[^?]*\bpill(?:ing|s)\b",
     "Pilling: a fabric shaver (lint shaver) or a sweater comb, on the garment laid flat; a disposable razor run "
     "lightly works too. To prevent it: wash inside out on gentle, with like fabrics, and air dry."),
    (r"\bhem\w*\b[^?]*\bwithout sewing\b|\bno[- ]sew hem\b|\bhem tape\b",
     "Hemming without sewing: iron-on fusible hem tape (Stitch Witchery). Fold the hem up to the length you want "
     "and press it, slip the tape inside the fold, and press with a hot iron and a damp cloth for 10 seconds a spot, "
     "following the package. Fabric glue works for a quick fix. It holds through washing, though a sewn hem lasts "
     "longer."),
    (r"\bfold\w*\b[^?]*\bfitted sheets?\b",
     "Folding a fitted sheet: hold it inside out by two adjacent corners, a hand in each; tuck one corner into the "
     "other, then do the same with the other two corners, so you hold two stacked corners in each hand. Lay it flat, "
     "fold the elastic edges in to make a rectangle, then fold it like a flat sheet."),
    (r"\bstor\w*\b[^?]*\b(?:winter|summer|seasonal|out of season) clothes\b",
     "Storing winter clothes: wash or dry clean everything first (stains and body oils draw moths and set in). Store "
     "them in breathable cotton bags or plastic bins with lids, with cedar blocks or lavender, in a cool, dry, dark "
     "place (not an attic or damp basement). Fold sweaters; hang coats in breathable covers. No vacuum bags for down "
     "or wool long term."),
    (r"\bmoths?\b[^?]*\b(?:closet|clothes|wool|sweaters?|drawers?)\b|\bclothes moths?\b",
     "Clothes moths: empty the closet, vacuum it (corners, baseboards, under shelves) and throw the bag away. Wash "
     "everything hot or dry clean it; freeze what can't be washed for 72 hours. Store wool in sealed bins, use cedar "
     "and pheromone traps to catch males and see if they're gone. Larvae eat wool, silk and fur, especially soiled."),
    (r"^(?![^?]*\b(?:car|truck|dishes|dish|hands|boat|bike|windows?)\b)[^?]*\bhand ?wash\w*\b",
     "Washing by hand: a clean sink or basin of cool or lukewarm water with a little gentle detergent (a teaspoon or "
     "so), the clothes submerged and gently squeezed through for a few minutes, soaked up to 30 minutes, then rinsed "
     "in clean water until no suds. Press water out (never wring), roll in a towel, and dry flat or hung."),
)


# A second round of cleaning (a cleaning sweep, 2026-12-13: 26 of 40 went to the model, a ceiling fan's cleaning got
# installing one and a kettle got the coffee maker): soap scum, stainless steel, hardwood floors, a burnt pot, a
# stained mug, baseboards, ceiling fans, blinds, a couch, pet odor, vomit and gum in carpet, a car's inside and seats,
# walls, a stove top, a garbage can, a fridge, a deep-cleaned kitchen, a bathtub, a fireplace, a humidifier, a vacuum
# filter, pillows, sheets and a kettle. Checked before the exclusion, with `CLEANING`.
CLEANING_TWO = (
    # a forty-eighth mixed sweep, 2026-12-15: pests and cleaning said as they are
    (r"\bshowers?\b[^?]*\b(?:has|have|got|is|are) (?:mildew\w*|moldy|mold\w*|black spots)\b|\bmildew\w*\b[^?]*\b(?:in|out of|off|from) (?:the |my |our )?(?:shower|tub|bathtub)\b",  # out of: sweep 581
     "Mildew in the shower: spray it with white vinegar (or a bathroom cleaner), let it sit an hour, scrub and rinse. "
     "For black stains left behind, a mix of 1 part bleach to 10 of water on a sponge, with the fan on and gloves, and"
     " never with vinegar or ammonia (that makes a toxic gas). To keep it off: run the fan 20 minutes after every "
     "shower, squeegee the walls, and leave the curtain or door open to dry. Black in the caulk itself won't wash out:"
     " cut it out and recaulk."),
    (r"\b(?:trash|garbage|kitchen|compost) (?:can|bin|pail)s?\b[^?]*\b(?:stinks?|smells?|reeks?|maggots?)\b",
     "A trash can that stinks: empty it, hose or scrub it with hot water and dish soap, then a rinse with vinegar or a"
     " little bleach water, and let it dry in the sun. A sprinkle of baking soda in the bottom and a sheet of "
     "newspaper soak up drips. Bag and tie meat scraps (or freeze them until trash day), and keep the lid shut. "
     "Maggots: pour boiling water in, then clean it."),
    (r"\bsoap scum\b",
     "Soap scum: spray with equal parts hot white vinegar and dish soap, leave 15 to 30 minutes, scrub with a "
     "non-scratch sponge, and rinse. Heavy buildup: a paste of baking soda and vinegar, or a magic eraser. A squeegee "
     "after each shower keeps it off. Not vinegar on natural stone (marble, travertine): a stone cleaner."),
    (r"\bclean\w*\b[^?]*\bstainless(?: steel)?\b",
     "Cleaning stainless steel: warm water and a drop of dish soap on a microfiber cloth, wiped with the grain, then "
     "dried. Fingerprints: a little white vinegar, then a few drops of mineral or olive oil buffed in with the grain. "
     "No steel wool, bleach or abrasive powders."),
    (r"\bclean\w*\b[^?]*\b(?:hardwood|wood) floors?\b",
     "Cleaning hardwood floors: sweep or vacuum (no beater bar) first, then a barely damp microfiber mop with a "
     "hardwood cleaner or a drop of dish soap in water; never soak it, never steam mops, and skip vinegar and oil "
     "soaps, which dull the finish. Dry any wet spot. Felt pads under furniture, mats at the doors."),
    (r"\b(?:burnt|burned|scorched)\b[^?]*\b(?:pots?|pans?)\b|\b(?:pots?|pans?)\b[^?]*\b(?:burnt|burned|scorched)\b",
     "A burnt pot: cover the bottom with water and a cup of vinegar, bring it to a boil, take it off the heat, add 2 "
     "tablespoons of baking soda (it fizzes), and scrape when it cools. Still stuck: a paste of baking soda and a "
     "little water overnight, or a dryer sheet soaking in hot water. Bar Keepers Friend for stainless; never "
     "abrasives on nonstick."),
    (r"\b(?:stained|tea|coffee)\b[^?]*\bmugs?\b|\bmugs?\b[^?]*\bstain\w*\b",
     "Coffee or tea stains in a mug: a paste of baking soda and a little water rubbed with a damp cloth, or a "
     "denture tablet in hot water for an hour, then rinse. A spoonful of salt with a little vinegar scrubs too."),
    (r"\bclean\w*\b[^?]*\bbaseboards?\b",
     "Cleaning baseboards: vacuum with the brush attachment first, then wipe with warm water and a drop of dish soap "
     "on a microfiber cloth (or a magic eraser on scuffs), and dry. A dryer sheet wiped over them afterwards keeps "
     "dust off a while. A long-handled mop saves the knees."),
    (r"\bclean\w*\b[^?]*\bceiling fans?\b",
     "Cleaning a ceiling fan: switch it off. Slide an old pillowcase over each blade and pull it back, so the dust "
     "falls into the case, not on you. Then wipe each blade with a damp cloth and a little all-purpose cleaner. A "
     "sturdy step stool, never a chair."),
    (r"\bclean\w*\b[^?]*\bblinds\b",
     "Cleaning blinds: close them one way, dust or vacuum with the brush, then the other way. Grimy ones: a sock over "
     "your hand dipped in equal parts warm water and vinegar, wiping each slat, or take them down and soak them in the "
     "tub with dish soap, then hang to dry. Fabric and wood blinds: vacuum and spot-clean only."),
    (r"\bclean\w*\b[^?]*\b(?:couch|sofa|upholstery)\b",
     "Cleaning a couch: check the tag first: W means water-based cleaner, S solvent only, WS either, X vacuum only. "
     "Vacuum it all, sprinkle with baking soda for 20 minutes and vacuum again. Spots: a little dish soap in warm "
     "water (or rubbing alcohol for S), dabbed, never rubbed, tested on a hidden spot."),
    (r"^(?![^?]*\bskunk\w*\b)[^?]*\b(?:pet|dog|cat) (?:odou?rs?|smells?|urine|pee)\b",
     "Pet odor: an enzyme cleaner (it breaks down urine; ordinary cleaners don't), soaked in where the smell is and "
     "left to dry; a black light finds old spots. Wash pet bedding hot weekly, baking soda on carpets and furniture "
     "overnight then vacuumed, and air the house. Never ammonia: it smells like urine to them."),
    (r"\b(?:vomit|throw ?up|puke)\b[^?]*\bcarpet\b|\bcarpet\b[^?]*\b(?:vomit|throw ?up|puke)\b",
     "Vomit on carpet: gloves on, scrape up the solids with a spatula, then cover it thickly with baking soda for 15 "
     "minutes and vacuum it. Then blot with a cloth and a tablespoon of dish soap and a tablespoon of white vinegar in "
     "2 cups of warm water, rinse with plain water, and blot dry. An enzyme cleaner takes the last smell."),
    # sweep 493: gum in hair got the carpet's answer; crayon on a wall (the model's)
    (r"\bgum\b[^?]*\b(?:out of|in|from) (?:my |her |his |the |their |your |a )?(?:kid'?s |child'?s |dog'?s )?hair\b",
     "Gum out of hair: work a spoonful of peanut butter, vegetable oil, coconut oil or mayonnaise into the gum with "
     "your fingers until it loosens and slides down the strands, comb it out with a fine comb, then shampoo. Ice "
     "rubbed on it to harden it also helps lift it off. No scissors needed, most of the time."),
    (r"\bcrayons?\b[^?]*\b(?:wall|walls|paint|drywall)\b|\b(?:wall|walls)\b[^?]*\bcrayons?\b",
     "Crayon off a wall: a dab of baking soda on a damp sponge, rubbed gently, lifts most of it; a melamine eraser "
     "(Magic Eraser) does it faster, but go light on flat paint, which it can polish shiny. A hair dryer on warm "
     "softens heavy marks so they wipe off with a cloth. Test on a hidden spot first; WD-40 works too, then wash the "
     "spot with dish soap."),
    (r"\bgum\b[^?]*\b(?:carpet|rug|clothes|hair|couch|fabric)\b",
     "Gum out of carpet or fabric: freeze it with ice in a bag until it's brittle, then chip it off with a spoon or "
     "butter knife. The rest: a little rubbing alcohol or a dab of peanut butter or oil worked in, then dish soap and "
     "water to clean the oil out."),
    (r"\bclean\w*\b[^?]*\b(?:inside of (?:my |the )?(?:car|truck)|(?:car|truck)(?:'s)? (?:inside|interior))\b|\b(?:car|truck) interior\b",
     "Cleaning a car's inside: everything out, floor mats out and shaken, then vacuum from the top down (seats, "
     "between them, the floor, the trunk). Wipe the dash, doors and console with a damp microfiber cloth and an "
     "interior cleaner (no greasy shine products on the wheel or pedals). Glass last with a glass cleaner. Mats "
     "scrubbed and dried before they go back."),
    (r"\bclean\w*\b[^?]*\b(?:car|truck) seats?\b|\b(?:car|truck) seats?\b[^?]*\bclean\w*\b",
     "Cleaning car seats: vacuum first. Cloth: an upholstery cleaner or a little dish soap in warm water, scrubbed "
     "with a soft brush, then blotted and left to dry with the windows open. Leather: a leather cleaner on a cloth, "
     "then a conditioner. Test on a hidden spot."),
    (r"\bclean\w*\b[^?]*\b(?:painted )?walls\b|\bwash\w*\b[^?]*\bwalls\b",
     "Cleaning walls: dust them first with a dry microfiber mop. Then warm water with a little dish soap, a sponge "
     "wrung nearly dry, working from the bottom up (drips run clean over clean wall, not over dirty), and rinse. Flat "
     "paint is delicate: gentle, and test first. A magic eraser for scuffs, lightly."),
    (r"\bclean\w*\b(?![^?]*\bglass\b)[^?]*\b(?:stove ?top|cooktop|burners|range top)\b",
     "Cleaning a stove top: cool first. Gas: grates and caps soaking in hot soapy water, the top wiped with dish soap "
     "and a sponge, baked-on spots under a baking soda paste. Electric coils: wipe them, soak the drip pans. Glass: "
     "a cooktop cleaner or baking soda and vinegar, then a razor scraper at a low angle for burnt bits."),
    (r"\bclean\w*\b[^?]*\b(?:garbage|trash) (?:can|bin)s?\b",
     "Cleaning a garbage can: rinse it out with a hose, then scrub inside with hot water, dish soap and a long brush, "
     "a cup of vinegar or a little bleach in water for the smell (never both). Dry it upside down in the sun. A "
     "sprinkle of baking soda in the bottom and bags tied tight keep it fresher."),
    (r"\bclean\w*\b[^?]*\b(?:fridge|refrigerator)\b(?! coils)",
     "Cleaning a fridge: everything out (and expired things thrown away), shelves and drawers out to wash in warm "
     "soapy water, the inside wiped with a solution of 2 tablespoons of baking soda in a quart of warm water (no "
     "harsh cleaners where food goes), the door gaskets too. Dry before refilling. An open box of baking soda for "
     "smells."),
    (r"\bdeep clean\w*\b[^?]*\bkitchen\b",
     "Deep-cleaning a kitchen, top to bottom: cabinet tops and the range hood filter, then cabinet fronts "
     "(degreaser), the fridge inside and out, the oven and stove top, the microwave, small appliances, the backsplash "
     "and counters, the sink and disposal (ice and lemon), the dishwasher filter, and the floor last, edges included. "
     "One area a day works too."),
    (r"\bclean\w*\b[^?]*\b(?:bath ?tub|tub)\b",
     "Cleaning a bathtub: spray it with a bathroom cleaner (or hot vinegar and dish soap for soap scum), leave 10 "
     "minutes, scrub with a non-scratch sponge, rinse. A baking soda paste for stains. Acrylic and fiberglass: no "
     "abrasives. A jetted tub: run it with hot water and dishwasher detergent to clear the pipes."),
    (r"\bclean\w*\b[^?]*\bfireplace\b",
     "Cleaning a fireplace: the ashes cold (at least 24 hours, better 48), a dust mask, shoveled into a metal can with "
     "a lid, kept outside away from the house. Sweep, then scrub the firebox brick with a stiff brush and water with a "
     "little dish soap (or TSP substitute) and rinse lightly. Glass doors: a fireplace glass cleaner or wet ash on a "
     "paper towel. The chimney swept and inspected yearly."),
    (r"\bclean\w*\b[^?]*\bhumidifier\b",
     "Cleaning a humidifier, weekly: unplug it, empty it, fill the tank with white vinegar (or 1 part to 4 of water) "
     "for 30 minutes to loosen scale, scrub with a soft brush, rinse well, and dry. Use distilled water if you can "
     "(no white dust), and change the water daily: standing water grows mold and bacteria."),
    (r"\bclean\w*\b[^?]*\bvacuum(?: cleaner)?(?:'s)? filters?\b|\bvacuum filters?\b",
     "Cleaning a vacuum filter: unplug it. Foam and washable filters: tap out the dust outside, rinse in cold water "
     "(no soap unless the maker says), and dry for a full 24 hours before putting back. Paper and HEPA filters marked "
     "not washable: tap out and replace every 6 to 12 months. Empty the bin before it's full."),
    (r"\b(?:clean|wash)\w*\b[^?]*\bpillows?\b",
     "Washing pillows: most down and polyester pillows go in the washer, two at a time for balance, on a gentle warm "
     "cycle with a little detergent and an extra rinse, then dried on low with dryer or tennis balls until completely "
     "dry (damp pillows mold). Memory foam: spot clean only, and air it. Every 3 to 6 months; replace every 1 to 2 "
     "years."),
    (r"\bhow often\b[^?]*\b(?:wash|change)\b[^?]*\b(?:sheets|bedding|pillowcases)\b",
     "Washing sheets: once a week (every 3 to 4 days for pillowcases, more if you're ill or sweat a lot), in the "
     "warmest water the label allows. Pillows every few months, the mattress protector monthly, blankets and "
     "comforters every few months."),
    (r"\b(?:clean|descal\w*)\b[^?]*\bkettle\b",
     "Descaling a kettle: fill it half with equal parts white vinegar and water (or a tablespoon of citric acid in "
     "water), bring it to a boil, let it sit an hour, then pour out, wipe, and boil plain water once or twice to "
     "rinse. Monthly in hard water."),
)


# a dryer, oven or freezer that isn't the kitchen's or laundry's (a hair dryer, a camper's fridge, a grain dryer)
_NOT_APPLIANCE = re.compile(r"\b(?:hair|blow|grain|food|clothes ?line) dryers?\b|\b(?:car|truck|camper|rv|boat|van|"
                            r"trailer|dorm|mini|solar|propane|12 ?v(?:olt)?)\b", re.I)
_NOT_HOUSE = re.compile(r"\b(?:car|cars|truck|trucks|van|vehicle|tractor|camper|rv|trailer|boat|oven|fridge|refrigerator|"
                        r"freezer|dishwasher|microwave|generator|inverter|solar|charge controller|brooder|heat lamp|"
                        r"chicks?|coop|hen ?house|greenhouse|barn|stock tank|tank heater|pond|pool|hot tub|dog|cat|"
                        r"goat|cow|pig|horse|bird bath|hair dryer|grain dryer|food dryer|blow dryer|toilet paper|"
                        r"blood pressure|roof of (?:my|the) mouth|roof rack|drain field|septic field|hydrant|hose "
                        r"(?:faucet|bib)|outdoor faucet|spigot|disposal of)\b", re.I)
# heat, smoke or sparks at the electrics come first, whatever the question (the review)
_HOT_ELECTRIC = re.compile(r"\b(?:breakers?|outlets?|gfci|gfi|plugs?|switch(?:es)?|panel|wires?|wiring)\b[^?]*\b(?:burn\w*|"
                           r"smok\w*|melt\w*|spark\w*|scorch\w*|hot|warm|buzz\w*|crackl\w*)\b|\b(?:burn\w*|smok\w*|melt\w*|"
                           r"spark\w*|scorch\w*)\b[^?]*\b(?:breakers?|outlets?|gfci|gfi|plugs?|panel|wires?|wiring)\b|\b(?:warm|hot) (?:light )?(?:outlets?|"
                           r"switch(?:es)?|plugs?|breakers?)\b", re.I)  # "a warm light switch": sweep 385
HOT_ELECTRIC = ("Heat, burning smells, sparks or a melted outlet are a fire starting: leave that breaker off (or switch it "
                "off if you can reach the panel from a dry floor), unplug what's on it, and don't reset it. Smoke or "
                "heat in a wall or the panel, or a smell that keeps coming: get out and call your emergency number. Then an electrician "
                "before that circuit's used again.")


# Cleaning and household chemicals (a cleaning sweep, 2026-12-10: each went to the model). Checked before
# `_NOT_HOUSE`, since a dog's skunk smell or sap on a truck is cleaning, not a vehicle's or an animal's trouble.
CLEANING = (
    # a laundry and cleaning sweep (2026-12-11: each went to the model); first, so the pan's cast iron row never takes a sink
    (r"\bhow (?:do|can|should) (?:i|we|you) (?:get|remove|clean) (?:a |the )?grass stains?\b",
     "Grass stains: don't use hot water first, it sets them. Work liquid laundry detergent (one with enzymes) into t"
     "he stain, let it sit 15 minutes, then wash in the warmest water the label allows. Stubborn: dab with rubbing a"
     "lcohol or white vinegar first, rinse, then detergent. Check it's gone before drying."),
    # sweep 380: champagne, beer, soda or punch on the carpet (the model's): sugar and drink, not a dye
    (r"\b(?:champagne|sparkling (?:wine|cider)|beer|soda|pop|punch|white wine|juice|cider)\b[^?]*\b(?:out of|off|from|on|spilled on)\b[^?]*"
     r"\b(?:carpet|rug|couch)\b|\bspilled (?:champagne|beer|soda|punch|white wine)\b",
     "Champagne, beer, soda or punch on the carpet: blot (never rub) with a white towel, then blot with a mix of a "
     "teaspoon of dish soap and a tablespoon of white vinegar in 2 cups of warm water, and rinse by blotting with plain "
     "water so no sugar is left to go sticky and gather dirt. Press a dry towel on it under something heavy overnight. "
     "A red punch or juice is a dye: treat it like red wine."),
    # sweep 486: red wine on clothes (the model's)
    (r"\b(?:red )?wine\b[^?]*\b(?:out of|off|from|on)\b[^?]*\b(?:shirt|clothes|blouse|dress|pants|jeans|tablecloth|napkin|fabric|sweater|sheets?)\b",
     "Red wine on clothes: blot it, then rinse cold water through the back of the stain right away. Cover it with salt "
     "or baking soda to pull it out, or soak it in a mix of a little dish soap and 3% hydrogen peroxide (whites and "
     "colorfast fabric only; test a seam), then wash cold with an oxygen bleach. Check it before the dryer: heat sets "
     "what's left, so repeat until it's gone. Dried in already: soak overnight in oxygen bleach."),
    # sweep 613: a wine stain on clothes, and grease on kitchen cabinets (each went to the model); carpet keeps its own
    (r"^(?![^?]*\b(?:carpet|rug|couch|sofa|upholstery|mattress)\b)[^?]*\b(?:remove|get out|get rid of|clean|out of)\b[^?]*\b(?:red )?wine (?:stains?|spills?)\b"
     r"|^(?![^?]*\b(?:carpet|rug|couch|sofa|upholstery|mattress)\b)[^?]*\b(?:get|remove)\b[^?]*\bwine\b[^?]*\bout of\b[^?]*\b(?:clothes|shirt|tablecloth|fabric|jeans|dress|napkin)\b",
     "A red wine stain on clothes or a tablecloth: blot it (don't rub), then flush it from the back with cold water. "
     "Work in a drop of dish soap, or a paste of dish soap and hydrogen peroxide on whites and colorfast fabric (test "
     "a seam), let it sit 20 to 30 minutes, rinse, then wash cold with an oxygen bleach. Check it before the dryer: "
     "heat sets it. Dried in: soak overnight in oxygen bleach. On carpet, ask about carpet."),
    (r"\b(?:grease|greasy|grime|sticky)\b[^?]*\b(?:kitchen )?cabinets?\b|\bcabinets?\b[^?]*\b(?:grease|greasy|sticky)\b",
     "Grease on kitchen cabinets: warm water with a good squirt of dish soap (it cuts grease), wiped on with a soft "
     "cloth, then a clean damp cloth and dry. Stubborn, sticky film: a paste of baking soda and a little water or "
     "vegetable oil rubbed gently with the grain, or a citrus degreaser; on painted doors, test a hidden spot first. "
     "Skip abrasive pads on finished wood. Wipe above the stove weekly so it never builds up."),
    (r"\bhow (?:do|can|should) (?:i|we|you) (?:get|remove|clean) (?:red )?wine (?:stains? )?(?:out of|from|off) (?:a |the |my )?(?:carpet|rug|couch)\b",
     "Red wine on carpet: blot (never rub) with a white cloth to soak up all you can. Pour a little cold water on it"
     " and blot again. Then a mix of 1 tablespoon dish soap, 1 tablespoon white vinegar and 2 cups warm water: dab o"
     "n, blot, repeat. For what's left, a paste of 3 parts hydrogen peroxide to 1 part dish soap on light carpet onl"
     "y (test a hidden spot; it can bleach). Rinse with cold water and blot dry."),
    (r"\bhow (?:do|can|should) (?:i|we|you) (?:get|remove|clean) (?:a )?coffee (?:or tea )?stains?(?: out(?: of (?:a |my |the )?(?:shirt|clothes|carpet|mug|cup|cups|mugs))?)?\b",
     "Coffee stains: on clothes, rinse from the back with cold water right away, rub in liquid detergent, let it sit"
     " 5 minutes, and wash in warm water; a soak in an oxygen bleach solution for older stains. On carpet, blot, the"
     "n a mix of dish soap, white vinegar and warm water, blot and rinse. In mugs, scrub with a paste of baking soda"
     " and water."),
    (r"\bhow (?:do|can|should) (?:i|we|you) (?:get|remove|clean) ink (?:out of|from|off) (?:a |my |the )?(?:shirt|clothes|pants|jeans|fabric|couch)\b|\bhow (?:do|can|should) (?:i|we|you) (?:get|remove|clean) (?:a )?(?:pen|ink) stains?\b|"
     r"\b(?:ink|pen) (?:on|all over) (?:my |the |a )?(?:shirt|clothes|pants|jeans|couch)\b",
     "Ink on fabric: lay the stain face down on a paper towel and dab the back with rubbing alcohol (or hand sanitiz"
     "er) on a cloth, moving the towel to a clean spot as the ink lifts. Then rub in liquid detergent and wash in th"
     "e warmest water the label allows. Test the alcohol on a hidden seam first. Don't dry it until it's gone."),
    (r"\bhow (?:do|can|should) (?:i|we|you) (?:get|remove|clean) mud (?:out of|from|off) (?:my |the )?(?:clothes|jeans|pants|carpet)\b|\bhow (?:do|can|should) (?:i|we|you) (?:get|remove|clean) mud stains?\b",
     "Mud: let it dry completely, then brush or scrape off all you can and shake it out (wet mud only smears). Rub i"
     "n liquid detergent, soak 30 minutes in cool water, then wash in warm. Red clay may need a stain remover or an "
     "oxygen bleach soak. On carpet, let it dry, vacuum, then dab with a little dish soap and water."),
    (r"\bhow (?:do|can|should) (?:i|we|you) wash (?:a |my |the )?down (?:jacket|coat|vest|comforter|sleeping bag)\b",
     "Washing a down jacket: zip it up, front-loader or a top-loader without the center agitator, cold or warm gentl"
     "e cycle, with a down wash (or a little mild detergent, no softener). Extra rinse. Dry on low with 2 or 3 clean"
     " tennis balls to break up clumps, for 2 to 3 hours until no clumps are left; damp down mildews."),
    (r"\bhow (?:do|can|should) (?:i|we|you) (?:keep|stop) (?:my )?clothes (?:from )?shrink\w*\b|\bhow (?:do|can|should) (?:i|we|you) not shrink (?:my )?clothes\b",
     "Keeping clothes from shrinking: heat does it. Wash in cold water, use the gentle cycle for knits and wool, and"
     " hang dry or tumble on low, taking them out while still a little damp. Cotton is most likely to shrink the fir"
     "st time; read the label for wool and anything marked hand wash."),
    (r"\bwhat (?:water )?temperature (?:should|do) (?:i|we|you) wash (?:my |the )?(?:clothes|laundry|whites|darks|towels|sheets|colors)\b",
     "Wash temperature: cold for most everyday clothes, darks and colors (it saves energy and fading). Warm for whit"
     "es, towels and fairly dirty clothes. Hot for sheets, towels and cloth when someone's been sick, and for very g"
     "reasy work clothes. Blood, wine and protein stains: cold first, since hot sets them. The label rules."),
    (r"\bhow (?:do|can|should) (?:i|we|you) (?:whiten|brighten) (?:my )?(?:white|whites)(?: clothes| shirts| socks| sheets)?(?: without bleach| naturally)?\b",
     "Whitening without chlorine bleach: soak in hot water (if the label allows) with oxygen bleach (sodium percarbo"
     "nate) for a few hours or overnight, then wash. Or add half a cup of baking soda to the wash and a cup of white"
     " vinegar to the rinse. Drying in the sun bleaches naturally. Wash whites separately, and don't overload the ma"
     "chine."),
    (r"\bhow (?:do|can|should) (?:i|we|you) (?:hang |air )?dry (?:my )?(?:clothes|laundry) (?:inside |indoors )?(?:in (?:the )?winter|when it'?s cold|inside|indoors)\b",
     "Drying clothes in winter: outside on a cold, dry, windy day they freeze-dry, slowly but well (bring them in st"
     "iff and they finish fast inside). Indoors, a rack near (not on) a wood stove or heater, spaced so air moves, w"
     "ith a fan or the bathroom fan on. Spin them an extra time first. Indoor drying adds a lot of moisture, which h"
     "elps a dry winter house; watch for condensation on windows."),
    (r"\bhow (?:do|can|should) (?:i|we|you) iron (?:a |my |the )?(?:dress )?shirt\b",
     "Ironing a shirt: set the iron by the fabric (cotton hot, with steam; synthetics low). Iron it a little damp. O"
     "rder: collar (back then front), cuffs, sleeves (laid flat, seam to seam), then the body: one front panel, arou"
     "nd the back over the board's narrow end, the other front. Hang it right away on a hanger and button the top bu"
     "tton."),
    (r"\bhow (?:do|can|should) (?:i|we|you) (?:get|take) (?:the )?wrinkles out(?: of (?:a |my )?(?:shirt|clothes))? without an iron\b|\bhow (?:do|can|should) (?:i|we|you) de-?wrinkle (?:a |my )?(?:shirt|clothes)\b",
     "Wrinkles without an iron: hang it in the bathroom while you run a hot shower for 15 minutes. Or toss it in the"
     " dryer for 10 minutes with a few ice cubes or a damp towel, and hang it right away. A spray of water mixed wit"
     "h a little fabric softener, smoothed by hand and hung up, also works. A flat iron does collars."),
    (r"\bhow (?:do|can|should) (?:i|we|you) (?:remove|get rid of|get) (?:a |the )?(?:bad )?(?:smell|odor|odour)s? (?:out of|from|in) (?:a |my |the )?(?:car|truck)\b",
     "A smell in a car: find and remove the cause first (old food, spilled milk, a wet carpet, the cabin air filter)"
     ". Vacuum everything, then sprinkle baking soda on the carpets and seats, leave it overnight and vacuum again. "
     "Wipe hard surfaces with diluted white vinegar. Leave an open box of baking soda or a bowl of activated charcoa"
     "l inside. Change the cabin air filter. Smoke smell may need the headliner cleaned too."),
    (r"\bhow (?:do|can|should) (?:i|we|you) (?:clean|get rid of) (?:a |the )?(?:stained toilet|toilet (?:bowl )?(?:stains|ring)|ring in (?:the |my )?toilet)\b",
     "A stained toilet: for the hard-water ring, pour in 2 cups of white vinegar, sprinkle baking soda over it, let "
     "it sit a few hours or overnight, then scrub. A pumice stone (wet) takes off what's left without scratching por"
     "celain. Never mix toilet cleaner or bleach with vinegar or other cleaners; it can make toxic gas."),
    (r"\bhow (?:do|can|should) (?:i|we|you) clean (?:a |my |the )?(?:glass|ceramic|smooth ?top|glass ?top) (?:stove ?top|cooktop|stove)\b",
     "A glass stove top: cool first. Spray with white vinegar, sprinkle baking soda on it, lay a hot damp towel over"
     " it for 15 minutes, then wipe. For burnt-on spots, a razor scraper held flat at a low angle. Polish with vineg"
     "ar and a dry cloth. Never use steel wool or scouring powder; they scratch it."),
    (r"\bhow (?:do|can|should) (?:i|we|you) (?:disinfect|sanitize|kill germs)(?: \w+)? without bleach\b",
     "Disinfecting without bleach: 3 percent hydrogen peroxide, sprayed on and left wet for a few minutes before wip"
     "ing, kills most germs. Rubbing alcohol (70 percent) on hard surfaces, left 30 seconds. Clean the dirt off firs"
     "t, since germs hide under it. Vinegar and baking soda clean well but don't reliably disinfect. Never mix perox"
     "ide and vinegar in one bottle."),
    (r"\bhow (?:do|can|should) (?:i|we|you) clean (?:a |my |the )?(?:enamel(?:ed)? |porcelain )?cast[- ]iron (?:sink|tub|bathtub)\b",
     "A cast iron sink or tub is enamel over iron: clean it gently so you don't wear the glaze. Dish soap and warm w"
     "ater, or a paste of baking soda and water on a soft sponge for stains; a little hydrogen peroxide on stubborn "
     "ones. No steel wool, scouring powder or acid cleaners left to sit. Dry it after use, and fix chips with an ena"
     "mel repair kit so the iron doesn't rust."),
    # never mixing bleach: first, since it's the dangerous one
    (r"\bbleach\b[^?]*\b(?:mix|mixed|mixing|combine|together|with)\b[^?]*\b(?:vinegar|ammonia|alcohol|windex|"
     r"cleaners?|toilet bowl cleaner|lysol|acid)\b|\b(?:mix|mixed|mixing|combine)\b[^?]*\b(?:vinegar|ammonia|alcohol)\b"
     r"[^?]*\bbleach\b|\b(?:mix|mixed|mixing|combine)\b[^?]*\bbleach\b[^?]*\b(?:vinegar|ammonia|alcohol|windex|"
     r"cleaners?|lysol|acid)\b",
     "No, never. Bleach and vinegar (or any acid, like toilet bowl cleaner) make chlorine gas; bleach and ammonia "
     "(glass cleaners, some floor cleaners, urine) make chloramine gas; bleach and rubbing alcohol make chloroform. "
     "Use one cleaner, rinse, then the next. If you already mixed them: leave the room, open windows, and if anyone "
     "coughs, wheezes or is short of breath, call poison control or your emergency number."),
    (r"\brust\b[^?]*\b(?:off|remove|removing|clean)\b[^?]*\b(?:tools?|wrench\w*|pliers|saw|axe|blade|shovel|metal)\b|"
     r"\b(?:remove|get|clean)\b[^?]*\brust\b(?![^?]*\bstains?\b)[^?]*\b(?:tools?|wrench\w*|pliers|axe|blade|"
     r"shovel|chisel|file|vise|metal)\b|\bclean\w* (?:my |the |our |some |old )?rusty (?:garden |hand )?(?:tools|wrenches|pliers|shovels?)\b",  # rusty tools: sweep 527
     "Rust off tools: light rust, a wire brush or steel wool with a little oil. Heavier, soak overnight in white "
     "vinegar (or a citric acid bath), scrub, rinse, dry right away and oil it, or it flash-rusts. Electrolysis "
     "(a battery charger, washing soda and a scrap of steel) for badly rusted pieces, outdoors. Keep them oiled and "
     "dry after."),
    # sweep 480: what can go where in the kitchen (each went to the model once sweep 479 stopped canning's "never"
    # taking "can X go in the oven")
    (r"\b(?:glass|pyrex|corning ?ware|anchor hocking)\b[^?]*\b(?:oven|microwave|broil\w*|stove ?top|freezer)\b",
     "Glass bakeware (Pyrex and the like) is fine in the oven, the microwave and the dishwasher, and freezer to fridge. "
     "What breaks it is a fast temperature change: never from the freezer straight into a hot oven, onto a wet or "
     "cold counter hot, or under the broiler or on a stove burner. Let the oven preheat fully, and add a little "
     "liquid to an empty dish. Drinking glasses with metal trim never go in the microwave."),
    (r"\b(?:plastic|tupperware|takeout container|deli container|cool whip)\b[^?]*\bmicrowav\w*\b|\bmicrowav\w*\b[^?]*\bplastic\b",
     "Plastic in the microwave: only containers marked microwave-safe (the symbol with wavy lines), and even then "
     "lid off or vented. Takeout tubs, margarine and yogurt tubs and cling film touching food can warp or leach into "
     "hot fatty food; move food to glass or a ceramic plate to heat it. Old, scratched or cloudy plastic is ready to "
     "retire."),
    (r"\b(?:styrofoam|styro|foam (?:cup|plate|container|box))\b",
     "Styrofoam in the microwave: only if it's marked microwave-safe. Plain foam takeout boxes and cups can melt or "
     "warp and leach into hot, greasy food. Put the food on a plate first. Foam never goes in the oven."),
    (r"\b(?:foil|aluminum foil|tin ?foil|parchment(?: paper)?)\b[^?]*\bair ?fryer\b|\bair ?fryer\b[^?]*\b(?:foil|parchment)\b",
     "Foil or parchment in an air fryer: yes, in the basket under the food, weighed down by it, and never loose "
     "(the fan lifts it into the heating element, where it can burn). Leave space around the edges so air can move, "
     "or the food won't crisp. Perforated air fryer liners work best. Don't preheat with an empty liner in it."),
    (r"\bparchment(?: paper)?\b[^?]*\b(?:oven|bake|broil\w*)\b|\b(?:wax(?:ed)? paper)\b[^?]*\b(?:oven|bake)\b",
     "Parchment in the oven: yes, it's made for it, safe to about 420 to 450 F (the box says); above that it browns and "
     "can char, and it never goes under the broiler or touching the element. Wax paper is not parchment: its wax "
     "melts and smokes in the oven, so keep it for wrapping and the counter."),
    (r"\b(?:mason|canning|glass) jars?\b[^?]*\bfreez\w*\b|\bfreez\w*\b[^?]*\b(?:in )?(?:mason|canning|glass) jars?\b",
     "Mason jars in the freezer: use wide-mouth or straight-sided jars (the shoulders of a regular-mouth jar crack "
     "as the food expands), leave an inch of headspace (1 1/2 for liquids), cool the food in the fridge first, and "
     "leave the lid loose until it's frozen. Thaw in the fridge, never in hot water."),
    (r"\bhot (?:pan|pot|skillet|dish|glass|casserole|baking dish|cookie sheet)\b[^?]*\b(?:cold|ice) water\b|\bcold water\b[^?]*\bhot (?:pan|pot|skillet)\b",
     "A hot pan in cold water: don't. The sudden change warps thin pans so they rock on the burner, can crack cast "
     "iron and enamel, and shatters glass. Let it cool on the stove or a trivet first, or add hot water to soak it."),
    (r"\b(?:stainless(?: steel)?|wood(?:en)?|cutting boards?|cast ?iron|instant pot|pressure cooker|knives|copper|nonstick|aluminum|insulated|"
     r"thermos|yeti|tumbler)\b[^?]*\b(?:lid|seal|ring|pans?|pots?|boards?)?[^?]*\bdishwasher\b",
     "What goes in the dishwasher: stainless steel pots, pans and flatware, glass, most ceramic, and an Instant Pot's "
     "lid, inner pot and sealing ring (top rack for the ring; take the small anti-block shield and float valve off "
     "first). What doesn't: wooden boards and spoons (they crack and warp), cast iron (it rusts), good knives (they "
     "dull and the handles loosen), copper, aluminum (it darkens), nonstick (the coating wears faster), and insulated "
     "tumblers unless they say dishwasher-safe."),
    (r"\b(?:ceramic|stoneware|porcelain|china)\b[^?]*\b(?:mug|cup|plate|bowl|dish)?\b[^?]*\bmicrowav\w*\b|\bmicrowav\w*\b[^?]*\b(?:ceramic|mug)\b",
     "Ceramic in the microwave: most plain glazed mugs, plates and bowls are fine. Not ones with metal trim, gold or "
     "silver paint or a metallic glaze (they spark), and old handmade pottery whose glaze may contain lead. Test an "
     "unknown one: microwave it empty beside a cup of water for 30 seconds; if the dish is hot, keep it out."),
    (r"\bpaper (?:plates?|towels?|bowls?|cups?|bags?)\b[^?]*\bmicrowav\w*\b|\bmicrowav\w*\b[^?]*\bpaper (?:plates?|towels?|bags?)\b",
     "Paper in the microwave: plain white paper plates, bowls and paper towels are fine for reheating. Not foil-lined "
     "or plastic-coated ones, recycled paper (it can hold metal bits) or brown paper bags, which can catch fire. Don't "
     "run it long empty."),
    (r"\bsilicone\b[^?]*\b(?:oven|bake|baking|microwave|freezer|air ?fryer)\b",
     "Silicone bakeware in the oven: yes, good silicone handles about 425 to 500 F (check its rating), and the "
     "microwave, freezer and dishwasher too. Set it on a metal sheet, since it's floppy when full and hot. Never under "
     "the broiler or on a burner. Pinch it and twist: white showing means filler, which doesn't hold up to heat."),
    # sweep 479: cast iron in the oven, a stained stainless pan, an enameled Dutch oven, a cracked wooden spoon
    (r"\bcast ?iron\b[^?]*\b(?:go|goes|be|put|use\w*)\b[^?]*\b(?:oven|broiler|grill|campfire|fire)\b|\bcast ?iron\b[^?]*\boven[- ]safe\b",
     "Cast iron in the oven: yes, bare cast iron is oven-safe at any home oven heat, under the broiler, on a grill or "
     "over a campfire. Watch only a wooden or plastic handle, and the handle itself gets as hot as the pan: use a mitt "
     "every time. Don't plunge a hot pan into cold water (it can crack); let it cool first."),
    (r"\bstainless(?: steel)?\b[^?]*\b(?:pan|pot|skillet)s?\b[^?]*\b(?:stain\w*|discolou?r\w*|rainbow|white spots?|burnt|brown)\b|"
     r"\b(?:stain\w*|discolou?r\w*|rainbow|white spots?)\b[^?]*\bstainless\b",
     "A stained stainless pan: Bar Keepers Friend (or a paste of baking soda and water) rubbed on with a damp sponge, "
     "with the grain, then rinsed, takes off brown stains and burnt-on grease. A rainbow tint is heat, and white spots "
     "are minerals: a splash of white vinegar wiped on clears both. Stuck-on food: simmer water with a spoon of "
     "baking soda in it for 10 minutes and scrape with a wooden spatula. Skip steel wool, which scratches."),
    (r"\b(?:enamel(?:ed|led)?|le creuset|staub)\b[^?]*\b(?:dutch oven|pot|pan|cast iron)?\b[^?]*\b(?:clean\w*|stain\w*|burnt|scorch\w*)\b|"
     r"\bclean\w*\b[^?]*\benamel(?:ed|led)?\b",
     "Cleaning an enameled Dutch oven: soak it in warm soapy water, then a nylon scrubber. Burnt on or stained: "
     "simmer water with 2 tablespoons of baking soda for 10 minutes, cool, and scrub; a paste of baking soda or Bar "
     "Keepers Friend on the stain left overnight for the rest. No steel wool or metal scrapers (they chip the "
     "enamel), and let it cool before it meets cold water. Light staining inside is normal and harmless."),
    (r"\bwood(?:en)? (?:spoon|spatula|utensil|ladle)s?\b[^?]*\b(?:crack\w*|split\w*|fuzzy|rough|dry)\b",
     "A cracked wooden spoon: a hairline crack on the surface can be sanded smooth and oiled with food-grade mineral "
     "oil; a crack you can see into, or one that's split along the bowl, holds food and bacteria, so replace it. Keep "
     "them out of the dishwasher and don't leave them soaking, and oil them now and then so they don't dry and crack. "
     "A fuzzy, rough spoon just wants a light sanding and oil."),
    (r"\bcast ?iron\b[^?]*\b(?:clean|cleaning|wash|season|seasoning|rust\w*|sticky)\b|\b(?:clean|season|wash)\w*\b[^?]*"
     r"\bcast ?iron\b",
     "Cast iron: wash it warm, with a little soap if you like (modern soap won't strip seasoning), scrub stuck food "
     "with coarse salt or a chainmail scrubber, never soak it. Dry it on a burner until it's bone dry, then wipe a "
     "thin coat of oil on while it's warm. Rusty: scrub the rust off, then season it: a very thin coat of oil all "
     "over, wiped nearly off, upside down in a 450 to 500 F oven for an hour, two or three times."),
    (r"\bfruit flies\b|\bgnats?\b[^?]*\b(?:kitchen|house|rid)\b",
     "Fruit flies: get rid of what feeds them (ripe fruit out or in the fridge, the trash and compost bin emptied, the "
     "drain cleaned with boiling water). Trap them: a jar of cider vinegar with a drop of dish soap, covered with "
     "plastic wrap poked with small holes. A few days of both and they're gone; gnats around houseplants are fungus "
     "gnats, from soil kept too wet."),
    (r"\bstains?\b[^?]*\b(?:carpet|rug|couch|upholstery)\b|\b(?:carpet|rug)\b[^?]*\bstains?\b",
     "A carpet stain: blot, never rub, from the outside in. Cold water first (hot sets protein stains like blood). "
     "Then a few drops of dish soap in a cup of warm water, blot, rinse with plain water and blot dry. Pet urine: an "
     "enzyme cleaner. Old or set stains: hydrogen peroxide works on light carpet, tested on a hidden spot first."),
    (r"\bclean\w*\b[^?]*\b(?:washing machine|washer)\b|\b(?:washing machine|washer)\b[^?]*\b(?:smells?|stinks?|clean)\b",
     "Cleaning a washing machine, monthly: run the hottest, longest empty cycle with 2 cups of white vinegar (or a "
     "washer cleaner), then a second with half a cup of baking soda. A front loader: wipe the rubber door seal and "
     "pull out what's in its folds, clean the soap drawer, empty the drain filter (a towel under it), and leave the "
     "door open after each wash so it dries."),
    (r"\bsharpen\w*\b[^?]*\b(?:kitchen )?knife\b|\bsharpen\w*\b[^?]*\bknives\b",
     "Sharpening kitchen knives: a whetstone, soaked if it's water stone, at about a 15 to 20 degree angle (two "
     "stacked coins under the spine is close). Coarse side until there's a burr along the whole edge, then the same "
     "on the other side, then the fine side lightly, alternating strokes. A honing steel between sharpenings keeps "
     "the edge straight. Never a knife in the dishwasher."),
    (r"\b(?:descale|decalcify|clean)\w*\b[^?]*\b(?:coffee (?:maker|pot|machine)|keurig|kettle)\b|"
     r"\b(?:coffee (?:maker|pot|machine)|keurig)\b[^?]*\b(?:slow|takes forever|takes too long|brews? slow\w*|barely drips)\b",
     "Descaling a coffee maker: fill the tank with equal parts white vinegar and water, run half a cycle, let it sit "
     "30 minutes, then finish the cycle. Run two or three cycles of plain water after to rinse the taste out. Every "
     "month or two with hard water. A single-serve machine: the same mix through the brew cycles without a pod."),
    (r"\bskunk(?:ed)?\b[^?]*\b(?:smell|odou?r|stink|sprayed|off)\b|\bsprayed by a skunk\b",
     "Skunk smell off a dog: 1 quart of 3 percent hydrogen peroxide, a quarter cup of baking soda and a teaspoon of "
     "dish soap, mixed fresh and used right away (never stored in a closed bottle: it can burst). Work it in dry fur, "
     "keep it out of the eyes, leave 5 minutes, rinse well, repeat if needed. It may lighten dark fur. Tomato juice "
     "only masks it. Sprayed in the eyes: rinse with water and call the vet."),
    (r"\bhard water\b[^?]*\b(?:stains?|spots?|build ?up|deposits?)\b|\b(?:lime ?scale|mineral (?:stains?|build ?up|"
     r"deposits?))\b",
     "Hard water stains: white vinegar, warmed, sprayed on and left 15 to 30 minutes (a vinegar-soaked rag or a bag "
     "tied over a shower head), then scrub and rinse. Stubborn ones: a paste of baking soda and vinegar, or a "
     "citric acid cleaner. Not on natural stone like marble or granite: acid etches it. A squeegee after each shower "
     "keeps it from coming back."),
    (r"\b(?:grease|oil|tar)\b[^?]*\boff (?:my |your |the )?hands\b",
     "Grease off your hands: rub in dish soap or a hand cleaner (with pumice) dry, before any water, then add a little "
     "water and scrub. Out of cleaner: a spoon of sugar or coarse salt with cooking oil, worked in, then soap. Nitrile "
     "gloves or a barrier cream before the job make it easier next time."),
    (r"\b(?:sap|pine sap|tree sap|pitch)\b[^?]*\boff\b|\b(?:remove|get rid of)\b[^?]*\bsap\b",
     "Sap off a vehicle: soften it with rubbing alcohol (isopropyl) or hand sanitizer on a soft cloth, held a minute, "
     "then wiped gently; a bug and tar remover works too. Wash the spot and wax it after, since alcohol strips wax. "
     "Never scrape it. Sap on hands or tools: cooking oil or butter, then soap."),
    (r"\b(?:keep|get rid of)\b[^?]*\bspiders?\b|\bspiders?\b[^?]*\b(?:out of|in) the house\b|\bspiders? (?:are|is) everywhere\b",
     "Spiders out of the house: seal the gaps they come in by (door sweeps, screens, caulk around windows and pipes), "
     "move woodpiles and leaf litter away from the walls, turn off or change outdoor lights to yellow (they draw the "
     "bugs spiders eat), and vacuum webs and egg sacs. Peppermint oil may help a little. A bite with spreading "
     "redness, a blister turning dark, or cramps and sweating: get it seen."),
    (r"\bmusty\b[^?]*\b(?:smell|odou?r|basement|crawl ?space)\b|\b(?:basement|crawl ?space)\b[^?]*\b(?:smells?|stinks?|"
     r"damp)\b(?![^?]*\b(?:sewage|sewer|septic)\b)",
     "A musty basement: it's damp, so fix the water first (gutters and downspouts carrying water 6 feet away, the "
     "ground sloping away from the house, cracks sealed). Then a dehumidifier set to 50 percent, drained to a floor "
     "drain or pump, and air moving. Clean any mold you find, take out wet cardboard and carpet, and baking soda or "
     "charcoal for what's left of the smell. Water coming through the walls: a waterproofing contractor."),
    # a second cleaning sweep (2026-12-11: 22 of 40 went to the model), each by its subject
    (r"\b(?:mouse|mice|rat|rodent)\b[^?]*\b(?:smell|odor|odour|stink|droppings|poop|urine|pee|nest)\b|"
     r"\bdroppings (?:in|on|under) (?:the |a |my |our )?(?:drawers?|cabinets?|cupboards?|closets?|pantry|counters?|stove)\b|"  # sweep 476
     r"\b(?:smell|odor|droppings|poop|urine)\b[^?]*\b(?:mouse|mice|rats?|rodents?)\b",
     "Cleaning up after mice safely (the CDC's way, for hantavirus): air the room out 30 minutes first. Never sweep or "
     "vacuum droppings or nests dry: it puts the virus in the air. Wear rubber gloves (and an N95 for a big mess), spray "
     "everything with 1 part bleach to 10 parts water (or a disinfectant), let it soak 5 minutes, then wipe up with paper "
     "towels, bag it and put it in the outside trash. Mop and disinfect the area, wash bedding or cloth hot, then wash "
     "your gloved hands, take the gloves off, and wash again. The smell lingers in what they soaked: wash or throw it "
     "out, and an enzyme cleaner helps. Then seal the way in (ask \"how do I keep mice out of my house?\")."),
    (r"\b(?:blood|bloodstains?)\b[^?]*\b(?:out of|off|from|stain)\b|\bget (?:a )?blood(?: stain)? out\b|"
     r"\bblood on (?:the |my |a )?(?:sheets?|shirt|clothes|pants|jeans|pillow\w*|towels?|mattress|sweater)\b",
     "Blood out of fabric: cold water only, never hot (heat sets it). Rinse it from the back of the stain under cold "
     "running water, then rub in a little dish soap or salt paste, or dab 3% hydrogen peroxide on it (test a hidden "
     "spot first on colors: it can bleach), and rinse. Dried, soak it in cold water with an enzyme detergent for an hour "
     "or overnight. Check it's gone before the dryer: drying sets what's left."),
    # oil on concrete (a hundred-and-seventy-first mixed sweep, 2026-12-18: "oil stains out of concrete" got the
    # clothes answer)
    (r"\b(?:oil|grease|motor oil|transmission fluid)\b[^?]*\b(?:concrete|driveway|garage floor|shop floor|"
     r"pavers?|sidewalk)\b",
     "Oil on concrete: soak up what's fresh first with cat litter (clay), sawdust or cornstarch, ground in with your "
     "shoe and left a few hours, then swept up. Then scrub with a stiff brush and a degreaser or strong dish soap in "
     "hot water, and rinse. An old stain: a paste of powdered laundry detergent or TSP and water, scrubbed in and left "
     "to sit, or a poultice of cat litter and acetone (outdoors, no flame) to draw it out. A pressure washer finishes "
     "it. Keep runoff out of the storm drain, and a drip pan under the car keeps it from coming back."),
    (r"\b(?:grease|oil|motor oil|cooking oil|butter|gravy)\b[^?]*\b(?:out of|off|from)\b[^?]*\b(?:clothes|shirt|pants|jeans|"
     r"fabric|carpet|couch|clothing|tablecloth|table cloth|napkins?|linens?)\b|\b(?:grease|oil|gravy) stains?\b",  # gravy: sweep 379
     "Grease or oil out of clothes: blot off what you can, cover it with baking soda or cornstarch for 15 to 30 minutes "
     "to soak it up, and brush it off. Then work in a drop of blue dish soap (it's made for grease) with a soft brush, "
     "leave it 10 minutes, and wash in the hottest water the label allows. Motor oil: the same, or a little degreaser "
     "or WD-40 to loosen it first, then soap. Air-dry until it's gone; the dryer sets it."),
    (r"\b(?:sweat|deodorant|armpit|pit|yellow underarm)\b[^?]*\bstains?\b",
     "Sweat stains: make a paste of baking soda and a little water, or equal parts 3% hydrogen peroxide and dish soap "
     "(whites only for the peroxide), scrub it into the yellowed spot with an old toothbrush, leave it an hour, and wash "
     "warm. A soak in white vinegar and water for 30 minutes first helps old ones. Skip chlorine bleach on them: it "
     "reacts with the sweat proteins and makes them yellower. Air-dry until they're gone."),
    (r"\b(?:get|getting|remove|removing)\b (?:a |the )?(?:stains?|spots?) (?:out of|off|from) (?:a |my |the )?(?:shirt|"
     r"clothes|clothing|pants|jeans|dress|fabric|t-?shirt)\b|\bstain remov\w*\b",
     "Stains out of clothes, the rules: act fast, blot, never rub, and work from the back. Cold water for blood, sweat, "
     "egg and dairy (protein); dish soap for grease and oil; an enzyme detergent soak for food and grass; white vinegar "
     "for coffee, tea and wine, or salt on fresh wine. Rub a bit of liquid detergent in, leave it 15 minutes, wash in the "
     "warmest water the label allows, and check before drying: the dryer sets a stain for good. Never mix bleach with "
     "vinegar or ammonia."),
    (r"\b(?:towels?|washcloths?|laundry|clothes)\b[^?]*\b(?:mildew|musty|sour|smell\w*|stink\w*)\b|"
     r"\b(?:mildew|musty|sour) (?:smell(?:ing)?|smelling) (?:towels?|clothes|laundry)\b|"
     r"\b(?:mildew|musty|sour) (?:smell|odor) (?:in|on|from|out of) (?:my |the )?(?:towels?|clothes|laundry)\b",
     "Musty, sour towels and clothes: it's mildew bacteria living in built-up detergent and fabric softener. Wash them "
     "hot with 1 cup of white vinegar and no detergent, then again hot with 1/2 cup of baking soda (never the two "
     "together in one wash, and never vinegar with bleach). Skip fabric softener on towels, use less detergent, move "
     "laundry to the dryer right away, and dry it fully. Clean the washer too (ask \"how do I clean my washing "
     "machine?\") and leave its door open between loads."),
    (r"\bclean\w*\b (?:my |the |an |a )?oven\b(?! mitts?)|\b(?:my|the|our) oven is (?:really |so |very )?(?:dirty|filthy|greasy|caked)\b|"
     r"\boven\b[^?]*\b(?:has |is )?(?:burnt|burned|baked[- ]on|caked)(?: stuff| food| spills?| on)?\b[^?]*\b(?:bottom|floor|inside)\b|"
     r"\b(?:burnt|burned|baked[- ]on)\b[^?]*\b(?:bottom|floor) of (?:the |my )?oven\b",  # burnt on the bottom: sweep 517
     "Cleaning an oven, without the harsh spray: take the racks out, spread a paste of 1/2 cup baking soda and a few "
     "tablespoons of water over the inside (not the heating element or the gas holes), leave it overnight, wipe it out "
     "with a damp cloth and a plastic scraper, then spray white vinegar where white residue is left and wipe again. "
     "Soak the racks in the tub with hot water and dish soap. A self-clean cycle gets very hot and smoky: open windows, "
     "keep birds out of the house (the fumes kill pet birds), and never leave it running while you're away."),
    (r"\bclean\w*\b (?:my |the |bathroom |shower |tile |kitchen )*grout\b|\bgrout\b[^?]*\b(?:dirty|black|clean)\b",
     "Cleaning grout: a paste of baking soda and water, scrubbed in with a stiff toothbrush or grout brush, then sprayed "
     "with white vinegar (it fizzes), scrubbed again and rinsed. For stains, 3% hydrogen peroxide with baking soda, or "
     "an oxygen bleach (OxiClean) paste for 10 minutes. Never mix chlorine bleach with vinegar or other cleaners. Once "
     "it's dry and clean, a grout sealer keeps it that way a year or two; black that won't scrub off may be mold under "
     "the surface."),
    (r"\bclean\w*\b (?:a |my |the )?mattress\b",
     "Cleaning a mattress: strip it and vacuum it all over with the upholstery tool. Spots: blot (never soak) with a "
     "little dish soap in cold water, or an enzyme cleaner for urine or sweat, and blot dry. Then sift baking soda over "
     "the whole top, leave it several hours (in sun if you can), and vacuum it up. Let it dry completely before making "
     "the bed, as damp grows mold. A waterproof cover keeps it clean from then on."),
    (r"\b(?:pet|dog|cat) hair\b[^?]*\b(?:off|from|out of)\b|\b(?:get|remove|removing)\b[^?]*\b(?:pet|dog|cat) hair\b",
     "Pet hair off furniture: a rubber glove, slightly damp, wiped over it rolls the hair into clumps; a rubber broom or "
     "squeegee does carpet the same way. A lint roller or packing tape for small spots, then vacuum with the "
     "upholstery tool. In the laundry, a dryer cycle on no heat for 10 minutes with dryer balls first shakes it loose. "
     "Brushing the pet outside a few times a week cuts it most."),
    (r"\bmud\b[^?]*\b(?:out of|off|from)\b[^?]*\b(?:carpet|rug|couch|upholstery)\b",
     "Mud out of carpet: let it dry completely first (wet mud smears in deeper), then break it up and vacuum it well. "
     "Then work a little dish soap in warm water into what's left with a cloth, blotting from the outside in, rinse by "
     "blotting with plain water, and blot dry. A red clay stain: an enzyme or oxygen cleaner, blotted. Don't scrub hard "
     "or soak it, which pushes it into the backing."),
    (r"\bclean\w*\b (?:a |my |the )?microwave\b|\bmicrowave\b[^?]*\b(?:smells?|stinks?|reeks?|odou?r)\b|"
     r"\b(?:smell|odou?r)\b[^?]*\b(?:out of|in) (?:the |my )?microwave\b",  # smells: sweep 517
     "Cleaning a microwave: a bowl with a cup of water and a couple of tablespoons of white vinegar or a cut lemon, "
     "microwaved 3 to 5 minutes until it steams the inside, then left shut 5 more minutes. Take the bowl out with a mitt "
     "(it's very hot, and water heated alone can boil over suddenly), and wipe it all out; the turntable goes in the "
     "sink. Never run it empty."),
    (r"\b(?:make|making|homemade|diy)\b (?:a |my own |some )?(?:homemade |natural |all[- ]purpose |diy )?(?:cleaners?|"
     r"cleaning (?:spray|solution|products?))\b",
     "Homemade all-purpose cleaner: equal parts white vinegar and water in a spray bottle (a few drops of dish soap "
     "helps with grease). Not on granite, marble or stone (acid etches it), and not on waxed wood. Baking soda and a "
     "little water make a scrub for sinks and tubs. 3% hydrogen peroxide disinfects, kept in its brown bottle. Label "
     "every bottle, and never mix: bleach with vinegar or ammonia makes toxic gas, and peroxide with vinegar in one "
     "bottle makes a corrosive acid."),
    (r"\bclean\w*\b (?:my |the )?(?:windows?|glass|mirrors?)\b[^?]*\b(?:without|no) streaks?\b|\bstreak[- ]?free\b|"
     r"\b(?:windows?|glass|mirrors?)\b[^?]*\b(?:streaky|streaked|have streaks|leave streaks)\b",
     "Streak-free windows: on a cloudy day or in shade (sun dries the cleaner into streaks). Equal parts white vinegar "
     "and water, or a few drops of dish soap in a bucket of warm water; wet the glass with a sponge or sprayer, then "
     "pull it dry top to bottom with a squeegee, wiping the blade after each pass, and finish the edges with a "
     "microfiber cloth or newspaper. Ladders: on firm ground, someone holding it, never the top two rungs."),
    # sweep 482: boxelder bugs (the model's)
    (r"\bbox ?elder bugs?\b",
     "Boxelder bugs: harmless (they don't bite, breed indoors or eat anything in the house), just a nuisance in fall "
     "when they gather on sunny walls looking to winter inside. Vacuum the ones indoors (crushing them stains), spray "
     "clusters outside with soapy water (a tablespoon of dish soap in a quart), and caulk gaps around windows, siding "
     "and vents before fall. They feed on female boxelder and maple trees, so expect them near those."),
    (r"\bstink ?bugs?\b",
     "Stink bugs: seal them out in late summer, before they come in to winter (caulk around windows, doors, pipes and "
     "siding gaps, screens fixed). Inside, don't squash them (they stink): vacuum them with a bag you throw out, or "
     "knock them into a jar of soapy water. A pan of soapy water under a desk lamp at night traps them. Sprays indoors "
     "don't help much; they don't breed or bite in the house."),
    (r"\b(?:wash|washing|clean)\b (?:a |my |the )?(?:wool|woolen|woollen|merino|cashmere)\b",
     "Washing wool: by hand in cool water with a wool wash (or a little gentle shampoo), never hot, never agitated or "
     "wrung, or it felts and shrinks. Soak 10 to 15 minutes, swish gently, rinse in water the same temperature, press "
     "the water out, roll it in a towel, and dry it flat in shape, out of sun and heat. A machine only on its wool or "
     "hand-wash cycle, in a mesh bag. Wool needs washing rarely: air it out between wears."),
    # sweep 592: wool in the dryer (it went to the model)
    (r"\b(?:wool|woolen|woollen|merino|cashmere)\b[^?]*\b(?:dryer|tumble ?dr\w*|dry it in)\b|\b(?:dryer|tumble ?dr\w*)\b[^?]*"
     r"\b(?:wool|woolen|woollen|merino|cashmere)\b",
     "Wool in the dryer: no, not on heat: heat and tumbling felt it and it shrinks for good. Press the water out, roll "
     "it in a towel, and dry it flat in shape, away from heat and sun. Only a label that says tumble dry (some "
     "superwash wool) can go in, on low or no heat. Wool dryer balls are the exception: they're made to go in."),
    (r"\bclean\w*\b (?:a |my |the )?dishwasher\b",
     "Cleaning a dishwasher, monthly: pull out and rinse the filter in the bottom (twist it out; most need it), scrub it "
     "with dish soap and a brush, and clear the spray arms' holes with a toothpick. Then an empty hot cycle with a cup "
     "of white vinegar upright on the top rack, then sprinkle a cup of baking soda on the bottom and run a short hot "
     "cycle. Wipe the door gasket. Never mix vinegar with a bleach cleaner in it."),
    (r"\b(?:smoke|cigarette|tobacco|fire) (?:smell|odor|odour)\b|\bsmell(?:s)? (?:like|of) (?:cigarette )?smoke\b[^?]*\b"
     r"(?:get rid|out of|remove)\b",
     "Smoke smell out of a house: air it out, then wash every surface (walls and ceilings too) with warm water and dish "
     "soap or a TSP substitute, top down. Wash or dry-clean the curtains, bedding and clothes, shampoo the carpets and "
     "upholstery, and change the furnace filter and clean the ducts. Bowls of white vinegar, baking soda or activated "
     "charcoal soak up what's left. Walls that still smell need a stain-blocking primer before paint. After a house "
     "fire, have the electrics and the furnace checked before you use them."),
    (r"\b(?:make|making|homemade|diy)\b (?:my own |some )?(?:homemade )?(?:laundry )?(?:detergent|laundry soap)\b",
     "Homemade laundry detergent, the common recipe: 1 bar of grated laundry soap (Fels-Naptha or Zote), 1 cup of "
     "washing soda and 1 cup of borax, mixed; 1 to 2 tablespoons a load. It's soap, not detergent: in hard water it can "
     "leave a film and dull colors over time, and some washer makers say it voids the warranty on HE machines. Borax and "
     "washing soda are harmful swallowed and irritate eyes and skin: label it and keep it up high, away from children "
     "and pets."),
    (r"\bbed ?bugs?\b",
     "Bed bugs: be sure first (small brown flat bugs, rusty spots and tiny eggs on mattress seams, bites in rows). Wash "
     "and dry everything you can on the hottest settings (30 minutes in a hot dryer kills them), bag the rest, vacuum "
     "the mattress, seams and floors and throw the bag out, and put the mattress and box spring in bed bug covers for a "
     "year. They're hard to clear alone: a pest professional who uses heat treatment is the surest. Never use outdoor "
     "pesticides or foggers indoors; foggers spread them and can catch fire."),
    (r"\b(?:stinky|smelly|stinking)\b (?:sink |kitchen |bathroom |shower )?drains?\b|\bdrains?\b[^?]*\b(?:stink\w*|smell\w*)\b",
     "A smelly drain: pour 1/2 cup of baking soda down it, then 1 cup of white vinegar, cover it 15 minutes, and flush "
     "with a kettle of hot (not boiling, for PVC) water. Pull the stopper and clean the hair and gunk off it. A sink that "
     "smells of sewer: a drain that's rarely used has a dry trap (run water in it), or a vent problem. A garbage disposal: "
     "ice and coarse salt, then citrus peel. Rotten-egg smell that isn't the drain: treat it as gas and get out."),
    (r"\b(?:candle )?wax\b[^?]*\b(?:out of|off|from)\b[^?]*\b(?:fabric|carpet|clothes|shirt|tablecloth|rug|couch)\b|"
     r"\b(?:candle )?wax on (?:the |my |a )?(?:fabric|carpet|clothes|shirt|tablecloth|rug|couch)\b",
     "Candle wax off fabric: let it harden (an ice cube in a bag speeds it), then scrape off what you can with a dull "
     "knife. Lay a paper bag or plain paper towel over the rest and run a warm (not hot) iron over it, moving the paper "
     "to a clean spot as it soaks up the wax. A colored candle's dye left behind: rubbing alcohol dabbed on, then wash. "
     "Keep the iron moving, and test a hidden spot on synthetics, which can melt."),
)


HOUSE_THREE = (  # a hundred-and-fifteenth mixed day (2026-12-16): the house said as it is, last, where nothing else answers
    (r"\b(?:house|home|place|living room|upstairs|downstairs)\b[^?]*\b(?:is |feels |stays |won'?t )?(?:too cold|freezing|so cold|cold|warm up|heat up)\b",
     "A house that won't warm up: check the thermostat (on HEAT, set a few degrees above the room, fresh batteries), "
     "the furnace filter (a clogged one chokes the heat), and that every vent and return is open and clear. The "
     "furnace not running at all: its switch, its breaker, and the code its little light blinks. Running but not "
     "keeping up: drafts at doors and windows, too little attic insulation, or a cold snap past what it was sized "
     "for; close off rooms you aren't using. No heat in a freeze: drip the faucets and open the sink cabinets so the "
     "pipes don't freeze."),
    (r"\bwindows?\b[^?]*\b(?:won'?t|will not|doesn'?t|does not|can'?t) (?:close|shut|stay (?:up|open|closed)|go (?:down|up))\b|\bwindows?\b[^?]*\b(?:is |keeps )?(?:stuck|sticking)\b",
     "A window that won't close: look for what's in the way first (a curtain, a screen out of its track, grit in the "
     "track: vacuum it out). Then rub the tracks and the sides of the sash with a bar of soap, paraffin or a dry "
     "silicone spray (not oil, it holds dirt). A sash that drops or binds may have a broken balance (the spring or "
     "cord in its side), or a frame swollen with humid weather that eases when it dries; a light planing of the "
     "edge fixes it for good. A crank window that won't close usually has a stripped operator or arm."),
    (r"\b(?:crack|cracks|cracking)\b[^?]*\b(?:in|on) (?:the |my |a |our )?(?:wall|walls|ceiling|drywall|plaster|foundation)\b|\b(?:wall|walls|ceiling|drywall|plaster)\b[^?]*\b(?:is |are |has |have )?(?:cracked|cracking|a crack)\b",
     "A crack in the wall: hairline cracks in drywall or plaster, often over doors and windows, are the house "
     "settling and moving with the seasons: tape, mud and paint them. Have a structural engineer look at one wider "
     "than about 1/4 in, wider at one end, a stair-step crack in brick or block, one that keeps growing (mark its "
     "ends in pencil with the date), or doors and windows that start to stick: that's the foundation moving."),
    (r"\bbasement\b[^?]*\b(?:is |keeps |gets |getting |stays )?(?:wet|damp|flooding|flooded|leaking|taking on water|has water)\b|\bwater in (?:the |my |our )?basement\b",
     "A wet basement: most of it is surface water, so start outside: gutters clean, downspouts carried 6 to 10 ft "
     "away, and the ground sloping away from the house. Tape a square of plastic to the wall for two days: wet "
     "underneath means water coming through; wet on top is condensation, which a dehumidifier at about 50% fixes. "
     "Water at the floor's edge or coming up through it needs drain tile and a sump pump. Now: a dehumidifier and "
     "fans, and anything wet out within 48 hours, before mold starts. Water near outlets or the panel: shut that "
     "power off first."),
)
# a warm fridge (the same day), checked with the appliances, before the exclusion that keeps an appliance's own door out
FRIDGE_WARM = (
    (r"\bfreezer\b[^?]*\b(?:is )?(?:too )?warm\b(?![^?]*\b(?:meat|food|everything|overnight|full)\b)|\bfreezer\b[^?]*\b(?:isn'?t|not) (?:cold|freezing)\b|"  # sweep 490
     r"\b(?:fridge|refrigerator)\b[^?]*\b(?:isn'?t|is not|not|won'?t|stopped) (?:cold|cooling|getting cold|staying cold|keeping (?:things|food) cold)\b|\b(?:fridge|refrigerator)\b[^?]*\b(?:is )?(?:warm|too warm)\b",
     "A fridge that isn't cold: check it's plugged in and the light comes on, and the dial wasn't bumped (about 37 F "
     "in the fridge, 0 F in the freezer). Then pull it out and vacuum the condenser coils (underneath or behind), "
     "check the fan beside them runs, and that the door seal holds a dollar bill. Freezer cold but the fridge warm: "
     "the vent between them is blocked by food or frost, often a defrost fault (unplug it a day with the doors open "
     "to melt it; it comes back, call for a repair). Meanwhile keep food in a cooler: perishables above 40 F for 2 "
     "hours get thrown out."),
)


APPLIANCES_THREE = (  # a hundred-and-thirty-ninth mixed day (2026-12-17): the kitchen's machines said as they are;
    # checked last of the first loop, so older rows stand
    (r"\bdishes\b[^?]*\b(?:come out|coming out|are still|still) (?:dirty|gritty|spotty|greasy)\b|\bdishwasher\b[^?]*\b(?:isn'?t|not|won'?t) "
     r"(?:clean\w*|washing)\b",
     "A dishwasher leaving dishes dirty, in order: clean the filter at the bottom (twist it out and rinse it; most "
     "need it monthly), make sure the spray arms spin freely and their holes aren't plugged (a toothpick clears "
     "them), run the kitchen tap hot before starting, load so nothing blocks the arms, and use fresh detergent "
     "(old powder clumps). Grit on the dishes is usually a dirty filter; a white film, hard water (rinse aid)."),
    (r"\bdishwasher\b[^?]*\b(?:smells?|stinks?|odor)\b",
     "A smelly dishwasher: food trapped in the filter is the usual cause: twist it out and scrub it. Wipe the door "
     "gasket and the bottom edge of the door, where gunk hides. Then run an empty hot cycle with a cup of white "
     "vinegar standing upright on the top rack, and a second short one with a cup of baking soda sprinkled on the "
     "bottom. A sewer smell: check the drain hose has a high loop under the sink (or an air gap) so drain water "
     "can't flow back."),
    (r"\bmicrowave\b[^?]*\b(?:spark\w*|arc\w*|flash\w*)\b",
     "A microwave sparking: stop it right away. Metal is the usual cause (foil, a twist tie, a dish with a metal "
     "rim or paint). With nothing metal in it: look inside at the side wall for a small panel (the waveguide "
     "cover): if it's burnt or greasy, a new one is cheap and snaps in. Chipped paint inside, or sparking with "
     "nothing in it: stop using it, since it can damage it or start a fire. Never run it empty."),
    (r"\boven door\b[^?]*\b(?:won'?t|doesn'?t|isn'?t) (?:close|shut|stay (?:closed|shut))\b",
     "An oven door that won't close: the hinges are usually the fault (bent, or a broken hinge spring). Most doors "
     "lift off: open it partway, flip up the locks at the hinges (or lift at the hinge stop), and lift it out. "
     "Look for a hinge that's bent or loose, and replacements by the oven's model number. Check the gasket isn't "
     "pulled out and caught, and that nothing is stuck at the bottom of the door frame."),
    (r"\btoaster\b[^?]*\b(?:won'?t|doesn'?t) (?:stay down|stay|latch|catch|work|toast)\b",
     "A toaster that won't stay down: unplug it first. Most need power to hold the lever, so check the outlet. "
     "Crumbs jam the latch: turn it upside down and shake it, empty the crumb tray, and gently brush the slots. "
     "Still won't catch: the electromagnet or latch is worn, and most toasters aren't worth fixing."),
    (r"\b(?:range ?hood|stove ?hood|vent ?hood|hood filters?|hood vent)\b[^?]*\b(?:greasy|grease|sticky|dirty)\b",
     "A greasy range hood: pop out the metal mesh filters and soak them 15 minutes in very hot water with dish soap "
     "and a half cup of baking soda, scrub with a soft brush, rinse and dry (or run them through the dishwasher). "
     "Wipe the hood with a degreaser or dish soap and hot water, a little at a time. Charcoal filters can't be "
     "washed: replace them every few months. A clean filter is a fire safety thing too."),
    (r"\b(?:freezer|fridge|refrigerator) door\b[^?]*\b(?:won'?t|doesn'?t|isn'?t) (?:seal|stay sealed)\b|\b(?:freezer|fridge) "
     r"(?:door )?(?:gasket|seal) is (?:torn|loose|worn|bad)\b",  # never "won't close" (tests/test_seventy_sixth_sweep.py)
     "A freezer or fridge door that won't seal: test it by shutting it on a dollar bill; it should drag when pulled. "
     "Clean the gasket and the frame with warm soapy water (sticky spills stop it seating), and make sure nothing "
     "inside is pushing the door. A gasket that's flattened or wavy: warm it with a hair dryer and pull it back into "
     "shape. Torn: order one by model number. The fridge leaning slightly back helps the door swing shut."),
    (r"\bsmoke (?:alarm|detector)\b[^?]*\b(?:goes off|keeps going off|going off|went off)\b[^?]*\b(?:cook\w*|toast|frying|bacon|"
     r"steam|shower)\b",
     "A smoke alarm going off every time you cook: move it, if you can, at least 10 ft from the stove (and away from "
     "the bathroom door, since steam sets it off), run the range hood every time, and use a photoelectric alarm or "
     "one with a hush button near the kitchen. Never take the battery out or leave it off. A false alarm while "
     "cooking is different from an alarm with smoke you can't explain: then get everyone out."),
    (r"\bblender\b[^?]*\b(?:smells?|smoking|stinks?)\b[^?]*\b(?:burn\w*|hot)?",
     "A blender smelling of burning: stop it and unplug it. The motor is overheating from a heavy, thick load or a "
     "long run: let it cool 30 minutes, then blend in shorter bursts with more liquid. A new blender often smells "
     "for the first few uses. A smell with smoke, or one that keeps happening with light loads, means the motor is "
     "going: don't keep using it."),
    (r"\b(?:crock ?pot|slow cooker)\b[^?]*\b(?:cracked|crack|broke|chipped)\b",
     "A cracked slow cooker crock: stop using it. A cracked stoneware insert can split while hot or let food seep "
     "into the crack. Replacement crocks are sold by the cooker's model. To keep one from cracking: never put a "
     "cold crock into a hot base or set a hot one on a cold, wet counter, and don't add cold water to it while hot."),
    (r"\b(?:nonstick|non-stick|teflon) (?:pan|skillet|pot)\b[^?]*\b(?:peeling|flaking|scratched|chipping)\b",
     "A nonstick pan that's peeling: time to replace it. Flakes aren't thought to be very harmful to swallow, but "
     "the pan won't work well and the coating keeps coming off. Next time, use wooden or silicone tools, keep it at "
     "low to medium heat (never empty on high), hand wash it, and store it with a cloth between pans. Cast iron or "
     "carbon steel lasts a lifetime instead."),
)


LAUNDRY_THREE = (  # a hundred-and-thirty-first mixed day (2026-12-17): laundry said as it is; the first two
    # just before `LAUNDRY_TWO`, the rest after `FRIDGE_WARM`, so older rows stand
    (r"\b(?:clothes|laundry|jeans|overalls|shirts?|jackets?|coveralls|towels|boots)\b[^?]*\b(?:manure|barn|barnyard|"
     r"goat|pig|hog|chicken coop|livestock|cow) ?(?:smell|stink|odor)\w*\b|\b(?:smell|stink)\w* (?:like|of) (?:manure|"
     r"the barn|goats?|pigs?|the coop)\b",
     "Barn and manure smell in clothes: knock off what's dried, hose or rinse them outside, then wash them apart "
     "from everything else on the hottest the fabric allows, with a half cup of baking soda in the wash and a cup of "
     "white vinegar in the rinse (never with bleach). A pre-soak an hour in the same helps badly soaked ones. Dry "
     "them on the line in the sun: heat from the dryer can set the smell. Keep barn clothes in their own hamper "
     "outside the house."),
    (r"\b(?:line[- ]dried|line dry\w*|clothesline|air[- ]dried)\b[^?]*\b(?:stiff|crunchy|scratchy|hard)\b|"
     r"\b(?:towels|jeans|clothes)\b[^?]*\b(?:stiff|crunchy|scratchy)\b[^?]*\b(?:line|clothesline|air)\b",
     "Stiff line-dried laundry: shake each piece hard before you hang it and again as it comes down, add a half cup "
     "of white vinegar to the rinse to clear soap left in it, use less detergent (leftover soap is most of the "
     "stiffness), and hang it where the wind moves it. A few minutes in the dryer on air-only fluffs towels after."),
    (r"\b(?:clothes|laundry)\b[^?]*\b(?:static|cling\w*)\b|\bstatic\b[^?]*\b(?:clothes|laundry|dryer)\b",
     "Static in the laundry: it comes from overdrying synthetics. Take things out while barely damp, dry synthetics "
     "separately or hang them, and toss in wool dryer balls or a ball of aluminum foil. A little vinegar in the "
     "rinse helps, and winter's dry air makes it worse."),
    (r"\b(?:my |the )?(?:hat|cap|ball cap|ball ?caps?|cowboy hat)\b[^?]*\b(?:smells?|stinks?|sweat\w*|stained)\b",
     "A smelly or sweat-stained cap: hand wash it in a sink of cool water with a little dish soap or laundry "
     "detergent and a spoon of baking soda, scrubbing the sweatband with an old toothbrush; rinse, then dry it on "
     "a ball or a towel-stuffed bowl so it keeps its shape, never the dryer. A felt or straw hat: just brush it and "
     "air it, and clean the sweatband with a damp cloth."),
    (r"\b(?:mud|muddy|dirt)\b[^?]*\b(?:jeans|pants|clothes|shirt|overalls|coat)\b|\b(?:jeans|pants|clothes)\b[^?]*\bmud\w*\b",
     "Mud out of jeans and clothes: let it dry completely, then brush or knock off all you can (wet mud smears in). "
     "Rinse from the back with cold water, rub laundry detergent into what's left and let it sit 15 minutes, then "
     "wash cold or warm. Red clay may need a second go; check it's gone before the dryer, which sets it."),
    (r"\b(?:the )?laundry\b[^?]*\b(?:piling up|piled up|pile|never ends|out of control|behind)\b",
     "Laundry piling up: a load a day, started first thing and moved to the line or dryer at lunch, keeps it from "
     "ever becoming a mountain. A hamper for each kind (barn, whites, everything else) sorts it as it goes. Fold "
     "straight from the line or dryer; that's where it usually stalls."),
    (r"\bmildew\b[^?]*\b(?:tent|tarp|canvas|awning|camper|cover)\b|\b(?:tent|tarp|canvas)\b[^?]*\bmildew\w*\b",
     "Mildew on a tent or canvas: brush off what's loose outside, then scrub gently with a mild soap or an enzyme "
     "cleaner made for tents (bleach and harsh scrubbing ruin the coatings), rinse, and dry it fully in the shade, "
     "seams and corners too. The stain may stay, but it's dead once dry. Never pack it away damp, and store it loose "
     "and dry."),
    (r"\b(?:boots?|shoes?|sneakers)\b[^?]*\b(?:wet|soaked|damp|soggy)\b[^?]*\b(?:inside|in them|through)?|"
     r"\bdry (?:out )?(?:my |the |our |wet )?(?:boots?|shoes?|sneakers)\b",  # drying them: sweep 467
     "Wet boots inside: pull the insoles and loosen the laces wide, stuff them with newspaper and change it every "
     "few hours, and set them somewhere warm with moving air, not right on a stove or heater (it cracks leather and "
     "melts glue). A boot dryer works overnight. Once dry, condition leather boots. Wet every time: the seams or "
     "the waterproofing let go."),
    (r"\b(?:coat|jacket|rain ?coat|parka|gear|boots)\b[^?]*\b(?:lost|losing|isn'?t|not|no longer) (?:its |their )?"
     r"(?:waterproof\w*|water ?resistan\w*|repel\w*)\b|\bwater (?:soaks|goes) (?:right )?through (?:my |the )?(?:coat|jacket)\b",
     "A coat that's stopped shedding water: often it's just dirty. Wash it with a tech wash (no regular detergent or "
     "softener, which leave water-loving residue), then tumble it warm 20 minutes: the heat revives the coating. "
     "Still soaking through: a spray-on or wash-in waterproofing treatment, and seam sealer on the seams. Waxed "
     "cotton gets rewaxed, warmed in."),
)


def _fixture(start: str) -> str:
    """The `FIXTURES` answer that starts with `start`: one answer said two ways stays one answer (sweep 140)."""
    return next(answer for _, answer in FIXTURES if isinstance(answer, str) and answer.startswith(start))


PLUMBING_FOUR = (  # a hundred-and-fortieth mixed day (2026-12-17): plumbing said as it is, after everything older
    (r"^(?![^?]*\b(?:dishwasher|fridge|camper|rv|truck)\b)[^?]*\bwater\b[^?]*\bunder (?:the |my |our )?(?:kitchen |bathroom )?(?:sink|vanity)\b",
     "Water under the sink: empty the cabinet, dry everything, then run the water and watch with a flashlight and a dry "
     "paper towel. Wet at the supply lines or their shutoff valves: snug the nut a quarter turn, or replace the line "
     "(braided steel). Wet at the drain while the sink empties: the slip nuts on the P-trap (hand-tighten, new washer if "
     "it still weeps) or the drain's own seal under the basin. Wet only when the faucet runs: the faucet base or its "
     "sprayer hose. A disposal or dishwasher there: check their hoses and clamps too. Leave a dry towel down a day to "
     "be sure it's stopped."),
    (r"\b(?:washing machine|washer)(?:'s)? (?:drain|standpipe)\b[^?]*\b(?:overflow\w*|backs? up|backing up|spills?|spilling)\b|"
     r"\bstandpipe\b[^?]*\b(?:overflow\w*|backs? up|backing up)\b",
     "A washer's standpipe overflowing: the pipe can't take water as fast as the pump pushes it. Usually lint and "
     "soap build-up in the trap below it: snake it, or pour hot water and run a small drain auger. The drain hose "
     "pushed too far down (more than about 8 inches) or taped tight seals it and stops air: pull it up and leave a gap. "
     "If other drains gurgle or back up at the same time, the clog is further down the main line, or it's the septic."),
    (r"\b(?:hose bibb?|spigot)\b[^?]*\b(?:leak\w*|drip\w*)\b",
     _fixture("A leaking outside faucet")),
    (r"\bdishwasher\b[^?]*\b(?:drain\w*|water)\b[^?]*\b(?:back\w* (?:up )?into|into|in) (?:the |my )?(?:kitchen )?sink\b",
     "A dishwasher draining into the sink: the two share a drain. First run the disposal (if you have one) and clear "
     "the sink drain, since a partial clog there backs the dishwasher's water up into the sink. If there's an air gap "
     "(the little chrome cap behind the faucet), pull its cover and clean it out. Make sure the drain hose loops up "
     "high under the counter before it drops to the drain. A new disposal: its knock-out plug for the dishwasher may "
     "never have been knocked out."),
    (r"\bgurgl\w*\b[^?]*\b(?:drains?|sinks?|toilets?|tub|shower)\b",
     _fixture("A gurgling drain")),
)


CLEANING_THREE = (  # a hundred-and-eighty-third mixed day (2026-12-18): housework said as it is, last of the first round
    (r"\b(?:house|home|room|couch|sofa|carpet)\b[^?]*\bsmells? (?:like (?:a )?(?:wet )?dogs?|of (?:wet )?dogs?)\b|"
     r"\b(?:wet )?dog smell\b[^?]*\b(?:house|home|couch|sofa|carpet|room)\b",
     "A house that smells like dog: wash what the dog lies on (its bed, blankets, couch covers) every week in hot "
     "water with half a cup of baking soda. Sprinkle baking soda on carpet and upholstery, leave it a few hours or "
     "overnight, then vacuum. Open windows and run an air filter (HEPA). Bathe the dog every 4 to 8 weeks with a dog "
     "shampoo and dry it all the way, since a damp coat is the wet-dog smell. A strong smell from the dog itself "
     "(its ears, mouth, skin or rear end) is worth a vet's look."),
    (r"\bdown (?:comforters?|duvets?|blankets?|pillows?|jackets?|coats?|sleeping bags?)\b[^?]*\b(?:wash\w*|clean\w*|dry\w*)\b|"
     r"\b(?:wash\w*|clean\w*|dry\w*)\b[^?]*\bdown (?:comforters?|duvets?|blankets?|pillows?|jackets?|coats?|sleeping bags?)\b",
     "Washing down (a comforter, pillow or jacket): most can go in a front-loader or a top-loader without an "
     "agitator; check the tag first, since some say dry clean only. Cold or warm water, the gentle cycle, a little "
     "mild or down detergent, and an extra rinse. Dry it on low with 2 or 3 clean tennis or dryer balls, taking it "
     "out every half hour to break up the clumps; it takes 2 to 4 hours and has to be dry all the way through, or it "
     "mildews and smells. Too big for your washer: a laundromat's large machine."),
    (r"\b(?:clothes|laundry|towels|load|jeans|sheets)\b[^?]*\bdryer\b[^?]*\b(?:still (?:wet|damp)|not dry|won'?t dry)\b|"
     r"\bdryer\b[^?]*\b(?:not drying|isn'?t drying|won'?t dry|doesn'?t dry|takes? (?:forever|too long|two cycles)|"
     r"leaves? (?:them|clothes|everything) (?:wet|damp))\b",
     "Clothes still wet after the dryer: clean the lint screen (wash it with soap if dryer sheets left a film), then "
     "check the vent. A crushed, kinked or lint-packed duct, or a stuck flap outside, is the usual cause and a fire "
     "risk: unplug the dryer, pull the duct off, clear it with a vent brush, and check the outside flap opens while it "
     "runs. Don't overload it, and spin the washer's load on high first. Running but cold with a clear vent: on an "
     "electric dryer a heating element or thermal fuse, on a gas one the igniter or gas valve coils; a repair person, "
     "or a part tested with a meter if you're handy, always unplugged."),
    (r"\brust (?:stains?|rings?|marks?|spots?)\b[^?]*\b(?:toilets?|bowls?|sinks?|tubs?|bathtubs?|showers?)\b|"
     r"\b(?:toilets?|sinks?|tubs?|bathtubs?)\b[^?]*\brust (?:stains?|rings?|marks?)\b|\borange (?:stains?|rings?)\b[^?]*\b(?:toilet|sink|tub)\b",
     "Rust stains in a toilet, sink or tub (iron in the water): a paste of borax or baking soda with lemon juice or "
     "white vinegar, left 30 minutes and scrubbed with a nylon brush; or a wet pumice stone on porcelain only, never "
     "on plastic, fiberglass or worn enamel. For a toilet, turn the water off and flush to lower it first. A rust "
     "remover made for it (oxalic acid, like Bar Keepers Friend, or one labeled for rust in toilets) is fastest; never "
     "mix it, or vinegar, with bleach. If it keeps coming back, an iron filter or water softener on the well water "
     "stops it at the source."),
    (r"\b(?:stickers?|labels?|tape|price tags?|decals?)\b[^?]*\b(?:residue|goo|gunk|sticky|glue|adhesive)\b|"
     r"\b(?:sticky|adhesive|glue) residue\b",
     "Sticker or label residue: rub on cooking oil (or peanut butter), leave it 10 minutes and wipe; or rubbing "
     "alcohol, WD-40 or a citrus cleaner (Goo Gone) on a rag. Warm a stubborn sticker with a hair dryer and peel it "
     "slowly. A plastic scraper or an old gift card lifts what's left, and dish soap takes the oil off after. Try "
     "solvents on a hidden spot first on paint, plastic or finished wood."),
)


def house_fix(context, words: str = "") -> Optional[str]:
    """Pure logic. The usual first fix his words ask about (`RULES`), or None; never for a vehicle, an appliance's
    own door, an animal or its gear, feed or a craft's mold (`_NOT_HOUSE`); heat, smoke or sparks at the electrics
    said first (`HOT_ELECTRIC`). The house in spring (`SPRING_HOUSE`: spring cleaning, the roof after winter,
    the outdoor water back on, sap on your hands, a hose's leaky connection, pitch on clothes, muddy boots, a clogged
    downspout, a wobbly table, the stove's glass, stains on work clothes, leveling a shed), the furnace before winter (`FALL_HOUSE`), then the house in winter (`WINTER_HOUSE`: after Christmas, the tree down and out, wrapping paper not burned, lights stored, candle wax:
    sweep 367; drafts under doors, ice on the steps, salt
    on concrete), then the house's safety (`SAFETY`), using less energy and water (`ENERGY`), critters
    in and around the house (`CRITTERS_TWO`, then `CRITTERS`), laundry said as it is (`LAUNDRY_THREE`, sweep 131: a manure
    smell and stiff line-dried laundry here, ahead of the musty and towel answers; static, a sweaty hat, mud, a pile, a
    mildewed tent, wet boots and a coat that soaks through last of these, after `FRIDGE_WARM`, so older answers stand;
    then `APPLIANCES_THREE`, the kitchen's machines said as they are: dirty dishes, a smelly dishwasher, a sparking
    microwave, an oven door, a toaster, a greasy hood, a door that won't seal, the alarm while cooking, a blender, a
    cracked crock, a peeling pan: sweep 139; then `PLUMBING_FOUR`, plumbing said as it is: water under the sink, a
    washer's standpipe overflowing, a spigot or hose bib leaking, a dishwasher draining into the sink, a gurgle said
    before the drain: sweep 140; then `CLEANING_THREE`, housework said as it is: a dog smell in the house, washing
    down, a dryer that leaves clothes wet, rust stains in a toilet or tub, sticker residue: sweep 183), laundry and clothes (`LAUNDRY_TWO`), a second round of
    cleaning (`CLEANING_TWO`), then the kitchen and laundry appliances (`APPLIANCES`, never a hair dryer's or a camper's:
    `_NOT_APPLIANCE`), cleaning (`CLEANING`), the septic system (`SEPTIC`: its field, what goes down it,
    additives, a sewage smell outside) and organizing and decluttering (`ORGANIZE`) are checked before that exclusion: a dog's skunk smell or sap on a truck is
    cleaning, and a septic field is the house's. Walls, paint, floors and trim (`INTERIOR`), then heating and cooling (`HEATING`), then plumbing (`FIXTURES`, then `PLUMBING`), then
    the wiring (`WIRING`, then `ELECTRIC`) come first after the exclusion; a row may be a function of his
    context, for a rule that differs by country (`_bury_depth`). `HOUSE_THREE` (a cold house, a window that won't
    close, a crack in the wall, a wet basement) is checked last, where nothing else answers; a warm fridge
    (`FRIDGE_WARM`) last of those before the exclusion. A wood stove's door is never the house's (core/offgrid_rules
    answers it: sweep 154)."""
    said = str(words or "")
    if _HOT_ELECTRIC.search(said):
        return HOT_ELECTRIC
    if re.search(r"^(?![^?]*\b(?:kitchen|cook\w*|electric|gas|range|oven)\b)[^?]*\b(?:wood ?)?stove'?s? door\b", said, re.I):
        return None  # a wood stove's door is core/offgrid_rules' (a hundred-and-fifty-fourth mixed day, 2026-12-17)
    appliances = () if _NOT_APPLIANCE.search(said) else APPLIANCES  # a hair dryer or a vehicle's isn't the house's
    for pattern, answer in SPRING_HOUSE + FALL_HOUSE + WINTER_HOUSE + SAFETY + ENERGY + CRITTERS_TWO + CRITTERS + appliances + LAUNDRY_THREE[:2] + LAUNDRY_TWO + CLEANING_TWO + CLEANING + SEPTIC + ORGANIZE + FRIDGE_WARM + LAUNDRY_THREE[2:] + APPLIANCES_THREE + PLUMBING_FOUR + CLEANING_THREE:  # the house's safety, then the appliances (2026-12-13)
        if re.search(pattern, said, re.I):
            return answer(context) if callable(answer) else answer  # a country's own rule (`_tax_records`)
    if _NOT_HOUSE.search(said):
        return None
    for pattern, answer in INTERIOR + HEATING + FIXTURES + PLUMBING + WIRING + ELECTRIC + RULES + HOUSE_THREE:  # walls, paint and floors first (2026-12-13), heating, plumbing, then wiring
        if re.search(pattern, said, re.I):
            return answer(context) if callable(answer) else answer  # a country's own rule (`_bury_depth`)
    return None


def register_house_fix_actions(registry) -> None:
    """Registers house_fix (the Garage's, in its maintenance domain): read only, his own words."""
    from core.assistant_actions import AssistantAction

    registry.register(AssistantAction(
        name="house_fix", domain="maintenance",
        description="The house's everyday fixes: a toilet, a clogged drain, a dripping faucet, breakers and GFCIs, "
                    "drywall, doors, a water heater, a pilot light, a furnace, a roof leak, drafty windows, mold, mice, "
                    "ants, a dryer vent, a garbage disposal, a weak shower.",
        parameters={"type": "object", "properties": {"question": {"type": "string", "description": "his words"}},
                    "required": []},
        handler=lambda c, a: house_fix(c, str(a.get("question") or "")) or (
            "What's acting up? I know toilets, drains, faucets, breakers and GFCIs, drywall, doors, water heaters, "
            "pilot lights, furnaces, roof leaks, drafts, mold, mice, ants, dryer vents, disposals and weak showers."),
        prompt_arg="question", trigger_phrases=("running toilet", "unclog", "breaker keeps tripping")))
