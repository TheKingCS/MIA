"""
core.animal_care
==================

The animals' care, first steps when one is off, and the usual numbers, in code (an animal sweep, 2026-12-02: each went
to the model). `care_rule` answers by what his words ask (`RULES`, each needing its animal and its subject, the
urgent first): a bloated goat or cow (a vet's emergency, said first), an egg-bound hen, a sneezing chicken, feather
loss, a goat, pig or rabbit off its feed, the normal temperatures (`TEMPS`), trimming goat hooves, goats' vaccines, a
cow in heat, a goat's pregnancy, bottle-feeding a kid, flies, what kills chickens at night, a pecked
bleeding hen, a snake in the coop, a dog after the animals, a goat fence, chickens and
ducks together, what chickens shouldn't eat, plants poisonous to goats, when to rotate a pasture, and mice or rats in the barn or coop.

First steps and usual figures, said as such and never a diagnosis: a sick animal's real answer is a vet's, and where
an hour matters the answer says so first. Read only.
"""

from __future__ import annotations

import re
from typing import Optional

from core.logger import get_logger

log = get_logger(__name__)

_VET = "If it isn't better within the day, or it's getting worse, call a vet."

# animal: its normal rectal temperature in F (the Merck Veterinary Manual's ranges; a "kid" is a goat only with a goat
# word said: `_CHILD`)
TEMPS = {
    "goat": (r"goats?", "101.5 to 103.5"),
    "sheep": (r"sheep|lambs?|ewes?", "100.9 to 103.8"),
    "cow": (r"cows?|cattle|calf|calves|heifers?|steers?", "98 to 102.4"),
    "pig": (r"pigs?|hogs?|piglets?|sows?", "101.6 to 103.6"),
    "rabbit": (r"rabbits?|bunn(?:y|ies)", "101.5 to 104"),
    "chicken": (r"chickens?|hens?|roosters?", "105 to 109.4"),
    "horse": (r"horses?|ponies|pony|mares?", "99 to 101.5"),
    "dog": (r"dogs?|pupp(?:y|ies)", "100.2 to 103.8"),
}
# "kid" with no goat word said is a child, never a goat (the review, 2026-12-02: "my kid won't get up" had got a goat's
# first aid, and a child's 102 F a goat's normal)
_CHILD = re.compile(r"\bkids?'?s?\b", re.I)
_GOAT_WORD = re.compile(r"\b(?:goats?|does|bucks?|nann(?:y|ies)|wethers?|kidding|bottle (?:kid|baby)|kid goats?)\b", re.I)

# (what his words ask, the answer), checked in order, the urgent first; each needs its animal and its subject
RULES = (
    # a whole-turn sweep, 2026-12-03: it went to the model
    # a fifteenth mixed sweep (2026-12-14): troubles said like things done ("I put ...", "I bought ...")
    # an eighteenth mixed sweep (2026-12-14): stock troubles said as they are, each went to the model
    # a seventy-sixth mixed day (2026-12-15): weather on the homestead, said as it happened
    (r"\bsnow\b[^?]*\b(?:too deep|so deep|piled up|drifted|deep)\b[^?]*\b(?:animals?|livestock|chickens?|hens|goats?|pigs?|rabbits?|cows?|cattle|sheep|horses?|dogs?|flock|herd)\b|\b(?:animals?|livestock|chickens?|hens|goats?|pigs?|rabbits?|cows?|cattle|sheep|horses?|dogs?|flock|herd)\b[^?]*\b(?:snowed in|in deep snow|stuck in (?:the )?snow|won'?t go out in the snow)\b",
     "Deep snow for the animals: shovel or plow paths from the barn to the water, the feeder and a small yard, "
     "because goats and sheep mostly won't wade through snow and will stay in. Give more hay than usual, as "
     "much as they'll clean up in hard cold, since digesting hay is how they keep warm, and check the water "
     "isn't frozen. Snow drifted against a fence makes a ramp they can walk over, and snow sliding off a roof "
     "can land on them at the door, so clear both. Chickens stay out in a snowy run if you put down straw or "
     "clear a patch. A barn roof that sags or creaks under snow: get the animals out and the roof cleared."),
    (r"\b(?:goats?|kids?|doe|wethers?)\b[^?]*\b(?:diarrhea|scours|runny (?:poop|droppings)|loose stools?)\b|"
     r"\b(?:diarrhea|scours)\b[^?]*\b(?:goats?|kids?|doe|wethers?)\b",
     "Diarrhea (scours) in a goat: check it's drinking, and its temperature (normal about 101.5 to 103.5 F); offer "
     "fresh water with electrolytes and good grass hay, and hold back grain and rich feed for a day or two. Usual "
     "causes: a sudden change of feed or too much grain, worms (check the eyelids: pale pink or white is barber pole "
     "worm, a vet's fecal count tells), or coccidia in kids. A kid with scours, blood in it, a fever, or one that's "
     "weak or stops eating: call the vet today, they dehydrate fast."),
    (r"\b(?:chickens?|hens?)\b[^?]*\beat(?:ing|s)? (?:their |the |her )?(?:own )?eggs\b|\begg[- ]eat\w*\b",
     "Hens eating eggs: find the cause and break the habit fast, it spreads. Collect eggs twice a day or more, add "
     "nest boxes (one per 4 or 5 hens) and keep them dark with deep bedding so eggs don't crack; check the shells "
     "are strong (oyster shell on the side); then put ceramic or golf-ball dummy eggs in the nests, or blow out an "
     "egg and fill it with mustard. Find the culprit by yolk on her beak, and if one hen keeps on, she may have to go."),
    (r"\bblood\b[^?]*\beggs?\b|\beggs?\b[^?]*\bblood\b",
     "Blood on the outside of an egg: usually a young pullet just starting to lay, or a big egg, a little tearing; "
     "it passes. Check the hen's vent for a wound or pecking, and keep an eye that others don't peck at red. Blood "
     "every day, or a hen straining or with a prolapse (pink tissue out of the vent): separate her and call a vet. A "
     "blood spot inside the egg is harmless; cut it out and eat the egg."),
    (r"\b(?:hens?|chickens?)\b[^?]*\b(?:bare|bald|featherless|naked) (?:bottom|butt|rear|vent|behind)\b",
     "A hen with a bare bottom: look closely in the dark with a light. Mites or lice around the vent (tiny crawling "
     "specks, eggs at the base of the feathers) are the usual cause: dust every bird and treat the coop, twice, a week "
     "apart. Other hens pecking it (red, raw skin) means separate her until it heals and cover it with an anti-peck "
     "spray. In fall it can be a molt, and it grows back."),
    (r"\bchicks?\b[^?]*\bpeck\w*\b[^?]*\b(?:each other|one another|another)\b|\bchicks?\b[^?]*\bpicking on\b",
     "Chicks pecking each other: usually too hot, too crowded, too bright, or bored. Raise the lamp or switch to a red "
     "bulb, give them more room (about half a square foot each at first, more as they grow), and give them something "
     "to do: a clump of sod, greens on a string, chick grit. Take out any with a wound until it heals (they go for "
     "red), and check their feed is chick starter, not layer feed."),
    (r"\b(?:goats?|sheep)'?s?\b[^?]*\b(?:hooves?|feet)\b[^?]*\b(?:overgrown|long|curling|need trimming)\b",
     "Overgrown hooves: trim them now and then every 4 to 8 weeks. With the goat tied or on a stand, lift the foot, "
     "clean it out, and pare the hoof wall level with the sole with hoof shears, a little at a time, from heel to toe. "
     "Stop when the sole looks pink: that's close to blood. Badly overgrown: take it back in two or three trims, a "
     "couple of weeks apart. Rough ground or rocks to climb on help keep them worn."),
    (r"\b(?:goats?|doe|nanny)\b[^?]*\bin (?:heat|season)\b",
     "A doe in heat: tail flagging, bleating, a red, swollen vulva and mounting, for 1 to 2 days about every 21 "
     "days, mostly in fall. If you want her bred, take her to the buck now (or the buck to her), and mark the date: "
     "kids come about 150 days later. If not, keep a buck well away; she'll come back in about three weeks."),
    (r"\b(?:cow|heifer)\b[^?]*\b(?:won'?t|doesn'?t|isn'?t|not) (?:let|letting)\b[^?]*\b(?:nurse|suckle|feed)\b|"
     r"\b(?:cow|heifer)\b[^?]*\b(?:rejecting|rejected|kicking) (?:her|the) calf\b",
     "A cow that won't let her calf nurse: get the calf colostrum within hours of birth, from her (milk her out "
     "if you can) or a bag of colostrum replacer, then keep them penned together. Tie her or put her in a head gate so "
     "the calf can suck, a few times a day, and rub the calf with her own milk or birth fluid. Check her udder for "
     "heat, hardness or sore teats, which make her kick. Still refusing after a day or two: bottle feed and call your "
     "vet."),
    (r"\b(?:goats?|sheep|cows?|cattle|pigs?|horses?)\b[^?]*\b(?:got out|keep getting out|escaped|keep escaping)\b",
     "Animals that keep getting out: walk the whole fence to find the spot (look for wool or hair, a low spot, a "
     "leaning post, a gate they lift). Goats: a woven field fence 4 ft or more with a hot wire at nose height inside, "
     "and gate latches they can't open. Check that they aren't hungry or bored, the usual reason they test it, and "
     "that nothing is chasing them in."),
    (r"\b(?:water )?(?:troughs?|tanks?|waterers?|buckets?)\b[^?]*\b(?:froze|frozen|freezing)\b",
     "A frozen trough: break the ice and give fresh water right away (a cow drinks 10 to 20 gallons a day, more when "
     "it's cold and the feed is dry). To keep it open: a tank heater or a floating de-icer on a GFCI outlet with the "
     "cord out of reach, a rubber tub (ice pops out), a bigger tank freezes slower, or a ball floating in it. Check it "
     "twice a day in a cold snap."),
    (r"\b(?:goats?|horses?)\b[^?]*\b(?:coughing|cough)\b",
     "A coughing goat or horse: take its temperature (goats 101.5 to 103.5 F, horses about 99 to 101). A cough with "
     "a fever, a runny nose, fast breathing or off its feed is pneumonia until shown otherwise: call the vet today. "
     "No fever: dusty hay (wet it or switch to cleaner), lungworm (a vet's fecal test), or a dusty, airless barn (open "
     "it up). Keep it apart from the others until you know."),
    (r"\brabbits?\b[^?]*\bfight\w*\b",
     "Rabbits fighting: separate them now, a bad fight tears ears and does real harm. Adult bucks always fight: house "
     "each alone. Does can live together only when spayed and bonded; two unspayed does fight over territory. Young "
     "rabbits get along until about 10 to 12 weeks old, then split them by sex. Check each for bites and wounds."),
    (r"\b(?:barn )?cats?\b[^?]*\bkeep(?:s)? having kittens\b",
     "Barn cats that keep having kittens: spay the females (and neuter the toms). Many areas have low-cost or "
     "free trap-neuter-return programs for barn and farm cats: ask your county's animal shelter. Spayed cats still "
     "hunt, live longer and fight less, and you won't have the litters to find homes for."),
    (r"\bchicks?\b[^?]*\b(?:dying|died|keep dying|are dead|keeps dying)\b",
     "Chicks dying: check the brooder first, most losses are warmth, water or pasty butt. Warmth: they should spread "
     "out under and around the heat, not pile up (cold) or crowd the edges panting (hot); about 95°F at chick level "
     "the first week, 5 less each week. Water: fresh and shallow with marbles in it so none drown, and dip each beak "
     "once. Pasty butt (droppings stuck over the vent): wipe it off with warm water. Bloody droppings are coccidiosis: "
     "amprolium in the water. More than a couple dying: call a vet or your county extension."),
    (r"\bhens?\b[^?]*\bbald\b|\bbald (?:backs?|spots?)\b[^?]*\bhens?\b",
     "Hens bald on the back and the back of the head after adding a rooster: that's mating, his feet and beak. Fit "
     "hen saddles on the worst ones, keep about 8 to 10 hens for each rooster, and take any hen with an open cut away "
     "from the flock until it heals (chickens peck at red). Bald with no rooster: a fall molt, or mites and lice "
     "(check under the feathers by the vent at night)."),
    (r"\bticks?\b[^?]*\b(?:on|in) (?:my|the|our|his|her) (?:dog|cat|puppy|kitten)\b",
     "A tick on your dog: grip it close to the skin with fine tweezers or a tick hook and pull straight out, steady, "
     "no twisting or burning; wash the spot and your hands. Keep it in a bag with the date. Watch the next few weeks "
     "for limping, fever, tiredness or not eating and tell the vet if they show, and ask about a tick preventive."),
    (r"\bchickens?\b[^?]*\b(?:won'?t|don'?t|refuse to) (?:go in|go into|roost in|use)\b",
     "Chickens that won't go into a new coop: shut them inside it for 2 or 3 days with food and water, so they learn "
     "it's home; after that they put themselves in at dusk. Until then, lift them in at dusk or lure them with "
     "scratch. A coop too bright inside, a roost too low or crowded, or mites (check under the roost at night with a "
     "white cloth) keep them out too."),
    (r"^(?![^?]*\b(?:sick|bleed\w*|bit|bitten|bite|hurt|injur\w*|limp\w*|vomit\w*|snake|poison\w*|ate|eating|dying|"
     r"dead|wound\w*|cut)\b)(?:[^?]*\b(?:best|good|right|which)\b[^?]*\b(?:dogs?|breed)\b[^?]*\b(?:homestead|farm|"
     r"livestock|guard\w*|protect\w*|"
     r"chickens?|goats?|sheep|herd\w*)\b|[^?]*\b(?:livestock guardian|guardian dog|farm dog)\b)",
     "A homestead dog by its job: to guard livestock from predators, a livestock guardian breed (Great Pyrenees, "
     "Anatolian Shepherd, Maremma, Akbash, Kangal) raised with the animals from a pup, which lives with them rather "
     "than in the house, and usually works in pairs; to move stock, a herding breed (Border Collie, Australian "
     "Shepherd, Australian Cattle Dog), which needs daily work and training; for an all-round farm dog and rats, a "
     "terrier or a steady working mix. Any of them is trained, fenced and kept from the chickens until it's proven."),
    (r"\b(?:bloat\w*)\b[^?]*\b(?:calf|calves|lambs?|kids?|baby goats?|bottle (?:kid|baby|calf|lamb)s?)\b|\b(?:calf|"
     r"calves|lambs?|kids?|baby goats?|bottle (?:kid|baby|calf|lamb)s?)\b[^?]*\bbloat\w*\b",
     "A bloated calf, lamb or kid on milk is a vet's emergency now: in a young one it's usually the milk stomach "
     "(abomasum), and the grown animal's oil drench doesn't fit it. Stop all milk until the vet's seen it, keep it "
     "warm and quiet, and call. Afterwards: smaller, more frequent feeds at the same warmth, and never cold milk or a "
     "big feed after a missed one."),
    (r"\b(?:bloat\w*)\b[^?]*\b(?:goats?|cows?|cattle|sheep|steer|heifer)\b|\b(?:goats?|cows?|cattle|sheep|calf|"
     r"steer|heifer)\b[^?]*\bbloat\w*\b",
     "Bloat can kill within hours: call a vet now. A tight, swollen left side, distress, kicking at the belly or "
     "grinding teeth are the signs. While you wait: keep the animal standing and walking, head uphill; for frothy bloat "
     "(after lush legumes or grain), a drench of about 100 ml of vegetable or mineral oil for a goat (about a pint for a "
     "cow) or a bloat product like poloxalene; never let it lie flat on its side. A vet passes a stomach tube for gas "
     "bloat, and keeps it from happening again: hay before pasture, legumes slowly."),
    (r"\begg[- ]?bound\b|\bstuck egg\b|\begg (?:is )?stuck\b",
     "An egg-bound hen (straining, tail pumping, standing like a penguin, no egg): soak her lower half in a warm water "
     "bath for 15 to 20 minutes, dry her and put her somewhere dark and quiet; a calcium dose (a crushed calcium tablet "
     "or liquid calcium) helps the muscles push, and a little lubricant at the vent. Never break the egg inside her. "
     "If it hasn't passed in a day, or the vent is prolapsed (tissue out), she needs a vet."),
    (r"\b(?:chickens?|hens?|roosters?|flock)\b[^?]*\b(?:sneez\w*|cough\w*|wheez\w*|rattl\w*|bubbl\w* eyes?|runny "
     r"nose|nasal discharge|swollen (?:face|eyes?))\b|\b(?:sneez\w*|cough\w*|wheez\w*)\b[^?]*\b(?:chickens?|hens?|"
     r"roosters?)\b",
     "A sneezing or wheezing chicken is most often a respiratory infection (mycoplasma, infectious bronchitis, coryza) "
     "or ammonia and dust from the coop. Separate her now, look for bubbles in the eyes, a swollen face or a smell, "
     "and fix the coop's air (more ventilation high up, fresh dry bedding). Many of these stay in a flock for life, so "
     "the state poultry lab or a vet can tell you which it is (cheap, often free), and don't sell birds or hatching "
     "eggs until you know. Sudden deaths, or a swollen or purple comb and wattles, can be bird flu: report it to the "
     "state veterinarian or USDA (1-866-536-7593) right away. " + _VET),
    # a sweep of homestead trouble, 2026-12-10: each went to the model
    (r"\b(?:chickens?|hens?|birds?|flock|others)\b[^?]*\bpeck\w*\b[^?]*\b(?:blood\w*|wound\w*|bleed\w*|raw|open)\b|"
     r"\b(?:blood\w*|bleed\w*|wound\w*)\b[^?]*\b(?:chickens?|hens?)?\b[^?]*\bpeck\w*\b",
     "A pecked, bleeding hen: take her out of the flock now and keep her apart until it heals, since chickens keep "
     "picking at anything red and can kill her. Rinse the wound with saline or clean water, then a wound spray made "
     "for poultry that colours it purple or blue so it doesn't look red to them. Then find why: too little room (about "
     "4 sq ft a bird inside, 10 in the run), boredom (things to scratch in, greens), too little protein, a bully, or "
     "mites. A deep wound, or one that smells or swells, is a vet's."),
    (r"\bsnakes?\b[^?]*\b(?:coop|hen ?house|nest(?:ing)? box\w*|chickens?|eggs?|barn)\b|\b(?:coop|nest(?:ing)? box\w*|"
     r"hen ?house)\b[^?]*\bsnakes?\b",
     "A snake in the coop is usually a rat snake after eggs or chicks, and most are harmless to people. Keep back "
     "about 6 ft and don't pick it up unless you're sure what it is; with a long-handled tool or a broom, steer it "
     "into a bin and carry it well away, or call your state's wildlife agency or a local snake removal service, "
     "especially if it could be a venomous kind where you live. Then: collect eggs every day, and close gaps "
     "bigger than 1/4 in with hardware cloth. If someone is bitten, call your emergency number and keep them still."),
    (r"\bdogs?\b[^?]*\b(?:chas\w*|attack\w*|kill\w*|bit\w*|after|running)\b[^?]*\b(?:goats?|sheep|chickens?|hens?|"
     r"cows?|cattle|calves|livestock|animals|ducks?|pigs?)\b",
     "A dog after your animals: get them in or behind a fence now, and if one is hurt, a vet. If it's a neighbour's "
     "dog, tell them and write down each time it happens; if it keeps on, or you don't know whose it is, call animal "
     "control. Most states make the dog's owner pay for livestock it hurts, and each state has its own law on what "
     "you may do to protect them: ask animal control or the county extension office what yours says. A fence with "
     "a hot wire low on the outside, or a guardian animal, stops most dogs."),
    (r"\b(?:chickens?|hens?|roosters?|flock)\b[^?]*\b(?:losing|lost|missing|pulling|pecking (?:out )?)\s*(?:their |her |his )?"
     r"feathers?\b|\bfeathers?\b[^?]*\b(?:falling out|missing|bald)\b[^?]*\b(?:chickens?|hens?)\b|\bbald (?:spots?|backs?)\b"
     r"[^?]*\b(?:chickens?|hens?)\b",
     "Feather loss, by what it looks like: all over in late summer or fall, the molt (8 to 12 weeks; more protein, "
     "about 18 to 20%, helps); bare backs and the backs of heads, a rooster mating (a hen saddle fixes it); around the "
     "vent and under the wings with crawling specks or eggs at the feather base, mites or lice (dust the birds and the "
     "coop); pecked patches with blood, boredom or crowding (more space, things to scratch in, and pull a bleeding "
     "bird out: chickens pick at red)."),
    (r"^(?![^?]*\b(?:baby|babies|newborn|bottle)\b)[^?]*?\bgoats?\b[^?]*\b(?:not eating|won'?t eat|stopped eating|off (?:its |her |his )?feed|lethargic|down|"
     r"won'?t get up)\b",
     "A goat off its feed is serious: goats hide being sick. Take its temperature (normal 101.5 to 103.5 F): over 104 "
     "is a fever, under 100 is worse. Then: a swollen left side (bloat), no cud or no gut sounds, pale eyelids (barber "
     "pole worms: check them on the FAMACHA chart), anything it got into (grain, a poisonous plant), and kidding or "
     "milk fever in a doe. Offer fresh water and good hay, nothing rich. A goat down or not eating for a day needs a "
     "vet that day."),
    (r"\b(?:pigs?|hogs?|piglets?|sows?)\b[^?]*\b(?:not eating|won'?t eat|stopped eating|off (?:its |her |his )?feed|"
     r"lethargic|won'?t get up)\b",
     "A pig off its feed: take its temperature (normal about 101.5 to 103 F), and check its water first (a pig without "
     "water stops eating, and salt poisoning follows), then heat (shade and a wallow over about 80 F), its droppings "
     "(hard, or scours), coughing, skin color, and a sow near farrowing. A pig that won't get up, or with a high "
     "fever, needs a vet that day."),
    # a rabbit's head tilt (wry neck) and sneezing are core/animal_facts' own rows, never the general sick rabbit
    # answer (sweep 143): looked up there when asked, so each answer stays in one place
    (r"\b(?:rabbits?|bunn(?:y|ies))\b[^?]*\b(?:head tilt|tilted head|head is tilted|wry neck)\b",
     ("animal_facts", "wry neck in rabbits")),
    (r"\b(?:rabbits?|bunn(?:y|ies))\b[^?]*\bsneez\w*\b", ("animal_facts", "the rabbit is sneezing")),
    (r"\b(?:rabbits?|bunn(?:y|ies))\b[^?]*\b(?:sick|not eating|won'?t eat|stopped eating|no (?:poops?|droppings)|"
     r"lethargic|head tilt|snot|sneez\w*|diarrh\w*)\b|\b(?:sick|ill)\b[^?]*\b(?:rabbits?|bunn(?:y|ies))\b",
     "A rabbit that stops eating or pooping for 12 hours is an emergency (gut stasis): a vet today, and meanwhile hay, "
     "water and gentle belly massage, never anything sugary. Other signs to act on: a runny nose and sneezing "
     "(snuffles: separate it), a head tilt, diarrhea or a soiled bottom, sitting hunched and still, grinding teeth. "
     "Check its teeth: overgrown teeth stop many from eating."),
    (r"\b(?:normal|healthy|regular)\b[^?]*\btemp(?:erature)?\b|\btemp(?:erature)?\b[^?]*\b(?:normal|should be)\b", None),
    (r"\b(?:trim\w*|cut\w*)\b[^?]*\b(?:goats?'?s?|sheep'?s?) ?(?:hoo(?:f|ves)|feet)\b|\bhoo(?:f|ves)\b[^?]*\b(?:goats?|"
     r"sheep)\b[^?]*\b(?:trim\w*|how often)\b|\b(?:goats?|sheep)\b[^?]*\bhoo(?:f|ves)\b[^?]*\btrim\w*\b",
     "Trim goat hooves every 4 to 8 weeks (soft, wet ground grows them faster). With hoof shears, clean out the dirt, "
     "cut the overgrown outer wall down level with the sole, trim the heel so the hoof sits flat and parallel to the "
     "hairline, and stop when the sole turns pink (blood is next). A little blood: pressure and blood stop powder. "
     "A smell or rot between the toes is foot rot or scald: a zinc or copper soak, and separate the goat."),
    (r"\bvaccin\w*\b[^?]*\b(?:goats?|kids?|sheep)\b|\b(?:goats?|sheep)\b[^?]*\bvaccin\w*\b|\bcd ?& ?t\b|\bcdt\b",
     "Goats' and sheep's one standard vaccine is CD&T (overeating disease and tetanus): grown ones once a year, does and ewes about 4 weeks "
     "before kidding so the kids get it in the colostrum, and kids at about 4 to 6 weeks with a booster 3 to 4 weeks "
     "later. Keep tetanus antitoxin on hand for disbudding and banding. Rabies, pneumonia and CLA vaccines are by "
     "region and herd: ask a vet who knows goats."),
    (r"\b(?:cows?|heifers?|cattle)\b[^?]*\bin heat\b|\bheat\b[^?]*\b(?:cows?|heifers?)\b",
     "A cow in heat: the sure sign is standing still while others mount her (standing heat, about 12 to 18 hours); "
     "before it, she's restless, bawling, mounting others, with clear stringy mucus and a swollen, red vulva. Heats "
     "come about every 21 days. Bred by AI about 12 hours after standing heat starts (the AM-PM rule); with a bull, he "
     "knows. A little blood a day or two after means the heat has passed."),
    (r"\b(?:tell|know|check|test|sure)\b[^?]*\b(?:goats?|does?|nann(?:y|ies))\b[^?]*\bpregnan\w*\b|\bpregnan\w*\b[^?]*\b(?:goats?|"
     r"does?)\b",
     "Is a doe pregnant: she doesn't come back into heat 18 to 21 days after breeding (the first hint, not proof); a "
     "blood test (like BioPRYN, mailed to a lab) is reliable from about 30 days after breeding; a vet's ultrasound from "
     "about 30 to 45 days. A tight belly on the right side and a filling udder come in the last month or two. She's "
     "due about 150 days after breeding."),
    (r"\b(?:bottle[- ]?feed\w*|bottle[- ]?rais\w*)\b[^?]*\blambs?\b|\b(?:how much|how often)\b[^?]*\bmilk\b[^?]*\blambs?\b",
     "Bottle-feeding a lamb: colostrum first, within the first hours (about 10% of its weight in the first day, split "
     "into 3 or 4 feeds). Then a lamb milk replacer (richer than kid or calf replacer; cow's milk alone is too thin), "
     "warmed to about 100 F: about 2 to 4 oz 4 or 5 times a day at first, working up to about 16 oz 3 or 4 times a day "
     "by 3 or 4 weeks, never more than about 20% of its weight a day. Never overfeed (bloat and scours come from too "
     "much at once); hay, creep feed and water from the first week, weaned at about 8 weeks."),
    (r"\b(?:bottle[- ]?feed\w*|bottle[- ]?rais\w*)\b[^?]*\b(?:goats?|kids?)\b|\b(?:how much|how often)\b[^?]*\bmilk\b"
     r"[^?]*\b(?:baby goats?|goat kids?|kids?|bottle (?:kid|baby))\b",
     "Bottle-feeding a kid: colostrum first, within the first hours (about 10% of its weight in the first day: about 8 "
     "to 16 oz split into 3 or 4 feeds for a newborn). Then goat milk, or whole cow's milk, or a kid milk replacer "
     "(not a calf replacer), warmed to about 100 F: about 10 to 20% of its weight a day, starting with 3 to 4 oz 4 or 5 "
     "times a day and working up to about 16 to 20 oz 3 times a day by 3 or 4 weeks. Never overfeed (bloat and scours "
     "come from too much at once); hay and water from the first week, weaned at about 8 to 12 weeks."),
    (r"\b(?:flies|fly)\b[^?]*\b(?:animals?|goats?|cows?|cattle|horses?|chickens?|barn|coop|livestock|pigs?)\b",
     "Flies, by their source: clean the manure and wet bedding out at least weekly (that's where they breed), fly "
     "predators (tiny wasps, released monthly from spring), sticky traps and jug traps, fans in the barn, and a "
     "feed-through larvicide for cattle or horses. On the animals, only a spray or pour-on labeled for that species "
     "(a cattle product can be wrong for goats), and never on dairy animals without checking the milk withdrawal."),
    # a named predator (a hundred-and-seventy-fourth mixed sweep, 2026-12-18: "a raccoon killed two of my hens" went to
    # the model)
    (r"\b(?:what|who|something|an? animal|a predator|(?:an?|the) (?:raccoon|coon|fox|possum|opossum|weasel|mink|skunk|"
     r"hawk|owl|coyote|snake|rat|bobcat|dog)s?)\b[^?]*\b(?:kill\w*|ate|eating|taking|getting|got)\b[^?]*\b(?:chickens?|"
     r"hens?|birds?|ducks?)\b",
     "Reading what got the birds: head gone and the body left inside the run, a raccoon (they reach through wire) or "
     "an owl; many killed with bites at the neck and little eaten, a weasel or mink (they get in through a 1 inch gap) "
     "or a dog; one bird gone with a few feathers, a fox (dawn and dusk), a coyote or a hawk (by day); eggs gone with "
     "shells left, a raccoon, a skunk or a rat. The cure for most is the same: lock the coop at dusk and 1/2 in "
     "hardware cloth, never chicken wire, buried or aproned a foot out."),
    (r"\b(?:how (?:high|tall)|what (?:kind|type|size))\b[^?]*\bfenc\w*\b[^?]*\bgoats?\b|\bgoats?\b[^?]*\bfenc\w*\b[^?]*"
     r"\b(?:how (?:high|tall)|height)\b|\bgoat fenc\w*\b",
     "A goat fence: at least 4 ft, 5 ft for bucks and jumpers, of woven wire with 4 by 4 in openings (horned goats "
     "catch their heads in bigger squares) or cattle panels, tight, with a strand of electric inside about a foot off "
     "the ground at nose height to keep them off it. Gates latched goat-proof; nothing near the fence to climb on."),
    (r"\b(?:chickens?|hens?)\b[^?]*\b(?:and|with)\b[^?]*\bducks?\b[^?]*\b(?:live|together|share|same|coop)\b|\bducks?\b"
     r"[^?]*\b(?:and|with)\b[^?]*\b(?:chickens?|hens?)\b[^?]*\b(?:live|together|share|same|coop)\b",
     "Chickens and ducks can live together with a few changes: ducks sleep on the floor (give them a corner away from "
     "the roosts) and make everything wet, so a dry floor and separate water helps; keep drakes away from hens (they "
     "can injure or drown them); ducks need water deep enough to dip their whole heads; and a feed for both (an "
     "all-flock feed with oyster shell on the side, with niacin for ducklings)."),
    (r"\b(?:can'?t|cannot|shouldn'?t|should not|never|not)\b[^?]*\b(?:chickens?|hens?)\b[^?]*\beat\b|\b(?:poison\w*|toxic|bad)"
     r"\b[^?]*\b(?:for|to) (?:chickens?|hens?)\b|\bwhat (?:can'?t|shouldn'?t) (?:chickens?|hens?) eat\b",
     "Keep from chickens: avocado skin and pit, raw or dried beans (cook them first), green potato skins and peels, "
     "chocolate, coffee grounds, moldy or spoiled food, very salty food, rhubarb leaves, onions in quantity, and "
     "anything with alcohol. Most kitchen scraps are fine in moderation, under about a tenth of their diet, so they "
     "still eat their layer feed."),
    (r"\b(?:poison\w*|toxic|deadly|bad)\b[^?]*\b(?:plants?|trees?|shrubs?|weeds?|leaves)\b[^?]*\b(?:goats?|sheep)\b|\b(?:goats?|"
     r"sheep)\b[^?]*\b(?:poison\w*|toxic)\b[^?]*\b(?:plants?|trees?|shrubs?|weeds?)\b|\b(?:plants?|trees?|weeds?)\b[^?]*\b(?:poison\w*|toxic)\b[^?]*\b(?:goats?|sheep)\b",
     "Plants poisonous to goats, the worst first: azalea and rhododendron, mountain laurel, yew (a few mouthfuls "
     "kill), oleander, wilted wild cherry leaves (cyanide), lily of the valley, water and poison hemlock, nightshades, "
     "milkweed and bracken fern. Walk the fence lines and pull them before the goats go in, and never toss landscaping "
     "clippings over the fence. A goat that ate one: call a vet now; for azalea or rhododendron, the vet may give "
     "activated charcoal."),
    # a whole-turn sweep, 2026-12-03: these went to the model
    (r"\b(?:mice|mouse|rats?|rodents?)\b[^?]*\b(?:barn|coop|hen ?house|chicken house|feed room|feed shed|stalls?|"
     r"run)\b|\b(?:barn|coop|hen ?house|feed room)\b[^?]*\b(?:mice|mouse|rats?|rodents?)\b",
     "Mice or rats in the barn or coop: take the food away first: feed in metal cans with tight lids, spilled feed "
     "swept up, and the feeder taken in or hung at night. Hardware cloth (never chicken wire) on gaps, buried a foot "
     "or skirted out round the run; a concrete or wire-lined floor if they're tunneling. Snap traps in a box or "
     "tunnel the hens and barn cats can't reach, baited with peanut butter, along the walls. Skip poison: a poisoned "
     "rat is eaten by the chickens, the cats, the dog and the owls. A good barn cat or a terrier helps; rats in a coop "
     "will kill chicks and eat eggs, so close it at night."),
    # a whole-turn sweep, 2026-12-03: "when do I need to rotate my pasture?" went to the model
    (r"\b(?:rotat\w*|move|moving)\b[^?]*\b(?:pastures?|paddocks?|grass)\b|\b(?:pastures?|paddocks?)\b[^?]*\b(?:rest\w*|"
     r"rotat\w*|recover\w*)\b",
     "Move them by the grass, not the calendar: take half, leave half. Move the animals on when they've grazed it "
     "down to about 3 to 4 inches (never into the ground: that's when worms and bare dirt start), and bring them back "
     "only when it's regrown to about 8 inches, which is usually 30 to 45 days of rest in fast spring growth and 60 "
     "or more in a dry summer or the fall. Goats and sheep need that long rest most: most worm larvae on the grass "
     "die off in it. More, smaller paddocks moved more often grow more grass than one big field."),
)


def _temp(said: str) -> Optional[str]:
    """Pure logic. The normal temperature of the animal his words name (`TEMPS`), or None."""
    for name, (pattern, normal) in TEMPS.items():
        if re.search(rf"\b(?:{pattern})\b", said, re.I):
            return (f"A {name}'s normal temperature is about {normal} F, taken rectally with a digital thermometer (a "
                    "minute in, lubricated). A degree or more over or under that, with the animal off its feed or "
                    "dull, is worth a vet's call.")
    return None


def care_rule(context, words: str = "") -> Optional[str]:
    """Pure logic. The first steps or usual figure his words ask about (`RULES`; a normal temperature by the animal,
    `TEMPS`), or None; None too for a "kid" with no goat word said (`_CHILD`: a child). A rabbit's head tilt and
    sneezing are core/animal_facts' answers, looked up there (a `("animal_facts", words)` row, sweep 143)."""
    said = str(words or "")
    if _CHILD.search(said) and not _GOAT_WORD.search(said):
        return None  # a child's, never a goat's
    for pattern, answer in RULES:
        if re.search(pattern, said, re.I):
            if answer is None:
                found = _temp(said)
                if found:
                    return found
                continue
            if isinstance(answer, tuple):
                from core import animal_facts  # an answer the rabbit table owns (sweep 143)

                return animal_facts.say(context, answer[1])
            return answer
    return None


def register_animal_care_actions(registry) -> None:
    """Registers animal_care (the Flock app's): read only, his own words."""
    from core.assistant_actions import AssistantAction

    registry.register(AssistantAction(
        name="animal_care", domain="flock",
        description="First steps and usual figures for the animals' care: bloat (a vet now), an egg-bound hen, a "
                    "sneezing chicken, feather loss, an animal off its feed, normal temperatures, goat hooves and "
                    "vaccines, a cow in heat, a goat's pregnancy, bottle-feeding a kid, flies, predators, a goat fence, "
                    "chickens with ducks, what chickens and goats shouldn't eat.",
        parameters={"type": "object", "properties": {"question": {"type": "string", "description": "his words"}},
                    "required": []},
        handler=lambda c, a: care_rule(c, str(a.get("question") or "")) or (
            "Which animal, and what's going on? For a sick animal that's getting worse, call a vet."),
        prompt_arg="question", trigger_phrases=("egg bound", "goat is bloated", "hoof trim")))
