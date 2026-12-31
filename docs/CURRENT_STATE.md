# MIA: Current State

*The two-minute "where are we right now?" for every collaborator
(`docs/COLLABORATION.md`). Claude rewrites it at the end of each
session. Last updated: 2026-12-31 (master and the working branch joined: master's 2026-12-30 work, the Valley
look, its calendar week, goals and focus timer, new assets' upkeep and Night School homework, comes after the
working branch's sweeps below), by claude.*

**Latest (2026-12-15 to 16): mixed day sweeps 82 to 100.** Nineteen more rounds of thirty troubles said as statements ("the zucchini are rotting at the tip", "the pto won't engage", "the gander is aggressive"), each passing on Windows: sanitation, seeds and grain, aquaponics, horses, baking, herbs, root crops, squash and melons, tomatoes and peppers, greens and beans, seed starting and corn, the lawn, woodworking, the forge and welding, sheep, pigs and cattle, concrete and paint, the tractor, the chainsaw, and geese, guineas, quail, turkeys and ducks. Nearly every sentence now gets MIA's own answer; the few left with the model are ambiguous on purpose ("the bowl cracked while drying" could be clay, "the clutch is slipping" a car). Lessons in `work/knowledge/`: crop, tool and disease words are also food, household and story words (eggplant parmesan, a kitchen tap, a sweater's red thread), so rows carry guards; a broad new row goes after the older answers it overlaps or takes their questions (earlier sweeps' tests caught each); probe every candidate tool before writing; and unblock an older answer rather than duplicate it. A flaky test (a random id holding "900") was fixed. Still waiting on Zac: the five emergency-floor and help questions in `docs/NEXT_SESSION.md`.

**Latest (2026-12-13, night): outdoors, shop and homestead sweeps.** Seven more rounds of forty everyday questions,
all forty answered in code each time: organizing (35 of 40; kids' toys, email, photos, a week's plan and recipes left
to the model on purpose), the lawn (a second), camping and hiking (woods_rules `CAMP`), bikes (a second, equipment_rules
`BIKE_TWO`), woodworking (a second, craft_rules `WOOD_THREE`), bees (a fifth, animal_facts `BEES_FOUR`) and chickens (a
third, `HENS_THREE`). Several sweeps found code answering wrongly, not just misses: "board feet" got cutting-board feet,
"rooster" matched the roost lesson, rats in the feed got the predators lesson, "a good chicken feed" got "No flock in
MIA yet"; each was fixed with a test keeping the older row on its own question. Where an older row already had the
answer, it was widened rather than duplicated.

**Latest (2026-12-13, evening): home, kitchen, pets, body and sleep sweeps.** Nine more rounds of forty everyday
questions, each passing on Windows: laundry (a second), dogs and cats (a third), car care (a second), houseplants (a
second), cooking (a third), food storage, exercise and sleep, plus the second baking round. New tables: house_fixes
`LAUNDRY_TWO`; animal_facts `PETS_THREE`; truck_facts `CAR_CARE` (checked last, older rows widened instead of
duplicated); crop_growing `INDOOR_TWO`; kitchen_making `COOKING` and `STORAGE`; body_sums `EXERCISE` and `SLEEP`.
Wrong answers fixed: deodorant marks (a deodorant recipe), feeding a cat (the dog's amounts), a leggy houseplant (grow
lights for seedlings), cooking quinoa (growing it), storing onions (a lesson on drying herbs), store-bought cans (only
home-canned jars), coffee beans (dry beans), water while exercising (the daily amount), and coffee before bed (quitting
caffeine). Lessons logged in `work/knowledge/`: new routes aren't checked first (find what wins with `_OWN_TOOLS`),
widen an older row before duplicating it, and two wide rows can take one question in turn.

**Latest (2026-12-13, later): house, yard, kitchen and road sweeps.** Thirteen more rounds of forty everyday
questions, each passing on Windows: compost and soil (a second), walls, paint and floors, decks and sheds, kitchen and
laundry appliances, home safety, power tools, driving and roadside, energy and water bills, critters around the
house, grilling, cleaning (a third), yard trees and shrubs, and baking (a second; whole recipes stay the model's).
New tables: crop_growing `SOIL_BASICS`; house_fixes `INTERIOR`, `APPLIANCES`, `SAFETY`, `ENERGY`, `CRITTERS`,
`CLEANING_TWO`; shop_facts `OUTDOOR`; craft_rules `POWER_TOOLS`; truck_facts `DRIVING`; kitchen_making `GRILL` and
`BAKING`; land_rules `SHRUBS`. Wrong answers fixed include a fire escape plan (a fire-making lesson), camera placement
("no cameras"), a space heater on an extension cord (a tool cord's gauge), medium-rare steak (the raw-meat warning),
pruning shrubs ("which fruit?"), and cleaning a ceiling fan (installing one). Lead paint's ban year follows the
country. The emergency floor still answers carbon monoxide detector placement, preventing a chimney fire and checking
for a gas leak with get out and call: its accepted false alarm, left wide. The route corpus test
(tests/test_code_routes_corpus.py) now runs with every sweep: a Windows run caught it after the fire pit was routed.

**Latest (2026-12-12 to 13): crafts, trades and homestead sweeps.** Forty everyday questions at a time, put through
whole turns on throwaway data, each miss answered in code and each sweep tested (tests/test_*_sweep.py) and passing
on Windows: leather goods, shipping, online shops, maker business, content, wood finishing, workshop, pottery, knives,
cutting boards, 3D printing, epoxy and resin, welding, chainsaws and firewood, plumbing, bees (a fourth round), truck
upkeep (a third), home wiring, and smoking and curing meat. Wrong answers found and fixed on the way include sealing
wood for epoxy (got an oiling step that stops epoxy bonding), what to wear welding (the closet), a leaning tree
(plain felling, no barber-chair warning), the water shutoff (looked for in his inventory), a three-way switch, a
dimmer and a 240 V outlet (single-pole or ordinary outlet steps), and making jerky (a herb-drying lesson step). Two
questions wait on Zac: whether MIA should answer computer and phone help herself, starting with scam emails and
texts, and whether fish stay on the first-aid floor's animals. Four test files that fixed today's date at import
(a Windows run crossing midnight UTC failed six tests) now re-read it before each test, and wire burial depths
follow his country (the US code's only in the US).

**Latest (2026-12-10): a survival resource (DEC-0310) and a day of sweeps.** Salvage builds: her parts catalogue
(core/salvage_parts.py), the water, wind, solar-heat, pedal, rocket, filter, creek and ram sums in code, what his
land and his junk pile could give, and ten staged walkthroughs in Water and power (water, windmill, sand filter,
rocket stove, solar water heater, pedal generator, creek generator, ram pump, spring box, rainwater to drink), each
stage finished by evidence, safety lines in code. Her safety floor (core/first_aid_floor.py) now catches the farm's
own emergencies (trapped in a machine or grain bin, lightning, floods, falls and kicks, someone else threatening
suicide, insulin): 59 phrasings that used to get nothing, kept in its never-miss test; a wet basement stays
home_urgent's. Sweeps of salvage, survival, trouble, water, power and garden questions put most everyday questions
on her own answers (tests/test_*_sweep.py). The business and content tools from his Artisan Homestead session had a
day's test on sample data (docs/HANDOFFS/H-0105): they work, but most of them weren't reached by voice. Zac
(2026-12-12): "fix the business tool problems yourself"; all of them are fixed (master merged into this branch first:
its DEC-0304 became DEC-0311). 40 of the day's 42 sentences now reach their tools in code (core/maker_said). The two-PC drive test passes in the VM.
Later the same day: minor first aid, firewood and wood heat, cleaning and cooking sweeps took about 50 more
everyday questions to her own answers. Three gaps in the emergency floor were closed on the way (a vehicle smoking
or an appliance smelling of burning; a fire said to be spreading after a stove question; fumes breathed in after
mixing bleach), and one false alarm was fixed (lighting the wood stove on purpose).

Overnight into 2026-12-11: the pet, illness and everyday-emergency sweeps, then six rounds of 40 real emergencies
probed against the emergency floor (core/first_aid_floor.py): said the everyday way (18, 20 and 22 missed), the
textbook way (4), roundabout or half-said (20) and as panicked fragments (14). All 240 reach the floor now, and
rounds five and six reach the emergency answer through whole turns. A new kind, "call", answers "call 911 for me"
by saying she can't place the call and giving the number at once. Run the other way, the 6,420 sentences of every
everyday sweep raised two false alarms (a lit wood stove, a curing-salt ppm reading), both quiet now. Two more
salvage builds (DEC-0310), each with a tool, a four-stage walkthrough, a Salvage tab entry and a junk-pile match: a
solar food dryer (core/solar_dryer.py, core/salvage_dryer_path.py) and a root cellar from a buried drum, trash can
or old chest freezer (core/root_cellar.py, core/salvage_cellar_path.py). The business day test's findings (docs/HANDOFFS/H-0105) are fixed (2026-12-12).

**Planned (2026-12-09): MIA OS on a drive he carries (DEC-0308).** Everything of his and hers on the USB drive she starts from, nothing on the PC it's plugged into but his own project devices; the disk's lock and her data key move off the PC's TPM onto a passphrase and the drive's own key. Waiting on his answers: docs/mia_os/MIA_OS_PORTABLE_DRIVE_PLAN.md §6.

**Latest (2026-12-09): chats like ChatGPT, kept in projects (DEC-0306).** Her chat page has a sidebar of chats and
projects (folders with their own instructions), search, rename, move and delete, by voice too; a project's files
(PDFs, documents, text, up to 20) are read once and given to her in its chats as information, never instructions.
Edit your last message or have her answer again (Regenerate), as in ChatGPT, when that answer changed nothing
(core/chat_redo.py): one that did is never asked twice; "undo that" first. A new chat is named by her model from
its first exchange (core/chat_titles.py), as ChatGPT names one.
D9 in the VM truly passes (run 48193151401, 2026-12-09): all 14 desktop checks, the whole suite inside the image
(10349), and the screenshots show Plasma's desktop, full-screen MIA and her app windows. The frozen screen of earlier
runs was the test's own relogin into Plasma, not the image. Left for his PC: the graphics card test and D9 there.

**Latest (2026-12-07): MIA OS as a normal desktop (DEC-0304).** Windows-style KDE Plasma in the Aquatic look with
MIA built in; full-screen MIA a mode. Mockup approved; plan `docs/mia_os/MIA_OS_DESKTOP_BUILD_PLAN.md` (T-0070).

**Sweep 165 (2026-12-07):** fifty homestead questions through a whole turn; his hens, one crop's harvest and
planting, the week's wins, the freezer's meat and the pantry now answered from his records (c8a260d). Its open
misses followed (2dead54): a period's sales, a build's materials, lumber, tools and progress, and hay. Left: a goat's
due date (no breeding record).

**D0 desktop spike (2026-12-07):** done on GitHub in the pinned base image (Plasma 6.8.3): blur, plasmoids, KRunner
D-Bus runners, KGlobalAccel, the layout script, theme tools, service menus and fonts are all there; MIA's D-Bus
service works from PySide6. The QML widget's live D-Bus call is for D2 in a real session (fallback written).
Then the same day: D1 (the look, generated from Aquatic), D2's companion, D3's search runner and D4's app
entries and windows, each checked in the base image; the VM run gives the first real screenshot. Then D5 (her
notifications in Plasma's tray, "Why?" opens her page), D6 (right-click "Ask MIA about this", "Keep in MIA", "Read
this receipt"; her folder in the file manager's sidebar; a read_my_file tool) and D7 (Plasma the default login, the
full-screen login kept, Meta+M for full-screen MIA over the desktop). Left: the orb widget, the login screen's look,
D8's touches and the VM checks.

**2026-12-30: MIA's coder can run its own tests, and failures become homework (DEC-0320).** Four safe commands in her lab
copy, no shell; each failure gets a diagnosis, a drill, a redo and a later check. Tried live with her model and teacher,
not yet on a real night.

**2026-12-30: Night School's grading fixed.** Her December lessons were failing on the generated atlas, which she has no
tools to regenerate; the lab does it now, and she moves on from a pick that isn't moving. Not yet seen on a real night.

**2026-12-30: a new asset gets its maintenance schedule by itself (DEC-0319)**, from the carmaker's published intervals for
its year, with the source on its page and one Undo. Machines other than cars wait on SearXNG, which isn't set up on this
PC, and get typical intervals until then.

**2026-12-30: the Valley look (DEC-0318)**, from the video Zac shared as the look and function to work towards: a living
mountain scene behind every page, and Home's first screen as one composition (his day typed in one line, today, water,
habits, focus, the days ahead). The Calendar opens on its week by hour, active missions show their steps in place with a
line to add a goal, and Focus is a timer MIA keeps. docs/design/VALLEY_LOOK.md has the rules and what's next.

**2026-12-12: the whole suite passes** (10,426; Homestead 318 with its 3 known Windows rsync scenarios). Tests that
build the whole of MIA now share one move of every folder she writes (tests/conftest.move_home), so none opens his
real stores or backups; see docs/NEXT_SESSION.md. His nightly backups had been failing (Edge's locked profile
files) and his backup folder held only test-made ones: fixed in core/backup_manager.py; Zac checks tomorrow's.

**2026-12-01: MIA as the homestead's OS** (Zac's goal: "an intelligent Jarvis like OS ... the most useful tool for
homestead and for my life ... self sufficiency and off grid living and making money and producing things"). Built:
- What the homestead made this month and what it's worth (core/production.py): eggs, harvest, jars, prints, builds,
  fish, against last month; valued only at his own store prices; on My Homestead and by voice.
- Grow a year's food (core/food_plan.py): plants of each staple for his household, the beds, the yield, the jars.
- Next year's beds, rotated by plant family (core/crop_rotation.py).
- Off-grid water and power, a course (core/offgrid_path.py), its tank check passed from his logged tank levels.
- A burst or frozen pipe and a flooding basement in fixed safety words before the model (core/home_urgent.py).
- Said when it needs him: his inventions (a tank low, gone quiet, a coop door open at night) and a monthly bill that
  hasn't come (core/unusual.py).
- Every answer sheet's "also touches" (core/also_touches.py), the character sheet's guilds and titles, measured
  carpentry checks, gardening checks from his records, the greenhouse's schedule and modes in simulation.
- Talking it through (later the same day; his question "how well can she guide me through using them?"): two live
  sweeps of his kind of questions, each miss answered in code. "Why?" after a code answer is its own reasons. The
  food plan becomes a garden plan, and an invention becomes a mission. Also answered in code: what a structure costs
  to build, priced whole; solar sized; whether the homestead pays for itself; the money levers his records show
  (core/money_moves.py); what he has to sell at market (core/market_offer.py); what to build next; how to start
  off-grid with no money; the biggest power loads; the homestead's month. A fresh review fixed seven routing and
  money bugs (a92b6f4d). The lesson is in K-0506: never end a route in a bare `.*$`.
  Then his battery's hours from its size and charge (e3567f72), and a third sweep: meat animals for his household,
  what to make and sell from the printer, cutting the electric bill, homestead spending, what to preserve (1ebe97f7).
  A fourth: butchering age, hay for his animals, the flock's feed cost, the cheapest way to heat (core/heat_cost.py)
  with his own fuel prices (8c63471c). Each sweep gets a fresh reviewer before it's committed.
  Then pricing his goods, land needed and quitting his job (1fb95f5b), a fifth sweep's sums (46c17032, 36b0f4a4) and
  a sixth's estimates (9e3ed032): about 60 everyday homestead and money questions now answered in code.
  Then what he tells her, kept through each record's own undoable tool (eggs, a hen lost, a sale, firewood, harvests,
  hens bought, meat chicks, the freezer, a business drive: 7297ceb1, 78b6c8bf, af96a947), money leaks and the next
  step off grid (3f3fc75c), and what follows her answers in one conversation, from that answer (core/follow_on.py:
  "how much would that cost?", "make it a project", "remind me to do that Saturday", "what if I paid $300 more?",
  "send them a reminder", "make more of those": 893e553a, 8de5c0ce, 5680b38d, 591d02d7).
  Then his body, on the existing fitness store (the seventeenth sweep): "I want to lose 20 pounds" is a goal weight
  with its time at a steady pace, calorie and protein targets kept, "how many calories should I eat?" from his
  target or a rough rule said as rough, his weight's trend, "why?" as the rule (core/weight_said.py); meals said
  logged by name, calories only as he says them or from his own recipe, and his day of food (core/meals_said.py).
  Then (the eighteenth) selling eggs from his flock (core/egg_sales.py), egg sales and pay kept, what he took in and
  where it came from (core/money_periods.made), and his pantry's recipes. "ok I did the first one" marks the bill or
  task she named. Then (the nineteenth) a calendar move never changes a different event than the one named; seed
  starting from his frost, raising pigs, maple syrup and the garden plan in code. Then (the twentieth) savings goals
  said with a date and their week, a failing freezer's first steps, winter eggs, the week's off-grid step, and a side
  business with his budget from what he already has. Then (the twenty-first) a build he plans priced at his size,
  and solar for the loads he names; and his week fitted to the hours he has free (core/week_fit.py).
- Her model is back on the graphics card (2026-12-07): Ollama's failed 2026-11-30 update finished by itself; 0.40.21,
  ROCm on the RX 7900 XTX, qwen2.5:14b 100% GPU (0zz9 closed). Live sweeps can judge the model's answers again. The live checks now use his own model settings.
- Livestock in code: pasture per animal and how many fit his acres, water a day, a steer's cost
  (core/livestock_sums.py); planting depth, honey ready and canned food's life (core/garden_facts.py); what to make
  and sell from wood (core/wood_sell.py), with the small builds' typical prices fixed.
- Later the same day (the twenty-second to twenty-eighth sweeps, each with a fresh reviewer and the full suite
  before committing):
  - what going fully off grid costs, added up from his kWh or essentials (core/offgrid_cost.py);
  - eggs' money, a year of food, milk and wool, meat chickens' cost, compost and fertilizer, the fall garden from his
    first frost, a cistern's size;
  - when his trees bear, a crop's jars for a year, firewood's price, the best layers, buy or grow;
  - extra eggs, an egg business's sums, the hay window by the forecast, feed with the flock book, rent owed in "who
    owes me?";
  - a log's board feet and a sawmill's sums (core/log_scale.py), what homestead goods sell for (core/farm_prices.py);
  - follow-ups carried in code (core/follow_through.py: an animal, a unit, a good, a count, a crop swapped in, "what
    if we use 900 kWh a month?");
  - fill-ups and gas mileage feeding the oil change and the money (core/fuel_log.py), a bank import that keeps a
    said expense once (core/imports.py);
  - protein from his plan or weight, a learning path's progress by his words.
  About 200 everyday questions are now answered in code. Lessons: K-0514 to K-0521.
- Then, the same evening (sweeps 29 to 41, two fresh reviews, each round through the full suite):
  - making and producing: a bushel's jars, a soap batch's lye (to the gram, refusing an oil it can't work out) and a
    bar's cure, a board's pieces and board feet, meat yields, smoking (and the woods) and hanging, paint and stain,
    candle wax, a cutting board's finish (core/shop_sums.py), a chicken run's own calculator, mulch for the beds;
  - money: saving for a thing, buy or rent a tool, his savings rate (household income only), microgreens' income,
    what the eggs made, what to sell, a good with no recipe of his at the market's price;
  - the homestead: a house's wood by its size and a cord's weeks, seasoning, panels' room, a turkey's cost, a dairy
    goat's or cow's year, starting bees, fresh eggs' keeping (never boiled or cracked eggs), a roof's gallons, a
    water line's depth, seeds a cell, pickles' vinegar to the preserving lesson;
  - his own records asked plainly: the next oil change with no vehicle named, the propane left from his readings;
  - off grid: food in a freezer without power, stored gasoline's keeping, batteries for his solar, a day's water;
  - follow-ups to all of these made whole ("3 of them", "a cow", "a face cord", "2500").
  The reviews found answers that took questions they shouldn't (K-0522, K-0524); tests/test_route_anchors.py now
  fails on any route that doesn't end at the end of his words (K-0523). Still the model's: a market garden's income,
  sun hours in a month (needs NREL data for his place).
- The next day (2026-12-02, sweeps 42 to 45, two more fresh reviews):
  - livestock (core/animal_facts.py): gestation and a due date from a breeding date (its year, a planned breeding
    and a long-ago one read right), breeding age, litters, lifespans, weaning, weights, space, a pig's feed, the coop's
    cleaning, worming goats by need; and the choice itself: "should I get goats or pigs?" side by side, what to start
    with;
  - the garden's numbers (days to harvest, a plant's yield, seed potatoes, seeds' keeping, a raised bed's depth and
    soil, his frost date), his bills asked plainly and his hourly rate kept by voice (core/bills_said.py), a food's
    calories and protein from the USDA table (core/nutrition_said.py), his next appointment;
  - decisions: firewood sold or burned against his own fuel prices, solar or a generator for his essentials, a
    tractor bought or rented, what to charge to build a coop or shed for someone (materials, his hours, a margin);
  - follow-ups to the day's choices made whole ("what about rabbits?", "a log splitter", "24").
  The reviews found misread numbers and names ("does" as a goat, a 2 ft bed as 2 inches, 8 oz candles as eight, "car"
  matching a carpet bill: K-0525) and branches taking other questions; all fixed and tested.
- Later on 2026-12-02 (sweeps 46 to 53, two more fresh reviews, each round through the full suite):
  - the house and garage: upkeep intervals when he keeps no task (furnace filter, septic, a tractor's or mower's oil,
    a chainsaw's chain), two-stroke mix, copper or aluminum wire for a circuit (core/shop_sums.py); a room's drywall,
    a driveway's gravel, a block wall or foundation, a roof's shingles and a house's rules of thumb
    (core/house_sums.py);
  - the land: winter bales "for a cow", a garden's gallons and a sprinkler's time, an acre's orchard, manure and its
    use, an acre's fence, bales of straw for the garden (core/more_sums.py);
  - money in code, never the model's arithmetic: sums said in words, markup, interest, a loan's payoff, savings
    growth (core/money_math.py);
  - the kitchen: whole tomatoes' USDA water-bath time, safe cooking temperatures, sauerkraut, jerky, yeast, butter
    and cheese from milk, honey from a frame (core/kitchen_sums.py);
  - off-grid power: a battery's runtime, a charge controller, an inverter, a bank's amp-hours (core/power_sums.py);
  - livestock counts: a flock's eggs a week, when chicks lay, a hen's feed, a goat's lactation, a meat chicken's cost,
    the fryers does raise.
  The reviews found 42 problems, some unsafe (raw-packed tomatoes timed, ground poultry at 160 F, an overflow crash),
  all fixed and tested (K-0526: a route needs the thing named, not a shared word; K-0527: safety tables most exact
  row first, a refusal for every lookalike). About 400 everyday questions are now answered in code.
- Still 2026-12-02 (sweeps 54 to 63, every round reviewed fresh and fixed, each through the full suite):
  - selling: firewood delivered, duck eggs, honey, raw milk (with its legal note), how many to sell to make a sum
    (core/money_math.sales_needed); bales for the garden as straw; a chainsaw cut to the first-aid floor;
  - the seasons' work on the homestead and winter's animal questions (core/homestead_year, core/animal_facts);
  - the house through a freeze: drip the faucets from tonight's low, pipes and the well, propane's days, banking a
    stove (core/winter_house.py); keeping food: the freezer's USDA times, dried and freeze-dried food, a root cellar;
  - the shop's facts (pilot holes, spans from build_calcs' own table, nails, screws, drain slope, grit:
    core/shop_facts.py) and trucks and the tractor (tongue weight, towing, payload, loads: core/truck_facts.py);
  - his money now: what he has (debts said as owed, goals as his own count) and what he's ahead (core/money_now.py);
  - the body: what an hour of the homestead's work burns at his weight, water, sleep, exercise (core/body_sums.py);
  - the weather's calls from his town's forecast: frost tonight, the next freeze and rain, burning, spraying, the
    hens (core/weather_calls.py).
  The reviews found about 90 problems across these, a few unsafe (an incubator answered with a meat's temperature,
  ground poultry at 160 F, raw-packed tomatoes timed, a heat lamp in the well house): all fixed and tested.
- Still 2026-12-02 (sweeps 64 to 71, each reviewed fresh and fixed, each through the full suite):
  - the garden's troubles, gentlest first (core/garden_trouble.py), and a well's and house's water system
    (core/water_system.py);
  - the kitchen's cup weights and substitutions, read by what he's out of (core/kitchen_swaps.py); the converter
    says "1 US Cup";
  - money: a side job's usual rates (core/service_rates.py), an emergency fund from his own spending, 50/30/20,
    side income's tax by his country, selling eggs, baked goods, raw milk and firewood (core/money_rules.py), a pig's
    and lumber's prices;
  - hard times: an engine that won't start, a smoking stove, warmth without power, water, a first aid kit
    (core/fix_rules.py), each animal's cold and heat, a well pump that won't stop;
  - making: welders and rods, concrete, lumber drying and weights, joists, board feet, a car battery (shop_facts);
    charcoal, biochar, tanning, lard, candles, tomato sauce (making_facts).
  The reviews again found unsafe ones (honey for a hummingbird feeder, baking milk for a calf's replacer, a sump pump
  told to switch off, treated wood "cured" like firewood, a house sale given self-employment tax): all fixed and tested.
- Still 2026-12-02 (sweeps 72 to 81, each reviewed fresh and fixed, each through the full suite):
  - the land and power (core/land_rules.py, a panel for a battery, a generator's own watts), the body's numbers and a
    flat tire, what an enterprise makes (core/enterprise_sums.py), the animals' care (core/animal_care.py), the
    house's fixes (core/house_fixes.py), growing each crop (core/crop_growing.py), preserving and making
    (core/kitchen_making.py), off-grid systems (core/offgrid_rules.py), the woods and the hunt (core/woods_rules.py);
  - "what do you know about goats?" lists what her own tools answer (core/capabilities.know_about), and "about me"
    reads back his newest memories.
  The reviews caught: "kid" read as a goat when it meant a child (K-0528), sausage salt 2 to 4 times too much,
  chest pain sent to "a doctor's, today" instead of 911, a fire-building exception that quieted real fires (K-0529),
  and many lookalikes (a tomato business, moldy hay, a car door): all fixed and tested.
- Still 2026-12-02 (sweeps 82 to 88): crafts and the homestead's machines (core/craft_rules.py,
  core/equipment_rules.py), then answers joined to doing, each in core/follow_on.py and reviewed fresh:
  - "add that to my maintenance schedule" after an upkeep interval: a repeating task on the thing he names;
  - "remind me when it's time" after a planting date, garlic or a tree's pruning: the step on his calendar;
  - "add that to my shopping list" after feed, hay or seed potatoes: what to buy on the grocery list (which now says
    the amount it added);
  - "save up for that" after a price worked out in code: a savings goal at the whole figure.
  And a flock's feed for the hens he says or has (animal_facts.feed_for), his own maintenance tasks found by their
  words, not one shared word, and what a purchase costs (a cow, chicks, bees, a tractor, a generator by its watts,
  keeping hens) from a table (core/buying_prices.py). The lesson the reviews kept finding is K-0530: a follow-on that
  acts works from its question's answer, worked out again in code, and takes only a figure marked as the whole.
- Still 2026-12-02 (sweeps 89 to 91): "save up for that" after a purchase's price (US figures outside the US asked
  in his own money), the hatch's other questions (eggs to eat never get the hatching eggs' answer), how a homestead
  makes money and its most profitable crops and animals, and a room's square feet, a slab's concrete by its
  thickness (it had always been 4 inches), walls' R-value, a house's heat load on the stove calculator's figures, a
  nap. Each reviewed fresh and fixed.
- Still 2026-12-02 (sweeps 92 to 95): the power answers (common appliances' draw; a battery's runtime at running
  watts, only a fridge, freezer or waterer at its day's average; the typical fridge and freezer cycle, which had made
  every typical battery and array a third too big), "2x4s" read as lumber never a size, wood glue, the farmers
  market's sellers, a 3D print's cost, filament and time (core/print_sums.py), cooking times by weight, US quarterly
  and self-employment tax, and health basics. Each reviewed fresh and fixed.
- Still 2026-12-02 (sweeps 96 to 102, each reviewed fresh and fixed, each through the full suite, last 9,928 passed):
  - canning safety, reviewed three times (K-0531): a water bath asked of any low-acid food is a plain no first;
  - freezing tonight, seeds' years, a pond's gallons, a yard's weight; when his bills are due (list_bills);
  - making: a forge's heats and fuel, a candle's wick, a quilt's price, a cutting board's wood, pricing woodworking;
  - a generator's running cost and propane an hour, a meat bird's feed and weeks, what to make and sell from home;
  - a farm fence on T-posts (core/build_calcs.farm_fence: woven, barbed, electric, its braces, wire and gates), a
    fence by the foot, posts apart, stickering and drying lumber (K-0532: a guard that ends in a refusal stops
    guarding once the case is answered);
  - one appliance's battery and panels (homestead_estimates.appliance_battery: a fridge, a freezer, a CPAP, each its
    own kind, a day and two sunless days in kWh and 12 V amp-hours, with the inverter it takes).
- 2026-12-02 to 03 (sweeps 103 to 106, each reviewed fresh and fixed, each through the full suite, last 9,946 passed):
  - a greenhouse's heat (house_sums.greenhouse_heat, through eng_calcs), a creek's micro hydro, a wind turbine and a
    battery's years (power_sums' new tools);
  - a side business started and its books (money_rules), a woodshed for its cords, a pole barn by the square foot and
    a shipping container (buying_prices);
  - the land's sums (core/land_sums.py: mulch, seed, fertilizer, hay an acre and its worth, clearing, land's price), a
    trip's fuel (truck_facts.trip_cost) and the truck's rules (tires, mpg, a trailer's weight, a tractor's hours);
  - ducks', quail's and geese's feed, quail for a family, bees started and hives an acre, a tomato's water and feeding,
    a root cellar's depth, a used tractor's price.
- 2026-12-03 (sweeps 107 to 112, each reviewed fresh and fixed, each through the full suite, last 9,970 passed):
  - personal money's rules (retirement, a 401(k), debt or saving, credit, a house and rent, a budget, tipping, an LLC;
    US figures only in the US), water and staples stored, the kitchen's basics, a tub recaulked, his prints priced,
    selling online;
  - his own commands and logs, probed through a whole turn on throwaway data (tools/turn_probe, K-0533): a reminder
    at a time with no day (an alarm), items to his shopping list, his battery bank's charge and today's solar, his
    projects, and what he tells MIA as he goes kept in its own record (solar, propane and generator readings on the
    meter their unit fits, rain, jars put up, eggs, upkeep done, a machine's meter, a bill paid), each only when his
    records hold the thing.
- 2026-12-03 (sweeps 113 to 120, each reviewed fresh and fixed, last full run 10,010 passed): a debt to a person,
  the freezer's temperature and a project finished, said as he goes; follow-ups through a whole conversation (a
  span, an appliance, a figure in its unit, a build's materials); sleep logged and asked, a cord burned off his
  woodpile, a winter's propane, lye for an unnamed oil, a cure's salt, a solar system's price, what's left on a
  project, his usual energy bill, his flock's count, a day's calendar, the winter's cords and the days to his frost.
  A reviewer's probe wrote three test entries to his inventory usage log; removed, and the live check now redirects
  that log too (K-0535).
- 2026-12-03 (sweeps 121 to 125, each reviewed fresh, ten reviews in all; last full run 10,050 passed): jars from so
  many pounds of a food (canning_yield.weighed: a weight said any usual way, only the words it's of, a recipe pointed
  to its tested recipe, mixed or other weights asked about), canning's altitude rule asked alone (never for a food the
  tables don't have: a review caught it answering succotash), a well's bleach and testing, a grazer's feed cost, a
  doe rabbit's year and a deer's fawns, a woodlot for firewood and trees in a cord, laying hens' yearly sums, the
  farmers market (US fees only in the US), raw milk and a market garden.
- 2026-12-03 (sweeps 126 to 132, each reviewed fresh; last full run 10,075 passed): one staple stored for a family,
  pectin, cheese's time, a homestead dog, a dozen eggs' profit; a brew's yeast (never a loaf's), a maple boil, hard
  cider, welding a crack (steel only), a workbench; plain answers while the model is down read cleanly
  (question_plans.Sheet.plain: warnings and caveats always said, the rest capped); what he can sell this weekend;
  chores today, what needs fixing; a tire, brakes, the truck's oil, an outlet, a switch, a dryer's breaker; an
  exercise's reps this week; his recipes that use the foods he names.
- 2026-12-03 (sweeps 133 to 139, each reviewed fresh; last full run 10,096 passed): a dead outlet, a dryer that won't
  start; "did I feed the chickens today?" read back from what he said he did (did_it.did_ask: only a match answers;
  a question is never kept as done; a question about someone needs a verb after its subject); what to learn next
  (paths.learn_next); off-grid days (before a storm, the woodpile, the biggest loads, a generator's load); when to
  order propane from his tank's readings (winter_house.propane_order); a backup plan for the well (an urgent well
  message keeps its urgent steps); the freezer on the generator, whether to start it from his battery's charge
  (his battery's chemistry set by voice); the day's power, a water tank's level said and asked.
- 2026-12-03 (sweeps 140 to 144, reviewed fresh; last full run 10,111 passed): his business asked plainly (who
  hasn't paid, the orders due, "send an invoice to Sarah": only drafted, only for a customer in his book; his sales
  and income for a period; a product's charge, cost, margin and hour; the tax to set aside); buy or build a coop,
  shed or bed (assistant_plan_actions.buy_or_build: her priced list at the usual size against a bought one's
  price); seeds this month, the incubator, rotating a pasture, saving seed, warmth without power; his week, what
  he's forgetting, the store list; the garden's worth, a dozen's cost, "log 12 eggs", what's ready to harvest.
- 2026-12-03 (sweeps 145 to 147, reviewed fresh; last full run 10,119 passed): orders kept and marked by voice
  (add_order: a customer of his and a product named whole, the price said, each, or his product's; "next
  Friday" asked; "done" is Ready); brakes that grind, a chainsaw throwing its chain, splitting firewood, bread
  with no yeast, mice in the barn, what's eating the tomatoes; one debt's payoff (debt_math.say_one_paid_off),
  spending at a store kept and asked, his budget, cutting back.
- 2026-12-03 (sweeps 148 to 150, reviewed fresh; last full run 10,132 passed): what he usually spends on a
  category, what to save a month for a tractor by a day (buying_prices.save_monthly); his free time and what
  needs him are the today plan's; a project's next step (project_manager.next_step); a timer, an alarm at a
  time, a note and the weather said plainly; a command to her is never logged as done.
- 2026-12-03 (sweeps 151 and 152, reviewed fresh; last full run 10,138 passed): a timer's time left and
  cancelling it (by its own id), the seasons' first days; a product he made goes in stock (only his words its own
  name), "do I have a table saw?" from his stores.
- 2026-12-03 (sweeps 153 and 154, reviewed fresh; last full run 10,144 passed): what's selling best, hours in the
  shop, how many of a product he's sold (money_periods.sold_of); his recipe against his stock: the materials
  for so many and how many he can make (craft_recipes.say_needs, say_can_make).
- 2026-12-03 (sweeps 155 to 158, reviewed fresh; last full run 10,153 passed): a build put up by voice, a material
  used (only in the stock's own unit), what's low in the shop; the greenhouse's readings asked (the greenhouse or
  fish tank named), when he last did something (did_it.last_did); last night's sleep, his weight, his habits.
- **MIA Pocket** (2026-12-03, Zac's brief): an original 3DS as a handheld for MIA, `devices/pocket/`. Phase 0 done
  (docs/architecture.md: reuse linked devices; the server is loopback only, so a narrow LAN bridge serving only
  /api/pocket/v1, pairing by a code; waiting on Zac, WAITING_ON 0zzB). Phase 1 implemented and compiled
  (`mia-pocket.3dsx`, devkitPro through MSYS2 at C:\msys64). Phase 2 (DEC-0299, 2026-12-04) implemented and
  compiled: PC routes, pocket key scope, pairing by an approved code, Settings switch; on the 3DS address entry,
  pairing, Home status, Chat, unpair. The link's C code passes the whole flow against the real server on the PC
  (tests/test_pocket_client_sim.py); Phase 3's first cut (Missions, Homestead read only) built the same way; every call
  on the link's own thread (worker.c). The screens not yet seen in Azahar (0zzC) or on the console (Luma3DS, 0zzD).
- The interface (Zac, 2026-12-01: "look more like a supremely intelligent AI OS and less like a collection of
  features and apps"): findings and a proposal in docs/INTERFACE_CONSOLIDATION_PLAN.md; he'll brainstorm the layout
  first (WAITING_ON 0zzA). Done: Agent Activity folded to one line (DEC-0298), a stray "null" on two screens.
- Waiting on Zac (docs/WAITING_ON.md): his layout brainstorm (0zzA), the printer and Etsy
  steps, 0zz3 to 0zz6 and 0zu.

**2026-11-30, last: the business desk and the printer finished out** (Zac's goal: "build MIA out completely
according to spec sheets and brainstorm how to make MIA more Jarvis like ... and finish out the 3d printing set up").
Each is drafted for his press or said through the gate; nothing sends or buys on its own:
- Business desk steps 3 to 6 (docs/future/BUSINESS_DESK_AND_DISTILLATION_PLAN.md):
  - quote follow-ups at one and two weeks, let go at three (core/quote_followups.py);
  - review requests three days after delivery, and notes to regulars gone quiet (core/customer_care.py);
  - the business's money watched: an odd charge, money owed late, a month heading short (core/business_cash.py,
    through the daily check `unusual`, and the Business page's Money Watch);
  - a "ready to buy" score for repeat customers, with why and what they order most (core/ready_to_buy.py);
  - posts drafted from his finished builds, kept for him to copy, mark posted or skip (core/post_queue.py).
- A review of these found six problems, all fixed: Etsy orders were counted as owed (Etsy took the payment); the
  first look would have flooded him with every old delivered order; a card he turned down came back daily (each is
  offered once now, quote follow-ups too); a quiet regular was matched by name; Etsy history brought in at once was
  dated the day it came in (now the day it sold, core/etsy_orders.sold_on); a docstring that said the score fades.
- Jarvis round 20 (docs/future/JARVIS_BRAINSTORM.md):
  - a need said in his words becomes the catalog part at his size;
  - filament running low said once a week;
  - "print another egg rack";
  - his printer's real time said beside Bambu's;
  - a failed print's codes explained, with what to check (core/print_failure.py);
  - how many of each printed product to keep in stock, from what sold (core/shelf_plan.py).
- **Inventions** (Zac, sending a sketch of a collapsible per-plant greenhouse: "send MIA pictures like this and
  brainstorm, design and build hardware and software for all kinds of homestead tech"; docs/future/
  HOMESTEAD_TECH_PLAN.md): the Inventions page in The Lab. A sketch is read by the PC's vision model and kept; MIA
  suggests building blocks (core/tech_blocks.py: sensors, valves, pumps, a cover on a track, a wax-cylinder opener,
  power), cheaper choices and the questions to decide, then designs it: parts and prices, ESP32 pins safe with Wi-Fi,
  wiring, power budget, the rules and the whole firmware, written to his labs folder on Put On My Bench. By voice:
  "I have an idea for a self-watering planter". His sketch, worked: about $126 for four plants on one board.
- **Round 21** (Zac's list: the Pi 5 photo station, finding buyers in forums and groups, a screen for every system
  we build, homestead gear): each connected invention has its own live panel; a coop door, a fan, daylight and a
  hoop house cross connector are built; a finished print's picture is made a listing photo (core/print_photos.py).
  The photo station and finding buyers wait on WAITING_ON 0zz4 and 0zz5 (docs/future/JARVIS_BRAINSTORM.md round 21).
- A reminder for "on Monday" said on a Monday is now next Monday.
- Waiting on Zac, unchanged: the printer's LAN setup (0zv), an Etsy app and Connect To Etsy (0zz), his figures
  (0zx), what each file makes (0zy), whether connecting counts as his yes to keep the books (0zz2).
- Next: the print's progress on the glasses (waits on their display step), Bambu's wiki in the offline library for
  exact codes, and the business desk's learning loops (loop_coverage "todo": which follow-ups, reviews and posts
  work).

**2026-11-30, later: the 3D print business** (docs/future/PRINT_BUSINESS_PLAN.md; Zac's goal: MIA running all of a 3D
print business but packing and shipping). Built and Fable-reviewed:
- **His Bambu Lab P1P, on his own network**:
  - one kept-open link (MQTT over TLS) and a watcher;
  - prints started only on his yes, and commands counted only once the printer confirms them;
  - certificates pinned, and the access code sealed;
  - a simulated P1P for every test.
- **The Printer page, voice tools and a glasses card.**
- **The print queue**: an order's prints, each counted into the books as MIA's own undoable change, and the order made
  Ready to pack.
- **Filament**: grams, days left, a reorder list, and prices read from each spool's own page.
- **The store**: what a piece costs, the price that covers the shop's fees at his margin, listings for Etsy (to copy)
  and Shopify (an import file), and posts to share.
- **The morning briefing** carries the print shop.
- **Etsy is his shop** (DEC-0297): prices are after Etsy's fees, and his sales come in as orders. Etsy's orders file
  brings them in now (core/etsy_orders.py). Once he connects his shop through Etsy's API (core/etsy_api.py), they come
  in by themselves every 10 minutes.
- Nothing has run against the real printer yet: that waits on his LAN-mode setup (WAITING_ON 0zv).
- Also: no action that reaches a device or outside (core/action_effects.py "irreversible") offers Undo any more,
  since restoring files can't take back a print or a send.


**2026-11-30: adventures** (docs/MISSION_SYSTEM.md section 1; core/adventures.py). A project he started, a one-off
event today that names something to build, or his words ("today I'm building a bench") become a mission named for its
guild and his rank, its objectives the real steps:
- a project's open tasks, ticking themselves (a new linked measure, `project_task`; finishing the last one says the
  mission ready to claim);
- else a furniture plan's steps (core/wood_plans) or a trade job's (core/trades), sized by his rank: every step for an
  Apprentice, one per phase for a Journeyman or Master.
It's offered in the morning quest log, made on his press (Projects: Make It An Adventure) or by voice
(make_adventure), one open per thing. Said in passing, it's strict, so ordinary sentences are answered as usual
(Fable-reviewed; 14 findings fixed). MISSION_SYSTEM.md's status table is brought up to date: guilds, titles and the
morning quest log were built 2026-11-29. Next on that row: real-gain rewards (the piece into his things, a recipe
unlocked).

**2026-11-29, later: the self-reliance layer** (Zac's goal: organize woodworking, crafting, building, homesteading,
gardening and greenhouse skills as missions, orient him on how to progress, and show his progress in ways that read
well; docs/future/FULL_VISION_ROADMAP.md surveys every specced system and the order to build them):
- **Four new courses** on the learning-path method: Greenhouse growing, Backyard chickens, Food preservation and
  Homestead crafts.
  - Their checks pass from his records (eggs, harvests weighed, jars, sales).
  - Every canning question reaches a lesson with its safety steps.
- **My Homestead** (core/self_reliance.py, web/growth.html, from Skills):
  - nine areas tiered from Untouched to Abundant, from courses, structures built and records;
  - a radar and the land drawn as a scene;
  - what to work on next, worked out in code (a course on the go first, needs, season, hemisphere);
  - each area a guild with a rank (Apprentice, Journeyman, Master) and a rank-up trial;
  - titles from real feats, and a class that emerges from what he does;
  - each area's next tier as a mission (homestead.mission) that ticks itself.
- **Missions finish from evidence:** the new linked objective measures course_check and structure_built sit beside
  records, and a records objective names the achievement its chain leads to.

Each step was Fable-reviewed, and its findings fixed.

**2026-11-29: construction in order, real prices, furniture plans, the business morning.** Each was Fable-reviewed
and its findings fixed:
- **Framing sim:** it now frames decks and house walls as well as sheds (core/deck_sim, core/wall_sim), drawn on
  screen as each step goes up.
- **Build order:** a house is built in order with the weather each phase needs (core/build_sequence, seventeen
  phases). Asks like "what's next on the house?" and "can I pour the footings Thursday?" are answered from his
  house-build mission and the forecast. Unsafe days are never a yes.
- **Store prices:** prices are compared at Lowe's and local hardware stores (core/store_prices,
  core/store_window). Her own Edge window is minimized unless he chooses to watch, and the store is picked from his
  town. Lowe's was turning the PC away when last tried, and the code says so plainly.
- **Bench parts:** the bench's parts are priced too.
- **Furniture plans** (core/wood_plans, after the Woodsense app Zac sent): ten plans by room, any size within each
  plan's range.
  - Each part is lettered A, B, C with its size, board and grain.
  - The steps name the parts by letter and say the heights.
  - The buying list counts sheets and boards, and calls for edge-glued boards where a part is wider than one.
  - An exploded drawing is worked out in core and shown on the Library's plan page.
  - Tests check that no two parts share space and that every part touches the rest, at every size.
- **Business morning:** the business part of his morning (core/business_morning) is step 1 of
  docs/future/BUSINESS_DESK_AND_DISTILLATION_PLAN.md. It is in the morning briefing and answers "how's the business
  this morning?".
  - What came in yesterday: payments, new orders and customers.
  - What's waiting on him: quotes with no answer, orders due or late, money owed on delivered orders.

Next: the business desk's steps 2 to 7 (leads wait on the inbox work), work and weather planning for the garden,
homestead and animals as build_sequence does for a house, more furniture plans and room filters, and electronics
from verified blocks. Waiting on Zac:
- Q-0018, Q-0019 and Q-0022 (distil her model from his own record).
- Saying "my town is Murray, Kentucky" to MIA.

9053 passing.

**2026-11-28: houses, costs and savings goals** (docs/future/HOUSE_BUILD_AND_SAVINGS_PLAN.md). A house's shell is
worked out in code (core/build_calcs.house: foundation, framing, roof, envelope, insulation by climate zone,
drywall, cut list) and priced by phase (core/build_cost: his own prices for exact materials, else dated typical
prices said as estimates, a contingency, what's assumed and left out). Savings goals (core/savings_goals, in the
budget store, sealed) say a month and a paycheck to a date; the Money screen has a Goals tab; only the count
changes, never money. Stock questions ("where's my drill?") read every store of his things (core/stock_lookup).
A plan for his next paycheck (core/paycheck_plan: bills before the next one, budgets, goals, what's free; nothing
moved) and a framing simulator (core/frame_sim: a shed framed in nine steps judged in code, a miss naming its
carpentry lesson, a finished run counted as practice and made a mission on his word) followed. Each was
Fable-reviewed and its findings fixed. Next: the framing sim on screen, more structures in it, the electronics side
of the Blueprint idea. Waiting on Zac: Q-0018 to Q-0021. 8865 passing.

**2026-11-25, night: the Fable reviews, and what they changed.** A Fable review of the day's 113 commits, two
Fable audits of every write tool, and sweeps 11 to 19, each followed by a fresh Fable review. What stands now:
- The emergency floor (core/first_aid_floor.py) covers the home's own emergencies too (fire, gas, carbon monoxide:
  get out, call from outside), a veto takes out only its own words (K-0497), contractions without apostrophes are
  read, and a person's emergency is always said beside a home's; the never-miss list grew by about 160 phrasings.
  The floor stays wide: false alarms are its accepted cost.
- Every tool call's arguments are cleaned first (core/tool_args.py): placeholders ("null", "N/A"), bad times,
  negative counts and an update's zero-filled fields never reach a record; times and dates said in words are tidied.
- The routes that write records act only on what they read whole (Q-0018 asks Zac whether to retire them); a
  tool's guard on his words runs only for tools in core/tool_loop.HIS_WORDS_TOOLS (K-0499; giving every tool his
  sentence was tried and reverted).
- New in code: holidays (core/holidays.py), conversions, the time and date, square feet, home trouble (a burst pipe,
  a flood: core/home_trouble.py), an outlet's voltage in safe words, the power going out asked ahead
  (core/outage_plan.py; core/outage.py is the outage clock), when to fish from his catches, an egg price from his
  feed cost, monthly reminders, project hours (core/project_time.py), yesterday's conversations summarised.
- Two courses: Fishing basics (core/fishing_path.py) and Soldering and the meter (core/soldering_path.py).
- Waiting on Zac: Q-0018; which other hobbies get courses (hunting, 3D printing, small engines); shop mode; the
  offline packs and SearXNG; PlatformIO; phone access. 8626 passing.
- From brainstorm round 16 (from answering to anticipating), built and Fable-reviewed: the homestead's health line
  (core/homestead_health.py: days of water, food, feed and generator fuel, the lowest first; "how's the homestead?";
  the morning briefing names water, food or fuel at a week or under, each once a week) and a money pulse
  (core/money_pulse.py: Sundays through the gate, and "how's my money this week?": the category drifting over its
  usual pace, what's due this week, bills not marked paid, the tightest week ahead), what she learned this week
  (core/learned_week.py: memories kept, skills taught, her changes he corrected; numbers only in the self-report)
  and his hobbies' progress (core/hobby_progress.py: this month's practice, catches, workouts; projects said apart),
  and the weekly look-ahead (core/week_ahead.py, the end of get_week), and "tell me when..." (core/condition_watch.py:
  tonight's low, rain, a pantry item, the feed, his supplies; read from his words in code, sealed in his own folder,
  said through the gate once or every time), and "before you go" (core/trip_eve.py). Round 17 of the brainstorm
  (joining them up) is built where it needed no decision: the money pulse's cause, hobby streaks in the evening
  wrap, a pantry watch's grocery offer, a new trip's packing list from the last (a button too), asking first again
  after two corrections, and Home's Waiting For Your Yes (MIA's own cards, which had shown on no screen).
- The full live sweep (2026-11-26) fixed: "we're out of milk" to the grocery list (groceries only); a described
  problem never marks a job done; a written-out lookup; "do you remember yesterday"; today's workout from his own
  training and plan (core/workout_today.py); his next woodworking piece. The crisis floor now hears "out of hope"
  and "out of reasons to live" (K-0500).
- Two more fresh sweeps (the corpus's "fresh" and "fresh2" areas): money over a period in code (core/money_periods:
  last month's spending, the biggest category, the shop's month), which debt first by name, best customers and
  dinner to their tools, plan answers never say "the fact sheet"; reminders listed and one cancelled (every word
  must match, by id, undoable), "good morning", yesterday's wins, what's due this month; a library answer is never
  cut to its second sentence, and with no packs installed it isn't held to figures. Waiting on Zac: Q-0019 (a fire
  how-to through the emergency floor).
- Conversation (the corpus's "followups" and "followups2" areas): a short follow-up to a code answer is joined to
  his last question and answered by the same code (core/follow_through: "what about this month?", "and the card?",
  "how about water?", "and a 10 by 12?", "and until New Year's?"); a go-ahead that says to act runs her own
  'Say "..." and I'll' offer (core/conversation_state.offered_phrase, K-0501: never a bare ok, never an undo); "what
  do I need for the chili?" reads the recipe; "I'm thinking about building a chicken coop" says what she can work
  out.
- Business, finance and automation sweeps ("bizfin", "automate"): "can I afford $500 this month?" from this month's
  records (core/money_periods.afford: an unpaid bill once, expected pay counted, no income logged said as can't
  tell); a side hustle from what he has (core/side_hustle); standing reports, his questions answered on a schedule
  (core/standing_reports: "every Sunday tell me what's due this week", kept only when her code answers it, TIMELY,
  sealed in his folder); and no claims she can't keep ("stop reminding me" only stops one that's there, rent as a
  bill, spending tracked automatically, "when I get paid").
- The full sweep after all that (195 asks, nothing stolen) and its fixes: "when did I last ..." from his maintenance
  record or history (any tense, the day it happened), "remind me in 2 hours" worked out in code (a one-shot alarm),
  "I need motivation" from his own reasons (core/motivation), a vehicle's emergency kit (core/ready_kit.say_vehicle).
  The crisis floor now hears "no motivation to live" too.
- A cross-route review of about 200 sentences, and its fixes: sentences put in the shape her routes read
  (assistant_turn.reshaped: a greeting before a question, "every Saturday evening remind me to call mom at 7" as 7pm),
  spending in any period her money code reads, "when did I last pay rent" from that bill's record, motivation for a
  named task ("to finish the shed": its smallest piece and his hours on it).
- Brainstorm round 18 (from answering to keeping up a conversation), built and Fable-reviewed: "teach me something"
  (core/teach_something: a lesson from her own courses, his stage when he's on one); "what should I be doing on the
  homestead this month?" (or "in March": core/homestead_year.this_month, his own items then the season's usual work,
  the flock's only with hens, the firewood's only when he burns it); two things in one sentence
  (assistant_turn._two_things_reply: "I spent $40 on screws and 2 hours on the shed" keeps both, one never swallowed
  into the other's record, a question never writes); a conversation's thread (core/follow_through.thread: "gas last
  month?", "what about this month?", "and groceries?" is groceries this month; "same for the card"); and what she
  noticed today in the evening wrap (core/evening_wrap.noticed_today: the first unusual thing that reached him today).
  Round 18's ideas needing no decision are all built; Q-0018 and Q-0019 wait on Zac.
- Brainstorm round 19 (from his records to his whole picture), built and Fable-reviewed: "how's the garage rewire
  coming along?" (core/project_status: status, due date, tasks, hours, its own needs; a project named whole), "did I
  spend more this month than last month?" (core/money_periods.compare: to the same day, last month whole, what moved
  most; never time or hours), "the fact sheet" kept out of the model's words, and firewood asked once and kept ("about
  5 cords" after her question: core/firewood.answer_to_ask). Next from round 19: "why?" after a code answer (the
  numbers behind it), more asks kept the firewood way.
- Then a job's whole cost ("what has the shed cost me?": core/project_status.whole_cost, its money and his hours at
  his shop rate) and the "picture" live sweep's fixes: "what's overdue?" is his whole list (core/today.overdue_said;
  it had gone to the tax deadlines and said "That's for a grown-up."), "what do I need from the hardware store?" his
  projects' open needs (the model had invented lawn supplies), "what's my best-selling product?" by units sold
  (core/money_periods.best_sellers, never stock). Each Fable-reviewed.
- Her own questions finished by a bare answer, in code (core/her_asks): "5 gallons" after "How much fuel?", "half a
  gallon an hour" after her burn-rate ask (then the runtime), his town after "I don't know your town yet" (only when
  the weather service finds it, never a command of his), the firewood a winter.
- The skills live sweep's fixes: new lessons for tying down a load (bushcraft knots), the chainsaw (carpentry: running
  it, filing the chain) and storing roots (each crop's curing and keeping temperatures; never sweet potatoes); garlic
  from his first fall frost (core/planting_now.say_garlic); a week-long outage asked ahead is the outage plan; "the
  sheet shows" said as his records. Fable-reviewed.
- "Should I form an LLC?" is a business lesson (sole proprietor or LLC, insurance first). A build she offers is kept
  up across turns (core/her_asks: "a 10 by 12" is its materials, "add it to my projects" adds it once), her offer's
  own "materials for ..." words now reach the calculators, and a claim of a change to any of his records (a project,
  an expense) is caught when nothing was done. Fable-reviewed.
- The fishing conversation check: "I caught a 3 pound bass at the pond" is one bass, read in code
  (core/catch_actions.parse; the model had logged three), "when's the best time to go back?" after a catch is the
  fishing times, and spending on a thing no category names ("fishing gear") is the expenses that name it.
  Fable-reviewed.
- The money conversation check: "can I afford a $300 chainsaw?" reaches the afford check (never a recurring cost),
  "how much is left this month?" (or a bare "how much is left?" after her money reply) is the month's records after
  what's due, "what bills are still due?" names the debts' minimums too, and "I paid the electric bill" marks it paid
  in code (never twice for one time round; "pay the electric bill" says what's due, since she pays nothing). Also
  "are the eggs paying for the feed?" is the flock's numbers, and "Saturday morning" on a reminder is 8am.
  Fable-reviewed.
- The automation conversation check: "every morning tell me what's due today" and "and every Sunday tell me how my
  money is doing" are kept as standing reports ("what's due today?" now answered in code: core/today.due_today_said),
  "what reports do you send me?" is her own list and "stop the Sunday one" stops that one (the model had made up a
  Bank Sync report and a stop). Fable-reviewed.
- The garden conversation check: "my last frost is April 20" (her own suggested words) is kept as his frost date, with
  what's due from it, undoable (core/planting_now.keep_frost; it had kept nothing), and a bare date after her frost
  ask too; "and peppers?" after a planting question is the planting dates in code (the model's had the wrong date).
  Fable-reviewed.
- The guitar conversation check: "I practiced for 30 minutes today" is a session on his course (it had only been
  noted), "what should I work on next?" after her course reply is its next step (it had suggested a project).
  Fable-reviewed.
- The vehicle conversation check: "the mower needs new blades" is a task on his Riding Mower (the said words the end
  of one asset's name), and "what has the truck cost me?" is that machine's own costs. Fable-reviewed.
- The preparedness conversation check: "how prepared am I for a winter storm?" is the storm checklist from his records
  (core/storm_ready.ready_for), "what am I missing?" after it his emergency kit's gaps (it had listed MIA's own
  software), an outage still the outage plan's. Fable-reviewed.
- "Where can I cut back?" from his records (core/money_periods.cut_back: what he chooses this month against his usual
  by now, then his recurring bills; never rent, insurance, taxes or debt payments). Fable-reviewed.
- Also: "and on 12 volts?" worked out in code, "cancel the dentist appointment" (careful: asks unless clear, never a
  series), "what should I work out tomorrow?" from his training. Zac asked for a dashboard of the recent work: a build
  dashboard and an engine map were made as private claude.ai pages (not in the repo).
- Rentals: "the tenant paid $1800 today" records rent on his rental in code (never his own rent, never twice).
  Fable-reviewed.
- A property's summary over 12 months with its months of rent and the year's pace as an estimate (no more "0.64% cap
  rate, doing well" from one month), and "what time is sunset?" / "how much daylight is left?" for his town in code.
  Fable-reviewed. 8834 passing.

**2026-11-25: interactive labs, a standard for every teaching area** (Zac found an ESP32 learning site and asked for
one like it, "a standard for other teaching areas"; what he liked most was its simulation, and MIA walking him through
the build; `docs/future/INTERACTIVE_LABS_PLAN.md`). Built: Build With ESP32, six stages of real labs, each check
passed only by what his board prints over serial (core/esp32_path.py); the lab bench (core/esp32_lab.py: a lab as a
PlatformIO project, flashed on his yes, checked from the serial port); the course page (web/course.html,
core/lab_page.py; Classroom > Hands-on labs, and Labs under Learning): the map with checks passed, the lab's steps,
parts, wiring and sketch, Flash This Lab, a serial monitor; the simulator (core/esp32_sim.py, web/labsim.js): wire a
lab on a drawn breadboard, each step ticked and the next lit, the circuit judged as it would behave (an LED backwards,
no resistor, a short, 5 V on the pot, a sensor on the wrong pin), Run It plays back what the board would print; by
voice "walk me through building the pot lab", "next step", "what will the dht lab print?", taken in code before the
plans. Then scenario drills (core/drills.py), the simulator for a course without a board: "give me a survival drill"
(lost at dusk, water on day two, a fire in the wet), each call judged best, fine or wrong with why. Neither a sim run
nor a drill ever passes a check. Also fixed: the next step named the stage's first lesson, not the check's; "how do I
wire the relay lab?" counted as a how-to about MIA's Lab app. Waiting on Zac: PlatformIO on the PC, and whether to run
real compiled sketches in a simulator (Wokwi, online with a token, or QEMU, local). 8340 passing.
Later the same day (Zac: an Ask MIA bar, his ELEGOO Mega and Nanos, his own hardware): Ask MIA on every course page
(core/lab_ask.py, answered from the lab or drill on screen); Build With Arduino (core/arduino_path.py, boards as data
in core/boards.py, the bench and simulator on any board, a board picker); My Bench (web/bench.html,
core/free_build.py, core/part_specs.py): his parts on his board wired freely and checked by each part's spec, a part
MIA doesn't know drafted from his own SearXNG and kept on his yes. A fresh review found nine bugs in the labs (drills
and builds taking ordinary messages, 5 V on a 3.3 V pin missed, a flash that could pick the wrong board): all fixed.
8362 passing.
Later still: a second review's seven fixes (the Mega's I2C, power backwards a stop); most-specific routing among
several matched tools; a power outage drill; "build me a ..." on My Bench (core/bench_designs.py: four designs checked
on every board) and saved builds (core/bench_builds.py, Mark It Built takes his parts); MIA knows her own designs
(core/self_knowledge.py: a decision or spec named is described from its records, and one nothing builds yet is said
as a plan, in code: the Fix-It Log's top issue); the speech-to-text model downloaded on the PC (MIA can hear now) and
the PC check checking voice for real. Brainstorm round 13 is in docs/future/JARVIS_BRAINSTORM.md. 8380 passing.
Then: the flock (a lesson and a drill on the homesteading course); Money basics (core/money_path.py, a Finance skill)
and Small business basics (core/business_path.py, a Business skill), each with a drill; ESP32 bench designs that
report their reading to MIA as a sensor over Wi-Fi (bench_designs.connected); a third and a fourth independent review,
every finding fixed (bench designs only as a request, her designs only proper names, parts by whole word, planning
words never a drill, a course's id only as the whole subject). 8391 passing.
Then: a part from a photo (Look ties a module's printed model to its spec); a course he hasn't started is said as not
started, never swapped for one he has; and the ESP32 course's capstone, the greenhouse's safety brain (a watchdog lab:
safe on its own after 15 s without a heartbeat, BOOT a stop for good, an LED for the pump, simulated), with "simulate
the X lab" and a why about a named lab answered in code by voice, the why from the lesson's own material. 8400 passing.
Then: first aid drills and how-tos in the emergency floor's own Red Cross and AHA words (a drill asked for never trips
the floor; the quiz mode steps aside for one), and a fifth review's seven fixes (a photo needs a model number to get a
spec, a started course keeps its own words, the lab routes' exclusions, BOOT never passing the quiet check). 8407
passing. Then a live sweep's fixes: a cut-list drill, materials and concrete questions as lookups said as worked out,
the calculators given his own words, how-tos from her courses' lessons (core/lesson_answer.py), and three plans kept
off questions that weren't theirs. 8417 passing.
Then a sixth review (the emergency floor quiet for an emergency at practice or with a drill: fixed first, and its seven
other findings), a claim of a change no tool made never said (core/claim_check.py), reminders on a day and the day
his words name on the calendar, the calendar asked for a day says that day, and the tax set-aside question at its
tool. 8441 passing.
Then the seventh and eighth reviews' fixes (an emergency said after asking for a drill, the floor's new false alarms,
every reply's lines and advice kept), the conversation sweep (expense dates, Animals & Feed, examples that leaked,
no bill after a thanks) and the next lesson of a course named. 8460 passing.
Then weekly reminders and "what can you automate?", the emergency floor back to its wide version (narrowing it had
silenced real emergencies; a test now holds every real phrasing found), dates read more ways, and the business's
how-tos from its course. 8471 passing.
Then the tenth review's fixes, a guitar drill, a standing corpus test over every code route, what he spent recorded
(feed to the flock), the morning briefing he asks for, and a quote drafted from a job's words. 8489 passing.
Then a tool call written as text never said, daily reminders (the calendar repeats daily, everywhere an event is
edited), the week without alarms, and the eleventh and twelfth reviews' fixes. 8505 passing. Then the thirteenth
and fourteenth reviews' fixes (tasks back in the week, a person only someone he knows, a tool call caught wherever its
name sits). 8514 passing. Then the eleventh live sweep (a catch of several, his upkeep and an LED's resistor in
code). 8518 passing. Then the fifteenth and sixteenth reviews' fixes. 8528 passing. Then the seventeenth, the twelfth live sweep (spending by category, budgets, planting dates, the kit, reminders with the day first) and the eighteenth review. 8540 passing. Then the nineteenth review, sweep 13, project hours, and a Fable review of the whole day with its fixes
(the emergency floor, every reply's cleaning, the routes that write and the records). 8570 passing.

**Later that night: a review, food safety checked, and real conversations.** A fresh reviewer found eleven problems
in round 12 the tests passed (moon days, tax dates off weekends and holidays, a clock change, short days near the
tropics, a flock's age, the sun far north...): all fixed but one (K-0474). Built: curing meat (core/meat_cure.py),
solar sizing from his use (core/solar_size.py) and canning times for his altitude (core/canning_times.py); the
canning table and the cure's figures were then checked against the USDA's tables on the NCHFP site and FSIS (all
matched; the fish time narrowed to the fatty fish it was tested on). Conversation: a follow-up to a tool's answer
("and what about corn?", "what about 8 pounds?") brings that question's tools, its words reach the lookup in code,
and when the model won't call the tool, code does (core/conversation_state.py); then, checked through the whole turn
as the phone runs it, each turn clears the last one's follow-up words, a tool's follow-up skips plans its words
happen to match, a role label the model leaks is taken off, and safety lookups worded in code are said as they are
(core/tool_loop.SAID_AS_IS). The weather for a named day and eggs last week or this month, too. 8263 passing.

**Night 2026-11-24: brainstorm round 12, asked-for answers** (`docs/future/JARVIS_BRAINSTORM.md`, round 12). Built,
each checked against the PC's model with its neighbours: the greenhouse node's harvests kept once each, counted in his
produce, the Grower achievements and "what has the garden produced this year?" (fish apart;
core/greenhouse_link.keep_harvests); "is it safe to work outside?" with the NWS heat index and wind chill from the
hourly forecast (core/outdoor_work.py, the tool work_outside_wind_chill_heat_index: the name had to say both before
the model found it); "should I water the tomatoes?" reaching the watering check by crop name; "will the pipes
freeze?" at a 20 °F night, in "get me ready for the storm" too (asked only: as part of the morning message is his
say); "how much should I set aside for taxes?" on the workshop's profit (core/tax_setaside.py: self-employment tax in
code, income tax at 12% and 22%, never called his bracket, since the model passed one unasked); "when's the best time
to fish?" (core/fishing_times.py: dawn, dusk and the solunar periods from the sun and moon, offline, said as
tradition), with a catch no longer keeping a length copied from its weight; the moon tonight for his town
(core/sun_moon.moon_tonight); and "why did my hens stop laying?" (core/hen_laying.py: the day's light against 14
hours and the day it's back, molt, age, feed, changes). Library quirks found by tests: astral reads the moon's height
in UTC whatever the zone, its phase runs 0 to 28, and sun times in UTC put a summer sunset on the next day.
tests/test_living_system's model-switch test failed once in a full run and passed every time since (K-0472).

**Evening 2026-11-24: the game layer** (Zac: missions and achievements tied together, cards that congratulate him,
rewards that are a structure, a song, a recipe or a skill, and smart music; `docs/future/GAME_LAYER_PLAN.md`).
Built: achievements read from his records (produce grown, eggs, jars put up, structures built when their project is
Complete; core/life_milestones.py), the Achievements log page and a congratulation card on every page
(core/achievement_cards.py, web/shell.js); missions that reward an item, structure, song, knowledge, recipe or skill
and objectives that count themselves from his records ("put up 20 jars"; core/mission_trophies.py); and YouTube in
Music (search with his own key, 0zv; YouTube's embedded player; songs saved as links on any playlist; by voice;
nothing downloaded; core/youtube_music.py). A review fixed eight problems (a card's close blocked undoing the harvest
that earned it; structures unlocked on any mention). Then: his songbook (songs he can play, Songbook achievements,
core/repertoire.py), YouTube popped out to keep playing across pages, and a wrong jar count fixed without undo
(core/canning_fix.py), and a song asked for by voice playing in a small YouTube player on the page that's open.
A server-level test found every real online lookup failing (core/online_lookup.allowed called a property); fixed.
Then the smart-ag plan's phase B, steps 1-2 (DEC-0185, homestead/docs/MIA_COMMAND_INTERFACE.md): the greenhouse node
checks MIA's directions itself (homestead/core/mia_commands.py against homestead/config/command_limits.yaml: only the
pH/EC target bands, hard limits, stale and too-soon refused, staged for his press until 0zu), reached only by
POST /mia/command signed with a key MIA sends at provisioning (homestead/core/command_auth.py), hardened after a
security review (one at a time, re-checked at approval, replay-safe, the node's own limits never pushed over); the
node reports each direction's outcome in its export (step 3); and MIA's side (core/greenhouse_adjust.py): "set the
greenhouse pH minimum to 6.4" then "yes, set it", or Set Target on the Greenhouse page, signed, read back. Live runs
passed against the node's real control loop: 6.6 to 6.4 and back, each approved on the node and read back as applied.
Then brainstorm rounds 9-10 (docs/future/JARVIS_BRAINSTORM.md) and their no-decision items: the Chronicle tells the
homestead, songs and wins; Trade and Debt Free achievements; "how's the greenhouse pH against its target?"; canning as
a skill; a song reward offered to the songbook and Play Along; the power outage clock (core/outage.py); a day
without safe water (core/water_day.py); "why was my electric bill so high?" (core/utility_bills.py). Each new tool
was checked against the PC's model (16 live cases added). Waiting on Zac: 0zu, the YouTube key (0zv), and round 9-10's
ideas that are his say ("almost there" nudges, the card on phone and glasses, greenhouse target suggestions, a storm
heads-up, the routines list).

**Later 2026-11-24: the homestead's brain, the hub and the engineer.** Zac widened the vision: MIA as the brain of
the aquaponics greenhouse, orchard, garden, water and power (`docs/future/SMART_AG_PLAN.md`), and as the hub of his
devices and his engineer for firmware, 3D printing and PCBs, toward a business selling smart homestead tech
(`docs/future/HUB_AND_ENGINEER_PLAN.md`). Built: the smart-ag plan's phase A (the orchard, core/orchard.py; the
property's water, core/water_budget.py; its power, core/power_picture.py; "how's the homestead?" as one morning
sheet), and the first engineering pieces (enclosures and spacers as STL made in code with posts and a cable hole,
core/print_parts.py; sliced for his Bambu Lab P1P by Bambu Studio's command line, core/slicing.py). Also: courses
from her offline library ("I want to learn about X", core/library_course.py; blocked on this Windows PC by Smart App
Control, 0zh), "how does this connect?" (a UAL action), "who are my best customers?", "what do I really make an
hour?", product prices against his rate, rain catchment, the weekend and winter plans, "what if I quit by...",
trigger-phrase hygiene with a ratchet test, and the live model check (tests/live_model_check.py) rerun on the PC's
qwen2.5:14b: 264 of 271 before today's new cases, every new case added and passing. A mistake of mine wiped an old
uncommitted DEC-0042 change (WAITING_ON 0zt). Next: phase B of the smart-ag plan (the greenhouse node's command
interface, in simulation, following homestead/CLAUDE.md); the printer's send waits on 0zr; device discovery on 0zq.

**2026-11-24: one intelligence** (Zac: "connecting all these capabilities into a unified intelligence layer").
The plan is `docs/future/UNIFIED_INTELLIGENCE.md`. Built: "I'm planning to build a greenhouse" gathers everything it
touches onto one sheet (core/project_ripple.py: the build against stock, money and the freedom date, growing,
water, power, the flock, time, goals, research); each Planner draft shows it as "What It Touches"; money answers
count what confirmed builds still need from the store (stock counted once across builds); a confirmed build's
materials used elsewhere are said through the daily unusual check. Also new that day: "what can I build with what I
have?" (core/buildable.py), harvests by voice and what the garden produced at his store prices (core/harvest_log.py),
and teach-me routing (her own parts get her help pages; the world's get her knowledge). Every routing change had a
fresh reviewer; each found real bugs, all fixed. Waiting on Zac: WAITING_ON 0zl (may a confirmed plan record what
it touches?) and 0zm (may she offer the picture on her own?), plus 0zh to 0zk from before.

**Later 2026-11-22: her offline library, the Planner, and reading references well** (T-0060, Zac's asks): 74 Kiwix
packs chosen and downloading (core/offline_library.py, her own index core/pack_index.py), the Planner (builds and
gardens planned together, confirmed into missions: core/project_plans.py, core/garden_plans.py), and how she reads and
talks from the library (core/reference_reader.py; every figure held to the text, tried live on qwen2.5:14b). Fable
reviewed all three; its 30 findings are fixed (f813147f), CI green. The USB stick is for Fedora and MIA OS.

**New 2026-11-22, Fable reviewed Opus's work WP-01 to FW-12** with three independent reviewers (the backlog, the
data and sync paths, MIA OS). Every serious finding was checked against the code first, then fixed in one
commit, each with a test in `tests/test_review_2026_11_22.py` (14 of its 15 fail on the old code). The biggest:
a sync flag reused inside its loop; the lost device's erase now has to be proved with the device's own key;
the restore drill opens whole-sealed .jsonl stores as MIA does; the backup rotation's monthly tier really fills
(a 400-night test); MIA OS opens apps and settings in his session (systemd-run --user). Fixing it found one
more: the erase test removed the checkout's own content folders (only in a worktree); conftest now stubs
`home_link.other_folders`. Knowledge K-0342. The few low findings left are listed privately in audit/.

**2026-11-18, later (Claude on Opus, at the PC). Foundation and living-system work, one package at a time.**
- **Foundation:** FW-01 accepted (the image builds the same twice), FW-02 (CI pinned, the suite inside the image).
  FW-03 under way: her own desktop session (KWin running her shell, a recovery page when she's down). The first
  VM run got as far as KWin starting her shell, which died writing its log inside the read-only image; fixed.
  **FW-03 is done** (2026-11-19): in the VM, at the real login screen, her front end loads 3 to 4 s after login,
  Plasma's desktop 7 to 8 s, the recovery page works by keyboard alone, and an update and rollback apply (once
  /boot was kept mounted; it had been an automount that let go when idle).
- **Prompt 21, the living system:** five documents and a review; Zac approved its decisions (DEC-0280 to 0286).
  Built since, each with its tests: **LS-01** one trace id for everything one cause did; **LS-02** his memories
  and notes say how they're known and when they hold; **LS-07** one clock in his time zone; **LS-08** one
  model-server address; **LS-06** a lab change to code needs a test that fails before it (DEC-0224), named in
  its merge; **LS-05** every approved change is read back (DEC-0218) through one record-type registry, which
  found two mixed references on its first run (fixed); **LS-04** a capability's four descriptions checked as
  one (it found four deletions MIA could have done within a grant), four error kinds, deadlines for outside
  work; **LS-03** a retention registry that decides what syncs, and a sync conflict's losing copy kept in the
  change history; **LS-10** what she learned on her own, each with its evidence and a Forget button, and a
  daily budget for her own work; **LS-09** a replayed week on a held clock. All ten LS packages are built.
- **A mistake, fixed:** the replayed week's first test runs ran every daily check for real: seven backups dated
  Nov 23 to 29 landed in "MIA Backups" (moved out; the rotation may have removed Nov 16/17 backups), a task
  went into the repository, and the main copy's uncommitted work log lost its newest lines. A replay now runs
  only the checks it names (`docs/WAITING_ON.md` 0zb).
- **FW-04 is accepted** (2026-11-19): she tells systemd when she's ready and is restarted if her schedule
  freezes; health checks run after each boot; updates stage at night and apply at an idle restart; two
  deliberately broken updates rolled back by themselves in the VM, and a snapshot of the homes is taken before
  each update. **FW-05 is accepted** too: under Secure Boot with a TPM, the encrypted disk opens with the PIN
  alone (before and after an update); with Secure Boot off the TPM refuses and the recovery key opens it.
  Fable reviewed FW-05 before its first run and fixed five things that would each have cost a run.
- **2026-11-20, Fable reviewed all of Opus's work above** (three independent reviewers, 38 findings) and fixed it
  in three commits. What Zac will notice: MIA OS never restarts the PC by itself now (an update goes in when he
  restarts; he kept it so, DEC-0287, and MIA says when one waits); setting up the encrypted disk is two steps, and nothing is removed
  until his PIN has opened a start and the recovery key has been typed back; seven tools she could have used on
  her own now need his yes or a grant; an old phone can sync with the updated PC again.
  Both VM runs of those fixes passed, and two builds of the image still match.
- **2026-11-20, Opus: the review's low findings and the Windows backlog's MVP four.** Eight low findings fixed.
  WP-01 the lockdown phrase ("lockdown", or the button: everything signed out, vaults locked, MIA stopped,
  until his password); WP-02 an approval holds only for the card as shown; WP-03 outside text framed at every
  entry, with 20 poisoned inputs tested.
- **2026-11-21, Opus: WP-04 done but the budget.** 123 files sealed whole and 9 appended logs a line at a time
  (the security log among them); the vault and private journal sealed besides their own encryption; sync's
  last-synced copies sealed like their files. Only the budget's seven wait, on the Plaid work. Sealing the
  security log deadlocked the key's lock (now re-entrant), which the suite caught.
- **2026-11-22, Opus: the Windows backlog finished, and three of the foundation's packages.** WP-05 the security
  log hash-chained, its newest link kept on the device that views it; WP-07 every orb state with its words and a
  still glyph, "needs you", "offline" and "speaking" from real events; WP-08 the capability truth registry (a
  record per app, its state from evidence, on Diagnostics); WP-09 the monthly restore drill and the backup's
  second copy off the PC (waits on his drive); WP-10 device records, scoped keys, Lost and its erase; WP-11 was
  done; WP-12 her merged changes pushed with the daily summary; WP-06 interface sounds and light glass while a
  model thinks, and the Daylight theme (DEC-0288, 2026-11-23). Then FW-07a (the migration manifest, its compare, his programs'
  answers: 48 of 51) and FW-12's first part (the next local model when one fails, said; one model call at a
  time, the conversation first). Two lock-order hangs found and fixed on the way.
- **2026-11-22, later, Opus: four more foundation packages.** FW-06 the system helper (three fixed operations,
  each his yes on the card and his password in the OS's dialog), passed in the VM; FW-11's first part (the
  computer's Linux apps on the Apps page, System Settings' pages from MIA's Settings, both by voice); FW-07b's
  phone part (pairing again starts sync fresh, so an old phone copy never merges into moved data); FW-09's
  procedure (his recovery stick, `docs/mia_os/MIA_OS_RECOVERY_STICK.md`). Three tests that wrote into the real
  data folder were found and fixed (the Linux and Windows CI caught one; the rest by halving the suite).
- **2026-11-22, evening, Opus: the VM steps that can run without him.** FW-07b's move rehearsed inside the image
  (synthetic stores, a real backup, MIA's own restore, every store matched, a damaged record caught) and FW-09's
  recovery-stick commands against the encrypted VM disk, both passed; the guide fixed on the way (no `home`
  subvolume on a bootc install). FW-11's microphone indicator with one Stop; FW-12's rest: her models removed and
  fetched again (never a file), the processor said, and the records she couldn't read named in her answers. A
  test that failed now and then (random ciphertext holding "v0") fixed.
- **Next:** the Fable review of everything since 2026-11-20 (Zac's plan). What's left needs him or his hardware:
  FW-08 (his signing key), the helper's real dialog and FW-11's screenshots in his own session, FW-10's phone
  against MIA OS, the backup's second place, the install guide for MV-01. (Q-114 and Q-115 answered and built
  2026-11-23: DEC-0287, DEC-0288.)
- **2026-11-23, Opus: Zac's answers, then the Jarvis brainstorm.** Q-114 built (MIA OS never restarts by itself;
  she says when an update waits; Restart To Update in Settings and by voice) and Q-115 (the Daylight theme, meaning
  colours in checked darker shades). Zac asked for a smarter, more aware, Jarvis-like MIA and a brainstorm:
  `docs/future/JARVIS_BRAINSTORM.md` (ideas in eight areas, a recommended order, three questions for him). Built
  from it the same day: the weather against his garden and flock; "catch me up" led by what needs him, what the
  gate holds and what she did on her own; barge-in on the web and glasses; the emergency floor (an emergency
  happening now gets the number and first steps before any model); the hens laying far below normal and spending
  far past a category's usual month; the next 13 weeks of money (Money's Ahead tab); her orb saying what a lookup is
  for. A fresh reviewer found 12 problems in the day's work, the emergency floor's coverage worst; all fixed (K-0356).
  Afternoon: "where were we?" (`core/left_off.py`), rain tomorrow against a build in progress, "how prepared am I?"
  (`core/preparedness.py`: days of water from the pantry, what to use before it expires). A second fresh review found
  8 more (the orb's words never showed; water in 16.9 fl oz bottles wasn't counted); all fixed (K-0357). Several
  brainstorm items turned out to exist already (quotes and orders, profit per hour, what to bring to market,
  scheduled workflows, the wall view): marked in the brainstorm, not built twice.
  Evening, on his answers (DEC-0289 to 0294): learning programs for his four hobbies, the Picture of You, the evening
  wrap, the model test (no switch; the answers side by side for him), workflows started by events (from something
  she read, each change waits for his yes) and routines offered once from his habits. Later: the canning shelf, a
  purchase against the debts said as what the money would do on them instead, and the 72-hour kit checked against
  his records; three more fresh reviews, every finding fixed (K-0362 to K-0367).
  2026-11-24: the generator's days on his fuel, "who owes me?", the bleach dose by voice, and routing: the new tools,
  his hobby programs and "how do I...?" questions about the world now reach the right tools on the phone (about 70
  everyday phrasings kept in a test); three more reviews fixed (K-0368 to K-0378). Then brainstorm rounds 4 to 6:
  incubator hatches and meat birds as missions, seed shelf life, firewood, watering with his rain gauge, what to
  plant now, feed mixes, budgets left, net worth, quotes and orders by voice, a cut list read cut by cut; the safety
  floor's indirect signs; and a question never forces a change. Twenty-four fresh reviews in all, every finding
  fixed (to K-0409).
- **Waiting on Zac:** the USB stick (next week), the 4 TB drive and the enclosure test, sealing the
  recovery-key envelope, which model after reading the comparison, unblocking libzim from Windows Application
  Control (`docs/WAITING_ON.md` 0zh), whether a workflow may ever work the homestead's equipment (0zj).

**2026-11-18 (Claude on Opus, at the PC). MIA OS planning is complete through Prompt 17.**
- **Prompts 12 to 16** (devices, security, reliability, development, the roadmap): written, and Zac answered each
  one's questions the same day (Q-87 to Q-104).
- **Prompt 17, the final blueprint:** `docs/mia_os/MIA_OS_FINAL_MASTER_IMPLEMENTATION_BLUEPRINT.md` now governs MIA
  OS (DEC-0275, proposed), with sixteen final documents. **Codex reviewed it independently** (a read-only copy of
  the repository, the real documents and code): 8 findings, 6 High, all accepted, and it checked the corrections.
  A sweep of all 355 documents found 18 conflicts and 17 gaps; a primary-source check corrected ten technology
  claims.
- **Verdict:** ready for the foundation work in a VM (FW-01 to FW-12), not for the install on his PC. First
  package: FW-01, a reproducible image build; **not started**, waiting for his go (Q-109).
- **Zac answered Q-105 to Q-110 yes to all** (the 53 proposed decisions approved; FW-01 begins). Still waiting on
  him: the USB stick, the 4 TB drive and the enclosure.
- **FW-01 is built** (a reproducible image build; its CI checks run on GitHub). **Fable reviewed everything Opus
  built since 2026-11-17** with three independent reviewers and fixed what they found in three commits
  (authority, observation, specialists); what Zac will notice is in `docs/WAITING_ON.md` 0x. Next: FW-02.

**2026-11-17 into the 18th (Claude on Opus, at the PC, Zac asleep for the second half).**
- **Planned and reviewed: MIA OS Prompts 09, 10 and 11** (self-awareness, the desktop, the look). Zac answered 09 and
  10 the same day; **Prompt 11 waits on Q-83 to Q-86** (the Theme Studio from a picture, interface sounds, a Light
  theme, Zeta Astralis on a small phone). Prompt 12 on his go.
- **Built, approved by Zac:** her own fixes go in on Claude's pass with a daily summary and an Undo each; she restarts
  Ollama, reloads her model and re-runs a stuck job herself and tells him; the list of what she can never change is on
  Diagnostics; "yes, and from now on" works by voice; the second monitor shows her ambient view and folds into one
  monitor when he turns it off; she notes the app and window in front of him (names and titles only, an indicator,
  Erase) and holds non-urgent offers while he's focused; recall by meaning over his memories, notes and projects.
- **Measured:** qwen2.5:14b stays the everyday model (qwen3:14b invented context more); flash attention and an 8-bit
  cache made the specialists' 32B model 2.2x faster, so Ollama now runs with them.
- **Started:** sorting a message's kind before acting (T-0009), recorded in the traces, not yet steering.
- **Corrected:** CLAUDE.md names the everyday model as it is (qwen2.5:14b); Prompt 11's audit first missed the Theme
  Studio, high contrast and the win sounds, all built before.
- **Waiting on Zac:** Q-83 to Q-86; restart MIA with both monitors on and try turning one off; Prompt 12's go.

**2026-11-17 (Claude on Opus, at the PC: three reviews and the specialists as agents).**
- **Reviewed and fixed: the stop, plans step by step, and Forge.** Plans could have held a step that buys, sends or
  deletes, and a step could be changed after you'd seen its card; both are closed. "Stop all alarms" used to stop
  everything of hers with no end; "until tonight" late in the evening lasted a minute; the desktop's own chat didn't
  hear "stop" at all. All fixed. Forge now writes a new app whole or not at all.
- **Built:** every specialist (18 now, with Embedded systems and Homestead crafts) is a role a team can use: what
  kinds of work it takes, the tools it may read with (none can change anything), who checks its work, and the
  warning it carries. Ask "what specialists do you have?".
- **Built: each project's workspace.** On a project's card there's now a Workspace: findings, constraints,
  questions, risks and decisions, yours and (later) the specialists'. A specialist's entry is marked until you confirm
  it. You can propose a team of specialists for a project; it starts only when you press Start, and MIA can never
  press it for you. Teams don't do work yet; that's the next stage. By voice: "note a constraint for the greenhouse:
  ...", "what's in the greenhouse workspace?".
- **Measured on your graphics card:** four local models on real engineering problems. With MIA's calculators,
  qwen2.5 32B got every electrical and greenhouse problem right and never guessed a missing number; qwen3 14B did
  best on electronics. Without the calculators they all do much worse, which is the point of them.
- **Built: each specialist now thinks on the model that did best at its own work**, and tells you when even the
  best on this PC didn't pass (crafts, for now). Your greenhouse specialist uses qwen2.5 32B.
- **New: a Greenhouse systems specialist**, with calculators for heat loss, fan size, drip water and heater propane.
- **Next:** more test problems for crafts and building, then a second model checking each specialist's work.


**2026-11-16, latest (Claude on Fable: the reviews, and the MIA OS architecture).**
- **Reviewed:** all of Opus's recent work (app status, the requirements, the whole glass look). Three things fixed: a picture used for a theme is now read only as PNG, JPEG or WebP; a glass theme whose text can't be read is refused when saved (before, only the built-in themes were checked); and "make it warmer" on its own no longer changes the theme, since it may be about the heat.
- **Planned (prompt 23, Universal Intelligence):** most of it already exists in MIA. Six things are really missing: a shelf for things you've captured, search by meaning, a lasting history of what MIA did with undo by time, one record for anything with several steps, ways in from the PC's desktop, and (last, off unless you turn it on) noticing what you're working on. No new service is needed.
- **Planned (MIA OS Prompt 05):** how MIA OS is put together. Ordinary Linux underneath, unchanged (Fedora with the KDE desktop, built as one image from this repository, updated whole and rolled back whole). MIA is a set of services and her own screen on top; if every part of MIA broke, the computer would still start and give you a normal desktop. When MIA changes the system itself, the operating system asks you to confirm in its own window, which MIA can't press.
- **Waiting on Zac:** nine questions (Q-43 to Q-51). The one that unblocks the most: letting the tests run, one of which needs you to start the PC from a Fedora USB stick for an hour (nothing is installed) to measure your graphics card on MIA's models.
- **Next:** your answers; then Prompt 06 (hardware) on Fable, and prompt 23's first steps on Opus.

**2026-11-16, later (Claude on Opus: Zac's answers, and the first MIA OS tests).**
- **Decided:** the PC's base is Fedora's KDE desktop as an image built from this repository; system changes always ask your password; MIA keeps running when you're signed out; the shelf keeps only what you send; one browser for you and MIA, with your four safety rules (DEC-0196).
- **Tested on GitHub's Linux machines:** the Fedora image builds with everything MIA needs from Fedora's own packages, including both of your graphics card's AI paths; MIA runs as a Linux service; the kernel can lock a MIA worker to the folders you allowed; and the whole test suite passes on Linux. A real bug turned up and is fixed: on a Linux machine with no sound server, MIA wouldn't start at all.
- **Waiting on you at the PC:** the graphics card test from a Fedora USB stick (`os/poc/README.md`, about an hour, nothing installed).
- **Built (Opus): the run record.** MIA now keeps one record of anything she does in several steps: a browser task, a skill you taught her, a workflow. Ask "what's running?", or look at the Running column on the Dashboard. If MIA restarts in the middle, the task shows as stopped at its step instead of looking alive; if you say no to a browser step, the task ends right away instead of waiting half an hour.
- **Built (Opus): the lasting history.** Every change MIA makes is now kept for 30 days, so you can say "undo what you did to the greenhouse this afternoon" even after a restart, or use Undo By Time on the Recent Changes page. She lists exactly what she'd put back and waits for your yes; each change goes back whole or not at all, and anything you changed again since is left alone, with the reason.
- **Built (Opus): one browser, ready for you to switch on.** In Settings › Browser: "Use MIA's browser as my everyday browser" and "Private sites". Switched on, her Edge becomes a normal window with your sync, extensions and passwords (after you import them in Edge's own Settings); she works only in her own tabs, takes over one only when you say "take over this tab", and reads a private site only when you ask her right then.
- **Built (Opus): what each action reaches.** Every kind of change MIA can make is now marked with what it reaches (your records, something on the computer, the system, or someone outside) and whether it can be undone. If it can't, the approval card says so before you press it. Anything reaching the system or outside always asks you: merging a change into MIA's own code used to be allowed inside a grant and now asks every time.
- **Reviewed: the shelf and what's-worth-buying.** Three fixes: things from a banking or health app stay private when used together with other shelf items; a listing that shows several amounts ("was $80, now $45") is no longer read as having one price; dragging words into a text box works as it always did.
- **Built: plans, step by step.** Say "plan my week" (or press Plan My Week on the new Step By Step page under AI Tools) and MIA lines up what's due as a list of steps across your apps: mark this bill paid, tick off that upkeep, and so on. Nothing happens when the plan is made. You do each step yourself, one at a time (she asks first), or change it or leave it out, and each can be undone. Anything that buys, sends or can't be undone is never a step: she lists it and tells you to do it from its own screen.
- **Built: the start of MIA Forge.** One command now makes a new app that already exists properly: it shows in the sidebar and the Apps page as an empty screen, is registered, has its first test, and MIA describes it as "planned, not built yet". It can't do anything until someone builds it and its record says what it may do. MIA building an app herself from your description comes next and isn't built.
- **Planned (Fable): specialist teams.** Your handoff is saved, and the audit and design it asks for are written (`docs/mia_os/MIA_OS_SPECIALIZED_AGENT_TEAMS.md`). Nothing is built yet. Most of the parts already exist (16 specialists, the council's way of letting models question each other, the record of what's running, the stop, projects, approvals); what's missing is a team record, a shared workspace and a coordinator. The honest limit: MIA's own small model can organise a team but can't do the engineering thinking, so real teams need the cloud models you already use, on your yes. **Six questions wait on you (Q-53 to Q-58).**
- **Built (Opus): what's worth buying.** When MIA finds something that meets one of your projects' needs, the World page's new Opportunities tab says what she'd do (buy when ready, investigate, wait or skip) and why, with each thing she judged it on. She only calls a price low when she's seen enough prices to know. Ask "what's worth buying?". She never buys anything.
- **Built (Opus): your shelf.** A place for things you want to use together later: pick Keep On My Shelf on anything you've selected, drop text, a link or a file onto any MIA page, or say "keep this on my shelf". Each thing stays a week. The Shelf page (under AI Tools) lets you tick several and do one thing with them together, like summarise them or make a mission from them. Only what you send goes on it; MIA doesn't watch what you copy.
- **Built (Fable): the stop.** Say "stop" and MIA stops talking and ends the skill or browser task she's doing with you (a held purchase or send is let go, never pressed). Say "stop everything" (or "stop everything until tonight") and she also stops everything she does on her own: background work waits, her messages are held (urgent ones still come) and she starts nothing herself, until you say "carry on". There's a Stop button on every page (sidebar on the PC, bottom bar on the phone) and a banner with Carry On while it's on. Nothing is undone by stopping, and alarms, reminders you set, backups and the greenhouse are never touched. Not yet: if she's in the middle of writing an answer, that answer finishes first (her voice stops at once).
- **Reviewed (Fable): the run record, the lasting history, the one browser and action reach** (queue items 24 to 28): four fixes, all tested.
- **Tested: the MIA OS image in a virtual machine.** It installed itself, booted, ran MIA as a service, took an update and rolled back to the earlier version with your data untouched. Still to test: that an unsigned image is refused, the session (PoC 3) and the helper (PoC 5).
- **Next on Opus:** Procurement P3, Forge, or World Intelligence W3.


**2026-11-16 (Claude on Opus: the glass look's foundation).**
- **Built:** the five kinds of glass surface (main panels, cards, dialogs and menus, hero panels, buttons and chips) now each have their own settings for see-through, blur, edge, light and shadow, so the coming Aquatic look and the other presets are just numbers. A dialog can never be made too see-through to read. Status chips keep their meaning colours. The current look is unchanged.
- **Built (A3):** the look is now three separate choices: the theme, the colours (six schemes, or the theme's own) and the layout (compact or comfortable, a full sidebar or icons only), plus how much glass to draw. Changing one never changes the others; say "make the colours violet" or "compact layout". Every pairing is checked for readable text.
- **Built (A4):** the six glass looks: Aquatic (now the default, from his picture), Nebula, Evergreen, Aurelia, Glacial and Eclipse, each with a thin glow around the window like the picture. Gold is allowed as an accent (his answer); rewards are Borderlands legendary orange now (his choice). Muse will refine the values.
- **Built (A5):** the Appearance page: every theme as a small rendered preview, the colour schemes as swatches, spacing, the sidebar, how much glass and reduced transparency. Pointing at a theme shows it on the whole page; choosing saves it. The same choices are in Settings and by voice. MIA's orb now shows what she's really doing: thinking while a model answers, working while an action runs, the council, a message arriving, a warning, a success, and listening while your microphone is on.
- **Built (A6, first half):** every page's colours now come from the theme (one exception: the glasses page keeps its own small set). Pages look the same as before; the Print button on the Label page is now the theme's green.
- **Built (A6, second half; Zac approved the colours):** each app has its own colour for its own data and a faint header glow: Workout rose, Kitchen soft cream gold, Finance indigo, Estate and the homestead olive, Skills plum, Workshop steel. None is orange, amber, red or green, so none can be mistaken for a reward, "needs you", an error or done. Muse may refine the shades.
- **Built (A7, first part):** a theme from a picture: on the Appearance page press From a Picture and choose a photo (or one of MIA's paintings), or say "a theme from my ocean painting". Its colours are read from the picture; an orange or green in it never becomes the accent (those mean a reward or done), it lights the room instead, and she says so. Also "make it darker", "warmer", "cooler", "calmer", "more contrast" for the theme you're using; undo takes any of it back.
- **Built (A7, ambient motion):** an optional slow drift of your colours' glow behind every page (Appearance › Background, Settings, or "moving background"). It's off unless you choose it, and holds still on battery, with reduced motion or light glass, when the page is hidden, and while MIA eases off for a busy computer.
- **Next:** the appearance plan is built as far as this prompt goes (the Plasma scheme and spatial rooms belong to later prompts); the Fable session for prompt 23's review and Prompt 05.

**2026-11-15, latest (Zac's answers).**
- **Approved:** what MIA OS is, how requirements are judged, the first MIA OS's scope, the autonomy levels; the two-person requirements set aside; Aquatic as the default look, built from his reference picture; Claude builds the look's machinery and Muse refines it.
- **Decided:** what "stop" and "stop everything" do (`docs/mia_os/MIA_OS_AUTONOMY_AND_TRUST_REQUIREMENTS.md` §4), with Zac's change: MIA may adjust the greenhouse's controllers (asked first unless he grants it, the node's safety limits always holding), and a stop never touches the greenhouse (DEC-0185).
- **Next:** a Fable session for prompt 23's review and Prompt 05; the glass look's phase A2 on Opus.

**2026-11-15, latest (Claude on Opus: the glass look, planned).**
- **Planning only.** Zac's new handoff makes glass MIA OS's look: frosted panels over atmospheric backgrounds, six starting presets (Aquatic, Nebula, Evergreen, Aurelia, Glacial, Eclipse), with the environment, the colours and the layout each chosen separately. Most of the machinery exists already (themes as data, the Theme Studio, a glass material, contrast checks); the plan adds five kinds of glass surface, splits a theme into three choices, and drives MIA's orb from what she's really doing.
- **Waiting on Zac:** which preset is the default (Q-37), Muse's part (Q-38), and the reference image, which didn't come through (Q-39).

**2026-11-15, latest (Claude on Opus: MIA OS Prompt 04, the requirements).**
- **Planning only.** What MIA OS is, written down once: a personal, AI-native environment on a standard Linux image, one node of a MIA that also lives on the phone and glasses. 194 requirements, each saying how important it is, when it's needed, whether it already exists in the code, how it will be checked and which later prompt owns it. About half already exist. The first MIA OS is defined (her session by default, an ordinary desktop beside it, local models only, nothing of his data lost in the move).
- **Measured on his PC:** the small model answers in 0.3 s once loaded, the 14B in 0.9 s, the 32B in 3.4 s.
- **Waiting on Zac:** Q-32 to Q-36, then the go for Prompt 05. Prompt 23's review is the next Fable session's.

**2026-11-15, latest (Claude on Opus: each app's health, and Zac's prompt 23 saved).**
- **Built:** every app now shows whether it's working. On the Apps page (Manage apps), an app that isn't gets a chip (Failing, Needs attention, Missing something it needs) with the reason underneath: a background job that keeps failing, something of it that broke this week and isn't fixed, or a data file that had to start over. Ask "is the Greenhouse app working?" and she says the same.
- **Saved:** Zac's prompt 23 (Universal Intelligence: clipboard, drag-and-drop, Ask MIA everywhere, recall, context, explain-my-screen, teach by demonstration, workspaces, the knowledge graph). Its own instructions put Fable's architectural review first; nothing is built from it yet.

**2026-11-15, late night (Claude on Fable: the review, and the start of permissions).**
- **Reviewed:** everything Opus built since the gate's learned pace (13 items). Six things fixed, each with a test: "not for me" on a find now slows finds down instead of speeding them up; a pump and a fan that both say 120VAC are no longer "the same model"; links from feeds and searches can only ever be ordinary web links; MIA's own watches look for the meaningful words of a goal's name; the Apps page's check no longer rebuilds her whole tool list each time (it would have failed on the phone); zero and negative amounts are refused.
- **Built, changing nothing she does yet:** every one of her 423 tools and 474 actions now carries a tier: reads, drafts, changes to your own records, and the ones that need your yes every time (paying, sending, deleting). A test fails on a new one without a tier. The check that uses them runs in watching-only mode.
- **Zac said yes (DEC-0156), so the check is on.** When the initiative is MIA's own: reading and drafting just happen; a change to your records only where she's earned it (a skill you taught her that ran cleanly twice with you watching, or a workflow you published); paying, buying, sending, publishing, deleting and sharing need your yes every time. Apps › Manage apps lists what she may do on her own, each with a Take back button; "what can you do on your own?" says the same. Nothing she reads or says can give her a grant.

**2026-11-15, night, latest (Claude: the app list comes from the apps' own records).**
- **Built:** the sidebar, the Apps page and everything else that lists MIA's apps now read each app's record instead of a list in the code. Nothing looks different; adding an app is now writing its record. The phone app picks this up the next time it's rebuilt.
- **Next:** M5 (each app's health on the Apps page) is Opus's.

**2026-11-15, night, later (Claude: MIA knows her own apps).**
- **Built:** ask MIA "what apps do I have?", "what can Greenhouse do?", "which app can watch for deals?" or "is anything wrong with my apps?" and she answers from each app's record, not a guess. The Apps page (Manage apps) shows the same check. Where two apps' tools look alike she says so as a suggestion, not a fault.

**2026-11-15, night (Claude: MIA's app registry, first step).**
- **Built:** every one of MIA's 56 apps now has one record of its parts (`apps/<id>/manifest.json`), plus one for MIA herself. A registry reads them and a test checks that every tool, action, store and background job in the code belongs to exactly one app. Nothing works differently yet; it's the ground the next steps stand on.

**2026-11-15, evening, later (Claude: Zac's review of Prompt 03, and his app-ecosystem handoff planned).**
- **Approved:** MIA owns her own app ecosystem: every one of her apps gets one record of its parts (a manifest), and a registry in her runtime knows them all, what each can do, what it needs and whether it's healthy. Outside code runs only in a sandbox. MIA ships as part of the OS itself; her apps are hers, never Flatpaks; ordinary Linux apps (Firefox, Blender...) come as Flatpaks. No app store.
- **Planned, not built:** the registry, the manifests for all 56 apps, MIA Forge (building new apps in the lab), and the move to one folder per app later, one at a time. Zac approved the manifest's format (Q-30).

**2026-11-15, evening (Claude: MIA OS Prompt 03, the application framework).**
- **Planning only.** MIA already works as one intelligence with many screens: what she does is a capability (a tool and an action), and an app is a set of screens over those. The plan keeps that, gives each app one record of its parts, lets outside code run only in a sandbox, and installs ordinary Linux apps as Flatpaks. No app store.
- **Waiting on Zac:** three yes/no questions (Q-27 to Q-29) and the go-ahead for Prompt 04.

**2026-11-15, later (Claude: prices and real comparisons).**
- **MIA compares products by their real specs:** a pump that moves 400 gallons an hour isn't "the same" as one that moves 800, whatever the title says. She calls each offer identical, equivalent, similar or not suitable for a need, and says why.
- **She remembers prices** you give her or record on the Needs tab, store by store, and only calls a price good once she's seen it at least three times. A "was" price higher than anything she's seen is called out.
- **Total cost** lists price, shipping, tax and the trip, and says which parts she doesn't know yet. Tell her your truck's miles per gallon and the fuel price and she'll count trips.

**2026-11-15, late (Claude: what each project needs).**
- **Projects have needs lists:** start a project from a plan and its materials are listed with the plan's quantities; anything in the workshop or inventory is marked off. Add your own ("the greenhouse needs four fans, used, under $40"), tick them off, or ask "what do I still need for the greenhouse?". On the World page's Needs tab.
- **Needs feed World Intelligence:** a find that fits something a project needs ranks first, and MIA watches for each open need herself.
- **Sources are judged:** the World page shows how each source is doing, suggests muting one you keep setting aside, and you can mute or unmute any.

**2026-11-15, night (Claude: World Intelligence knows what matters to you).**
- **Finds are ranked by your own records:** a find that fits your goals, projects, missions, the homestead plan's next step, what you're learning or what you own comes first, and says which ("fits your project “Greenhouse”").
- **MIA makes watches herself** for each open goal, project and mission, the plan's next step and your equipment. They read public feeds and match on your PC, so nothing about them is sent anywhere. One stops when its project is done; one you stop is never made again.

**2026-11-15, evening (Claude: the Living System adopted; MIA eases off by herself).**
- **Approved:** the Living System doctrine (DEC-0173), and who checks the work: Fable reviews everything built with Opus; Copilot, Claude, ChatGPT and Muse check independently where it fits (DEC-0174).
- **MIA eases off by herself, and says so:** her background extras (World Intelligence, Good News, Night School, the system map...) wait while the PC is busy, offline, on low battery or nearly out of disk, and a job that keeps failing is tried less often until it works. Each time, you get one notice saying why.
- **Three new checks** guard the doctrine: no second identity, nothing she knows depends on which model runs, and every new store says where its facts come from.

**2026-11-15, later still (Claude: the Living System doctrine, answered, nothing built).**
- **Zac's foundational doctrine** (MIA as one Living System) is mostly what MIA already is; the audit shows it characteristic by characteristic, with the files and tests as evidence (`docs/mia_os/MIA_OS_LIVING_SYSTEM.md`).
- **What it adds:** permissions enforced in code (grants), MIA easing off her own background work when the PC is busy or something keeps failing, every fact marked as said, seen, inferred or worked out, and goals ranked across her areas. No new "Living System" app.
- **Waiting on Zac:** adopt it (DEC-0173), whether Codex joins as a checker, and whether MIA may ease off her own work by herself.

**2026-11-15, later on the PC (Claude: the first of World Intelligence, built).**
- **MIA no longer has a fixed limit of 5 messages a day.** She learns how often you want each kind from what you open, mark useful, act on or dismiss. World Intelligence's finds start at four a day.
- **World Intelligence's first phase works:** tell her "watch for greenhouse panels" and she reads 40 checked public feeds (news, releases, research, grants, homestead, energy) every few hours, keeps what matches, and tells you the best, always saying where each came from. The World page (under Learning) shows finds, watches and sources. It's off until you turn it on.
- **Next:** ranking finds by your own projects and goals, watches she makes herself, then listings and store prices.

**2026-11-15, on the PC (Claude: World Intelligence, proposed, nothing built).**
- **Zac's new handoff** asks MIA to watch the outside world (news, releases, marketplaces, research) for what matters to his life, learn website tasks by being shown, and bring up only what's worth it. Kept verbatim as prompt 18.
- **The proposal** (`docs/mia_os/MIA_OS_WORLD_INTELLIGENCE_PROPOSAL.md`, DEC-0170): most pieces exist already; what's new is a standing watch, one store of finds with where each fact came from, and a relevance score worked out in code from his projects, goals, equipment, budget and the homestead plan's next steps.
- **Zac's answers (DEC-0171):** no fixed limit on the messages she starts herself (she learns his pace from what he does with them); she makes watches herself from his projects and plans; Marketplace, Craigslist and eBay are read by skills he shows her; about four finds a day. The starting sources were checked from the PC.
- **Approved (DEC-0170).** Within 360 miles of home; the keys skipped for now; auctions, home stores, import marketplaces and grocery stores added; every find names its source.
- **Procurement proposed (DEC-0172):** what each project needs worked out from its plan, what he owns marked off, products compared by their real specifications, prices remembered so a "sale" can be checked, and a buying plan per project. Waiting on Zac (Q-21 to Q-23). The Pi is skipped for now.

**2026-11-15, on the PC (Claude: sealed files on Linux, the blocker for the dual boot).**
- **Built: MIA's sealed files can open on Linux.** There the key to them is kept by the system for your account on that machine, using its TPM security chip where it has one (the PC does; the Pi doesn't). Nothing is typed at start, as on Windows.
- **Your PC's files open on Fedora once you enter the recovery key there** (`python -m tools.data_key restore`; it asks for the key without showing it). Windows keeps opening them as before: one key file serves both.
- **A MIA with no window refuses to start over sealed files she can't open**, and says to enter the recovery key, instead of starting those parts empty.
- **Not yet run on a real Linux machine** (this PC has none): the first run on Fedora or the Pi checks it. Tests stand in for the system's part.
- **Waiting on Zac:** save the recovery key (WAITING_ON), and approve DEC-0169 (the system keeps the key, against typing a passphrase at every start).
- **Next:** the phone on the full MIA, the window attaching to a running MIA, then the PC and Pi images.

**2026-11-15, MIA OS now (Claude; Zac's decisions DEC-0155 and DEC-0168).**
- **MIA OS is the objective**: the PC (dual boot, Fedora) and a Raspberry Pi 5 with the AI HAT+ (Raspberry Pi OS), the start of the Zeta Astralis. New features go only into the engine and the web screens.
- **The runtime extraction has begun.** MIA's background jobs (alarms, reminders, the daily checks, backups, the inbox) no longer live inside the desktop window's code: they're in `core/background_jobs.py` on a plain scheduler, with no Qt. On the PC nothing looks different yet.
- **MIA now runs with no window at all**: `python -m core.runtime` starts the whole of her (every service, all 401 tools, her schedule, the phone's server). The desktop app builds her through the same code. A Linux service file and installer are written (`deploy/install_runtime.sh`); they haven't been run on a real machine yet.
- **Her data can now live outside the code**: one setting (`MIA_HOME`) that every store follows. On the PC nothing moved. `python -m tools.move_home` copies a MIA to a new folder, checks every file and leaves the old one alone.
- **Found:** files sealed on Windows couldn't be opened on Linux (the key is tied to the Windows account). Built since: see above.

**2026-11-15, latest (Claude: the Universal Action Layer's first phase, and taught skills).**
- **Taught skills, phase 1, is built** (DEC-0123; AI Tools › Taught Skills, by voice, and a glasses card):
  - teach by showing ("watch me: the Friday reset", do it with her, "that's it") or by writing the steps;
  - a skill is made only of things she can already do: her tools, action kinds, a question, a task of yours, a sentence;
  - she practises with you: every change asks first until two clean runs, then it's learned;
  - paying, buying, sending, publishing and deleting ask every time, learned or not;
  - a failed run, or changing the steps, sends it back to practising.
  - Not yet: schedules and events, browser and phone steps, running on its own.
- **Research This** and **Verify These Claims** on any selection, once you turn on Settings › "Let selections search the web": a few words go to your own search engine, never the selection. Verify only calls a claim supported or contradicted with a named source.
- **Build A Skill For MIA** on any selection drafts steps from her own tools and offers to teach them, or to build what's missing in the lab; **Learn This Myself** drafts a learning path. Both wait for a yes.
- **Explain, Summarise, Translate, Explain This Code, Pull Out Tasks and Draft An Email** now work on any selection (U3, first part), with MIA's own model; they only show an answer and never change anything.
- **On the phone, "MIA" is in every app's text-selection menu** (U2): a card opens over the app with what she can do with the text. A selection from a banking, health or password app never goes online.
- **The Universal Action Layer, phase U1, is built** (DEC-0165): select text on any MIA page (or paste it into Ctrl+K) and pick what to do with it. Five actions work; the rest are listed as planned.


**2026-11-15, later (Claude: Zac's answers, Prompt 02, Smart Closet).**
- **Smart Closet is built** (DEC-0162; Home › Personal Tools, by voice, and a glasses card):
  - clothes and outfits, with ratings;
  - today's picks worked out in code from the weather, the day and what has rested;
  - pieces shown side by side;
  - insights.
- **The old Companion app (`android/`) is retired** (DEC-0160). The phone app's signing key comes from repository secrets once Zac adds them.
- **The Life Enrichment Protocol** spec is in `docs/specs/` with personal details left out (DEC-0161). MIA tells who's talking (DEC-0163). "Send to MIA" on any selection is proposed (DEC-0164).
- **MIA OS Prompt 02 is done** and waits for Zac's review.

**2026-11-15, latest (Claude: MIA OS planning).**
- Zac's MIA OS prompt library (the Master Directive, Prompts 01–17 and a supplement) is kept verbatim in `docs/mia_os/prompts/`.
- **Prompt 01, the audit of what MIA is today, is done.** It waits for Zac's review before Prompt 02. Start at `docs/mia_os/MIA_OS_MASTER_PLAN.md`.
- The full suite on Linux: 6,284 passed and 8 failed; 6 of the 8 are test-isolation or environment problems, the other 2 not yet isolated.
- Nothing in the app changed.

**2026-11-11, latest (Claude: the rest of the eight).**
- **The Dashboard** has Today and Your Week tabs, the weather (once you name your town), the mission in play, and Agent Activity.
- **Finances › Businesses** shows each business at a glance, each with its own dashboard and its own orders and quotes.
- **Upkeep** due this week becomes a mission on its asset; finishing either finishes both.
- **Trade Master** is in Home › Learning.

**2026-11-11, later (Claude: the eight destinations, built).** MIA now opens on the Dashboard, and her sidebar is Zac's eight: Dashboard, Home, Garage, Finances, Health and Fitness, AI Tools, Missions, Settings. Home opens to Kitchen, Smart Devices, Homestead, Recreation, Personal Tools and Learning. Every app has one home. Old links still land. "Open the homestead" works by voice. The Nexus is now Living Worlds' screen, a portal for each story, reached from Living Worlds in Recreation. The glasses have three screens: the orb, the menu of the eight, and the Nexus. Still to come: the Dashboard's Your Week, Agent Activity and weather; upkeep as scheduled missions; a dashboard for each business.

**2026-11-11 (Claude: the eight destinations, planned).** Zac decided how MIA is organized (DEC-0153): eight destinations, each feature with one owner, and the Nexus only for Living Worlds; on the glasses, the orb, the menu and the Nexus. `docs/NAVIGATION_ARCHITECTURE.md` maps every app and page to its new owner and plans the move. Nothing has moved yet: it waits for his review.

**2026-11-10, night (Claude: how she talks, music, and two plans).** Asked about herself (an app, a decision, how she works with the glasses) MIA now answers from her own records with where each line came from, not from a help page that shared a word; a chat can be copied, exported and summarised. A song keeps playing while you move between apps and with Music closed, with a small bar on every page (in the desktop window MIA plays it, in the phone app the phone does). Good News Radio is a real page: the station, the stories, follow one. The Browser page says how to teach her a task. The PC's flashing window is fixed and guarded by a test. Two documents wait for Zac, with nothing built from them: a plan for talking with her like a phone call (`docs/CONVERSATION_MODE_PLAN.md`) and a review of how everything is organized, proposing eight rooms in place of sixteen portals and one page that is MIA herself (`docs/ORGANIZATION_REVIEW.md`). His spec for her organizing herself is saved for later (`docs/specs/SELF_ORGANIZATION.md`). Untried by hand: music on the real phone and in the real window.

**2026-11-10, evening (Claude: tier 2 and 3).** Replies no longer freeze the phone and pages (the lock is let go while the model thinks); one store lock shared with the desktop's timers; one MIA per data folder; web pages keep late changes, don't redraw over typing, and show loading, offline and failed states; every page opened in CI; a scripted-model turn harness; the phone's libraries pinned and tested in CI; thread errors logged. CI green. The rest of tier 2 waits on Zac's decisions.

**2026-11-10, later (Claude: tier 1 of the roadmap).** Nightly automatic backups and a restore applied at the next start; the writer's shrink copy and replace retry; linked phones unlinked from the PC; the Assistant's tool gate (offered tools only, nothing changed straight after outside text); sync merges an edit made during the exchange; the test run clean here and in a fresh checkout, with CI annotating its failures; the Windows CI is green again (`a1c334ba`). Tier 2 (lock split, one engine builder) waits for Zac.

**2026-11-10 (Claude, engine session: the system-wide audit, discovery only, no code changed).** The whole system was mapped and re-checked: what works, what is partial, duplicated or fragile, and what the documents say that the code doesn't. The findings, a five-tier roadmap (each item with what exists, its limit, the proposal, risks, tests and order) and a list of changes not to make are on Zac's PC in `audit/`, out of git because this repository is public. **All of it waits on Zac's review**; eight decisions are his, the first being whether the repository stays public. Known now and not yet fixed: the test run passes but its guard reports two tests writing into the real `data/`, and the Windows CI has been red since 2026-11-07.

**2026-11-09 (Claude, engine session, Zac away, committed once Zac allowed commits, then merged with the design session's run below: where both built the same thing, a property's sale and the Dungeon's tips and differentials, the design session's version was kept, and MIA's voice tool for a sale now runs its `property.sell`).** The greenhouse's whole setup is one sequence: "let's set up the greenhouse" then "what's next?" gives the step, the device, what you need and what to say, eleven steps from the build to stocking fish, and the node's email password goes from your password vault to the Pi without anyone typing or seeing it. The live link is in: "show me the greenhouse live" opens the node's own dashboard and digital twin on any device at home, and "how's the greenhouse?" reads it fresh. **New, waiting on your yes (DEC-0151, built under your /goal):** MIA knows what she runs on: "what breaks if Ollama stops?", "what does bank sync need?", "what do you run on?" are answered from code (core/service_map.py). **Trade Master is written through six tiers (99 jobs and diagnoses)**: all of home building in order, the everyday jobs and breakdowns, the plans shelf's builds, and the land and its water (a French drain, a well shocked, septic care, an electric fence), with the hoop-house and cold-room calculators. What's Next gets spring right (a raised bed in its window, a compost bin otherwise). "What tools do I need for this job?" answers from code mid-job. Three partial apps are whole: **Real Estate records a sale** (what it came to, the gain as an estimate), **The Dungeon counts tips and shift differentials**, and **the Workshop compares cups to pounds** for materials on a sourced density table. A password or sign-in email changed at the desktop now reaches the security log (a changed email alerts you); a set-aside mission is kept in the history; seven swallowed errors now log; the desktop's 18 duplicated tool handlers now share headless Core's one body; the greenhouse's systems and critical alerts are in the life state's areas, with directions, workplaces, worlds and questlines; and the creative, game and fitness stores; twelve more kinds of thing can be linked, from a class subject to a build plan or a note. A tool's business use shows on its page (Log Use), the Chronicle has a Kept tab for your moments, and prestige and rewards reach your history; the self-audit finds no unconnected store or unheard event left, and every voice tool that runs an action checks it first as its screen does. The self-audit's nesting count is fixed (an elif is no deeper than its if). The greenhouse setup and Trade Master jobs are missions, not Today items, and **Projects and Missions are connected (DEC-0152, Zac's handoff)**: a project lists its missions and derived progress, a mission links back and shows the step it's on; Zac's concept for both screens is with Muse (H-0101). Full suite 6,121 passed.

**2026-11-09 early morning (Claude, design session, unattended under Zac's goal: every screen built out on the
glasses, the PC and the phone).** An audit of every screen found what had no screen and built it: **Trade Master**
(the jobs and diagnoses by trade, one opened whole, and the step-by-step walkthrough with Checked, Next, Back and Stop;
on the glasses, the Workshop card's "The Job"), **How Your Good Runs Go** on the Operating Journal (Natural Momentum's
counts, never a score), **Waiting for the Internet** on Notifications, and **Tracks** (your GPX walks, rides and
drives with their shapes and numbers; on the glasses' Maps card too). MIA can now **look things up online**, say
**what isn't working**, and find **past conversations** by voice. The Dungeon counts **shift differentials and tips**,
and Real Estate tracks **selling a property** (listed, then sold, with what it came to as an estimate). Every one of
the 99 web pages passes on desktop and phone. Later the same run: Home's **Hear It** says the day aloud in MIA's voice,
and the glasses gained **Practice** on the Classroom card (each learning path's next step and a chord's shape to read
while you play), **Tracks** on the Maps card, and **starting a Trade Master job** right from the Workshop card. Then
**Sensors**: any probe or Pi on the home network can send its readings to the Lab, Power or the Greenhouse with its
own key (shown once, able to do nothing else), and the Character card's portrait became **a crest MIA paints** from
your two strongest stats when you ask. Last, Passwords fill other apps and sites on the phone ("Fill from MIA",
only the login you pick). No app is listed as partial any more.

**2026-11-08 overnight (Claude, design session, Zac asleep): screens for everything decided.** The engine session's
new pieces each got their screen, actions and voice tools: **My Directions** (your values in your words, today's seed,
one thing within reach), **How MIA Answers** and, now and then in Talk, **the same answer two ways** to pick from (the
model rephrases her own reply; code checks no number changed; never in a private conversation), **Living Worlds**
(your worlds, campaigns, character and quests, and now **playing**: "What do you do?" with MIA as Dungeon Master and
the story so far), **About MIA**, and **Connections** with "don't bring that up" and what she found first. The web also gained **Trail Maps**, the chat's **History**, the Theme Studio's **Mix Two**
and **chimes per theme**, the **glasses taking your theme's accent**, the Greenhouse's **What's Next** in the canvas
look, **compound maintenance triggers** on the task form ("50 hours or a year"), and, in the Spatial look, **every
area as a room of its apps** round MIA's orb. The Nexus shows Muse's second batch of portal pictures (the flat Nexus
too), keeps the chosen portal's light off its picture, and lowers its resolution on a slow machine. The canvas's Built
page has a "New Overnight" row. Later the same morning: **Portal Pictures** (your own painting in any Nexus portal,
painted for it on the PC or chosen from yours; the Nexus card links to it). Two stale tests fixed; every test helper is
documented except the budget and Plaid files (waiting on the PC's Plaid work); all 96 pages pass the demo sweep on
desktop and phone. In the afternoon each engine piece got its screen as it landed: What's Next's whole path and
checks, About MIA's app health, Diagnostics' repository check, the development board's disagreements and evolution
timeline, and **Look It Up Online** (searches through your own SearXNG once it's running). See `docs/NEXT_SESSION.md`.

**2026-11-08 evening (Claude, engine session, with Zac): MIA Homestead merged in, and the greenhouse handed to MIA
(DEC-0145, DEC-0150, approved).** The homestead node is now `homestead/` in MIA's repository (merged and verified
locally: MIA's suite unchanged, the node's scenarios as before; **the push waits for Zac**). MIA walks the pilot's
build as three jobs (build the system, install the controls, commission and cycle). "Take over the greenhouse" has her
read the node every few minutes from its read-only export server on your own network: every sensor a monitor,
critical alerts right away, readings into the grow lab, a status line, and she knows the node's technology from its
own documents. She can flash the safety MCU over USB, prepare the Pi (an SSH key, preloaded configs, the Imager
steps) and push the node to it, each on your yes. The node and its safety MCU still do all the controlling.

**2026-11-08 evening (Claude, engine session, with Zac): Trade Master (DEC-0149, approved).** Say "walk me through
building the coop" and MIA takes you through it step by step: each step with why and what to watch for, hold points
she won't go past until you say "checked", and stop rules in code ("I smell gas", "the tester beeps", "I'm bleeding")
that end it at once with what to do instead. "Make it a mission" turns its phases into a mission that counts as you
go. The first builds, in your order: a hoop-house greenhouse, the chicken coop, a workshop on a slab, a cold room; and
the first diagnosis, a toilet that keeps running. Every job is held to a written standard in code (a test fails on one
that falls short) and marked drafted until a person confirms it. A Carpentry apprentice program (three stages,
safety first), a specialist for each trade, and a loop that names the next job to write each week, through all of
home building.

**2026-11-08 evening (Claude, engine session, with Zac): "I did X" and Natural Momentum (DEC-0148, approved).**
Say what you did ("I just put away the dishes and started a load of laundry") and MIA keeps it in your history,
counts it toward a routine it names (undoable), and offers once to tick off a matching task or mission step, or to
make something you keep doing a routine. She learns your runs of getting things done (what starts them, when, after
a full night or not) as counts, offers one easy start in your usual hour and tomorrow's prep before a work day, and
holds her non-urgent messages while you're in the middle of getting things done. Nothing for Faith beyond what
already exists (DEC-0119).

**2026-11-08, 09:42 to evening (Claude, engine session, Zac asleep: "work on everything decided"): smarter next
steps, and MIA watching her own development.** Core logic only; the design session built the screens as each piece
landed. **What's Next got deep** (DEC-0144): the homestead advisor looks down each goal's whole path, weighs value
against money and hours (an unknown budget never makes an $800 build look cheap), checks readiness, and builds before
it sells: toilet-roll cups and a scrap shelf before seedling sales, a coop before hens, a canning setup and a first batch
before preserves, the state's cottage-food rules checked only once there's something to sell, a level, drained site
before a greenhouse; a payoff months away is worth less than one now, so summer says preserve, winter says build the
seed shelf. What you already have is never suggested again, and with only jars or eggs to sell it says to check the
rules before building a stand. Its budget comes from your own Building Materials and Tools targets. **MIA inspects herself**: her
repository against her docs every week, with findings as tasks (T-0020; 0 today). **One shared development history**
(T-0021): every decision, all 1,677 commits, the Fix-It Log's issues and the lab's experiments, searchable beside the
council chat and in every agent's briefing. **Disagreements resolved, never dropped** (T-0022): agents can object to a
decision or a design, the author answers, and a disagreement still standing after that goes to you. **The Development
Evolution Timeline** (T-0023), month by month since July: 131 decisions, 488 core parts, 225 screens, 37 tools.
**Method traces** (T-0025): the lab keeps which tools each coder used and on what, never what it wrote. **Looking things
up online** (T-0017, DEC-0053): only search words leave the PC, only through your own SearXNG, which is your step at
the PC (`docs/ONLINE_LOOKUP.md`). Also: the Woodworking Studio proposal (DEC-0147, your choices in WAITING_ON),
Ollama woken and retried when it doesn't answer, Living Worlds keeping the story so far, what she knows about herself
in her how-to answers, more stores sealed at rest, including the Fix-It Log. **A security gap closed:** her history
was repeating, in plain text, the names your sealed stores keep (people, places, policies, goals); each new history
line is now sealed as it's written (lines from before today stay plain until you choose a one-time rewrite:
WAITING_ON). What MIA makes, her paintings and the world map now reach your history too, with no details. Suite:
5,868 pass; the one failure is the Plaid work in progress on the PC. See `docs/NEXT_SESSION.md`.

**2026-11-08 (Claude, cloud session, with Zac): MIA knows herself, plays, holds your directions, and inspires the
made life.** A run of engine-side builds, all on master: **self-knowledge (DEC-0142)** — she describes herself from
facts (the system map, her Night School focus, what she's learned about you), never guessed; **Living Worlds Phase 2
(DEC-0134)** — the playable DM turn loop where the model proposes and code validates (dice) and commits, fictional
events only; **standing directions (DEC-0141)** — the values you're steering by (consumer→producer, the café/workshop/
tavern aesthetic, whimsy & tranquility) ride in her every-turn context and lean her suggestions, with a gentle
proactive nudge through the gate; **Night School self-direction (DEC-0100)** — her standing directive is now "build
yourself into a top-tier AI," and she works it each night. Newest: **whimsy seeds (core/whimsy.py)** — those
directions become a concrete daily invitation composed from real facts (the season, the workshop shelf, your own
words): *"sketch the falling leaves out the window, no plan, just the line"*; *"you've got walnut scrap on the shelf —
what wants to be made from it this week?"* The loop-coverage and generated-catalog debt from all of it is closed; the
suite's only failures on master are the design session's two web-frame tests. Your profile holds (plain, to seal under
MIA's own key on restart) your café memories and three directions. See `docs/NEXT_SESSION.md`.


**2026-11-07 (Claude, cloud session, with Zac): every screen in the canvas's look (DEC-0113, approved).** The design canvas (66 artboards across PC, Phone and Glasses) and `docs/design/MIA_DESIGN_STANDARDS.md` are the reference, handed to MIA (H-0092). On branch `claude/design-standards`, every app that has a web page now matches its artboard: Home, Talk, the sidebar, Workout (today, live set, rest, done), Kitchen and cook mode (`core/cooking_session.py`), Missions, Freedom, Skills, Money (net worth line: `core/net_worth_history.py`), Garage and the asset page, the Dungeon, Compliance, Insurance, Real Estate, Workshop, Orders, Inbox, Calendar, Journal, People, Classroom, Guitar and every learning path, Memory Vault, Operating Journal, Play, Observations, Expeditions, Maps (route card), Navigation, World Map, Knowledge, Music, Files, Passwords, Good News Radio, Look, Settings, Profile (no household: DEC-0119), Fix-It and Diagnostics. Each choice a screen shows (a status word, the next step, where a filing goes, which course to continue) is made in core and tested; the web only draws (`web/ui.css` holds the shared pieces). Then, overnight: **every app has a web page** except Diagnostics (an owner page) and Settings: Power, the Toolbox (Ohm's law, unit converter, board feet, concrete, worked out in core as you type; alarms), the Lab (series, a chart, readings) and the Field Kit (devices, hash and subnet checks, scripts to read; acting on the computer stays on the PC). The glasses' Home shows her state and the one line that matters now (amber when something needs you), with a hero for the live workout and a Cooking Now panel. Recipes scale to any number of servings in kitchen fractions; Workout's Progress has week-by-week bars; Maps fills the page with floating controls. Later in the night: Household (add, pause and resume routines, on the page and by voice), Chickens, the Greenhouse (a Today tab with each planting's honest stage), Character, Reward Shop, Kept, Memories, Security, the Sunday Check-in, the Chronicle, Apps and Sign In were brought to their artboards too; only Party is left (it's built around other people, so DEC-0119 leaves it as is). `tools/cloud_tests.py` lets the Qt-importing checks run in the cloud. New pages: Recent Changes (undo history with Undo) and Notifications (with why each was sent), both from Settings; Diagnostics gained This PC and Recent Problems from MIA's log; Navigation can edit a waypoint; a rental shows its depreciation. New voice tools: board feet, concrete, alarms on or off, delete a Lab reading. Everything is merged to master; the full suite has no new failures (the ones left need PySide6, fastapi or libzim, missing in the cloud). See `docs/NEXT_SESSION.md` "Canvas build".

**2026-11-08 (Claude, early morning): the Nexus is a room.** After Zac's concept images, the Nexus (`nexus.html`, the first screen) is drawn as a real-time 3D scene (`web/nexus3d.js`, WebGL 2, nothing to download): MIA's orb with orbits on a ringed platform, the areas' portals on an oval ring behind her, each burning in its colour, a glossy reflecting floor, drifting light, bloom. Drag, swipe, the arrows or a click turn it; the chosen portal's card has Enter, which flies through the portal into the area. The flat Nexus remains under reduced motion and without WebGL 2. Muse is asked for the sixteen portal pictures (H-0096); until then each portal shows its icon. The glasses got the Nexus as a flat ring of area names. Going through the Garage lands in its own 3D room (bays round MIA). Then DEC-0135: each person picks their look in Settings or by voice: Spatial (the Nexus and rooms) or Cards (the Dashboard and cards, the phone app's design); by device is the default, spatial on the computer and cards on the phone. Then DEC-0136: themes on top of both looks, as data (core/themes.py): Stark, Y2K Cyber, Cyberpunk and Glass, each changing colours, type, panel materials and the 3D room's light, never what a colour means; picked in Settings or by voice. Plan and Theme Studio steps: docs/design/EXPERIENCES_AND_THEMES.md. Y2K has a graffiti wall (Zac's yes). The Theme Studio (studio.html, under Settings and Diagnostics) lets you start from any theme, tweak colours, corners, font, material and the room's light with a live preview, and save your own (approved and undoable; refuses warning-coloured accents and unreadable text); by voice too. It also exports and imports themes as files, and MIA designs one from a description ("a rainy Tokyo night"), in the Studio or by voice. Area hues stay as DEC-0130 set them (Zac: go with the recommendation). Muse's first four portal pictures are in. Then DEC-0140: MIA paints. On the PC's own graphics card through ComfyUI (setup: docs/ART_ENGINE.md, not installed yet), she paints from a description and keeps each picture in the person's folder; a painting can be a theme's backdrop, behind every page and on the 3D room's far wall. "Paint me a fantasy castle village for my background" puts it up when it's done (undoable); the Theme Studio paints, picks and sets its strength.

**2026-11-07 (overnight, continued): gaps closed on every device.** The MIA Core Screens canvas has a Built page with a screenshot of every finished screen beside the designs. Classroom lessons keep notes on the page and by voice; Money shows which business each charge was for and asks about bank charges waiting, with MIA's guess; a trip has a route of saved waypoints, "Arrived" at each stop and the legs walked (also by voice and on the glasses); the glasses' app tiles show net worth, what MIA noticed and captures waiting; a plan in the Library opens to its own page at your size with what to buy; the Toolbox keeps the inventory on the web. Later still: My Why (your reasons as a chain, from Profile) and Projects (your builds with budget, spending and tasks, from the Workshop) are new pages; Classroom has its textbooks and each lesson's skill; Workshop products can be listed for sale; receipts show their items; trips keep a log with the weather; Memories draws where each trip went; Settings offers starter sets. Each new action has its voice tool too (DEC-0125). Settings also has MIA's voice and backups for the PC's owner; every app's glasses card now opens to a panel; and subscriptions get a "still using it?" mark, with MIA asking quietly about ones nobody has confirmed in three months. Last of the night: Skills can show the whole tree with its lines; Knowledge articles show their pictures; and the old Toolbox's last two tools reached the web: MIA's mission ideas (Suggest One, Accept, Set Aside) on Missions, and MIA Lite's field recordings (Keep It, Leave It Out) on the Journal, each by voice too. What's left on the web checklist waits on something: glyphs to download for map names in other alphabets, sensors to connect for the Lab, and Home's spoken briefing, which stays a voice thing on purpose.

**2026-11-07 (late night): MIA on the desktop is the web.** The desktop window now opens on MIA's web screens, edge to edge, instead of the older Qt screens with the web tucked into "Home (preview)"; the classic screens are a shortcut away, and the PC-only tools open from the Apps page. Her browser now types and searches only Zac's own words (DEC-0122), and one engine for teaching her anything is proposed (DEC-0123).

**2026-11-07 (night): the phone keeps your place.** The phone app is just "MIA" now, with no test header, and it opens where you left it: the same page, scrolled where you were, with Talk still open and what you'd typed.

**2026-11-07 (night): receipts that do things (DEC-0120).** MIA can read Zac's own mailbox for receipts and orders without touching it, and a receipt now means something: groceries stock the pantry and tick the grocery list, an oil change is marked done on the truck at its mileage, a Lowe's run adds to the workshop's materials at the price paid. Emailed receipts file themselves (DEC-0121); each filing remembers exactly what it changed, so Undo, on the Inbox screen or by voice, takes back just that, even days later.

**2026-11-07 (late): more projects and a design brief.** The plans shelf grew to fifteen built-in plans (a chicken coop and run, shelving, a bookshelf, a lean-to, a compost bin, a cold frame, a picnic table, a firewood rack, deck stairs and more), plus a cut list for any project of Zac's own. A brief for Claude Design scopes every screen and flow. DEC-0119: MIA is for Zac alone, never for children.

**2026-11-07 (evening): humor and plans (DEC-0118).** MIA is funny now and then, on light turns and by surprise, never on heavy ones, and each person turns it up or down by asking ("be funnier", "no jokes for now"). Her Library has a plans shelf: built-in plans for a raised bed, shed, deck, fence, slab and workbench whose material and cut lists are worked out in code for any size, plans the household keeps, and plan files saved into `reference_library/plans/`; she says what's left to buy against the workshop's materials, points to free public-domain plans, and starts a project from a plan. The suite: 5,150+ passing.

**2026-11-07 (afternoon): MIA has her own browser (DEC-0117).** Edge in a profile of her own (none of Zac's sign-ins). She reads, searches and follows links by herself. Anything that commits waits for a person's OK with a screenshot, and she never types passwords or card numbers. You teach her a task by doing it once in her window; she practises it, waiting at each commit, until two clean runs make it learned. Also: MIA is for Zac and his household (DEC-0115), and tests named as sentences count as documented (DEC-0116). See `docs/BROWSER.md`.

**2026-11-07, Claude on the PC, with Zac.** MIA learns to build and know herself. **Documentation (DEC-0104)** is worked down file by file (5,700+ of 13,500 definitions; `python -m tools.docs next`), and **Claude writes her Knowledge Vault entries for what it builds (DEC-0105**, K-0038 to K-0054). `get_mia_docs` and the council now answer from her code's docstrings and the vault, not only `docs/`. **Her own models (DEC-0106)**: a model forge (`core/model_forge.py`) made her first, a tool router trained on her tools' own words (80% first pick, 95% top five on requests it never saw), running in the shadow on every traced turn; each model is assigned to the issue it serves, from a playbook of five kinds. **Her curriculum (DEC-0107)**: ten computing tracks (engineering to pen testing on herself only), one Night School lesson a night. **She audits herself weekly (DEC-0108)**: her code (187 places to look), her interconnections, and an evolving best-practices series (`docs/practices/`); acting on the first audit, 34 stores joined her history (`life_events.on_change`), 20 link kinds were added, and the life state gained an `areas` section: 49% to 76% of store connections made. **Specialists (DEC-0109)**: nine knowledge workers (construction, homesteading, radio, strategy, making, outdoors, research, testing, engineering) with sourced workbooks, a study hall in Night School grounded in her offline library when it has packs, and `ask_specialist` by voice. **Later the same day:** documentation that keeps up with the code (DEC-0110, `python -m tools.docs stale` before every commit); **guitar** (DEC-0111: lessons, homework missions, stats, checks she hears from a recording); and **learning paths** (DEC-0112, `core/paths.py`): one loop for every desire, guitar its first program, anything else drafted and started on the person's say-so, and MIA's own curriculum on the same engine. **Then:** the Experience Maturity audit and plan (H-0087/H-0088, DEC-0113 proposed, the round-one brief for ChatGPT ready to share), and learning-path checks passed from a person's own records (workouts, GPS tracks, meals cooked; `paths.SOURCES`, passed by themselves when the records reach the mark). Documentation reached every core, server, tools, modules and gui file (8,369 of 13,814 definitions); tests are next. The desktop's money labels now show the person's currency. **The Highest Self** (Zac with ChatGPT, H-0089; DEC-0114 proposed) is in MIA's personality, measured on the corpus before and after (H-0090), and two feelings that were being answered as data questions now reach the conversation. The suite: 5,237 passing.

**2026-11-06 (morning, Zac asleep), Claude on the PC, continuing the build plan.** Every process now has a
loop or a reason: coverage 229 of 257 (3 still to do, all waiting on the Plaid work; 25 declined with a reason). New
loops: which daily check is dismissed most, recurring missions missed, apps and pages that broke (a desktop
app that breaks on opening is now noted instead of taking the window down), her lab proposals that land,
photos still only on the phone (`vault.coverage`), offers to keep a note turned down. **DEC-0054 is built
(T-0018)**: `core/life_notes.py` spots a promise, a decision, an idea or a goal set aside in what someone says,
offers to keep it after her reply, keeps it only on "keep it", mentions a promise with a day the day before
and on it, and marks it done or forgets it by voice. Seven new question plans (recall, person, patterns,
discussed, returns, time, held back, running costs) take the routing audit to 90 of 112 answered by a plan,
from 70, and the benchmark run with the local model grades 85 of 112 answers clean, from 60 (none flagged,
none worse); a Kept screen (`web/kept.html`) shows the notes. The Chronicles draw with SDXL-Turbo now (0.7 s a
panel, much better than SD-Turbo), and a series' look can hold across panels from a reference picture Zac picks.
Her coder finds a passage whose spacing she got wrong, and a Night School lesson whose first try fails its test
now gets one more with pytest's words (both from the first night's failures). The vault's
photos are described at night by the local vision model, so "find my photos of the creek" works, and
near-duplicates are offered like bursts. Seven more apps work on the web (DEC-0017, `docs/WEB_PARITY.md`):
Diagnostics (the owner's), Knowledge (the offline library), Classroom, Household, Navigation, Observations and
Memories, then Maps (the offline topo tiles with waypoints as pins, checked with real tiles, and, with Zac's OK
for the outside code, vector offline maps of any area: OpenStreetMap cut into `data/maps/`, drawn by MapLibre
from `web/vendor/` with place names; tap the map to add a waypoint), each rendered and
checked in headless Edge; left on the desktop only: the Pi-era tools. The reference library's flaky tests had a second cause, found and fixed: a fresh file's
timestamp can read a few ms ahead of the clock on Windows (1 file in 10). The phone's web view now takes and chooses photos for
Look (it builds; not yet tried on the phone). A rating said out loud ("thumbs
up", "that's a bad answer") works on the glasses (T-0010). A finding for goods that won't make market day.
Fixed: deleting a reference pack failed on Windows now and then (the old flaky test). Running every loop for
real found three things: a test failing on the committed code (a commit subject with "⏸" broke reading git on
Windows: fixed, T-0050), `dev.lab` counting practice proposals (fixed, T-0049), and the phone's bundled
`cryptography`, `starlette` and `fastapi` carrying known advisories with no newer Android wheels (T-0051, a choice
for Zac). Edits on the desktop's Qt screens now count as corrections.

**Documentation for everything (DEC-0104, Zac 2026-11-06: "so that if mia ever needed to redo this entire process
herself, she could").** Every one of the 1,042 files now says what it is; `core/code_atlas.py` counts the rest,
`work/doc_baseline.json` is a ratchet (a file's undocumented count only goes down, a new file arrives fully
documented, `tests/test_documentation.py` holds it), `docs/ATLAS.md` is the generated map and `docs/REBUILD.md` the
rebuild order. `python -m tools.docs next|show|apply` works the backlog: biggest engine files first, each
docstring written from reading the code (claims checked against it), put in place and the ratchet lowered in one
step. Done so far, fully: the 100 biggest engine files, among them `core/application.py`, `actions`, `loops`,
`sync`, `password_vault`, `private_journal`, `personal_data`, `mission_manager`, `the_loop`, `question_plans`,
`voice_manager`, `llm_manager`, `communication_gate`, `notification_manager`, `links`, `phone_server` and every
core file with more than 12 undocumented: 5,082 of 13,517 definitions documented (from 2,713). `core/budget_manager.py` and `plaid_manager.py` wait until Zac's Plaid work is committed.

**2026-11-06 to 07, Claude on the PC, overnight while Zac slept (build plan steps 1 to 17).** Phases A and C
of `docs/BUILD_PLAN.md` are done and most of D is built; the queued tasks T-0040, T-0042, T-0044 and T-0045
are done. Highlights: 60-odd improvement loops and a coverage map (142 of 250 processes watched); Night
School's first full night (one lesson passed); weekly benchmarks graded by code; corrections in every area;
capability gaps; seasons of memory; the Operating Journal; recreation; Good News Radio (on); MGRS, TAK and
GPX; sight on the PC; the council from the phone; the Chronicles' weekly issue; four working web screens;
`cryptography` 50 (three HIGH advisories in 47). What needs Zac is in `docs/WAITING_ON.md`; the plan's state
is at the top of `docs/NEXT_SESSION.md`.

**2026-11-06, Claude on the PC (DEC-0094 to DEC-0101).** Zac's master overview and ideas are filed
(`docs/HANDOFFS/H-0083...`; the Interconnection Architecture arrived cut off after section 3, so the rest is
still needed). `docs/BUILD_PLAN.md` is the checklist; `docs/IMPROVEMENT_LOOPS.md` the map of loops.
Built: the loop registry (`core/loops.py`, 23 loops, daily, the dev window's **Her loops**), **Night
School** (`core/night_school.py`, `docs/NIGHT_SCHOOL.md`: nightly lessons with Claude as a read-only
teacher, graded by tests, one shadow attempt, lessons carried forward, her own choice of study scored
against her teacher's) and **loop coverage** (`core/loop_coverage.py`: 240 processes read from the code,
each covered, declined with a reason, or to do; a test holds new ones to it). Her coder can now write a
new file whole.

**2026-11-03 to 04, Claude on the PC (DEC-0068 to DEC-0093, approved).** Four new layers, all in the
dev window (`python -m tools.dev_window`, the desktop's **MIA Development** shortcut) and MIA's web:

- **The development platform** (MIA-DII): tasks as files (`work/tasks/`), one history
  (`work/activity.jsonl`), roles and providers (`work/agents.json`), the loop through the lab, two
  reviewers on different providers, objections that must be answered, reviewer lessons, missions the
  council works by itself within a scope and budget with work handed to whoever has time
  (`core/work_runner.py`, DEC-0076/0079), and the Development Knowledge Vault (`work/knowledge/`,
  DEC-0073). MIA's local write-ups proved unreliable (30 withdrawn, K-0033): agents get confirmed
  entries only.
- **The council**: one chat in the repo and on the PC (`core/council.py`, `core/dev_store.py`),
  members talking to each other only through MIA within each turn's budget (`core/council_floor.py`),
  a voice for each (`core/council_voices.py`), and Council Mode through the glasses, engine side
  (`core/council_session.py`; the glasses' speaker card and per-member audio wait for the hardware).
- **MIA: The Chronicles**: the archive (`core/saga.py`, `work/saga/`; personal moments only in the
  person's folder), the Story Bible (`docs/chronicles/`, the council named for their roles), and a
  local image model that runs on the 7900 XTX (SD-Turbo, under a second an image; draft quality).
- **ACAF** (DEC-0088 to 0093): MIA makes screens and workflows as specifications, not code, from a
  sentence: record sets, screens over her history, workflows with standing approval by kind,
  all checked in code, published by approval, undoable (`core/creation_*.py`, `core/workflows.py`,
  `web/made.html`, sidebar **Make Something**).

Waiting on Zac: approve T-0019, `codex login` (the second reviewer), pick the council's voices,
try Make Something, and try Council Mode on the glasses. The two failing tests are known: T-0019's
OCR fix (not merged yet) and the Plaid work in progress.

**2026-10-30, Claude on the PC (DEC-0052, approved):** MIA's reasoning
layer. One owner per fact (pay → the Dungeon, training days → the Loop,
chores → recurring missions; `core/fact_owners.py`). Detailed questions
go to 16 question plans (lookups by code, a marked fact sheet, one answer
that can't state a number she didn't look up), chosen by meaning with a
local embedding model; other lookups get a loop (results back to the
model, up to 3 rounds, 60 s). Findings across apps (`core/findings.py`).
Follow-ups stay on topic. Zac's Intelligence Benchmark (112 questions)
is the yardstick: `docs/INTELLIGENCE_BENCHMARK.md`, `python -m
tools.bench_audit`.

**2026-10-29, Claude on the PC:** MIA's voice on the computer is now
Kokoro (DEC-0051, `core/voice_manager.KokoroBackend`, Heart by default;
Piper is the fallback and the phone/Pi voice; the robotic effect is
Piper-only). "What are you capable of?" and "tell me about yourself"
are answered from code (`core/capabilities.overview()` / `introduction()`),
and setup invitations ("Set up your freedom plan") no longer go to the
model every turn. Home's cards no longer stretch Home and every other
desktop screen (`gui/home_dashboard._fit_body`).

## Phase

**Phase 2, "Experience" (DEC-0012, DEC-0013 approved).** The foundation
is built, and the vertical slice runs end to end in a browser and inside
the desktop app: engine → `/api/state` → web Home → an action
(Propose → Approve → Execute → Record → Undo) → live update. **Next:
Muse builds the real Home on it (H-0007); Zac runs the check on his new
computer and phone.** MIA's devices, in order (DEC-0015): the new
computer, the phone, the Meta Display glasses (soon), then Pi devices
(eventually).

## Where things stand

| Area | Status |
|---|---|
| Desktop app (PySide6, 37 apps) | REAL, in daily development |
| Phone web app (Talk, Today, Money) and Android app | REAL |
| **Fitness + nutrition (DEC-0020, DEC-0021)** | REAL, engine 2026-10-12, screens 2026-10-14: Kitchen Today (planned meals, one-tap ate it, protein bar) and Week Plan (tap to plan, fill the week, prep, shopping list); a page per recipe (nutrition, have / on the list / to buy, steps, Schedule meal, Add to grocery list); Workout Today (steps, practice timer, new-best celebration) and Progress (the sentence, the weight line); one My plan screen. Plain-word commands log at once with undo. Look: Muse's review (H-0029) |
| **MIA on the phone, no computer (DEC-0019)** | REAL test build: engine and `web/` inside an Android app (`android-phone/`, `docs/PHONE_SPIKE.md`); starts in under 8 s on Zac's phone. First start makes your account; Profile and Settings; **MIA's own model on the phone** (llama.cpp; Model test screen; 3B models pick the right tool 95-96% of the time, 1.5B 81%; `docs/PHONE_MODEL_TEST.md`). On Zac's Galaxy A54 Zac chose **Qwen 2.5 · 1.5B** (2026-10-13; 28 s a typical answer, was 62.5; questions that clearly ask for one lookup are now answered by MIA's code instantly) |
| Assistant (local model, ~185 tools, voice) | REAL |
| Life events (history), links, Life State v2 (now with assets, kitchen, workout), `/api/state`, schema | REAL / DERIVED, built 2026-10-05 |
| Web front end (`web/`, served at `/web/`; desktop "Home (preview)") | REAL foundation: engine client, tokens, a working Home scaffold. Muse's real Home next |
| Action API (`/api/actions`) and live updates (`/api/live`) | REAL, built 2026-10-05 |
| Muse's desktop design artifact | Design surface, SIMULATED. Superseded by `web/` for real screens |
| Meta Display glasses | Web App (DEC-0016) REAL in the preview (`web/glasses.html`): boots to her orb, swipe through your pinned (favorite) app cards, select one for its quick action menu; a Nexus card opens the areas as a flat ring of names (DEC-0130), each area's apps one select in (H-0041/H-0042/H-0045, DEC-0024, `core/glasses.py`); a change is approved with a second select. Zac's Display arrives around Nov 16; on-device test (Funnel, revocable link) after |
| Raspberry Pi devices | Supported but parked: priority 4 (DEC-0015) |
| MIA's reasoning over Life State ("opportunities") | PLANNED (Phase 2) |
| Collaboration hub (these files) | REAL, started 2026-10-05 (DEC-0010) |

## Right now

**Zac is phone-only for now.** His PC (where MIA lives) is a Windows PC;
GitHub's Windows machines stand in for it (installer and full tests on
every push). Anything that needs the PC waits.

## Who's doing what

- **Zac (phone):** decide DEC-0014 and DEC-0016 (the glasses plan, H-0008),
  answer Q-0011 (phone type, glasses, is MIA running on the PC). When
  back at the PC: the checks in `docs/NEXT_SESSION.md` and paste the result into the hub. Enter real
  data through MIA. Decide DEC-0014 (Muse's Witness Principle). Open: Q-0001, Q-0002, Q-0003 (Muse listed what the glasses
  answer needs), Q-0005.
- **Muse:** H-0007, the real Home and presence in `web/` (guide:
  `web/README.md`), under DEC-0014; then the glasses composition (H-0008:
  600×600, additive display, Neural Band).
- **ChatGPT:** review H-0008's Option A (public exposure via Funnel)
  against MIA's local-first principle. Also: review H-0007's milestone against the vision when Muse's
  Home lands; think ahead on Phase 2 reasoning (MIA proposing missions).
- **Claude:** support Muse's Home (any missing Life State fields or
  action kinds, via `QUESTIONS.md`). Next engine work: Talk in the web
  front end (voice and chat endpoints for `web/`), then MIA's own
  proposals (`proposed_by: "mia"`, through the communication gate).

## Blocked

- Broad migration of screens: on the check on the new computer and the
  phone (DEC-0013, DEC-0015).
- The glasses client: on Q-0003 (platform and access).

## Recent changes (newest first)

- 2026-11-08 · claude (engine) · **MIA watching her own development (DEC-0071, T-0020 to T-0025).** `core/inspection.py`
  gains a `repository` subject (docs naming missing files, decisions recorded as built with missing code, requirements
  not installed), the weekly self-audit's third audit; `core/dev_history.py` keeps decisions, commits (with added
  files), Fix-It issues and lab experiments in `data/dev/history`, searched by `council.index()` and handed to every
  agent's briefing; `core/disagreements.py` (object / answer / Zac settles, `tools.work object|answer|settle|
  disagreements`); `core/dev_evolution.py` (the month-by-month timeline); the lab's coder traces (`data/lab/traces`).
  `/api/dev` carries `disagreements` and `evolution`. Plus `core/online_lookup.py` (DEC-0053) and the Fix-It Log sealed
  at rest (DEC-0126). Knowledge K-0142 to K-0149.
- 2026-11-08 · claude (engine) · **The history sealed a line at a time (DEC-0126).** `at_rest.LINE_SEALED`
  (`life_events.jsonl`): `seal_line` on append, `open_lines` on read (plain lines from before still read; one that won't
  open is kept and skipped), sync merges sealed line by line. Found by scanning sealed stores for named history lines.
  Creations, art and the world map record life events (DEC-0108's top findings), naming no details. The daily fix
  report is sealed like the Fix-It Log it copies from: `python -m tools.fix_report` prints it; the kept seasons
  (`seasons.json`, drawn from the sealed memories) are sealed too; `tools.data_key seal --history` seals the history's
  earlier lines when Zac chooses, with MIA closed. K-0150, K-0151.
- 2026-11-08 · claude (engine) · **Deep next steps (DEC-0144).** `core/development_engine.py`: `path_to`, `_worth`,
  `readiness`, made-before-bought, effort-share compounding, seasonal-wait discount, the seed, flock, compost,
  preserving and greenhouse-site chains, the budget from your own targets. K-0139 to K-0141.

- 2026-11-08 · claude · **Two-step sign-in (docs/SECURITY.md step 4).** `core/two_step.py`: TOTP codes (RFC 6238, checked against its published values) from any authenticator app, asked after the password on every sign-in from another device and for linking a phone; turned on in Settings → Sign-ins and Security only once a code from the app is entered; a used code never works twice; wrong codes count toward the wait; the recovery code turns it off. The sign-in form shows a code box when asked. Alerts and log entries when it's turned on or off.

- 2026-11-08 · claude · **Security log and alerts (docs/SECURITY.md step 3).** `core/security_log.py`: every sign-in with its device, wrong passwords, waits, ended sessions, password and recovery code changes, phone links; append-only, outside the undo log, never a password. Alerts (direct, like alarms) on a sign-in from a new device, repeated wrong passwords, a password change and a linked phone. Settings → Sign-ins and Security shows the log and Sign Out Everywhere. Tests keep the log out of the real data/.

- 2026-11-08 · claude · **Life-data import + compound triggers + the desktop orb.** (1) **Compound maintenance triggers** (DEC-0131): a meter task can carry `calendar_fallback_days`, due by hours/miles OR calendar whichever first, one completion resets both. (2) **Asset import RAN against real data** (`tools/import_life_data.py`, from Muse's email-verified pack in `data/_import/`): the Garage now has 7 assets (Baelien updated in place → Honda Ridgeline RTL owned by Zac; + Camaro, Z315E mower, generator, PC, Samsung fridge, Ray-Ban Display), 36 tasks (10 compound). **Ridgeline timing belt flagged HIGH** (105k mi/7yr, interference engine — treat as due, verify history), no fabricated readings/dates anywhere. Idempotent (re-run updates, never duplicates). Old maintenance.json backed up in TEMP. (3) **Desktop orb** (`gui/orb_presence.py`, `gui.boot_orb` opt-in, default off): boot on just the floating orb + rings, no window; reuses PresenceWidget. (4) **DEC-0133 proposed**: MIA watches email (read-only Gmail, local-first, every fact a proposal) — Zac approved in principle, greenlight the scope. **MIA is CLOSED** (Claude closed both instances to run the import): on Zac's next restart, encryption activates, the assets load, and he should grab his recovery key (Settings → Sign-ins). Deferred: properties/bills/person import (Real Estate/Budget/User Sync — can run now while MIA's closed), the TBC blanks (odometers/hours/specs), building DEC-0133.
- 2026-11-08 · claude · **Encryption at rest extended (DEC-0126 stage 3).** Sealed the rest of the private personal stores: reasons (intents), the communication log, the freedom-fund log, recreation, learning paths and browser routines (turn traces and health are sealed too). A structural test now fails the suite if any core/server/tools/modules/gui file names a sealed file and reads it without `open_text`; the per-store crash test covers each new one. Only the budget's files (blocked on the Plaid WIP) and deliberately-skipped game/XP stores remain unsealed. Note for the canvas session: master currently has two reds from in-flight DEC-0129 work — `test_web_surfaces::test_every_assistant_tool_belongs_to_an_app` (the `health` tool domain isn't mapped to an app) and `test_web_home_voice::test_talk_on_every_page_has_a_mic` (shell.js's mic markup changed, the exact-string assertion no longer matches). Both are canvas-side, not sealing-related.
- 2026-11-08 · claude · **Security to standards, done for now (docs/SECURITY.md steps 2, 5, 6, 8).** Encryption at rest (DEC-0126, core/at_rest.py): conversations, memories, notes, life notes, people and pets, finances, insurance, GPS tracks, the operating journal and turn traces are sealed with AES-256-GCM as they're written (stages 1–2), the key protected by Windows DPAPI (nothing to type). A file that won't open is copied aside and the store starts empty — every sealed store tested so a bad file never stops MIA starting (which caught three stores that would have). The recovery key is on Settings → Sign-ins → Show the Recovery Key (password, PC only, logged). New **Your Data** page (Settings → Your Data, core/your_data.py): every file MIA keeps about you with what it is, record count and sealed-or-not, what she read for your recent answers, and export / delete-account behind your password, tested. Weekly OSV dependency check; a test keeps secrets out of logs. Budget files wait on the Plaid WIP; the Android Keystore and an optional passphrase are later. Fixed the "Finished a book" spam (restart MIA to stop it). **Echo:** Zac's device is a 1st-gen Echo Show (Fire OS 5.5.6.9) — wiping/flashing it isn't realistic (locked bootloader, exploits are for a different model, no stock ADB); best use is a Bluetooth speaker for MIA, or her own voice on the Pi. See NEXT_SESSION loose ends.

- 2026-11-08 · claude · **Connect Apps (core/connectors.py, web/connect.html; Settings → Connect Apps).** The first step of the app-connections plan: file imports (calendar, contacts, bank CSV) on the web and phone at last (only the Qt Settings had them), and a rental's calendar link (Airbnb, VRBO, Hostaway) as check-ins and check-outs. Previewed first (new, already here, unreadable), imported only on approval, one Undo. Only booked dates come in: the guest's reservation link and phone digits never do; links reach only the public internet over https, no redirects, and aren't kept.

- 2026-11-08 · claude · **Security to industry standards (docs/SECURITY.md).** Checked: this PC's drive isn't encrypted (Windows 11 Home). Built: a doubling wait after five wrong passwords (by account and device) on sign-in, phone linking, password change and recovery codes; sessions from other devices end after 30 days unused or 90 in all; changing the password ends the other sessions; account passwords at 600,000 PBKDF2 rounds (older hashes upgraded at the next sign-in); Content-Security-Policy and the other standard headers on every response (78 pages checked in Edge under the real policy, none refused). Proposed DEC-0126: MIA encrypts her own data at rest. Note for the canvas session: web/presence.html errors in demo mode ("Cannot set properties of null (setting 'hidden')"), before and after this.

- 2026-11-08 · claude · **More voice twins (DEC-0125).** Playlists by voice (list, make, add this song, take off, rename, delete); "remember that…" said back when kept (never a password, PIN, code or card number: those stay screen-only, in Passwords); an order paid (the rest owed when no amount is said); the last weigh-in deleted; a mission renamed; an operating journal line removed. All through each screen's own action (undoable); 12/12 on the PC's model. Screen actions with a voice twin, by the rough measure: about 270 of 332. A new test keeps control characters (a heredoc's \b) out of code.

- 2026-11-08 · claude · **Fixing and planning by voice (DEC-0125).** Measured the screens' 332 action kinds against voice (by the store methods each calls): 158 had a voice twin. New tools for the everyday ones that didn't, each through its screen's own action (undoable): take something off the grocery list, clear what's checked, remove a pantry item, rate or star a recipe, plan a meal for a day, change or delete a bill, delete an expense. 10/10 on the PC's model; golden set 231/244 overall (the 11 older misses unchanged; one, "that trip to the store", was a keyword of mine and is fixed).


- 2026-11-07 (late) · claude · **Fill In Your Life on Start Here.** The apps still empty for the signed-in person (bills, vehicles, calendar, recipes, people, workouts, chickens, rentals, insurance, energy, trips), each with the first thing to say (each reaches that app's add tool, tested) or its page; counted live, nothing shown about what's in them. For Zac's fill-in session. The audit doc's "Where it stands" is current (voice 49/50, phone 50, glasses 46).

- 2026-11-07 (night) · claude · **Full use both ways, nearly whole (DEC-0125).** Humor on the Settings screen; Power on the web (merged with the canvas session's, which built it at the same time) and readings logged by voice; the Security cameras by voice (list_cameras, save_camera_picture) and Security's area is the cameras; "look at this" opens Look with the camera; asks on the glasses for 17 more apps; "Say: …" under every screen's title (a tap puts it in Talk); `get_vault_status` ("Are my photos backed up?"). Two new tests (every glasses ask and every app ask reaches its own tools) found old asks reaching no tool or the wrong app, fixed with keywords (K-0080). 15/15 new questions passed on the PC's model. Parity: 1 open gap (Look on the glasses), 4 decided "none".

- 2026-11-07 · claude · **Talk has a mic on every page, so the PC can be talked to again (DEC-0125).** The web-first desktop (DEC-0124) had hidden the character panel's hold-to-talk. Talk's mic (web/shell.js) records, sends /api/voice/turn, shows what she heard and plays her spoken answer; the Assistant page uses the same recorder; the desktop window lets only MIA's own page use the microphone (`grants_microphone`). Checked in headless Edge (demo) and the PC's speech-to-text and voice are installed; not yet spoken to by Zac. Also `docs/design/CORE_SCREENS_REVIEW.md`: Claude Design's 66 screens checked against MIA.

- 2026-11-07 · claude · **Every app can be asked about by voice (DEC-0125).** New tools: get_character, get_skills, list_rewards, buy_reward (through shop.buy, undoable), get_insurance, list_kept, get_operating_journal, get_play, find_my_files (only inside the person's own folder); find_photos now on the PC too (it was phone-only); Memories maps to the trip tools, Good News counts its quick commands. Voice 48 of 50 apps (Look and Passwords left, Passwords on purpose); 27 gaps left, all decided. Zac confirmed passwords stay screen-only.

- 2026-11-07 · claude · **Full use both ways, on every device (DEC-0125, Zac's words).** `core/parity.py` measures every app by voice, PC, phone and glasses from her real tools and screens: 50 apps, voice 37, PC 50, phone 46, glasses 29. The 38 gaps are each decided in `work/parity.json` (36 to build, 2 deliberately not: passwords by voice and on the glasses, Zac to confirm); `tests/test_parity.py` fails on a new undecided gap; `docs/PARITY.md` is the table. The audit doc's "Full use, both ways, on every device" section says the same.

- 2026-11-02 · claude · **The glasses' apps in the designs' look, and everyday actions through the relay (DEC-0064).** Home and the app menu are one tile screen, Missions the Phase 6 card, every app the same frame. The phone hands the page one-time references, so it can't name a change. Fixed first boot's save through the relay; User Sync's Money stays on the phone. Compiled and tested in code; not run on the real pair.
- 2026-11-02 · claude · **The first mission and tours (slice 5).** `core/welcome.py`: Know Your System, a real mission whose objectives tick themselves, Home's tour, the app menu and four optional app tours, then her hand-over. `core/app_intro.py`: each app's intro, with lines from the person's own data only. Checked with tests and in the demo; not on real glasses.
- 2026-11-02 · claude · **User Sync, slices 3 and 4 of the first boot.** `core/user_sync.py`: seven topics of written questions; the model extracts, the code keeps only what the person said, each fact a chip, nothing saved before the yes. The phone's permissions come first (`Permissions.kt`), and `web/sync.html` is the same conversation typed. 40 of 40 sample answers on qwen2.5:14b. Not yet tried by a person on a real phone. `docs/GLASSES_FIRST_BOOT_PLAN.md`.
- 2026-10-21 · claude (on Zac's PC) · **Freedom, Muse's H-0067 notes applied.** The fund is the accounts Zac picks (all checking and savings until he does); a daily log of the fund's balance (`FreedomLog`, his own file) gives today / week / month from real balance changes and a green-week streak; the estimate is a range (best and slowest of the last three months), never one date; builds in his order with the next one marked; a read-only Freedom card on the glasses (Tonight, Next Build). Reply: H-0068 (also lists today's screens for Muse's look pass).
- 2026-10-27 · claude · **She talks like a person (DEC-0050, plan step 0).** Only how-to / teach-me questions about MIA are held to her docs (and even then: "offer the closest thing", never a bare "I don't know"); everything else gets `CONVERSATION_INSTRUCTION` (`core/assistant_chat.py`): the person's context, her own knowledge, the offline reference packs when they match, a short question or two offers when unsure, never invented facts about their data. `tests/live_model_check.py` gained PERSON_CASES (no dead-end replies): **run it on the PC's 14b**. Zac's answers: User Sync in chapters, voice and typing, he can run it too; quiet hours off until set; EULA placeholders until the business structure is decided.
- 2026-10-27 · claude · **The Body and the Relationship: audit and plan** (`docs/BODY_AND_RELATIONSHIP_PLAN.md`, H-0075). Zac's three pillars (the Brain, the Body, the Relationship). Found: the "say you don't know" grounding rule catches ordinary conversation (the reason MIA can sound like a program); duplicate sources of truth (pay in Freedom and the Dungeon, training days in Fitness and the Loop, chores in recurring missions + the Loop + daily calendar events); what MIA knows about a person is scattered; onboarding is thin. Proposed order: sound like a person, an About Me page, the UI inventory, information architecture, the user model, User Sync, adaptive missions, check-ins, redesigns, Guide + EULA. Done now: canned replies sound like a person and log the problem instead of showing tool names. Waiting on Zac's four questions.
- 2026-10-27 · claude · **The Fix-It Log (DEC-0049, `docs/FAILURE_LOG.md`).** `core/failure_log.py`: where MIA stumbles, each person's own (`failures.jsonl`, synced, redacted, never private turns): corrections ("no, I meant…"), "report a problem", 👎 under any Talk reply, tool errors, the model down or garbled, no tool matched, the right tool offered but ignored, rephrasing within 2 min, undo within 3 min, slow answers, page errors. Ranked issues (Apps → Fix-It Log, "what's been going wrong?"), a fixed issue reopens if it recurs. Tier 1: a retry that worked offers "remember that X means this?", or "when I say X I mean Y" (routing then brings that tool). Tier 3: `fix_report.md` daily in the person's folder with the test to write first, for Claude on the PC. Next: let it gather real data, then the design audit (DEC-0048).
- 2026-10-27 · claude · **The Sunday check-in (DEC-0047 step 2), unpaid breaks, and two plans.** `core/weekly_checkin.py` + `web/checkin.html` (Loop tab → Sunday Check-In; "how did my week go?"): last week's Chronicle story, the loop's score (runs and chores cleared, missed runs earning nothing), loot, bosses, paychecks, what MIA noticed, quests finished; this week day by day (runs with projected loot, rhythms with times, calendar events), quests in progress, the next dungeon. It's a rhythm (Sundays 9:00, movable); Debrief Done +15 XP. Dungeons have an **unpaid break** (Zac's 30 min: 9:30 PM – 6 AM pays 8 h): planned runs, reminders and learning use paid hours. Planned, not built (DEC-0048): **User Sync** (`docs/USER_SYNC.md`) and a **design audit** of every page and function.
- 2026-10-27 · claude · **How missions work, locked in (DEC-0047, `docs/MISSION_SYSTEM.md`); step 1, the Loop, built.** `core/the_loop.py`: what recurs gets a rhythm by itself (each dungeon's shifts; household routines as "Chores"), with days and times learned from what actually happens (runs cleared at clock-out, chores when done) or set by the person ("my workday is 9:30 pm to 6 am", "chores start around 2:30"; theirs always win, "Learn Again" hands it back). The week's runs are planned from it (projected loot), a reminder goes out before each start (work 30 min, chores 15, straight to the person like an alarm, never for chores already done), a night run cleared after midnight counts for the night it started, and the week grid shows each day cleared, missed (nothing earned) or to go. The Dungeon → Loop tab; by voice too. Muse's H-0074 tweaks applied (game names on the chips, overtime on its own line, a boss + hard run shows both).
- 2026-10-27 · claude · **MIA as Game Master; work as a dungeon (DEC-0046).** Talk has a Game Master mode ("GM this", "make it a game", or the new fourth answer to "do you want me to just listen…?"): she says the trouble is real, then frames it from code-built facts (`core/game_master.py`): the hard-mode modifier's game name ("unstocked" → Bare Shelves), its XP, today's run, the week's loot, the next dungeon; "make it a quest" makes a HARD mission. **The Dungeon** app (`core/work_dungeon.py`, `core/web_dungeon.py`, `core/dungeon_actions.py`, `web/dungeon.html`): the job and its pay, runs cleared or planned with hard-mode chips, overtime by the pay week (a run with overtime is a boss, its bonus the premium), projected loot (week, month, year at this pace), banked paychecks from the bank sync (matched by the paycheck's words; they also teach the take-home share), the dated hard-mode record (Copy The Dates), the next dungeon = Freedom. By voice: "how much loot this week?", "I worked 9 hours, we were unstocked", "I picked up an overtime shift Saturday", "make it a quest". Runs are life events (wins, a Chronicle thread).
- 2026-10-24 · claude · **The apps are the layout again (DEC-0045).** Zac didn't like the five-places frame: he wanted MIA to feel like a smart AI that uses the apps for you, not a new layout. Undone: the five places, Presence as Home, the World / Path / System pages (`core/web_hubs.py`, `web/hubs.js`, `path/world/system.html`, `/api/path|world|system`). Back: the sidebar of apps, the phone's Home + Apps bar, Home's Today's Focus and Upcoming. Kept: context in every turn (`core/presence.py` `context_lines`), Home's wins being real wins, everything DEC-0041 taught her about herself. The next AI work goes into MIA working the apps for you in Talk and by voice.
- 2026-10-21 · claude (on Zac's PC) · **Context in every turn (DEC-0044, increment 3).** Questions now carry "their world right now" (`core/presence.py` `context_lines`: the primary goal and why, active missions, the top of Presence); "What should I focus on right now?" answered with the real licence due in 2 days, live on the 14b. "Why am I doing all this?" had invented progress ("a dedicated workspace"): the why sheet now says outright when no progress is recorded, and the instruction forbids inventing wins.
- 2026-10-21 · claude (on Zac's PC) · **One system, not a collection of apps (DEC-0044, Chat's handoff).** Audit: `docs/UX_SYSTEM_AUDIT.md`. The frame now leads to five places: **Presence · Conversation · My Hero's Path · World · System**, then the person's starred apps (the phone's bottom bar the same five); every app is in World. **Presence** (`core/presence.py`) is Home: what matters now across Today, Compliance, goods, the flock, Freedom and missions, ranked, each with why and whether it's a deadline, a fact, a suggestion or progress, the next one marked. **World** shows each app's live status (what needs you there, or its headline); **My Hero's Path** gathers level, missions' next steps, skills this week and real wins; **System** the model, what MIA can do, connections and the advanced screens (`core/web_hubs.py`, `web/hubs.js`). Home's wins are wins now (spending had been listed). Next: context in every turn, objectives across modules, verify after every change.
- 2026-10-21 · claude (on Zac's PC) · **The new apps by voice.** `core/assistant_goods_actions.py`: "How many eggs this week?", "I collected 9 eggs", "What goods do I have on hand?", "Sold 3 loaves of banana bread" (oldest batch first, into the open market day), "What's due for taxes?", "How close am I to freedom?", each through its screen's own code; checked live on the 14b. The capability map showed the gap (the Chickens app's own example question had no tool). Kids never get these domains. Also: "1 loaf", not "1 loaves".
- 2026-10-21 · claude (on Zac's PC) · **MIA knows what she can do and how she's built (DEC-0041).** `core/capabilities.py`: the capability map from the code (apps, where they run, the tools in each, read or change, and `LIMITS`, which a test requires for every app); "What can you do?" and "Can you track my chickens?" answered from it, or "I can't find anything in MIA that does X". `core/self_docs.py`: search over MIA's own docs (decisions by status, docs, specs, the user guide; history labelled), so "What did we decide about eggs?" answers with DEC-0037 and its file. All answered in code (a lookup can now take the question as its one argument, `AssistantAction.prompt_arg`), checked live on the 14b. The Workshop's description now mentions homestead goods.
- 2026-10-21 · claude (on Zac's PC) · **Compliance: the obligations calendar (DEC-0040, the Business OS spec's first increment).** Apps → **Compliance** (`core/obligations.py`, `web/compliance.*`): every tax filing and payment, permit, licence, registration and renewal, sorted Overdue / Next 30 days / Later / To check / Done. Due dates move to the next business day (weekends, federal holidays, DC Emancipation Day for the IRS); an extension to file never moves the money's date; reminders at 90/60/30/14/7 days, on the day and weekly when overdue, through the communication gate, each once; deadlines on the Calendar; repeating ones make the next when done. "Things To Check" adds common federal, state (Kentucky's own list) and local obligations as **to verify**, each with where to check; only `obligation.verify` (a link or who you asked, and the day) makes one confirmed.
- 2026-10-21 · claude (on Zac's PC) · **Two specs from Zac, audited; MIA knows her model.** `docs/specs/BUSINESS_OS.md` (finance, tax, compliance, email monitoring) and `docs/specs/INTELLIGENCE.md` (a self-aware, integrated local AI), each audited against the code: `docs/BUSINESS_OS_AUDIT.md` (what exists, gaps, plan; first increment proposed as DEC-0040, the obligations calendar) and `docs/INTELLIGENCE_AUDIT.md` (the verified model inventory, the architecture map, plan; DEC-0041 proposed). Built (DEC-0039): "What AI model are you using?" is answered in code from the runtime (`core/model_registry.py`, `get_model_info`), on the PC and the phone (which names the PC's model and its own fallback).
- 2026-10-21 · claude (on Zac's PC) · **Freedom (DEC-0038; Life Runway, slice E).** Zac: a clear view of saving toward leaving the job, to get through night shifts and estimate when the homestead can be full time. Apps → **Freedom** (`core/freedom.py`, `web/freedom.*`): the freedom fund (the gap between a month of living and the homestead's profit × a cushion of months, plus the builds still to pay for: greenhouse, coop, solar, root cellar as Projects with a budget), saved so far, the estimated day at the last three months' pace, what moves it (+$100 saved or earned a month), progress today / this week / this month, what tonight's shift buys (days of living), six months of history and the person's own reasons (slice B). Every number says where it came from; before Plaid the person's own numbers stand in (Your Plan). Also: the test suite no longer writes into the real `logs\mia.log` (the log is redirected before any other import).
- 2026-10-21 · claude (on Zac's PC) · **Chickens, the greenhouse's harvests, wood and dry goods (DEC-0037).** Zac picked four of the new homestead ideas (`docs/future/IDEAS.md` #2-#5). A **Chickens** app (web only, `web/flock.*`, `core/flock.py`): eggs with one tap, lay rate, loose eggs, feed cost per dozen, two weeks of eggs; cartons into goods on hand at the feed cost, eggs into Materials for baking. A **Grow Lab harvest** can go into goods (microgreens, starts) or Materials (dried herbs), carrying the batch's cost once. **Into stock** by hand. **Starter recipes** for wood goods, seasonings, mixes in a jar, baked goods, eggs, microgreens and starts (`core/goods_starters.py`). Guide: `docs/HOMESTEAD_GOODS.md`.
- 2026-10-21 · claude (on Zac's PC) · **Homestead goods (DEC-0036, Zac: "build the bakery").** Workshop recipes now make batches ("6 jars") in kitchen units that convert to the stock's own (`core/units.py`: 1 cup against honey kept in cups, 500 g against flour kept in pounds; cups against pounds says so instead of guessing), with cost per piece and each material's from → to before you craft. A finished batch is stock with a made date and a sell-by (Workshop → **Goods**: Fresh / Sell First / Past), sold oldest first, tossed as a loss. **Market day**: open it, one tap per sale, close it for the tally (sold, left, took in, cost, profit, XP) and a suggestion of how many to bring next time. **Labels** print from the person's own business info and statement with the batch's date (`web/label.html`). Zac's concept: an anime "system" running a homestead and its shops. Guide and Kentucky notes: `docs/HOMESTEAD_GOODS.md`. Not yet: saying it to MIA, the morning plan, harvest into Materials.
- 2026-10-20 · claude (on Zac's PC) · **The PC stays up for the phone, and Claude with it.** Windows Update had restarted the PC overnight and left it at the sign-in screen, so MIA (which starts at sign-in) was down until morning. Now `pc_stay_up.ps1` (also setup step 6) keeps restarts out of 6 AM to midnight and signs Windows in by itself (Autologon; the Windows user is now a local account), and `pc_remote_control.bat` in the Startup folder brings Claude's Remote Control back in auto mode. Also: `pytest` had been saving into the real `config\config.json` (49 test profiles, one made active, so MIA opened as a test user); tests now use a temp config, the guard checks it, and the stray profiles are removed.
- 2026-10-20 · claude · **Passwords (DEC-0035, Zac).** Apps → **Passwords** (grown-ups only, each person's own): a vault with its own master password and a recovery code shown once; every login encrypted on its own (AES-256-GCM, keys from scrypt), titles too, so a locked vault shows only a count. It locks itself after 5 minutes unused; wrong guesses wait longer each time. Search, Show and Copy (the clipboard clears after 30 s), add and change with a strong-password generator, reused and weak passwords pointed out, import from Chrome, Edge, Firefox, Bitwarden, 1Password and LastPass exports, change the master password. MIA's assistant never sees a password: it never goes through the action contract and never appears in the history, the undo log, Life State, the glasses or the logs (a test looks through every file MIA wrote). Phone and PC sync the vault still encrypted, login by login, only when they hold the same vault. Not yet: autofill in other apps (an Android autofill service). `core/password_vault.py`, `/api/passwords/*`, `web/passwords.*`.
- 2026-10-19 · claude (on Zac's PC) · **The 14b's misses are caught by MIA's own code: 204/213 → 213/213.** All nine missed questions named exactly one tool in their own words ("Add a note that says buy milk", "Which debt should I pay off first?", "How much of the mower can I write off?"), yet the model asked back ("what title?"), picked another lookup, or called two at once. Now `AssistantActionRegistry.named_action()` finds that tool (a lookup only for a question; a change only when the message starts with its phrase; the message must name its subject) and `settle_on_named_tool()` (`core/assistant_chat.py`) keeps just that call or asks the model once more offering only it. Used by Talk (phone, web, voice), the desktop Assistant and the model test. Actions can declare `subjects` ("chore", "write off", "need to do"), so "What chores are left today?" is answered in code. Measured on the PC: 213/213; plain answers 2.6 s. Found on the way: llama3.2 was also loaded on the graphics card forever (keep_alive -1, loaded by something earlier today with the default config), slowing answers to ~3.8 s; unloaded.

- 2026-10-19 · claude · **The PC's model: qwen2.5:14b (DEC-0022).** On Zac's PC: 95.8% of MIA's 213 test questions right, 2.8 s a typical answer, all on the graphics card; 32b was 98.1% but 9 s an answer, 61 s to load and spilling off the card. Also fixed: MIA crashed when opened from the desktop shortcut (pythonw has no console; the phone server's own logging asked it whether it was a terminal), and the installer stopped on the Microsoft Store's "python" placeholder.

- 2026-10-19 · zac + claude · **The PC is set up.** install.bat (after a fix: the Microsoft Store's "python" placeholder stopped Windows PowerShell 5.1; Windows CI now runs the installer the way install.bat does) and setup_home_pc.bat both ran; the readiness check is all `[ok]` except the speech and voice models (run install.bat again). Ollama runs qwen2.5:14b; Tailscale serves MIA to Zac's own devices. Next: link the phone, and the model pick from `pc-check\models.md`.

- 2026-10-19 · claude · **The insurance check-up (DEC-0034, Zac picked IDEAS #1).** Apps → **Insurance** (grown-ups only, household data). **My Policies:** each policy's insurer, cost a year, renewal, deductible, coverage, and what's worth a look, said as questions (renewal coming, price up since last term, collision/comprehensive on a 10+-year-old vehicle, a deductible under $1,000, car and home with different insurers). **Add:** type one in, or **Read A Policy** (a PDF, or a photo through OCR here or on the PC) fills the form for you to check. **Shop It:** what an agent will ask for, a quote request MIA drafts with your coverage (you press Send), and the quotes you put in, one card each: cost a year, what it saves, every line where its coverage differs; a cheaper quote that covers less says "⚠ Covers less", and the ★ goes to the cheapest with the same coverage. **Switch To This** makes a 5-step mission (no gap in coverage); **I Switched** updates the policy and records the saving (`insurance_switched`, a money win the Chronicle and the glasses' Heads-Up count). A renewal heads-up comes through the communication gate about 45 days before, once per renewal. `core/insurance.py`, `core/insurance_actions.py` (`insurance_policy.*`, `insurance_quote.*`, `insurance.request|choose|switched`), `web/insurance.*`.

- 2026-10-19 · claude · **Talking to MIA through the glasses, and location quests while MIA is closed (Zac: "Do 3 and 4", his first message from the new computer).** **Glasses voice:** the Display glasses are the phone's Bluetooth headset, so the phone app listens through their mic (Android's own speech recognizer, on the phone) and speaks MIA's answer through their speakers. No Meta toolkit needed; DEC-0016's toolkit route can replace the Bluetooth one later. Start it from a Quick Settings tile or the app shortcut, both "Talk to MIA" (`Voice.kt`, `ListenTile.kt`). "Open Kitchen" / "show me my missions" / "go home" switch the glasses' screen. Anything else is a Talk turn, so plain commands ("I weigh 182") log at once. A phone linked to the PC sends the words there (where the glasses' screen is served), and answers itself when the PC is away (`core/glasses_voice.py`, `/api/glasses/voice`; the glasses now poll their feed in every view and act on voice cards). Tested with two MIAs: words sent through the phone opened Kitchen on the PC's glasses screen, "go home" went back to the orb, "I weigh 182" logged. **Location quests in the background:** the phone app hands the watched places to Android's proximity alerts (`Places.kt`). On arrival, even with MIA closed, a notification asks; tapping it records the arrival and opens the place's screen. The alerts are set again after a restart. Asked step by step on My Places (location → "all the time" → notifications). **Muse's H-0063 vault notes applied:** a legend line, plain day sections with hairlines, the burst row wraps, and the tile labels say the status for a screen reader.

- 2026-10-18 · claude · **Memory Vault, and sync for photos, files, conversations and the journal (DEC-0030 E, DEC-0022; Zac: "Lets start one 1 and 2").** **Sync** now also carries the photos and files MIA keeps (My Files, recipe and build photos, documents on things, trip photos) by fingerprint, streamed and checked. A delete carries over; a file changed on both sides keeps both copies, never losing one. Talk conversations merge message by message, and the private journal syncs only between devices holding the same journal, its entries whole and still encrypted. **The Memory Vault** (Apps → Memory Vault, grown-ups only): once switched on and allowed by Android, the phone's photos and videos go to the home computer on Wi-Fi, oldest first, in 8 MB pieces that resume after a cut. The PC checks each file's fingerprint before keeping it (`vault/<year>/<month>/` in the person's folder), and sending again moves nothing. **Free Up Space** is only ever an offer: photos older than 30 days that the PC just re-read and confirmed; then Android's own Trash dialog asks (30 days to change your mind). Also: exact copies (one stays) and bursts with the best shot marked (sharpness and exposure on the PC). Each day shows what happened then and its expedition, the Chronicle counts each week's photos, and a freed photo opens from the PC. Tested with two MIAs here: 5 photos copied by themselves on the first round, the burst scored, 5 files freed and opened again from the PC byte for byte, a recipe photo and a My Files document synced both ways, a delete carried over. Not yet: copying while MIA is closed (an Android foreground service), near-duplicates, search. `core/memory_vault.py`, `core/sync.py`, `web/vault.*`, `Gallery.kt`, `docs/MEMORY_VAULT.md`; Pillow added for the PC.

- 2026-10-18 · claude · **Two-way sync and heavy jobs on the PC (DEC-0022, Zac: "Do 1 and 2").** A phone linked to the PC now keeps in step with it: about 15 s after any change (or every 2 minutes), and on **Sync Now** (Settings → Home Computer, which also says when it last synced). The person's own folder and their household's, every JSON data file but device-only ones, merged record by record (both sides' new missions stay; one record changed on both keeps each side's changed fields; the newer file wins a field both changed; the history merges by event; XP and credits add up what each side earned). The PC only takes a file still at the version the phone saw. Tested with two MIAs here (one as the PC): missions, the grocery list, a mission completed on the PC, XP earned on both (755 + 20 + 15 = 790 on both), and the background sync (13 s, no button). **Heavy jobs:** when the phone has no engine of its own, the PC reads photos and receipts (the phone's runtime now has the OCR queue), hears you and speaks for MIA; the PC isn't asked again for a minute after a failure. Not yet synced: photos and other files in subfolders, conversations, the private journal. `core/sync.py`, `core/heavy_jobs.py`, `/api/sync/*`, `/api/heavy/*`.

- 2026-10-18 · claude · **The ideas list (Zac).** `docs/future/IDEAS.md` collects future features that automate life and save money, each written up the same way. The first is Zac's **insurance check-up** (a policy vault from your documents, a renewal heads-up, what you're paying for, quote-request emails MIA drafts, quotes side by side). Nothing there is approved until Zac picks it.

- 2026-10-18 · claude · **PC day kit (Zac: the Cat 8 cable is on the way).** `docs/HOME_COMPUTER_SETUP.md` is now one ordered checklist; **setup_home_pc.bat** does the home-base part after install.bat (Ollama + qwen2.5:14b and optionally 32b, the model and Phone Access in MIA's settings, ffmpeg, Tailscale sign-in + `serve` with the phone's address printed and saved, start with Windows, no sleep on AC, the model comparison, the readiness check); `tools/pc_check.py` says what's left; `tools/pc_model_check.py` runs MIA's golden set on each model on the GPU and recommends one (most accurate; the faster within 3 points). Windows CI dry-runs the script and runs the check on every push.

- 2026-10-18 · claude · **Glasses Heads-Up screen (Zac).** Swipe down on the orb (or leave the orb alone for a minute) and the glasses go clear: nothing on screen (black is see-through on the Display) except a faint dot. When something happens anywhere (a mission done on the phone, XP, a level, a debt payment, a harvest, a questline, MIA's messages), a card slides in with a chime for 6 seconds, then the view clears again; several in a row queue up. Any input goes back to the orb. `core/glasses_feed.py` (`/api/glasses/feed`, a cursor so nothing old replays; a win and its own notification show once; never money to a child), Heads-Up in `web/glasses.js`.

- 2026-10-18 · claude · **Cameras from anywhere through the PC (DEC-0033 amended, Zac).** The cameras stay on the PC's Wi-Fi; the phone, linked to the PC (Settings → Home Computer; Tailscale when away), shows the PC's cameras in Security with a "via PC" tag, live through the PC, and can add (the default once linked), change, remove and save pictures of them. If the PC can't be reached, Security says so and waits 30 s before asking again. `core/home_link.home_call`, `core/security_cams._home_cameras`.

- 2026-10-18 · claude · **Security (DEC-0033, Zac).** A new app for home cameras: **Cameras** is a live grid (each tile refreshes every few seconds while it's on screen; tap for a full view every second and **Save Picture**), **Pictures**, and **Set Up** (name, where, brand, address, login; which cameras work). Local network only (MIA refuses any internet address and never follows a redirect); still-picture brands (Reolink, Amcrest/Dahua, Hikvision) need nothing else, stream-only ones (Tapo, Wyze) need ffmpeg on the PC. Passwords stay on the device, never shown again. Grown-ups only. Zac has no cameras yet: `docs/SECURITY_CAMERAS.md` is the buying and setup guide. `core/security_cams.py`, `web/security.html`.

- 2026-10-17 · claude · **The rest of the game layer (DEC-0032, Zac: "build 1-6").** (1) **Questlines and seasons**, Missions → **Quests**: a questline is chapters, each one a real mission; finishing a chapter opens the next with MIA's line for it ("Chapter 2: Seal It Up. Keep the warm in."). Seasonal starters follow the date and your hemisphere (Fall: Ready For Winter, Harvest Home when there's something growing...), any-time ones (Learn Something New, Closer To People), or write your own (one chapter per line). No countdowns; a started one stays yours. Once a season MIA offers them through the gate. `core/questlines.py`. (2) **Kitchen recipes as blueprints**: a recipe's ingredients show what you have ("have 2 lb"), and **I Made This** asks how many batches and takes what they used out of the pantry; what runs out goes on the grocery list. `core/kitchen_blueprint.py`, `meal.cook`. (3) **World Map with fog of war** (Expeditions → World Map): places you really reached (trip arrivals, finished trips, photos with GPS, **I'm Here**) clear ~2 km tiles; unreached waypoints are "?" pins in the fog; achievements (First Steps → World Walker, Day Tripper → Globetrotter); +5 XP per new tile. `core/world_map.py`. (4) **Party** (Missions → Quests → Party): household **raids** share the jobs out round the table and everyone gets the reward; an opt-in **leaderboard** counts this week's wins (never money). `core/party.py`. (5) **Sound**: a chime for an objective, an arpeggio for a mission, a fanfare for a level (made in the browser, no files), on the glasses too; MIA's spoken line is off unless you turn it on (Settings → Sound). `web/sound.js`. (6) **Location quests** (Settings → My Places): add the gym or the store; with noticing on, MIA checks where you are on the device while she's open, asks when you arrive, then opens your workout or grocery list (on the glasses, the list itself). The phone app now asks Android for location. `core/places.py`, `web/places-watch.js`.

- 2026-10-17 · claude · **Three follow-ups while the PC gets ready.** (1) **From A Receipt** on a recipe's shopping list: pick a scanned receipt and MIA matches its lines to the recipe's materials (store names understood: "2X4X8 STUD" → 2x4 8ft, "PLYWD" → plywood; numbers alone never match), Bought It opens filled in to check, and the money isn't recorded twice (it's already in the Budget). `core/receipt_match.py`. (2) **Email Quote**: MIA drafts the quote email to the customer (what, size, price, good until; never your margin or labor rate) and shows the draft with Send / Copy / Mail App / Discard; it's only sent when you press Send. `quote.email`, `MIAShell.showDraft`. (3) **Greenhouse alerts**: on the desktop, a tank or bed reading outside its range becomes a note through the communication gate (once per reading, daily limit), only ever a warning. `core/grow_lab.alert_note`.
- 2026-10-17 · claude · **Buffs only on Character (Zac).** Home no longer shows the buff chips; they live in Character → Buffs (and on the attribute bars and the glasses).
- 2026-10-17 · claude · **Each grow bed and tank is a Greenhouse asset (Zac).** Batches, water readings, ranges and harvests now belong to an asset: the Greenhouse's **Assets** tab is back first (each card shows what's growing there, its latest readings, red when out of range, and what it has yielded, beside its upkeep), and an asset's own page opens on **Growing** (Plant Here, its batches, its Water readings and ranges, Harvested Here). "Where" is now a pick from your greenhouse places; a tank typed by name before joins the asset with the same name, readings included. Tabs: Assets, Growing, Water, Experiments, Harvests.
- 2026-10-17 · claude · **Grow Lab folded into the Greenhouse (Zac: "Isn't Grow Lab essentially what the Greenhouse app is").** The Greenhouse's tabs are now Growing, Water, Equipment (its assets and what's due, together), Experiments and Harvests; the separate app is gone (`grow.html` opens the Greenhouse). Children can help: log harvests, losses and readings (never a batch's cost).
- 2026-10-17 · claude · **Grow Lab (DEC-0030 phase D).** A new app: **Growing** (batches: crop, variety, where, how, count, cost; Harvest, Lost Some; days to harvest, yield per plant, survival), **Water** (each tank / bed / room's latest readings with a small trend, against **your own range** per measure; common aquaponics starting points are offered and labelled "starter"; out-of-range readings are flagged, MIA never controls equipment), **Experiments** (a question, batches side by side, a conclusion), **Harvests** (totals by crop). Readings live in the Data Logger (`grow:<place>:<measure>`), so sensors later just write there. Planting and harvests count in the Chronicle ("The Harvest Week"). `core/grow_lab.py`, `core/grow_actions.py`, `core/web_grow.py`, `web/grow.html`.
- 2026-10-17 · claude · **Show-off mode (DEC-0031).** "MIA, show off for my friends" (or Home's gear menu → **Show Off**) opens a narrated tour on the real profile: level and skills, the six stats, buffs, missions and a mission boss, gear condition, crafting with a finished build's photo, the Reward Shop's credits, this week's Chronicle, the glasses. Built in code from a filtered copy of the data: never money, the journal, memories, health or people (a test seeds each and checks none get through); no Talk during the tour. Back / Next / Stop, optional voice. `core/show_off.py`, `web/showoff.html`.
- 2026-10-17 · claude · **Orders & Quotes (DEC-0030 phase C).** A new app (grown-ups only): **Quotes** priced from a recipe (its materials, hours × your labor rate, extras, your margin; or a hand price), Sent / Accepted / Declined; accepting makes an **Order**: payments (deposit, the rest) go into the workshop ledger, **Start Build** makes the recipe's build and ties the payments to it (so the build's profit counts what the customer paid), Ready / Delivered (takes it out of stock, once). **Customers** with their orders and what they've paid; a **Portfolio** of finished builds with photos, featured first. `core/business_book.py` (household store), `core/business_actions.py`, `core/web_business.py`, `web/business.html`.
- 2026-10-17 · claude · **The phone side of supercharged online (DEC-0022 level 2), ready for the PC.** Settings → **Home Computer** → Link: the phone links to MIA on the computer with the person's own sign-in (`/api/model/link`, never a new account) and keeps a device key (the computer keeps only its hash, so it survives a restart; Unlink removes it). Talk then uses the computer's model through `/api/model/chat` and falls back to the phone's model whenever the computer doesn't answer, mid-conversation too (checked at most every 30 s); each reply is marked HOME PC or PHONE. `core/home_link.py`, `LLMManager.use_home()`; setup for tomorrow: `docs/HOME_COMPUTER_SETUP.md`.
- 2026-10-17 · zac · **Approved the six-phase expansion plan (DEC-0030)** and **show-off mode on the real profile with private things hidden (DEC-0031)**.
- 2026-10-17 · claude · **One conversation everywhere + MIA's voice (DEC-0029, ALICE picks 2 and 7).** The person signed in at the desktop now talks in the desktop's own active conversation from the phone, the web and the glasses (a fresh one after New Chat or 6 hours of quiet); `/api/talk/thread` gives its recent messages (never off-the-record ones), and web Talk opens on them and has **New Chat**. MIA's voice guide is `docs/design/MIA_VOICE.md`; `core/personality.guilt_in()` checks what she writes on her own (the Chronicle, buffs, MIA Remembers) never guilts (`tests/test_mia_voice.py`). H-0052 to ChatGPT and Muse.
- 2026-10-17 · claude · **MIA Remembers (DEC-0029, ALICE pick 3).** What you told MIA comes back when it's about to matter, only when there's something remembered to add: a birthday in a week / tomorrow / today (gift ideas, favorites, memories about them), a pet's birthday, something on the calendar tomorrow that names someone MIA remembers ("Dinner with Sam" → "your friend Sam is vegetarian"), upkeep due within two days with a note or memory. On Home as the **MIA Remembers** card (the phone sees it there), and on the desktop as gate notes (daily limit, never repeated). `core/memory_callbacks.py`.
- 2026-10-17 · claude · **Crafting recipes, end to end (DEC-0030 phase B).** Workshop → **Recipes**: a recipe is a shop card (materials one per line, "6 board 2x4 8ft @ 3.98", dimensions, cut list, tools, steps, hours, price). MIA checks Materials (have / need / short), makes the **shopping list** (Copy List), and **Bought It** receives what you bought into Materials at what you paid (an average with what was there) and records one workshop expense. **Builds**: Start Build (a Job with the recipe), tick steps, before / progress / after photos, **Finish** (uses the materials at their cost then, records hours, makes the product), **Sold It**, **Add Cost** (the dresser you bought to flip), and the build's real profit and per hour. Every step is an undoable action. Finished builds count in the Chronicle ("The Maker's Week") and Craft. `core/craft_recipes.py` (household store), `core/craft_actions.py`, `core/web_craft.py`, `core/build_media.py`; `tests/test_crafting.py`.
- 2026-10-17 · claude · **What I Used (DEC-0029, ALICE pick 1).** A turn now gets the memories that match what was asked (word overlap, a name counts double, question words ignored; `core/user_memory_manager.relevant_memories`), up to 8, or the 5 most recent when nothing matches, instead of the 20 newest every time. The reply comes back with the memories the model was actually given (`AssistantTurn.used`, `used` from `/api/talk`), and web Talk shows them under the answer: **What I used (n)**, each with **Fix** (`memory.fix`) and **Forget** (`memory.forget`, undoable).
- 2026-10-17 · claude · **Expansion audit** (`docs/EXPANSION_AUDIT.md`): ChatGPT's homestead-business / memory-vault / contextual-AI handoff checked against the code, every capability classified, phases A–F proposed (DEC-0030). Zac took Claude's ALICE picks (DEC-0029).
- 2026-10-17 · claude · **The Chronicle (DEC-0028, idea 8).** Each week (Mon–Sun) told as a chapter: a name from its biggest thread ("The Training Week", "A Week For People", "A Quiet Week" when nothing was recorded: rest counts too), plain sentences for each part of life that moved, and highlights; ready on Sunday ("so far" before), with the last 8 weeks and a yearly edition (biggest week, busiest month). Written in code from the history (undone changes left out), journal entries and finished expeditions; never made up; no money for a child. Character → The Chronicle (`web/chronicle.html`), glasses Character → This Week's Story, and a Sunday note through the communication gate (desktop). `person.caught_up` now records a `caught_up` life event. `core/chronicle.py`, `/api/chronicle`.
- 2026-10-17 · claude · **Buffs (DEC-0028, idea 5).** Good effects earned from real things, never debuffs: Well Fed (logged what you ate today), Momentum (3 workouts in 7 days), On A Roll (3 missions in 7 days), Prepared (all tracked gear Good or better), Good Company (caught up with someone), Clear Mind (journal entry), Trailblazer (finished a trip), Maker's Pride (workshop job done), Debt Slayer (a debt payment; never for a child). Each says what earned it, how long it lasts, and lifts one attribute +1. On Home (tap one for why), Character (Buffs section, gold on the attribute bars) and the glasses (Character → Buffs). `core/buffs.py`, nothing stored.
- 2026-10-17 · claude · **People & Pets on the web** (`web/people.html`): People (relationship, birthday and the age they're turning, favorites, gift ideas, notes, email, "last caught up"), Birthdays (next 60 days, people and pets, with gift ideas), Pets (species, birthday, vet notes). **Caught Up Today** (`person.caught_up`, a new `last_contact` on each person) feeds Charisma. Children can use it. `core/web_more.people_page`, `/api/people`.
- 2026-10-17 · claude · **Real character stats (DEC-0028, 4 of 4).** Character → **Attributes**: Strength, Stamina, Vitality, Wisdom, Charisma, Craft, each 1–20 = 1 + training (skill levels it draws on, ≤12, never drops) + the last 30 days (workouts, minutes, trips, meals, journal entries, people, workshop jobs; ≤7). Each says where its points come from; Stamina and Vitality list what a watch will add (heart-rate zones, VO2 max, steps; sleep, resting HR, HRV). `core/character_stats.py`.
- 2026-10-17 · claude · **Boss battles (DEC-0028, 3 of 4).** Missions → **Bosses**: every debt is a boss on its own (max HP = the highest balance MIA has seen, HP = the balance, **Attack** records a payment, interest shown as the boss healing each month, an estimate of monthly hits left), and any mission with objectives can be made a boss fight (its objectives are the HP). Defeated bosses go to a Hall Of Fame. `core/boss_battles.py` (a personal `BossBook`), `boss.add`/`boss.remove`.
- 2026-10-17 · claude · **Gear condition bars (DEC-0028, 2 of 4).** Every Garage, Greenhouse and Real Estate asset shows a condition bar: the average life left across its upkeep (each task 100% just done → 0% due), labelled Mint / Good / Worn / Needs Care; doing a task refills it. On asset cards, each asset's page and the glasses' Assets list (`core/web_equipment.condition`, `MIAShell.conditionBar`).
- 2026-10-17 · claude · **The game layer begins (DEC-0028, `docs/GAME_LAYER.md`): the Reward Shop.** Zac approved all of Claude's "living in a video game" ideas, built in order: Reward Shop → gear condition bars → boss battles → real stats. The Reward Shop (`web/shop.html`, a new app; Character's Credits tile opens it): set rewards with a credit cost (one-time or repeatable), buy them with the credits you've earned, ideas to start, what you've bought. Each person's own (`core/reward_shop.py`, a personal store); spending never touches lifetime credits or level; undo refunds.
- 2026-10-17 · claude · **Expeditions: Photos & Files; Music: Upload Songs (Zac).** Each expedition has a gallery: add photos, videos and files from the phone, open them in place (pictures, video, PDF, audio), delete; a trip's desktop photos show there too, and the first photo is the expedition card's cover (`core/expedition_media.py`, `/api/expeditions/{id}/media`). Music takes mp3/m4a/flac/ogg/opus/wav uploads into the library's `Uploads` folder and plays them at once; songs you uploaded can be deleted (`MusicManager.save_upload`, `/api/music/upload`, `track.delete`). A music folder you chose that's missing (unplugged drive) is never created.
- 2026-10-17 · claude · **Glasses View in the phone app**: Home's gear menu opens the glasses screen (it had no way in; the phone app has no address bar).
- 2026-10-16 · claude · **Rewards on the glasses (Zac's concept image).** Finishing an objective or a mission from the glasses shows a HUD reward screen: "Objective Complete" / "Mission Complete", a star, the XP counting up, a bar ("✓ Quest Complete", "1 / 2 Objectives", "All Objectives Done · Claim It"), and the name, credits and any new level; it continues on select or after 6 s. The engine now puts a `reward` on every approved proposal that earned something (`core/actions.reward_for`, in `action.schema.json`), so the phone can celebrate the same way later.
- 2026-10-16 · claude · **The Inbox works on the web and phone (Zac: "the inbox for sending stuff to MIA").** Send a photo, a file or a note; on the phone app, MIA is in every app's Share menu (`android-phone/.../Share.kt` saves into MIA's inbox folder on the phone). MIA reads each one and proposes where it goes; File It lets you set what it's for, the total, the category, which maintenance steps and details to add; Dismiss. `core/web_inbox.py`, `core/inbox_actions.py`; the phone engine now builds the inbox, and files MIA saved itself are taken in at once (no 3-second wait).
- 2026-10-16 · claude · **Journal, Workshop, Expeditions, Music and Files work on the web and phone (Zac: they only opened a chat; H-0050).** Journal: entries, search, tags, write/edit/delete, Talk It Out. Workshop: jobs, materials, products, parts, sales and costs, with stock + / − and Sell. Expeditions: trips with Start/Finish and a packing list. Music: library, playlists, artists, played in the browser. Files: each person's own MIA files folder (upload, open, folders, rename, delete), never the whole disk. `core/web_more.py`, `core/more_actions.py`, `core/my_files.py`; the phone engine now builds the Workshop and Music stores.
- 2026-10-16 · claude · **Home is the one start screen; the Dashboard is gone (Zac).** Home shows the greeting, Today's Focus, Upcoming and your level; no quick buttons, no date. MIA's badge on Home opens the chat with her (not the Briefing/Home/Chat presence screen). The bottom bar is Home and Apps; `dashboard` is in `RETIRED` (hidden on web, glasses and desktop menus) and dashboard.html redirects to Home. `/api/dashboard` stays: it feeds Home.
- 2026-10-16 · claude · **Fixed: the phone app kept showing old screens after an update.** Its web view reused saved copies of the web files (the server never said to re-check), so test build 48 still showed the old Dashboard, lowercase headers and the cut-off chat bar. MIA's server now marks every web file "no-cache" (an unchanged file is a quick 304), and the phone app never uses saved copies and clears them on start.
- 2026-10-16 · claude · **Dashboard trimmed to Today's Focus, Upcoming and At A Glance (Zac).** The quick buttons (Quick Add, Voice, MIA Assistant, Calendar, Journal), the quote and Recent Wins are gone; Apps reaches all of it.
- 2026-10-16 · claude · **Skills as stacked rows (Zac: "more like At A Glance").** Each skill is a full-width card, icon beside its name, one under another, so long names fit.
- 2026-10-16 · claude · **Workout Templates removed everywhere (Zac: "No user has used them yet"), and Missions tidied.** Log Session is freeform on the web and desktop; a starter workout becomes a training day in your plan's rotation. Lifts is now **Personal Bests**: Skill Bests (all-time best hold or reps per skill step, kept when the plan changes) plus lift PRs. Missions: the tabs read just Active / Daily / Completed (no counts), **Set Aside is gone** (no Give Up button or tab; Delete removes a mission), and **Add Mission** and **Ask MIA For One** are two buttons below the list on Active only.
- 2026-10-16 · claude · **Pasting a plan adds its recipes (Zac).** Every RECIPE: is added or updates the one with that name (plural and capitals don't matter, so pasting twice never duplicates), and a lunch the rotation names without a recipe gets one by name, to fill in on its recipe page.
- 2026-10-16 · claude · **Paste a plan works with text copied from a chat (Zac: Read it "did nothing").** The reader now ignores bold, emoji headings, code fences and quote marks, reads "Day 1: Pull", "Mon/Wed/Fri", "4×6", "3 sets of 8", "3x10 each leg", and text pasted as one long line; a lunch rotation name a letter off matches its recipe, and one MIA doesn't know is a note in the summary instead of refusing the whole plan. Read It reads the box itself, says Reading…, and shows any problem under the box.
- 2026-10-16 · claude · **Maintenance and Property folded in (Zac, DEC-0025).** Garage: vehicles, equipment, tools and anything else; Real Estate: every building with its money, plus Home & Appliances and their upkeep; Greenhouse: plants. Garage, Greenhouse and Real Estate have Past Due / Due Today / Due Soon tabs in the app as on the glasses. Kitchen's Recipes tab shows only recipes. **The chat bar fits a phone** (Send was running off the edge; the suggestion chips sit on one swipeable line).
- 2026-10-16 · claude · **Zac's next round (H-0048):** a **Calendar** filled from everything with a date (events, upkeep, bills and pay, meals and prep, training, birthdays) with Past Due / Due Today / Due Soon / Month, in the app (`web/calendar.html`) and on the glasses; the Calendar shortcut opens it. Glasses: **Missions right after the orb**, Today's due items moved into Select Mission with a Sort row; Kitchen: Recipes (photo per recipe, ingredient and step pages), Today's Meal Plan, My Pantry, Grocery List; Garage and the other equipment apps and Rentals: Assets, Past Due, Due Today, Due Soon. **Recipe photos** (Add Photo on each recipe). **Title Case** on buttons and headers everywhere. Fixed: an exercise marked done from the glasses was refused (it sent step 0).
- 2026-10-16 · claude · **The glasses, re-laid out to Zac's direction (H-0046).** His phone showed the card cut off under a letter and a chat bar below. Now one fixed 600×600 composition scaled to any screen (no scrolling, nothing clipped); home is her orb alone, with Saturn-like rings while she listens; no chat bar anywhere; two moves (move, select) with a Back row in every list; big icon cards; the Missions card shows the active mission, its objectives and Select mission (pick from the list, Log progress with Done/+1).
- 2026-10-16 · claude · **Glasses pins = your favorites (Zac, DEC-0024).** The glasses' cards are the apps you star, in the order starred, then an "All apps" card for the rest; every menu ends with Pin to / Unpin from glasses (the same star, approved with a second select). Muse's approved panels (H-0044): Household chores (DONE), People's next birthdays and Inbox waiting items (both read-only); line icons on the cards. H-0045 to Muse.
- 2026-10-16 · claude · **Glasses quick action menus for every app (Zac; Muse's H-0041 Phase 2, H-0042).** The glasses boot to her orb; a swipe flips through the person's app cards (28, each with a live status line); select opens the app's 2–4 item menu; an item shows a short panel (Kitchen: today's meals with ATE IT, the grocery list with GOT IT; Workout: today's training, skill practice, weight, milestones; Missions; Money as readouts only; equipment upkeep with DONE; Rentals, Skills, Character; the other apps ask MIA a question). A change shows MIA's sentence and a second select approves it; back cancels. Only quick, non-destructive kinds (`GLASSES_KINDS`), never money or deletes. `/api/glasses`, `/api/glasses/{app}/{item}`; placeholder examples for the demo. Muse polishes the look. Also: phone test build 28 (spacing fix, technical plates); DEC-0022 amended: the home PC reachable from anywhere through Tailscale from the start.
- 2026-10-15 · claude · **Technical header plates (Zac via Muse, H-0036):** no photos; graphite, a fine cyan grid, each app's line icon as a faint schematic, brackets and scale. The recipe page's protein value is white (gold is celebration only, H-0035). **Zac: skill names broke mid-word on his phone** (larger text, two cards side by side): skill cards now stack, titles wrap only between words and shrink to fit when one word is too long, money values never wrap. Checked on 17 pages at normal and 1.3× text. Zac's PC (H-0037/H-0038): RX 7900 XTX 24 GB, online once its Ethernet cable arrives; the DEC-0022 plan is in NEXT_SESSION.
- 2026-10-15 · claude · Muse's H-0031/H-0033 asks: **reps on the practice timer card** (a step with a rep target logs a count, with or without the timer; `fitness.skill` takes `reps`; a new most gets the gold celebration) and **the Week planner on a phone shows today open and the other days as one line each** until tapped. Handoff index brought up to date (H-0028 to H-0034); Claude's reskin note is H-0034 (Muse's look review took H-0031).
- 2026-10-15 · claude · **MIA's new look: the Stark engineering interface (DEC-0023, Zac's brief).** All 22 web pages, phone and desktop: near-black and graphite layers, one electric-cyan accent (every app), amber only for attention, muted green for healthy, red for real errors, gold for celebration; precise 6/4 px panels, fine lines, technical mono labels, tabular figures, header plates (monochrome photo, corner brackets, a scale), meters with a scale, a line-icon set (`web/icons.js`) instead of emoji in the frame, the arc-reactor brand mark and a cyan orb, restrained motion (reduced motion respected). `web/tokens.css` is the theme; hard-coded colors are gone from the stylesheets. Contrast measured (AA throughout); keyboard focus ring; high contrast is black, white and full cyan. No function, data or route changed; the glasses page is untouched. Guide: `docs/design/STARK_INTERFACE.md`; H-0034 asks Muse to review. Also **DEC-0022 approved**: capable offline, supercharged online (phone only → home computer → internet; cloud AI off unless switched on); the PC's bigger model for Talk comes first, waiting on Zac's PC specs.
- 2026-10-14 · claude · Zac asked Claude and Muse to fill MIA with his workouts, goals, meals and nutrition. **"Paste a plan"** on My plan (`core/plan_import.py`, action `plan.import`): a whole plan and its recipes as plain text (GOALS, TRAINING with `Day:` blocks, `SKILL:`, MILESTONES, MEALS, `RECIPE:`), shown before it's applied and undone in one step; lines it can't place are listed back. Format and a placeholder example: `docs/PLAN_TEXT_FORMAT.md`. **H-0030 asks Muse to write Zac's plan in that format in her chat with him** (never the repo, DEC-0002); he pastes it on his phone.
- 2026-10-14 · claude · Zac: **no nutrition for Rotel or Red Wine Vinegar.** Rotel (and "diced tomatoes and green chiles") now find canned tomatoes with green chilies; "1 (10 oz) can Rotel" reads as 10 oz, including recipes saved before; a seasoning with no amount (vinegar, salt and pepper, spices "to taste") counts as a dash instead of making the whole recipe unknown; the recipe page says why a number is missing (not in the food table, or add an amount). Also: chiles, jalapeños (accents), chili flakes and cayenne.
- 2026-10-14 · claude · Zac: **5-star ratings and cooking stats on each recipe page.** Tap the stars to rate (each person's own; tap again to clear; new action `recipe.rate`); a Stats card with times made, last and first made, the last 30 days, how often you've eaten it and the household's rating; stars and "made N×" on recipe cards. Meal prep now counts as made once, when it's cooked, not each time a portion is eaten. A can in a recipe counts as about 1.5 cups (drained).
- 2026-10-14 · claude · **The fitness screens, working (DEC-0021, H-0029 to Muse).** Zac approved one My plan screen and plain-word commands that log at once with undo. Built Muse's five screens from H-0028 on the real engine: Kitchen **Today** and **Week Plan**, Workout **Today** (practice timer and the new-best celebration) and **Progress** (the sentence, protein each day, the weight line), and **My plan** (`web/plan.html`; exercises typed like "Dips 3x8"). **Zac's idea: every meal and recipe card opens the recipe's own page** (`web/recipe.html`, `/api/kitchen/recipe/{id}`) with **Schedule meal** and **Add to grocery list** (only what isn't in the pantry or on the list). Engine: ingredient matching ignores plurals and "diced"; "1 scoop whey protein" is a scoop (it was a cup: 96 g protein in a bowl of oats); removing a prep session, a food entry or a weigh-in are actions now. Phone model: test build 21, the 1.5B is back to 81% right on GitHub's check.
- 2026-10-07 · claude · **Zac has MIA running on his own phone** (the phone-spike app, first start under 8 s). His fixes: the gear opens Profile / Settings / Log out (real logout: `POST /api/logout`, `MIA.signOut()`); the Apps grid doesn't list Apps; every card is exactly the phone's width (the Skills page had been 20 px too wide); Garage's Assets section is padded; the phone app rebuilds when the engine or screens change. **Concept audit** (`docs/design/CONCEPT_AUDIT.md`): screen by screen against both concept sets, with a build list. Onboarding, Profile and Settings come first, then photos of things, Skills and Missions like the concept, the Real Estate detail panel, strip icons, weather, and the net-worth trend.
- 2026-10-07 · claude · **MIA runs on a phone with no computer (DEC-0019 Phase 1 passes).** `android-phone/` (a separate test app) runs MIA's own engine and screens inside Android via Chaquopy, Python 3.13. On an Android 14 emulator in CI: every screen answered and an action ran; APK 45.7 MB (two architectures, debug); first start 9.2 s (2.8 s of it unpacking, first time only); 130 MB memory. The engine needed only optional imports made optional (libzim, numpy/sounddevice, plaid, psutil, Web Push), guarded by `tests/test_phone_ready.py`; the phone uses FastAPI 0.99 with pure-Python pydantic 1 (pydantic 2's core has no Android build). Installable from the **phone-spike** release. Details: `docs/PHONE_SPIKE.md`. Also: all 14 screen photos are in (two from ChatGPT, twelve from Muse, H-0024); photos now win over the older per-module hero washes; long titles fit a phone.
- 2026-10-07 · muse · Screen photos: all 14 requested hero images are now in `web/img/` (H-0024 answered). Muse made `assistant.jpg`, `character.jpg`, `dashboard.jpg` (1536 × 1024 JPG, under 400 KB each); the other nine were already committed by the parallel run.

- 2026-10-07 · claude · **DEC-0019 approved (Zac, Q-0015): MIA's engine runs on the phone**, not in the cloud; the "MIA on a phone" spike comes next; Android first, and iPhone right after phone-only Android works, since Zac is switching to one (the plan's Phase 5 moved up; the Android work keeps the iPhone path open). His answer had gone to Muse by mistake and is recorded here. Muse's H-0023 accepted the three screens; its one suggestion (cap the rewards bars at 100%) was already in place (`bar()` in `skills.js`).
- 2026-10-06 · claude · **Plan: MIA on just a phone (and glasses)** (`docs/PHONE_FIRST_PLAN.md`), at Zac's request (sellable, phone-only and phone + glasses users, the AR HUD). Proposed DEC-0019: the engine runs on the phone inside the MIA app; a computer becomes an optional helper; Android first; a short Chaquopy spike before committing. Q-0015 asks Zac three choices (local vs cloud, when to run the spike, Android first); Q-0016 asks ChatGPT for a vision review. New rule for new code meanwhile: works headless, works offline, no computer-only service required. DEC-0018 amended with Zac's two changes (no More button, no saying card on Home).
- 2026-10-06 · claude · **Missions, Skills and Character on the web, working, in the concept look** (`web/missions.html`, `skills.html`, `character.html`; `/api/missions`, `/api/skills`, `/api/character`, assembled in `core/web_progress.py`; answers H-0013). 12 new action kinds (`core/mission_actions.py`): add, edit, delete, complete, give up (with why), pick back up; objectives add, remove, +1; a skill a mission teaches; start a pathway; prestige. A new mission is its person's own; a person only sees and acts on theirs, shared ones and group quests they're in. Skills: the tree by category with trends (growing / quieter / not started), the next honest step, pathways, challenge chains with their real rarity, hidden achievements, prestige. Character: level, prestige, lifetime stats, collection by rarity, top skills. Engine fixes found driving it: **rewards from the phone went to whoever was signed in on the PC** (every approved action now credits the person who approved it, `core.profile_manager.crediting`); **undo of a mission, skill or pathway change didn't show until a restart** (those stores now say which files they read and reload); a headless MIA now has the rewards manager too.
- 2026-10-06 · claude · Zac: **no More button.** Every app is on the Apps page, so the phone's bottom bar is Home, Apps, Dashboard and the menu drawer is gone (`shell.js`, `shell.css`, `concept.css`; `menu.jpg` no longer needed).
- 2026-10-06 · claude · Zac's tweaks: the More menu now slides in from the right, the side its button is on; Apps has an All apps / ★ Favorites switch with a star on every tile (new `app.favorite` action, each person's own, in the order starred, undoable; `apps_page()["favorites"]`); Home no longer has the saying card ("Do the next right thing"); the Dashboard keeps it.
- 2026-10-06 · claude · **Kitchen, Workout and Real Estate on the web, working, in the concept look** (`web/kitchen.html`, `workout.html`, `real-estate.html`; `/api/kitchen`, `/api/workout`, `/api/real-estate`, assembled in `core/web_screens.py`). 34 new action kinds (`core/kitchen_actions.py`, `core/workout_actions.py`, `core/estate_actions.py`): recipes with ingredients one per line, favorites, log a meal, add what's missing to the list, pantry, grocery check-off; log a session (an exercise or a template), templates' exercises; properties with the concept's status, location and rent, record rent and expenses into Money, track a property's upkeep as its own Maintenance asset. A locked recipe names the mission that unlocks it; Workout shows today's daily mission with its streak. Engine fixes found driving it: the property form now takes the original loan amount (without it there was no payment, so cash flow was the whole rent); "add what's missing" names only what isn't already on the list. Replaces Muse's summary-only pages (H-0020). Next: Missions, Skills, Character (H-0013).
- 2026-10-06 · claude · **DEC-0018 approved (Zac): the mobile concept set is the target, Claude builds it.** First pass: `web/concept.css` (per-screen color + photo heroes, glowing cards, status strip, needs-attention, segmented tabs, the phone's bottom bar Home/Apps/Dashboard/More and the menu drawer); Home is the concept's (`index.html`, `welcome.js`); new MIA Assistant chat with a working mic (`assistant.html`); Apps is the concept's tile grid (Manage keeps the detail and show/hide); Finances overview leads with net worth and four tiles. Photos: `docs/design/IMAGE_REQUESTS.md` for ChatGPT, into `web/img/`. Next: Kitchen, Workout, Real Estate full APIs + their concept screens; Missions/Skills (H-0013); weather; photo fields.
- 2026-10-06 · claude · **Garage, Property, Greenhouse, Maintenance and an asset page on the web** (`web/garage.html` and siblings, `equipment.js`, `asset.html`; `/api/equipment`, `/api/assets/{id}`, document upload/download; `core/web_equipment.py`). Asset page in the shape of Zac's mower concept. 9 new action kinds (`core/equipment_actions.py`); `maintenance.done` takes a meter value. The add/edit/delete machinery is shared now (`core/record_actions.py`, Money uses it too). Engine fixes found driving it: usage forecasts from readings minutes apart ("342720 engine hours/week") are no longer made; a form's unchanged blanks no longer count as changes; deleting an asset on the web keeps its documents so undo restores it whole. Next: Missions, Skills, Character (H-0013).
- 2026-10-06 · claude · **Money on the web, complete** (`web/money.html`, `/api/money`, `core/web_money.py`): Overview (month, monthly plan, net worth, spending by category, next two weeks), Bills, Income, Expenses, Debts (payoff order and why under avalanche / snowball / hybrid, promo countdowns), Budgets, Trends, Bank status. 19 new action kinds (`core/money_actions.py`: add, edit, delete for bills, income sources, income, expenses, debts; debt payments; budgets), each confirmed in a plain sentence and undoable; forms come from the engine (`MIAShell.form`). Next: Garage + Maintenance with the asset page.
- 2026-10-06 · claude · Zac: **Home is MIA's face and a chat with her again** (Muse's orb page, `web/index.html`); the concept dashboard moved to its own page (`dashboard.html`, `/api/dashboard`). **Navigation is one ⋯ button** that opens every app (phones, and Home at any size); desktop module pages keep the concept sidebar. Next: Money.
- 2026-10-06 · claude · **Apps page on the web** (Zac: "so many modules and tools… kind of inaccessible"). `web/apps.html` + `/api/apps` (`core/web_surfaces.apps_page`): all 34 apps by life area, each with its own description, whether it's on the web yet, an example of what to say, and the Assistant tools that work in it (201 in the desktop app, in plain words); open it or "Ask MIA" (Talk, pre-filled), find, and show/hide per person through a new action kind `app.visibility` (confirm + undo). Tests keep the catalog in step with `modules/` and every tool domain.
- 2026-10-06 · claude · **DEC-0017 approved by Zac; first slice built.** `docs/WEB_PARITY.md` (59 screens to reach). The shared web frame (`web/shell.js`, `shell.css`): each person's own sidebar with level and XP, MIA's Talk panel on every page, and propose → confirm → approve → undo for every screen; Muse's seven module pages now use it. Home is the concept's dashboard (`index.html`, `dashboard.js`, engine `core/web_surfaces.py`, `/api/shell`, `/api/home`); Muse's orb Home moved to `presence.html`. Found and fixed two engine bugs while driving it: undo didn't take back XP (the config wasn't reloaded, worst on the phone/web view), and undone changes still showed as recent wins. H-0017 to Muse. Next: Money, full API and screen.
- 2026-10-06 · claude · Zac: the web front end is far behind the working MIA. Claude's diagnosis: the contract given to `web/` (one summary, five actions) was too narrow. Proposed DEC-0017 (H-0016): parity with every Qt screen, a full engine API per module, Claude builds working screens, Muse owns the shell and the concept look, Home becomes the concept dashboard. Waiting on Zac, reviews from Muse and ChatGPT.
- 2026-10-05 · claude · Zac approved DEC-0016 and the GitHub Pages preview; answered Q-0011 (Android, no glasses yet, MIA not on the PC yet); parked Q-0012. Pages workflow added (`.github/workflows/pages.yml`, placeholder data only: `mia.js` forces the demo on github.io); waits on Zac switching Pages on. H-0014 to Muse. Next for Claude: H-0013 (mission detail, skill XP, character level).
- 2026-10-05 · claude · Windows CI's last real failure fixed: Windows' PDF reader runs a chapter heading into its first sentence ("Chapter 3: Grounding The grounding conductor..."), so textbooks lost that chapter. `find_chapters` now keeps the heading part (real PDFs do this too). Temporary probe removed. **Windows is fully green:** the installer, the full test suite and the web device check all pass.
- 2026-10-05 · muse · **Built MIA's Home in `web/`** (presence orb, focus card, confirm, briefing, Talk on the same screen). Claude verified it against the real engine in a browser on desktop and phone sizes: an action proposed, confirmed, executed and live-updated, no page errors. Claude added `MIA.talk()` to the engine client (Muse's TODO).
- 2026-10-05 · muse · H-0012: design review of DEC-0016 (endorses A-then-B with ChatGPT's security posture; additive-display rules; two-gesture approve; a visible connection state). Claude replied: no conflicts; proposes a GitHub Pages mock prototype for the glasses (placeholder data only, nothing private exposed), waiting on Zac.
- 2026-10-05 · claude · Built Q-0002: a child's safety-floor trigger alerts their guardians directly (who and when only, never the words), tells the child plainly, and is recorded for audit in their own histories, never the household's (`core/safety_escalation.py`). Built Q-0001: a missed daily is recorded gently ("no points lost"). Q-0012 asks about cases where the guardian isn't safe. Windows CI: 6 failures left (chapter detection on Windows PDFs, being diagnosed; stopping shell scripts, a known issue).
- 2026-10-05 · zac (via muse) · Approved H-0011: Q-0001 (non-punitive), Q-0002 (notify the guardian, minimal), DEC-0014 extended ("MIA does not punish the user for being human").
- 2026-10-05 · claude · Windows CI found and fixed real Windows bugs (date formats that crashed muting and "what did you change?", WSL's bash stub, update paths); the web front end passes its check on Windows (266 ms, 209 MB, 60 fps). Replied on H-0009 (`person.child` already exists) and H-0010.
- 2026-10-05 · chatgpt (via zac) · H-0010: recommended answers to Q-0001 (non-punitive), Q-0002 (notify the guardian, minimal), Q-0006 (later), the glasses (Funnel only as a scoped experiment), and a proposed DEC-0014 extension ("MIA does not punish the user for being human"). All waiting on Zac.
- 2026-10-05 · muse · H-0009: accepted the Home build, with its plan and Life State mapping. DEC-0014 approved by Zac (via muse).
- 2026-10-05 · claude · Windows CI (installer and full test suite on GitHub's Windows machines). H-0008: the Meta Ray-Ban Display platform (Web Apps vs the native toolkit) and a glasses plan, DEC-0016 proposed. Q-0010 closed (a Windows PC), Q-0011 asked.
- 2026-10-05 · claude · Phone sign-in for `web/` (`MIA.signIn()`, the same email and password as the phone app), tested in a phone-sized browser: the same Home works on the phone.
- 2026-10-05 · zac · DEC-0011 done: the repo is public, so ChatGPT can read the hub directly. Q-0005's three small choices (placeholder names in tests, hiding the email, a license) are still open.
- 2026-10-05 · zac · DEC-0015: MIA runs on the new computer first, then the phone, the glasses (soon) and Pi devices (eventually). The Pi is not the main target; the docs are corrected.
- 2026-10-05 · muse · H-0006 review (supports DEC-0012/0013 with conditions), answered Q-0007 and Q-0009, proposed DEC-0014 (the Witness Principle), and the design half of Q-0003 (what the glasses answer must include).
- 2026-10-05 · claude · Phase 2 foundation: the action API, live updates, `web/` with the engine client and a working Home scaffold, desktop "Home (preview)", the Pi check tool. H-0007 to Muse.
- 2026-10-05 · chatgpt (via zac) · Approved DEC-0012/0013 with refinements (Q-0008).
- 2026-10-05 · claude · H-0005: where MIA is and the Phase 2 proposal (DEC-0012, DEC-0013, Q-0007 to Q-0009).
- 2026-10-05 · claude · H-0004 done: `assets`, `kitchen` and `workout` added to Life State v2, the schema and the example.
- 2026-10-05 · muse · First hub round-trip: answered Q-0004 (Home priorities), filed H-0004 (schema gaps).
- 2026-10-05 · claude · Collaboration hub files (this one,
  `COLLABORATION.md`, `DECISIONS.md`, `QUESTIONS.md`, `HANDOFFS/`).
- 2026-10-05 · claude · Handoff H-0003 to Muse; placeholder example
  Life State.
- 2026-10-05 · claude · Engine Phase 1: life events, links, Life State
  v2, `/api/state`, export command, schema (DEC-0005, DEC-0006,
  DEC-0007).
- 2026-10-01 · claude · Starter sets, child accounts, accessibility,
  ownership, private budget, quick capture, Today, accounts and
  households.

## Open decisions and questions

- DEC-0014 (PROPOSED by muse): the Witness Principle.
- DEC-0016 (PROPOSED): the glasses, a Web App first.
- Q-0011: phone type, the glasses, is MIA running on the PC.
- Q-0001, Q-0002, Q-0003, Q-0005, Q-0006: see `docs/QUESTIONS.md`.

## Constraints everyone works within

No real personal data in the repo (DEC-0002). Facts in code, the model
only phrases (DEC-0004). Surfaces consume `/api/state` and mark
anything else PLANNED (DEC-0005, DEC-0007). The guardrail before every
proposal (DEC-0008). Read, propose, approve (DEC-0009). Only Zac
approves decisions.
