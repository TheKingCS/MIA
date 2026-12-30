"""The animal emergency floor: an animal in danger now, said as it is, gets the vet first and the first thing to do.

What it is: the animals' counterpart of core/first_aid_floor.py. A sweep of animal emergencies said as statements
(2026-12-14) sent 27 of 30 to the model: "my dog got hit by a car", "my cat can't pee", "my horse is rolling and
sweating", "my ewe has a lamb stuck", and animal_facts.say, reached with them, gave a gestation's length.
What it does: `answer(words)` is the fixed reply for an animal named in an emergency said as it's happening, or None.
The reply opens with the vet (`VET_FIRST`) and then the first thing to do for that kind (`KINDS`, most urgent first;
the first that fits is said). A question asked ahead ("how do I treat bloat?", "what is colic?") is never one: those
go on to their own answers. A person hurt beside the animal is the person floor's, which runs first in a turn.
An emergency of a kind in `_OWN_KINDS` the animals' own answers already cover and send to the vet (a dog's grapes, a
goat's bloat: `_own_answer`) gets that fuller answer instead. `respond(words, history)` is the same, but None when
the reply was already said in this conversation, so the next words in the same emergency go on to the model.
How: pure logic, regexes over the words lowercased; the animals are the person floor's `_ANIMAL` words. Every
reply's advice follows common veterinary first aid (AVMA's and the state extension services'), and none gives a
drug or a dose: those are the vet's.
"""

import re
from typing import Optional

from core.first_aid_floor import _ANIMAL, normalised

VET_FIRST = ("This is an emergency for the animal: call your vet or an emergency vet now (their after-hours line at "
             "night). Keep yourself safe too: a hurt or frightened animal bites and kicks. ")

# A question asked ahead, not one happening: these go on to their own answers ("how do I treat bloat in a goat?")
_ASKED_AHEAD = re.compile(r"^\s*(?:hey mia,? )?(?:how (?:do|can|should|would|could|often|long|much|many)|what (?:is|are|"
                          r"causes|does|do you|should i feed)|why do|when (?:do|should|is)|can (?:a|i|you|goats?|dogs?|"
                          r"cats?|horses?|cows?)|is it|are (?:goats?|dogs?|cats?)|should i (?:vaccinate|worm|feed)|"
                          r"which|where)\b|\b(?:what (?:should|do|would) (?:i|we) do|what to do) (?:if|when)\b|"
                          r"^\s*(?:hey mia,? )?(?:if|in case)\b", re.I)

# (kind, the words that say it, what to do after the vet). Most urgent first; the first that fits is said.
KINDS: list[tuple] = [  # choking's and bloat's advice is by the animal (`_BY_ANIMAL`)
    ("ice", re.compile(r"\bfell (?:through|in(?:to)?) (?:the )?ice\b|\bthrough the ice\b|\bin the (?:pond|creek|river|"
                       r"lake) and can'?t get out\b"),
     "Don't go onto the ice after it: people drown that way. Call for help, and reach it from the bank with a pole, "
     "a rope, a ladder laid flat or a branch. Once out, dry it and get it warm slowly, and to the vet."),
    ("choking", re.compile(r"\bchok\w*\b|\bsomething stuck in (?:its|his|her|their) throat\b|\bgagging\b")),
    ("breathing", re.compile(r"\b(?:isn'?t|not|stopped|can'?t) breath\w*\b|\bbreath\w* (?:with (?:its|his|her|their) )?"
                             r"mouth open\b|\bopen[- ]mouth(?:ed)? breath\w*\b|\bgasping\b|\bstruggling to breathe\b|"
                             r"\bblue (?:tongue|gums)\b"),
     "Trouble breathing: keep it calm, cool and still (a cat in its carrier), don't hold it on its back, and go now. "
     "Not breathing at all and no heartbeat: the vet can talk you through rescue breaths on the way."),
    ("bleeding", re.compile(r"\bspurt\w*\b|\bbleed\w*\b(?:.{0,20}\b(?:bad|badly|a lot|won'?t stop|everywhere|heavily)\b)?|"
                            r"\b(?:cut|gash|wound|torn)\b.{0,25}\b(?:deep|bad|badly|open|leg|neck|chest|belly)\b"),
     "Press a clean pad or cloth hard on the bleeding and keep pressing; don't lift it to look. Wrap it firmly over "
     "the pad (not so tight the foot swells), add more layers if it soaks through, and keep the animal still."),
    ("hit", re.compile(r"\bhit by (?:a |the )?(?:car|truck|vehicle|tractor)\b|\b(?:ran|run) over\b|\battacked\b|\bmauled\b|"
                       r"\b(?:broken|broke) (?:leg|wing|bone|back|hip)\b|\b(?:leg|wing) is broken\b|\bkicked by\b|"
                       r"\bfell (?:off|from|out of)\b"),
     "Move it as little as you can: slide it onto a board, a blanket or a coat as a stretcher, keeping its back "
     "straight. Muzzle a hurt dog with a soft strip of cloth unless it's vomiting or struggling to breathe, keep it "
     "warm and quiet, and press on any bleeding. Even one that seems fine can be bleeding inside."),
    ("poison", re.compile(r"\b(?:ate|eaten|got into|got hold of|chewed|drank|swallowed|licked)\b.{0,30}\b(?:poison\w*|antifreeze|"
                          r"rat bait|mouse bait|slug bait|azaleas?|rhododendrons?|yew|oleander|foxglove|nightshade|"
                          r"wild cherry|cherry leaves|laurel|hemlock|bracken|lily|lilies|sago palm|tylenol|ibuprofen|"
                          r"pills|medicine|chocolate|xylitol|grapes|raisins|onions?|fertili[sz]er|pesticide|insecticide|"
                          r"weed killer|lead|paint|moldy|mouldy|pond water|algae|scum|lye|drain cleaner|bleach|caustic soda|"
                          r"sodium hydroxide|ammonia|battery acid)\b|\b(?:lye|drain cleaner|bleach|caustic soda|sodium "
                          r"hydroxide|battery acid)\b.{0,60}\b(?:licked|ate|drank|swallowed|chewed)\b|\bpoisoned\b|"
                          r"\bfoaming at the mouth\b"),  # caustics, either way round (a hundred-and-sixty-first mixed day,
                          # 2026-12-18: "the lye spilled on the counter and the dog licked it" got nothing)
     "Keep the package, or a piece of the plant, to show the vet, and say what it ate, how much and when. Don't make "
     "it throw up unless the vet tells you to. Livestock: take it off that feed or pasture now, and check the rest."),
    # a horse into cattle feed or mineral (sweep 539, 2026-12-30): monensin and the other ionophores kill horses in
    # small amounts, and "the horse ate cattle feed" got nothing; a cow eating its own feed never fits (horses only)
    ("ionophore", re.compile(r"\b(?:horses?|pon(?:y|ies)|donkeys?|mules?|foals?|mares?|geldings?|stallions?)\b.{0,40}\b(?:ate|eaten|got into|"
                             r"got hold of|chewed|licked|eating)\b.{0,30}\b(?:cattle|cow|calf|steer|feedlot) (?:feed|minerals?|"
                             r"supplements?|licks?|tubs?|pellets?|blocks?|rations?)\b|\b(?:horses?|pon(?:y|ies)|donkeys?)\b.{0,60}"
                             r"\b(?:monensin|rumensin|lasalocid|bovatec|ionophores?)\b"),
     "Cattle feed and mineral can hold monensin (Rumensin) or another ionophore, which poisons horses in small "
     "amounts: call now even if the horse looks fine, and keep the bag or tag to read the vet what's in it. Take the "
     "rest away, and keep the horse quiet and still while you wait: no riding or exercise, since the poison harms "
     "the heart."),
    ("grain", re.compile(r"\b(?:got into|broke into)\b.{0,20}\b(?:the )?(?:grain|feed|corn)(?: bin| barrel| room| "
                         r"bag| sack|s)?\b|\bate too much (?:grain|feed|corn)\b"),
     "Grain overload: take away the rest of the grain and let it have hay but only a little water until the vet "
     "says, and tell them how much it ate and when. It can look fine for hours and then go down, so call now, "
     "before it shows signs. A horse that got into grain is at risk of founder (laminitis) for days."),
    ("bloat", re.compile(r"\bbloat\w*\b|\b(?:belly|stomach|left side|side) (?:is )?(?:swollen|tight|hard|huge|"
                         r"swelling)\b|\bswollen (?:belly|stomach|left side)\b|\btrying to (?:throw up|vomit)\b|"
                         r"\bretch\w*\b|\bdry heav\w*\b"),
     "by the animal (`_BY_ANIMAL`)"),
    ("urine", re.compile(r"\bcan'?t (?:pee|urinate)\b|\b(?:isn'?t|not|hasn'?t) (?:peed|peeing|urinating)\b|"
                         r"\bstraining to (?:pee|urinate)\b|\bblocked\b"),
     "An animal straining with no urine coming out, a male cat or a wether or buck goat above all, can have a "
     "blocked bladder, and it can die within a day or two. Go now; don't wait to see if it passes."),
    ("colic", re.compile(r"\bcolic\w*\b|\brolling\b.{0,30}\b(?:sweat\w*|pawing|won'?t eat|kicking (?:at )?(?:its|his|her) "
                         r"belly)\b|\b(?:pawing|kicking at (?:its|his|her) belly|looking at (?:its|his|her) (?:side|"
                         r"flank))\b|\b(?:horse|pony|donkey|mule|gelding|mare|stallion)'?s? (?:is |keeps )?(?:rolling|thrashing)\b(?! (?:around )?in (?:the )?(?:mud|dirt|sand|snow|grass|dust|hay|"
                         r"pasture|field))"),
     "Colic: take away all feed (water can stay), and if it's safe for you, keep the horse standing and walk it "
     "quietly; don't let it throw itself down in a stall. Note its heart rate and whether you hear gut sounds for "
     "the vet. Give no medicine unless the vet says."),
    ("birth", re.compile(r"\b(?:lamb|kid|calf|foal|piglet|baby|kits?)\b.{0,15}\b(?:stuck|coming wrong|backwards|"
                         r"breech)\b|\bpushing\b.{0,40}\b(?:nothing|no (?:kid|lamb|calf|foal)|for (?:an hour|30 minutes|"
                         r"half an hour))\b|\b(?:only|just) (?:one leg|a head|a tail|one foot)\b|\b(?:can'?t|won'?t) "
                         r"(?:deliver|get (?:it|the \w+) out)\b|\bstuck in the birth canal\b|\bprolapse\w*\b"),
     "A birth that's stuck: wash your hands and arms, glove up and use plenty of lube. Pushing hard for 30 minutes "
     "with nothing (a ewe or doe; an hour for a cow), a head with no legs, one leg, or a tail first: the vet now; "
     "only someone who's been shown should reach in and correct it. A prolapse: keep what's out clean and moist "
     "with a wet towel, keep her from lying on it or other animals pecking it, and the vet now."),
    ("down", re.compile(r"\b(?:is |'s |went |are )?down and (?:can'?t|won'?t) (?:get up|stand)\b|\b(?:can'?t|won'?t|"
                        r"isn'?t able to) (?:get up|stand(?: up)?)\b|\bdowner\b|\bflat on (?:its|his|her) side\b"),
     "An animal down and unable to rise: prop a cow, goat or sheep up on its chest, legs tucked, braced with bales, "
     "never flat on its side (it bloats and can't breathe that way). Shade or shelter, deep bedding and water in "
     "reach. Just after calving or kidding, milk fever is common, and the vet treats it fast. Don't drag it by "
     "the legs or tail."),
    ("stung", re.compile(r"\bstung\b.{0,40}\b(?:swell\w*|swollen|face|mouth|throat|lots|bunch|many|all over)\b|"
                         r"\b(?:swarmed|attacked) by (?:bees|wasps|hornets|yellow ?jackets)\b"),
     "Stings: watch its breathing; a face or throat swelling fast, trouble breathing, vomiting or collapse is an "
     "allergic reaction and needs the vet now. Scrape out any bee stingers with a card, don't squeeze them, and put "
     "a cold pack on the swelling. Ask the vet before giving any allergy medicine, and how much."),
    ("snake", re.compile(r"\b(?:snake ?bit\w*|bit(?:ten)? by (?:a |the )?(?:snake|rattlesnake|rattler|copperhead|"
                         r"cottonmouth|viper))\b"),
     "Keep it calm and still and carry it if you can; a bite on the face can swell shut the airway. Don't cut, "
     "suck, ice or tie off the bite. Note the snake's look from a distance; don't try to catch it."),
    ("seizure", re.compile(r"\bseiz\w*\b|\bfit\b.{0,10}\b(?:shaking|jerking)\b|\bconvuls\w*\b"),
     "During a seizure: keep your hands away from its mouth (it can't swallow its tongue), move it from stairs, "
     "water or anything it could hit, and time it. Over 5 minutes, or one after another: on the way to the vet now. "
     "After, keep it somewhere dark, quiet and cool."),
    ("heat", re.compile(r"\boverheat\w*\b|\bheat ?stroke\b|\bpanting\b.{0,20}\b(?:hard|heavily|can'?t stop|in the heat)\b"),
     "Get it into shade and cool it with cool (not ice-cold) water on its body, the belly, legs and neck, with a fan "
     "or a breeze, and let it drink small amounts. Pigs can't sweat: wet them down and give them mud or a wallow. "
     "Stop cooling when it's breathing easier."),
    ("eye", re.compile(r"\beye\b.{0,20}\b(?:hanging out|popped out|out of (?:its|the) socket|bulging out)\b|"
                       r"\beye (?:is |got )?(?:cut|punctured|bleeding)\b|\beyes? (?:is |are )?swollen shut\b|"
                       r"\bsprayed\b.{0,25}\beyes?\b"),
     "Keep the eye moist with clean water or saline on a wet cloth, don't push it back or let the animal rub it (a "
     "cone or a sock over a dog's paws), and go now: a vet can often save it within hours. Something in the eye "
     "(spray, a chemical): rinse it gently with plenty of clean water first."),
    ("hoof", re.compile(r"\b(?:nail|screw|wire|stick|something)\b.{0,15}\b(?:in|stuck in|through) (?:its|his|her|the) "
                        r"(?:hoof|foot|feet|paw)\b"),
     "A nail in a hoof: if it went in deep or near the center of the sole, leave it in and keep the horse still on a "
     "clean floor: the vet x-rays it to see what it hit. Mark where it went in if it already came out. A tetanus "
     "shot is usually needed."),
    ("swallowed", re.compile(r"\bswallowed\b.{0,15}\b(?:a |an |the |my |his |her |some )?(?:socks?|toys?|balls?|"
                             r"string|yarn|thread|ribbon|tinsel|rocks?|stones?|corn ?cobs?|bones?|underwear|hair "
                             r"ties?|batter(?:y|ies)|magnets?|coins?|needle|fish ?hook|hook|sticks?)\b"),
     "Something swallowed: don't make it throw up unless the vet says (a sharp or stuck thing does more harm coming "
     "back), and never pull a string or thread hanging from its mouth or bottom. A battery, a magnet or a needle is "
     "urgent. Vomiting, a tight belly or not eating after are signs of a blockage."),
    ("stuck", re.compile(r"\b(?:head|leg|foot|horns?) (?:is |got )?(?:stuck|caught|trapped)\b|\b(?:stuck|caught|"
                         r"tangled|trapped) in (?:the |a |some )?(?:fence|netting|net|wire|gate|feeder|hay ?net|"
                         r"baler twine|twine)\b|\bcast (?:in|against)\b"),
     "Stay out of reach of its legs and head. Cut it free (wire cutters, a knife for netting or twine) rather than "
     "pulling it out; calm it with a cloth over its eyes. A horse cast against a wall: stay clear and get help; "
     "experienced hands roll it over with ropes on the legs by the wall. After, check for cuts and a leg that "
     "won't bear weight."),
    ("quills", re.compile(r"\bporcupines?\b|\bquills?\b"),
     "Porcupine quills: to the vet today; most dogs need sedation to have them all out, those in the mouth and throat "
     "too, and a quill left in works deeper. Don't cut them, and keep it from pawing at its face."),
    ("engine", re.compile(r"\b(?:stuck|trapped|hiding) (?:in|under) (?:the |my |a )?(?:engine|hood|car)\b"),
     "Don't start the engine. Bang on the hood, open it and coax it out gently with food; if it's wedged, leave it "
     "and call for help (animal control or the fire department) rather than pulling it."),
    ("unresponsive", re.compile(r"\b(?:isn'?t|not|stopped) moving\b|\bwon'?t wake\b|\bunconscious\b|\bcollapsed\b|"
                               r"\blimp and\b"),
     "Check it's breathing (watch the chest, feel at the nose) and keep it warm and still. A small animal: wrap it in "
     "a towel and bring it now. Not breathing: the vet can talk you through rescue breaths on the way."),
]

_CHOKING_DO = {
    "pet": ("A dog or cat choking: open its mouth only if it's safe, and pull out what you can see; don't push your "
            "fingers deep. Still choking: for a small one, hold it head down; for a big dog, thrust firmly in and up "
            "just behind its ribs. Then the vet, even if it comes out."),
    "stock": ("A horse, cow, llama or other grazer choking usually still breathes: the feed is stuck in the gullet, "
              "and it drools or coughs feed and water out its nose. Take all feed and water away, keep its head "
              "low, and keep it quiet until the vet comes. Never pour water down it, and don't reach in its mouth."),
}
# The kinds whose first steps differ between a dog or cat and a grazer
_BY_ANIMAL = {
    "choking": _CHOKING_DO,
    "bloat": {
        "pet": ("A dog with a swollen belly retching with nothing coming up may have a twisted stomach: it kills "
                "within hours, so drive to the vet now, don't wait, and don't give it food or water."),
        "stock": ("A cow, goat or sheep with a tight, swollen left side: keep it standing and walking, its front end "
                  "uphill if you can, no grain; the vet may talk you through passing a stomach tube if they're far "
                  "away. Down and bloated is worse: keep it up on its chest, never flat on its side."),
    },
}
_PETS = re.compile(r"\b(?:dog|dogs|puppy|pup|cat|cats|kitten)\b")


def _kind(text: str) -> Optional[tuple[str, str]]:
    """Pure logic. The first kind in `KINDS` whose words are in the text, with what to do for it; choking's and
    bloat's advice by the animal (a dog's or cat's, or a grazer's: `_BY_ANIMAL`), or None."""
    for kind, words, *do in KINDS:
        if words.search(text):
            if kind in _BY_ANIMAL:
                return kind, _BY_ANIMAL[kind]["pet" if _PETS.search(text) else "stock"]
            return kind, do[0]
    return None


def answer(words: str) -> Optional[str]:
    """Pure logic. The fixed reply for an animal named in an emergency said as it's happening: the vet first, then
    the first thing to do for its kind; None for no animal, no emergency, or a question asked ahead ("how do I treat
    bloat?", `_ASKED_AHEAD`). An everyday sentence that only sounds like one (core/calm_checks.py, DEC-0314: a goat
    pawing the ground, fish gasping at the surface) has its own words out first. A poisoning, bloat or quills may
    take the animals' own fuller answer, but only one about that same emergency (`_own_answer` with its kind,
    sweep 146)."""
    from core.calm_checks import without

    text = without(words).strip()  # a goat pawing, a lamb's band off: their own words out (DEC-0314)
    if not text or not _ANIMAL.search(text) or _ASKED_AHEAD.search(text):
        return None
    found = _kind(text)
    if found is None:
        return None
    own = _own_answer(words, found[0]) if found[0] in _OWN_KINDS else None
    if own is not None:
        return own
    return VET_FIRST + found[1]


# The kinds whose own fuller answers stand in for the floor's (a dog's grapes, a goat's bloat, a porcupine's quills);
# never the down, birth or bleeding ones, where a general answer (calving signs) would take the urgent one's place
_OWN_KINDS = ("poison", "bloat", "quills")


def _own_answer(words: str, kind: str = "") -> Optional[str]:
    """Pure logic. The animals' own specific answer for this emergency when it already sends him to the vet (a dog's
    grapes or antifreeze, a goat's bloat), so the floor never takes a fuller answer's place; None otherwise (no
    answer, one that doesn't name the vet, a gestation's length or "which animal?"), and None too when the answer
    isn't about this emergency's `kind` (`_ABOUT`): "my cat ate a lily and is limping" once got a limp's answer in
    place of the poisoning's (sweep 146)."""
    from types import SimpleNamespace

    from core import animal_facts

    try:
        own = animal_facts.say(SimpleNamespace(), words)
    except Exception:
        return None
    if not own or " carries about " in own[:40] or own.startswith("Which animal?") or "vet" not in own.lower():
        return None
    about = _ABOUT.get(kind)
    if about is not None and not about.search(own):
        return None  # an answer about something else said in the same breath (a limp), never the emergency's
    return own


# What an own answer must speak of to stand in for each kind's floor (sweep 146)
_ABOUT = {
    "poison": re.compile(r"\b(?:poison\w*|toxic\w*|antifreeze|xylitol|chocolate|grapes|raisins|lil(?:y|ies)|"
                         r"rat bait|bait|throw up|vomit\w*|lye|caustic|bleach|drain cleaner)\b", re.I),
    "bloat": re.compile(r"\bbloat\w*\b", re.I),
    "quills": re.compile(r"\bquills?\b|\bporcupine\b", re.I),
}


def respond(words: str, history: list) -> Optional[str]:
    """The reply for this turn, or None: None too when the same reply was already said in this conversation, so the
    next words in the same emergency go on to the model."""
    reply = answer(words)
    if reply is None:
        return None
    said = [str(getattr(m, "content", "") or "") for m in (history or []) if getattr(m, "role", "") == "assistant"]
    if any(reply in s for s in said):
        return None
    return reply
