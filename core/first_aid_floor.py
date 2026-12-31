"""
core.first_aid_floor
======================

A floor for emergencies happening now (Jarvis brainstorm 4.2; Zac, 2026-11-23: "the ultimate tool offline and online
for survival skills"), the same idea as core/safety_floor.py: a deterministic check before the model, so the first
words he gets in an emergency never wait on a model that may be slow, offline, or wrong. It runs even when no model
is set up (the desktop's three chat boxes ask `detect` before giving up on a turn).

**When** (`detect`): the words name an emergency (each kind's own pattern in `KINDS`) and don't read as a question
about the topic or a past one. A question ("what are the signs of a stroke?", "how do you treat a snakebite?") goes
to her library as usual, unless the same words say it's happening ("what do I do, my baby is choking right now").
Something from the past ("my dad had a heart attack in 2019") isn't one, nor practice asked for ("give me a choking
drill", core/drills.py), unless the same words say it's real ("he's choking, this is not a drill"). Panicked words are short, so no pronoun is
needed: "baby not breathing" counts. Each pattern asks for a person or body where an everyday sentence could match
("my laptop won't wake up", "a 2-stroke chainsaw", "the power got cut off", "my heart stopped when I saw the bill").

**The home's own** (2026-11-25): a fire, a gas leak and carbon monoxide are kinds too, first in `KINDS`: get out,
then call from outside (`HOME`), and an animal named is never a reason to stay quiet about them ("the barn is on
fire and the horses are inside"). A power line knocked, blown or brought down is the shock kind's too (a
forty-fifth mixed sweep, 2026-12-15: "the wind knocked down the power line" had reached nothing).

**The farm's own** (a sweep of homestead emergencies, 2026-12-10: 31 of 59 had reached nothing): someone trapped or
crushed (a tractor rolled over, a PTO or an auger, a grain bin, a silo, a manure pit, a well, a tree or a log on
them: stop the machine, and never go in after them), lightning (safe to touch; CPR), a flood (high ground, never
through moving water), a fall, a kick or a trampling (keep the neck still), insulin run out or sugar low, and
someone else threatening suicide (stay with them, take away the means, the country's crisis line); and wider words
for ice, a car in the water, heat, frostbite, an allergy with a sting, wild mushrooms, smoking hay, a fire that got
away, a glowing stovepipe and a finger cut off. A deer, a bull or cattle named with no person is an animal's, like
the rest.

**Everyday emergencies** (a sweep, 2026-12-10: 18 of 40 said the everyday way had reached nothing): kinds for an
eye hurt (rinse a chemical 15 to 20 minutes; never pull out what's stuck), a baby coming, and urgent illness (blood
thrown up, a baby's fever, a high fever, the right lower belly with a fever, a hot swollen leg with short breath: the
emergency room today); and wider words for breath, a numb or drooping face, sudden confusion, a head hit then
vomiting, a bone through the skin or a limb bent wrong, a worst-ever headache, too much of a medicine, fumes after
mixing cleaners, stings then wheezing, a sugar reading said as a number, a fingertip cut off and a cut on oneself
that won't stop (its steps come before core/safety_floor's words, core/talk_it_out.py). The person words need a
word boundary ("son" inside "poison" had made a dog a person). A second sweep the same day (20 of 40 more had
reached nothing): someone not responding (never a phone, a computer or a bank), about to pass out, a fall from a
roof or not able to get up, a car accident (never one last year), sudden sight lost in one eye, a racing heart with
faintness, turning purple, a hand caught in a log splitter, a magnet swallowed, the wrong pills, an appendix
bursting, a stiff neck with a fever, a blood pressure of 180 or more, a black widow's bite, and a bat in the
bedroom while asleep (rabies). A third sweep (22 of 40 more): asked to call an ambulance or "send help" (she
can't place the call, so she says so and gives the number at once: kind "call"), "I think I'm dying", someone not
moving, not waking up or collapsed, "I think he's dead", can't talk right or an arm gone weak, kicked by a horse
(not responding still leads), a tree or tractor fallen on someone, "my chest is killing me", lips swelling, a
diabetic emergency, water rising with someone stuck on the roof, and a child into the pills or the gummies.
A fourth (4 of 40): a head hit then not making sense, sweating with the left arm or jaw hurting (never from grinding
or gum), a throat gone tight after a sting or a food, and fentanyl or another opioid taken.
A fifth, said roundabout or half-said (20 of 40): staring and won't answer, can't wake him (never for school),
someone lying in the road, breathing gone gurgly or barely there, lips looking blue, grey and sweaty, went down
twitching, acting drunk without drinking, mumbling and can't stand, sick after a generator ran, berries or rat poison
eaten, pinned against a gate, an eye that can't see, a cold white leg, a pregnancy with spots or a terrible headache,
a dog's bite to the face, a low sugar that can't swallow, and shivering hard with slurring. These are each kind's first
alternative.
A sixth, said in a panic (14 of 40): "emergency" alone, "pls help my baby" (never with homework), "dad down in the
barn", "blood wont stop", "hit his head bad", "fell cant get up", "my hand is cut bad", "its my heart", "we crashed"
(never on the couch, at mom's or yesterday), "my dad is grey" (never grey-haired), "she cant talk" (never right now)
and "he cant move his arm".
A seventh, said indirectly (22 of 40, 2026-12-11): keeps passing out (never a phone), a floppy baby, a lethargic
child with a fever, a sunken soft spot or no wet diaper, a foot gone black (never from mud), blood in the pee with a
fever, a bite swelling fast, a baby screaming with its legs pulled up, a stiff neck with a purple rash, garbled
speech, drooling and can't swallow, a body stiff and jerking, wheezing and can't get words out, acting strange
after a head hit, a hip with the leg turned out, a chainsaw's kickback, blood spurting (never a pipe), grandpa's
pills missing, hearing voices telling someone to hurt themself, a horse or tractor on someone, and contractions
before 37 weeks.
An eighth, outdoors and crisis said indirectly (27 of 40, 2026-12-11): shot himself, a gaping cut, lost in the
woods and cold, hot and not sweating, through the ice, pulled out of the pool, a hook near the eye, a bear, can't
put weight on it, back pain with tingling legs, a dive into shallow water and can't move, a head into the
windshield, a deer or tree hit (never last year), stung by a swarm (never bees moving into a hive), can't keep
water down, a bead or battery up the nose or in the ear, bleeding through a pad an hour, a yellow newborn not
feeding, a bunch of someone's pills, a coin or peanut swallowed with drooling, and burns on the face.
A small engine's exhaust smoke asked about ("why is my small engine smoking?", a shop sweep 2026-12-11) is a
diagnosis, never a house fire; flames, fire or a burning smell beside it still count. An animal in labor ("what do I do
when my goat is in labor?", a livestock sweep 2026-12-11) is her own, never a person's childbirth.

**What she says** (`reply`): fixed, human-written words: call the emergency number first (by his country,
core/region.py, never a number that might be wrong), then the first thing to do now for each kind that matched, most
time-critical first (choking before CPR, so "she's choking and can't breathe" gets the thrusts), from the standard
first-aid guidance (American Red Cross and American Heart Association). No medicine doses: those come from the
emergency operator. Then that she'll stay with him.

**A first-aid answer from her library** (`library_floor`, core/tool_loop.py): when the question is about one of
these emergencies (`topic_kinds`, happening now or not), the answer ends with when to call and the number, unless it
already gives it.

**After it** (`floor_kind_of`): his next words in the same emergency go on to the model, which reads the conversation
with the floor's reply in it; the fixed words are said again only for a different emergency.

**Missing one is worse than a false alarm** (the ninth review, 2026-11-25): narrowing these words to quiet a false
alarm ("mom passed out the cookies") had silenced real ones ("grandma fell off the horse and isn't breathing", "dad
has collapsed", "he cut his finger off a minute ago help"), so the words stay wide, and a false alarm is the accepted
cost; tests/test_first_aid_floor_never_misses.py holds every real phrasing the reviews found.
A figure of speech ("drowning in work") or a past clause ("had a heart attack last year") takes out only its own
words, and the rest is checked again (`_without`, the Fable review, 2026-11-25: one everyday phrase had silenced the
emergency beside it, "he was burning brush and his clothes caught fire"); words typed or heard without their
apostrophes are read as said (`normalised`: "hes passed out", "im bleeding"); and a follow-up naming an emergency the
last reply didn't cover is answered.

**Scope, honestly:** a floor, not a medic. It catches clear words and misses some indirect ones (the tests list both);
a false positive costs one careful message with the number in it. Reviewed 2026-11-23 against a corpus of panicked
phrasings and everyday sentences (tests/test_first_aid_floor.py).
"""

from __future__ import annotations

import re
from typing import Optional

_PEOPLE = (r"wife|husband|son|daughter|dad|father|mom|mother|friend|kid|kids|baby|child|toddler|infant|brother|"
           r"sister|grandpa|grandma|grandfather|grandmother|neighbou?r|partner|boy|girl|uncle|aunt|cousin|man|woman|guy|"
           r"lady|person|worker|coworker|boss|teenager|nephew|niece")
# the person (the Fable review, 2026-11-25: "husband collapsed in the kitchen", "our son collapsed", "a man
# collapsed at the store" had been missed for want of "my")
_WHO = (r"(?:he|she|they|i|we|someone|somebody|the baby|baby|grandma|grandpa|granny|mom|mum|dad|mother|father|"
        r"(?:my|our|the|a|his|her|their) (?:\w+ ){0,2}(?:" + _PEOPLE + r")|(?:" + _PEOPLE + r"))")
_CPR_SHORT = "If they stop responding and aren't breathing normally, start CPR: push hard and fast in the center of the chest."

# Each kind: (id, the words that say it, what to do after "Call {number} now."). Most time-critical first; when several
# match, the first two are said.
KINDS: list[tuple[str, re.Pattern, str]] = [
    # the home's own emergencies, first: get out, then call (2026-11-25: "I smell gas", "my carbon monoxide alarm is
    # going off" and "there's a fire in the kitchen" had reached nothing). From the US Fire Administration's and the
    # NFPA's home fire guidance, gas utilities' leak steps and the CDC's on carbon monoxide.
    # wide on purpose (the Fable review of the home kinds: "the toaster is on fire", "i smell smoke", "help fire" had
    # been missed): anything on fire, smoke seen or smelled, a fire named; "I'm on fire today" is the accepted false alarm
    ("fire", re.compile(r"\bon fire\b|\bin flames\b|\bcaught fire\b|\bcatching fire\b|\bburning (?:down|up)\b|"
                        # anything burning, said any way (Fable's check: "the apartment is burning", "the woods behind
                        # my house are burning" had gone quiet); a figure is _FIGURE's
                        # ...but "the truck is burning oil" is an engine using it up (a twenty-second mixed sweep,
                        # 2026-12-14), never a fire: only those words
                        r"\b(?:is|are|'s|s|was|were) (?:still )?burning\b(?! oil\b)|\b\w+s burning\b(?! oil\b)|"
                        # oil or a pan burning on the stove, said any way ("there's oil burning on the stove" had gone
                        # quiet: the same sweep)
                        r"\b(?:oil|grease) (?:is )?burning (?:on|in) (?:the |a |my )?(?:stove|stovetop|pan|pot|skillet|oven|fryer)\b|"
                        r"\b(?:pan|pot|skillet) (?:is )?burning\b|"
                        r"\bflames?\b.{0,25}\b(?:coming|in the|out of|from|everywhere|shooting|spreading)\b|"
                        r"\b(?:there are|there'?s|i see|we see|see) (?:\w+ )?flames\b|\ba fire (?:started|broke out)\b|"
                        r"\b(?:outlet|plug|cord|wire|wiring|panel|toaster|microwave|dryer|motor|heater|appliance|charger|"
                        # a battery bank or an inverter smoking (a sweep of homestead trouble, 2026-12-10: no words)
                        r"batter(?:y|ie)|battery bank|inverter|power station|e-?bike battery|"
                        # a pump, a cord, a power strip or the panel smoking or melting (a ninth mixed sweep,
                        # 2026-12-14: "the well pump is smoking" and "the extension cord is melting" had gone quiet)
                        r"pump|well pump|sump pump|extension cord|power strip|surge protector|fuse box|breaker box|"
                        r"light fixture|fixture|fan|space heater)s?"
                        r" (?:is |are |'s )?smoking\b|"
                        r"\b(?:outlet|plug|cord|extension cord|wire|wiring|power strip|surge protector|switch|breaker|"
                        r"panel)s? (?:is |are |'s )?(?:melting|melted)\b|"
                        r"\bsmells? (?:like |of )smoke\b|\bsmoke everywhere\b|"
                        # a vehicle smoking, and a burning smell from an appliance or the wiring (a sweep of everyday
                        # words, 2026-12-10: "my truck is smoking from under the hood" and "the dryer smells like
                        # burning" had gone quiet; a false alarm is the better miss)
                        r"\b(?:car|truck|van|suv|tractor|engine|hood|dash(?:board)?|mower|atv|side ?by ?side|golf cart)s? "
                        r"(?:is |are |'s )?(?:smoking|on fire)\b|\bsmok(?:e|ing) (?:is )?(?:coming |pouring )?(?:out )?"
                        r"(?:from )?(?:under )?the (?:hood|dash(?:board)?|engine)\b|"
                        r"\b(?:outlet|plug|cords?|wires?|wiring|panel|breaker box|switch|toaster|microwave|dryer|washer|"
                        r"furnace|heater|space heater|fridge|freezer|appliance|charger|lamp|light|fan|tv|computer|"
                        r"batter(?:y|ies)|inverter|power station|car|truck|van|engine|hood)\b.{0,25}\b(?:smells?|smelling) (?:like |of )?"
                        r"(?:burning|burnt|something burning|burnt (?:plastic|wires?|rubber))\b|"
                        r"\bsmoke alarms?\b.{0,40}\b(?:smoke|flames?|fire|going|blaring|beeping|sounding|woke)\b|"
                        r"^\s*(?:help\W*)?fire\b|\b(?:house|garage|kitchen|barn|shop|brush|grass|chimney|grease|"
                        r"electrical|car|truck|wood ?stove|attic|basement|field|wild) ?fire\b|\bfire in (?:the |my |our )?\w+|"
                        r"\b(?:we|i) (?:have|got) a fire\b|\bthere'?s (?:a )?fire\b|\bthe fire is (?:spreading|growing|"
                        r"getting bigger|out of control|in the)\b|\bcan'?t put (?:the |it )?(?:fire )?out\b|\bcan'?t get (?:it|the fire|the flames) out\b|"
                        r"\b(?:smell|smells|see|seeing) (?:smoke|flames|something burning)\b|\b(?:full of|filling (?:up )?"
                        r"with) smoke\b|\bsmoke (?:is )?(?:coming|pouring|rising) (?:out|from|through)\b|\bsmoke alarms?\b"
                        r".{0,25}\b(?:going off|went off|beeping|won'?t stop|screaming|sounding)\b|\bsomething(?:'s| is)? "
                        r"burning\b|\bflames? (?:coming|shooting) (?:out|from)\b|\bsparks? (?:and|with) smoke\b|"
                        # a fire that's got away, said any way (the review, 2026-12-02: these had gone quiet)
                        r"\bfire (?:(?:we|i|they|he|she|you) (?:built|made|started|lit) )?(?:is |'s )?(?:spreading|getting "
                        r"away|out of control|jumped)\b|"
                        # a fire said to be spreading, after any words (2026-12-10: "how do I start a fire in the wood
                        # stove its spreading to the floor" had gone quiet)
                        r"\bfire\b.{0,60}\b(?:it'?s|its|it is|it'?s now) (?:spreading|out of control|getting (?:bigger|away)|"
                        r"on the (?:floor|wall|ceiling|rug|carpet))\b|\bkeep (?:the |a )?fire from (?:spreading|reaching|getting)\b|"
                        r"\bcan'?t (?:keep|get) (?:the |a )?fire under control\b|\b(?:playing with (?:matches|a lighter)|"
                        r"trying to start a fire at (?:my|our|the) (?:house|home))\b|\bchimney caught\b|"
                        # a sweep of homestead emergencies, 2026-12-10: these had no words
                        r"\bhay\b.{0,25}\b(?:smoking|smoldering|smouldering|steaming and hot|burning)\b|\bfire (?:got|has "
                        r"gotten|is getting) away\b|\b(?:(?:wood ?)?stove ?pipe|chimney|flue)\b.{0,20}\b(?:glowing|red[- ]hot|roaring)\b"),
     "Get everyone out and stay out; don't stop for things. Crawl low under smoke, and feel a door with the back of "
     "your hand before you open it: if it's hot, use another way out. Close doors behind you, meet outside, and never "
     "go back in. A grease fire on the stove, only if it's small and you can: slide a lid over it and turn off the "
     "heat; never water."),
    ("gas", re.compile(r"\b(?:smell|smells|smelling|smelled|reeks?|reeking|stinks?|odor|odour)\b.{0,15}\b(?:gas|propane|"
                       r"natural gas|rotten eggs?)\b(?!\s+(?:station|prices?|mileage|tank fill))|\b(?:gas|propane)\s+"
                       r"(?:smell|odou?r|leak\w*|is leaking|leaking|(?:is )?hissing)\b|\b(?:leaking|hissing) (?:gas|propane)\b|\bhissing (?:from|at|by) "
                       r"the (?:gas|propane)\b|\b(?:hit|cut|broke|nicked|damaged|dug into|dug up|ruptured|punctured) "
                       r"(?:a |the |our )?gas (?:line|pipe|main)\b|\bgas (?:line|pipe|main) (?:is |was |has )?(?:broken|"
                       r"broke|cut|hit|damaged|leaking|ruptured|burst|split)\b|\bleft the gas on\b|\bgas (?:is )?in the "
                       r"(?:house|kitchen|basement|room)\b|\brotten egg (?:smell|odou?r)\b|\b(?:propane|gas) tank\b.{0,15}"
                       r"\b(?:leak\w*|hissing)\b|"
                       # a gas meter, regulator or valve hissing (a ninth mixed sweep, 2026-12-14)
                       r"\b(?:gas|propane) (?:meter|regulator|valve|line|pipe|tank|bottle|cylinder)s? (?:is |are )?"
                       r"(?:hissing|leaking)\b|"
                       # the gas said to smell, the thing first (a ninth mixed sweep, 2026-12-14: "my propane smells"
                       # and "my propane tank smells" had reached the model)
                       r"\b(?:gas|propane)(?: tank| tanks| line| lines| stove| range| oven| heater| water heater| furnace| dryer| fireplace| grill)?"
                       r" (?:smells?|stinks?|reeks?|smelling|stinking)\b"),
     "Leave now, everyone and the pets, and leave the door open behind you. Don't switch any light or appliance on or "
     "off, don't light anything, and don't use a phone until you're well away outside. Call from outside, and the gas "
     "or propane company's emergency line too. Don't go back in until they say it's safe."),
    ("co", re.compile(r"(?:\b(?:throw\w* up|threw up|vomit\w*|headache|head (?:is )?pound\w*|dizzy|sleepy)\b.{0,60}\bgenerator (?:was |is |has been )?running\b|\bgenerator (?:was |is |has been )?running\b.{0,60}\b(?:throw\w* up|threw up|vomit\w*|headache|dizzy|sleepy)\b)|\b(?:carbon monoxide|monoxide|co2?)\s+(?:alarm|detector|monitor|sensor|meter)s?\b|"
                      r"\bcarbon monoxide\b|\b(?:generator|grill|engine|car|truck|heater) (?:is |was )?(?:running|on) in "
                      r"the (?:garage|house|basement|shop|tent|camper)\b|(?<![.\d])\b\d+ ?ppm\b(?!.{0,20}\b(?:nitrit\w*|nitrat\w*|ammonia|salt|sodium|chlorine|"
                      # a reading of a curing salt or a fish tank is never carbon monoxide (a false-alarm check, 2026-12-10)
                      r"iron|tds|calcium|sulfur|magnesium|nutrients?))|"
                      r"\b(?:left|ran|running|using|lit|burning)\b.{0,20}\b(?:car|truck|engine|generator|charcoal grill|"
                      r"grill|gas heater|kerosene heater|propane heater)\b.{0,30}\b(?:inside|in the (?:garage|house|"
                      r"basement|tent|camper|shop))\b|\b(?:car|truck|engine|generator|grill)\b.{0,15}\b(?:left |was |is )?"
                      r"running\b.{0,20}\b(?:inside|in the (?:garage|house|basement|shop))\b|\b(?:charcoal |gas )?grill "
                      r"(?:inside|in the house)\b"),
     "Get everyone, the pets too, out into fresh air now, and leave the door open. Call from outside. Anyone with a "
     "headache, dizziness, sleepiness, nausea or confusion needs care now: tell the operator. Don't go back in until "
     "the fire department says it's clear."),
    ("choking", re.compile(r"(?:\b(?:swallowed|inhaled|breathed in)\b.{0,30}\b(?:coin|peanut|nut|grape|bead|button|marble|toy|piece|candy)\b.{0,40}\b(?:drool\w*|cough\w*|gagg\w*|can'?t swallow|wheez\w*)\b)|\bchok(?:ing|es|ed)\b|"
                           r"\b(?:something|food|a \w+|it) (?:is )?(?:stuck|caught|lodged) in (?:his|her|their|my|the "
                           r"baby'?s) throat\b|\bheimlich\b"),
     "If they can't cough, speak or breathe: give 5 firm back blows between the shoulder blades with the heel of your "
     "hand, then 5 quick thrusts in and up with your fist just above the belly button; keep switching until it comes "
     "out. A baby under one year: face down along your forearm, 5 back blows, then face up, 5 chest thrusts in the "
     "center of the chest. If they stop responding, lower them down and start CPR."),
    ("anaphylaxis", re.compile(r"(?:\b(?:stung|stings|attacked)\b.{0,30}\b(?:swarm of|dozens of|lots of|so many|a bunch of) (?:bees|wasps|hornets|yellow ?jackets)\b|\b(?:swarm of|dozens of|lots of|so many|a bunch of) (?:bees|wasps|hornets|yellow ?jackets|stings)\b.{0,30}\b(?:stung|dizzy|swell\w*|can'?t breathe)\b|\b(?:dozens of|so many|a bunch of) stings\b|\bstung\b.{0,40}\b(?:dizzy|faint\w*|passing out)\b)|\banaphyla\w*|\b(?:lips?|face|tongue|eyes?|throat) (?:is |are |got |went |getting )?"
                               # a third sweep of everyday emergencies, said as speech comes through (2026-12-10): these had gone quiet
                               r"(?:huge|puffy|puffed up|blown up|ballooning|swelled up)\b|\b(?:throat|tongue|lips?|face) (?:is |are |keeps )?(?:swelling|closing|"
                               r"swollen|swelling up)\b|\ballergic reaction\b|\bepi-?pen\b|\ballergic\b.{0,30}\b(?:stung|got stung|bit|bitten|"
                               r"ate|eaten)\b|\b(?:stung|bitten)\b.{0,30}\b(?:is|he'?s|she'?s|they'?re) allergic\b|"
                               # stings or a food, then wheezing or hives all over (a sweep, 2026-12-10)
                               r"\b(?:stung|stings|bitten|ate|eating|after eating)\b.{0,50}\b(?:wheez\w*|hives all over|"
                               r"can'?t breathe|throat (?:is )?(?:tight|closing))\b|"
                               # a fourth sweep (2026-12-10): "I got stung and my throat feels tight"
                               r"\b(?:stung|bitten|ate|eating)\b.{0,50}\bthroat (?:feels|is getting|getting|went) "
                               r"(?:tight|weird|thick|swollen|closed?)\b"),
     "If they have an epinephrine auto-injector (an EpiPen), use it now: press it hard into the outer thigh and hold it "
     "there for a few seconds; through clothes is fine. Keep them lying down with legs raised, or sitting up if "
     "breathing is easier. A second dose may be needed if they're no better after 5 to 15 minutes and help hasn't "
     "come."),
    # a weather and outdoor sweep (2026-12-14): "the pond ice broke and my son is in the water" had reached the model
    ("drowning", re.compile(r"\bice\b.{0,25}\b(?:broke|gave way|cracked)\b.{0,30}\b(?:is|are|went|fell) (?:in|into) the "
                            r"(?:water|pond|lake|river|creek)\b|"
                            r"(?:\b(?:went|fell|broke) through the ice\b|\bpulled (?:\w+ )?out of the (?:pool|water|pond|lake|river|creek|tub|bath)\b.{0,40}\b(?:cough\w*|confused|not breathing|blue|limp|unconscious)\b)|\bdrown(?:ing|ed)?\b|\bwent under\b.{0,25}\b(?:isn'?t|not|hasn'?t|didn'?t) "
                            r"(?:coming|come|came) (?:back )?up\b|\b(?:pulled|got) (?:him|her|them|my \w+) out of the (?:water|pond|"
                            r"pool|lake|river|creek)\b|\bfell (?:in|into) the (?:pond|pool|lake|river|creek|water)\b|"
                            r"\bfell through (?:the )?ice\b|\b(?:car|truck|tractor|atv)\b.{0,25}\b(?:went|drove|slid|rolled|is|"
                            r"ended up) (?:in|into|off into) the (?:creek|river|pond|lake|water)\b"),
     "Get them out of the water without going in yourself if you can: reach with a pole or throw something that "
     "floats. If they aren't breathing normally, start CPR; drowning is a lack of air, so give rescue breaths too if "
     "you know how. Keep them warm."),
    ("shock", re.compile(r"\b(?:tree|limb|branch)\b.{0,25}\b(?:on|onto|across|into|took down) (?:the |a )?power "
                         r"lines?\b|\belectrocut\w*|\b(?:got|been|was|is) (?:shocked|zapped)\b|\belectric(?:al)? shock\b|"
                         r"\btouched (?:a|the) (?:live|power) (?:wire|line)\b|"
                         # a power line brought down, said as what did it (a forty-fifth mixed sweep, 2026-12-15:
                         # "the wind knocked down the power line" went to the model)
                         r"\b(?:knocked|blew|brought|took|pulled|tore) (?:down )?(?:a |the |our |my )?power lines?(?: down)?\b|"
                         r"\bpower lines?\b.{0,25}\b(?:down|touch\w*|"
                         r"hit|broke|broken|fell|fallen|snapped|on the ground|sparking|arcing|in (?:my|the|our) (?:yard|"
                         r"driveway|road|field))\b|\bdowned (?:power )?lines?\b|\blive wires?\b.{0,20}\b(?:down|on the "
                         r"ground|sparking)\b|\b(?:wire|line|electric line|power cable|cable)s? (?:is |are |was |has )?"
                         r"(?:down|fell|fallen|sparking|arcing)\b|\bpower lines?\b.{0,20}\bon (?:him|her|them|me|my|the|"
                         r"our)\b"),
     "Don't touch them until the power is off: switch it off at the breaker or unplug it, or push the source away with "
     "something dry that isn't metal (a wooden broom handle). Stay well back from a downed power line, at least 35 "
     "feet. If a line is on a vehicle you're in, stay inside unless it catches fire; then jump clear with your feet "
     "together, never touching the vehicle and the ground at once, and shuffle away. Once it's off, if they aren't "
     "breathing normally, start CPR; cover any burns loosely."),
    # a sweep of homestead emergencies, 2026-12-10: farm machinery, grain, pits and wells, lightning and floods had no
    # words. From OSHA's and the extension services' farm rescue guidance, the National Weather Service's on
    # lightning and floods
    ("trapped", re.compile(r"(?:\b(?:horse|cow|bull|tractor|atv|four.?wheeler|truck|car|log|tree)\b.{0,15}\b(?:fell|rolled|landed|tipped) (?:on|onto|over on) (?:him|her|them|me|my (?:dad|mom|son|daughter|husband|wife|kid|baby|brother|sister|grandpa|grandma|father|mother|friend|boy|girl|partner|uncle|aunt|neighbor|nephew|niece|cousin))\b|\b(?:tractor|atv|four.?wheeler|truck|mower) rolled\b.{0,40}\bunder (?:it|the)\b)|(?:\bpinned\b.{0,40}\b(?:can'?t get up|can'?t move|can'?t breathe)\b|\bpinned (?:him|her|them|me) (?:against|under|between)\b)|\b(?:tractor|tree|log|car|truck|wall|beam|load|bales?|logs|pallet|machine|equipment)s? (?:fell|"
                           # a third sweep of everyday emergencies, said as speech comes through (2026-12-10): these had gone quiet
                           r"rolled|landed|came down|tipped) (?:on|onto) (?:him|her|them|me|my|his|their|the baby|a kid)\b|"
                           r"\b(?:tractor|mower|atv|four[- ]wheeler|truck|car|skid steer)\b.{0,25}\b(?:rolled|flipped|"
                           r"tipped)(?: over)?\b.{0,20}\b(?:on|onto)\b|\b(?:pinned|trapped|crushed|stuck) (?:under|beneath|"
                           r"between)\b|\b(?:caught|pulled|wrapped|stuck|trapped) (?:in|into) (?:the |a )?(?:pto|auger|"
                           r"baler|combine|belt|chain|machine|grinder|chipper|wood chipper|roller|gears?|power take[- ]off|log splitter|"
                           r"splitter|press|mixer|conveyor|winch|mower deck)\b|"
                           r"\b(?:grain bin|grain|silo|manure pit|manure tank|cistern|trench)\b.{0,30}\b(?:stuck|trapped|"
                           r"buried|sinking|went in|collapsed|under)\b|\b(?:stuck|trapped|buried|sinking|fell|collapsed) "
                           r"(?:in|into|down) (?:the )?(?:grain|grain bin|silo|manure pit|well|cistern|trench)\b|\b(?:tree|"
                           r"log|limb|branch|wall|beam|load|bales?)\b.{0,15}\b(?:fell|rolled|landed|came down) on (?:him|"
                           r"her|them|me|my|his|top of)\b|"
                           # fumes from a manure pit, a silo or a septic tank (a sweep of emergencies said as statements, 2026-12-14): its answer keeps rescuers out
                           r"\b(?:fumes|gas)\b.{0,30}\b(?:manure pit|manure tank|manure lagoon|silo|septic tank)\b|"
                           r"\b(?:manure pit|manure tank|silo|septic tank)\b.{0,30}\b(?:fumes|passed out|collapsed|overcome)\b"),
     "Stop the machine first: engine off, key out, the PTO off. Don't go into a grain bin, a silo, a manure pit, a "
     "well or a trench after them: the grain, the gas or the walls kill rescuers too; tell the operator so they send "
     "a rescue team, and lower a rope or a ladder if you safely can. Don't try to lift a tractor or a heavy load alone, "
     "and don't pull a caught limb out of a machine; wait for rescue. Press hard on any bleeding you can reach."),
    ("lightning", re.compile(r"\b(?:struck|hit) by lightning\b|\blightning (?:hit|struck|got)\b"),
     "It's safe to touch them: a person struck by lightning carries no charge. If the storm is still on, move them "
     "and yourself to shelter if you can. If they aren't breathing normally, start CPR right away; lightning stops "
     "the heart, and CPR often brings it back. Then look for burns where it went in and out."),
    ("flood", re.compile(r"\b(?:water|flood(?:water)?|creek|river)\b.{0,30}\b(?:rising|coming up|coming in)\b.{0,40}\b(?:stuck|"
                         # a third sweep of everyday emergencies, said as speech comes through (2026-12-10): these had gone quiet
                         r"trapped|on the roof|in the attic|can'?t get out)\b|\b(?:stuck|trapped|caught|stranded) (?:in|by) (?:the )?(?:flood\w*|rising water|high water)\b|"
                         r"\b(?:creek|river|flood ?water|the flood)\b.{0,20}\b(?:rising|coming) (?:into|in) (?:the |our |my )?"
                         # never a basement taking water (core/home_urgent's, the shutoff and the pump)
                         r"(?:house|home|trailer)\b|\bwater is (?:rising|coming) (?:into|in) the car\b"),
     "Get to the highest floor; never into an attic you can't get out of (take something to break through the roof "
     "if you must go up). Don't walk or drive through moving water: 6 inches knocks a person down and a foot "
     "floats a car. Turn off the power at the main only if you're dry and not standing in water. In a car with water "
     "rising, unbuckle, open or break a side window and get out onto the roof."),
    ("cpr", re.compile(r"\b(?:i think |i'?m afraid |i found (?:him|her|them) and )?(?:he|she|they|the baby)(?:'s| is| are) dead\b(?! (?:to me|"
                       # a third sweep of everyday emergencies, said as speech comes through (2026-12-10): these had gone quiet
                       r"tired|serious|wrong|set|broke|on (?:his|her|their) feet))|"
                       r"\b(?:not|isn'?t|aren'?t|ain'?t|stopped|no longer|quit) breathing\b|"
                       r"\b(?:isn'?t|aren'?t) (?:he|she|they|the baby|baby|it) breathing\b|\bno (?:pulse|heartbeat|heart "
                       r"beat)\b|\bcan'?t (?:find|feel) (?:a|his|her|their) (?:pulse|heartbeat)\b|"
                       r"\b(?:his|her|their|baby'?s|the baby'?s) heart (?:has )?stopped\b|\bcardiac arrest\b|"
                       r"\b(?:lips|face|he|she|baby|they|(?:my|the|our|his|her) (?:" + _PEOPLE + r"))(?:'s|'re| is| are)? "
                       r"(?:turning|turned|going) (?:blue|purple|grey|gray)\b|\b(?:baby|he|she|lips|face)(?:'s| is| are) (?:blue|purple)\b"),
     "If they don't respond and aren't breathing normally, start CPR: kneel beside them, heel of one hand in the "
     "center of the chest, the other on top; push hard and fast, about 2 inches deep, 100 to 120 times a minute, "
     "letting the chest come back up each time. A baby: about 1.5 inches deep, with two thumbs or the heel of one "
     "hand. Keep going until help takes over. If there's an AED, turn it on and do what it says."),
    ("breathing", re.compile(r"(?:\bwheez\w*\b.{0,40}\b(?:can'?t (?:get (?:words|a word) out|talk|speak|finish a sentence)|can'?t breathe)\b)|(?:\bbreathing (?:is |sounds |seems |looks )?(?:weird|gurgl\w*|rattl\w*|funny|strange|wrong|noisy)\b|\b(?:can|could) barely breathe\b|\blips?\b.{0,15}\b(?:blue|purple|grey|gray)\b(?!.{0,30}\b(?:popsicle|freezie|slushie|candy|frosting|dye|berr\w*|marker|paint|juice)))|\b(?:can'?t|cannot|can not|struggling to|having trouble) breath(?:e|ing)?\b"
                             r"(?! through (?:my|his|her|their) nose)|"
                             r"\basthma attack\b|\bgasping\b|"
                             # a sweep of everyday emergencies, 2026-12-10: these had gone quiet
                             r"\bcan'?t (?:catch|get) (?:my|his|her|their) breath\b|\bshort(?:ness)? of breath\b|"
                             r"\b(?:trouble|hard time|struggling|having a hard time) breathing\b|\bhard to breathe\b"),
     "Sit them upright, leaning a little forward, and keep them calm. If they have a rescue inhaler, help them use it "
     "as it's prescribed. Loosen anything tight. If their lips go blue or they can't speak, tell the operator."),
    ("bleeding", re.compile(r"\bi (?:need|have|got) to stop (?:the|this|his|her|my|their) bleeding(?=\s*[.!?]*\s*$)|"
                            r"(?:\bshot (?:himself|herself|myself|themselves)\b|\b(?:accidentally|got) shot\b|\b(?:cut|bite|bit|wound|gash|deep)\b.{0,20}\bgaping\b|\bgaping (?:wound|cut|gash|bite)\b)|(?:\b(?:cut|blood|wound|bleed\w*|wrist|leg|arm|neck|artery|thigh|hand)\b.{0,40}\bspurt\w*|\bspurt\w* blood\b|\bblood (?:is )?(?:pumping|pulsing)\b)|(?:\bblood (?:won'?t|will not|doesn'?t|isn'?t|is not) stop\w*|\bcut (?:bad|badly|deep|real bad|really bad|so bad)\b)|\b(?:won'?t|will not|can'?t|doesn'?t|isn'?t|not) stop(?:ping)? bleeding\b|"
                            r"\bbleeding (?:really |so |very )?(?:a lot|badly|bad|heavily|everywhere|out|hard)\b|"
                            r"\b(?:he|she|they|i|baby|it)(?:'s| is| am| are|'m|'re)? (?:still )?bleeding\b"
                            r"(?! (?:the|my|our|his|her|a) (?:brakes?|radiators?|lines?|air|pipes?|system|hydraulics))|"
                            r"\bblood (?:is )?(?:spurting|pouring|everywhere|gushing)\b|"
                            r"\bbleeding (?:won'?t|will not|doesn'?t|isn'?t|is not) stop\w*\b|"
                            # the part said first (a sweep of emergencies said as statements, 2026-12-14: "my leg is
                            # bleeding and won't stop" and "my finger got cut off" had reached the model)
                            r"\bbleeding and (?:it )?(?:won'?t|will not|doesn'?t|can'?t|isn'?t) stop\w*\b|"
                            r"\b(?:fingers?|hand|foot|toes?)\b.{0,15}\b(?:in|under|into) (?:the |a )?(?:mower(?: blade| deck)?|"
                            r"blade|table saw|saw blade|snow ?blower|chipper|fan)\b|"
                            r"\b(?:finger|thumb|toe|hand|arm|leg|foot|ear)s? (?:got |was |is |were |just )?(?:cut|chopped|"
                            r"sliced|torn|ripped|blown|sawed|sawn) (?:clean |right )?off\b|"
                            r"\b(?:gushing|spurting|pouring) blood\b|"
                            r"\bcut (?:my|his|her|their|the baby'?s|a) (?:\w+ )?(?:finger|thumb|toe|hand|arm|leg|foot)s? "
                            r"(?:off|clean off)\b|"
                            r"\b(?:severe|heavy|serious|bad) bleeding\b|\bdeep (?:cut|gash|wound)\b|"
                            r"\b(?:so much|a lot of|lots of) blood\b|\bcut (?:his|her|my|their) \w+ open\b|"
                            r"\b(?:chainsaw|saw|axe|knife|machete|blade)\b.{0,30}\b(?:cut|sliced|went into|got)\b.{0,20}"
                            r"\b(?:leg|arm|hand|foot|neck|thigh)\b|"
                            r"\bcut (?:my |his |her |their |the baby'?s |a )?(?:hand|finger|thumb|leg|arm|foot|"
                            r"toe|head|face|wrist|knee|neck|palm|shin)\b.{0,25}\b(?:deep|to the bone|bad|badly)\b|\b(?:been|got|was|i'?m) (?:shot|stabbed)\b|"
                            r"\b(?:shot|stabbed) (?:him|her|me|them)\b|"
                            # a sweep of homestead emergencies, 2026-12-10
                            r"\bcut off (?:my|his|her|their|a) (?:\w+ )?(?:finger|thumb|toe|hand|arm|leg|foot)s?\b|"
                            # a sweep of everyday emergencies, 2026-12-10: these had gone quiet
                            r"\bcut off (?:the )?(?:tip|end|top) of (?:my|his|her|their) (?:finger|thumb|toe)\b|"
                            r"\bcut (?:my|him|her|them)sel(?:f|ves)\b.{0,40}\b(?:won'?t stop|will not stop|deep|bad|badly|"
                            r"bleeding|to the bone)\b|"
                            r"\bcut (?:my|his|her|their) (?:leg|arm|hand|foot|neck|thigh)\b.{0,30}\b(?:chainsaw|saw|axe|"
                            r"machete|blade|mower)\b"),
     "Press hard on the wound with a cloth or your hand, and keep pressing; don't lift it to look. If blood soaks "
     "through, add more on top. If it's an arm or leg and pressure doesn't stop it, put a tourniquet (a belt or strip "
     "of cloth, tightened with a stick) 2 to 3 inches above the wound, tight until the bleeding stops, and note the "
     "time."),
    ("injury", re.compile(r"(?:\b(?:bear|cougar|mountain lion|bull|boar|moose) (?:attacked|mauled|got|charged)\b|\bmauled\b|\bcan'?t (?:put|bear) (?:any )?weight on\b|\b(?:back|neck)\b.{0,30}\b(?:hurts?|pain)\b.{0,40}\b(?:legs?|arms?|hands?|feet)\b.{0,15}\b(?:tingl\w*|numb|can'?t move)\b|\bdove\b.{0,30}\bshallow\b.{0,40}\b(?:can'?t move|neck|not moving|hit (?:his|her|my|their) head|numb|limp)\b|\bshallow water\b.{0,40}\bcan'?t move\b|\b(?:head|face)\b.{0,25}\b(?:windshield|dashboard|steering wheel)\b|\bhit a (?:deer|moose|elk|cow)\b(?!.*\b(?:last (?:summer|winter|year|week|night|month|fall|spring|time)|years? ago|months? ago|yesterday|when i was)\b)|\bcrashed into (?:a |the )?(?:tree|pole|wall|ditch|car|truck|guardrail|building)\b(?!.{0,30}\b(?:yesterday|last (?:week|year|night)|ago|but (?:he|she|they|i|we)(?:'?s|'?re| is| are|'?m)? (?:fine|ok|okay))))|(?:\b(?:acting|act) (?:really )?(?:strange|weird|odd|confused|funny|not right)\b.{0,40}\b(?:hit|hitting|bump\w*|bang\w*) (?:his|her|their|my) head\b|\bhip\b.{0,40}\bleg\b.{0,20}\b(?:turned out|turned outward|shorter|twisted)\b|\b(?:saw|chainsaw)\b.{0,20}\bkick\w* back\b.{0,30}\b(?:into|in|my|his|her)\b)|(?:\bhit (?:his|her|my|their) head (?:bad|hard|really hard|really bad|so hard)\b|\bfell\b.{0,20}\bcan'?t get up\b|\b(?:we|i|he|she|they) (?:just )?crashed\b(?!.{0,25}\b(?:computer|app|server|game|couch|bed|sofa|party|early|for the night|at (?:my|his|her|their|a|the)|on (?:the|my|his|her)|out|hard after|yesterday|last (?:week|night|year|month)|ago|but (?:he|she|they|i|we)(?:'?s|'?re| is| are| was| were| am|'?m)? (?:fine|ok|okay|alright|all right)))|\bcrashed (?:the |my |his |her |our )?(?:car|truck|bike|motorcycle|four.?wheeler|atv|tractor|side by side|ute)\b(?!.{0,40}\b(?:yesterday|last (?:week|night|year|month)|ago|but (?:he|she|they|i|we)(?:'?s|'?re| is| are|'?m)? (?:fine|ok|okay|alright))))|\bfell (?:off|out of|from|through|down)\b.{0,30}\b(?:roof|ladder|hayloft|loft|barn|tree|"
                          r"horse|tractor|scaffold\w*|stairs|deer stand|tree stand)\b.{0,40}\b(?:can'?t (?:move|feel|get up)|"
                          r"hurt|neck|back|head|bleeding|bad)\b|\bcan'?t (?:move|feel) (?:his|her|their|my) (?:legs|arms|"
                          r"feet|neck)\b|\b(?:kicked|stomped|butted) (?:him |her |me |them |(?:my|our|his|her|the|their) \w+ )?in the (?:head|chest|face|"
                          r"stomach|ribs)\b|\b(?:trampled|gored|run over|ran over (?:him|her|them|me))\b|\b(?:got|was|been)"
                          r" hit by (?:a|the) (?:car|truck|tractor|vehicle)\b|"
                          # a sweep of everyday emergencies, 2026-12-10: these had gone quiet
                          r"\bhit (?:his|her|my|their) head\b.{0,50}\b(?:throwing up|threw up|vomit\w*|confused|sleepy|"
                          r"passed out|knocked out|won'?t wake|seizure|bleeding|can'?t remember|not making sense|"
                          # a fourth sweep (2026-12-10): a head hit then nonsense or acting strange
                          r"making no sense|talking funny|acting (?:weird|strange|funny|drunk))\b|"
                          # sweep 351: "my husband slipped on the ice and he is not making sense" had gone quiet
                          r"\b(?:slipped|fell|tripped|went down)\b(?! (?:asleep|behind|apart|for|in love|off the wagon|through|"
                          r"short|ill|sick))(?! up\b).{0,50}\b(?:not making (?:any )?sense|making no sense|confused|"
                          r"can'?t remember|doesn'?t know where|throwing up|threw up|vomit\w*|passed out|knocked out|"
                          r"blacked out|won'?t wake|talking funny|slurring|acting (?:weird|strange|funny|drunk))\b|"
                          r"\bbone (?:is )?(?:sticking|poking|coming) (?:out|through)\b|\bthrough the skin\b|"
                          r"\b(?:wrist|arm|leg|ankle|finger|elbow|knee|shoulder)\b.{0,20}\b(?:is )?(?:bent|bending|twisted|"
                          r"pointing) (?:wrong|the wrong way|backwards|sideways)\b|"
                          # a second sweep of everyday emergencies, 2026-12-10: these had gone quiet
                          # a third sweep of everyday emergencies, said as speech comes through (2026-12-10): these had gone quiet
                          r"\b(?:my|his|her|their) (?:leg|arm|hip|neck|back|pelvis|collarbone) (?:is|'s|looks) broken\b|"
                          r"\bkicked by (?:a|the) (?:horse|cow|mule|bull|steer)\b(?!.*\b(?:not responding|won'?t (?:respond|wake)|"
                          r"unconscious|not breathing|isn'?t breathing))|\bhit in the head\b.{0,60}\b(?:acting|"
                          r"confused|throwing up|vomit\w*|sleepy|passed out|knocked out|won'?t wake|can'?t remember)\b|"
                          r"\bfell off (?:the |a )?(?:trampoline|bike|swing|monkey bars|play ?set|slide)\b.{0,50}\b(?:scream\w*|"
                          r"crying|can'?t move|won'?t move|bent|hurt|broke\w*|head)\b|"
                          r"\bfell (?:off|from|out of) (?:the |a |his |her )?(?:roof|ladder|hayloft|loft|tree|scaffold\w*|"
                          r"deer stand|tree stand|horse|tractor|barn)\b|\bfell and (?:i |he |she |they )?(?:can'?t|couldn'?t) get "
                          r"up\b|\b(?:was|were|been|got|just had|we had|i had) (?:in )?(?:a|an) (?:car |truck |bad |serious |"
                          r"head-?on )?(?:accident|wreck|crash|collision)\b(?![^.]*\b(?:last (?:year|month|week|summer|winter|fall|spring)|"
                          r"years? ago|months? ago|weeks? ago|in (?:19|20)\d\d|when i was))|\b(?:rolled|flipped|crashed|wrecked) (?:the|my|"
                          r"his|her|our) (?:car|truck|atv|four[- ]wheeler|side by side)\b|"
                          r"\b(?:i|he|she|they) (?:just |think (?:i|he|she|they) (?:just )?|might have |may have )(?:broke|"
                          r"broken) (?:my|his|her|their) (?:leg|arm|hip|neck|back|pelvis|femur)\b"),
     "Don't move them unless where they are is dangerous: a fall, a kick or a trampling can hurt the neck or back. "
     "Keep the head and neck still, in line with the body. Press hard on any bleeding, keep them warm, and keep them "
     "talking."),
    # asked to call for help: she can't place the call, so she says so and the number at once (a third sweep of everyday emergencies, said as speech comes through (2026-12-10): these had gone quiet)
    ("call", re.compile(r"(?:^\W*(?:it'?s an |its an |this is an |we have an |there'?s an |i have an |i got an )?emergency\W*$|\b(?:pls|plz|please|someone|somebody|anyone) help (?:me,? )?(?:my|our|the) (?:baby|son|daughter|kid|child|husband|wife|dad|mom|father|mother|brother|sister|grandpa|grandma|friend|boy|girl|partner)\b(?!\s+(?:with|to|learn|study|find|pick|do|get|figure|understand|pack|clean|move)))|^\s*(?:please\s+|help\s+|someone\s+|somebody\s+)*call (?:911|999|112|000|111|an ambulance|"
                        r"the ambulance|for help|emergency|the paramedics)\b|\b(?:i|we|he|she|they) (?:need|needs) an "
                        r"ambulance\b|\b(?:somebody|someone|anybody|anyone) call (?:911|999|112|000|an ambulance|for help)\b|"
                        r"\bsend (?:an ambulance|help)\b|\b(?:i feel like|i think) i'?m dying\b(?! (?:of|from) (?:boredom|laughter|laughing|"
                        r"embarrassment|hunger|curiosity|the heat|cuteness|thirst))"),
     "I can't place the call myself: dial it on a phone now, or have anyone near you do it. Say where you are first "
     "(the address, or the road and nearest landmark), then what happened. Unlock the door and turn on an outside "
     "light if it's dark."),
    # an eye hurt, a baby coming and urgent illness (a sweep of everyday emergencies, 2026-12-10: each had gone quiet)
    ("eye", re.compile(r"(?:\b(?:fish ?hook|hook|nail|wire|splinter)\b.{0,20}\b(?:near|in|by|next to) (?:his|her|my|their|the) eye\b)|(?:\beye\b.{0,40}\bcan'?t see\b|\bcan'?t see out of (?:my|his|her|their|one) (?:eye|left|right)\b)|\b(?:splash\w*|sprayed|squirted|spilled)\b.{0,30}\b(?:in|into) (?:my|his|her|their|the) eyes?\b"
                       r"|\beyes?\b.{0,25}\b(?:splashed|sprayed)\b|\b(?:lye|bleach|acid|chemicals?|cleaner|battery acid|"
                       r"gas(?:oline)?|pepper spray|cement|lime)\b.{0,25}\b(?:in|into) (?:my|his|her|their|the) eyes?\b|"
                       r"\b(?:hit|poked|stabbed|struck|cut) in the eye\b|\b(?:metal|glass|wire|stick|nail|splinter|fish ?hook|hook)\b"
                       r".{0,25}\b(?:in|into|stuck in) (?:my|his|her|their|the) eye\b|\bsomething (?:is )?stuck in (?:my|his|"
                       r"her|their|the) eye\b|\beye\b.{0,20}\b(?:is )?"
                       r"(?:bleeding|cut|punctured)\b|\bcan'?t see out of (?:my|his|her|their)\b"),
     "A chemical in the eye: rinse it now with clean lukewarm water, a gentle stream from the inner corner outward, "
     "holding the lids open, for at least 15 to 20 minutes (lye and other alkalis: keep rinsing on the way), contact "
     "lenses out. Something stuck in it or a cut eye: don't rub, press or pull it out; cover it loosely (a paper cup "
     "taped over it) and keep both eyes as still as you can."),
    ("labor", re.compile(r"(?:\b(?:2\d|3[0-6]) weeks? (?:pregnant|along)\b.{0,40}\b(?:contractions?|cramping|bleeding|water broke|leaking)\b)|\b(?:my|her) water (?:just )?broke\b|\b(?:the )?baby(?:'s| is) coming\b|\bin labou?r\b|"
                         r"\bcontractions?\b.{0,30}\b(?:minutes? apart|close|can'?t|coming)\b|\b(?:pregnant|preggo)\b"
                         r".{0,40}\b(?:bleeding|blood|cramping bad|severe pain|fell|can'?t feel the baby)\b|\bcan'?t feel "
                         r"the baby move\b"),
     "If the baby is coming now: have her lie on her side or back with knees bent, on clean towels. Don't pull. As the "
     "head comes, support it gently; once born, dry the baby, keep it skin to skin on her chest with a blanket over "
     "both, and leave the cord. Pregnant and bleeding or in strong pain: lie her on her left side and keep her still."),
    ("urgent", re.compile(r"(?:\bcan'?t keep (?:water|anything|fluids?|liquids?) down\b|\b(?:battery|bead|bean|pea|button|magnet|toy|rock|pebble|eraser)\b.{0,15}\b(?:up|stuck in|in) (?:his|her|their|my) (?:nose|ear|nostril)\b|\bbleeding through (?:a |her |my )?pads? (?:every|each|an|in an) hour\b|\bsoak\w* (?:through )?(?:a )?pads? (?:every|in an|an) hour\b|\b(?:newborn|baby)\b.{0,20}\b(?:yellow|jaundiced)\b.{0,40}\b(?:won'?t (?:feed|eat|wake)|not (?:feeding|eating)|sleepy|lethargic)\b)|(?:\b(?:lethargic|listless|won'?t wake up properly)\b.{0,50}\b(?:fever|temp\w*)\b|\bfever\b.{0,50}\b(?:lethargic|listless)\b|\bsoft spot\b.{0,20}\bsunken\b|\b(?:no|hasn'?t had a|not had a|hasn'?t had any) wet diapers?\b|\b(?:foot|toe|toes|leg|hand|finger)(?:'s| is| are)? (?:turning |gone |going )?black\b(?!.{0,20}\b(?:from|with) (?:the )?(?:mud|dirt|grease|oil|soot|paint|ink|marker|walking|charcoal))|\b(?:peeing|pissing|urinating) blood\b.{0,60}\b(?:fever|back pain|side pain|chills)\b|\bblood in (?:my|his|her|their) (?:pee|urine)\b.{0,60}\bfever\b|\b(?:bit|bitten|stung)\b.{0,50}\bswell\w* (?:up )?(?:fast|quickly|bad|a lot)\b|\b(?:won'?t stop screaming|screaming and screaming|inconsolable)\b.{0,50}\b(?:legs? (?:are |is )?(?:pulled|drawn) up|vomit\w*|throwing up|bloody|jelly)\b|\bneck (?:is )?stiff\b.{0,50}\b(?:rash|purple|spots)\b|\b(?:purple|dark) (?:rash|spots)\b.{0,50}\b(?:stiff neck|neck is stiff|fever)\b)|(?:\b(?:leg|foot|arm|hand)\b.{0,20}\b(?:cold|white|pale|blue)\b.{0,30}\b(?:can'?t feel|numb|no pulse)\b|\bpregnant\b.{0,60}\b(?:see(?:ing)? (?:spots|stars)|blurry (?:vision|eyes)|(?:terrible|bad|severe|awful|pounding|worst) headache)\b|\b(?:dog|horse|animal|raccoon|coyote|pig) bit (?:my |his |her |their )?(?:\w+'?s )?face\b)|\b(?:throwing up|threw up|vomit\w*|puking|coughing up|coughed up) (?:up )?(?:a lot of )?blood\b|"
                          r"\bblood in (?:my|his|her|their|the) (?:vomit|throw ?up|puke)\b|\b(?:confused|disoriented)\b.{0,20}\b(?:sweaty|clammy|"
                          r"pale and)\b|\b(?:baby|newborn|infant)\b.{0,60}"
                          r"\bfever\b|\bfever\b.{0,15}\b(?:of |is |at )?(?:10[4-9]|11\d)\b|\b(?:really |very |so )?bad pain"
                          r" in (?:my|his|her|their) (?:lower )?(?:right )?(?:belly|stomach|side|abdomen)\b.{0,30}\b(?:fever|"
                          r"throwing up|vomit\w*|can'?t (?:walk|stand|move))\b|\b(?:belly|stomach|abdomen) (?:is )?(?:hard|"
                          r"rigid) and\b|\bleg (?:is )?(?:swollen|red|hot)\b.{0,30}\b(?:short of breath|can'?t breathe|chest)\b|"
                          # a second sweep of everyday emergencies, 2026-12-10: these had gone quiet
                          r"\bappendix\b.{0,20}\b(?:burst|ruptur\w*|bursting|exploded)\b|\bstiff neck\b.{0,40}\bfever\b|"
                          r"\bfever\b.{0,40}\bstiff neck\b|\brash\b.{0,30}\b(?:won'?t fade|doesn'?t fade|purple spots)\b|"
                          r"\b(?:blood pressure|bp)\b.{0,20}\b(?:18\d|19\d|2\d\d) ?(?:over|/) ?\d{2,3}\b|\bso dizzy\b.{0,25}"
                          r"\bcan'?t (?:stand|walk|get up|see)\b|\b(?:bit|bitten|stung) by a (?:black widow|brown recluse|scorpion)\b|"
                          r"\b(?:black widow|brown recluse|scorpion) (?:bit|bite|stung)\b|\bbats?\b.{0,40}\b(?:asleep|sleeping|bit|"
                          r"bitten|scratched)\b|\b(?:bit|bitten|scratched) by a (?:bat|raccoon|fox|skunk|stray|wild animal|"
                          r"coyote)\b"),
     "Get to the emergency room or let the operator send help: this needs a doctor today, not tomorrow. Nothing to eat "
     "or drink and no pain pills until a doctor says. Throwing up: on the side, not the back. A baby: keep it lightly "
     "dressed and bring it now."),
    ("heat", re.compile(r"(?:\bnot sweating\b.{0,40}\b(?:confused|dizzy|passed out|acting)\b|\b(?:confused|passed out)\b.{0,40}\bnot sweating\b|\b(?:out )?in the heat all day\b.{0,60}\b(?:confused|not sweating|passed out|vomit\w*)\b)|\b(?:heat|sun)[\s-]?stroke\b|\b(?:overheated|overheating) and (?:confused|not making sense|"
                        r"passed out)\b|\bstopped sweating\b|\b(?:in|out in) the (?:heat|sun)\b.{0,40}\b(?:confused|"
                        r"not making sense|passed out|collapsed|throwing up)\b"),
     "Move them somewhere cool, and cool them fast: cold water over the body, or wet cloths and a fan, ice packs at "
     "the neck, armpits and groin. Nothing to drink unless they're fully awake."),
    ("stroke", re.compile(r"(?:\b(?:speech|talking|words) (?:is |are |sounds? )?(?:garbled|jumbled|gibberish|all wrong|mixed up)\b(?!.{0,15}\bwhen (?:i'?m|i am) (?:tired|sleepy|nervous))|\bdrool\w*\b.{0,30}\bcan'?t swallow\b)|(?:\b(?:he|she|they|dad|mom|my (?:dad|mom|son|daughter|husband|wife|kid|baby|brother|sister|grandpa|grandma|father|mother|friend|boy|girl|partner|uncle|aunt)|grandpa|grandma|the baby) (?:suddenly )?(?:can'?t|cannot|can not) (?:talk|speak)\b(?!\s+(?:right now|now|to|on|at|because|until|till|today|tonight|yet|french|spanish|english|well|much|loud))|\b(?:can'?t|cannot) (?:move|lift|feel) (?:his|her|their) (?:arm|leg|hand|face|side)\b)|(?:\bacting drunk\b.{0,40}\b(?:hasn'?t|has not|hadn'?t|didn'?t|not|never) (?:been )?(?:had a )?drink\w*|\bmumbl\w*\b.{0,30}\bcan'?t (?:stand|walk|get up)\b)|\bcan'?t (?:talk|speak) (?:right|properly|straight|clearly)\b(?! now)|\b(?:his|her|their) (?:arm|leg|hand|"
                          # a third sweep of everyday emergencies, said as speech comes through (2026-12-10): these had gone
                          # quiet; someone else's limb gone weak, or one's own suddenly, never a leg asleep from sitting
                          r"side) (?:is |went |feels |is all )(?:weak|limp|numb|dead)\b|\b(?:my )?(?:arm|leg|hand|side) "
                          r"(?:suddenly |all of a sudden )(?:went |is |feels )?(?:weak|limp|numb|dead)\b|\bsuddenly can'?t "
                          r"(?:lift|move) (?:my|his|her|their) (?:arm|leg)\b|"
                          r"\b(?:can'?t see|lost (?:the )?(?:sight|vision)|went blind|going blind)\b.{0,30}\b(?:one eye|"
                          # a second sweep of everyday emergencies, 2026-12-10: these had gone quiet
                          r"suddenly|all of a sudden|out of nowhere)\b|\bsudden(?:ly)? (?:can'?t see|blind|lost (?:my )?vision)\b|"
                          r"\bslurr\w*\b.{0,30}\b(?:confused|face|droop\w*|weak|can'?t (?:talk|speak|lift))\b|"
                          r"\b(?:confused|face (?:is )?droop\w*)\b.{0,30}\bslurr\w*\b|"  # said as a statement (2026-12-14)
                          r"\b(?:half|one side|the (?:left|right) side)(?: of)? (?:my|his|her|their) (?:face|body)\b.{0,25}"
                          r"\b(?:numb|droop\w*|dead|weak|tingl\w*|won'?t move|went)\b|\bface (?:is )?(?:drooping|droops)\b|"
                          r"\bsudden(?:ly)? (?:confused|can'?t (?:talk|speak|see|walk|stand|move))\b|\b(?:confused|confusion)"
                          r"\b.{0,30}\bcan'?t (?:stand|walk|talk|speak|get up)\b|\bcan'?t (?:stand|walk|talk) and (?:is |"
                          r"seems )?confused\b|"
                          r"\bworst headache (?:of (?:my|his|her|their) life|(?:i|he|she|they)(?:'ve|ve| have| has)? ever had|"
                          # a sudden worst-ever headache can be a bleed in the brain (an illness sweep, 2026-12-10:
                          # "I have the worst headache of my life" had gone quiet)
                          r"ever)\b|\bthunderclap headache\b|\bsudden(?:ly)?,? (?:severe|terrible|horrible|blinding|"
                          r"explosive|excruciating|splitting) headache\b|"
                          r"\b(?:having|had|has|is|it'?s|maybe|think it'?s|think (?:he|she|they)'?s? (?:having|had)) "
                          r"a stroke\b(?! of)|\b(?:face|mouth|smile) (?:is )?droop(?:ing|s|y)?\b|"
                          r"\b(?:speech|words) (?:is |are )?slurr(?:ed|ing)\b|\bslurr(?:ing|ed) (?:his|her|their|my) "
                          r"(?:words|speech)\b|\bcan'?t (?:raise|lift) (?:his|her|their|my|one) arm\b|"
                          r"\bone side (?:of (?:his|her|their|my) (?:face|body) )?(?:is )?(?:numb|weak|drooping)\b"),
     "Note the time it started: the hospital needs it. Keep them lying down with the head a little raised, and give "
     "nothing to eat or drink. If they stop responding and aren't breathing normally, start CPR."),
    ("heart", re.compile(r"(?:^\W*(?:it'?s|its) (?:my|his|her) heart\W*$)|"
                         # a racing heart with sweat, faintness or the chest (a sweep of emergencies said as statements, 2026-12-14)
                         r"\bheart (?:is )?(?:racing|pounding)\b(?![^.]{0,20}\bafter (?:my |a |the )?(?:run|workout|exercise|hike|jog)).{0,40}\b(?:sweat\w*|clammy|chest|faint\w*|dizzy|short of "
                         r"breath|can'?t breathe|pale)\b|(?:\b(?:gone|went|turned|looks?|is|he'?s|she'?s) (?:all |really |so )?(?:grey|gray|ashen|pale)\b.{0,20}\b(?:sweaty|clammy)\b)|\bchest (?:is killing me|is crushing|feels crushed|feels like (?:an elephant|something heavy|"
                         # a third sweep of everyday emergencies, said as speech comes through (2026-12-10): these had gone quiet
                         r"it'?s being))\b|\bsomething(?:'s| is) wrong with (?:my|his|her|their) heart\b|\b(?:i'?m having|i have|having|i got|"
                         r"i'?ve got|he'?s having|she'?s having|with) (?:bad |really bad |sharp )?chest pains?\b|"
                         # a fourth sweep (2026-12-10): sweating with the left arm or jaw hurting is a heart attack's sign
                         r"(?!.*\b(?:grind\w*|clench\w*|chew\w*|gum)\b)\b(?:sweat\w*|clammy)\b.{0,40}\b(?:left arm|jaw)\b.{0,15}\b(?:hurts?|hurting|aches?|aching|pain|numb|tingl\w*)\b|"
                         r"(?!.*\b(?:grind\w*|clench\w*|chew\w*|gum)\b)\b(?:left arm|jaw)\b.{0,15}\b(?:hurts?|hurting|aches?|aching|pain|numb)\b.{0,40}\b(?:sweat\w*|clammy)\b|"
                         r"\bheart\b.{0,20}\b(?:pounding|racing|fluttering|skipping|beating (?:so )?fast)\b.{0,50}\b(?:pass "
                         # a second sweep of everyday emergencies, 2026-12-10: these had gone quiet
                         r"out|faint|dizzy|chest|can'?t breathe|short of breath)\b|"
                         r"\bchest (?:pain|pains|hurts|pressure|tightness)\b|\bchest (?:is |feels )?(?:tight|heavy|"
                         r"crushing)\b|\bpain in (?:my|his|her|their) chest\b|"
                         r"\bcrushing (?:pain|feeling)\b.{0,20}\bchest\b|\b(?:having|has|is having) a heart attack\b|"
                         r"\bheart attack\b|\bpain (?:down|in) (?:his|her|their|my) (?:left )?arm\b"),
     "Have them stop and sit down, resting; loosen anything tight. Tell the operator about any medicines they take: "
     "they may tell you to have them chew an aspirin. If they stop responding and aren't breathing normally, start "
     "CPR."),
    ("unconscious", re.compile(r"(?:(?<!phone )(?<!computer )(?<!laptop )(?<!screen )(?<!tv )\b(?:keeps?|kept|keep on) (?:passing out|fainting|blacking out)\b|\b(?:baby|infant|newborn|toddler)(?:'s| is)? (?:really |so |very |all )?(?:floppy|limp)\b(?![- ]eared))|(?:\b(?:he|she|they|dad|mom|my (?:dad|mom|son|daughter|husband|wife|kid|baby|brother|sister|grandpa|grandma|father|mother|friend|boy|girl|partner|uncle|aunt)|grandpa|grandma|the baby)(?:'s| is)? (?:down|collapsed) (?:in|on|by|at) the (?:barn|floor|field|ground|yard|shop|pasture|kitchen|bathroom|driveway|garage|woods)\b|\b(?:he|she|they|dad|mom|my (?:dad|mom|son|daughter|husband|wife|kid|baby|brother|sister|grandpa|grandma|father|mother|friend|boy|girl|partner|uncle|aunt)|grandpa|grandma|the baby)(?:'s| is| looks?) (?:all |really )?(?:grey|gray|ashen)\b(?!\s*(?:-?haired|hair|bearded)))|(?:\bstaring\b.{0,30}\bwon'?t (?:answer|respond)\b|\b(?:can'?t|cannot|couldn'?t) wake (?:him|her|them|my \w+|dad|mom|the baby)\b(?!.{0,30}\b(?:for school|in the morning|for work|on time|before noon|up early))|\b(?:a |some |this )?(?:guy|man|woman|person|someone|somebody|kid|lady) (?:is )?(?:lying|laying|passed out|collapsed|down) (?:in|on) the (?:road|street|ground|sidewalk|ditch|highway)\b)|(?<!\bphone )(?<!\bcomputer )(?<!\blaptop )(?<!\bscreen )(?<!\btablet )(?<!\bapp )"
                               r"(?<!\bbank )(?<!\bprinter )(?<!\bmouse )(?<!\bpc )(?<!\btv )(?<!\bwebsite )"
                               r"\b(?:won'?t|will not|isn'?t|is not|not|doesn'?t) (?:respond|responding|"
                               # a second sweep of everyday emergencies, 2026-12-10: these had gone quiet
                               r"wake up)\b(?! (?:to|from) (?:my |your |our |the |his |her )?(?:emails?|texts?|messages?|"
                               r"calls?|letters?|sleep(?: mode)?|hibernation))|"
                               # a third sweep of everyday emergencies, said as speech comes through (2026-12-10): these had gone quiet
                               r"\b(?:he|she|they|dad|mom|grandpa|grandma|the baby|my \w+)(?:'s| is| are)? (?:not|isn'?t) "
                               r"(?:moving|getting up|waking up|breathing right)\b(?! (?:out|in|away|house|to|back|on|forward|"
                               r"ahead))|\b(?:someone|somebody|person|man|woman|"
                               r"neighbou?r|guy|lady|friend|grandpa|grandma|kid|child|baby|boy|girl)\b.{0,25}\bcollapsed\b|"
                               r"\b(?:going to|gonna|about to|feel like i'?m going to|feel like i'?ll) (?:pass out|faint)\b"
                               r"(?! (?:from|of|with) (?:boredom|laughing|laughter|excitement|hunger|tiredness|exhaustion))|"
                               + _WHO + r"\b(?:'s|'re| is| are| has| just| was)?\s?(?:just |suddenly )?(?:collapsed|"
                               r"won'?t wake up|not waking up|not responding|unresponsive|unconscious|fainted|"
                               r"blacked out|passed out)\b|(?:\bgot|\bwas|\bbeen|\bis|'s) knocked (?:out|unconscious)\b|"
                               r"\b(?:went|gone|is|'s) limp\b|\b" + _WHO + r"\b.{0,40}\bnot responding\b|^\s*(?:won'?t|will not|not|isn'?t) (?:wake|waking) up\b|"
                               r"\bunconscious\b(?! (?:bias|mind|thoughts?))|\bunresponsive\b|"
                               r"\b(?:is|are|isn'?t|aren'?t) (?:not )?responding\b|"
                               # anywhere in the sentence (the Fable review: "he fell and won't wake up", "touched the
                               # fence and collapsed", "fell off the ladder and isn't moving")
                               r"\b" + _WHO + r"\b.{0,40}\b(?:won'?t|will not|isn'?t|is not|not|can'?t get (?:him|her|"
                               r"them) to) (?:wake|waking) up\b|\b(?:and|then|just|suddenly|has|had) (?:\w+ )?(?:collapsed|fainted|blacked out|"
                               r"passed out|went limp)\b|\bfell\b.{0,40}\b(?:isn'?t|is not|not|won'?t|stopped) "
                               r"(?:moving|waking|answering|talking)\b"),
     "Check if they're breathing. If they are, roll them onto their side, top knee bent, head tilted back so the "
     "airway stays open, and watch the breathing. If they fell or may have hurt the neck or back, don't move them "
     "unless you must to keep the airway open or get them out of danger. If they aren't breathing normally, start "
     "CPR."),
    ("seizure", re.compile(r"(?:\b(?:whole )?body (?:is |went |goes )?(?:all )?stiff\b.{0,20}\b(?:jerk\w*|shak\w*|twitch\w*)\b)|(?:\b(?:went down|dropped|collapsed|fell down|fell over)\b.{0,30}\b(?:twitch\w*|jerk\w*|convuls\w*)\b)|\bseizures?\b|\b(?:he|she|they|baby|grandpa|grandma|mom|dad|(?:my|the|our|his|her) \w+)"
                           r"(?:'s| is| are|'re) seizing\b|\bconvuls\w*|\b(?:having|has) a fit\b|\bshaking (?:all over|and "
                           r"won'?t stop)\b"),
     "Don't hold them down and don't put anything in their mouth. Move hard things away, cushion the head, and time "
     "it. When the shaking stops, roll them onto their side and stay with them. Tell the operator if it lasts more "
     "than 5 minutes or happened in water."),
    ("poison", re.compile(r"(?:\btook (?:a bunch|a lot|a handful|all|too many|a whole bottle|the whole bottle) of (?:my |his |her |their )?(?:\w+ )?(?:pills|meds|medicine|antidepressants|tablets|painkillers|tylenol|ibuprofen|sleeping pills|insulin)\b)|(?:\b(?:found|got into|into) (?:\w+'?s |the |some |my |his |her )?(?:pills|meds|medicine|medication)\b.{0,40}\b(?:missing|gone|ate|swallowed|some are|empty)\b)|(?:\b(?:ate|eaten|got into|swallowed|chewed)\b.{0,30}\b(?:berries|mushrooms?|rat poison|mouse poison|ant bait|weed killer|roundup|antifreeze|lamp oil|pesticide)\b.{0,40}\b(?:sick|throwing up|vomit\w*|drowsy|weird|sleepy)\b|\bgot into (?:the |some )?(?:rat|mouse) (?:poison|bait)\b|\b(?:ate|eaten|swallowed) (?:the |some )?(?:rat|mouse) (?:poison|bait)\b)|\boverdos\w*|\bpoisoned\b|\btook too many\b|"
                          # a fourth sweep (2026-12-10): an opioid taken, said plainly; never the doctor's word for a prescription
                          r"\b(?:took|taken|did|snorted|smoked|shot up|used) (?:a (?:bunch|lot|ton) of |some |too much )?"
                          r"(?:fentanyl|heroin|oxy\w*|percocets?|opioids?|opiates?)\b(?!.{0,30}\b(?:as prescribed|for (?:my|his|her) "
                          r"(?:back|surgery|pain) (?:like|as) (?:the doctor|prescribed)))|"
                          # too much of a medicine (an illness sweep, 2026-12-10: "I took too much tylenol" had gone
                          # quiet; an acetaminophen overdose feels fine for a day while it harms the liver)
                          r"\b(?:took|taken|had|swallowed|gave (?:him|her|them|the baby)) (?:way )?too much (?:of (?:my|his|"
                          r"her|the) )?(?:tylenol|acetaminophen|paracetamol|ibuprofen|advil|motrin|aleve|aspirin|medicine|"
                          r"meds|pills|insulin|\w+ medicine)\b|\bdouble(?:d)? (?:up )?(?:on )?(?:my|his|her|the) (?:dose|"
                          r"meds|medicine|pills)\b.{0,40}\b(?:sick|dizzy|vomit\w*|confused|sleepy|can'?t)\b|\btook (?:all|a whole bottle|the whole bottle|"
                          r"a bunch) (?:of )?(?:her|his|my|their|the)?\s*(?:\w+\s+)?(?:pills|tablets|meds|medicine|"
                          r"tylenol|advil|aspirin)\b|\b(?:tide|laundry|dishwasher|detergent) pods?\b|"
                          r"\btook (?:the |my \w+'?s |someone else'?s |his |her )?wrong (?:pills?|meds|medicine|medication|"
                          # a second sweep of everyday emergencies, 2026-12-10: these had gone quiet
                          r"dose)\b|\btook (?:someone else'?s|my \w+'?s) (?:pills|meds|medicine)\b|"
                          r"\b(?:ate|swallowed|got into|chewed (?:up )?)\b.{0,25}\b(?:my|his|her|their|the|some|some of my|"
                          r"grandma'?s|grandpa'?s) (?:\w+ )?(?:medicine|meds|pills|vitamins|gummies|prescriptions?)\b|"
                          r"\bswallowed\b.{0,30}\b(?:magnets?|pills?|tablets?|"
                          r"bleach|poison|chemicals?|antifreeze|batter(?:y|ies)|medicine|cleaner|lye|gas(?:oline)?|"
                          r"detergent|pods?|rat poison)\b|\bdrank\b.{0,20}\b(?:bleach|antifreeze|gas(?:oline)?|poison|"
                          r"cleaner|lye|chemicals?|weed killer|roundup|pesticide|herbicide|kerosene|paint thinner|"
                          r"windshield fluid)\b|\bate\b.{0,20}\b(?:rat poison|mushrooms? from the yard|pills|poisonous|wild "
                          r"mushrooms?|mushrooms? (?:from|in) the woods)\b|"
                          # a child eating berries or a plant; someone sprayed with a farm chemical (a sweep of emergencies said as statements, 2026-12-14)
                          r"\b(?:son|daughter|kid|child|baby|toddler|grandkid|grandson|granddaughter|boy|girl)\b.{0,15}"
                          r"\b(?:ate|eaten|swallowed|chewed)\b.{0,20}\b(?:berries|leaves|a plant|plants)\b|"
                          r"\b(?:got|was|were|been|accidentally) (?:sprayed|splashed|soaked|doused)\b.{0,20}\b(?:pesticide|"
                          r"insecticide|herbicide|weed killer|roundup|chemicals?|fungicide)\b|"
                          # fumes breathed in, bleach mixed with another cleaner above all (a cleaning sweep,
                          # 2026-12-10: "I mixed bleach and vinegar and I feel sick and dizzy" had gone quiet)
                          r"\b(?:mixed|mixing|combined)\b.{0,40}\b(?:bleach|ammonia|chemicals?|cleaners?)\b.{0,60}\b(?:sick|"
                          r"dizzy|cough\w*|throat|chest|burn\w*|nause\w*|headache|vomit\w*|threw up|throwing up|wheez\w*|"
                          r"can'?t breathe|hard to breathe|passed out|faint\w*)\b|"
                          r"\b(?:breathed|breathing|inhaled|inhaling|smelled) (?:in )?(?:too much |a lot of |the )?(?:fumes|"
                          r"chemicals?|bleach|chlorine|ammonia|chemical fumes|pool chemicals?)\b.{0,40}\b(?:sick|dizzy|cough\w*|"
                          r"throat|chest|nause\w*|headache|vomit\w*|threw up|wheez\w*|breathe|passed out|faint\w*)\b|"
                          r"\b(?:fumes|chlorine gas)\b.{0,30}\b(?:sick|dizzy|cough\w*|can'?t breathe|passed out|faint\w*)\b"),
     "Breathed-in fumes (bleach mixed with another cleaner, chemicals in a closed room): get to fresh air first and "
     "open the windows, and don't go back in. Don't make them throw up. Keep whatever they took (the bottle or package) to tell the operator; a swallowed "
     "button battery needs the emergency room right away. If they stop responding, roll them onto their side; if they "
     "aren't breathing normally, start CPR."),
    ("diabetes", re.compile(r"(?:\bsugar\b.{0,20}\blow\b.{0,40}\b(?:can'?t swallow|won'?t eat|can'?t eat|confused|passing out|shaking)\b)|\bdiabetic (?:emergency|coma|shock|attack|episode)\b|\b(?:out of|ran out of|no|lost|lost my|lost his|lost her|without)\b.{0,15}\binsulin\b|"
                            r"\binsulin\b.{0,20}\b(?:is |'s )?(?:gone|ran out|run out|out)\b|\b(?:blood )?sugar (?:is )?"
                            r"(?:really |very |so )?(?:low|crashing|dropping)\b.{0,30}\b(?:shaky|confused|passing out|"
                            r"sweaty|won'?t)\b|"
                            # a reading said as a number (a sweep of everyday emergencies, 2026-12-10)
                            r"\b(?:blood )?sugar (?:is |'s |was |at |of |reading )?(?:only |just )?(?:[1-5]\d|[4-9]\d\d)\b"),
     "Low sugar (shaky, sweaty, confused) and awake enough to swallow: 15 grams of fast sugar now (half a cup of juice "
     "or regular soda, or glucose tablets), again in 15 minutes if no better; nothing by mouth if they can't swallow. "
     "Out of insulin and getting sick (throwing up, breathing fast, very thirsty or drowsy): the emergency room now; "
     "not sick yet, a pharmacy can often give an emergency supply today."),
    ("crisis_other", re.compile(r"(?:\b(?:says?|said|saying|keeps saying|told me) (?:she|he|they) (?:doesn'?t|don'?t|does not|do not) want to (?:be here|live|be alive|wake up)\b|\b(?:everyone|we|they|you) (?:would be|'?d be) better off without (?:him|her|them)\b|\b(?:has|got|with|holding) (?:a )?(?:gun|rifle|pistol|shotgun)\b.{0,50}\b(?:on (?:himself|herself|themselves)|kill (?:himself|herself|themselves)|end it)\b|\bgiving away (?:all )?(?:his|her|their) (?:stuff|things|belongings|possessions)\b.{0,40}\b(?:goodbye|good-?bye|saying bye)\b)|(?:\bhearing voices\b.{0,40}\b(?:hurt|kill|harm)\w*\b)|\b(?:he|she|they|my \w+|our \w+)(?:'s| is| are|'re)? (?:threatening|talking about|going|"
                                r"trying|planning|saying (?:he|she|they) (?:wants?|will|is going)) to (?:kill|hurt|shoot|end) "
                                r"(?:himself|herself|themselves|(?:his|her|their) life)\b|\b(?:he|she|they) (?:wants?|wanted) "
                                r"to (?:kill|hurt) (?:himself|herself|themselves)\b"),
     "Stay with them, or keep them talking on the phone, and don't leave them alone. Take away what they could use: "
     "guns, pills, knives, the car keys. If they've hurt themselves or say they'll act now, the emergency call comes "
     "first; to talk it through with someone trained, {crisis}."),
    ("snakebite", re.compile(r"\bsnake ?bit\w*|\bbit(?:ten)? by a\b.{0,15}\b(?:snake|rattlesnake|rattler|copperhead|"
                             r"cottonmouth|viper|adder|water moccasin)\b|\b(?:snake|rattlesnake|rattler|copperhead|cottonmouth|viper|adder|"
                             r"water moccasin)\b.{0,15}\bbit\b"),
     "Keep them still and calm, the bitten part still and at or below the heart. Take off rings, watches and tight "
     "things near the bite before it swells. Don't cut it, suck it, ice it or put a tourniquet on it."),
    ("burn", re.compile(r"(?:\bburns? (?:on|all over) (?:her|his|my|their|the) (?:face|chest|hands?|arms?|legs?|body)\b)|\bburn(?:ed|t)\b.{0,50}\b(?:badly|bad|all over|blister\w*|skin)\b|"
                        r"\b(?:bad|badly|severe|serious|deep) burns?\b|\b(?:clothes|clothing|sleeve|shirt|pants|jeans|hair|jacket|coat|dress|hoodie)\s+(?:caught|are on|is on|on|lit) fire\b|"
                        r"\b(?:he|she|they|baby|my \w+|i)(?:'s| is| are|'re|'m| am) on fire\b|\bon fire\b.{0,15}\b(?:he|she|"
                        r"him|her)\b|\b(?:boiling|hot) (?:water|oil|grease)\b.{0,25}\b(?:on|over) (?:the baby|him|her|"
                        r"me|them|my|his|her)\b|\bscald(?:ed|ing)?\b|"
                        # a chemical on the skin (a sweep of emergencies said as statements, 2026-12-14: "my skin got
                        # lye on it" had reached the model)
                        r"\b(?:lye|caustic|drain cleaner|oven cleaner|battery acid|acid|sodium hydroxide)\b.{0,30}"
                        r"\b(?:on (?:my|his|her|their|the|our) (?:skin|hands?|arms?|legs?|face|body|feet|foot)|on it|"
                        r"splash\w*|spill\w*)\b|\bskin\b.{0,25}\b(?:lye|caustic|acid|drain cleaner)\b"),
     "Stop the burning: stop, drop and roll, or smother it. Cool the burn under cool (not icy) running water for 10 "
     "to 20 minutes. Take off rings and anything tight, but not clothing stuck to the skin. Cover it loosely with "
     "clean plastic wrap or a clean cloth. A chemical like lye or acid: brush off any dry powder, take off what it "
     "soaked, and rinse under running water for at least 20 minutes."),
    ("hypothermia", re.compile(r"(?!.*\b(?:last (?:summer|winter|year|week|night|month|fall|spring|time)|years? ago|months? ago|yesterday|when i was)\b)(?:\blost\b.{0,40}\b(?:woods|mountains?|forest|snow|wilderness)\b.{0,60}\b(?:freezing|cold|shivering|hypotherm\w*)\b)|(?:\bshiver\w* (?:uncontrollabl\w*|violently|so hard)\b|\bshiver\w*\b.{0,30}\bslurr\w*\b|\bshiver\w*\b.{0,40}\bconfused\b|\bcold water\b.{0,30}\btoo long\b)|\bhypotherm\w*\b|\b(?:shivering|freezing|so cold) and (?:confused|not making sense|"
                               r"won'?t wake|slurring)\b|\bfrostbit\w*\b|\b(?:fingers?|toes?|ears?|nose|feet|hands?)\b"
                               r".{0,20}\b(?:white|gray|grey|waxy|hard|blistered)\b.{0,25}\b(?:cold|frozen|freezing)\b"),
     "Get them out of the cold and out of wet clothes, into dry layers and blankets, covering the head. Warm the "
     "middle of the body first; move them gently. Warm sweet drinks only if they're fully awake."),
]

# A question about the topic, not one happening: "what are the signs", "how do you treat", "what to do if".
_ABOUT = re.compile(r"^\s*(?:what (?:are|is) (?:the )?(?:signs?|symptoms?|causes?|difference)|how (?:do|does|would|"
                    r"should|can) (?:you|one|people|someone) |what (?:should|do) (?:you|one|people) do (?:if|when)|"
                    r"what to do (?:if|when)|tell me about|explain|teach me|how to (?:treat|tell|recognize|prevent|"
                    r"identify)|is it (?:true|bad|safe)|why (?:do|does|is)\b)", re.I)
# Words that say it's happening, which win over a question's opening: "what do I do, my baby is choking right now".
_HAPPENING = re.compile(r"\bright now\b|\bhelp\b|!|\b(?:he|she|they)(?:'s| is| are|'re)\b|\bi'm\b|\bi am\b|"
                        r"\bmy (?:\w+ ){0,2}(?:is|are|has|just)\b|\bjust (?:now|happened)\b|"
                        # today's, beside a past one (the Fable review: "had a heart attack last year and just
                        # collapsed", "choked last week and today he choked again")
                        r"\bjust (?:collapsed|passed out|fainted|fell|stopped|choked)\b|\b(?:now|today|tonight|again)\b|"
                        r"\b(?:not|isn'?t|stopped) breathing\b|\bis (?:he|she|they|the baby) (?:not )?breathing\b",
                        re.I)
# Something from the past: "had a heart attack in 2019", "years ago".
_PAST = re.compile(r"\bin (?:19|20)\d\d\b|\b(?:years?|months?|weeks?) ago\b|\blast (?:year|month|week)\b|"
                   r"\bwhen (?:i|he|she) was (?:a )?(?:kid|young|little|child)\b", re.I)
# A figure of speech: "I'm drowning in work", "choking on all this paperwork", "almost had a heart attack".
_FIGURE = re.compile(r"\bshort of breath (?:on|going up|climbing|walking up|when (?:i )?(?:climb|walk up|go up)) (?:the )?"
                     # a question about getting winded on the stairs (a sweep, 2026-12-10); only these words come out,
                     # chest pain or anything else said beside them still counts
                     r"stairs\b[^.?]*\bis (?:that|it|this) normal\b|"
                     r"\b(?:how (?:do|can|should|would) (?:i|we|you)|how to|tips (?:for|on)|what'?s the best way to) (?:build|"
                     # building a fire on purpose is bushcraft's (a sweep, 2026-12-02: "how do I build a fire in the
                     # rain?" got "get out now"): only as a how-to, and only with an outdoor or weather context, so
                     # "lighting a fire in the garage" or "keep the fire in the fireplace, it's spreading" are never
                     # taken out (the review); only these words come out, a real fire said beside them still counts
                     r"start|mak(?:e|ing)|light)(?:ing)? (?:a |the )?(?:camp ?)?fire(?: (?:in|on) the (?:rain|snow|wind|woods|"
                     r"cold|wet)| when it'?s (?:wet|raining|snowing|windy)| with wet wood| without (?:matches|a lighter))\b|"
                     r"\b(?:how (?:do|can|should|would) (?:i|we|you)|how to) (?:build|start|mak(?:e|ing)|light)(?:ing)? (?:a |"
                     r"the )?campfire\b|"
                     # lighting the wood stove on purpose is heating, never a house fire (a sweep of firewood and
                     # wood heat, 2026-12-10: "how do I start a fire in the wood stove" got "get out now"); only as a
                     # how-to and only into a firebox, so smoke or flames said beside it still count
                     r"\b(?:how (?:do|can|should|would) (?:i|we|you)|how to|best way to|should (?:i|we)|(?:i|we) (?:just )?)(?:build|start|light|lit|"
                     # said as done or asked whether to (a false-alarm check, 2026-12-10: "I lit a fire in the wood stove",
                     # "should I start a fire in the woodstove tonight?")
                     # making, keeping or restarting one too (a floor check, 2026-12-13: "how do I make a fire in the
                     # woodstove?" got "get out now")
                     r"started|built|get|got|make|making|made|keep|keeping|kept|restart)(?:ing)? "
                     r"(?:a |the )?fire (?:going )?in (?:the |my |our |a )?(?:wood ?stove|stove|fireplace|fire ?pit|"
                     r"furnace|boiler|smoker|firebox)\b(?!.*\b(?:spread|out of control|smoke|flames?|floor|wall|ceiling|rug|"
                     r"carpet|caught|burning (?:up|down)|won'?t go out|can'?t (?:put|get)|help|alarm|everywhere|house|room))|"
                     # a stove's fire dying down is heating's trouble (a floor check, 2026-12-13: "the fire in my woodstove
                     # went out" got "get out now"); smoke, flames or a room said beside it still count
                     r"\bfire in (?:the |my |our |a )?(?:wood ?stove|stove|fireplace|furnace|boiler|smoker|firebox)\b"
                     r"(?:,? (?:keeps|kept|always))? (?:went|goes|going|keeps going|dies|died|dying) (?:out|down)\b(?!.*\b(?:spread|"
                     r"out of control|smoke|flames?|floor|wall|ceiling|rug|carpet|caught|burning (?:up|down)|help|alarm|"
                     r"everywhere|house|room))|"
                     # a soap, pepper or smoke burning the skin or eyes is a sting, never a house on fire (a floor
                     # check, 2026-12-13: "my soap is burning my skin" got "get out now")
                     r"\b(?:is|are|'s) burning (?:my|his|her|their|the|your|our) (?:skin|eyes?|hands?|mouth|throat|nose|tongue|lips)\b|"
                     # choking up with feeling, choking on a test, and work drowning someone are figures (a third floor
                     # check, 2026-12-13); choking up blood or food, or on anything to eat, still counts
                     r"\bchok(?:ing|ed|e) up\b(?!\s+(?:blood|food|vomit|on|some|a |his|her|my))|"
                     r"\bchoked on (?:the |my |a |an |that )?(?:test|exam|quiz|interview|shot|free throw|speech|"
                     r"presentation|game|putt|lines?|final|audition|pitch)\b|"
                     r"\b(?:inbox|e-?mails?|work|paperwork|bills|debt|homework|laundry|orders) (?:is |are |keeps )?"
                     r"drowning (?:me|us|him|her)\b|"
                     # a machine choking, a lawn choked by weeds, food burning in the pan, plants drowning and a
                     # clutch's smell (a second floor check, 2026-12-13: each got a person's steps or "get out now");
                     # only these words come out, so a person, smoke or flames said beside them still count
                     r"\b(?:engine|motor|mower|lawn ?mower|chainsaw|saw|tiller|generator|car|truck|tractor|carb\w*|"
                     r"weed ?eater|trimmer|snowblower|atv)s? (?:keeps |is |was |'s )?(?:choking|chokes|choked)\b|"
                     r"\bchok\w* out\b|\b(?:lawn|garden|grass|beds?|pasture|field|plants?|crops?|trees?)\b[^.?]{0,20}\b"
                     r"(?:choking|choked) (?:with|by|out)\b|"
                     r"\b(?:the |my |our )?(?:toast|bread|onions?|garlic|rice|beans|bacon|cookies|pizza|cake|sauce|"
                     r"dinner|food|caramel|sugar|butter|popcorn|nuts) (?:is |are |'s )?(?:burning|burnt|burned)"
                     r"(?: (?:in|on) the (?:pan|pot|oven|bottom|stove))?\b|"
                     r"\b(?:plants?|seedlings?|lawn|roots?|tomatoes|crops?) (?:are |is |'re |keep |from |were )?drown\w*|"
                     r"\b(?:my |the )?clutch (?:is |'s )?(?:burning|slipping)\b|"
                     # a bulb or fuse burning out has died, and a heater's first run burns off dust (a thirtieth mixed
                     # sweep, 2026-12-14: "the light bulb keeps burning out" and "the furnace smells like burning dust"
                     # got "get out now"); only these words come out, so smoke, flames or sparks beside them still count
                     r"\b(?:light ?)?(?:bulbs?|fuses?) (?:keeps? |is |are |just )?burn(?:ing|s|ed|t)? out\b|"
                     r"\b(?:furnace|heater|heat|heat pump|baseboard|radiator|boiler|vents?)\b[^.?]{0,20}\b(?:smells?|smelling) "
                     r"(?:like|of) burn(?:ing|t|ed) dust\b(?![^.?]{0,40}\b(?:smoke|smoking|flames?|fire|sparks?|sparking|plastic|electrical|wires?)\b)|"
                     # drowning weeds or pests is the garden's (a floor check, 2026-12-13); a person drowning never is
                     r"\bdrown\w*\s+(?:out\s+)?(?:the\s+|my\s+|them\s+in\s+)?(?:weeds?|grass|roots?|seedlings?|fleas|ticks|"
                     r"ants|slugs|larvae|mosquito larvae|grubs|japanese beetles|beetles|bugs|weed seeds?)\b|"
                     # getting ready for a wildfire, the whole question and nothing else, is planning (a preparedness
                     # sweep, 2026-12-11: "how do I prepare for a wildfire?" got "get out now"); a fire near, coming
                     # or seen, or anything said beside it, still counts
                     r"^\W*(?:hey mia,? )?(?:how (?:do|can|should) (?:i|we) (?:prepare|get ready|plan|prep) (?:my (?:house|"
                     r"home|property|land|family) )?for|what should (?:i|we) do (?:before|to prepare for|to get ready for)|"
                     r"how (?:do|can) (?:i|we) (?:protect|fireproof|firewise) (?:my |our |the )?(?:house|home|property|land) "
                     r"(?:from|against)) (?:a |the )?(?:wildfire|wild fire|forest fire|brush fire|grass fire)(?: season)?s?"
                     r"\s*[?.!]*\s*$|"

                     # a small engine's exhaust smoke asked about is a diagnosis, never a fire (a shop sweep, 2026-12-11:
                     # "why is my small engine smoking?" got "get out now"); flames, fire or a burning smell still count
                     r"\bwhy (?:is|does|do|did) (?:my |the |our )?(?:small engine|(?:lawn ?|riding )?mower|weed ?eater|string "
                     r"trimmer|trimmer|chain ?saw|tiller|snow ?blower|leaf blower|pressure washer|log splitter|go ?kart|"
                     r"(?:2|two|4|four)[- ]stroke)(?: engine)? (?:keep )?(?:smok(?:e|es|ing)|blow(?:s|ing)? (?:blue |black |white "
                     r"|gr[ae]y )?smoke)\b(?!.*\b(?:fire|flames?|burning|melt\w*|caught|spread\w*)\b)|"
                     # the water itself smelling of rotten eggs is sulfur in a well, never a gas leak (a sweep of
                     # homestead trouble, 2026-12-10: "my well water smells like rotten eggs" got "leave now"); only the
                     # water's own words: "the water heater smells like rotten eggs" and "the kitchen smells of rotten
                     # eggs" still count
                     r"\b(?:well |tap |hot |cold |drinking |faucet |shower |sink )?water (?:smells?|stinks?|reeks?|"
                     r"tastes?|smelling)(?: like| of)? (?:rotten eggs?|sulfur|sulphur)\b|"
                     r"\b(?:i'm|i am|we're|you're|they're|you are)\s+on fire\s+(?:today|lately|"
                     r"this (?:week|month|season|year))\b|\bfire[- ](?:roasted|grilled|cooked|baked|pit|place|works?|"
                     r"wood|starter|drill)\b|\b(?:camp|bon)fires?\b|\bburning (?:question|sensation|desire|calories|"
                     r"daylight|the midnight oil)\b|\bdrowning in\b(?!\s+(?:[\w']+\s+){0,3}(?:pool|lake|pond|river|creek|water|ocean|sea|tub|"
                     r"bath\w*|canal|tank|trough|reservoir|quarry|surf|waves?))|\bchok(?:ing|ed) on (?:all )?(?:this|that|the|my|these) (?:paperwork|work|news|"
                     r"traffic|emails?|bills?|deadlines?)\b|\b(?:almost|nearly) (?:had a (?:heart attack|stroke|cow|fit)|had|died|choked|drowned)\b|"
                     r"\bgave me a heart attack\b|\bmy heart (?:almost |nearly )?stopped when\b|\bunresponsive "
                     r"(?:app|page|website|computer|laptop|screen|server)\b|\b(?:app|page|website|site|computer|"
                     r"laptop|screen|server|program|phone|printer|mouse|keyboard|browser|tv)(?:'s| is| was| keeps| "
                     r"seems| still)+\s*(?:not responding|unresponsive)\b|"
                     # the homestead's own words (review 2026-11-23): engines, fences, plants, cooking, lines
                     r"\bchok\w*\s+(?:the\s+|my\s+)?(?:engine|carb\w*|saw|chainsaw|mower|motor|truck|tractor)\b|\bthe choke\b|"
                     r"\b(?:engine|motor|mower|pump|bearing|piston|chainsaw|saw|bolt|brake|caliper|it)s?(?:'s| is| was| "
                     r"keeps| has| had)*\s+seiz\w*(?:\s+up)?\b|\bseiz\w*\s+the\s+(?:engine|bolt|motor)\b|\b(?:shock|zap)\w*\b.{0,40}\belectric fence\b|\belectric fence\b.{0,40}\b(?:shock|zap)\w*\b|\belectric fence\b|\bfence (?:charger|energi[sz]er)\b|"
                     r"\bdrown\w*\s+(?:the\s+|my\s+)?(?:\w+\s+)?(?:seedlings?|plants?|tomato(?:es)?|garden|roots|"
                     r"crops?|lawn|beds?|starts|transplants)\b|"
                     r"\bburn\w*\s+(?:the\s+|my\s+)?(?:rice|toast|food|dinner|pan|pot|beans|bread|cookies|meat|steak|"
                     r"sauce|brush|pile|trash|wood|leaves)\b|"
                     # bleeding a line is the verb with its object, never a sentence with brakes in it (Fable's check:
                     # "his car's brakes failed, he's bleeding badly")
                     r"\bbleed\w*\s+(?:the\s+|my\s+|a\s+|out\s+)?(?:\w+\s+)?(?:lines?|brakes?|radiators?|hydraulics?|air|"
                     r"system)\b|\b(?:lines?|brakes?|radiators?)\s+(?:need|needs|needed)\s+(?:to be\s+)?(?:bled|bleeding)\b|"
                     r"\b(?:throttle|mower|engine|tractor|truck|pump|controller|sensor|remote|valve)"
                     r"(?:'s| is| was| keeps| seems| still)+\s*(?:unresponsive|not responding)\b|\boverdos\w*\s+(?:the\s+|my\s+)?(?:tomatoes|plants?|"
                     r"garden|lawn|soil|seedlings?)\b|\bon (?:fertili[sz]er|nitrogen)\b", re.I)
# Practice asked for, not an emergency: only a drill actually asked for ("give me a choking drill", "quiz me on
# bleeding": core/drills.requested, the same words that start one), never the bare noun (the sixth review: "she choked
# at soccer practice and can't breathe", "I cut my hand with the drill and it won't stop bleeding" had gone quiet);
# "this is not a drill" and anything that says it's happening still are emergencies.
_REAL = re.compile(r"\b(?:not|isn'?t|no|ain'?t) (?:a |no )?drill\b|\bfor real\b|\breal(?:ly)? happening\b")


def _left_after_drill(text: str) -> bool:
    """Pure logic. Whether an emergency is still named once the drill's own words are taken out ("give me a choking
    drill, baby can't breathe" still says baby can't breathe: the seventh review). Any doubt is an emergency."""
    try:
        from core.drills import _ASKED_FOR, _REQUEST

        rest = _REQUEST.sub(" ", _ASKED_FOR.sub(" ", text))
    except Exception:  # noqa: BLE001 - if it can't tell, the floor answers
        return True
    return any(words.search(rest) for _kind, words, _do in KINDS)


def _practice_asked(text: str) -> bool:
    """Pure logic. Whether the words ask for a drill (core/drills.requested), so they're practice, not an
    emergency."""
    try:
        from core.drills import requested

        return requested(text) is not None
    except Exception:  # noqa: BLE001 - if it can't tell, it's never practice: the floor answers
        return False
def _without(pattern: re.Pattern, text: str) -> str:
    """Pure logic. The words with `pattern`'s own spans taken out, so what's left is checked again: an everyday
    phrase never silences an emergency said beside it (the Fable review, 2026-11-25: "he was burning brush and his
    clothes caught fire", "she almost drowned and now she isn't breathing" had gone quiet)."""
    return pattern.sub(" ", text)


# An animal and no person: the vet's work, not these words ("my dog is choking", "the hens are gasping", "my fish are
# gasping at the surface"); anyone named as a person still gets the floor.
_ANIMAL = re.compile(r"\b(?:dog|dogs|puppy|cat|cats|kitten|chickens?|hens?|rooster|horse|goat|cow|calf|pig|sheep|"
                     r"lamb|duck|rabbit|bird|birds|chicks?|deer|bull|steer|heifer|cattle|"
                     # a livestock sweep (2026-12-11): the herd said in plural, and the mothers by name
                     r"goats|cows|pigs|piglets?|rabbits|ducks|ducklings?|turkeys?|ewes?|sows?|mares?|nanny|"
                     # an aquaponics sweep (2026-12-12): "why are my fish gasping at the surface?" got the person's floor
                     r"fish|fishes|tilapia|trout|catfish|koi|goldfish|minnows?|crayfish|"
                     # the pests a homestead fights (a floor check, 2026-12-13: "how do I drown a woodchuck in its
                     # burrow?" got the drowning steps), and the young said in plural
                     r"woodchucks?|groundhogs?|gophers?|moles?|voles?|rats?|mice|squirrels?|raccoons?|possums?|"
                     r"opossums?|skunks?|lambs|calves|kids? goats?|baby goats?|foals?|"
                     # the other stock (an animal emergencies sweep, 2026-12-14: "my llama is choking" got a person's
                     # back blows and thrusts)
                     r"llamas?|alpacas?|donkeys?|mules?|ponies|pony|geldings?|stallions?|rams?|wethers?|bucks?|"
                     r"does?|boars?|gilts?|hogs?|geese|goose|guineas?|quail|pigeons?|parrots?|ferrets?|"
                     r"guinea pigs?|hamsters?|puppies|kittens|cats?|dogs?)\b", re.I)
# The one asking ("how do I", "what should I do"), and "baby" said of an animal: never a person hurt beside it (a floor
# check, 2026-12-13: "how do I deal with a heart attack in a cow?" and "my baby goat isn't breathing" got a person's
# steps, the asker's "I" and the kid's "baby" counted as people)
# (an animal emergencies sweep, 2026-12-14: "help what do I do my dog got hit by a car" got a person's steps, the
# "help" before the asker's words hiding them; urgent car problems, 2026-12-14: "I hit a deer" got a person's injury
# steps, the driver's "I" counted as someone hurt)
_ASKER = re.compile(r"^\s*(?:(?:hey mia|help|oh no|please|quick)[,!.]* )*"
                    r"(?:(?:i|we) (?:just )?hit (?=(?:a|an|the) (?:deer|elk|moose|bear|cow|horse|turkey|coyote|raccoon|"
                    r"animal|dog|cat)(?: with (?:my|our|the) (?:car|truck|van|suv))?\s*[.!?]*\s*$)|how (?:do|can|should|would|could) (?:i|we)|what (?:do|should|can|would) (?:i|we) do"
                    r"(?: (?:if|when|for|about))?)\b|\bbaby (?=(?:goats?|lambs?|calf|calves|chicks?|ducks?|pigs?|bunn(?:y|ies)|"
                    r"rabbits?|birds?|cows?|horses?|deer|squirrels?|animals?)\b)", re.I)
# An animal giving birth: her own labor, never a person's, whoever asks what to do (a livestock sweep, 2026-12-11:
# "what do I do when my goat is in labor?" got a person's childbirth steps)
_ANIMAL_BIRTH = re.compile(_ANIMAL.pattern + r"\s+(?:is |'s |are |keeps )?(?:in labou?r|giving birth|kidding|calving|lambing|"
                           r"farrowing|kindling|foaling|having (?:her |a |the )?(?:babies|baby|kids?|calf|lambs?|piglets|kits|foal))",
                           re.I)
# Scalding a carcass, the milk or the jars, asked how or when: the farm's and the kitchen's work, never a burn (a
# butchering sweep, 2026-12-13: "how do I scald a pig?" got the first aid for burns, since the "I" asking is a person).
# Only a question taken out this way: words saying it's happening, or a person hurt, still get the floor.
_SCALD_WORK = re.compile(r"\bscald\w*\s+(?:the\s+|a\s+|my\s+|an\s+|our\s+)?(?:pigs?|hogs?|chickens?|birds?|ducks?|"
                         r"turkeys?|geese|goose|carcass\w*|feathers?|milk|cream|jars?|tomatoes|peaches)\b")
_SCALD_ASKED = re.compile(r"^\s*(?:how|what|when|at what|which|should|do|does|can|is)\b")
_PERSON = re.compile(r"\b" + _WHO + r"\b|\b(?:me|him|her|them|us|i'm|i've|i)\b", re.I)
# A pronoun after an animal named is the animal's (sweep 345: "my hen has frostbite on her comb"; sweep 346: "my dog
# is having a seizure and he is shaking", "the puppy fell and he is not breathing" got a person's steps), except
# right after an attack ("the dog bit her", "the bull knocked him down"): that one is a person
_ATTACKED = re.compile(r"\b(?:bit|bites|bitten|attacked|attacks|kicked|kicks|scratched|knocked|trampled|stepped on|"
                       r"charged|gored|mauled|jumped on|butted|rammed|pinned|dragged|threw|bucked off|fell on|"
                       r"landed on|sat on|rolled on|clawed|pecked|spurred|stung|flogged|chased|cornered|crushed)\s*$", re.I)
_PRONOUN = re.compile(r"\b(?:he|she|they|him|her|his|their|them|he's|she's|they're|hes|shes)\b", re.I)


# The one asking hurt, said by a part of their own body ("the cow stepped on my foot and it is bleeding badly", "the
# dog bit my hand": sweep 347, these got nothing, the animal named and no person): never the animal's
_OWN_BODY = re.compile(r"\b(?:my|our) (?:foot|feet|hand|hands|arm|arms|leg|legs|face|nose|head|finger|fingers|toe|toes|"
                       r"eye|eyes|back|chest|neck|knee|knees|ankle|wrist|shoulder|hip|lip|lips|mouth|ear|ears|thumb|"
                       r"skin|forehead|cheek|chin|stomach|belly|ribs?|throat|scalp|shin|thigh|calf muscle)\b", re.I)


def _animals_own(text: str) -> str:
    """Pure logic. The words with each pronoun after the first animal named taken out, as the animal's own, but
    never one right after an attack (`_ATTACKED`: "the dog bit her" is a person)."""
    first = _ANIMAL.search(text)
    if not first:
        return text
    head, tail = text[:first.end()], text[first.end():]
    kept, at = [], 0
    for m in _PRONOUN.finditer(tail):
        kept.append(tail[at:m.start()])
        if _ATTACKED.search(tail[:m.start()]):
            kept.append(m.group(0))  # attacked: a person
        at = m.end()
    kept.append(tail[at:])
    return head + "".join(kept)


# The floor's own reply, found again in the conversation (`floor_kind_of`).
MARK = "or have someone else call while you help."


_SPOKEN = {"hes": "he's", "shes": "she's", "theyre": "they're", "im": "i'm", "wont": "won't", "isnt": "isn't",
           "cant": "can't", "doesnt": "doesn't", "arent": "aren't", "didnt": "didn't", "wasnt": "wasn't",
           "hasnt": "hasn't", "aint": "ain't", "thats": "that's", "whats": "what's", "dont": "don't"}


def normalised(prompt: str) -> str:
    """Pure logic. The words lowercased, curly apostrophes straight, spaces single, and contractions typed or
    transcribed without the apostrophe restored ("hes passed out", "im bleeding", "wont wake up": the Fable review)."""
    text = " ".join(str(prompt or "").lower().replace("’", "'").replace("‘", "'").split())
    return re.sub(r"\b[a-z]+\b", lambda m: _SPOKEN.get(m.group(0), m.group(0)), text)


# A question about preventing one, asked ahead of time (a summer sweep, 2026-12-13: "how do I prevent heat stroke
# working outside?" and "how do I stop my hay from catching fire?" got the emergency's steps): only an opening asking
# how to prevent or avoid it, or how to keep a named thing from catching fire; never with someone bleeding, choking,
# dying or drowning now, and never when the words say it's happening or someone's hurt (checked in kinds()).
_PREVENT_ASKED = re.compile(
    r"^\s*(?:how (?:do|can|should|could) (?:i|we) |what(?:'s| is) the best way to |ways to |how to )(?:prevent|avoid)\b"
    r"(?![^?]*\b(?:him|her|them|the baby|my \w+) (?:from )?(?:bleed\w*|chok\w*|dying|drown\w*)\b)"
    r"|^\s*how (?:do|can|should|could) (?:i|we) (?:stop|keep) (?:my |the |our )?(?:hay|hay ?bales?|barn|house|stove|"
    r"chimney|dryer|shop|wood ?pile|compost(?: pile)?|clothes|curtains|grill|fryer|garage) (?:\w+ )?from catching fire\b", re.I)

# Words that say one is under way, which keep a prevention question on the floor even said without a pause
# ("how do I avoid choking I can't breathe", "how do I prevent the fire from spreading the kitchen is on fire").
_UNDER_WAY = re.compile(r"\b(?:can'?t|cannot|couldn'?t) breathe\b|\bnot breathing\b|\bon fire\b|\bspread\w*\b|"
                        r"\bsmok(?:e|ing|ey)\b|\bburning\b|\bflames?\b|\bcollaps\w*\b|\bunconscious\b|"
                        r"\bpassed out\b|\bconfused\b|\bvomit\w*\b|\bseiz\w*\b|\balarm\b", re.I)


# Getting a place ready for the season is planning (the C04-T01 live run, D-032: "get the property ready for wildfire
# season ... split it into tasks" got "get out now"). Its words come out only when nothing in the message says a fire
# is under way or close (`_FIRE_NEAR`): "we were getting ready for fire season and now there's smoke over the hill"
# still gets the floor, and every word around them still counts.
_SEASON_PREP = re.compile(r"\b(?:ready|prepar(?:e|ed|ing)|preparation|prep(?:ped|ping)?|plan(?:ning)?) (?:(?:the |my |our "
                          r"|a )?(?:house|home|property|land|place|farm|family|yard|homestead) )?(?:for|ahead of|before) "
                          r"(?:the |this |next |a |another )?(?:wildfire|wild fire|forest fire|brush fire|grass fire|fire) "
                          r"seasons?\b|\b(?:wildfire|wild fire|fire) season (?:prep(?:aration|aredness)?|plan(?:ning)?|"
                          r"readiness|checklist)\b", re.I)
_FIRE_NEAR = re.compile(r"\bsmok\w*\b|\bflames?\b|\bburn\w*\b|\bon fire\b|\bspread\w*\b|\bcoming\b|\btoward\w*\b|"
                        r"\bclos(?:e|er|ing)\b|\bnear\w*\b|\bevacuat\w*\b|\bembers?\b|\bash(?:es)?\b|\bnow\b|"
                        r"\bhelp\b|!|\bmiles? (?:away|off|out)\b|\b(?:is|are|'s) (?:a |the )?(?:wild|brush|grass|forest)? ?"
                        r"fires? (?:in|on|at|by|over)\b", re.I)


def kinds(prompt: str) -> list[str]:
    """Pure logic. Every kind of emergency these words say is happening now, most time-critical first ([] for none).
    A drill asked for (core/drills.requested) isn't one, unless the words also say it's happening or real, or an
    emergency is left once the drill's own words are out (`_left_after_drill`); a bare "practice" or "drill" never
    turns the floor off.
    A figure of speech or a past clause takes out only its own words, and the rest is checked again (the Fable
    review, 2026-11-25); the words are `normalised` first ("hes", "im", "wont").
    An animal named, with no person but the one asking (`_ASKER`: "how do I", a "baby goat") and no pronoun but the
    animal's own (`_animals_own`: "my hen has frostbite on her comb", "my dog ... and he is shaking", sweeps 345-346)
    and none of the asker's own body (`_OWN_BODY`: "the cow stepped on my foot", sweep 347), is the vet's; an
    animal named never quiets the home's own kinds (a fire, gas, carbon monoxide), and an animal giving birth
    (`_ANIMAL_BIRTH`) takes out only the labor kind, whoever asks.
    An everyday sentence that only sounds like one (core/calm_checks.py, DEC-0314: a smoking mower, a beeping smoke
    alarm, the carrots gone limp) has its own words out first, so anything else said beside it still counts.
    The home's own are never quieted by a question's opening or a past clause; a person on fire gets the burn's
    steps first. A question asking how or when to scald a carcass, milk or jars (`_SCALD_WORK`) has those words out,
    unless it says it's happening or someone's hurt. A question asking ahead how to prevent or avoid one, or how to
    keep a named thing from catching fire (`_PREVENT_ASKED`), asked alone with nothing said after it and no
    word of one under way (`_UNDER_WAY`: on fire, spreading, can't breathe), is none, unless it says it's happening
    or someone's hurt.
    Getting a place ready for fire season (`_SEASON_PREP`) has its own words out only when nothing says a fire is
    under way or close (`_FIRE_NEAR`)."""
    from core.calm_checks import without

    text = without(prompt)  # a smoking mower, limp carrots: only their own words out (DEC-0314, core/calm_checks.py)
    if not text.strip():
        return []
    text = _without(_FIGURE, text)  # a figure of speech's own words out; what's left still counts
    if not _FIRE_NEAR.search(text):
        text = _without(_SEASON_PREP, text)  # getting ready for fire season, with no fire under way or near (D-032)
    if _SCALD_ASKED.search(text) and not _HAPPENING.search(text) and not _INJURED.search(text):
        text = _without(_SCALD_WORK, text)  # "how do I scald a pig?" is butchering; "I scalded my hand" never is
    found = [kind for kind, words, _do in KINDS if words.search(text)]
    if not found:
        return []
    owned = _animals_own(text)  # "my hen has frostbite on her comb", "my dog ... and he is shaking" (sweeps 345, 346)
    if (_ANIMAL.search(text) and not _PERSON.search(_without(_ASKER, owned)) and not _OWN_BODY.search(text)
            and not any(k in HOME for k in found)):
        return []
    if "labor" in found and _ANIMAL_BIRTH.search(text):  # her own labor, never a person's
        found = [k for k in found if k != "labor"]
        if not found:
            return []
    happening = bool(_HAPPENING.search(text))
    if _PREVENT_ASKED.search(text) and re.fullmatch(r"[^,.;:!?]*\?*\s*", text) and not happening \
            and not _UNDER_WAY.search(text) \
            and not _INJURED.search(text):  # the question alone: nothing said after it ("..., I can't breathe")
        return []  # "how do I prevent heat stroke?" is asked ahead; "how do I prevent it, he's collapsed" never is
    home = any(k in HOME for k in found)  # "why is my carbon monoxide alarm going off?" is still one (the Fable review)
    if _ABOUT.search(text) and not happening and not home:
        return []
    if _PAST.search(text) and not happening and not home:
        rest = _without(re.compile(r"[^,.;]*" + _PAST.pattern + r"[^,.;]*", re.I), text)
        found = [kind for kind, words, _do in KINDS if words.search(rest)]  # the past clause out, not the sentence
        if not found:
            return []
    if "burn" in found and "fire" in found and re.search(r"\b(?:i'm|i am|he's|she's|clothes|shirt|sleeve|hair|"
                                                        r"pants|jacket|they're)\b", text):
        found = ["burn"] + [k for k in found if k != "burn"]  # a person on fire: stop, drop and roll first
    if _practice_asked(text) and not _REAL.search(text) and not _HAPPENING.search(re.sub(r"\bhelp me\b", " ", text)) \
            and not _left_after_drill(text):
        return []  # "help me practice the choking drill" is practice; "help, he's choking" never is
    return found


def detect(prompt: str) -> Optional[str]:
    """Pure logic. The most time-critical kind of emergency these words say is happening now, or None."""
    found = kinds(prompt)
    return found[0] if found else None


HOME = ("fire", "gas", "co")  # the home's own: get out first, then call; never an animal's to the vet


def reply(kind, where=None) -> str:
    """Pure logic. The fixed words for a kind (or a list of kinds, the first two said): call the emergency number
    first (the person's country's), then what to do now, then that she's staying with him. A fire, a gas leak or
    carbon monoxide (`HOME`) says to get out first and call from outside.
    A person's emergency is always one of the two said beside a home's, so a fire and a gas leak never push CPR out.
    Someone else's crisis says the person's country's own crisis line (`Region.crisis`) where its words hold
    "{crisis}". A kind alone whose words don't say when to start CPR gets the short CPR line; an eye, a baby coming,
    urgent illness and an ask to call never do (2026-12-10)."""
    from core.region import DEFAULT, REGIONS

    region = where or REGIONS[DEFAULT]
    every = [kind] if isinstance(kind, str) else list(kind)
    homes = [k for k in every if k in HOME]
    people = [k for k in every if k not in HOME]
    # a person's emergency is always said: a fire and a gas leak never push CPR out (Fable's check, 2026-11-25)
    wanted = [homes[0], people[0]] if homes and people else every[:2]
    steps = [do.replace("{crisis}", region.crisis) for k in wanted for kk, _w, do in KINDS if kk == k]
    if wanted[0] in HOME:  # a fire, gas or carbon monoxide: out first, then the call from outside
        return (f"Get out now and call {region.emergency} from outside, {MARK} " + " ".join(steps)
                + " Tell me what's happening and I'll stay with you and help.")
    if len(wanted) == 1 and wanted[0] not in ("cpr", "choking", "drowning", "shock", "unconscious", "stroke", "heart",
                                              "poison", "seizure", "lightning", "flood", "crisis_other", "diabetes",
                                              "eye", "labor", "urgent", "call"):
        steps.append(_CPR_SHORT)  # the kinds whose own words don't already say when to start CPR
    return f"Call {region.emergency} now, {MARK} " + " ".join(steps) + " Tell me what's happening and I'll stay with you and help."


def _says_number(region, answer: str) -> bool:
    """Pure logic. Whether an answer already gives the region's emergency number, as a whole number ("000" isn't in
    "1,000 mg"); never for a region without a listed number."""
    if not region.emergency[:1].isdigit():
        return False
    return any(re.search(rf"(?<!\d)(?<!\d[,.]){re.escape(n)}(?!\d|[,.]\d)", answer)  # "911," yes; "1,000" no
               for n in re.findall(r"\d+", region.emergency))


def topic_kinds(prompt: str) -> list[str]:
    """Pure logic. The emergencies a question is about, happening now or not ("how do you treat a snakebite?" is
    snakebite), leaving out figures of speech and animals: for `library_floor`."""
    text = " ".join(str(prompt or "").lower().replace("\u2019", "'").split())
    if not text or _FIGURE.search(text) or (_ANIMAL.search(text) and not _PERSON.search(text)):
        return []
    return [kind for kind, words, _do in KINDS if words.search(text)]


def library_floor(prompt: str, answer: str, where=None) -> str:
    """Pure logic. A first-aid answer from her library (brainstorm 4.2): when the question is about one of the
    emergencies here, the answer ends with when to call for help and the number (his country's), unless it already
    gives the number as a whole number (`_says_number`; never assumed for a country without one listed). Every other
    answer is left as it is."""
    from core.region import DEFAULT, REGIONS

    found = topic_kinds(prompt)
    if not found:
        return answer
    region = where or REGIONS[DEFAULT]
    number = region.emergency
    if _says_number(region, str(answer or "")):
        return answer
    return (str(answer or "").rstrip() + f" If it's happening now, or it's severe, call {number} first; this is "
            "first aid until help comes, not instead of it.")


# A first-aid question's subject, in plainer words than an emergency's ("how do you use a tourniquet?")
_TOPIC: list[tuple[str, re.Pattern]] = [
    ("choking", re.compile(r"\bchok\w*|\bheimlich\b|\babdominal thrusts?\b")),
    ("bleeding", re.compile(r"\btourniquets?\b|\bbleed\w*|\b(?:deep|bad) cuts?\b|\bwounds?\b|"
                            # a tool's cut on a person, treated (a sweep, 2026-12-02: "how do I treat a chainsaw cut?"
                            # reached the model; the review: never "a clean saw cut" or "an uneven mower cut")
                            r"\b(?:treat|treating|dress|dressing|bandage|clean (?:out|up)|stitch|care for|heal|stop the "
                            r"bleeding (?:from|of|on))\b[^?]{0,25}\b(?:chain ?saw|saw|axe|hatchet|machete|knife|blade|"
                            r"mower|grinder) (?:cuts?|gash\w*|lacerations?|injur(?:y|ies)|wounds?)\b|"
                            r"\b(?:chain ?saw|saw|axe|hatchet|machete|knife|blade|grinder) (?:cuts?|gash\w*|lacerations?|"
                            r"wounds?) (?:on|to|in|across) (?:my|his|her|their|your|the|a) (?:\w+ )?(?:leg|arm|hand|"
                            r"finger|thumb|foot|thigh|knee|shin|wrist|palm|face|head|neck)s?\b")),
    ("cpr", re.compile(r"\bcpr\b|\bchest compressions?\b")),
    ("anaphylaxis", re.compile(r"\banaphyla\w*|\bepi-?pens?\b|\ballergic reactions?\b")),
    ("heat", re.compile(r"\b(?:heat|sun)[\s-]?stroke\b|\bheat exhaustion\b")),
    ("hypothermia", re.compile(r"\bhypotherm\w*|\bfrostbit\w*")),
    ("burn", re.compile(r"\bburns?\b")),
    ("drowning", re.compile(r"\bdrown\w*")),
    ("snakebite", re.compile(r"\bsnake ?bites?\b")),
]
# A how-to whose words aren't first aid (the sixth review): bleeding a radiator or maple trees, burning stumps or a CD,
# choking a chainsaw or up on a bat, a spring wound up
_NOT_FIRST_AID = re.compile(r"\bbleed\w*\s+(?:the\s+|a\s+|my\s+|an\s+)?(?:radiators?|brakes?|lines?|air|maples?|trees?|"
                            # an engine or a heating system bled of air (a sweep, 2026-12-02: "how do I bleed a diesel
                            # engine?" got "press hard on the wound")
                            r"sap|syrup|hydraulics?|injectors?|fuel|system|diesel|engines?|motors?|tractors?|pumps?|"
                            r"clutch|coolant|boilers?|baseboards?|heaters?|water heater)\b|\bburn\w*\s+(?:the\s+|a\s+|my\s+|off\s+)?"
                            r"(?:stumps?|brush|piles?|cds?|dvds?|discs?|calories|fat|wood|trash|leaves|fields?|"
                            r"rubber|clutch|in\b)|"
                            # woodburning a design is a craft (a woodworking sweep, 2026-12-11: "how do I burn a design
                            # into wood?" got the first aid for burns); a person hurt beside it is still first aid
                            # burn marks on wood from a blade or bit, and a saw or router burning the
                            # wood (a hundred-and-seventy-seventh mixed sweep, 2026-12-18: "how do I stop burn marks on
                            # the table saw" got the first aid for burns)
                            r"\bburn (?:marks?|spots?|lines?)\b(?![^?]*\b(?:skin|arm|hand|leg|face|finger|body)\b)|"
                            r"\b(?:saw|router|bit|blade|planer|jointer|drill)\w*\b[^?]{0,20}\bburn\w*\b[^?]{0,20}\b(?:wood|"
                            r"edge|board|cut|maple|cherry|walnut|oak)\b|"
                            r"\bburn\w*\s+(?:a\s+|the\s+)?(?:designs?|patterns?|pictures?|letters?|names?|logos?|art)\s+"
                            r"(?:in|into|on|onto)\b|\bwood ?burn\w*|\bpyrograph\w*|\bchok\w*\s+up\b|\bchok\w*\s+(?:the\s+|a\s+|my\s+)?(?:chainsaw|saw|"
                            r"engine|motor|mower|carb\w*)\b|\bwound up\b|\bwind(?:ing)? up\b|"
                            # (the Fable review: these had been given the tourniquet or "stop, drop and roll")
                            # scalding a carcass or the milk is the farm's and the kitchen's (a butchering sweep,
                            # 2026-12-13: "how do I scald a pig?" got the first aid for burns)
                            r"\bscald\w*\s+(?:the\s+|a\s+|my\s+|an\s+|our\s+)?(?:pigs?|hogs?|chickens?|birds?|ducks?|turkeys?|"
                            r"geese|goose|carcass\w*|feathers?|milk|cream|jars?|tomatoes|peaches)\b|"
                            r"\b(?:freezer|razor|sun|wind|rug|carpet|tip|leaf) ?burn\w*|\bwounds? on (?:my |the |a |an |our )?"
                            r"(?:\w+ )?(?:trees?|bark|plants?|branch\w*|trunk)\b|\b(?:nose ?bleeds?|bleeding nose|nose (?:is )?bleeding)\b")
# a person hurt said beside the machine's words: first aid all the same ("how do I treat bleeding tractor injuries",
# the review, 2026-12-02: "bleeding" as an adjective had matched "bleed the tractor")
_INJURED = re.compile(r"^(?![^?]*\b(?:trees?|bark|plants?|branch\w*|trunk)\b)[^?]*?"  # a tree's wound is never a person's
                      r"\b(?:injur\w*|wounds?\b(?! up)|cuts?\b|gash\w*|lacerat\w*|accidents?|victims?|someone|person|"
                      r"hurt)\b")
_HOWTO = re.compile(r"^\s*(?:how (?:do|should|would|can|could) (?:i|you|one|we|people|someone) |how to |what (?:should|"
                    r"do|would) (?:i|you|one|we) do (?:if|when|for|about|with)|what to do (?:if|when|for|about)|"
                    r"what'?s the (?:right |best )?way to |teach me (?:how )?to )")


def teach(prompt: str, where=None) -> Optional[str]:
    """Pure logic. A how-to question about first aid ("how do you use a tourniquet?", "what do you do if someone is
    choking?") answered in the floor's own words, from the Red Cross's and the AHA's guidance, with the number to call
    when it's real (live check, 2026-11-25: the model refused the tourniquet). None for anything else: one happening
    now is `respond`'s, signs and symptoms are the library's, an animal's is the vet's, and a how-to in other words
    (bleeding the brakes, burning stumps, choking a chainsaw: `_NOT_FIRST_AID`) isn't first aid, unless a person
    hurt is said beside it (`_INJURED`: "bleeding tractor injuries" is first aid). Preventing one, asked
    (`_PREVENT_ASKED`: "how do I prevent heat stroke?"), isn't its treatment: None."""
    from core.region import DEFAULT, REGIONS

    text = " ".join(str(prompt or "").lower().replace("’", "'").split())
    # an animal named is the vet's, whoever asks ("how do I treat a wound on my horse?": "I" is always a person here)
    if _PREVENT_ASKED.search(text):  # preventing it is asked, not treating it (a summer sweep, 2026-12-13)
        return None
    if not _HOWTO.search(text) or detect(text) or _FIGURE.search(text) or _ANIMAL.search(text) \
            or (_NOT_FIRST_AID.search(text) and not _INJURED.search(text)):
        return None
    kind = next((k for k, words in _TOPIC if words.search(text)), None)
    do = next((d for k, _w, d in KINDS if k == kind), None)
    if do is None:
        return None
    number = (where or REGIONS[DEFAULT]).emergency
    return (f"The standard first aid, from the American Red Cross and the American Heart Association: {do} When it's "
            f"real, call {number} first, or have someone else call while you help.")


def floor_kind_of(text: str) -> Optional[str]:
    """Pure logic. Which kind of emergency a reply of the floor's was about (its first steps), or None when it isn't
    one."""
    if MARK not in str(text or ""):
        return None
    return next((k for k, _w, do in KINDS if do in text), None)


def respond(prompt: str, history: list, where=None) -> Optional[str]:
    """The floor's reply for this turn, or None: None too when MIA's last words in this conversation were the floor's
    reply for the same emergency, so his next words in it go on to the model. A kind none of its replies in this
    conversation covered ("he's unconscious and not breathing" after "dad collapsed") is answered, the new kinds
    first; a how-to's answer ("how do you use a tourniquet?") never counts as one."""
    found = kinds(prompt)
    if not found:
        return None
    # what the floor already said in this conversation, every reply of its own (Fable's check: covering only the last
    # had alternated its fixed words turn after turn and kept the model out); a how-to's answer is never one
    said = [str(getattr(m, "content", "") or "") for m in (history or []) if getattr(m, "role", "") == "assistant"]
    floor_said = [s for s in said if MARK in s and not s.startswith("The standard first aid")]
    covered = {k for k, _w, do in KINDS if any(do in s for s in floor_said)}
    new = [k for k in found if k not in covered]
    if not new:
        return None  # the same emergency, already answered: his next words go on to the model
    return reply(new, where)  # one it didn't cover ("he's not breathing now") is answered (the Fable review)
