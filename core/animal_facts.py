"""
core.animal_facts
===================

The livestock facts a homesteader asks every season, in code (a sweep of animal care, 2026-12-01: each went to the
model, and "how old do pullets start laying?" had reached "why aren't my hens laying?"). Typical figures from
land-grant extension guides, said as typical. A predator sweep (2026-12-12) put `PREDATORS` first: a guardian dog
introduced, a donkey or llama guarding, coyotes, hardware cloth, a coop's apron, predator lights, a groundhog
trapped, shooting a coyote (each state's law), stray dogs, mountain lions, owls (protected), electric poultry netting,
skunks (`_RABIES`), squirrels and cats in the garden, a fox den, kids and lambs, feral pigs. A horse sweep (2026-12-12) added `HORSES`, checked before `STOCK`: the
yearly cost (US figures), hooves and thrush, colic and laminitis (call the vet now), worming, vaccines, teeth, poisonous
plants, shelter, stalls and bedding, handling, tack, vital signs, body condition, a new horse, trailers, Coggins and
strangles. The same sweep day (a poultry sweep) added `FOWL`, after `HORSES`: duck and goose breeds, chicken feed and
niacin for ducks, telling drakes, cold, guard geese, geese's and quail's laying, turkeys' butcher age, heritage
turkeys and their space, guineas, pheasants, peafowl, clipping a duck's wing. A rabbit sweep added `RABBITS`, after
`FOWL`: feed amounts, hay only, winter, kits' eyes, the nest box's day, false pregnancy, snuffles, ear mites,
RHDV2 (reportable), coccidiosis, sore hocks, nails, manure, pasture, angoras, chickens, a pregnant doe. The rest:

- **Gestation** (`GESTATION`): each animal's days carrying, and with a breeding date said ("she was bred on March
  3", "bred 3/14") the due date and the days left (`due_date`).
- **Breeding age** (`BREED_AGE`): when a female is first bred, by age and size.
- **Litters** (`LITTER`): the young a birth usually brings.
- **Lifespans** (`LIFESPAN`): how long each lives, and its productive years.
- **Hens and a rooster** (`HENS_PER_ROOSTER`) and **when pullets lay** (`POINT_OF_LAY`).
- **Weaning, weights and space** (`WEANING`, `WEIGHT`, `SPACE`: the young named for its animal, "a calf", "piglets"),
  **a pig's feed** (`PIG_FEED`), **a hen's feed** (`HEN_FEED`; for a number of hens or his own flock, `feed_for`, in pounds and 50 lb bags), **the hens' water in a freeze** (`WATER_FROZEN`), **hens without food or water** (`HENS_WITHOUT`), **whether eggs are still good** (`EGGS_GOOD`), **a swarm of bees** (`BEES_SWARM`), **when to order chicks**
  (`ORDER_CHICKS`), **bees through winter** (`BEES_WINTER`), **the herd's care** (`STOCK`, `stock_answer`: a birth, milking, mastitis and its test, drying off, a milking machine
and a milk stand (a dairy sweep, 2026-12-12), disbudding, worms, milk fever, pigs, sheep, rabbits, ducks, turkeys; and a small stock sweep 2026-12-11, first: feeding rabbits, ducks, turkeys, quail and geese, sexing rabbits and ducks, GI stasis, rabbits in the heat, a colony, meat breeds, ducks in winter and the best layers, a limp, angel wing, heat lamps for waterfowl and poults, turkeys laying, blackhead, quail space, guineas, guard geese and predators), **the flock's everyday care** (`HENS`, `hen_answer`, a chicken sweep 2026-12-11: what they eat and scraps, bumblefoot, egg eating, heat lamps, the heat, new birds, chicks outside and sexed, candling, incubating, a rooster, washing eggs (and dirty eggs, farm eggs in the fridge, an egg sweep 2026-12-13, with pale and double yolks and fertile eggs), winter light, pasty butt, grit, oyster shell, clipping a wing), **keeping bees** (`BEES`, `bee_answer`; `BEES_TWO` first, a bee sweep three 2026-12-12: capped honey, moisture,
bottling, creamed honey, inspections, the smoker, a laying worker, swarm signs, a mite wash, oxalic acid, wax moths,
fondant and winter feeding, supers, an excluder, robbing, stings, combining, siting, a waterer; starting, mites and a mite count, a queenless hive, syrup, honey without an extractor, wax, plants, how far they fly, hives an acre, bears, the hive's kind, a split), **the fryers does raise a year** (`rabbits_a_year`), **how long a goat milks** (`GOAT_MILKING`), **the coop's cleaning** (`COOP_CLEANING`) and **worming goats by need**
  (`WORMING`: FAMACHA and a fecal egg count, never the calendar), the same evening.
- **Which animal to get** (`PROFILE`, `compare`, `START_WITH`): what each gives, starting and a year's feed (said
  through core/region.money), the daily work, the room and the catch, side by side in the order he named them; and
  the order to start in.

- **What an animal can eat** (`CAN_EAT`, `can_eat`, a livestock sweep 2026-12-10): potato peels, tomato plants,
  avocado, chocolate, grapes, onions, wilted cherry leaves, rhododendron and yew, bread, raw beans, apples, moldy food
  and rhubarb, each animal named given its own verdict; a food not in the table is the model's (`_FOOD_ASKED`), never
  a gestation or feed figure; and **a broody hen** (`BROODY`): telling, hatching and breaking.
- **Dogs and cats** (`PETS`, `pet_answer`, a pet sweep 2026-12-10): poisonings (chocolate, xylitol, grapes, people's
  pills, antifreeze, rat poison) and porcupine quills sent to the vet now, never a person's emergency number; cooked
  bones, limping, a cat throwing up, ears, fleas, ticks, feeding, worming, baths, grass, nails, milk for cats, the
  litter box, the cold, a dog chasing chickens, a puppy's shots and house training.
  A third pet sweep (2026-12-13) adds `PETS_THREE`: training, a cat meeting a dog, the litter box, ticks,
  peanut butter, vet visits, scooting, dog smell, a bored cat, leaving a dog alone.
  A hundred-and-twenty-seventh mixed sweep (2026-12-17) adds `PETS_FOUR`: a dog not eating, throwing up, digging,
  shaking, skunked, or that bit someone (the person first), and `PETS_FIRST`, a barn cat that keeps disappearing.
  Then everyday care (`PETS_HOW`, a second pet sweep 2026-12-11, after the emergencies): feeding a puppy and a cat,
  crate training, the leash, jumping, come, night barking, ears, teeth, toxic foods, signs of sickness, exercise,
  introductions, warm and cool, digging, socializing, spaying, shots, a kitten's litter, scratching, barn cats,
  poisonous plants, pills, dog years, a livestock guardian dog and a cat's nails (the dog's row hears only dogs).
  A forty-first mixed sweep (2026-12-15) put at `BEES_FOUR`'s head runny honey, bubbles in honey, a weak hive, bees
  that left, bees clustering outside, a starving hive, a hive too heavy to lift and honeybees in a wall; each needs a
  bee word, since `bee_answer` runs before the herd and the hens.

`say(context, words)` answers whichever his words ask, for the animal they name; asked of one it doesn't have, it
says which it knows. Read only.
"""

from __future__ import annotations

import math
import re
from datetime import date, timedelta
from typing import Optional

from core.logger import get_logger

log = get_logger(__name__)

# animal: (the words that name it, days carrying (typical, low, high), a note)
GESTATION = {
    "goat": (r"goats?|does?|nann(?:y|ies)", (150, 145, 155), "kids usually come in pairs; twins and triplets are common"),
    "sheep": (r"sheep|ewes?", (147, 142, 152), ""),
    "pig": (r"pigs?|sows?|gilts?|hogs?", (114, 112, 116), "three months, three weeks and three days"),
    "rabbit": (r"rabbits?|bunn(?:y|ies)", (31, 28, 33), "put the nest box in at day 27 or 28"),
    "cow": (r"cows?|heifers?|cattle", (283, 279, 292), "about nine months"),
    "horse": (r"horses?|mares?", (340, 320, 370), "about eleven months"),
    "dog": (r"dogs?|bitch(?:es)?", (63, 58, 68), ""),
    "cat": (r"cats?|queens?", (65, 63, 67), ""),
}
# animal: when a female is first bred
BREED_AGE = {
    "goat": "at 8 to 10 months, once she's about 60 to 70% of her adult weight (about 80 lb for a standard dairy doe); "
            "a Nigerian Dwarf about 7 to 8 months",
    "sheep": "at 7 to 9 months, at about two-thirds of adult weight",
    "pig": "at about 7 to 8 months and 250 to 300 lb (a gilt), on her second or third heat",
    "rabbit": "at 5 to 6 months for a medium meat doe (New Zealand, Californian), 8 to 9 for giant breeds; a buck a "
              "month later",
    "cow": "at about 15 months (a heifer), at 60 to 65% of her adult weight, to calve at about two years",
    "horse": "at 3 years or older",
}
LITTER = {
    "goat": "1 to 3 kids, twins most often (a doeling's first freshening often a single)",
    "sheep": "1 or 2 lambs",
    "pig": "8 to 12 piglets, a gilt's first litter smaller",
    "rabbit": "6 to 10 kits, a meat doe raising about 6 to 8",
    "cow": "1 calf (twins about 1 in 100)",
    "dog": "5 to 6 puppies, by breed",
    "cat": "3 to 5 kittens",
}
LIFESPAN = {
    "chicken": (r"chickens?|hens?|roosters?", "5 to 10 years; a hen lays best her first 2 years and slows each year"),
    "duck": (r"ducks?", "8 to 12 years; laying slows after 3 or 4"),
    "goat": (r"goats?", "12 to 15 years; a doe kids well to about 8 to 10"),
    "sheep": (r"sheep|ewes?", "10 to 12 years; most ewes are culled by 6 to 8"),
    "pig": (r"pigs?|hogs?|sows?", "15 to 20 years as a pet; a breeding sow is usually kept 4 to 6 years"),
    "rabbit": (r"rabbits?", "8 to 12 years as a pet; a meat breeding doe is kept about 3 to 4 years"),
    "cow": (r"cows?|cattle", "about 20 years; a dairy cow is usually milked 5 to 6 lactations"),
    "horse": (r"horses?", "25 to 30 years"),
    "turkey": (r"turkeys?", "heritage birds 5 to 10 years; broad-breasted ones are raised for meat"),
    "goose": (r"geese|goose", "15 to 20 years"),
}
HENS_PER_ROOSTER = ("About 8 to 12 hens to a rooster for fertile eggs (10 is the usual), fewer for heavy breeds and "
                    "more for light, active ones. Too few hens and he wears their backs bare (a hen saddle helps). No "
                    "rooster is needed for eggs, only to hatch chicks.")
POINT_OF_LAY = ("Pullets start laying at about 18 to 28 weeks: sex-links and Leghorns near 18, heavy breeds like "
                "Orpingtons and Brahmas near 24 to 28. Shortening days in fall can hold off a late pullet until "
                "spring. The first eggs are small; a red, swollen comb and squatting when you reach down mean it's "
                "close. Switch to layer feed and set out oyster shell then, not before.")

# the rest of a sweep of animal care (2026-12-01, the same evening): weaning, a weight, the space, a pig's feed, the
# coop's cleaning and worming goats
WEANING = {
    "goat": "at 8 to 12 weeks, once a kid eats hay and grain well and weighs about two and a half times its birth "
            "weight",
    "sheep": "at 60 to 90 days",
    "pig": "at 6 to 8 weeks on a homestead (3 to 4 in confinement), at about 25 to 40 lb",
    "rabbit": "at 6 to 8 weeks; meat kits go to the grow-out pen then",
    "cow": "at 6 to 8 months on its mother (a beef calf), or off milk at about 8 weeks (a dairy calf)",
}
WEIGHT = {
    "goat": "a standard dairy doe about 130 to 150 lb and a buck 170 to 200; a Nigerian Dwarf about 60 to 75 lb; a "
            "Boer doe 190 to 230 and a buck 240 to 300",
    "sheep": "a ewe about 120 to 200 lb and a ram 160 to 300, by breed",
    "pig": "about 250 to 280 lb at butcher weight (about 6 months); a grown sow 400 to 600",
    "rabbit": "a New Zealand or Californian about 9 to 12 lb grown; a fryer about 5 lb live at 10 to 12 weeks",
    "cow": "a Jersey about 900 lb; a beef cow 1,100 to 1,400; a steer at butcher weight about 1,150",
    "chicken": "a laying hen about 4 to 6 lb, a heavy breed 7 to 8; a Cornish Cross about 6 to 8 lb live at 8 weeks",
}
SPACE = {
    "rabbit": "a cage or hutch of about 30 by 36 inches for a medium doe (about 7.5 square feet; 1 square foot of floor "
              "a pound of rabbit is the usual rule), 18 inches tall, and room to run each day if you can",
    "chicken": "4 square feet a bird in the coop and 10 in the run; 8 to 10 inches of roost each; a nest box per 4 "
               "hens",
    "goat": "about 15 to 20 square feet a goat in the shelter and 200 or more outside, behind a 4 to 5 foot fence",
    "pig": "about 50 square feet a pig in a pen with shelter, or rotated through pasture with electric fence",
    "sheep": "about 15 to 20 square feet a ewe in the barn",
    "duck": "about 4 to 6 square feet a duck inside and 10 to 15 outside, with water to dunk their heads",
}
PIG_FEED = ("A growing pig eats about 4 to 7 lb of feed a day (about 3% of its weight while young, less as it grows): "
            "about 725 lb from a 40 lb feeder pig to a 250 to 280 lb butcher weight over about 4 months, a 16 to 18% "
            "grower ration then a 14 to 16% finisher. Kitchen and garden scraps can stand in for some, never meat "
            "scraps (many states ban feeding them).")
HEN_FEED = ("A laying hen eats about 1/4 lb (4 oz) of layer feed a day, about 7 to 8 lb a month and 90 lb a year, more "
            "in cold weather and less when she free-ranges; 12 hens go through a 50 lb bag in about 2 1/2 weeks. Layer "
            "feed at 16% protein, oyster shell on the side, and grit when they eat more than feed.")
HEN_FEED_LB_DAY = 0.25  # a laying hen's layer feed a day (HEN_FEED)
FEED_BAG_LB = 50


def _bags(x: float) -> str:
    """Pure logic. 50 lb bags, rounded up to the half (60 lb is 1 1/2 bags, never "one": the review): "half a 50 lb
    bag", "one 50 lb bag", "1 1/2 bags of 50 lb"."""
    halves = max(1, math.ceil(x * 2 - 1e-9))
    if halves <= 2:
        return "half a 50 lb bag" if halves == 1 else "one 50 lb bag"
    whole, half = divmod(halves, 2)
    return f"{whole}{' 1/2' if half else ''} bags of 50 lb"


def _my_hens(context) -> int:
    """His hens across his flocks (core/flock.py), 0 when none are in."""
    book = getattr(context, "flock", None)
    try:
        return sum(int(getattr(f, "hens", 0) or 0) for f in (getattr(book, "flocks", []) or [])) if book else 0
    except (TypeError, ValueError):
        return 0


def feed_for(said: str) -> Optional[str]:
    """Pure logic. For "how much feed do 10 chickens eat a month?": the layer feed for the number of hens his words
    name (HEN_FEED_LB_DAY a hen a day), in pounds (the half kept) and 50 lb bags rounded up, how long a bag lasts
    ("less than a day" for a big flock); None when no number is said (one hen's figure is then said). A number of
    pigs is core/homestead_estimates.pig_plan's."""
    found = re.search(r"\b(\d{1,3}) (?:laying )?(?:chickens|hens|layers|birds)\b", said, re.I)
    if found is None or int(found.group(1)) < 2:
        return None
    n = int(found.group(1))
    day = n * HEN_FEED_LB_DAY
    month, year = day * 30, day * 365
    lasts = FEED_BAG_LB / day
    lasts = f"about {lasts:.0f} days" if lasts >= 1.5 else "about a day" if lasts >= 0.75 else (
        f"less than a day ({day / FEED_BAG_LB:.1f} bags a day)")
    return (f"For {n} laying hens: about {day:g} lb of layer feed a day, {_lb(month)} lb a month (about "
            f"{_bags(month / FEED_BAG_LB)}) and {year:,.0f} lb a year; a 50 lb bag lasts them {lasts}. More in cold "
            f"weather, less when they free-range; oyster shell on the side.")


def _lb(x: float) -> str:
    """Pure logic. Pounds with their half kept ("52.5", "1,095"), never Python's rounding to even ("52")."""
    return f"{x:,.1f}".rstrip("0").rstrip(".")


GOAT_MILKING = ("A dairy goat milks about 10 months after kidding (305 days is the standard lactation), peaking 4 to "
                "8 weeks in and tapering after; dried off about 2 months before her next kidding. Some keep milking "
                "through a second year without rebreeding, at less.")
# the winter's and the spring's own questions (a sweep, 2026-12-02: each went to the model)
WATER_FROZEN = ("Keeping the hens' water open in a freeze: a heated base under a metal waterer, or a heated plastic "
                "waterer, on a GFCI outlet with the cord out of their reach; or two waterers swapped morning and "
                "evening, the frozen one thawing inside. A black rubber pan in the sun thaws first. Never a heat lamp "
                "for it: they start coop fires.")
HENS_WITHOUT = ("Hens can live a few days without feed, but even a day or two without it can throw them into a molt and "
                "stop the eggs for weeks; water matters more: a day without it in summer heat can kill them, and they "
                "stop laying sooner. Going away, leave more feed than they'll eat (about 1/4 lb a hen a day) and "
                "double the water, in two waterers in the shade so one tipped over isn't all of it, or have someone "
                "check them each day.")
# a sweep of homestead trouble, 2026-12-10: each went to the model
BROODY = ("A broody hen stays on the nest all day and night, even with no eggs under her, puffs up, growls or pecks "
          "when you reach in, and plucks her breast bare; she leaves only once a day to eat, drink and make a big, "
          "smelly dropping. To hatch, give her fertile eggs (about 21 days) and food and water close by. To break it, "
          "take her off the nest and the eggs away each time, or put her for 2 or 3 days in a wire-bottomed cage with "
          "food and water so her belly cools.")
EGGS_GOOD = ("Telling if an egg is still good: set it in a bowl of water. Lies flat on the bottom, fresh; stands on end, "
             "older but fine to eat cooked; floats, throw it out. Crack any doubtful one into a cup first: a bad one "
             "smells. Unwashed eggs keep about 2 weeks on the counter and 3 months or more in the fridge; once washed, "
             "keep them in the fridge (the USDA's rule) and use them within about 5 weeks.")
BEES_SWARM = ("A swarm is the old queen and half the bees looking for a new home, and it's the calmest bees ever get: "
              "full of honey, they rarely sting. Don't spray them. If it's yours, catch it: an empty hive box or a "
              "cardboard box under the cluster, one hard shake of the branch, and leave the box till dusk so the rest "
              "walk in (the queen inside keeps them). Not a beekeeper: call a local beekeepers' club, most keep a "
              "swarm list and come free. Anyone allergic to stings stays well away. To stop the next one: give the "
              "hive room before spring, or split it.")
ORDER_CHICKS = ("Order chicks in January or February: hatcheries sell out of the popular breeds early. Chicks arriving "
                "in March to May are feathered and outside by early summer and laying by fall (about 18 to 24 weeks); "
                "have the brooder set up and at 95 F the day before they come.")
BEES_WINTER = ("Getting bees ready for winter, in late summer and fall: treat for varroa mites by late August, leave "
               "them about 60 to 90 lb of honey (more where winters are long; feed thick 2:1 syrup in early fall if "
               "they're light), narrow the entrance and put on a mouse guard, give the top a vent or a moisture board "
               "so they stay dry, and set a windbreak. After that, don't open the hive below about 50 F: heft the back "
               "to judge their stores, and add fondant or sugar on top in late winter if it's light.")
# keeping bees (a bee and orchard sweep, 2026-12-11: 19 of 20 went to the model), each needing its subject; a swarm
# and the winter stay BEES_SWARM's and BEES_WINTER's
# keeping bees, a second round (a bee sweep, 2026-12-11: each went to the model); checked first in bee_answer, before
# the swarm guard, so preventing a swarm is answered here
BEES_HOW = (
    (r"\bhow many (?:bee ?)?hives should (?:i|we) (?:start|begin) with\b",
     "Start with two hives: you can compare them (one doing poorly shows when the other's normal), and move a frame "
     "of brood or eggs from one to save the other if it loses its queen. One hive is fine to learn on, just with no "
     "spare."),
    (r"\bwhat (?:equipment|gear|stuff) (?:do (?:i|we) need|is needed) (?:for|to start) (?:beekeeping|bees|keeping bees)\b|\bbeekeeping (?:equipment|gear) (?:list|needed)\b",
     "Beekeeping equipment to start: a hive (most use Langstroth: a bottom board, 2 deep boxes for the brood, honey "
     "supers with frames and foundation, an inner and outer cover), a hive stand off the ground, a smoker and fuel ("
     "pine needles, burlap), a hive tool, a veil or jacket and gloves, a feeder, and a bee brush. Later: a mite test"
     " kit and treatment, and an extractor or crush-and-strain setup for honey. Buy bees (a nuc or package) for spri"
     "ng, ordered in winter."),
    (r"\bhow (?:do|can|should) (?:i|we|you) install (?:a )?(?:package|packaged bees|package of bees|bees in a hive)\b",
     "Installing a package: on a calm, mild afternoon, mist the bees with sugar water. Pull the feeder can, lift out"
     " the queen cage and check she's alive, then remove the cork on the candy end and hang the cage between two mid"
     "dle frames, candy up. Shake the bees into the hive (with a few frames out), put the frames back gently, close "
     "it up, and feed 1:1 syrup. Leave them 5 to 7 days, then check the queen got out and is laying (eggs)."),
    (r"\bwhat is a nuc\b|\bnuc or (?:a )?package\b|\bpackage or (?:a )?nuc\b",
     "A nuc (nucleus colony) is a small working hive: usually 5 frames with a laying queen, brood, bees and food, th"
     "at you move into your own hive box. It builds up faster and more surely than a package (bees and a caged queen"
     " with no comb) because it's already a colony; it costs a bit more. Make sure the frames fit your hives."),
    (r"\bhow often (?:should|do) (?:i|we|you) (?:inspect|check|open|look in(?:to)?) (?:my |the |a )?(?:bee ?)?hives?\b",
     "Hive inspections: every 7 to 10 days in spring and early summer (swarm season and a new hive), every 2 to 3 we"
     "eks in summer, rarely in fall, and not in winter except a quick lift to check its weight. Open it on warm (ove"
     "r 60 F), calm, sunny days, midday when foragers are out. Look for eggs (a laying queen), brood pattern, food s"
     "tores, space, queen cells and pests; keep it under 15 minutes."),
    (r"\bhow (?:do|can|should) (?:i|we|you) (?:use|light) (?:a |my |the )?(?:bee )?smoker\b|"
     r"\bbee smoker (?:won'?t|doesn'?t|will not|keeps?) (?:stay lit|stay going|keep going|going out|smoke)\b",
     "Using a smoker: light a little paper or pine needles in the bottom, puff the bellows until it's burning, then "
     "pack more fuel (pine needles, burlap, untreated wood shavings) on top to make cool, white smoke; if the smoke "
     "is hot or there's flame, add more fuel. Puff a little at the entrance, wait a minute, then under the lid. Gent"
     "le puffs, not clouds. Put it out after by plugging the spout, and set it on a non-flammable surface."),
    (r"\bhow (?:do|can|should) (?:i|we|you) find (?:the |my |a )?queen(?: bee)?\b",
     "Finding the queen: she's longer than the workers with a long, pointed abdomen, and the bees around her face he"
     "r. Look on the brood frames with eggs, starting in the middle, working fast before she runs to the dark side; "
     "check both sides and the box walls. A marked queen (a dot of paint) is much easier. You don't need to see her:"
     " eggs (single, standing in the cells) mean she was there in the last 3 days."),
    (r"\bhow (?:do|can|should) (?:i|we|you) (?:requeen|re-queen|replace (?:the |a )?queen in) (?:a |my |the )?hive\b",
     "Requeening: find and remove the old queen, wait about a day, then put the new queen in her cage between two br"
     "ood frames with the candy end open (or the cork on for a day or two first). Check after 5 to 7 days that she's"
     " out and laying, and remove any queen cells the bees built meanwhile. Or let them raise their own from eggs, w"
     "hich takes about a month before she lays."),
    (r"\bhow (?:do|can|should) (?:i|we|you) (?:prevent|stop|keep) (?:my |the )?(?:bees|hives?|colony) (?:from )?swarming\b|\bhow (?:do|can|should) (?:i|we|you) prevent (?:a )?swarms?\b|\bhow (?:do|can|should) (?:i|we|you) (?:prevent|stop) swarming\b",
     "Preventing swarms: they swarm when crowded in spring. Give room before they need it: add a box or super when 7"
     " of 10 frames are full, and open up the brood nest with empty drawn comb in the middle. Check every 7 to 10 da"
     "ys in spring for queen cells along the bottom of frames. If you find them, split the hive: move the old queen "
     "with some brood and bees to a new box, and leave the cells to make a new queen."),
    (r"\bwhen (?:should|do) (?:i|we|you) treat (?:(?:my |the )?(?:bees|hives?) )?for (?:varroa )?mites\b|\bwhen (?:to|should i) treat for (?:varroa )?mites\b",
     "When to treat for varroa: test first (an alcohol wash of 300 bees, about half a cup): treat when it's over abo"
     "ut 2 to 3 mites per 100 bees. Most hives need it in late summer (August), after the honey's off, so the winter"
     " bees are raised healthy, and often again in late fall or winter when there's no brood (oxalic acid works best"
     " then). Test in spring too. Follow each product's temperature and honey-super rules."),
    (r"\btreat\w*\b[^?]*\boxalic\b|\bwhat is (?:an? )?oxalic acid(?: treatment)?\b|\bhow (?:do|can|should) (?:i|we|you) (?:use|do) oxalic acid\b|\boxalic acid (?:for|on) (?:bees|mites)\b",
     "Oxalic acid kills varroa mites on the bees but not in capped brood, so it works best when there's little or no"
     " brood (late fall, winter, or a new package or swarm). Two ways: dribbled in sugar syrup over the bees, or vap"
     "orized into the closed hive with a heated wand. It's harsh on people: vaporizing needs a respirator with acid-"
     "gas cartridges, goggles and gloves, and standing upwind. Use a registered product, by its label."),
    (r"\bwhy (?:are|is) (?:my |the )?(?:bees|hive|colony) dying\b|\bwhy did (?:my |the )?(?:bees|hive|colony) die\b|"
     r"^\s*(?:hey mia,? )?(?:my|our|the) (?:bees|hive|colony) (?:is|are) dying\b",
     "Why a hive dies, most often: varroa mites and the viruses they carry (a mite count tells; bees with crumpled w"
     "ings are a sign), starvation (dead bees head-first in cells near empty comb, often in late winter), a lost que"
     "en, moisture in winter, or pesticides (a sudden pile of dead bees at the entrance in summer). Look at the broo"
     "d: a spotty pattern with sunken, greasy or holed cappings and a bad smell can be foulbrood, which must be repo"
     "rted."),
    (r"\bwhat is (?:bee )?robbing\b|\bhow (?:do|can|should) (?:i|we|you) (?:stop|prevent) (?:bees? )?robbing\b|\b(?:my )?(?:bees|hive) (?:is|are) being robbed\b",
     "Robbing: bees from a strong hive raid a weak one for its honey, fighting at the entrance, with bees darting in"
     " and out and piles of dead bees, wax bits on the landing board. Stop it: reduce the entrance to a bee or two w"
     "ide, close it entirely with screen for a day or so if bad, a robbing screen, and never spill syrup or leave ho"
     "ney frames out. Feed inside the hive, and open hives quickly in a dearth (late summer)."),
    (r"\bhow (?:do|can|should) (?:i|we|you) harvest (?:the )?honey\b|\bwhen (?:can|should|do) (?:i|we|you) (?:harvest|take|pull) (?:the )?honey\b|"
     r"\b(?:i|we) (?:need|want|have|plan|'?m going|are going) to (?:harvest|extract|pull) (?:the |some |our |my )?honey\b|"
     r"\b(?:it'?s )?time to (?:harvest|extract|pull) (?:the )?honey\b",  # said as he means to (sweep 133)
     "Harvesting honey: take only capped frames from the honey supers (80 percent or more capped, so the moisture is"
     " under about 18 percent and it won't ferment), usually mid to late summer, and leave the bees their own stores"
     " for winter: never from the brood boxes. Clear the bees with a bee escape board overnight or a fume board, or "
     "brush them off. Uncap, extract or crush and strain, and bottle. A first-year hive often has no surplus to take"
     "."),
    (r"\bhow much honey (?:can|does|will) (?:i|we|you|a|one) (?:get from )?(?:one |a )?(?:bee ?)?hive (?:give|make|produce)?\b|\bhow much honey (?:can|will) (?:i|we) get from (?:one|a) hive\b",
     "Honey per hive: a strong, established hive gives about 30 to 60 lb of surplus a year in a good season, sometim"
     "es more; a first-year hive often gives little or none, since they need it to build comb and winter. A medium s"
     "uper full of honey is about 30 to 40 lb."),
    (r"\bhow (?:do|can|should) (?:i|we|you) strain (?:the |my |raw )?honey\b",
     "Straining honey: pour it through a double sieve or nylon paint-strainer bag into a bucket (with a honey gate),"
     " slightly warm so it flows (a warm room, never over about 105 F or it loses its flavor and enzymes). Let it st"
     "and a day for bubbles and wax to rise, skim, then bottle from the bottom. Keep everything dry; water ferments "
     "honey."),
    (r"\bwhy (?:did|does|is) (?:my |the )?honey (?:crystalliz\w*|harden\w*|go(?:ne)? (?:hard|solid|grainy)|turn\w* (?:hard|solid|grainy|white))\b|\bhow (?:do|can|should) (?:i|we|you) (?:fix|decrystallize|soften|melt) (?:crystallized |hard )?honey\b|"
     r"\b(?:keep|stop|prevent)\w*\b[^?]*\bhoney\b[^?]*\bcrystal\w*\b",
     "Crystallized honey is still good: real honey crystallizes over time, faster when cool and from some flowers (c"
     "anola, clover). To soften it, set the jar in warm water (not over about 110 F) and stir until clear; don't mic"
     "rowave it. Store it at room temperature, not the fridge. Some people prefer it creamed."),
    (r"\bwhat (?:can|do|should) (?:i|we) (?:do|make) with (?:the )?(?:bees ?wax|wax cappings)\b|\buses for (?:bees ?wax)\b",
     "Uses for beeswax: candles (they burn clean and long), lip balm and salves (with oil), wood polish and cutting-"
     "board butter, food wraps (cotton dipped in wax), waterproofing boots and canvas, lubricating drawers and tools"
     ", or sell it. Render it clean first."),
    (r"\bhow (?:do|can|should) (?:i|we|you) (?:keep|get) ants (?:out of|away from|off) (?:my |the )?(?:bee ?)?hives?\b",
     "Ants and a beehive: set the hive stand legs in cans of water or oil (a moat), or wrap the legs with grease or "
     "sticky barrier, and keep grass and weeds trimmed so nothing bridges to the hive. Cinnamon under the outer cove"
     "r helps. A strong hive defends itself; never spray ant poison near bees."),
    (r"\bhow (?:do|can|should) (?:i|we|you) (?:deal with|get rid of|prevent|stop|kill) wax moths?\b|\bwax moths? in (?:my |the )?(?:hive|comb|frames)\b",
     "Wax moths: their larvae tunnel through comb with silky webs, mostly in weak hives and stored frames. A strong "
     "colony keeps them out: don't give a small colony more boxes than it can guard. Store spare comb frozen for 48 "
     "hours, then in a cool, light, airy place or sealed, or treat with B401 (a Bt product). Cut out and freeze dama"
     "ged comb."),
    (r"\bwhat (?:is|are) (?:a |the )?small hive beetles?\b|\bhow (?:do|can|should) (?:i|we|you) (?:get rid of|deal with|control|trap) small hive beetles?\b|"
     r"\b(?:small )?hive beetles?\b[^?]*\b(?:in|on|all over) (?:the |my )?(?:hive|frames?|comb)\b|"
     r"\b(?:there are|i (?:see|found|have)|we (?:see|found|have)|got|full of) (?:some |lots of )?small hive beetles?\b",
     "Small hive beetle: a small dark beetle that runs from light; its larvae slime and ferment honey and comb. Stro"
     "ng colonies keep it in check. Use beetle traps between frames (oil traps or swiffer pads), keep the hive in th"
     "e sun, don't leave too much space, and clean up spilled honey. A slimed hive with fermented honey should be cl"
     "eaned out and the frames frozen."),
    (r"\bwhat is (?:american |european )?foulbrood\b|\bafb\b|\bfoul ?brood\b|"
     r"\b(?:hive|brood|colony)\b[^?]*\bsmells? (?:sour|rotten|foul|like rotten meat|bad)\b",
     "Foulbrood: American foulbrood (AFB) is a bacterial disease of bee larvae, deadly and very contagious: a spotty"
     " brood pattern, sunken, dark, greasy or perforated cappings, a foul smell, and the rope test (a matchstick pul"
     "ls a brown, ropey thread from a dead larva). It's reportable to your state's apiary inspector in most states, "
     "and infected hives and equipment are usually burned. Don't move frames between hives if you suspect it. Europe"
     "an foulbrood is milder."),
    (r"\bhow (?:do|can|should) (?:i|we|you) (?:avoid|keep from|stop) (?:getting )?stung\b|\bhow (?:do|can|should) (?:i|we|you) not get stung\b",
     "Avoiding bee stings: wear a veil always, and a jacket and gloves while learning; light-colored, smooth clothin"
     "g, pants tucked into socks. Work on warm, calm, sunny days midday, with gentle smoke, slow, steady moves, and "
     "no banging. Don't stand in front of the entrance. No perfume, and wash after the last time (the sting smell al"
     "erts them). Scrape out a stinger with a fingernail. Swelling of the face or throat, or trouble breathing, is a"
     "n emergency."),
)
BEES = (
    (r"\b(?:start\w*|get\w* (?:into|started)|begin\w*|new to)\b[^?]*\bbee ?keep\w*\b|\bhow (?:do|can|should) (?:i|we) "
     r"(?:start|get started) (?:with |keeping )?(?:honey ?)?bees\b|"
     r"\bhow (?:do|can|should) (?:i|we) (?:start|set up) (?:a |my |our |the )?(?:first )?(?:bee ?hive|honey ?bee hive|hive of bees)\b",  # a beehive: sweep 559
     "Starting with bees: join a local beekeepers' club first (a mentor and your area's timing are worth more than "
     "any book) and take its beginner class in winter. Order bees early (packages and nucs sell out by late winter) to "
     "arrive in spring as the first flowers bloom; two hives let you compare them and share frames. Gear: hives (a "
     "10- or 8-frame Langstroth is the easiest to find help with), a veil or suit, gloves, a smoker and a hive tool. "
     "Site them in morning sun, out of the wind, near water and away from paths. Expect no honey the first year. "
     "Check your town's and state's rules (some require registering hives). Anyone allergic to stings sees a doctor "
     "about an epinephrine plan first. Ask \"how much does it cost to start a beehive?\" for the costs."),
    # sweep 559: which bees for a beginner (the model's)
    (r"\b(?:best|good|which|what)\b[^?]*\b(?:bee|honey ?bee)s? (?:breed|race|kind|type|strain)s?\b|\b(?:beginner|first)\b[^?]*\b(?:bee|honey ?bee)s? (?:breed|race|kind|type|strain)s?\b|"
     r"\b(?:which|what) (?:kind of |type of )?bees\b[^?]*\b(?:beginner|start\w*|first)\b|\bitalian\b[^?]*\bcarniolan\b|\bcarniolan\b[^?]*\bitalian\b",
     "Bees for a beginner: Italians are gentle, build up fast and make a lot of honey, but eat through stores in winter "
     "and can rob. Carniolans are gentle too, winter on less and build up quickly in spring, but swarm readily. Both "
     "are easy for a first year; Carniolans suit long, cold winters. Bees from a local breeder, or a survivor or "
     "mite-resistant line (Russians, VSH), are used to your area. Buy them as a nuc if you can: a small colony with "
     "a laying queen and drawn comb gets going faster than a package."),
    (r"\b(?:mite count|count\w* (?:the )?mites|alcohol wash|sugar roll)\b|\b(?:check|test|monitor)\w*\b[^?]*\bvarroa\b",
     "A mite count (an alcohol wash, the most accurate): take about half a cup of bees (about 300) off a brood frame, "
     "never the queen (find her, or check the frame first), into a jar with rubbing alcohol or windshield washer "
     "fluid; shake it hard for a minute and pour it through a mesh into a white tray, and count the mites. Divide by "
     "3 for mites per 100 bees. A sugar roll does the same without killing them: powdered sugar instead, roll it two "
     "minutes, and shake the mites out through a mesh lid. About 2 to 3 per 100 in summer and fall means treat. Count "
     "monthly from spring to fall."),
    (r"\b(?:varroa|mites?)\b[^?]*\b(?:bees?|hives?|treat\w*|get rid|control\w*|kill\w*)\b|\b(?:bees|hives?)\b[^?]*\bneed"
     r"(?:s|ing)? (?:treating|treated|a treatment) for (?:varroa )?mites\b|\b(?:treat\w*|get rid of)\b[^?]*\bvarroa\b|"
     r"\btreat\w*\b[^?]*\b(?:bees?|hives?)\b[^?]*\bmites?\b",
     "Varroa mites kill more colonies than anything else, so plan to manage them: count first (ask \"how do I do a "
     "mite count?\") and treat when they pass about 2 to 3 mites per 100 bees in summer and fall. Treatments, each by "
     "its label's temperatures and timing: oxalic acid (best when there's little or no brood), formic acid (works "
     "through capped brood, within its temperature range), thymol (in warm weather), and amitraz strips for heavy "
     "loads. Rotate them so mites don't grow resistant, keep honey supers off unless the label allows them, and wear "
     "the gloves and respirator the acids call for. Count again a few weeks after to see it worked. The Honey Bee "
     "Health Coalition's varroa guide is the standard reference."),
    (r"\bqueen ?less\b|\b(?:lost|no|without (?:a|her)|missing (?:a|the|her)) queen\b|\blaying workers?\b",
     "Signs a hive is queenless: no eggs (single eggs standing in the bottoms of cells; look with the sun over your "
     "shoulder) and no young larvae after about a week, a loud roaring hum when you open it, restless or testier "
     "bees, and emergency queen cells on the face of a frame. Look again in a week before deciding: a new queen may "
     "be out mating. Several eggs to a cell, or on the cell walls, means laying workers. The fix: a frame of eggs and "
     "young larvae from another hive (if they build queen cells on it, they were queenless), or a mated queen; a hive "
     "with laying workers is usually best combined with a strong one."),
    (r"\b(?:sugar (?:water|syrup)|syrup)\b[^?]*\bbees?\b|\bfeed\w*\b[^?]*\bbees?\b|\bbees?\b[^?]*\b(?:sugar (?:water|syrup)|syrup)\b",
     "Feeding bees sugar syrup: plain white cane or beet sugar only (never brown or raw sugar, or honey from another "
     "hive, which can carry disease). 1:1 (equal weights of sugar and water) in spring to build them up; 2:1 (twice "
     "the sugar) in fall for winter stores. Warm the water just enough to dissolve the sugar (don't boil it), cool "
     "it, and feed inside or on top of the hive (an entrance feeder outside invites robbing). Never with honey supers "
     "on, or the syrup ends up in your honey."),
    (r"\bhoney\b[^?]*\bwithout (?:an? )?extractor\b|\bcrush (?:and|&) strain\b",
     "Honey without an extractor (crush and strain): cut the capped comb off the frame into a food-grade bucket, crush "
     "it well with a potato masher or clean hands, and let it drain through a strainer or a nylon paint-strainer bag "
     "into another bucket in a warm room overnight; jar the honey and render the wax that's left. The bees must "
     "rebuild that comb, which costs them honey, so it suits top-bar hives best. Only fully capped comb, so it won't "
     "ferment. Comb honey eaten as it is needs no straining."),
    (r"\b(?:render\w*|melt\w*|clean\w*|process\w*)\b[^?]*\b(?:bees ?wax|wax cappings|cappings)\b|"
     r"\b(?:bees ?wax|wax cappings|cappings)\b[^?]*\b(?:is|are|looks?) (?:dirty|dark|brown|full of (?:junk|debris|bits))\b",
     "Rendering beeswax: melt the comb or cappings in water in a pot kept only for wax, gently (a double boiler or a "
     "slow cooker; wax catches fire if it overheats, so never leave it, and never on high direct heat), then pour it "
     "through cheesecloth or a paint-strainer bag into a container; it cools into a cake on the water with the dirt "
     "underneath. Scrape the bottom and do it again for cleaner wax. A solar wax melter (a glass-topped box in the "
     "sun) does it with no fire risk."),
    (r"\b(?:plants?|flowers?|trees?|plant)\b[^?]*\b(?:for|attract\w*|feed\w*)\b[^?]*\b(?:bees|pollinators)\b|\bbee[- ]friendly\b",
     "Plants for bees through the season (natives first; your extension office has lists for your area): spring: "
     "willows, maples, fruit trees, dandelions, clovers. Summer: basswood (linden), sumac, sunflowers, buckwheat, "
     "borage, lavender, mints, bee balm, coneflowers, anise hyssop. Fall: goldenrod, asters, sedum. Something in bloom "
     "from spring to frost matters more than any one plant, and no insecticide on anything blooming."),
    (r"\bhow far\b[^?]*\bbees?\b[^?]*\b(?:fly|travel|go|forage)\b",
     "Honey bees usually forage within about 2 miles of the hive and up to about 5 when food is short, so they work "
     "thousands of acres; what blooms within a mile matters most."),
    (r"\bhow many (?:bee ?)?hives\b[^?]*\b(?:acres?|property|yard|land|lot)\b",
     "Bees don't need acres of their own (they forage about 2 miles out), so the limit is forage and neighbors: a "
     "hobby yard of 2 to 10 hives is common, and good country carries a few dozen to a site. Check your town's rules "
     "(many set setbacks and limits on small lots); a 6 ft fence or hedge in front sends their flight up over "
     "people's heads, and a water source of their own keeps them out of a neighbor's pool."),
    (r"\bbears?\b[^?]*\b(?:hives?|bees|beehives?|apiary)\b|\b(?:hives?|bees|apiary)\b[^?]*\bbears?\b",
     "Keeping bears out of hives: an electric fence is the one thing that works, built before a bear finds them (once "
     "it has had honey it keeps coming): a strong charger, about 5 strands from near the ground to 4 or 5 ft, a few "
     "feet out from the hives, well-grounded, the grass kept off the wires. Bait the wire with a dab of peanut butter "
     "or bacon on foil so a curious bear learns on its nose. Strapping the hives together helps against raccoons and "
     "skunks too. Never feed or approach a bear; your state's wildlife agency can help with a problem one."),
    (r"\blangstroth\b[^?]*\btop ?bar\b|\btop ?bar\b[^?]*\blangstroth\b|\b(?:what|which) (?:kind of |type of )?(?:bee ?)?hive\b",
     "Langstroth and top-bar hives: a Langstroth is stacked boxes of removable framed comb: the standard, so gear, "
     "parts and help are everywhere, it gives the most honey, and an extractor spins the frames out and gives them "
     "back. A top-bar is one long box at waist height where the bees build comb down from bars: cheap and easy to "
     "build, no heavy lifting, but less honey, the comb is crushed to harvest, it's harder in long cold winters, and "
     "the comb breaks easily if handled wrong in heat. For a beginner with a local club: a Langstroth."),
    (r"\b(?:make|making|do|doing)\b[^?]*\bsplits?\b|\bsplit\w*\b[^?]*\b(?:hive|colony|bees)\b",
     "Making a split (a walk-away split, in spring once the hive is strong and drones are flying): into a new box move "
     "3 to 5 frames: at least one with eggs and young larvae, brood of all ages, honey and pollen, and their bees, "
     "but not the queen (find her and keep her in the old hive). Shake in a frame or two more of young bees, give it "
     "a feeder, and set it apart, or block it in a couple of days, so the foragers don't all fly home. The queenless "
     "half raises a queen from the eggs: about 16 days to emerge and a few weeks to mate and lay, so look for eggs "
     "about 4 weeks on; a mated queen bought in saves a month."),
    (r"\bhoney\b[^?]*\b(?:leave|winter)\b",
     BEES_WINTER),
)

# the herd's care (a livestock sweep, 2026-12-11: 22 of 40 went to the model, and a goat in labor got a person's
# childbirth steps), each needing its own animal's words
# Horses, checked before `STOCK` (a horse sweep, 2026-12-12: 35 of 40 went to the model). Colic, founder and choke
# are emergencies: each says call the vet now, before anything else.
# keeping predators off the stock and critters out of the garden (a predator sweep, 2026-12-12: 22 of 40 went to
# the model); checked first. Shooting, trapping and moving wildlife are each state's law, said as that; a wild
# animal acting strangely or a bite is rabies until known otherwise (`_RABIES`).
_RABIES = ("A skunk, raccoon or fox out in daylight acting tame or staggering may have rabies: keep away, keep pets "
           "and children in, and call animal control; any bite or scratch, wash it 15 minutes with soap and water and "
           "see a doctor that day.")
PREDATORS = (
    # a seventy-fifth mixed sweep, 2026-12-15: wildlife around the homestead said as it is
    (r"\bhawks?\b[^?]*\b(?:circling|after|taking|took|got|hunting|watching|swooping)\b|\bhawks?\b[^?]*\b(?:chickens?|hens|chicks|ducks|flock)\b",
     "A hawk circling the chickens: give them cover. Hawks hunt from above in the open, so a covered run "
     "(netting or wire), shrubs, a lean-to or a pallet propped up near where they range lets the hens duck "
     "under. A rooster calls the alarm. Shiny tape, a scarecrow moved often or a decoy owl helps a little for a"
     " while. Hawks and owls are protected by federal law: never shoot, trap or poison one."),
    (r"\b(?:possums?|opossums?)\b[^?]*\b(?:eating|ate|taking|getting|stealing)\b[^?]*\beggs\b|\beggs\b[^?]*\b(?:possums?|opossums?)\b",
     "An opossum eating eggs: collect eggs every evening, and shut the coop at dusk with a latch it can't open "
     "(two-step latches; possums and raccoons open simple hooks). Close gaps over 1 in with hardware cloth. A "
     "live trap baited with an egg works if one is coming nightly; check your state's rules for moving it. "
     "Possums rarely kill grown hens but will take chicks."),
    (r"\bbobcats?\b[^?]*\b(?:around|near|in|by|after|took|killed|got)\b",
     "A bobcat around the barn: it's after small prey: poultry, rabbits, young goats or lambs. Shut the small "
     "animals in a covered pen or coop at night (bobcats climb, so a roofed run), guard dogs or a donkey help "
     "with young stock, and clear brush and cover near the pens. They're shy of people and rarely a danger to "
     "them. If one keeps taking stock, your state wildlife agency can help; rules on trapping or shooting one "
     "vary."),
    (r"\bcoyotes?\b[^?]*\b(?:howling|yipping|close|near|around)\b[^?]*\b(?:house|barn|yard|farm)\b|\bcoyotes?\b[^?]*\b(?:are|is) (?:close|getting closer|around)\b",
     "Coyotes howling close: it's normal in most places and doesn't mean an attack. It's a reminder: shut "
     "poultry in at dusk, keep small stock in a pen with a good fence or electric wire at night, bring cats and"
     " small dogs in, and don't leave food or trash out. Guardian dogs, donkeys or llamas protect sheep and "
     "goats. Night lights that flash (predator lights) help for a while. Haze one that comes close in daylight:"
     " yell, wave, throw something."),
    (r"^(?![^?]*\b(?:baseball|softball|cricket|wiffle)\b)[^?]*?\bbats?\b[^?]*\b(?:in|living in|roosting in) (?:the |our |my )?(?:barn|shed|attic|house|garage|porch)\b",
     "Bats in the barn are mostly helpful (they eat insects by the thousands) and many are protected. If you "
     "need them out: wait until late summer or fall when the young can fly (never seal them in), watch at dusk "
     "to find where they leave, and put a one-way exclusion (netting hanging over the gap) for a few nights, "
     "then seal it. A bat house nearby gives them somewhere to go. Never handle a bat bare-handed; if one bit "
     "or touched someone, or was found in a room with someone asleep, call your doctor or health department "
     "about rabies."),
    (r"\barmadillos?\b[^?]*\b(?:digging|dug|rooting|tearing|in (?:the |my |our )?(?:yard|lawn|garden|beds)|under)\b",
     "Armadillos digging up the lawn are after grubs and worms. Fewer grubs means fewer visits, but the sure "
     "fix is a fence: wire at least 2 ft high, buried 1 ft and bent outward. A live trap set along a fence or "
     "at their burrow, with funnels of boards leading in, catches them (they rarely go for bait); check your "
     "state's rules on moving them. Wear gloves: they can carry leprosy."),
    (r"\bintroduc\w*\b[^?]*\b(?:guardian dog|lgd|livestock dog)\b|\b(?:guardian dog|lgd)\b[^?]*\bintroduc\w*\b",
     "Introducing a guardian dog to goats or sheep: a pup of 8 to 12 weeks, raised in a pen beside or inside the herd's "
     "(with an escape spot for the pup), so it grows up with them; adult, calm stock first. Supervise every day for "
     "months: correct chasing, ear chewing or rough play at once, and never let it play with the young unsupervised "
     "until it's about 2 years old. It bonds to the stock, not the house; feed it where they live."),
    (r"\bdonkeys?\b[^?]*\b(?:guard\w*|protect\w*)\b|\bguard donkeys?\b",
     "A guard donkey: one jenny or gelding (never an intact jack, which can kill lambs and kids) alone with the sheep "
     "or goats, bonded to them over a few weeks. Donkeys hate dogs and coyotes and will bray, chase and stomp them. "
     "Good against single coyotes and dogs in open pasture, not packs, big cats or bears. Watch that it doesn't eat "
     "the sheep's grain or mineral (copper)."),
    (r"\bllamas?\b[^?]*\b(?:guard\w*|protect\w*)\b|\bguard llamas?\b",
     "A guard llama: one gelded male, alone with the herd so it bonds to them, alerts with an alarm call, puts itself "
     "between the herd and a threat and chases or kicks coyotes and dogs. Good for small herds in open pasture "
     "against single predators; not against packs, bears or big cats. Two llamas tend to bond to each other "
     "instead."),
    (r"\b(?:keep|stop|protect|deter)\w*\b[^?]*\bcoyotes?\b|\bcoyotes?\b[^?]*\b(?:sheep|goats?|lambs?|calves|livestock)\b",
     "Keeping coyotes off sheep and goats: a good fence first (woven wire with an electric hot wire low outside and on "
     "top, or a 5 to 7 strand electric fence), the flock penned near the house at night and through lambing and "
     "kidding, a guardian (dog, donkey or llama), and lights or noise moved around so they don't get used to them. "
     "Remove dead stock and afterbirth quickly. A coyote that's learned to kill stock will be back: talk to your "
     "state's wildlife agency or USDA Wildlife Services."),
    (r"\bwhat(?:'s| is)\b[^?]*\bhardware cloth\b|\bhardware cloth\b",
     "Hardware cloth is a stiff welded wire mesh, galvanized, usually 1/2 in or 1/4 in squares, 19 or 23 gauge. "
     "Unlike chicken wire, which keeps chickens in but raccoons tear through, it keeps predators out: use 1/2 in on "
     "coops, runs, windows and vents (1/4 in stops mice and weasels too), screwed on with washers, not stapled."),
    (r"\bapron\b[^?]*\b(?:coop|run|pen|fence)\b|\b(?:dig|digging)\b[^?]*\bunder\b[^?]*\b(?:coop|run)\b",
     "An apron around a coop: lay hardware cloth or welded wire 2 ft wide flat on the ground all around the outside of "
     "the run, fastened to the bottom of the wall, and pin it down or cover it with soil or sod. Diggers (foxes, dogs, "
     "raccoons) dig at the wall, hit the wire and give up. Easier than burying wire 12 in deep."),
    (r"\b(?:motion|solar|flashing|predator) lights?\b[^?]*\b(?:predators?|coyotes?|foxes|raccoons?)\b|\bnite ?guard\b",
     "Motion and flashing predator lights work for a while: they startle foxes, raccoons and coyotes, best when you "
     "move them every week or two so animals don't learn they're harmless. They never replace a locked coop, hardware "
     "cloth and a good fence; use them as an extra."),
    (r"\btrap\w*\b[^?]*\b(?:groundhogs?|woodchucks?)\b|\b(?:groundhogs?|woodchucks?)\b[^?]*\btrap\w*\b",
     "Trapping a groundhog: a large live trap (about 32 by 10 by 12 in) at the burrow entrance or along its path, "
     "baited with cantaloupe, apple or fresh greens, checked twice a day. Check your state's rules first: many states "
     "forbid moving wildlife and releasing it elsewhere, and some require a permit. Wear gloves; cover the trap to "
     "calm it. Fencing keeps the next one out (ask \"how do I keep groundhogs out of the garden?\")."),
    (r"\b(?:legal|allowed|can i)\b[^?]*\bshoot\w*\b[^?]*\b(?:coyotes?|predators?|foxes|raccoons?|dogs?)\b",
     "Shooting a coyote on your property: in most US states coyotes are unprotected or have an open season, and a "
     "landowner may shoot one, but the rules vary, and some need a hunting license. Local ordinances may ban firing a "
     "gun near houses or roads, and night shooting or lights may be restricted. Foxes, raccoons and bobcats are "
     "usually furbearers with seasons. Check your state wildlife agency's rules first, and know your backstop."),
    (r"\bstray dogs?\b|\bneighbou?r'?s dogs?\b[^?]*\b(?:livestock|chickens?|goats?|sheep|stock)\b|\bdogs?\b[^?]*\b(?:killing|chasing|attack\w*)\b[^?]*\b(?:livestock|chickens?|goats?|sheep)\b",
     "Stray dogs and livestock: dogs are often the worst predator. A good fence (woven wire with an electric strand), "
     "the stock locked up at night, and a guardian animal. Photograph and report loose dogs to animal control and talk "
     "to the owner; in most states a dog owner owes for the stock their dog kills, and many states let a farmer act "
     "to stop a dog in the act of attacking, but the law varies, so check yours first."),
    (r"\b(?:mountain lions?|cougars?|pumas?|bobcats?)\b",
     "Mountain lions and livestock: pen goats and sheep in a covered or tall, well-fenced pen near the house at night, "
     "with lights, since they hunt from dusk to dawn; guardian dogs in pairs help. Clear brush near pens. Report a "
     "lion that's taken stock to your state wildlife agency: in some states they're protected and a depredation "
     "permit is needed. If you meet one: stand tall, don't run, back away slowly, and fight back if attacked."),
    (r"\bowls?\b[^?]*\b(?:chickens?|hens?|poultry|birds?|coop|ducks?|guineas|chicks)\b|\b(?:chickens?|hens?)\b[^?]*\bowls?\b",
     "Owls and chickens: owls hunt at dusk and night, so lock the birds in a closed coop before dark every night, and "
     "cover the run with netting or wire on top. Birds that roost outside in trees are what owls take. Owls and hawks "
     "are protected by federal law: never trap or shoot them."),
    (r"\b(?:electric )?poultry net(?:ting)?\b|\belectric net(?:ting)?\b",
     "Electric poultry netting: a portable fence of plastic twine with steel wires woven in, on built-in posts, about "
     "42 to 48 in tall, powered by a fence charger (solar or plug-in) and a ground rod. It keeps foxes, dogs and "
     "raccoons out of a moving pasture. Keep the bottom clear of grass (it shorts it), test the voltage, and check "
     "it daily. Not against hawks or owls."),
    # a groundhog under a building (a forty-eighth mixed sweep, 2026-12-15)
    (r"\b(?:groundhogs?|woodchucks?)\b[^?]*\bunder\b|\bunder\b[^?]*\b(?:porch|deck|shed|house|barn)\b[^?]*\b(?:groundhogs?|woodchucks?)\b",
     "A groundhog under the shed or porch: its burrow can undermine the floor and foundation. Find every hole (there's"
     " usually a main one and an escape hole); fill all but the main one, and once you know it's out (stuff loose "
     "newspaper in the hole; if it's still pushed out in two days, it's in), close the last one. Then a fence of "
     "hardware cloth or wire around the base, buried a foot deep and bent out an L another foot, keeps it from coming "
     "back. Don't seal one in during spring, when it may have young. Check your state's rules before trapping and "
     "moving one."),
    (r"\bskunks?\b[^?]*\bunder\b|\bunder\b[^?]*\b(?:porch|deck|shed|house)\b[^?]*\bskunks?\b",
     "A skunk under the porch: wait until it goes out at night (sprinkle flour at the hole and look for tracks leading "
     "out), then close the hole with a one-way door or hardware cloth buried 12 in. Not in spring or early summer, when "
     "babies may be inside; wait until they leave with her. Don't corner it or handle it. " + _RABIES),
    (r"\b(?:keep|get rid of|deter)\b[^?]*\bskunks?\b|\bskunks?\b[^?]*\b(?:away|out)\b",
     "Keeping skunks away: take away food (pet food, fallen fruit, bird seed, open garbage, grubs in the lawn) and "
     "shelter (close gaps under porches, decks and sheds with hardware cloth buried a foot down). Motion lights and "
     "sprinklers help. They're mild unless cornered; leave them room. " + _RABIES),
    (r"\bsquirrels?\b[^?]*\b(?:garden|plants?|bulbs?|tomatoes|vegetables)\b",
     "Squirrels in the garden: cover beds and young plants with bird netting or wire cages, lay chicken wire over bulb "
     "beds and pots, and pick tomatoes as they blush. A water dish sometimes stops them biting tomatoes for moisture. "
     "Spicy pepper sprays wash off; fencing doesn't stop climbers. A large live trap works where the law allows moving "
     "them."),
    (r"\bcats?\b[^?]*\b(?:out of|in|away from)\b[^?]*\b(?:garden|beds?|yard)\b",
     "Cats in the garden: they want loose, bare soil to dig. Lay chicken wire or plastic forks over bare beds, mulch "
     "with something prickly (pine cones, holly clippings), and water seedlings so the soil isn't dry and fine. A "
     "motion sprinkler works well. Citrus peels help a little. Talk to the neighbor if it's theirs."),
    (r"\bfox (?:den|hole)s?\b|\bden\b[^?]*\bfox\w*\b",
     "A fox den: a hole about 8 to 12 in across, often several, in a bank, under a shed or a brush pile, with a fan of "
     "dug earth, scraps of bones and feathers, and a musky smell; in spring you may see kits playing outside. Leave "
     "it be in spring (the kits leave by midsummer); lock up the poultry. Many states regulate trapping foxes."),
    (r"\b(?:protect|keep safe)\w*\b[^?]*\b(?:baby goats|kids|lambs|calves)\b[^?]*\bpredators?\b|\bpredators?\b[^?]*\b(?:baby goats|kids|lambs)\b",
     "Protecting kids and lambs from predators: kid and lamb in a barn or small pen near the house, and keep the young "
     "in at night for their first weeks. A tight fence (woven wire with small openings at the bottom, since kids "
     "slip through), a guardian animal, and the afterbirth removed at once (it draws coyotes and dogs). Eagles and "
     "ravens take newborns in open country: shelter overhead."),
    (r"\b(?:wild|feral) (?:pigs?|hogs?|boars?)\b",
     "Wild (feral) pigs in the garden: only a strong fence holds them: woven hog panels or welded wire at least 3 ft "
     "tall, set tight to the ground with an electric strand about 8 in up outside, or a 3-strand electric fence at "
     "8, 16 and 24 in. They root under, so the bottom matters most. Many states let landowners trap or shoot feral "
     "hogs year-round, but check yours. Wild boars are dangerous: never corner one."),
)

HORSES = (
    (r"\b(?:cost|expensive|spend)\w*\b[^?]*\b(?:keep|own|have|feed)\w*\b[^?]*\bhorses?\b|\bhorses?\b[^?]*\bcost\w*\b[^?]*\b(?:year|month|keep)\b",
     "Keeping a horse, a year (typical US figures, late 2026; ask locally for yours): hay and feed about US$1,500 "
     "to 3,000, a farrier US$300 to 1,200 (trims or shoes), routine vet, shots, dental and worming US$500 to 1,000, "
     "bedding and supplies a few hundred, plus an emergency fund (colic surgery can be US$5,000 to 10,000 or more), "
     "and board if not on your land. Usually US$3,000 to 6,000 a year at home. The purchase price is the small "
     "part."),
    (r"\bpick\w*\b[^?]*\bhooves|\bpick\w*\b[^?]*\bhoof\b|\bclean\w*\b[^?]*\b(?:horse'?s? )?hooves\b",
     "Picking out hooves: stand at the shoulder facing the tail, run your hand down the back of the leg and squeeze "
     "the tendon or lean gently until the horse lifts its foot. Hold it, and pick from heel to toe, cleaning the "
     "grooves beside the frog (never dig into the frog), and check for stones, nails, cracks, heat and a bad smell. "
     "Daily, and before and after riding. Keep your feet out from under it."),
    (r"\bthrush\b",
     "Thrush is a bacterial infection of the frog: black, foul-smelling goo in the grooves beside it, sometimes "
     "soft or tender. It comes from standing in mud, wet bedding or manure. Pick and scrub the hooves daily, keep "
     "the stall dry and clean, and treat with a thrush product (or diluted iodine or copper sulfate) in the grooves. "
     "Ask the farrier to trim back the ragged frog; lameness means call the vet."),
    (r"\bcolic\w*\b",
     "Colic (belly pain) is an emergency: " + "Call your vet now" + ". Signs: pawing, looking or kicking at the belly, "
     "rolling or lying down a lot, sweating, no manure, curled lip, not eating, a fast pulse (over 50). While you "
     "wait: take away all feed, leave water, note the pulse, temperature and gut sounds, and hand-walk it gently if "
     "it's trying to roll and you can do it safely. Don't give any medicine unless the vet says to."),
    (r"\bdeworm\w*\b[^?]*\bhorses?\b|\bhorses?\b[^?]*\b(?:deworm\w*|worm\w*)\b",
     "Deworming horses: today it's done by fecal egg counts, not by the calendar. Most adult horses need only 1 or "
     "2 treatments a year (spring and fall, one covering tapeworms and bots); a high shedder (the count shows) "
     "needs more. Ask your vet for a count each spring. Pick up manure from paddocks and don't spread fresh manure "
     "on horse pasture. Foals and young horses have their own schedule."),
    (r"\bvaccin\w*\b[^?]*\bhorses?\b|\bhorses?\b[^?]*\b(?:vaccin\w*|shots)\b",
     "Horse vaccines: the core ones every year are tetanus, Eastern and Western equine encephalitis, West Nile, and "
     "rabies. Risk-based ones (by where you live and whether it travels): flu and rhino, strangles, Potomac horse "
     "fever, botulism. Your vet sets the schedule; spring is usual, before mosquito season."),
    (r"\bfloat\w*\b[^?]*\bteeth\b|\bteeth\b[^?]*\bfloat\w*\b",
     "Floating teeth (filing off sharp points and hooks): once a year for most adult horses, every 6 months for "
     "young horses (2 to 5) and older ones. Signs it's due: dropping feed (quidding), whole grain in the manure, "
     "head tossing, weight loss. An equine vet or dentist does it, usually under sedation."),
    (r"\bage\b[^?]*\bhorse\w*\b[^?]*\bteeth\b|\bhorse\w*\b[^?]*\bage\b[^?]*\bteeth\b|\btell\b[^?]*\bhorse'?s? age\b|\bhow old\b[^?]*\bhorse\b[^?]*\b(?:by|from) (?:his |her |its |the )?teeth\b",  # how old: sweep 539
     "Aging a horse by its teeth (rough past 10): a horse has all its permanent incisors at 5; the cups (dark "
     "hollows) wear off the lower incisors by about 6, 7 and 8 (centrals, middles, corners); Galvayne's groove shows "
     "at the top of the upper corner incisor at about 10, halfway down at 15, the whole length at 20; and the teeth "
     "slant forward more with age. Papers or a vet's estimate are better."),
    (r"\blaminitis\b|\bfounder\w*\b",
     "Laminitis (founder) is inflammation of the tissue holding the coffin bone in the hoof: an emergency. "
     + "Call your vet now" + ". Signs: a horse rocking back on its heels, reluctant to walk, hot hooves, a strong "
     "pulse at the fetlock. Causes: too much rich grass or grain, obesity and metabolic disease, a retained "
     "placenta, hard ground. Take it off grass and grain, stand it in deep soft bedding or sand, and cold-hose or ice "
     "the feet while you wait."),
    # horses only: a goat's clippings are `GOATS_THREE`'s (a goat sweep, 2026-12-13, got the horses' answer)
    (r"^(?![^?]*\b(?:goats?|sheep|cows?|cattle|chickens?|hens?|rabbits?|pigs?|ducks?|geese)\b)[^?]*\b(?:grass|lawn|mower|mowed) clippings\b",
     "Never feed horses grass clippings: they ferment fast into a wet, packed mass that causes choke, colic and "
     "laminitis, and can carry mold or toxic plants. Compost them instead. Grazing grass is fine; it's the cut "
     "pile that's dangerous."),
    (r"\b(?:poison\w*|toxic)\b[^?]*\bhorses?\b|\bhorses?\b[^?]*\b(?:poison\w*|toxic)\b",
     "Plants poisonous to horses: red maple leaves (wilted), yew, oleander, black walnut shavings in bedding, "
     "cherry and other Prunus leaves (wilted), oak acorns, bracken fern, tansy ragwort, hoary alyssum, horsetail, "
     "foxglove, nightshade, and buttercups in quantity. Walk your fences and pasture, pull them, and keep cut "
     "branches and garden waste away from horses. Ask your extension office what grows locally."),
    (r"\b(?:build|need)\w*\b[^?]*\bhorse (?:shelter|barn|run[- ]?in)\b|\brun[- ]?in shed\b",
     "A horse shelter: a three-sided run-in shed, open away from the prevailing wind, about 12 by 12 ft per horse "
     "(more for herds, so a bossy one can't trap another), at least 10 ft tall at the front, on high, well-drained "
     "ground with a gravel or packed pad. Kick boards inside to 4 ft, no sharp edges or exposed nails."),
    (r"\bhow big\b[^?]*\b(?:horse )?stalls?\b|\bstall size\b|\bsize\b[^?]*\bhorse stall\b",
     "A horse stall: 12 by 12 ft for an average horse (10 by 10 for a pony, 12 by 14 or larger for a big horse or a "
     "mare and foal), ceilings 10 to 12 ft, doors at least 4 ft wide and 8 ft tall, and good air without drafts. "
     "Turnout every day matters more than a big stall."),
    (r"\b(?:clean|muck)\w*\b[^?]*\b(?:horse )?stalls?\b|\bmuck\w* out\b",
     "Mucking a stall: daily. Turn the horse out (or tie it), pick out manure piles with a stall fork, dig out wet "
     "spots to the floor and toss them, sprinkle lime or a stall freshener on the wet area, let it air, then bank "
     "the clean bedding back and top up with fresh. A full strip-out every week or two."),
    (r"\bbedding\b[^?]*\bhorses?\b|\bhorses?\b[^?]*\bbedding\b",
     "Horse bedding: pine shavings (the most common, absorbent), pelleted bedding (absorbs most, little waste), or "
     "straw (warm, cheap, but some horses eat it). Never black walnut shavings: they cause laminitis. Rubber mats "
     "under it cut the bedding needed. Dust-free for horses with breathing trouble."),
    (r"\bcatch\w*\b[^?]*\bhorse\b|\bhorse\b[^?]*\b(?:won'?t|wont|hard to) (?:be )?catch\w*\b",
     "A horse that won't be caught: walk up slowly at its shoulder, not its face, without staring, halter held low. "
     "If it walks off, keep it moving calmly until it turns to face you, then stop and let it come. Make being "
     "caught pleasant (a scratch, a treat, then let it go sometimes without working). Never chase it into a corner."),
    (r"\b(?:teach|train)\w*\b[^?]*\bhorses?\b[^?]*\blead\b|\blead\w*\b[^?]*\b(?:train\w*|teach\w*)\b[^?]*\bhorses?\b",
     "Teaching a horse to lead: a halter and lead rope, you at its shoulder. Ask with light, steady pressure on the "
     "rope and release the instant it steps forward; repeat for stopping and backing. Short sessions, never "
     "wrapping the rope around your hand, and a helmet. A green or pushy horse is worth a trainer's help."),
    (r"^(?!.*\b(?:pull\w* back|sets? back)\b).*(?:\btie\w*\b[^?]*\bhorses?\b|\bhorses?\b[^?]*\btie\w*\b)",
     "Tying a horse safely: at about eye level or higher, to something solid (never a fence board or a gate), "
     "with a quick-release knot or a tie with a breakaway (baling twine loop or a blocker ring), the rope short "
     "enough that it can't get a leg over, about an arm's length. Never tie by the reins."),
    (r"\bgroom\w*\b[^?]*\bhorses?\b",
     "Grooming a horse: a curry comb in circles to loosen dirt and hair (not on bony legs or face), a stiff brush "
     "flicking in the direction of the hair, a soft brush to finish and for the face, a mane and tail comb or your "
     "fingers, then pick the hooves. Check for cuts, heat, swelling and ticks as you go. Before every ride."),
    (r"\bsaddl\w*\b[^?]*\bhorses?\b|\bput\w* (?:on )?(?:a )?saddle\b",
     "Saddling a horse: groomed first, especially the back. The pad set forward on the withers, then slid back into "
     "place so the hair lies flat; the saddle set gently on top, then the girth or cinch done up loosely, tightened "
     "in stages, checked again before mounting (most horses hold their breath). Western: front cinch snug, back "
     "cinch just touching."),
    (r"\bbridl\w*\b",
     "Bridling a horse: halter around its neck, stand at its left side, hold the bridle's crown in your right hand "
     "between the ears, the bit cradled in your left hand under its mouth; slip a thumb into the gap behind the "
     "front teeth to open the mouth, guide the bit in, ease the crown over the ears, then fasten the throatlatch "
     "(a fist's width) and noseband."),
    (r"\bvital signs\b[^?]*\bhorses?\b|\bhorses?\b[^?]*\b(?:vital signs|vitals|pulse|heart rate|respiration)\b",
     "A horse's vital signs, at rest: temperature 99 to 101.5 F; pulse 28 to 44 beats a minute (feel under the jaw "
     "or listen behind the left elbow); breathing 10 to 24 a minute (watch the flank); gums moist and pink, color "
     "back within 2 seconds of pressing; gut sounds on both sides. Learn your own horse's normal when it's well."),
    (r"\b(?:underweight|thin|skinny)\b[^?]*\bhorses?\b|\bhorses?\b[^?]*\b(?:underweight|too thin|skinny)\b|\bbody condition score\b",
     "A horse's body condition (the Henneke score, 1 to 9): 5 is ideal (ribs felt but not seen); under 4, it's "
     "thin (ribs and hip bones easy to see, a sharp spine); over 7, it's fat (a crease down the back, fat pads at the "
     "tail). A thin horse needs its teeth checked, a fecal egg count, more good hay before more grain, and a vet "
     "if it doesn't gain."),
    (r"\bhorses?\b[^?]*\b(?:cattle|cows?)\b[^?]*\b(?:share|together|same pasture)\b|\b(?:cattle|cows?)\b[^?]*\bhorses?\b[^?]*\b(?:share|together)\b",
     "Horses and cattle can share pasture, and it helps: they graze different plants, and each breaks the other's "
     "worm cycle. Watch for horns and bullying at hay, feed them separately (cattle feed with ionophores like "
     "Rumensin is deadly to horses), and give enough space."),
    (r"\bintroduc\w*\b[^?]*\bnew horse\b|\bnew horse\b[^?]*\b(?:herd|introduc\w*)\b",
     "Introducing a new horse: quarantine it 2 to 3 weeks first (strangles and flu travel), then a paddock beside "
     "the herd over a safe fence for a week or more. Then put it in with the calmest herd member, then the rest in a "
     "big space with several hay piles, shoes off the hind feet if you can. Expect squealing and kicking for a few "
     "days; separate it if anyone is getting hurt."),
    (r"\bload\w*\b[^?]*\bhorses?\b[^?]*\btrailer\b|\btrailer\b[^?]*\bload\w*\b[^?]*\bhorses?\b"
     r"|\bhorses?\b[^?]*\bwon'?t (?:load|get in|go in)\b",
     "Loading a horse into a trailer: practice before you need it. A trailer hitched and steady, the inside light "
     "and open, hay in front. Lead it straight in, walking beside its shoulder, not in front of it, and never get "
     "trapped between it and the wall; reward each step forward, and back off pressure the moment it tries. Tie "
     "it only once the butt bar or door is closed, and untie before opening it to unload."),
    (r"\bcoggins\b",
     "A Coggins test is a blood test for equine infectious anemia (EIA), an incurable virus spread by biting flies. "
     "Most states require a negative test within the last year (some 6 months) to travel, show, sell or board a "
     "horse. Your vet draws it."),
    (r"\bstrangles\b",
     "Strangles is a contagious bacterial infection (Streptococcus equi): fever, thick nasal discharge, and swollen, "
     "abscessing lymph nodes under the jaw. Call your vet, isolate the horse right away, and keep separate buckets, "
     "tools and clothes; it spreads on hands, water and tack. Most recover in weeks; some stay carriers. New "
     "horses get quarantined for this reason."),
)

# Ducks, geese, turkeys, guineas, quail and game birds, checked after `HORSES` (a poultry sweep, 2026-12-12: 15 of 40
# went to the model and three more were answered "No flock in MIA yet").
FOWL = (
    (r"\bbest\b[^?]*\bduck breeds?\b|\bduck breeds?\b[^?]*\b(?:best|eggs?|laying)\b",
     "Duck breeds for eggs: Khaki Campbell and Indian Runner (250 to 300 a year), Welsh Harlequin, Magpie and Ancona "
     "(200 to 250, calmer, decent meat too). For meat: Pekin (fast, white), Muscovy (lean, quiet, a different "
     "species), Rouen (slow, big). Saxony and Silver Appleyard do both."),
    (r"\bducks?\b[^?]*\bchicken feed\b|\bchicken feed\b[^?]*\bducks?\b",
     "Ducks can eat chicken feed, with two cautions: ducklings need more niacin than chick starter gives (add "
     "brewer's yeast, about 1 tablespoon per cup of feed, for the first 10 weeks), and medicated chick starter is "
     "made for chicks (ducks eat more of it; unmedicated is safer). Layer feed is fine for laying ducks, and always "
     "with water deep enough to dunk their heads."),
    (r"\bniacin\b",
     "Ducklings need niacin (vitamin B3) at about two to three times a chick's level for their legs and bones to grow "
     "right: without it they go weak-legged and bowed. Add brewer's yeast (about 1 tablespoon per cup of feed) or a "
     "niacin supplement to the water for the first 8 to 10 weeks, or use a waterfowl starter."),
    (r"\b(?:tell|sex\w*)\b[^?]*\b(?:male|female|drake|hen|sex)\b[^?]*\bducks?\b|\bducks?\b[^?]*\b(?:male|female|drake|boy|girl)\b",
     "Telling drakes from ducks (most breeds, from about 8 to 12 weeks): the voice: females quack loudly, drakes "
     "give a raspy, quiet call; drakes grow a curled feather at the tail (the drake feather); drakes of colored "
     "breeds often have a green head. Muscovies: males are much bigger with more red on the face. Vent sexing for "
     "ducklings, by someone trained."),
    (r"\bhow cold\b[^?]*\bducks?\b|\bducks?\b[^?]*\b(?:cold|freez\w*)\b[^?]*\b(?:handle|tolerate|stand)\b",
     "Ducks handle cold well, down to about 0 F and below with a dry, draft-free shelter and deep straw: their down "
     "and oil keep them warm. Watch their feet on ice and snow (straw paths help) and keep unfrozen water for "
     "dunking their heads. Below about 20 F, shut them in at night."),
    (r"\bbest\b[^?]*\bgoose breeds?\b|\bgoose breeds?\b|\bbreeds? of geese\b",
     "Goose breeds: Embden and Toulouse for meat (big, calm), African and Chinese for guarding and weeding (loud, "
     "alert), Pilgrim (calm, the sexes different colors), and Sebastopol for show. Chinese and African lay the most "
     "eggs."),
    (r"\bgeese\b[^?]*\b(?:guard|protect\w*|watch)\b|\bguard geese\b",
     "Geese as guards: they're loud alarms and will chase off hawks, small predators and people, especially Chinese "
     "and African geese. A pair or a few work best. They don't stop coyotes or dogs, and they can be aggressive to "
     "visitors and children in spring nesting season."),
    (r"\bhow many eggs\b[^?]*\bgeese\b|\bgeese\b[^?]*\blay\w*\b",
     "Geese lay seasonally, in spring: about 20 to 60 eggs a year by breed (Chinese up to 60 or more, Embden and "
     "Toulouse 20 to 40), starting in their first or second spring. Geese often go broody and are good mothers."),
    (r"\bhow many eggs\b[^?]*\bquails?\b|\bquails?\b[^?]*\blay\w*\b",
     "Coturnix quail lay about 250 to 300 small eggs a year, one a day in their prime, starting at only 6 to 8 weeks "
     "old, with 14 to 16 hours of light. About 4 or 5 quail eggs equal one chicken egg. Bobwhites lay seasonally, far "
     "fewer."),
    (r"\b(?:how long|when|age)\b[^?]*\bturkeys?\b[^?]*\b(?:butcher|process\w*|harvest)\w*\b|\bturkeys?\b[^?]*\bready\b",
     "Turkeys for the table: broad-breasted whites at about 14 to 18 weeks (hens 14 to 16, toms 16 to 20), 15 to 30 "
     "lb live; heritage breeds about 24 to 28 weeks. Count back from the day you want them. Broad-breasted toms "
     "kept too long get too heavy for their legs."),
    (r"\bheritage turkeys?\b|\bheritage\b[^?]*\bturkeys?\b",
     "A heritage turkey is an older breed that mates naturally, lives long and grows slowly (Bourbon Red, Narragansett, "
     "Standard Bronze, Royal Palm, Black Spanish): it forages well, flies a bit, and can raise its own poults. "
     "Broad-breasted whites grow much faster but can't breed without help."),
    (r"\b(?:space|room)\b[^?]*\bturkeys?\b|\bturkeys?\b[^?]*\b(?:space|room)\b",
     "Turkeys need room: about 6 to 10 square feet each in a shelter (broad-breasted toms more), with roosts 2 to 3 "
     "ft high, and 75 to 100 square feet each outdoors. Poults about 1 square foot for the first weeks, more "
     "as they grow."),
    (r"\b(?:raise|keep\w*|start)\b[^?]*\bguinea(?:s| fowl| hens)?\b|\bguinea (?:fowl|keets)\b[^?]*\b(?:raise|keep)\b",
     "Raising guinea fowl: keets in a brooder at 95 F, down 5 F a week, on a 24 to 28% game bird starter, and on "
     "paper towels at first. Keep them in their coop 4 to 6 weeks so they learn it's home, then let them out a few at "
     "a time near dusk. They roost in trees if allowed, are hard to catch, and are noisy."),
    (r"\bguinea(?:s| fowl)?\b[^?]*\bticks?\b|\bticks?\b[^?]*\bguinea\w*\b",
     "Guinea fowl do eat a lot of ticks, grasshoppers and other bugs as they range: a flock of a dozen can make a "
     "real difference over an acre or two in a season. They keep at it only if they free-range daily, and they "
     "don't scratch up gardens as chickens do."),
    (r"\b(?:loud|noisy|noise)\b[^?]*\bguinea\w*\b|\bguinea\w*\b[^?]*\b(?:loud|noisy|noise)\b",
     "Guinea fowl are very loud: they shriek at anything new (people, cars, hawks, other animals), which makes them "
     "good alarms and bad neighbors. Hens make a two-note \"buck-wheat\" call; males only the one-note cry. Not for "
     "close-in neighborhoods."),
    (r"\b(?:raise|keep\w*)\b[^?]*\bpheasants?\b",
     "Raising pheasants: chicks like quail or turkeys (a brooder at 95 F, down 5 F a week, 28% game bird starter), "
     "then a covered flight pen with plenty of room (about 25 square feet each by 6 weeks, more for adults) and "
     "cover to hide in, since they peck each other when crowded. Releasing them may need a state permit."),
    (r"\bpea(?:fowl|cocks?|hens|chicks)\b",
     "Raising peafowl: big, long-lived (20 years) and loud, especially in spring. Chicks like turkey poults (a 28% "
     "game bird starter). Adults need a tall pen (at least 100 square feet a bird, 8 ft high) for 6 to 8 weeks so "
     "they learn home, then they may free-range and roost high in trees. Males' trains need room."),
    (r"\bclip\w*\b[^?]*\bducks?(?:'s|s')? wings?\b|\bclip\w*\b[^?]*\bwings?\b[^?]*\bducks?\b",
     "Clipping a duck's wing: most domestic breeds can't fly anyway (Muscovies, Calls and some lighter breeds can). "
     "Hold the duck calmly, spread one wing, and cut the long primary flight feathers (the outer ten) about halfway, "
     "well below where the quill turns pink, with sharp scissors. One wing unbalances it. They grow back at the "
     "next molt."),
)

# Rabbits, checked after `FOWL` (a rabbit sweep, 2026-12-12: 19 of 40 went to the model, and "why did my doe eat her
# babies?" got a goat's pregnancy: the older row in `STOCK` now takes "doe" too). The older rabbit rows in `STOCK` keep
# breeds, breeding, cages, heat, weaning and a doe eating her kits.
RABBITS = (
    (r"\bhow much\b[^?]*\b(?:feed|pellets)\b[^?]*\brabbits?\b|\brabbits?\b[^?]*\bhow much\b[^?]*\b(?:feed|eat|pellets)\b|\bhow much (?:should|does|do|will) (?:a |my |the |our )?rabbits? eat\b",  # should eat: sweep 541
     "Feeding a rabbit: about 1 oz of pellets per pound of body weight a day for a resting adult (a 10 lb rabbit, about "
     "6 to 8 oz), all they'll eat for a doe with a litter and for growing fryers, plus free grass hay and clean water. "
     "A doe and litter of 8 to weaning eats about 50 lb of pellets."),
    (r"\brabbits?\b[^?]*\bhay\b[^?]*\b(?:only|alone|just)\b|\b(?:only|just)\b[^?]*\bhay\b[^?]*\brabbits?\b",
     "Rabbits can live on good hay plus greens, but a meat rabbit raised on hay alone grows slowly and a doe with a "
     "litter won't milk well. Pellets (16 to 18% protein) or a mix of hay, fresh forage, grains and greens fills "
     "the gap. Change feeds slowly."),
    (r"\b(?:keep|stay)\w*\b[^?]*\brabbits?\b[^?]*\b(?:warm|winter|cold)\b|\brabbits?\b[^?]*\b(?:in (?:the )?winter|cold)\b|\brabbits?\b[^?]*\b(?:water|bottle|crock)\b[^?]*\bfr[oe]z\w*\b",
     "Rabbits handle cold far better than heat: healthy adults are fine to about 0 F or below if they're out of wind, "
     "rain and drafts, with deep hay to burrow in. Cover the hutch's windward sides (leave air), check water often "
     "(a heated bottle or two bottles swapped), and give kits a well-bedded nest box, moved indoors in deep cold."),
    (r"\bkits?\b[^?]*\beyes\b|\beyes\b[^?]*\bkits?\b|\bbaby rabbits?\b[^?]*\beyes\b|\b(?:bunnies|bunny)\b[^?]*\beyes\b",
     "Kits open their eyes at about 10 to 12 days, start leaving the nest box at about 3 weeks, nibble pellets and hay "
     "then, and are weaned at 6 to 8 weeks."),
    (r"\bwhen\b[^?]*\bnest box\b|\bnest box\b[^?]*\bwhen\b",
     "Put the nest box in on about day 27 or 28 after breeding (kindling is about day 31), with clean straw or hay; "
     "she'll pull fur to line it. Too early and she uses it as a toilet. Take it out at about 3 to 4 weeks."),
    (r"\bfalse pregnan\w*\b|\bpseudo ?pregnan\w*\b|\bdoe\b[^?]*\b(?:building|making|pulling fur for) (?:a |her )?nest\b[^?]*\bnot pregnant\b",
     "A false pregnancy in a doe: after a sterile mating (or being mounted by another doe), she acts pregnant, pulling "
     "fur and building a nest at about day 16 to 18 instead of 28 to 31. It passes on its own; breed her again "
     "after about 18 days."),
    (r"\bsnuffles\b|\bpasteurell\w*\b|\brabbits?\b[^?]*\b(?:runny|snotty|snot\w*|drippy) nose\b",
     "Snuffles is Pasteurella, a bacterial respiratory infection: sneezing, thick white nasal discharge, matted front "
     "paws from wiping. Isolate the rabbit, improve ventilation (ammonia from urine sets it off), and ask a vet about "
     "antibiotics; many stay carriers, so breeders often cull. Keep a clean, airy rabbitry."),
    (r"\bear mites?\b|\bear canker\b|\brabbits?\b[^?]*\b(?:crusty|scabby) ears?\b|\brabbits?\b[^?]*\b(?:is |keeps? )?shak\w* (?:its|her|his) head\b",
     "Ear mites in rabbits: brown crusty scabs inside the ear, head shaking and scratching. Treat with a vet-advised "
     "ivermectin or selamectin, or oil in the ear to smother them, and never pick the crusts off (it hurts and "
     "bleeds). Treat every rabbit in contact and clean the cages."),
    (r"\brhdv?2?\b|\brabbit hemorrhagic\b",
     "RHDV2 (rabbit hemorrhagic disease) is a highly contagious, usually fatal virus of rabbits, wild and domestic, now "
     "across much of the US. Rabbits often die suddenly, sometimes bleeding from the nose. It's reportable: call your "
     "vet and state veterinarian. A vaccine is available through vets; biosecurity: no wild rabbit contact, clean "
     "shoes and hands, no foraged greens from where wild rabbits feed."),
    (r"\bcoccidi\w*\b[^?]*\brabbits?\b|\brabbits?\b[^?]*\bcoccidi\w*\b",
     "Coccidiosis in rabbits is a gut parasite (or a liver form): diarrhea, pot belly, poor growth and deaths in "
     "young kits around weaning. Clean cages and feeders, keep droppings away from feed, and treat with a vet-advised "
     "sulfa drug or toltrazuril (some pellets include a coccidiostat). Wire floors help."),
    (r"\bsore hocks?\b|\bpododermatitis\b|\brabbits?\b[^?]*\bsores? on (?:its|her|his|the) (?:hocks?|back feet|feet|heels?)\b",
     "Sore hocks: sores and lost fur on the bottom of a rabbit's back feet, from wire floors, wet bedding, being "
     "heavy, or thin foot fur (Rex). Give it a resting board or mat to sit on, clean and dry bedding, and clean "
     "the sores; an infected or swollen hock needs a vet."),
    (r"\btrim\w*\b[^?]*\brabbit'?s?\b[^?]*\bnails?\b|\brabbit'?s? nails?\b",
     "Trimming a rabbit's nails: hold it securely on your lap or wrapped in a towel, and clip just the tip of each "
     "nail, past the pink quick (shine a light through dark nails to see it). Styptic powder or cornstarch stops "
     "bleeding. Every 4 to 8 weeks; caged rabbits need it more."),
    (r"\brabbit manure\b|\bbunny (?:poop|manure|berries)\b",
     "Rabbit manure is a cold manure: you can put it straight on the garden without burning plants, rich in "
     "nitrogen and phosphorus. Spread it around plants or work it in; worms beneath the cages turn it into castings. "
     "Wash produce that grows touching it."),
    (r"\b(?:raise|keep\w*|put)\b[^?]*\brabbits?\b[^?]*\bpasture\b|\bpastured rabbits?\b",
     "Rabbits on pasture: a floorless or wire-floored tractor (rabbits dig, so wire on the bottom with holes they can "
     "graze through), moved daily to fresh grass, with shade, water, a hide box and some pellets. Grass-fed fryers "
     "grow slower. Watch for heat, predators and coccidiosis."),
    # an eightieth mixed day (2026-12-15): a matted angora goes to its own row in GOATS_TWO
    (r"^(?![^?]*\b(?:matted|mats|tangled|felted)\b)[^?]*?\bangora\b",
     "Angora rabbits grow wool, not fur, harvested every 3 to 4 months by plucking (when it loosens, English and "
     "French) or shearing (German and Giant). They need grooming every week or two so the wool doesn't mat, a clean "
     "dry cage, and high-fiber hay against wool block. About 8 to 16 oz of wool a year, spun into soft yarn."),
    (r"\brabbits?\b[^?]*\bchickens?\b|\bchickens?\b[^?]*\brabbits?\b",
     "Rabbits and chickens together: possible but not ideal. Chickens peck at rabbits and their droppings carry "
     "diseases rabbits catch (coccidia, Pasteurella), and rabbits dig. Keep them in separate pens side by side; a "
     "rabbit hutch above a chicken run works."),
    (r"\b(?:tell|know)\b[^?]*\brabbit\b[^?]*\bpregnant\b|\bpregnan\w*\b[^?]*\brabbit\b|\bpalpat\w*\b",
     "Telling if a doe is pregnant: palpate her belly gently at 10 to 14 days after breeding: with her head toward you "
     "and her body steadied, slide a thumb and fingers along the lower belly in front of her hips and feel for "
     "marble-sized grapes in a row. Or test-breed her back at 2 weeks (a pregnant doe often refuses). Weight gain "
     "and nest building near the end tell too."),
)

STOCK = (
    # rabbits, ducks, turkeys, quail, guineas and geese (a small stock sweep, 2026-12-11: they went to a gestation or
    # "which animal?"), first
    (r"\bwhat (?:do|should|can) (?:i )?(?:rabbits?|bunn(?:y|ies)) eat\b|\b(?:feed\w*)\b[^?]*\b(?:rabbits?|bunn(?:y|ies))\b(?![^?]*\bto\b)",
     "Feeding rabbits: unlimited grass hay (timothy or orchard grass; alfalfa for growing kits and nursing does) is "
     "the base, plus a measured pellet ration (about 1/4 to 1/2 cup a day for a medium adult, free-choice for "
     "nursing does and growing fryers), clean water always, and a handful of greens. New foods slowly: a sudden "
     "change upsets their gut. No iceberg lettuce, no bread or sweets, no moldy hay."),
    (r"\b(?:sex\w*|tell (?:the )?(?:sex|gender)|tell (?:if|whether) (?:a |my )?(?:rabbit|bunny) is (?:a )?(?:boy|girl|buck|doe))\b[^?]*\b(?:rabbits?|bunn(?:y|ies)|kits?)\b|\bis (?:my |the )?(?:rabbit|bunny) (?:a )?(?:boy|girl|buck|doe)\b",
     "Sexing a rabbit: hold it on its back in your lap, its head toward you, and gently press either side of the "
     "genital opening. A buck shows a round tube (a circle with a hole), a doe a slit (a V or a line) that points "
     "toward the tail. Easiest at about 8 weeks; on older bucks the testicles are plain. Kits are hard to tell before "
     "about 4 to 6 weeks: check again before you sell or separate them."),
    (r"\b(?:gi|gut|gastrointestinal) stasis\b|\b(?:rabbit|bunny)\b[^?]*\b(?:no poop|not pooping|stopped pooping|(?:isn'?t|is not|hasn'?t been|won'?t) pooping|bloat\w*)\b"
     r"|\b(?:rabbit|bunny)\b[^?]*\b(?:isn'?t|is not|not|stopped|won'?t|quit) eating\b",  # a rabbit not eating (a seventh mixed sweep)
     "GI stasis is a rabbit's gut slowing or stopping: it stops eating and pooping (or the droppings shrink), sits "
     "hunched and may grind its teeth in pain. It's an emergency: a rabbit can die within a day or two. Call a vet "
     "who sees rabbits now. While you reach one: keep it warm, offer hay, fresh greens and water, and encourage it to "
     "move. Prevent it with plenty of hay, water and slow diet changes."),
    (r"\b(?:rabbits?|bunn(?:y|ies)|hutch(?:es)?)\b[^?]*\b(?:cool|heat|hot|summer)\b|\b(?:cool|heat)\b[^?]*\b(?:rabbits?|bunn(?:y|ies))\b",
     "Keeping rabbits cool: over about 85 F is dangerous for them. Full shade, air moving (a fan near, not on them), "
     "a frozen water bottle or a ceramic or stone tile to lie on, cool water always (two bottles, in case one runs "
     "dry), and hutches off hot metal roofs. Wet their ears with cool water in a heat wave. A rabbit lying flat, "
     "panting with a wet nose or drooling is overheating: cool it slowly and call a vet."),
    (r"\b(?:rabbit )?colon(?:y|ies)\b[^?]*\brabbits?\b|\brabbits?\b[^?]*\bcolon(?:y|ies)\b",
     "A rabbit colony is rabbits raised together on the ground in a pen (often with a wire or buried-mesh floor so "
     "they can't dig out) rather than each in its own cage. Less work and happier rabbits, but harder to track "
     "litters, sickness and who bred whom, more fighting among bucks, and the does can't be bred on a schedule. "
     "Usually one buck with several does, or the buck kept apart and brought in. Predator-proof the whole pen."),
    (r"\b(?:best|good|which)\b[^?]*\bmeat rabbits?\b|\bmeat rabbit breeds?\b|\brabbit breeds?\b[^?]*\bmeat\b",
     "Meat rabbit breeds: New Zealand (white or red) and Californian are the classics: fast growth, big litters and "
     "about 5 lb live at 10 to 12 weeks. Champagne d'Argent, American Chinchilla and Silver Fox are good heritage "
     "choices. Crossing a New Zealand and a Californian gives vigorous fryers. Start from a breeder with records of "
     "litter size and growth, not a pet store."),
    # sweep 542: a duck's or goose's minerals, geese per acre (the model's)
    (r"\b(?:do|does|what)\b[^?]*\b(?:ducks?|ducklings?|geese|goose|goslings?)\b[^?]*\bminerals?\b|\bminerals?\b[^?]*\b(?:ducks?|geese)\b",
     "Minerals for ducks and geese: a waterfowl or layer feed already has them, with brewer's yeast for niacin in a "
     "chicken feed. Add insoluble grit (they need it to grind food, more so on grain) and oyster shell in its own dish "
     "for layers. No livestock mineral block: it isn't made for birds."),
    (r"\bhow many (?:geese|goose)\b[^?]*\b(?:per |an |one |the |each )?acres?\b|\bhow much (?:pasture|grass|land|room|space) (?:do|does) (?:geese|a goose)\b",
     "Geese on pasture: about 10 to 20 per acre of good grass (fewer in a dry summer or on thin grass), moved before "
     "it's grazed short; they eat tender grass most and leave tough stems. Add feed in winter and for laying and "
     "goslings, and give them shade and water deep enough to dip their heads."),
    (r"\bwhat (?:do|should|can) (?:i )?(?:ducks?|ducklings?) eat\b|\bfeed\w*\b[^?]*\bducks?\b(?![^?]*\bto\b)",
     "Feeding ducks: a waterfowl feed, or a chicken layer feed for laying ducks with brewer's yeast added for niacin "
     "(about 1 tablespoon a cup) since ducks need more than chickens; unmedicated starter for ducklings. Always with "
     "water deep enough to dip the bill: they choke on dry feed without it. Grit, oyster shell for layers, and greens, "
     "slugs and bugs they forage. No bread: it fills them with nothing."),
    (r"\bducks?\b[^?]*\b(?:warm|winter|cold|freez\w*|heated)\b|\b(?:winter|cold)\b[^?]*\bducks?\b|\bducks?'? water\b[^?]*\bopen\b",  # heated, open water: sweep 475
     "Ducks in winter: they're hardy (their down keeps them warm well below freezing), so they need a dry, "
     "draft-free, ventilated house with deep straw bedding, not heat. Keep their water open with a heated base and "
     "let them dunk their heads, but not bathe in very cold snaps, since wet feathers can freeze. Straw on snow "
     "protects their feet; a bit more feed and some scratch at dusk."),
    (r"\b(?:best|good|which)\b[^?]*\b(?:laying |egg )?ducks?\b[^?]*\b(?:lay\w*|eggs?)\b|\bbest laying duck\b",
     "The best laying ducks: Khaki Campbell (about 300 eggs a year), Indian Runner (250 to 300, upright and great "
     "foragers), Welsh Harlequin and Magpie (about 250 and calm); Ancona and Silver Appleyard lay well and dress out "
     "for meat too. Pekins lay some but are mostly for meat. They lay early in the morning, so keep them in until "
     "about 9 am or you'll be hunting for eggs."),
    (r"\b(?:sex\w*|tell (?:the )?(?:sex|gender)|male or female|drakes? (?:or|from) hens?)\b[^?]*\bducks?(?:lings?)?\b|\bducks?\b[^?]*\b(?:male or female|drake or (?:a )?hen)\b",
     "Sexing ducks: by voice from about 5 to 8 weeks: hens quack loudly, drakes give a soft raspy rasp. By "
     "feathers from about 4 months: drakes grow a curled tail feather (the drake feather) and, in many breeds, "
     "brighter colors. Vent sexing ducklings is possible but takes a practiced hand."),
    (r"\bducks?\b[^?]*\b(?:limp\w*|lame|can'?t walk|won'?t walk|bumble ?foot)\b",
     "A limping duck: look at the foot first: a swollen pad with a scab is bumblefoot (an infection from rough "
     "ground or a cut), a splinter or cut, or a sprain from a fall. Ducklings with weak legs often need more niacin "
     "(brewer's yeast in the feed). Keep it in a clean, soft-bedded pen with water to swim, which takes weight off. "
     "Swelling, heat, not eating or a leg at an odd angle: a vet."),
    (r"\bangel wing\b|\bslipped wing\b|\bairplane wing\b",
     "Angel wing: a duck's or goose's wing feathers twist out away from the body as they grow, usually from too much "
     "protein or energy in the feed of fast-growing young birds. Caught early (while the feathers grow, around 3 to "
     "6 weeks), wrap the wing in its normal folded position with vet wrap for a few days and switch to a lower-"
     "protein feed with more greens. Once grown it's permanent, though the bird lives fine."),
    (r"\b(?:ducks?|ducklings?|geese|goslings?|turkeys?|poults?)\b[^?]*\bheat lamps?\b|\bheat lamps?\b[^?]*\b(?:ducks?|ducklings?|geese|turkeys?)\b",
     "Grown ducks, geese and turkeys don't need heat: a dry, draft-free house is enough. Babies do: about 90 F "
     "(ducklings, goslings) or 95 F (poults) the first week, 5 F less each week until feathered. A heat plate or "
     "brooder plate is safer than a heat lamp, which starts barn fires; if you use a lamp, clamp it and wire it "
     "twice, never near bedding."),
    (r"\bturkeys?\b[^?]*\b(?:start (?:to )?lay\w*|lay eggs|how many eggs)\b|\bwhen (?:do|will) turkeys? (?:start )?lay\b",
     "Turkeys start laying at about 7 months (heritage hens), in spring as the days lengthen, often 2 to 3 eggs a "
     "week through the season, about 80 to 100 a year. Broad-breasted turkeys can lay but can't mate naturally. "
     "Their eggs are bigger than chickens' and taste about the same; they hatch in about 28 days."),
    (r"\bwhat (?:do|should|can) (?:i )?(?:turkeys?|poults?) eat\b|\bfeed\w*\b[^?]*\bturkeys?\b(?![^?]*\bto\b)",
     "Feeding turkeys: poults a turkey or game bird starter at about 28% protein (chick starter is too low), then a "
     "grower around 20%, and a finisher or layer feed for adults; with pasture, bugs and greens they forage. Grit, "
     "fresh water always. Broad-breasted birds grow fast: hold back on rich feed as they near butcher weight so "
     "their legs hold up."),
    (r"\bturkeys?\b[^?]*\b(?:with|and|together)\b[^?]*\bchickens?\b|\bchickens?\b[^?]*\b(?:with|and|together)\b[^?]*\bturkeys?\b",
     "Turkeys with chickens: many people keep them together without trouble, but chickens can carry blackhead "
     "(histomoniasis) through their cecal worms with no sign, and it often kills turkeys. Safest is separate houses "
     "and ground, turkeys never on ground chickens used in the last few years; if together, worm the chickens and "
     "watch the turkeys. Feed them their own higher-protein feed."),
    (r"\bblackhead\b|\bhistomon\w*\b",
     "Blackhead (histomoniasis) is a parasite disease of turkeys, spread through the cecal worm's eggs in soil, often "
     "from chickens that carry it without getting sick. Signs: droopy, sleepy birds with sulfur-yellow droppings, "
     "dying within days. There's no approved treatment for meat birds in the US now, so prevention is it: turkeys kept "
     "off chicken ground, clean dry litter, and the chickens wormed. Call a vet or the state poultry lab on a loss."),
    (r"\bquail\b[^?]*\b(?:space|room|how big|square f(?:ee|oo)t|cage size)\b|\b(?:space|room)\b[^?]*\bquail\b|\bhow many quail\b[^?]*\b(?:per|in an?|to an?|for an?)\b[^?]*\b(?:cages?|hutch(?:es)?|pens?|coops?)\b",  # per cage: sweep 543
     "Quail (Coturnix) need about 1 square foot each in a cage or hutch, more if they're kept on the "
     "ground, with a low roof (about 12 in, or a soft netting top) since they flush straight up and hurt their heads. "
     "Wire floors with a smaller mesh, a dust bath, and some cover to hide in keep them calm."),
    (r"\bwhat (?:do|should|can) (?:i )?quail eat\b|\bfeed\w*\b[^?]*\bquail\b(?![^?]*\bto\b)",
     "Feeding quail: a game bird or turkey starter (about 24 to 28% protein) for chicks, ground fine, then a game "
     "bird feed at about 20 to 24% for adults, with oyster shell for layers and grit. Fresh water in a shallow "
     "waterer (marbles in it for chicks so they can't drown). Greens and mealworms as treats."),
    (r"\bguinea(?: fowl|s| hens?)?\b",
     "Guinea fowl: get a group of at least 6 to 10 (they're flock birds and do best together), started as keets in a "
     "brooder like chicks. They eat ticks and bugs over a wide range and sound off at anything new, but they're loud, "
     "roam far and roost in trees unless kept in their house for a few weeks first so they learn where home is. They "
     "lay seasonally in hidden nests."),
    (r"\bgeese\b[^?]*\b(?:guard|protect\w*|watch\w*)\b|\bgoose\b[^?]*\b(?:guard|protect\w*)\b|\bguard (?:geese|goose)\b",
     "Geese as guards: they're loud alarms, honking at strangers, and a gander will chase people, dogs and small "
     "predators off. They won't stop a coyote, fox or dog pack at night, so they still need shutting in. A pair or a "
     "small flock works best; Chinese and African geese are the noisiest. Teach children to be careful around a "
     "gander in spring."),
    (r"\bwhat (?:do|should|can) (?:i )?(?:geese|goose|goslings?) eat\b|\bfeed\w*\b[^?]*\b(?:geese|goslings?)\b(?![^?]*\bto\b)",
     "Feeding geese: mostly grass: they're grazers, and a few geese on good pasture need little else in the growing "
     "season. Goslings an unmedicated waterfowl or chick starter with brewer's yeast for niacin, then grower; adults "
     "a waterfowl or layer feed in winter and laying season, grit, and water deep enough to dip their heads."),
    (r"\b(?:keep|protect)\w*\b[^?]*\bpredators?\b[^?]*\b(?:birds?|chickens?|ducks?|flock|poultry|coop|geese|turkeys?)\b|"
     r"\bpredators?\b[^?]*\b(?:away from|out of)\b[^?]*\b(?:birds?|chickens?|ducks?|flock|poultry|coop)\b|"
     r"\b(?:keep|protect)\w*\b[^?]*\b(?:birds?|chickens?|ducks?|flock|poultry|coop|geese|turkeys?)\b[^?]*\bpredators?\b",
     "Keeping predators off your birds: shut them in at night, every night, in a house with 1/2 in hardware cloth "
     "(never chicken wire, which raccoons tear) over every opening, and latches a raccoon can't work (a carabiner). "
     "Bury an apron of wire a foot out round the run, or bury it 12 in deep, and cover the run against hawks and owls. "
     "An electric wire outside, a guardian dog, and no feed left out help. Know what struck by the signs (missing "
     "heads: raccoon; whole birds gone: fox or coyote) and fix that gap."),
    # fencing for each kind (a fencing and pasture sweep, 2026-12-11: they went to a gestation), first
    (r"\b(?:fenc\w*|strands?|hot wire)\b[^?]*\b(?:cattle|cows?|beef|steers?|heifers?|bulls?)\b|\b(?:cattle|cows?|steers?)\b[^?]*\bfenc\w*\b",
     "Fencing for cattle: 4 to 5 strands of barbed wire, or woven wire, about 4.5 ft tall; for electric, 2 strands "
     "work for trained cows (about 20 and 32 in up), 3 for calves and cows with calves, high-tensile at about 4,000 "
     "volts or more. Cattle respect a well-built electric fence once trained to it in a small pen first. Bulls "
     "need stronger: 5 to 6 ft and more strands."),
    (r"\b(?:fenc\w*|strands?|hot wire)\b[^?]*\bsheep\b|\bsheep\b[^?]*\bfenc\w*\b",
     "Fencing for sheep: woven wire about 4 ft tall with small openings low down, or 5 to 7 strands of electric "
     "(the lowest about 6 in up, closer spacing near the ground) or electric netting; their wool insulates, so they "
     "need a strong charger and a strand at nose height. Barbed wire tangles in fleece: skip it. Good fence keeps "
     "dogs and coyotes out too."),
    (r"\b(?:fenc\w*|strands?|hot wire)\b[^?]*\bhorses?\b|\bhorses?\b[^?]*\bfenc\w*\b",
     "Fencing for horses: about 5 ft tall, highly visible and without anything to catch a leg: wood board, vinyl, "
     "no-climb woven wire (2 by 4 in openings) or electric tape or braid, never barbed wire or bare high-tensile "
     "they can't see. A strand of electric along the top stops leaning and chewing. Corners rounded or wide, and gates "
     "where horses won't be trapped."),
    # goats and sheep (a goat and sheep sweep, 2026-12-11: each went to the model), first: never a gestation for care
    (r"\bhow often (?:should|do) (?:i|we|you) trim (?:my |the |a )?(?:goat|sheep)(?:'?s)? hooves\b",
     "Hoof trimming: about every 4 to 8 weeks for goats (every 6 to 10 for sheep), more often on soft ground or past"
     "ure, less on rocky ground. Trim when the hoof wall curls over the sole or the toes grow long. Watch for limpin"
     "g or a foul smell between the toes (foot rot or scald)."),
    (r"\bwhat (?:do|should) (?:goats|my goats|i feed (?:my )?goats|we feed (?:our )?goats) (?:eat|need)?\b",
     "What goats eat: mostly browse and forage: brush, weeds, leaves, and good grass or mixed hay (about 3 to 4 perc"
     "ent of their weight a day, 4 to 5 lb for a full-size goat). Loose goat minerals (with copper, never sheep mine"
     "rals) and baking soda free-choice, clean water always. Grain only for milkers, late-pregnant does and growing "
     "kids; bucks and wethers need little or none (too much causes urinary stones in males). Change feed slowly."),
    (r"\bwhy (?:is|does) (?:my |the |a )?(?:goat|sheep|lamb|kid) (?:keep )?cough\w*\b|"
     r"\b(?:my |the |a )?(?:goat|sheep|lamb)s? (?:is|are|keeps?) coughing\b",
     "A coughing goat or sheep: dusty hay or bedding is the common harmless cause (a few coughs at feeding). With fe"
     "ver (over about 103.5 F), runny nose, fast breathing or off feed, it's likely pneumonia: a vet and antibiotics"
     " soon, especially in kids. A long dry cough with weight loss may be lungworm (a fecal test). Good ventilation "
     "without drafts helps prevent it."),
    (r"\bhow (?:do|can|should) (?:i|we|you) (?:treat|help) (?:a |my )?(?:goat|sheep|lamb|kid) (?:with |that has |for )?bloat\b|\bhow (?:do|can|should) (?:i|we|you) treat bloat in (?:a |my )?(?:goat|sheep)\b|\b(?:my )?(?:goat|sheep) is bloated\b",
     "Bloat in a goat or sheep: a tight, swollen left side, distress, grinding teeth: it can kill within hours. Call"
     " the vet now. Meanwhile keep her standing and walking, massage the left side, and if you have it, drench with "
     "a bloat treatment (poloxalene) or about 100 ml of vegetable oil. Free gas bloat may need a stomach tube. Cause"
     "s: grain overload or wet, lush legumes; prevent with hay first and slow changes."),
    (r"\bwhat is (?:enterotoxemia|overeating disease|entero)\b|\bcd ?(?:&|and) ?t\b",
     "Enterotoxemia (overeating disease): bacteria (Clostridium perfringens type C and D) in the gut multiply after "
     "a sudden rich meal (grain, lush pasture, a feed change) and release toxins; it often kills the best-fed kid or"
     " lamb suddenly. Prevention is the CD&T vaccine: kids and lambs at about 4 to 6 weeks with a booster 3 to 4 wee"
     "ks later, and adults once a year (does and ewes a month before birth to protect the young). Treatment is antit"
     "oxin from the vet, fast."),
    (r"\bwhy (?:is|are) (?:my |the |a )?(?:goats?|sheep) (?:losing|lose) (?:hair|its hair|their hair|fur|wool)\b|"
     r"\b(?:goats?|sheep|does|bucks?)\b[^?]*\b(?:has|have|got) (?:lice|mites)\b"
     r"|\bgoats?\b[^?]*\b(?:is |are )?(?:losing|lost) (?:its |her |his |their )?(?:hair|fur)\b"
     r"|\b(?:goats?|sheep)\b[^?]*\b(?:is |are |keeps? )?(?:rubbing|scratching) (?:on|against|itself)\b",
     "A goat losing hair: often lice or mites (itching, rubbing, a rough coat in winter), or a copper or zinc defici"
     "ency (a fishtail bald tip on the tail, a faded coat, bald around the eyes: loose goat minerals with copper). A"
     "lso ringworm (round, crusty patches; catching to people) or normal shedding in spring. Look closely in the hai"
     "r along the back and neck for lice."),
    (r"\bhow (?:do|can|should) (?:i|we|you) (?:treat|get rid of|kill) lice (?:on|in) (?:my |the )?(?:goats?|sheep|cattle|cows)\b",
     "Lice on goats or sheep: common in winter. Treat every animal in the group with a pour-on or dust labeled for t"
     "hem (permethrin; ivermectin pour-on for sucking lice), then again in 2 weeks to catch the ones that hatched. F"
     "ollow the label's milk and meat withdrawal times. Good feed and minerals help; lousy animals are often run dow"
     "n."),
    (r"\bhow (?:do|can|should) (?:i|we|you) (?:tell|know) (?:if |when |that )?(?:a |my |the )?(?:goat|doe) is in heat\b"  # "know my goat": sweep 565
     r"|\b(?:goats?|does?)\b[^?]*\b(?:go|come|comes|goes|coming|going) (?:into|in) heat\b|\b(?:goats?|does?)\b[^?]*\bheat (?:cycles?|season)\b"
     r"|\bis (?:my |the |our )?(?:goat|doe) in heat\b",  # when, and is she: sweep 536
     "A doe in heat (every 18 to 21 days, usually in fall and winter; lasting 12 to 36 hours): tail flagging (waggin"
     "g), a slightly swollen, pink vulva with clear discharge, loud bleating, restless, off feed, and very intereste"
     "d in a buck (a buck rag, a cloth rubbed on a buck and kept in a jar, makes her react). Breed her within the da"
     "y."),
    (r"\bhow (?:do|can|should) (?:i|we|you) castrate (?:a |my |the )?(?:goat|buck(?:ling)?|kid|ram|lamb|ram lamb)\b|\bhow (?:do|can|should) (?:i|we|you) band (?:a |my )?(?:goat|buckling|ram lamb|lamb)\b",
     "Castrating a goat kid or lamb: by banding (an elastrator ring over the scrotum above both testicles) between a"
     "bout 1 and 4 weeks old for lambs; for goat kids many wait to 8 to 12 weeks so the urethra grows and urinary st"
     "ones are less likely. Check both testicles are below the band. Give a tetanus shot (CD&T or tetanus antitoxin)"
     " at the time. Older animals: a vet with a burdizzo or surgery."),
    (r"\bwhat is (?:cae|caev|caprine arthritis)\b|\bcae in goats\b",
     "CAE (caprine arthritis encephalitis): a goat virus with no cure, spread mainly from the doe to kids through co"
     "lostrum and milk. Signs: swollen knees and arthritis in adults, a hard udder with little milk, and paralysis i"
     "n young kids. Many infected goats show nothing. Prevent it by buying from tested-negative herds, testing yearl"
     "y, and on positive farms pulling kids at birth and giving heat-treated colostrum and pasteurized milk."),
    (r"\bwhy (?:is|does) (?:my |the )?(?:goat'?s?|cow'?s?) milk (?:taste )?(?:salty|off|bad)\b",
     "Salty milk usually means mastitis (an udder infection), even a mild one with no lumps: test each half with a C"
     "MT (California Mastitis Test) kit. Also late lactation, when milk naturally gets saltier. Off or goaty taste: "
     "a buck nearby, slow cooling (chill it fast in ice water), dirty equipment, or certain weeds."),
    (r"\bhow (?:do|can|should) (?:i|we|you) (?:treat|cure|get rid of) mastitis in (?:a |my )?(?:goat|doe|cow|ewe|sheep)\b|\b(?:my )?(?:goat|doe|cow) has mastitis\b"
     r"|\b(?:goat|doe|ewe)'?s? udder is (?:hard|hot|swollen|lumpy)\b|\b(?:goat|doe|ewe)'?s? milk is (?:clumpy|lumpy|stringy|flaky)\b|\b(?:teats?|udder|quarter)\b[^?]*\b(?:hard and hot|hot and hard|is hot|is hard|swollen)\b|\bmilk\b[^?]*\b(?:has clots|clots in it|has flakes|has strings|has blood|is salty|tastes salty)\b",
     "Mastitis in a goat: a hot, hard, swollen half, clots or blood in the milk, or salty milk; she may run a fever."
     " Strip the infected half out completely several times a day, keep her clean and dry, and call the vet for an a"
     "ntibiotic (often an intramammary tube) and to culture the milk. Throw out milk for the full withdrawal time. A"
     " cold, blue or black udder is gangrenous mastitis: an emergency."),
    (r"\bhow (?:do|can|should) (?:i|we|you) (?:keep|stop) (?:my |the |our )?goats (?:from )?(?:escaping|getting out|jumping (?:the |over the )?fence)\b|"
     r"\b(?:keep|stop)\w*\b[^?]*\bgoats?\b[^?]*\b(?:escap\w*|getting out)\b"
     r"|^\s*(?:my|our|the) goats? (?:keeps?|are|is) (?:escaping|getting out)\b",  # said as it is (an eighth mixed sweep)
     "Keeping goats in: they test everything. Woven wire or cattle/goat panels at least 4 feet tall (higher for jump"
     "ers and Nigerians climb), posts tight with no gaps to squeeze through, and a hot wire on the inside at nose he"
     "ight (about 12 inches) and one along the top. Nothing near the fence to climb on. Gates latched with a clip a "
     "goat can't nose open. A lonely or hungry goat escapes most: keep two or more and enough browse."),
    (r"\bcan (?:goats|sheep) (?:live|be kept|graze|be housed|be pastured) (?:together )?with (?:sheep|goats)\b|\bcan (?:i|we) keep (?:goats and sheep|sheep and goats) together\b",
     "Goats and sheep together: yes, often, since one browses and the other grazes. But feed minerals for sheep wher"
     "e the sheep can reach them: goat minerals have copper that poisons sheep, so put the goats' minerals up high o"
     "r separate them at feeding. Rams and bucks may fight, and goats can bully. They share worms, so a combined wor"
     "ming plan."),
    (r"\bwhat (?:do|can|should) (?:i|we) do with (?:raw|fresh|my|the|our) (?:wool|fleece)\b|\bhow (?:do|can|should) (?:i|we|you) (?:clean|wash|scour) (?:raw wool|(?:a |my |the |raw )?fleece)\b",
     "Raw wool: first skirt it: spread the fleece and pull off dirty, matted edges, belly wool and bits with hay in "
     "them. Wash it in small batches in very hot water (140 F or more) with plenty of dish soap, letting it soak 20 "
     "to 30 minutes without stirring or agitating (that felts it), then lift it, drain, and rinse in water of the sa"
     "me temperature. Dry it flat in the shade. Then card it for spinning or felting, or sell it."),
    (r"\bwhat is fly ?strike\b|\bhow (?:do|can|should) (?:i|we|you) (?:prevent|stop|treat) fly ?strike\b|\bfly ?strike in (?:sheep|lambs|rabbits)\b|"
     r"\b(?:sheep|lambs?|ewes?|rams?|rabbits?)\b[^?]*\b(?:has|have|got) maggots\b|\bmaggots (?:on|in) (?:my |the |a )?(?:sheep|lambs?|ewes?|rabbits?)\b",
     "Fly strike: blowflies lay eggs in wet, dirty wool (often around the tail) and the maggots eat into the living "
     "animal; it can kill within days. Signs: a sheep rubbing, twitching its tail, off alone, a damp, smelly patch. "
     "Shear the area, remove every maggot, clean it, and treat with a fly strike product; call the vet if deep. Prev"
     "ent with crutching (shearing around the tail) before summer, docked tails, worm control so droppings stay firm"
     ", and daily checks in warm weather."),
    (r"\bhow (?:do|can|should) (?:i|we|you) dock (?:a |my |the )?(?:lamb'?s?'?|lambs'?) tails?\b|\bhow (?:do|can|should) (?:i|we|you) band (?:a |my )?lamb'?s? tail\b",
     "Docking lambs' tails: with an elastrator band at 1 to 7 days old (and a tetanus shot or CD&T if the ewe wasn't"
     " vaccinated). Leave the tail long enough to cover the vulva on a ewe lamb and the anus on a ram lamb: band at "
     "the third joint, about where the bare skin under the tail ends. Too short causes prolapse. Hair sheep breeds d"
     "on't need docking."),
    (r"\bhow (?:do|can|should) (?:i|we|you) raise (?:a )?(?:bottle|orphan) (?:lamb|kid|calf)\b|\bhow (?:do|can|should) (?:i|we|you) bottle (?:feed|raise) (?:a )?lamb\b",
     "A bottle lamb: colostrum first, within its first hours (from the ewe, frozen, or a colostrum replacer), about "
     "10 percent of its weight in the first day. Then lamb milk replacer (not calf or goat replacer), warm, from a l"
     "amb nipple: about 4 feedings a day of 6 to 10 oz to start, rising to 3 feedings of up to 16 oz, about 15 to 20"
     " percent of its body weight a day in all. Offer creep feed, hay and water from the first week, and wean at abo"
     "ut 6 to 8 weeks when it's eating well. Keep it warm and dry."),
    (r"\bwhat is pregnancy toxemia\b|\b(?:pregnancy toxemia|ketosis) in (?:sheep|ewes|goats|does)\b",
     "Pregnancy toxemia (ketosis): in the last 4 to 6 weeks before lambing or kidding, a ewe or doe carrying twins o"
     "r triplets can't eat enough energy and breaks down fat too fast. Signs: off feed, standing apart, wobbly, grin"
     "ding teeth, blind-seeming, then down. Call the vet. Give propylene glycol (about 60 ml twice a day) by drench "
     "while you wait. Prevent with good hay and some grain in late pregnancy, more for fat or thin ones."),
    (r"\bwhat (?:breed of )?sheep(?: breed)? (?:is|are) best for (?:a )?(?:small )?(?:farm|homestead)\b|\bwhat(?:'s| is) the best sheep breed for (?:a )?(?:small )?(?:farm|homestead)\b",
     "Sheep for a small farm: hair sheep need no shearing and resist parasites well: Katahdin, Dorper, St. Croix (me"
     "at). For wool: Romney, Corriedale, Shetland (small, hardy, fine fleece), Icelandic (dual purpose). Dual purpos"
     "e: Dorset, Romney. Pick by what you want (meat, wool or both) and your climate; start with ewes and rent or bo"
     "rrow a ram."),
    (r"\bhow (?:do|can|should) (?:i|we|you) wean (?:my |the |our )?(?:goat )?kids\b|\bwhen (?:should|do|can) (?:i|we|you) wean (?:goat )?kids\b",
     "A kid is weaned at 8 to 12 weeks, once a kid eats hay and grain well, at 2 to 3 times its birth weight; buck k"
     "ids are separated from does by about 8 weeks, since they can breed that young."),
    # pigs and cattle (a pig and cattle sweep, 2026-12-11: each went to the model), first: a gestation is never the
    # answer to a care question
    (r"\bwhat (?:do|should) (?:i|we|you) feed (?:my |the |our )?(?:pigs?|hogs?|sows?|gilts?|feeders?|feeder pigs)\b|\bwhat do (?:pigs?|hogs?|sows?|gilts?|feeders?|feeder pigs) eat\b",
     "Feeding pigs: a complete hog feed by stage, about 16 to 18 percent protein for weaners and growers to about 10"
     "0 lb, then 14 to 16 percent finisher. A feeder pig eats about 2 to 3 percent of its weight a day, rising to 6 "
     "to 7 lb a day near butcher weight; about 700 to 900 lb of feed raises one to 250 to 280 lb. Pasture, garden ex"
     "tras and whey can cut feed but don't replace it. Fresh water always: a pig drinks 2 to 5 gallons a day."),
    (r"\b(?:can|should) (?:i |we )?(?:feed )?(?:pigs?|hogs?|sows?|gilts?|feeders?|feeder pigs) (?:eat )?(?:food |kitchen |table )?scraps\b|\bcan (?:i|we) feed (?:my )?(?:pigs?|hogs?|sows?|gilts?|feeders?|feeder pigs) (?:food |kitchen |table )?scraps\b",
     "Pigs and scraps: vegetable and fruit scraps, garden waste, stale bread and dairy are fine as a side to their f"
     "eed. Never meat, or anything that touched meat: it can spread African swine fever and foot-and-mouth disease, "
     "and feeding it (garbage feeding) is illegal or needs a license in most US states. No moldy food, no avocado, n"
     "o raw potatoes in quantity, and not too much salt. Scraps alone grow pigs slowly and fat."),
    (r"\bwhat (?:kind of )?fenc\w* (?:keeps?|works? for|is best for|holds?|for|do (?:i|we) need for) (?:pigs?|hogs?|sows?|gilts?|feeders?|feeder pigs)\b|\bhow many strands\b[^?]*\b(?:pigs?|hogs?)\b|\bhow (?:do|can|should) (?:i|we|you) fence (?:in )?(?:pigs?|hogs?|sows?|gilts?|feeders?|feeder pigs)\b",
     "Fencing pigs: electric is the easiest: two strands of hot wire or tape at about 6 and 12 inches (nose height) "
     "on a strong charger, pigs trained to it in a small pen first, and the bottom wire kept clear of grass. Or wove"
     "n hog panels (cattle panels with tighter spacing at the bottom) on solid posts, with a hot wire inside at nose"
     " height to stop rooting under. Pigs test fences; a pig that escapes once will try again."),
    (r"\bhow (?:do|can|should) (?:i|we|you) keep (?:pigs?|hogs?|sows?|gilts?|feeders?|feeder pigs) cool(?: in (?:the )?(?:summer|heat))?\b",
     "Keeping pigs cool: pigs can't sweat and get heat stress above about 80 F. Shade always, a wallow (a muddy hole"
     " kept wet), a sprinkler or misting them (never icy water on a hot pig), plenty of cool water, and feeding in t"
     "he cool of the day. Panting, open-mouth breathing and lying still mean too hot: wet the pig down slowly and ca"
     "ll a vet if it doesn't ease."),
    (r"\bhow (?:do|can|should) (?:i|we|you) (?:tell|know) (?:if|when) (?:a |my |the )?(?:pig|hog|sow|piglet) is (?:sick|ill|not well)\b",
     "Signs a pig is sick: off its feed (pigs love food, so not eating is a warning), lying apart, not getting up, s"
     "hivering or piled together, a fever (normal is about 101.5 to 103.5 F by rectal thermometer), diarrhea, coughi"
     "ng, limping, or red or purple skin patches. Red or purple blotches, high fever and sudden deaths in a group: c"
     "all a vet right away; some swine diseases must be reported."),
    (r"\bhow (?:do|can|should) (?:i|we|you) (?:worm|deworm) (?:my |the |our )?(?:pigs?|hogs?|sows?|gilts?|feeders?|feeder pigs)\b",
     "Worming pigs: give a swine-labeled wormer (fenbendazole in feed, or ivermectin by injection or feed, which als"
     "o kills mange and lice) a week or two after they arrive, again a month or so later if they're on dirt, and bef"
     "ore breeding and farrowing for sows. Follow the label's slaughter withdrawal time. A fecal test tells if you n"
     "eed to. Rotating their ground helps."),
    (r"\bhow (?:do|can|should) (?:i|we|you) (?:tell|know) (?:if|when) (?:a |my |the )?(?:sow|gilt|pig) is in heat\b|\b(?:sows?|gilts?|pigs?) (?:is|are) in heat\b",
     "A sow in heat (every 21 days, lasting 2 to 3 days): a swollen, red vulva, restless, off feed, mounting others,"
     " and the standing test: press firmly on her back and she stands rigid, ears up. Breed her (or bring the boar) "
     "on the first day she stands and again 12 to 24 hours later. She comes back into heat 3 to 7 days after her pig"
     "lets are weaned."),
    (r"\bhow (?:do|can|should) (?:i|we|you) (?:tell|know) (?:if |when )?(?:a |my |the )?(?:sow|gilt) is (?:about to|going to|ready to|close to) farrow\b",
     "Signs a sow is about to farrow (114 days after breeding): her udder fills and the teats swell and spread 1 to "
     "3 days before; 12 to 24 hours before she builds a nest, restless, tearing at bedding; milk can be squeezed fro"
     "m the teats within about 12 hours. Set up a farrowing pen with rails or a crate and a warm creep area for the "
     "piglets. A sow straining over 30 to 45 minutes with no piglet, or over an hour between piglets, call a vet."),
    (r"\bhow (?:do|can|should) (?:i|we|you) keep (?:baby |newborn |the |my )?piglets warm\b|\bpiglets?\b[^?]*\b(?:are |is |feel |seem )?(?:cold|chilled|chilly)\b",
     "Keeping piglets warm: newborns need about 90 to 95 F, dropping to 75 F by weaning; the sow is comfortable much"
     " cooler. A creep area she can't get into, with a heat lamp (firmly secured with a chain, never just a clamp, s"
     "ince heat lamps start barn fires) or a heat mat, and draft-free bedding. Piglets piled and shivering are cold;"
     " spread out and panting, too hot."),
    (r"\bwhy (?:is|does) (?:my |the |a )?(?:sow|gilt) (?:keep )?(?:laying|lying|rolling|sitting) on (?:her |the )?piglets\b|\bhow (?:do|can|should) (?:i|we|you) (?:stop|keep) (?:my |the |a )?sow (?:from )?(?:laying|lying|rolling) on (?:her |the )?piglets\b",
     "A sow lying on her piglets: it's the biggest killer of piglets, mostly in the first few days, when they're slo"
     "w and cold and crowd against her. Farrowing rails (a pipe 8 to 10 inches off the floor and from the wall) or a"
     " farrowing crate give them room to get out from under her; a warm creep area keeps them away from her when the"
     "y're not nursing. Don't use too much loose bedding, and be there for the first days if you can."),
    (r"\bhow (?:do|can|should) (?:i|we|you) (?:tell|know) (?:if |when )?(?:a |my |the )?(?:cow|heifer) is (?:about to|going to|ready to|close to) (?:calve|have (?:her|a) calf|give birth)\b|"
     r"\bsigns?\b[^?]*\b(?:cow|heifer)\b[^?]*\b(?:calve|calving)\b",
     "Signs a cow is about to calve: a full, tight udder (bagging up), a swollen, loose vulva, the ligaments either "
     "side of the tail head going soft and sunken (12 to 24 hours), restless, going off alone, tail raised. The wate"
     "r bag, then feet: front feet, soles down, with a nose. Check every few hours. Calving hard over an hour with n"
     "o progress, or feet showing soles up or only a tail, call the vet."),
    (r"\bwhat is bloat in (?:cattle|cows|a cow|goats|sheep)\b|\bwhat is bloat\b|\bhow (?:do|can|should) (?:i|we|you) (?:treat|prevent) bloat in (?:cattle|cows|a cow)\b|\b(?:my )?(?:cow|steer|calf) is bloated\b",
     "Bloat: gas trapped in the rumen swells the left side (high up, behind the ribs) until it presses on the lungs:"
     " it can kill within hours. Causes: lush legume pasture (clover, alfalfa) or a lot of grain at once. Signs: a t"
     "ight, drum-like left side, discomfort, kicking at the belly, hard breathing. It's an emergency: call the vet n"
     "ow, walk her and keep her standing, and give a bloat treatment (poloxalene or vegetable oil) by drench if you "
     "have it. Prevent it with hay before lush pasture and slow feed changes."),
    (r"\bhow (?:do|can|should) (?:i|we|you) (?:treat|prevent|get rid of) pink ?eye in (?:cattle|cows|a cow|calves)\b|\bpink ?eye in (?:cattle|cows|calves)\b",
     "Pinkeye in cattle: a weepy, squinting eye, then a cloudy white spot on the eye; spread by face flies in summer"
     ". Treat early: the vet's long-acting antibiotic injection (oxytetracycline) and a patch glued over the eye to "
     "shut out light and flies; keep her out of the sun. Untreated it can burst the eye. Prevent with fly control (f"
     "ly tags, back rubbers), clipping tall pasture, and a vaccine in problem herds."),
    (r"\bhow (?:do|can|should) (?:i|we|you) (?:treat|prevent|stop) scours in (?:calves|a calf|goats|kids|lambs)\b|\b(?:my )?calf (?:has|with) (?:scours|diarrhea)\b|"
     r"\bwhat(?:'s| is) scours\b|\bscours\b[^?]*\bcal(?:f|ves)\b",
     "Scours (calf diarrhea): it kills by dehydration, so keep the calf drinking: electrolytes by bottle or tube bet"
     "ween milk feedings (keep feeding milk), 2 to 4 quarts of electrolytes a day on top. Keep it warm and dry. Sunk"
     "en eyes, cold mouth, can't stand, or blood in it: the vet now. Prevent with colostrum in the first hours of li"
     "fe, a clean, dry calving area and clean bottles."),
    (r"\bhow (?:do|can|should) (?:i|we|you) (?:tell|know) (?:if|when) (?:a |my |the )?(?:cow|steer|heifer|calf|bull) is (?:sick|ill|not well)\b",
     "Signs a cow is sick: off feed, not chewing her cud, standing apart, head low, ears drooping, a dull coat, a sw"
     "ollen left side (bloat), diarrhea, coughing or fast breathing, limping, a drop in milk, or a fever (normal is "
     "about 101.5 F). A downer cow, bloat, hard breathing or calving trouble: call the vet now."),
    # sweep 565: CD&T for goats and sheep (the model's)
    (r"\b(?:cd ?& ?t|cdt|cd and t)\b(?![^?]*\b(?:cow|cattle|calf|calves|horse|dog|cat|pig)\b)",
     "CD&T is the one vaccine nearly every goat and sheep gets: it protects against enterotoxemia (overeating disease, "
     "Clostridium perfringens types C and D) and tetanus. Adults get a booster once a year, timed 4 to 6 weeks before "
     "kidding or lambing so the colostrum protects the babies. Kids and lambs get their first shot at about 4 to 6 "
     "weeks old (or 1 to 2 weeks if the mother wasn't vaccinated) and a booster 3 to 4 weeks later. It's given under "
     "the skin, often in the loose skin behind the elbow or on the neck; a small lump there afterward is normal. Ask "
     "your vet what else your area needs."),
    (r"\bhow (?:do|can|should) (?:i|we|you) give (?:a |my |the )?(?:cow|steer|calf|heifer|goat|sheep) (?:a )?(?:shot|injection|vaccine)\b",
     "Giving a shot to a cow, goat or sheep: read the label for the route (under the skin, SC, or into the muscle, I"
     "M) and dose by weight. Restrain it (a chute or headgate for cattle; a stanchion or someone holding a goat). Gi"
     "ve it in the neck, in the triangle in front of the shoulder (never the hind leg or rump; it damages the meat)."
     " SC: tent the skin and slide the needle in under it. IM: a sharp jab straight in. Needles: about 16 to 18 gaug"
     "e, 1 to 1.5 inch for cattle; 20 to 22 gauge, 3/4 to 1 inch for goats and sheep. A clean needle each animal, un"
     "der 10 ml per spot for cattle (less for goats). Keep the label's milk and slaughter withdrawal times."),
    (r"\bhow (?:do|can|should) (?:i|we|you) keep (?:the )?(?:water|water tank|trough|stock tank) from freezing(?: for (?:my |the )?(?:cows|cattle|horses|livestock|goats|animals))?\b",
     "Keeping livestock water open in winter: a stock tank heater (a floating or sinking de-icer, with its cord out "
     "of reach of chewing and a GFCI outlet), a heated waterer, or an insulated tank with a lid. Off-grid: a big bla"
     "ck tank in the sun, a floating ball the wind moves, or breaking the ice twice a day. Cattle need about 1 gallo"
     "n per 100 lb a day even in cold; they won't eat snow enough to replace it."),
    (r"\bhow (?:do|can|should) (?:i|we|you) (?:load|get) (?:my |the |our )?(?:cattle|cows|steers|calves) (?:into|in|on) (?:a |the )?trailer\b",
     "Loading cattle: calm and slow, and work their flight zone: stand behind the point of the shoulder to move them"
     " forward. A solid-sided alley or chute that narrows to the trailer, the trailer backed tight with no gaps, and"
     " well lit inside (they won't walk into the dark). Use a flag or paddle, never shouting or hitting. Feed them i"
     "n the trailer for a week before and they'll walk right on. Never stand where a nervous animal can pin you."),
    (r"\bhow (?:do|can|should) (?:i|we|you) raise (?:a |my )?(?:steer|beef steer|calf|cow) for (?:beef|meat)\b|\bhow long (?:does it take )?to raise (?:a )?(?:beef )?steer\b|\bhow long (?:does it take )?to raise (?:a )?(?:steer|cow) for (?:beef|meat)\b|"
     r"\bhow (?:do|can|should) (?:i|we|you) raise (?:a |my )?(?:beef )?steer\b",
     "Raising a steer for beef: buy a weaned steer calf (about 400 to 600 lb) in spring, ideally two so they're not "
     "alone. Grass-fed takes about 18 to 30 months to finish at 1,000 to 1,200 lb; grain-finished, about 14 to 18. P"
     "asture about 1.5 to 2 acres per steer in summer (more on poor land), and about a ton and a half to two tons of"
     " hay each for winter, salt and minerals, and water always. Book the butcher months ahead; a 1,100 lb steer giv"
     "es about 450 to 500 lb of meat."),
    (r"\bwhat (?:breed of )?(?:cow|cattle)(?: breed)? (?:is|are) best for (?:a )?(?:small )?homestead\b|\bwhat(?:'s| is) the best (?:cow|cattle) breed for (?:a )?(?:small )?homestead\b",
     "Cows for a small homestead: Dexter (small, dual purpose milk and beef, easy on land), Jersey (rich milk, small"
     ", gentle), Lowline Angus (small beef), Highland (hardy, forages, good in cold), or a Jersey cross for both. Sm"
     "aller breeds eat less, need less land and are easier to handle. A dairy cow means milking twice a day, every d"
     "ay."),
    (r"\bwhat (?:breed of )?(?:pig|hog)(?: breed)? (?:is|are) best for (?:a )?(?:small )?homestead\b|\bwhat(?:'s| is) the best (?:pig|hog) breed for (?:a )?(?:small )?homestead\b",
     "Pigs for a homestead: for buying feeders to raise for meat, any healthy crossbred feeder pig grows well. Herit"
     "age breeds do better on pasture and forage: Large Black, Gloucestershire Old Spot, Berkshire (great meat), Tam"
     "worth (hardy, active, bacon), Hereford, and the smaller, grazing American Guinea Hog and KuneKune. Heritage br"
     "eeds grow slower but are gentler on land and good mothers."),
    (r"\bhow (?:do|can|should) (?:i|we|you) (?:move|herd|drive|catch) (?:a |my |the |our )?(?:pigs?|hogs?|sows?|gilts?|feeders?|feeder pigs)\b",
     "Moving pigs: they're hard to push and easy to lead. A bucket of feed they follow, a hog board or sorting panel"
     " held low beside you to steer (they go where they can't see a wall), and patience. Train them to come to a rat"
     "tle of the bucket. Never grab a pig's tail; lift small ones by a back leg. For loading, feed them in the trail"
     "er for a few days first."),
    (r"\bdo (?:pigs?|hogs?|sows?|gilts?|feeders?|feeder pigs) need (?:a )?(?:shelter|housing|a barn|bedding|heat)(?: in (?:the )?winter)?\b|\bhow (?:do|can|should) (?:i|we|you) keep (?:pigs?|hogs?|sows?|gilts?|feeders?|feeder pigs) warm(?: in (?:the )?winter)?\b",
     "Pigs in winter: yes, a dry, draft-free shelter out of the wind with deep straw bedding to burrow into; they ha"
     "ndle cold well that way, and huddle together (keep at least two). Feed more in the cold, and keep water from f"
     "reezing (a heated waterer or breaking ice twice a day). Wet and drafty is what makes them sick. Grown pigs don't "
     "need a heat lamp (lamps in straw start barn fires); newborn piglets do need a warm spot, about 90 F, in a "
     "corner the sow can't lie in, secured so it can't fall."),
    # winter care (a winter sweep two, 2026-12-11: each went to the model, and goats would have got a gestation)
    (r"^(?![^?]*\b(?:too cold|how cold|too hot|how hot|temperature)\b)[^?]*?(?:\bkeep\w* (?:the |my |our )?(?:goats?|"
     r"sheep) warm\b|\b(?:goats?|sheep)\b[^?]*\b(?:winter|cold|freez\w*|froze|frozen|heated (?:shed|barn|pen))\b|"  # froze, heated: sweep 503
     r"\b(?:winter|cold)\b[^?]*\b(?:goats?|sheep)\b)",  # how cold is too cold stays COLD's
     "Goats and sheep in winter: a dry, draft-free shelter open away from the wind (they handle cold well, but not wet "
     "and wind), deep dry bedding, and plenty of good hay: digesting it keeps them warm, so feed more in cold snaps. "
     "Water kept from freezing (they drink less when it's icy, which risks urinary stones in wethers), loose minerals, "
     "and trimmed hooves before mud. Thin or old ones may need grain or a coat."),
    (r"\bhorses?\b[^?]*\bblankets?\b|\bblanket\w*\b[^?]*\bhorses?\b",
     "Horse blankets: most healthy horses with a full winter coat, shelter from wind and rain and free hay don't need "
     "one: the coat insulates, and hay is their furnace. Blanket a horse that's clipped, old, thin, sick, new to the "
     "cold, or out in cold rain with no shelter. A blanket goes on dry and fits well, is checked daily for rubs, and "
     "comes off on warm days so it doesn't sweat under it."),
    # the udder and the milking parlor (a dairy sweep, 2026-12-12: each went to the model)
    (r"\b(?:test|check)\w*\b[^?]*\b(?:for )?mastitis\b|\bcalifornia mastitis test\b|\bcmt\b",
     "Testing for mastitis: the California Mastitis Test (CMT) kit, about $15 to $30. Strip the first squirts, then "
     "milk about 2 tsp from each teat into its own cup of the paddle, add the same of the reagent, and swirl 10 "
     "seconds. Stays watery: fine. Thickens, slimes or gels: mastitis, worse the thicker. Goats read a little higher "
     "than cows normally, so watch for one half thicker than the other. Test monthly, and whenever the milk or udder "
     "looks off; a positive goes to the vet to culture the milk."),
    (r"\bwhat(?:'s| is)\b[^?]*\bmastitis\b|\bmastitis\b[^?]*\b(?:signs?|symptoms?|mean)\b",
     "Mastitis is an infection of the udder, the commonest trouble in dairy animals. Signs: a hot, hard or swollen half "
     "or quarter, clots, strings, blood or watery milk, salty milk, less milk, and sometimes a fever and going off "
     "feed. A mild case shows only in the milk, so strip each teat into a cup every milking. Prevention: clean, dry "
     "bedding, clean hands and teats, a teat dip after, milking out fully at steady times. A cold, blue or black udder "
     "is an emergency: call the vet now."),
    (r"\bdry(?:ing)? (?:off|up|her off)\b|\bdry period\b",
     "Drying off: about 2 months before she's due (60 days for cows and goats), to rest the udder for the next "
     "freshening. Cut her grain, and milk her once a day for a few days, then every other day, then stop when she "
     "gives under about a pound (goats) or a few quarts (cows); or stop all at once for a high producer on a vet's "
     "advice (often with a dry-cow treatment). Watch the udder daily for heat or hardness (mastitis) for two weeks."),
    # a seventy-ninth mixed day (2026-12-15): a machine losing suction goes to its own row in GOATS_TWO
    (r"^(?![^?]*\b(?:lost|losing|no|low|weak|won'?t hold) (?:suction|vacuum|pressure)\b)[^?]*?(?:\bmilking machines?\b|\bmilk(?:ing)? (?:with )?a machine\b)",
     "A milking machine: a small pump, a bucket and teat cups (inflations), at about 10 to 12 inHg of vacuum for goats, "
     "12 to 15 for cows, at a steady pulsation. Prep the udder the same as by hand (clean, strip, look for "
     "mastitis), put the cups on, take them off as soon as the milk stops (over-milking hurts the teats), strip by hand "
     "if needed, and dip the teats. Wash it all after every milking, and change the rubber inflations on schedule."),
    (r"\bmilk(?:ing)? stands?\b",
     "A milk stand: a raised platform about 16 to 20 inches high for a goat (so you sit and milk at a comfortable "
     "height), with a headgate or stanchion that holds her neck while she eats grain from a feeder, and a ramp or "
     "step. About 2 by 4 ft for a standard goat. A cow milks from a stanchion in a stall on the floor, with you on a "
     "stool. Build it from 2 by 4s and plywood; easy to clean."),
    # a livestock sweep two (2026-12-11: each went to the model, and the table's default would have said a gestation)
    (r"\bhow often\b[^?]*\b(?:goats?|does)\b[^?]*\bmilk\w*\b|\bmilk\w*\b[^?]*\bgoats?\b[^?]*\b(?:how often|once|twice|a day)\b",
     "Milking goats: twice a day, about 12 hours apart, at the same times each day, for the most milk. Once a day works "
     "too, at about a quarter less: many homesteads do that, leaving the kids on her by day and penning them apart at "
     "night. Keep the times steady; a full udder left long risks mastitis."),
    (r"\b(?:know|tell|signs?|check)\w*\b[^?]*\b(?:goats?|does?|ewes?|sheep|cows?|heifers?)\b[^?]*\b(?:pregnant|bred|in kid|settled)\b",
     "Telling if she's pregnant: she doesn't come back into heat about 3 weeks after breeding (21 days for goats and "
     "cows, 17 for sheep), her belly and udder fill in the last 2 months, and you may feel kicks low on her right side "
     "late on. Sure ways: a blood test for pregnancy (BioPRYN and the like, from about 30 days for goats and cows), an "
     "ultrasound, or a vet's check."),
    (r"\b(?:fenc\w*)\b[^?]*\bgoats?\b|\bgoats?\b[^?]*\bfenc\w*\b",
     "Fencing for goats: they test everything, so 4 ft tall at least (5 for big or jumping breeds), with no gap a head "
     "fits through: woven field wire with small openings, cattle panels, or 4 by 4 in no-climb wire, on posts every 8 "
     "to 10 ft. A strand of electric inside at nose height stops leaning and climbing. Keep anything they can stand on "
     "away from the fence; horned goats get stuck in 4 by 6 in wire."),
    (r"\bcan (?:a |my |one )?goats? (?:live|be kept|stay) (?:alone|by (?:it|him|her)self|on (?:its|their) own)\b|\b(?:one|a single) goat\b[^?]*\b(?:alone|lonely|ok)\b|\bhow many goats\b[^?]*\b(?:least|minimum|start)\b|"
     r"\bgoats?\b[^?]*\bneed\b[^?]*\b(?:a )?(?:companion|friend|buddy)s?\b",
     "Goats can't live alone: they're herd animals, and a lone goat cries, frets and gets into trouble. Keep at least "
     "two: two does, or a doe and a wether (a castrated male), which is a cheap, calm companion. A sheep or other "
     "animal is a poor substitute."),
    (r"\b(?:raise|raising|start\w*|keep\w*)\b[^?]*\bmeat rabbits?\b|\bmeat rabbits?\b[^?]*\b(?:raise|start|how)\b",
     "Raising meat rabbits: start with 2 or 3 does and a buck of a meat breed (New Zealand, Californian or crosses), "
     "each in its own wire cage about 30 by 36 in, in shade with airflow; heat over about 85 F is their danger. Pellets "
     "(16 to 18% protein) and hay, fresh water always. Take the doe to the buck to breed; kits come about 31 days later "
     "(a nest box at day 28). Wean at 6 to 8 weeks, and fryers reach butcher weight, about 5 lb, at 10 to 12 weeks. "
     "Clean under the cages: the manure is the garden's best."),
    (r"\b(?:baby rabbits?|kits|bunnies)\b[^?]*\b(?:leave|away from|wean\w*|separate\w*)\b|\bwean\w*\b[^?]*\b(?:rabbits?|kits|bunnies)\b",
     "Baby rabbits leave their mother at about 6 to 8 weeks; meat kits are often weaned at 6 to 8, pets at 8. Their eyes "
     "open at about 10 days and they eat pellets and hay from about 3 weeks. Taking all the kits at once is fine for a "
     "doe; some take the biggest first, a few days apart. Separate bucks from does by 10 to 12 weeks."),
    (r"\bbottle(?:[- ]feed\w*|[- ]rais\w*)?\b[^?]*\b(?:calf|calves)\b|\b(?:calf|calves)\b[^?]*\bbottle\b",
     "Bottle feeding a calf: colostrum first, about 10% of its weight (4 quarts for a 90 lb calf) in the first 12 "
     "hours, the first half within 2 hours. Then a calf milk replacer by the label, about 10 to 12% of its weight a day "
     "split in 2 feedings, warmed to about 100 F, at the same times. Clean bottles every time. Calf starter grain and "
     "water from the first week; wean at about 8 weeks once it eats 2 lb of grain a day. Scours (watery manure) "
     "dehydrates fast: electrolytes, and a vet if it's weak."),
    (r"\bhow much\b[^?]*\b(?:does|do) (?:a |my |the )?horses? eat\b|\bhow much (?:hay|feed)\b[^?]*\bhorses?\b",
     "A horse eats about 2% of its weight a day in feed, mostly hay or pasture: a 1,000 lb horse, about 20 lb of hay a "
     "day, or about 3 1/2 tons a year with no grazing. Grain only for a working, old or hard-keeping horse. Fresh "
     "water always (10 gallons a day or more) and a salt block."),
    (r"\b(?:horse'?s?|pony'?s?)\b[^?]*\b(?:hooves|hoofs|hoof|feet)\b[^?]*\b(?:trim\w*|farrier|shod|shoe\w*)\b|\bhow often\b[^?]*\bfarrier\b",
     "A horse's hooves are trimmed every 6 to 8 weeks (more often in summer growth, less in winter), barefoot or shod, "
     "by a farrier. Pick the feet out daily, look for thrush (black, smelly gunk in the grooves) and cracks, and keep "
     "the ground dry where you can."),
    (r"\b(?:raise|raising|start\w*|keep\w*)\b[^?]*\bquail\b|\bquail\b[^?]*\b(?:eggs? a|lay\w*|hatch\w*|incubat\w*)\b",
     "Raising quail (Coturnix): small and quick. Chicks in a brooder at 95 F, down 5 F a week, on paper towels then "
     "bedding, with marbles in the waterer so they can't drown. Grown, about 1 sq ft a bird in a cage or hutch with a "
     "low roof (they flush straight up), game bird feed at 20 to 24% protein. They lay from about 6 to 8 weeks, nearly "
     "an egg a day, and eggs hatch in about 17 to 18 days. Check your state's rules: some want a permit for quail."),
    (r"\b(?:goats?|does?|cows?|cattle|ewes?|sheep|heifers?)\b[^?]*\b(?:in labou?r|kidding|calving|lambing|giving birth)\b|"
     r"\b(?:kidding|calving|lambing)\b[^?]*\b(?:what|how|help|signs?|normal|long)\b|"
     r"\b(?:goats?|does?|ewes?|cows?|heifers?)\b[^?]*\babout to (?:kid|lamb|calve|give birth)\b",  # about to kid: sweep 439
     "A goat, ewe or cow giving birth: the signs are a full, tight udder, a sunken, soft area either side of the "
     "tail, restlessness and pawing, and a string of mucus; once she pushes hard, a kid or lamb usually comes within "
     "about 30 minutes (a calf within about an hour). Normal is two front feet with the nose on them, or two back feet. "
     "Have clean towels, gloves and iodine for navels ready; let her work, clear each newborn's nose and mouth, and "
     "let her lick it. Call a vet when she has pushed hard 30 minutes (a cow an hour) with nothing, you see only a "
     "head, one leg, a tail or anything wrong, or she's weak. Each newborn needs colostrum within the first hours."),
    (r"\bmilk\w*\b[^?]*\b(?:a |my |the |our )?(?:goats?|does?|cows?|ewes?)\b(?![^?]*\b(?:how much|gallons?|a day|per day)\b)|"
     r"\bhand ?milk\w*\b",
     "Milking a goat (or a cow, the same way): on a stand with grain to keep her busy, at the same times each day, 12 "
     "hours apart. Brush her, wipe the udder and teats clean with a warm cloth, and strip the first squirt from each "
     "teat into a cup, looking for clots or strings (mastitis). Close your thumb and forefinger round the top of the "
     "teat to trap the milk, then squeeze down with the other fingers in order (never pull); release and repeat. When "
     "she's empty, dip the teats in a teat dip. Strain the milk into a clean jar and chill it fast in ice water to "
     "under 40 F within an hour."),
    (r"\bdisbud\w*\b|\bdehorn\w*\b",
     "Disbudding goat kids is done at about 3 to 14 days old (bucklings sooner) with a hot disbudding iron, by someone "
     "shown in person (a vet or an experienced keeper): too little heat leaves scurs, too much or too long can harm the "
     "brain. Ask the vet about pain relief and tetanus. Otherwise buy polled or already disbudded kids, or keep horned "
     "goats with horned goats. Dehorning an older animal is a vet's job."),
    (r"\bfamacha\b",
     "FAMACHA scores anemia in goats and sheep by the color of the inner lower eyelid, on a card: 1 red (fine) to 5 "
     "white (severely anemic). Anemia is the sign of barber pole worm, the worst parasite of small ruminants, so it "
     "tells you which animals to deworm (a 4 or 5 for sure, a 3 often) instead of the whole herd, which slows "
     "dewormer resistance. Pull the lower lid down and compare it to the card in daylight. The card comes with a short "
     "training through your extension office or a university. It doesn't see other worms: a fecal egg count does."),
    (r"\b(?:check\w*|test\w*|tell|know)\b[^?]*\b(?:goats?|sheep|lambs?|kids?)\b[^?]*\bworms?\b|\bworms?\b[^?]*\b(?:goats?|sheep)\b[^?]*\b(?:check|test|tell|signs?)\b",
     "Checking goats or sheep for worms: a fecal egg count (a vet or lab counts eggs in fresh droppings, or you learn "
     "to with a microscope and a McMaster slide), the FAMACHA eyelid score for barber pole worm, and the signs: pale "
     "eyelids and gums, bottle jaw (a soft swelling under the jaw: a vet now), a rough coat, weight loss, diarrhea or a "
     "dirty tail. Deworm by results, not on a calendar, with the product and dose your vet gives for goats (they need "
     "different doses from sheep and cattle)."),
    (r"\bhalter\w*\b[^?]*\b(?:calf|calves|steer|heifer|cow|goat|lamb|foal)\b|\b(?:break|train)\w*\b[^?]*\b(?:calf|calves|steer|heifer)\b[^?]*\blead\b",
     "Halter training a calf: start young, in a small pen. Put on a rope halter and tie it short to a sturdy post at "
     "head height for short, always-watched sessions, so it learns the pressure gives when it steps forward. Then lead "
     "it: pull to the side to unbalance it rather than straight ahead, release the instant it steps, and reward with a "
     "scratch. Short daily sessions, calm and patient. Feet clear, and never wrap the rope round your hand."),
    (r"\bmilk fever\b|\bhypocalc\w*\b",
     "Milk fever (low blood calcium, usually just after calving in a good milker): wobbly, then down, often lying with "
     "her head turned to her flank, cold ears, and soon unable to rise. Call a vet now: it's treated with calcium into "
     "the vein, and she can die within hours. While you wait, keep her propped on her chest (flat on her side she can "
     "bloat), and an oral calcium gel or bolus only if she can still swallow, never drenched into a cow that can't."),
    (r"\bpasteuri[sz]\w*\b[^?]*\bmilk\b|\bmilk\b[^?]*\bpasteuri[sz]\w*\b",
     "Pasteurizing milk at home: heat it slowly, stirring, to 145 F and hold it there 30 minutes (gentlest on the "
     "flavor), or to 161 F for 15 seconds, checked with an accurate thermometer; a double boiler stops scorching. "
     "Then cool it fast in a sink of ice water, stirring, to under 40 F, and keep it in the fridge in clean covered "
     "jars."),
    (r"\b(?:how much|how many (?:lb|pounds|bags))\b[^?]*\bpigs?\b[^?]*\b(?:eat|feed)\b[^?]*\b(?:butcher\w*|slaughter|market|finish\w*)\b|"
     r"\bfeed\b[^?]*\bpigs?\b[^?]*\bto (?:butcher|market)\b",
     "A feeder pig grown from about 40 lb to a butcher weight of about 250 to 280 lb eats roughly 600 to 800 lb of "
     "feed (about 3 to 3.5 lb of feed for each pound it gains), over about 4 to 5 months; more if much of its diet is "
     "pasture or scraps."),
    # sweep 541: minerals for rabbits (the model's)
    (r"\b(?:do|does|what)\b[^?]*\b(?:rabbits?|bunn(?:y|ies))\b[^?]*\bminerals?\b|\bminerals?\b[^?]*\brabbits?\b",
     "Minerals for rabbits: a good rabbit pellet (16 to 18% protein for meat does and growers) already has them, so "
     "with grass hay and water they need nothing more. A plain salt spool or mineral wheel is fine to offer but not "
     "needed; skip mineral blocks made for other stock. Too much calcium (all-alfalfa diets, extra supplements) "
     "makes bladder sludge, so keep alfalfa for growers and nursing does."),
    # sweep 540: minerals for pigs (the model's)
    (r"\b(?:do|does|what)\b[^?]*\b(?:pigs?|hogs?|piglets?|sows?)\b[^?]*\bminerals?\b|\bminerals?\b[^?]*\b(?:pigs?|hogs?)\b",
     "Minerals for pigs: a complete hog feed (grower or finisher) already has them, so pigs on it need nothing more "
     "but water. Pigs on pasture, scraps or a home-mixed grain need a hog vitamin-mineral premix mixed in by its "
     "label (not a cattle or goat mineral). Salt only with plenty of water always there: pigs short of water get salt "
     "poisoning. Piglets born indoors on concrete need an iron shot in their first few days; on dirt they root "
     "theirs."),
    (r"\bhow long\b[^?]*\b(?:raise|grow|get)\b[^?]*\bpigs?\b|\bpigs?\b[^?]*\b(?:butcher|market|slaughter) weight\b|\bhow big\b[^?]*\b(?:butcher|market|finished) (?:hogs?|pigs?)\b|"  # how big: sweep 540
     r"\bweight\b[^?]*\b(?:butcher|slaughter)\b[^?]*\b(?:pigs?|hogs?)\b|\bwhen\b[^?]*\b(?:butcher|slaughter|process)\w*\b[^?]*\b(?:pigs?|hogs?)\b|\b(?:pigs?|hogs?)\b[^?]*\bready (?:to|for) (?:butcher|slaughter|the butcher|processing)\b",
     "A pig takes about 6 months from birth to a butcher weight of about 250 to 280 lb (about 4 to 5 months from a "
     "weaned 40 lb feeder pig), gaining about 1.5 to 2 lb a day on a good grower feed; slower on pasture, and "
     "heritage breeds a few months longer."),
    (r"\b(?:how big|size|square feet|how much (?:room|space))\b[^?]*\bpig (?:pen|house|shelter|run)\b|\bpig (?:pen|run)\b[^?]*\b(?:how big|size)\b",
     "A pig pen: about 8 to 10 square feet of dry, bedded shelter per grown pig, and outdoors at least about 50 to 100 "
     "square feet of pen each (more is better; on pasture they're rotated), with shade and a wallow or sprinkler in "
     "the heat (pigs can't sweat), and a fence they can't root under: hog panels, or two strands of electric wire "
     "about 6 and 12 inches up once they're trained to it."),
    (r"\bpigs?\b[^?]*\broot\w*\b|\broot\w*\b[^?]*\bpigs?\b",
     "Pigs root: it's what they're built for. To limit it: a ring in the nose (from a farm store; it hurts to root, not "
     "to eat), moving them often on pasture so they turn the ground without wrecking it, a dry lot or a concrete pad, "
     "and enough feed. Many keepers put it to work instead: pigs on next year's garden plot till and clear it."),
    (r"\bcastrat\w*\b[^?]*\b(?:piglets?|pigs?|boars?|lambs?|calf|calves|bull)\b",
     "Castrating is best done young, piglets at about 3 to 14 days old, when it's quickest and they heal fastest, by "
     "someone shown in person (a vet or an experienced keeper), with clean instruments and the pain relief your vet "
     "advises. Boars kept past about 5 to 6 months can give the meat boar taint; raising only a couple for meat, gilts "
     "avoid it."),
    (r"\bhow often\b[^?]*\b(?:sheep|lambs?)\b[^?]*\bshear\w*\b|\bsheep\b[^?]*\bneed\w*\b[^?]*\bshear\w*\b",
     "Sheep with wool are shorn about once a year, usually in spring before lambing or before the summer heat; some "
     "long-wool breeds twice. Hair sheep (Katahdin, Dorper, St. Croix) shed and need no shearing."),
    (r"\bshear\w*\b[^?]*\b(?:a |my |the )?sheep\b",
     "Shearing a sheep: on a clean, dry board or tarp, the sheep dry (wet wool can't be stored) and off feed a few hours. "
     "Sit it on its rump between your legs and follow a pattern: belly, the hind legs, then up the neck and down the "
     "side in long strokes, skin taut and the comb flat against it so you don't nick it. Most new shearers take a class "
     "or hire a shearer and learn by watching. Trim the hooves while it's sitting."),
    (r"\b(?:tell|know|signs?)\b[^?]*\b(?:sheep|goats?|lambs?)\b[^?]*\b(?:sick|ill|unwell|wrong)\b",
     "Signs a sheep or goat is sick: off by itself, head down, not eating or chewing cud, dull eyes, hunched, grinding "
     "teeth, pale eyelids or a swelling under the jaw (worms), a dirty back end, limping, coughing or a runny nose, or a "
     "temperature outside about 101.5 to 103.5 F (taken rectally). They hide illness until late, so one that looks "
     "sick is often very sick: call a vet."),
    (r"\bbreed\w*\b[^?]*\brabbits?\b|\brabbits?\b[^?]*\bbreed\w*\b",
     "Breeding rabbits: does from about 5 to 6 months old (medium breeds), bucks about 6 months. Always take the doe "
     "to the buck's cage (a doe defends her own). A willing doe lifts her tail; he mounts and falls off to the side, "
     "done. Many put her back an hour later for a second. Mark the date: kits come in about 31 days, so the nest box "
     "goes in on day 27 or 28. She can be bred again about 2 to 6 weeks after kindling."),
    (r"\b(?:rabbits?|doe)\b[^?]*\b(?:ate|eat\w*|kill\w*)\b[^?]*\b(?:babies|kits|young|litter)\b",
     "A doe eating her kits is usually a first-time mother or stress: dogs, cats or predators at night, noise, the nest "
     "handled too much, or kits that died first (she cleans up the dead). Low protein in the feed adds to it. Give her "
     "a quiet, covered nest box, keep pets and predators away, check the nest calmly once a day to take out any dead "
     "kits, and feed a good pellet of 16 to 18% protein. Most do better the second time; a doe that does it twice "
     "usually isn't bred again."),
    (r"\bduck (?:house|coop|shed|pen)\b|\bclean\w*\b[^?]*\bducks?\b",
     "Keeping a duck house clean: put their water outside it (or over a wire or gravel spot that drains), use deep "
     "straw or shavings and add fresh on top every few days, scooping out wet spots, and clean it out fully every few "
     "weeks. Airflow up high keeps it dry. The old bedding makes great compost."),
    (r"\b(?:raise|raising|keep|keeping|start\w*)\b[^?]*\bducks?(?:lings)?\b(?![^?]*\b(?:water|winter|cold|freez\w*|warm|open|ice)\b)",  # winter's own: sweep 475
     "Raising ducks: ducklings need a brooder at about 90 F the first week, 5 F less each week after, with water deep "
     "enough to dip the whole bill (to clear their nostrils) but no swimming unwatched until they're feathered; an "
     "unmedicated starter, with brewer's yeast for niacin. Grown, they need a dry, predator-proof house at night "
     "(about 4 square feet each), a run, a tub of water to dunk their heads, and greens and bugs. Hardy, quieter than "
     "you'd think, and good layers."),
    (r"\bducks?\b[^?]*\b(?:need|have to have)\b(?![^?]*\bheated\b)[^?]*\b(?:pond|pool|water to swim)\b",  # a heated one is winter's: sweep 475
     "Ducks don't need a pond: a kiddie pool or tub they can dunk their heads in (to keep eyes and nostrils clean) is "
     "enough, changed often since they foul it fast. A pond turns muddy, can spread disease, and draws wild ducks and "
     "predators. They do love a swim, so a pool is a treat."),
    (r"\bhow many eggs\b[^?]*\bducks?\b|\bducks?\b[^?]*\blay\w*\b",
     "Ducks lay well: laying breeds (Khaki Campbell, Indian Runner, Welsh Harlequin) about 250 to 300 eggs a year, "
     "heavier breeds (Pekin, Rouen) about 100 to 200, starting at about 5 to 7 months. They lay early in the morning, "
     "so keep them in until mid-morning and the eggs are in the house."),
    (r"\b(?:raise|raising|keep|keeping|start\w*)\b[^?]*\bturkeys?\b|\bturkey poults?\b",
     "Raising turkeys: poults need a brooder at 95 F the first week, 5 F less each week after, a turkey or game bird "
     "starter (about 28% protein), and each beak dipped in the water so they find it; they're fragile the first weeks. "
     "Keep them apart from chickens where you can (blackhead disease passes from chickens). Grown, they need room, "
     "roosts, a fence they can't fly (clip a wing on heritage birds) and shutting in at night. Broad-breasted whites "
     "reach butcher weight in about 16 to 20 weeks; heritage breeds take 6 to 7 months."),
)


# The flock's everyday care (a chicken sweep, 2026-12-11: 20 of 40 went to the model), each by its subject; the
# flock's own numbers (feed, laying, life) stay the constants above
HENS = (
    # a coop's bedding (a hundred-and-seventy-fourth mixed sweep, 2026-12-18: it went to the model)
    (r"^(?![^?]*\bdeep[- ]litter\b)[^?]*?(?:\b(?:bedding|litter)\b[^?]*\b(?:chickens?|hens?|coop|chicken house|"
     r"nest(?:ing)? box\w*|chicks?)\b|\b(?:chickens?|hens?|coop|chicks?)\b[^?]*\b(?:bedding|litter)\b)",
     "Bedding for chickens: pine shavings are the easy standard (absorbent, dry fast, smell clean); straw is cheap and "
     "good in nest boxes, but holds wet and mites if left; sand on the coop floor is scraped like a litter box and stays "
     "dry, but is cold in winter and needs a dry spot. Hemp is the most absorbent, at a price. Never cedar shavings "
     "(their oils hurt hens' lungs), hay (it molds) or newspaper alone (slick, chicks splay their legs on it). For "
     "chicks, paper towels the first few days, then shavings."),
    # an egg sweep (2026-12-13): pale yolks, double yolks, a fertile egg on the plate
    (r"\b(?:pale|light|yellow|orange|dark)\b[^?]*\byolks?\b|\byolks?\b[^?]*\b(?:pale|light|so yellow|orange|dark)\b",
     "Yolk color is the hen's diet: greens, grass, bugs, yellow corn, alfalfa and marigold petals make deep orange "
     "yolks; a feed based on wheat or white corn with no greens makes pale ones. The egg is just as good. For darker "
     "yolks, let them range or throw them greens, weeds and garden scraps, or a handful of alfalfa pellets."),
    (r"\bdouble[- ]?yolk\w*\b|\btwo yolks\b",
     "Double yolks: two yolks released together, most often from young pullets just starting to lay (their system "
     "isn't regular yet), some heavy breeds, and hens at the end of a laying season. Harmless and safe to eat. They "
     "rarely hatch, so leave them out of the incubator."),
    (r"\b(?:fertil\w*|rooster)\b[^?]*\beggs?\b[^?]*\b(?:safe|eat|eating|taste|different|ok)\b|\b(?:eat|eating)\b[^?]*\bfertil\w* eggs?\b",
     "Fertile eggs are safe to eat and taste the same. Nothing develops unless the egg is kept warm (about 99 F) under "
     "a hen or in an incubator: collect daily and keep them cool and they stay just eggs. The small white ring on a "
     "fertile yolk is the germ; a blood spot is a broken vessel, not a chick."),
    # a second chicken sweep (2026-12-11: each went to the model), before the rows below
    (r"\bhow (?:do|can|should) (?:i|we|you) (?:get|keep|make) (?:my |the |our )?(?:chickens|hens|flock) (?:to )?lay\w*(?: (?:more )?eggs)? (?:in|through|during|over) (?:the )?winter\b|\bwhy (?:don'?t|do) (?:my )?(?:chickens|hens) (?:not )?lay in (?:the )?winter\b",
     "Hens and winter laying: they slow or stop because days drop below about 14 hours of light, and many molt in fa"
     "ll. To keep them laying, add light in the morning (a timer so they get 14 to 16 hours in all, coming on before"
     " dawn so they go to roost at natural dusk), keep their feed at 16 percent layer feed, and fresh unfrozen water"
     ". Many keepers let them rest instead; it may help them lay longer over their lives. Young pullets often lay th"
     "rough their first winter."),
    (r"\bwhy (?:are|is) (?:my |the |our )?(?:eggs?|egg ?shells?) (?:so )?(?:thin|soft|weak|brittle)(?:[- ]shell(?:ed|s)?)?\b|\bthin[- ]shelled eggs\b|\bsoft[- ]shelled eggs\b|"
     r"\b(?:chicken'?s?|hen'?s?)\b[^?]*\beggs?\b[^?]*\b(?:soft|thin|weak)\b"
     r"|^\s*(?:my|our|the) eggs (?:have|are getting) (?:thin|soft|weak) shells\b",  # said as it is (an eighth mixed sweep)
     "Thin or soft shells: usually not enough calcium. Layer feed (about 4 percent calcium) as most of the diet, wit"
     "h oyster shell or crushed baked eggshells in a separate dish for them to take as they need. Too many treats or"
     " scratch dilutes the feed. Other causes: heat, stress, old hens, an early pullet egg, or an illness if a whole"
     " flock suddenly lays soft or wrinkled eggs (worth asking a vet)."),
    (r"\bwhy (?:is|are) there (?:blood|a blood spot|blood spots|meat spots?) (?:in|on) (?:my |the )?eggs?\b|\bblood (?:spots? )?in (?:my |the )?eggs?\b|\beggs?\b[^?]*\b(?:have|has|with|got) (?:blood|meat) spots?\b",
     "Blood spots inside an egg: a tiny blood vessel broke as the yolk formed. Common, harmless, and safe to eat (li"
     "ft it out if you like). Brown meat spots are bits of tissue, also safe. Streaks of blood on the outside of the"
     " shell are often a young pullet's first eggs or a big egg; a lot of blood, often, or a hen that's straining, l"
     "ook at her vent for injury or pecking."),
    (r"\bwhy (?:are|is|do) (?:my |the |our )?(?:chickens?|hens?|flock|birds|layers|pullets) (?:keep )?eat\w* (?:their |the |her )?(?:own )?eggs\b",
     "Hens eating eggs usually starts with a broken egg: thin shells (they need calcium: layer feed and oyster shell"
     "), too few or too bright nest boxes, crowding, boredom, or eggs left too long. Collect eggs twice a day or mor"
     "e, one nest box per 4 to 5 hens kept dim, plenty of calcium and protein, and put ceramic or golf-ball eggs in "
     "the nests. Find the culprit by the yolk on her beak."),
    (r"\bwhat is (?:a )?molt(?:ing)?\b|\b(?:chickens?|hens?)\b[^?]*\b(?:are |is )?molting\b|\bwhy (?:are|is) (?:my )?(?:chickens?|hens?) molting\b|\bhow (?:do|can|should) (?:i|we|you) help (?:my )?(?:chickens|hens) (?:through|with|during) (?:a |the )?molt\b",
     "Molting: once a year, usually in fall, a hen drops her old feathers and grows new ones over 8 to 16 weeks, and"
     " stops laying while she does. It's normal. Help her with more protein (an 18 to 20 percent feed, or some mealw"
     "orms), less handling (new pin feathers hurt), and no stress. Feather loss on the back or head at other times m"
     "ay be a rooster, pecking or mites instead."),
    (r"\bhow (?:do|can|should) (?:i|we|you) (?:tell|know) (?:if|when) (?:a |my |the )?(?:chicken|hen|rooster|bird) is (?:sick|ill|dying|unwell)\b",
     "Signs a chicken is sick: hunched with fluffed feathers, tail down, standing apart, not eating or drinking, eye"
     "s closed in the day, a pale comb, runny or bloody droppings, sneezing, bubbles in the eye, rattly breathing, l"
     "imping, or a swollen crop in the morning. Chickens hide illness, so by the time it shows, act fast: separate h"
     "er and look her over."),
    (r"\bwhat (?:do|should) (?:i|we) do (?:with|for|about) (?:a |my )?sick (?:chicken|hen|rooster|bird)\b|\bhow (?:do|can|should) (?:i|we|you) (?:care for|treat|help) (?:a |my )?sick (?:chicken|hen)\b",
     "A sick chicken: move her to a quiet, warm, separate crate (a dog crate in the garage) so she can rest and can'"
     "t spread it. Water with electrolytes, easy food (layer mash wet, scrambled egg). Check her all over: vent, cro"
     "p (full and squishy in the morning is trouble), feet, mites under the wings, droppings. Breathing trouble, sev"
     "eral sick birds, or sudden deaths: call a poultry vet or your state's poultry lab; some diseases (bird flu) mu"
     "st be reported. Wash your hands and boots between her and the flock."),
    (r"\bhow (?:do|can|should) (?:i|we|you) (?:treat|get rid of|cure) scaly leg(?: mites)?\b|\bscaly leg mites?\b",
     "Scaly leg mites lift the scales on a chicken's legs and make them crusty. Soak the legs in warm soapy water an"
     "d scrub gently with a soft brush, dry them, then coat the legs thickly in petroleum jelly or vegetable oil eve"
     "ry few days for 2 to 3 weeks, which smothers the mites. Treat every bird, clean the roosts, and paint them wit"
     "h oil. The scales take a molt to look normal again."),
    (r"\bhow (?:do|can|should) (?:i|we|you) (?:deworm|worm) (?:my |the |our )?(?:chickens|hens|flock|birds)\b|\bdo (?:chickens|hens) need (?:to be )?(?:wormed|dewormed)\b",
     "Deworming chickens: only treat when they have worms, found by a fecal test (a vet or a kit) or worms seen in d"
     "roppings, since routine dosing breeds resistance. Signs: weight loss, pale comb, diarrhea, fewer eggs. Use a w"
     "ormer labeled for poultry and follow the label's egg withdrawal time (some, like fenbendazole, are approved fo"
     "r layers in the US; others mean throwing eggs out for a set time). Rotate their ground and keep litter dry."),
    (r"\bwhat is coccidiosis\b|\bhow (?:do|can|should) (?:i|we|you) (?:treat|prevent|stop) cocci(?:diosis)?\b|\bcocci(?:diosis)? in (?:chicks|chickens)\b",
     "Coccidiosis: a gut parasite that hits chicks and young birds in damp, dirty litter. Signs: hunched, fluffed, s"
     "leepy, not eating, and bloody or watery droppings; it kills fast. Treat the whole group with amprolium (Corid)"
     " in the water by the label, right away. Prevent with dry, clean litter, clean water, medicated chick starter ("
     "or vaccinated chicks, not both) and letting them meet soil in small doses as they grow."),
    (r"\bhow (?:do|can|should) (?:i|we|you) (?:stop|keep) (?:my |the )?(?:chickens?|hens?|flock|birds|layers|pullets) (?:from )?(?:pecking|picking on|bullying|attacking) (?:each other|one another|another hen|the new ones|a hen)\b|\bwhy (?:are|do) (?:my )?(?:chickens|hens) peck(?:ing)? each other\b"
     r"|^\s*(?:my|our|the) (?:chickens|hens) (?:are|keep) peck\w* (?:each other|one another)\b",  # said as it is (a sixth mixed sweep)
     "Chickens pecking each other: some pecking order is normal, but blood starts real trouble; they're drawn to red"
     ". Separate a bleeding bird until healed, and treat the wound with a spray that's blue or tinted (blu-kote) so "
     "it's hidden. Then fix the cause: crowding (4 sq ft each inside, 10 outside), boredom (scratch, a cabbage to pe"
     "ck, a dust bath), heat, too little protein (16 percent layer feed), or one bully (a few days out of the flock "
     "knocks her down the order)."),
    (r"\bhow (?:high|tall|far apart|wide) (?:should|do) (?:the |my )?(?:roost(?:ing)? ?(?:bars?|poles?)|roosts|perches)\b",
     "Roosting bars: 2 to 4 feet off the floor (lower for heavy breeds), higher than the nest boxes so they don't sl"
     "eep in the nests, and about 12 inches apart and from the wall if stepped. A 2x4 with the wide side up lets the"
     "m cover their toes in winter. About 8 to 10 inches of bar per bird."),
    (r"\b(?:can|should) (?:(?:i|we|my|the) )?(?:let (?:my |the )?)?(?:chickens|hens) free ?range\b|\bis it (?:ok|okay|safe) to (?:let (?:my )?(?:chickens|hens) )?free ?range\b|\bshould (?:my )?(?:chickens|hens) free ?range\b|"
     r"\bhow (?:do|can|should) (?:i|we|you) free[- ]?range\b",
     "Free ranging: yes, it cuts feed costs, and they eat bugs and greens and are happier. The cost is predators (ha"
     "wks by day, foxes and dogs), eggs laid in hidden spots, and a scratched-up garden. Let them out after they've "
     "laid in the morning, have them home in the coop by dusk (they go in on their own once they know it), and give "
     "them cover to hide under. Fence the garden, or use a movable run if losses get high."),
    (r"\bwhat (?:(?:shouldn'?t|can'?t) (?:(?:i|we) )?|not to |should (?:i|we) not |should not (?:i|we) )(?:feed|give) (?:my |the )?(?:chickens|hens|flock)\b|"  # "should I feed" is the feed's: sweep 475
     r"\bwhat (?:is|are) (?:toxic|poisonous|bad) (?:to|for) (?:chickens|hens)\b|"
     r"\bwhat can(?:'t| ?not)? (?:chickens|hens) (?:not )?eat\b",
     "What not to feed chickens: raw or dried beans (toxic until cooked), avocado skin and pit, green potato skins a"
     "nd potato leaves, chocolate, moldy or rotten food, very salty or greasy food, and apple seeds or fruit pits in"
     " quantity. Keep treats and scraps to about 10 percent so they get their layer feed, and never feed them raw eg"
     "g (it starts egg eating)."),
    # sweep 345: "do goats need a heat lamp", "should I close the coop door at night in winter" (the model's)
    (r"^(?![^?]*\b(?:(?:go|come|comes|goes|coming|going|be|is|in) (?:into |in )?heat|heat (?:cycles?|season))\b)[^?]*\b(?:goats?|kids?|sheep|lambs?|ewes?|does?)\b[^?]*\b(?:heat lamps?|heaters?|heat)\b(?![^?]*\bkid(?:ding|s? (?:born|being born)))"
     r"|\bheat lamps?\b[^?]*\b(?:goats?|sheep)\b",
     "Grown goats and sheep don't need a heat lamp: a dry, draft-free shelter with deep bedding, out of wind and rain, "
     "and plenty of hay (digesting it is what keeps them warm) does it, with water kept from freezing. Heat lamps start "
     "many barn fires. A newborn that's wet and chilled in a hard freeze is the exception: dry it, get it fed, and a kid "
     "coat or a secured brooder plate beats a lamp; if you use a lamp, chain it, never just a clamp."),
    (r"^(?![^?]*\b(?:windows?|vents?)\b)[^?]*\b(?:close|shut|lock|leave open)\b[^?]*\b(?:coop|chicken house|hen house)(?: door| pop "
     r"door)?\b[^?]*\b(?:night|winter|cold)\b",  # a window or vent is the ventilation row (sweep 374)
     "Close the coop's door at night, every night, winter or not: that's what keeps out raccoons, foxes and owls. Leave "
     "the vents up high open, though, even in the cold: moisture trapped inside, not the cold itself, is what gives "
     "frostbite. Open it again in the morning once it's light."),
    # winter (a winter sweep two, 2026-12-11), first
    (r"\b(?:chickens?|hens?|flock|coop)\b[^?]*\b(?:need|want)\w*\b[^?]*\b(?:heat|heater|heat lamp|heated)\b[^?]*\bwinter\b|\bdo (?:chickens?|hens) need heat\b"
     r"|\bshould (?:i|we) heat (?:my |the |our )?(?:chicken )?coop\b"  # sweep 561
     # sweep 336: "should I give the chickens a heat lamp" (the model's)
     r"|\bshould (?:i|we) (?:give|get|put|use) (?:the |my |our )?(?:chickens?|hens?|flock|coop)\b[^?]*\b(?:heat lamps?|heaters?)\b",
     "Chickens don't need heat in winter: cold-hardy breeds stay warm by fluffing their feathers and roosting together, "
     "and heat lamps cause many coop fires. What they need: a dry, draft-free coop with ventilation up high (moisture, "
     "not cold, gives frostbite), roosts wide enough to cover their toes, deep litter, water kept from freezing (a heated "
     "base rated for it), and a little scratch grain in the evening."),
    (r"\bwhat (?:do|should|can) (?:i )?(?:feed )?(?:chickens?|hens?|flock|birds|layers|pullets) (?:eat|be fed)\b|\bwhat (?:should|do) (?:i|we) feed (?:my |the )?(?:chickens?|hens?|flock|birds|layers|pullets)\b|"
     r"\bwhat(?:'s| is) (?:a )?(?:good|the best) (?:chicken|layer|hen) feed\b",
     "What chickens eat: a complete layer feed (16% protein) as most of it, free choice, from about 18 weeks or the "
     "first egg; chick starter before that. Oyster shell in its own dish for calcium, and grit if they don't range. "
     "Treats and scraps under 10% of what they eat, or eggs and health suffer. Clean water always: a hen drinks about a "
     "pint a day, more in heat."),
    (r"\b(?:what|which)\b[^?]*\b(?:scraps|leftovers|treats|kitchen waste)\b[^?]*\b(?:feed|give)\b[^?]*\b(?:chickens?|hens?|flock|birds|layers|pullets)\b|"
     r"\b(?:scraps|treats)\b[^?]*\b(?:for|to) (?:my |the )?(?:chickens?|hens?|flock|birds|layers|pullets)\b|"
     r"\bcan (?:chickens|hens)\b[^?]*\beat\b[^?]*\b(?:scraps|leftovers|kitchen)\b",
     "Scraps for chickens: most greens, vegetable trimmings, fruit, squash and pumpkin, cooked rice, pasta and beans, "
     "plain bread in small amounts, mealworms. Never: avocado skin and pit, raw dried beans, green potato peels, moldy "
     "or rotten food, very salty or sugary food, chocolate, coffee grounds. Under 10% of what they eat, so the feed "
     "stays the main meal. (Check your local rules: some places bar feeding meat scraps to poultry.)"),
    (r"\bbumble ?foot\b|"
     r"\b(?:chickens?|hens?|roosters?)\b[^?]*\b(?:has|have|got) (?:a )?swollen (?:foot|feet|toe|pad)\b|\b(?:chicken'?s|hen'?s) (?:foot|feet|toe|pad) is swollen\b",
     "Bumblefoot is a staph infection in a chicken's foot pad, from a cut or a hard landing: a swollen pad, often with a "
     "round black scab, and limping. Early: soak the foot in warm water with Epsom salt 10 minutes, dry it, put on an "
     "antiseptic spray and wrap it, and keep her on soft bedding. A hard core under the scab needs it removed: a vet's "
     "job, or done carefully with gloves and clean tools. Lower roosts (under 2 feet to land from), no sharp edges, and "
     "dry litter prevent it."),
    (r"\b(?:stop|keep|prevent)\w*\b[^?]*\b(?:chickens?|hens?|flock|birds|layers|pullets)\b[^?]*\beat\w* (?:their |the |her )?(?:own )?eggs\b|\begg[- ]eating\b",
     "Hens eating eggs: collect eggs twice a day or more, add nesting boxes (one for every 4 to 5 hens) kept dim and "
     "well bedded so eggs don't break, and check that the layer feed and oyster shell are there (thin shells break, and "
     "a taste follows). Put ceramic or golf-ball eggs in the nests, or blow out an egg and fill it with mustard. Find "
     "the culprit by yolk on her beak; a roll-away nest box stops a hen that won't quit."),
    (r"\b(?:chickens?|hens?|flock|birds|layers|pullets)\b[^?]*\b(?:need|have) (?:a )?heat lamps?\b|\bheat lamps?\b[^?]*\b(?:coop|(?:chickens?|hens?|flock|birds|layers|pullets))\b",
     "Grown chickens don't need a heat lamp: their feathers keep them warm well below freezing if the coop is dry, "
     "draft-free at roost height, and vented up high. Heat lamps start many coop fires (dust and straw, a lamp that "
     "falls), and birds kept warm can't handle an outage. Chicks do need heat: a brooder plate is safer than a lamp; a "
     "lamp only clamped and wired twice over, never by straw."),
    (r"\bkeep\w*\b (?:my |the )?(?:chickens?|hens?|flock|birds|layers|pullets) (?:cool|from overheating)\b|\b(?:chickens?|hens?|flock|birds|layers|pullets)\b[^?]*\b(?:heat ?wave|hot weather|summer heat)\b",
     "Keeping chickens cool: shade all day, cool water in more than one place (ice in it on the worst days), a coop "
     "vented high and low so hot air leaves, and a mister or a wet patch of ground in the shade. Frozen watermelon or "
     "peas as treats, but less scratch grain. Panting with wings held out is normal heat; a hen lying limp, eyes closed, "
     "is in trouble: into shade, her feet and legs in cool (not ice) water."),
    (r"\b(?:integrat|introduc|add)\w*\b (?:new |more )?(?:(?:chickens?|hens?|flock|birds|layers|pullets)|chicks|birds)\b[^?]*\b(?:flock|together|to)\b|"
     r"\bintegrat\w*\b (?:new )?(?:chickens?|hens?|flock|birds|layers|pullets)\b|\b(?:new|more) (?:chickens?|hens?|flock|birds|layers|pullets)\b[^?]*\b(?:flock|introduc\w*|integrat\w*)\b",
     "Adding new chickens: quarantine them 30 days, out of sight and downwind of the flock, to catch illness or mites "
     "before they spread. Then see-but-no-touch for a week (a wire pen beside the run), and move them in together at "
     "night on the roost. Expect pecking order fights for a few days: extra feeders and waterers and places to hide. "
     "Blood drawn, a bird bullied into a corner, or one ganged up on: separate it. Add at least 2 or 3, never one alone."),
    # sweep 557: a brooder's chicks, what chicks eat, raising meat chickens (the model's)
    (r"\bhow many chicks\b[^?]*\bbrooder\b|\bbrooder\b[^?]*\b(?:space|room|big|size)\b|\b(?:space|room)\b[^?]*\bchicks\b[^?]*\bbrooder\b",
     "A brooder's room: about 1/2 square foot a chick for the first 2 weeks, 1 square foot by 4 weeks and 2 to 2 1/2 "
     "by 6 weeks (meat birds grow faster and need it sooner). A 100-gallon stock tank holds about 15 to 20 chicks to "
     "3 weeks. Room to get away from the heat matters as much as the floor: they should spread out, not pile up or "
     "huddle."),
    (r"^(?![^?]*\b(?:won'?t|not|isn'?t|aren'?t|stopped|sick|weak|lethargic)\b)(?:[^?]*\bwhat\b[^?]*\b(?:feed|give)\b[^?]*\b(?:baby )?chicks\b|[^?]*\bwhat (?:do|should|can) (?:baby )?chicks eat\b|[^?]*\bchick (?:feed|food|starter)\b)",
     "Feeding chicks: chick starter, 18 to 20% protein (crumbles), free choice, from day one to about 8 weeks, then a "
     "grower until laying, then layer feed. Medicated starter (amprolium) guards against coccidiosis; skip it if they "
     "were vaccinated for it. Meat birds want a 20 to 22% broiler starter. Clean water always, and if you give them "
     "treats or anything besides crumbles, chick grit too."),
    (r"\b(?:raise|raising|keep|start)\b[^?]*\bmeat (?:chickens?|birds?)\b|\b(?:raise|raising)\b[^?]*\bbroilers?\b",
     "Raising meat chickens (Cornish Cross): chicks in a brooder at 95 F, down 5 F a week, on 20 to 22% broiler "
     "starter. From week 2, take the feed away 12 hours a night so they don't grow faster than their legs and hearts "
     "can bear. Outside at 3 to 4 weeks once feathered, in a moved pen on grass or a clean dry floor, with plenty of "
     "water and shade, since they overheat. Butcher at 8 to 9 weeks, about 6 lb live; each eats about 15 lb of feed. "
     "Freedom Rangers and other slower breeds take 10 to 12 weeks and forage more."),
    (r"\bwhen\b[^?]*\bchicks\b[^?]*\b(?:go|move|put)\b[^?]*\b(?:outside|out|coop)\b",
     "Chicks can go outside full time at about 6 to 8 weeks, when they're fully feathered and the nights stay above "
     "about 50 F (heavier breeds handle a bit cooler). Before then, short visits on warm days, supervised. Move them to "
     "a coop that's predator-tight, with a heat source turned down week by week until they don't need one."),
    (r"\b(?:tell|know|sex|sexing)\b[^?]*\b(?:chicks?|pullets?|cockerels?)\b[^?]*\b(?:rooster|cockerel|male|hen|female|boy|girl)\b|"
     r"\b(?:is|tell if) (?:my |a |the )?chick (?:is )?a rooster\b|"
     r"\btell\b[^?]*\brooster\b[^?]*\bhens?\b|\btell\b[^?]*\bhens?\b[^?]*\brooster\b",
     "Telling a cockerel from a pullet: sex-link breeds tell you at hatch by color. Otherwise you can't be sure until "
     "about 6 to 8 weeks: cockerels grow combs and wattles bigger and redder sooner, stand taller with thicker legs, and "
     "act bolder. At 12 to 16 weeks the hackle and saddle feathers settle it: long and pointed on a rooster, round on a "
     "hen. The first crow is the proof."),
    (r"\bcandl\w*\b (?:the |my |chicken )?eggs?\b|\bhow (?:do|can) (?:i|you) candle\b",
     "Candling eggs: in a dark room, hold a bright small flashlight to the big end of the egg. Day 7: a fertile egg "
     "shows a dark spot with red veins spreading like a spider; a clear one is infertile; a red ring is an early death. "
     "Day 14 to 18: dark and filled, with a clear air cell at the big end. Remove clear and dead ones (they can rot and "
     "burst). Work fast, a few seconds each, and handle with clean hands."),
    (r"\bhumidity\b[^?]*\b(?:incubat\w*|hatch\w*)\b|\bincubat\w*\b[^?]*\bhumidity\b",
     "Incubating chicken eggs: 99.5 F in a forced-air incubator (101 to 102 F at the top of the eggs in a still-air "
     "one), humidity 40 to 50% for days 1 to 18, turning at least 3 times a day (an odd number). Lockdown at day 18: "
     "stop turning and raise the humidity to 65 to 75%, and keep the lid shut until the chicks are out and dry, about "
     "day 21. A hygrometer and thermometer you've checked matter more than the incubator's own dial."),
    (r"\b(?:do|does)\b[^?]*\b(?:need|have to have) (?:a )?rooster\b[^?]*\beggs?\b",
     "No: hens lay eggs without a rooster. A rooster only makes them fertile, for hatching chicks. Without one, the eggs "
     "are just as good to eat. A rooster protects the flock and keeps order, but he's loud, can be hard on hens (and "
     "people), and many towns that allow hens forbid roosters."),
    (r"\b(?:wash|washing|rinse)\b[^?]*\b(?:fresh |farm )?eggs?\b|\beggs?\b[^?]*\b(?:washed|unwashed)\b|"
     r"\bclean\w* (?:fresh |farm |chicken |the |my |dirty |muddy )?eggs\b|\bdirty eggs\b|\beggs (?:are|look) (?:dirty|muddy|poopy)\b|"
     # farm or backyard eggs and the fridge (an egg sweep, 2026-12-13)
     r"\brefrigerat\w*\b[^?]*\b(?:fresh|farm|backyard|chicken) eggs\b|\b(?:fresh|farm|backyard|chicken) eggs\b[^?]*\brefrigerat\w*\b",
     "Fresh eggs: unwashed, they keep their bloom, a coating that seals out bacteria, and stay good on the counter about "
     "2 weeks (longer in the fridge). Wash only right before using, or wash dirty ones with water warmer than the egg "
     "(at least 20 F warmer, never cold, which pulls bacteria in), dry them, and refrigerate them from then on. Clean "
     "nests mean fewer dirty eggs. US stores sell washed eggs, which must stay cold."),
    (r"\b(?:add|adding|use|using|give|giving)\b (?:a |extra |supplemental |artificial )?(?:light|lighting|lights)\b[^?]*\b"
     r"(?:laying|layers|(?:chickens?|hens?|flock|birds|layers|pullets)|coop|winter)\b|\blight\b[^?]*\bwinter laying\b|"
     r"\bhow many hours of (?:day)?light\b[^?]*\b(?:hens?|chickens?|lay\w*)\b",
     "Lights for winter laying: hens need about 14 to 16 hours of light a day to lay well. Add light in the morning, on a "
     "timer, so they go to roost with the natural dusk (a sudden dark leaves them off the roost). A warm-white LED, "
     "secured well away from bedding, never a heat lamp. It's your choice: many let hens rest over winter, which may "
     "help them lay longer over their lives."),
    (r"\bpast[ye] butt\b|\bchicks?\b[^?]*\b(?:are |is |look |got )?past(?:y|ed)(?: up)?\b|\bpasting (?:up|vent)\b|\bpasted vent\b",
     "Pasty butt is droppings dried over a chick's vent, blocking it: it can kill in a day or two. Hold her bottom under "
     "warm running water or soak it on a warm wet cloth to soften it, then gently work it off (don't pull, which tears "
     "skin), dry her well and back under the heat. A dab of petroleum jelly helps it not stick again. Check chicks "
     "daily the first 2 weeks; a brooder too hot or too cold causes it."),
    (r"\b(?:give|giving|feed|feeding|need|needs)\b[^?]*\b(?:chicken|poultry|insoluble)? ?grit\b|\bgrit\b[^?]*\b(?:chickens?|hens?|flock|birds|layers|pullets)\b",
     "Grit for chickens: chickens have no teeth, so they grind food in the gizzard with small stones. Birds that range "
     "find their own; birds kept in a run, or fed scraps, grains or treats, need chick grit (for chicks eating anything "
     "but starter) or poultry grit in a dish of its own, free choice. It's not oyster shell: that's calcium, not for "
     "grinding."),
    (r"\boyster shells?\b",
     "Oyster shell: yes, for laying hens, in its own dish, free choice: they take what they need for strong shells. "
     "Not mixed into the feed, and not for chicks, pullets not yet laying, or roosters (too much calcium harms their "
     "kidneys). Thin or soft shells mean it's missing. Dried, crushed eggshells work too."),
    (r"\bclip\w*\b[^?]*\b(?:chicken'?s?|hen'?s?|bird'?s?)? ?wings?\b",
     "Clipping a chicken's wing: one wing only, so she can't balance to fly. Spread the wing and cut the first 10 long "
     "flight feathers (the primaries) about halfway, below the end of the shorter feathers over them. Never cut a "
     "blood feather (a new one with a dark, blood-filled shaft): it bleeds badly (cornstarch or flour stops it). It "
     "doesn't hurt, like a haircut, and grows back after the next molt."),
    # the seasonal sweep (2026-12-12): the flock's winter and a winter waterer went to the model
    (r"\b(?:winteri[sz]\w*|freez\w*)\b[^?]*\b(?:chicken |hens'? |poultry )?waterers?\b|\bwaterers?\b[^?]*\bwinter\b",
     WATER_FROZEN),
    (r"\b(?:what (?:should|do) (?:i|we) do with|how (?:do|should|can) (?:i|we) (?:care for|look after|take care of|keep)) "
     r"(?:my |the |our )?(?:chickens|hens|flock)\b[^?]*\bwinter\b|\bwinteri[sz]\w* (?:my |the |our |a )?(?:chicken )?"
     r"coop\b|\bget (?:my |the |our )?(?:chickens|hens|flock|coop) ready for winter\b",
     "The flock in winter: chickens handle cold well (no heat lamp: they start coop fires, and hens used to heat "
     "suffer when it fails); what hurts them is damp and drafts. Keep the coop dry with vents up high above the roosts "
     "but no draft at roost level, deep dry litter, and wide roosts so they cover their toes. Keep their water open (a "
     "heated base under a metal waterer), give a handful of scratch grains in the evening for warmth overnight, and "
     "rub petroleum jelly on big combs in deep cold against frostbite. Laying slows with the short days; that's "
     "normal unless you add morning light."),
)


# A bee sweep three (2026-12-12: 19 of 40 went to the model), checked before `BEES_HOW`: capped honey and its water,
# bottling and creamed honey, an inspection, a laying worker, swarm signs (the smoker, a mite wash and oxalic acid
# stay the older rows', widened), wax moths, fondant, supers and an excluder, robbing, a sting (an allergic one is an emergency), combining hives,
# a hive's site and a bee waterer.
# A fourth round (a second beekeeping sweep, 2026-12-13: 10 of 40 went to the model): brood, drones and workers, and
# selling honey (a mite count, treating and crystallized honey widened `BEES`' older rows instead). Checked first.
# A third chicken round (a chicken sweep, 2026-12-13: 12 of 40 went to the model): a dust bath, the best layers,
# collecting eggs, an egg-bound hen and rats in the feed. After `HENS` (whose rows were widened for the rest).
# Goats, a second round (a goat sweep, 2026-12-13: 18 of 40 went to the model): grain, getting ready for kidding,
# kids and hay, how many to start with, dairy and meat breeds, minerals and copper (never a sheep's), a temperature,
# urinary calculi and shelter. After `STOCK`, so the older answers stay theirs.
GOATS_TWO = (
    # a seventy-ninth mixed day (2026-12-15): home dairy, said as it is
    # an eightieth mixed day (2026-12-15): wool and fiber, said as they are
    (r"\b(?:sheep|ewe|ram|lamb|goat|alpaca|llama)\b[^?]*\b(?:got )?(?:nicked|cut)\b[^?]*\bshear\w*\b|\bshear\w*\b[^?]*\b(?:nicked|cut)\b[^?]*\b(?:sheep|ewe|ram|lamb)\b",
     "A nick at shearing: small cuts are common. Stop the bleeding with pressure, clean it with dilute iodine "
     "or chlorhexidine, and spray it with a wound spray that keeps flies off, since blowflies find fresh cuts "
     "in warm weather. A deep cut, one that won't stop bleeding, a cut teat or penis sheath, or one that later "
     "turns hot, swollen or smelly: call the vet. Check the animal's tetanus shot is up to date."),
    (r"\b(?:llamas?|alpacas?|camels?)\b[^?]*\bspit\w*\b",
     "Llamas and alpacas mostly spit at each other over food or mates; one that spits at a person is usually "
     "scared or annoyed, or was bottle-raised and treats people like other llamas. Step back and give it space;"
     " spit is harmless and washes off, though it smells. Don't push its head or yell. Calm, quiet handling, "
     "catching it in a small pen instead of chasing it, and halter training help. A bottle-raised male that's "
     "pushy with people can become dangerous as he grows: get advice from an experienced breeder."),
    (r"\b(?:alpacas?|llamas?)\b[^?]*\b(?:toenails?|nails)\b",
     "Alpaca and llama toenails need trimming every 2 to 3 months, more on soft ground. Have a helper hold the "
     "animal against a wall, lift each foot, and use foot-rot shears or sharp hand pruners to trim the nail "
     "level with the pad, a little at a time from the side; it shouldn't curl over or poke past the pad. Pink "
     "or bleeding means too far: stop and press styptic powder on it. Doing it at shearing saves a catch."),
    (r"\bwool blind\w*\b|\b(?:sheep|ewe|ram|lamb)\b[^?]*\bwool\b[^?]*\b(?:over|in|covering) (?:its |her |his |their )?eyes\b",
     "Wool blindness is wool grown over a sheep's eyes so it can't see well, which makes it nervous, slow to "
     "find feed and easier prey. Trim the wool around the eyes with blunt-tipped scissors or hand shears, "
     "keeping your fingers between the blade and the eye, every few months between shearings. Some breeds need "
     "it often, and open-faced sheep don't."),
    (r"\bangora\b[^?]*\b(?:matted|mats|tangled|felted)\b",
     "A matted angora rabbit: work the mats apart with your fingers and a wide-tooth comb, holding the skin "
     "flat; cut out only those that won't come, with blunt scissors and a comb slid between the mat and the "
     "skin first, because rabbit skin tears very easily. Blow the coat out with a pet blower once a week, keep "
     "the floor clean and dry, and harvest the wool every 3 to 4 months. A rabbit that stops eating or passes "
     "few droppings may have swallowed wool and needs a vet now."),
    (r"\b(?:goats?|doe|nanny)\b[^?]*\b(?:holding (?:her |back (?:her )?)?milk|won'?t let (?:her )?milk down|won'?t let down)\b",
     "A doe holding her milk: let-down follows calm and routine, so milk at the same times and place, with "
     "grain on the stand in front of her, and wash and massage the udder with a warm cloth for a minute first; "
     "gently bumping the udder, as a kid does, helps. A new milker, a dog, noise, or her kids nearby (or a kid "
     "she's still nursing) make her hold it back. A first freshener may take a week or two to settle in. A hot,"
     " hard half or clots in the milk: check for mastitis."),
    (r"\bmilk(?:ing)? machine\b[^?]*\b(?:lost|losing|no|low|weak|won'?t hold) (?:suction|vacuum|pressure)\b|\bmilk(?:ing)? machine\b[^?]*\b(?:isn'?t|not|won'?t) (?:sucking|pulling|working)\b",
     "A milking machine losing suction is nearly always an air leak: check that the lid's gasket is clean and "
     "seated, every hose for cracks, pinholes and loose ends, and the teat cup liners (inflations) for splits; "
     "they wear out and cause most leaks, so replace them on the maker's schedule. Then check the pulsator, and"
     " the pump's oil and filter if it's an oil pump. With the cups closed off, the gauge should hold steady at"
     " the vacuum the maker gives for your animal."),
    (r"\b(?:cows?|goats?|heifers?|doe)\b[^?]*\bkick\w*\b[^?]*\b(?:bucket|pail|milk\w*|me)\b|\bkick\w*\b[^?]*\b(?:at|during|while) milking\b",
     "An animal kicking at milking: find the reason first: sore or chapped teats, a painful full udder, cold "
     "hands, flies, or rough handling. Have her head in the stanchion with feed in front of her, sit close with"
     " your head against her flank, and keep a hand ready at the hock; a kick bar or hobble over the hocks "
     "stops it safely while she learns. Milk into a smaller pail you can pull away, and pour it off into a "
     "covered can as you go."),
    (r"\b(?:do|does|should)\b[^?]*\bgoats?\b[^?]*\b(?:need|get|have)\b[^?]*\bgrain\b|\bgrain\b[^?]*\bgoats?\b",
     "Grain for goats: most don't need it. Good hay and browse feed a dry doe, a wether or a buck. Grain is for does in "
     "milk (about 1 lb per 3 lb of milk), the last month of pregnancy, and growing kids, brought up slowly. Too much "
     "causes bloat and acidosis, and in wethers and bucks it brings urinary stones: keep theirs low or none."),
    (r"\bprepar\w*\b[^?]*\bkidding\b|\bkidding (?:kit|supplies)\b|\bget\w* ready\b[^?]*\bkidding\b"
     r"|\bwhat do (?:i|we) need for kidding\b(?![^?]*\b(?:stuck|help|now|labou?r|pushing)\b)",
     "Getting ready for kidding: a clean, dry, draft-free kidding pen with fresh straw a week or two before her due date "
     "(about 150 days from breeding). A CD&T booster about 4 weeks before. The kit: towels, gloves and lube, iodine for "
     "navels, a bulb syringe, a heat source for chilled kids, colostrum (frozen or a replacer), a bottle and nipple, a "
     "flashlight, and your vet's number. Trim the hair around her udder and tail."),
    (r"\bwhen\b[^?]*\b(?:baby goats|goat kids|kids)\b[^?]*\b(?:eat\w*|start\w*)\b[^?]*\b(?:hay|grain|solid)\b",
     "Kids start nibbling hay and browse at about 1 to 2 weeks old: offer fine, soft hay and fresh water from the start, "
     "and a little kid starter grain from about 2 weeks. By weaning at 8 to 12 weeks they should eat hay and grain well."),
    (r"\bhow many goats\b[^?]*\b(?:get|start|buy|keep|have)\b",
     "How many goats to start with: two at least, since a goat alone frets and cries. Two or three does (or a doe and a "
     "wether for company) is a good start: enough milk for a household from one or two in milk, and few enough to learn "
     "on. Each needs about 15 to 20 sq ft of shelter and 200 or more outside."),
    (r"\b(?:best|good)\b[^?]*\b(?:goat )?breeds?\b[^?]*\bmilk\b|\bdairy goat breeds?\b|\bmilk goat breeds?\b|"
     r"\bbreeds?\b[^?]*\bgoats?\b[^?]*\b(?:milk|dairy)\b|\b(?:good|best) goats?\b[^?]*\bmilk\b",
     "Dairy goat breeds: Nubians (rich, high-butterfat milk, loud and floppy-eared), Saanens (the most milk, milder), "
     "LaManchas (calm, good milkers), Alpines and Oberhaslis (hardy, steady). For a small place, Nigerian Dwarfs give "
     "less but very rich milk (about 1 to 2 quarts a day) and need less room and feed."),
    (r"\b(?:best|good)\b[^?]*\b(?:goat )?breeds?\b[^?]*\bmeat\b|\bmeat goat breeds?\b|\bbreeds?\b[^?]*\bgoats?\b[^?]*\bmeat\b",
     "Meat goat breeds: Boers (the biggest and fastest-growing, the standard), Kikos (hardy, good mothers, need less "
     "care and worming), Savannas (heat-tolerant), Spanish (rugged browsers) and Myotonic or fainting goats (small, "
     "meaty). Crosses like Boer x Kiko combine growth and hardiness."),
    (r"\b(?:do|does)\b[^?]*\bgoats?\b[^?]*\bneed\b[^?]*\bminerals?\b|\bminerals?\b[^?]*\bgoats?\b",
     "Minerals for goats: a loose mineral made for goats, free choice, always (blocks are too hard for their teeth). "
     "Goats need more copper and selenium than sheep or cattle, so a goat mineral, not a sheep one. Baking soda free "
     "choice helps their rumen, and a selenium supplement matters where soils are low in it (ask your vet)."),
    (r"\bcopper\b[^?]*\bgoats?\b|\bgoats?\b[^?]*\bcopper\b",
     "Copper for goats: they need far more than sheep, and many areas' soils, hay and water are low in it or tie it up "
     "(sulfur, iron, molybdenum). Signs of lack: a rough, faded coat (black goats turn rusty), a fishtail (bald tail "
     "tip), and more worms. A goat mineral free choice; copper oxide boluses if your vet confirms a lack. Never give "
     "goat minerals or copper to sheep: copper poisons sheep."),
    (r"\b(?:take|check|read)\w*\b[^?]*\bgoat'?s?\b[^?]*\btemp\w*\b",
     "Taking a goat's temperature: a digital rectal thermometer with a little lubricant, slid in about an inch with a "
     "string tied to it, held about a minute with the goat restrained. Normal is about 101.5 to 103.5 F (38.6 to 39.7 C), "
     "a bit higher in heat or after running. Over 104 F or under 100 F, call your vet."),
    (r"\burinary calculi\b|\b(?:urinary|bladder|kidney) stones?\b[^?]*\bgoats?\b|\bgoats?\b[^?]*\b(?:urinary|bladder) stones?\b",
     "Urinary calculi: stones blocking a male goat's urethra (wethers most, and bucks). A goat straining to pee with "
     "little or nothing coming, crying, tail up, or kicking at his belly is an emergency: a vet now, since a burst "
     "bladder kills within hours. Prevent it with little or no grain for males, a calcium to phosphorus ratio of about "
     "2:1 (grass hay, some alfalfa), lots of clean water, loose salt, and waiting to wether until 2 months or older if you can."),
    (r"\bwhat\b[^?]*\bshelter\b[^?]*\bgoats?\b|\bgoats?\b[^?]*\bshelter\b",
     "Shelter for goats: three sides and a roof facing away from the prevailing wind is enough in most places: dry and "
     "draft-free, since goats hate rain and get sick when wet. About 15 to 20 sq ft a goat, with dry bedding, ventilation "
     "up high, a raised sleeping shelf they like, and hay kept dry."),
)


# Pigs, a second round (a pig sweep, 2026-12-13: 16 of 40 went to the model): what not to feed, an electric fence,
# a wallow, iron for piglets, pasture, loading, shelter, smell, pigs with chickens, a feeder pig, heat stress, grass,
# manure, a shot and how many to raise. After `GOATS_TWO`, so the older answers stay theirs.
# Rabbits, a second round (a rabbit sweep, 2026-12-13: 16 of 40 went to the model, and a nest box got the hens'):
# greens, what not to feed, pellets, rebreeding, meat breeds and how long to raise them, a nest box, wry neck, a wet
# bottom, flies, cleaning a hutch, handling and fur loss. Checked just before `RABBITS`, its rows narrow.
# Ducks, a second round (a duck sweep, 2026-12-13: 21 of 40 went to the model, and duck water, ducks in the garden and
# grit got the wrong rows): each names a duck, so other birds keep theirs. Checked before `FOWL`.
DUCKS_TWO = (
    (r"\b(?:do|does)\b[^?]*\bducks?\b[^?]*\bneed\b[^?]*\b(?:a )?(?:coop|house|shelter)\b",
     "A house for ducks: yes, a dry, predator-proof one to shut them in at night: about 4 to 6 sq ft a duck, "
     "low to the ground with a wide door and a ramp no steeper than a gentle slope (ducks don't roost or climb "
     "well), 1/2 in hardware cloth over vents, and good ventilation, since ducks put out a lot of moisture. "
     "Keep their water outside it."),
    (r"\btemp\w*\b[^?]*\bducklings?\b|\bducklings?\b[^?]*\btemp\w*\b|\bhow warm\b[^?]*\bducklings?\b",
     "Ducklings' temperature: about 90 F under the heat the first week, then 5 F less each week until about 4 "
     "to 6 weeks, when they're feathering and it matches the outside. They need heat for less time than chicks."
     " Watch them: huddled is cold, spread out and panting is hot. A heat plate is safer than a lamp."),
    (r"\bwhen\b[^?]*\bducklings?\b[^?]*\bswim\w*\b|\bducklings?\b[^?]*\bswim\w*\b",
     "Ducklings swimming: brooder ducklings have no waterproofing oil until they feather at about 4 to 5 weeks "
     "(a mother duck oils hers), so they chill and can drown. From about a week old, short supervised swims in "
     "a shallow dish of warm water with a way out, then dry them and back under the heat. Never unattended, "
     "never cold water."),
    (r"\bwhen\b[^?]*\bducklings?\b[^?]*\b(?:go|move|put)\b[^?]*\b(?:outside|out)\b",
     "Ducklings can go outside full time at about 6 to 8 weeks, once they're fully feathered and the nights "
     "stay above about 50 F; on warm days from about 2 to 3 weeks for a few supervised hours, with shade and "
     "shelter from hawks."),
    (r"\bhow many (?:drakes|males)\b[^?]*\bducks?\b|\b(?:drake|male) (?:to|per) (?:duck|hen|female)s?\b",
     "Drakes to ducks: one drake for every 4 to 6 ducks at most, or none (ducks lay without one). Too many "
     "drakes overmate the females, pulling feathers and injuring them, even drowning them in a pond. Extra "
     "drakes can live together in a bachelor group away from the ducks."),
    (r"\b(?:keep|clean)\w*\b[^?]*\bducks?'?\b[^?]*\bwater\b[^?]*\bclean\b|\bduck water\b[^?]*\bclean\b",
     "Keeping duck water clean: ducks muddy it in minutes, so set waterers on a wire platform or a bed of "
     "gravel over a drain, outside the house. Deep enough to dunk the whole head (eyes and nostrils), changed "
     "daily; a kiddie pool emptied every day or two onto the garden. A spigot or hose nearby saves hours."),
    (r"\bcan ducks?\b[^?]*\bfly\b|\b(?:do|will)\b[^?]*\bducks?\b[^?]*\bfly (?:away|off)\b",
     "Can ducks fly? Most domestic breeds (Pekins, Rouens, Runners, Khaki Campbells) are too heavy to fly more "
     "than a flutter. Mallards, Call ducks and Muscovies can fly well, and young, light ducks sometimes do: "
     "clip one wing's flight feathers, or keep them in a covered run."),
    (r"\bwhat\b[^?]*\b(?:can'?t|can ?not|shouldn'?t|not)\b[^?]*\bducks?\b[^?]*\beat\b|\bwhat can ducks not eat\b|\bwhat\b[^?]*\bnot (?:to )?feed\b[^?]*\bducks?\b",
     "What ducks shouldn't eat: bread and crackers beyond a bite (they fill up on them and miss nutrition; "
     "angel wing in young ducks), avocado, chocolate, onions, raw or dried beans, moldy or spoiled food, salty "
     "snacks, and anything sugary. Lettuce, peas, chopped greens, worms and slugs are good treats."),
    (r"\b(?:get|make)\b[^?]*\bducks?\b[^?]*\b(?:go in|go inside|go to bed|in at night)\b|\bducks?\b[^?]*\bwon'?t go in\b",
     "Getting ducks in at night: make it routine at the same time each evening, with a treat or their feed "
     "waiting inside and a light on. Walk slowly behind them, arms or a long stick held out wide to guide (they"
     " move as a group), never chasing. A few evenings of this and most go in on their own."),
    (r"\bduck eggs?\b[^?]*\bbetter\b|\bduck eggs? (?:vs\.?|or|and) chicken eggs?\b|\bdifference\b[^?]*\bduck eggs?\b",
     "Duck eggs and chicken eggs: a duck egg is about 30 to 50% bigger, with a larger, richer yolk, more fat "
     "and protein, and a thicker shell, so it keeps longer. They're prized for baking (cakes rise higher). Some"
     " people allergic to chicken eggs can eat duck eggs, and the reverse; check with a doctor first."),
    (r"\bcan (?:i|we|you)\b[^?]*\beat duck eggs\b|\bare duck eggs (?:safe|ok|okay|good) to eat\b",
     "Duck eggs: yes, eat them like chicken eggs. Cook them until the white is firm and the yolk set, since a "
     "duck egg's porous shell and wet nests can carry salmonella. Collect them daily, wash dirty ones in water "
     "warmer than the egg just before use, and refrigerate them."),
    (r"\b(?:keep|stop)\w*\b[^?]*\bducks?\b[^?]*\b(?:out of|from)\b[^?]*\bgarden\b",
     "Keeping ducks out of a garden: a fence about 2 ft high is usually enough (most ducks don't fly), or "
     "poultry netting. They eat seedlings and tender greens and trample beds, so keep them out until plants are"
     " established, then let them in under watch to clear slugs and bugs."),
    (r"\bducks?\b[^?]*\bslugs?\b|\bslugs?\b[^?]*\bducks?\b",
     "Ducks and slugs: yes, ducks are among the best slug control there is, Indian Runners and Khaki Campbells "
     "most of all, and they scratch less than chickens. Let them through the garden once plants are big enough "
     "not to be eaten, mornings when slugs are out, and keep them off seedling beds."),
    (r"\bbedding\b[^?]*\bducks?\b|\bducks?\b[^?]*\bbedding\b",
     "Bedding for ducks: straw or pine shavings, deep, since ducks make a wet house. Never hay (it molds and "
     "carries aspergillosis) or cedar shavings. Fork out wet spots often, add fresh on top, and keep their "
     "water outside."),
    (r"\b(?:do|does)\b[^?]*\bducks?\b[^?]*\bneed\b[^?]*\bgrit\b|\bgrit\b[^?]*\bducks?\b",
     "Grit for ducks: yes, ducks need insoluble grit to grind food in the gizzard, chick-sized for ducklings "
     "and coarser for adults, free choice in its own dish (ranging ducks find some). Layers need oyster shell "
     "separately for calcium."),
    (r"\bducks?\b[^?]*\bsneez\w*\b",
     "A duck sneezing: a few sneezes after dunking its head are normal, clearing water from its nostrils, so "
     "make sure water is deep enough to wash them. Constant sneezing with discharge, crusty nostrils, bubbles "
     "at the eyes, or labored breathing is a respiratory infection or mold (check for moldy bedding or feed): "
     "separate it and see a vet who treats poultry."),
    (r"\b(?:give|bath\w*)\b[^?]*\bducks?\b[^?]*\bbath\b|\bbath\w*\b[^?]*\bducks?\b",
     "A bath for ducks: they bathe themselves given a kiddie pool or tub deep enough to dunk and splash, "
     "cleaned every day or two. A dirty or sick duck can bathe in a tub of lukewarm water indoors, supervised, "
     "then dry off somewhere warm. Don't use soap: it strips the waterproofing oil."),
)


RABBITS_TWO = (
    # a hundred-and-first mixed day (2026-12-16): rabbits said as they are
    (r"\bdoe\b[^?]*\bpull\w* (?:out )?(?:all |a lot of |most of )?(?:her )?(?:fur|hair)\b|\brabbit\b[^?]*\bpulled (?:out )?(?:all )?"
     r"(?:her )?fur\b",  # a rabbit that pulled hers: sweep 416 ("is pulling" stays sweep 143's)
     "A doe pulling her fur: she's lining her nest, and kits usually come within a day or two (often the night she "
     "pulls). Make sure the nest box is in with clean hay, leave her quiet, and check the nest the next morning: count "
     "the kits, take out any dead ones and the afterbirth. If she isn't due (under about 28 days from breeding, or "
     "she was never bred), it's likely a false pregnancy."),
    (r"\b(?:had|dropped|kindled|delivered) (?:her |the )?(?:kits|babies|litter)\b[^?]*\b(?:on|onto) the (?:wire|cage floor|floor)\b",
     "Kits born on the wire: get them warm first. Pick up every one, cold ones too (a chilled kit that looks dead "
     "often revives), and warm them against your skin or in a towel over a warm water bottle until they wriggle. Put "
     "them in the nest box in a hollow of hay lined with her fur (or yours from her coat), covered over, and set the "
     "box back in. She'll feed them there. Next time put the box in by day 27 or 28; a first-timer often does this "
     "once and gets it right after."),
    (r"\bdoe\b[^?]*\b(?:isn'?t|is not|not|won'?t|stopped) (?:feeding|nursing|feed|nurse) (?:the |her )?(?:kits|babies|litter)\b",
     "A doe looking like she isn't feeding her kits: a doe nurses only once or twice a day, for a few minutes, "
     "usually at night or dawn, so you rarely see it. Check the kits instead: fed ones have round tight bellies and "
     "smooth skin; hungry ones are thin, wrinkled and restless. If they're hungry, hold her on the nest box once a "
     "day and let them nurse, check her for hard hot teats (mastitis), give her all the pellets, greens and water she "
     "wants, or foster them to another doe with a litter of the same age."),
    (r"\b(?:one of )?(?:the |my |a )?(?:kits?|baby rabbits?|bunn(?:y|ies))\b[^?]*\b(?:is|are|feels?|got) (?:cold|chilled|freezing)\b",
     "A cold baby rabbit: warm it now, slowly. Hold it against your skin or wrap it in a towel over a warm (not hot) "
     "water bottle until it moves and pinks up; one that seems dead can come back. Then tuck it deep in the nest's "
     "fur with its litter mates, with more hay and fur over them, and keep the box out of drafts. If it was out of "
     "the nest, it was likely carried out on a teat; check that it's being fed (a round belly)."),
    (r"\bbuck\b[^?]*\b(?:won'?t|will not|doesn'?t|isn'?t|not) (?:breed|breeding|mount|mounting|interested)\b[^?]*\brabbits?\b"
     r"|\brabbits?\b[^?]*\bbuck\b[^?]*\b(?:won'?t|will not|doesn'?t|isn'?t|not) (?:breed|breeding|mount|mounting|interested)\b",
     "A rabbit buck that won't breed: always take the doe to his cage, never him to hers. Bucks go sterile and lazy "
     "in heat (above about 85 F, for up to two months after), so breed in the cool morning. A buck that's too fat, "
     "too young (under 6 months), overused, or short on daylight (give 14 to 16 hours of light in winter) loses "
     "interest too. If he tries and she won't lift, it's the doe."),
    (r"^(?=.*\brabbits?\b).*\bdoes?\b[^?]*\b(?:won'?t|will not|doesn'?t) (?:let|lift for|accept|stand for) (?:the |a )?buck\b",
     "A doe that won't accept the buck: check her vent, red or purple and moist means ready, pale and dry means try "
     "again in a few days. Put her in his cage (not him in hers), early in the cool of the day. If she still won't "
     "lift, hold her: one hand over her shoulders, the other under her belly raising her rear, and let him mount. "
     "More light (14 to 16 hours) and fresh greens bring a doe into season; one too fat rarely takes."),
    (r"\brabbits?\b[^?]*\b(?:lump|bump|swelling|abscess)\b[^?]*\b(?:jaw|cheek|face|chin)\b",
     "A lump on a rabbit's jaw is most often an abscess, and on the jaw it usually comes from a tooth root. It needs "
     "a vet: rabbit pus is thick and the abscess sits in a capsule, so lancing it at home rarely cures it and it comes "
     "back. The vet will x-ray, remove the abscess and the bad tooth, and give antibiotics. Keep it eating (soft "
     "greens, soaked pellets) and watch its droppings meanwhile."),
    (r"\b(?:kits?|baby rabbits?|bunn(?:y|ies))'?\b[^?]*\beyes?\b[^?]*\b(?:crust\w*|stuck|glued|sealed|swollen) (?:shut|closed)\b",
     "Kits with crusted, swollen eyes around 10 days old have a nest-box eye infection: dirt got under the lids "
     "before they opened. Soak a cloth in warm water and hold it on each eye to soften the crust, then gently ease "
     "the lids open and clean out the pus; do it twice a day. Your vet can give antibiotic eye drops. Clean out the "
     "nest box and put in fresh, dust-free hay; caught early, the eyes are usually fine."),
    (r"\brabbit doe\b[^?]*\b(?:past|missed|over) (?:her )?due( date)?\b|\b(?:rabbit|bunny)\b[^?]*\b(?:past|overdue|missed) (?:her )?due\b",
     "A rabbit doe past her due date: most kindle at 31 or 32 days, 28 to 35 is normal. Past 32 days, palpate her: no "
     "kits felt means she likely didn't take (rebreed her). If you can feel them and she's at day 33 or 34 with no "
     "nest, call your vet: big kits can die inside and kill her, and the vet can give a shot to start kindling. Keep "
     "the nest box in and her calm meanwhile."),
    (r"\brabbits?\b[^?]*\b(?:grind\w*|grinding) (?:its |her |his )?teeth\b|\b(?:grind\w*) (?:its |her |his )?teeth\b[^?]*\brabbits?\b",
     "A rabbit grinding its teeth: a soft quick chatter while you pet it is purring, a happy rabbit. Loud, slow "
     "grinding while it sits hunched, won't eat or isn't pooping is pain, often gut stasis or bad teeth: that's a vet "
     "today. Check for droppings, offer hay and greens, and keep it warm while you get it seen."),
    (r"\b(?:kits|rabbits|bunnies|fryers)\b[^?]*\b(?:dying|die|dead)\b[^?]*\bwean\w*\b|\bwean\w*\b[^?]*\b(?:kits|rabbits|bunnies|fryers)\b[^?]*\b(?:dying|die|dead)\b",
     "Kits dying after weaning: usually the gut. Sudden feed change, weaning too early, or coccidiosis brings "
     "diarrhea, a pot belly and deaths at 4 to 8 weeks (enteritis). Wean at 6 to 8 weeks, or take the doe out and "
     "leave the kits in the same cage a week. Keep the same pellets as the doe, give lots of grass hay, change any feed "
     "slowly, keep the cage dry and clean, and ask your vet about a coccidiosis treatment for the litter. Separate "
     "sick ones."),
    (r"\brabbits?\b[^?]*\b(?:chew\w*|chewed|gnaw\w*) (?:through|up|on) (?:the |its |her |his )?(?:cage|hutch|wire|wood)\b",
     "A rabbit chewing through its cage: rabbits have to chew, and wood or thin wire won't last. Use 14 gauge "
     "galvanized wire (1/2 by 1 in on the floor), cover any wood edges inside with metal flashing, and give it "
     "something better to chew: lots of grass hay, apple or willow sticks, untreated pine blocks or cardboard. A "
     "rabbit chewing nonstop may be bored or short on hay."),
    # sweep 446: carrots for rabbits (it got the food table's "which animal?")
    (r"\b(?:can|do|should)\b[^?]*\b(?:rabbits?|bunn(?:y|ies))\b[^?]*\b(?:eat|have)\b[^?]*\bcarrots?\b|\bcarrots?\b[^?]*\b(?:good|safe|okay|ok)\b[^?]*\b(?:rabbits?|bunn(?:y|ies))\b",
     "Carrots for rabbits: yes, but as a treat, not a meal: they're high in sugar. About a tablespoon or two of carrot "
     "a day for an adult, less for a small one, and none for kits under 12 weeks. The leafy carrot tops are better and "
     "can be part of the daily greens. Most of a rabbit's diet should be grass hay, all it wants."),
    (r"\bwhat\b[^?]*\b(?:vegetables|veggies|greens)\b[^?]*\brabbits?\b|\brabbits?\b[^?]*\beat\b[^?]*\b(?:vegetables|veggies|greens)\b",
     "Greens for rabbits: about a packed cup a day per 2 lb of rabbit, several kinds: romaine and other dark lettuces "
     "(not iceberg), cilantro, parsley, basil, dill, carrot tops, dandelion, kale and bok choy in moderation. Carrots and "
     "fruit are treats, a tablespoon or two. Bring in any new green slowly, one at a time, over a week."),
    (r"\bwhat\b[^?]*\b(?:can'?t|can ?not|shouldn'?t|not)\b[^?]*\brabbits?\b[^?]*\beat\b|\bwhat can rabbits not eat\b|"
     r"\bwhat\b[^?]*\bnot (?:to )?feed\b[^?]*\brabbits?\b|\bpoisonous to rabbits\b",
     "What rabbits shouldn't eat: iceberg lettuce, avocado, chocolate, onions, garlic and leeks, potatoes and their "
     "leaves, rhubarb, tomato and pepper leaves, raw beans, bread, crackers, cereal and other starchy or sugary food, "
     "and many houseplants and garden ornamentals (lilies, foxglove, yew, oleander). When unsure, leave it out."),
    (r"\bhow much\b[^?]*\bpellet\w*\b[^?]*\b(?:rabbits?|bunny)\b",
     "Pellets for a rabbit: for a pet or a resting adult, about 1/4 cup a day per 5 lb of weight, with unlimited hay; "
     "for meat rabbits and working does, about 1 oz per pound of body weight a day; free choice for growing kits and a "
     "nursing doe. Fresh pellets: over 6 months old they lose vitamins."),
    (r"\bwhen\b[^?]*\b(?:re)?breed\w*\b[^?]*\b(?:rabbit|doe rabbit)\b[^?]*\bagain\b|\brebreed\w*\b[^?]*\brabbits?\b",
     "Rebreeding a rabbit: on a homestead, most breed a meat doe again when her kits are about 4 to 6 weeks old, so "
     "she rests between litters: about 4 to 5 litters a year. Breeding back sooner (as early as 2 weeks) gets more "
     "litters but wears a doe out faster. Watch her condition: a thin doe waits."),
    (r"\bbreeds? of rabbits?\b[^?]*\bmeat\b|\b(?:best|good)\b[^?]*\brabbits? breeds?\b[^?]*\bmeat\b|\bmeat rabbit breeds?\b",
     "Meat rabbit breeds: New Zealand Whites and Californians are the standard (fast-growing, about 5 lb at 8 to 10 "
     "weeks, good mothers), and their crosses. Also Champagne d'Argent, Silver Fox, Rex (meat and fine pelts), American "
     "Chinchilla and Palomino. Pick healthy stock from a breeder with growth records."),
    (r"\bhow long\b[^?]*\b(?:raise|grow)\b[^?]*\bmeat rabbits?\b",
     "Raising meat rabbits: about 31 days' pregnancy, then 8 to 12 weeks to fryer weight (about 5 lb live, 2.5 lb "
     "dressed), so roughly 3 to 3.5 months from breeding to butcher. Roasters are kept to about 6 months."),
    (r"\b(?:make|build)\w*\b[^?]*\bnest box\b[^?]*\brabbits?\b|\brabbits?\b[^?]*\bnest box\b(?!.*\bwhen\b)|\bwhat(?:'s| is) a nest box (?:for|in) "
     r"(?:a )?rabbits?\b",  # what one is: sweep 416
     "A nest box for a rabbit: a wooden box about 10 by 18 in and 10 in high for a medium doe, with a front lip about "
     "4 to 6 in high so the kits can't crawl out, and a partial top for shelter. Fill it with clean straw or hay; she "
     "pulls fur to line it. Put it in on about day 27 or 28 after breeding; take it out at about 3 to 4 weeks."),
    (r"\bwry ?neck\b|\bhead tilt\b|\brabbits?\b[^?]*\bhead\b[^?]*\btilt\w*\b",
     "Wry neck (head tilt) in rabbits: the head turns to one side and the rabbit rolls or circles. It comes from an "
     "inner-ear infection or the E. cuniculi parasite, sometimes a stroke: see a vet who treats rabbits promptly, since "
     "early treatment works best. Keep it in a small padded pen so it can't hurt itself, and help it eat and drink."),
    (r"\bwet (?:bottom|butt|rear)\b|\burine scald\b|\bdirty (?:bottom|butt)\b|\brabbits?\b[^?]*\bpoop\w* (?:is )?(?:stuck|caked|matted) (?:to|on) (?:its|her|his) (?:bottom|butt|rear)\b",
     "A rabbit's wet or dirty bottom: urine scald, or soft droppings (cecotropes) it isn't eating, usually from too many "
     "pellets or treats and too little hay, being overweight, sore teeth or joints, or a bladder problem. Clean it "
     "gently with warm water and dry it well, cut back pellets and give unlimited hay, and see a vet. Check daily: a "
     "dirty bottom draws flies (flystrike)."),
    (r"\b(?:keep|stop)\w*\b[^?]*\bfl(?:y|ies)\b[^?]*\brabbits?\b|\bfly ?strike\b[^?]*\b(?:rabbits?|bunn(?:y|ies))\b|"
     r"\b(?:rabbits?|bunn(?:y|ies))\b[^?]*\bfly ?strike\b",
     "Keeping flies off rabbits: flystrike (flies laying eggs on a dirty bottom or wound, then maggots) can kill in a "
     "day. Keep the hutch clean and dry, droppings and wet bedding out daily, bottoms clean, fly screens or fly traps "
     "nearby, and check each rabbit's rear twice a day in warm weather. Any maggot is an emergency: a vet now."),
    (r"\bclean\w*\b[^?]*\b(?:rabbit )?hutch\b|\bclean\w*\b[^?]*\brabbit (?:cage|pen)\b",
     "Cleaning a rabbit hutch: daily, take out droppings, wet bedding and old food; weekly, a full clean, scraping the "
     "floor and trays, then a white vinegar wash (it cuts the urine scale), rinsed and dried before fresh bedding goes "
     "in. Wire floors: brush and burn off fur. Rabbits use one corner: a litter tray there saves work."),
    (r"\b(?:handle|hold|pick up|carry)\w*\b[^?]*\brabbits?\b",
     "Handling a rabbit: one hand under its chest behind the front legs, the other under its rump, lifting together "
     "and holding it close against you, its feet tucked. Always support the back legs: a kick can break its back. "
     "Never lift by the ears or scruff alone. Hold it facing your elbow so it can tuck its head."),
    (r"\brabbits?\b[^?]*\b(?:losing|lost) (?:its |her |his )?fur\b|\bfur loss\b[^?]*\brabbits?\b|\brabbits?\b[^?]*\bfur\b[^?]*\bfalling out\b|\bbald (?:spots?|patch\w*)\b[^?]*\brabbits?\b",
     "A rabbit losing fur: molting (in patches, two to four times a year, normal: brush it out); a doe pulling fur to "
     "line a nest (she may be pregnant); fur mites (dandruff-like flakes) or ringworm; or rabbits barbering each other "
     "from boredom or dominance. Bald, scabby or red skin, or loss with itching, needs a vet."),
)


# Goats, a third round (a goat sweep, 2026-12-13: 11 of 30 went to the model, a goat's grass clippings got the
# horses' answer and chicken feed the flock's): each names a goat, a buck, a buckling, a wether, CL or disbudding.
# Checked just after `PREDATORS`, before the horses' rows.
# The herd's and the flock's troubles said as they are (a thirty-second mixed sweep, 2026-12-14: each went to the
# model), checked first in `stock_answer` after `PREDATORS`; each names its animal, so another's keeps its answer.
STOCK_THREE = (
    # sweep 384: kidding season (each went to the model; a pregnant doe's feed got her gestation)
    (r"\b(?:feed\w*|eat|grain|hay|minerals?)\b[^?]*\bpregnant (?:goats?|does?|ewes?|sheep)\b|\bpregnant (?:goats?|does?|ewes?)\b[^?]*\b(?:feed\w*|"
     r"eat|grain|diet)\b",
     "Feeding a pregnant doe or ewe: good hay free choice and loose minerals (goat minerals for goats, sheep minerals "
     "for sheep, which can't take copper) all along. In the last 4 to 6 weeks, when the babies grow most, add grain "
     "slowly, up to about a pound a day by kidding, and keep her from getting fat. A doe off her feed, wobbly or "
     "staring in the last weeks may have pregnancy toxemia: a vet, and propylene glycol, now."),
    (r"\bhow much colostrum\b|\bcolostrum\b[^?]*\b(?:how much|enough|amount)\b",
     "Colostrum: a newborn kid or lamb needs about 10% of its weight in the first 24 hours (a 7 lb kid about 11 oz), "
     "the first feeding within an hour or two of birth and the rest split into 3 or 4 feedings. Its gut absorbs the "
     "antibodies only in the first day. No colostrum from its mother: another doe's (frozen and thawed slowly), or a "
     "colostrum replacer, never plain milk replacer."),
    (r"\b(?:goats?|does?|ewes?|cows?)\b[^?]*\b(?:swollen|hard|hot|lumpy|red) udder\b|\budder\b[^?]*\b(?:swollen|hard|hot|lumpy|red)\b[^?]*"
     r"\b(?:goats?|does?|ewes?)\b|\b(?:goat|doe|ewe|udder) mastitis\b",
     "A swollen udder: a doe due soon fills up before kidding, and that's normal and even on both sides. Hot, hard, "
     "lumpy or uneven, one side painful, or milk with clots, strings, blood or a watery look is mastitis: milk that "
     "side out often (2 to 3 times a day), check with a CMT kit, and call the vet for antibiotics. A doe with a cold, "
     "blue udder and a fever is gangrenous mastitis: the vet now."),
    # the herd in winter (sweep 357: each went to the model): cattle in mud, more feed in the cold, goats and the
    # snow, and when hay starts
    (r"\b(?:cows?|cattle|steers?|heifers?|calves|herd)\b[^?]*\b(?:standing|knee deep|stuck|living) in (?:the )?mud\b|\bmuddy\b"
     r"[^?]*\b(?:lot|pen|barnyard)\b[^?]*\b(?:cows?|cattle)\b",
     "Cattle in deep mud burn feed just walking and lose the insulation of their coat when it's caked wet, so they "
     "need up to 30% more feed in a cold, muddy spell. Give them a dry place to lie: a bedded pad of straw or wood "
     "chips, a mound of gravel, or rotate them onto a higher pasture or sacrifice area. Move feeders and waterers often "
     "so no one spot gets churned, and set them on a gravel or concrete pad. Watch their feet for foot rot."),
    (r"\b(?:cows?|cattle|steers?|heifers?|herd|goats?|sheep|livestock)\b[^?]*\b(?:more|extra) (?:feed|hay|food)\b[^?]*\b"
     r"(?:cold|winter|freez\w*)\b|\b(?:feed|hay)\b[^?]*\b(?:cold|freezing)\b[^?]*\b(?:cows?|cattle|goats?|sheep)\b",
     "Yes: below their comfort point (about 18 F for a cow with a dry winter coat, but about 59 F when she's wet), "
     "cattle need roughly 1% more feed for every degree colder, and goats and sheep the same. Feed that extra as more "
     "hay, not grain: digesting hay in the rumen is what keeps them warm. Free-choice hay on the coldest nights, "
     "unfrozen water (they eat less when they can't drink), and a windbreak cut what they burn."),
    (r"\b(?:goats?|sheep)\b[^?]*\b(?:inside|in the barn|shelter\w*|out)\b[^?]*\b(?:snow|blizzard|storm)\b|\b(?:snow|"
     r"blizzard)\b[^?]*\b(?:goats?|sheep)\b[^?]*\b(?:inside|shelter\w*|out)\b",
     "Goats hate snow and rain and will stay in the shelter on their own, which is fine: give them hay and water inside. "
     "They need a dry, draft-free shelter, not a heated one; a thick winter coat keeps them warm if it stays dry. "
     "Sheep, with their wool, often stand out in the snow happily; let them choose. Keep the bedding dry and deep, "
     "and clear a path to the water."),
    (r"\bwhen\b[^?]*\b(?:start|begin)\b[^?]*\b(?:feeding|to feed|giving) (?:the )?hay\b|\bwhen\b[^?]*\bhay\b[^?]*\b(?:start|"
     r"begin)\b",
     "Start feeding hay when the pasture can't carry them: grass grazed down below about 3 to 4 inches, gone brown and "
     "dormant after hard frosts, or under snow. Ease in over a week or two, mixing hay with what grazing is left, so "
     "the rumen adjusts. Many places start in late fall and feed through until spring grass is 6 inches or more; "
     "keep going until then, since early grass is mostly water."),
    (r"\b(?:my |the |our )?(?:doe|nanny|goat)\b[^?]*\bdue to kid\b",
     "A doe due to kid: start getting ready two weeks out. A clean, dry, draft-free kidding pen with fresh straw; a "
     "kidding kit (towels, iodine for the navels, a bulb syringe, gloves and lube, a thermometer, colostrum or a "
     "replacer and a bottle); her CD&T booster about 4 weeks before; and the vet's number by the phone. Watch for "
     "the signs: her ligaments by the tail going soft, her udder filling tight, and pawing or talking to her belly. In "
     "winter, a heat lamp only if clipped well and away from the straw, since a newborn kid chills fast once wet."),
    # a fifty-sixth mixed sweep, 2026-12-15: goat, sheep, pig, cattle and horse troubles said as they are
    # a ninety-sixth mixed day (2026-12-16): sheep, pigs and cattle said as they are, each went to the model
    (r"^(?!.*\b(?:dodge|truck|pickup|1500|2500|memory|driver|highway|road)\b)[^?]*\brams?\b[^?]*\b(?:aggressive|butting|butts|charg\w*|mean|pushy)\b",
     "An aggressive ram: never turn your back on one, and never play head games with a lamb (it teaches butting). "
     "Carry a stick or a squirt bottle, work in pairs, and keep him in a strong pen away from people when you can. A "
     "ram that hits people is dangerous: many keepers replace him."),
    (r"\bsows?\b[^?]*\b(?:ate|eating|eats|kill\w*|savag\w*) (?:her |the )?piglets\b",
     "A sow eating her piglets (savaging) is most often a nervous first-time gilt: stress, pain or no quiet place. "
     "Take the piglets out right away and keep them warm, give them back to nurse once she's calm (a vet can give a "
     "sedative), and give her a quiet pen next time. A sow that does it twice isn't kept for breeding."),
    (r"^(?!.*\bguinea pigs?\b)[^?]*\b(?:pigs?|hogs?|piglets?)\b[^?]*\b(?:got out|getting out|escap\w*|loose)\b",
     "Pigs out: they follow a feed bucket better than any chase. Shake a bucket, walk slowly back to the pen, and let "
     "them follow; don't run at them. Then find the hole: pigs root under fences, so a hot wire about 6 to 8 in off the "
     "ground inside the fence keeps them in."),
    (r"\b(?:pigs?|hogs?|piglets?)\b[^?]*\b(?:biting|bit|chewing) (?:on )?(?:each other'?s? )?tails?\b|\btail biting\b",
     "Tail biting in pigs: boredom, crowding, too little feed or water space, or too hot. Separate the bitten pig "
     "(blood draws more biting) and treat the wound, give them straw, logs or toys to root and chew, more room and "
     "feeder space, and check salt and protein in the feed."),
    (r"\bheifers?\b[^?]*\b(?:won'?t|not|isn'?t|didn'?t) (?:breed\w*|settl\w*|take|cycl\w*|come into heat)\b|\bcows?\b[^?]*\b(?:won'?t|didn'?t) (?:breed|settle|take)\b",
     "A heifer that won't breed: usually too thin or too young (breed at about 65 percent of grown weight, 13 to 15 "
     "months), poor minerals, or not seen in heat. Feed for gaining condition, give a good mineral, and watch "
     "morning and evening for standing heat. Have your vet check her if she's still open after a couple of cycles."),
    (r"\b(?:cows?|cattle|steers?|calf|calves|bulls?|heifers?)\b[^?]*\b(?:broke|breaking|got) (?:through|out)\b",
     "Cattle through the fence: walk them back slowly with feed rather than chasing (they scatter). Then fix why: a "
     "dead electric line (check the charger and ground), a weak spot, or nothing left to eat on their side. Strong "
     "corners and a hot wire offset on the inside stop most."),
    (r"\b(?:cows?|cattle|calf|calves|steers?|heifers?|bulls?)\b[^?]*\blice\b",
     "Lice on cattle (rubbing, hair loss on the neck and shoulders, mostly in winter): part the hair and look. Treat "
     "the whole herd at once with a pour-on for lice, again in 2 to 3 weeks for the hatch, and feed them well; thin "
     "cattle carry the most."),
    (r"\b(?:cows?|heifers?)\b[^?]*\b(?:bawl\w*|bellow\w*|mooing|calling)\b",
     "A cow bawling all night: most often she's weaned or lost her calf, is in heat, or is out of water or feed. "
     "Check water first, then feed; a cow in heat settles in a day, and weaning calls fade in 3 to 4 days. A cow "
     "bawling and straining or off feed needs checking for calving or illness."),
    (r"\bbulls?\b[^?]*\b(?:pushy|aggressive|charg\w*|pawing|mean)\b",
     "A pushy bull: never trust one, especially a dairy bull. Don't go in the pen alone, keep a barrier you can get "
     "behind, and never let him rub or push on you (it's dominance). Bulls get more dangerous with age. Many keepers "
     "use AI or a bull for the season only."),
    (r"\b(?:cows?|cattle|goats?|horses?|sheep)\b[^?]*\beat\w* (?:the )?bark\b",
     "Stock eating bark: usually short on fiber or minerals, or bored, mostly in winter. Give more long hay, a good "
     "mineral with salt, and wrap or fence young trees (cattle and goats kill them by girdling). Some poison: never let "
     "them at wild cherry, yew or oak in quantity."),
    (r"\b(?:goat|sheep|ewe|doe|lamb)'?s?\b[^?]*\b(?:swollen |lump\w* (?:on|under) (?:its|her|his|the) )jaw\b|\b(?:goat|sheep|ewe|doe)\b[^?]*\bjaw is swollen\b",
     "A goat or sheep with a swollen jaw: feel it. A soft, cool swelling under the jaw that's worse in the "
     "morning is bottle jaw, from anemia, usually barber pole worms: check the inner eyelids (pale pink or "
     "white is bad) and call the vet today to deworm the right way. A firm lump by the jaw or ear is likely an "
     "abscess, often caseous lymphadenitis (CL), which spreads: wear gloves, pen it apart, and let the vet "
     "lance and test it, never squeezing it in the barn. Cud packed in one cheek, or drooling, points to a bad "
     "tooth."),
    (r"\b(?:goat|sheep|ewe|doe|buck|wether|ram|lamb|cow|calf)\b[^?]*\bgrind\w* (?:its |her |his )?teeth\b",
     "A goat or sheep grinding its teeth is in pain: look for the cause. Take its temperature (about 101.5 to "
     "103.5 F), look at the left side for bloat, watch it chew cud, and check for diarrhea or a hard belly. A "
     "buck or wether straining to pee, dribbling or crying out may have urinary stones, an emergency: call the "
     "vet now. Off feed and grinding, call the vet today."),
    (r"\b(?:doe|ewe|cow|heifer|goat|sheep)\b[^?]*\bwon'?t let (?:her |the |its )?(?:kids?|lambs?|calf|babies) (?:nurse|suck\w*|feed|near her)\b|\b(?:doe|ewe|goat|sheep)\b[^?]*\brejecting (?:her |the )?(?:kids?|lambs?)\b",
     "A doe or ewe that won't let her baby nurse: first check her udder for heat, hardness or a sore teat "
     "(mastitis hurts, and she kicks), and that milk comes from both sides. Then pen them together in a small "
     "jug, hold or tie her at feed time so the baby can nurse several times a day, and rub her own milk or "
     "birth fluid on it so it smells right. Most accept it in a few days. Make sure it gets colostrum in the "
     "first hours, by bottle if needed, and bottle-raise it if she still won't."),
    (r"\b(?:sheep|ewe|ram|lamb)'?s?\b[^?]*\bwool\b[^?]*\b(?:falling out|coming out|coming off|shedding|breaking)\b|\bwool break\b",
     "A sheep losing wool: patchy wool with itching, rubbing and pulling at it is lice or sheep scab mites "
     "(scab must be reported in some places): part the fleece to look, and treat the whole flock. Wool coming "
     "off evenly, with no itching, a few weeks after an illness, lambing or a feed shortage is a wool break, a "
     "weak spot in the fiber from stress; it grows back. Hair sheep shed every spring, and that's normal."),
    (r"^(?!.*\bguinea\b).*\b(?:pigs?|hogs?|sows?|boars?|piglets?)'?s?\b[^?]*\b(?:scratch\w*|itch\w*|rubbing|lice|mange|mites|flaky|scabby|scaly)\b",
     "A pig scratching all the time: look at the ears, neck and the inside of the legs. Crusty, red skin and "
     "rubbing is mange mites; gray lice the size of a pencil tip on the skin are lice. Treat all the pigs with "
     "an ivermectin pour-on or injection (the dose and withdrawal time for pigs, as the vet or label says), "
     "again in 2 weeks, and clean the bedding. A pig rubbing on a post now and then is normal; dry, flaky skin "
     "can also mean it needs a wallow or shade."),
    (r"\bpiglets?\b[^?]*\b(?:diarrhea|scour\w*|runny|loose)\b",
     "Piglets with diarrhea (scours): keep them warm (a heat lamp at about 90 F for newborns, secured so it "
     "can't fall, and dry bedding), and give an electrolyte by mouth so they don't dehydrate. Yellow, watery "
     "scours in the first week is often E. coli, and gray pasty scours around 1 to 3 weeks can be coccidia: "
     "call the vet today for the right treatment, as young piglets die fast. Clean pens and vaccinating the sow"
     " before farrowing prevent most of it."),
    (r"\bsows?\b[^?]*\b(?:lying|laying|lay|laid|lies|lays|rolled|rolling|squash\w*|crush\w*) (?:on|over) (?:her |the |a |one of (?:her |the )?)?piglets?\b|\bpiglets?\b[^?]*\b(?:crushed|squashed|laid on)\b",
     "A sow lying on her piglets: most piglet losses happen this way in the first week. Give her farrowing "
     "rails (a pipe or board 8 to 10 in off the floor and out from the walls) so piglets can escape, a heat "
     "lamp in a corner creep area away from her so they don't sleep against her, and dry, not deep, bedding. A "
     "crate or a farrowing pen with a sloped side helps a heavy sow. Stay close around farrowing and when a "
     "piglet squeals, get her up."),
    (r"\b(?:cows?|heifers?|steers?|bulls?|calf|calves|cattle)\b[^?]*\b(?:is |are )?(?:limp\w*|lame)\b",
     "A lame cow: pen her and look at the foot. Swelling between the toes with a foul smell is foot rot: the "
     "vet treats it with an antibiotic. A hot, sore foot that she won't put down is often an abscess in the "
     "sole, which a vet or hoof trimmer pares out to drain. Overgrown toes need a trim. A swollen joint or a "
     "leg she won't bear weight on at all needs the vet today. Dry ground around water and feed prevents most "
     "foot trouble."),
    (r"\b(?:cattle|cows?|steers?|heifers?|calves|bull)\b[^?]*\b(?:keep|keeps) (?:getting out|escaping|breaking out)\b|\b(?:cattle|cows|steers|heifers|calves) are (?:getting|breaking) out\b",
     "Cattle getting out: walk the fence and find the place, usually a low or slack wire, a broken post, a gate"
     " left open or a water gap. Most cattle respect a well-built electric fence: a hot wire about 30 in high "
     "(lower for calves) offset inside the old fence, at 5,000 volts or more measured with a tester, with good "
     "grounding. Keep them fed and watered so the grass on the far side isn't worth it, and never chase them; "
     "walk back around and ease them home toward the gate."),
    (r"\b(?:horse|pony|mule|donkey)'?s?\b[^?]*\b(?:hoof|hooves|feet)\b[^?]*\b(?:crack\w*|split\w*|chipp\w*)\b|\b(?:cracked|split) hoo(?:f|ves)\b",
     "A horse's cracked hoof: small surface cracks from the bottom edge that stop short are common when the "
     "hoof dries out or grows too long: a farrier trim every 6 to 8 weeks and a firm, dry footing fix most. A "
     "crack that runs up from the coronary band (the hairline), is bleeding, has heat or makes the horse lame "
     "needs the farrier and vet soon: they can be stabilized with shoes, a patch or lacing. Keep it out of deep"
     " mud and very wet then dry cycles, and feed enough biotin, zinc and protein for good horn."),
    (r"\b(?:pig|pigs|piglet|hog|sow)'?s?\b[^?]*\bsunburn\w*\b|\bsunburn\w*\b[^?]*\b(?:pigs?|piglets?|hogs?|sows?)\b",
     "A sunburned pig: pigs have little hair and no way to sweat, so light-skinned breeds burn on the ears and "
     "back. Give it shade at once and a mud wallow (mud is their sunscreen), and keep water in front of it. "
     "Peeling or blistered skin heals on its own with shade; a pig that's hot, panting or down is heat stress: "
     "wet it with cool (not cold) water and call the vet."),
    (r"\b(?:goats?|bucks?|sheep|ewes?|lambs?|rams?)\b[^?]*\b(?:is |are )?(?:limp\w*|lame)\b",
     "A lame goat or sheep: catch it and look at the foot. Overgrown hoof walls folding under: trim them back level. "
     "Red, wet skin between the toes is scald; a gray, rotten-smelling hoof separating is foot rot: trim away the dead "
     "horn, a zinc or copper sulfate foot bath, and keep that one apart on dry ground. Also a stone or thorn, an "
     "abscess (heat, swelling, pus: a vet may need to open it), or a hurt leg higher up. Not putting the foot down at "
     "all, a fever, or several lame at once: call the vet."),
    (r"\bcows?\b[^?]*\b(?:won'?t|will not|doesn'?t|isn'?t|not) (?:let(?:ting)? (?:her )?(?:milk )?down|let down)\b|"
     r"\b(?:won'?t|not) let (?:her )?milk down\b|\bcows?\b[^?]*\bhold\w* (?:back )?(?:her |their )?milk\b",
     "A cow that won't let her milk down: let-down follows calm and routine. Same time, same place, same person; a "
     "little feed in front of her, quiet, and a minute or two of washing and massaging the teats with warm water "
     "before you start (that's what starts it). Fear, a new milker, a dog barking, or a sore udder hold it back. "
     "Letting the calf nurse a moment first often starts it. A hot, hard quarter or clots: check for mastitis."),
    (r"\b(?:cows?|heifers?|cattle)\b[^?]*\b(?:has|have|got) mastitis\b|\bmastitis in (?:a |my |the )?(?:cows?|heifers?)\b"
     r"|\b(?:cow|heifer)'?s? (?:udder|quarter) is (?:hard|hot|swollen|lumpy)\b|\b(?:cow|heifer)'?s? milk is (?:clumpy|lumpy|stringy|flaky)\b",
     "Mastitis in a cow: a hot, hard or swollen quarter, flakes, clots or watery milk, and with a bad case a fever "
     "and going off feed. Strip a squirt from each quarter onto a dark cup to see it, and a CMT paddle test finds a "
     "mild one. Milk the sore quarter out often, every few hours, and call the vet for the right treatment (and how "
     "long to throw away the milk). A cow down, shivering or with a cold, blue quarter is an emergency: call now. "
     "Clean, dry bedding, a teat dip after milking and milking fully keep it away."),
    (r"^(?!.*\bbucket\b).*\bcalf\b[^?]*\b(?:won'?t|will not|doesn'?t|isn'?t|not|can'?t) (?:nurse|nursing|suck\w*|drink\w*)\b",  # a bucket has its own answer
     "A calf that won't nurse: the first hours matter most, it needs colostrum within 6 hours (2 to 4 quarts by "
     "12 hours). Check it's warm (a cold calf can't suck: dry it and warm it first), help it find the teat, and "
     "check the cow has milk and her teats aren't too big or sore. Still not sucking: milk her out or use colostrum "
     "replacer and feed it by bottle, or by tube if you've been shown how. Weak, cold or not up within a few hours: "
     "call the vet."),
    (r"\b(?:pigs?|hogs?|sows?|piglets?|gilts?|boars?)\b[^?]*\b(?:is |are |keeps? )?cough\w*\b",
     "A coughing pig: a few coughs at feeding are often dust (wet the feed a little, keep bedding clean). A cough "
     "with a fever (normal about 101.5 to 103 F), fast breathing, going off feed or several sick is pneumonia, and "
     "needs the vet. A dry cough in young pigs on pasture can be lungworm (a fecal test, then worming). Draughts and "
     "ammonia in a closed pen cause much of it: fresh air without wind on them, dry bedding."),
    (r"\b(?:pigs?|hogs?|sows?|boars?|gilts?|barrows?)\b[^?]*\b(?:are |keep |keeps )?fight\w*\b",
     "Pigs fighting: some shoving sorts out the pecking order and settles in a few days. Mixing strangers is the "
     "usual trigger: put them together on neutral ground, with plenty of room, feed scattered wide and more than "
     "one feeder and waterer, and somewhere to get away. Boredom and crowding too: straw, a pile of dirt to root, "
     "about 10 sq ft each indoors. Wounds that bleed or a pig that can't get away: pull it out, a board between "
     "them to separate, never your legs or hands."),
    (r"\bhorses?\b[^?]*\b(?:won'?t|will not|isn'?t|not|stopped|doesn'?t) (?:eat\w*|graz\w*)\b|\bhorse is off (?:its|his|her) feed\b",
     "A horse off its feed can be colic: watch for pawing, looking at its side, rolling, sweating, no manure, and "
     "listen for gut sounds on both flanks. Take its temperature (normal about 99 to 101 F) and its pulse. Any of "
     "those signs, a fever, or not eating for more than a few hours: call the vet now, and take away the feed "
     "until they've seen it. Otherwise check its teeth (dropping feed, quidding), fresh water, and moldy or new hay."),
    (r"\b(?:goats?|bucks?|sheep|ewes?|lambs?)'?s? (?:eyes?|eyelids?|gums?) (?:are |is |look )?(?:pale|white)\b|"
     r"\bpale (?:eyelids?|gums?)\b[^?]*\b(?:goats?|sheep)\b",
     "Pale eyelids in a goat or sheep are anemia, and nearly always barber pole worm. Pull down the lower lid: red is "
     "fine, pink is a warning, white is an emergency (a FAMACHA card scores it 1 to 5). Deworm the pale ones with a "
     "wormer that still works on your farm (a fecal egg count tells you), and a vet for a very pale or weak one: "
     "it may need iron, B12 or a transfusion. Also look at the rest of the herd, and move them to clean pasture."),
    (r"\b(?:lambs?|goat kids?|newborn (?:lambs?|kids?)|bottle kids?)\b[^?]*\b(?:is |are |seems? )?(?:weak|floppy|cold|chilled|can'?t stand)\b",
     "A weak lamb or kid: feel inside its mouth. Cold means chilled: warm it first (a warm room, a box with a heat "
     "lamp hung safely, or in warm water in a bag) before any milk, since a cold one can't digest it. Warm but "
     "weak: colostrum, about 10% of its weight in the first day in small feeds, by bottle or tube if you've been "
     "shown how. Help it to the teat once it's up. Still weak after warming and feeding, or under a day old and "
     "cold: call the vet now."),
    (r"\b(?:chickens?|hens?|roosters?|pullets?)'?s? comb (?:is |looks |has gone |turned )?(?:pale|white|pink)\b|"
     r"\bpale comb\b|\b(?:hen|rooster|chicken)(?:'?s)?\b[^?]*\bcomb\b[^?]*\b(?:is |looks |went |turned )?pale\b",
     "A pale comb: a hen that's stopped laying (a molt, short days, broodiness) goes pale and is fine. Pale with a "
     "hunched bird, weight loss or a dirty vent: look for mites and lice at night along the vent and under the wings, "
     "worms (a fecal test), or a hidden illness. A pale, droopy comb in a laying hen can be egg binding or an "
     "internal laying problem. Pale and dark purple, or a sick bird: separate it and call a vet who sees poultry."),
    (r"\b(?:turkeys?|chickens?|hens?|quail|guineas?|geese|goose)\b[^?]*\b(?:is |are |keeps? )?sneez\w*\b",
     "A sneezing bird: a sneeze now and then is dust. Sneezing with bubbles in the eye, a swollen face, a runny nose "
     "or rattly breathing is a respiratory infection, which spreads: separate it at once, keep it warm and draft-free, "
     "clean the waterers, and check the rest. Mycoplasma and similar bugs linger in a flock, so a vet or your state "
     "poultry lab can test a sick bird. Dusty or ammonia air in the coop causes it too: more airflow, dry bedding."),
)


GOATS_THREE = (
    (r"\b(?:can|should)\b[^?]*\bgoats?\b[^?]*\beat\b[^?]*\b(?:grass|lawn|mower) clippings\b|\b(?:grass|lawn) clippings\b[^?]*\bgoats?\b",
     "Grass clippings for goats: no: piled clippings heat, ferment and mold within hours and can cause bloat, "
     "and they may carry lawn chemicals or poisonous plants mowed in. Let them graze or browse growing plants, "
     "and dry hay."),
    (r"\bgoats?\b[^?]*\beat\b[^?]*\b(?:chicken|layer|poultry) (?:feed|pellets|crumbles)\b|\b(?:chicken|layer) feed\b[^?]*\bgoats?\b",
     "Chicken feed for goats: no: layer feed's calcium is far too high for goats and brings urinary stones in "
     "bucks and wethers, and it isn't balanced for a rumen. A mouthful stolen does no harm, but a goat that "
     "broke into a bag and gorged can get grain overload and bloat: call your vet."),
    (r"\bshould\b[^?]*\bdisbud\w*\b|\bdisbud\w*\b[^?]*\b(?:or not|worth it|necessary|need to)\b",
     "Disbudding is your choice, with good reasons both ways. Horned goats can hurt each other, kids and "
     "people, and get their heads stuck in fences; most shows and many buyers want disbudded dairy goats. But "
     "it hurts, and horns help goats shed heat in hot places. If you do it, it's at 3 to 14 days old, by your "
     "vet or an experienced hand, with pain relief. Don't keep horned and hornless goats together."),
    (r"\bwhat(?:'s| is)\b[^?]*\bCL\b[^?]*\bgoats?\b|\bcaseous lymphadenitis\b|\b(?:CL|abscess\w*)\b[^?]*\bgoats?\b",
     "CL (caseous lymphadenitis) is a bacterial disease of goats and sheep: hard lumps on the lymph nodes of "
     "the jaw, neck, shoulder or flank that burst with thick, cheesy pus. The pus spreads it to the herd and it"
     " can't be cured, so a goat with a lump goes apart and your vet decides about lancing or culling. Ask for "
     "a blood test before buying a goat."),
    (r"\bhow long\b[^?]*\bgoats?\b[^?]*\bin heat\b|\bgoats?\b[^?]*\bheat\b[^?]*\bhow long\b",
     "A doe's heat lasts about 12 to 48 hours (about a day), every 18 to 24 days, mostly in fall and winter for"
     " most breeds (Nigerians and Nubians can cycle all year). Signs: flagging her tail, yelling, a red, "
     "swollen vulva with clear mucus, and hanging by the buck's fence."),
    (r"\bwhen\b[^?]*\bbuckl?ings?\b[^?]*\bbreed\b|\bbuckl?ings?\b[^?]*\b(?:fertile|breed)\b",
     "Bucklings can breed far earlier than people think: from about 3 months, and some at 7 to 8 weeks. "
     "Separate them from their dam and sisters by 2 to 3 months. Use one lightly from about 7 to 8 months, and "
     "fully from a year."),
    (r"\b(?:keep|stop)\b[^?]*\bbucks?\b[^?]*\b(?:smell\w*|stink\w*)\b|\bbucks?\b[^?]*\b(?:smell|stink)\b",
     "A buck's smell can't be stopped: in rut (mostly fall) he sprays urine on his own face and beard on "
     "purpose. Keep him well away from the milking does and the milk (it taints it), wear coveralls and gloves "
     "to handle him, and wash your hands with dish soap or a little vinegar. A wether doesn't smell."),
    (r"\bshould\b[^?]*\bwether\b|\bwether\w*\b[^?]*\b(?:or not|worth it)\b",
     "Wethering: if he isn't going to be a herd sire, yes: bucks smell, get pushy in rut and need their own "
     "pen, while wethers make calm pets, companions and meat. Banding is done in the first weeks, but waiting "
     "until about 2 to 3 months lets the urinary tract grow wider and lowers the risk of urinary stones; your "
     "vet can advise and do it."),
    (r"\bwhy\b[^?]*\bgoats?\b[^?]*\b(?:yell\w*|scream\w*|crying|bleat\w*|so loud|noisy)\b",
     "A yelling goat is usually hungry (feeding time), lonely (alone, or a buddy out of sight), in heat, or a "
     "kid being weaned, and Nubians are just loud. Check it isn't stuck, hurt or without water, and that it has"
     " company; a sudden change in its voice with other signs of illness means calling your vet."),
    (r"\btrim\w*\b[^?]*\bgoat'?s?\b[^?]*\bbeard\b|\bgoat'?s? beard\b",
     "Trimming a goat's beard: it isn't needed, but a comb and sharp scissors or clippers shape it, with the "
     "goat on a stand. A buck's beard smells in rut (he sprays it), so trimming it shorter helps a little; wear"
     " gloves."),
    (r"\b(?:teach|train)\w*\b[^?]*\bgoats?\b[^?]*\b(?:lead|walk on a leash|leash)\b",
     "Teaching a goat to lead: a collar or halter, short sessions, best while young. Stand beside it, keep a "
     "little steady pressure on the lead, and release it the moment it steps forward, with a treat; never drag "
     "it. Ten minutes a day for a week or two and most walk along."),
)


# Turkeys, quail, guineas and geese, a second round (a poultry sweep, 2026-12-13: 21 of 40 went to the model): each
# names its bird or its young. Checked just before `FOWL`.
FOWL_TWO = (
    # a hundredth mixed day (2026-12-16): geese, guineas, quail, turkeys and ducks said as they are, each went to the model
    # a hundred-and-sixth mixed day (2026-12-16): chickens and the coop said as they are
    (r"\broosters?\b[^?]*\bcrow\w*\b[^?]*\b(?:all night|at night|in the night|at (?:2|3|midnight)|too early)\b",
     "A rooster crowing all night: light usually sets him off (a porch, yard or security light reaching the coop), "
     "or something moving outside, a predator or a car's headlights. Darken the coop at night, block windows facing "
     "lights, and walk out once to check nothing is prowling. Crowing before dawn is normal and can't be trained "
     "out; a darker coop and a later door opening keep him quieter longer."),
    (r"\bchicks?\b[^?]*\b(?:spraddle|splay|splayed)[- ]?(?:leg\w*)?\b|\b(?:spraddle|splay)[- ]?leg\w*\b",
     "Spraddle leg (a chick's legs sliding out to the sides): usually a slippery floor in the first days. Hobble the "
     "legs: a loop of vet wrap or a band-aid around each leg, joined so they sit about hip width apart, for 2 to 5 "
     "days, checking it's not too tight. Put it on paper towels or a rubber shelf liner, never newspaper, and add a "
     "poultry vitamin (B2) to the water. Caught in the first day or two, most walk normally."),
    (r"\b(?:hens?|chickens?)\b[^?]*\b(?:bare|bald|featherless|naked) (?:backs?|necks?|heads?|spots?)\b|\b(?:hens?|chickens?)\b[^?]*\b(?:missing|losing) (?:feathers )?on (?:her|their|its) backs?\b",
     "A hen with a bare back: most often the rooster mating, his feet and beak wearing the feathers off. Keep about 8 "
     "to 10 hens per rooster, trim his spurs and nails, and put a hen saddle (apron) on favorite hens. If there's no "
     "rooster, check for mites and lice at night and for feather pecking (crowding, boredom, too little protein): "
     "give room and a higher-protein feed while feathers grow back."),
    (r"\b(?:hen|rooster|chicken)(?:'?s)?\b[^?]*\bcombs?\b[^?]*\b(?:black|dark) (?:spots?|tips?|scabs?)\b|\bcombs?\b[^?]*\b(?:black|dark) (?:spots?|tips?|scabs?)\b[^?]*\b(?:hens?|roosters?|chickens?)\b",
     "Black spots on a chicken's comb: in cold weather, black tips are frostbite. Don't rub or cut them; the dead "
     "tips fall off on their own. Keep the coop dry and well vented (damp air, not cold, causes frostbite), and dab "
     "big combs with petroleum jelly on bitter nights. In warm weather, dry wart-like scabs are fowl pox, spread by "
     "mosquitoes: it runs its course in 2 to 4 weeks; keep sick birds apart, and vaccinate chicks in a pox area. "
     "Small scabs can also be pecking wounds."),
    (r"\b(?:chickens?|hens?|roosters?|chicks?)\b[^?]*\b(?:swollen|puffy|bulging|closed) eyes?\b|\b(?:chickens?|hens?|roosters?)'?s? eye is (?:swollen|puffy)\b",
     "A chicken with a swollen eye: most often a respiratory infection (mycoplasma; a foul smell and swollen face is "
     "coryza), sometimes an injury or something stuck in it. Separate her, rinse the eye with saline, look for a "
     "seed or splinter, and keep her warm and eating. Bubbles in the eye, sneezing or rattly breathing mean a "
     "respiratory disease that stays in a flock: ask your vet about a test and treatment before you add or sell "
     "birds."),
    (r"\bcoop\b[^?]*\b(?:damp|wet|humid|moist|condensation|frosty inside)\b|\bkeep\b[^?]*\bcoop\b[^?]*\bdry\b",  # keeping it dry: sweep 423
     "A damp coop sickens chickens: it brings frostbite, breathing trouble and coccidiosis. The cure is air: about a "
     "square foot of vent per bird up high, above the roosts so no draft blows on them, open even in winter. Fix spills "
     "(raise the waterer, put it on a tray or outside), add dry litter and turn it, and keep heat lamps out; they add "
     "moisture and fire risk."),
    (r"\b(?:water(?:er)?s?)\b[^?]*\b(?:froze|frozen|freezing|freezes|iced over)\b[^?]*\b(?:coop|chickens?|hens?|run)\b|\b(?:chickens?'?|hens?'?|coop) water\b[^?]*\b(?:froze|frozen|freezes)\b",
     "Chicken water freezing: a heated waterer or a heated base made for coops, on a cord rated for outdoors, is "
     "easiest. Or swap two waterers morning and afternoon, or use a black rubber pan in the sun that pops its ice out "
     "when you flex it. Never a heat lamp for this: coop fires start that way. Chickens need water even in winter, "
     "or they stop laying."),
    (r"\b(?:hens?|chickens?)\b[^?]*\blay\w*\b[^?]*\b(?:in the |under the )?(?:bushes|weeds|woods|barn|hay|shrubs|hidden|secret|outside the (?:coop|nest))\b",
     "Hens laying in the bushes: keep them in the coop and run until about noon for a week, so they lay in the boxes, "
     "and put golf balls or fake eggs in the nests to show the spot. Have a box for every 4 or 5 hens, dark, with clean "
     "bedding. Find the hidden nest and take its eggs (float-test them before eating: they may be old)."),
    (r"\b(?:chickens?|hens?)\b[^?]*\b(?:scratch\w*|dig\w*|tear\w*|wreck\w*|destroy\w*)\b[^?]*\bgarden\b",
     "Chickens scratching up the garden: a fence they can't fly over (4 to 6 ft, or clip one wing) keeps them out. "
     "Around young plants, lay chicken wire or hardware cloth flat on the soil, use big stones or wood chips as mulch, "
     "or set cages over seedlings. Let them in only after harvest, when their scratching and manure help, or move "
     "them over beds in a chicken tractor."),
    (r"\bcrop\b[^?]*\b(?:full|hard|squishy|swollen|big)\b[^?]*\b(?:morning|overnight|still)\b|\b(?:sour|impacted|pendulous) crop\b",
     "A crop still full in the morning: it should empty overnight. Hard and doughy is an impacted crop (long grass, "
     "string); soft, squishy and sour-smelling is sour crop (yeast). Separate her with water but no food overnight. "
     "For a hard crop, give a few drops of olive oil and gently massage it a few times a day. A sour crop needs a vet "
     "or an experienced keeper: making a chicken vomit risks drowning her. Keep long grass cut short and give grit."),
    (r"\b(?:chickens?|hens?)\b[^?]*\b(?:eat\w*|go\w* through|wast\w*) (?:the |their )?feed\b[^?]*\b(?:too fast|so fast|quickly|a lot|too much)\b|\bchicken feed\b[^?]*\b(?:going|disappearing) (?:too )?fast\b",
     "Chicken feed going too fast: a laying hen eats about 1/4 lb a day, more in cold. Past that, it's being wasted or "
     "stolen. Hang the feeder at the birds' back height, fill it only partway, use pellets instead of crumbles, and "
     "try an anti-waste or treadle feeder. Rats, mice and wild birds take a lot: feed inside the coop and close up "
     "the feed at night."),
    (r"\b(?:geese|goose|ganders?)\b[^?]*\b(?:attack\w*|aggressive|chas\w*|bit\w*|hiss\w*|mean)\b",
     "Aggressive geese, most of all a gander in spring nesting season: they're guarding. Walk calmly toward them, "
     "arms out wide to look big, and don't run (that invites the chase). Carry a broom to steer them, keep children "
     "away during nesting, and give them their own fenced area. Hand-raised ganders are often the boldest."),
    (r"\b(?:geese|goose)\b[^?]*\b(?:limp\w*|lame)\b",
     "A limping goose: check the foot for a cut, a splinter or bumblefoot (a swollen pad with a scab), and the leg for "
     "heat or swelling. Pen it on soft bedding with water deep enough to dip its head, and keep it off rough ground. A "
     "swollen joint or no better in a few days: call your vet."),
    (r"\b(?:geese|goose)\b[^?]*\bhonk\w*\b",
     "Geese honking all night are on guard: a fox, a dog, a raccoon or a light set them off. That's part of their "
     "value. Check for a predator, lock them in a shed at night, and they settle once they're shut in."),
    (r"\b(?:goose|geese)\b[^?]*\b(?:sitting on|setting on|on) (?:her |the |their )?(?:eggs|nest)\b",
     "A goose sitting on eggs: leave her be. Goose eggs take about 28 to 35 days. Give her water and feed near the "
     "nest, mist the eggs late in the sitting if it's dry, keep the gander from bothering others (he'll guard her), and "
     "don't disturb the nest. She'll leave it a few minutes a day to eat."),
    (r"\bguineas?\b[^?]*\b(?:won'?t|don'?t) come (?:home|back|in)\b|\bguineas?\b[^?]*\broost\w* in (?:the )?trees\b",
     "Guineas that won't come home or roost in the trees: they were let out before they knew home. Keep new guineas "
     "shut in their coop for 4 to 6 weeks, then let a few out at a time, an hour before dusk, with a little millet in "
     "the coop at night. Adults set on roosting in trees are hard to change; owls take tree roosters."),
    (r"\bguinea keets?\b[^?]*\b(?:dying|dead|died)\b|\bkeets?\b[^?]*\b(?:dying|dead|died)\b",
     "Guinea keets dying: they chill and drown easily. Keep them at 95 F the first week (dropping 5 F a week), dry, "
     "on paper towels not slick floors, with marbles or stones in the water dish so they can't drown, and on a "
     "high-protein game bird starter (24 to 28 percent). Keets die fast when wet."),
    (r"\bquail\b[^?]*\b(?:peck\w*|picking|bullying|fighting)\b",
     "Quail pecking each other: crowding, bright light, too many males, or low protein. Give at least 1 sq ft per bird, "
     "dim the light, keep about 1 male to 4 to 5 females, feed game bird feed (24 percent protein), and add cover and a "
     "dust bath. Separate an injured bird until it heals."),
    (r"\bquail\b[^?]*\b(?:stopped|quit|aren'?t|not) laying\b",
     "Quail that stopped laying: too little light (they need 14 to 16 hours a day), cold, stress from a move or a "
     "predator, molt, or low protein. Add a light on a timer, keep them on game bird feed with oyster shell, and keep "
     "them calm. Coturnix lay best in their first year."),
    (r"\bquail\b[^?]*\b(?:flying out|flying up|escap\w*|getting out|fly\w* (?:away|off))\b",
     "Quail flying out: coturnix shoot straight up when startled. Keep them in a covered pen, use a soft netting top so "
     "they don't hurt their heads, and move slowly around them. A low cage (10 to 12 in) stops the flight."),
    (r"\bturkeys?\b[^?]*\b(?:fighting|fight)\b",
     "Turkeys fighting: toms fight to sort out rank, especially in spring. Give them more space and separate a "
     "bleeding bird (turkeys pick at blood). Two toms with hens often need splitting; a tom on his own with the hens "
     "settles."),
    (r"\bturkeys?\b[^?]*\b(?:limp\w*|lame)\b",
     "A limping turkey: heavy breeds get leg trouble from fast growth; check for bumblefoot (a swollen pad), a cut, or "
     "a twisted leg. Give soft bedding, low roosts and a balanced feed (not too much protein late on). A hot, swollen "
     "joint or a bird that can't stand: call your vet."),
    (r"\bturkeys?\b[^?]*\b(?:won'?t|don'?t) go (?:in|into) (?:the )?(?:coop|barn|pen|house)\b",
     "Turkeys that won't go in at night: they want to roost high. Give a roost 2 to 4 ft up inside, herd them in with "
     "feed at dusk for a week, and lock them in so they learn it's home. Turkeys left out roost in trees and on roofs."),
    (r"\b(?:the|our|my) (?:tom turkey|turkey tom|tom|turkey)\b(?! cat)[^?]*\b(?:attack\w*|aggressive|charg\w*|chas\w*)\b[^?]*\b(?:me|people|us|kids|you)\b|\bturkeys?\b[^?]*\b(?:attack\w*|charg\w*)\b[^?]*\b(?:me|people|us|kids|you)\b",
     "A tom attacking people sees you as a rival, usually a hand-raised tom. Don't back away or run (he wins); stand "
     "tall, push him off with a board or a broom, and keep children away. A tom that keeps attacking is often culled; "
     "don't let him near young children."),
    (r"^(?![^?]*\b(?:eggs?|water|pond|pool)\b)[^?]*\bducks?\b[^?]*\b(?:dirty|muddy|filthy)\b",
     "Dirty ducks: they need water deep enough to dunk their whole head and clean their eyes and nostrils, changed "
     "often. A kiddie pool on gravel or a slope, and moving the water around, keeps the mud down. Muddy ducks with good "
     "water are just ducks."),
    (r"\bducklings?\b[^?]*\b(?:wet|cold|chilled|soaked)\b",
     "Wet, cold ducklings can die of chill: dry them gently with a towel and put them under the heat right away (90 F "
     "the first week). Until they're about 4 weeks old and feathered, they shouldn't swim without supervision; give "
     "water only deep enough to dip their bill, in a dish they can't climb into."),
    (r"\bdrakes?\b[^?]*\b(?:too rough|rough|mating too much|overmating|hurting)\b",
     "A drake too rough with the hens: too few females for him. Keep at least 4 to 5 ducks per drake, give bare-backed "
     "or hurt hens a break in their own pen, and consider fewer drakes. Hens can drown under several drakes in water."),
    (r"\bducks?\b[^?]*\bmuddy (?:up )?the water\b|\bducks?\b[^?]*\bwater (?:is )?(?:dirty|filthy|muddy)\b",
     "Ducks muddy any water: give them a waterer they can dunk their heads in but not climb into, set on gravel, wire "
     "or a drained platform, and change it daily. Move the pool now and then so the ground can recover."),
    (r"\bducks?\b[^?]*\blay\w* (?:eggs )?in the (?:pond|water)\b",
     "Ducks laying in the pond: they lay early in the morning wherever they are. Keep them shut in the duck house until "
     "about 9 or 10 in the morning, with nest boxes in a dark corner and straw; they'll lay inside. Eggs from the pond "
     "aren't safe to eat."),
    (r"\bmuscov(?:y|ies)\b[^?]*\b(?:fly\w*|flew)\b",
     "Muscovies fly well, especially the lighter females. Clip the flight feathers of one wing (just the long primaries) "
     "after each molt, or keep them in a covered run. Clipping doesn't hurt."),
    (r"\b(?:geese|goose)\b[^?]*\beat\w*\b[^?]*\bgarden\b",
     "Geese in the garden: they graze everything green and soft. Fence the garden at 3 ft (geese rarely fly over a "
     "fence they can't see over), or a strand of electric wire at about 8 and 16 in. They're good weeders in an orchard "
     "or a strawberry patch after harvest."),
    (r"\bhow long\b[^?]*\b(?:to|does it take to) raise\b[^?]*\bturkeys?\b",
     "Raising a turkey to butcher: broad-breasted turkeys take about 14 to 20 weeks (hens about 16, toms about "
     "18 to 20); heritage breeds take about 24 to 28 weeks (6 to 7 months). Start poults in spring for a fall "
     "table."),
    (r"\bbest\b[^?]*\bturkey breeds?\b|\bturkey breeds?\b[^?]*\b(?:best|homestead)\b|\bbreeds? of turkeys?\b",
     "Turkey breeds: heritage breeds (Bourbon Red, Narragansett, Standard Bronze, Royal Palm for a small one) "
     "forage, fly, mate naturally and raise their own poults, so you can keep a breeding flock. Broad Breasted "
     "White or Bronze give the most meat fastest, but they can't mate naturally and get leg trouble if kept "
     "long: raise them for the table only."),
    (r"\bkeep\w*\b[^?]*\b(?:turkey )?poults?\b[^?]*\bwarm\b|\btemperature\b[^?]*\b(?:turkey )?poults?\b|\bpoults?\b[^?]*\btemperature\b",
     "Keeping turkey poults warm: a brooder at 95 F at their level the first week, 5 F less each week until "
     "about 70 F or they're feathered (6 to 8 weeks). Watch them: huddled under the heat they're cold, crowded "
     "at the edges they're hot. No drafts, dry bedding, and a heat lamp fastened two ways (they start fires) or"
     " a heat plate."),
    (r"\bwhy\b[^?]*\b(?:turkey )?poults?\b[^?]*\bdying\b|\b(?:turkey )?poults?\b[^?]*\b(?:keep )?dying\b",
     "Poults dying: the usual cause is starve-out: they don't find food and water at first, so dip each beak in"
     " the water and sprinkle feed on paper. Then chilling, overheating or wet bedding, feed below 26 to 28% "
     "protein (chick starter is too low), pasty butt, coccidiosis, and blackhead from chickens. For several "
     "deaths, your vet or state lab can test one."),
    (r"\bcan\b[^?]*\bturkeys?\b[^?]*\bfly\b|\bturkeys?\b[^?]*\bfly\w*\b",
     "Turkeys and flying: heritage turkeys fly well, over a 6 ft fence and up into trees to roost. Clip the "
     "long feathers of one wing (it doesn't hurt) or cover their run. Broad-breasted turkeys grow too heavy to "
     "fly."),
    (r"\bhow big\b[^?]*\bbroad[- ]breasted\b|\bbroad[- ]breasted\b[^?]*\b(?:size|weigh\w*|big)\b",
     "A broad-breasted turkey: toms reach about 35 to 45 lb live at 18 to 20 weeks, hens about 16 to 25 lb at "
     "14 to 16 weeks; dressed about 80% of that. Left longer they get too heavy for their legs, so butcher on "
     "time."),
    (r"\b(?:age|old|when)\b[^?]*\bbutcher\w*\b[^?]*\bturkeys?\b|\bbutcher\w*\b[^?]*\bturkeys?\b[^?]*\b(?:age|old|when)\b|"
     r"\bweight\b[^?]*\bbutcher\w*\b[^?]*\bturkeys?\b|\bturkeys?\b[^?]*\bbutcher\w* weight\b",  # weight: sweep 543
     "Butchering a turkey: broad-breasted at about 14 to 20 weeks (hens earlier, toms later), heritage at about"
     " 24 to 28 weeks, when they've filled out. Broad-breasted hens dress out about 14 to 18 lb and toms 25 to "
     "35 lb by then (heritage birds 10 to 20 lb). Take feed away 12 hours before, but not water."),
    # sweep 543: turkeys in the cold (the model's)
    (r"^(?![^?]*\b(?:thaw\w*|cook\w*|roast\w*|brin\w*|frozen|fridge|refrigerat\w*|oven|smok\w*|carv\w*|meat|leftovers?|deep fr\w*|fryer|cooler|garage|thanksgiving|dinner)\b)"
     r"(?:[^?]*\bhow cold\b[^?]*\bturkeys?\b|[^?]*\bturkeys?\b[^?]*\b(?:too cold|in (?:the )?(?:winter|cold)|warm in winter)\b)",
     "Turkeys handle cold well once feathered, down to about 0 F and below, if they're dry and out of the wind: a "
     "roofed, draft-free shelter with roosts (they like to perch high, and many will roost outside on a fence if "
     "you let them), dry bedding and water that doesn't freeze. Watch the snoods and wattles of toms for frostbite "
     "in hard cold. Poults need heat (about 95 F the first week) until they're feathered, around 6 to 8 weeks."),
    (r"\bquail\b[^?]*\b(?:outside|outdoors)\b[^?]*\bwinter\b|\bquail\b[^?]*\bin (?:the )?(?:winter|cold)\b|\bhow cold\b[^?]*\bquail\b|\bquail\b[^?]*\btoo cold\b",  # how cold: sweep 543
     "Quail in winter: Coturnix handle cold down to about freezing if they're dry and out of the wind: a "
     "covered, draft-free hutch with three closed sides, deep dry bedding and water that doesn't freeze. In "
     "hard cold (below about 20 F) give them more shelter or bring them in. They need 14 hours of light to keep"
     " laying."),
    (r"\b(?:tell|sex\w*)\b[^?]*\b(?:male|female|boys?|girls?|hens?|roosters?|cocks?)\b[^?]*\bquail\b|\bquail\b[^?]*\b(?:male|female)\b",
     "Telling quail apart (Coturnix): at about 3 to 4 weeks, males of the wild color have a plain rusty-brown "
     "breast, females a pale breast speckled with black spots. Grown males crow and have a foam gland above the"
     " vent that gives a white foam when pressed. Other colors are sexed by the vent."),
    (r"\bwhat\b[^?]*\bguinea(?:s| fowl| hens?)?\b[^?]*\bgood for\b|\bwhy\b[^?]*\bguinea(?:s| fowl)\b",
     "Guinea fowl are good for: eating ticks, grasshoppers and other bugs over a wide range; raising the alarm "
     "at hawks, snakes and strangers; small, rich eggs; and lean meat. The cost: they're loud, roam far, and "
     "don't take to being penned."),
    (r"\bkeep\w*\b[^?]*\bguinea(?:s| fowl| hens)?\b[^?]*\b(?:wander\w*|leav\w*|running off|run away|home)\b",
     "Keeping guineas home: keep them shut in their coop for 4 to 6 weeks first (or raise them there from "
     "keets), so they learn it's home. Then let them out an hour or two before dusk, with feed in the coop to "
     "bring them back. Hand-raised with chickens, they stay closer. Some still roost in trees."),
    (r"\bwhen\b[^?]*\bguinea(?:s| fowl| hens)?\b[^?]*\blay\w*\b",
     "Guineas lay from about 26 to 30 weeks old, in the warm season only: spring to early fall, often 80 to 100"
     " eggs a year. They hide nests outdoors, so keep them in until midmorning and the eggs end up in the coop."),
    (r"\bhow much (?:space|room)\b[^?]*\bgeese\b|\bspace\b[^?]*\bgeese\b",
     "Space for geese: about 10 square feet each in their shelter, and pasture outside: an acre of good grass "
     "carries about 20 to 40 geese. They graze most of their food in the growing season."),
    (r"\bgeese\b[^?]*\b(?:with|and) chickens\b|\bchickens\b[^?]*\b(?:with|and) geese\b",
     "Geese with chickens: usually fine: they share pasture and a barn. Geese are bigger and can bully, and a "
     "gander turns aggressive in spring, so give them their own space and feeder, and keep the geese's water "
     "where it won't turn the hens' coop wet."),
    (r"\b(?:do|does)\b[^?]*\bgeese\b[^?]*\bneed\b[^?]*\b(?:a )?(?:pond|water|swim\w*)\b",
     "Geese and a pond: they don't need one, but they need water deep enough to dunk their whole head (to clean"
     " eyes and nostrils) every day, and a tub or small pool to bathe in keeps them healthy. Heavy breeds mate "
     "better in water."),
    (r"\b(?:tell|sex\w*)\b[^?]*\b(?:male|female|gander|boy|girl)\b[^?]*\bgoose\b|\b(?:male|female) goose\b|\bgander\b[^?]*\bgoose\b",
     "Telling a gander from a goose: in autosexing breeds (Pilgrim, Shetland) the ganders are white and the "
     "geese gray. Otherwise, a gander is bigger with a longer, thicker neck, stands taller and has a higher-"
     "pitched call; a goose has a deeper, lower honk. Goslings are vent-sexed, best by someone who's done it."),
    (r"\bcan\b[^?]*\beat\b[^?]*\bturkey eggs?\b|\bturkey eggs?\b[^?]*\b(?:eat\w*|taste)\b",
     "Turkey eggs: yes, they're good to eat, cooked like chicken eggs: bigger (about 1.5 chicken eggs), with a "
     "thicker shell and a rich yolk. Few are sold because a turkey lays only about 80 to 100 a year, so most go"
     " to hatching."),
)


# Horses, a second round (a horse sweep, 2026-12-13: 16 of 40 went to the model): each names a horse, a pony, a
# gelding, a halter, rain rot or a quick-release knot. Checked just after `HORSES`.
HORSES_TWO = (
    # an eighty-fifth mixed day (2026-12-15): horses, tack and riding said as they are, each went to the model
    (r"\bsaddle\b[^?]*\b(?:rub\w*|sores?|white hairs?|pinch\w*|press\w*)\b[^?]*\bwithers\b|\bwithers\b[^?]*\b(?:rub\w*|sores?)\b",
     "A saddle rubbing the withers sits too low: the tree's too wide for him, or the pad's flattened. Stop riding in it "
     "until the sore heals. Check the fit: with the saddle on, no pad, girthed, two or three fingers should fit between "
     "the pommel and the withers with you in it. A wither-relief pad or a shim pad helps a little; a narrower tree "
     "or a saddle fitter fixes it."),
    (r"\b(?:girth|cinch)\b[^?]*\b(?:sores?|galls?|rub\w*|raw|bald)\b",
     "Girth sores (galls): the girth rubs where it's dirty, stiff or too loose. Rest him until it heals, clean it with "
     "mild soap and keep it dry. Then a clean, soft girth (fleece or neoprene covers help), tightened in stages and "
     "never pulled up hard all at once; check behind the elbows after every ride."),
    (r"^(?!.*\b(?:drill|router|driver|screwdriver|auger|spade|forstner|bits)\b).*\bbit\b[^?]*\btoo (?:small|narrow|tight|big|wide)\b",
     "Bit size: with the bit in his mouth and centered, about a quarter inch (a finger's width less) should show on "
     "each side. Too small pinches the corners of his lips (rubs or sores there); too big slides and bangs his teeth. "
     "Measure his mouth with a string or a bit gauge and get the size that fits."),
    (r"\b(?:horses?|pon(?:y|ies)|mares?|geldings?|stallions?|colts?|fill(?:y|ies)|mules?|donkeys?)\b[^?]*\b(?:won'?t|doesn'?t|refuses to) (?:take|accept|open (?:his|her) mouth for) (?:the )?bit\b",
     "A horse that won't take the bit: warm a cold bit in your hand first, slip your thumb into the gap behind his "
     "front teeth to open his mouth, and don't bang his teeth with it. Have his teeth checked, since a sore mouth makes "
     "it worse, and practice: bridle, a treat, take it off, a few times a day."),
    (r"\b(?:horses?|pon(?:y|ies)|mares?|geldings?|stallions?|colts?|fill(?:y|ies)|mules?|donkeys?)\b[^?]*\b(?:pull\w* back|sets? back)\b[^?]*\b(?:tied|tie|when tied|hitching|post)\b",
     "A horse that pulls back when tied: tie him at eye level or higher to something solid, with a quick-release knot "
     "or a breakaway tie, never by the bridle. Teach him to give to pressure first with a lead rope on the ground, then "
     "a tie ring that lets the rope slide (a blocker ring). Don't let him practice it: a panicked horse can flip over."),
    (r"\b(?:horses?|pon(?:y|ies)|mares?|geldings?|stallions?|colts?|fill(?:y|ies)|mules?|donkeys?)\b[^?]*\b(?:threw|thrown|lost|pulled) (?:a |his |her )?shoe\b",
     "A thrown shoe: look for it and its nails, so they don't end up in a hoof or a tire. Check the hoof for a nail "
     "still in it or a broken wall, keep him in a soft pen or put a hoof boot on, and call your farrier to reset it. "
     "Don't ride him on a bare foot used to a shoe. A pulled nail with blood or a limp: call your vet."),
    (r"\bhoo(?:f|ves)\b[^?]*\b(?:crack\w*|split\w*|chipp\w*)\b",
     "Cracked hooves: most are surface cracks from dry-and-wet weather or a long trim cycle. Get the farrier out "
     "every 6 to 8 weeks, keep him out of mud-then-dust swings, and feed a balanced diet (biotin helps some horses, "
     "slowly over months). A crack that runs up to the hairline, bleeds or makes him lame needs the farrier or vet now."),
    (r"\b(?:frog|hoo(?:f|ves))\b[^?]*\b(?:smells?|stinks?|black goo|rott\w*)\b",
     "A smelly frog is thrush: a bacterial infection from standing in wet, dirty footing. Pick the hooves out every "
     "day, scrub the grooves, and treat with a thrush product (or diluted iodine) worked into the clefts. Keep him on "
     "dry, clean ground. Deep thrush that reaches sensitive tissue (he flinches or limps) needs the farrier."),
    (r"\b(?:horses?|pon(?:y|ies)|mares?|geldings?|stallions?|colts?|fill(?:y|ies)|mules?|donkeys?)\b[^?]*\bgirthy\b|\bgirthy\b",
     "A girthy horse (pins his ears, bites or swells up when you tighten the girth): rule out pain first: ulcers are "
     "a common cause, then a sore back or a poorly fitting saddle. Tighten slowly, a hole at a time while walking him, "
     "with a soft girth. If it's new or bad, ask your vet about ulcers."),
    (r"\b(?:horses?|pon(?:y|ies)|mares?|geldings?|stallions?|colts?|fill(?:y|ies)|mules?|donkeys?)\b[^?]*\bbuck(?:s|ed|ing|er)?\b(?![^?]*\b(?:deer|rut|antlers?|hunting|shot)\b)",
     "A horse that bucks, especially into the canter: look for pain first: saddle fit, his back, teeth and feet, "
     "and ulcers. If he's sound, it's often too much energy or confusion about the cue: lunge him first, ask clearly, "
     "and work on transitions. Sit back, keep his head up and ride forward. A bucker isn't for a beginner: get a trainer."),
    (r"\b(?:barn|herd) sour\b",
     "A barn sour horse wants home and his friends. Work him near the barn and rest him away from it, so leaving is "
     "easy and coming back is work. Ride out a little further each time, never let him rush home (walk the last stretch, "
     "and turn away from the barn if he speeds up), and don't feed him the moment he comes back."),
    (r"\b(?:horses?|pon(?:y|ies)|mares?|geldings?|stallions?|colts?|fill(?:y|ies)|mules?|donkeys?)\b[^?]*\b(?:won'?t|doesn'?t) (?:stand still )?(?:stand )?for the farrier\b|\b(?:won'?t|doesn'?t) "
     r"stand for (?:the )?farrier\b",
     "A horse that won't stand for the farrier: practice between visits, picking up each foot, holding it a little "
     "longer each time, and tapping the hoof. Trim him in a quiet spot near his friends, with a calm handler at his "
     "head. Rule out pain in his legs or back. Ask your vet about a mild sedative for the visit if he's dangerous."),
    (r"\bscratches\b[^?]*\b(?:pasterns?|heels?|fetlocks?)\b|\b(?:horses?|pon(?:y|ies)|mares?|geldings?)\b[^?]*\bscratches\b|\bmud fever\b|\bpastern dermatitis\b",
     "Scratches (mud fever): scabby, sore skin on the backs of the pasterns from wet and mud. Clip the hair, wash with "
     "a mild antiseptic scrub, pat completely dry and gently pick off loose scabs; then keep the legs clean and dry, "
     "with a barrier cream if he can't stay out of mud. Swelling or lameness: call your vet."),
    (r"\b(?:mane|tail)\b[^?]*\b(?:falling out|rubbed out|thin\w*|missing|bald)\b",
     "A mane or tail falling out: usually rubbing, from an itch: lice, sweet itch (biting midges), worms or dry skin. "
     "Look for lice at the roots, deworm on schedule, and use a fly sheet or a midge-proof rug at dusk and dawn. Patchy "
     "hair loss with scabs elsewhere: have your vet look."),
    (r"\b(?:horses?|pon(?:y|ies)|mares?|geldings?|stallions?|colts?|fill(?:y|ies)|mules?|donkeys?)\b[^?]*\b(?:crib\w*|wind ?suck\w*)\b|\bcribbing\b",
     "A horse that cribs (grabs a surface and sucks air) learned it from stress and boredom, often with ulcers. More "
     "turnout with friends, more hay (slow feeders), less grain, and ask your vet about ulcers. A cribbing collar "
     "stops it, but treat the cause; it rarely goes away fully."),
    (r"\b(?:horses?|pon(?:y|ies)|mares?|geldings?|stallions?|colts?|fill(?:y|ies)|mules?|donkeys?)\b[^?]*\bweav\w*\b",
     "A horse weaving in the stall is stressed from confinement: more turnout, a stall with a view of other horses "
     "(a window or a stall guard), hay in front of him all day, and a stall mirror helps some. Weaving wears his legs "
     "and feet, so move him outdoors as much as you can."),
    (r"\b(?:horses?|pon(?:y|ies)|mares?|geldings?|stallions?|colts?|fill(?:y|ies)|mules?|donkeys?)\b[^?]*\b(?:dropping weight|losing weight|lost weight|getting thin|too thin|ribby)\b",
     "A horse losing weight: start with his teeth (sharp points make him drop feed), worms (a fecal egg count), and "
     "enough forage (about 2% of his weight a day in hay). Older horses may need a senior feed or soaked hay cubes. "
     "If none of those is it, or he's off his feed, call your vet."),
    (r"\bsaddle pad\b[^?]*\b(?:slips?|slides?|sliding|slipping)\b",
     "A saddle pad that slips back: pull it up into the saddle's gullet before girthing so it tents above the withers, "
     "fasten its billet loops or straps, and use a breastplate if the saddle itself slides back. A pad that won't stay "
     "put can mean a saddle that doesn't fit."),
    (r"\bstirrup leathers?\b[^?]*\b(?:stretch\w*|uneven|longer|different)\b",
     "Stretched stirrup leathers: the one you mount from stretches first. Swap them left and right every few weeks so "
     "they wear even, and punch a new hole if one is longer. Old, dry or cracked leathers can snap: replace them."),
    (r"\b(?:horses?|pon(?:y|ies)|mares?|geldings?|stallions?|colts?|fill(?:y|ies)|mules?|donkeys?)\b[^?]*\b(?:spook\w*|shy\w*|scared of|afraid of)\b",
     "A spooky horse: let him look at the scary thing from a distance he can stand still at, and walk closer only as "
     "he relaxes (licking and chewing, head down). Reward him for standing calm, not for fussing. Daily practice with "
     "tarps, bags and noise at home makes trail spooks smaller. Stay relaxed yourself, and wear a helmet."),
    (r"\b(?:horses?|pon(?:y|ies)|mares?|geldings?|stallions?|colts?|fill(?:y|ies)|mules?|donkeys?)\b[^?]*\b(?:won'?t|doesn'?t) (?:pick|lift|give) (?:up )?(?:his|her|its) (?:feet|foot|hooves|hoof)\b",
     "A horse that won't pick up his feet: stand at his shoulder facing his tail, run your hand down his leg, and "
     "squeeze the chestnut or lean slightly into him; the moment he lifts, hold it a second, then set it down gently "
     "and praise him. Short and every day. If he's suddenly unwilling, a sore leg on the other side may be the reason."),
    (r"\bblanket\b[^?]*\b(?:rub\w*|bald)\b[^?]*\b(?:shoulders?|withers|chest)\b",
     "A blanket rubbing his shoulders: it's too big and slides back, or the cut's wrong for his build. Measure him "
     "(center of chest to the tail) and buy that size; a shoulder guard (a stretchy slinky bib) under it stops the "
     "rubs. Take it off now and then to check, and give him a day off it on mild days."),
    (r"\bbot(?: fly)? eggs?\b|\bbots on\b[^?]*\blegs?\b",
     "Bot fly eggs: the little yellow specks glued to the hairs on his legs and shoulders. Scrape them off with a bot "
     "knife or a pumice block every few days in late summer and fall; he licks them and they hatch in his mouth. "
     "Deworm with ivermectin or moxidectin after the first hard frost to kill the larvae in his stomach."),
    (r"^(?!.*\b(?:trailer|truck|cart|wagon|ball|hay|bale|dough)\b).*\b(?:horses?|pon(?:y|ies)|mares?|geldings?|stallions?|colts?|fill(?:y|ies)|mules?|donkeys?)\b[^?]*\b(?:rolling|rolls|rolled)\b",
     "Rolling is how a horse scratches and dries off, and a mud roll after a bath is normal. Watch for colic: "
     "rolling again and again, pawing, looking at his belly, sweating or not eating, or not passing manure. Those mean "
     "call your vet now, and walk him gently while you wait."),
    (r"\bfly masks?\b[^?]*\b(?:keeps? (?:coming|falling) off|comes? off|falls? off|won'?t stay)\b",
     "A fly mask that keeps coming off: horses rub them off on posts or each other. Get the right size (snug but not "
     "tight under the jaw), with a double hook-and-loop closure and an ear cover, or one that fastens to the halter. "
     "Check his eyes daily; a mask that rubs makes sores."),
    (r"\b(?:does|do)\b[^?]*\b(?:horses?|pon(?:y|ies))\b[^?]*\bneed\b[^?]*\bshoes?\b|\bshould\b[^?]*\bshoe\b[^?]*\b(?:horse|pony)\b",
     "Shoes for a horse: many do fine barefoot with a trim every 6 to 8 weeks. Shoes help a horse working hard "
     "on rocky or paved ground, one with thin or weak hooves, or one needing corrective shoeing. Ask your "
     "farrier, who sees the feet; shoes are reset every 6 to 8 weeks."),
    (r"\b(?:do|does)\b[^?]*\b(?:horses?|pon(?:y|ies))\b[^?]*\bneed\b[^?]*\bsalt\b|\bsalt\b[^?]*\b(?:horses?|pon(?:y|ies))\b",
     "Salt for horses: yes, always: a plain white salt block or loose salt free choice (about 1 to 2 oz a day, "
     "more when they sweat), with clean water beside it. A mineral block or a ration balancer covers the rest "
     "if their hay is short of something."),
    # sweep 539: minerals for a horse (the model's)
    (r"\b(?:do|does|what)\b[^?]*\b(?:horses?|pon(?:y|ies))\b[^?]*\bminerals?\b|\bminerals?\b[^?]*\b(?:horses?|pon(?:y|ies))\b",
     "Minerals for horses: plain salt always (a white block or loose), then a mineral or vitamin-mineral supplement "
     "made for horses, or a ration balancer if they're on hay and little grain, fed by the label. Never feed a horse "
     "cattle mineral or cattle feed: some has monensin (Rumensin) or other ionophores, which kill horses in small "
     "amounts. A hay test shows what your hay is short of; selenium is low in many regions, but too much is toxic, "
     "so go by the test or your vet, not by adding more."),
    (r"\b(?:horses?|pon(?:y|ies))\b[^?]*\b(?:live|kept|keep|be) alone\b|\b(?:one|a single|just one) horse\b[^?]*\balone\b|\blone horse\b",
     "A horse alone: it can, but it's hard on it: horses are herd animals, and a lone one is often stressed, "
     "calls and paces, and may try to get out. Another horse is best; a pony or a donkey is a good companion, "
     "and a goat sometimes helps."),
    (r"\bbarbed wire\b[^?]*\b(?:horses?|pon(?:y|ies))\b|\b(?:horses?|pon(?:y|ies))\b[^?]*\bbarbed wire\b",
     "Barbed wire and horses: no: it's the worst fence for horses. They panic when caught and the barbs tear "
     "deep cuts in legs and chests. Use board, vinyl, no-climb woven wire or wide electric tape they can see."),
    (r"\bclean\w*\b[^?]*\b(?:horse'?s?|gelding'?s?)\b[^?]*\bsheath\b|\bsheath cleaning\b",
     "Cleaning a gelding's sheath: once or twice a year is usually enough (many vets do it while the horse is "
     "sedated for teeth). With a gloved hand, warm water and a mild sheath cleaner, loosen and wipe out the "
     "waxy buildup, check the tip of the penis for a hard \"bean\" and ease it out, then rinse well. Stand by his"
     " shoulder, never behind, and stop if he objects."),
    (r"\bhow\b[^?]*\blead\w*\b[^?]*\b(?:a |my |the )?(?:horse|pony)\b",
     "Leading a horse: walk at its left shoulder, the lead rope in your right hand about a foot below the "
     "halter, the spare rope folded in your left hand. Never wrap the rope around your hand or body. Walk "
     "beside it, not in front, and turn it away from you so it can't step on you."),
    (r"\bquick[- ]release knot\b",
     "A quick-release knot holds under a pull but comes undone with one tug on the tail end. Pass the rope "
     "around the post or through the ring, make a loop with the tail end, push a fold (bight) of the tail "
     "through that loop, and snug it by pulling the side going to the horse. For a horse that unties itself, "
     "pass the tail through the bight. To release, pull the tail."),
    (r"\bhow\b[^?]*\bput\b[^?]*\bhalter\b|\bhalter\w*\b[^?]*\b(?:a |my |the )?(?:horse|pony)\b",
     "Putting on a halter: stand at the horse's left shoulder, slip the lead rope over its neck to hold it, "
     "slide the noseband over its nose, bring the crown strap behind its ears and buckle or tie it on the left."
     " The noseband sits about two fingers below the cheekbone, loose enough for two fingers. Never leave a "
     "plain halter on in the field: use a breakaway one."),
    (r"\bbest\b[^?]*\bhorse\b[^?]*\bbeginners?\b|\bbeginners?\b[^?]*\bhorse\b|\bfirst horse\b",
     "A horse for a beginner: an older, calm, well-trained horse that's done it all (often 12 to 20 years old, "
     "often a gelding), never a young or green one: a green horse and a green rider teach each other bad "
     "habits. Ride it several times before buying, have a vet check it, and keep lessons going."),
    (r"\brain ?rot\b",
     "Rain rot is a bacterial skin infection from wet weather: crusty scabs with tufts of hair, mostly on the "
     "back and rump. Get the horse dry and keep it dry, gently loosen the scabs, wash with an antibacterial "
     "(chlorhexidine) shampoo and dry it well, and don't share brushes or blankets. Call your vet if it spreads"
     " or doesn't clear in a couple of weeks."),
)


# Sheep, a second round (a sheep sweep, 2026-12-13: 25 of 40 went to the model, and a sheep's hooves got the
# goats' answer): each names sheep, a ewe, a lamb, a ram or foot rot, so the others keep theirs. Checked just
# before `CATTLE_TWO`. Fencing and wool keep their older rows (the wool row now takes "the wool").
SHEEP_TWO = (
    (r"\bwhat do sheep eat\b|\bwhat\b[^?]*\bfeed\b[^?]*\b(?:my |a |the )?sheep\b",
     "What sheep eat: grass and other pasture plants in the growing season, and good grass hay in winter, about"
     " 2 to 4% of their body weight a day (about 4 lb of hay for a 150 lb ewe). A loose sheep mineral with no "
     "added copper, free choice, and clean water always. Grain only for ewes late in pregnancy or nursing "
     "twins, and lambs being finished, brought up slowly."),
    (r"\bwhen\b[^?]*\bshear\w*\b[^?]*\bsheep\b|\bsheep\b[^?]*\bshear\w*\b[^?]*\bwhen\b",
     "Shearing sheep: once a year, in spring, before the heat and before or a few weeks ahead of lambing (shorn"
     " ewes seek shelter and lamb indoors). Some long-wool breeds are shorn twice. Hair sheep shed and never "
     "need it. Most people hire a shearer: keep the sheep dry and off feed overnight, and have a clean floor "
     "for the fleeces."),
    (r"\btrim\w*\b[^?]*\bsheep'?s?\b[^?]*\bhoo(?:f|ves)\b|\bsheep hoo(?:f|ves)\b",
     "Trimming sheep hooves: check them every few months, more on soft wet ground. Set the sheep on its rump, "
     "leaning back against your legs, and it goes still. With hoof shears, clean out the dirt, cut the "
     "overgrown wall level with the sole, and trim the toe back; stop at pink. A foul smell or raw tissue "
     "between the toes is foot rot: disinfect your shears between sheep."),
    (r"\bbest\b[^?]*\bsheep breeds?\b[^?]*\bmeat\b|\bsheep breeds?\b[^?]*\bmeat\b|\bmeat sheep breeds?\b|\bbreeds? of sheep\b[^?]*\bmeat\b",
     "Meat sheep breeds: Suffolk and Hampshire (big, fast-growing), Dorset (can lamb out of season), and Texel "
     "(heavy muscling). Hair breeds that need no shearing: Katahdin and Dorper, both popular on small places, "
     "Katahdin hardier against worms. Healthy, calm stock from a local breeder matters more than the breed."),
    (r"\bwhat(?:'s| is| are) hair sheep\b|\bhair sheep\b[^?]*\b(?:are|mean|differ\w*)\b",
     "Hair sheep grow hair instead of wool and shed it every spring, so they never need shearing, docking or "
     "crutching: Katahdin, Dorper, St. Croix and Barbados Blackbelly. They're raised for meat, handle heat "
     "well, and Katahdin and St. Croix resist worms better than most wool breeds."),
    (r"\b(?:know|tell|signs?)\b[^?]*\b(?:ewe|sheep)\b[^?]*\b(?:about to |going to |ready to |close to )?lamb(?:ing)?\b",
     "Signs a ewe is close to lambing: her udder fills and the teats go tight, the hollows by her tailhead "
     "sink, her vulva swells, and she goes off alone, paws the ground, gets up and lies down, and stops eating."
     " Once she strains hard and the water bag shows, a lamb should come within about an hour. Pushing hard for"
     " 30 to 60 minutes with no progress, or a leg or head only, means calling your vet or an experienced "
     "shepherd."),
    (r"\b(?:rejected|orphan\w*)\b[^?]*\blambs?\b|\blambs?\b[^?]*\b(?:rejected|won't (?:nurse|take))\b|\bewe\b[^?]*\breject\w*\b",
     "A rejected lamb: first make sure it gets colostrum in its first few hours (from the ewe held still, or "
     "frozen or replacer). Pen the ewe and lamb together in a small jug for a few days and hold her to let it "
     "nurse several times a day; rubbing the lamb with her own birth fluids helps. If she still won't take it, "
     "raise it as a bottle lamb on lamb milk replacer, never calf replacer."),
    (r"\bmilk replacer\b[^?]*\b(?:bottle )?lambs?\b|\b(?:bottle )?lambs?\b[^?]*\bmilk replacer\b|\bhow much\b[^?]*\bbottle lambs?\b",
     "Feeding a bottle lamb: colostrum first, about 10% of its weight in its first 24 hours. Then lamb milk "
     "replacer, mixed as the bag says, warm, about 15 to 20% of its weight a day split into feedings: 4 to 6 a "
     "day the first week, then 3 or 4. Offer hay, creep feed and water from a week old, and wean at about 6 to "
     "8 weeks once it eats well. Overfeeding causes scours and bloat."),
    (r"\bwhen\b[^?]*\bdock\w*\b[^?]*\blambs?'? tails?\b|\bdock\w*\b[^?]*\blambs?\b|\blamb'?s? tails?\b",
     "Docking lambs' tails: in the first week or two, once the lamb has nursed and bonded, with an elastrator "
     "band. Leave enough tail to cover the vulva or anus: docking too short causes rectal prolapse. Lambs get "
     "tetanus protection from a ewe vaccinated with CD&T before lambing. Hair sheep usually aren't docked."),
    (r"\bsheep\b[^?]*\beat\b[^?]*\bgoat (?:feed|minerals?)\b|\bgoat (?:feed|minerals?)\b[^?]*\bsheep\b",
     "Goat feed for sheep: often no: goat feed and minerals usually have copper added, and copper builds up in "
     "a sheep's liver until it poisons them. Read the label: feed sheep feed, or a feed labeled for both sheep "
     "and goats with no added copper."),
    (r"\bcopper\b[^?]*\bsheep\b|\bsheep\b[^?]*\bcopper\b",
     "Copper and sheep: sheep store copper in their liver and can't get rid of it well, so it builds up for "
     "months, then floods out at once (often after stress), destroying their blood: yellow gums, dark urine, "
     "sudden death. Keep sheep off goat, cattle, horse and pig feed and minerals, and copper-rich fertilizer on"
     " their pasture. A sick sheep with those signs needs a vet now."),
    (r"\bminerals?\b[^?]*\bsheep\b|\bsheep\b[^?]*\bminerals?\b",
     "Minerals for sheep: a loose mineral made for sheep (no added copper), free choice year round, plus salt. "
     "Selenium matters where soils are low (much of the Northeast, Northwest and Great Lakes in the US): ask "
     "your vet or extension office about your area. Never goat or cattle minerals."),
    (r"\bwhat(?:'s| is)\b[^?]*\bfoot ?rot\b|\bfoot ?rot\b[^?]*\bsheep\b[^?]*\?$",
     "Foot rot in sheep: a contagious bacterial infection between the toes and under the hoof wall, spread on "
     "wet ground. Signs: limping, grazing on their knees, a foul smell, and raw, under-run hoof. It spreads "
     "through a flock, so treat it early."),
    (r"\b(?:treat|cure|get rid of)\w*\b[^?]*\bfoot ?rot\b|^\s*(?:my|our|the) (?:sheep|goats?|ewes?) (?:has|have|got) foot ?rot\b",
     "Treating foot rot: pull the lame ones out, and trim away loose, under-run horn so the air reaches it "
     "(disinfect shears between sheep and burn the trimmings). Stand them in a zinc sulfate footbath, then on "
     "dry ground. Your vet can give an antibiotic shot for bad cases, and there's a vaccine. Cull a sheep that "
     "keeps getting it: it carries it."),
    (r"\bsheep'?s?\b[^?]*\b(?:normal )?temperature\b|\btemperature\b[^?]*\bsheep\b",
     "A sheep's normal temperature is about 102 to 103 F (38.9 to 39.4 C), up to about 103.5 F in heat. Take it"
     " rectally with a digital thermometer. Over 104 F is a fever, and under 100 F is as serious: call your "
     "vet."),
    (r"\bguardian (?:dog|animal)s?\b[^?]*\bsheep\b|\bsheep\b[^?]*\bguardian\b",
     "A guardian for sheep: not required, but coyotes and dogs kill a lot of sheep. A livestock guardian dog "
     "(Great Pyrenees, Anatolian, Maremma), raised with sheep, is the strongest protection; a donkey or llama "
     "also works for a small flock. Without one, pen them near the house at night and use good fencing."),
    (r"\bsheep and goats\b[^?]*\b(?:together|live|share)\b|\bgoats and sheep\b[^?]*\b(?:together|live|share)\b",
     "Sheep and goats together: yes, usually: they like each other's company and eat different plants (sheep "
     "graze, goats browse). Watch three things: copper (feed sheep-safe minerals and feed, and give goats "
     "theirs where sheep can't get it), shared worms, and goats bullying at the feeder. Keep rams and bucks "
     "apart from both."),
    (r"\bsheep\b[^?]*\b(?:kept|keep|live) alone\b|\b(?:one|a single|just one) sheep\b",
     "A sheep alone: no: sheep are flock animals and a lone one is stressed, calls, and tries to break out. "
     "Keep at least three. A goat or another companion is a poor second best."),
    (r"\bcatch\w*\b[^?]*\bsheep\b",
     "Catching a sheep: move the flock slowly into a small pen or corner with a bucket of grain, never chase "
     "one in the open. Then hold it with one hand under its jaw and the other on its rump or tailhead, backing "
     "it into a corner. Never grab the wool (it bruises the meat and hurts), the legs or the horns."),
    (r"\b(?:age|old)\b[^?]*\bbutcher\w*\b[^?]*\blambs?\b|\bbutcher\w*\b[^?]*\blambs?\b[^?]*\b(?:age|old|when)\b",
     "Butchering a lamb: usually at 6 to 12 months, at about 100 to 140 lb live. Under a year it's lamb; a year"
     " to two is hogget, and older is mutton, stronger and best for slow cooking."),
    (r"\bflush\w*\b[^?]*\bewes?\b",
     "Flushing ewes: better feed for 2 to 3 weeks before and into breeding: fresh pasture or about 1/2 to 1 lb "
     "of grain a day. It raises the number of eggs released, so more twins. It works best on thin to moderate "
     "ewes, not fat ones."),
    # sweep 537: a ewe's heat (the model's)
    (r"\b(?:sheep|ewes?)\b[^?]*\b(?:go|come|comes|goes|coming|going) (?:into|in) heat\b|\b(?:sheep|ewes?)\b[^?]*\bheat (?:cycles?|season)\b|\bis (?:my |the |our )?ewe in heat\b",
     "Ewes in heat: most breeds cycle as the days shorten, late summer through early winter, about every 17 days "
     "(14 to 19), each heat a day or so; some breeds (Dorset, hair sheep) breed nearly all year. The signs are quiet "
     "next to a goat's: she stands for the ram and stays near him. A marking harness (a crayon on the ram's chest) "
     "shows who's been bred, and a new crayon color after 17 days shows who came back into heat."),
    (r"\bwhen\b[^?]*\b(?:put|turn) (?:the |a )?rams? (?:in|out|with)\b|\bwhen\b[^?]*\b(?:breed|bred)\b[^?]*\b(?:sheep|ewes?)\b",
     "When to put the ram in: count back 147 days (about 5 months) from when you want lambs: in October for "
     "March lambs. Most breeds only cycle in fall, as the days shorten. Leave him in about 34 days (two 17-day "
     "cycles); a marking harness shows which ewes he bred, and when."),
    (r"\bhow many ewes\b[^?]*\b(?:per|for|to|with) (?:a |one )?rams?\b|\bewes? per ram\b|\bhow many ewes can (?:a |one |my |the )?ram\b",  # can a ram: sweep 537
     "Ewes to a ram: a mature ram covers about 35 to 50 ewes in a season on pasture, a ram lamb about 15 to 25."
     " Check he's sound and fit before breeding."),
    (r"^(?![^?]*\bhay\b)(?:\b(?:do|does)\b[^?]*\bsheep\b[^?]*\bneed\b[^?]*\bshelter\b|\bsheep\b[^?]*\bin (?:the )?winter\b|\bshelter\b[^?]*\bsheep\b)",
     "Sheep in winter: wool sheep handle cold well; what hurts them is wind and wet, so give a three-sided shed"
     " or windbreak and dry bedding. More hay in cold weather, unfrozen water, and a barn for lambing in "
     "winter. Hair sheep need a bit more shelter."),
)


# Cattle, a second round (a cattle sweep, 2026-12-13: 21 of 40 went to the model, and a family milk cow's breed got
# the milking answer): each names cattle, so the others keep theirs. Checked just before `STOCK`.
SHEEP_THREE = (
    # a hundred-and-tenth mixed day (2026-12-16): sheep said as they are
    (r"\b(?:sheep|ewes?|rams?|lambs?|wethers?)\b[^?]*\b(?:has|have|got) (?:a )?(?:cough|runny nose|snotty nose|nasal discharge)\b|\b(?:sheep|ewes?|rams?|lambs?|wethers?)\b[^?]*\b(?:is|are|keeps?) (?:coughing|sneezing)\b",
     "A sheep with a cough or a runny nose: dusty hay or bedding, and nose bots (a snotty nose, sneezing and head "
     "shaking in summer), are common. Take its temperature (normal about 102 to 103 F). Over about 104 F, fast or "
     "labored breathing, or off feed and droopy: pneumonia, call your vet. A deep cough in grazing lambs can be "
     "lungworm: ask your vet for a fecal test."),
    (r"\b(?:sheep|ewes?|rams?|lambs?|wethers?)\b[^?]*\b(?:has|have|got) (?:the )?(?:diarrh?o?ea|scours|the runs|loose (?:stools?|poop|droppings))\b",
     "A sheep with diarrhea: worms (coccidia in young lambs, barber pole and others in older sheep) are the usual "
     "cause, or a sudden change of feed or lush spring grass. Get a fecal test from your vet, and keep it drinking "
     "(electrolytes for a lamb). Watery or bloody scours in a lamb, a lamb that's weak or off its feed, or a fever: "
     "call your vet now, a lamb dries out fast."),
    (r"\b(?:sheep|ewes?|rams?|lambs?|wethers?)\b[^?]*\b(?:is|are|keeps?) (?:scratching|itching|itchy|rubbing|pulling (?:its|their) wool)\b",
     "A sheep scratching, rubbing on fences or pulling its wool: lice or keds (part the wool on the neck and "
     "shoulders and look), or scab mites (crusts, wet patches, frantic itching). Treat the whole flock with a "
     "product labeled for sheep; just after shearing works best. Itching with wool loss and crusts: call your vet, "
     "since sheep scab has to be reported in some places."),
    (r"\b(?:ewes?|sheep)\b[^?]*\b(?:lump|hard spot|knot|swelling) (?:on|in) (?:her|its|the) udder\b",
     "A lump on a ewe's udder: feel both halves. Hot, hard and sore, with odd milk, is mastitis: call your vet. A "
     "cool, hard lump after weaning is usually scar tissue from old mastitis, and that half may not milk again, so "
     "many shepherds cull a ewe with a lumpy udder before the next lambing. A soft lump with pus is an abscess for "
     "your vet to drain and check."),
    (r"\b(?:ewes?|sheep)\b[^?]*\b(?:is|keeps?) straining\b",
     "A ewe straining: if she's lambing, a water bag then two feet and a nose should show within about 30 to 60 "
     "minutes of hard pushing. Longer than that with nothing, a head with no feet, or only one leg, and she needs "
     "help now: call your vet or an experienced shepherd. Straining when she isn't due can be a prolapse (a pink "
     "ball showing), and in a ram or wether straining to pee is urinary stones: both are vet calls today."),
    (r"\b(?:sheep|ewes?|rams?|lambs?|wethers?)\b[^?]*\b(?:is|are|got|gets) (?:on (?:its|her|his) back|cast|stuck on (?:its|her|his) back|upside down)\b",
     "A sheep stuck on its back (cast) can die within hours as gas builds in its rumen: roll it onto its side, then "
     "up onto its chest, and steady it a few minutes until it walks off. Heavy fleeces and heavily pregnant ewes get "
     "cast most; shearing or crutching helps."),
    (r"\b(?:sheep|ewes?|rams?|lambs?|wethers?)\b[^?]*\b(?:got|get|keeps? getting|are) out\b|\b(?:sheep|ewes?|rams?|lambs?|wethers?)\b[^?]*\bescaped\b",
     "Sheep out: walk calmly around them, never chase, and shake a feed bucket; they'll often follow you back. Then "
     "walk the fence for the gap. Sheep go through big woven-wire holes and under low strands: 4 ft woven wire, or 5 "
     "to 7 strands of electric, holds them, and they test a fence most when the grass runs short."),
    (r"\b(?:sheep|ewes?|rams?|lambs?|wethers?)\b[^?]*\b(?:eating|chewing|stripping) (?:the |my |our )?(?:trees?|bark|saplings?)\b",
     "Sheep strip bark and eat low branches when they're short of grass or fiber, and stripped bark kills young "
     "trees: wrap the trunks in wire mesh or tree guards above their reach, or fence the trees off, and give more "
     "hay. Keep them away from wilted cherry leaves, yew, rhododendron and azalea: poisonous."),
    (r"\b(?:sheep|ewes?|rams?|lambs?|wethers?)\b[^?]*\b(?:has|have|got) (?:a )?(?:sore mouth|orf|scabs on (?:its|their) (?:lips|mouth))\b",
     "Crusty scabs on a lamb's lips and nose are usually sore mouth (orf), a virus that runs its course in 3 to 4 "
     "weeks. Make sure the lamb keeps nursing or eating (bottle-feed if it can't), and watch the ewe's teats for "
     "sores. Wear gloves: people catch it on their hands. Ask your vet about vaccinating if it's in your flock."),
    (r"\b(?:sheep|ewes?|rams?|lambs?|wethers?)\b[^?]*\b(?:is|are) (?:losing weight|getting thin|too thin|skinny|not gaining)\b",
     "A sheep losing weight: check its teeth (worn or missing in older ewes), its eyelids (pale means barber pole "
     "worms, the FAMACHA chart) and a fecal test. Ewes late in pregnancy or nursing twins need more feed. Steady loss "
     "in a sheep that's eating is worth a vet visit: Johne's disease, OPP and CL all cause it."),
    (r"\blambs?\b[^?]*\b(?:is|are) ready (?:to|for) (?:butcher|slaughter|process)\w*\b",
     "Lambs are usually butchered at about 4 to 8 months, around 100 to 130 lb live for most breeds (hair sheep "
     "lighter), and the carcass is about half the live weight. Past about a year it's hogget, then mutton, stronger "
     "in flavor."),
)


CATTLE_TWO = (
    # a hundred-and-eighth mixed day (2026-12-16): the milk cow and beef cattle said as they are
    (r"\b(?:cows?|heifers?|goats?|does?)'?s? teats?\b[^?]*\b(?:cracked|chapped|sore|raw|split)\b|\b(?:cracked|chapped) teats?\b",
     "Cracked or chapped teats: cold wind and wet teats do it. Dry the teats after milking, then rub in an udder balm "
     "(bag balm or a lanolin one); in cold weather use a teat dip with a skin conditioner and let it dry before she "
     "goes out. Milk with dry hands. Cracks hold the germs that cause mastitis, so heal them fast."),
    (r"\b(?:cows?|heifers?)'?s? (?:teat|quarter)\b[^?]*\b(?:swollen|lump|hard)\b|\bcows?\b[^?]*\bswollen (?:teat|quarter)\b",
     "A cow with a swollen teat: squirt the first milk from it into a strip cup or onto a dark plate. Clots, flakes, "
     "watery or bloody milk, or a hot, hard quarter is mastitis: call your vet. With clean milk, look for an injury "
     "(stepped on, cut) and keep it clean and milked out gently; a hard pea in the teat that blocks the milk is a "
     "job for the vet."),
    (r"\bcalf\b[^?]*\b(?:won'?t|will not|doesn'?t) (?:drink|eat) (?:from|out of) (?:a |the )?bucket\b|\bbucket\b[^?]*\bcalf\b[^?]*\b(?:won'?t|refus\w*)\b",
     "Teaching a calf to drink from a bucket: warm the milk to about 101 F, back the calf into a corner, let it suck "
     "two fingers, and lower your hand into the milk as it sucks so its nose follows. Take your fingers out once it's "
     "drinking. It takes a few feedings; a calf a little hungry learns faster. A nipple bucket is easier for both of "
     "you."),
    (r"\bcalf\b[^?]*\b(?:navel|belly button|umbilic\w*)\b[^?]*\b(?:swollen|hot|wet|lump|big|draining)\b|\b(?:swollen|infected) navel\b",
     "A calf's swollen navel: hot, painful, wet or smelly is navel ill, an infection that can spread to the joints: "
     "call your vet for antibiotics. A soft swelling you can push back up into the belly is a hernia; your vet decides "
     "if it needs closing. Dip every newborn's navel in iodine right after birth, in a clean pen."),
    (r"\b(?:cow'?s? |goat'?s? |fresh |raw )?milk\b[^?]*\btastes? (?:like |of )?(?:onions?|garlic|weeds?|bitter|grassy|cabbage|turnips?)\b",
     "Milk tasting of onion or garlic: she ate wild onion or garlic in the pasture (spring is worst), or strong feeds "
     "like cabbage or turnips. Keep her off that pasture for 4 to 5 hours before milking, or dig and mow out the wild "
     "onions. Chill the milk fast, too. Bitter milk late in a lactation, or one cow's alone, can be mastitis: check it."),
    (r"\b(?:cows?|heifers?|calf|calves|steers?|cattle)\b[^?]*\bwarts?\b",
     "Warts on cattle are a virus, mostly in young stock, and most go away on their own within months. They spread "
     "through cuts and shared gear: clean ear taggers, needles and halters between animals. Warts on teats that get in "
     "the way of milking, or many big ones, are worth a call to your vet."),
    (r"\b(?:cows?|heifers?|steers?|bulls?|cattle)\b[^?]*\b(?:losing weight|getting thin|is thin|so thin|skinny|dropping weight)\b",
     "A cow losing weight: check her teeth (an old cow can't chew), worms (a fecal test from your vet), the hay's "
     "quality (a forage test; pretty hay can be poor), lice, and how much milk she's giving. A thin cow with ongoing "
     "diarrhea can have Johne's disease: call your vet. Score her body condition over the ribs, spine and tailhead "
     "monthly."),
    (r"\b(?:cows?|heifers?|ewes?|does?)\b[^?]*\b(?:retained|didn'?t (?:pass|drop|clean)|hasn'?t (?:passed|dropped|cleaned)|kept) (?:her |the )?(?:placenta|afterbirth|cleaning)\b",
     "A retained placenta (not passed 12 to 24 hours after calving): don't pull it, that tears the womb and can kill "
     "her. Take her temperature twice a day: a fever, going off feed, a foul smell or milk falling means call your vet "
     "now. Many pass it within a week while she stays bright and eating; your vet decides whether to treat."),
    (r"\b(?:cows?|heifers?|calf|calves|cattle)\b[^?]*\bringworm\b|\bringworm\b[^?]*\b(?:cows?|calf|calves|cattle)\b",
     "Ringworm on cattle: round, crusty, hairless patches, mostly on calves in winter. It's a fungus that people catch "
     "too: wear gloves and wash after handling. Sunlight and spring grass clear most cases; scrub the crusts and apply "
     "iodine or an antifungal, and clean brushes and halters. Your vet can advise for a bad case."),
    (r"\b(?:cows?|cattle|steers?|heifers?|calf|calves|bulls?)\b[^?]*\bflies\b",
     "Flies on cattle: horn flies on the back and sides cost weight and milk, and face flies spread pinkeye. Use "
     "insecticide ear tags or a pour-on (rotate the kind each year), back rubbers or dust bags where they walk, and "
     "fly traps. Clean up wet manure and spoiled hay where flies breed; chickens following the herd break up pats."),
    (r"\b(?:cows?|cattle|steers?|heifers?|calf|calves|bulls?)\b[^?]*\b(?:coughing|cough\w*)\b",
     "A coughing cow: take her temperature (about 101 to 102.5 F). Normal, with dusty hay, is likely dust: wet the hay "
     "or feed it outside. Coughing after a walk on wet pasture in late summer can be lungworm (your vet can test). A "
     "fever, fast breathing, a runny nose or drooping ears is pneumonia: call your vet."),
    (r"^(?!.*\b(?:whipp\w*|ice|sour|heavy|shaving|sun|face|hand)\b).*\bcream\b[^?]*\b(?:won'?t|will not|isn'?t|not|doesn'?t) (?:rise|separate|come up)\b",
     "Cream that won't rise: Holstein milk has small fat globules and rises slowly; Jersey and Guernsey milk rises "
     "fast. Let it stand undisturbed in the fridge 12 to 24 hours in a wide, shallow container, cooled quickly but not "
     "stirred. Store-bought milk won't separate (it's homogenized). A cream separator does it in minutes."),
    (r"\b(?:cows?|cattle|heifers?|steers?|calf|calves)\b[^?]*\b(?:eating|licking|chewing) (?:dirt|soil|clay|wood|bones?)\b",
     "Cattle eating dirt or chewing wood are usually short on minerals, most often salt or phosphorus. Put out loose "
     "cattle mineral and salt free choice, and check it's eaten; a forage test shows what your hay lacks. A little dirt "
     "licking is normal."),
    (r"\b(?:cows?|cattle|steers?|heifers?|bulls?)\b[^?]*\b(?:hard )?(?:lump|swelling)\b[^?]*\b(?:jaw|cheek|face|neck)\b",
     "A hard lump on a cow's jaw: a lump in the bone that doesn't move is lumpy jaw (actinomycosis), which grows and "
     "can't be cured once large: call your vet early, treatment with iodine works best then. A soft one that moves is "
     "usually an abscess (your vet lances it). Hard swelling under the jaw with drooling can be wooden tongue."),
    (r"\bcal(?:f|ves)\b[^?]*\bsuck\w* (?:on )?(?:the |each )?other(?: calves)?\b|\bcross[- ]?suck\w*\b",
     "Calves sucking on each other: the urge to suck wasn't met at feeding, common with bucket feeding. Use a nipple "
     "bucket or bottle so feeding takes longer, keep calves apart (in stalls or with a halter tied) for 15 to 30 "
     "minutes after, and give starter grain and hay right away. Habits that carry on can damage heifers' udders."),
    (r"\b(?:steers?|beef|cows?|heifers?)\b[^?]*\b(?:ready (?:to|for) (?:butcher|slaughter|the butcher|processing)|finished|butcher weight)\b",
     "A steer ready to butcher: grain-finished at about 14 to 18 months and 1,100 to 1,300 lb; grass-finished takes "
     "18 to 30 months. Finished shows as fat over the ribs, brisket and tailhead and a full, square look behind. Book "
     "the butcher months ahead. Hanging weight is about 60% of live weight, and the meat you take home about 40%."),
    (r"\b(?:cows?|cattle|steers?|heifers?|bulls?)'?s? (?:hooves|hoofs|feet|toes)\b[^?]*\b(?:long|overgrown|too long|curl\w*)\b",
     "A cow's long hooves throw her back on her heels and lame her. Cattle need a chute or tilt table to trim safely, "
     "so most hire a hoof trimmer once or twice a year. Check for a foul smell or swelling between the toes (foot rot) "
     "while the feet are up."),
    (r"\bwhat do (?:cows|cattle|steers|heifers)\b[^?]*\beat\b|\bwhat\b[^?]*\bfeed\b[^?]*\b(?:my |a |the )?(?:cows?|cattle|steers?)\b",
     "What cattle eat: grass, mostly: pasture in the growing season and good grass or mixed hay in winter, "
     "about 2 to 2.5% of their body weight a day in dry matter (about 25 lb of hay for a 1,100 lb cow). Free-"
     "choice minerals and salt, and clean water always. A milking cow needs better hay or some alfalfa, and "
     "some grain to hold condition."),
    (r"\b(?:do|does|should)\b[^?]*\b(?:cows?|cattle|steers?)\b[^?]*\b(?:need|get|have)\b[^?]*\bgrain\b|\bgrain\b[^?]*\b(?:cows?|cattle|steers?)\b",
     "Grain for cattle: most don't need it: beef cattle and dry cows do well on good pasture and hay. Grain "
     "helps a cow in milk hold her condition, a steer finish faster (grass-finished takes longer), and calves "
     "grow. Bring it up slowly over a couple of weeks and never let them break into the feed: a grain overload "
     "can kill (bloat, acidosis)."),
    (r"\b(?:know|tell)\b[^?]*\b(?:cow|heifer)\b[^?]*\bin heat\b|\bsigns?\b[^?]*\b(?:cow|heifer)\b[^?]*\bheat\b"
     r"|\b(?:cow|heifer)s? (?:is|are) in heat\b|\b(?:cows?|heifers?)\b[^?]*\bmount\w* (?:the )?other (?:cows|heifers)\b",
     "A cow in heat (every 21 days, lasting about 12 to 18 hours): standing still to be mounted by other cattle"
     " is the sure sign; also mounting others, restlessness, bawling, a swollen vulva with clear, stringy "
     "mucus, and a dip in milk. Breed or inseminate about 12 hours after she first stands. Watch morning and "
     "evening."),
    (r"\bbreeds?\b[^?]*\b(?:family )?(?:milk|dairy) cows?\b|\b(?:family|dairy|milk) cow breeds?\b|\bbreeds? of cows?\b[^?]*\bmilk\b",
     "A family milk cow: Jerseys are the favorite (small, gentle, rich milk, about 4 to 6 gallons a day at the "
     "peak), Guernseys (golden, sweet milk), and Dexters or Miniature Jerseys for a small place (less milk, "
     "less feed). Holsteins give the most but need a lot of feed. A calm, proven cow that's been hand-milked "
     "matters more than breed."),
    (r"\bbreeds?\b[^?]*\b(?:cows?|cattle)\b[^?]*\bbeef\b|\bbeef (?:cattle |cow )?breeds?\b",
     "Beef cattle breeds: Angus (the standard, marbled, easy calving), Hereford (hardy, docile), and their "
     "cross, the black baldy; Red Angus, Simmental and Charolais (big, fast-growing); Highland, Galloway and "
     "Dexter for small or rough places and grass finishing. Calm temperament matters most on a homestead."),
    (r"\btrain\w*\b[^?]*\b(?:cows?|cattle|calves|steers?|heifers?)\b[^?]*\belectric\b",
     "Training cattle to an electric fence: in a small, sturdy pen or corral with a hot wire run inside it at "
     "nose height (about 30 in), for a few days. They touch it, get a shock and learn to respect it. Then move "
     "them to paddocks with polywire or tape they can see, a strong charger and good grounding."),
    (r"\b(?:deworm\w*|worming|wormers?)\b[^?]*\b(?:cows?|cattle|calves|steers?)\b|\bworm (?:my |the |our )?(?:cows|cattle|calves|steers)\b",
     "Worming cattle: worm by need: a fecal egg count from your vet shows which animals and which worms. Young "
     "stock on pasture carry the most. Use a cattle-labeled wormer (pour-on, injectable or oral) at the dose "
     "for the weight, rotate pastures, avoid overgrazing, and mind the meat and milk withdrawal times on the "
     "label."),
    (r"\b(?:do|does)\b[^?]*\b(?:cows?|cattle|steers?)\b[^?]*\bneed\b[^?]*\bminerals?\b|\bminerals?\b[^?]*\b(?:cows?|cattle)\b",
     "Minerals for cattle: a loose cattle mineral free choice, year round, plus salt; magnesium in spring on "
     "lush grass (grass tetany) and selenium where soils are low (ask your vet or extension office about your "
     "area). Don't feed goat or sheep minerals in place of cattle ones."),
    # sweep 447: calves born in the snow (it got "which animal?")
    (r"\b(?:calf|calves|calving)\b[^?]*\b(?:born|be born|calve|calving)?\b[^?]*\b(?:in (?:the )?snow|in (?:the )?cold|in winter|below (?:zero|freezing))\b",
     "Calves born in the snow: a healthy calf born on dry bedding out of the wind usually does fine; wet and wind are "
     "what kill. Check within an hour of birth: it should be up and nursing within about 2 hours (colostrum in the "
     "first 6 hours matters most). Dry it with a towel if the cow hasn't licked it dry, and watch the ears and feet "
     "for frostbite. A cold, weak calf that can't stand needs warming now: bring it in."),
    (r"\b(?:do|does)\b[^?]*\b(?:cows?|cattle|steers?)\b[^?]*\bneed\b[^?]*\b(?:shelter|barn|windbreaks?)\b|\b(?:cows?|cattle)\b[^?]*\bin (?:the )?winter\b",
     "Cattle in winter: they handle cold well with a dry coat, wind protection and more feed: a windbreak "
     "(trees, a three-sided shed) matters more than a barn. About 10% more hay for every 10 F below about 20 F,"
     " unfrozen water (they need it to eat), and dry bedding for calves. Wet and wind together are what hurt "
     "them."),
    (r"\bkeep\w*\b[^?]*\b(?:cows?|cattle|steers?)\b[^?]*\bcool\b|\b(?:cows?|cattle)\b[^?]*\bheat stress\b",
     "Keeping cattle cool: shade (trees or a shade cloth), plenty of cool water close by (they drink double in "
     "heat), air moving, and work them early in the morning, never midday. Black cattle suffer most. Signs of "
     "heat stress: panting, drooling, bunching, standing in water; open-mouth breathing is an emergency: cool "
     "them with water and call a vet."),
    (r"\btrim\w*\b[^?]*\b(?:cow'?s?|cattle|bull'?s?|steer'?s?)\b[^?]*\bhoo(?:f|ves)\b|\b(?:cow|cattle) hoo(?:f|ves)\b",
     "Trimming a cow's hooves: most cattle on pasture never need it; dairy cows on concrete and older cows "
     "sometimes do. A professional hoof trimmer with a tilt table or chute does it safely: cattle kick hard, "
     "and a foot held up by hand is dangerous. Lameness, a long or curled toe, or a hot, swollen foot means "
     "calling one, or your vet."),
    (r"\bvaccin\w*\b[^?]*\b(?:cows?|cattle|calves|steers?)\b|\b(?:cows?|cattle|calves)\b[^?]*\bvaccin\w*\b",
     "Vaccines for cattle: ask your vet for a plan for your area. The usual core is a clostridial (7- or 8-way,"
     " for blackleg and others) for every animal, and a respiratory one (IBR, BVD, PI3, BRSV); leptospirosis "
     "and others by risk. Calves first at 2 to 4 months with a booster, then yearly. Follow each label, and "
     "mind withdrawal times."),
    (r"\bcastrat\w*\b[^?]*\b(?:a |my |the )?(?:calf|calves|bull calf|bull calves)\b",
     "Castrating a calf: best in the first few weeks, when it's easiest on the calf: an elastrator band (both "
     "testicles below the ring, checked) or a knife by an experienced hand or a vet; older calves are a vet's "
     "job. A clostridial vaccine first, for tetanus; pain relief where your vet advises or your rules require; "
     "then watch for swelling or infection for two weeks."),
)


PIGS_TWO = (
    # a ninety-sixth mixed day (2026-12-16): sheep and stock troubles said as they are, after the older rows
    # a hundred-and-seventh mixed day (2026-12-16): goats said as they are
    # a hundred-and-ninth mixed day (2026-12-16): pigs said as they are
    (r"^(?!.*\bguinea\b).*\b(?:pigs?|hogs?|sows?|boars?|gilts?)\b[^?]*\b(?:limping|lame|won'?t (?:walk|get up)|favou?ring a leg)\b",
     "A lame pig: look at the feet for a cut, a cracked hoof or an overgrown toe, and feel the joints for heat or "
     "swelling. Rough or slick concrete and wet pens cause most foot trouble. Hot, swollen joints with a fever "
     "(take its temperature, normal about 101.5 to 103 F) are an infection, erysipelas or a joint ill in young pigs: "
     "call your vet. Give a lame pig a dry, soft-bedded pen."),
    (r"^(?!.*\bguinea\b).*\bsows?\b[^?]*\b(?:won'?t|will not|isn'?t|not) (?:let (?:the |her )?piglets (?:nurse|suck)|nursing|feeding (?:the |her )?piglets)\b",
     "A sow that won't let her piglets nurse: feel her udder. Hot, hard teats with a fever (over about 103.5 F) and "
     "no milk is mastitis-metritis-agalactia (MMA): call your vet, she needs treatment and the piglets need milk "
     "now. A first-time gilt may be nervous: keep her quiet and calm, and stay while they nurse. Meanwhile give the "
     "piglets a sow milk replacer and keep them warm."),
    (r"^(?!.*\bguinea\b).*\b(?:pigs?|hogs?|sows?)\b[^?]*\b(?:tip\w*|flip\w*|knock\w*|turn\w*|spill\w*) (?:over )?(?:the |their |its )?(?:water|waterer|trough|bucket|bowl)\b",
     "Pigs tipping their water: they play with it and wallow in it. Fix the waterer to a post or wall, use a heavy "
     "rubber or concrete trough, or a nipple drinker plumbed to a barrel (they learn it in a day). Give them a "
     "wallow so they don't make one of the water. They need water all day: a pig without it gets salt poisoning."),
    (r"^(?!.*\bguinea\b).*\b(?:pigs?|hogs?|sows?|piglets?)\b[^?]*\b(?:biting|bites|bit|nipping) (?:me|people|us|the kids|my (?:legs?|hands?|boots?))\b|^(?!.*\bguinea\b).*\b(?:pigs?|hogs?)\b (?:is|are) biting$",
     "A pig that bites people: pigs nip to test you, and a pig fed by hand learns to mug for food. Stop hand-feeding, "
     "put feed in the trough before you go in, and push it off with a sorting board (a sheet of plywood) rather than "
     "your legs. Never turn your back on a big pig, and keep children out of the pen. A sow with piglets or a boar "
     "can do real harm."),
    (r"^(?!.*\bguinea\b).*\b(?:pigs?|hogs?|sows?|gilts?|feeders?)\b[^?]*\b(?:losing weight|getting thin|thin|skinny|aren'?t growing|not growing|won'?t grow|growing slow\w*|stunted)\b",
     "A pig losing weight or not growing: worms first (a fecal test, then a swine wormer), then the feed: a growing "
     "pig needs a complete hog feed at 16 to 18% protein, about 3% of its weight a day, not scraps alone. Check every "
     "pig gets to the trough (bullies keep small ones off), the water, lice and mange, and its temperature. A runt "
     "in a group may never catch up; feed it apart."),
    (r"^(?!.*\bguinea\b).*\b(?:pigs?|hogs?|piglets?|boars?|barrows?)\b[^?]*\bhernias?\b|\bhernias?\b[^?]*\b(?:pigs?|piglets?)\b",
     "A hernia on a pig: a soft bulge at the belly button (umbilical) or in the scrotum (scrotal, in boars) that "
     "pushes back in. Small ones often do fine to butcher weight; keep it on soft bedding. Castrating a boar with a "
     "scrotal hernia needs your vet, or the gut comes out. Hard, hot or the pig is off feed or straining: call your "
     "vet now. Hernias run in families; don't keep breeders from that litter."),
    (r"\bboars?\b[^?]*\b(?:aggressive|mean|charging|charged|attacking|attacked|dangerous)\b",
     "An aggressive boar is dangerous: his tusks cut and he can kill. Never go in his pen alone or turn your back, "
     "carry a sorting board between you and him, and keep an escape route. Work him through a gate where you can. "
     "Have your vet trim his tusks. A boar that charges people stays that way: most keepers sell him for sausage or "
     "use AI instead."),
    (r"^(?!.*\bguinea\b).*\b(?:pigs?|hogs?|sows?)\b[^?]*\b(?:eating|eat|chewing) (?:the |their |its )?(?:bedding|straw|wood chips|shavings|dirt|walls?)\b",
     "Pigs eating their bedding or chewing the pen: a little is normal rooting, but a lot means hungry, bored or "
     "short on fiber or minerals. Check they get enough of a complete feed (pigs eat fast and fight at the trough), "
     "add hay or pasture, a mineral, and things to root (a pile of hay, a log, a ball). Use straw, not treated wood."),
    (r"^(?!.*\bguinea\b).*\b(?:pigs?|hogs?|sows?|piglets?)'?s?\b[^?]*\b(?:ears?)\b[^?]*\b(?:swollen|puffy|fat|lump|balloon\w*)\b|^(?!.*\bguinea\b).*\b(?:pigs?|hogs?)\b[^?]*\bswollen ears?\b",
     "A pig's swollen, puffy ear is usually a hematoma: a burst blood vessel from shaking its head or being bitten. "
     "It isn't an emergency; it shrinks over weeks, often leaving a crumpled ear. Look inside for mites or an "
     "infection (head shaking, smell, crust) that started it; a hot, painful ear with a fever needs your vet."),
    (r"^(?!.*\bguinea\b).*\b(?:pigs?|hogs?|sows?|piglets?)\b[^?]*\b(?:shaking|shivering|trembling)\b",
     "A shaking pig: take its temperature (normal about 101.5 to 103 F). Low, with the pig piled with others, is "
     "cold: more dry bedding and a draft-free shelter. A fever, wobbling, or shaking with lying down a lot is "
     "sickness: call your vet. Newborn piglets that tremble and can't nurse well may have congenital tremor; keep them "
     "warm and help them to a teat, and most grow out of it in a few weeks."),
    (r"\b(?:goats?|sheep|does?|bucks?|wethers?|ewes?)\b[^?]*\b(?:lump|bump|swelling|abscess)\b[^?]*\b(?:neck|jaw|throat|cheek|shoulder|face)\b",
     "A lump on a goat's or sheep's neck or jaw is often an abscess of caseous lymphadenitis (CL), which is "
     "contagious: the pus carries it for years. Separate the animal and call your vet. Don't lance it in the barn; if "
     "it opens, catch the pus, burn it and disinfect. A blood test confirms CL. A lump where a shot was given is usually "
     "a harmless vaccine lump, and a soft swelling under the jaw (bottle jaw) means anemia from worms."),
    (r"\bgoats?\b[^?]*\b(?:head ?butt\w*|butt\w* (?:me|people|us|the kids)|rams? me|charg\w* (?:me|at me))\b",
     "A goat that butts people is pushing to the top of the herd, often a bottle-raised wether or buck that learned "
     "it as a kid. Never push on its head or play shoving games: that's a challenge it wants. Stand tall, push it "
     "away at the shoulder or side, and step into its space; a squirt of water works on some. Bucks in rut get pushy "
     "and dangerous: work with them through a fence, and never turn your back."),
    (r"\b(?:goat|newborn goat|baby goat) kids?\b[^?]*\b(?:won'?t|will not|isn'?t|not|can'?t) (?:nurse|nursing|suck\w*|latch\w*)\b|\blambs?\b[^?]*\b(?:won'?t|will not|isn'?t|not|can'?t) (?:nurse|nursing|suck\w*)\b",
     "A newborn kid or lamb that won't nurse: put a finger in its mouth. Cold means it's chilled, and a chilled baby "
     "can't suck: warm it first (warm water bath in a bag, or a box with a heat source), then feed. Strip the teat to "
     "clear the waxy plug and help it latch. It needs colostrum within the first hours: milk her into a bottle, or "
     "have your vet or a practiced keeper tube-feed one too weak to suck."),
    (r"\b(?:goats?|does?|ewes?|cows?)'?s? udder\b[^?]*\b(?:lopsided|uneven|one[- ]sided|one side (?:bigger|smaller))\b|\budder\b[^?]*\b(?:lopsided|uneven)\b",
     "A lopsided udder: most often the kids or calf are nursing one side, so milk out the full half every day until it evens. "
     "If that half is hot, hard, red or painful, or the milk has clots, it's mastitis: call your vet. An udder that "
     "stays small on one side after a past infection may have a blind (dead) half."),
    (r"^(?!.*\b(?:rabbits?|deer|bunn(?:y|ies)|dollars?)\b).*\bbucks?\b[^?]*\b(?:smells?|stinks?|reeks?|smelly|stinky)\b|\bbuck (?:smell|odor|stink)\b",
     "A buck's smell is normal in rut (fall to winter): scent glands at his horns, and he sprays urine on his face and "
     "beard. It can taint milk, so keep him well away from the milking does and the milk room. Wear a coverall and "
     "gloves to handle him, and wash with dish soap then a vinegar rinse. A wethered (castrated) buck doesn't smell."),
    (r"\bgoats?\b[^?]*\b(?:yelling|screaming|bleating|crying|hollering|calling)\b[^?]*\b(?:all day|all night|nonstop|constantly|all the time)\b",
     "A goat yelling all day: a doe in heat (every 18 to 21 days in fall), a lonely goat (goats need at least one other "
     "goat), hunger or an empty water bucket, a kid just weaned, or one that learned yelling brings you. Check water, "
     "feed and her heat; a goat alone needs a companion goat. Yelling with straining, kicking at the belly, or not "
     "eating means sick or kidding: take her temperature."),
    (r"\b(?:horns?|scurs?)\b[^?]*\b(?:growing|grow|curling|curving) (?:in)?to (?:its |her |his |their )?(?:head|face|skull|neck)\b",
     "Horns or scurs growing into a goat's head: it hurts and can break the skin, so have your vet cut them back. "
     "Horns hold blood and nerves well up from the tip; a vet cuts them with obstetrical wire and stops the bleeding. "
     "Scurs (loose regrowth after disbudding) you can trim a little at a time with hoof trimmers, checking for blood, "
     "or have them banded."),
    # sweep 447: a shivering cow (it got the goat or sheep answer, temperatures and all)
    (r"\b(?:cows?|cattle|steers?|heifers?|bulls?)\b[^?]*\b(?:shivering|shaking|trembling)\b",
     "A shivering cow: take her temperature (normal about 101.5 F, 100.5 to 102.5). Low, wet or thin, she's cold: get "
     "her out of the wind, give more hay (digesting it makes heat), unfrozen water and dry bedding. A fever, shaking "
     "with a stagger or going down, or a fresh cow trembling (milk fever, low calcium) is sickness: call your vet."),
    (r"\b(?:goats?|sheep|does?|ewes?|lambs?|kids?)\b[^?]*\b(?:shivering|shaking|trembling)\b",  # a calf: the cold calf's (sweep 427); a cow: 447
     "A shivering goat or sheep: take its temperature first (goats 101.5 to 103.5 F, sheep 102 to 104). Low and wet "
     "or thin, it's cold: dry it, get it out of wind and rain, give hay (digesting it makes heat) and warm water, and "
     "a coat for a thin or old one. A fever, or shivering with a stagger or a tilted head, is sickness: call your vet."),
    (r"\b(?:sheep|ewes?|rams?|lambs?)\b[^?]*\b(?:losing|lost|shedding|dropping) (?:their |its |her |his )?wool\b|\bwool\b[^?]*\b(?:falling out|coming out|breaking)\b",
     "Sheep losing wool: hair breeds and some crosses shed in spring on their own. In wool breeds, a break in the "
     "fleece follows stress, illness or a poor diet a few months back, and patchy loss with rubbing and itching is lice "
     "or mites (part the wool and look). Check body condition and treat for lice; if there are sores, call your vet."),
    (r"\bfly ?strike\b|\bmaggots?\b[^?]*\b(?:sheep|ewes?|lambs?|rams?)\b|\b(?:sheep|ewes?|lambs?|rams?)\b[^?]*\bmaggots?\b",
     "Flystrike (maggots in the wool, usually round a dirty rear) is urgent: it can kill in days. Clip the wool away "
     "well beyond the edge, pick out every maggot, clean the wound and treat it with a flystrike product, and call your "
     "vet if the sheep is dull or the area is large. Prevent it: crutch (clip) the rear, keep worms down to stop "
     "dirty tails, and check daily in warm weather."),
    (r"\b(?:sheep|ewes?|lambs?|cows?|cattle|calf|calves|steers?|heifers?|goats?)\b[^?]*\bpink ?eye\b|\bpink ?eye\b[^?]*\b(?:sheep|ewes?|lambs?|cows?|cattle|calf|calves|herd|flock)\b",
     "Pinkeye in sheep or cattle (a weeping, cloudy, squinting eye): it spreads by flies, dust and tall grass. "
     "Separate the animal, shade it, and call your vet for an eye ointment or an antibiotic shot; an eye patch on cattle "
     "helps. Control face flies and mow tall seed heads. A white, ulcerated eye needs the vet soon to save it."),
    (r"\b(?:ewes?|sows?|cows?|heifers?)\b[^?]*\bmastitis\b|\bmastitis\b[^?]*\b(?:ewes?|sows?|cows?|heifers?)\b",
     "Mastitis (a hot, hard, swollen udder, odd milk, a ewe or cow off her feed or lame on that side): call your vet, "
     "it needs the right antibiotic and can kill a ewe fast. Strip that side out often, watch the lambs or calves get "
     "enough milk, and keep bedding clean and dry. A blue, cold udder is an emergency."),
    (r"\b(?:pigs?|hogs?|piglets?|sows?)\b[^?]*\b(?:diarrh\w*|scours|runny)\b",
     "A pig with diarrhea: keep it drinking (electrolytes in its water) and see whether it eats. A sudden feed change, "
     "spoiled or moldy feed, worms or an infection are the usual causes. Piglets with scours dehydrate fast. Call your "
     "vet if there's blood, it's off feed, or several are sick."),
    (r"\bwhat\b[^?]*\b(?:can'?t|can ?not|shouldn'?t|not)\b[^?]*\b(?:pigs?|hogs?)\b[^?]*\beat\b|\bwhat can (?:pigs|hogs) not eat\b|"
     r"\bwhat\b[^?]*\bnot (?:to )?feed\b[^?]*\b(?:pigs?|hogs?)\b",
     "What pigs shouldn't eat: meat, or food that touched meat, which in many places is against the law to feed pigs "
     "because it spreads swine diseases (check your own rules); moldy or spoiled food; green or sprouted raw potatoes; "
     "avocado skins and pits; very salty food; chocolate, coffee grounds and alcohol; and raw beans. Fruit, vegetables, "
     "garden waste, bread and dairy are fine as a side to a complete feed."),
    (r"\btrain\w*\b[^?]*\b(?:pigs?|hogs?|piglets?)\b[^?]*\belectric\b|\b(?:pigs?|hogs?)\b[^?]*\belectric fence\b",
     "Training pigs to an electric fence: in a small pen with a solid fence behind the hot wire, for a few days to a "
     "week, wires at about nose height (6 and 12 in for feeders). They touch it with their noses, get a shock and "
     "back away, learning it. A strong charger and good grounding; keep weeds off the wire. Then out to the paddock."),
    (r"\bwallow\b",
     "A wallow: pigs can't sweat, so a muddy wallow is how they cool off, and the mud also shields their skin from sun "
     "and bugs. Dig a shallow spot in shade and keep it wet in hot weather (over about 75 to 80 F), or use a kiddie "
     "pool or a sprinkler. Move it now and then so the ground doesn't sour."),
    (r"\biron\b[^?]*\bpiglets?\b|\bpiglets?\b[^?]*\biron\b",
     "Iron for piglets: piglets raised indoors on concrete need an iron shot (about 100 to 200 mg iron dextran) at 2 "
     "to 4 days old, or they get anemic, since sow's milk is low in iron. Piglets on dirt or pasture root up enough "
     "iron and usually don't; a shovel of clean soil in an indoor pen helps. Ask your vet."),
    (r"\b(?:raise|raising|keep|keeping)\b[^?]*\b(?:pigs?|hogs?)\b[^?]*\bpasture\b|\bpastur\w* pigs\b|\bpigs? on pasture\b",
     "Pigs on pasture: yes, they do well, and pasture cuts feed costs by about 10 to 30% (they still need a complete "
     "feed: grass alone isn't enough). Rotate them through paddocks with electric fence every week or two before they "
     "root it bare, give shade, a wallow and water, and plan to reseed. Ten pigs an acre or fewer."),
    (r"\bload\w*\b[^?]*\b(?:pigs?|hogs?)\b[^?]*\btrailer\b",
     "Loading a pig into a trailer: feed them in the trailer for a few days first, so they walk in on their own. On the "
     "day, skip the morning feed, lure with a bucket of feed, and push slowly from behind with a sorting board (a "
     "panel), never pulling the ears or tail. A low ramp with good footing, and someone to close the gate."),
    (r"\bwhat\b[^?]*\bshelter\b[^?]*\b(?:pigs?|hogs?)\b|\bpig (?:shelter|house|hut)\b",
     "Shelter for pigs: a dry, draft-free hut with a roof and three sides, out of the wind, with deep straw to burrow "
     "into in cold weather, about 8 to 10 sq ft a pig. Shade in summer matters as much: they burn and get heat stress. "
     "A pallet or hoop hut works; keep the bedding dry."),
    (r"\b(?:keep|reduce|stop|control|get rid of|cut)\w*\b[^?]*\b(?:pigs?|hogs?)\b[^?]*\b(?:smell|odor|stink\w*)\b|"
     r"\b(?:keep|reduce|stop|control|get rid of|cut)\w*\b[^?]*\b(?:smell|odor|stink\w*)\b[^?]*\b(?:pigs?|hogs?)\b"
     r"|^(?!.*\bguinea\b).*\b(?:pigs|hogs|pig pen|pigpen|pig barn)\b[^?]*\b(?:smell bad|smells? terrible|stinks?|smell awful|reeks?)\b",
     "Keeping pig smell down: give them room (a crowded, wet pen smells most), rotate on pasture, deep carbon bedding "
     "(straw, wood chips) added often, a dry sleeping area, and spilled feed cleaned up. Pigs keep a separate toilet "
     "corner; clean that area. Locate the pen downwind from the house and neighbors."),
    (r"\b(?:pigs?|hogs?)\b[^?]*\b(?:live|together|with)\b[^?]*\bchickens?\b|\bchickens?\b[^?]*\bwith (?:pigs?|hogs?)\b",
     "Pigs and chickens together: it's risky. Pigs will catch and eat chickens, chicks and eggs, and they share some "
     "diseases and parasites. Keep them in separate pens; hens can follow pigs through a pasture later to scratch "
     "through it."),
    (r"\bwhat(?:'s| is) (?:a )?feeder pigs?\b",
     "A feeder pig is a young pig, weaned at about 8 weeks and 30 to 50 lb, bought to raise for meat. You grow it about "
     "4 to 5 months to a butcher weight of about 250 to 280 lb. The easiest way to start with pigs: no breeding stock."),
    (r"\b(?:signs?|symptoms?)\b[^?]*\bheat stress\b[^?]*\b(?:pigs?|hogs?)\b|\b(?:pigs?|hogs?)\b[^?]*\bheat stress\b|\boverheat\w*\b[^?]*\b(?:pigs?|hogs?)\b|\b(?:pigs?|hogs?|sows?)\b[^?]*\b(?:are |is )?(?:too hot|panting|overheated|overheating)\b",
     "Heat stress in pigs: fast, open-mouthed breathing, panting, lying flat, drooling, wobbling, and refusing to eat. "
     "Cool them now: shade, water sprayed on the legs and belly (not ice water over the back), a wallow and moving air; "
     "move them gently. A pig that collapses, foams or stops responding needs a vet. Pigs can't sweat: trouble starts "
     "above about 80 F."),
    (r"\bcan (?:pigs|hogs)\b[^?]*\beat\b[^?]*\bgrass\b|\bgrass\b[^?]*\b(?:pigs?|hogs?)\b",
     "Pigs and grass: yes, they graze, more than people think, and grass and clover are good for them, but they can't "
     "live on it the way cattle can: give a complete pig feed too. Grazing breeds like Kunekune and American Guinea "
     "Hogs do best on grass."),
    (r"\b(?:pig|hog)\b[^?]*\bmanure\b|\bmanure\b[^?]*\b(?:pigs?|hogs?)\b",
     "Pig manure: compost it before it goes on a garden, since raw pig manure carries parasites and germs that can "
     "reach people. Hot compost (131 to 140 F for several days, turned) with plenty of bedding, aged 6 months or more; "
     "keep it off root and leafy crops eaten raw within 120 days of harvest. It's rich in nitrogen and phosphorus."),
    (r"\bgive\b[^?]*\b(?:pigs?|hogs?|piglets?|sows?)\b[^?]*\b(?:shot|injection|vaccine)\b",
     "Giving a pig a shot: read the label for the route and dose by weight. Into the muscle (IM) goes in the neck, just "
     "behind and below the ear, never the ham (it scars the meat); under the skin (SC) in the loose skin behind the "
     "ear or the flank. A short 1 in needle for piglets, 1.5 in for grown pigs, a clean needle each pig, and mind "
     "the withdrawal time before butcher. Have help: pigs squeal and fight."),
    (r"\bhow many (?:pigs|hogs)\b[^?]*\b(?:raise|get|start|buy|keep)\b",
     "How many pigs to raise: two at least, since a pig alone frets and grows slower. Two feeders is a good start: one "
     "for you and one to sell or share, about 130 lb of pork each, and the work is nearly the same as one."),
)


HENS_THREE = (
    (r"\bdust ?bath\w*\b",
     "A dust bath for chickens: a shallow box or a dug spot about 3 ft across and 8 to 12 in deep, in a dry place out "
     "of the rain, filled with loose dry dirt or sand, with some wood ash mixed in if you like. They roll in it to "
     "clean their feathers and smother mites and lice. Keep it dry, and skip diatomaceous earth piled heavy (the dust "
     "is hard on lungs)."),
    (r"\bbreeds?\b[^?]*\blays? (?:the )?most eggs\b|\bbest (?:egg[- ])?lay(?:ing|er)s?\b[^?]*\bbreeds?\b|\bbest (?:chicken )?breeds? for eggs\b",
     "The best laying breeds: White Leghorns (about 280 to 320 white eggs a year), ISA Browns and other red sex-links "
     "(about 300 brown), Golden Comets, Australorps (about 250, and cold-hardy), Rhode Island Reds and Plymouth Rocks "
     "(about 250, hardy, calmer). Hybrids lay most but for fewer years; heritage breeds lay longer and handle cold."),
    (r"\b(?:collect|gather)\w*\b[^?]*\beggs\b",
     "Collecting eggs: at least once a day, twice in hot or freezing weather, so they don't crack, freeze or get eaten. "
     "Gently reach under a sitting hen (or wait till she leaves), and toss out cracked ones. Leave dirty ones unwashed "
     "until you use them; mark the date on the carton. A clean nest box with fresh bedding keeps them clean."),
    (r"\begg[- ]bound\b",
     "An egg-bound hen strains with her tail down, sits puffed and wobbly, and stops eating, and it can kill her in a "
     "day or two. Bring her inside and soak her rear in a warm (not hot) bath for 15 to 20 minutes, then dry her and "
     "keep her quiet and warm in a dark crate; a little lubricant (petroleum jelly) on the vent, and calcium (a crushed "
     "calcium tablet or a little calcium in water) can help. If no egg comes within a few hours, or you can see the "
     "egg, a vet who treats poultry. Never break the egg inside her."),
    (r"\b(?:rats?|mice|mouse)\b[^?]*\b(?:chicken |hens'? |layer )?feed\b|\bfeed\b[^?]*\b(?:rats?|mice)\b",
     "Rats and mice in the chicken feed: store it in a galvanized can with a tight lid, and take the feeder in at night "
     "or use a treadle feeder that opens only for a hen's weight. Sweep up spilled feed and scraps by dusk. Snap traps "
     "set inside a box or tube with a small hole so the hens can't reach them, checked daily; no poison near a flock "
     "(hens, cats and owls eat the poisoned rats). Collect eggs daily: rats take them too."),
)


BEES_FOUR = (
    # a twenty-eighth mixed sweep (2026-12-14): bee troubles said as they are
    # a forty-first mixed sweep, 2026-12-15: more bee troubles said as they are
    # a sixty-sixth mixed sweep, 2026-12-15: beekeeping said as it is
    (r"\b(?:comb|frames?)\b[^?]*\b(?:is |are |got )?cross[- ]?comb(?:ed)?\b|\bcross[- ]?comb\b",
     "Cross comb (comb built across frames instead of inside them): fix it early, before brood and honey are in"
     " it. Cut it out with a hive tool or knife and rubber-band the straight pieces into empty frames; the bees"
     " attach them in a week and chew the bands off. Keep frames pushed tight together (10 in a 10-frame box, "
     "or 9 evenly spaced), start with foundation or a starter strip in every frame, and level the hive side to "
     "side. Don't leave gaps or remove frames for long."),
    (r"\bbees\b[^?]*\b(?:bringing|carrying) (?:in |back )?(?:yellow|orange|white|gray|red|purple|blue)? ?pollen\b",
     "Bees bringing in pollen is a good sign: the queen is laying and they're feeding brood. Yellow loads come "
     "from dandelion, goldenrod, sunflower and many others; the color only hints at the plant. Lots of foragers"
     " with full baskets means a healthy, queenright hive. A hive bringing in none on a warm day while others "
     "are busy is worth checking for a queen."),
    (r"^(?![^?]*\b(?:too (?:runny|wet)|watery|water|moisture)\b)[^?]*\bhoney\b[^?]*\b(?:is|looks|seems|stays?) (?:so |very |really )?(?:runny|thin)\b",
     "Runny honey is often just how that honey is: fresh honey, warm honey, and nectars like acacia, tupelo and many "
     "spring honeys stay thin for a long time. It's only a worry if the frames weren't mostly capped when you took "
     "them, or it smells sour or foams: then it may be too wet and will ferment. A refractometer settles it (18% water"
     " or under is fine); a wet batch goes in the fridge or is dried with a dehumidifier."),
    (r"^(?![^?]*\b(?:sour|ferment\w*|foamy)\b)[^?]*\bhoney\b[^?]*\b(?:has|with|full of|got) (?:air |tiny |little |lots of )?bubbles\b",
     "Bubbles in fresh honey are air whipped in by extracting and straining: let the bucket sit a day or two in a warm"
     " room and they rise to the top as a white foam you skim off before bottling. Pour it down the side of the jar to"
     " add fewer. Foam that keeps coming, with a sour or yeasty smell, is fermentation instead: the honey was too wet."),
    (r"\b(?:hive|colony)\b[^?]*\b(?:is|seems|looks|getting|keeps getting) (?:so |very |really )?(?:weak|small|dwindling|tiny)\b|\b(?:hive|colony)\b[^?]*\b(?:isn'?t|is not|not) growing\b",
     "A weak hive: open it on a warm day and look for the cause. No eggs or young larvae: queen trouble (give a frame "
     "of eggs from a strong hive or a new queen). A mite count over about 3 per 100 bees: treat. Little stored honey "
     "or pollen: feed syrup and a pollen patty. Spotty or sunken, smelly brood: a disease to check. Then help it: "
     "reduce the entrance against robbers, take away empty boxes so it has less space to guard, and in late season "
     "combine it with another hive over newspaper rather than lose it over winter."),
    (r"\b(?:bees|colony|swarm)\b[^?]*\b(?:left|abandoned|absconded|moved out of|flew off from)\b[^?]*\b(?:hive|box)\b|\babscond\w*\b",
     "Bees that leave a hive with brood and honey still in it absconded: usually from mites, small hive beetles or wax"
     " moths overrunning it, too much disturbance, heat, or a new hive that never settled. If there's no brood and few"
     " dead bees it may have swarmed, or died out over time. Freeze the frames for two days (kills moth and beetle "
     "eggs), check them for the cause, and use the drawn comb for the next colony. A new swarm settles better with a "
     "frame of brood given to it."),
    (r"\bbees\b[^?]*\b(?:clustering|clustered|hanging|bunched) (?:outside|out front|on the front|on the outside)\b",
     "Bees clustering on the front of the hive: in hot weather it's bearding, bees cooling the hive (give shade, "
     "ventilation and water). In mild weather in spring a big cluster can mean a crowded hive about to swarm: look for"
     " queen cells along the bottoms of frames and add a box or split it. A cluster that's dying or crawling and can't"
     " fly is a different trouble: check for pesticide or mites."),
    (r"\b(?:bees|hive|colony)\b[^?]*\b(?:starving|starved|out of (?:food|honey|stores)|no (?:honey|stores|food) left)\b",
     "A starving hive needs food today. In warm weather, 1:1 sugar syrup in a feeder inside the hive. In cold weather,"
     " don't open it long: lay dry sugar (or a sugar brick or fondant) on newspaper over the top bars, right above the"
     " cluster. Never feed honey from another hive (it can carry disease) and never brown sugar. Heft the back of the "
     "hive each week until it's heavy again."),
    (r"\b(?:hive|supers?|brood box|deeps?)\b[^?]*\btoo heavy (?:to lift|to move|for me)\b",
     "A hive too heavy to lift is full of honey, which is good. Take it apart box by box instead: a full deep weighs "
     "70 to 90 pounds and a medium 50 to 60. Lift with your legs, use a hive lifting tool or a second person, and "
     "consider changing to medium or 8-frame boxes so no box is more than you can carry. To judge stores, tilt the "
     "back up an inch rather than lift it."),
    (r"\bbees\b[^?]*\b(?:in|inside) (?:my|our|the) (?:wall|walls|siding|roof|attic|soffit|chimney|house)\b",
     "Honeybees in a wall: don't spray them and don't seal the hole. Poison leaves comb and honey that melts, stains "
     "and draws pests, and sealed bees find another way in, sometimes into the house. Call a local beekeeping club or "
     "a bee removal service: they open the wall and take the comb and bees out alive (a cut-out), then you repair and "
     "seal it. Wasps or yellowjackets are different: those are a pest control call."),
    (r"\b(?:bees|hive|colony)\b[^?]*\b(?:aggressive|mean|angry|defensive|hot)\b(?![^?]*\b(?:weather|day|summer)\b)",
     "Bees turned aggressive: check the cause first: a hive that's queenless, being robbed, bothered by a skunk or "
     "bear at night, or a dearth (no nectar coming in) gets defensive. Work them on a warm, sunny midday with a lit "
     "smoker, slow and from the side, and in a full suit. A hive that stays hot for weeks can be requeened with a gentle "
     "queen. Keep people and animals away from the entrance meanwhile."),
    (r"\b(?:lots of |a pile of |many )?dead bees\b[^?]*\b(?:in front of|outside|at|by|below) (?:the |my )?(?:hive|entrance)\b",
     "Dead bees in front of the hive: a few every day is normal (old bees, and the undertakers carry them out). A pile "
     "after a cold snap in winter is the ones that died inside. Lots at once, twitching or with tongues out, in warm "
     "weather, is usually a pesticide kill: note what was sprayed nearby. Deformed wings point to mites; fighting at "
     "the entrance is robbing."),
    (r"\bbees\b[^?]*\b(?:aren'?t|won'?t|not|isn'?t) (?:drawing|building|making) (?:out )?(?:comb|wax|the foundation)\b",
     "Bees not drawing comb: they only make wax with a nectar flow on or syrup coming in, and enough young bees. Feed "
     "1:1 syrup, put the new frames between drawn ones in the brood box, and make sure plastic foundation is waxed "
     "(roll more beeswax on). Too much empty space too soon slows them: add boxes when 7 or 8 frames are in use."),
    (r"\bhoney\b[^?]*\b(?:isn'?t|aren'?t|not|never) (?:capped|getting capped|sealed)\b|\buncapped honey\b",
     "Honey not capped: the bees cap it once it's dried to about 18% water, so wait. Uncapped honey that drips when you "
     "shake the frame is too wet to harvest: it'll ferment. A frame 80% capped is usually fine; a refractometer tells "
     "for sure. In a dearth they sometimes never cap the last of it: leave it to them for winter."),
    (r"\b(?:the |my )?hive\b[^?]*\b(?:is |feels )?(?:too )?light\b(?![^?]*\b(?:bulb|on)\b)",
     "A light hive: heft the back of the box; light in fall or late winter means they may starve. Feed now: 2:1 syrup "
     "in fall while it's warm enough for them to take it (above about 50 F), fondant, a candy board or dry sugar on "
     "newspaper over the frames in cold weather. A full winter hive weighs about 80 to 100 lb in the north."),
    (r"\bqueen\b[^?]*\blaying (?:only )?drones\b|\bdrone[- ]laying (?:queen|hive)\b|\b(?:lots of|all) drone brood\b|\bbullet brood\b",
     "Only drones hatching (raised bullet-shaped cappings on worker cells): a failing queen out of sperm, or laying "
     "workers. Several eggs in a cell, on the cell walls: laying workers. Neat single eggs but all drone brood: the "
     "queen. Replace her with a new mated queen; laying workers are hard to requeen, so shake the bees out a distance "
     "from the hive or combine them with a queenright one."),
    (r"\bbees\b[^?]*\b(?:are )?(?:making|building|have|drawing) (?:queen cells|swarm cells|supersedure cells|queen cups)\b|\bqueen cells\b[^?]*\b(?:in|on) (?:the |my )?(?:hive|frames?)\b",
     "Queen cells: where they are tells you why. Along the bottom of the frames, many of them, in spring: swarm cells, "
     "so the hive is about to swarm: split it (move the old queen and a few frames to a new box) or add room. One to "
     "three in the middle of a frame: supersedure, replacing a failing queen: leave them. Empty queen cups are normal."),
    (r"\bbrood\b[^?]*\b(?:pattern )?(?:is )?(?:spotty|patchy|scattered)\b|\bspotty brood\b",
     "A spotty brood pattern: a failing or poorly mated queen, varroa (check mites now), inbreeding, a dearth, or a "
     "brood disease. Look at the cappings: sunken, greasy, holed and smelly cappings can be foulbrood, which must be "
     "reported; chalky white mummies are chalkbrood. A young queen's first week can look spotty and then fill in."),
    (r"\bframes?\b[^?]*\b(?:stuck|glued|won'?t come out)\b",
     "Frames stuck together: the bees glue everything with propolis. Pry with a hive tool at the ends of the top bars, "
     "loosen the frame next to the wall first and lift it out, then slide the rest apart. Scrape propolis and burr "
     "comb off the top bars and ledges each visit, and space frames evenly so they don't build between them."),
    (r"\bhoney\b[^?]*\b(?:too wet|too runny|too much (?:water|moisture)|watery|high moisture)\b",
     "Honey too wet (over about 18.5% water) will ferment. Before harvest leave the frames to be capped. Harvested "
     "already: set the buckets or frames in a small room with a dehumidifier and a fan for a few days, stirring, until "
     "a refractometer reads 18% or under. Or keep it in the fridge and use it first."),
    (r"\bbees\b[^?]*\b(?:aren'?t|won'?t|not|never) (?:using|going (?:up )?into|moving (?:up )?into|working) (?:the )?(?:super|supers|honey super|top box)\b",
     "Bees not moving into the super: no nectar flow (they store when it's on), a queen excluder they won't cross "
     "(take it off until they start), or bare foundation they won't draw. Bait them: move a frame of honey or drawn "
     "comb up into the super, or spray the foundation with syrup. Add a super when the box below is 7 to 8 frames full."),
    (r"\bbees\b[^?]*\b(?:flying in circles|hovering in front|swarming around the front|playing in front)\b",
     "Bees hovering and flying in circles in front of the hive, facing it, on a warm afternoon: orientation flights, "
     "young bees learning where home is. It's normal and healthy. Wild flying, fighting and bees wrestling at the "
     "entrance is robbing: reduce the entrance."),
    (r"\b(?:comb|wax)\b[^?]*\b(?:in|on|under) (?:the )?(?:lid|inner cover|top cover|roof)\b|\bburr comb\b|\bbrace comb\b",
     "Comb in the lid or between frames (burr comb): the bees fill any space bigger than about 3/8 in. Close the gap: "
     "an inner cover the right way up, the right number of frames pushed together, no missing frame. Scrape it off "
     "each visit and keep the wax, or give them a new super sooner: it means they need room."),
    (r"\bants?\b[^?]*\b(?:in|on|all over|into) (?:the |my )?(?:hive|beehive|bee hive)\b|\b(?:hive|beehive)\b[^?]*\bfull of ants\b",
     "Ants in a hive: a strong hive keeps them out of the brood, so they mostly live under the lid. Raise the hive on "
     "a stand with each leg in a can of oil or water, or a ring of cinnamon or diatomaceous earth round it, and keep "
     "grass off the stand. Never spray ant poison near the bees."),
    (r"\bbees\b[^?]*\b(?:are |keep )?fanning (?:at|by|in front of) (?:the )?(?:entrance|hive|front)\b",
     "Bees fanning at the entrance: on a hot day or a nectar flow, they're cooling the hive and drying honey, normal. "
     "Fanning with their rear ends up is them spreading the scent that calls others home, also normal (after a "
     "swarm moves in or a box is opened). Help in heat with shade and water close by."),
    (r"\bbees\b[^?]*\b(?:drinking|getting water) (?:from|in|at) (?:the |my |our |a |the neighbor'?s )?(?:pool|hot tub|birdbath|dog bowl|trough)\b",
     "Bees drinking from a pool or a neighbor's water: give them their own closer, before they learn the pool: a "
     "shallow pan or bucket with stones, sticks or corks to land on, ideally a little salty or smelly (they like it), "
     "set out early in spring. Once they've learned a source they keep using it, so start in the first warm week."),
    (r"\bhoney\b[^?]*\b(?:fermented|fermenting|foamy|smells? sour|tastes? sour|bubbling)\b",
     "Fermented honey (foamy, sour or yeasty smelling): it was too wet. It's not harmful, but it won't keep and tastes "
     "off. Use it for cooking or baking soon, turn it into mead, or feed it back to the bees only if it's from your "
     "own disease-free hives. Harvest only capped honey next time."),
    (r"\bbees\b[^?]*\bcrawling (?:on|in|around) (?:the )?(?:ground|grass)\b|\bbees\b[^?]*\bcan'?t fly\b|\bbees\b[^?]*\b(?:k-?wing|deformed wings)\b",
     "Bees crawling on the ground, unable to fly: often viruses carried by varroa (deformed wings, shaking, hairless "
     "black bees), nosema (dysentery spotting on the front), tracheal mites (wings held out like a K), a pesticide, or "
     "old bees chilled. Do a mite check now and treat if high; send a sample to your state's bee lab if it's many."),
    (r"\b(?:hive|beehive)\b[^?]*\b(?:got |was |has been )?(?:knocked over|tipped over|fell over|blown over|knocked down)\b",
     "A hive knocked over: suit up, smoke, and put it back together right away, box by box, frames upright in the same "
     "order, then close it. The bees will go back in. Look for the queen or eggs a week later. Bears knock hives over "
     "and come back: an electric fence. Strap hives down against wind."),
    (r"\bbees\b[^?]*\b(?:aren'?t|not|won'?t|stopped) flying\b|\bno bees (?:flying|coming out)\b",
     "Bees not flying: below about 50 to 55 F, in rain or wind, they stay in, which is normal. On a warm, still day "
     "with nothing coming out, lift the lid and look: a dead or starved colony, or one that absconded. Put your ear to "
     "the side in winter: a hum means they're alive."),
    (r"\bchalk ?brood\b|\bchalky (?:white )?(?:mummies|larvae|bodies)\b",
     "Chalkbrood: a fungus that turns larvae into chalky white or gray mummies, often seen on the landing board. It's "
     "worst in cool, damp springs and weak hives, and rarely kills a colony. Give them ventilation and sun, keep it "
     "strong, replace old dark comb, and requeen if it keeps coming back: hygienic queens clean it out."),
    (r"\bwhat(?:'s| is) (?:the )?brood\b|\bbrood\b[^?]*\bmean\b",
     "Brood is the young bees: eggs (like tiny grains of rice standing in the cells), larvae (white curled grubs in "
     "milky food) and pupae under tan wax caps. A good brood pattern is solid, with few empty cells; spotty brood, "
     "sunken or greasy caps, or a bad smell can mean a failing queen or disease."),
    (r"\b(?:tell|know)\b[^?]*\bdrones?\b[^?]*\bworkers?\b|\bdrones? (?:vs\.?|or|and) workers?\b|\bwhat(?:'s| is| are) (?:a )?drones?\b",
     "Drones and workers: drones are the males, stockier with huge eyes that meet at the top of the head and a blunt "
     "rear; they have no stinger and do no work but mating. Workers are the smaller females that do everything else. "
     "Drone brood has bullet-shaped, domed caps that stick up above the flat worker caps."),
    (r"\b(?:can|how (?:do|can|should))\b[^?]*\bsell\w*\b[^?]*\bhoney\b|\bselling honey\b",
     "Selling honey: in many places a small beekeeper can sell honey from home or at a market under simple rules, but "
     "they depend on where you live, so check your local food authority (in the US, your state's cottage food or "
     "agriculture department). A label usually needs the word honey, the net weight, and your name and address. Use "
     "clean food-grade jars, keep it under 18.6% moisture so it doesn't ferment, and never sell honey from hives "
     "treated with a product the label says not to use with supers on."),
)


BEES_TWO = (
    # a third round (a beekeeping sweep, 2026-12-13: these went to the model): ordering bees, what an inspection
    # looks for, capped brood, the syrup's ratio, extracting honey, a bee smoker's fuel and the gear to wear
    (r"\b(?:when|where)\b[^?]*\b(?:order|buy|get)\b[^?]*\bbees\b|\border\w*\b[^?]*\b(?:package|nuc)\w*\b",
     "Ordering bees: order packages or nucs in winter, often December to February, for pickup in April or May; good "
     "local suppliers sell out early. Local nucs or bees from a nearby beekeeper are usually best adapted to your "
     "area. Have the hive built, painted and in place before they arrive."),
    (r"\b(?:look|check)\w*\b[^?]*\bfor\b[^?]*\b(?:hive )?inspection\b|\binspection\b[^?]*\blook\w* for\b|\bwhat\b[^?]*\blook for\b[^?]*\bhive\b",
     "A hive inspection looks for: eggs (one standing in the bottom of each cell means a queen laid in the last 3 "
     "days), larvae and capped brood in a solid pattern, enough honey and pollen stored, room to grow (add a box at "
     "about 7 of 10 frames full), queen cells along the bottom (swarm plans), and anything wrong: spotty brood, sunken "
     "or greasy caps, mites on bees, beetles, wax moth webbing. Note it each time, and close up within about 15 to 20 "
     "minutes."),
    (r"\bcapped brood\b|\bbrood\b[^?]*\blook\w* like\b",
     "Capped brood: tan or light brown wax caps, slightly domed, over cells in a solid patch in the middle of the frame, "
     "ringed by uncapped larvae, then pollen and honey at the edges. Worker brood is flat-domed; drone brood stands up "
     "like bullets, often along the bottom. Sunken, greasy or holed caps and a very spotty pattern mean disease or a "
     "failing queen: look closer, and ask the local bee inspector."),
    (r"\bratio of (?:sugar )?syrup\b",
     "Sugar syrup for bees: 1:1 (sugar to water, by weight or volume) in spring to build up and draw comb, like a nectar "
     "flow; 2:1 in fall to store for winter. Plain white sugar dissolved in hot water, cooled before feeding; never "
     "brown sugar, molasses or honey from another hive. In cold weather, fondant or dry sugar instead."),
    (r"^(?![^?]*\bwithout\b)(?:[^?]*\bextract\w*\b[^?]*\bhoney\b|[^?]*\bhoney\b[^?]*\bextract\w*\b)",
     "Extracting honey: capped frames off the hive (a fume board or bee escape clears the bees), indoors where bees "
     "can't reach. Slice the caps off with an uncapping knife or fork over a tub, put the frames in the extractor, spin "
     "slowly then faster, flip them and spin the other side. Strain through a double sieve into a bucket with a gate, "
     "let it settle a day, then bottle. Give the wet frames back to the bees to clean. Clubs often lend an extractor."),
    (r"\b(?:burn|fuel)\b[^?]*\b(?:bee smoker|smoker\b[^?]*\b(?:bees|hive))\b|\bbee smoker\b[^?]*\b(?:burn|fuel)\b",
     "Bee smoker fuel: anything that smolders cool: dry pine needles, burlap (untreated), wood shavings, cotton rags, "
     "dried grass or pellet fuel made for smokers. Light a little paper at the bottom, add fuel, puff till it smokes "
     "cool white, pack more on top. Never synthetics, treated wood or anything with chemicals: it harms the bees."),
    (r"\b(?:protective )?(?:gear|suit|clothing|veil)\b[^?]*\bbees?\b|\bbee ?(?:suit|veil|gloves)\b|\bbees?\b[^?]*\b(?:protective )?(?:gear|suit)\b",
     "Beekeeping gear: a veil at the least (a hooded jacket or a full suit is easier for a beginner), gloves (leather "
     "or nitrile; many go bare-handed later), light-colored clothes, long pants tucked into boots or socks, and a hive "
     "tool and smoker. Bees go for dark, fuzzy things and the face. If anyone in the house is allergic to stings, an "
     "epinephrine auto-injector nearby."),
    (r"\b(?:tell|know|check)\b[^?]*\bhoney\b[^?]*\bcapped\b|\bcapped honey\b|\bcapp(?:ed|ing)\b[^?]*\bframes?\b",
     "Capped honey: the bees seal each cell with a white or pale wax cap once its honey is dry enough. A frame is "
     "ready when it's at least 80 to 90% capped. Shake test for one less capped: hold it flat over the hive and give "
     "it a sharp shake; if nectar sprinkles out, it's too wet to take. A refractometer reads it for sure (ask "
     "\"what's honey's moisture?\")."),
    (r"\b(?:moisture|water)\b[^?]*\bhoney\b|\bhoney\b[^?]*\b(?:moisture|water content|refractometer)\b",
     "Honey's moisture: 18.6% or less keeps without fermenting (17 to 18% is ideal); over 19% it can ferment in the "
     "jar. A honey refractometer, about $20 to $40, reads it from a drop. Wet honey can be dried a little in a closed "
     "room with a dehumidifier before bottling, or kept in the freezer, or made into mead."),
    (r"\bbottl\w*\b[^?]*\bhoney\b|\bhoney\b[^?]*\b(?:jars?|bottl\w*)\b",
     "Bottling honey: strain it through a double sieve or nylon cloth into a food-grade bucket with a honey gate, let "
     "it sit covered 1 to 2 days so the bubbles and wax bits rise, skim, then fill clean, dry jars from the gate. Keep "
     "it warm (about 80 to 90 F) for easy flow, never over about 110 F. Label it with your name and address and the "
     "net weight if you sell it (check your state's rules); honey isn't for babies under a year."),
    (r"\bcreamed honey\b|\bwhipped honey\b|\bspun honey\b",
     "Creamed honey: liquid honey warmed to about 100 F to melt any crystals, cooled, then mixed with about 10% "
     "finely crystallized honey (a jar of store creamed honey as the seed), stirred well without whipping in air, "
     "jarred, and kept at about 57 F (a cool basement or a wine fridge) for 1 to 2 weeks until it sets smooth and "
     "spreadable."),
    (r"\bhow (?:do|should|can) (?:i|we|you) (?:inspect|check|go through|open)\b[^?]*\b(?:hives?|bees|colon(?:y|ies))\b|"
     r"\bhive inspection\b[^?]*\bhow\b",
     "Inspecting a hive: a warm, calm day mid-morning to afternoon while foragers are out, veil on, a little cool "
     "smoke at the entrance and under the lid, wait a minute. Work from the side, not in front. Lift out the outer "
     "frame first, then work through gently, holding each over the box. Look for: eggs (a queen in the last 3 days), "
     "brood in a solid pattern, stores of honey and pollen, room to grow, queen cells, and signs of disease or mites. "
     "Keep it under 15 to 20 minutes and put the frames back in order."),
    (r"\blaying workers?\b|\b(?:multiple|several|many) eggs (?:in|per) (?:a )?cell\b|\beggs on the (?:sides?|walls?)\b",
     "A laying worker: a hive queenless for weeks lets some workers lay eggs, unfertilized, so they hatch only drones. "
     "Signs: several eggs in a cell, eggs on the cell sides, and bumpy drone brood in worker cells. A new queen is "
     "usually rejected. Fixes: shake all the bees out on the ground 100 yards away (the layers can't find the way "
     "back) and give the box a frame of open brood each week, or combine it with a queenright hive."),
    (r"\b(?:ready|about|going|getting ready|preparing|signs?)\b[^?]*\bswarm\w*\b|\bswarm cells?\b",
     "Signs a hive will swarm: queen cells along the bottom edges of frames (swarm cells; ones in the middle of a "
     "frame are usually supersedure), a crowded hive with every frame full, the queen slimmed and laying less, and "
     "bees hanging out the front in good weather. Spring to early summer is the time. Act before the cells are capped: "
     "split the hive (ask \"how do I prevent swarming?\"), give them room, and check every 7 days."),
    (r"\bwax moths?\b",
     "Wax moths: their larvae tunnel through comb with webbing, mostly in weak hives and stored comb. A strong hive "
     "guards its own, so keep colonies strong and the boxes matched to their size. Store drawn comb frozen 48 hours "
     "first, then airtight, or in the open air and light, which they avoid; paradichlorobenzene (moth crystals, never "
     "naphthalene) is the only chemical labeled for stored comb, aired out well before use. Bt (B401, Certan) "
     "sprayed on comb also works."),
    (r"\bfondant\b|\bsugar (?:bricks?|cakes?|boards?)\b|\bcandy boards?\b|\bmountain camp\b|\bfeed\w*\b[^?]*\bbees?\b[^?]*\b(?:in|over|during|through) "
     r"(?:the )?winter\b|\bbees?\b[^?]*\b(?:be )?fed\b[^?]*\b(?:in|over|during|through) (?:the )?winter\b",  # "need to be fed": sweep 455
     "Syrup is for spring and fall: below about 50 F bees can't take it or dry it. In winter, fondant or a sugar brick "
     "is the emergency food for bees, laid on the top bars over the cluster when stores "
     "run low: not a replacement for leaving honey. A sugar brick: 4 lb sugar, about 1/2 cup water and a spoon of "
     "vinegar mixed like wet sand, pressed into a pan and dried. Or bakers' fondant, or dry sugar on newspaper "
     "(mountain camp). Check by hefting the back of the hive from late winter."),
    (r"\bhow many (?:honey )?supers\b|\bwhen (?:do|should|can) (?:i|we) (?:add|put)\b[^?]*\bsupers?\b|\b(?:honey )?supers? (?:is|are) (?:full|filled|capped)\b",
     "Supers: a strong hive in a good flow fills 2 to 3 medium supers; a first-year hive usually none to one. Add one "
     "when the boxes below are about 7 of 10 frames drawn and full, and another when that one is 7 of 10 full, "
     "\"top-supering\" each new one above. Take them off at the flow's end, leaving the winter's stores."),
    (r"\bqueen excluders?\b",
     "A queen excluder is a grid between the brood boxes and the honey supers that workers fit through but the queen "
     "doesn't, so no brood is laid in the honey frames. Some keepers use one, others don't (bees can be slow to cross "
     "it). Put it on only once the supers go on, and take it off for winter, or the queen can be stuck below while "
     "the cluster moves up."),
    (r"\brobb(?:ing|ed|ers?)\b",
     "Robbing: bees from other hives fighting at the entrance, tearing at cappings, wax bits on the landing board, "
     "loud frantic flying. It's worst in a dearth (late summer). Stop it fast: reduce the entrance to a bee's width or "
     "two, put a robbing screen on, close any cracks, don't spill syrup or honey near the hives, feed only inside, and "
     "keep inspections short. A wet sheet over the hive for a day can stop a bad bout."),
    (r"\b(?:get|got|been|was|i'?m) stung\b|\bbee stings?\b|\bstung by (?:a )?bees?\b|\bbees? stung (?:me|us)\b",
     "A bee sting: scrape the stinger out quickly with a fingernail or card, wash it, and a cold pack; swelling of 2 "
     "to 3 days around it is normal, and an antihistamine eases the itch. Trouble breathing, swelling of the face, "
     "lips or throat, hives all over, dizziness or vomiting is anaphylaxis, an emergency: use an epinephrine "
     "auto-injector if they have one and call your emergency number now. Many stings at once need a doctor too."),
    (r"\bcombin\w*\b[^?]*\b(?:hives?|colon(?:y|ies))\b|\bnewspaper method\b",
     "Combining two hives (the newspaper method): find and remove the weaker or poorer queen first. Put the queenright "
     "hive on the bottom, lay a single sheet of newspaper over its top box with a few small slits, and set the other "
     "hive's boxes on top. In a few days they chew through and mix calmly. Check a week later for eggs. Combine "
     "only healthy colonies, and in fall rather than late."),
    (r"\bwhere\b[^?]*\b(?:put|place|site|locate)\b[^?]*\b(?:bee ?hives?|hives|bees)\b|\b(?:bee ?hive|hive) (?:site|location|placement)\b",
     "Siting a beehive: morning sun (afternoon shade in hot places), out of the wind with a hedge or fence behind, "
     "level side to side and tipped slightly forward to drain, on a stand 16 to 18 inches up. Water close by, the "
     "entrance facing away from paths, doors, and the neighbors, and a 6 ft barrier in front sends their flight up "
     "over people. Not in a low frost pocket. Check local rules on hives and distances."),
    (r"\bbee (?:waterers?|water(?:ing)?|water source)\b|\bwater\b[^?]*\bfor (?:my |the )?bees\b",
     "A bee waterer: a shallow pan or birdbath filled with stones, corks, marbles or floating wood so bees can land and "
     "drink without drowning, or a bucket with a floating board. Set it within about 50 to 100 ft of the hive before "
     "they find the neighbors' pool or tap, and keep it filled: they need it most on hot days. A little salt or "
     "chlorine scent often draws them."),
)


GOATS_FOUR = (  # a hundred-and-thirty-eighth mixed day (2026-12-17): goats said as they are that no row had; last
    (r"\b(?:goats?|sheep|does?|bucks?|ewes?)\b[^?]*\b(?:scratch\w*|itch\w*|rubbing (?:on|against)|biting (?:at )?themselves)\b",
     "Goats or sheep scratching a lot: lice are the usual cause in winter (part the hair along the back and neck in "
     "good light: tiny gray or tan bugs, white nits on the hairs). A pour-on or a powder made for goats or sheep "
     "treats them, repeated in 2 weeks for the hatch, the whole herd at once. Crusty, hairless patches around the "
     "ears, face or legs are mites (mange): that needs the vet's treatment. Also check for low copper or zinc, which "
     "shows as a rough, faded coat."),
    (r"\b(?:goats?|sheep)\b[^?]*\b(?:won'?t|don'?t|refuse to|aren'?t|stopped) (?:eat\w*|touch\w*)(?: (?:the|their|any|this|new))? hay\b",
     "Goats turning up their noses at hay: they're picky and won't eat hay that's been on the ground, stepped on or "
     "breathed on, so feed it in a rack off the ground, a little at a time. Smell it: musty or dusty hay, or mold, "
     "they rightly refuse (and it can make them sick). Coarse, stemmy hay gets picked over; a leafier cutting or some "
     "alfalfa mixed in helps. A goat refusing everything, not just hay, is sick: take its temperature."),
    (r"\bgoat kids\b[^?]*\b(?:butt\w*|head ?butt\w*|fight\w*|ramming)\b|\bkids\b[^?]*\bbutt\w* (?:each other|heads)\b[^?]*\b(?:goats?|"
     r"pen|barn)\b",
     "Goat kids butting each other is normal play and how they sort out who's boss; it's rarely a problem among "
     "kids. Step in only if one is being kept from food or water or is hurt, or if a bigger goat is hammering a "
     "small one: then give it its own space at feeding. Don't play pushing games with them yourself, especially "
     "bucklings: it teaches them to butt people, which is dangerous once they're grown."),
    (r"\b(?:goats?|sheep)\b[^?]*\b(?:ate|eaten|got into|eating)\b[^?]*\broses?\b",
     "Roses aren't poisonous to goats; they love them, thorns and all, so expect the bushes to suffer more than the "
     "goat. Plants that do poison goats include azaleas and rhododendrons, mountain laurel, yew, cherry leaves gone "
     "wilted, oleander, and nightshades. Ate one of those, or something you're unsure of: call your vet now."),
    (r"\b(?:goats?|sheep)\b[^?]*\b(?:runny|snotty|drippy) nose\b|\bnasal discharge\b",
     "A goat with a runny nose: clear and thin, with a normal temperature (101.5 to 103.5 F) and eating well, is often "
     "dust, a cold snap or an irritation: watch it and keep the barn aired but not drafty. Thick, yellow or green "
     "snot, a fever, a cough, fast breathing or going off feed is pneumonia: call your vet, since it moves fast. "
     "Snot with sneezing and head shaking in summer can be nasal bots."),
    (r"\b(?:goats?|sheep|does?|ewes?)\b[^?]*\b(?:losing weight|lost weight|getting (?:thin|skinny)|is thin|is skinny|bony)\b",
     "A goat losing weight, the usual causes in order: worms (check the eyelids' color with FAMACHA and do a fecal: "
     "barber pole is the big one), not enough feed or being pushed off it by the others, teeth (an older goat that "
     "drops wads of cud), and a heavy milker or a doe nursing twins. A thin goat that's eating well and wormed may "
     "have Johne's or CL: your vet can test for both."),
)


HORSES_THREE = (  # a hundred-and-forty-second mixed day (2026-12-17): horses said as they are; the wood chewing row
    # is checked ahead of the horse fencing row, the rest last, so older answers stand
    (r"\b(?:horses?|mares?|geldings?|ponies|pony|donkeys?|mules?)\b[^?]*\b(?:chew\w*|eat\w*|gnaw\w*)\b[^?]*\b(?:fence|fences|boards?|wood|stall|barn|trees?|bark)\b",
     "A horse chewing wood is most often boredom or too little forage: horses are built to graze 15 to 17 hours a "
     "day. More hay (a slow feeder net stretches it out), more turnout and a buddy help most. A salt and mineral "
     "block rules out a craving. Then protect the wood: a hot wire along the top board, metal caps on edges, or a "
     "bitter anti-chew paint. Chewing bark off trees in winter is the same hunger; wrap the trunks. Different from "
     "cribbing, where he grabs and sucks air."),
    (r"\b(?:horses?|mares?|geldings?|ponies|pony|donkeys?|mules?)\b[^?]*\b(?:kicks?|kicking|pulls? away|won'?t (?:give|lift|pick up))\b[^?]*\b(?:feet|foot|hooves|hoof|legs?)\b",
     "A horse that kicks or pulls away when you pick up his feet: stand at his shoulder facing his tail, never "
     "behind, run your hand down the leg and lean on him to shift his weight off it. Ask, and set the foot down "
     "yourself before he snatches it, a little longer each day; praise and release when he gives it. Hold hind "
     "feet low and close to his body, not out to the side. If one leg is worse, or it's new, look for pain: an "
     "abscess, sore joints or his back."),
    (r"\b(?:horses?|mares?|geldings?|ponies|pony|donkeys?|mules?)\b[^?]*\b(?:runny|weepy|watery|teary|cloudy|swollen|goopy|crusty) eyes?\b|\b(?:horses?|mares?|geldings?|ponies|pony|donkeys?|mules?)\b[^?]*\beyes? (?:is |are )?(?:running|watering|weeping|cloudy|swollen|shut|half shut)\b",
     "A horse with a runny eye: clear, watery tears with the eye wide open are usually dust, flies or wind: wipe "
     "it with a clean damp cloth and put on a fly mask. Call your vet the same day if the eye is held shut or "
     "squinting, cloudy or blue, swollen, or the discharge is thick or yellow: an eye ulcer can go bad within a day, "
     "and never put an ointment with a steroid in it without the vet looking first."),
    (r"\b(?:horses?|mares?|geldings?|ponies|pony|donkeys?|mules?)\b[^?]*\b(?:swollen|puffy|stocked up|stocking up|fat|filled) (?:legs?|hind legs|ankles|fetlocks)\b|\b(?:horses?|mares?|geldings?|ponies|pony|donkeys?|mules?)\b[^?]*\blegs? (?:are |is )?(?:swollen|puffy|stocked up|filled)\b",
     "Swollen lower legs on both hind legs, cold and not sore, that go down with exercise: stocking up, fluid "
     "pooling from standing in a stall. More turnout, hand walking, and standing wraps overnight help. One leg "
     "swollen, hot or sore, or with a cut or lameness: infection (cellulitis) or an injury, so call your vet "
     "today. Swelling with a fever or off feed: call the vet."),
    (r"\b(?:horses?|mares?|geldings?|ponies|pony|donkeys?|mules?)\b[^?]*\bsweat\w*\b[^?]*\b(?:winter|cold|blanket|under (?:the|his|her) blanket)\b",
     "A horse sweating in winter: too warm under a blanket (switch to a lighter one, or none: a healthy horse with "
     "a winter coat and hay is fine to well below freezing) or a thick coat after work (cool him out walking, and "
     "consider a trace clip if you ride hard). Sweating with no reason, at rest, can be pain (colic) or "
     "Cushing's (a long, curly coat that won't shed): call your vet."),
    (r"\b(?:horses?|mares?|geldings?|ponies|pony|donkeys?|mules?)\b[^?]*\b(?:won'?t|isn'?t|doesn'?t|not) drink\w*\b[^?]*\b(?:winter|cold|enough)\b|"
     r"\b(?:warm|heated|hot) water\b[^?]*\b(?:horses?|ponies|pony)\b|\b(?:horses?|ponies|pony)\b[^?]*\b(?:warm|heated) water\b",  # enough: sweep 395; warm water: 433
     "A horse not drinking in winter risks impaction colic. Horses drink far less when water is icy: keep it 45 to "
     "65 F with a tank heater or heated bucket, break ice twice a day, and add 1 to 2 tablespoons of salt to his "
     "feed (or soak his feed in warm water). He needs about 10 gallons a day. Check his manure: small, dry balls "
     "mean he's short; no manure, pawing or rolling: call your vet now."),
    (r"\b(?:horses?|mares?|geldings?|ponies|pony|donkeys?|mules?)\b[^?]*\b(?:too fat|overweight|obese|getting fat|cresty neck|fat pads)\b",
     "A horse that's too fat: feed hay by weight, about 1.5% of his ideal weight a day (15 lb for a 1,000 lb "
     "horse), in a slow-feeder net, cut out grain (a ration balancer covers vitamins and minerals), and a grazing "
     "muzzle on rich grass, mostly in spring. Ride or work him more. A cresty neck or fat pads put him at risk of "
     "laminitis, so ask your vet about testing for insulin resistance."),
    (r"\b(?:horses?|mares?|geldings?|ponies|pony|donkeys?|mules?)\b[^?]*\b(?:hay belly|pot ?belly|big belly)\b",
     "A hay belly (a big, round gut, often with ribs or hip bones showing and a thin topline) isn't fat: it's a "
     "lot of poor, stemmy hay that's hard to digest, worms, or too little protein. Do a fecal egg count and worm by "
     "it, feed better hay (leafy, fine stems), add a ration balancer or a little alfalfa for protein, and have his "
     "teeth checked. The belly shrinks as his topline fills back in over a couple of months."),
    (r"\b(?:horses?|mares?|geldings?|ponies|pony|donkeys?|mules?)(?:'s)? (?:has|have|is covered in|are covered in|is bothered by|face (?:is|has))[^?]*\b(?:flies|gnats)\b|\b(?:flies|gnats) (?:on|around|all over|bothering) (?:the|my|our|his|her) (?:horses?|mares?|geldings?|ponies|pony|donkeys?|mules?)",
     "Flies on a horse's face: a fly mask (with ear covers for gnats) during the day, a wipe-on fly repellent around "
     "the eyes (never sprayed at the face), and fly predators or traps around the barn. Clean stalls and manure "
     "piles at least twice a week, since that's where they breed. Fans in the stalls keep them off. Watch for eyes "
     "running or swollen."),
    (r"\b(?:horses?|mares?|geldings?|ponies|pony|donkeys?|mules?) (?:has|have|is covered in|picked up|got) (?:a |some )?ticks?\b|\bticks? (?:on|all over) (?:the|my|our) (?:horses?|mares?|geldings?|ponies|pony|donkeys?|mules?)",
     "Ticks on a horse: check the mane, tail head, under the jaw, chest, belly and between the hind legs after "
     "pasture. Pull each one straight out with tweezers or a tick tool close to the skin, and wipe the spot. A "
     "permethrin spray made for horses helps in tick season; mow the edges and keep them out of brush. Fever, "
     "stiffness or lameness after ticks: ask your vet about Lyme or anaplasma."),
)


def _rabbit(start: str) -> str:
    """The `RABBITS` answer that starts with `start`: one answer said two ways stays one answer (sweep 143)."""
    return next(answer for _, answer in RABBITS if isinstance(answer, str) and answer.startswith(start))


RABBITS_THREE = (  # a hundred-and-forty-third mixed day (2026-12-17): rabbits said as they are, last of the herd's
    (r"\bkits?\b[^?]*\b(?:swollen|crusty|sealed|bulging|pus) eyes?\b|\bkits?\b[^?]*\beyes? (?:are )?(?:swollen|crusty|sealed|bulging)\b",
     "Kits with swollen eyes before they open (about 10 days old) have nest box eye: an infection behind the "
     "sealed lids, from a dirty or damp nest. Bathe the eyes with warm water on a cotton ball until the lids open, "
     "gently wipe out the pus, and put in an eye ointment your vet gives you. Clean the nest box with fresh dry "
     "bedding. Caught early, the eyes heal."),
    (r"\b(?:rabbits?|rabbit's|bunn(?:y|ies)|bunny's)\b[^?]*\bmites?\b[^?]*\bears?\b",
     _rabbit("Ear mites in rabbits")),
    (r"\b(?:rabbits?|rabbit's|bunn(?:y|ies)|bunny's)\b[^?]*\bsneez\w*\b",
     "A rabbit sneezing now and then is usually dust: dusty hay or bedding, or ammonia from a dirty tray or cage. "
     "Shake hay outside, switch to dust-free bedding, and clean more often. Sneezing with white or yellow snot, "
     "matted front paws from wiping the nose, or noisy breathing is snuffles (Pasteurella): separate it from the "
     "others and see a vet for antibiotics. Not eating as well: a vet today."),
    (r"\b(?:does?|rabbits?)\b[^?]*\b(?:didn'?t|did not|won'?t|hasn'?t|has not|never) (?:make|made|build|built|pull|pulled)\b[^?]*\b(?:a )?(?:nest|fur)\b",
     "A doe that hasn't made a nest: most build it in the last day or two, some only after the kits come, so it's "
     "not late until she kindles. Put the nest box in at day 27 or 28 with clean straw or hay. If she kindles on "
     "the wire, gather the kits into the box quickly, pull a little fur from her belly and dewlap yourself to line "
     "it, and keep the box where she can reach it. First-time does often get it right the second time."),
    (r"\bkits?\b[^?]*\b(?:out of|outside|left|fell out of|pulled out of) (?:the |their |her )?(?:nest|nest ?box|box)\b",
     "Kits out of the nest: under about 2 weeks old, warm them first if they're cold (against your skin or over a "
     "warm water bottle), then put them back in the box under the fur. A kit dragged out still latched on a teat "
     "is common: just put it back. If it keeps happening, the box may be too shallow or the doe too jumpy. From "
     "about 2 to 3 weeks, when their eyes are open, coming out to explore is normal."),
    (r"\b(?:rabbits?|rabbit's|bunn(?:y|ies)|bunny's)\b[^?]*\b(?:chew\w*|bit\w*|gnaw\w*)\b[^?]*\b(?:cage|bars|wire|hutch)\b",
     "A rabbit chewing the cage bars is bored or wants out, or is telling you it's feeding time. Give it more room "
     "and time out of the cage, unlimited hay, and things it's allowed to chew: untreated apple, willow or pine "
     "wood, cardboard boxes, a wicker basket. Wood hutches it chews into need wire on the edges."),
    (r"\b(?:rabbits?|rabbit's|bunn(?:y|ies)|bunny's)\b[^?]*\b(?:too fat|fat|overweight|obese|getting fat)\b",
     "A fat rabbit: cut pellets to about 1/4 cup per 5 lb of body weight a day (meat breeds on full feed are the "
     "exception), unlimited grass hay, greens, and no treats like fruit, bread or crackers. More room to run. A fat "
     "doe breeds and kindles poorly, and a fat rabbit can't clean itself, which brings flystrike."),
    (r"\b(?:rabbits?|rabbit's|bunn(?:y|ies)|bunny's)\b[^?]*\bthump\w*\b",
     "Thumping is a rabbit's alarm: it heard, smelled or saw something it thinks is a danger (a dog, a cat, a hawk, "
     "a predator at night, a loud noise) or it's annoyed. Look around the hutch for what's scaring it, especially at "
     "night; a predator around the cages is worth fixing. Thumping a lot with no cause can be a bored rabbit."),
    (r"\b(?:rabbits?|rabbit's|bunn(?:y|ies)|bunny's)(?: cage| hutch| pen)?\b[^?]*\b(?:smells?|stinks?|reeks?)\b[^?]*\bammonia\b|\bammonia\b[^?]*\b(?:rabbits?|rabbit's|bunn(?:y|ies)|bunny's)",
     "An ammonia smell in a rabbitry is their urine building up, and it causes snuffles and sore eyes. Clean the "
     "trays or the litter under the cages every few days, and use absorbent bedding (pine pellets, straw) or a "
     "layer of lime or zeolite under the cages. More airflow helps a lot. Wire floors over a pit: rake it and add "
     "dry bedding."),
    (r"\b(?:rabbits?|rabbit's|bunn(?:y|ies)|bunny's)\b[^?]*\b(?:won'?t|isn'?t|doesn'?t|not|stopped) (?:eat\w*) (?:her |his |its |the )?(?:pellets|feed)\b",
     "A rabbit that won't eat its pellets but eats hay and greens: check the pellets are fresh (stale or musty ones "
     "get refused; buy them within 3 months of milling), and switch brands slowly over a week. Check its teeth too, "
     "since sore teeth make hard food hard. A rabbit not eating anything, or not pooping for 12 hours, is an "
     "emergency: a vet today."),
    (r"\b(?:rabbits?|rabbit's|bunn(?:y|ies)|bunny's)\b[^?]*\bpull\w* (?:her |his |its )?(?:own )?fur\b",
     "A doe pulling her fur out is usually building a nest: she's pregnant (or thinks she is, a false pregnancy "
     "about 17 days after a mating or a mount). Give her a nest box with straw. Pulling or chewing fur with bald "
     "patches and no litter coming: boredom, too little fiber (more hay) or mites, and a vet if the skin is sore."),
    (r"\b(?:rabbits?|rabbit's|bunn(?:y|ies)|bunny's)\b[^?]*\bdrink\w* (?:a lot|so much|too much|more)\b",
     "A rabbit drinking more than usual: in hot weather or on dry pellets and hay that's normal (a rabbit drinks "
     "about as much as a small dog). A nursing doe drinks far more. Drinking a lot with peeing more, losing weight "
     "or not eating well can be kidney trouble or diabetes: a vet."),
)


def _pig(start: str) -> str:
    """The `PIGS_TWO` answer that starts with `start`: one answer said two ways stays one answer (sweep 144)."""
    return next(answer for _, answer in PIGS_TWO if isinstance(answer, str) and answer.startswith(start))


PIGS_THREE = (  # a hundred-and-forty-fourth mixed day (2026-12-17): pigs said as they are, last of the herd's
    (r"\b(?:pigs?|pig's|pigs'|hogs?|sows?|gilts?|boars?|barrows?|feeder pigs?)\b[^?]*\b(?:aren'?t|are not|isn'?t|is not|not|won'?t) (?:gaining|putting on|growing)\b",
     _pig("A pig losing weight or not growing")),
    (r"\b(?:pigs?|pig's|pigs'|hogs?|sows?|gilts?|boars?|barrows?|feeder pigs?)\b[^?]*\bwater\w*\b[^?]*\b(?:froze|frozen|freez\w*|iced? (?:up|over))\b",
     "Pigs' water frozen: they need it twice a day at least, more on dry feed, and a pig short of water can get salt "
     "poisoning (wobbling, blind, seizures). Break the ice morning and evening, or use a heated waterer or a "
     "tank heater with its cord out of reach (pigs chew cords). A rubber pan tipped and stamped on sheds ice. "
     "Nipple waterers freeze first: run heat tape on the line or switch to a heated bowl for winter."),
    (r"\b(?:pigs?|pig's|pigs'|hogs?|sows?|gilts?|boars?|barrows?|feeder pigs?)\b[^?]*\b(?:chew\w*|bit\w*|nibbl\w*) (?:on )?(?:each other'?s|their|the other'?s?) ears?\b|\bear (?:biting|chewing)\b[^?]*\b(?:pigs?|pig's|pigs'|hogs?|sows?|gilts?|boars?|barrows?|feeder pigs?)\b",
     "Pigs biting ears: the same causes as tail biting: boredom, crowding, too little feed or water space, heat, or "
     "a missing nutrient (salt and protein most often). Separate a pig with a bleeding ear (blood draws the others) "
     "and spray the wound with a purple wound spray. Give them more room, something to root and chew (straw, a "
     "ball, a log, a pile of dirt), and check the feed and water space."),
    (r"\b(?:pigs?|pig's|pigs'|hogs?|sows?|gilts?|boars?|barrows?|feeder pigs?)(?: pen| lot| yard)?\b[^?]*\b(?:mud pit|all mud|a mud hole|muddy mess|knee deep in mud)\b|\bpig ?pen\b[^?]*\bmud\w*\b",
     "A pig pen turned to mud: give them a dry place to lie (a shed with a raised floor or deep straw) and let them "
     "have one wallow on purpose, away from the feeder and waterer. Move the waterer often or put it on a pad of "
     "gravel or a pallet, since spilled water makes most of the mud. Slope or ditch water around the pen, and "
     "rotate to fresh ground if you can: pigs on pasture should move before the ground is bare."),
    (r"\b(?:pigs?|pig's|pigs'|hogs?|sows?|gilts?|boars?|barrows?|feeder pigs?)\b[^?]*\b(?:knock\w*|tip\w*|flip\w*|turn\w*) (?:over )?(?:their|the|its) (?:feeder|feed (?:pan|trough|bowl)|trough|water(?:er)?)(?: over)?\b",
     "Pigs tipping the feeder: fasten it down: bolt or chain it to a post or the wall, or set it in a tire or on a "
     "pallet screwed to it. A heavy rubber or concrete trough is harder to flip. A covered self-feeder fastened in "
     "place wastes the least. They root and tip most when they're hungry, so check they're getting enough."),
    (r"\b(?:pigs?|pig's|pigs'|hogs?|sows?|gilts?|boars?|barrows?|feeder pigs?)\b[^?]*\b(?:test\w*|push\w*|lean\w* on|rooting under|digging under)\b[^?]*\bfence\b",
     "Pigs testing the fence: pigs learn a hot wire fast if they meet it first in a small pen with a solid fence "
     "behind it, so they back off instead of pushing through. Put a hot wire inside the fence about 6 to 8 in up "
     "(snout height) and another about 15 in for big pigs, keep weeds off it, and check its voltage (3,000 V or "
     "more). Rooting under a woven fence: a hot wire low on the inside stops it."),
    (r"\b(?:sows?|gilts?)\b[^?]*\b(?:off (?:her|its|their) feed|won'?t eat|not eating|isn'?t eating|stopped eating)\b[^?]*\b(?:farrow\w*|piglets|litter)\b",
     "A sow off her feed after farrowing: take her temperature. Over about 103.5 F, hard, hot teats, or a smelly "
     "discharge is an infection of the udder or womb (MMA): call your vet today, since her piglets go hungry too. "
     "A sow eating little the first day is common: keep fresh water in front of her, wet her feed into a slop, "
     "and raise it slowly over a week. Watch that the piglets are full and quiet, not squealing."),
    (r"\b(?:pigs?|pig's|pigs'|hogs?|sows?|gilts?|boars?|barrows?|feeder pigs?)\b[^?]*\b(?:breathing (?:hard|fast|heavy|heavily)|panting)\b",
     "A pig breathing hard: hot weather first: pigs can't sweat, so shade, a wallow or a sprinkler on them now, and "
     "cool water to drink (never ice-cold water poured on a hot pig). Breathing hard in cool weather, with a cough, "
     "a fever (over about 103.5 F) or off feed, is pneumonia: call your vet. Lying flat and not getting up: call "
     "your vet now."),
)


DUCKS_THREE = (  # a hundred-and-forty-seventh mixed day (2026-12-17): ducks and geese said as they are, last of the herd's
    (r"\b(?:ducks?|duck's|ducks'|ducklings?|drakes?|geese|goose|goose's|goslings?|ganders?)\b[^?]*\b(?:droopy|drooping|dragging|hanging) wing\b|\b(?:ducks?|duck's|ducks'|ducklings?|drakes?|geese|goose|goose's|goslings?|ganders?)\b[^?]*\bwing (?:is )?(?:droop\w*|dragging|hanging)\b",
     "A duck or goose with a drooping wing: look it over for a wound or a broken bone (a lump, swelling, or the wing hanging loose at a joint): a predator grab, a fight, or catching it by the wing. A fresh break: fold the wing in its natural place and wrap it to the body with self-stick bandage (not tight across the chest), keep it quiet and confined, and see a vet who treats birds. A slight droop with no injury can be weakness from illness: watch its eating and droppings."),
    (r"\b(?:ducks?|duck's|ducks'|ducklings?|drakes?|geese|goose|goose's|goslings?|ganders?)\b[^?]*\beyes? (?:are |is )?(?:crusty|goopy|swollen|foamy|bubbly|cloudy|stuck shut|closed)\b|\b(?:ducks?|duck's|ducks'|ducklings?|drakes?|geese|goose|goose's|goslings?|ganders?)\b[^?]*\b(?:crusty|goopy|swollen|foamy|bubbly) eyes?\b",
     "A duck with crusty or swollen eyes almost always needs deeper water: ducks clean their eyes by dunking their whole head. Give a tub or bucket deep enough to submerge the head, clean water every day. Wipe the crust off with warm salt water (1 teaspoon to a cup). Bubbles or foam in the eye, or no better in 3 days: an infection, and a vet for an eye ointment."),
    (r"\b(?:ducks?|duck's|ducks'|ducklings?|drakes?|geese|goose|goose's|goslings?|ganders?)(?:'s|') (?:pool|pond|tub|water)\b[^?]*\b(?:filthy|dirty|gross|green|smells?|stinks?|nasty|muddy)\b|\b(?:pool|tub)\b[^?]*\b(?:ducks?|duck's|ducks'|ducklings?|drakes?|geese|goose|goose's|goslings?|ganders?)\b[^?]*\b(?:filthy|dirty|gross)\b",
     "A ducks' pool gets dirty in a day, so plan to dump it: a kiddie pool or a stock tank with a drain plug, set on gravel or pallets away from the house, emptied every day or two onto the garden (it's good fertilizer). Put the feeder far from the pool so less food ends up in it. A bigger pond can take a pump and a filter, or a bog filter of plants."),
    (r"\bgoslings?\b[^?]*\b(?:eat\w*|graz\w*)\b[^?]*\bgrass\b",
     "Goslings eating grass is just right: geese are grazers, and goslings can start on tender grass and weeds at a few days old. Keep them on chick or waterfowl starter too, with grit, for the first weeks. Grass that's been sprayed or treated is the only danger, and keep them warm and out of rain until they're feathered."),
    (r"\b(?:ducks?|duck's|ducks'|ducklings?|drakes?|geese|goose|goose's|goslings?|ganders?)\b[^?]*\b(?:wheez\w*|rattl\w*|gurgl\w*|sneez\w*|coughing|runny nose|snotty)\b",
     "A duck wheezing or sneezing: first look for something simple: water in the nostrils from dabbling is normal, and dusty or moldy bedding or feed causes it too (switch to clean straw, throw out moldy feed). Wheezing with bubbles, swelling around the eyes, or a sick, fluffed-up duck is a respiratory infection: separate it and call a vet who treats birds. Breathing with the mouth open is an emergency."),
    (r"\b(?:ducks?|duck's|ducks'|ducklings?|drakes?|geese|goose|goose's|goslings?|ganders?)\b[^?]*\b(?:pull\w*|pluck\w*|eat\w*) (?:out )?(?:(?:their|each other'?s|its|the) )?(?:own )?feathers\b|\bfeather (?:pulling|plucking)\b[^?]*\b(?:ducks?|duck's|ducks'|ducklings?|drakes?|geese|goose|goose's|goslings?|ganders?)\b",
     "Ducks pulling feathers: too little protein (switch to a waterfowl or all-flock feed of 16 to 20%), crowding, boredom, or a drake overmating. Molting ducks also pull loose feathers while preening. Give them more room, greens and things to forage, and separate a duck that's bleeding, since the others pick at red."),
    (r"\bducklings?\b[^?]*\b(?:pil\w* up|piling|huddl\w*|crowd\w* together)\b|\bgoslings?\b[^?]*\b(?:pil\w* up|piling|huddl\w*)\b",
     "Ducklings piling up are cold: the ones underneath can smother. Lower the heat lamp or turn up the plate (about 90 F at first, dropping 5 degrees a week), and check they're dry, since wet ducklings chill fast. Spread around the heat in a ring is right; panting and pressed against the walls is too hot. Piling in a corner can be fright: round the corners off with cardboard."),
    (r"\b(?:ducks?|duck's|ducks'|ducklings?|drakes?|geese|goose|goose's|goslings?|ganders?)\b[^?]*\b(?:losing weight|lost weight|getting thin|skinny|light|keel (?:bone )?(?:is )?sharp)\b",
     "A duck losing weight: feel the keel (breastbone): sharp means thin. Worms first (they pick them up from wet ground), then feed: enough room at the feeder, a waterfowl feed, and grit. A duck at the bottom of the pecking order may be kept off the food: feed it on its own. Thin with diarrhea, limping or lethargy: a vet who treats birds."),
    (r"\b(?:drakes?|ducks?)\b[^?]*\b(?:curl\w*|curly) (?:tail )?feathers?\b",
     "A curly tail feather is a drake: male ducks (all but Muscovies) grow one or more curled feathers at the top of the tail from about 3 to 4 months old. Females never do. It's the surest way to sex them before they talk: drakes have a quiet, raspy voice and females a loud quack."),
    (r"\b(?:ducks?|duck's|ducks'|ducklings?|drakes?|geese|goose|goose's|goslings?|ganders?)\b[^?]*\b(?:feet|foot|webs?)\b[^?]*\b(?:frostbit\w*|frozen|froze)\b|\bfrostbit\w*\b[^?]*\b(?:ducks?|duck's|ducks'|ducklings?|drakes?|geese|goose|goose's|goslings?|ganders?)\b",
     "Frostbitten duck feet: pale, then red, swollen or black spots on the webs. Warm them slowly in lukewarm (not hot) water, dry them, and keep the duck on deep, dry straw out of the wind. Don't rub or pop blisters. Ducks stand fine on snow, but wet feet in wind below about 20 F freeze: give them a dry, bedded house and keep their water where they can't stand in it. Black, dry tissue: a vet."),
)


SHEEP_FOUR = (  # a hundred-and-fiftieth mixed day (2026-12-17): sheep said as they are, last of the herd's
    (r"\b(?:sheep|sheep's|ewes?|ewe's|rams?|ram's|lambs?|lamb's|wethers?)\b[^?]*\b(?:escap\w*|getting out|keep getting out|got out again|jumping the fence|going through the fence)\b",
     "Sheep getting out: walk the fence and find the hole, since sheep follow the leader through the same gap. Woven wire or electric netting works best; a single hot wire won't hold sheep in wool, which insulates them, so use at least three strands with the lowest about 8 in up. A lone sheep breaks out to find others: keep at least three. Hungry sheep push hardest, so check their grass and hay."),
    (r"\b(?:sheep|sheep's|ewes?|ewe's|rams?|ram's|lambs?|lamb's|wethers?)\b[^?]*\beyes? (?:are |is )?(?:cloudy|weepy|watery|white|blue|squint\w*|shut)\b|\b(?:sheep|sheep's|ewes?|ewe's|rams?|ram's|lambs?|lamb's|wethers?)\b[^?]*\b(?:cloudy|weepy|watery) eyes?\b",
     _pig("Pinkeye in sheep or cattle")),
    (r"\b(?:sheep|sheep's|ewes?|ewe's|rams?|ram's|lambs?|lamb's|wethers?)\b[^?]*\b(?:ticks?|keds?|sheep ticks?)\b",
     "Ticks on sheep are most often keds: wingless flies about 1/4 in long, brown, deep in the wool on the neck, shoulders and belly. They cause itching, rubbing, stained wool and anemia in lambs. Shearing removes most; then treat with a pour-on labeled for keds and lice (permethrin, or as your vet advises), treating the whole flock and any new arrivals. True ticks: pull them straight out and watch for lameness or fever."),
    (r"\b(?:sheep|sheep's|ewes?|ewe's|rams?|ram's|lambs?|lamb's|wethers?)\b[^?]*\b(?:tail|rear|back end|bum|butt|wool)\b[^?]*\b(?:dirty|poopy|caked|crusty|matted with (?:manure|poop))\b|\bdags\b",
     "A dirty tail end (dags): manure caked in the wool draws blowflies and fly strike, so clip it off (crutching) with shears around the tail and between the back legs, most of all before warm weather and before lambing. Then find why it's loose: worms (a fecal count, or FAMACHA for barber pole), lush spring grass, or a feed change. A sheep that stays dirty: look under the wool daily in fly season."),
    (r"\b(?:sheep|sheep's|ewes?|ewe's|rams?|ram's|lambs?|lamb's|wethers?)\b[^?]*\b(?:too fat|overweight|obese|getting fat)\b",
     "A sheep too fat: feel along the backbone behind the ribs (body condition score). A fat ewe has trouble lambing and is at risk of pregnancy toxemia late in pregnancy, so cut grain, feed grass hay instead of rich alfalfa, and limit lush pasture. Bring her down slowly, never by starving her in late pregnancy: in the last 6 weeks a ewe needs feed raised, not cut."),
    (r"\b(?:ewes?|ewe's)\b[^?]*\b(?:no milk|not (?:making|producing) (?:any |enough )?milk|isn'?t making milk|dried up|bag is empty)\b",
     "A ewe with no milk after lambing: check both teats are open (strip a little out) and feel the udder for heat or hardness (mastitis). Sometimes milk comes in a day late, especially in first-timers, so meanwhile feed the lamb colostrum, hers, another ewe's, frozen or a replacer, within its first hours. Feed her well, with good hay and grain and plenty of water. If none comes in 2 days, bottle feed the lamb or graft it on another ewe."),
    (r"\b(?:sheep|sheep's|ewes?|ewe's|rams?|ram's|lambs?|lamb's|wethers?)\b[^?]*\b(?:burrs?|burs?|stickers|seeds|hay|vegetable matter|vm)\b[^?]*\b(?:fleece|wool)\b|\b(?:fleece|wool)\b[^?]*\b(?:burrs?|burs?|stickers)\b",
     "Burrs in fleece: keep the sheep out of burdock, cocklebur and thistle (mow or pull them before they seed), and feed hay low or from a feeder that doesn't drop it on their necks. Coats keep a fleece clean for spinners. Burry fleece still makes felt or garden mulch; for spinning, skirt off the worst and pick or comb out the rest after washing."),
    (r"\b(?:sheep|sheep's|ewes?|ewe's|rams?|ram's|lambs?|lamb's|wethers?)\b[^?]*\bdrool\w*\b",
     "A sheep drooling: look in its mouth for something stuck (a stick across the roof of the mouth, a burr). Sores or scabs on the lips and mouth are sore mouth (orf), contagious to people too (wear gloves). Drooling with trouble swallowing, a swollen jaw, or acting off, or a sheep that may have eaten a poisonous plant: call your vet. Several sheep drooling with sores and lameness at once: call your vet now."),
    (r"\b(?:sheep|sheep's|ewes?|ewe's|rams?|ram's|lambs?|lamb's|wethers?)\b[^?]*\bpant\w*\b",
     "Sheep panting in heat: a sheep in full wool overheats easily. Give shade, a breeze and plenty of cool water, move them only in the cool of morning, and shear before summer. Panting hard with the mouth open, wobbling, or lying down and not getting up is heat stress: wet the legs and belly with cool water, shade, and call your vet. Panting in cool weather with a cough or fever: pneumonia, a vet."),
)



def _cattle(start: str) -> str:
    """Pure logic. The `CATTLE_TWO`, `STOCK_THREE` or `STOCK` answer that starts with `start`, so a later row says it
    without a copy."""
    return next(answer for _, answer in CATTLE_TWO + STOCK_THREE + STOCK if isinstance(answer, str) and answer.startswith(start))


_CATTLE = r"\b(?:cows?|cow's|calf|calf's|calves|heifers?|steers?|bulls?|cattle|herd)\b"

CATTLE_THREE = (  # a hundred-and-fifty-sixth mixed day (2026-12-17): cattle said as they are, last of the herd's
    # first of all, so cattle at the fence aren't told how to build one
    (_CATTLE + r"[^?]*\b(?:eating|chewing|reaching (?:through|over)|leaning on|pushing on) (?:the )?(?:fence|wire|boards?|posts?)\b",
     "Cattle reaching through or over the fence: the grass is better on the other side, so they're short of feed. "
     "Move them to fresh pasture or put out hay, keep salt and minerals out (chewing boards or wood often means "
     "they're short), and run a hot wire on offset brackets on the inside, about nose height, which stops the "
     "leaning and the stretching of wire."),
    (_CATTLE + r"[^?]*\b(?:navel|belly button|umbilic\w*)\b",
     "A calf's navel infected (swollen, hot, wet or smelly, the calf dull or stiff-legged): call your vet, since it "
     "can spread to the joints and needs antibiotics. Dip every newborn's navel in 7% iodine or chlorhexidine within "
     "the first hours and again the next day, keep the pen bedded clean and dry, and make sure it got colostrum."),
    (_CATTLE + r"[^?]*\b(?:pushing out|pushed out|hanging out|coming out)\b[^?]*\b(?:uterus|womb|calf bed|insides)\b|"
     r"\b(?:uterine|vaginal) prolapse\b|" + _CATTLE + r"[^?]*\bprolaps\w*\b",
     "A prolapse is an emergency: call your vet now. Keep her quiet and standing still if she's up, keep other "
     "animals and dogs away, and keep what's out clean and moist: wrap it in a clean wet sheet or towel and hold it "
     "up level with her vulva so blood can drain from it. Don't try to push a whole uterus back yourself."),
    (_CATTLE + r"[^?]*\b(?:standing|wading|lying|loafing) in (?:the |a )?(?:pond|creek|stream|water)\b",
     "Cattle standing in the pond: they're cooling off, normal on a hot day, but it fouls the water, breaks down the "
     "banks and spreads foot rot and mastitis. Give them shade and a clean trough, and fence the pond with one "
     "hardened access point (gravel), or pipe water from it to a trough below. Watch for blue-green algae in late "
     "summer, which can kill cattle."),
    (_CATTLE + r"[^?]*\bfoot ?rot\b",
     _cattle("A lame cow")),
    (r"\b(?:calf|calves|newborn calf)\b[^?]*\b(?:weak|cold|chilled|can'?t stand|shiver\w*|shaking|trembl\w*)\b",  # shivering: sweep 427
     "A weak, cold calf: warm it first. Bring it in out of the wind, dry it, and warm it (a warming box, a warm "
     "bath for a badly chilled one with its head held up, then dry it, or a heat lamp hung safely high). Its mouth "
     "should feel warm before it eats: a cold calf can't suck or digest. Then colostrum, 2 quarts by bottle or "
     "tube. Call your vet if it doesn't perk up within an hour or two."),
    (_CATTLE + r"[^?]*\b(?:salt|mineral)s?(?: block| lick| tub)?\b[^?]*\b(?:a lot|all the time|constantly|so much|too much)\b|"
     + _CATTLE + r"[^?]*\b(?:licking|chewing|eating) (?:dirt|wood|bones|the barn)\b",
     "Cattle at the salt or mineral a lot, or chewing dirt, wood or bones: they're short of something, usually salt, "
     "phosphorus or a trace mineral. Put out loose salt and a free-choice mineral made for cattle in your area "
     "(blocks are hard on their tongues, so they get less), keep it under cover, and watch how fast it goes. Lush "
     "spring grass makes them crave salt and magnesium (grass tetany): a high-magnesium mineral then."),
    (_CATTLE + r"[^?]*\bhernia\b|\b(?:calf|calves)\b[^?]*\b(?:lump|bulge|swelling) (?:on|at|under) (?:its |his |her )?belly\b",
     "A calf with an umbilical hernia (a soft bulge at the navel that pushes back in): small ones often close on "
     "their own by about 6 months. Have your vet look if it's bigger than about 2 fingers, hard, hot or painful, or "
     "won't push back in, since gut can get trapped; a big one is closed surgically, often at castration. A hot, "
     "firm lump that won't push in is more likely a navel abscess."),
    (r"\b(?:steers?|calf|calves|cattle|cows?|heifers?)\b[^?]*\b(?:won'?t|isn'?t|aren'?t|not|doesn'?t) (?:gain\w*|grow\w*|put\w* on)\b",
     _cattle("A cow losing weight")),
)


def stock_answer(words: str) -> Optional[str]:
    """Pure logic. The herd's care his words ask (`PREDATORS`, predators and guardians, checked first; then `STOCK_THREE`, a thirty-second sweep's herd and flock
    troubles said as they are; `GOATS_THREE`, a third goat round's
    narrow rows (clippings, chicken feed, disbudding or not, CL, heat, bucklings, a buck's smell, wethering, yelling,
    a beard, leading); `HORSES`, a
    horse's care, next, and `HORSES_TWO`, a second horse round's narrow rows; then `DUCKS_TWO`, a second duck round's narrow rows, and `FOWL_TWO`, a second round of turkeys, quail, guineas and geese, and `FOWL`, ducks, geese, turkeys,
    guineas, quail and game birds; then `RABBITS_TWO`, a second rabbit round's narrow rows, and `RABBITS`; then `SHEEP_THREE`, a third sheep round's narrow rows (a cough, diarrhea, itching, an udder lump, straining, cast, out, trees, sore mouth, weight, butcher time), and `SHEEP_TWO`, a second sheep round's
    narrow rows; then `CATTLE_TWO`, a second
    cattle round's narrow rows; then `STOCK`: first, goats and sheep (hooves, feed, coughing, bloat,
    enterotoxemia, hair loss, lice, a doe's heat, castrating, CAE, salty milk, mastitis, escaping, living together, raw
    wool, fly strike, docking, a bottle lamb, pregnancy toxemia, sheep breeds, weaning kids), then pigs and cattle (feed, scraps, fences, heat, sickness,
    worming, a sow's heat and farrowing, piglets, calving signs, bloat, pinkeye, scours, shots, winter water, loading, a
    beef steer, breeds, moving pigs, pigs in winter); then goats and sheep in winter and horse blankets; then
    how often to milk goats, a pregnant doe, goat
    fencing, a lone goat, meat rabbits and weaning kits, a bottle calf, a horse's feed and hooves, quail; then a birth, milking, disbudding, worms and FAMACHA, a calf's
    halter, milk fever, pasteurizing, pigs to butcher, pens, rooting, castrating, sheep's shearing and sickness,
    rabbits' breeding, ducks, turkeys), then `GOATS_TWO` (grain, kidding, kids and hay, how many, dairy and meat
    breeds, minerals and copper, a temperature, urinary calculi, shelter), then `PIGS_TWO` (what not to feed, an
    electric fence, a wallow, piglets' iron, pasture, loading, shelter, smell, chickens, feeders, heat stress, grass,
    manure, a shot, how many), then `GOATS_FOUR`, goats said as they are (scratching, refusing hay, kids butting,
    roses eaten, a runny nose, losing weight: sweep 138), then `HORSES_THREE[1:]`, horses said as they are
    (kicking at his feet, a runny eye, swollen legs, sweating in winter, not drinking in winter, too fat, flies,
    ticks: sweep 142, its wood chewing row ahead of `HORSES`, so a horse eating the fence isn't told about fencing),
    then `RABBITS_THREE[1:]`, rabbits said as they are (ear mites, sneezing, no nest, kits out of the nest,
    chewing the cage, too fat, thumping, an ammonia smell, refusing pellets, pulling fur, drinking a lot: sweep 143; its nest box eye row ahead of `RABBITS_TWO`, so
    swollen eyes aren't told when kits' eyes open), then `PIGS_THREE`, pigs said as they are (not gaining,
    frozen water, biting ears, a mud pit, a tipped feeder, testing the fence, a sow off feed after farrowing, breathing
    hard: sweep 144), then `DUCKS_THREE`, ducks and geese said as they are (a drooping wing, crusty eyes, a dirty
    pool, goslings grazing, wheezing, feather pulling, ducklings piling up, weight loss, a drake's curl, frostbite:
    sweep 147), then `SHEEP_FOUR`, sheep said as they are (escaping, cloudy eyes reusing the pinkeye answer,
    keds, a dirty tail, too fat, a ewe with no milk, burrs, drooling, panting: sweep 150), then `CATTLE_THREE`,
    cattle said as they are (a navel infection, a prolapse, cattle in the pond, foot rot, a weak cold calf, craving salt,
    a hernia, a steer not gaining: sweep 156; its cattle at the fence row first of all, so they aren't told how to
    build one), last, or None. A predator's kill of a chicken (`HENS_FOUR`'s last row, sweep 158) goes ahead of
    `PREDATORS`, so a hawk that got one isn't told about one circling."""
    said = str(words or "")
    return next((answer for pattern, answer in CATTLE_THREE[:1] + HENS_FOUR[-1:] + PREDATORS + STOCK_THREE + GOATS_THREE + HORSES_THREE[:1] + HORSES + HORSES_TWO + DUCKS_TWO + FOWL_TWO + FOWL + RABBITS_THREE[:1] + RABBITS_TWO + RABBITS + SHEEP_THREE + SHEEP_TWO + CATTLE_TWO + STOCK + GOATS_TWO + PIGS_TWO + GOATS_FOUR + HORSES_THREE[1:] + RABBITS_THREE[1:] + PIGS_THREE + DUCKS_THREE + SHEEP_FOUR + CATTLE_THREE[1:]
                 if re.search(pattern, said, re.I)),
                None)



def _hen(start: str) -> str:
    """Pure logic. The `HENS`, `HENS_THREE` or `FOWL_TWO` answer that starts with `start`, so a later row says it
    without a copy."""
    return next(answer for _, answer in HENS + HENS_THREE + FOWL_TWO if isinstance(answer, str) and answer.startswith(start))


_FLOCK = r"\b(?:hens?|hen's|chickens?|chicken's|chicks?|roosters?|rooster's|pullets?|birds|flock)\b"

HENS_FOUR = (  # a hundred-and-fifty-eighth mixed day (2026-12-17): the flock said as it is, after the older rows
    # sweep 354: a broody hen said as she sits (the older BROODY answer) and hens that won't go out in the snow (the model's)
    (r"\b(?:hen|chicken)\b[^?]*\b(?:broody|sitting on (?:the |her |some |a clutch of )?eggs|won'?t (?:get )?(?:off|leave|move "
     r"off) (?:the |her )?(?:nest|eggs)|sits? on the nest all day)\b|\bbroody\b",
     BROODY),  # the older answer, now reached when said as she sits
    (r"\b(?:chickens?|hens?|flock|birds)\b[^?]*\b(?:won'?t|don'?t|will not) (?:come|go|step) out(?:side)?\b[^?]*\bsnow\b|\b(?:chickens?|hens?)\b[^?]*\b"
     r"(?:afraid|scared) of (?:the )?snow\b|\b(?:chickens?|hens?|flock)\b[^?]*\b(?:go|be|let\w*)\b[^?]*\bout\w*\b[^?]*\bin (?:the )?snow\b",
     # can they go out in it: sweep 423
     "Many hens won't walk on snow: it's new, bright and cold on their feet. That's fine for a few days if the coop is "
     "roomy, with food and water inside. To coax them out: shovel a patch of the run down to the ground, or spread "
     "straw or wood chips over the snow, and toss some scratch on it. A roof or tarp over part of the run keeps a "
     "dry spot open all winter."),
    (_FLOCK + r"[^?]*\b(?:limp\w*|lame|favoring (?:a|one|her|his) (?:leg|foot)|won'?t (?:put weight|walk))\b",
     "A limping chicken: pick her up and look at the foot first. A swollen pad with a black scab is bumblefoot; a "
     "cut, a splinter or a sprain from jumping off a high roost heal with rest in a crate a few days. Check the leg "
     "for scaly mites (raised, crusty scales). A young bird going lame on one leg, then paralyzed with one leg forward "
     "and one back, may be Marek's disease: separate her and ask your vet."),
    (_FLOCK + r"[^?]*\b(?:lost|losing|missing|no) (?:her |his |their |all (?:her |his |their )?)?(?:tail )?(?:tail|feathers)\b",
     "A hen losing her tail feathers: in late summer or fall it's most often the molt, and they grow back in 8 to 16 "
     "weeks (feed more protein then, 18 to 20 percent). Broken-off feathers are another hen pulling them or a "
     "predator's grab; check at night for mites and lice at the vent. Bare backs come from the rooster."),
    (_FLOCK + r"[^?]*\b(?:drinking|drink) (?:a lot|so much|too much|more than usual|all the time)\b",
     "Chickens drinking a lot: heat first (they drink twice as much in summer: shade and cool water), then salty "
     "food or scraps, a laying flock's normal thirst, or diarrhea. One bird drinking a lot, with watery droppings or "
     "weight loss, may have kidney trouble or an infection: separate her and watch her. Keep two waterers so a "
     "bully can't guard one."),
    (_FLOCK + r"[^?]*\b(?:soft|rubbery|shell-?less|thin-shelled) eggs?\b|\b(?:laying|laid) (?:soft|rubbery|shell-?less) eggs?\b",
     _hen("Thin or soft shells")),
    (r"\b(?:chicks|baby chicks|chicken babies)\b[^?]*\b(?:dying|died|keep dying|are dead)\b",
     "Chicks dying: check the heat first: 95 F under the lamp the first week, 5 F less each week, with room to move "
     "away (huddled and loud is too cold, spread to the edges panting is too hot). Then pasty butt (wipe their "
     "vents), water they can reach (dip each beak on arrival), wet or moldy bedding, and drafts. Bloody droppings "
     "from about 3 weeks is coccidiosis: medicated starter or amprolium in the water."),
    (_FLOCK + r"[^?]*\bcombs?\b[^?]*\b(?:frostbite|frost ?bitten|froze|frozen)\b|\bfrost ?bit\w*\b[^?]*\bcombs?\b",
     _hen("Black spots on a chicken's comb")),
    (_FLOCK + r"[^?]*\b(?:lethargic|listless|droopy|mopey|not herself|just sitting|standing around|puffed up|hunched)\b",
     "A droopy hen (sitting fluffed up, eyes half closed, not eating): bring her in, alone, somewhere warm and quiet "
     "with water. Then look: feel her crop in the morning (still full or squishy is a crop problem), feel low on her "
     "belly for an egg (egg bound), check her vent and droppings (bloody, green, watery), and under the wings for "
     "mites. Electrolytes in her water help. Not eating or drinking for a day: ask a poultry vet."),
    # sweep 374: the flock in deep winter (each went to the model), ahead of the predator's kill, which stays last (stock_answer checks it by place)
    (r"\b(?:coop|chicken house|hen house)\b[^?]*\b(?:windows?|vents?|ventilat\w*)\b|\b(?:windows?|vents?|ventilat\w*)\b[^?]*"
     r"\b(?:coop|chicken house|hen house)\b",
     "A coop in winter needs its vents open: moisture from breath and droppings, not cold, is what gives chickens "
     "frostbite and lung trouble. Keep vents high up, above the roosts, open all winter, about 1 square foot per 10 "
     "birds; close windows or vents at roost height so no draft blows on them, but never seal the coop tight. Frost "
     "on the inside walls in the morning means it needs more air, not less."),
    (r"\beggs?\b[^?]*\b(?:freez\w*|froze\w*|frozen|cracked from the cold)\b",
     "Keeping eggs from freezing: collect them two or three times a day in a freeze, first thing in the morning and "
     "again mid-day, and a deep nest box with plenty of bedding helps. An egg frozen but not cracked is fine to eat soon; "
     "thaw it in the fridge. One that cracked as it froze goes to the dogs or the compost, cooked, not to the table or "
     "back to the hens raw."),
    (r"\b(?:chickens?|hens?|flock|birds)\b[^?]*\beat\w*\b[^?]*\bsnow\b|^(?![^?]*\b(?:horses?|ponies|pony|donkeys?|goats?|cows?|cattle|"
     r"sheep|pigs?|rabbits?|dogs?)\b)[^?]*\bsnow\b[^?]*\b(?:instead of|for) water\b",  # another animal named: sweep 395
     "Chickens peck at snow, but it isn't enough water and it chills them: they still need unfrozen water every day, "
     "and they drink more in winter than you'd think. A heated waterer, or a fresh warm bucket morning and evening, "
     "keeps them laying; a hen short of water stops laying fast."),
    (r"\b(?:hawk|owl|fox|coyote|raccoon|dog|predator|something)\b[^?]*\b(?:got|killed|took|ate|grabbed) (?:a |one of (?:the |my |our )?|my |our |the )?(?:hens?|chickens?|chicks?|birds|rooster)\b",
     "A predator got a chicken: lock the flock in the coop and run for a few days, since it'll be back for more. "
     "Look at what's left: a hawk eats on the spot and leaves feathers in a circle; a missing bird with a trail is a "
     "fox or coyote; heads gone through the wire, a raccoon. Close any gap bigger than 1 in, cover the run with "
     "netting or wire against hawks (they're protected: never shoot or trap them), bury hardware cloth a foot out "
     "around the run, and lock them in every night."),
)


COOP_COLD = (  # sweep 404: the coop in deep winter (each went to the model or "which animal?"), checked first
    (r"\b(?:frost|ice|condensation|wet|damp)\b[^?]*\binside (?:the |my |our )?coop\b|\bcoop\b[^?]*\b(?:frost|condensation)\b[^?]*\binside\b",
     "Frost inside the coop is moisture: the hens' breath and droppings put out water that freezes on the cold walls, "
     "and damp air is what frostbites combs. Open the vents up high, above the roosts so no draft hits the birds, "
     "about 1 sq ft of vent for every 10 sq ft of floor. Take the waterer outside or away from the roosts, clean out "
     "wet bedding, and add dry. Closing the coop up tighter makes it worse."),
    # sweep 475: what to feed chickens in winter (it got the general feed answer)
    (r"^(?![^?]*\b(?:how much|scratch|cracked corn|amount)\b)[^?]*\bwhat (?:do|should|can) (?:i|we) feed (?:my |the |our )?(?:chickens?|hens?|flock|layers)\b"
     r"[^?]*\b(?:winter|cold|freez\w*)\b",  # how much, and scratch, are older rows'

     "Feeding chickens in winter: the same complete layer feed (16%), free-choice all day, since they eat more to keep "
     "warm, about a quarter more. Oyster shell and grit on the side. Water matters as much as feed: they won't eat "
     "if it's frozen. A handful of scratch or cracked corn in the late afternoon helps them through a cold night, kept "
     "to about a tenth of what they eat. With no forage, kitchen greens, sprouted grain or a cabbage hung up give them "
     "something green and something to do."),
    (r"\b(?:scratch|cracked corn)\b[^?]*\b(?:winter|cold)\b|\b(?:feed|give)\w*\b[^?]*\b(?:scratch|cracked corn)\b",
     "Scratch in winter: as a treat, yes, a handful per few hens in the late afternoon. Digesting the corn helps keep "
     "them warm overnight. Keep it to about 10% of what they eat, since it's low in protein and doesn't replace the "
     "layer feed, which should stay in front of them all day. Too much and they lay less and get fat."),
    (r"\b(?:eat\w*|use|good|safe)\b[^?]*\bfrozen eggs?\b|\bfrozen eggs?\b[^?]*\b(?:eat\w*|use|good|safe|ok|okay)\b|\begg froze\b",
     "A frozen egg: if the shell cracked as it froze, throw it out, since bacteria get in through the crack. If it's "
     "whole, thaw it in the fridge and use it soon, cooked through: the yolk turns thick and gummy, so it's best "
     "scrambled or baked rather than fried. Collect two or three times a day in a freeze so they don't freeze."),
    (r"\b(?:how many|how much)\b[^?]*\b(?:square f(?:ee|oo)t|sq\.? ?ft|space|room)\b[^?]*\b(?:chickens?|hens?|birds?)\b|\b(?:chickens?|hens?)\b[^?]*\bper square f(?:ee|oo)t\b",
     "Space for chickens: about 4 sq ft a bird inside the coop and 10 sq ft a bird in the run for standard-size "
     "hens (2 and 4 for bantams), more in a cold place where they spend whole days inside. Plus 8 to 10 in of roost "
     "a bird and a nest box for every 4 or 5 hens. Crowding brings pecking, wet bedding and sickness."),
)


DOGS_COLD = (  # sweep 410: dogs in winter (each went to the model), checked with the other winter rows, first in `say`
    # sweep 452: pets in winter (each went to the model, the food table's "which animal?", or for a barn cat's shelter
    # the survival course's shelter for a person); a cat's water bowl freezing widens sweep 410's dog row
    (r"\b(?:shelter|a (?:house|box) for)\b[^?]*\b(?:barn |outdoor |feral |stray |outside )?cats?\b|\b(?:barn|outdoor|feral|stray) cats?\b[^?]*\bshelter\b",
     "A winter shelter for a barn or outdoor cat: a plastic storage tote or cooler, about 2 ft by 3 ft, lined on the "
     "sides with rigid foam, with a doorway about 6 in across cut a few inches up from the floor (too small for a dog, "
     "with a flap or offset so wind can't blow in). Fill it with loose straw, not blankets or hay (they hold damp and "
     "freeze). Raise it off the ground on pallets or bricks, door away from the wind. Food and water close by, out "
     "of the snow."),
    (r"\bantifreeze\b[^?]*\b(?:poison\w*|toxic|dangerous|bad|safe|kill)\b[^?]*\b(?:dogs?|cats?|pets?|animals?)\b|"
     r"\b(?:dogs?|cats?|pets?)\b[^?]*\bantifreeze\b[^?]*\b(?:poison\w*|toxic|dangerous|bad)\b",
     "Antifreeze is deadly to dogs and cats: ethylene glycol tastes sweet, and a teaspoon can kill a cat, a few "
     "tablespoons a dog, by wrecking the kidneys. Wipe up drips at once, keep jugs closed and high, and use a "
     "propylene glycol (pet-safer) kind. If a pet may have licked any, it's an emergency: call your vet or an "
     "emergency vet now, before signs show; the treatment works only in the first hours."),
    (r"\b(?:feed|food)\b[^?]*\b(?:dogs?|cats?|pets?)\b[^?]*\b(?:more|extra)\b[^?]*\b(?:winter|cold)\b|\b(?:dogs?|cats?)\b[^?]*\b(?:more|extra) (?:food|feed)\b[^?]*\b(?:winter|cold)\b",
     "Feeding a dog or cat in winter: an indoor pet needs no more, and often less, since it moves less. A dog or cat "
     "that lives or works outside burns more keeping warm: about 10 to 25% more food in hard cold, more for working "
     "dogs. Go by its body: you should feel the ribs easily under a thin layer, without seeing them."),
    (r"\b(?:keep|warm)\w*\b[^?]*\b(?:outside|outdoor) dogs?\b[^?]*\bwarm\b|\b(?:bedding|straw|blankets?)\b[^?]*\bdog ?house\b|\bdog ?house\b[^?]*\b(?:bedding|straw)\b"
     r"|\bdogs?\b[^?]*\bsleep\w*\b[^?]*\b(?:barn|shed|garage|outside)\b[^?]*\bwinter\b",
     "Keeping an outside dog warm: an insulated house just big enough to turn around in (small keeps the heat), raised "
     "off the ground, the door facing away from the wind with a flap. Bed it with deep straw, not hay or blankets, "
     "which soak up damp and freeze; change it when it's wet. A barn or shed works the same way, out of drafts. More "
     "food in the cold, unfrozen water always, and bring it in when it's below about 20 F, or sooner for a small, "
     "short-coated, old or sick dog."),
    (r"\bdogs?\b[^?]*\bfrostbite\b|\bfrostbite\b[^?]*\bdogs?\b",
     "Frostbite in dogs: yes, on the ear tips, tail, paws and scrotum, most in small, short-coated, wet or old dogs. "
     "The skin goes pale or gray and cold, then red and swollen as it warms, and painful. Warm it slowly with lukewarm "
     "(not hot) water or warm towels, never rub it or use a heating pad, and keep the dog warm. Call your vet: skin "
     "that turns black or blisters needs care. Keep outings short below 20 F."),
    (r"\b(?:trim|cut|clip)\w*\b[^?]*\b(?:paw|foot|feet|toe) (?:fur|hair)\b|\b(?:paw|foot) (?:fur|hair)\b[^?]*\b(?:trim|cut|clip|winter|snow)\w*\b|\bsnow ?balls?\b[^?]*\bdog'?s? (?:paws?|feet)\b",
     "Trimming a dog's paw fur in winter: yes, the fur between the pads, level with them, so snow and ice don't ball "
     "up there and the dog keeps its grip. Use blunt-tipped scissors or small clippers, never above the pads. Rinse "
     "and dry the feet after walks on salted roads, and paw wax or booties help on long ones."),
    (r"\bdogs?\b[^?]*\b(?:won'?t|doesn'?t|refuses? to|will not) (?:go )?(?:out\w*|pee|potty|poop)\b[^?]*\b(?:snow|cold|rain)\b",
     "A dog that won't go out to pee in the snow: shovel a small patch near the door and keep that spot clear, go "
     "out with it on a leash, and praise and treat the moment it goes. A coat or booties help a small or short-haired "
     "dog. Keep trips short and often, and don't let it back in until it's gone, or it learns that holding works."),
    (r"\b(?:dogs?|cats?)'?s? (?:water )?(?:bowl|water|dish)\b[^?]*\bfreez\w*\b|\bfreez\w*\b[^?]*\b(?:dogs?|cats?)'?s? (?:water )?(?:bowl|water|dish)\b",  # cats: sweep 452
     "A dog's water bowl freezing: a heated pet bowl with a chew-proof cord, or a deep, wide bowl in the sun that "
     "takes longer to freeze, swapped for fresh warm water two or three times a day. Rubber freezes and pops out "
     "easier than metal, which a tongue can stick to. Never antifreeze or salt in the water; a dog needs as much "
     "water in winter as in summer."),
    (r"\b(?:old|older|senior|aging)\b[^?]*\bdogs?\b[^?]*\b(?:stiff|sore|limp\w*|slow|arthritis|achy)\b",
     "An old dog stiff in the cold: usually arthritis, which cold makes worse. A thick, warm bed off the floor and out "
     "of drafts, short, easy walks more often instead of one long one, a coat outside, rugs on slick floors, and "
     "keeping it lean all help. Ask your vet about joint supplements and a pain reliever made for dogs; never give it "
     "human pain pills like ibuprofen or acetaminophen, which poison dogs."),
)


GOATS_COLD = (  # sweep 418: goats in winter (each went to the model; the Christmas tree got "which animal?"),
    # checked with the other winter rows, first in `say`
    # sweep 457: goats in winter (each went to the model; warm water got "which animal?"; a horse's is sweep 433's)
    (r"\b(?:pregnant|bred) (?:doe|goat|nanny)\b[^?]*\b(?:lying|laying) (?:down )?(?:a lot|all (?:the time|day)|more)\b",
     "A pregnant doe lying down a lot: in the last few weeks, heavy with kids, some of that is normal. Watch for "
     "kidding (her tail ligaments going soft, udder filling tight, pawing, talking to her belly). But off her feed, "
     "dull, slow to get up, grinding her teeth, wobbly or with sweet-smelling breath in late pregnancy is pregnancy "
     "toxemia, which kills does and kids: call your vet today, and drench propylene glycol meanwhile if you have it."),
    (r"\b(?:keep|stay)\w*\b[^?]*\b(?:goat|sheep|barn|stall|pen)\b[^?]*\bdry\b|\bdry\b[^?]*\b(?:goat|sheep) (?:barn|shed|pen|stalls?)\b|"
     r"\b(?:goat|sheep) (?:barn|shed|pen|stalls?)\b[^?]*\b(?:wet|damp|muddy)\b",
     "Keeping a goat barn dry: deep bedding of straw or shavings, with fresh straw added on top as it dirties (the "
     "deep-litter way: it composts and gives off warmth below), cleaned out in spring. Airflow up high (vents or "
     "an open ridge, no drafts at goat level) so the damp and ammonia can leave; ammonia you can smell is too much. "
     "Water outside or by the door so spills don't soak the bedding, the floor higher than the ground around it, and "
     "gutters or a ditch to send runoff away."),
    (r"^(?![^?]*\b(?:wash\w*|bath\w*|clean\w*|rins\w*|udders?|teats?|soak\w*|scrub\w*|bottles?|milk replacer)\b)[^?]*(?:"
     r"\b(?:warm|warmed|heated|hot) water\b[^?]*\b(?:goats?|sheep|cows?|cattle)\b|\b(?:goats?|sheep|cows?|cattle)\b[^?]*\b(?:warm|warmed|"
     r"heated|hot) water\b)",
     "Warm water in winter: yes, it helps. Goats, sheep and cattle drink more water that isn't ice-cold, and "
     "drinking less in winter leads to urinary stones in bucks and wethers, and less milk and slower growth. Lukewarm is enough, not hot: carry it out twice a day, or use a heated bucket or a tank "
     "heater. Plenty of water matters more than warm water."),
    # sweep 427: cattle in winter (each went to the model)
    (r"\b(?:cows?|cattle|steers?|heifers?|herd)\b[^?]*\bwater\w*\b[^?]*\bfreez\w*\b|\b(?:cattle|cow) (?:water|trough|tank)\b[^?]*\b(?:freez\w*|ice|frozen)\b",
     "Keeping cattle water open: a tank heater (a floating or submersible one, guarded so they can't chew the cord, on a "
     "GFCI outlet), an insulated or heated waterer, or a frost-free automatic waterer. Without power, break the ice twice "
     "a day and float a ball or a tire in the tank. Water matters most in the cold: a cow that drinks less eats less "
     "hay and loses condition, and she won't get enough from snow."),
    (r"\b(?:cows?|cattle|steers?|heifers?|bull)\b[^?]*\bfrost ?bit\w*\b|\bfrost ?bit\w*\b[^?]*\b(?:cows?|cattle|teats?|udder)\b",
     "Frostbite on cattle: ears, tails, teats, a bull's scrotum and newborn calves' feet. Frozen skin turns hard and "
     "pale, then swollen and red, and may slough off weeks later. Don't rub it; get the animal dry, out of the wind and "
     "on deep dry bedding, and let it thaw slowly. A frostbitten teat or scrotum (it can make a bull infertile), or a "
     "calf that can't stand: call your vet. Windbreaks, dry bedding and more hay prevent most of it."),
    (r"\b(?:do|does|should|need)\b[^?]*\b(?:cows?|cattle|steers?|heifers?|herd)\b[^?]*\b(?:need|have|get|give)\b[^?]*\b(?:salt|mineral) (?:block|lick)s?\b",
     # need one at all; licking it a lot stays sweep 156's
     "Salt for cattle: yes, all year, free choice: a plain white salt block, or better a loose cattle mineral with salt "
     "(cattle get more from loose mineral than they can lick off a block). Choose one made for your area's soils, often "
     "with selenium and copper. Keep it covered from rain, and keep sheep away from cattle mineral: its copper is "
     "toxic to them."),
    (r"\bhow much (?:water )?(?:does|do) (?:a |the )?(?:cows?|cattle|steers?|heifers?) (?:drink|need)\b|\b(?:cows?|cattle)\b[^?]*\bgallons? (?:of water )?a day\b|"
     r"\bhow much water\b[^?]*\b(?:cows?|cattle|steers?)\b",
     "How much a cow drinks: about 10 to 20 gallons a day for a beef cow, double that or more for a milking cow, about "
     "a gallon per 100 lb of body weight in cool weather and twice that in heat. In winter they still need the full "
     "amount, open and not ice cold: a cow short on water eats less and loses weight."),
    # sweep 422: shearing before winter (it got "which animal?"); sheep are the only ones shorn
    (r"\bshear\w*\b[^?]*\b(?:before|for|in) (?:the )?(?:winter|fall|autumn|cold)\b|\b(?:winter|fall)\b[^?]*\bshear\w*\b",
     "Shearing before winter: no, for most wool sheep: shear in spring so they have a full fleece by the cold. Breeds "
     "shorn twice a year (some long-wools) get the fall clip early, at least 6 to 8 weeks before hard cold, with a "
     "cover comb or blade shears that leave some wool, plus more feed and a dry, draft-free shelter afterward. Hair "
     "sheep shed on their own and never need it."),
    (r"\bwhen (?:do|does|will) (?:my |the |our )?(?:goats?|does?|nann(?:y|ies)) (?:usually )?kid\b|\bwhat time of year\b[^?]*\bgoats?\b[^?]*\bkid\w*\b|\bgoat kidding season\b",
     "When goats kid: about 150 days after she's bred (145 to 155). Most dairy and fiber breeds come into heat in "
     "the fall (September to January), so kids come late winter to spring; Nigerian Dwarfs, Boers and Pygmies can "
     "breed most of the year. Breeding in October gives March kids, after the worst cold and with grass coming. "
     "Mark the breeding date and she's due 5 months later."),
    (r"\b(?:blanket|jacket|sweater)\w*\b[^?]*\bgoats?\b|\bgoats?\b[^?]*\b(?:blanket|jacket|sweater)s?\b|\bcoats? on (?:my |the |our )?goats?\b|"
     r"\bgoats? need (?:a )?coats?\s*[?.!]*$",  # "need a coat" with no season: sweep 457  # "need a coat" stays sweep 357's
     "Blanketing goats: healthy grown goats don't need one; a coat flattens the fluffy undercoat that keeps them warm, "
     "and a wet blanket chills. Give them a dry, draft-free shed with deep bedding and plenty of hay (digesting hay is "
     "what heats them). A coat helps a newborn kid in hard cold, a thin, old or sick goat, or one just clipped: take "
     "it off on warm days, keep it dry, and check under it for sores."),
    (r"^(?![^?]*\b(?:ornaments?|tinsel|lights?|wires?|hooks?|ate|swallowed|got into)\b)(?:[^?]*\bgoats?\b[^?]*\bchristmas trees?\b|[^?]*"
     r"\bchristmas trees?\b[^?]*\bgoats?\b)",
     "A Christmas tree for goats: yes, they love it, if it's a plain cut pine, fir or spruce with no spray, flocking, "
     "flame retardant or preservative, and every ornament, tinsel, hook and wire off. A whole tree at once can upset "
     "the rumen; give some branches a day. Never yew, cedar treated with chemicals, or anything with fake snow on it. "
     "Pregnant does: go easy, since a lot of pine needles may cause problems."),
)


def hen_answer(words: str) -> Optional[str]:
    """Pure logic. The flock's everyday care his words ask (`COOP_COLD`, the coop in deep winter: frost inside,
    scratch, a frozen egg and space per bird, sweep 404, first; `HENS`: a second chicken sweep's rows (winter laying, thin shells, blood spots, egg eating, molting, a sick
    hen, scaly leg, worming, coccidiosis, pecking, roosts, free ranging, what not to feed) and no heat needed in winter, first; what they eat and scraps, bumblefoot, egg eating,
    heat lamps, the heat, new birds, chicks outside and sexed, candling, incubating, a rooster, washing eggs, winter
    light, pasty butt, grit, oyster shell, clipping a wing), then `HENS_THREE` (a dust bath, the best layers, collecting
    eggs, an egg-bound hen, rats in the feed), then `HENS_FOUR`, the flock said as it is (the coop's vents in winter, eggs freezing and snow for water, just before the predator's
    kill, which stays last: sweep 374; a limp, lost tail feathers,
    drinking a lot, soft eggs, chicks dying, a frostbitten comb, a droopy hen, a predator's kill: sweep 158), or None."""
    said = str(words or "")
    return next((answer for pattern, answer in COOP_COLD + HENS + HENS_THREE + HENS_FOUR if re.search(pattern, said, re.I)), None)


BEES_FIVE = (  # a hundred-and-thirty-third mixed day (2026-12-17): bees said as they are that no row had; checked last
    (r"\b(?:bees|hive|colony)\b[^?]*\b(?:are |is )?(?:all )?dead(?: in (?:the |my |our )?(?:hive|box))?\b|\b(?:hive|colony) "
     r"(?:died|is dead|didn'?t make it)\b|\bdead ?out\b",
     "A hive that died: close it up so robbers don't spread whatever it had, then look before you clean it. Bees head "
     "first in the cells with honey a few inches away: they starved in the cold, cut off from their stores. A small "
     "cluster with no honey left: starvation. White specks (mite droppings) on the cell walls and spotty brood: "
     "varroa, the most common cause. Brood that's sunken and ropy or smells foul: have it inspected before reusing "
     "anything (American foulbrood spreads on the equipment). Otherwise freeze the frames two days for wax moths and "
     "use the comb and honey for a new package or split in spring."),
    (r"\b(?:bees|honey ?bees)\b[^?]*\b(?:hummingbird|humming bird) feeders?\b",
     "Bees at the hummingbird feeder: it means a dearth, little nectar out there for them. Use a saucer-style feeder "
     "with bee guards, which hummingbirds reach and bees can't, take it down for a few days so they forget it, then "
     "hang it back in a new spot, and keep the sugar to 1 part in 4 of water (a weaker mix draws fewer bees). Never "
     "put oil or soap on it, which hurts the hummingbirds too."),
)



def _bee(start: str) -> str:
    """Pure logic. The bee answer (from `BEES`, `BEES_TWO`, `BEES_FOUR` or `BEES_FIVE`) that begins with `start`, so a
    later row says the same thing without a copy."""
    return next(answer for _, answer in BEES + BEES_TWO + BEES_FOUR + BEES_FIVE if answer.startswith(start))


BEES_SIX = (  # a hundred-and-fifty-second mixed day (2026-12-17): bees said as they are that no row had; checked last
    (r"\bqueen\b[^?]*\b(?:isn'?t|is not|not|stopped|quit|hasn'?t been|won'?t start) (?:laying|lay)\b|\bno (?:eggs|new brood)"
     r"\b[^?]*\bhive\b",
     "A queen not laying: first, is it a dearth, late fall or the dead of winter? Queens slow or stop then, and pick "
     "up with a flow. Look for eggs (single, standing in the cell bottoms) before deciding she's gone. No eggs, no "
     "young larvae in spring or summer: she's failing, lost, or a new queen not yet mated (give a new one 2 to 3 "
     "weeks). Put in a frame of eggs from another hive: if they build queen cells on it, they're queenless; requeen "
     "or let them raise one."),
    (r"\bskunks?\b[^?]*\b(?:hives?|bees)\b|\b(?:hives?|bees)\b[^?]*\bskunks?\b",
     "A skunk at the hive: scratched-up ground and muddy marks on the front, bees angry in the morning. Skunks scratch "
     "the entrance at night and eat the bees that come out. Raise the hive 18 in or more on a stand (they won't "
     "stretch up and expose their bellies), tack a strip of carpet tacks or chicken wire on the landing board, and "
     "live-trap it if it keeps coming (check your state's rules first)."),
    (r"\b(?:hive|colony|box)\b[^?]*\b(?:full of|lots of|all|too many) drones\b",
     _bee("Only drones hatching")),
    (r"\bsuper\b[^?]*\bempty\b|\bbees\b[^?]*\b(?:won'?t|aren'?t|not) go(?:ing)? up (?:into|in) (?:the )?(?:super|supers|honey "
     r"super|top box)\b",
     _bee("Bees not moving into the super")),
    (r"\b(?:mouse|mice|rats?)\b[^?]*\b(?:hives?|bee ?boxes?)\b",
     "A mouse in the hive: they move in when the cluster tightens in the cold, chew comb and nest in the corner. On a "
     "warm day pull the nest and chewed comb, then put on a mouse guard (metal with 3/8 in holes) or reduce the "
     "entrance to 3/8 in high before the nights turn cold, every fall. Mice in stored supers: keep them sealed or "
     "stacked with screen top and bottom."),
)


BEES_COLD = (  # sweep 390: bees in the depth of winter (each went to the model, or got the fall prep or the syrup
    # answer); checked in `say` before the seasons, so fondant isn't the syrup answer
    # sweep 430: hefting a hive (it got "which animal?")
    # sweep 455: a moisture quilt (it got "which animal?")
    (r"\bmoisture (?:quilts?|boards?|box(?:es)?)\b|\bquilt box\b|\bcondensation\b[^?]*\b(?:hive|bees?)\b|\b(?:hive|bees?)\b[^?]*\bcondensation\b",
     "A moisture quilt: a shallow box on top of the hive, under the lid, with a screen or cloth floor holding 2 to 4 in "
     "of wood shavings, and vent holes in its sides. The cluster's warm, wet breath rises and soaks into the shavings "
     "instead of condensing on the cold lid and dripping back onto the bees (wet kills bees in winter more than cold "
     "does). Put it on in late fall; change damp shavings on a mild day. An upper entrance or a notched inner cover "
     "does some of the same."),
    (r"\b(?:hive|colony)\b[^?]*\bheavy\b[^?]*\b(?:back|front|one side)\b|\bheft\w*\b[^?]*\b(?:hive|bees?)\b",  # a light hive stays sweeps 28 and 66's
     "Hefting a hive: tip the back up an inch from behind and feel its weight; do it every few weeks through winter. "
     "Heavy in back means honey is still there and the cluster is working its way to it, which is good. Light all over "
     "in mid or late winter means they're running out: put fondant or a sugar board right on top of the frames over "
     "the cluster without delay. A single deep with its honey wants to weigh about 100 lb or more going into winter."),
    (r"\bhow (?:do|can) (?:i|we) (?:tell|know) if (?:my |the |our )?(?:bees|hives?|colony) (?:is |are )?(?:still )?(?:alive|dead|ok)\b|"
     r"\b(?:are|is) (?:my |the |our )?(?:bees|hives?|colony) (?:still )?alive\b",
     "Telling if bees are alive in winter, without opening the hive: put your ear to the side and knock once; a "
     "living cluster answers with a short hum or roar. On a sunny day above about 45 F, look for bees flying from "
     "the entrance. A stethoscope or a cheap thermal camera on a cold day shows the warm cluster too. Heft the back: "
     "light and silent in late winter is the warning to feed fondant now."),
    (r"\b(?:make|making|recipe)\b[^?]*\b(?:bee )?fondant\b|\bfondant\b[^?]*\b(?:recipe|make)\b|\b(?:sugar|candy) "
     r"(?:board|brick|cake)s?\b[^?]*\bbees?\b|\bbees?\b[^?]*\b(?:sugar|candy) (?:board|brick|cake)s?\b",
     "Fondant or a sugar brick for bees: 4 lb white cane sugar (never brown or raw), 1 cup water and a tablespoon of "
     "vinegar, boiled to 234 to 240 F (soft ball), cooled to about 180 F, stirred until it whitens and thickens, and "
     "poured into a lined pan. The no-cook way: 5 lb sugar wetted with about 1/2 cup water, pressed into a mold and "
     "left to dry a day or two. Lay it right over the cluster on the top bars, under the inner cover."),
    (r"\b(?:hive|beehive|colony)\b[^?]*\bheavy\b[^?]*\b(?:good|ok|okay|normal|bad|is that|mean)\b|\bheft\w*\b[^?]*\b(?:hive|beehive)\b",
     "A heavy hive in winter is good: it's honey stored. Heft the back of the hive a few inches by its handhold: in "
     "the north, a two-deep hive wants about 60 to 90 lb of honey going into winter, and one that tips up easily in "
     "late winter is running out. Light in January to March: fondant or a sugar brick on top now, since syrup can't "
     "be taken in the cold."),
    (r"\bwrap\w*\b[^?]*\b(?:bee ?hives?|hives?)\b|\b(?:bee ?hives?|hives?)\b[^?]*\b(?:wrap\w*|insulat\w*)\b",
     "Wrapping a hive: worth it where winters are long and cold (roughly zone 5 and north). Tar paper, a hive wrap or "
     "foam board on the sides, and most important a moisture quilt or insulation on top: cold doesn't kill a cluster, "
     "condensation dripping on it does. Leave the entrance open, reduced, with a mouse guard, and an upper vent so "
     "the damp air escapes. In mild winters, a windbreak and a top insulation are enough."),
    (r"\bbees?\b[^?]*\bflying\b[^?]*\b(?:january|february|winter|december|the snow|cold)\b|\bcleansing flights?\b",
     "Bees flying on a warm winter day are fine: they're taking cleansing flights, leaving the hive to relieve "
     "themselves (the yellow-brown spots on the snow). Above about 45 to 50 F in the sun, it's normal and a sign "
     "the colony is alive. A few dead on the snow is normal too: they chilled before getting back."),
    (r"\b(?:treat\w*|oxalic)\b[^?]*\b(?:mites?|varroa)\b[^?]*\bwinter\b|\bwinter\b[^?]*\b(?:mite|varroa) (?:treat\w*)\b",
     "Mites in winter: oxalic acid, when the colony is broodless (late November to January in the north), kills most "
     "of the mites riding on the bees, since none are hidden in capped brood. Dribble (a sugar-syrup solution, on a "
     "day above about 40 F) or vaporize it (a respirator and goggles always: the vapor harms your lungs). Follow the "
     "label rate, and treat once; it's the cleanup after the fall treatment, not instead of it."),
    (r"\bopen\w*\b[^?]*\b(?:the |my |a )?(?:bee ?hive|hive)\b[^?]*\b(?:winter|cold|january|february|december)\b|\b(?:winter|cold)\b[^?]*"
     r"\bopen\w*\b[^?]*\b(?:bee ?hive|hive)\b",
     "Opening a hive in winter: only to lift the lid for a quick look and to slide fondant on the top bars, on a calm "
     "day above about 40 F, in under a minute. Don't pull frames below about 55 to 60 F: it breaks the cluster's "
     "heat and can chill the brood or the queen. Most of a winter check is done from outside: heft, knock and listen, "
     "watch the entrance."),
    (r"\bmice\b[^?]*\b(?:bee ?hives?|hives?)\b|\b(?:bee ?hives?|hives?)\b[^?]*\bmice\b|\bmouse guards?\b",
     "Mice in a beehive: in fall they move into the warm, honey-filled hive and chew the comb. A mouse guard (metal "
     "strip with 3/8 in holes) or an entrance reduced to 3/8 in high, on before the nights get cold, keeps them out. "
     "Found one in winter: on a warm day, pull out the nest and chewed comb, then fit the guard."),
)


RABBITS_COLD = (  # sweep 391: rabbits in winter (each went to the model or got the general cold answer); checked
    # first in `say`, before what an animal can eat, so snow isn't "I don't have that food"
    # sweep 416: raising rabbits (each went to the model or got the gestation answer); each needs "rabbit", since
    # "does" is also a verb and a goat
    # sweep 446: a rabbit's water freezing (it went to the model)
    (r"\brabbits?'?s?'?\b[^?]*\bwater\b[^?]*\b(?:froze|frozen|freez\w*|iced?)\b|\b(?:water ?bottles?|crocks?)\b[^?]*\b(?:froze|frozen|freez\w*)\b[^?]*\brabbits?\b",
     "A rabbit's water freezing: keep two or three bottles or crocks and swap a frozen one for a fresh one morning and "
     "evening (thaw the frozen one indoors), or use a heated water bottle or heated crock made for rabbits, its cord "
     "out of chewing reach. Rabbits drink more in winter, eating dry hay, so check it often; a bottle's metal tip "
     "freezes first, so a crock is easier in hard cold."),
    (r"\bhow (?:often|many times)\b[^?]*\brabbits?\b[^?]*\b(?:babies|kits|litters?|kindle)\b|\bhow many litters\b[^?]*\brabbits?\b",
     "How often a rabbit can have babies: she carries about 31 days and can be bred again right after, but most "
     "breeders rebreed 2 to 6 weeks after kindling, for 4 to 6 litters a year of 6 to 10 kits. Rebreeding at kindling "
     "wears a doe out fast; give her a rest after 3 or 4 litters in a row, and in the heat of summer."),
    (r"\bhow many rabbits\b[^?]*\bbuck\b|\brabbits?\b[^?]*\bhow many does\b[^?]*\bbuck\b|\bhow many does\b[^?]*\brabbit buck\b",
     "Bucks to does: one buck can serve up to about 10 does, bred one at a time in his cage. Most small rabbitries "
     "keep one buck for every 3 to 5 does, plus a young backup buck, since a buck can go sterile for weeks in summer "
     "heat. Keep bucks apart from each other: they fight."),
    (r"\b(?:bring|move|keep|put)\b[^?]*\brabbits?\b[^?]*\b(?:in(?:side|doors)?|garage|barn)\b[^?]*\bwinter\b|\bshould (?:my )?rabbits? "
     r"(?:come|be|stay) (?:in(?:side|doors)?)\b",
     "Bringing rabbits in for winter: outdoor rabbits that are used to the cold are better left out, in a hutch "
     "sheltered from wind and wet with deep straw. Bringing them into a warm house, then back out, is harder on them "
     "than steady cold: their coat isn't ready. A garage or barn is fine for wind and snow, if it's never exhaust-filled. "
     "Kits under 3 weeks, a sick or old rabbit, or below about 0 F in an open hutch are the times to bring them in."),
    (r"\brabbits?\b[^?]*\bbreed\w*\b[^?]*\bwinter\b|\bbreed\w*\b[^?]*\brabbits?\b[^?]*\bwinter\b|\bwinter\b[^?]*\bbreed\w*\b[^?]*\brabbits?\b",
     "Breeding rabbits in winter: they can, and many do, but kits born in the cold die easily if they scatter from the "
     "nest. Give a deep nest box packed with straw and her fur, set inside a sheltered spot or a garage below about "
     "20 F, and check the kits are in the nest each morning. Bucks can go infertile in hot weather, not cold, so late "
     "winter breedings often take well. Some keepers simply pause from December to February."),
    (r"\brabbits?\b[^?]*\b(?:eat|drink)\b[^?]*\bsnow\b|\bsnow\b[^?]*\brabbits?\b[^?]*\b(?:water|drink)\b",
     "Snow isn't enough water for a rabbit: melting it costs them body heat, and they can't eat enough of it. Give "
     "liquid water at least twice a day when it freezes, a crock swapped for a thawed one, or a heated bottle or bowl. "
     "A rabbit without water stops eating its hay too."),
    (r"\b(?:keep|make|get)\b[^?]*\b(?:the |my |a )?(?:rabbit )?hutch\b[^?]*\bwarm\w*\b|\bwarm\w*\b[^?]*\b(?:rabbit )?hutch\b|\bhutch\b[^?]*\bwinter\w*\b",
     "Keeping a hutch warm: rabbits handle cold well; it's wind and wet that harm them. Turn the hutch's back to the "
     "wind, cover three sides and the top with plywood or a tarp (leave air at the front), raise it off the ground, "
     "and pack in deep straw (not wet hay or shavings) that they can burrow into, changed when damp. A box inside it "
     "with a hole for a door holds their heat. Never a heat lamp: a fire risk."),
)


HORSES_COLD = (  # sweep 395: horses in winter (each went to the model; snow for water got the chickens'), checked with
    # RABBITS_COLD, first in `say`; a horse not drinking keeps sweep 142's own answer
    # sweep 433: horses in winter again (each went to the model)
    (r"\b(?:horses?|ponies|pony|mares?|geldings?)\b[^?]*\b(?:stay|be|live|left) out(?:side)?\b[^?]*\b(?:snow|winter|cold)\b",
     "Horses out in the snow: yes, a healthy horse with a full winter coat does well outside, often better than shut "
     "in a stuffy barn. What they need: a windbreak or a run-in shed to get out of wind and freezing rain, free-choice "
     "hay (digesting it warms them), and open water. Snow on a horse's back that isn't melting means the coat is "
     "insulating well. Old, thin, clipped or sick horses need a blanket and more care."),
    (r"\bhow (?:do|can) (?:i|you) (?:tell|know) if (?:my |the |a )?(?:horse|pony)\b[^?]*\bcold\b|\bis (?:my |the )?(?:horse|pony) (?:too )?cold\b",
     "Telling if a horse is cold: feel behind the elbow or under the blanket at the shoulder and flank; warm and dry "
     "is fine, cold skin is cold. A cold horse stands hunched with its tail clamped, may shiver, and loses weight. Ears "
     "feel cold on most horses in winter and mean nothing. A wet horse in wind chills fast. Give more hay first, then "
     "shelter, then a blanket."),
    (r"\brid(?:e|ing)\b[^?]*\b(?:horses?|pony|ponies|mare|gelding)\b[^?]*\b(?:in|through) (?:the )?(?:snow|cold|winter)\b|"
     r"\b(?:horses?|pony)\b[^?]*\b(?:snow|winter) rid(?:e|ing)\b",
     "Riding in snow: fine at a walk and an easy trot on footing you know, which makes good conditioning. Avoid ice "
     "and crusted snow (it cuts legs), and hidden holes and wire under snow. Snowball pads or barefoot hooves keep ice "
     "from packing. Warm up longer, walk the last 10 minutes so he comes back dry, and cool out a sweaty horse "
     "under a cooler before turnout; a wet coat in cold wind chills him."),
    (r"\b(?:horse|pony|mare|gelding)\b[^?]*\b(?:shivering|shaking|trembling)\b",
     "A shivering horse: take his temperature (normal 99 to 101 F). Normal and wet or thin, he's cold: get him out of "
     "wind and rain, dry him, give hay, and a blanket for a thin, old or clipped horse. Shivering with a fever, "
     "sweating, rolling, pawing, looking at his side or not eating is sickness or colic: call your vet."),
    (r"\b(?:horses?|ponies|pony|donkeys?|goats?|cows?|cattle|sheep)\b[^?]*\b(?:eat|drink|use)\b[^?]*\bsnow\b",
     "Snow isn't enough water for horses or other stock: a horse needs 10 to 12 gallons a day, about 10 times that in "
     "snow, and melting it burns the energy they need to stay warm. Too little water in winter is the main cause of "
     "impaction colic. Keep liquid water out every day, ideally at 45 to 65 F (a tank heater or heated bucket): "
     "they drink more of warmed water."),
    (r"\b(?:troughs?|stock tanks?|water tanks?)\b[^?]*\b(?:freez\w*|froze|frozen|ice|icing)\b|\b(?:freez\w*|froze|frozen)\b[^?]*\btroughs?\b",
     "Keeping a trough from freezing: a floating or sinking tank de-icer (the cord in a chew-proof sleeve, the "
     "outlet GFCI-protected), or heated buckets; a black trough set in the sun with a lid over part of it, or a "
     "floating ball the wind keeps moving, slows ice where there's no power. Break and scoop out ice twice a day "
     "otherwise. Check the de-icer daily: a stray shock keeps horses from drinking."),
    (r"\b(?:pull|take off|remove)\b[^?]*\b(?:horse'?s?|his|her)? ?shoes\b[^?]*\bwinter\b|\bshoes\b[^?]*\bwinter\b[^?]*\bhorses?\b|\bsnowballs?\b[^?]*\bhoo(?:f|ves)\b|\bhoo(?:f|ves)\b[^?]*\bsnowballs?\b|"
     r"\bsnow\b[^?]*\bball\w*\b[^?]*\bhoo(?:f|ves)\b",  # "snow balling in the hooves": sweep 433
     "Shoes in winter: many horses go barefoot from fall to spring: the hooves grow slower and snow balls up less in "
     "a bare hoof. Shod horses in snow pack ice balls in the shoe, which strains joints; snowball pads (rim or "
     "popper pads) and borium studs for grip help, or a coat of cooking spray or petroleum jelly on the sole before "
     "turnout. Keep up trims every 6 to 10 weeks either way, and pick the hooves daily."),
    (r"\b(?:should|do) (?:i|we) clip (?:my |the |our )?(?:horse|pony)\b|\b(?:body |trace |bib )?clip\w*\b[^?]*\b(?:horse|pony)\b[^?]*\bwinter\b",
     "Clipping a horse: only one that works hard enough to sweat in winter, so he dries quickly and doesn't chill. "
     "A trace or bib clip takes hair off the neck, chest and belly and leaves the back. A clipped horse then needs a "
     "blanket, always. A horse that mostly stands out in the field keeps his full coat: it's warmer than any blanket."),
    (r"\bhow cold is too cold\b[^?]*\b(?:horses?|ponies|pony)\b|\b(?:horses?|ponies|pony)\b[^?]*\btoo cold\b",
     "Horses handle cold well: with a full winter coat, hay and shelter from wind and wet, they're comfortable down "
     "to about 0 to 20 F, and fine well below that if dry. Wind and rain are the danger, since a wet coat loses its "
     "warmth. Give extra hay (digesting it warms them, about 2% more for each degree below 18 F), liquid water, and a "
     "windbreak; blanket a clipped, old, thin or sick horse."),
)


LAMBING = (  # sweep 397: lambing season (each went to the model), checked with RABBITS_COLD, first in `say`
    # sweep 439: kidding (each went to the model, or the birth signs for a CDT shot)
    (r"\b(?:cdt|tetanus|overeating|enterotoxemia)\b[^?]*\b(?:before|pregnan\w*|kidding|lambing|bred|due)\b|"
     r"\b(?:before|pregnan\w*|kidding|lambing)\b[^?]*\b(?:cdt|tetanus) (?:shot|booster|vaccine)\b",
     "A CDT booster before kidding or lambing: yes, about 4 weeks before she's due (3 to 6), so her colostrum carries "
     "the antibodies and protects the newborns from tetanus and overeating disease for their first weeks. The kids or "
     "lambs then get their own first CDT at about 4 to 6 weeks and a booster 3 to 4 weeks after. Ask your vet about "
     "selenium and vitamin E if your area is low in selenium."),
    (r"\b(?:dip|iodine|treat|clean)\w*\b[^?]*\bnavels?\b|\bnavels?\b[^?]*\b(?:dip|iodine)\b",
     "Dipping a newborn's navel: as soon as it's born and again in 12 to 24 hours, dip the whole cord in 7 percent "
     "iodine (or chlorhexidine) in a small cup or film canister, pressing it against the belly so it covers the stump. "
     "It dries the cord and keeps out navel ill. Trim a very long cord to 1 to 2 inches first. A swollen, hot or wet "
     "navel days later needs your vet."),
    (r"\b(?:keep|get)\w*\b[^?]*\b(?:newborn|baby|new) (?:goat |)?(?:kids?|lambs?)\b[^?]*\bwarm\b(?=[^?]*\b(?:goat|doe|lamb|kidding|lambing)s?\b|[^?]*\blambs?\b)|"
     r"\b(?:keep|get)\w*\b[^?]*\bnewborn (?:goat kids?|lambs?)\b[^?]*\bwarm\b|\b(?:keep|get)\w* (?:the |my |our )?lambs? warm\b",  # sweep 449
     "Keeping newborn kids or lambs warm: dry them well right away (towels, or let the dam lick them), get colostrum "
     "into them in the first hour (a fed kid makes its own heat), and give a draft-free pen deep in dry straw. Below "
     "freezing, a kid or lamb coat or a sweater sleeve helps. A heat lamp only if it's tied down with a guard, high "
     "out of reach and away from straw: they start many barn fires. A chilled, weak one gets warmed first, then fed."),
    # sweep 407: calving (it got "which animal?")
    (r"\b(?:need|have|ready|prepare|prep|kit|supplies)\b[^?]*\bcalving\b|\bcalving (?:kit|supplies|season)\b",
     "Getting ready for calving: a month ahead, the cows' scours and clostridial vaccines (by your vet's plan) and good "
     "feed and minerals, and a clean, dry, sheltered spot or pen. The kit: OB gloves and lube, calving chains or "
     "straps with handles, iodine for navels, towels, a bottle and tube feeder with frozen or powdered colostrum, a "
     "flashlight, and your vet's number. Normal: feet then nose within 30 minutes to an hour of the water bag; "
     "a heifer pushing an hour (a cow 30 minutes) with no progress, a tail, a head with no feet, or feet upside down "
     "is the time to call the vet."),
    (r"\btube[- ]?feed\w*\b[^?]*\b(?:lambs?|kids?|calf|calves)\b|\b(?:lambs?|kids?|calf|calves)\b[^?]*\btube[- ]?feed\w*\b|\btub(?:e|ing) (?:a |the )?(?:lamb|kid)\b",
     "Tube-feeding a lamb: only one that's warm (its mouth warm inside) but too weak to suck; a chilled lamb is "
     "warmed first, or the milk sits and kills it. Measure the tube from the mouth to the last rib and mark it. Hold "
     "the lamb upright, slide the tube gently over the tongue and down the left side; it should go easily, and the "
     "lamb shouldn't cough. Feel for it in the neck (two firm tubes means it's in the gullet). Then let colostrum, "
     "warmed to body heat, run in by gravity: about 50 ml per kg, up to 4 times a day. Pinch the tube as you pull "
     "it out. Have someone show you the first time if you can."),
)


HOG_DAY = (  # sweep 398: butchering day (each went to the model or "which animal?"), checked with RABBITS_COLD, first
    # sweep 442: pigs in winter (each went to the model, or "which animal?" for frozen food)
    (r"\b(?:how much|more)\b[^?]*\b(?:feed|food)\b[^?]*\b(?:pigs?|hogs?|feeders?|sows?)\b[^?]*\b(?:winter|cold)\b|"
     r"\b(?:pigs?|hogs?)\b[^?]*\b(?:eat|feed)\b[^?]*\bmore\b[^?]*\b(?:winter|cold)\b",
     "Feeding pigs in winter: about 10 percent more feed for every 10 degrees below about 50 F, since they burn it to "
     "stay warm (a grower eating 6 lb a day may need 7 to 8 in deep cold). Keep the feed dry and the water open: a "
     "pig without water stops eating. Deep straw bedding lets them waste less feed on heat."),
    (r"\b(?:pigs?|hogs?|sows?|piglets?)\b[^?]*\b(?:stay|be|live|go|left) out(?:side|doors)?\b[^?]*\b(?:snow|winter|cold)\b",
     "Pigs out in the snow: yes, grown pigs do fine outdoors in winter with a dry, draft-free shelter full of deep straw "
     "to burrow into and pile up together, out of the wind; they like to root in snow. What they can't take is wind "
     "and wet together, or a wet bed. Piglets and a lone pig need more care: they can't share heat."),
    (r"\b(?:pigs?|hogs?)\b[^?]*\b(?:eat|have|feed)\b[^?]*\bfrozen\b|\bfrozen (?:food|scraps|veg\w*|pumpkins?)\b[^?]*\b(?:pigs?|hogs?)\b",
     "Frozen food for pigs: thawed is best. Frozen scraps, squash or pumpkins are fine once they've thawed; a pig will "
     "chew a frozen pumpkin, but cold, icy food takes body heat to warm in winter. Never feed meat or scraps that "
     "touched meat (it spreads swine diseases, and it's illegal in many places), and nothing moldy."),
    (r"\bhow long\b[^?]*\b(?:pork|hogs?|pigs?|carcass)\b[^?]*\bhang\w*\b|\bhang\w*\b[^?]*\b(?:pork|hog|pig) (?:carcass|meat)\b|\bag(?:e|ing) pork\b",
     "Hanging pork: much shorter than beef, since pork doesn't gain from aging and its fat goes off. Chill the halves "
     "overnight, 24 hours at most, at 34 to 40 F, so the meat firms up and cuts cleanly, then cut and wrap or cure. "
     "Below freezing it can't set right and turns tough; above 40 F it spoils. No cold room: cut it the same day, "
     "and chill the pieces on ice."),
    (r"\b(?:pig'?s?|hog'?s?) head\b|\bhead cheese\b",
     "A pig's head: head cheese (souse) is the classic. Simmer the head (ears, snout and jowls too) with onion, "
     "bay and peppercorns 3 to 4 hours until the meat falls off; pick the meat, chop it, season it and pack it in a "
     "loaf pan with some of the strained broth, which sets to a jelly when chilled. The jowls also make guanciale or "
     "jowl bacon (cured like bacon), and the cheeks braise beautifully. The rest goes to stock or the dogs, cooked."),
    (r"\bbutcher\w*\b[^?]*\b(?:pigs?|hogs?)\b[^?]*\bwinter\b|\bwinter\b[^?]*\bbutcher\w*\b[^?]*\b(?:pigs?|hogs?)\b|\bbutcher\w*\b[^?]*\b(?:pigs?|hogs?)\b[^?]*\bcold\b",
     "Butchering a hog in winter: yes, it's the traditional time. A day of 28 to 40 F is ideal: the carcass chills "
     "fast with no flies, and hangs overnight without a cooler. Too cold and it freezes before it sets, so cover it "
     "or move it into a shed below about 25 F. Keep the scald water hot (145 to 150 F) longer on a cold day, and keep "
     "the meat from freezing until it's cut and wrapped."),
)


GEESE_COLD = (  # sweep 399: geese in winter (it got "which animal?"), checked with RABBITS_COLD, first in `say`
    # sweep 444: ducks in winter (each went to the model, the laying breeds for stopping, or "which animal?" for snow)
    (r"\b(?:ducks?|drakes?|hens?)\b(?=[^?]*\bducks?\b)[^?]*\b(?:stopp?e?d?|quit|not|aren'?t|isn'?t|won'?t) (?:laying|lay)\b|"
     r"\bducks?\b[^?]*\b(?:stopp?e?d?|quit|not|aren'?t|isn'?t|won'?t) (?:laying|lay)\b",
     "Ducks that stopped laying: short winter days are the usual reason (they need about 14 hours of light; many duck "
     "breeds lay through winter better than hens, but not all), then the molt in late summer or fall, stress, a move, "
     "or age (laying drops after 2 to 3 years). Check their feed is a layer or waterfowl feed with oyster shell on the "
     "side, and look for hidden nests: ducks lay at dawn, often in the bedding or outside."),
    (r"\bducks?\b[^?]*\b(?:out|outside|go out)\b[^?]*\bsnow\b|\bducks?\b[^?]*\bsnow\b[^?]*\b(?:okay|ok|fine|safe)\b",
     "Ducks out in the snow: yes, most ducks enjoy it, and their down and oily feathers keep them warm. Shovel a patch "
     "or lay straw over the snow so their feet aren't on it all day (it helps prevent frostbite), give them a windbreak, "
     "and keep the water open. Put them in at night, dry, on deep bedding."),
    (r"\bgeese\b[^?]*\b(?:shelter|coop|goose house|barn|inside)\b|\bgoose\b[^?]*\bshelter\b",
     "Geese in winter: very hardy. Most choose to stay out even in snow, so a simple three-sided shed or a windbreak "
     "with deep straw is enough, dry and out of the wind; shut them in at night where foxes or coyotes roam. They "
     "need liquid water deep enough to dunk their heads (a heated bucket or tub), and hay or grain plus a waterfowl "
     "feed when there's no grass. Never a heat lamp."),
)


def bee_answer(words: str) -> Optional[str]:
    """Pure logic. Keeping bees as his words ask (`BEES_FOUR`, a fourth round's narrow rows for brood, drones and
    selling honey, first, then `BEES_TWO`, the third round, and `BEES_HOW`, swarm signs and preventing swarms
    among them, then `BEES`, then `BEES_FIVE`, a hive that died and bees at a hummingbird feeder: sweep 133, then `BEES_SIX`, a queen not laying, a skunk, drones, an empty super, a mouse: sweep 152), or None; any other swarm question or the winter stays BEES_SWARM's and BEES_WINTER's in
    `say`."""
    said = str(words or "")
    first = next((answer for pattern, answer in BEES_FOUR + BEES_TWO + BEES_HOW if re.search(pattern, said, re.I)), None)
    if first:
        return first
    if re.search(r"\bswarm\w*\b", said, re.I):
        return None
    return next((answer for pattern, answer in BEES + BEES_FIVE + BEES_SIX if re.search(pattern, said, re.I)), None)


RABBIT_LITTERS_A_YEAR = (4, 5)  # bred back about 2 to 4 weeks after kindling
RABBIT_RAISED_A_LITTER = (6, 7)  # of 6 to 8 born, the kits raised to fryers
RABBIT_DRESSED_LB = (2, 2.5)  # a meat breed's fryer at 10 to 12 weeks


# a whitetail doe's young (the eighth review, 2026-12-03): the usual figures, said as such
DEER = ("A whitetail doe usually has 1 to 3 fawns, twins most often (a first-year doe often one), after about 200 days; "
        "fawns are born in late spring and early summer and are weaned by about 10 weeks. Your state's wildlife agency "
        "has its own herd's figures.")


def rabbits_a_year(words: str) -> str:
    """Pure logic. The fryers so many does (one unless counted) raise a year, and the meat they make."""
    said = str(words or "").lower()
    found = re.search(r"\b(\d{1,3}|one|two|three|four|five|six|ten)\s+(?:\w+\s+)?does\b", said)
    does = ({"one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "six": 6, "ten": 10}.get(found.group(1)) or
            int(found.group(1))) if found else 1
    low = does * RABBIT_LITTERS_A_YEAR[0] * RABBIT_RAISED_A_LITTER[0]
    high = does * RABBIT_LITTERS_A_YEAR[1] * RABBIT_RAISED_A_LITTER[1]
    who = f"{does} does" if does != 1 else "A doe"
    return (f"{who} raise{'s' if does == 1 else ''} about {low} to {high} fryers a year ({RABBIT_LITTERS_A_YEAR[0]} to "
            f"{RABBIT_LITTERS_A_YEAR[1]} litters each, about 6 or 7 kits raised a litter), about "
            f"{low * RABBIT_DRESSED_LB[0]:,.0f} to {high * RABBIT_DRESSED_LB[1]:,.0f} lb of meat dressed at 2 to 2 1/2 lb "
            "a fryer at 10 to 12 weeks. One buck serves up to about 10 does; a rest over the hottest weeks keeps them "
            "breeding well.")


COOP_CLEANING = ("Two ways, both fine: clean out the bedding every week or two, or the deep-litter method: add fresh "
                 "pine shavings or straw on top, turn it now and then, and clean it all out twice a year, spring and "
                 "fall; it composts in place and warms the coop in winter. Either way, scrape the roosts and droppings "
                 "board weekly, keep it dry and smelling of nothing (ammonia means it's time), and the old litter goes "
                 "to the compost, aged before the garden.")
# how cold and how hot is too much, by animal (a sweep, 2026-12-02: "how cold is too cold for goats?" and "how hot is
# too hot for chickens?" went to the model); dry, out of the wind and with open water is most of it
COLD = {
    "chicken": "Grown, feathered hens handle well below freezing, even below 0 F, if the coop is dry, draft-free at "
               "roost height and vented up high (damp air is what frostbites combs). Chicks need a brooder until "
               "they're feathered, about 6 weeks: about 95 F the first week, 5 F less each week after. Watch big combs below about 10 F (a dab of petroleum jelly helps) and "
               "keep the water open.",
    "duck": "Ducks handle cold better than hens, down well below 0 F, with dry straw, shelter from the wind and open "
            "water to dip their heads in; their feet can frostbite on bare ice, so straw over the run.",
    "goat": "Healthy grown goats with a winter coat handle 0 F and below if they're dry and out of the wind: a "
            "three-sided shelter facing away from the wind, deep dry bedding, extra hay (digesting it warms them) and "
            "unfrozen water. Rain and drafts are harder on them than cold. Newborn kids are the ones at risk: dried off "
            "and kept out of the wind, a kid coat or a safe heat source below about 20 F, and up nursing fast.",
    "sheep": "Sheep in full wool handle far below 0 F if dry and out of the wind; wet and windy is what chills them. "
             "Newborn lambs in any cold or wet weather need drying off, a jug out of the wind and to nurse within the "
             "hour; "
             "freshly shorn sheep need shelter for a few weeks.",
    "pig": "Pigs feel cold more than most: below about 40 F they need a draft-free shelter with deep straw to burrow in "
           "(several pigs pile together), and more feed. Piglets need about 85 to 95 F at first, a heat lamp or mat "
           "fixed well out of reach of the bedding.",
    "rabbit": "Rabbits handle cold far better than heat, down to about 0 F in a hutch out of the wind and wet, with "
              "extra hay to burrow in and water that's kept from freezing (swap bottles twice a day). Newborn kits need "
              "a well-bedded nest box; a kit out of the nest chills fast.",
    "cow": "Cattle with a dry winter coat handle 0 F and well below, with a windbreak and more hay (each degree below "
           "about 20 F wants more feed). Wet coats lose most of that. A newborn calf feels cold from about 50 "
           "F: in any cold or wet weather, and above all below freezing, it needs drying off, shelter and colostrum fast.",
}
HEAT = {
    "chicken": "Hens start to suffer above about 85 F and above 95 F it can kill: panting, wings held out and pale "
               "combs are the signs. Shade, cool water in several places (ice in it), air moving through the coop, and "
               "frozen treats or a shallow pan to stand in; no scratch grains on hot days, they add heat. Big, heavy "
               "breeds suffer most.",
    "duck": "Ducks handle heat if they have shade and water to get into: a kiddie pool in the shade and fresh water to "
            "drink. Panting and holding the wings out mean they're too hot.",
    "goat": "Goats handle heat better than cold wet, but above about 90 F they need shade, air moving and plenty of "
            "cool water; heavy panting, drooling or a goat that won't get up is heat stress (cool water on the legs "
            "and belly, and call the vet). Don't move or handle them in the heat of the day.",
    "sheep": "Sheep in full wool suffer above about 80 F: shade, water and shearing before summer; panting with the "
             "mouth open is heat stress.",
    "pig": "Pigs can't sweat, so above about 80 F they need shade and a wallow or a mister to stay wet; heat kills "
           "pigs faster than most. Panting and lying still are the signs; cool them with water, never ice cold.",
    "rabbit": "Rabbits suffer above about 85 F and can die of heat: shade, air moving, a frozen water bottle to lie "
              "against, and cool water. Panting, wet noses and lying stretched out are the signs; cool their ears with "
              "a damp cloth and call the vet.",
    "cow": "Cattle feel heat above about 80 F when it's humid: shade, plenty of water (they drink twice as much), "
           "and working them only early in the morning. Panting with the mouth open is serious.",
}

WORMING = ("Worm goats by need, not by the calendar: check their eyelids with the FAMACHA chart (pale pink to white "
           "means barber pole worm anemia) every 2 to 4 weeks in warm months, and have a fecal egg count done (your vet "
           "or a kit) before and after a wormer to see it worked. Dose only the ones that need it, by weight, with what "
           "your vet advises; worming the whole herd on a schedule breeds resistant worms. Rotating pasture and not "
           "grazing below 4 inches cuts worms the most.")

# which animal to get (a sweep of decisions, 2026-12-01: "should I get goats or pigs?" went to the model): what each
# gives, what starting costs, its year's feed, the daily work, the room, and the catch; typical late-2026 figures
PROFILE = {
    # animal: (what it gives, starting (low, high, what), the year's feed (low, high, for what), the daily work, the
    # room, the catch)
    "chicken": ("eggs (about 5 a week a hen) and meat from extra roosters", (300, 1500, "for a coop and 6 hens"),
                (150, 250, "for 6 hens"), "10 minutes a day: feed, water, eggs, shut the door at dusk",
                "4 square feet a hen inside, 10 in the run", "predators: the coop must be tight"),
    "rabbit": ("meat (about 13 fryers a year a doe, lean white meat) and manure that goes straight on the garden",
               (200, 500, "for 2 does, a buck and their hutches"), (150, 250, "for the trio's pellets and hay"),
               "10 minutes a day; butchering is small and quiet", "a hutch about 30 by 36 inches each",
               "heat over 85 F is hard on them: shade and cool water"),
    "pig": ("about 130 lb of pork a pig from spring to fall", (75, 150, "a feeder pig, plus fence and a shelter"),
            (250, 250, "a pig, its 725 lb of feed"), "15 minutes a day, for about 6 months, then done",
            "about 50 square feet a pig, or rotated pasture with electric fence",
            "strong fence (they root under and out); buy two, they do better together"),
    "goat": ("milk (about 1,800 lb a doe over 10 months), kids to sell or raise, brush cleared",
             (500, 1000, "for two does, plus fence and a shelter"), (300, 575, "a doe"),
             "milking twice a day, every day, for 10 months of the year",
             "15 to 20 square feet each inside, 200 or more outside",
             "fence: 4 to 5 feet and tight, or they're out; and worms"),
    "duck": ("eggs (many breeds out-lay hens, and lay through winter) and meat", (300, 1000, "for a house and 6 ducks"),
             (175, 275, "for 6"), "10 minutes a day, plus clean water to dunk in",
             "4 to 6 square feet inside, 10 to 15 outside", "wet and messy: water spilled everywhere"),
    "cow": ("milk (4 to 6 gallons a day at the peak) or a year's beef", (1500, 3000, "plus fence, shelter and hay "
                                                                              "storage"),
            (1200, 2100, "mostly hay"), "milking twice a day, or feeding and water for beef",
            "1.5 to 2 acres of good pasture", "the most money and the most milk: plan where it all goes"),
}
START_WITH = ("Start with chickens: the cheapest to begin, 10 minutes a day, eggs within months, and the coop teaches "
              "you predators and fencing. Then meat birds or rabbits (meat in weeks, small and quiet to butcher), then "
              "a pair of pigs for a season (strong fence, done by fall). Goats and a cow come last: milking is twice a "
              "day, every day. Build the shelter and fence before any animal comes home.")


def compare(names: list) -> str:
    """Pure logic. The animals his words name side by side (what each gives, the start, the year's feed, the daily work,
    the room, the catch), and what decides between them."""
    from core.region import money

    def span(low: float, high: float) -> str:
        """"$300 to $1,500", or one figure when they're the same."""
        return money(low, ",.0f") if low == high else f"{money(low, ',.0f')} to {money(high, ',.0f')}"

    parts = []
    for name in names:
        gives, (s_low, s_high, s_what), (f_low, f_high, f_what), work, room, catch = PROFILE[name]
        parts.append(f"{name.capitalize()}s: {gives}. Starting: {span(s_low, s_high)} {s_what}; feed a year: "
                     f"{span(f_low, f_high)} {f_what}; {work}; {room}. The catch: {catch}.")
    tail = (" Which fits is what you want most (eggs, meat, milk), the time you have each day, and whether the fence "
            "and shelter are built: say \"what animals should I start with?\" for an order.")
    return " ".join(parts) + tail


_YOUNG = {"kids": "goat", "kid": "goat", "kits": "rabbit", "kit": "rabbit", "piglets": "pig", "piglet": "pig",
          "lambs": "sheep", "lamb": "sheep", "calves": "cow", "calf": "cow", "chicks": "chicken", "ducklings": "duck"}

_MONTHS = ("january", "february", "march", "april", "may", "june", "july", "august", "september", "october",
           "november", "december")


def animal_in(words: str, table: dict) -> Optional[str]:
    """Pure logic. The table's animal his words name, or None ("does" is a goat only where breeding or carrying is
    asked, never "how long does it take" or "how many piglets does a sow have": the verb "does", before its subject,
    is taken out first)."""
    said = re.sub(r"^\s*(?:hey mia,? )?(?:how (?:long|old|many|much)|when|what)\s+(?:does|do|is|are|can|should)\b",
                  "", str(words or ""), flags=re.I)
    # "does" as the verb ("how many piglets does a sow have?", "how much space does a pig need?") is never a goat
    # doe (the review, 2026-12-01)
    said = re.sub(r"\bdoes\s+(?=(?:a|an|my|the|our|your|it|she|he|her|his|this|that|each|one|every)\b)", "", said,
                  flags=re.I)
    for name, row in table.items():
        pattern = row[0] if isinstance(row, tuple) else name
        if re.search(rf"\b(?:{pattern})\b", said, re.I):
            return name
    return None


def bred_on(words: str, today: date) -> Optional[date]:
    """Pure logic. The breeding date his words give ("bred on March 3", "bred 3/14", "on the 3rd of March"): in the
    year he says, else the last year (a date ahead of today is last year's), else ahead when it's planned ("will be
    bred on December 15"); None when there's none or it's no real date (Feb 29 in a common year)."""
    said = str(words or "").lower()
    month = day = None
    named = re.search(r"\b(" + "|".join(m[:3] for m in _MONTHS) + r")[a-z]*\.?\s+(\d{1,2})(?:st|nd|rd|th)?\b", said)
    if named:
        month, day = [m[:3] for m in _MONTHS].index(named.group(1)) + 1, int(named.group(2))
    else:
        other = re.search(r"\b(\d{1,2})(?:st|nd|rd|th)? of (" + "|".join(m[:3] for m in _MONTHS) + r")[a-z]*\b", said)
        slash = re.search(r"\b(\d{1,2})/(\d{1,2})\b", said)
        if other:
            day, month = int(other.group(1)), [m[:3] for m in _MONTHS].index(other.group(2)) + 1
        elif slash:
            month, day = int(slash.group(1)), int(slash.group(2))
    if not month:
        return None
    year = re.search(r"\b(20\d{2})\b", said)  # a year he says is his (the review: "bred may 1st 2025")
    planned = bool(re.search(r"\b(?:will be|going to|gonna|plan(?:ning)? to|if i) (?:be )?breed|\bwill be bred\b|"
                             r"\bto be bred\b", said))
    try:
        if year:
            return date(int(year.group(1)), month, day)
        when = date(today.year, month, day)
        if planned:  # a breeding ahead: this year's date, or next year's once it's passed
            return when if when >= today else date(today.year + 1, month, day)
        return when if when <= today else date(today.year - 1, month, day)
    except ValueError:  # Feb 29 in a year without one, a 31st in a short month: no date
        return None


def due_date(animal: str, bred: date, today: date) -> str:
    """Pure logic. The due date and window from a breeding date, and the days left (or past); a planned breeding's
    due date ahead; one long past (a month beyond the window) said as born by now, never "past due"."""
    typical, low, high = GESTATION[animal][1]
    due = bred + timedelta(days=typical)
    left = (due - today).days
    when = f"{due:%B} {due.day}"
    if (today - (bred + timedelta(days=high))).days > 30:  # long past: she'll have given birth (the review)
        return (f"Bred {bred:%B} {bred.day}, she was due about {when}, {-left} days ago; she'll have given birth by now. "
                "If she hasn't, she didn't take, or the date was off: ask your vet to check her.")
    if bred > today:
        lead = f"Bred {bred:%B} {bred.day} as planned, she'll be due about {when}, {left} days from now"
        return lead + (f" (anywhere from {(bred + timedelta(days=low)):%B} {(bred + timedelta(days=low)).day} to "
                       f"{(bred + timedelta(days=high)):%B} {(bred + timedelta(days=high)).day}).")
    tail = (f", {left} days from now" if left > 0 else "" if left == 0 else f", {-left} days ago: past due")
    due_said = "due today" if left == 0 else f"due about {when}{tail}"
    return (f"Bred {bred:%B} {bred.day}, she's {due_said} (anywhere from {(bred + timedelta(days=low)):%B} "
            f"{(bred + timedelta(days=low)).day} to {(bred + timedelta(days=high)):%B} {(bred + timedelta(days=high)).day}).")


# what the animals can eat (a livestock sweep, 2026-12-10: "can chickens eat potato peels?" went to the model): the
# food's words, then each animal's verdict (chicken covers hens and ducks); a food or animal not here is the model's
_EATERS = (("chicken", r"chickens?|hens?|chicks?|roosters?|pullets?|ducks?|ducklings?|poultry|flock"),
           ("goat", r"goats?|goat kids|bucklings?|doelings?"),  # never "kids" or "does": people and a verb
           ("pig", r"pigs?|hogs?|piglets?|sows?"),  # sweep 353: it had been inside the comment above, so pigs were never read
           ("rabbit", r"rabbits?|bunn(?:y|ies)"), ("dog", r"dogs?|pupp(?:y|ies)"),
           ("cow", r"cows?|cattle|calf|calves|steers?|heifers?"), ("horse", r"horses?|ponies|pony|donkeys?"),
           ("cat", r"cats?|kittens?|kitty"))  # a cat (sweep 182: "can cats eat tuna?" went to the model)
CAN_EAT = (
    (r"tuna|canned fish|sardines?",
     {"cat": "a little now and then, packed in water, not oil or brine; not as its food, since tuna alone lacks what "
             "a cat needs and too much brings mercury", "dog": "a little plain tuna in water now and then, yes; not "
             "often (mercury)", "chicken": "a little, yes", "pig": "a little, yes"}),
    (r"potato (?:peels?|skins?|peelings)|raw potato(?:es)?|green potato(?:es)?",
     {"chicken": "cooked peels, yes; raw peels and anything green or sprouted, no (solanine)",
      "goat": "no: raw peels and green or sprouted potato carry solanine", "pig": "cooked, yes; raw and green, no",
      "rabbit": "no", "dog": "cooked plain potato, a little; raw or green, no",
      "cow": "a few cooked, yes; green or sprouted, no", "horse": "no"}),
    (r"tomato (?:plants?|leaves|vines?|stems?)",
     {"chicken": "no to the leaves and vines (solanine); ripe tomatoes, yes, as a treat",
      "goat": "no to the leaves, vines and green fruit (solanine): a nibble rarely harms, a bellyful can; ripe "
              "tomatoes, yes, as a treat", "pig": "ripe fruit, yes; the vines and leaves, no",
      "rabbit": "no", "dog": "no to the plant; a ripe tomato, a little", "cow": "no to the vines", "horse": "no"}),
    # sweep 590: bananas and their peels (it went to the model)
    (r"banana peels?|banana skins?|bananas?",
     {"chicken": "yes, the fruit as a treat; the peel too, chopped small, washed, and organic if you can (peels hold "
                 "spray)", "goat": "yes, the fruit and the peel, a little as a treat",
      "pig": "yes, the fruit and the peel", "rabbit": "a small slice of the fruit now and then (it's sugary); not the "
      "peel", "horse": "yes, a banana as a treat, peeled or not, a piece at a time", "cow": "yes, a few as a treat",
      "dog": "a few slices of the fruit, yes; not the peel (hard to digest)", "cat": "a tiny bite at most; cats "
      "don't need fruit"}),
    (r"avocados?",
     {k: "no: avocado (the skin, pit and leaves most) carries persin, which can kill birds and harm the heart"
      for k in ("chicken", "goat", "rabbit", "horse", "cow")} | {"pig": "no: persin in the skin, pit and leaves",
                                                                "dog": "no: the pit and skin; keep it away"}),
    (r"chocolate|cocoa",
     {k: "no: theobromine in chocolate is poison to animals, dark chocolate and cocoa most" for k in
      ("chicken", "goat", "pig", "rabbit", "cow", "horse")} | {"dog": "no: chocolate poisons dogs (dark and baking "
                                                               "chocolate worst); if one ate some, call a vet now"}),
    # sweep 353: the Christmas table and the tree's plants (each went to the model)
    (r"hams?|ham bones?|bacon",
     {"dog": "a small bite of lean ham at most: it's salty and fatty enough to bring on pancreatitis, and never a "
             "cooked ham bone, which splinters", "pig": "no: never feed pigs pork or meat scraps (it spreads disease, "
             "and in many places it's against the law)", "chicken": "a little, now and then; it's salty",
      "goat": "no: goats don't eat meat", "rabbit": "no: rabbits don't eat meat", "cow": "no", "horse": "no",
      "cat": "a small bite of lean ham at most: it's salty and fatty; never a cooked bone"}),
    (r"poinsettias?",
     {k: "it's only mildly toxic: the sap can cause drooling, vomiting or an upset stomach, rarely worse. Keep it "
         "out of reach, and call a vet if one ate a lot or seems unwell"
      for k in ("dog", "cat", "chicken", "goat", "pig", "rabbit", "cow", "horse")}),
    (r"holly|mistletoe|lil(?:y|ies)|amaryllis",
     {k: "no: holly, mistletoe and amaryllis can make an animal very sick, and lilies are deadly to cats even in "
         "small amounts; call a vet if one ate some"
      for k in ("dog", "chicken", "goat", "pig", "rabbit", "cow", "horse")} | {
         "cat": "no: lilies (even the pollen or the vase water) cause kidney failure in cats, so a cat that touched one "
                "needs a vet now; holly, mistletoe and amaryllis make them very sick too"}),
    (r"grapes?|raisins?",
     {"chicken": "yes, a few, cut up", "goat": "yes, a few as a treat", "pig": "yes, a few", "rabbit": "a grape or "
      "two now and then", "dog": "no: grapes and raisins can cause kidney failure in dogs, even a few; call a vet if "
      "one ate some", "cow": "a few, yes", "horse": "a few, yes"}),
    (r"onions?|garlic",
     {"chicken": "a little, yes; a lot can upset them and taints the eggs' taste", "goat": "a little, yes",
      "pig": "a little, cooked, yes", "rabbit": "no", "dog": "no: onions and garlic damage a dog's red blood cells",
      "cow": "a little, yes", "horse": "no"}),
    (r"(?:wilted |dried |wild )?cherry (?:leaves|branches|trees?)|(?:peach|plum|apricot) (?:leaves|branches)",
     {k: "no: wilted cherry, peach and plum leaves make cyanide and can kill in hours; fresh green ones are less "
      "dangerous but keep them away" for k in ("goat", "cow", "horse", "pig", "rabbit", "chicken")}),
    (r"rhododendrons?|azaleas?|mountain laurel|yews?|oleanders?",
     {k: "no: this is one of the plants most deadly to livestock; if one ate some, call a vet now" for k in
      ("goat", "cow", "horse", "pig", "rabbit", "chicken", "dog")}),
    (r"bread",
     {"chicken": "a little stale bread as a treat, never moldy, and not as a staple: it fills them without feeding "
                 "them", "goat": "a little, never moldy; too much can bloat them", "pig": "yes, never moldy",
      "rabbit": "no", "dog": "plain, a little", "cow": "a little, never moldy", "horse": "a little, never moldy"}),
    (r"(?:raw |dry |dried |uncooked )beans?",
     {k: "no: raw dry beans carry a toxin (lectin); cook them well first" for k in
      ("chicken", "goat", "pig", "rabbit", "dog", "cow", "horse")}),
    (r"apples?|apple (?:cores?|peels?|scraps)",
     {k: "yes, as a treat; the seeds carry a little cyanide, harmless in a few cores" for k in
      ("chicken", "goat", "pig", "rabbit", "dog", "cow", "horse")}),
    (r"moldy|mouldy|spoiled|rotten",
     {k: "no: moldy food can carry toxins that make animals very sick" for k in
      ("chicken", "goat", "pig", "rabbit", "dog", "cow", "horse")}),
    (r"rhubarb(?: leaves)?",
     {k: "no: rhubarb leaves carry oxalic acid" for k in ("chicken", "goat", "pig", "rabbit", "dog", "cow", "horse")}),
    # lettuce (sweep 541, 2026-12-30: "can rabbits eat lettuce" got "I don't have that food")
    (r"(?:iceberg |romaine |leaf )?lettuce",
     {"rabbit": "romaine and other dark leaf lettuce, yes, a handful a day once they're used to greens; not iceberg "
                "(little food, and it loosens their gut), and no greens for kits under about 12 weeks",
      "chicken": "yes, a treat", "goat": "a little, yes", "pig": "yes", "dog": "a little plain, yes",
      "cow": "a little, yes", "horse": "a little, yes"}),
)
_CAN_EAT_ASK = re.compile(r"\b(?:can|could|should|do|will)\b[^?]*\b(?:eat|have|be fed|feed|give)\b|\b(?:safe|ok(?:ay)?|bad|"
                          r"toxic|poisonous|harmful|good)\b[^?]*\b(?:for|to)\b|\bfeed\b[^?]*\b(?:to )?(?:my|the|our)\b", re.I)


# "can my dog eat bananas?", "can I give corn to my pigs?", "is X safe for goats?": asked as whether it may eat it
_FOOD_ASKED = re.compile(r"^\s*(?:hey mia,? )?(?:(?:can|could|should|do|will) (?:i |we )?(?:my |the |our )?[a-z]+(?: and "
                         r"[a-z]+)? (?:eat|have|be fed)\b|(?:can|should) (?:i|we) (?:feed|give)\b(?![^?]*\bhow much\b)|"
                         r"(?:is|are)\b[^?]*\b(?:safe|ok(?:ay)?|bad|toxic|poisonous|harmful) (?:for|to)\b)", re.I)


def can_eat(words: str) -> Optional[str]:
    """Pure logic. "Can chickens eat potato peels?": each named animal's verdict on the food his words name
    (`CAN_EAT`, the first food found, `_EATERS`' animals in the order he names them), or None when the question,
    the food or the animal isn't one these know."""
    said = str(words or "")
    if not _CAN_EAT_ASK.search(said):
        return None
    hits = sorted((m.start(), key) for key, pattern in _EATERS
                  for m in [re.search(rf"\b(?:{pattern})\b", said, re.I)] if m)
    if not hits:
        return None
    for pattern, verdicts in CAN_EAT:
        food = re.search(rf"\b(?:{pattern})\b", said, re.I)
        if not food:
            continue
        name = food.group(0).lower()
        said_of = [f"{name.capitalize() if i == 0 else name} for {key}s: {verdicts[key]}."
                   for i, key in enumerate(k for _at, k in hits if k in verdicts)]
        if said_of:
            return " ".join(said_of)
    return None


_VET_NOW = ("Call your vet or an emergency vet now, or an animal poison control line, with the dog's weight and what "
            "and how much it ate and when; don't make it throw up unless they tell you to. ")
_PET = r"(?:dog|dogs|puppy|pup|cat|cats|kitten)"
# Dogs and cats (a pet sweep, 2026-12-10: 19 of 20 went to the model, and "my dog ate rat poison" had got a
# person's poisoning steps). An animal's emergency is the vet's, never the person's number. Checked in order.
PETS = (
    (r"\b" + _PET + r"\b[^?]*\b(?:ate|eaten|got into|chewed|licked|drank|swallowed)\b[^?]*\b(?:chocolate|cocoa|brownies?)\b",
     _VET_NOW + "Chocolate is poison to dogs and cats, dark and baking chocolate worst: vomiting, a racing heart, "
     "tremors and seizures can come 6 to 12 hours later, so don't wait for signs."),
    (r"\b" + _PET + r"\b[^?]*\b(?:ate|eaten|got into|chewed|swallowed)\b[^?]*\b(?:xylitol|sugar[- ]free gum|gum|grapes?|"
     r"raisins?|onions?|garlic|ibuprofen|advil|tylenol|acetaminophen|aleve|naproxen|pills|medicine|meds)\b",
     _VET_NOW + "Xylitol (sugar-free gum, some peanut butters) drops a dog's blood sugar within an hour; grapes and "
     "raisins can shut down its kidneys; onions and garlic damage its blood; people's pain pills poison dogs and "
     "cats (Tylenol kills cats). Don't wait for signs."),
    (r"\b" + _PET + r"\b[^?]*\b(?:ate|eaten|got into|chewed|licked|drank|swallowed)\b[^?]*\b(?:antifreeze|coolant|rat "
     r"poison|mouse poison|rodenticide|bait|slug bait|snail bait|fertili[sz]er|weed killer|insecticide|pesticide)\b",
     _VET_NOW + "Antifreeze and rat poison are life-and-death in hours: antifreeze shuts down the kidneys (treatment "
     "works only early), rat poison can stop the blood clotting days later. Bring the package."),
    (r"\b(?:give|giving|gave)\b[^?]*\b" + _PET + r"\b[^?]*\b(?:tylenol|acetaminophen|ibuprofen|advil|motrin|aleve|naproxen|"
     r"aspirin|pain (?:pills?|meds|medicine|killers?))\b",
     "No: never people's pain pills without the vet's say. Ibuprofen and naproxen cause stomach bleeding and kidney "
     "failure in dogs at small doses, and Tylenol (acetaminophen) kills cats and harms dogs' livers. Already given: "
     "call your vet or an animal poison control line now. For pain, the vet has dog-safe medicines."),
    (r"\bporcupine\b|\bquills?\b",
     "Porcupine quills: to the vet today. Most dogs need sedation to have them all out, including ones in the mouth and "
     "throat, and a quill left in works deeper. Don't cut them (it makes them harder to pull). Keep the dog from pawing "
     "at its face. A few in the muzzle of a calm dog: pliers, pulled straight out quickly at the base, then a vet check."),
    # sweep 425: leftover turkey meat for a dog (it got "which animal?"); bones stay the row below
    (r"^(?![^?]*\bbones?\b)(?:[^?]*\bturkey\b[^?]*\b" + _PET + r"\b|[^?]*\b" + _PET + r"\b[^?]*\bturkey\b)",
     "Turkey for a dog: plain cooked white meat, no skin, no bones, in small pieces, is fine as a treat. Skip the skin, "
     "fat, gravy and stuffing: the fat can bring on pancreatitis, and onion, garlic, grapes and raisins in the trimmings "
     "are poisonous to dogs. Cooked bones splinter: never give them, and call your vet if one was swallowed."),
    (r"\b(?:cooked |chicken |turkey |pork |rib )?bones?\b[^?]*\b" + _PET + r"\b|\b" + _PET + r"\b[^?]*\b(?:chicken|turkey|"
     r"cooked|pork|rib) bones?\b",
     "Cooked bones, chicken and turkey above all, splinter and can cut or block a dog's gut: never feed them. Already "
     "ate one: watch two or three days for vomiting, a hard belly, straining, blood in the stool or not eating, and call "
     "the vet if any. Raw meaty bones under supervision are what some feed; never cooked."),
    (r"\b" + _PET + r"\b[^?]*\b(?:limping|limp|lame|won'?t put weight)\b",
     "A limping dog: check the paw first (a thorn, a cut pad, a torn nail, ice between the toes), then feel up the leg "
     "for heat or swelling. Rest it, short leashed walks only, a day or two. To the vet today if it won't put any "
     "weight on it, the leg hangs wrong, it's swollen or hot, or it cries when touched; never people's pain pills."),
    # sweep 608: hairballs (it went to the model)
    # "is throwing up hairballs", said as it happens, keeps the throwing-up row below (sweeps 6, 25 and 127)
    (r"^(?![^?]*\b(?:throwing up|threw up|vomit\w*|puking)\b)[^?]*\bhair ?balls?\b",
     "Hairballs: a cat swallows loose fur grooming, and most passes; bringing one up now and then (a tube of fur, with "
     "some hacking first) is normal, more so in long-haired cats and at shedding time. Fewer: brush it every day or "
     "two, a hairball food or a vet's hairball gel, and water (wet food, a fountain). To the vet if it's more than "
     "once or twice a month, it retches with nothing coming up, won't eat, is constipated or lethargic: that can be "
     "a blockage."),
    (r"\bcat\b[^?]*\b(?:throwing up|vomit\w*|threw up|puking)\b",
     "A cat throwing up: once now and then, often a hairball or eating too fast, is common; small meals and a "
     "hairball food help. To the vet the same day if it's more than once or twice in a day, there's blood, it won't eat "
     "or drink, it's lethargic, its belly hurts, or a male cat is straining in the litter box (a blocked bladder kills "
     "in a day or two)."),
    (r"\b" + _PET + r"\b[^?]*\b(?:scratch\w*|shak\w*)\b[^?]*\bears?\b|\bears?\b[^?]*\b" + _PET + r"\b[^?]*\bscratch",
     "A dog scratching its ears: usually yeast, bacteria, ear mites or allergies, or something in the ear (grass awns). "
     "Look: dark wax, a smell, redness or swelling mean the vet, who can tell which and give the right drops. Never "
     "cotton swabs down the canal. Floppy-eared dogs that swim: dry the ears after."),
    (r"\b(?:fleas?)\b[^?]*\b" + _PET + r"\b|\b" + _PET + r"\b[^?]*\bfleas?\b",
     "Fleas: treat every dog and cat in the house with a vet-recommended product (a monthly chewable or a spot-on), "
     "never a dog's product on a cat (permethrin kills cats). Wash the bedding hot, vacuum daily for a few weeks and "
     "throw the bag out: most of the fleas are eggs and larvae in the house. Keep treating for three months to break "
     "the cycle."),
    (r"\b" + _PET + r"\b[^?]*\btick\b|\btick\b[^?]*\b" + _PET + r"\b",
     "A tick on a dog: fine-tipped tweezers or a tick hook, grasped right at the skin, pulled straight out with steady "
     "pressure, no twisting; clean the spot. No matches, petroleum jelly or nail polish. Watch for weeks: lameness, "
     "fever or not eating can mean Lyme or another tick disease, so tell the vet. A monthly tick preventive helps."),
    (r"^(?![^?]*\b(?:cats?|kittens?|pupp(?:y|ies)|pups?|chocolate|grapes?|raisins?|xylitol)\b)(?:[^?]*\bhow much\b[^?]*\bfeed\b[^?]*\b" + _PET + r"\b|[^?]*\bhow much\b[^?]*\b" + _PET + r"\b[^?]*\beat\b)",
     "Feeding a dog: start with the chart on its food bag for its ideal weight, split into two meals, then adjust by "
     "its body: you should feel the ribs easily under a thin layer, with a waist seen from above. Working farm dogs "
     "need more, older and fixed ones less. Treats under 10 percent."),
    (r"\b(?:de-?worm|worm)\w*\b[^?]*\b" + _PET + r"\b|\b" + _PET + r"\b[^?]*\b(?:de-?worm|worm)\w*\b",
     "Deworming: puppies and kittens every 2 weeks from 2 to 12 weeks old, then monthly to 6 months. Adults: most "
     "monthly heartworm preventives also treat intestinal worms; otherwise a stool check or deworming every 3 months, "
     "more for farm dogs that hunt, eat carcasses or are around livestock. The vet's fecal test tells which worms."),
    (r"\b(?:bathe|bath|wash)\w*\b[^?]*\b" + _PET + r"\b",
     "Bathing a dog: about once a month, or when it's dirty or smelly; too often dries the skin. Dog shampoo, never "
     "people's (wrong pH), lukewarm water, rinse very well. Brushing between baths does more."),
    (r"\b" + _PET + r"\b[^?]*\beat\w*\b[^?]*\bgrass\b",
     "Dogs eating grass is common and mostly normal: they like it, or it's boredom or a mild upset stomach. It's a "
     "worry only if it vomits often, won't eat food, or has diarrhea or seems sick; and only on grass without weed "
     "killer or fertilizer."),
    (r"\b(?:trim|cut|clip)\w*\b[^?]*\b(?:dog|dogs|puppy|pup)'?s?\b[^?]*\bnails?\b|\b(?:dog|dogs|puppy|pup)'?s? nails?\b",
     "Trimming a dog's nails: sharp clippers or a grinder, a little at a time, cutting below the pink quick (on dark "
     "nails, in small slices until you see a grey-pink dot in the center). Treats throughout, a few nails a day if it "
     "hates it. A bleeding quick: styptic powder or cornstarch pressed on. About every 3 to 4 weeks."),
    # sweep 544: how much water a dog or cat drinks (the model's)
    (r"\bhow much water\b[^?]*\b(?:dogs?|pupp(?:y|ies)|cats?|kittens?)\b|\b(?:dogs?|cats?)\b[^?]*\bhow much water\b",
     "Water for a dog: about 1 oz per pound of body weight a day (a 50 lb dog about 6 cups), more in heat, after "
     "work or on dry food; a cat about 3.5 to 4.5 oz per 5 lb, less on wet food. Keep fresh water out all the time. "
     "A dog or cat suddenly drinking much more, or much less, for more than a day is worth a vet visit: it can be "
     "diabetes, kidney trouble or an infection."),
    (r"\bcats?\b[^?]*\b(?:milk|dairy)\b",
     "Cats and milk: most adult cats are lactose intolerant and get diarrhea from cow's milk. Water is all they need; "
     "lactose-free cat milk is a treat if you want one. Kittens need kitten formula, never cow's milk."),
    (r"^(?![^?]*\b(?:use|using|won'?t|outside)\b)[^?]*\blitter ?box\b",
     "The litter box: scoop it every day, and change all the litter and wash the box with mild soap (no ammonia or "
     "strong scents) every 1 to 2 weeks for clumping litter, weekly for clay. One box per cat plus one. A cat going "
     "outside the box, or a male straining with little coming out: the vet."),
    (r"\b(?:cold|warm|freezing|temperature)\b[^?]*\b" + _PET + r"\b|\b" + _PET + r"\b[^?]*\b(?:too cold|cold outside|in "
     r"the cold)\b",
     "Too cold for a dog outside: below about 45 F short-coated and small dogs start to feel it, below 32 F watch them "
     "closely, and below 20 F no dog should stay out long without a dry, draft-free, bedded shelter off the ground (and "
     "unfrozen water). Thick-coated breeds handle more. Shivering, lifting paws or slowing down: bring it in."),
    (r"\b" + _PET + r"\b[^?]*\b(?:chas\w*|kill\w*|after)\b[^?]*\b(?:chickens?|hens|ducks|livestock|goats|sheep)\b",
     "Stopping a dog chasing chickens: it's on a leash or behind a fence around them until it's trained. Teach "
     "\"leave it\" and a solid recall away from them first, then near the coop on a long line: calm or looking at you "
     "earns a treat, a lunge gets a firm \"leave it\" and a step away. Short daily sessions for weeks. Some breeds never "
     "become safe with birds alone; a dog that has killed one has learned it's fun."),
    (r"\b(?:shots|vaccines?|vaccinations?)\b[^?]*\b(?:puppy|puppies|dog|kitten)\b|\b(?:puppy|kitten)\b[^?]*\b(?:shots|"
     r"vaccines?)\b",
     "A puppy's shots: the core combination (distemper, parvo, adenovirus, parainfluenza) at about 6 to 8, 10 to 12 and "
     "14 to 16 weeks, and rabies at 12 to 16 weeks as your local law says; then boosters at a year. Leptospirosis is "
     "advised for farm dogs. Keep it away from unknown dogs and their ground until the series is done: parvo kills "
     "puppies."),
    (r"\b(?:house ?train|potty ?train|housebreak)\w*\b|\b(?:puppy|pup|dog)\b[^?]*\b(?:peeing|pooping|going|accidents) (?:in the house|inside|on the (?:floor|rug|carpet))\b",
     "House training a puppy: out first thing, after every meal, nap and play, and every 1 to 2 hours, to the same "
     "spot; praise and a treat the moment it goes. A crate when you can't watch it (dogs avoid soiling their bed). An "
     "accident: interrupt it calmly and take it out; never punish after the fact, and clean with an enzyme cleaner. "
     "Most are reliable by 4 to 6 months."),
)


# everyday dog and cat care (a second pet sweep, 2026-12-11: 32 of 40 went to the model); after PETS, so an
# emergency is always the vet's first; a cat's nails are checked here before PETS' dog nails could take them
PETS_HOW = (
    (r"\bhow (?:often|much) (?:should|do) (?:i|we|you) feed (?:my |the |a |our )?(?:puppy|pup)\b",
     "Feeding a puppy: a puppy food (large-breed puppy food for big breeds), 3 to 4 meals a day until about 4 months"
     ", then 3 a day to 6 months, then 2 a day. Start with the amount on the bag for its expected adult weight and a"
     "djust so you can feel its ribs but not see them. Pick up what's left after 15 minutes, and fresh water always."),
    (r"\bhow (?:often|much) (?:should|do) (?:i|we|you) feed (?:my |the |a |our )?(?:cat|kitten)\b|\bhow much (?:should|does|do) (?:my |the |a |our )?cats? eat\b",  # should eat: sweep 545
     "Feeding a cat: adults do well on 2 measured meals a day (the bag's amount for its ideal weight, adjusted so yo"
     "u can feel the ribs); kittens 3 to 4 small meals until 6 months, on kitten food. Some wet food helps them drin"
     "k enough. Fresh water always, away from the food bowl; many cats drink more from a fountain."),
    (r"\bhow (?:do|can|should) (?:i|we|you) crate train (?:my |the |a |our )?(?:dog|puppy|pup)\b|"
     r"\b(?:dog|puppy|pup) (?:cries|whines|barks|howls|keeps crying) in (?:the |its |his |her )?crate\b",
     "Crate training: a crate just big enough to stand, turn and lie down in. Make it the good place: treats and mea"
     "ls in it, door open at first, a chew toy only for the crate. Close the door for a minute while it eats, then l"
     "onger, and stay nearby, then step away. Let it out only when it's quiet. Never use the crate as punishment, an"
     "d not for longer than a puppy can hold it (about its age in months plus one, in hours)."),
    (r"\bhow (?:do|can|should) (?:i|we|you) (?:stop|keep) (?:my |the |a |our )?(?:dog|puppy|pup) (?:from )?pull\w* (?:on )?(?:the |its |his |her )?leash\b|\bhow (?:do|can|should) (?:i|we|you) (?:teach|train|get) (?:my |the |a |our )?(?:dog|puppy|pup) to walk (?:nicely )?on (?:a |the )?leash\b",
     "Leash pulling: never let pulling work. The moment the leash goes tight, stop and stand still (or turn and walk"
     " the other way); go on only when it's loose. Reward with a treat at your side when it walks there. Short sessi"
     "ons, before meals, after some play to burn energy. A front-clip harness helps a strong puller while it learns."),
    (r"\bhow (?:do|can|should) (?:i|we|you) (?:stop|keep) (?:my |the |a |our )?(?:dog|puppy|pup) (?:from )?jump\w* (?:up )?on (?:people|me|guests|visitors)\b|"
     r"\b(?:dog|puppy|pup) (?:jumps|keeps jumping) (?:on|up on) (?:people|everyone|guests|visitors|me|us)\b",
     "Jumping up: give it nothing for jumping: turn your back, arms folded, no talking. The moment all four feet are"
     " down, calm praise and a treat at its level. Teach sit as the way to say hello, and have visitors do the same."
     " Everyone in the house has to do it the same way."),
    (r"\bhow (?:do|can|should) (?:i|we|you) (?:teach|train|get) (?:my |the |a |our )?(?:dog|puppy|pup) to come(?: when (?:called|i call))?\b|\bhow (?:do|can|should) (?:i|we|you) teach (?:a )?recall\b|"
     r"\b(?:dog|puppy|pup) (?:won'?t|doesn'?t|will not|never) come (?:when (?:i )?call(?:ed)?|back)\b",
     "Teaching come: start inside with no distractions. Say its name and come in a happy voice once, back away, and "
     "give a great treat and praise when it arrives. Then in the yard on a long line (20 to 30 feet) so you can make"
     " sure it comes. Never call it to scold it or end the fun every time, and never chase it. Practice a few times "
     "a day before trusting it off-leash."),
    (r"\bhow (?:do|can|should) (?:i|we|you) (?:stop|keep) (?:my |the |a |our )?(?:dog|puppy|pup) (?:from )?bark\w* (?:at night|all night|at nothing)\b|\bwhy does (?:my |the |a |our )?(?:dog|puppy|pup) bark at night\b",
     "Barking at night: first find why: a wild animal or livestock trouble it hears, needing to go out, boredom, or "
     "being lonely. A long walk or play in the evening, a last trip out, sleeping inside or near you, and a fan or r"
     "adio for noise help. Don't yell (it sounds like joining in) or go to it every time it barks; reward quiet. A g"
     "uardian dog barking at predators is doing its job."),
    (r"\bhow (?:do|can|should) (?:i|we|you) clean (?:my |the |a |our )?(?:dog|puppy|pup)(?:'?s)? ears\b",
     "Cleaning a dog's ears: about once a month, more for floppy-eared or swimming dogs. Fill the ear with a vet ear"
     " cleaner, massage the base for 30 seconds, let it shake, and wipe what comes up with cotton or gauze; never a "
     "cotton swab down the canal. Redness, a bad smell, dark discharge, head shaking or pain mean an infection: the "
     "vet."),
    (r"\bhow (?:do|can|should) (?:i|we|you) (?:brush|clean) (?:my |the |a |our )?(?:dog|puppy|pup)(?:'?s)? teeth\b",
     "Brushing a dog's teeth: a dog toothpaste (never human; it can have xylitol, which poisons dogs) and a soft bru"
     "sh or finger brush. Start by letting it lick the paste, then brush the outsides of the back teeth in small cir"
     "cles for a few seconds, working up to 30 seconds a side. Daily is best, a few times a week still helps. Bad br"
     "eath, red gums or brown tartar: a vet cleaning."),
    (r"\bwhat (?:human )?foods? (?:are|is) (?:toxic|poisonous|bad|dangerous) (?:to|for) (?:dogs|my dog|cats|my cat|pets)\b|\bwhat (?:can'?t|shouldn'?t) (?:dogs|cats|my dog|my cat) eat\b",
     "Foods that poison dogs and cats: chocolate and cocoa, grapes and raisins (kidney failure in dogs), xylitol (su"
     "gar-free gum, candy, some peanut butter and toothpaste), onions, garlic and chives in any form, macadamia nuts"
     ", alcohol, caffeine and raw bread dough. Also risky: cooked bones (they splinter), fatty scraps (pancreatitis)"
     ", corn cobs (blockages). If one eats any of these, call your vet or an animal poison control line right away."),
    (r"\bhow (?:do|can|should) (?:i|we|you) (?:tell|know) (?:if|when) (?:my |the |a |our )?(?:dog|puppy|cat|kitten) is (?:sick|ill|in pain|not well)\b",
     "Signs a dog or cat is sick: not eating for a day (a cat that stops eating needs the vet within a day or two), "
     "vomiting or diarrhea more than once or with blood, low energy or hiding, drinking or peeing much more, limping"
     ", coughing, breathing hard at rest, pale gums, a swollen belly. The vet now, not tomorrow: trouble breathing, "
     "a bloated hard belly with retching that brings nothing up, a male cat straining to pee, a seizure, collapse, o"
     "r any poison eaten."),
    (r"\bhow much exercise (?:does|do) (?:my |the |a |our )?(?:dog|puppy|pup)s? need\b",
     "Exercise for a dog: most need 30 minutes to 2 hours a day, by breed and age. Working and herding breeds (borde"
     "r collies, heelers, shepherds) need the most and a job to think about; small and flat-faced breeds less, and g"
     "entle in heat. Puppies: short play sessions, no long runs until they've finished growing. A bored dog digs, ch"
     "ews and barks."),
    (r"\bhow (?:do|can|should) (?:i|we|you) introduce (?:a )?new (?:dog|puppy) to (?:my |the |a |our )?(?:other |older )?(?:dog|dogs|puppy|pup)|\bhow (?:do|can|should) (?:i|we|you) introduce (?:two )?dogs\b",
     "Introducing dogs: meet on neutral ground, both on loose leashes, walking side by side at a distance and gettin"
     "g closer. Let them sniff briefly, then move on, with praise for calm. At home pick up toys, bones and food bow"
     "ls at first, feed them apart, and supervise for the first couple of weeks. Stiff bodies, staring or growling: "
     "separate calmly and go slower."),
    (r"\bhow (?:do|can|should) (?:i|we|you) keep (?:my |the |a |our )?(?:dog|puppy|pup) warm (?:in (?:the )?winter|in the cold|outside)\b",
     "Keeping a dog warm: an insulated dog house just big enough for it, raised off the ground, door facing away fro"
     "m the wind with a flap, deep dry straw (not blankets, which get wet and freeze). Water that doesn't freeze (a "
     "heated bowl), more food in the cold, and a coat for short-haired, small or old dogs. Bring it in below about 2"
     "0 F, or sooner for small or thin-coated dogs. Wipe salt and ice off its paws."),
    (r"\bhow (?:do|can|should) (?:i|we|you) keep (?:my |the |a |our )?(?:dog|puppy|pup) cool (?:in (?:the )?summer|in the heat|when it'?s hot)\b",
     "Keeping a dog cool: shade and plenty of water always, walks early and late (if the pavement is too hot for you"
     "r hand for 7 seconds it's too hot for paws), a kiddie pool or wet towel. Never leave it in a parked car, even "
     "for minutes. Heavy panting, drooling, stumbling or vomiting is heatstroke: cool it with cool (not ice) water, "
     "especially belly and paws, and get it to a vet."),
    (r"\bhow (?:do|can|should) (?:i|we|you) (?:get|stop|keep) (?:my |the |a |our )?(?:dog|puppy|pup) (?:to stop |from )?dig\w*\b"
     r"|^\s*(?:my|our) (?:dog|puppy|pup) (?:keeps|is|won'?t stop) digg?\w*\b",  # said as it is (an eighth mixed sweep)
     "Stopping digging: most dogs dig from boredom, heat or to chase something underground. More exercise and toys, "
     "a shaded cool spot, and a sandbox of its own with toys buried in it that it's praised for using. Fill holes an"
     "d bury some of its own droppings or chicken wire just under the surface where it digs. Along a fence, it may b"
     "e trying to get out: bury wire along the bottom."),
    (r"\bhow (?:do|can|should) (?:i|we|you) socialize (?:a |my |the )?(?:puppy|pup|dog|kitten)\b",
     "Socializing a puppy: the key window is about 3 to 14 weeks, and it goes on to a year. Gently meet many people,"
     " calm dogs that are vaccinated, livestock, cars, noises, floors, handling of paws and ears, always with treats"
     " and never forced. Until its shots are done, avoid places strange dogs go (parks, pet store floors) but carry "
     "it out to see the world. A puppy class after its first shots helps."),
    (r"\bwhen (?:should|do|can) (?:i|we|you) (?:spay|neuter|fix) (?:my |the |a |our )?(?:dog|puppy|cat|kitten)\b|\bwhat age (?:should|do) (?:i|we) (?:spay|neuter)\b|"
     r"\bshould (?:i|we) (?:get|have) (?:my |the |our )?(?:dog|puppy|cat|kitten) (?:spayed|neutered|fixed)\b",  # should I: sweep 545
     "When to spay or neuter: ask your vet for your animal. Cats usually at about 4 to 6 months. Small dogs often ar"
     "ound 6 months; for large and giant breeds many vets now advise waiting until growth is done, about 12 to 18 mo"
     "nths, for their joints. A female spayed before her first or second heat has much less chance of mammary cancer"
     ". Low-cost clinics are common."),
    (r"\bhow often (?:does|do) (?:a |my )?(?:dog|puppy|cat|kitten)s? (?:need|get) (?:shots|vaccines|vaccinations|boosters)\b|\bwhat shots (?:does|do) (?:a |my )?(?:dog|puppy|cat|kitten)s? need\b"
     r"|\bwhen (?:should|does|do) (?:a |my |our )?(?:dog|cat)s? (?:get|need|have) (?:its |their |his |her )?(?:shots|vaccines|"
     r"vaccinations|boosters)\b"  # an adult's shots: sweep 593
     r"|\bhow often (?:does|do|should) (?:a |my )?(?:dog|puppy|cat|kitten)s? (?:need|get|have) (?:a |their |its )?rabies (?:shots?|vaccines?|vaccinations?|boosters?)\b",  # rabies: sweep 544
     "Shots: puppies and kittens get a series every 3 to 4 weeks from about 6 to 8 weeks old until about 16 weeks, t"
     "hen a booster at a year. After that the core shots (distemper-parvo for dogs, the FVRCP combo for cats) every "
     "1 to 3 years, and rabies every 1 or 3 years by the vaccine and your state's law (rabies is required by law nea"
     "rly everywhere). Your vet adds others (leptospirosis, Lyme, kennel cough) by how your animal lives; farm dogs "
     "usually need lepto."),
    (r"\bhow (?:do|can|should) (?:i|we|you) (?:litter (?:box )?train|train) (?:my |the |a |our )?(?:cat|kitten)(?: to use (?:a |the )?litter (?:box|pan))?\b",
     "Litter training a kitten: most already know; they just need to find it. A low-sided box with unscented clumpin"
     "g litter, in a quiet spot away from food. Set the kitten in it after meals, naps and play, and praise. One box"
     " per cat plus one. Scoop daily. Accidents: clean with an enzyme cleaner (so the smell doesn't call it back), n"
     "ever scold."),
    (r"\bhow (?:do|can|should) (?:i|we|you) (?:stop|keep) (?:my |the |a |our )?(?:cat|kitten) (?:from )?scratch\w* (?:the |my )?(?:furniture|couch|sofa|chair|carpet)\b|"
     r"\bhow (?:do|can) (?:i|we) (?:get|make) (?:my |the |our )?(?:cat|kitten) (?:to )?stop scratch\w* (?:the |my |our )?(?:furniture|couch|sofa|chair|carpet|rug)\b|"  # get: sweep 545
     r"\b(?:cat|kitten) (?:scratches|keeps scratching|is scratching|shreds|is shredding) (?:the |my |our )?(?:couch|sofa|furniture|chair|carpet|rug)\b",
     "Stopping a cat scratching furniture: give it something better. A tall, sturdy scratching post (sisal, tall eno"
     "ugh to stretch full length) right next to the furniture it uses, with catnip, plus a flat cardboard scratcher."
     " Cover the furniture spot with double-sided tape or foil for a few weeks. Trim its nails, and praise it on the"
     " post. Never declaw; it's amputating the toe ends."),
    (r"^(?![^?]*\b(?:dog|dogs|puppy)\b)[^?]*(?:\bhow (?:do|can|should) (?:i|we|you) introduce (?:a )?new (?:cat|kitten)\b|\bhow (?:do|can|should) (?:i|we|you) introduce (?:two )?cats\b)",
     "Introducing a new cat: slowly, over 1 to 3 weeks. The new cat starts in its own room with food, water and a bo"
     "x. Swap bedding so they learn each other's smell, feed them on either side of the closed door, then let them s"
     "ee each other through a cracked door or gate. Short supervised visits next, with treats. Hissing is normal; go"
     " back a step if there's fighting."),
    (r"\b(?:is it (?:ok|okay|good|a good idea) to (?:keep|get|have) (?:a )?barn cats?|should (?:i|we) (?:get|keep|have) (?:a )?barn cats?)\b|\bhow (?:do|can|should) (?:i|we|you) (?:take care of|care for|keep|look after|start) (?:a |my |our )?barn cats?\b",
     "Barn cats: yes, they're good mousers, especially in pairs. Spay or neuter and vaccinate them (rabies especiall"
     "y), since a barn colony grows fast. Feed them every day; a fed cat still hunts and stays put. Fresh water (hea"
     "ted in winter), a dry, draft-free shelter up off the ground with straw, and keep cat food up where raccoons ca"
     "n't reach. New cats stay shut in the barn 2 to 3 weeks so they learn it's home. Check them over when you feed."),
    (r"\bwhat (?:house ?)?plants are (?:poisonous|toxic|dangerous|bad) (?:to|for) (?:cats|my cat|dogs|my dog|pets)\b",
     "Plants poisonous to pets: lilies are the worst for cats; any part, even pollen or the vase water, can cause ki"
     "dney failure, so keep them out of the house entirely. Also sago palm (deadly to dogs and cats), oleander, azal"
     "eas, foxglove, lily of the valley, tulip and daffodil bulbs, dieffenbachia, pothos and philodendron, aloe, sna"
     "ke plant, and Christmas cherry. Safe ones include spider plants, Boston fern, Christmas cactus and African vio"
     "lets. If one chews a toxic plant, call your vet or an animal poison control line."),
    (r"\bhow (?:do|can|should) (?:i|we|you) give (?:my |the |a |our )?(?:dog|puppy|pup) (?:a )?(?:pill|tablet|medicine|meds)\b",
     "Giving a dog a pill: hide it in a bit of cheese, peanut butter (no xylitol) or a pill pocket, giving a plain t"
     "reat first and after so it doesn't get suspicious. If it won't: tilt its head up, open the jaw, put the pill f"
     "ar back over the tongue, close the mouth and stroke its throat until it swallows, then a treat. Check with the"
     " vet before hiding pills that shouldn't be crushed or given with food."),
    (r"\bhow (?:do|can|should) (?:i|we|you) give (?:my |the |a |our )?(?:cat|kitten) (?:a )?(?:pill|tablet|medicine|meds)\b",
     "Giving a cat a pill: try a pill pocket or a dab of tuna or wet food first. If not, wrap it in a towel (a burri"
     "to), tilt its head back until the jaw opens, drop the pill far back on the tongue, close the mouth and stroke "
     "the throat, then a few drops of water or a lick of wet food so it doesn't stick in the throat. A pill popper h"
     "elps. Ask the vet about liquid or a treat-flavored version if it fights."),
    # sweep 545: a cat's age in human years (the model's)
    (r"\bhow old is (?:my |the |a |our )?(?:cat|kitten) in (?:human|people) years\b|\bcat years (?:to|in|into) (?:human|people)\b|\bin cat years\b|\bcat'?s? age in (?:human|people) years\b",
     "A cat's age in human years: the first year is about 15, the second about 9 more (24 at two), then about 4 "
     "a year after that, so a 10-year-old cat is about 56 and a 15-year-old about 76. Indoor cats often live 15 to 20 "
     "years; barn and outdoor cats less. From about 10, a yearly vet check with blood work catches kidney and thyroid "
     "trouble early."),
    (r"\bhow old is (?:my |the |a |our )?(?:dog|puppy|pup) in (?:human|people) years\b|\bdog years to human years\b",
     "A dog's age in human years: the first year is about 15, the second about 9 more (24 at two), then about 4 to 5"
     " a year for small and medium dogs and 6 to 7 for large and giant breeds, which age faster. So a 10-year-old sm"
     "all dog is roughly 56, a 10-year-old big dog nearer 66 to 75."),
    (r"\bhow (?:do|can|should) (?:i|we|you) (?:pick|choose|get|find) (?:a |the right )?(?:livestock )?guardian dog\b|\bwhat (?:is|'s) the best livestock guardian (?:dog|breed)\b",
     "Picking a livestock guardian dog: a true guardian breed (Great Pyrenees, Anatolian Shepherd, Maremma, Akbash, "
     "Kangal), not a herding dog, which chases stock. Buy from working parents raised with stock like yours, at 8 to"
     " 12 weeks, or an adult already trained. Two dogs cover more ground and keep each other company once the first "
     "is trained. Expect barking at night, roaming without a good fence, and 1 to 2 years before it's trustworthy."),
    (r"\bhow (?:do|can|should) (?:i|we|you) (?:train|raise) (?:a |my |our )?(?:livestock )?guardian dog\b|\bhow (?:do|can|should) (?:i|we|you) train (?:a |my )?(?:great pyrenees|anatolian|maremma)\b",
     "Training a livestock guardian dog: raise the pup with the animals it will guard (in a pen inside their pen at "
     "first, so it bonds without being trampled), with little house life or play with people. Teach a few basics: it"
     "s name, come, leave it, and being handled for the vet. Correct any chasing, rough play or chewing on stock rig"
     "ht away, and supervise until it's 1 to 2 years old; young ones play too rough, especially with poultry. A good"
     " fence keeps it home."),
    (r"\bhow (?:do|can|should) (?:i|we|you) trim (?:my |the |a |our )?(?:cat|kitten)(?:'?s)? (?:nails|claws)\b|\bhow often (?:should|do) (?:i|we|you) (?:trim|clip|cut) (?:my |the |a |our )?(?:cat|kitten)(?:'?s)? (?:nails|claws)\b",  # how often: sweep 545
     "Trimming a cat's nails: when it's relaxed or sleepy. Hold a paw, press the pad gently so the claw comes out, a"
     "nd clip only the clear, sharp tip, well before the pink quick. One or two paws at a time is fine, with a treat"
     " after. Every 2 to 3 weeks. If you cut the quick, press styptic powder or cornstarch on it."),
)


# a third pet sweep (2026-12-13: 14 of 40 went to the model, and "how much should I feed my cat?" got the dog's
# feeding): training (leash pulling, barking, puppy biting, sit), a cat meeting a dog, a cat missing the litter box,
# why cats scratch, checking for ticks, peanut butter, how often to see the vet, scooting, dog smell in the house, a
# bored cat and how long a dog can be left. After PETS and PETS_HOW, so an emergency stays first.
PETS_THREE = (
    # a twenty-fifth mixed sweep (2026-12-14): dog and cat troubles said as they are
    # a sixtieth mixed sweep, 2026-12-15: dog, cat and small pet troubles said as they are
    (r"\b(?:dog|puppy)\b[^?]*\b(?:keeps? digging|digs|digging) (?:holes|up|in|under)\b|\b(?:dog|puppy)\b[^?]*\bdigging holes\b",
     "A dog digging holes: usually boredom, cooling off in the heat, chasing moles or voles, or trying to get "
     "out. More exercise and play, shade and water on hot days, and a digging pit of its own (loose sand with "
     "toys buried in it) where it's praised for digging. Bury chicken wire or rocks under favorite spots and "
     "along the fence line. Deal with burrowing animals if it's after them."),
    (r"\bhot spots?\b",
     "A hot spot (a red, wet, raw patch of skin a dog keeps licking or scratching): clip the hair around it so "
     "it can dry, clean it gently with a mild antiseptic like diluted chlorhexidine, pat dry, and keep the dog "
     "from licking it (a cone). Find the cause: fleas, allergies, an ear infection, or a wet coat that didn't "
     "dry. A big, spreading, smelly or very painful one needs the vet for medicine. Never put human ointments "
     "with zinc on it; dogs lick them off."),
    (r"\bcats?\b[^?]*\b(?:stopped eating|won'?t eat|isn'?t eating|not eating|off (?:its|her|his) food)\b",
     "A cat that stopped eating needs the vet within a day, two at most: a cat that doesn't eat for even a "
     "couple of days can get fatty liver disease, which can kill it. Look for a cause (vomiting, drooling or a "
     "bad tooth, straining in the litter box, hiding, a new food or stress) and tell the vet. A male cat "
     "straining to pee with little or nothing coming out is an emergency now. Meanwhile offer something "
     "tempting, warmed wet food or a little plain tuna."),
    (r"\b(?:cat|kitten|dog|puppy)'?s?\b[^?]*\beyes?\b[^?]*\b(?:watery|weepy|running|discharge|goopy|crusty|red|squinting)\b",
     "A cat with watery eyes: clear tears with sneezing is usually a cat cold (herpes or calicivirus), which "
     "often clears in a week or two: wipe the eyes with a soft cloth and warm water, and keep it eating. Yellow"
     " or green discharge, a swollen or red eye, squinting or holding it shut, a cloudy eye, or a kitten that "
     "stops eating needs the vet soon: an eye ulcer or infection can cost the eye."),
    (r"\bcats?\b[^?]*\b(?:keeps? |is )?bring\w* (?:in |home |me )?(?:mice|birds|rats|voles|chipmunks|dead (?:animals|things|mice|birds)|prey)\b",
     "A cat bringing in mice is natural hunting, and it's sharing its catch with its family. Don't punish it. "
     "To cut it down: play with it hard twice a day with a wand toy (ending with a treat to 'catch'), feed it "
     "more often, and keep it in at dawn and dusk when it hunts most. A bright, breakaway collar with a cover "
     "or bell warns birds. Wear gloves to clear up, and keep its worming and vaccines up to date, since prey "
     "carries worms."),
    (r"\bcats\b[^?]*\b(?:are |keep |started )?fight\w*\b|\b(?<!dog and )(?<!dog and the )(?:my |our |the )?cats (?:hate each other|don'?t get along)\b",
     "Cats fighting: play fighting is quiet, with turns and no hissing; real fights have hissing, growling, "
     "flattened ears and fur flying. Separate them with a blanket or a board, never your hands. Give each its "
     "own food, water, litter box (one per cat plus one), beds and high perches in different spots, so they "
     "don't have to share. If it started suddenly, one may be sick or in pain (the vet first), or upset by a "
     "cat outside. Reintroduce slowly, behind a door then a gate, with treats, if it keeps up."),
    (r"\bkittens?\b[^?]*\b(?:diarrhea|runny (?:poop|stool)|loose stool|scours)\b",
     "A kitten with diarrhea: worms, coccidia or giardia are common, as is a sudden food change or cow's milk "
     "(never give milk). Keep it warm and drinking, and offer its usual food. Take a fresh stool sample to the "
     "vet within a day or two for a test and the right dewormer. A kitten that's weak, vomiting, not eating, "
     "has blood in it, or seems dehydrated (sticky gums, skin that stays tented when pinched) needs the vet "
     "today: kittens dehydrate fast."),
    (r"\b(?:hamsters?|gerbils?|guinea pigs?|rats?|mice|ferrets?)\b[^?]*\b(?:is |keeps |are )?(?:biting|bites|nipping)\b",
     "A hamster biting: it's scared or was woken (they're up at night), or your hands smell like food. Wash "
     "your hands first, let it come to you, and scoop it from below with both hands instead of grabbing from "
     "above. Handle it a few minutes each evening, offering a treat from your palm, and it tames in a few "
     "weeks. A bite from a hamster that was tame can mean pain or illness, so check it over."),
    (r"\b(?:fish tank|aquarium|tank)\b[^?]*\b(?:water )?(?:is |got |went |turned )?(?:cloudy|milky|murky|green|smells?)\b|\b(?:fish tank|aquarium) water\b[^?]*\bcloudy\b",
     "Cloudy fish tank water: a white, milky cloud in a new tank is a bacterial bloom while the filter's "
     "bacteria grow; it clears in a week or two, so don't keep changing all the water. In an older tank: "
     "overfeeding (feed only what they eat in 2 minutes), too many fish, or a dirty filter. Do a 20 to 25% "
     "water change with dechlorinated water, vacuum the gravel, and rinse the filter sponge in tank water, "
     "never tap water. Green water is algae from too much light: cut it to 8 hours."),
    (r"\b(?:parakeet|budgie|parrot|cockatiel|bird|conure|lovebird)\b[^?]*\b(?:plucking|pulling out|picking at|losing) (?:its |her |his )?feathers\b|\bfeather[- ]plucking\b",
     "A parakeet plucking its feathers: first rule out mites or illness with an avian vet, since it can be skin"
     " trouble, parasites or poor diet. Then boredom and stress, the usual causes: more out-of-cage time and "
     "attention, toys to shred and forage in (rotated weekly), a companion bird for a parakeet, 10 to 12 hours "
     "of dark, quiet sleep, and a diet of pellets with vegetables, not seeds alone. Molting (feathers dropping "
     "evenly, new pin feathers coming in) is normal."),
    (r"\bguinea pigs?\b[^?]*\b(?:isn'?t eating|not eating|won'?t eat|stopped eating|off (?:its|her|his) food)\b",
     "A guinea pig that isn't eating is urgent: its gut needs food going through all the time, and it can go "
     "into GI stasis within a day. Take it to an exotic or small animal vet today. Look for drooling or "
     "overgrown teeth, no droppings, a bloated belly or sitting hunched. Keep unlimited hay in front of it, "
     "fresh water, and vitamin C every day (guinea pigs can't make it: bell peppers, or a vet's supplement)."),
    (r"\b(?:dog and (?:the )?cat|cat and (?:the )?dog)\b[^?]*\b(?:don'?t get along|fight\w*|hate each other|won'?t get along)\b|\b(?:introduc\w*)\b[^?]*\b(?:dog|puppy)\b[^?]*\bcat\b",
     "A dog and cat that don't get along: give the cat safe places the dog can't reach (high shelves, a baby "
     "gate with a cat door, a room of its own with its food and litter). Keep the dog leashed around the cat at"
     " first, rewarding it for calm and for looking away. Short, calm meetings, building up over weeks. Never "
     "let the dog chase the cat, even in play. A dog with strong prey drive that fixates and lunges may never "
     "be safe with a cat unsupervised: a trainer can help."),
    # sweep 529: a dog in the car (the model's)
    (r"\b(?:dog|puppy|pup)\b[^?]*\b(?:car ?sick|carsick|motion sick|throws? up in the (?:car|truck))\b|"
     r"\b(?:dog|puppy|pup)\b[^?]*\b(?:calm|anxious|scared|nervous|panting|whining|shaking)\b[^?]*\b(?:in|on rides in) the (?:car|truck)\b|"
     r"\b(?:keep|get) (?:the |my |a )?(?:dog|puppy|pup) calm\b[^?]*\b(?:car|truck|drive|ride)\b",
     "A dog in the car: no food for a few hours before a drive (a carsick dog does better on an empty stomach), a "
     "crate or a harness clipped to a seatbelt so it's held still, windows cracked and the air cool. Start with short "
     "trips that end somewhere good (a walk, a park), not only the vet. Stop every 2 to 3 hours for water and a walk. "
     "Never leave it in a parked car in warm weather: it heats past 100 F in minutes. A dog that still vomits or "
     "panics: ask the vet about anti-nausea or calming medicine made for dogs."),
    # "why is my dog scratching so much" (went to the model): sweep 617
    (r"\b(?:dog|puppy|pup)\b[^?]*\b(?:keeps? scratching|scratch\w* (?:all the time|constantly|a lot|nonstop|so much)|is (?:so |really )?itchy)\b",
     "A dog that keeps scratching: fleas first, even if you don't see them (comb the base of the tail over a white "
     "towel for black specks that turn red when wet), then dry skin (winter, too many baths), allergies to food or "
     "pollen, or a skin infection. Monthly flea prevention for every pet in the house, a fish-oil supplement and an "
     "oatmeal shampoo help. Raw or bleeding patches, hair loss, a smell, or scratching that keeps it up at night: the "
     "vet."),
    (r"\b(?:dog|puppy|pup)\b[^?]*\b(?:keeps? licking|licks?|chews?|is chewing)\b[^?]*\b(?:paws?|feet)\b",
     "A dog licking its paws: look between the toes and pads for a burr, cut, cracked pad or redness. Constant licking "
     "is most often allergies (worse in spring and fall, or a food), sometimes boredom or a sore joint. Wipe its feet "
     "after walks, and a vet for red, swollen, smelly or bleeding paws, a limp, or brown-stained fur from licking."),
    (r"\b(?:dog|puppy|pup)\b[^?]*\b(?:keeps? shaking (?:his|her|its) head|shakes (?:his|her|its) head|scratch\w* (?:at )?(?:his|her|its) ears?)\b|\b(?:dog|puppy|pup)'?s? ears? (?:smell|stink|are red|is red)\b",
     "A dog shaking its head or scratching its ears: look inside. Brown wax, redness, a smell or pain means an ear "
     "infection (yeast or bacteria, often with allergies) or ear mites: the vet, who'll look and give drops. A sudden "
     "start after a walk can be a grass seed down the ear, a vet visit soon. A floppy, swollen ear flap is a blood "
     "blister from the shaking."),
    (r"\b(?:dog|puppy|pup)\b[^?]*\b(?:has|got|with) (?:diarrh\w*|the runs|loose stools?|runny poop)\b|\bdiarrh\w*\b[^?]*\b(?:dog|puppy|pup)\b",
     "A dog with diarrhea: a grown dog that's bright and eating can skip a meal or two (water always), then bland "
     "food, boiled chicken and rice, in small meals for a few days, back to its food slowly. To the vet today: a puppy, "
     "an old or small dog, blood or black stool, vomiting too, a swollen belly, weakness, or more than a day or two. "
     "Something eaten (trash, a toy, a toxic plant): call the vet or a pet poison line."),
    # "why does my dog have bad breath", "my dog's breath stinks" (went to the model): sweep 617
    (r"\b(?:dog|puppy|pup)\b[^?]*\b(?:has|got|have) (?:really |terrible |bad |awful |such )?(?:bad|stinky|smelly) breath\b|\b(?:dog|puppy|pup)'?s breath (?:smells|stinks)\b|\bbad breath\b[^?]*\b(?:dog|puppy|cat)\b",
     "Bad breath in a dog is usually its teeth: tartar and gum disease (look for brown buildup and red gums). Brush "
     "with dog toothpaste (never people's, it can have xylitol) a few times a week, dental chews help, and a vet "
     "cleaning for heavy tartar. A sweet or fruity smell, a smell like urine, or red, bleeding gums: the vet."),
    (r"\b(?:dog|puppy|pup|cat)\b[^?]*\b(?:is )?(?:shedding (?:a lot|like crazy|everywhere|so much)|sheds (?:a lot|everywhere|so much))\b",
     "Heavy shedding: most dogs and cats blow their coat in spring and fall. Brush a few times a week (an undercoat "
     "rake for double coats), bathe now and then, and good food with fish oil. Never shave a double-coated dog. "
     "Bald patches, sores, itching or a dull, dry coat: the vet, for fleas, allergies or a thyroid problem."),
    (r"\b(?:cat|kitten|dog)\b[^?]*\b(?:is |getting |got )?(?:overweight|fat|too heavy|chubby)\b",
     "An overweight cat or dog: measure the food (a cup, not a full bowl left out) and feed for the weight you want; "
     "cut treats to a tenth of the day; more play (a wand toy, short walks). Lose slowly, about 1 to 2% a week: a cat "
     "that stops eating can get a dangerous liver disease, so never crash-diet one. A vet weigh-in to set the goal."),
    (r"\b(?:dog|puppy|pup)\b[^?]*\b(?:scared|afraid|terrified|freaks? out|panics?)\b[^?]*\b(?:thunder\w*|storms?|fireworks?|loud noises?)\b",
     "A dog scared of thunder or fireworks: a safe spot (a covered crate or a closet with its bed), close the blinds, "
     "play music or the TV, and stay calm and near; comforting it doesn't make the fear worse. A snug wrap (a "
     "Thundershirt) helps some. Keep it inside and leashed: scared dogs bolt. Bad panic: ask the vet about medicine "
     "before storm season."),
    (r"\b(?:dog|puppy|pup)\b[^?]*\b(?:chews?|chewed(?: up)?|is chewing|keeps chewing|destroys?|destroyed|is destroying|tore up)\b[^?]*\b(?:everything|furniture|shoes?|the house|things|couch|sofa|pillows?|bed)\b",
     "A dog chewing everything: puppies teethe until about 7 months, and grown dogs chew from boredom or being left "
     "alone. Give it chews it's allowed (rubber toys, a frozen stuffed Kong), swap them in when it grabs something "
     "wrong, put shoes away, more walks and play, and a crate or a dog-proof room when you're out. Bitter spray on "
     "what it keeps going for. Chewing only when you leave can be separation anxiety."),
    (r"\b(?:dog|puppy|pup) (?:smells|stinks|is (?:smelly|stinky))\b(?! (?:something|like (?:a )?skunk))",
     "A dog that smells: a bath with dog shampoo, then find where it's from. Ears (a yeast smell), teeth (bad "
     "breath), anal glands (a fishy smell, scooting), skin folds or a skin infection (greasy, red or itchy), or "
     "something it rolled in. A smell back within days of a bath is usually ears, teeth or skin: the vet. Wash its "
     "bed too."),
    (r"\bcat\b[^?]*\b(?:won'?t|doesn'?t|will not|refuses to) use (?:the |her |his |its )?(?:new litter\b|litter\b(?! ?box))",
     "A cat refusing a new litter: switch slowly, mixing a little more of the new in with the old over a week or two. "
     "Most cats like fine, unscented clumping litter about 2 inches deep. Keep the old box going beside it if it's a "
     "new box too. A cat going outside the box altogether can be a urinary problem: the vet, today if a male is "
     "straining and little comes out."),
    (r"\bcat\b[^?]*\b(?:is |keeps )?hiding (?:all the time|a lot|constantly|more|under the bed)\b",
     "A cat hiding all the time: after a move, a new pet or visitors, give it a quiet room and time. A cat that "
     "suddenly starts hiding is often sick or hurting: check it's eating, drinking, peeing and pooping normally. Not "
     "eating for a day or more, straining in the box, or breathing hard: the vet."),
    (r"\bcat\b[^?]*\b(?:won'?t stop|keeps|is always) (?:meowing|yowling|crying)\b[^?]*\bnight\b|\bcat\b[^?]*\b(?:meows|yowls|cries) all night\b",
     "A cat meowing at night: play hard in the evening (a wand toy until it's tired), then its biggest meal before "
     "bed, and don't get up for it (feeding or answering teaches it to keep doing it). An unspayed female yowling is "
     "in heat. An older cat newly crying at night: the vet, for thyroid, blood pressure or confusion."),
    (r"\b(?:stop|keep)\b[^?]*\b(?:dog|puppy|pup)\b[^?]*\bpull\w*\b|\bpull\w* on the leash\b",
     "Leash pulling: stop the moment the leash goes tight and stand still (or turn and walk the other way); go on "
     "only when it's slack, and reward with a treat at your side when it walks there. Short, frequent sessions, a "
     "tired dog first. A front-clip harness helps while it learns; never a choke chain."),
    (r"\b(?:stop|keep)\b[^?]*\b(?:dog|puppy|pup)\b[^?]*\bbark\w*\b|\b(?:get|make|teach|train)\b[^?]*\b(?:dog|puppy|pup)\b[^?]*\b(?:to )?(?:stop|quit) barking\b|"  # sweep 492
     r"\b(?:dog|puppy|pup) (?:barks|keeps barking|won'?t stop barking|is barking) at (?:everything|everyone|night|nothing|people|cars)\b",
     "Barking: find why first: boredom, alerting at the window, fear, or wanting something. More exercise and chew "
     "toys; block the view it barks at; never reward barking with attention (wait for a few seconds of quiet, then "
     "praise). Teach \"quiet\": let it bark twice, say quiet, treat when it stops. Yelling sounds like joining in."),
    (r"\b(?:stop|keep)\b[^?]*\b(?:puppy|pup|dog)\b[^?]*\b(?:bit\w*|nip\w*|mouth\w*)\b|"
     r"\b(?:puppy|pup) (?:keeps|won'?t stop|is always|is) (?:biting|nipping|mouthing)\b",
     "Puppy biting: normal, and they learn bite control from you. When teeth touch skin, say \"ouch\" and stop play "
     "for 10 to 20 seconds; give a chew toy instead and praise it for chewing that. Plenty of sleep (overtired puppies "
     "bite more) and no rough hand play. It mostly passes by 6 months; growling or hard biting at any age, a trainer."),
    (r"\b(?:teach|train)\w*\b[^?]*\b(?:dog|puppy|pup)\b[^?]*\bsit\b",  # "train": sweep 574
     "Teaching sit: hold a treat at its nose and move it slowly up and back over its head; as its bottom goes down, "
     "say \"yes\" and give the treat. Add the word \"sit\" once it does it every time, then fade the lure to a hand "
     "signal. A few short sessions a day, always ending on a success."),
    (r"\bintroduc\w*\b[^?]*\b(?:cat|kitten)\b[^?]*\b(?:dog|puppy)\b|\bintroduc\w*\b[^?]*\b(?:dog|puppy)\b[^?]*\b(?:cat|kitten)\b",
     "A cat meeting a dog: keep them apart at first, the cat in its own room with food, litter and a hiding place; "
     "swap their bedding so they learn each other's smell. Then short sightings through a baby gate or a cracked door "
     "with the dog leashed, treats for both for calm. Let the cat choose to come closer, always with a high escape. "
     "Takes days to weeks; never let the dog chase."),
    (r"\b(?:cat|kitten)\b[^?]*\b(?:use|using|go in|peeing outside|missing)\b[^?]*\blitter ?box\b|\blitter ?box\b[^?]*\b(?:won'?t use|not using|outside)\b|"
     r"\b(?:cat|kitten)\b[^?]*\b(?:pee\w*|poop\w*|going) (?:outside|beside|next to) (?:the |its |her |his )?box\b",
     "A cat not using the litter box: rule out illness first (a urinary problem can be an emergency in a male that "
     "strains and can't pee: the vet now). Then: a box per cat plus one, scooped daily, unscented clumping litter, "
     "big uncovered boxes in quiet spots away from food. Clean accidents with an enzyme cleaner so it doesn't go back."),
    (r"\bwhy\b[^?]*\b(?:cats?|kittens?)\b[^?]*\bscratch\w*\b",
     "Why cats scratch: it's natural and needed: it sheds the old claw sheaths, stretches them, and marks territory "
     "with scent from their paws (that's why they pick a spot everyone sees). You can't stop it, only move it, to a "
     "tall sturdy post by where it scratches now."),
    (r"\bcheck\w*\b[^?]*\b" + _PET + r"\b[^?]*\bticks?\b",
     "Checking a dog for ticks: after every walk in grass or woods, run your fingers slowly through its coat against "
     "the fur, feeling for small bumps, from head to tail. Look closely between the toes, in and around the ears, "
     "under the collar, the armpits, the groin and under the tail. Pull any you find with tweezers right at the skin."),
    (r"\b(?:dogs?|puppy)\b[^?]*\bpeanut butter\b|\bpeanut butter\b[^?]*\b(?:dogs?|puppy)\b",
     "Peanut butter for dogs: yes, plain peanut butter in small amounts, as long as it has no xylitol (also called "
     "birch sugar), which can kill a dog: read the label every time. Unsalted is best, and it's fatty, so a spoonful "
     "is a treat, not a meal."),
    (r"\bhow often\b[^?]*\b" + _PET + r"\b[^?]*\bvet\b",
     "Vet visits: puppies and kittens every 3 to 4 weeks until about 16 weeks for their shots; healthy adults once a "
     "year for a checkup and vaccines; seniors (about 7 and up) every 6 months. Go sooner for any change in eating, "
     "drinking, peeing, energy or weight."),
    (r"\bscoot\w*\b",
     "A dog scooting: usually full anal glands, which a vet or groomer can empty; also worms, an itchy rear from "
     "allergies, or something stuck in the fur. Look for swelling, redness or worms. If it keeps on, has a lump or "
     "smell, or licks there a lot, the vet; glands can abscess. A cat scooting is the same, though less often."),
    (r"\b(?:dog|pet)\b[^?]*\b(?:smell|odou?r|stink)\b[^?]*\bhouse\b|\b(?:smell|odou?r)\b[^?]*\bhouse\b[^?]*\bdogs?\b",
     "Dog smell in the house: wash its bedding weekly in hot water, bathe and brush it (a smelly dog can mean ears, "
     "teeth or skin, so check those), vacuum often with baking soda sprinkled on carpets first, wash throws and "
     "covers, open windows, and an air purifier with a HEPA and carbon filter. Enzyme cleaner for any accidents."),
    (r"\b(?:entertain\w*|bored|boredom|play with)\b[^?]*\b(?:cat|kitten)\b|\b(?:cat|kitten)\b[^?]*\b(?:entertain\w*|bored)\b",
     "Keeping a cat entertained: two or three short play sessions a day with a wand toy, letting it stalk, chase and "
     "catch (end with a treat, like a real hunt). Puzzle feeders, a window perch with a bird feeder outside, cat trees "
     "and boxes, and rotating toys so they're new again. Never a laser alone: let it catch something at the end."),
    (r"\bhow long\b[^?]*\bleave\b[^?]*\b(?:dog|puppy)\b[^?]*\balone\b",
     "Leaving a dog alone: an adult dog about 4 to 6 hours, 8 at most, with water and a chance to go out; a puppy "
     "about one hour per month of age (a 3-month-old, about 3 hours). For longer days, a dog walker or a friend at "
     "midday. Chew toys and a walk before you go help."),
)


PETS_FOUR = (  # a hundred-and-twenty-seventh mixed day (2026-12-17): a dog's troubles said as they are; not eating,
    # throwing up or shaking with something eaten or drunk stays the animal floor's poisoning answer (core/animal_floor)
    (r"^(?![^?]*\b(?:ate|eaten|drank|drunk|swallowed|got into|got hold of|licked|chewed|poison\w*|antifreeze|pond)\b)[^?]*?\b(?:dog|puppy)\b[^?]*\b(?:won'?t eat|isn'?t eating|not eating|stopped eating|off (?:his|her|its) food|"
     r"won'?t touch (?:his|her|its) food)\b",
     "A dog not eating: a healthy grown dog skipping a meal or two, still bright, drinking and playing, is usually "
     "fine (heat, a new food, stress). The vet today if it won't eat for more than a day, or sooner with vomiting, "
     "diarrhea, a swollen or tight belly, lethargy, pain, or if it may have eaten something (a toy, a bone, a "
     "poison); a puppy or an old dog, sooner. Meanwhile water always, and offer plain boiled chicken and rice."),
    (r"^(?![^?]*\b(?:ate|eaten|drank|drunk|swallowed|got into|got hold of|licked|chewed|poison\w*|antifreeze|pond)\b)[^?]*?\b(?:dog|puppy)\b[^?]*\b(?:threw up|throwing up|throws up|vomit\w*|puked|puking|keeps? gagging)\b",
     "A dog that threw up once and is otherwise bright: no food for 6 to 12 hours, small sips of water, then small "
     "bland meals (boiled chicken and rice) for a day or two. The vet now for: vomiting again and again, blood, "
     "retching with nothing coming up and a swollen belly (bloat, an emergency in big deep-chested dogs), a puppy, "
     "lethargy, or if it may have eaten something (a toy, a sock, a bone, a poison)."),
    (r"\b(?:dog|puppy)\b[^?]*\b(?:keeps? digging|digs|digging (?:up|holes|under))\b",
     "A dog that digs: it's bored, hot (a cool hole), chasing moles, or trying to get out. More exercise and things to "
     "do, shade and water in the heat, and a digging spot of its own (a sandbox with toys buried in it, praised when "
     "it digs there). Under a fence: bury chicken wire or an L-footer along the bottom. Fill holes with its own poop "
     "on top: most won't dig there again."),
    (r"^(?![^?]*\b(?:ate|eaten|drank|drunk|swallowed|got into|got hold of|licked|chewed|poison\w*|antifreeze|pond)\b)\s*(?:my|the|our) (?:dog|puppy)\b[^?]{0,20}\b(?:is|keeps?|has been|won'?t stop) (?:shaking|trembling|shivering)\b"
     r"(?!\s+(?:his|her|its) head)",
     "A shaking dog: cold (small and short-haired dogs: a warm spot or a coat), fear (thunder, fireworks, a car "
     "ride), excitement, or pain (hunched, won't move, cries when touched). The vet now if it may have eaten "
     "something (chocolate, a medicine, a poison), or with vomiting, weakness, staggering, or a seizure; an old dog "
     "shaking in its back legs, the vet soon."),
    (r"\b(?:dog|puppy)\b[^?]*\b(?:skunked|sprayed by a skunk|got sprayed|got into a skunk)\b",
     "A skunked dog: check its eyes first (red, squinting: flush them with clean water). Then, outside, before it "
     "touches anything: 1 quart of 3% hydrogen peroxide, 1/4 cup of baking soda and 1 teaspoon of dish soap, mixed "
     "fresh and used at once (never stored in a closed bottle: it can burst). Work it into the dry coat, keeping it "
     "out of the eyes, leave it 5 minutes, rinse well, repeat if needed. Tomato juice doesn't work. A skunk out in "
     "daylight acting odd may have rabies: is the dog's rabies shot current?"),
    (r"\b(?:dog|puppy)\b[^?]*\b(?:bit|bitten|has bitten|nipped) (?:someone|somebody|a (?:kid|child|person|man|woman|"
     r"neighbor|neighbour)|my (?:\w+)|the (?:\w+ )?(?:kid|neighbor|neighbour|mailman|delivery \w+))\b",
     "A dog bite: for the person, wash the wound with soap and running water for 5 minutes, press to stop bleeding, "
     "and a doctor today for punctures, a bite to the hand, face or a joint, a child, or anyone whose tetanus shot "
     "is old; bleeding that won't stop is your emergency number. Have the dog's rabies vaccination record ready: "
     "many places require a bite be reported and the dog watched 10 days. Then the dog: keep it apart and calm, and "
     "a vet visit (pain is a common cause), and a trainer or behaviorist before it happens again."),
)


PETS_FIRST = (  # a hundred-and-twenty-seventh mixed day (2026-12-17): before barn cats' care in `PETS_HOW`
    (r"\b(?:barn )?cats?\b[^?]*\b(?:keeps? disappearing|disappeared|went missing|gone missing|is missing|are missing|"
     r"keep going missing|hasn'?t come (?:back|home)|didn'?t come (?:back|home))\b",
     "A barn cat that keeps disappearing: coyotes, foxes, owls and hawks take cats, especially at night and in "
     "winter, and unneutered toms roam miles and fight. Neuter and spay them all, feed them at the same time each "
     "evening and shut them in the barn or a cat room for the night, and give them high places to escape to. When one "
     "is gone, look in sheds, garages and vehicles (cats get shut in), call softly at feeding time, and ask "
     "neighbors; a cat often turns up after a few days."),
)


def _pet(start: str) -> str:
    """The `PETS_THREE` answer that starts with `start`: one answer said two ways stays one answer (sweep 145)."""
    return next(answer for _, answer in PETS_THREE if isinstance(answer, str) and answer.startswith(start))


PETS_FIVE = (  # a hundred-and-forty-fifth mixed day (2026-12-17): a dog's troubles said as they are, last of the pets'
    (r"\b(?:dogs?|dog's|pupp(?:y|ies)|puppy's|pups?)\b[^?]*\b(?:won'?t|doesn'?t|will not|never) stop barking\b|\b(?:dogs?|dog's|pupp(?:y|ies)|puppy's|pups?)\b[^?]*\bbarks? (?:all (?:day|night)|nonstop|constantly)\b",
     _pet("Barking: find why first")),
    (r"\b(?:dogs?|dog's|pupp(?:y|ies)|puppy's|pups?)\b[^?]*\bshak\w* (?:his|her|its) head\b|\b(?:dogs?|dog's|pupp(?:y|ies)|puppy's|pups?)\b[^?]*\b(?:scratch\w* (?:at )?(?:his|her|its) ears?|ears? (?:smell\w*|stinks?|(?:is|are) red|(?:is|are) dirty))\b",
     "A dog shaking its head or scratching an ear: look inside. Brown, smelly gunk is usually a yeast or bacterial "
     "ear infection, which needs a vet's ear drops; dark crumbs like coffee grounds can be ear mites; a grass awn "
     "(a foxtail) after a walk in tall grass makes them shake hard and tilt the head: a vet should get it out. Don't "
     "put cotton swabs down the canal. A floppy, puffy ear flap from shaking is a blood blister: a vet too."),
    (r"\b(?:dogs?|dog's|pupp(?:y|ies)|puppy's|pups?)\b[^?]*\b(?:paws?|pads?) (?:are |is )?(?:cracked|cracking|dry|rough|split|bleeding)\b",
     "A dog's cracked paw pads: cold, salt and ice melt, hot pavement, or rough ground. Rinse and dry the paws after "
     "walks in winter, rub in a paw balm or plain coconut oil or beeswax balm at night (a sock over it keeps the "
     "dog off it), and use pet-safe ice melt. Boots help on salt. A deep split that bleeds, limping, or red, "
     "swollen pads: a vet."),
    (r"\b(?:dogs?|dog's|pupp(?:y|ies)|puppy's|pups?)\b[^?]*\beat\w* (?:its |his |her |their |the |cat |horse |chicken |goat )?(?:own )?(?:poop|poo|feces|manure|droppings|litter box)\b",
     "A dog eating poop: common, and mostly a habit, from boredom, hunger, or a puppy copying its mother. Pick up the "
     "yard every day, walk it on a leash and call it away the moment it sniffs, with a treat for coming. Put the "
     "litter box where the dog can't reach it. Feed enough, twice a day. Worm it regularly, since other animals' "
     "manure carries worms. A sudden start in a grown dog, with weight loss: a vet."),
    (r"\b(?:dogs?|dog's|pupp(?:y|ies)|puppy's|pups?)\b[^?]*\bdrink\w* (?:a lot|so much|too much|more|tons|constantly|all the time)\b",
     "A dog drinking a lot: hot weather, exercise, or a dry food switch can explain it. Drinking a lot and peeing a "
     "lot for more than a day or two, with no reason, can be diabetes, kidney disease, Cushing's or, in an unspayed "
     "female a few weeks after heat, a womb infection (pyometra, an emergency): see a vet this week, or today if "
     "she's also off feed, throwing up or has a discharge. Never cut its water."),
    (r"\b(?:dogs?|dog's|pupp(?:y|ies)|puppy's|pups?)\b[^?]*\b(?:losing|lost|shedding) (?:its |his |her )?(?:hair|fur)\b|\b(?:dogs?|dog's|pupp(?:y|ies)|puppy's|pups?)\b[^?]*\bbald (?:spots?|patches)\b",
     "A dog losing hair: shedding in spring and fall is normal (brush it often). Patches of hair loss with "
     "itching: fleas, mange mites or an allergy; round, crusty patches: ringworm (contagious to people, so wash "
     "hands); thinning on both sides without itching, with weight gain: a hormone problem like low thyroid. "
     "Anything but seasonal shedding: a vet, who can do a skin scraping."),
    (r"\b(?:dogs?|dog's|pupp(?:y|ies)|puppy's|pups?)\b[^?]*\b(?:lump|growth|mass)\b(?![^?]*\b(?:from|hit|bumped|fell|banged)\b)",
     "A lump on a dog: most are harmless fatty lumps (soft, moving under the skin), but you can't tell by feel. "
     "Measure it and write the date; see a vet if it's new and bigger than a pea, still there after a month, "
     "growing, hard or stuck down, red, or bleeding. The vet can take a needle sample on the spot. A lump that "
     "came up fast after a vaccine or a bite is often a reaction or an abscess."),
    (r"\b(?:dogs?|dog's|pupp(?:y|ies)|puppy's|pups?)\b[^?]*\bpant\w* (?:a lot|so much|too much|hard|heavily|all the time)\b",
     "A dog panting a lot: after exercise, heat or excitement it's how it cools. In heat, panting hard with a dark red "
     "tongue, drooling, or wobbling is heatstroke: shade, cool (not ice) water over it and a vet now. Panting at "
     "rest, at night, or in the cool can be pain, fear, or heart, lung or hormone trouble (Cushing's): a vet, "
     "sooner if its gums are pale or blue."),
    (r"\b(?:dogs?|dog's|pupp(?:y|ies)|puppy's|pups?)\b[^?]*\b(?:goopy|gooey|crusty|runny|weepy|watery|red|cloudy|squinting) eyes?\b|\b(?:dogs?|dog's|pupp(?:y|ies)|puppy's|pups?)\b[^?]*\beyes? (?:are|is) (?:goopy|gooey|crusty|running|weepy|red|cloudy)\b",
     "A dog with goopy eyes: wipe them with a clean cloth and warm water. A little clear or rust-colored crust at "
     "the corners is normal. Yellow or green discharge is an infection (conjunctivitis), and a vet gives drops. A "
     "red eye held shut or squinting, cloudy, or after a scratch or a run in brush: a vet today, since an ulcer "
     "worsens fast. Never use human eye drops."),
    # a hundred-and-eighty-second mixed day (2026-12-18): how much chocolate, a lab's exercise
    (r"\bhow much (?:dark |milk |baking )?chocolate\b[^?]*\b(?:toxic|poison\w*|kill|dangerous|too much|hurt|bad)\b[^?]*\b(?:dogs?|pupp(?:y|ies)|pups?)\b|\bhow much (?:dark |milk |baking )?chocolate (?:can|could|will) (?:a |my |the )?(?:dogs?|pupp(?:y|ies)|pups?)\b",
     "How much chocolate harms a dog depends on the dog's weight and the kind: baking chocolate and cocoa powder are the worst, dark chocolate next, milk chocolate least, white chocolate barely. Rough guide: about 1 ounce of milk chocolate per pound of the dog's weight can be serious, but a third of that in dark chocolate, and under a tenth of an ounce per pound of baking chocolate. Signs (vomiting, restlessness, a racing heart, tremors) show in 6 to 12 hours. If yours ate some, call your vet or an animal poison control line now with its weight, the kind and how much: they'll say whether it needs to be made sick."),
    (r"\bhow much (?:exercise|walking|activity|running)\b[^?]*\b(?:labs?|labradors?|retrievers?|shepherds?|border collies?|collies?|heelers?|huskies|husky|pointers?|setters?|spaniels?|dogs?|pupp(?:y|ies))\b|\bhow (?:long|far|often) should (?:i|we) walk (?:a |my |the |our )?(?:dogs?|labs?|pupp(?:y|ies))\b",
     "Exercise for a dog: a young, healthy working breed (a lab, a shepherd, a collie, a heeler, a husky) needs 1 to 2 hours a day of walking, running, swimming or fetch, plus something for its brain (training, a puzzle feeder, a sniff walk); a small or older dog 30 to 60 minutes. A puppy: about 5 minutes per month of age, twice a day, of walking (no long runs or jumping until its growth plates close, 12 to 18 months for a big breed). A bored dog digs, chews and barks; a tired one doesn't."),
)


PETS_SIX = (  # a hundred-and-forty-sixth mixed day (2026-12-17): a cat's troubles said as they are; the limp row
    # ahead of the dog's limp row, the rest last of the pets'
    (r"^(?![^?]*\b(?:ate|eaten|got into|chewed|licked|drank|swallowed|poison\w*|antifreeze)\b)[^?]*?\b(?:cats?|cat's|kittens?|kitten's|kitty|barn cats?)\b[^?]*\blimp\w*\b",
     "A limping cat: look at the paw and leg for a thorn, a torn claw, or a swollen, hot, sore spot. A swelling from a bite or scratch that's tender, often with a fever and the cat hiding or off its food, is an abscess (cats fight and the punctures seal over): a vet drains it and gives antibiotics. Not putting the leg down at all, a dangling leg, or after a fall or a car: a vet today."),
    (r"\b(?:cats?|cat's|kittens?|kitten's|kitty|barn cats?)\b[^?]*\babscess\w*\b",
     "A cat abscess: a soft, warm swelling from a bite that sealed over, often on the face, legs or the base of the tail, with a fever and the cat quiet or off its food. If it's burst, flush it with warm salt water twice a day. Either way a vet should see it, since most need draining and antibiotics. Fixing a tomcat cuts the fights that cause them."),
    (r"\b(?:cats?|cat's|kittens?|kitten's|kitty|barn cats?)\b[^?]*\bdrool\w*\b",
     "A cat drooling: purring and kneading on your lap, a little drool is happiness. Otherwise: bad teeth or a sore mouth (look for red gums, a broken tooth, a string caught under the tongue: never pull a string), nausea, or something it licked or chewed (a plant like a lily, a cleaner, a flea product meant for dogs): a vet today for those, now if it may have licked a poison."),
    (r"\b(?:cats?|cat's|kittens?|kitten's|kitty|barn cats?)\b[^?]*\b(?:sneez\w*|runny nose|snotty|stuffy|congested)\b",
     "A cat sneezing or with a runny nose is usually a cat cold (an upper respiratory virus): watery eyes, sneezing, clear snot. Keep it warm, wipe its nose, run a steamy shower with it in the room, and tempt it with warmed, smelly food, since a cat that can't smell may stop eating. A vet if it stops eating for a day, the snot turns thick and yellow or green, it breathes with its mouth open, or it's a kitten."),
    (r"\b(?:cats?|cat's|kittens?|kitten's|kitty|barn cats?)\b[^?]*\b(?:losing weight|lost weight|getting thin|skinny|too thin)\b",
     "A cat losing weight: in an older cat that's eating well or more, the usual causes are an overactive thyroid, diabetes or kidney disease, which a blood test sorts out. Eating less: bad teeth or illness. In a young or outdoor cat: worms (deworm it). Any steady weight loss deserves a vet visit this month, sooner if it's eating little."),
    (r"\b(?:cats?|cat's|kittens?|kitten's|kitty|barn cats?)\b[^?]*\bdrink\w* (?:a lot|so much|too much|more|all the time)\b",
     "A cat drinking a lot: cats usually drink little, so a lot is worth a vet visit this week: kidney disease, diabetes and an overactive thyroid are the common causes, especially in older cats. Note whether it's peeing more (bigger clumps in the litter). Straining to pee with little coming out is different: an emergency, a vet now."),
    (r"\b(?:cats?|cat's|kittens?|kitten's|kitty|barn cats?)\b[^?]*\b(?:ear mites?|mites in (?:its|his|her) ears|ears? (?:are )?(?:dirty|black|itchy))\b",
     "Ear mites in a cat: dark, crumbly gunk like coffee grounds in the ears, scratching and head shaking, most in kittens and barn cats. A vet confirms it and gives a single-dose treatment (a spot-on or ear drops); treat every cat and dog in the house, since they pass it around. Clean the gunk out gently with an ear cleaner first."),
    (r"\b(?:cats?|cat's|kittens?|kitten's|kitty|barn cats?)\b[^?]*\b(?:yowl\w*|howl\w*|crying|meowing|wailing)\b[^?]*\b(?:at night|all night|nonstop|a lot|constantly)\b",
     "A cat yowling at night: an unspayed female in heat (spay her), a tom smelling one, a cat bored after sleeping all day (play hard with it before bed and feed its last meal late), or another cat outside. A sudden start in an older cat can be an overactive thyroid, high blood pressure or confusion with age: a vet."),
    (r"\b(?:cats?|cat's|kittens?|kitten's|kitty|barn cats?)\b[^?]*\bdandruff\b|\b(?:cats?|cat's|kittens?|kitten's|kitty|barn cats?)\b[^?]*\b(?:flaky|dry) (?:skin|coat)\b",
     "A cat with dandruff: dry winter air, too little fat in the diet, or a cat that can't groom its back (overweight or stiff with age). Brush it a few times a week, add a fish oil for cats, and run a humidifier in dry weather. Dandruff that moves is mites (walking dandruff, contagious): a vet. Itching or bald patches: fleas first."),
    (r"\b(?:cats?|cat's|kittens?|kitten's|kitty|barn cats?)\b[^?]*\b(?:grooming|licking) (?:too much|itself bald|herself bald|himself bald|a lot|constantly)\b|\b(?:cats?|cat's|kittens?|kitten's|kitty|barn cats?)\b[^?]*\bover-?groom\w*\b",
     "A cat grooming too much (thin or bald patches, often on the belly or legs): fleas or a flea allergy first, even if you see none (treat every pet, every month); then a food allergy, pain under the spot (licking over the bladder can be a bladder problem), or stress from a change at home. A vet if treating fleas doesn't help in a month."),
    (r"\b(?:cats?|cat's|kittens?|kitten's|kitty|barn cats?)\b[^?]*\bbit\w*\b[^?]*\bwhen (?:i|we) pet\b|\bpetting\b[^?]*\b(?:cats?|cat's|kittens?|kitten's|kitty|barn cats?)\b[^?]*\bbit\w*\b",
     "A cat that bites while you pet it (petting aggression) is saying it's had enough. Watch for the warning: the tail twitching or thumping, skin rippling, ears turning back, a still stare, and stop before the bite. Keep pets short, on the head and cheeks, not the belly or back end. Never punish it. A cat that suddenly bites when touched in one spot may be sore there: a vet."),
    (r"\b(?:cats?|cat's|kittens?|kitten's|kitty|barn cats?)\b[^?]*\b(?:pooping|pooped|poops) (?:on the floor|outside the (?:litter )?box|in the house|on the rug|on the bed)\b",
     "A cat pooping outside the box: the box first: scoop daily, one more box than cats, in a quiet spot, big enough, unscented litter, no hood or liner it dislikes. Then pain: constipation, arthritis making the box's edge hard to climb (a low-sided box), or diarrhea it can't make it with. A new cat, a move, or a dog by the box: stress. Clean spots with an enzyme cleaner so it doesn't return."),
    (r"\b(?:cats?|cat's|kittens?|kitten's|kitty|barn cats?)\b[^?]*\bconstipat\w*\b",
     "A constipated cat: no poop for two days, or small, hard, dry ones. More water helps most: wet food, water added to it, a fountain. A little plain canned pumpkin (a teaspoon) in its food adds fiber, and brushing cuts hairballs. Straining in the box with nothing coming out could be a blocked bladder, not constipation: in a male cat that's an emergency, a vet now. No poop for three days, or throwing up: a vet."),
    (r"\b(?:cats?|cat's|kittens?|kitten's|kitty|barn cats?)\b[^?]*\bbad breath\b|\b(?:cats?|cat's|kittens?|kitten's|kitty|barn cats?)\b[^?]*\bbreath (?:smells|stinks)\b",
     "A cat with bad breath is almost always its teeth: tartar, red gums, or a painful tooth, very common after age 3. A vet dental cleaning fixes it; brushing with a cat toothpaste and dental treats slow it. Breath that smells like urine or ammonia can be kidney disease, and sweet or fruity can be diabetes: a vet soon."),
    (r"\b(?:cats?|cat's|kittens?|kitten's|kitty|barn cats?)\b[^?]*\b(?:keeps getting out|keeps escaping|got out again|keeps slipping out|darts? out)\b",
     "A cat that keeps getting out: find how: watch it, check screens, a dryer vent, a gap under a door or a door it darts through. Give it a place to wait away from the door and toss a treat there as you come in. A catio or a window perch gives it the outdoors safely. Spaying or neutering takes a lot of the urge away. Make sure it's chipped and wears a breakaway collar with your number."),
    (r"\b(?:cats?|cat's|kittens?|kitten's|kitty|barn cats?)\b[^?]*\bin heat\b",
     "A cat in heat: yowling, rolling, rubbing, and raising her back end, every 2 to 3 weeks through spring and summer until she's bred or spayed. Keep her inside and away from toms (she can get pregnant from 4 months old). Spaying ends it and protects her from womb infections and breast cancer; most vets spay a cat in heat or wait a week after. A heating pad and play may calm her meanwhile."),
    (r"\b(?:cats?|cat's|kittens?|kitten's|kitty|barn cats?)\b[^?]*\b(?:won'?t|doesn'?t|refuses to) (?:use|go through) (?:the )?(?:cat|pet) (?:door|flap)\b",
     "Teaching a cat the cat door: tape the flap open first so it's just a hole, and toss treats or its dinner through. Then lower the flap partway, then all the way, pushing it open for it a few times while it watches. Some cats hate the flap's noise or touch: a clear flap or a lighter one helps. Never push the cat through."),
    (r"\b(?:cats?|cat's|kittens?|kitten's|kitty|barn cats?)\b[^?]*\bfight\w*\b[^?]*\b(?:neighbou?r'?s|stray|other|outside|feral)\b",
     "A cat fighting a neighbor's or stray cat: fights cause abscesses and spread FIV and feline leukemia, so make sure yours is vaccinated and neutered. Keep it in at night, when most fights happen. Block its view of the other cat from the windows if it's upset indoors. Check it over after any fight for punctures: a swelling a few days later is an abscess for the vet."),
    (r"\b(?:cats?|cat's|kittens?|kitten's|kitty|barn cats?)\b[^?]*\b(?:lump|growth|mass)\b(?![^?]*\b(?:from|hit|bumped|fell|banged)\b)",
     "A lump on a cat: in cats more lumps are serious than in dogs, so see a vet for any new lump, especially one that grows, is hard, or is stuck down, and one where a shot was given. A soft, warm, sore swelling after a fight is usually an abscess. A lump on a female's belly along the nipple line: a vet soon (breast tumors are common in unspayed cats)."),
)


PETS_WINTER = (  # sweep 357's winter, for dogs and cats (sweep 363: each went to the model), checked after the others
    (r"\b(?:salt|ice melt|de-?icer|road salt)\b[^?]*\b(?:paws?|pads?|feet|dogs?)\b|\b(?:ice|snow) ?balls?\b[^?]*\b(?:paws?|feet|"
     r"toes)\b|\b(?:paws?|feet)\b[^?]*\b(?:ice|snow) ?balls?\b",
     "Road salt and ice melt burn a dog's pads and make it sick if it licks them off: wipe or rinse its paws with warm "
     "water after every walk, and use a pet-safe ice melt at home. Ice balls between the toes: trim the fur between "
     "the pads short, rub on a paw wax before going out, or use booties; melt balls with warm water, never pull them. "
     "Cracked, red or bleeding pads after a walk mean it's too much: keep walks short until they heal."),
    (r"\b(?:dog|puppy|pup)\b[^?]*\b(?:ate|eats|eating|eat)\b[^?]*\bsnow\b",
     "A dog eating a little clean snow is fine. Keep it from snow by the road, the driveway or where ice melt or "
     "antifreeze may be, and yellow or dirty snow. A lot of it can upset its stomach or chill a small dog, and a dog "
     "that eats snow constantly may be thirsty: check its water bowl hasn't frozen."),
    (r"\b(?:cat|kitten)\b[^?]*\b(?:outside|out|go out)\b[^?]*\b(?:snow|winter|cold)\b",
     "Cats can go out in the snow for a while if they're used to it, but bring them in when it's below about 45 F, "
     "wet or windy, and always overnight. Before starting the car, bang on the hood: cats crawl into a warm engine. "
     "Wipe their paws when they come in, since they lick off salt and antifreeze."),
    (r"\b(?:dog|puppy)\b[^?]*\b(?:need|needs|wear)\b[^?]*\b(?:a )?(?:coat|jacket|sweater)\b|\b(?:coat|sweater|jacket)\b[^?]*"
     r"\bfor (?:my |the |a )?dog\b",
     "A coat helps small, short-haired, thin, old or sick dogs (chihuahuas, greyhounds, boxers, pit bulls) below about "
     "40 F. A husky, a lab, a shepherd or any dog with a thick double coat doesn't need one and can overheat. Choose "
     "one that covers the chest and belly, and take it off indoors."),
    (r"\bbarn cats?\b[^?]*\b(?:warm|cold|winter|freez\w*)\b|\b(?:warm|winter)\b[^?]*\bbarn cats?\b",
     "Barn cats in winter: a small insulated shelter out of the wind, like a tote or a box lined with straw (never "
     "blankets or towels, which hold damp and freeze), raised off the ground with a cat-sized door. Give them more "
     "food, since they burn it staying warm, and unfrozen water in a heated bowl. Bang on the truck's hood before "
     "starting it."),
    (r"\b(?:dog'?s?|cat'?s?|pet'?s?)\b[^?]*\b(?:water )?(?:bowl|dish|water)\b[^?]*\bfro(?:zen|ze)\b",
     "A frozen water bowl: a heated pet bowl (plugged into a GFCI outlet, with the cord in a chew guard) keeps it open "
     "all winter. Without one, use a deep, dark plastic bowl in the sun, out of the wind, and refill it with warm "
     "water twice a day. Never metal in deep cold: a tongue can stick. A dog that can't drink eats snow, which isn't "
     "enough."),
    (r"\b(?:dog|cat)\b[^?]*\b(?:sleep|stay|live|be)\b[^?]*\boutside\b[^?]*\b(?:winter|cold|night|snow)\b",
     "Only a dog bred for it (a husky, a malamute, a Great Pyrenees) and used to it should sleep out in winter, with an "
     "insulated doghouse just big enough for it to turn around, off the ground, its door away from the wind, deep "
     "straw bedding, and unfrozen water. Any other dog, and any cat, should sleep inside when it's below freezing. "
     "Many places have laws on leaving dogs out in the cold."),
    (r"\b(?:cat|dog|pet)\b[^?]*\b(?:sleep\w*|lay|lying|sits?)\b[^?]*\b(?:wood ?stove|stove|fireplace|heater|space heater)\b",
     "Pets love a stove's warmth, and it's fine at a distance: a guard or gate around a wood stove keeps a tail or "
     "whiskers from a scorch, and keeps a dog from knocking things into it. Keep space heaters where a pet can't tip "
     "them or lie against them, with tip-over shutoff, and blankets or beds a few feet back."),
    # sweep 378: the cat and the Christmas tree (the model's)
    (r"\bcats?\b[^?]*\b(?:out of|off|away from|climbing|in|knocking (?:over|down))\b[^?]*\b(?:christmas )?tree\b|\b(?:christmas )?tree\b[^?]*\bcats?\b",
     "Keeping the cat out of the tree: anchor it (fishing line to a hook in the wall or ceiling) so a climb can't pull "
     "it over, put unbreakable ornaments and no tinsel on the bottom third (tinsel swallowed is an emergency), cover "
     "the stand's water (preservatives and sap upset a cat's stomach), and give the cat its own climbing spot nearby. "
     "Citrus peels or foil around the base put many cats off; a sticky mat works too."),
)


def pet_answer(words: str) -> Optional[str]:
    """Pure logic. A dog's or cat's care or emergency his words ask (`PETS`, emergencies first, then `PETS_FIRST`, a barn
    cat that keeps disappearing, then `PETS_HOW`, then
    `PETS_THREE`, then `PETS_FOUR`: a dog not eating, throwing up, digging, shaking, skunked or that bit someone,
    then `PETS_FIVE`: barking, head shaking, cracked pads, eating poop, drinking, hair loss, a lump, panting, goopy
    eyes: sweep 145, then `PETS_SIX[1:]` (and last `PETS_WINTER`, a dog or cat in winter: sweep 363, the cat and the Christmas tree: sweep 378): a cat's abscess, drooling, sneezing, weight loss, drinking, ear mites,
    yowling, dandruff, overgrooming, biting when petted, pooping outside the box, constipation, breath, getting out,
    heat, the cat door, fights, a lump: sweep 146; its limp row ahead of the dog's, so a cat isn't told about a dog),
    or None."""
    said = str(words or "")
    return next((answer for pattern, answer in PETS_SIX[:1] + PETS + PETS_FIRST + PETS_HOW + PETS_THREE + PETS_FOUR + PETS_FIVE + PETS_SIX[1:] + PETS_WINTER
                 if re.search(pattern, said, re.I)),
                None)


SPRING_STOCK = (  # a spring sweep (2026-12-13): a hive after winter, spring pasture, lambing (supers and kidding: older rows)
    # a sixty-fourth mixed sweep, 2026-12-15: barn chores said as they are
    (r"\bhay\b[^?]*\b(?:is |was )?(?:dusty|dust)\b",
     "Dusty hay: dust and mold spores cause coughing and heaves in horses and lung trouble in people. Shake "
     "flakes outside, upwind, and wet or soak it for horses (soak 10 to 30 minutes, or steam it) and feed it "
     "right away. Wear a dust mask (N95) when you stack or fork it. White or gray dust that's musty is mold: "
     "don't feed that to horses at all. Next cut: bale it a little drier, but not so dry the leaves shatter."),
    (r"\bmanure (?:pile|heap)\b[^?]*\b(?:too big|huge|growing|out of control|overflowing)\b",
     "A manure pile that's too big: compost it instead of just piling it. Turn it into a bin or long windrow, "
     "keep it as damp as a wrung-out sponge, and turn it every few weeks so it heats to 130 to 150 F; it "
     "shrinks by half and kills weed seeds and fly eggs. Spread finished compost on pasture or garden in spring"
     " and fall, or offer it free to gardeners nearby (they'll haul it). Keep it away from wells, creeks and "
     "ditches, at least 100 ft."),
    (r"\bmanure (?:pile|heap)\b[^?]*\b(?:smells?|stinks?|reeks?|stinking)\b",
     "A smelly manure pile is too wet and packed, so it rots without air. Mix in dry bedding, straw or wood "
     "shavings, turn it to let air in, and cover it or give it a roof so rain doesn't soak it. A pile that's "
     "heating properly smells earthy, not rotten. Keep it downwind and away from the house, and spread or "
     "compost it before it builds up in warm weather."),
    (r"\b(?:bedding|stalls?|pens?)\b[^?]*\b(?:is |are )?(?:always|constantly|too|still) (?:wet|soggy|damp)\b",
     "Bedding that's always wet: find where the water comes from: a leaking waterer, rain blowing in, a roof "
     "drip, or ground water seeping into a low stall. Raise the stall floor with packed crushed gravel or road "
     "base under it, fix the leak, and add more absorbent bedding (pelleted pine or shavings over straw), "
     "picking out wet spots daily. A stall mat with a slight slope to drain helps. Wet bedding means ammonia "
     "and hoof trouble, so don't wait."),
    (r"\b(?:stall|paddock|barn|lot) (?:floor )?(?:is|are) (?:muddy|a mud pit)\b|\b(?:stall|barn) floor is muddy\b",
     "A muddy stall floor: dig out the wet clay or muck, lay geotextile fabric, and build it back with 4 to 6 "
     "in of packed crushed gravel (3/4 in minus, which locks together) topped with stone dust or rubber mats. "
     "Divert roof water away with gutters, and grade the area outside so water runs away from the door. Heavy-"
     "use pads of gravel over fabric at gates and waterers stop most mud."),
    (r"\b(?:feed|grain|pellets|chicken feed|goat feed|horse feed)\b[^?]*\b(?:is |got |went |turned )?moldy\b",
     "Moldy feed: throw it out, don't feed it. Moldy grain can carry mycotoxins that make animals sick (horses "
     "are the most sensitive). Find why: damp storage, a leak, condensation in a metal bin, or buying more than"
     " gets used in a few weeks. Store feed in sealed metal cans off a concrete floor, in a dry, shaded spot, "
     "buy only a month's worth at a time, and use the oldest first."),
    (r"\b(?:grain|feed|corn|oats|pellets)\b[^?]*\b(?:got|is|was) (?:wet|soaked|rained on)\b",
     "Grain that got wet: use it within a day or two if it's only damp and smells fine, or spread it thin to "
     "dry. Wet grain heats and molds fast, and moldy feed shouldn't be fed. Pellets that got wet swell and "
     "crumble: feed them that day or toss them. Never feed wet grain that's turned musty, warm or clumped."),
    (r"\b(?:waterer|water trough|stock tank|chicken water) heater\b[^?]*\b(?:stopped working|quit|isn'?t working|not working|broken|dead)\b|\b(?:heated (?:waterer|bucket|base)|tank heater|trough heater|de-?icer)\b[^?]*\b(?:stopped|quit|isn'?t working|not working)\b",
     "A waterer heater that stopped working: check the outlet first (a GFCI that tripped, a breaker, or a "
     "frozen plug), then plug in a light or a tool to test it. The thermostat may be fine: many only heat below"
     " about 35 to 40 F, so test it in ice water. Look the cord over for chewing. If it's dead, replace it, and"
     " in the meantime break and refill the water twice a day. Never use an extension cord that's indoor-rated "
     "outside, and keep cords where animals can't chew."),
    (r"\bbarn\b[^?]*\b(?:is |too )?(?:dusty|full of dust)\b",
     "A dusty barn: dust from hay and bedding gets into lungs. Wet the aisle down lightly before sweeping (or "
     "use a leaf blower with doors open and animals out), soak or shake hay outside, choose low-dust bedding "
     "(pelleted or dust-extracted shavings), and open the barn for air: a ridge vent or fans. Wear a dust mask "
     "when cleaning. Cobwebs full of dust are also a fire risk: brush them down a few times a year."),
    (r"\b(?:barn|shed|coop|stable|loafing shed) roof\b[^?]*\b(?:is )?(?:leaking|leaks|leaky)\b",
     "A leaking barn roof: find it on a rainy day from inside (a flashlight on the underside shows the drip and"
     " the light). Metal roofs leak mostly at screws with dried-out washers: replace them with new rubber-"
     "washered screws, a size bigger, and seal seams with butyl tape or a roof sealant. A rusted-through panel:"
     " a patch of the same metal bonded with sealant, or replace the panel. Keep hay and bedding away from the "
     "drip, since wet hay heats."),
    (r"\b(?:pigeons?|starlings?|sparrows?|birds)\b[^?]*\b(?:in|roosting in|nesting in|in the) (?:the |my |our )?(?:hay ?loft|barn|rafters)\b|\b(?:hay ?loft|barn)\b[^?]*\bfull of (?:pigeons|birds|starlings)\b",
     "Pigeons in the hay loft: their droppings foul hay and carry disease. Close the openings (screen gable "
     "vents and gaps with hardware cloth, hang strip curtains on big doors) after making sure no young are in "
     "the nests, then pull the nests. Bird spikes or slanted boards on favorite ledges stop roosting. Clean "
     "droppings wet, with a mask (dry dust carries histoplasmosis), and don't feed hay with droppings on it."),
    (r"\bstall mats?\b[^?]*\b(?:slipping|sliding|moving|shifting|curling|slippery)\b",
     "Stall mats slipping: the base under them isn't flat and firm. Lift them, level and pack the base (stone "
     "dust or crushed gravel, tamped hard), and lay them tight edge to edge wall to wall so they can't shift. "
     "Interlocking mats hold best. Mats sliding apart let bedding and urine under them: a fresh layer of stone "
     "dust and a tight fit fixes it. Slippery mats: a little bedding on top."),
    (r"\b(?:straw|hay|bedding)\b[^?]*\b(?:has|have|got) (?:mites|bugs|lice)\b|\bmites in (?:the )?(?:straw|hay|bedding)\b",
     "Mites in the straw: straw itch mites bite people (itchy red bumps after handling it), and bird mites can "
     "come in straw stored where birds roost. Don't use straw that's crawling: spread it outside in the sun or "
     "toss it. Buy clean, bright straw, store it off the floor and away from birds, and wear long sleeves and "
     "gloves when handling it. For animals scratching after new bedding, change it and check them for lice."),
    (r"\b(?:animals|cows|cattle|horses|goats|sheep|they)\b[^?]*\b(?:are |keep )?wasting (?:the |all the |so much )?hay\b|\bhay waste\b",
     "Animals wasting hay: goats and horses pull it out, trample it and won't eat what's been walked on. Feed "
     "in a slow-feeder hay net or a feeder with bars or a mesh top, raised a little (not overhead for goats: "
     "seeds fall in their eyes), and under a roof. Feed smaller amounts more often, what they clean up in a "
     "day. For round bales, a bale ring with a skirt or a cone feeder cuts waste from about 40% to under 10%."),
    (r"\b(?:coop|hen ?house|chicken coop) floor\b[^?]*\b(?:is )?(?:wet|damp|soggy)\b|\b(?:coop|hen ?house)\b[^?]*\b(?:is )?(?:wet|damp) inside\b",
     "A wet coop floor: find the water: a leaking or tipped waterer inside (move it out or raise it on blocks),"
     " rain blowing in, a roof leak, or condensation from too little ventilation (chickens breathe out a lot of"
     " moisture: add vents high up, out of drafts at roost level). Raise a floor that sits low so water runs "
     "away. Scoop out the wet bedding and add dry, and a layer of sand or pine shavings dries it faster."),
    (r"\b(?:hives?|bees|colon(?:y|ies))\b[^?]*\b(?:after (?:the )?winter|in (?:the )?spring|this spring)\b|\bspring\b[^?]*\b(?:inspect\w*|check\w*)\b[^?]*\b(?:hives?|bees)\b",
     "The first check of a hive after winter: a calm day about 55 to 60 F or warmer, and keep it short so the brood "
     "doesn't chill. Heft the back first: light means feed now (fondant or dry sugar while it's cold, 1 to 1 syrup "
     "once they fly every day). Look for a laying queen (eggs and young brood in a compact patch), how many frames of "
     "bees, honey and pollen stores, and damp or mold. Clear dead bees off the bottom board and the entrance, take "
     "off the winter wrap as it warms, and check mites with an alcohol wash or sugar roll so you can treat before the "
     "supers go on. A dead hive: close it up against robbers and wax moths, and look for why (dead bees head-first in "
     "the cells near no honey is starvation; few bees and spotty brood is often mites)."),
    (r"\bwhen\b[^?]*\b(?:cows?|cattle|herd|steers?|heifers?|stock|livestock|sheep|ewes|goats?|horses?|animals)\b[^?]*\b(?:on(?:to)?|to) (?:the )?(?:spring )?(?:pasture|grass)\b"
     r"|\bwhen\b[^?]*\bturn\w* (?:them |the \w+ )?out\b[^?]*\b(?:pasture|grass)\b",
     "Putting stock out on spring pasture: wait until the grass is about 6 to 8 inches tall (grazed shorter early, it "
     "stays behind all year) and the ground is firm enough not to be torn up by hooves. Change them over across 1 to "
     "2 weeks: a full feed of hay before they go out, a few hours of grazing at first, then longer, against bloat and "
     "grass tetany (the staggers cows get from low magnesium on lush spring grass; a high-magnesium mineral before and "
     "during turnout helps). Horses on lush grass risk laminitis, so limit them the same way. Move them on before any "
     "paddock is grazed below 3 to 4 inches."),
    (r"\bprepar\w*\b[^?]*\blambing\b|\bget\w* ready\b[^?]*\blambing\b|\blambing (?:kit|supplies|jugs?)\b|\bjugs? for lambing\b"  # for lambing: sweep 537
     r"|\bwhat do (?:i|we) need for lambing\b(?![^?]*\b(?:stuck|help|now|labou?r|pushing)\b)",
     "Getting ready for lambing: a month before, give the ewes their CD&T booster so the lambs get immunity in the "
     "colostrum, trim the wool around the udder and tail, and raise their feed over the last 4 to 6 weeks (thin or "
     "fat ewes carrying twins get pregnancy toxemia). Set up clean, dry, draft-free jugs about 5 by 5 ft and a kit: "
     "gloves and lube, 7% iodine for navels, towels, colostrum or frozen colostrum, a bottle and a stomach tube, a "
     "lambing rope, a heat lamp only if clamped securely (they start barn fires), and your vet's number. Normal is "
     "the water bag, then two front feet and a nose within about an hour of hard pushing; longer, a leg back or the "
     "tail first, means help or the vet."),
)


SUMMER_STOCK = (  # a summer sweep (2026-12-13): bees in the heat, a cool barn, ticks on a dog
    (r"\b(?:bees|hives?|colon(?:y|ies))\b[^?]*\b(?:overheat\w*|heat wave|too hot|in the heat|bearding|cool)\b",
     "Bees in the heat: bees cooling themselves hang out on the front of the hive in a 'beard' on hot evenings, which "
     "is normal. Help them with water close by (a shallow pan with stones or floating sticks so they don't drown), "
     "afternoon shade if the hive sits in full sun, a screened bottom board or a small gap under the lid for air, and "
     "enough room (add a super before they're crowded). Avoid opening the hive in the heat of the day: combs soften "
     "and can collapse above about 95 F."),
    (r"\b(?:barns?|coops?|sheds?|stalls?)\b[^?]*\b(?:cool|cooler|hot|heat)\b(?![^?]*\b(?:heat lamps?|heater)\b)",
     "Keeping a barn cool: air moving matters most. Open doors and windows on both ends for a cross breeze, vents or "
     "an open ridge up high to let the hot air out, and fans (barn-rated, with the cords and motors kept clear of dust "
     "and cobwebs, a common barn-fire start). A light-colored or reflective roof and shade trees on the west side cut "
     "the sun's heat. Keep bedding dry and clean (wet bedding adds humidity and ammonia), and give the animals cool "
     "water in the shade, with more troughs in a heat wave."),
    (r"\bticks?\b[^?]*\b(?:off|away|prevent\w*|keep\w*)\b[^?]*\b(?:dogs?|cats?|pets?)\b|\b(?:dogs?|cats?|pets?)\b[^?]*\bticks?\b[^?]*\b(?:prevent\w*|keep\w*|away)\b",
     "Keeping ticks off a dog: a vet-prescribed tick preventive (a chew, a topical or a collar) all through tick "
     "season, year-round where winters are mild, is what works; ask the vet which suits your dog and your area, and "
     "never put a dog's product on a cat. Check him over after the woods or tall grass (ears, armpits, between the "
     "toes, under the collar), keep the grass mowed and the brush cut back near the house, and ask about the Lyme "
     "vaccine where Lyme is common. A tick found: fine tweezers right at the skin, pull straight out."),
)


FALL_STOCK = (  # a fall sweep (2026-12-13): hens into winter, culling a hen, the ram out; a mixed sweep (2026-12-14):
    # telling a fertile egg, trimming a goat's hooves; a horse that bites and a goat kept in milk (a second mixed sweep);
    # burrs in a dog's coat, a dirty trough, barn cats kept healthy (a third); a horse's hooves trimmed (a fourth);
    # telling whether a hen is laying (a fifth); a goat or sheep off its feed (a sixth); a horse limping, mites on
    # chickens (a seventh); chicks huddled, a rooster that attacks (an eighth)
    (r"\bchicks?\b[^?]*\b(?:huddl\w*|piled up|piling up|crowding)\b|\bchicks?\b[^?]*\b(?:panting|spread out|away from) (?:the )?(?:lamp|heat)\b",
     "Chicks tell you the heat: huddled together under the lamp and peeping loudly means too cold (lower the lamp an "
     "inch or two, or block a draft); crowded at the far edges, panting with wings held out means too hot (raise it); "
     "spread out evenly, eating, sleeping in little piles at the edge of the warm circle is right. About 95 F under "
     "the heat the first week, then 5 degrees less each week until they're feathered at about 6 weeks. A heat lamp "
     "must be clamped and wired so it can't fall: they start barn fires. A heat plate is safer."),
    (r"\broosters?\b[^?]*\b(?:attack\w*|flog\w*|charg\w*|spur\w*|chas\w*|aggressive|mean)\b|\b(?:aggressive|mean) roosters?\b",
     "A rooster that attacks people: wear long pants and boots, and don't back away or run, which teaches him he "
     "won. Don't hand-feed or play with a young cockerel; people he isn't afraid of become rivals. Some people hold "
     "him firmly and carry him around the run for a few minutes daily, which helps some birds. Many never change, "
     "and his spurs can cut deep, so if he goes for children or keeps it up, rehome or cull him: a calm rooster, or "
     "none at all, is easier, and hens lay fine without one."),
    (r"\b(?:horses?|ponies|pony|mares?|geldings?|donkeys?|mules?)\b[^?]*\b(?:limp\w*|lame|won'?t put weight|favou?ring)\b",
     "A horse limping: first look at the foot. Pick it out and check for a stone, a nail or a cut; feel the hoof for "
     "heat and the pulse at the back of the fetlock (a strong, bounding pulse means pain in the foot). A hot foot "
     "with a strong pulse that came on suddenly is most often a hoof abscess: the farrier or vet opens and drains it "
     "and it's sound in days. Call the vet the same day if it won't put weight on the leg at all, there's swelling "
     "up the leg, a wound near a joint, or it rocks back on its heels with hot front feet (laminitis: call now and "
     "keep it off grass). Rest it in a stall or small pen until you know."),
    # a fiftieth mixed sweep, 2026-12-15: chickens, ducks, rabbits and turkeys said as they are
    (r"\bducks?\b[^?]*\b(?:made|make|making|turned|turn)\b[^?]*\bmud\w*\b|\bducks?\b[^?]*\b(?:pen|run|yard)\b[^?]*\b(?:muddy|mud ?hole|swamp)\b",
     "Ducks turn any pen to mud: they dabble wherever there's water. Put the waterer and pool on a platform of gravel "
     "or a pallet over a drained pit (or a wire-topped box), so the splash drains away, and move it every week or two."
     " Deep wood chips or straw over the rest soak it up, and a run moved to fresh ground, or rested, lets it recover."
     " Wet, dirty bedding causes bumblefoot and sour smells."),
    (r"\bducks?\b[^?]*\b(?:aren'?t|are not|not|stopped|quit|won'?t) (?:laying|lay)\b",
     "Ducks that stopped laying: short days (they slow in fall and winter; a light giving 14 to 16 hours restarts "
     "them), molt, age (well past two or three years they lay less), stress from a move or a predator, or feed: they "
     "need a layer ration with niacin and oyster shell, not scratch or bread. Ducks also hide eggs: they lay early in "
     "the morning, so keep them in until about 9 and look in the bedding and the pond edge."),
    (r"\brabbits?\b[^?]*\b(?:runny|weepy|watery|crusty|gunky|goopy) eyes?\b|\brabbits?\b[^?]*\beyes?\b[^?]*\b(?:runny|weep\w*|discharge|crust\w*)\b",
     "A rabbit with runny eyes: wipe them with a clean cloth and saline, and look for a cause. Dust from hay or "
     "bedding, ammonia from a dirty cage, or a blocked tear duct are common; tooth roots overgrowing into the duct "
     "cause it too. Thick white or yellow discharge, sneezing or a wet nose is snuffles (pasteurella): keep it apart "
     "from the others and see a vet for antibiotics. Clean the cage and air it out."),
    (r"\brabbit'?s?\b[^?]*\bteeth\b[^?]*\b(?:too long|overgrown|growing|crooked|long)\b|\b(?:overgrown|long) teeth\b[^?]*\brabbits?\b",
     "A rabbit's teeth grow all its life, worn down by chewing hay. Front teeth too long or crooked (malocclusion) "
     "means it can't wear them evenly: a vet trims or files them, and some rabbits need it every few weeks; clipping "
     "with nail clippers can split them. Give unlimited grass hay and safe wood to chew. A rabbit that drools, drops "
     "food or stops eating may have overgrown back teeth: see a vet soon."),
    (r"\b(?:doe|rabbit|mother rabbit)\b[^?]*\b(?:killed|ate|eating|kill\w*|abandon\w*|scattered)\b[^?]*\b(?:babies|kits|kindle|young|litter)\b",
     "A doe that killed or ate her kits: it happens most with first litters and from stress (a dog, predators, noise, "
     "being moved), being disturbed at the nest, or a dead kit she cleaned up. Give her a quiet, covered nest box a "
     "few days before she kindles, plenty of hay and water and a good pellet, and check the nest quickly once a day. "
     "Most does do better the next time; one that does it twice shouldn't be bred again."),
    (r"\b(?:chicken |poultry |the |duck )?waterers?\b[^?]*\b(?:froze|frozen|freezing|freezes)\b",
     "A frozen chicken waterer: bring out fresh, warm water now (morning and afternoon in a hard freeze), and keep a "
     "second waterer to swap. For winter, a heated base under a metal waterer, a heated poultry waterer, or a black "
     "rubber pan in the sun. Use heaters made for it, cords out of reach, on a GFCI outlet, and nothing touching "
     "bedding: a heat lamp in a coop is a common cause of barn fires."),
    (r"\b(?:coop|hen ?house|barn|brooder|duck house)\b[^?]*\b(?:smells?|stinks?|reeks?)\b[^?]*\bammonia\b|\bammonia\b[^?]*\b(?:coop|hen ?house|brooder)\b|\b(?:chicken |hen )?coop (?:smells|stinks|reeks)\b",
     "A coop that smells of ammonia is wet manure, and it damages the birds' lungs and eyes. Clean out the wet "
     "bedding, dry the floor, and add fresh dry litter (pine shavings or straw); stir it often, or use deep litter "
     "with enough carbon to stay dry. Fix leaks and the waterer drip, and open vents high up (about a square foot per "
     "bird) so moist air gets out without a draft on the roost. If you smell it at the door, it's already too strong "
     "for them."),
    (r"\beggs?\b[^?]*\b(?:aren'?t|are not|didn'?t|did not|won'?t|never) (?:hatch\w*)\b|\bnone of\b[^?]*\beggs?\b[^?]*\bhatch\w*\b",
     "Eggs that aren't hatching: candle them at day 7 to 10 to sort clear ones (not fertile: too many hens for the "
     "rooster, an old or young rooster, cold weather) from ones that started and died. Deaths come from temperature "
     "(99.5 F in a forced-air incubator, checked with a second thermometer), humidity (about 45 to 55 percent, raised "
     "to 65 to 70 the last 3 days), not turning, power cuts, or old or washed eggs. Chicken eggs take 21 days, ducks "
     "28: give a few extra days before giving up."),
    (r"^(?!.*\bpoults?\b)[^?]*\bturkeys?\b[^?]*\b(?:sick|ill|lethargic|not eating|won'?t eat|droopy|dying|died)\b",
     "A sick turkey: separate it into a quiet, warm pen with water and feed. Look for yellow droppings or a darkened "
     "head (blackhead, carried by chickens and their worms, so keep turkeys apart from chickens), wheezing or swollen "
     "eyes (respiratory), or lameness. Turkeys hide illness and go downhill fast: call a poultry vet or your state's "
     "extension poultry lab, which can test a bird that dies."),
    (r"\b(?:chickens?|hens?|flock|birds|coop|roosters?)\b[^?]*\b(?:mites?|lice|louse)\b|\b(?:mites?|lice)\b[^?]*\b(?:chickens?|hens?|coop)\b",
     "Mites or lice on chickens: check a few birds at night with a flashlight, under the wings and around the vent "
     "(red mites hide in the coop's cracks by day and feed at night; northern fowl mites and lice stay on the bird). "
     "Treat every bird, not just the ones you saw, with a poultry dust or spray labeled for them (permethrin is "
     "common; read the label for any egg withdrawal), and repeat in 7 to 10 days to catch the hatch. Clean out all "
     "the bedding, spray or dust the roosts, nest boxes and cracks, and give them a dust bath with dry dirt and a "
     "little wood ash. Check monthly after."),
    (r"\b(?:goats?|sheep|ewes?|does?|bucks?|wethers?|lambs?|kids?)\b[^?]*\b(?:isn'?t|aren'?t|not|won'?t|stopped|quit) eating\b"
     r"|\b(?:goats?|sheep|ewes?)\b[^?]*\boff (?:her |his |its |their )?feed\b"
     r"|\b(?:goats?|sheep|ewes?|does?|cows?|steers?)\b[^?]*\b(?:isn'?t|aren'?t|not|stopped|quit|won'?t) (?:chewing|chew) (?:her |his |its |their |the )?cud\b",  # cud: sweep 536
     "A goat or sheep off its feed is the first sign of most illness, so look today. Take her temperature (rectal: "
     "normal is about 101.5 to 103.5 F); check she's chewing cud, her left side isn't swollen tight like a drum (bloat: "
     "call the vet now), her gums and inner eyelids are pink not pale (pale means worms, barber pole: a FAMACHA check "
     "and a fecal), and she's passing normal pellets. Think back: new feed, too much grain, a plant she got into, a "
     "pregnant doe near kidding (ketosis), or a buck's urinary stone (straining to pee: an emergency). A fever, "
     "bloat, straining, or still off feed tomorrow: call the vet. Meanwhile, fresh water and good hay, no grain."),
    (r"\bhow (?:do|can) (?:i|we|you) tell (?:if|whether|which) (?:a |my |the |this |that )?(?:hens?|chickens?)\b[^?]*\b(?:is|are) laying\b",
     "Telling whether a hen is laying: a layer's comb and wattles are large, bright red and soft; a non-layer's are "
     "small, pale and dry. Her vent is large, moist and oval in a layer, small, dry and puckered in one that isn't. "
     "Hold her and feel her pubic bones (the two thin points either side of the vent): two or three fingers apart "
     "in a layer, about one finger in one that isn't. Yellow breeds also bleach (the beak, then the legs) as they "
     "lay. To catch the right hen, shut her alone in a crate overnight with a nest, or look for her color of egg."),
    (r"\b(?:trim\w*|rasp\w*|shoe\w*)\b[^?]*\bhorse'?s?'? (?:hoo(?:f|ves)|feet)\b"
     r"|\bhorse'?s?'? (?:hoo(?:f|ves)|feet)\b[^?]*\b(?:trim\w*|rasp\w*|too long)\b",
     "A horse's hooves want a trim every 6 to 8 weeks (sooner in spring growth, later in winter), and most people "
     "have a farrier do it: a bad trim can lame a horse. If you learn to do it yourself, learn beside a farrier "
     "first. The basics: pick and clean the hoof, nip the wall level with hoof nippers working around from heel to "
     "toe, never into the white line, then rasp it flat and level so the hoof sits square, with a slight round to the "
     "edge (a mustang roll) so it doesn't chip. Leave the sole and frog alone except for flaky loose bits. Cracks, "
     "heat, a bad smell (thrush) or lameness: call the farrier or vet."),
    (r"\b(?:burrs?|burdocks?|stickers|foxtails?|sticktights)\b[^?]*\b(?:dogs?|cats?|fur|coat|horse'?s? mane|mane|tail)\b",
     "Burrs out of a coat: work a little coconut oil, cooking oil or detangling spray into the clump to loosen it, "
     "then tease it apart with your fingers and a wide-toothed comb from the outside in, holding the fur at the skin "
     "so it doesn't pull. A matted one the comb won't move: cut it out carefully with blunt scissors, the blade flat "
     "against your fingers between it and the skin. Foxtails in the ears, eyes, nose or between the toes go to the "
     "vet, since they work their way in."),
    (r"\b(?:clean\w*|scrub\w*)\b[^?]*\b(?:water )?troughs?\b|\btroughs?\b[^?]*\b(?:algae|green|slimy|dirty)\b",
     "Cleaning a water trough: tip or drain it, scrub the sides and bottom with a stiff brush, and rinse; for algae, "
     "scrub with about a cup of bleach in 5 gallons of water, then rinse it out well before refilling. "
     "Weekly in summer. It stays cleaner in the shade, sized so it's drunk down in a few days, and a few goldfish in a "
     "big stock tank eat algae and mosquito larvae (never with bleach)."),
    (r"\bbarn cats?\b|\b(?:farm|outdoor) cats?\b[^?]*\b(?:health\w*|care|vaccin\w*|feed\w*)\b",
     "Keeping barn cats healthy: spay or neuter them (fewer fights, roaming and kittens, longer lives), rabies "
     "vaccination plus the core shots, and worming and flea treatment from the vet. Feed them every day, cat food in "
     "a raised spot the dogs and raccoons can't reach: a fed cat still hunts, and stays put. Fresh water that doesn't "
     "freeze, and a warm, dry place out of the wind with straw bedding (not hay or blankets, which hold damp). Never "
     "use rat poison where they hunt."),
    (r"^(?!.*\b(?:the|a|his|her|my) bit\b).*(?:\bhorses?\b[^?]*\b(?:bit(?:es|ing|e)?|nip\w*)\b|\b(?:bit(?:es|ing)|nip\w*)\b[^?]*\bhorses?\b)",
     "A horse that bites: often it's learned from hand-fed treats, so stop those, or give them only in a bucket. When "
     "he reaches with his teeth, a sharp sound and a quick bump of your elbow or a firm push away, at once, then carry "
     "on as if nothing happened; never slap his face, which makes him head-shy. Keep your space: he moves out of "
     "yours, not you out of his. Rule out a cause: pain from saddle fit, his teeth or ulcers makes horses nippy, so "
     "the vet or a dentist if it's new. A trainer helps with a real biter."),
    (r"\b(?:keep|keeping)\b[^?]*\b(?:goat|doe|cow)\b[^?]*\bin milk\b|\b(?:goat|doe)\b[^?]*\b(?:milk (?:production|supply)|drying up|milking longer)\b",
     "Keeping a goat in milk: milk her on a steady schedule, twice a day at the same times (once a day works but she "
     "makes less), and milk her out fully each time. Feed for it: good alfalfa or mixed hay free choice, a grain "
     "ration while milking (about a pound per 3 pounds of milk), loose minerals and plenty of clean water, which "
     "matters most. A doe gives most at 6 to 8 weeks after kidding and tapers over about 10 months; many are bred "
     "again yearly, but some milk on through a second year without kidding."),
    (r"\b(?:tell|know|check)\w*\b[^?]*\beggs?\b[^?]*\bfertile\b|\bfertile\b[^?]*\b(?:or not|how (?:can|do) (?:i|you) tell)\b",
     "Telling a fertile egg: crack it onto a plate and look at the small white spot on the yolk. Infertile, it's a "
     "solid, irregular dot; fertile, it's a bullseye, a white ring about 1/8 inch across with a clear center. To tell "
     "without cracking, set it in the incubator and candle it after 4 to 7 days in a dark room: veins spreading from a "
     "dark spot mean it's growing; a clear egg was infertile. No rooster, no fertile eggs."),
    (r"^(?![^?]*\bhow often\b)[^?]*?(?:\b(?:trim|cut|clip)\w*\b[^?]*\b(?:goat|sheep)(?:'?s)? (?:hooves|hoofs|feet)\b|\bhoof trimm\w*\b[^?]*\b(?:goats?|sheep)\b)",
     "Trimming a goat's hooves: on a milk stand or tied short, with hoof shears and gloves. Pick each foot up like a "
     "horse's and clean it out. Trim the hoof wall that's folded over the sole until it's level with the sole, then "
     "the heel and the toe so the bottom is flat and parallel to the hairline. Take thin slices and stop when the sole "
     "turns pink (blood is close); a little cornstarch or blood stop powder stops a nick. Every 4 to 8 weeks, and look "
     "for a foul smell or gray, crumbly tissue between the toes, which is foot rot."),
    (r"^(?![^?]*\b(?:waterers?|water|fountains?|feeders?|eggs?)\b)[^?]*?(?:\b(?:chickens?|hens?|flock|coop)\b[^?]*\b(?:for|through|ready for|into) (?:the )?winter\b"
     r"|\bwinteriz\w*\b[^?]*\b(?:chickens?|coop|flock)\b)",
     "Getting chickens ready for winter: a dry coop out of the wind, with vents up high above the roosts; damp air, "
     "not cold, is what gives frostbite, so never seal it tight. Cold-hardy breeds don't need heat, and a heat lamp "
     "is a common cause of coop fires. Deep litter (fresh shavings or straw added on top) keeps the floor warm. "
     "Water freezes: a heated base or two waterers swapped morning and evening. A little scratch grain in the "
     "evening helps them through cold nights, and wide roosts let them cover their toes. Laying slows with the short "
     "days and the molt; a light on a timer to about 14 hours keeps it up, if you want that."),
    (r"\bcull\w*\b[^?]*\b(?:hens?|chickens?|layers?)\b|\b(?:hens?|chickens?)\b[^?]*\b(?:stopped|quit|not) laying\b[^?]*\b(?:cull|keep|stew|butcher)\w*\b",
     "When to cull a hen: most lay well for 2 to 3 years, then less each year. A hen still laying has a big, red, "
     "waxy comb, a wide, moist vent, and pubic bones (two points either side of the vent) three fingers or more "
     "apart; one that's quit has a small, pale, dry comb and vent, and the bones two fingers or less apart. Check in "
     "late fall, but not during the molt, when good layers look like quitters too. A sick or injured hen that won't "
     "mend comes out sooner. An old hen makes good stock or stew, slow-cooked."),
    (r"\b(?:take|pull|remove|taking)\b[^?]*\b(?:rams?|bucks?|billy)\b[^?]*\bout\b|\b(?:rams?|bucks?)\b[^?]*\b(?:in with|put in|stay in|leave in)\b",
     "The ram in and out: a ewe comes into heat about every 17 days, so 34 days with the ram covers two heats and 51 "
     "days three; a tight lambing season means taking him out at about 35 to 40 days. Lambs come about 147 days (5 "
     "months) after he goes in, so put him in 5 months before you want lambs (late fall for spring lambs). A ram "
     "harness's crayon marks the ewes he's bred, and changing the color after 17 days shows who came back into "
     "heat. For goats it's the same idea: a 21-day cycle and about 150 days to kidding."),
)


# words that ask about carrying young, the only ones that get a gestation's length from `say`
_ASKS_CARRYING = re.compile(
    r"\b(?:pregnan\w*|gestat\w*|carr(?:y|ies|ying|ied)|due|bred|breed\w*|expecting|in (?:kid|lamb|calf|foal|pig)|"
    r"kidd\w*|kindl\w*|farrow\w*|whelp\w*|calv\w*|foal\w*|lambing|freshen\w*|give birth|have (?:her )?(?:babies|young)|"
    r"how long (?:is|are|does|do|until|till|before)|how many days|when (?:will|is|does|do) (?:she|they|my|the|our))\b", re.I)


def say(context, words: str = "", today: Optional[date] = None) -> str:
    """The fact his words ask for the animal they name (see the module's opening; bees in the depth of winter,
    `BEES_COLD`, are checked just before the seasons' stock: sweep 390; rabbits in winter, `RABBITS_COLD`, before all:
    sweep 391, with horses in winter, `HORSES_COLD`: sweep 395, and tube-feeding a lamb and getting ready for calving, `LAMBING`: sweeps 397 and 407, and butchering day,
    `HOG_DAY`: sweep 398, geese in winter, `GEESE_COLD`: sweep 399, and the coop in deep
    winter, `COOP_COLD`: sweep 404, before "what can it eat" takes scratch or a frozen egg, and dogs in winter, `DOGS_COLD`:
    sweep 410, and goats', `GOATS_COLD`: sweep 418):
    worming, the coop and a pig's
    feed by their words ("how much do they eat", "how much feed" or "how much should I feed": sweep 503), a flock's feed for the hens said, else his own ("my flock": core/flock.py), weaning, space and weight (space first: "how big a cage" or "how big should a rabbit hutch be" is a cage) by the animal or its
    young, then the rest; "should I get goats or pigs?" side by side (`compare`, only when asked as a choice: "should
    I get", or "or" with "better" or "which") and "what animals should I start with?" (`START_WITH`) first; before
    all, a deer's fawns (`DEER`: fawns or carrying asked, no farm animal named), the fryers a doe or so many raise a year (`rabbits_a_year`, her litters or young a year asked any way, never
    with a goat or another animal named), so a rabbit's doe is never a goat; the hens'
    water in a freeze, hens left without food or water (`HENS_WITHOUT`), an egg still good (`EGGS_GOOD`), bees swarming
    or clustered on a porch, tree or fence (`BEES_SWARM`; keeping or stopping them from swarming goes on to `bee_answer`), when to order chicks and bees through winter (or "to bed") by their own words; how cold or hot
    is too much (`COLD`, `HEAT`) by the animal or its young, an animal not in them said so (never its gestation;
    bees and the coop go on to their own); a gestation's length only when the words ask about carrying young
    (`_ASKS_CARRYING`), else "" for an animal named so the model answers ("which animal?" when none is). Before all of these, what an animal may eat (`can_eat`; a food it doesn't
    have, left to the model), a dog's or cat's care or emergency (`pet_answer`), the stock and bees in spring
    (`SPRING_STOCK`: a hive after winter, spring pasture, lambing; then `SUMMER_STOCK`: bees in the heat, a
    cool barn, ticks on a dog; then `FALL_STOCK`: hens into winter, culling a hen, the ram in and out, telling a fertile egg, trimming a goat's hooves, a horse that bites, a goat
    kept in milk, burrs in a coat, a dirty trough, barn cats kept healthy), the herd's care (`stock_answer`), the flock's everyday care (`hen_answer`) and keeping bees (`bee_answer`: starting,
    mites, a queenless hive, syrup, wax, plants, splits, bears) and a broody hen (`BROODY`). Hens to a rooster
    (`HENS_PER_ROOSTER`) hears hens or chickens per rooster."""
    today = today or date.today()
    said = str(words or "")
    cold = next((answer for pattern, answer in RABBITS_COLD + HORSES_COLD + LAMBING + HOG_DAY + GEESE_COLD + COOP_COLD + DOGS_COLD + GOATS_COLD if re.search(pattern, said, re.I)), None)
    if cold:  # rabbits in winter, before all (sweep 391: snow got "I don't have that food")
        return cold
    eats = can_eat(said)  # what an animal can eat, first (a livestock sweep, 2026-12-10)
    if eats:
        return eats
    pet = pet_answer(said)  # a dog's or cat's care or emergency (a pet sweep, 2026-12-10)
    if pet:
        return pet
    for pattern, answer in BEES_COLD + SPRING_STOCK + SUMMER_STOCK + FALL_STOCK:  # the stock and bees by season (2026-12-13 sweeps;
        # bees in the depth of winter, `BEES_COLD`, first: sweep 390)
        if re.search(pattern, said, re.I):
            return answer
    bees = bee_answer(said)  # keeping bees (a bee and orchard sweep, 2026-12-11)
    if bees:
        return bees
    stock = stock_answer(said)  # the herd's care (a livestock sweep, 2026-12-11)
    if stock:
        return stock
    hens = hen_answer(said)  # the flock's everyday care (a chicken sweep, 2026-12-11)
    if hens:
        return hens
    if _FOOD_ASKED.search(said):  # a food the table doesn't have is the model's, never a gestation or a feed figure
        return "Which animal? I don't have that food in my table of what animals can eat."
    if re.search(r"\bbroody\b|\bbrooding\b[^?]*\bhens?\b", said, re.I):
        return BROODY
    if re.search(r"\bhow (?:many|long)\b[^?]*\b(?:fawns?|deer)\b|\b(?:fawns?|deer)\b[^?]*\bhow (?:many|long)\b", said, re.I) \
            and re.search(r"\b(?:fawns?|pregnant|gestation|carry|carries)\b", said, re.I) and not re.search(
                r"\b(?:goats?|sheep|cows?|cattle|pigs?|horses?|rabbits?|chickens?)\b", said, re.I):
        return DEER  # a wild doe is never a goat (the eighth review: a deer doe's fawns got a goat's gestation)
    if re.search(r"\b(?:a|my|the|our|each|one|her|rabbit|meat|\d+|two|three|four|five|ten)\s+does?\b", said, re.I) and re.search(
            r"\bhow many\b", said, re.I) and not re.search(r"\b(?:goats?|sheep|ewes?|deer|fawns?|does? goats?|cows?|"
                                                          r"pigs?|sows?|kids|dogs?|cats?)\b", said, re.I) and (
            re.search(r"\b(?:rabbits?|kits|fryers|bunnies|litters)\b", said, re.I)  # several litters: a rabbit's
            and (re.search(r"\b(?:a|per|each) year\b|\bfrom\b|\blitters\b|\b(?:fryers|kits|rabbits|bunnies)\b[^?]*"
                           r"\b(?:have|raise|give|produce|make)\b", said, re.I))):
        return rabbits_a_year(said)  # a rabbit's doe, before any goat's (the sixth review: "litters" too)
    if re.search(r"\b(?:what|which) (?:animals?|livestock)\b[^?]*\b(?:start|first|begin)\b|\bstart with\b[^?]*\b"
                 r"(?:animals?|livestock)\b", said, re.I):
        return START_WITH
    # a choice of animals only when asked as one ("should I get...", "goats or pigs better?"), never a bare "or" in
    # "bred on March 3 or 4" or "how long are goats or sheep pregnant?" (the review)
    choosing = re.search(r"\bshould (?:i|we) (?:get|raise|keep|buy|start)\b", said, re.I) or (
        re.search(r"\bor\b", said, re.I) and re.search(r"\b(?:better|worth it|which)\b", said, re.I))
    if choosing:
        pattern = {k: (r"chickens?|hens?|layers?" if k == "chicken" else r"ducks?" if k == "duck"
                       else GESTATION[k][0],) for k in PROFILE}
        plain = re.sub(r"\bdoes\s+(?=(?:a|an|my|the|it)\b)", "", said)
        hits = [(m.start(), k) for k, (p,) in pattern.items() for m in [re.search(rf"\b(?:{p})\b", plain, re.I)] if m]
        found = [k for _at, k in sorted(hits)]  # in the order he said them ("goats or pigs": goats first)
        if found:
            return compare(found[:3])
    if re.search(r"\b(?:worm|deworm)\w*\b", said, re.I) and re.search(r"\bgoats?\b|\bsheep\b", said, re.I):
        return WORMING
    weather = re.search(r"\bhow (cold|hot)\b[^?]*\btoo (?:cold|hot)\b|\btoo (cold|hot) (?:out(?:side)? )?for\b", said,
                        re.I)
    if weather:
        table = COLD if (weather.group(1) or weather.group(2)).lower() == "cold" else HEAT
        animal = animal_in(said, {k: (r"chickens?|hens?|chicks?|flock" if k == "chicken" else r"ducks?" if k == "duck"
                                      else r"cows?|cattle|calves|calf" if k == "cow" else GESTATION[k][0],)
                                  for k in table})
        young = re.search(r"\b(" + "|".join(_YOUNG) + r")\b", said, re.I)
        animal = animal or (_YOUNG.get(young.group(1).lower()) if young else None)  # "lambs": the sheep's
        if animal:
            return table[animal]
        # a dog's or a horse's never falls through to its gestation (the review, 2026-12-02); bees and the coop go on
        # to their own answers below
        if not re.search(r"\b(?:bees?|hives?|beehives?|coop|deep litter)\b", said, re.I):
            return ("I know how much cold and heat chickens, ducks, goats, sheep, pigs, rabbits and cattle take; for "
                    "that one, ask your vet.")
    if re.search(r"\bclean\w*\b[^?]*\bcoop\b|\bcoop\b[^?]*\bclean\w*\b|\bdeep litter\b", said, re.I):
        return COOP_CLEANING
    if re.search(r"\b(?:pigs?|hogs?|feeder pigs?)\b", said, re.I) and re.search(
            r"\bhow much (?:feed )?(?:do|does|will|should)\b[^?]*\beat\b|\bhow much feed\b|"
            r"\bhow much (?:should|do|can) (?:i|we) feed\b", said, re.I):  # sweep 503
        return PIG_FEED
    if re.search(r"\b(?:chickens?|hens?|flock|coop)\b", said, re.I) and re.search(r"\bwater\w*\b[^?]*\bfreez\w*|"
                                                                                r"\bfreez\w*\b[^?]*\bwater", said, re.I):
        return WATER_FROZEN
    if re.search(r"\b(?:eggs?)\b[^?]*\b(?:still good|gone bad|go bad|bad|fresh|rotten|float\w*|old)\b|\bfloat test\b", said,
                 re.I) and not re.search(r"\b(?:sell|price|cost|charge|lay\w*|hatch\w*|incubat\w*)\b", said, re.I):
        return EGGS_GOOD
    if re.search(r"\b(?:bees?|hives?)\b[^?]*\bswarm\w*\b|\bswarm\w*\b[^?]*\b(?:bees?|hives?|tree|branch)\b|"
                 r"\bcatch\w* (?:a |the )?swarm\b|\bbees (?:are )?(?:hanging|clustered|clustering|balled up) (?:on|from|off|in|under) "
                 r"(?:the |my |our |a )?(?:porch|tree|branch|fence|eaves?|mailbox|car|post|bush)\b", said, re.I) \
            and not re.search(r"\b(?:prevent\w*|stop|keep)\b[^?]*\bswarm\w*", said, re.I):  # stopping one: bee_answer
        return BEES_SWARM
    if re.search(r"\b(?:chickens?|hens?|flock)\b[^?]*\b(?:go|last|survive|be left|live|manage)\b[^?]*\bwithout (?:any )?"
                 r"(?:food|feed|water)\b", said, re.I):  # a survival sweep, 2026-12-10: it went to the model
        return HENS_WITHOUT
    if re.search(r"\b(?:order|buy|get)\b[^?]*\bchicks\b", said, re.I) and re.search(r"\bwhen\b", said, re.I):
        return ORDER_CHICKS
    if re.search(r"\b(?:bees?|hives?|beehives?)\b", said, re.I) and re.search(r"\bwinter\w*\b|\bto bed\b", said, re.I):
        return BEES_WINTER
    if re.search(r"\b(?:chickens?|hens?|layers?|flock)\b", said, re.I) and re.search(
            r"\bhow much (?:feed )?(?:do|does|will|should)\b[^?]*\beat\b|\bhow much feed\b|"
            r"\bhow much (?:should|do|can) (?:i|we) feed\b", said, re.I):  # "how much should I feed chickens": sweep 503
        fed = feed_for(said)  # the number he said first ("25 hens in my flock"), else his own flock's
        mine = 0 if fed else (_my_hens(context) if re.search(r"\b(?:my|our) (?:flock|hens|chickens|layers)\b", said,
                                                             re.I) else 0)
        fed = fed or feed_for(f"{mine} hens")
        return (fed.replace(f"For {mine} laying hens", f"For your {mine} hens", 1) if fed and mine else fed) or HEN_FEED
    if re.search(r"\bgoats?\b", said, re.I) and re.search(r"\bhow long (?:do|does|will|can|should)\b[^?]*\b(?:give|"
                                                             r"milk|in milk|lactate)\b", said, re.I):
        return GOAT_MILKING
    # the space first: "how big a cage does a rabbit need?" is a cage's size, never a weight (the review)
    for asked, table, verb in ((r"\bwean\w*\b", WEANING, "is weaned"),
                               (r"\bhow much (?:space|room)\b|\bhow big (?:a|of a) (?:cage|hutch|pen|coop)\b|"
                                r"\bhow big (?:should|does|do) (?:a |my |the |our )?[a-z]+ (?:cage|hutch)s? (?:be|need to be)\b|"
                                r"\bsquare feet\b|\bsq\.? ?ft\b|\bsqft\b", SPACE, "needs"),  # "sq ft" too (the review)
                               (r"\bweigh\b|\bhow heavy\b|\bhow big (?:do|does|will|can) [^?]*\b(?:get|grow)\b", WEIGHT,
                                "weighs")):
        if re.search(asked, said, re.I):
            patterns = {k: (r"chickens?|hens?|pullets?|roosters?" if k == "chicken" else r"ducks?" if k == "duck"
                            else GESTATION[k][0],) for k in table}
            animal = animal_in(said, patterns) or _YOUNG.get((re.search(r"\b(" + "|".join(_YOUNG) + r")\b", said,
                                                                        re.I) or [None, ""])[1].lower())
            if animal is None or animal not in table:
                return "Which animal? I have " + ", ".join(table) + "."
            if table is WEIGHT:
                return f"{animal.capitalize() + ('' if animal == 'sheep' else 's')}, grown: {table[animal]}."
            if table is WEANING:  # the young is weaned, never "a cow"
                young = {"goat": "kid", "sheep": "lamb", "pig": "piglet", "rabbit": "kit", "cow": "calf"}[animal]
                return f"A {young} is weaned {table[animal]}."
            return f"A {animal} {verb} {table[animal]}."
    if re.search(r"\b(?:hens?|chickens) (?:per|to|for) (?:a |one |each )?rooster|\brooster (?:per|for|to) (?:how many )?hens?\b|"
                 r"\bhow many hens (?:per|for|to|does|can) (?:a|one)? ?rooster", said, re.I):
        return HENS_PER_ROOSTER
    if re.search(r"\b(?:pullets?|hens?|chickens?|chicks?)\b", said, re.I) and re.search(
            r"\bhow old\b|\bwhat age\b|\bwhen (?:do|will|does|should)\b[^?]*\bstart (?:laying|to lay)|\bhow long "
            r"(?:until|till|before)\b[^?]*\b(?:laying|to lay)", said, re.I):
        return POINT_OF_LAY
    if re.search(r"\bhow long (?:do|does|will|can)\b[^?]*\blive\b|\blife ?span\b|\blife expectancy\b", said, re.I):
        animal = animal_in(said, LIFESPAN)
        if animal is None:
            return "Which animal? I have " + ", ".join(LIFESPAN) + "."
        return f"A {animal} lives {LIFESPAN[animal][1]}."
    # a litter box or cat litter is never kittens ("the cat won't use the new litter" got a cat's litter size: a
    # twenty-fifth mixed sweep, 2026-12-14)
    if re.search(r"\b(?:litters?|how many (?:babies|kids|kits|piglets|lambs|calves|puppies|kittens|young))\b", said, re.I) \
            and not re.search(r"\blitter (?:box|boxes|tray|pan|scoop)\b|\b(?:new|cat|clumping|clay|pine|the) litter\b(?! (?:of|size))"
                              r"|\b(?:use|using|uses|change|scoop|clean) (?:the |her |his |its )?litter\b", said, re.I):
        animal = animal_in(said, {k: GESTATION[k] for k in LITTER})
        young = re.search(r"\b(kids|kits|piglets|lambs|calves|puppies|kittens)\b", said, re.I)
        if animal is None and young:
            animal = {"kids": "goat", "kits": "rabbit", "piglets": "pig", "lambs": "sheep", "calves": "cow",
                      "puppies": "dog", "kittens": "cat"}[young.group(1).lower()]
        if animal is None:
            return "Which animal? I have " + ", ".join(LITTER) + "."
        return f"A {animal} usually has {LITTER[animal]}."
    if re.search(r"\b(?:breed|bred|breeding)\b", said, re.I) and re.search(r"\b(?:when|how old|what age|old enough)\b",
                                                                          said, re.I) \
            and not re.search(r"\bdue\b", said, re.I):
        if re.search(r"\bdoes?\b", said, re.I) and not re.search(r"\b(?:goats?|rabbits?|deer)\b", said, re.I):
            return (f"A goat doe: breed her {BREED_AGE['goat']}. A rabbit doe: {BREED_AGE['rabbit']}. Breeding one "
                    "too young stunts her and risks a hard birth.")  # "my doe" is either (never guessed)
        animal = animal_in(said, {k: GESTATION[k] for k in BREED_AGE})
        if animal is None:
            return "Which animal? I have " + ", ".join(BREED_AGE) + "."
        return f"Breed a {animal} {BREED_AGE[animal]}. Breeding one too young stunts her and risks a hard birth."
    # the last answer, a gestation, only when his words ask about carrying young: "the dog keeps shaking his head" or
    # "the dog has diarrhea" named an animal and got its gestation (a twenty-fifth mixed sweep, 2026-12-14); now
    # nothing, so the model answers; with no animal named it still asks which
    animal = animal_in(said, GESTATION)
    if animal is None:
        return "Which animal? I have " + ", ".join(GESTATION) + "."
    if not _ASKS_CARRYING.search(said):
        return ""
    (typical, low, high), note = GESTATION[animal][1], GESTATION[animal][2]
    bred = bred_on(said, today)
    if bred:
        return due_date(animal, bred, today) + (f" ({note.capitalize()}.)" if note else "")
    return (f"A {animal} carries about {typical} days ({low} to {high})" + (f": {note}" if note else "") +
            ". Tell me when she was bred (\"bred on March 3\") and I'll say her due date.")


def register_animal_fact_actions(registry) -> None:
    """Registers animal_facts and pet_care, a dog's or cat's trouble from `pet_answer` alone (sweep 127: kept apart
    from the livestock answers) (both read only)."""
    from core.assistant_actions import AssistantAction

    registry.register(AssistantAction(
        name="animal_facts", domain="flock",
        description="Livestock facts: how long an animal is pregnant and her due date from a breeding date, when to "
                    "breed, litter size, lifespan, hens to a rooster, when pullets start laying.",
        parameters={"type": "object", "properties": {"question": {"type": "string", "description": "his words"}},
                    "required": []},
        handler=lambda c, a: say(c, str(a.get("question") or "")), prompt_arg="question",
        trigger_phrases=("how long are goats pregnant", "gestation", "due date", "hens per rooster",
                         "start laying")))
    registry.register(AssistantAction(
        name="pet_care", domain="flock",
        description="A dog's or cat's trouble or care said as it is: not eating, throwing up, fleas, ticks, scratching, "
                    "digging, shaking, skunked, a bite, the litter box, a barn cat gone missing; poisonings to the vet.",
        parameters={"type": "object", "properties": {"question": {"type": "string", "description": "his words"}},
                    "required": []},
        handler=lambda c, a: pet_answer(str(a.get("question") or "")) or (
            "Which trouble? Say what the dog or cat is doing, like \"the dog won't eat\"."),
        prompt_arg="question", trigger_phrases=("the dog won't eat", "the cat won't eat", "dog threw up")))
