"""
core.lesson_answer
====================

A how-to answered from one of MIA's own courses (live sweep, 2026-11-25: "what's the best way to start a fire in the
rain?" went to the project plan, "how do I purify water from a creek?" was answered from memory with brand names, and
"how do I sharpen a chisel?" was told her library had no packs, while her Survival and Woodworking courses teach
exactly those, from their sources). A question that asks how to do one of a few lessons' own subjects gets that
lesson: its steps, why it matters and what to watch for, from the course's sources (core/bushcraft.py,
core/woodworking.py, core/carpentry.py, core/gardening_path.py), with the drill to practise it when there is one.

- **Which lesson** (`ASKS`, `find`): each lesson here has its own question pattern, matched only in a how-to
  ("how do I", "what's the best way to", "how should I"): never a loose overlap of words ("how do I water the
  tomatoes?" is no water-purifying lesson), and never a when ("when should I start tomato seeds?" is the planting
  dates'). A lesson not listed is never guessed at.
- **The answer** (`reply`): taken in code before the question plans (core/assistant_turn.py), like the first-aid
  how-to, the steps his question is about first (`steps_for`: the mites step for "have mites?"); None for anything
  else.

Read only: nothing is kept, and his path isn't touched (a lesson he hasn't started is said as the course's, and how
to start it).
A water bath asked of a low-acid food is core/canning_times' plain no, so both preserving lessons stand aside for it (`_LOW_ACID_BATH`), and the pressure canner's for a tested acid recipe too (`_NotTheCanner`).
"""

from __future__ import annotations

import re
from typing import Optional

# the fish his courses name, and what those words mean that isn't a fish ("bass guitar", "perch business")
_FISH = (r"bass|trout|catfish|crappie|bluegill|panfish|sunfish|perch|walleye|pike|carp|salmon|muskie|musky|"
         r"striper|redfish|snook|cats|bream|gills")
_NOT_FISH = r"(?!\s+(?:guitar|amp|pickup|drum|tank|pond|fryer|finder|recipe|business|track|song|album|boat|filter|line\b))"
# (course, lesson): the words that ask how to do the lesson's own subject
ASKS: dict[tuple, re.Pattern] = {
    ("bushcraft", "fire"): re.compile(r"\b(?:start|make|light|build|get)\w*\s+(?:a\s+)?fire\b|\bfire\s+(?:in|when)\s+"
                                      r"(?:the\s+)?(?:rain|wet|snow|woods)\b|\bferro\s?rod\b|\btinder\b"),
    ("bushcraft", "water"): re.compile(r"\b(?:purify|treat|disinfect|clean|filter|boil)\w*\s+(?:\w+\s+){0,3}water\b|"
                                       r"\bwater\s+(?:from\s+(?:a|the)\s+(?:creek|stream|river|pond|lake))\b|"
                                       r"\bwater\b.{0,25}\bsafe to drink\b"),
    ("bushcraft", "shelter"): re.compile(r"\b(?:build|make|set up|pitch)\w*\s+(?:a\s+)?(?:survival\s+|debris\s+|tarp\s+)?"
                                         r"(?:shelter|lean-to|debris hut)\b"),
    ("bushcraft", "navigation"): re.compile(r"\b(?:use|read)\w*\s+(?:a\s+)?(?:map and\s+)?compass\b|\btake\s+a\s+"
                                            r"bearing\b|\bdeclination\b"),
    ("bushcraft", "ten_essentials"): re.compile(r"\bten essentials\b|\b(?:carry|pack|bring)\b.{0,20}\b(?:day hike|"
                                                r"hike|hiking)\b"),
    ("woodworking", "sharpening"): re.compile(r"\bsharpen\w*\s+(?:a\s+|my\s+|the\s+)?(?:chisel|plane|plane iron|"
                                              r"blade|iron)s?\b|\bhone\s+(?:a\s+|my\s+)?(?:chisel|plane)\b"),
    ("woodworking", "first_piece"): re.compile(r"\b(?:beginner|beginners|first|starter|easy)\b.{0,20}\b(?:woodworking|"
                                               r"wood|woodshop)\s+(?:project|piece|build)s?\b"),
    # the business (live sweep, 2026-11-25: "what's the markup I should use for my woodworking?" reached the materials
    # calculator, "how do I write a quote for a deck job?" a cut list)
    ("business", "biz_price"): re.compile(r"\b(?:markup|mark-up|margin|mark (?:it|them|things) up)\b"),
    # "should I form an LLC for my woodworking?" had "I'm not sure what plans you're referring to" (the skills sweep)
    # the structure itself, never an LLC named in another question ("a quote for Oak Ridge LLC", "my LLC's taxes":
    # the Fable review)
    ("business", "biz_structure"): re.compile(r"\b(?:form|start|set up|need|get|become|register|file for|make)\w*\s+(?:a|an|"
                                              r"my)\s+llc\b|\ban llc worth\b|\bllc\b.{0,10}\b(?:or|vs\.?|versus)\b.{0,12}"
                                              r"\bsole\b|\bsole proprietor\w*\b|\bbusiness (?:structure|entity)\b"),
    ("business", "biz_terms"): re.compile(r"\b(?:write|make|put together|do|draw up)\w*\s+(?:up\s+)?(?:a\s+|an\s+)?"
                                          r"(?:quote|estimate|bid)s?\b"),
    # brainstorm round 19's skills sweep: a load tied down with a bowline, a chainsaw "taken apart" to sharpen, potatoes
    # "no information": each is a lesson of hers now
    ("bushcraft", "knots"): re.compile(r"\b(?:tie|tying|secure|securing|lash|lashing)\w*\s+(?:down\s+)?(?:a\s+|the\s+|my\s+)?"
                                       r"(?:load|tarp|ridgeline|ridge line|guy ?lines?|canoe|kayak)\b|\btrucker'?s hitch\b|"
                                       r"\btaut-?line\b|\bbowline\b|\bclove hitch\b|\bknots?\b.{0,30}\b(?:load|tarp|"
                                       r"ridgeline|tie (?:it )?down|tie-?down|truck|trailer|camp|camping)\b"),
    # sharpening it, or running it safely: never "choke a chainsaw" or "start a chainsaw" (its manual's, not taught)
    ("carpentry", "chainsaw"): re.compile(r"\b(?:sharpen|file)\w*\s+(?:a\s+|my\s+|the\s+)?(?:chain ?saw|saw\s+chain)\b|"
                                          r"\b(?:sharpen|file)\w*\s+(?:a\s+|my\s+|the\s+)?chain\b(?=.*\bsaw\b)|"
                                          r"\bchain ?saw\b.{0,25}\b(?:safe\w*|kickback|tension\w*|sharp\w*|chain|chaps)\b|"
                                          r"\b(?:use|run|running|cut with)\s+(?:a\s+|my\s+|the\s+)?chain ?saw\b"),
    ("gardening", "dry_store"): re.compile(r"\bstor\w*\s+(?:\w+\s+){0,2}(?:potatoes|onions|squash|carrots|beets|roots|root "
                                           r"(?:crops|vegetables))\b|\broot cellar\b|\bkeep\w*\s+(?:my\s+|the\s+)?(?:potatoes|"
                                           r"onions|squash|carrots)\b.{0,25}\b(?:winter|months|fresh|from (?:rotting|sprouting))"
                                           r"\b|\bcure\w*\s+(?:my\s+|the\s+)?(?:potatoes|onions|squash)\b"),
    ("carpentry", "tape"): re.compile(r"\bread\w*\s+(?:a\s+)?tape(?:\s+measure)?\b"),
    ("carpentry", "square_level"): re.compile(r"\b(?:check|tell)\w*\s+(?:if\s+)?(?:\w+\s+){0,3}(?:is\s+)?"
                                              r"(?:plumb|level|square)\b|\b3-4-5\b|\bspeed square\b"),
    ("carpentry", "circular_saw"): re.compile(r"\buse\s+(?:a\s+)?circular saw\b|\bcircular saw\s+safely\b"),
    # the flock (live sweep, 2026-11-25: "how do I know if my chickens have mites?" went to the model)
    ("gardening", "flock_care"): re.compile(r"\b(?:mites?|lice)\b(?=.*\b(?:hens?|chickens?|flock|coop|birds?|"
                                            r"poultry|roosts?)\b)|\b(?:hens?|chickens?|flock|coop|birds?|poultry)\b.*"
                                            r"\b(?:mites?|lice)\b|\bfeed\w*\s+(?:my\s+|the\s+|laying\s+)*(?:hens|"
                                            r"chickens|flock|layers)\b|\b(?:protect|keep)\w*\s+(?:my\s+|the\s+)?"
                                            r"(?:hens|chickens|flock|coop)\b.{0,30}\b(?:predators?|raccoons?|foxes|"
                                            r"hawks|winter|cold|warm|safe)\b"),
    # his hobbies' courses, by their lessons' own subjects (the live sweep, 2026-11-25: "give me a chord progression to
    # practice" was told to start the course)
    ("guitar", "hold_tune"): re.compile(r"\btune (?:my |a |the )?guitar\b|\btuning (?:my |a |the )?guitar\b|\bguitar\b.{0,20}"
                                        r"\b(?:in tune|tuning)\b|\bstandard tuning\b"),
    ("guitar", "progression"): re.compile(r"\bchord progressions?\b|\bfour[- ]chord\b|\b(?:chords?|progression) to "
                                          r"practi[cs]e\b"),
    ("guitar", "barre_f"): re.compile(r"\bbarre chords?\b|\bf chord\b|\bbar chords?\b"),
    ("guitar", "power"): re.compile(r"\bpower chords?\b"),
    ("guitar", "pentatonic"): re.compile(r"\bpentatonic\b|\b(?:guitar )?scales? to (?:learn|practi[cs]e)\b|\bstart soloing\b"),
    ("guitar", "bends"): re.compile(r"\bbend (?:a |the )?strings?\b|\bstring bends?\b"),
    ("woodworking", "joints"): re.compile(r"\b(?:dovetail|mortise|tenon|dado|rabbet|butt joint|wood joints?)\b"),
    ("woodworking", "finishes"): re.compile(r"\b(?:finish|stain|oil|varnish|poly(?:urethane)?|seal)\w*\s+(?:a |the |my )?"
                                            r"(?:wood|table|board|cutting board|bench|shelf|project|piece)\b"),
    ("fitness", "progression"): re.compile(r"\bprogressive overload\b|\b(?:add|increase|put on) (?:more )?weight\b.{0,20}"
                                           r"\b(?:lift|squat|bench|press)\w*\b|\bwhen (?:should|do) i (?:go up|add weight)\b"),
    # soldering and the meter (core/soldering_path.py: the live sweeps found it a gap); the Fable check of the courses
    # (2026-11-25): each needs its own subject's words, never a hook for hanging, a bass guitar or an outlet
    ("soldering", "fixing"): re.compile(r"\bsolder(?:ing)? bridges?\b|\bbridged? (?:two |the )?pins\b|\bdesolder\w*|"
                                        r"\bsolder (?:wick|sucker)\b|\btoo much solder\b|\bremov\w* (?:the )?solder\b|"
                                        r"\bcold (?:solder )?joints?\b"),
    ("soldering", "joints"): re.compile(r"\bsolder\w*\b"),
    ("soldering", "meter"): re.compile(r"\bmulti-?meter\b|\bcontinuity\b(?=.*\b(?:wires?|joints?|circuits?|meter|boards?|"
                                       r"fuses?|cables?|traces?)\b)|\b(?:measure|check|test|read)\w*\s+(?:the\s+|a\s+)?"
                                       r"(?:dc\s+)?(?:voltage|volts|resistance|ohms|amps|current)\b|\btest (?:a|the) "
                                       r"(?:resistor|fuse|diode)\b|\bcheck (?:a|the) (?:9 ?v|aa|aaa) battery\b"),
    # fishing (the live sweeps: hook sizes had been guessed)
    ("fishing", "hooks"): re.compile(r"\b(?:hook sizes?|size (?:of )?hooks?|(?:what|which) (?:size )?hooks?|hooks?)\b"
                                     r".{0,30}\b(?:" + _FISH + r"|fish|fishing|worms?|minnows?|plastics?|bait|crickets?|"
                                     r"nightcrawlers?)\b" + _NOT_FISH + r"|\bcircle hooks?\b|\bfish(?:ing)? hooks?\b|"
                                     r"\bhook sizes? (?:mean|work|go)\b"),
    ("fishing", "knots"): re.compile(r"\b(?:tie|tying)\b.{0,25}\b(?:hooks?|lures?|swivels?|fishing line|jigs?)\b"
                                     r"(?!.{0,25}\b(?:trailer|tarp|workbench|bench|truck|wall|fence)\b)|"
                                     r"\b(?:improved )?clinch knot\b|\bpalomar\b|\bfishing knots?\b|\bknot\b.{0,20}\b(?:braid|"
                                     r"fluoro\w*|mono\w*|hooks?|lures?|fishing line)\b"),
    ("fishing", "rigs"): re.compile(r"\b(?:texas|carolina|drop shot|slip bobber|bobber)\s+rigs?\b|\bbottom rigs?\b.{0,25}"
                                    r"\b(?:fish|catfish|carp)\b|\bset up (?:a |my )?(?:bobber|float)\b|"
                                    r"\brig\w*\b.{0,25}\b(?:bass|catfish|crappie|bluegill|worms?|bobber)\b" + _NOT_FISH),
    ("fishing", "release"): re.compile(r"\bcatch and release\b|\brelease\w*\s+(?:a\s+|the\s+)?(?:" + _FISH + r"|fish)\b"
                                       + _NOT_FISH + r"|\b(?:unhook|take the hook out of|get the hook out of|remove (?:a |"
                                       r"the )?hook from)\s+(?:a\s+|the\s+|my\s+|this\s+)?(?:" + _FISH + r"|fish)\b"),
    ("fishing", "cleaning"): re.compile(r"\b(?:clean|fillet|gut|scale|skin)\w*\s+(?:a\s+|the\s+|my\s+|these\s+)?(?:" + _FISH
                                        + r"|fish)\b" + _NOT_FISH + r"|\bcook\w*\b.{0,20}\bfish\b.{0,20}\b(?:to|temp\w*)\b"),
    ("fishing", "rules"): re.compile(r"\bfishing licen[cs]es?\b|\blicen[cs]e to fish\b|\b(?:bag|creel|size|daily) "
                                     r"limits?\b.{0,25}\b(?:" + _FISH + r"|fish)\b"),
    ("fishing", "reading_water"): re.compile(r"\bwhere (?:do|should|can|would) (?:i|you) (?:find|catch|fish for|look for)\b"
                                             r".{0,20}\b(?:" + _FISH + r"|fish)\b" + _NOT_FISH),
    ("gardening", "seed_starting"): re.compile(r"\bstart\w*\s+(?:my\s+|the\s+)?(?:\w+\s+)?seeds?\b|\bseeds?\s+"
                                               r"(?:indoors|inside)\b"),
    # the self-reliance courses (2026-11-29): greenhouse, chickens, preserving and crafts, each by its own subject's
    # words (the Fable review: an owl's nest box, a marathon run, a power cycle, apple trees and almonds are not theirs)
    # winter crops under cover, before the heat (a greenhouse sweep, 2026-12-02: "what can I grow in the greenhouse
    # in winter?" is a crop, never a heater)
    ("greenhouse", "cold_crops"): re.compile(r"\bgrow\w*\b[^?]{0,30}\b(?:greenhouse|hoop house|high tunnel|cold "
                                             r"frame)\b[^?]{0,20}\bwinter\b|\bwinter\b[^?]{0,30}\b(?:greenhouse|hoop "
                                             r"house|high tunnel)\b[^?]{0,20}\bgrow\w*\b"),
    ("greenhouse", "heat_safe"): re.compile(r"\b(?:heat|warm)\w*\s+(?:up\s+)?(?:a\s+|the\s+|my\s+)?(?:greenhouse|"
                                            r"high tunnel|hoop house)\b|\b(?:greenhouse|high tunnel|hoop house)\b.{0,30}"
                                            r"\b(?:warm (?:at night|in)|from freezing|in (?:the )?winter)\b"),
    ("greenhouse", "heat_vent"): re.compile(r"\b(?:vent|cool)\w*\s+(?:down\s+)?(?:a\s+|the\s+|my\s+)?(?:greenhouse|"
                                            r"high tunnel|hoop house)\b|\b(?:greenhouse|high tunnel|hoop house)\b.{0,30}"
                                            r"\b(?:too hot|cool|get|vent\w*|overheat\w*)\b|\bhow (?:hot|warm|cold)\b.{0,30}"
                                            r"\b(?:greenhouse|high tunnel|hoop house)\b"),
    ("greenhouse", "pollinate"): re.compile(r"\b(?:hand[- ]?)?pollinat\w*\b(?=.*\b(?:greenhouse|squash|zucchini|"
                                            r"cucumbers?|tomato(?:es)?|peppers?|melons?|pumpkins?|by hand)\b)|"
                                            r"\bhand[- ]?pollinat\w*"),
    ("greenhouse", "cycle"): re.compile(r"\bcycl\w*\s+(?:\w+\s+){0,2}(?:aquaponics?(?:\s+system)?|fish tank)\b|"
                                        r"\bstart\w*\s+(?:an?\s+|my\s+)?aquaponics\b|\b(?:dechlorinat\w*|chloramine)\b|"
                                        # the water's numbers (a greenhouse sweep, 2026-12-02): pH, ammonia, testing
                                        # only with the fish or the system named, never a coop's ammonia, a well's
                                        # nitrate or a pool's water (the review)
                                        r"\b(?:ammonia|nitrites?|nitrates?|ph)\b(?=.*\b(?:aquaponics?|fish tank|fish|"
                                        r"grow bed)\b)|\btest\w*\s+(?:the\s+|my\s+)?(?:aquaponics|fish tank|tank|fish)\s+"
                                        r"water\b"),
    # feeding the fish and the balance; winter crops under cover (a greenhouse sweep, 2026-12-02)
    ("greenhouse", "balance"): re.compile(r"\bfeed\w*\s+(?:my\s+|the\s+|our\s+)?(?:fish|tilapia|catfish|perch|"
                                          r"bluegill|trout|koi|goldfish)\b|\bhow\s+many\s+fish\b(?=.*\b(?:aquaponics?|"
                                          r"tank|grow bed|system)\b)"),
    ("greenhouse", "ipm"): re.compile(r"\b(?:aphids?|whitefl(?:y|ies)|fungus gnats|thrips)\b(?=.*\b(?:greenhouse|hoop "
                                      r"house|high tunnel)\b)|\bsticky (?:cards?|traps?)\b(?=.*\b(?:greenhouse|aphids?|"
                                      r"whitefl\w*|gnats|thrips|insects|pests)\b)"),
    ("chickens", "predators"): re.compile(r"\b(?:raccoons?|fox(?:es)?|predators?|hawks?|possums?|opossums?|weasels?|"
                                          r"minks?|snakes?|rats?)\b.{0,30}\b(?:coop|chickens?|hens?|flock|chicken run|"
                                          r"eggs)\b|\bpredator[- ]proof\w*"),
    ("chickens", "space"): re.compile(r"\b(?:big|large)\b.{0,25}\b(?:chicken\s+coop|coop|chicken\s+run)\b(?!.{0,15}"
                                      r"\b(?:budget|project|cost)\b)|\bnest(?:ing)?\s+box\w*\b(?!.*\b(?:owls?|"
                                      r"bluebirds?|wrens?|bats?|songbirds?)\b)|\broost\w*\b(?=.*\b(?:chickens?|hens?|"
                                      r"coop)\b)(?<!\brooster)(?<!\broosters)|\bbuild\s+(?:a\s+)?(?:chicken\s+)?coop\b|\b(?:space|room)\b.{0,20}\b"
                                      r"(?:chickens?|hens)\b|\bhow many (?:chickens|hens)\b.{0,20}\bcoop\b|\bvent\w*\s+"
                                      r"(?:a\s+|the\s+|my\s+)?(?:chicken\s+)?coop\b|\b(?:too )?cold\b.{0,25}\b(?:hens?|"
                                      r"coop|flock|(?:my|our|the|for) chickens)\b|\bfrostbite\b|\b(?:heat lamp|heater)\b"
                                      r".{0,20}\bcoop\b"),
    # live birds only: "my chickens", hens, the flock; never chicken as food ("is chicken safe to eat?")
    ("chickens", "feed"): re.compile(r"\bfeed\b.{0,20}\b(?:hens?|layers?|flock|(?:my|our|the) chickens)\b|\b(?:hens?|"
                                     r"layers?|flock|my chickens|our chickens)\b.{0,20}\b(?:feed|eat)\b|\blayer feed\b|"
                                     r"\boyster shells?\b"),
    ("chickens", "brooder"): re.compile(r"\bbrooder\b|\b(?:raise|raising|care for|keep)\s+(?:baby\s+)?chicks\b|"
                                        r"\bchicks?\b.{0,20}\b(?:warm|heat|temperature)\b|\b(?:temperature|heat)\b.{0,20}"
                                        r"\bchicks?\b"),
    ("chickens", "eggs"): re.compile(r"\bwash\w*\s+(?:my\s+|the\s+|fresh\s+)?(?:chicken\s+)?eggs\b|\bstor\w*\s+(?:my\s+|"
                                     r"the\s+)?fresh\s+eggs\b|\bfresh eggs\b.{0,20}\b(?:fridge|counter|refrigerat\w*)\b"),
    ("chickens", "biosecurity"): re.compile(r"\b(?:introduce|add)\w*\s+(?:new\s+)?(?:chickens|hens|birds)\b|"
                                            r"\bquarantin\w*\s+(?:new\s+)?(?:chickens|hens|birds)\b|\bavian (?:flu|"
                                            r"influenza)\b|\bbird flu\b"),
    # every canning question reaches a lesson (the botulism questions never go to the model alone): low-acid food,
    # an electric pressure cooker, a water bath for beans, a doubtful jar
    ("preserving", "canner"): re.compile(r"\bpressure[- ]?can\w*|\b(?:i|we|to)\s+(?:can|water[- ]?bath)\s+(?:my\s+|the\s+|"
                                         r"some\s+|a\s+)?(?:green beans|beans|corn|carrots|potatoes|meat|chicken|venison|"
                                         r"deer|beef|pork|fish|tuna|salmon|soup|stock|broth|vegetables|veggies|peppers|"
                                         r"pumpkin|squash|peas|okra|beets|mushrooms|sweet potatoes|chili)\b|\bcan\w*\s+"
                                         r"(?:\w+\s+)?in\s+(?:an?\s+)?(?:instant pot|pressure cooker|multi-?cooker)\b|"
                                         r"\bcanned (?:food|goods|jars?|\w+)\b.{0,30}\b(?:safe|bad|spoiled|gone off)\b|"
                                         r"\bjars?\b.{0,20}\b(?:didn'?t|did not|not) seal\w*|\bbulging (?:lid|jar|can)s?\b"),
    ("preserving", "acid"): re.compile(r"\bwater[- ]?bath\w*|\b(?:i|we|to)\s+can\s+(?:my\s+|the\s+|some\s+)?"
                                       r"(?:tomatoes|jam|jelly|salsa|peaches|pears|fruit|applesauce|apple butter)\b|"
                                       r"\b(?:start|get started)\s+canning\b"),
    ("preserving", "ferment"): re.compile(r"\b(?:sauerkraut|kimchi|ferment(?:ed|ing)?\s+(?:\w+\s+)?(?:vegetables|"
                                          r"veggies|cabbage|carrots|peppers|hot sauce|food))\b|\bferment\s+(?:my\s+)?"
                                          r"(?:cabbage|vegetables|veggies|carrots|peppers)\b"),
    ("crafts", "lye_safe"): re.compile(r"\b(?:make|making)\s+(?:my\s+(?:own\s+)?|homemade\s+|cold[- ]process\s+)?"
                                       r"(?:bar\s+)?soap\b|\b(?:handle|mix|use|add)\w*\s+lye\b|\bcold[- ]process\b"),
    ("crafts", "melt_pour"): re.compile(r"\b(?:make|making|pour\w*)\s+(?:my\s+own\s+|some\s+)?(?:\w+\s+)?candles?\b"
                                        r"|\bmelt\w*\s+(?:\w+\s+)?wax\b"),
    ("crafts", "wick"): re.compile(r"\bwick(?:s|ing)?\b(?=.*\bcandles?\b)|\bcandles?\b.{0,30}\b(?:tunnel\w*|"
                                   r"smok\w*)\b|\b(?:what|which) size wick\b"),
    ("crafts", "cut_stitch"): re.compile(r"\bsaddle[- ]stitch\w*|\bstitch\w*\s+(?:\w+\s+)?leather\b|"
                                         r"\bburnish\w*\s+(?:\w+\s+)?(?:leather|edges?)\b|\bmake\s+(?:a\s+)?leather\s+"
                                         # a wallet and a belt are core/craft_rules' how-tos (a leather sweep, 2026-12-12)
                                         r"(?:sheath|strap)\b"),
    # a pickle of food, never "get out of a pickle" or a pickle jar's size; eggs, fish and meat are the lesson's
    # refrigerator-only step
    ("preserving", "pickle"): re.compile(r"\bpickl(?:e|es|ed|ing)\s+(?:my\s+|some\s+|the\s+|our\s+)?(?:cucumbers?|"
                                         r"cukes|beets|peppers|jalape\w*|onions|okra|green beans|beans|carrots|"
                                         r"vegetables|veggies|garlic|asparagus|cabbage|zucchini|squash|radish\w*|"
                                         r"eggs|fish|herring|meat|sausages?)\b|\bmake\s+(?:\w+\s+)?pickles\b|"
                                         r"\bpickled (?:eggs|fish|herring|meat|sausages?)\b|\brefrigerator pickles\b|"
                                         # the brine's vinegar (a sweep, 2026-12-01: it went to the model)
                                         r"\b(?:vinegar|brine)\b[^?]{0,40}\bpickl(?:e|es|ing)\b|\bpickl(?:e|es|ing)\b"
                                         r"[^?]{0,40}\b(?:vinegar|brine)\b"),
    ("preserving", "freeze_dry"): re.compile(r"\bblanch\w*\s+(?:\w+\s+){0,2}(?:vegetables|veggies|beans|corn|broccoli|"
                                             r"peppers|greens|carrots|peas)\b|\bblanch\w*\b.{0,20}\bfreez\w*|\bfreez\w*\s+"
                                             r"(?:my\s+|the\s+|fresh\s+)?(?:vegetables|veggies|green beans|beans|corn|"
                                             r"peppers|produce|harvest)\b|\bdehydrat\w*\s+(?:\w+\s+)?(?:fruit|apples|"
                                             r"herbs|vegetables|food)\b|\bmake\s+(?:\w+\s+)?jerky\b"),
}
_HOWTO = re.compile(r"\b(?:should (?:i|we) (?:form|start|get|set up|be|become) (?:a|an|my) (?:llc|sole proprietor\w*|"
                    r"business (?:structure|entity))\b|is an llc worth|"
                    r"(?:do|would) (?:i|we) need an llc|llc or (?:a )?sole|sole proprietor or|what size|which size|what hook|which hook|what knot|which knot|what(?:'s| is) the best knot|"
                    r"give me a|show me a|"
                    r"how hot|how much (?:vinegar|brine)|what ph|what (?:ammonia|nitrite|nitrate)(?: level)? should|what(?:'s| is) the (?:ph|ammonia|nitrite|nitrate)|"
                    r"how much (?:should|do) (?:i|we) feed|how often (?:should|do) (?:i|we) test|what can (?:i|we) "
                    r"grow|how many fish|how long (?:do|does|should|will) (?:my |the |baby )?chicks? "
                    r"(?:need|have|stay)|what(?:'s| is) the (?:vinegar|brine) ratio|what ratio|"
                    r"how (?:big|large|warm|cold)|how many nest(?:ing)? box\w*|how much (?:space|room)|"
                    r"how many (?:chickens|hens)|(?:can|should) (?:i|we|you) (?:water[- ]?bath|pressure[- ]?can|can|"
                    r"pickle)|is it safe to (?:water[- ]?bath|can|eat|pickle)|how do i know if|"
                    r"what temp\w*|where (?:do|should|can|would) (?:i|you)|do i need a|"
                    r"how (?:do|should|would|can|could) (?:i|you|one|we)|how to|what'?s the (?:best|right|safest) "
                    r"way to|what is the (?:best|right|safest) way to|best way to|"
                    r"teach me (?:how )?to|show me how to|what(?:'s| is) a good|what should i (?:make|build) "
                    r"(?:as|for) (?:a|my)|what(?:'s| is) (?:the|a) (?:right |good |best |usual |typical |fair )?"
                    r"(?:markup|mark-up|margin)|how much (?:markup|margin)|what should i (?:feed|give|do about)|"
                    r"how (?:can|do) i tell if|when (?:do|should|does|can) (?:my |the |baby )?chicks?|how much "
                    r"(?:should|do|does|will) (?:i|we|a hen|a chicken|my (?:hens|chickens)) (?:feed|eat)|(?:too|how) "
                    r"cold (?:for|is too cold for)|is it too cold for)\b")
_NOT_BENCH_SOLDER = (r"\b(?:pipes?|copper|plumbing|sweat\w*|fittings?|stained glass|jewel\w*|water lines?|"
                     r"valves?|sink|gas lines?|junction box|mains|18650|battery tabs|battery packs?|cells|radiators?|"
                     r"gutters?|rings?|silver|flashing|roof)\b")
# What a lesson's words also mean but it doesn't teach (the sixth review): a fire pit or fire insurance, the tank's or
# the aquaponics' water, a seed company
def _low_acid_bath():
    """The water bath asked of a low-acid food, core/canning_times' own (its plain no first, for botulism)."""
    from core.canning_times import LOW_ACID_BATH

    return LOW_ACID_BATH


# a jar gone bad and canning with no pressure canner are core/kitchen_making's own answers (a preservation sweep,
# 2026-12-10: the canner's lesson had answered "how do I know if canned food is bad" with venting the canner)
_CANNING_OWN = re.compile(r"\b(?:know|tell)\b[^?]*\b(?:canned|jars?)\b[^?]*\b(?:bad|spoiled|safe|off)\b|\bwithout\b[^?]*"
                          r"\bpressure canner\b|\bdon'?t have a pressure canner\b|"
                          # a canning sweep (2026-12-13): green beans' need, soup and chicken are kitchen_making's
                          # `CANNING`, with their tested times (the lesson's venting step answered them)
                          r"\bneed\b[^?]*\bpressure canner\b[^?]*\bbeans\b|\bcan (?:i|we|you) can\b[^?]*\bsoups?\b|"
                          r"\bhow\b[^?]*\bcan\b[^?]*\b(?:chicken|poultry|turkey)\b", re.I)


class _NotTheCanner:
    """The pressure canner's lesson stands aside for a low-acid food's water bath (core/canning_times' no), for a
    tested acid recipe (chili sauce, pepper jelly: a water bath's, never the pressure canner's), and for a jar gone bad
    or canning without a pressure canner, whether green beans need one, canning soup and canning chicken
    (`_CANNING_OWN`, core/kitchen_making's or core/canning_times')."""

    def search(self, text: str) -> bool:
        """Whether the canner's lesson stands aside for these words."""
        from core.canning_times import _ACID_RECIPES

        return bool(_LOW_ACID_BATH.search(text) or _ACID_RECIPES.search(str(text or ""))
                    or _CANNING_OWN.search(str(text or "")))


_LOW_ACID_BATH = _low_acid_bath()
NOT_ASKS = {
    # pork and sauerkraut, a dish cooked with kraut, is core/kitchen_making's `HOLIDAY_TABLE` (sweep 380: the fermenting
    # lesson took it)
    ("preserving", "ferment"): re.compile(r"\b(?:pork|ribs|sausages?|kielbasa|brats?|bratwurst|hot dogs?|reuben)\b"),
    # joints without screws are core/craft_rules' `WOOD_THREE`; the lesson opens with a butt joint with screws (a
    # woodworking sweep, 2026-12-13)
    ("woodworking", "joints"): re.compile(r"\bwithout (?:screws|nails|metal|fasteners|hardware)\b"),
    # a rabbit's nest box is core/animal_facts' `RABBITS_TWO` (a rabbit sweep, 2026-12-13: the hens' lesson took it)
    ("chickens", "space"): re.compile(r"\b(?:rabbits?|doe|kindling|kits?|bunn(?:y|ies))\b"),
    # rats in the feed are core/animal_facts' `HENS_THREE` (a chicken sweep, 2026-12-13: the predators lesson took it)
    ("chickens", "predators"): re.compile(r"\b(?:rats?|mice|mouse)\b[^?]*\bfeed\b"),
    # a water bath asked of a low-acid food is core/canning_times' plain "No" first, for botulism (a sweep, 2026-12-02:
    # the pressure canner's lesson had answered "can I water bath green beans?" without saying no)
    ("preserving", "canner"): _NotTheCanner(),
    ("preserving", "acid"): _LOW_ACID_BATH,
    # crunchy pickles are core/kitchen_making's `CANNING` (a canning sweep, 2026-12-13: the lesson's vinegar step took it)
    ("preserving", "pickle"): re.compile(r"\b(?:crunchy|crisp\w*)\b"),
    # jerky is core/kitchen_sums.jerky_time's, heated to 160 F first; the lesson's drying step is herbs and fruit (a
    # smoking and curing sweep, 2026-12-13: "how do I make jerky?" got it)
    ("preserving", "freeze_dry"): re.compile(r"\bjerky\b"),
    # how much feed is the chickens course's feed lesson, with its amount a day (a sweep, 2026-12-01)
    ("gardening", "flock_care"): re.compile(r"\bhow much\b.{0,30}\b(?:feed|eat)\b"),
    ("chickens", "feed"): re.compile(r"\b(?:safe to eat|cook\w*|left out|leftovers?|kids|recipe|reheat\w*|raw|dinner)\b"),
    # a pond's or an aquarium's fish, or a coop, a well or a pool, are never aquaponics (the review, 2026-12-02)
    ("greenhouse", "balance"): re.compile(r"\b(?:ponds?|aquariums?|koi|goldfish|betta|bowl)\b"),
    ("greenhouse", "cycle"): re.compile(r"\b(?:ponds?|aquariums?|coop|chickens?|well|pool|drinking|septic)\b"),
    # soap scum or a dispenser, and wax to get off a car, a carpet or skis, are no craft lessons (2026-11-29)
    ("crafts", "lye_safe"): re.compile(r"\bsoap\s+(?:scum|dispenser|dish|residue|stain)\w*|\b(?:drain|oven)\b|"
                                       # soap without lye is core/craft_rules' (a sweep, 2026-12-02)
                                       r"\bwithout lye\b|\bno lye\b|\blye[- ]free\b|"
                                       # a soap and candle sweep (2026-12-12): a kind of soap is core/craft_rules' how-to
                                       r"\b(?:cold|hot)[- ]process\b|\bfrom (?:my )?(?:own )?(?:lard|tallow)\b|\bgoat milk\b|"
                                       r"\bmelt[- ](?:and|&|n)[- ]pour\b"),
    ("crafts", "melt_pour"): re.compile(r"\b(?:beeswax|tallow|dipped|taper)\b|"  # core/craft_rules' (2026-12-12)
                                        r"\b(?:off|out of|from)\s+(?:my|the|a|your)\b|\b(?:car|carpet|skis?|"
                                        r"snowboard|surfboard|ears?|floor|counter|tablecloth)\b"),
    # the Fable review of the skills sweep (2026-11-26): sweet potatoes chill-injure at the potato's temperatures, and
    # cooked food, recipes and pests aren't the lesson's
    ("gardening", "dry_store"): re.compile(r"\bsweet\s*potato\w*|\bseed potato\w*|\b(?:cooked|roasted|mashed|baked|fried|"
                                           r"boiled)\b|\b(?:soup|salad|recipe|fridge|refrigerator|freezer|leftovers?|dinner|"
                                           r"casserole)\b|\bbugs?\b|\bborers?\b|"
                                           # storing onions in the kitchen is kitchen_making's STORAGE (a food storage
                                           # sweep, 2026-12-13: the lesson opened on drying herbs)
                                           r"^\s*(?:hey mia,? )?how do (?:i|we) store onions\s*[?.!]*\s*$|"
                                           # a root cellar's own temperature is core/kitchen_sums.root_cellar's (2026-12-02)
                                           r"\b(?:temperature|temp|humidity|how (?:cold|warm|humid))\b[^?]*\broot cellar\b|"
                                           # one crop's keeping is core/land_rules' (a sweep, 2026-12-02: "store
                                           # potatoes" got the lesson's herbs first)
                                           r"\b(?:stor(?:e|ed|es|ing|age)|keep\w*)\b[^?]*\b(?:potato\w*|carrots|beets|parsnips|turnips|squash|"
                                           r"butternut|pumpkins|apples|root vegetables)\b|"
                                           # building one is core/offgrid_rules' (a sweep, 2026-12-02)
                                           r"\b(?:build|dig|make|construct)\w*\b[^?]*\broot cellar\b|"
                                           # its vents, mice and onions over winter (plain "store onions" stays the lesson's) are core/offgrid_rules.COLD's (a
                                           # cold storage sweep, 2026-12-12: they got the lesson's herbs and jerky)
                                           r"\bvent\w*\b[^?]*\broot cellar\b|\b(?:mice|mouse|rats?|rodents?)\b|"
                                           r"\b(?:stor(?:e|ed|es|ing|age)|keep\w*)\b[^?]*\bonions?\b[^?]*\bwinter\b"),
    ("bushcraft", "knots"): re.compile(r"\b(?:hooks?|lures?|swivels?|fishing|braid|fluoro\w*|mono\w*|balancer|necktie|"
                                       r"tie for)\b|\bchicken run\b"),
    ("carpentry", "chainsaw"): re.compile(r"\bof title\b|\bbikes?\b|\bbicycles?\b|\bfell\w*\b|\bmill\w*\b|\bbuy\w*\b|"
                                          r"\bchoos\w*\b|\breplac\w*\b|\bwhich chain ?saw\b|\bbest chain ?saw\b"),
    # a fire escape plan is core/house_fixes' SAFETY (a home safety sweep, 2026-12-13: it got the fire-making page);
    # fire cider is a folk tonic, core/craft_rules' (an herb garden sweep, 2026-12-12: it got the fire-making page)
    ("bushcraft", "fire"): re.compile(r"\bfire ?cider\b|"
                                      r"\bfire\s*(?:pit|place|insurance|extinguisher|alarm|department|ant|escape|evacuation|drill)s?\b|"
                                      r"\bfireplace\b|\bfire\s+(?:the|an?)\s+\w+|"
                                      # lighting a wood stove is core/offgrid_rules' (a firewood sweep, 2026-12-10)
                                      r"\b(?:wood ?stove|woodstove|stove|furnace|boiler|firebox)\b"),
    # water made safe by sunlight is core/offgrid_rules' SODIS, never boiling (a survival sweep, 2026-12-10)
    ("bushcraft", "water"): re.compile(r"\b(?:sunlight|sun ?light|the sun|sodis|solar disinfection|tank|cistern|aquaponics|"
                                       r"pool|hot tub|aquarium|fish|pond|well|softener|"
                                       r"heater|bath|dishwasher|radiator)s?\b|"
                                       # the kitchen and the house (the Fable review, 2026-11-25)
                                       r"\b(?:pasta|noodles|rice|eggs?|coffee|tea|basement|flood\w*|leak\w*|carpet|"
                                       r"floor|trough|bucket|hard water|dishes)\b"),
    # "a shelter for a barn cat" is core/animal_facts' (sweep 452: the course's shelter for a person took it)
    ("bushcraft", "shelter"): re.compile(r"\bfor (?:the |my |our |a |an )?(?:barn |outdoor |feral |stray |outside )?(?:goats?|chickens?|hens|animals?|dogs?|horses?|"
                                         r"pigs?|livestock|cows?|sheep|ducks?|rabbits?|cats?)\b"),
    # a seed library or swap is core/making_facts's (a seed saving sweep, 2026-12-12)
    ("gardening", "seed_starting"): re.compile(r"\b(?:company|business|website|money|fund|funding|round|investor)s?\b"
                                               r"|\bseed (?:library|swap|bank)\b"),
    # his own numbers are the plans' (the tenth review): "how much margin did the shop make", "the margin on my
    # cutting boards", another store's markup; and a tax estimate is no quote
    ("business", "biz_price"): re.compile(r"\b(?:markup|margin)\s+(?:on|did|does|this|last|was|is)\b|\bmade\b|"
                                          r"\bmargin of (?:safety|error)\b|"
                                          # both prices given: the sum is core/money_math.markup's (2026-12-02)
                                          r"\b(?:buy|pay|get)\b[^?]*\d[^?]*\bsell\b[^?]*\d|"
                                          r"\b(?:home depot|lowe'?s|walmart|amazon|tractor supply)\b"),
    ("fishing", "hooks"): re.compile(r"\bhooks? (?:for|on) (?:the |my |a )?(?:wall|garage|tools?|towels?|coats?|"
                                     r"pictures?|hanging|ceiling|shed|keys|hats?|bags?|trailer|chains?)\b|\bhook up\b|"
                                     r"\b(?:crochet|mirror|curtain|shower|towing|tow|latch|gate|eye|picture|wall)\b|"
                                     r"\b(?:take|get|remove)\b.{0,10}\bhook out\b|\bunhook\w*\b|\bremov\w* (?:a |the )?"
                                     r"hook\b|"
                                     # a hook made by hand is core/woods_rules' gorge (a field sweep, 2026-12-11)
                                     r"\b(?:make|making|carve|carving|improvis\w*|homemade)\b.{0,30}\bhooks?\b|\bhooks?\b.{0,30}"
                                     r"\b(?:from scratch|by hand|in the wild)\b"),  # taking one out is the release lesson
    ("fishing", "cleaning"): re.compile(r"\bfish ?tank\b|\baquarium\b|\baquaponics\b|\bpond\b|\bfryer\b"),
    # a car's, a truck's or a deck's finish isn't the bench's; nor an oil change
    # staining evenly is core/craft_rules' FINISHING how-to (a finishing sweep), and oiling a cutting board its own
    # row, mineral oil, never the lesson's Danish oil (a cutting board sweep, 2026-12-12)
    ("woodworking", "finishes"): re.compile(r"\b(?:car|truck|deck|floor|concrete|metal|oil change|engine|evenly)\b"
                                            r"|\boil\w*\s+(?:a |the |my )?cutting boards?\b|\bepoxy\b"),
    # a hook in a person or a pet is first aid or the vet's, never a fish's release (the Fable check)
    ("fishing", "release"): re.compile(r"\b(?:hand|finger|thumb|skin|arm|leg|ear|eye|lip|face|foot|dog|cat|puppy|horse|"
                                       r"trailer|washing machine|bra)\b"),
    ("fishing", "rigs"): re.compile(r"\b(?:guitar|amp|pickup|worm bin|drain|drill press|truck|antenna)\b"),
    ("fishing", "knots"): re.compile(r"\bclinch (?:the|a) (?:deal|nail|win)\b"),
    # a pipe's, a gas line's, a battery pack's or a ring's solder is never a circuit board's (the Fable check)
    ("soldering", "joints"): re.compile(_NOT_BENCH_SOLDER),
    ("soldering", "fixing"): re.compile(_NOT_BENCH_SOLDER),
    # mains and high-energy sources are an electrician's, never the bench meter lesson (the Fable check)
    ("soldering", "meter"): re.compile(r"\b(?:outlets?|sockets?|receptacles?|mains|wall|breakers?|panel|live wire|hot wire|"
                                       r"is (?:a|the) wire live|120 ?v?|240 ?v?|\bac\b|appliances?|microwave|capacitors?|"
                                       r"electric fence|fence|solar|car|truck|alternator|dryer|oven|stove|well pump|"
                                       r"furnace|story|business continuity)\b"),
    ("business", "biz_terms"): re.compile(r"\btax(?:es)?\b|\bcleared\b|\bbank\b|\btweets?\b|\bquote (?:a |the )?"
                                          r"(?:verse|passage|text|line|source)\b"),
}
# A drill that practises the lesson (core/drills.py), said as the words that start it
DRILL_FOR = {("gardening", "flock_care"): "flock", ("bushcraft", "water"): "water", ("carpentry", "circular_saw"): "saw", ("carpentry", "tape"): "cut list",
             ("business", "biz_price"): "market day"}
# What to say to do it with MIA, after the lesson
THEN = {("business", "biz_terms"): "To start one, say \"make a quote for\" and what it's for, and the customer.",
        ("business", "biz_price"): "For one of your products, ask \"what should I charge for\" it and I'll work it "
                                   "out from your costs."}


def find(words: str) -> Optional[tuple]:
    """Pure logic. (course id, lesson id) for a how-to his words ask about one of `ASKS`'s lessons, else None.
    Never what a lesson's words also mean but it doesn't teach (`NOT_ASKS`)."""
    said = " ".join(str(words or "").lower().replace("’", "'").split())
    if not _HOWTO.search(said):
        return None
    return next((key for key, pattern in ASKS.items()
                 if pattern.search(said) and not (key in NOT_ASKS and NOT_ASKS[key].search(said))), None)


_PLAIN = {"what", "when", "where", "which", "should", "would", "could", "about", "with", "from", "that", "this", "have",
          "know", "tell", "best", "your", "mine", "they", "them", "there", "their", "into", "does", "want",
          # what a lesson is about, not which step of it: "chickens" ties the mites step with the coop's wire
          "chicken", "chickens", "hens", "flock", "birds", "coop", "layers", "laying", "plants", "garden", "wood",
          "water", "fire", "seeds",
          # the fishing and soldering lessons' own subjects: "what size hook for catfish?" leads with catfish's step
          "hook", "hooks", "size", "sizes", "fish", "fishing", "knot", "knots", "solder", "soldering", "meter"}


def steps_for(steps: tuple, words: str) -> list:
    """Pure logic. A lesson's steps, the ones his question is about first ("how do I know if my chickens have
    mites?" leads with the mites step, not the coop door), the rest after in their order; as they are when none
    stands out."""
    asked = {w[:5] for w in re.findall(r"[a-z]{4,}", str(words or "").lower()) if w not in _PLAIN}

    def score(step: str) -> int:
        """How many of his words (by their first five letters) the step uses."""
        return len(asked & {w[:5] for w in re.findall(r"[a-z]{4,}", step.lower())})

    best = max((score(s) for s in steps), default=0)
    if best == 0:
        return list(steps)
    return [s for s in steps if score(s) == best] + [s for s in steps if score(s) != best]


def reply(context, words: str) -> Optional[str]:
    """The lesson's answer for a how-to (`find`), from the course's own record: its steps (the ones asked about first,
    `steps_for`), why and what to watch for,
    the drill to practise it, and how to start the course when he hasn't. None when it isn't one.
    Then how to do it with MIA, where there's a way (`THEN`)."""
    from core import paths

    found = find(words)
    if found is None:
        return None
    course, lesson_id = found
    program = paths.program_of(context, course)
    lesson = next((l for s in program.stages for l in s.lessons if l.id == lesson_id), None) if program else None
    if lesson is None:
        return None
    out = f"From the {program.name} course, \"{lesson.title}\": " + " ".join(steps_for(lesson.steps, words))
    if lesson.why:
        out += f" Why it matters: {lesson.why}"
    if lesson.watch:
        out += " Watch for: " + " ".join(lesson.watch)
    drill = DRILL_FOR.get(found)
    if drill:
        out += f" To practise it, say \"give me a {drill} drill\"."
    if found in THEN:
        out += " " + THEN[found]
    book = getattr(context, "paths", None)
    if book is not None and book.path(course) is None:
        out += f" It's one lesson of the {program.name} course: say \"I want to learn {program.name.lower()}\" to start it."
    return out
