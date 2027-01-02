"""
core.fix_rules
================

When something on the place won't work or the power's out, the usual checks in order, in code (a sweep of hard
times, 2026-12-02: each went to the model). `fix_rule` answers by what his words ask (`RULES`, each needing its own
subject): a generator or a small engine (chainsaw, mower, tiller) that won't start, a wood stove that smokes into
the house, keeping the house warm without power (carbon monoxide first), a backup plan for the well and water in an outage, how long to boil water, how long stored
water keeps, where a generator may run and how it may power the house, keeping pipes from freezing, charging a
phone and cooking with the power out, well water that smells of rotten eggs or turns cloudy after rain, a hot battery, solar not charging, an
electric fence not working, a septic backing up, and what goes in a first aid kit. Minor first aid too (a sweep,
2026-12-10): a splinter, a bee sting, cleaning a cut, stitches, poison ivy, a tick, a sprain, a nosebleed, a
blister, sunburn, an infected cut, a fish hook, a broken or smashed finger, a pulled back, chapped hands, icing and tetanus,
each ending with when it isn't minor; a knitter's or sewer's stitches never get the cut's answer (a
thirty-ninth mixed sweep, 2026-12-15). Anything that is an emergency never gets here: `first_aid_floor` runs first.

The usual order of checks, said as such; the machine's manual comes first, and anything with gas, a flue or the
house's wiring said with its danger. Read only.
"""

from __future__ import annotations

import re
from typing import Optional

from core.logger import get_logger

log = get_logger(__name__)

_CO = ("Never run a generator, a grill, a camp stove or a charcoal anything inside, in a garage or near a window: "
       "carbon monoxide kills without a smell. A battery carbon monoxide alarm is worth having before the outage.")

# a battery power station, a standby generator or an electric tool is never a gas engine's checklist (the review)
# the machine's own kind, never a gas engine's electric start or its battery (the review, 2026-12-02)
_NOT_GAS = (r"^(?![^?]*\b(?:solar|standby|whole[- ]house|home backup|backup power|robot\w*|ego|greenworks|ryobi 40v|"
            r"(?:battery|electric|cordless)[- ](?:powered |operated )?(?:lawn ?mower|mower|chain ?saw|trimmer|weed ?eater|"
            r"leaf blower|blower|snow ?blower|generator|tiller|pressure washer))\b)")

# (what his words ask, the answer), checked in order; each needs its own subject
RULES = (
    # a backup for the well, and water when the power's out (a whole-turn sweep, 2026-12-03: each went to the model;
    # the well down now is core/home_trouble's)
    (r"\b(?:backup|back-up|plan|prepare|ready|in case)\b[^?]*\bwell\b|\b(?:get|have) water\b[^?]*\b(?:power|electricity)\b"
     r"[^?]*\b(?:out|down|off)\b",
     "A backup for the well, in order: stored water first (a gallon a person a day, 10 to 20 for a cow, 1 to 3 for a "
     "goat, about a gallon for 25 hens), rotated so it stays fresh; a generator about three times the pump's running "
     "watts, through a transfer switch or an interlock (never a cord into an outlet); and a hand pump fitted beside the "
     "submersible, which works with no power at all. Keep the well pro's number with the breaker panel. If it's down "
     "now: say \"the well pump quit\" and I'll walk you through it."),
    (_NOT_GAS + r"(?:[^?]*?)(?:\bgenerators?\b[^?]*\b(?:won'?t|will not|doesn'?t|does not|didn'?t|not) (?:start|run|turn over|fire|crank|stay "
     r"running|keep running)|\bgenerators?\b[^?]*\b(?:starts? (?:and|then) (?:dies|stops|quits)|dies|stalls|keeps "
     r"stalling|keeps (?:shutting|cutting) (?:off|out)|keeps dying)\b|\b(?:won'?t|doesn'?t|isn'?t) (?:my |the |our )?(?:[a-z]+ )?generators? (?:start|run|starting|running)\b)",
     "A generator that won't start, in order: the oil (most shut off on low oil, and a slight tilt can trip the sensor: "
     "check it level); the fuel valve and the engine switch both on, and the choke on when it's cold; fresh gas (gas "
     "over a month or two old without stabilizer gums the carburetor: drain it and refill); the spark plug (pull it, "
     "clean or replace it, and check for spark against the engine block); the air filter. Unplug every load before "
     "starting. If it starts and dies, the carburetor's small jet is usually gummed: a carburetor cleaner or a rebuild "
     "kit. " + _CO),
    # sweep 506: running but no power out of the outlets (the model's)
    (_NOT_GAS + r"[^?]*?\bgenerators?\b[^?]*\b(?:no (?:power|electricity|output|voltage)|(?:isn'?t|not|won'?t) "
     r"(?:putting out|making|giving|producing) (?:any )?(?:power|electricity|voltage)|outlets? (?:are|is) dead)\b",
     "A generator that runs but puts out no power: unplug everything, then check its own breakers by the outlets "
     "(reset any that tripped) and the GFCI outlet's reset button. Plug in a lamp you know works. Still nothing on a "
     "running engine usually means it lost its residual magnetism, common after sitting unused: with the engine "
     "running, plug a corded drill into an outlet, hold the trigger and spin the chuck backward by hand for a second "
     "(called flashing the field). If that doesn't do it, the brushes or the voltage regulator (AVR) need a "
     "small-engine shop. Never backfeed the house to test it."),
    (_NOT_GAS + r"(?:[^?]*?)(?:\b(?:chain ?saw|mower|lawn ?mower|weed ?eater|weed ?whacker|string trimmer|tiller|leaf blower|blower|small "
     r"engine|log splitter|pressure washer|four[- ]wheeler|atv|snow ?blower)\b[^?]*\b(?:won'?t|will not|doesn'?t|does "
     r"not|didn'?t) (?:start|run|turn over|fire|stay running|idle)|\b(?:chain ?saw|mower|lawn ?mower|tiller|small engine|"
     r"snow ?blower)\b[^?]*\b(?:starts? (?:and|then) (?:dies|stops)|dies|stalls|bogs down)\b|\b(?:won'?t|doesn'?t|isn'?t) "
     r"(?:my |the |our )?(?:[a-z]+ )?(?:chain ?saw|mower|lawn ?mower|weed ?eater|string trimmer|tiller|leaf blower|small "
     r"engine|log splitter|pressure washer|snow ?blower) (?:start|run|starting|running)\b)",
     "A small engine that won't start, in order: fresh fuel (old gas is the usual culprit; two-strokes need the right "
     "oil mix), the choke and primer as the manual says (a flooded engine: choke off, throttle open, pull until it "
     "fires), the spark plug (clean, gapped, or a new one: they're cheap, and check for spark), the air filter, then "
     "the carburetor (a gummed one starts and dies; carb cleaner or a rebuild kit). On a chainsaw, check the chain "
     "brake is off and the spark arrestor screen in the muffler isn't clogged. Pull the spark plug wire before working "
     "near a blade."),
    (r"\b(?:wood ?stove|stove|fireplace|chimney|flue)\b[^?]*\b(?:smok\w*|back ?draft\w*|puffs?|won'?t draw|not "
     r"drawing|doesn'?t draw)\b|\bsmoke\b[^?]*\b(?:into|in) the (?:house|room|cabin)\b[^?]*\b(?:stove|fireplace)\b",
     "A stove smoking into the house, in order: a cold flue (warm it first with a twist of burning newspaper up in the "
     "firebox before lighting); the damper or air control shut too far; wet wood (seasoned is under 20% moisture); "
     "the house pulling air (a range hood, a dryer or a tight house: crack a window near the stove); then the chimney "
     "itself, a cap clogged with creosote or a bird's nest, or a chimney too short for the roof. Creosote is what a "
     "chimney fire burns: if it hasn't been swept this season, have it swept before using it again. A carbon monoxide "
     "alarm near the stove. A roar like a train, flames or sparks from the chimney's top, or the pipe glowing is a "
     "chimney fire: shut the stove's air, get everyone out and call the fire department."),
    (r"\b(?:keep|stay|staying|keeping)\b[^?]*\bwarm\b[^?]*\b(?:without (?:power|electricity|heat)|no (?:power|"
     r"electricity|heat)|without (?:the |a )?(?:furnace|heater|heat pump)|power (?:is )?out|power outage|in an outage|(?:when|if) "
     r"the power goes out|blackout)\b|\b(?:heat|warm) "
     r"(?:the|my|a|our) (?:house|home|room|cabin)\b[^?]*\b(?:without (?:power|electricity)|no power|power (?:is )?out|"
     r"outage)\b",
     "Keeping warm without power: pick one room (the one with a wood stove, or the smallest on the sunny side), close "
     "it off and hang blankets over the doorways and windows at night; open the curtains to the sun by day. A wood "
     "stove is the best heat; an indoor-rated propane heater (like the small Buddy type) only with a window cracked "
     "and a carbon monoxide alarm. Dress in layers, wool hats, and sleep together under piled blankets. " + _CO +
     " Drip the faucets and open the cabinet doors under sinks so the pipes don't freeze."),
    (r"\bhow long\b[^?]*\bboil\w*\b[^?]*\bwater\b|\bboil\w*\b[^?]*\bwater\b[^?]*\bhow long\b",
     "Bring clear water to a rolling boil for 1 minute; above about 6,500 feet, 3 minutes (CDC). Cloudy water: let it "
     "settle and pour it through a clean cloth or coffee filter first. Let it cool covered, and pour it between two "
     "clean containers a few times to bring back the taste."),
    (r"\b(?:stored|storing|store|stockpiled?|emergency|bottled|tap) water\b[^?]*\b(?:last|keep|good|go bad|expire|shelf life)\b|"
     r"\bhow long\b[^?]*\b(?:can|does|will) (?:you |i )?(?:store|keep) water\b|\bdoes (?:stored |bottled )?water "
     r"(?:go bad|expire)\b",
     "Store-bought bottled water: keep it until its date, cool and out of the sun (Ready.gov), and rotate it into "
     "use before then. Water you fill yourself, in clean food-grade containers away from sun and fumes: replace it "
     "every 6 months (Ready.gov); 8 drops of unscented 6% bleach a gallon keeps it from growing anything meanwhile."),
    # the power out: a generator's place and its hookup, pipes, a phone, cooking (a survival sweep, 2026-12-10:
    # each went to the model)
    (r"\b(?:run|use|put|operate|keep|start|running|using)\b[^?]*\bgenerators?\b[^?]*\b(?:garage|inside|indoors|"
     r"basement|porch|shed|barn|in the house|carport|crawl ?space)\b|\bgenerators?\b[^?]*\b(?:in|inside) (?:the |my |a |our )?"
     r"(?:garage|basement|house|shed|barn)\b",
     "No: never run a generator in a garage (even with the door open), a basement, a shed, a carport, a porch or "
     "anywhere near a window or door. Outside, at least 20 ft from the house, with its exhaust pointed away from "
     "every door, window and vent (the CDC's figure), dry under an open canopy if it rains. Carbon monoxide kills in "
     "minutes without a smell: a battery carbon monoxide alarm in the house, and if anyone gets a headache, dizzy or "
     "sick to their stomach, everyone out into fresh air and call your emergency number."),
    (r"\b(?:hook|hooking|connect|connecting|wire|wiring|tie|tying|plug|plugging|run|running)\b[^?]*\bgenerators?\b[^?]*\b(?:"
     r"house|home|panel|breaker|wiring|outlet|dryer)\b|\bgenerators?\b[^?]*\b(?:to|into) (?:my |the |our )?(?:house|home|"
     r"panel|breaker box|wiring)\b|\bback ?feed\w*\b|\bsuicide cord\b",
     "Two safe ways to power the house from a generator: heavy outdoor extension cords run from the generator to the "
     "things you need (sized for the load: 12 gauge for most), or a transfer switch or an interlock kit with an inlet "
     "on the outside wall, put in by a licensed electrician (it usually needs a permit). Never plug a generator into a "
     "wall or dryer outlet (a \"suicide cord\"): it sends power back out the lines and can kill a line worker or a "
     "neighbour, and can burn the generator and the house when the power comes back. The generator stays outside, "
     "at least 20 ft from the house. " + _CO),
    (r"\bpipes?\b[^?]*\bfreez\w*\b[^?]*\b(?:without (?:power|electricity|heat)|no (?:power|electricity|heat)|(?:power|"
     r"electricity|heat) (?:is |goes |'s |went )?(?:out|off)|outage)\b|\b(?:power|electricity) (?:is |goes |'s |went )?out\b"
     r"[^?]*\bpipes?\b[^?]*\bfreez",
     "Keeping pipes from freezing with the power out: keep one room warm, open the cabinet doors under sinks on outside "
     "walls, and let the faucets drip, hot and cold. If the house will sit below freezing for long: shut off the main "
     "(know where it is now), open every faucet, drain the water heater with its power or gas off first, flush the "
     "toilets, and put RV antifreeze in the drains and traps. Never thaw a pipe with an open flame: warm towels or a "
     "hair dryer once the power is back. A pipe that has already burst: say \"a pipe burst\"."),
    (r"\bcharg\w*\b[^?]*\b(?:phones?|cell|tablet|radio|laptop)\b[^?]*\b(?:without|no) (?:power|electricity)\b|"
     r"\bcharg\w*\b[^?]*\b(?:phones?|cell|tablet|radio|laptop)\b[^?]*\b(?:power (?:is |goes |'s )?out|outage|off grid)\b",
     "Charging a phone without power, in order: stretch it first (low power mode, screen dim, airplane mode when you "
     "don't need it); a power bank charged ahead of time; a car's USB port or a 12 V adapter with the engine running "
     "and the car outdoors, never in a closed garage; a folding solar panel with a USB port (about 20 W in sun "
     "charges a phone in a few hours); a hand-crank radio or a pedal generator; or a battery power station. A radio "
     "with spare batteries keeps the news coming when the phone is saved for calls."),
    (r"\bcook\w*\b[^?]*\b(?:without (?:power|electricity)|no (?:power|electricity)|power (?:is |goes |'s )?out|outage)\b",
     "Cooking without power: inside, only on top of a wood stove or in a fireplace with its flue open. Everything "
     "else burns outdoors, away from windows: a camp stove, a grill, a propane burner or a rocket stove (\"teach me "
     "to build a rocket stove\"), and a solar oven on a sunny day. Bring a pot to a boil, then wrap it in blankets "
     "or a cooler (retained-heat cooking) to finish beans and rice with little fuel; canned food is already cooked. "
     + _CO),
    # well water gone wrong (a sweep of homestead trouble, 2026-12-10: each went to the model, and a smell of rotten
    # eggs had been taken for a gas leak; core/first_aid_floor now leaves the water's own smell alone)
    (r"\bwater\b[^?]*\b(?:smells?|stinks?|reeks?|tastes?|smelling)\b[^?]*\b(?:rotten eggs?|sulfur|sulphur)\b",
     "Water that smells of rotten eggs is hydrogen sulfide, from the ground or from sulfur bacteria, not a gas leak. "
     "Only the hot water: usually the water heater's magnesium anode rod reacting; an aluminum-zinc anode rod (or a "
     "powered one) fixes it, and flushing the tank helps. All the water: shock-chlorinate the well by your county "
     "health department's sheet, and if it comes back, a filter made for it (an air-injection iron and sulfur "
     "filter, or a chlorinator). Strong enough to smell is usually not a health risk at that level, but have the well "
     "tested for bacteria anyway, since the same bacteria can mean the well is open to the surface. If the smell is "
     "in the air of a room and not the water, treat it as gas: get out and call from outside."),
    (r"\b(?:well |tap |drinking )?water\b[^?]*\b(?:cloudy|muddy|murky|brown|dirty|silty)\b[^?]*\b(?:rain\w*|storm|flood\w*)\b|"
     r"\b(?:rain\w*|storm|flood\w*)\b[^?]*\b(?:well |tap |drinking )?water\b[^?]*\b(?:cloudy|muddy|murky|brown|dirty|silty)\b",
     "Well water that turns cloudy after rain means surface water is getting into the well, and germs can come with "
     "it. Don't drink it until it's tested: boil it a full minute, or use bottled water. Have it tested for coliform "
     "bacteria at a state-certified lab (your county health department names one). Then check the well: the cap tight "
     "and sealed, the casing at least a foot above the ground, the ground sloping away from it, and no water pooling "
     "around it; a well flooded over its top needs shock-chlorinating and a test before anyone drinks again."),
    # the place's systems when they don't work (a sweep of homestead trouble, 2026-12-10: each went to the model)
    (r"\bbatter(?:y|ies)\b[^?]*\b(?:hot|warm|heating up|swell\w*|swollen|bulg\w*|hiss\w*|boil\w*)\b|\b(?:hot|swollen|"
     r"bulging)\b[^?]*\bbatter(?:y|ies)\b",
     "A battery that's hot: if it's swelling, hissing, smoking, smells of rotten eggs or burning, or is too hot to keep "
     "your hand on, stay back from it, and if there's smoke or fire get everyone out and call your emergency number; never water on a "
     "lithium fire. If it's only warm: turn off the charging at its breaker (the solar or charger first, then the "
     "inverter's loads) without touching the terminals, and let it cool. Then look for why: a loose or corroded "
     "connection (one terminal hotter than the rest is the usual sign), the charge voltage set too high for this "
     "battery's type, one failing cell (a lead-acid cell that bubbles harder than the others), or too much load. "
     "Lead-acid gives off hydrogen while charging: air it out, no sparks. Have it checked before you charge it again."),
    (r"\b(?:solar|panels?|charge controller)\b[^?]*\b(?:not|isn'?t|aren'?t|won'?t|doesn'?t|stopped|quit) (?:charg\w*|"
     r"working|making (?:power|anything))\b|\bwhy (?:isn'?t|aren'?t|won'?t)\b[^?]*\b(?:solar|panels?)\b[^?]*\bcharg\w*",
     "Solar not charging, in order: sun on the panels (shade on even one cell cuts a whole string; clean off dust "
     "and snow); the breakers, disconnects and fuses between panels, controller and battery; the charge controller's "
     "display or error code (its manual says what each means); a full battery (the controller stops charging, which "
     "is normal); a loose or wet plug at the panels; then, with the disconnect off, a meter on the panels' wires: near "
     "the label's open-circuit voltage in sun means the panels are fine and the fault is after them. A lithium battery "
     "whose BMS has shut off can read 0 V until a charger wakes it. Disconnect the panels before the battery, and "
     "connect the battery first, or some controllers are damaged."),
    (r"\belectric (?:fence|fencing)\b[^?]*\b(?:not|isn'?t|won'?t|doesn'?t|stopped|quit|weak|dead|no)\b|\b(?:fence "
     r"(?:charger|energi[sz]er))\b[^?]*\b(?:not|isn'?t|won'?t|stopped|dead)\b",
     "An electric fence not working, in order: the charger plugged in or its battery charged, and its light blinking; "
     "a fence tester at the charger's terminals (most livestock need about 3,000 V, goats and sheep about 4,000); the "
     "ground: at least three ground rods 6 to 8 ft long and 10 ft apart, in damp soil, with tight clamps (dry ground "
     "is the most common cause of a weak fence); then walk the line with the tester, looking for a short: weeds or a "
     "branch on the wire, a broken insulator, a wire touching a metal post or the ground. Turn the charger off before "
     "you touch the wire to fix it."),
    (r"\bseptic\b[^?]*\b(?:back\w*|backing up|overflow\w*|full|smell\w*|slow|gurgl\w*|problem)\b|\b(?:toilets?|drains?)"
     r"\b[^?]*\bbacking up\b",
     "A septic backing up: stop using water now (no laundry, showers, dishes or flushing). Sewage in the house is a "
     "health hazard: keep people and pets away from it, gloves and boots to clean, and bleach after. If only one drain "
     "is slow, it's a clog in that line; if every drain is slow or the lowest one backs up, the tank is likely full or "
     "its outlet or the drain field is failing: call a septic pumper. Keep vehicles off the drain field, no chemical "
     "additives, and have the tank pumped about every 3 to 5 years."),
    # minor first aid (a first-aid sweep, 2026-12-10: each went to the model). Emergencies never reach these: the
    # safety floor (core/first_aid_floor.py) answers first, in every turn; each row ends with when it isn't minor
    (r"\bsplinters?\b",
     "A splinter: wash your hands and the spot, wipe tweezers with rubbing alcohol, and pull it out along the angle it "
     "went in; one under the skin can be eased up first with a needle wiped the same way. Squeeze a little to let it "
     "bleed, wash it, and cover it. Get it seen if it's deep, under a nail, glass or metal you can't get all of, or it "
     "turns red, hot and swollen over the next days."),
    # sweep 587: a jellyfish sting (it had the bee sting's "treat a sting", which is wrong for it)
    (r"\bjelly ?fish\b[^?]*\bstings?\b|\bstung by (?:a )?jelly ?fish\b",
     "A jellyfish sting: get out of the water, then rinse the spot with seawater, never fresh water (it can fire more "
     "stingers); vinegar first for box jellyfish where they live. Lift off any tentacles with tweezers or a gloved "
     "hand, not bare fingers, then soak it in water as hot as is comfortable (about 110 to 113 F) for 20 to 45 "
     "minutes, or use an ice pack if there's no hot water, and ibuprofen for the pain. No rubbing, no urine. Call your "
     "emergency number for trouble breathing, chest pain, a sting over a large area or on the face, or feeling faint."),
    (r"\b(?:bee|wasp|hornet|yellow ?jacket)s? stings?\b|\bstung by (?:a )?(?:bee|wasp|hornet|yellow ?jacket)\b|\b(?:treat|do "
     r"for|do about)\b(?![^?]*\b(?:jelly ?fish|stingrays?|scorpions?|man o'? ?war)\b)[^?]*\bstings?\b",  # not jellyfish: sweep 587
     "A bee or wasp sting: scrape a bee's stinger out sideways with a fingernail or card as soon as you can, wash it, "
     "and hold something cold on it for 10 minutes; an antihistamine or hydrocortisone cream helps the itch and "
     "swelling. Call your emergency number now (and use an epinephrine auto-injector if they have one) for trouble breathing, swelling "
     "of the lips, tongue or throat, hives spreading over the body, dizziness or vomiting, or many stings at once."),
    (r"\bclean\w* (?:a |the |my )?(?:cut|scrape|wound|graze)\b|\b(?:cut|scrape|graze)\b[^?]*\bclean\w*\b",
     "Cleaning a cut: wash your hands, press with a clean cloth until it stops bleeding, then rinse it under clean "
     "running water and wash around it with soap (not in it); pick out dirt with tweezers wiped in alcohol. A thin "
     "layer of petroleum jelly or antibiotic ointment, a bandage, and a fresh one each day or when it's wet or dirty. "
     "It needs care if it's deep or gaping, from an animal bite, or won't stop bleeding after 10 minutes of pressure."),
    # knitting, sewing and needlework's stitches are never a cut's (a thirty-ninth mixed sweep, 2026-12-15: "I
    # dropped a stitch" got "a cut likely needs stitches")
    (r"^(?![^?]*\b(?:knit\w*|crochet\w*|purl\w*|sew\w*|sewing|embroider\w*|quilt\w*|needlepoint|cross[- ]stitch|yarn|"
     r"dropped (?:a |my )?stitch\w*|cast(?:ing)? on|bind off|skipp\w* stitch\w*|stitch(?:es)? (?:per|count|marker)|"
     r"seam|hem|machine)\b)[^?]*(?:\bstitch(?:es)?\b|\bsutures?\b)",
     "A cut likely needs stitches, best within about 6 to 8 hours, if: it's deeper than about 1/4 inch or you can see "
     "fat or muscle, the edges gape or won't stay together, it's longer than about 1/2 inch on a hand, face, joint or "
     "genitals, it's still bleeding after 10 minutes of firm pressure, or it's from a bite or something dirty or "
     "rusty. Bleeding that spurts or soaks through is an emergency: press hard and call your emergency number."),
    (r"\bpoison (?:ivy|oak|sumac)\b",
     "Poison ivy: wash the skin with soap and cool water as soon as you can (within an hour takes off most of the "
     "oil), and wash the clothes, gloves and tools that touched it, or they spread it again. For the rash: cool "
     "compresses, calamine lotion or hydrocortisone cream, and an antihistamine for the itch at night. Never burn "
     "the plants: the smoke can harm the lungs. Get it seen if it's on the face, eyes or genitals, covers a large "
     "area, oozes pus or brings a fever; trouble breathing after smoke from it is an emergency."),
    (r"\bticks?\b[^?]*\b(?:off|out|remove\w*)\b|\bremov\w*\b[^?]*\bticks?\b|\bbitten by a tick\b|\btick bites?\b|"
     r"\bticks? (?:on|in|stuck (?:in|on)) (?:my|me|his|her|our) (?:legs?|arms?|skin|back|neck|head|body|scalp)\b",
     "Taking a tick off: fine-tipped tweezers right at the skin, then pull straight up with steady pressure, no "
     "twisting or jerking. Clean the bite and your hands with rubbing alcohol or soap. Never use heat, nail polish or "
     "petroleum jelly. Note the date, and keep the tick in a sealed bag. See a doctor if a rash (often a red ring), "
     "fever, aches or tiredness come in the next 30 days."),
    (r"\b(?:sprain\w*|twisted|rolled)\b[^?]*\b(?:ankle|wrist|knee)\b|\b(?:ankle|wrist|knee)\b[^?]*\b(?:sprain\w*)\b",
     "A sprain: rest it, ice it 15 to 20 minutes every 2 to 3 hours for the first 2 days (a cloth between ice and "
     "skin), wrap it snugly with an elastic bandage (not tight enough to numb), and keep it raised above the heart. "
     "Get it X-rayed if you can't take four steps on it, the bone itself is tender, it's numb, it looks bent, or it "
     "isn't better in a few days."),
    (r"\bnose ?bleeds?\b|\bnose (?:is )?bleeding\b",
     "A nosebleed: sit up and lean forward (never back: the blood goes down the throat), pinch the soft part of the "
     "nose shut, and hold it 10 to 15 minutes without letting go to check, breathing through the mouth. A cold cloth "
     "on the bridge helps. Get care if it lasts more than 20 minutes, follows a blow to the head, is very heavy, or "
     "happens on blood thinners."),
    (r"\bblisters?\b(?![^?]*\b(?:paint|beetle|agent)\b)",
     "A blister: leave it whole if you can (the skin is its bandage) and pad it with moleskin cut in a ring around "
     "it. A big, painful one: wash it, wipe a needle with alcohol, prick it at the edge, let it drain, leave the skin "
     "on, then ointment and a bandage. Get it seen if it turns red, hot or oozes pus, or with diabetes or poor "
     "circulation."),
    (r"\bsun ?burn\w*\b",
     "Sunburn: cool showers or cool, damp cloths, aloe or a plain moisturizer, plenty of water, and ibuprofen for the "
     "pain; leave any blisters whole, and keep it out of the sun until it heals. Get care for blisters over a large "
     "area, fever or chills, or confusion, faintness or vomiting, which is heat illness: cool them and call."),
    (r"\b(?:cut|wound|scrape|bite)\b[^?]*\binfect\w*\b|\binfect\w*\b[^?]*\b(?:cut|wound|scrape)\b",
     "Signs a cut is infected: redness that spreads, warmth, swelling, pus, or pain that gets worse after the second "
     "day instead of better. See a doctor for those. Red streaks running up from it, a fever, or feeling sick with it "
     "need care the same day."),
    (r"\bfish ?hooks?\b[^?]*\b(?:in|stuck|caught)\b|\bhook\b[^?]*\bin (?:my|his|her|their) (?:finger|hand|skin)\b",
     "A fish hook in the skin: never near the eye, a joint or deep in the face or hand, those are for a doctor. If "
     "only the point is in (the barb isn't), back it out. If the barb is in, push the point on through the skin, cut "
     "the barb off with side cutters, and back the hook out the way it came. Wash it well, cover it, and check your "
     "tetanus shot is up to date. Watch it for infection."),
    (r"\b(?:broke|broken|fractured?)\b[^?]*\b(?:finger|thumb|toe)\b|\b(?:finger|thumb|toe)\b[^?]*\b(?:broken|"
     r"fractured)\b",
     "A finger or toe that may be broken: ice it in a cloth, keep it raised, take off any rings now before it swells, "
     "and tape it to the one beside it with a little padding between. Get it X-rayed in a day or two: a crooked or "
     "unstable break heals wrong without a splint. Get it seen today if it's bent out of line, the skin is broken over "
     "it, or the tip is cold, pale, numb or turning dark purple (its blood may be cut off)."),
    (r"\b(?:smash\w*|crush\w*|slamm\w*|jamm\w*|hit|stubb\w*)\b[^?]*\b(?:finger|thumb|toe)\b",
     "A smashed finger: ice it (in a cloth) and keep it raised. Blood pooling under the nail that throbs can be let "
     "out by a doctor, which eases the pain fast. Get it seen if it's bent or won't straighten, you can't bend it, "
     "the nail is torn off or the skin split, or it's numb: those can be a break or need stitches."),
    (r"\b(?:pull\w*|strain\w*|hurt|threw out)\b[^?]*\b(?:back|muscle)\b|\bback (?:is )?(?:hurting|sore|out)\b",
     "A pulled back muscle: keep moving gently (bed rest slows it), ice for the first day or two, then heat, and "
     "ibuprofen if you can take it. Lift with the legs and don't twist. Get care if pain runs down a leg with "
     "numbness or weakness, it follows a fall, comes with fever, or isn't better in a few weeks. Losing control of "
     "the bladder or bowels, or numbness between the legs, is an emergency."),
    (r"\b(?:chapped|cracked|dry)\b[^?]*\bhands?\b|\bhands?\b[^?]*\b(?:chapped|cracked|splitting)\b",
     "Chapped, cracked hands from outdoor work: a thick ointment (petroleum jelly, lanolin or a farmer's balm) at "
     "night under cotton gloves heals them fastest; gloves outside, warm not hot water, and ointment after washing. "
     "A crack that bleeds: clean it, a dab of ointment and a bandage. Get it seen if one turns red, swollen or oozes."),
    (r"\bhow long\b[^?]*\bice\b|\bice\b[^?]*\bhow long\b",
     "Icing an injury: 15 to 20 minutes at a time, with a cloth between the ice and the skin, every 2 to 3 hours "
     "for the first day or two. Never ice straight on skin, or longer than 20 minutes: it can burn. After that, heat "
     "often helps stiff muscles more. Get it seen if the swelling or pain is getting worse, or isn't better in a "
     "few days."),
    (r"\btetanus\b|\brusty nail\b|\bstepped on a nail\b|\bcut\b[^?]*\b(?:fence wire|barbed wire|rusty|wire fence|"
     r"sheet metal|tin)\b",
     "A nail or rusty metal wound: let it bleed a little, wash it well with soap and water, and cover it. Get a "
     "tetanus booster if it's dirty or deep and your last shot was over 5 years ago, or you don't know when it was "
     "(10 years for a clean, minor cut). A nail through a shoe into the foot should be seen: it can carry infection "
     "deep. Watch it for redness, swelling or fever."),
    (r"\b(?:first ?aid|first-aid|med(?:ical)?) kit\b",
     "A first aid kit for a homestead: adhesive bandages in sizes, gauze pads and rolls, a pressure bandage and a "
     "tourniquet (and learn to use it), medical tape, elastic wraps, butterfly closures, saline or clean water for "
     "rinsing wounds, antiseptic wipes, antibiotic ointment, tweezers and sharp scissors, nitrile gloves, a CPR mask, "
     "a thermometer, an emergency blanket, burn gel, instant cold packs, pain relievers and antihistamine, your own "
     "prescriptions for a few days, and a first aid guide. Check it twice a year for what's used or expired; a class "
     "with the Red Cross is the best thing in it."),
)


# An outage and emergency round (a preparedness sweep, 2026-12-13: 15 of 40 went to the model): food in an outage,
# no stove or grill for heat or indoors, a 72-hour kit, evacuating, shutting off gas and water, after a flood, medicine
# and staying cool without power, batteries and earthquakes. After `RULES`; anything urgent names his emergency number.
OUTAGE = (
    # sweep 419: a winter outage (each went to the model)
    (r"^(?![^?]*\b(?:greenhouse|hoop ?house|barn|coop|garage|tent|camper|rv|smell\w*|headaches?|dizzy|sick|alarm)\b)[^?]*\b(?:propane|kerosene|buddy)\b[^?]*\bheaters?\b[^?]*\b(?:indoors?|inside|in (?:the |my |our )?(?:house|home|room|bedroom))\b",
     "A propane heater indoors: only one labeled for indoor use, with a low-oxygen shutoff and a tip-over switch "
     "(the small portable \"buddy\" kind), never a patio, construction or torpedo heater. Crack a window an inch for "
     "air, keep 3 ft clear around it, turn it off when you sleep or leave the room, keep the big tank outside, and "
     "have a working carbon monoxide alarm in the room. Headache, dizziness or nausea: turn it off and get outside."),
    (r"\b(?:when|after|once) (?:the )?(?:power|electricity) (?:comes|came|is|'s) (?:back|on)\b",
     "When the power comes back: wait a few minutes before turning big things back on, then one at a time (the "
     "furnace, well pump, fridge and freezer first), so the surge doesn't trip breakers. Turn a generator off and "
     "unplug it before switching the house back to the line. Check the fridge and freezer: food above 40 F for "
     "more than 2 hours goes; freezer food with ice crystals can refreeze. Reset clocks, and check the sump pump, the "
     "well's pressure and any pipes that may have frozen."),
    (r"\bkeep\w*\b[^?]*\bfood\b[^?]*\bcold\b[^?]*\b(?:power|outage|electricity)\b|\bfood cold\b[^?]*\boutage\b",
     "Keeping food cold in an outage: keep the fridge and freezer shut (a fridge holds about 4 hours, a full "
     "freezer about 48, a half-full one 24). Group frozen food together, fill empty freezer space with jugs of "
     "water or ice, and move the fridge's milk, meat and leftovers to a cooler packed with ice or snow in "
     "sealed bags, kept in the shade. A fridge thermometer tells you: 40 F or below is safe."),
    (r"\b(?:gas|oven|range|stove)\b[^?]*\bfor heat\b|\bheat\w*\b[^?]*\bwith (?:a |the |my )?(?:gas )?(?:stove|oven)\b",
     "No: never heat a house with a gas stove or oven. Burners and ovens aren't made to run for hours, and they"
     " can fill the house with carbon monoxide, which you can't see or smell. Use a heater rated for indoor "
     "use, a wood stove with its flue, or warm one room with blankets and layers, and keep a working carbon "
     "monoxide alarm."),
    (r"\b(?:grill|barbecue|bbq|charcoal|camp stove|propane stove)\b[^?]*\b(?:indoors|inside|in (?:the |my )?(?:house|garage|tent))\b",
     "No: never use a grill, charcoal, or a camp or propane stove indoors, in a garage, or in a tent, even with"
     " a door or window open. They make carbon monoxide, which kills quietly in a closed space. Cook outside, "
     "well away from doors and windows. Headache, dizziness, nausea or sleepiness after one has run inside: get"
     " everyone into fresh air and call your emergency number."),
    (r"\b(?:make|build|put together|pack)\w*\b[^?]*\b72[- ]hour (?:kit|bag)\b|\b72[- ]hour (?:kit|bag)\b",
     "A 72-hour kit, one per person in a backpack: water (a gallon a person a day, or a filter and bottles), 3 "
     "days of no-cook food, a flashlight or headlamp with spare batteries, a radio (hand-crank or battery), "
     "first aid and a week of medicines, a phone charger and power bank, cash, copies of IDs and documents, a "
     "change of clothes and rain gear, a blanket, a whistle, a multitool, hygiene items, and dust masks. Check "
     "it twice a year."),
    (r"\b(?:make|plan|create)\w*\b[^?]*\bevacuation plan\b|\bevacuation plan\b",
     "An evacuation plan: know two ways out of your area (roads can close), a meeting place near home and one "
     "out of town, and a friend or relative out of the area everyone checks in with. Decide where you'd stay, "
     "plan for pets and medicines, keep the car's tank at least half full, and keep a go-bag by the door. Sign "
     "up for your area's emergency alerts, and practice once."),
    (r"\bwhat\b[^?]*\b(?:take|bring|grab|pack)\b[^?]*\bevacuat\w*\b",
     "What to take when you evacuate (the five Ps): people and pets; prescriptions, glasses and medical gear; "
     "papers (IDs, insurance, deeds, bank details, in a waterproof bag or on a drive); personal needs (clothes,"
     " chargers, cash, your go-bag); and priceless things you can carry. Then go early, and tell your out-of-"
     "area contact where you're headed."),
    (r"\bshut\w*\b[^?]*\b(?:my |the )?gas\b(?! (?:can|cap|tank|station|pedal))",
     "Shutting off the gas at the meter: with a wrench, turn the valve on the pipe a quarter turn so its tab "
     "sits crosswise to the pipe (off). Do it only if you smell gas, hear it hiss, or are told to. If you smell"
     " gas, get everyone out first and don't touch switches, phones or anything that sparks inside; call your "
     "gas company or your emergency number from outside. Once it's off, only the gas company turns it back on."),
    (r"\bshut\w*\b[^?]*\b(?:my |the )?(?:main )?water(?: main)?\b|\bwater main\b",
     "Shutting off the water main: find the main valve where the water line comes into the house (a basement "
     "wall, a crawl space, near the water heater, or a utility closet; on a well, the valve after the pressure "
     "tank, and switch off the pump's breaker). A wheel valve turns clockwise; a lever turns a quarter turn, "
     "crosswise to the pipe. Find and label it now, before a burst pipe."),
    (r"\bafter (?:a |the )?flood\b|\bflood\w*\b[^?]*\bclean\w*\b",
     "After a flood: return only when officials say it's safe. Don't go into a flooded basement while the power"
     " might be on, and keep clear of downed lines. Wear boots, gloves and a mask; floodwater carries sewage. "
     "Photograph everything for insurance, throw out food and anything soft that got wet, dry the house out "
     "within 48 hours to stop mold (fans, a dehumidifier, open walls), and have the well tested before drinking"
     " from it."),
    (r"\b(?:know|tell)\b[^?]*\bfood\b[^?]*\bsafe\b[^?]*\b(?:power|outage)\b|\bfood\b[^?]*\bafter (?:a |the )?(?:power outage|outage)\b",
     "Is the food safe after an outage? Fridge food kept above 40 F for over 2 hours (meat, fish, milk, eggs, "
     "leftovers, soft cheese) goes in the trash. Freezer food that still has ice crystals or reads 40 F or "
     "below can be refrozen or cooked. Never taste to check. When in doubt, throw it out."),
    (r"\b(?:medicine|medication|insulin|meds)\b[^?]*\b(?:cold|cool)\b[^?]*\b(?:power|outage)\b|\b(?:insulin|medicine)\b[^?]*\bwithout power\b",
     "Medicine that needs cold in an outage: many, like most insulin, keep at room temperature (under about 86 "
     "F) for a set time, often about 28 days once out of the fridge: check the label or ask your pharmacist "
     "now, before an outage. A cooler with ice packs works, the medicine in a sealed bag kept from touching the"
     " ice directly (it can't freeze). Ask your pharmacist about any that got too warm."),
    (r"\b(?:stay|keep)\w*\b[^?]*\bcool\b[^?]*\b(?:power|electricity)\b",
     "Staying cool without power: stay low in the house and in the coolest room, close blinds on the sunny "
     "side, open windows at night for a cross breeze, drink water often, wet your skin or a cloth and sit in "
     "the breeze, and take a cool shower. Go to a cooling center or a cool place if it gets too hot. Confusion,"
     " hot dry skin or fainting is heat stroke: call your emergency number."),
    (r"\bwhat batteries\b|\bbatteries\b[^?]*\b(?:keep|store|stock)\b|\b(?:keep|store|stock)\b[^?]*\bbatteries\b",
     "Batteries to keep: AA and AAA for flashlights, radios and headlamps (most of what you'll need), a few 9V "
     "for alarms, and whatever your devices use (C, D, coin cells for medical devices). Lithium AA and AAA last"
     " longest in storage (up to 20 years) and in cold. Plus a charged power bank or two for phones. Store them"
     " cool and dry in their packs, and date them."),
    (r"\bprepar\w*\b[^?]*\bearthquake\b|\bearthquake\b[^?]*\bprepar\w*\b",
     "Preparing for an earthquake: strap tall furniture, the water heater and TVs to the wall; move heavy "
     "things off high shelves and away from beds; know how to shut off the gas and water. Keep shoes and a "
     "flashlight by the bed, a kit with water and food, and a family plan. In the shaking: drop, cover under a "
     "sturdy table, and hold on until it stops."),
)


MINOR_TWO = (  # minor first aid, a second round (2026-12-13), checked first; each ends with when it isn't minor; said as
    # it is (a fourteenth mixed sweep, 2026-12-14): a bump on the head, something in the eye, a bitten tongue, a rash
    # from hay, a burn from a hot pipe
    # a fifteenth mixed sweep (2026-12-14): troubles said like things done ("I put ...", "I bought ...")
    (r"\b(?:touched|grabbed|put (?:my|his|her) hand on|got (?:shocked|zapped|hit) by|shocked by|zapped by)\b[^?]*"
     r"\belectric fence\b|\belectric fence\b[^?]*\b(?:shocked|zapped|got) (?:me|him|her)\b",
     "A jolt from an electric fence: a proper fencer's pulse is short and rarely does lasting harm. Sit a minute, look "
     "for a small burn where you touched it and cool it under running water. Call your emergency number for chest "
     "pain, a racing or skipping heartbeat, trouble breathing, passing out or confusion, or if you were held on the "
     "wire or have a pacemaker. A fence wired to house power with no fencer is dangerous: turn it off, get checked."),
    (r"\b(?:did something to|hurt|tweaked|banged|injured|messed up) (?:my|his|her) knee\b",
     "A hurt knee: rest it, ice 15 to 20 minutes a few times a day, a compression wrap, and keep it up for the first "
     "two days; walk on it only as it lets you. See a doctor if it swelled within hours, you heard a pop, it gives way "
     "or locks, or it isn't better in a week. Can't put weight on it, can't straighten it, or it looks out of place: "
     "get it seen today."),
    # sweep 607: a concussion's signs (it went to the model)
    (r"\bconcuss\w*\b",
     "Signs of a concussion, after a blow to the head (or a hard jolt): a headache, feeling foggy or slowed down, "
     "confusion or not remembering what happened, dizziness or balance trouble, nausea, blurry vision, and bothered "
     "by light or noise; they can show up hours later. Stop what you're doing, rest, no driving, and have someone "
     "with you. An emergency now: vomiting more than once, a headache getting worse, very sleepy or hard to wake, one "
     "pupil bigger than the other, slurred words, weakness or numbness, a seizure, or passing out. Otherwise get it "
     "checked by a doctor within a day, and rest from screens and hard work until it clears."),
    (r"\b(?:bump|knot|goose ?egg|lump)\b[^?]*\bhead\b|\b(?:hit|bumped|banged|smacked) my head\b",
     "A bump on the head: a cold pack in a cloth, 15 to 20 minutes, and rest. Watch it for the next day, and have "
     "someone check on you: vomiting more than once, a headache getting worse, confusion, very sleepy or hard to "
     "wake, one pupil bigger than the other, slurred words, weakness or a seizure is an emergency. A blood thinner "
     "or over 65: get it checked even if you feel fine."),
    (r"^(?![^?]*\b(?:metal|steel|sliver of|chemical|bleach|lye|acid|cleaner|stuck in)\b)[^?]*\b(?:sawdust|dust|dirt|"
     r"sand|grit|pepper|eyelash|bug|something|soap|shampoo|hay|chaff|grass)\b[^?]*\bin (?:my|his|her|their|the) eyes?\b",
     "Something in your eye: don't rub it. Blink a lot, pull the upper lid out over the lower one, and flush it with "
     "clean water or saline for a few minutes (a cup or a sink tap, eye open). Pepper or soap: keep rinsing until "
     "the sting eases. Still feeling it after flushing, a scratchy pain that won't stop, blurry sight, or anything "
     "metal or stuck in it: an eye doctor or urgent care today."),
    (r"\bbit (?:my|his|her) (?:tongue|lip|cheek)\b",
     "A bitten tongue or lip: press a clean cloth on it for 10 minutes, then something cold (an ice cube or a "
     "popsicle). Rinse with salt water after meals while it heals, a few days. A gaping cut, one through the lip's "
     "edge, or bleeding past 15 minutes of pressure needs stitches."),
    (r"\brash\b[^?]*\b(?:hay|straw|grass|weeds|plants?|gloves|wool|sawdust|cedar)\b",
     "A rash from hay or plants: wash the skin with soap and cool water and change clothes; dust and mold in hay "
     "itch, and some plants irritate. Then a cool compress, hydrocortisone 1% or calamine, and an antihistamine for "
     "the itch. Long sleeves and gloves next time. Blisters in lines is poison ivy's; spreading redness, warmth, "
     "fever, or hives with trouble breathing need a doctor (the last one is an emergency)."),
    (r"\b(?:burned|burnt) (?:my \w+ )?(?:on|by) (?:the |a )?(?:exhaust(?: pipe)?|muffler|tailpipe|pipe|engine|grill|stove|"
     r"iron|woodstove|wood stove|kettle|pan)\b",
     "A small burn: hold it under cool running water for 20 minutes, not ice, and take off rings or a watch near it "
     "before it swells. Then cover it loosely with plastic wrap or a non-stick dressing; no butter, oil or "
     "toothpaste, and don't pop blisters. A burn bigger than your palm, on the face, hands' joints or groin, or "
     "white, leathery or numb needs a doctor."),
    (r"^\s*(?:how (?:do|can|should) (?:i|we) |how to )(?:prevent|avoid)\b[^?]*\b(?:heat ?stroke|heat exhaustion|heat illness|overheating)\b",
     "Preventing heat stroke when you work outside: drink before you're thirsty, about a cup every 15 to 20 minutes, "
     "with something salty or an electrolyte drink on a long sweaty day; do the heavy work in the morning and "
     "evening, rest in the shade often, and wear loose, light-colored clothes and a wide hat. Ease into hot work over "
     "a week or two if you're not used to it, and watch each other. Stop and cool off at the first headache, "
     "dizziness, cramps or nausea (heat exhaustion). Confusion, hot dry or red skin, or collapse is heat stroke: call "
     "your emergency number and cool them fast."),
    (r"^\s*(?:hey mia,? )?i (?:just )?(?:scraped|skinned|grazed) (?:my|both) (?:knees?|elbows?|hands?|arms?|legs?|shins?)\b|"
     r"\b(?:clean\w*|treat\w*|care for|take care of)\b[^?]*\b(?:(?:small|little|minor) cuts?|scrapes?|grazes?|scratch(?:es)?|road rash)\b"
     r"(?![^?]*\b(?:dogs?|cats?|horses?|goats?|chickens?|animal)\b)",
     "A small cut or scrape: wash your hands, rinse it under clean running water for a few minutes and wash around it "
     "with soap (not in it), and pick out any grit with tweezers wiped in alcohol. Press with a clean cloth if it's "
     "bleeding. A thin layer of petroleum jelly keeps it moist and heals it faster, then a bandage, changed daily. A "
     "tetanus shot if yours is over 5 years old and it was dirty. See a doctor if it gapes, won't stop bleeding after "
     "10 minutes of pressure, has dirt you can't get out, or shows infection."),
    (r"\bheadaches?\b[^?]*\b(?:without (?:medicine|meds|pills)|naturally|home remed\w*)\b|\b(?:natural|home)\b[^?]*\bheadaches?\b",
     "A headache without medicine: drink a big glass of water (thirst is a common cause) and eat something if you've "
     "skipped a meal; lie down in a dark, quiet room; a cold pack on the forehead or a warm one on the back of the "
     "neck; a little coffee or tea helps some; loosen tight shoulders and stretch your neck; sleep. Call your "
     "emergency number for the worst headache of your life coming on suddenly, or one with a stiff neck and fever, "
     "confusion, weakness, or after a hit to the head."),
    (r"\bmosquito bites?\b|\bbug bites?\b|\binsect bites?\b",
     "Mosquito and bug bites: wash them, hold something cold on them, then hydrocortisone 1% cream or calamine, and "
     "an antihistamine by mouth for many bites; don't scratch them open. See a doctor for redness that spreads, "
     "streaks or warms, fever or body aches in the days after, or a bullseye rash (that's a tick's)."),
    (r"\bchiggers?\b",
     "Chigger bites: shower and scrub with soap and warm water as soon as you can (they're tiny mites clinging to the "
     "skin; they don't burrow), and wash those clothes hot. The itch peaks in a day or two and lasts a week or more: "
     "hydrocortisone 1%, calamine, cool compresses, an antihistamine by mouth at night. Next time: permethrin on "
     "clothes, repellent on the skin, pants tucked into socks. See a doctor if bites look infected."),
    (r"\bfish ?hooks?\b[^?]*\b(?:out|remov\w*|stuck|in (?:my|his|her|your))\b|\bremov\w*\b[^?]*\bfish ?hooks?\b",
     "A fish hook in the skin: if only the point is in, back it out. With the barb buried (and not near an eye, a "
     "joint or a tendon): the string-yank way: loop fishing line around the bend, press the hook's eye down against "
     "the skin, and yank the line sharply parallel to the skin; or push the point on through, cut the barb off with "
     "pliers, and back the hook out. Wash it well. Leave it in and see a doctor for an eye or face, a deep hook, or a "
     "joint, and get a tetanus shot if yours is over 5 years old."),
    (r"^(?![^?]*\bback\b)[^?]*?\b(?:pulled|strained|torn) (?:a )?(?:muscle|hamstring|calf|groin|shoulder)\b|\bmuscle (?:strain|pull)\b",
     "A pulled muscle: rest it from what hurts (gentle movement, not bed rest), ice 15 to 20 minutes every 2 to 3 "
     "hours for the first 2 days (a cloth between), a snug wrap, and keep it raised. Ibuprofen or acetaminophen as "
     "the label says. After 2 or 3 days, warmth and gentle stretching. Most heal in 2 to 6 weeks. See a doctor for a "
     "pop when it happened, a big bruise or dent, weakness, numbness, or one that isn't better in a week or two."),
    (r"\bjammed (?:a |my |his |her )?(?:finger|thumb|toe)s?\b|\b(?:finger|thumb)s?\b[^?]*\bjammed\b",
     "A jammed finger: ice it (in a cloth) 15 minutes at a time and keep it raised; buddy tape it to the finger next "
     "to it, with gauze between, for comfort; move it gently after a day or two so it doesn't stiffen. See a doctor if "
     "it's crooked, you can't straighten the tip (a mallet finger needs a splint for weeks), it's badly swollen or "
     "numb, or it isn't better in a week: it may be broken."),
    (r"\bheat rash\b|\bprickly heat\b",
     "Heat rash: cool off and stop sweating: a cool shower, loose cotton clothes, a fan, and let the skin air-dry. "
     "Skip heavy creams and ointments (they block the sweat ducts); calamine helps the itch. It clears in a few days "
     "once you're cool. See a doctor if it lasts more than a few days or looks infected (pus, fever)."),
    (r"\bbruises?\b[^?]*\b(?:heal|faster|go away|quicker)\b|\bbruis\w*\b[^?]*\bhow\b",
     "A bruise: ice it in a cloth for 15 to 20 minutes a few times a day for the first day or two, and keep it raised; "
     "after that, warm compresses help the body clear it. It goes purple, green, then yellow over about 2 weeks. See "
     "a doctor for a big, swelling, very painful bruise, bruises that come with no reason, or a fall while on a blood "
     "thinner."),
    (r"\bingrown (?:toe)?nails?\b",
     "An ingrown toenail: soak the foot in warm, soapy water 15 minutes 3 or 4 times a day, then gently lift the nail's "
     "edge and tuck a wisp of cotton or dental floss under it; roomy shoes; cut nails straight across, never rounded or "
     "short. See a doctor for pus, spreading redness or a red streak, and first of all if you have diabetes or poor "
     "circulation: never home surgery then."),
    (r"\bstiff neck\b|\bneck (?:is )?(?:stiff|sore|crick)\b|\bcrick in (?:my|the) neck\b",
     "A stiff neck: keep moving it gently through its range, warmth (a hot shower or heating pad) or ice, whichever "
     "helps, ibuprofen or acetaminophen as the label says, and a pillow that keeps the neck level. It usually eases in "
     "a few days. Call your emergency number for a stiff neck with fever and headache, or after an injury; see a "
     "doctor for numbness or weakness in an arm."),
    (r"\b(?:dog|cat) bites?\b[^?]*\b(?:myself|me|my (?:hand|arm|leg|finger))\b|\b(?:clean|treat)\w*\b[^?]*\b(?:dog|cat) bites?\b"
     r"(?![^?]*\b(?:on|to) (?:my|the) (?:dog|cat|goat|horse|chicken)\b)",
     "A dog or cat bite on you: wash it under running water with soap for 5 minutes, press to stop the bleeding, an "
     "antibiotic ointment and a clean bandage. See a doctor the same day for any bite that broke the skin (cat bites "
     "infect very often, and the doctor decides on antibiotics, tetanus and rabies). Find out the animal's rabies "
     "shots, and report a stray's or a stranger's dog's bite to animal control."),
    (r"\bspider bites?\b|\bbit(?:ten)? by a spider\b",
     "A spider bite: most are harmless: wash it, a cool compress, keep it raised, and an antihistamine for the itch. "
     "Watch for a black widow's (pain spreading from the bite, cramps, sweating) or a brown recluse's (a blister that "
     "turns dark and becomes a spreading sore over days): call your poison control center or see a doctor at once. "
     "See a doctor too for spreading redness, red streaks or fever."),
)


def fix_rule(context, words: str = "") -> Optional[str]:
    """Pure logic. The checks or rule his words ask about (`MINOR_TWO`, a second round of minor first aid, first;
    `RULES`, then `OUTAGE`, an outage and emergency round), or None."""
    said = str(words or "")
    for pattern, answer in MINOR_TWO + RULES + OUTAGE:
        if re.search(pattern, said, re.I):
            return answer
    return None


def register_fix_rule_actions(registry) -> None:
    """Registers fix_rule (the Garage's, in its maintenance domain): read only, his own words; asked with none of its
    topics (now with the well water's, the batteries', the solar's, the fence's and the septic's troubles), it names
    them."""
    from core.assistant_actions import AssistantAction

    registry.register(AssistantAction(
        name="fix_rule", domain="maintenance",
        description="What to check when a generator or small engine won't start or a wood stove smokes, keeping warm "
                    "without power, boiling and storing water, where a generator may run and how to hook it to the "
                    "house, keeping pipes from freezing, charging a phone and cooking with the power out, well water "
                    "that smells of rotten eggs or turns cloudy after rain, a hot battery, solar not charging, an "
                    "electric fence not working, a septic backing up, a first aid kit.",
        parameters={"type": "object", "properties": {"question": {"type": "string", "description": "his words"}},
                    "required": []},
        handler=lambda c, a: fix_rule(c, str(a.get("question") or "")) or (
            "Which one? I know a generator or small engine that won't start, a smoking wood stove, keeping warm "
            "without power, boiling or storing water, where a generator may run and how to hook it to the house, "
            "pipes, charging a phone and cooking with the power out, well water that smells or turns cloudy, a hot "
            "battery, solar not charging, an electric fence, a septic backing up, and a first aid kit."),
        prompt_arg="question", trigger_phrases=("won't start", "stove smoking", "first aid kit")))
