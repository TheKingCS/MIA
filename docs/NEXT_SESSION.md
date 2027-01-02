# Next Session: Where We Left Off

The running to-do list between Claude sessions. Claude's cloud sessions
start from a fresh copy of this repo with no memory of past chats, so
**anything not written here is forgotten.** Start a session with "read
docs/NEXT_SESSION.md". Update it at the end of each session.

*Last updated: 2026-12-16 (page looks, the two dashboards, computer and phone help, the Echo's speaker program)*

**Homestead dashboards (Zac, 2026-12-16):** built (DEC-0313, see below); the images aren't in the repo because they show his town.

**Tonight with Zac (2026-12-16):** (1) the Echo: DEC-0316, wipe Amazon's software (the Alexa skill, DEC-0315, was
rejected and its code taken out). Find the model first, keep it off Wi-Fi, pick the unlock route in docs/ECHO_PLAN.md;
MIA's part is written (commit 1 before bd499a06): devices/speaker/mia_speaker.py pairs like MIA Pocket and talks to
/api/pocket/v1/voice; left for the real Echo: its button's input device, mic/speaker names, lights, wake word, boot.
(2) The ChatGPT
comparison: `python -m tools.compare_answers work\compare\questions.txt --out mia_answers.md` on the PC (needs
Ollama); the file opens with the brief for ChatGPT. The style instruction ChatGPT writes changes only answers marked
"the model"; wire it into build_system_message (core/assistant_chat.py) as a base tone line, and change the wording of
the "her code" answers it flags in code.

**Done from Zac's answers (2026-12-16):** DEC-0314's answers 3 to 5 (commit f7cc9ecd, core/calm_checks.py): the
listed everyday sentences get calm answers, limp and collapsed only for people and animals, a small kitchen cut gets
first aid. Answer 1's first part, scam spotting, is built too (commit 6270a7d0, core/scam_check.py: "is this a
scam: ...", the Inbox's Is This A Scam? and Scam Check). Computer and phone help is built too (commit ea49c275, core/tech_help.py): about 40 everyday questions (frozen PC or phone, slow Wi-Fi, printer, storage, backups, passwords, 2FA, lost phone, charging) answered from its table; "Excel is not responding" gets the frozen-program steps, never the emergency reply. Windows run 49803194173 checks it.

**Page looks and the dashboards built (2026-12-16):** DEC-0312 (commit 37a44c5b): each area wears its own theme
(core/themes.AREA_LOOKS: Garage and Smart Devices the new Steel, Homestead/Kitchen/Businesses walnut and parchment,
Dashboard Aquatic...), a picked theme overrides every page, "Each Page's Own" (Studio's first tile, Settings, or "back
to each page's own look") goes back. DEC-0313 (commit 0961837e): core/homestead_boards.py, web/homestead-board.html
(the Homestead subdashboard's page now) and web/maker-board.html (first in Businesses), each led by today's ring
(daily missions for today plus tasks due today). Zac to try on the PC: if he once picked Aquatic himself it still
overrides; tap Each Page's Own. Left: each area's own painted art, season yield goals, supply capacities, star
ratings, the farm photo and script headings (Muse), weather in the dashboard header.

**2026-12-10: salvage builds and improvising (DEC-0310, Zac: "yes build it, start with the water side").** Plan
`docs/SALVAGE_BUILDS_PLAN.md`. **S1 (water) built:** core/water_sums.py (suction lift by elevation, Hazen-Williams
friction on schedule 40 inside diameters, head, watts, pulleys, ram pump, tank pressure, hand and bike pumping, water
needs, roof catchment), core/salvage_parts.py (pumps, tanks, drums, totes, radiators, hoses, bike, car battery,
motors, small engine: what each really is, needs, limits, never-for, dangers, prep), core/improvise.py (`rig_water`,
`salvage_part` in the Power app, observe: his job read from his words, each pump judged in numbers at its operating
point, what works instead at that depth, safety stops first). Tests: tests/test_improvise.py. **S2 built:** "Rig water
from salvage" (core/salvage_water_path.py), a five-stage program in Water and power, each stage finished by evidence
(depth and flow counted). **S3 (the windmill) built:** core/wind_sums.py (the wind's power, rotor speed, cut-in,
step-up, a month's kWh, wire for the run) and the tool `rig_wind` (Power app, observe): tower, brake and dump load,
blades and furling said first; a treadmill motor gets its step-up and diode, a direct-drive washer motor its
rectifier, a car alternator is told it's a poor wind generator. **S4 built:** his land from his records
(core/improvise.land_records): "the water in my well is 30 ft down", "my creek drops 6 ft", "average wind here is 11
mph", "my battery bank is 24 volts" are kept (set_preparedness) and used when he leaves them out. **Windmill
walkthrough built:** "Build a windmill from salvage" (core/salvage_wind_path.py), five stages in Water and power, each
finished by evidence (his average wind, the generator's volts spun at a known speed, the first charge's amps counted).
**S5 started:** solar water heating (core/solar_heat.py, `rig_hot_water`) and pedal power (core/pedal_power.py,
`rig_pedal`), a rocket cookstove (core/rocket_stove.py, `rig_rocket`) and a gravity sand filter (core/water_filter.py,
`rig_filter`): S5's list is done. **S6:** power from a creek (core/hydro_power.py, `rig_hydro`), with his creek's
flow kept beside its fall ("my creek runs 40 gallons a minute"). **S7:** "what could my land give me?"
(core/land_options.py, `land_options`): his well, creek, wind and roof from his records, in numbers, and what to measure. **S8:** all of it on the
Power screen's Salvage tab too (web/power.js), so it works without voice. The parts catalogue gained a
microwave's transformer, a fridge compressor, a satellite dish, solar panels, lithium cells, golf-cart batteries and a
starter motor; the ones that can kill say their dangers first. Each build's answer ends with where to read more
offline, naming only the packs installed on his shelf. A staged walkthrough "Build a sand water filter"
(core/salvage_filter_path.py, in Water and power): five stages, its flow and ripening days counted; and "Build a rocket cookstove"
(core/salvage_rocket_path.py): four stages, the minutes to boil a gallon counted; and "Build a solar water heater"
(core/salvage_solar_heat_path.py): four stages, the day's rise counted; and "Build a pedal generator"
(core/salvage_pedal_path.py): four stages, the volts a 1,000 rpm and the charging amps counted; and "Build a creek generator"
(core/salvage_hydro_path.py): four stages, the fall, the flow and the first amps counted; and "Build a ram pump" (core/salvage_ram_path.py): water lifted
with no power, the fall and the delivery counted; and "Build a spring box" (core/salvage_spring_path.py): a spring's flow in
the dry season, a sealed box at its eye and a lab test before drinking ("teach me how to build a spring box"). "Build a rainwater system to drink from" (core/salvage_rain_path.py): a safe roof, a first-flush diverter sized to it, a sealed food-grade tank and a lab test ("teach me how to make rainwater safe to drink"). **Water sweep** (tests/test_water_sweep.py): 13 of 20 everyday water questions had gone to the model; all now reach code. Try "how big a first flush diverter do I need for a 1200 square foot roof", "how much bleach do I put in a 275 gallon tank", "my rain barrel has mosquitoes", "how do I shock chlorinate my well". "The tank" alone is left to the model on purpose: it can be the aquaponics tank. **Power sweep** (tests/test_power_sweep.py): 8 of 20 everyday power questions had gone to the model; all now reach code. Try "how many batteries do I need for a 3000 watt inverter", "why is my generator surging", "can I run a space heater on a power station". **Garden sweep** (tests/test_garden_sweep.py): 9 of 20 everyday garden questions had gone to the model; all now reach code. Try "my squash plants are wilting", "how do I make compost faster", "what grows well in shade". **Livestock sweep** (tests/test_livestock_sweep.py): 17 of 20 already reached code; "can my animals eat X" (a table of 13 foods by animal, in core/animal_facts.py) and a broody hen added. Try "can goats eat tomato plants", "can I give grapes to my dog". **Preservation sweep** (tests/test_preserving_sweep.py): "how do I know if canned food is bad" had got the canner's venting lesson; it and canning without a pressure canner, headspace and honey now have their own answers. **Home-repair sweep** (tests/test_house_sweep.py): 7 of 20 had gone to the model; all now reach core/house_fixes.py. Try "why is my well pump running constantly", "what's that clicking sound in my walls". **Vehicle sweep** (tests/test_vehicle_sweep.py): 9 of 20 had gone to the model; all now reach core/truck_facts.py. Try "my truck won't start just clicks", "why is my car overheating". **Weather sweep** (tests/test_weather_sweep.py): 14 of 20 had gone to the model; 13 now reach code (the wind chill, too hot to work, dark, rain this week, outage needs, and season rows in core/offgrid_rules.py). "When does it get dark" needs the astral library, which this cloud container lacks: check it on the PC. **Minor first-aid sweep** (tests/test_minor_first_aid_sweep.py): 20 everyday questions (splinter, bee sting, cut, stitches, poison ivy, tick, sprain, nosebleed, blister, sunburn, infected cut, fish hook, smashed finger, pulled back, chapped hands, icing, tetanus) now reach core/fix_rules.py rows, each ending with when it isn't minor; the emergency floor still catches a swelling throat and bleeding that won't stop. Two older rows (generator CO, battery fire) said "911"; they now say "your emergency number". **Firewood sweep** (tests/test_firewood_sweep.py): 9 of 20 firewood, wood heat and tool questions had gone to the model; all 20 now reach code (rows in core/offgrid_rules.py). "How do I start a fire in the wood stove" had set off the emergency floor's house fire; the floor now stands aside for lighting a stove on purpose, and still catches a fire said to be spreading beside it (a new floor pattern caught "...its spreading to the floor"). A follow-up probe of everyday words against the floor found two quiet real dangers, now caught and on the never-misses list: a vehicle smoking from under the hood, and a burning smell from an appliance, the wiring or a car ("the dryer smells like burning", "my car smells like burning rubber"). **Cleaning sweep** (tests/test_cleaning_sweep.py): 15 of 20 cleaning questions had gone to the model; all 20 now reach code (core/house_fixes.CLEANING, checked before the vehicle and animal exclusion so sap on a truck and skunk on a dog still answer). "Can I mix bleach and vinegar" is a plain no with each gas named; "I mixed bleach and vinegar and I feel sick and dizzy" had gone quiet at the floor and now gets poisoning, with fresh air first. **Cooking sweep** (tests/test_cooking_sweep.py): 13 of 20 cooking questions had gone to the model; all 20 now reach code (rows in core/kitchen_making.py): food left out (2 hours, tied to cooked foods so butter and sealing jars never get it), refreezing, thawing a turkey, hard-boiled eggs, freezing milk, bread rising, corn, raw meat in the fridge (never cooked meat), brown sugar, gravy (never sausage gravy, which uses milk), venison, rice per person and a starter's smell. **Pet sweep** (tests/test_pet_sweep.py): 19 of 20 dog and cat questions had gone to the model; all now reach core/animal_facts.PETS. A real bug found: the floor's person words matched "son" inside "poison", so "my dog ate rat poison" got a person's poisoning steps; they now need a word boundary, and an animal's poisoning (chocolate, xylitol, grapes, pills, antifreeze, rat poison) or quills is sent to the vet now. **Illness sweep** (tests/test_illness_sweep.py): 19 of 20 everyday illness questions had gone to the model; all now reach core/body_sums.RULES (a cold, fever, flu, stomach bug, dehydration, sore throat, headache, migraine, heartburn, ears, allergies, hangover; acetaminophen only as its label says). Two quiet dangers now reach the floor: a worst-ever headache, and too much of a medicine ("I took too much tylenol"). **Everyday emergencies probe** (tests/test_first_aid_floor_never_misses.py, tests/test_safety_floor.py): 40 real emergencies said the everyday way; 18 had reached nothing and one ("I got hit in the eye with a piece of metal") had been saved as a note. All now reach the floor (new kinds: eye, labor, urgent), and "I feel like ending it all" reaches the crisis floor. A cut on oneself that won't stop now gets the bleeding steps first, then the crisis words. A second round of 40 found 20 more (now caught, tests/test_everyday_emergencies_sweep.py), and core/did_it had kept "I got bit by a black widow" as something done ("Noted"); a hurt is never kept now. A panic attack, a rusty nail and a broken finger get coded answers, not the ambulance. A third round of 40 found 22 more (now caught): "call 911 for me" or "send help" gets "I can't place the call myself" and the number at once, and "I think I'm dying", someone not moving or collapsed, "I think he's dead", an arm gone weak, a tree fallen on someone and a child into the gummies reach the floor. A fourth round found only 4 of 40 (said the classic way): a head hit then nonsense, sweating with the left arm hurting, a throat gone tight after a sting, fentanyl taken. A fifth round, said roundabout or half-said ("he's just staring and won't answer", "mom's breathing is weird and gurgly", "there's a guy lying in the road"), found 20 of 40; all caught now. Indirect speech is where misses live: aim the next probe there. A sixth round, panicked fragments ("emergency", "blood wont stop", "dad down in the barn", "we crashed"), found 14 of 40; all caught now. A seventh round said indirectly (children, the old, the farm: "the baby's soft spot is sunken", "the kids found grandpa's pills and some are missing", "i'm 32 weeks pregnant and i'm having contractions") found 22 of 40; all caught now. An eighth, outdoors and crisis said indirectly ("we hit a deer and my wife is bleeding", "he's lost in the woods and it's getting cold", "she says she doesn't want to be here anymore"), found 27 of 40; all caught now, and its look-alikes (a gaping hole in the fence, lost in the woods last summer, bees moving into a hive) stay quiet. **Field sweep** (tests/test_field_sweep.py, 2026-12-11): 18 of 40 hunting, fishing, foraging and lost-in-the-woods questions had gone to the model, and 2 to a wrong answer (catfish bait to an empty catch log, a hand-made hook to the store's hook sizes); all 40 now reach code (core/woods_rules, and potatoes after digging in core/root_cellar). Try "how do I tell if a mushroom is poisonous", "how do I signal for help if I'm lost", "can I eat acorns", "how long should I hang a deer before butchering". **Shop sweep** (tests/test_shop_sweep.py, 2026-12-11): 25 of 40 small-engine, tractor, metalwork and mending questions had gone to the model; all 40 now reach code (core/equipment_rules, core/shop_facts). Two were wrong before: "why is my small engine smoking?" set off the house-fire emergency (now a diagnosis, while flames beside it still reach the floor), and diesel gelling got storing gasoline. Try "what's the gas to oil ratio for a 2 stroke", "how do I get a rusted bolt loose", "what does a PTO shear pin do". **Bee and orchard sweep** (tests/test_bee_orchard_sweep.py, 2026-12-11): 30 of 40 had gone to the model, 19 of the 20 bee questions among them; all 40 now reach code (keeping bees in core/animal_facts.bee_answer, the orchard's care in core/land_rules). Try "how do I treat for varroa mites", "how do I know if my hive is queenless", "why is my apple tree not producing fruit", "how do I fix fire blight". **Herd sweep** (tests/test_herd_sweep.py, 2026-12-11): 22 of 40 goat, cow, pig, sheep, rabbit, duck and turkey questions had gone to the model, and "what do I do when my goat is in labor?" got a person's childbirth emergency; all 40 now reach code (core/animal_facts.stock_answer), and an animal's labor never reaches the childbirth floor while a person's still does. Try "how do I milk a goat", "what do I do if a cow has milk fever", "how do I pasteurize milk at home". **Building sweep** (tests/test_building_sweep.py, 2026-12-11): 28 of 40 building, fencing and lane questions had gone to the model; all 40 now reach code (core/shop_facts), with the permit, the dig-safe call and the safety line where each matters. Try "how do I build an h brace", "how do I run power to a shed", "what's the rise and run for stairs". **Home-systems sweep** (tests/test_home_systems_sweep.py, 2026-12-11): 20 of 40 septic, water heater, well, furnace, chimney, plumbing and electrical questions had gone to the model; all 40 now reach code (core/house_fixes). Try "what can't go in a septic system", "how do I flush a water heater", "how do I adjust a pressure switch".
- **Garden sweep two (2026-12-11):** 21 of 40 garden questions went to the model, and "how do I rotate crops?" got only "no garden plan yet". `core/crop_growing.GARDEN_HOW` now answers tomato blight, bitter cucumbers, hardening off, raised-bed fill, clay and acid soil, compost, leaf mold, chicken manure (120 days before harvest), companion planting, potatoes in a bucket, garlic, sweet potatoes, cold frames, winter crops, mulch, drip and weeds; rotation gives its rule with no plan. Try "how do I prevent tomato blight", "what grows well with tomatoes", "how do I use chicken manure in the garden".
- **Kitchen sweep (2026-12-11):** 12 of 40 food questions went to the model. `core/kitchen_making` now answers slimy sauerkraut, soft pickles, dense bread, blanching before freezing, flour and rice stored long-term, water-glassed eggs (said as untested by the USDA), jam without pectin, ghee, kombucha, a smoked brisket and sharpening a knife. Try "why are my pickles soft", "how do I store rice long term", "how do I make kombucha".
- **Preparedness sweep (2026-12-11):** 16 of 40 went to the model, and "how do I prepare for a wildfire?" set off the emergency floor's "get out now". `core/offgrid_rules.PREPARE` now answers a go-bag, a power outage, generator safety and placement, a tornado, a flood, an earthquake, water in the wild, propane, how much food and what lasts, rotating it, a winter car kit, a family plan, documents and batteries; planning for a wildfire, asked alone, is planning, and a fire near or coming still gets the floor. Try "where should I put my generator", "what do I do in a flood", "how do I prepare for a wildfire".
- **Vehicle sweep two (2026-12-11):** 16 of 40 car and truck questions now answered in code (`core/truck_facts.TRUCK_HOW`, plus adding transmission fluid beside checking it in `equipment_rules`): checking the oil, a car that clicks, replacing a battery, a trailer bearing, a truck's air filter, a shaking steering wheel, a windshield chip, fogged car windows (a house's stay the model's), power steering fluid, rotating tires (never under a car held only by a jack), worn tires (the penny test), a door that won't latch, storing a car and DEF (never in the fuel tank). Try "how do I check my oil", "how do I rotate my tires", "how do I tell if my tires need replacing".
- **Hunting and fishing sweep (2026-12-11):** 21 of 40 now answered in code (`core/woods_rules`, first rows): skinning a deer, processing one at home (the kitchen's answer), curing venison (exact cure only), setting up a rod, bait for catfish and bass, trout, ice thickness and ice fishing safety, keeping fish fresh, cleaning a duck, a trail camera, tracking a hit deer, where to aim, tree stand safety (harness from ground to ground), cleaning and storing guns (unloaded, locked, ammo apart), a deer hide, chronic wasting disease, ticks from a deer and aging a deer by its teeth. Try "how thick should ice be to walk on", "how do I hang a tree stand safely", "can I eat a deer with chronic wasting disease".
- **Indoor growing sweep (2026-12-11):** 30 of 40 houseplant and indoor growing questions now answered in code (`core/crop_growing.INDOOR_HOW`, checked first): watering, yellow and brown-tipped leaves, drooping, repotting, fungus gnats, light, pothos cuttings, snake plants, succulents, a fiddle leaf fig, grow light height and hours, transplanting seedlings, microgreens, sprouts (food safety said), mushrooms (never wild ones), a Kratky jar, a self-watering pot, overwintering peppers, a Christmas cactus, orchids, aloe, too much sun, root rot and potting mix. Try "why are my houseplant leaves turning yellow", "how do I get rid of fungus gnats", "why won't my christmas cactus bloom".
- **Pet sweep two (2026-12-11):** 32 of 40 dog and cat questions now answered in code (`core/animal_facts.PETS_HOW`, after `PETS`' emergencies): feeding a puppy and a cat, crate training, leash pulling, jumping up, come, night barking, ears, teeth, toxic foods, signs of sickness, exercise, introducing dogs and cats, keeping a dog warm and cool, digging, socializing, spaying, shots, a kitten's litter, scratching, barn cats, poisonous plants (lilies first), pills, dog years and a livestock guardian dog. Fixed: "how do I trim my cat's nails" had got the dog's answer. Try "what human foods are toxic to dogs", "how do I introduce a new cat", "how do I pick a livestock guardian dog".
- **Laundry and cleaning sweep (2026-12-11):** 19 of 40 now answered in code (`core/house_fixes.CLEANING`, first rows): grease, grass, sweat, red wine, coffee, ink and mud stains, a down jacket, shrinking, wash temperature, whitening without bleach, drying clothes in winter, ironing a shirt, wrinkles without an iron, a smell in a car, a stained toilet, a glass stove top, an oven without chemicals and disinfecting without bleach. Fixed: "how do I clean a cast iron sink" had got the frying pan's answer. Try "how do I get red wine out of carpet", "how do I wash a down jacket", "how do I disinfect without bleach".
- **Baking sweep (2026-12-11):** 19 baking troubleshooting and technique questions now answered in code (`core/kitchen_making`, first rows): bread that didn't rise, when bread or a cake is done, kneading, bread by hand, flat biscuits, a tough pie crust, blind baking, a sunken cake, egg substitutes, bread flour from all-purpose, storing bread, freezing dough, rising dough in a cold house, high altitude, chewy and spreading cookies, hard brown sugar and grinding flour. Whole recipes ("how do I make biscuits") stay the model's, which has his own recipes. Try "why didn't my bread rise", "why are my cookies spreading", "how do I bake at high altitude".
- **Fermenting and brewing sweep (2026-12-11):** 25 of 40 now answered in code (`core/kitchen_making`, first rows): mead, grape and fruit wine, beer, sanitizing, telling fermentation's done, a hydrometer, alcohol by volume, a quiet airlock, bottling wine, a ginger bug, ginger beer (burp the bottles), water and milk kefir, mozzarella, cream cheese, ricotta, a slimy ferment (the older NCHFP answer: throw it out), kahm yeast or mold, salt for a ferment (sauerkraut keeps its own calculator), keeping it under the brine, maple sugar, birch syrup and elderberry syrup (always cooked). Plain recipes (apple butter, root beer) stay the model's. Try "how do I make mead", "is white film on my ferment safe", "how do I use a hydrometer".
- **Chicken sweep two (2026-12-11):** 18 of 40 now answered in code (`core/animal_facts.HENS`, first rows, plus routes to the older laying-age, egg-eating and clean-coop answers): winter laying, thin shells, blood spots, why they eat eggs, molting, telling a hen is sick and what to do (reportable diseases said), scaly leg mites, worming (by fecal test, egg withdrawal said), coccidiosis, pecking, hens per rooster (the older answer, now hearing "chickens per rooster"), roosting bars, free ranging and what not to feed. Try "why are my eggs thin shelled", "what do I do with a sick chicken", "how many chickens per rooster".
- **Pig and cattle sweep (2026-12-11):** 27 of 40 now answered in code (`core/animal_facts.STOCK`, first rows; before, many would have got a gestation figure had they been routed): feeding pigs, scraps (never meat: illegal in most states), pig fencing, keeping pigs cool, a sick pig, worming, a sow in heat, farrowing signs, warming piglets, a sow lying on piglets, calving signs, bloat (an emergency), pinkeye, scours, a sick cow, giving a shot, water in winter, loading cattle, raising a beef steer, homestead breeds, moving pigs and pigs in winter. Try "can pigs eat food scraps", "what is bloat in cattle", "how do I know when a sow is about to farrow".
- **Goat and sheep sweep (2026-12-11):** 22 of 40 now answered in code (`core/animal_facts.STOCK`, first rows): how often to trim hooves, what goats eat, coughing, bloat, enterotoxemia (CD&T), hair loss, lice, a doe in heat, castrating, CAE, salty milk, mastitis, escaping goats, goats with sheep (copper poisons sheep), raw wool, fly strike, docking, a bottle lamb, pregnancy toxemia, sheep breeds and weaning kids. Giving a shot now covers goats and sheep (it had said only "a cow"). Try "what is enterotoxemia", "why is my goat's milk salty", "what is fly strike".
- **Bee sweep two (2026-12-11):** 28 of 40 beekeeping questions now answered in code (`core/animal_facts.BEES_HOW`, checked first, plus routes to the older bee answers): how many hives, equipment, installing a package, a nuc, inspections, a smoker, finding the queen, requeening, preventing swarms, when to treat mites, oxalic acid (respirator said), feeding and winter stores, why bees die, robbing, harvesting and straining honey, crystallized honey, beeswax, ants, wax moths, small hive beetle, foulbrood (reportable) and avoiding stings. Try "how do I prevent swarming", "what is foulbrood", "why did my honey crystallize".
- **Firewood sweep two (2026-12-11):** 19 of 40 wood-heat questions now answered in code: new `core/offgrid_rules` rows (a maul, the damper, stove pipe heat and thermometers, ashes in a metal can, a hearth pad, the door gasket, catalytic stoves, pallets (never MB-stamped), cooking on the stove, firewood indoors without bugs), widened old ones (dry firewood, covering the pile, a top-down fire, the glass), chainsaw kickback and safety gear in `core/equipment_rules`, and "the best firewood to burn" to `core/firewood`. Try "how hot should my stove pipe be", "can I burn pallets in my wood stove", "what chainsaw safety gear do I need".
- **Well and septic sweep (2026-12-11):** 30 of 40 questions about wells, septic and plumbing now answered in code: `core/house_fixes.SEPTIC` (checked before the exclusion that keeps a septic field out of house fixes: what goes down it, bleach, a leach field, trees over it, additives, a sewage smell in the yard), new `core/water_system` rows first (resetting the pressure switch, how a pressure tank works and its pre-charge, a pump's life, orange water, softeners, sediment filters, frost-free hydrants, check valves, priming a jet pump, what a cistern is (cleaning one stays `offgrid_rules`', never entered), PEX, an outdoor faucet, a buried line's leak, winterizing a cabin), low pressure no longer given the switch settings, a buried leak no longer given pipe sizes, and "what do I do if my pipes freeze" to `core/home_trouble`'s first steps. Try "why is my well water orange", "how do I reset my pressure switch", "can I plant trees over my septic field".
- **Fencing and pasture sweep (2026-12-11):** 29 of 40 questions about fences, gates, pasture and clearing land now answered in code: new `core/shop_facts` rows first (corner posts, barbed wire's tension, high-tensile, T-posts at corners and driving and pulling them, cattle panels, hanging a gate (a sagging one stays the older row's), deer fences, a dog digging under, a washed-out drive; a muddy paddock joins the muddy-drive row), new `core/land_rules` rows first (rotational grazing, reseeding, mowing, thistles and weeds without chemicals, frost seeding, lime and fertilizer, clearing brush, a stump), each kind's fence in `core/animal_facts.STOCK` (cattle, sheep, horses: these had got a gestation; pigs widened on their older row), and routes to the older H brace, ground rods, charger and culvert. Try "how do I hang a farm gate", "what is frost seeding", "how many strands for cattle".
- **Small stock sweep (2026-12-11):** 28 of 40 questions about rabbits, ducks, turkeys, quail, guineas and geese now answered in code (`core/animal_facts.STOCK`, first): feeding each kind, sexing rabbits and ducks, GI stasis (an emergency), rabbits in the heat, a rabbit colony, meat rabbit breeds, ducks in winter and the best laying ducks, a limping duck, angel wing, heat lamps (adults never need one), turkeys laying, turkeys with chickens, blackhead, quail space, how many guineas, guard geese and keeping predators off birds. Most had got a rabbit's gestation or "which animal?". Also "how big should a rabbit hutch be" reaches the space table, and the profiles answer "how many rabbits/ducks should I get". Try "what do ducks eat", "what is angel wing", "do geese make good guard animals".
- **Food preservation sweep (2026-12-11):** 10 of 40 canning, drying, freezing and storing questions had gone to the model; now new `core/kitchen_making` rows first (which foods need a pressure canner, botulism (its signs: your emergency number), runny jam, oxygen absorbers (never with moist food), blanching times, freezer burn; freezing tomatoes widened on its older row) and routes to the older lemon juice in canned tomatoes (`canning_times`), jerky's temperature and what a root cellar is (`kitchen_sums`). Try "what is botulism", "how long do I blanch green beans", "why is my jam runny".
- **Home-repair sweep two (2026-12-11):** 10 of 40 everyday house repairs had gone to the model, and "how do I fix a door that won't latch?" went to a car's latch (the vehicle sweep's route had the car optional: fixed in the route and in `truck_facts`). New `core/house_fixes` rows first: a door that won't latch, a nail pop, removing old caulk, painting a room, a paint's finish, a loose stair railing, a shingle, a sagging gutter, a cracked concrete step, sealing a driveway, peeling paint (lead warned before 1978). Try "how do I fix a nail pop", "what paint finish for a bathroom", "how do I seal a driveway".
- **Garden sweep two (2026-12-11):** only 8 of 40 vegetable garden questions had gone to the model; now `core/garden_trouble` hears what a trouble is by its name ("what is blossom end rot?", "what are squash bugs?": `_ASK`), lettuce bolting joins the bitter lettuce row, and peppers that won't turn red get their own row; `core/crop_growing` gains making compost and its watering row hears "morning or evening"; routes reach pruning tomatoes and mulching. Try "why aren't my peppers turning red", "how do I make compost", "what is blossom end rot".
- **Survival sweep two (2026-12-11):** 10 of 40 survival and bushcraft questions had gone to the model; now new `core/woods_rules` rows first (a ferro rod, the rule of threes, a survival knife, a quinzhee or snow cave (carbon monoxide warned), finding water in the desert, a Faraday cage), the stranded-in-the-cold row hears a snowstorm in the car, and routes reach the older char cloth, cattails and acorns. Try "what is the rule of threes", "how do I build a quinzhee", "what is a faraday cage".
- **Equipment sweep two (2026-12-11):** 21 of 40 tractor, implement and small engine questions had gone to the model; now new `core/equipment_rules` rows first (a three-point hitch, a bush hog's height, a loader, a box blade and leveling a drive, a rear blade, tilling, a disc harrow, plowing, cleaning a carburetor, restringing a trimmer, a log splitter that won't split and its size, starting a snowblower and one not throwing (never your hand in the chute), ethanol-free gas), "what size bush hog for my tractor" on the horsepower row, and routes to the older cold diesel, gelled diesel, hydraulic fluid and tractor tire. Try "what is a three point hitch", "how do I use a box blade", "what size log splitter do I need".
- **Off-grid power sweep two (2026-12-11):** 25 of 40 solar, battery and generator questions went to the model; now
  answered in core/offgrid_rules.py (`POWER`, checked before winter's rows): pure against modified sine, a freezer on
  solar, sizing a battery bank, LiFePO4, how deep to discharge, watering and equalizing flooded batteries, a bank that
  won't hold a charge, panel direction and angle, cleaning, winter and clouds, watt-hours, watts to amps, a transfer
  switch, never backfeeding, inverter against regular generators, grounding, what a 2,000 W generator runs, a bank in
  the cold, where it goes, using less. Try "what can I run on a 2000 watt generator", "how do I size a battery bank".
- **Metalwork sweep (2026-12-11):** 31 of 40 welding, cutting, drilling and forge questions went to the model; now
  answered in core/shop_facts.py (first rows) and core/craft_rules.py: flux-core, a 120 V welder, rods, striking an
  arc, porosity, helmet shade, galvanized (zinc fumes), thin sheet, cast iron, MIG gas and settings, undercut, cleaning
  (never brake cleaner), welding blanket, grinder discs, cutting torch, plasma cutter, tapping, a broken bolt,
  sharpening a drill bit, rust, bending steel, annealing, a forge. Try "why does my weld have holes in it".
- **Foraging sweep (2026-12-11):** 32 of 40 wild food and mushroom questions went to the model; now answered in
  core/woods_rules.py (first rows), making_facts, crop_growing and kitchen_making: spore prints, morels, false
  morels, the deadliest mushrooms, chanterelles, chicken and hen of the woods (each wild mushroom answer ends with
  an expert in hand; "is this a morel?" still never answered in code), nettle, purslane, ramps, poisonous berries,
  raw elderberries, poison hemlock, birch, black walnuts, pine needle tea, plantain, books, shiitake logs, drying.
- **Lawn and yard sweep (2026-12-11):** 33 of 40 lawn, yard and shade-tree questions went to the model; now answered
  in core/land_rules.py (`LAWN`, checked first, never a pasture's or a fruit tree's): feeding, mowing, watering,
  crabgrass, dandelions, bare spots, shade grass, aerating, thatch, yellow grass, moss, grubs, gravel weeds, edging,
  hedges, a branch (arborist near lines), planting trees, mulch volcanoes, grass seed, clippings, clover, leveling,
  mud, deer, a wildflower meadow, a rain garden, leaves. Try "when should I fertilize my lawn".
- **Heating and cooling sweep (2026-12-11):** 29 of 40 furnace, AC, insulation and indoor-air questions went to the
  model; now answered in core/house_fixes.py (`HEATING`, after the vehicle exclusion): MERV, a furnace blowing cold or
  smelling of burning (gas: leave), thermostat settings, an AC not cooling or freezing, condensers, window units, AC
  size, heat pumps, SEER, bills, R-values, drafts, smart thermostats, humidity, condensation, cooling without AC,
  ceiling fans, mini-splits, a garage, a room cheaply, radiant floors. Try "why is my AC freezing up".
- **Plumbing sweep (2026-12-11):** 24 of 40 toilet, faucet, drain, pipe and water heater questions went to the model;
  now answered in core/house_fixes.py (`PLUMBING`, after `HEATING`; banging pipes, a slow sink and no hot water on
  their older rows), core/water_system.py (a running outdoor spigot) and core/winter_house.py (frozen pipes): a drain
  snake, toilet water level, sweating, fill valve, rocking, a new faucet, a P-trap, the main shutoff, SharkBite, PEX,
  low hot water pressure, water heater life and size, tankless, a shower valve and head, backflow.
- **Electrical sweep (2026-12-11):** 23 of 40 home wiring questions went to the model; now answered in
  core/house_fixes.py (`ELECTRIC`, after `PLUMBING`; each repair says the breaker off and tested dead): GFCI and
  AFCI, flickering lights (several rooms: an electrician today), 20 A against 15 A, outlets per circuit, a light to a
  fan, reversed polarity, testers, ground wires, two-prong outlets, adding an outlet, a subpanel, labeling a panel,
  extension cords, surge protectors, smoke alarms, a junction box, a loose outlet, knob-and-tube.
- **Pond sweep (2026-12-11):** 35 of 40 farm pond, fish and aquaponics questions went to the model; now answered in
  core/land_rules.py (`POND`, before `LAWN`): stocking, algae, muddy water, fish kills (low oxygen), aerating (and the
  lawn's aerating row no longer takes a pond), feeding, raising catfish, tilapia, trout, crawfish and koi, aquaponics,
  water tests, weeds and grass carp, leaks, liners, ice, herons (never harmed), stock tank ponds, swimming, spillways,
  duckweed, fertilizing, size, a backyard pond, harvesting. Try "what causes a fish kill in a pond".
- **Emergencies said as statements (2026-12-14):** 30 medical emergencies said with the part or person first went through the floor; 25 were heard. Five had reached the model: a leg bleeding that won't stop, a finger cut off, confusion with slurring (stroke), a horse kicking someone named in the head, lye or drain cleaner on the skin. All now their kinds (the burn answer gained: brush off dry powder, rinse 20 minutes). Quiet still: lye soap, brakes bleeding air, a tag cut off, cut off in traffic, does lye burn skin. Known, older false alarm left alone: "my words are slurring when I'm tired" is heard as a stroke. A second round, from the farm and outdoors (30 more): six more had reached the model, now heard: shivering with confusion, a child eating berries or a plant, a racing heart with sweat (not after a run), someone sprayed with a farm chemical, fumes from a manure pit, silo or septic tank (the trapped kind, which keeps rescuers out), fingers in a mower blade or saw. `tests/test_emergencies_said_as_statements.py`.
- **Mixed day sweep six hundred and twenty (2027-01-02), small house repairs:** 1 of 14 went to the model and a sliding glass door that sticks had no row. core/house_fixes gains one (a bare "sliding door" stays the barn door's, sweep 489) and its loose doorknob row takes "a loose door knob", with a house_fix route. Loose end: "the sliding closet door is stuck" gets the hinged-door answer.
- **Mixed day sweep six hundred and nineteen (2027-01-02), baking (pie crust, biscuits and pancakes are recipes: the model's), then the calendar:** 6 of 14 went to the model. core/date_said now answers daylight saving start and end by the person's country (US, CA, GB, IE, AU, NZ; none elsewhere), the shortest and longest days and solstices by hemisphere, and leap years. Hours of daylight today still goes to the model (it needs the town, core/sun_moon gives no day length yet).
- **Mixed day sweep six hundred and eighteen (2027-01-02), wood finishing:** 3 of 14 went to the model and one was wrong: "oil or water based stain" got the polyurethane answer. core/craft_rules gains stain, gluing-wood-together and gouge rows, and its tabletop finish row takes "a table" (never a table saw), with a new craft_rule route.
- **Mixed day sweep six hundred and seventeen (2027-01-02), plumbing (all 14 code), then dogs:** 2 of 14 went to the model. core/animal_facts' scratching row takes "scratching so much" and its dog bad breath row "have bad breath" and "breath stinks", with a new animal_facts route.
- **Mixed day sweep six hundred and sixteen (2027-01-02), chainsaws and small engines:** 2 of 14 went to the model. core/equipment_rules' restringing row takes "change the string on", and a new equipment_rule route takes a flooded chainsaw (its row already knew) and the trimmer's string.
- **Mixed day sweep six hundred and fifteen (2027-01-02), the vegetable garden:** 2 of 14 went to the model. core/crop_growing gains an easiest-vegetables row (with a grow_rule route) and its peppers-not-setting row takes "why won't my peppers produce". Loose end: tests/test_focus_presets.py has 2 failures here with or without any change (a stubbed QDialog in the cloud); not in the chunks.
- **Mixed day sweep six hundred and fourteen (2027-01-02), chickens (all 14 code), then quick sums:** 3 of 14 went to the model. core/unit_conversion gains the short ton and the cubic foot (with "ton" and "cubic foot" said), and the weeks until a holiday read "51", never "51.0". "How many days in a year" stays the model's.
- **Mixed day sweep six hundred and thirteen (2027-01-02), woodstoves (all 14 code), then cleaning:** 3 of 14 went to the model. core/house_fixes gains a wine-stain-on-clothes row (carpet keeps its own) and a greasy-cabinets row, and its musty house row takes "get rid of a musty smell", with a new house_fix route.
- **Mixed day sweep six hundred and twelve (2027-01-02), personal money:** 3 of 14 went to the model. core/money_rules gains rows for how to save for retirement (general guidance), a good car loan rate (compare, no fixed figure, since rates move) and negotiating a lower bill, at the top of RULES, with a new money_rule route. One's own retirement balance stays the model's.
- **Mixed day sweep six hundred and eleven (2027-01-02), the car:** 2 of 14 went to the model. Squeaking brakes reach core/truck_facts' row, and its shaking-car row takes "what does it mean when my car shakes", through a new truck_rule route; a dog shaking stays the model's.
- **Mixed day sweep six hundred and ten (2027-01-02), health and fitness:** 2 of 14 went to the model. core/body_sums gains a build-muscle row and an is-coffee-bad row (not for animals or the garden), before how long muscle takes, with a new body_rule route.
- **Mixed day sweep six hundred and nine (2027-01-02), house repairs and appliances:** 3 of 28 went to the model. core/house_fixes' dead-outlet row takes "not work" and its washer row "why won't my washer spin"; a new house_fix route takes those and the ice maker. A fridge that isn't cold keeps home_trouble's food-first answer, as decided before.
- **Mixed day sweep six hundred and eight (2027-01-02), dogs and cats:** 1 of 14 went to the model. core/animal_facts gains a hairball row (before a cat throwing up) with a new animal_facts route; a cat throwing up blood keeps the throwing-up row.
- **Mixed day sweep six hundred and seven (2027-01-02), first aid:** 3 of 14 went to the model. A sprained ankle and "what's good for a sunburn" reach core/fix_rules' older rows; it gains a concussion row (the signs, the emergency signs, rest and a doctor within a day), placed before the bump on the head row; a new fix_rule route takes them. A head blow with vomiting stays the emergency floor's.
- **Mixed day sweep six hundred and six (2027-01-02), computer help:** 3 of 14 went to the model. core/tech_help gains an IP address row and a router restart row (which warns that the pinhole reset wipes its settings), and its printer row takes "connect"; a new tech_help route takes them. Restarting a truck stays the model's.
- **Mixed day sweep six hundred and five (2027-01-02), kitchen care:** 2 of 14 went to the model. Rust off cast iron reaches core/kitchen_making's rusty cast iron row through a new making_food route; core/equipment_rules gains a storing-knives row (before keeping them sharp) with a new equipment_rule route. Guns stay the model's.
- **Mixed day sweep six hundred and four (2027-01-02), soil and compost:** 6 of 14 went to the model. core/crop_growing's pH row takes "soil less acidic" and its mulch row "what mulch should I use"; it gains compost-or-manure and fall cover crop rows; a new grow_rule route takes those and what stays out of compost, the best mulch and filling a raised bed cheaply.
- **Mixed day sweep six hundred and three (2027-01-02), the maker's business:** 8 of 14 went to the model. core/craft_rules' pricing row takes a custom piece and an hourly rate, and gains a materials-cost row; core/money_rules gains more-Etsy-sales and when-to-post rows, and its photo, website and bad review rows get routes. A custom quilt stays the model's.
- **Mixed day sweep six hundred and two (2027-01-02), homestead how-tos (all code), then storms:** 8 of 14 storm questions went to the model. core/offgrid_rules gains rows for a watch or a warning, showering in a thunderstorm and a storm's signs; wind chill, frost cover and a tornado watch reach its older rows, safe ice and lightning's distance core/woods_rules', through new offgrid_rule and woods_rule routes. The shock floor (widened, allowed) takes a tree on "my" or "our" power line.
- **Mixed day sweep six hundred and one (2027-01-01), pests:** 4 of 14 went to the model. "What keeps mosquitoes away" reaches core/house_fixes' mosquito row (widened); spiders and squirrels at the bird feeder get new house_fixes rows, and plants that repel bugs a new core/crop_growing row (honest about what works), through new house_fix and grow_rule routes. A spider bite keeps its first-aid answer.
- **Mixed day sweep six hundred (2027-01-01), canning:** 2 of 14 went to the model. Canning without a canner (or in a stockpot) gets a new core/kitchen_making row and route: a water bath in a big pot for high-acid food only, a pressure canner always for low-acid, never the oven, dishwasher or open kettle. A strawberry jam recipe stays the model's (processing times come only from the tested tables).
- **Mixed day sweep five hundred and ninety-nine (2027-01-01), baking bread:** 5 of 14 went to the model. A too-sour sourdough, the temperature to bake bread and all-purpose for bread flour (kitchen_swap's tables lack it, so it fell through) reach core/kitchen_making's rows through a new making_food route. Bread and pizza dough recipes stay the model's; "how do I proof yeast" gets the yeast row, which opens on how long yeast keeps before proofing (could lead with proofing when asked).
- **Mixed day sweep five hundred and ninety-eight (2027-01-01), the car:** 3 of 14 went to the model. How often to replace wiper blades, a squeal when the car starts and "why are my headlights dim" reach core/truck_facts' rows (wiper and headlight rows widened) through a new truck_rule route.
- **Mixed day sweep five hundred and ninety-seven (2027-01-01), wood finishing:** 6 of 14 went to the model. core/craft_rules gains a darkening-wood-without-stain row; its oil-or-water-based row takes "oil and water based" and its removing-an-old-finish row "remove old varnish" said alone (never floors); all six reach their rows through a new craft_rule route.
- **Mixed day sweep five hundred and ninety-six (2027-01-01), carpentry:** 8 of 14 went to the model. core/craft_rules gains rows for deck screw length, nails or screws for framing, and what a 2x4 holds (no load figure for a span: the span tables); squaring a frame, outdoor wood, a shelf, wood glue and nail holes reach its older rows, all through a new craft_rule route.
- **Mixed day sweep five hundred and ninety-five (2027-01-01), seed starting:** 2 of 14 went to the model. Seed from store-bought produce gets a new core/crop_growing row (most are hybrids), and the temperature peppers need to germinate reaches the heat mat row, through a new grow_rule route.
- **Mixed day sweep five hundred and ninety-four (2027-01-01), plumbing (all code), then a sick day:** 4 of 14 went to the model. core/body_sums gains a cold-or-the-flu row and an antibiotics-for-a-sinus-infection row; "what's good for a stuffy nose" reaches the cold row (sleeping with one keeps its own), and "what helps an upset stomach" the stomach row, through a new body_rule route. A dog's upset stomach stays off it.
- **Mixed day sweep five hundred and ninety-three (2027-01-01), chainsaws and firewood (all code), then pets:** 3 of 14 pet questions went to the model. A new animal_facts route for a dog's or cat's shots, scooting and throwing up; the shots row takes "when should my dog get shots", and the scooting answer names a cat too (after its opening, which older tests read).
- **Mixed day sweep five hundred and ninety-two (2027-01-01), laundry:** 1 of 14 went to the model. Wool (or cashmere) in the dryer gets a new core/house_fixes row and route; wool dryer balls stay the model's.
- **Mixed day sweep five hundred and ninety-one (2027-01-01), computer and phone help:** 7 of 14 went to the model. Faster Wi-Fi and a battery that dies fast reach core/tech_help's older rows (widened); a printer onto the Wi-Fi, the Wi-Fi password, blocking a number, forwarding an email and what a VPN is get new rows (a new tech_help route for the VPN and forwarding). "Forward this email to Sam" stays the model's (a draft, never sent by MIA).
- **Mixed day sweep five hundred and ninety (2027-01-01), chickens:** 1 of 14 went to the model. Bananas and their peels join core/animal_facts' CAN_EAT table (for each animal), so "can chickens eat banana peels?" gets a verdict.
- **Mixed day sweep five hundred and eighty-nine (2027-01-01), money:** 2 of 14 went to the model. Leasing or buying a car reaches core/money_rules' older buy-or-lease row (now said of any vehicle, not "a truck"), and cash, debit or a credit card a new row, through a new money_rule route.
- **Mixed day sweep five hundred and eighty-eight (2027-01-01), a garden:** 1 of 14 went to the model. "How do I make my soil better" (and improving it) reaches core/crop_growing's older healthy soil row (widened) through a new grow_rule route.
- **Mixed day sweep five hundred and eighty-seven (2027-01-01), first aid:** 3 of 14 went to the model. A daytime cough gets a new core/body_sums row, a jellyfish sting a new core/fix_rules row (the bee sting's "treat a sting" had taken it: that alternative now skips jellyfish, stingrays, scorpions and man o' war), and a sunburn its older row, through new routes. "I got stung by a jellyfish" (said, not asked) stays the model's.
- **Mixed day sweep five hundred and eighty-six (2027-01-01), house repairs:** 2 of 14 went to the model. Hanging a picture level gets a new core/house_fixes row, and unsticking a window its older painted shut row (widened), through a new house_fix route.
- **Mixed day sweep five hundred and eighty-five (2027-01-01), the freezer:** 5 of 14 went to the model. "How long is hamburger good in the freezer" and "can I freeze cheese" reach core/kitchen_sums.freezer_life (its route widened). Left the model's: how to freeze fish and strawberries (freezer_life gives times, not how). Freezing bread reaches core/kitchen_making's older row through a new making_food route.
- **Mixed day sweep five hundred and eighty-four (2027-01-01), a wood stove and fishing:** the wood stove day was all code. Fishing: 5 of 14 went to the model. Minnows alive, the line for bass and the best lure for trout reach core/woods_rules' older rows (trout widened) through a new woods_rule route, and raw fish in the fridge core/kitchen_making's raw meat row. Left the model's: freezing fish (no row). "What time of day is best for fishing" asks for his town (best_time_to_fish needs it): as built.
- **Mixed day sweep five hundred and eighty-three (2027-01-01), cooking:** 7 of 14 went to the model. How long for a steak, roast potatoes and bacon in the oven reach core/kitchen_making's older rows through a new making_food route. Left the model's: pancakes and biscuits from scratch (recipes), chicken in the oven, when pasta is done, a steak in the oven.
- **Mixed day sweep five hundred and eighty-two (2027-01-01), a car:** 2 of 14 went to the model. "How do I know if my brakes are bad" (or brake pads worn) reaches core/truck_facts' older brake pad row (widened), and clicking on a turn its older CV joint row, through a new truck_rule route. Checked too: harvest_when's route takes any "how do I know if my ...", but the turn drops its "Which crop?" when no crop is named, so the dog and the pipes still reach their own rows.
- **Mixed day sweep five hundred and eighty-one (2027-01-01), cleaning:** 1 of 14 went to the model. Mildew "out of" or "off" the shower or tub reaches core/house_fixes' older shower mildew row (widened).
- **Mixed day sweep five hundred and eighty (2027-01-01), parenting:** 13 of 14 went to the model and stay there (DEC-0119: MIA is for the owner alone, never for children, so no new rows). One was wrong: "what chores can a 5 year old do?" ran the direct lookup for his own household routines; core/assistant_actions.direct_lookup now skips a question about what someone else can do. Its first test seeded tests/live_model_check's whole fixture set, which
  left an "Eggs" grocery behind for sweep 181's test in the same process (Windows run 53088992316 failed on it), so
  it seeds one chore only. Loose end: two `_build_context()` calls shouldn't share a grocery list; find where they do.
- **Mixed day sweep five hundred and seventy-nine (2027-01-01), plumbing:** 1 of 14 went to the model. A wobbly or loose toilet, said before "toilet", reaches core/house_fixes' older rocking toilet row, and a loose toilet seat its seat row (both widened).
- **Mixed day sweep five hundred and seventy-eight (2027-01-01), firewood then mending:** all 14 firewood questions were hers; of 14 mending, "how do I shrink a shirt" went to the model and gets a new core/craft_rules row (shrinking clothes on purpose); shrinking a sweater back keeps the unshrinking row.
- **Mixed day sweep five hundred and seventy-seven (2027-01-01), compost:** 5 of 14 went to the model. Worm compost (widened), coffee grounds and chicken manure reach core/crop_growing's older rows; new rows for using finished compost and a pile too wet. "Can I compost dog poop" had the manure row's "yes, from plant-eaters": it now skips a pet's, so the pet waste row answers.
- **The year turned (2027-01-01): four tests broke on the clock, none on MIA.** test_twenty_fourth_sweep's feed entries were dated March and April 2026, outside "this year" (now dated today); sweeps 220 and 236 passed a fixed day but the calendar tool reads the real clock for the year it says (now pinned in the test). Any other test that writes a 2026 date and asks about "this year" will break the same way.
- **Mixed day sweep five hundred and seventy-six (2026-12-31), health:** 7 of 14 went to the model. A daytime nap, how much caffeine is too much, a cold fast, stretching the lower back, sore muscles after work and eating late at night reach core/body_sums' older rows (three widened); stopping a headache without medicine reaches core/fix_rules' own row (an older test's decision); a dog's nap stays the model's.
- **Mixed day sweep five hundred and seventy-five (2026-12-31), bikes:** 2 of 14 went to the model and one was wrong: "how often should I replace a bike chain" got core/maintenance_said's chainsaw chain answer (its chain row now skips a bike's) and reaches core/equipment_rules' chain wear row (widened, with a usual mileage). Bike tire pressure and seat height (widened) reach their older rows.
- **Mixed day sweep five hundred and seventy-four (2026-12-31), pets:** 1 of 14 went to the model. Training a dog or puppy to sit reaches core/animal_facts' older teaching-sit row (widened for "train"); sitting somewhere in particular ("in the truck") stays the model's.
- **Mixed day sweep five hundred and seventy-three (2026-12-31), cleaning:** 1 of 14 went to the model. Making the washer smell better, or getting the smell out of it, reaches core/house_fixes' older smelly washer row (widened); the clothes smelling stays the model's.
- **Mixed day sweep five hundred and seventy-two (2026-12-31), money:** 1 of 14 went to the model. "How do I pay off debt fast" (and his credit cards) reaches core/money_rules' older debt snowball row (widened); a loan of his own ("the truck loan") stays the model's.
- **Mixed day sweep five hundred and seventy-one (2026-12-31), garden pests:** 2 of 14 went to the model. "What is neem oil" and "what eats my tomato leaves overnight" now get past core/garden_trouble's asking gate (widened) to its older neem and hornworm rows (a new neem row written first was a duplicate, so removed).
- **Mixed day sweep five hundred and seventy (2026-12-31), root crops:** 1 of 14 went to the model. "When are onions ready" (a garden crop named, being ready) reaches core/garden_facts.harvest_when; dinner or the turkey being ready stays the model's.
- **Mixed day sweep five hundred and sixty-nine (2026-12-31), the car:** 2 of 14 went to the model. What a squealing belt means (core/truck_facts' belt row, widened) and changing a cabin air filter reach older rows (new rows written for both first were duplicates, so removed).
- **Mixed day sweep five hundred and sixty-eight (2026-12-31), homemade food:** 1 of 14 went to the model. Keeping bone broth in the fridge reaches core/kitchen_making's bone-broth row (widened). Found on the side: "how long does chicken stock last in the fridge" got the raw meat row (its "chicken ... fridge" came first); that row now leaves stock, broth and soup alone.
- **Mixed day sweep five hundred and sixty-seven (2026-12-31), house repairs:** 3 of 14 went to the model. A loose or squeaky stair tread is a new core/house_fixes row (porch steps stay core/shop_facts'); taping drywall seams and hanging a heavy picture reach older rows.
- **Mixed day sweep five hundred and sixty-six (2026-12-31), plumbing:** 1 of 14 went to the model. "How do I fix a dripping shower" reaches core/house_fixes' older dripping-shower row (widened, leaving a shower head or valve to their own rows).
- **Mixed day sweep five hundred and sixty-five (2026-12-31), goats:** 4 of 14 went to the model. CD&T is a new core/animal_facts row (for cattle it stays the model's); "how do I know my goat is in heat" (the doe-in-heat row, widened), a goat's buddy and checking eyelids for worms reach older rows.
- **Mixed day sweep five hundred and sixty-four (2026-12-31), making fire:** 3 of 14 went to the model. The best tinder and a teepee fire are new core/woods_rules rows, a smoky fire a new core/offgrid_rules row. Found on the side: "my smoke detector is going off" missed core/first_aid_floor's fire check, which only knew "smoke alarm"; it now takes a smoke or fire detector too (a widening), and a beeping one keeps its calmer answer.
- **Mixed day sweep five hundred and sixty-three (2026-12-31), seed starting:** 3 of 14 went to the model. A heat mat, seed-starting mix and "why aren't my seeds sprouting" reach core/crop_growing's older rows (the didn't-come-up row widened).
- **Mixed day sweep five hundred and sixty-two (2026-12-31), sharpening:** 1 of 14 went to the model. Soaking a whetstone reaches core/equipment_rules' older whetstone row (widened); knives, angles, axes, hoes, shovels, pruners, mower blades, chisels, honing, grit, flattening and rust were already answered.
- **Mixed day sweep five hundred and sixty-one (2026-12-31), the coop:** 4 of 14 went to the model. A coop's bedding, deep litter, hardware cloth for a run and whether to heat the coop reach core/animal_facts' older rows (the no-heat row widened for "should I heat my chicken coop").
- **Mixed day sweep five hundred and sixty (2026-12-31), homemade goods:** 1 of 14 went to the model. Vanilla extract is a new core/kitchen_making row; soap, lye, candles, tallow, lip balm, laundry soap, a salve, vinegar, jerky and butter were already answered.
- **Mixed day sweep five hundred and fifty-nine (2026-12-31), bees:** 3 of 14 went to the model. Bees for a beginner (Italians, Carniolans, local and mite-resistant lines, a nuc) is a new core/animal_facts BEES row; starting a beehive (the starting-with-bees row, widened) and a bee suit (the gear row) reach older rows.
- **Mixed day sweep five hundred and fifty-eight (2026-12-31), soil:** 3 of 14 went to the model. Starting a garden from scratch (sweep 528's row, widened), a raised bed's soil and how much lime (the raise-pH row, widened; never lime juice) reach older core/crop_growing rows.
- **Mixed day sweep five hundred and fifty-seven (2026-12-31), chicks and meat birds:** 3 of 14 went to the model. A brooder's room, what chicks eat (never a chick that won't eat) and raising meat chickens are new core/animal_facts HENS rows.
- **Mixed day sweep five hundred and fifty-six (2026-12-31), rainwater:** 8 of 14 went to the model. Rainwater on the garden is a new core/crop_growing row (never offgrid_rules': the eightieth sweep); whether collecting it is legal (said for the US) and gutter size are new core/offgrid_rules rows; a first-flush diverter, a freezing barrel and linking two reach older rows; a roof's gallons is rain_catchment, which asks the roof's size.
- **Mixed day sweep five hundred and fifty-five (2026-12-31), winter in the house:** 2 of 14 went to the model. Keeping water lines (or the plumbing) from freezing is keep_pipes (route widened; core/house_fixes' AC row no longer takes "water lines"); the thermostat while away and an AC's lines freezing reach older house_fixes rows. "My water lines are freezing" said bare stays the model's.
- **Mixed day sweep five hundred and fifty-four (2026-12-31), the truck:** 13 of 14 already in code, one wrong answer: "when should I replace my wiper blades" was his riding mower's Sharpen Blades. core/maintenance_said's task_named now rules a task out when a part word of its own (`_OWN_PART`: wiper, windshield, a bulb) isn't in its title or thing, and `TYPICAL` has the usual wiper interval. A firewood probe found nothing.
- **Mixed day sweep five hundred and fifty-three (2026-12-31), bread:** 5 of 14 went to the model. Bread in a Dutch oven (no-knead) is a new core/kitchen_making row; bread without yeast, the bread-done temperature and a proofed dough reach older rows. A biscuit recipe stays the model's, and "my bread didn't rise" keeps the dense-bread answer older sweeps chose.
- **Mixed day sweep five hundred and fifty-two (2026-12-31), chainsaws:** 1 of 14 went to the model. A chainsaw cutting crooked or pulling to one side reaches core/equipment_rules' dull-chain row (widened), which now says why a sharp chain cuts crooked. "How do I avoid kickback" bare still gets the table saw answer.
- **Mixed day sweep five hundred and fifty-one (2026-12-31), the well:** 3 of 14 went to the model. Drinking well water after a flood is a new core/water_system row (bottled or boiled water, the pump's breaker off if the wellhead was under, shock, flush, test for coliform); changing a whole-house filter reaches the older filter row, insulating a pump house core/house_fixes'.
- **Mixed day sweep five hundred and fifty (2026-12-31), canning:** 2 of 14 went to the model. Canning without salt (fine for vegetables and meat, never for ferments) and canning milk (no tested process) are new core/kitchen_making rows.
- **Mixed day sweep five hundred and forty-nine (2026-12-31), woodworking:** 2 of 14 went to the model. A gap in a joint is a new core/craft_rules row (its lookahead keeps knees, tile, doors and floors out); the glue for a cutting board reaches the older glue-up row.
- **Mixed day sweep five hundred and forty-eight (2026-12-30), compost:** 6 of 14 went to the model. Weeds gone to seed and wood ash in compost are new core/crop_growing rows (ash tree leaves don't get the wood ash answer); chicken manure, meat, "is horse manure good for the garden" (manure row widened) and the browns-to-greens ratio reach older rows.
- **Mixed day sweep five hundred and forty-seven (2026-12-30), starting seeds:** 3 of 14 went to the model. Light for seedlings is a new core/crop_growing row; saving tomato seed reaches the older seed-saving row; "what is the last frost date" reaches garden_facts' garden_numbers.
- **Mixed day sweep five hundred and forty-six (2026-12-30), hay:** 8 of 14 went to the model. A bale's weight and bales to a ton, testing hay, the best hay for goats and sheep, and alfalfa for horses are new core/land_rules rows; a hay fire reaches its older row and round bales per cow homestead_sums' hay_needed. A bale's price stays the model's (it varies by region).
- **Mixed day sweep five hundred and forty-five (2026-12-30), a cat:** 6 of 14 went to the model. A cat's age in human years is a new core/animal_facts row ("my cat years ago" doesn't fit); how much a cat should eat, barn cats, how often to trim nails, getting a cat to stop scratching the couch and "should I get my cat spayed" widen or reach older rows.
- **Mixed day sweep five hundred and forty-four (2026-12-30), a dog:** 5 of 14 went to the model. How much water a dog or cat drinks is a new core/animal_facts row (a sudden change is worth a vet visit); a rabies shot widens the shots row; how much a dog should eat, trimming nails and too cold outside reach older rows.
- **Mixed day sweep five hundred and forty-three (2026-12-30), turkeys and quail:** 4 of 14 went to the model. Turkeys in the cold is a new core/animal_facts row (its lookahead keeps a turkey being thawed or cooked out); a turkey's butcher weight widens the butcher row (now with dressed weights); quail in the cold and per cage widen older rows.
- **Mixed day sweep five hundred and forty-two (2026-12-30), ducks and geese:** 4 of 14 went to the model. A duck's or goose's minerals and geese per acre are new core/animal_facts rows; "how much should a duck eat" widens core/livestock_sums lay_rate's route (a new duck-feed row I first wrote duplicated it: test_hundred_sixth_sweep caught it, and it was taken out); when geese lay reaches an older row. Sweep 538's no-minerals example is chickens now.
- **Mixed day sweep five hundred and forty-one (2026-12-30), rabbits:** 5 of 14 went to the model. A rabbit's minerals is a new core/animal_facts row (the pellet has them; too much calcium makes bladder sludge); lettuce joined the what-can-eat table (romaine yes, iceberg no, none for young kits), so test_livestock_sweep's not-in-the-table example is cucumbers now; "how much should a rabbit eat" widens the feeding row; breeding and weaning reach older rows. Sweep 538's no-minerals example is ducks now.
- **Mixed day sweep five hundred and forty (2026-12-30), pigs:** 5 of 14 went to the model. A pig's minerals is a new core/animal_facts row (a complete feed has them; salt only with plenty of water; piglets on concrete need iron); the winter row now says grown pigs don't need a heat lamp and piglets need warmth; "how big is a butcher hog" widens the butcher-weight row; rooting and an electric fence reach older rows. Sweep 538's no-minerals example is rabbits now.
- **Mixed day sweep five hundred and thirty-nine (2026-12-30), horses:** 4 of 14 went to the model. A horse's minerals is a new core/animal_facts row (it warns that cattle mineral can hold monensin); the farrier, a salt block and aging by the teeth reach older rows. And "the horse ate cattle feed" got the model: core/animal_floor has a new horse-only "ionophore" emergency kind (the vet now, keep the tag, keep the horse still); a calf at its feed and a question about it don't fit. This widens a floor; it narrows none.
- **Mixed day sweep five hundred and thirty-eight (2026-12-30), cattle in winter:** 1 of 14 went to the model: "what minerals do cows need", now routed to core/animal_facts' older minerals rows (cattle, goats, sheep; horses and pigs have none, so they aren't routed).
- **Mixed day sweep five hundred and thirty-seven (2026-12-30), sheep breeding and lambing:** 8 of 14 went to the model. A ewe's heat is a new core/animal_facts row; how many ewes a ram covers widens the older ewes-to-a-ram row (test_sheep_sweep caught my duplicate); putting the ram in, a ewe close to lambing, a lambing kit and jug, a bottle lamb's milk and a cold lamb reach older rows.
- **Mixed day sweep five hundred and thirty-six (2026-12-30), goats and sheep in winter:** 3 of 14 went to the model, and "when do goats go into heat" got the heat-lamp answer through the model's tools. The older doe-in-heat row now takes when and "is my goat in heat" and the heat-lamp row no longer takes going into heat; a heated water bucket reaches the warm-water row; not chewing cud widens the off-feed row. "When do sheep go into heat" stays the model's: no row has the ewe's cycle yet.
- **Mixed day sweep five hundred and thirty-five (2026-12-30), appliances:** 1 of 14 went to the model: frost building up in the freezer, which widens core/house_fixes' freezer frost row (frost on the meat stays out). "The fridge isn't cold enough" gets core/home_trouble's food-first answer for a failing fridge or freezer (door shut, USDA hours, then the fans, seal, coils and compressor), on purpose.
- **Mixed day sweep five hundred and thirty-four (2026-12-30), fishing:** 3 of 14 went to the model. The best time of day to fish now routes to core/fishing_times' best_time_to_fish (dawn, dusk and the solunar periods in code; it asks for the town when none is set); setting the hook and spooling a reel are new core/woods_rules rows (a hook on the wall stays out).
- **Mixed day sweep five hundred and thirty-three (2026-12-30), bees in winter:** 4 of 14 went to the model. Wrapping a hive, opening it in winter and ordering bees reach core/animal_facts' older rows; "when should I check for mites" stays the model's (chickens get mites too).
- **Mixed day sweep five hundred and thirty-two (2026-12-30), mending:** 3 of 14 went to the model. Sewing or ironing on a patch is a new core/craft_rules row (a hole, a tire and a nicotine patch stay out); a zipper off one side widens the zipper row, whose answer now says how to put the slider back; thread bunching under the fabric reaches the older bird's nest row. In the cloud, test_reference_library_manager and test_web_push fail without the change too (missing libraries).
- **Mixed day sweep five hundred and thirty-one (2026-12-30), the house in winter:** 5 of 14 went to the model. Fogged windows, the heat while away and a baseboard heater's smell widen core/house_fixes' condensation, thermostat and burning-dust rows; a cold room, insulating a window and the thermostat at night reach older rows. A bare "the windows are fogging up" stays with the car answer (sweep 43's test); the house route needs "inside".
- **Mixed day sweep five hundred and thirty (2026-12-30), the chainsaw and firewood:** 2 of 14 went to the model. "What oil goes in the chainsaw" widens core/equipment_rules' bar oil row (it already points to the gas mix); a saw pinched in the cut reaches core/craft_rules' older pinched log row (sweep 57's test caught my first try, which sent it to equipment_rules).
- **Mixed day sweep five hundred and twenty-nine (2026-12-30), a road trip:** 11 of 14 went to the model. Staying awake and how often to stop on a long drive are a new core/truck_facts row, a dog in the car a new core/animal_facts row; food cold on a trip widens the cooler row; the check engine light and a flat on the highway reach older rows; "teach me to garden" now finds the gardening course. Packing, cheap gas, driving on empty, chickens on a trip and planning a trip stay the model's.
- **Mixed day sweep five hundred and twenty-eight (2026-12-30), garden planning:** 5 of 14 went to the model. Starting a garden is a new core/crop_growing row ending with the "teach me gardening" offer (never starting the course); the pH vegetables like is a new row (blueberries and potatoes keep their own, which three older tests caught); weeds, companion plants and lime reach older rows. "Teach me to garden" goes to the model while "teach me gardening" starts the course: the program's keywords lack "garden".
- **Mixed day sweep five hundred and twenty-seven (2026-12-30), hand tools:** 4 of 14 went to the model. Oiling garden tools widens core/equipment_rules' winter tools row and cleaning rusty tools core/house_fixes' rust row; a rusty wheelbarrow and fixing a hose leak reach their older rows.
- **Mixed day sweep five hundred and twenty-six (2026-12-30), house wiring:** 2 of 14 went to the model. A bigger bulb than the fixture's rating is a new core/house_fixes row (an LED's real watts count); what a three-way switch is reaches its older row.
- **Mixed day sweep five hundred and twenty-five (2026-12-30), the new year:** 9 of 14 went to the model. A new year's budget, decluttering the house, the old Christmas tree and sticking to resolutions reach older rows (widened); setting goals for the year is a new core/time_help row. A good resolution, a vision board, reviewing the year (Q16), midnight in New York and getting ready for the new year stay the model's. Three Qt screen tests fail here with or without this sweep (test_business_tagging, test_home_dashboard, test_private_budget): cloud only.
- **Mixed day sweep five hundred and twenty-four (2026-12-29), the orchard:** 2 of 14 went to the model. "Why didn't my apple tree fruit" widens core/land_rules' older won't-fruit row and "should I thin the apples" reaches its thinning row (new rows I first wrote duplicated both: six older sweeps' tests caught it).
- **Mixed day sweep five hundred and twenty-three (2026-12-29), food keeping and money basics:** the food keeping was all in code; 5 of 14 money questions went to the model. Renting or buying, a first credit card, what an IRA is, impulse buying and whether to pay a loan off early are new core/money_rules rows (the loan row only as a question: "I want to pay off my truck early" keeps sweep 119's).
- **Mixed day sweep five hundred and twenty-two (2026-12-29), the wood stove:** 1 of 14 went to the model. "Is it safe to burn cardboard in the stove" now routes to core/offgrid_rules' older cardboard row; the house smelling of smoke keeps the emergency answer.
- **Mixed day sweep five hundred and twenty-one (2026-12-29), the well and the water:** 2 of 14 went to the model. Sand in the water now routes to core/water_system's older sand row; a bare "the pump keeps cycling" stays the model's (sweep 412's cycling row needs "well pump" or "pressure tank").
- **Mixed day sweep five hundred and twenty (2026-12-29), woodworking:** 4 of 14 went to the model. Stain too dark and clamp marks or dents are new core/craft_rules rows (walnut keeps its own; coffee stains, a truck's dent kept out), filling a knot hole widens its epoxy knot row, and a smooth finish reaches its older glass-smooth row.
- **Mixed day sweep five hundred and nineteen (2026-12-29), house repairs and the car in winter:** the house repairs were all in code; 3 of 14 winter car questions went to the model. Whether to warm up the truck widens core/truck_facts' warm-up row, a defroster not working is a new row (a freezer's kept out), and snow tires reach core/equipment_rules' older row.
- **Mixed day sweep five hundred and eighteen (2026-12-29), pets and laundry:** the 14 pet questions were all in code; 3 of 14 laundry questions went to the model. Sap on clothes, a sweat stain and washing a pillow now route to core/house_fixes' older rows for them.
- **Mixed day sweep five hundred and seventeen (2026-12-29), kitchen care:** 4 of 14 went to the model. Burnt food on the oven's bottom and a smelly microwave widen core/house_fixes' oven and microwave rows; food sticking to cast iron is a new core/kitchen_making row; kitchen scissors joins the craft route's scissors line.
- **Mixed day sweep five hundred and sixteen (2026-12-29), compost:** 3 of 14 went to the model. What can be composted and worms in the compost are new core/crop_growing rows (a dog's worms and garden-soil worms kept out); chicken manure on the garden reaches its older manure row.
- **Mixed day sweep five hundred and fifteen (2026-12-29), lawn equipment:** 2 of 14 went to the model. A mower cutting uneven widens core/equipment_rules' uncut-strips row; a mower belt that came off or slips is a new row (a truck's or a dryer's belt kept out).
- **Mixed day sweep five hundred and fourteen (2026-12-29), baking:** 4 of 14 went to the model. Keeping a starter alive and fluffy biscuits widen core/kitchen_making's starter and flat-biscuit rows; how long yeast keeps and proofing it are a new row (a yeast infection, nutritional yeast and a car's starter kept out).
- **Mixed day sweep five hundred and thirteen (2026-12-29), plumbing and food storage:** plumbing was all in code; of storage only "the onions are going soft" went to the model, now core/offgrid_rules' stored-onions row.
- **Mixed day sweep five hundred and twelve (2026-12-29), firewood:** 2 of 14 went to the model, both with answers already in core/offgrid_rules (a maul that keeps getting stuck, bugs in the firewood): a route for each.
- **Mixed day sweep five hundred and eleven (2026-12-29), tires:** 6 of 14 went to the model. Seating a bead, tire slime, a sidewall and cracked tires are new core/equipment_rules rows (a weld's bead and play slime kept out); an inner tube and a wheelbarrow tire going flat reach older rows (my duplicates of those were caught by sweeps 55 and the bicycle sweep and removed). A wheelbarrow tire's pressure stays the model's.
- **Mixed day sweep five hundred and ten (2026-12-29), seed starting:** 2 of 14 went to the model. Testing old seeds (no "germination" said) widens core/crop_growing's seed-testing row and its planting route; how warm the seed starting mix should be widens the heat-mat row.
- **Mixed day sweep five hundred and nine (2026-12-29), the house in winter:** 6 of 14 went to the model. Dry air and a smelly humidifier are new core/house_fixes rows (dry skin, wood, bread and an incubator kept out); the cold upstairs and closing vents reach older rows; keeping warm without the furnace widens core/fix_rules' keeping-warm row.
- **Mixed day sweep five hundred and eight (2026-12-29), tools and fasteners:** 3 of 14 went to the model. A wall anchor that won't hold and nails that keep bending are new core/house_fixes rows (an anchor bolt in concrete or a boat's anchor kept out); cutting a 2x4 straight widens core/craft_rules' straight-cut row.
- **Mixed day sweep five hundred and seven (2026-12-29), dairy and fencing:** dairy was all in code (ice cream, a plain recipe, stays the model's). Fencing: tightening a sagging fence and a sagging wire fence widen core/shop_facts' sagging woven wire row; a wooden fence and a bare "the fence is sagging" stay out.
- **Mixed day sweep five hundred and six (2026-12-29), the generator:** 4 of 14 went to the model. "Keeps shutting off" widens core/fix_rules' no-start row; no power out of a running generator (breakers, GFCI, flashing the field) and fuel stabilizer (core/equipment_rules) are new rows; "can I run the fridge on the generator" reaches generator_size.
- **Mixed day sweep five hundred and five (2026-12-29), snow and ice:** 3 of 14 went to the model. Salt on concrete and a safe melt near plants widen core/house_fixes' salt-or-sand row; a bare "the door is frozen shut" stays the model's (sweep 71), and "the driveway is icy" keeps the icy roads answer (sweep 117).
- **Mixed day sweep five hundred and four (2026-12-29), soups and stews:** 8 of 14 went to the model. How long stock keeps widens core/kitchen_making's bone broth row and skimming the fat is a new row. Plain recipes (chili, beef stew, potato, chicken noodle and split pea soup, soup from leftovers) stay the model's, as kitchen sweep three decided; I wrote rows for them first and its test caught it.
- **Mixed day sweep five hundred and three (2026-12-29), animals in winter:** 3 of 14 went to the model and one was wrong: "how much should I feed chickens" got "Which animal?" (the hen feed branch only took "how much do they eat"); it and the pig feed branch now take "how much should I feed". The goats in winter row widens to frozen water and a heated shed.
- **Mixed day sweep five hundred and two (2026-12-29), after the holidays:** 9 of 14 went to the model. Taking the tree down, the needles and the ornaments are new core/house_fixes rows, the old tree had a row no route reached, and hoppin' John is a new core/kitchen_making row. Left to the model: resolutions, a goal for next year (Q22), a New Year's Eve snack and planning January. Sweep 501's Windows run failed once on security.html ("MIA is not defined", untouched code); its rerun passed.
- **Mixed day sweep five hundred and one (2026-12-28), the well and the water:** 5 of 14 went to the model. Sediment (widened), cloudy well or tap water and changing the filter had core/water_system rows no route reached; checking the pressure tank and a softener using too much salt are new rows. A bare "the water is cloudy" stays the model's (sweeps 84 and 136 keep it off: a fish tank or a pond).
- **Mixed day sweep five hundred (2026-12-28), mending and the sewing machine:** 3 of 14 went to the model. Thread that keeps breaking, the needle for denim and a seam that came apart had core/craft_rules rows no route reached.
- **Mixed day sweep four hundred and ninety-nine (2026-12-28), the hose and outdoor water:** 3 of 14 went to the model. A garden hose leaking at the connection widens core/house_fixes' hose connection row (not a radiator, washer or car hose), a stuck hose reel is a new row, and "a kinked hose" widens core/crop_growing's kinking row (my first kink row duplicated it; sweep 59's test caught it).
- **Mixed day sweep four hundred and ninety-eight (2026-12-28), starting the garden:** 13 of 14 already answered in code. "What should I add to clay soil" had core/crop_growing's clay row, which no route reached.
- **Mixed day sweep four hundred and ninety-seven (2026-12-28), sharpening:** 13 of 14 already answered in code. "My knife is dull" widens core/kitchen_making's knife sharpening row (not a pocket, hunting or fillet knife).
- **Mixed day sweep four hundred and ninety-six (2026-12-28), the bike:** 9 of 14 went to the model. Squealing brakes, tire pressure, skipping gears, oiling the chain, a wobbly wheel and the seat (widened to "too low") had core/equipment_rules rows no route reached; a bike chain's tension, a rusty chain and a loose kickstand are new rows. My first seat row duplicated the older one (test_bicycle_cart_sweep caught it).
- **Mixed day sweep four hundred and ninety-five (2026-12-28), the chainsaw:** 5 of 14 went to the model. A saw that bogs down and a chain that won't move are new core/equipment_rules rows; the air filter and core/woods_rules' chaps had rows no route reached. A bare "how tight should the chain be" stays the model's (a bike's or a saw's).
- **Mixed day sweep four hundred and ninety-four (2026-12-28), the wood stove:** 3 of 14 went to the model. A stove smoking into the house reaches core/fix_rules' row (offgrid_rule's route took it and had nothing); "clean the ash out" widens core/offgrid_rules' ash row. A bare "door gasket is leaking" stays the model's (fridge, oven or stove).
- **Mixed day sweep four hundred and ninety-three (2026-12-28), the car and cleaning the house:** the car's 14 were all answered in code. Cleaning: 7 of 14 went to the model; gum in hair (it got the carpet's gum answer) and crayon on a wall are new core/house_fixes rows, the musty-house row widens to "a musty smell in the closet" (the basement's took it), and a water ring goes to core/craft_rules' row.
- **Mixed day sweep four hundred and ninety-two (2026-12-28), dogs and cats:** 13 of 14 already answered in code. "How do I get the dog to stop barking" widens core/animal_facts' barking row ("get ... to stop barking").
- **Mixed day sweep four hundred and ninety-one (2026-12-28), the bathroom:** 9 of 14 went to the model. Mold on grout, soap scum, regrouting and no shower pressure (the shower row widened to "no") had core/house_fixes rows no route reached; a fogged mirror, a loud fill, a loose towel bar and a musty bathroom are new rows (the drain-smell row now stands aside for musty, mildew and damp).
- **Mixed day sweep four hundred and ninety (2026-12-28), kitchen appliances:** 4 of 14 went to the model and one was wrong: a smelly disposal got the jammed one's answer (a new row before it). A microwave that "stopped heating" and a warm freezer widen their rows; an ice maker had a row no route reached; a dishwasher that won't start is a new row in `APPLIANCES` (in `RULES` the appliance exclusion hid it).
- **Mixed day sweep four hundred and eighty-nine (2026-12-28), doors and windows:** 5 of 14 went to the model. A drafty window had a core/house_fixes row no route reached; a storm door closing too fast widens its row; a window that won't open (painted shut), a beeping garage opener (its backup battery), a key that won't turn (graphite, not oil) and a sliding glass or patio door (track and rollers) are new rows. A bare "sliding door" keeps the barn door's answer, a homestead word. test_email_drafts' window copy and test_phone_server's settings switch fail here without the change too (cloud-only).
- **Mixed day sweep four hundred and eighty-eight (2026-12-28), the roof and outside:** 5 of 14 went to the model. A blown-off shingle and a foundation crack had core/house_fixes rows no route reached; a leaky skylight and rotting deck boards had core/shop_facts rows (my first try duplicated them; sweeps 37 and 53 and the roofing sweep caught it); pressure-washing siding is a new row.
- **Mixed day sweep four hundred and eighty-seven (2026-12-28), heating and cooling:** 3 of 14 went to the model. A furnace "cycling" on and off widens the short-cycling row; a cold room had a row no route reached; ice on a heat pump is a new row. "The furnace smells like burning" gets the fire floor: left as it is (it could be a fire; the season's first burn-off of dust is the usual cause, a question for Zac if he wants a calmer answer).
- **Mixed day sweep four hundred and eighty-six (2026-12-28), laundry:** 2 of 14 went to the model and one was wrong: "my whites turned gray" got the dye-run answer; gray, dingy and yellowing whites now get the keeping-whites-white row (buildup: no overloading or overdosing, an oxygen bleach soak), pink and blue keep the dye run (sweep 131 expected the old). Red wine on clothes is a new row; gum on clothes had a row no route reached.
- **Mixed day sweep four hundred and eighty-five (2026-12-28), painting:** 7 of 14 went to the model. Peeling paint and primer had core/house_fixes rows no route reached; paint off your hands, painting over wallpaper, drying and recoat times, cleaning paint brushes (not a wire, toilet or hair brush) and painting trim (with tape, the older cutting-in row) are new rows.
- **Mixed day sweep four hundred and eighty-four (2026-12-28), electrical:** 5 of 14 went to the model and one was wrong: an extension cord for a space heater got core/offgrid_rules' cord-for-a-tool sizing; it now stands aside for house_fixes' "never". A dead outlet had a row no route reached; how much on one outlet, half the house out (a lost leg: call the power company) and a buzzing dimmer are new rows; core/shop_sums.wire_for_amps answers a gauge with its breaker.
- **Mixed day sweep four hundred and eighty-three (2026-12-28), plumbing:** all 14 answered in code, two by the wrong row. A rocking toilet got the wax ring replacement (that row no longer takes "rock"; its own row tightens the nuts and shims first). Banging pipes got "clicking in the walls is harmless": a new water hammer row (arrester, pressure, straps) before it; heating and steam pipes stay where they were. Sweeps 17 and 140 expected the old text.
- **Mixed day sweep four hundred and eighty-two (2026-12-28), bugs in the house:** 5 of 14 went to the model. Pantry moths and carpenter ants had core/house_fixes rows no route reached; the mosquito row widens to "keep mosquitoes away" (not near animals, a tank or a bite); boxelder bugs are a new row; gnats in houseplants route to crop_growing.
- **Mixed day sweep four hundred and eighty-one (2026-12-28), keeping food:** 4 of 14 went to the model. Mold on cheese, moldy bread and the fridge's temperature had core/kitchen_making rows no route reached; an opened ham widens the deli meat row (3 to 5 days, named in its text).
- **Mixed day sweep four hundred and eighty (2026-12-28), what can go where in the kitchen:** all 14 went to the model. New core/house_fixes rows: glass (Pyrex), plastic, styrofoam, ceramic, paper and silicone in the oven or microwave, foil or parchment in an air fryer, parchment in the oven (and wax paper never), mason jars in the freezer, a hot pan in cold water, and what goes in the dishwasher (Instant Pot lid and ring yes; wood, cast iron, good knives no); one house_fix route. Oven canning stays canning's.
- **Mixed day sweep four hundred and seventy-nine (2026-12-28), cookware:** a wrong answer: "can cast iron go in the oven" got canning's "never: oven canning is unsafe", because core/canning_times read "can ... in the oven" as canning; it now skips "can X go/be in" (real oven, dishwasher and microwave canning still get the never). Cast iron in the oven, a stained stainless pan, an enameled Dutch oven and a cracked wooden spoon are new core/house_fixes rows; the other 10 already answered in code.
- **Mixed day sweep four hundred and seventy-eight (2026-12-28), bread:** 8 of 14 went to the model. Hooch, dense sourdough and a loaf spread flat had core/kitchen_making rows no route reached; feeding a starter and a loaf's done temperature widen two rows; dough proofed (the poke test), a crisp crust (bread only: a pie's or pizza's stays off it) and all-purpose flour for bread are new rows.
- **Mixed day sweep four hundred and seventy-seven (2026-12-27), firewood:** 5 of 14 went to the model. An axe or a maul, knotty wood and burning wet wood widen core/offgrid_rules' rows; a stuck wedge and kindling (core/woods_rules) had rows no route reached; a face cord is a new row. A full cord keeps its own answer.
- **Mixed day sweep four hundred and seventy-six (2026-12-27), mice and rats:** 10 of 14 went to the model. Mouse-proofing, sealing holes and a shed or garage widen core/house_fixes' mice row; droppings found in a drawer widen the cleanup row; the best mouse trap's bait and core/animal_care's rats in the coop had rows no route reached; mothballs and peppermint oil are new rows. A camper (house_fix never answers for one) and the cat's mouse stay the model's. (test_orb_presence fails in the cloud without the change too.)
- **Mixed day sweep four hundred and seventy-five (2026-12-27), poultry in winter:** 10 of 14 already answer in code. What to feed chickens in winter is a new core/animal_facts row (narrowed after it took the older "how much feed" and "scratch" rows); winter scratch had a row no route reached; a duck's open water (it got raising ducks) and a heated pond (it got the pond answer) reach ducks in winter, widened to "heated" only (every "heat" took the heat lamp's). Found on the way: "what should I feed my chickens" got "what not to feed"; that row now needs a negative. (test_today fails in the cloud without the change too.)
- **Mixed day sweep four hundred and seventy-four (2026-12-27), power tools:** 7 of 14 went to the model. Concrete and tile drilling and plywood blades had core/craft_rules answers no route reached; squaring a board and miters that won't close widen two of its rows; a drywall anchor by weight (core/house_fixes) and changing a jigsaw blade (core/equipment_rules) are new rows. Sweep 59's test had left a masonry bit to the model (no answer then); it now expects the concrete drilling answer.
- **Mixed day sweep four hundred and seventy-three (2026-12-27), fire making:** 10 of 14 already answer in code. "What wood burns longest" reaches core/firewood's hottest woods (no route reached it); putting out a campfire, fatwood (found in old pine stumps, not made) and a fire kept going all night outside are new core/woods_rules rows ahead of the stove banking row, which had answered the outdoor fire with the wood stove.
- **Mixed day sweep four hundred and seventy-two (2026-12-27), the dairy kitchen:** 11 of 14 already answer in code (yogurt, butter, cheeses, sour cream, ghee, freezing milk). Raw milk's keeping had an answer no route reached; how long homemade butter keeps and what to do with buttermilk are new rows in core/kitchen_making, next to the butter recipe (a buttermilk substitute and butter on the counter keep their own).
- **Mixed day sweep four hundred and seventy-one (2026-12-27), garden tools:** 9 of 14 went to the model. A wheelbarrow tire, oiling a handle, sharpening a shovel and a hose in winter had answers no route reached; loppers that won't cut widen core/equipment_rules' pruner sharpening row; sticky pruners, tools put away for winter, a rake missing teeth and a leaking hose nozzle are new TOOLCARE rows. (test_ownership and test_accessibility fail in the cloud without the change too.)
- **Mixed day sweep four hundred and seventy (2026-12-27), seed starting:** 12 of 14 already answer in code. "What's damping off" went to the model because the garden trouble route took only "what is" (now both); "what soil should I use for seeds" widens core/crop_growing's seed-starting mix row, and the potting mix row leaves seeds to it. A grow_rule route of mine for damping off duplicated the garden trouble one (the pest sweep's test caught it).
- **Mixed day sweep four hundred and sixty-nine (2026-12-27), house repairs:** all 14 answer in code (a faucet, a running toilet, a drain, the disposal, a switch, an outlet, a squeaky door, drywall, a drafty window, a drawer, a wobbling fan, a GFCI, a tripping breaker). One wrong answer: a cabinet door that won't stay closed got the house door's latch answer. That row now stands aside for cabinets and cupboards, and core/house_fixes' cabinet hinge row is widened to take it, with a sentence on a door that won't stay shut.
- **Mixed day sweep four hundred and sixty-eight (2026-12-27), soap and candles:** lye soap, soft soap, the cure, beeswax candles, tunneling, wick size, lip balm, rendering beeswax, a salve and soda ash already answer in code. Candles from tallow widen core/craft_rules' candles row; lye-heavy soap reaches its harsh soap answer; essential oils got the base oils' answer (that row now stands aside for them, and the older scenting row answers; my own row duplicated it and came out); bacon grease in soap is a new row.
- **Mixed day sweep four hundred and sixty-seven (2026-12-27), dressing for the cold:** 13 of 14 went to the model. Layers, warm hands, warm feet and a phone in the cold reach core/offgrid_rules' older rows no route reached (a base layer and wool socks widen two of them); drying boots widens core/house_fixes' wet boots row; wet gloves, frostnip and a cold face are a new `COLD_WEAR` table checked last in `offgrid_rule`. My first rows for layers, hands, feet, the phone and boots duplicated older ones and came out. "My fingers are numb" stays the model's (it can be medical).
- **Mixed day sweep four hundred and sixty-six (2026-12-27), the vehicles:** a wheelbarrow flat, a tractor in the cold, plugging a tire, a dead battery, jump-starting, streaking wipers, coolant, the check engine light, squeaking brakes, the oil change and pulling to one side already answer in code. Tire pressure in winter and a block heater reach core/truck_facts' answers no route reached; dim headlights are a new row before its foggy headlights.
- **Mixed day sweep four hundred and sixty-five (2026-12-27), plumbing:** a leaky faucet, a running toilet, a slow drain, a toilet without a plunger, a clogged shower head, flushing the water heater, no hot water, a humming disposal, banging pipes (water hammer), a leak under the sink, a cycling well pump and sulfur water already answer in code. A noisy water heater and low pressure at the shower reach core/house_fixes' answers no route reached.
- **Mixed day sweep four hundred and sixty-four (2026-12-27), winter garden planning:** onion seeds, apple trees, grapes, ordering seeds, crop rotation, a raised bed, tomato seed timing, a soil test and raspberries already answer in code. Pruning blueberries, a cover crop and liming reach core/land_rules' answers and planning the layout core/crop_growing's, none of which a route reached; "what do I do with the garden in winter" widens core/offgrid_rules' put-to-bed row. (tests/test_phone_history.py and sweep 190's catch-up test fail in the cloud without this change too.)
- **Mixed day sweep four hundred and sixty-three (2026-12-27), sharpening:** a kitchen knife, an edge that won't hold, a pocket knife, an axe or hatchet, scissors, whetstone grit, a drill bit, pruners and a mower blade already answer in code. Honing and a dished whetstone reach core/equipment_rules' answers no route reached; knives in the dishwasher widen its knife care row. A bare "what angle do I sharpen at" stays the model's (a knife or a chisel?).
- **Mixed day sweep four hundred and sixty-two (2026-12-27), ice and snow:** salt on concrete, an icy driveway, snow off the roof, roof load, a barn door freezing and a frozen car door already answer in code. Ice on the steps and winter hoses reach answers no route reached; ice melt that won't hurt the dog and "the gate is frozen shut" widen core/offgrid_rules' rows; a frozen lock reaches the car lock answer; sand on ice widens sweep 424's salt-or-sand row (my own sand row duplicated it and came out); shoveling the deck and icicles are new first `WINTER_HOUSE` rows.
- **Mixed day sweep four hundred and sixty-one (2026-12-27), the dairy:** yogurt, runny yogurt, butter, raw milk's keeping time, cream cheese, whey, dry cheese, ricotta, separating cream, goaty milk, freezing milk, mozzarella and butter that won't come already answer in code. "Should I pasteurize my milk" reaches core/animal_facts' answer, which no route reached. (tests/test_quick_capture.py::test_the_box fails in the cloud without this change too.)
- **Mixed day sweep four hundred and sixty (2026-12-27), the wood stove:** lighting it, a poor draw, cleaning the chimney, the best wood, pine, banking overnight, creosote, pipe temperature, cardboard, hissing wood, ashes and seasoned wood already answer in code. The glass on the stove's door going black widens core/offgrid_rules' stove glass row; a bare "smoke is coming into the room" stays the model's, since it may be a fire.
- **Mixed day sweep four hundred and fifty-nine (2026-12-27), broth and soup:** bone broth, pressure canning broth, lard, leftover ham and thickening already answer in code. Broth's fridge time, simmering, skimming and stock from a carcass widen the bone broth row; "less salty" widens the salty row; freezing soup in mason jars got the canning answer (the canning soup row now stands aside for freezing) and is a new first `BAKING_DAY` row, with broth that didn't gel and vegetable stock (sweep 108's test now expects vegetable broth to get it); homemade soup's keeping time reaches the cooked dish row.
- **Mixed day sweep four hundred and fifty-eight (2026-12-27), the chainsaw:** sharpening, bar oil, the gas mix, felling, how often to sharpen, smoking and winter storage already answer in code. Bogging down and chaps reach core/craft_rules' answers, what size of saw the firewood saw (widened), and a saw, trimmer, mower or generator that won't start after sitting core/fix_rules' small engine answer ("all winter" had gone to the root cellar's route, which then gave nothing). A bare "the chain keeps coming off", "how tight should the chain be" and "the saw is cutting crooked" stay the model's: they could be a bike's chain or a table saw.
- **Mixed day sweep four hundred and fifty-seven (2026-12-27), goats in winter:** a heat lamp, winter hay, frozen water, bloat, minerals, a runny nose and not drinking already answer in code. A pregnant doe lying down (it watches for pregnancy toxemia), a dry goat barn and warm water for goats, sheep and cattle are new first `GOATS_COLD` rows (a horse's warm water stays sweep 433's); "need a coat" with no season widens the blanketing row, and blanketing, snow and a winter hoof trim reach answers no route reached.
- **Mixed day sweep four hundred and fifty-six (2026-12-27), winterizing the house:** drafty windows, plastic on windows, a drafty door, ice dams, sweating windows, the furnace filter and a dry house already answer in code. Attic insulation, air leaks and closing vents reach core/house_fixes' answers no route reached; a temperature at night and insulating the whole basement widen older rows, a cold floor reaches core/offgrid_rules' cold floors, and pipes in a crawlspace are a new first `WINTER_HOUSE` row. My basement and cold-floor rows duplicated the interior finishing sweep and sweep 68 and came out.
- **Mixed day sweep four hundred and fifty-five (2026-12-27), bees in winter:** wrapping, a dead hive, a candy board, opening in winter, honey for winter, dead bees out front, cleansing flights and a light hive already answer in code. Mice in the hive (it got mice in the house), alive in winter, mites in winter and the spring check reach core/animal_facts' bee rows no route reached; bees fed in winter reach the fondant row (widened; it got the fall prep), and a moisture quilt ("which animal?") is a new first `BEES_COLD` row.
- **Mixed day sweep four hundred and fifty-four (2026-12-27), the generator and the outage:** generator size, the garage, hooking up, run time, won't start, monthly runs, what 3,500 W runs, food without power and a gas stove for heat already answer in code. Staying warm with the power out got the outage plan's fridge steps: core/outage_plan stands aside for it, and it reaches core/fix_rules' older row (widened; my own row duplicated it, which sweep 142 caught, and came out). Keeping the freezer cold reaches outage_plan's freezer answer, storing gas core/offgrid_rules' (no route), and an outage kit is now a trigger of the 72-hour kit.
- **Mixed day sweep four hundred and fifty-three (2026-12-26), the root cellar:** the cellar's temperature, apples with potatoes, sprouting potatoes, carrots, onions, mice and soft apples already answer in code. Cabbage, a cellar too damp and potatoes that froze are new core/land_rules keeping rows; curing sweet potatoes, washing potatoes before storing and rotting squash widen the older ones (a squash vine and bagged frozen potatoes stay off); garlic in the cellar reaches core/kitchen_making's answer no route reached.
- **Mixed day sweep four hundred and fifty-two (2026-12-26), dogs and cats in winter:** how cold, a coat, cracked paws, road salt, eating snow, a dog that drank antifreeze (the floor), an old dog stiff and shivering already answer in code. A barn cat's shelter got the survival course's shelter for a person (core/lesson_answer's exclusion now takes "for a barn cat"); it, antifreeze and feeding more in winter are new first `DOGS_COLD` rows; a cat's water bowl widens sweep 410's dog row (my own row duplicated it and came out); an outdoor cat in winter and a dog outside in the cold had answers no route reached.
- **Mixed day sweep four hundred and fifty-one (2026-12-26), maple sugaring:** thirteen of fourteen already answer in code (when to tap, taps per tree, sap to syrup, doneness, other trees, keeping sap, cloudy syrup, filtering, tree size, boiling indoors, storing, pulling taps). "What's sugar sand" reaches core/woods_rules' filtering row, which explains it (no route reached it).
- **Mixed day sweep four hundred and fifty (2026-12-26), seed starting indoors:** when to start tomatoes, leggy seedlings, grow light height and hours, damping off, hardening off, watering, potting up, white fuzz, onions from seed and yellowing already answer in code. A heat mat and the seed-starting mix (core/crop_growing, no route) and how long pepper seeds take (the peppers-won't-germinate row, widened) were the model's.
- **Mixed day sweep four hundred and forty-nine (2026-12-26), sheep in winter:** a barn, hay, shearing before lambing, a ewe down, pregnancy, gestation, a coat, snow for water, hooves, coughing, copper and weaning already answer in code. A good mineral for sheep (no route reached core/animal_facts' answer) and keeping the lambs warm (it got "which animal?"; sweep 439's newborn row, widened) were the model's.
- **Mixed day sweep four hundred and forty-eight (2026-12-26), the wood shop in winter:** heating the shop, acclimating wood, cupping, drying green wood, a finish that won't dry, a cutting board finish and a cracked bowl already answer in code. Seven had answers no route reached: poly in a cold garage, lumber moisture, gluing in a cold shop (sweep 356's row, widened) and tools rusting in winter (core/shop_facts), warping and oiling a cutting board (craft_rules). Rust on a table saw is a new first `WINTER_SHOP` row. My cold-glue row and an equipment_rule route for tool rust duplicated older answers (sweeps 19, 356, 420 and the metalwork sweep caught them) and came out.
- **Mixed day sweep four hundred and forty-seven (2026-12-26), cattle in winter:** hay, shelter, a stock tank, how cold, calving dates and signs, water, extra feed, a weak calf and acres per cow already answer in code. A shivering cow got the goat or sheep answer (sweep 427 moved calves out of that row and left cows): cows now have their own row. Calves born in the snow ("which animal?") is a new row; a windbreak widens the cattle-in-winter row, and minerals in winter reaches the cattle minerals row no route reached.
- **Mixed day sweep four hundred and forty-six (2026-12-26), rabbits:** hay, breeding, pregnancy, fur pulling, eyes opening, weaning, not eating, sexing, butchering age, sore hocks and how many for meat already answer in code. Rabbits outside in winter had an answer no route reached; a rabbit's water freezing is a new first `RABBITS_COLD` row (sweep 101's "the rabbit water bottle froze", which got the general cold answer, now reaches it; its test was pointed there), and carrots for rabbits (the food table's "which animal?") a new row before the greens.
- **Mixed day sweep four hundred and forty-five (2026-12-26), the well and plumbing in winter:** a pump that keeps running, a waterlogged tank, a well freezing, low pressure, testing, sulfur smell, shocking, frozen pipes, dripping faucets, a popping or draining water heater and a frozen spigot already answer in code. The water heater's temperature (core/house_fixes, no route reached it) and insulating the pump house (a new `WINTER_HOUSE` row) were the model's.
- **Mixed day sweep four hundred and forty-four (2026-12-26), ducks in winter:** a heat lamp, frozen water, swimming, a pond, limping, living with chickens, how cold, frostbite and niacin already answer in code. Duck feed and bedding had answers no route reached; ducks that stopped laying (they got the laying breeds) and ducks out in the snow (it got "which animal?") are new first `GEESE_COLD` rows. "How many ducks should I keep" stays the model's.
- **Mixed day sweep four hundred and forty-three (2026-12-26), bread in a cold kitchen:** a sluggish starter, doneness, dense bread, bread by hand, kneading, a hard crust, freezing dough, collapse and feeding a starter already answer in code. "Can I proof bread in the oven" got canning's never (core/canning_times read the verb "can" as canning; it now skips "can I/we/you", and "can I can tomatoes in the oven" still gets it). A cold rise (it got dense bread's), where to rise dough in winter, proofing in the oven and a starter in winter are new first `BAKING_DAY` rows; storing homemade bread widens the older storing row (my duplicate came out).
- **Mixed day sweep four hundred and forty-two (2026-12-26), pigs in winter:** warmth, frozen water, bedding, shivering, shelter size, butcher age, rooting, sickness and a cough already answer in code. Butcher weight and pig feed had answers no route reached; feeding in winter, out in the snow and frozen food (it got "which animal?") are new first `HOG_DAY` rows.
- **Mixed day sweep four hundred and forty-one (2026-12-26), selling handmade work at a fair:** sales tax and card payments already answer in code. A first market, the booth, how much to bring, a juried show, end-of-day discounts and insurance (core/money_rules) had answers no route reached; pricing boards, spoons and bowls reaches core/craft_rules' pricing (the 100th sweep's row widened; my own duplicate came out); displaying wood, what sells best, haggling and a booth sign are new first `MARKET` rows.
- **Mixed day sweep four hundred and forty (2026-12-26), soap and candles:** curing, lye safety and sums, soft soap, soda ash, tallow, wick size, wet spots and curing candles already answer in code. A beginner's soap recipe (its lye, about 4.5 oz at 5% superfat, checked against the oils' values in the test) and which candle wax are new first `SOAP` rows; tunneling and fragrance had answers no route reached; "why did my soap crack" widens sweep 104's row.
- **Mixed day sweep four hundred and thirty-nine (2026-12-26), kidding:** telling she's pregnant, how long, feeding her, a kidding kit, colostrum, weaning and a swollen udder already answer in code. A goat about to kid (the birth-signs row widened), a CDT shot before kidding (it got the birth signs), dipping the navel and keeping newborn goat kids warm (new first `LAMBING` rows) were the model's. A bare "the kid isn't nursing" or "newborn kids" stays the model's, since a kid may be a child.
- **Mixed day sweep four hundred and thirty-eight (2026-12-26), a vehicle in winter:** the block heater, a cold start, a windshield cover, tire pressure, a winter kit, snow tires and frozen wipers already answer in code. "My battery keeps dying in the cold" got the phone's battery answer: routed to core/truck_facts. Frozen locks, getting unstuck and de-icing (answers no route reached), warming it up, frozen washer fluid (it got the iced windshield's; that row now keeps fluid out) and a full tank (new `CAR_CARE` rows) were the model's.
- **Mixed day sweep four hundred and thirty-seven (2026-12-26), the wood stove:** keeping it going all night, smoking into the room, the chimney, creosote, black glass, pine, dry firewood, draw, pipe temperature, ashes and banking already answer in code. "How do I start a fire in a cold wood stove" got the house-fire reply (the floor's own lighting words miss "a cold stove"): a new core/calm_checks entry under DEC-0314, with a fire said beside it still on the floor. A stove fire that keeps going out ("overnight" stays sweep 34's), the hottest wood and a kettle for humidity are new core/offgrid_rules rows.
- **Mixed day sweep four hundred and thirty-six (2026-12-26), planning next year's garden:** ordering seeds and chicks, chickens for a family, garden size, start dates, meat birds, pruning and the last frost already answer in code. Planning the garden (core/crop_growing, no route reached it), what to plant first (a new first `COVER` row), "rotate my garden beds" (the rotation route widened) and "how many tomato plants do I need" (core/garden_facts.plants_for, with no family said) were the model's. Left to the model: a homestead budget for next year, with nothing to work it from.
- **Mixed day sweep four hundred and thirty-five (2026-12-26), the chainsaw and firewood:** a cold start, the mix, felling, cutting crooked, chain tension, a smoking bar, stalling and kickback already answer in code. Bar oil and storing a saw (core/equipment_rules) and bucking (core/woods_rules) had answers no route reached; chaps, firewood length and cutting below zero (glue, stain and finishes kept out) are new first `DEEP_COLD` rows.
- **Mixed day sweep four hundred and thirty-four (2026-12-26), sharpening in the shop:** the chainsaw (how and how often), an axe, a plane iron, flattening a stone, drill bits, a hand saw, honing, angles, mower blades, stropping, a card scraper and a chattering plane already answer in code. Only a sharpening grit was the model's (and core/craft_rules' sandpaper grits would have taken it): a new core/equipment_rules row, and the sandpaper row keeps out sharpening words.
- **Mixed day sweep four hundred and thirty-three (2026-12-26), horses in winter:** blanketing, hay, not drinking, rain rot and losing weight already answer in code. Shoes, the farrier and clipping (core/animal_facts, answers no route reached), snow balling in the hooves and warm water (older rows, widened), and out in the snow, telling if he's cold, riding in snow (a bike kept out) and shivering (new first `HORSES_COLD` rows) were the model's. Sweep 107 had "the horse is shivering" in its near-misses (then only the goat answer could take it); it now has its own horse answer, so it came out of that list.
- **Mixed day sweep four hundred and thirty-two (2026-12-26), laundry in winter:** a slow dryer, a smelly washer, wool socks, mud, towel temperature already answer in code. "How do I get the smell of smoke out of clothes" got the house-fire reply: a new core/calm_checks entry under DEC-0314 (only that phrase is taken out; a fire said beside it still gets the floor, tests/test_calm_checks.py). The dryer vent, musty towels and work-clothes stains (core/house_fixes, answers no route reached), line-drying in winter, no dryer, drying by the stove, clothes still wet (won't spin stays sweep 44's) and the dryer at night (new `WINTER_HOUSE` rows) were the model's.
- **Mixed day sweep four hundred and thirty-one (2026-12-26), on the ice:** ice thickness for walking and a truck, drilling a hole, bait, gear and cleaning a perch already answer in code. Gray ice, perch depth, a tip-up, keeping the hole open, the best time, what to do if you fall through (how-to only: "my son fell through the ice" and "the ice is cracking under me" keep the first-aid and shelter floors, checked) and keeping the catch (new first rows in core/woods_rules' `DEEP_COLD`) were the model's. Left to the model: fish from a frozen pond.
- **Mixed day sweep four hundred and thirty (2026-12-26), bees in winter:** alive or not, honey for winter, flying in winter, feeding and fondant already answer in code. Wrapping, opening in the cold, dead bees out front, a mouse guard, ventilation and the spring check (core/animal_facts, answers no route reached), a candy board (the fondant row, widened) and heavy in back (a new first `BEES_COLD` row; a light hive stays sweeps 28 and 66's) were the model's or "which animal?".
- **Mixed day sweep four hundred and twenty-nine (2026-12-26), starting seeds indoors:** when to start tomatoes, how to start, leggy seedlings, a grow light's height and hours, damping off, hardening off, seeds not sprouting and watering already answer in code. A heat mat and potting up (core/crop_growing, answers no route reached) and the best seed-starting mix and light to germinate (new first rows in `COVER`) were the model's.
- **Mixed day sweep four hundred and twenty-eight (2026-12-26), maple sugaring:** when to tap, taps a tree, a tree's size, sap to syrup, keeping sap, cloudy sap, telling it's done, boiling indoors, filtering and storing already answer in code. "What temperature is syrup done" got the sap ratio from the maple_syrup route, so a new woods_rule route sits ahead of it; other trees to tap and crystals (core/woods_rules, answers no route reached) and pulling the taps (a new first `SUGARBUSH` row; a stripped thread tap kept out) were the model's.
- **Mixed day sweep four hundred and twenty-seven (2026-12-26), cattle in winter:** hay a day, shelter, how cold is too cold, calving dates and signs, grain, cows an acre, snow for water and a bloated heifer (the vet floor) already answer in code. Open water, frostbite, whether they need salt (licking it a lot stays sweep 156's) and water a day (new first rows in core/animal_facts' `GOATS_COLD`) were the model's; a shivering calf got the goat answer, and now gets the older cold-calf one (calves out of the goat row; my own calf row duplicated it).
- **Mixed day sweep four hundred and twenty-six (2026-12-26), the pantry in winter:** storing potatoes, onions, squash, apples and carrots, sprouting potatoes and onions, potatoes beside onions, a root cellar's cold, flour and rice already answer in code. Green potatoes (sweep 51's row, widened to "green potatoes" with animals kept out), squash getting soft spots (sweep 153's row, widened) and bugs in flour (the weevils row) were answers no route reached; my own new rows duplicated the first two and came out.
- **Mixed day sweep four hundred and twenty-five (2026-12-25), Christmas leftovers:** freezing ham, a ham bone, leftover turkey, eggnog, wrapping paper, a tree for the goats, storing lights and ham and bean soup already answer in code. How long leftover ham keeps (the leftovers row), freezing mashed potatoes (it got the mashed-potato recipe) and how long pie keeps (new first rows in core/kitchen_making's `HOLIDAY_TABLE`; the leftovers row keeps out pie), turkey for a dog (a new core/animal_facts row before the bones row; bones keep theirs) and recycling the tree (core/house_fixes, an answer no route reached) were the model's.
- **Mixed day sweep four hundred and twenty-four (2026-12-25), ice and snow around the place:** salt on concrete, salt alternatives, ice melt and dogs, a roof's snow load, starting a snowblower, its oil, one not throwing and shoveling without hurting your back already answer in code. Ice on the steps and a driveway kept from icing (the icy-steps row, widened), sand or salt and wood ash on ice (the salt-or-sand row, widened), raking a roof and ice dams (core/offgrid_rules) were all answers no route reached.
- **Mixed day sweep four hundred and twenty-three (2026-12-25), chickens in winter:** light in the coop, water that freezes, a frostbitten comb, heat, winter feed, a winter molt, frozen eggs being safe, scratch, a puffed-up hen and deep litter already answer in code. "Stopped laying in winter" (why_hens_not_laying's route kept out every "laying in ..."; seasons now pass), chickens in the snow and a dry coop (older answers widened; my own new rows duplicated them) and why eggs froze (an answer with no route) were the model's or "which animal?".
- **Mixed day sweep four hundred and twenty-two (2026-12-25), sheep in winter:** hay for the winter, a limping sheep, trimming hooves, snow for water, a ewe down (the vet floor), pregnancy, minerals, copper, a runny nose, sheep an acre and worming already answer in code. A barn in winter and foot rot (core/animal_facts, answers with no route) and shearing before winter (a new `GOATS_COLD` row; it got "which animal?") were the model's.
- **Mixed day sweep four hundred and twenty-one (2026-12-25), a winter's heating bill:** the thermostat, a space heater's cost, lowering the bill, wood against propane, closing vents, the attic, away settings and propane for the winter already answer in code. Finding drafts, a ceiling fan in winter, sealing doors and thermal curtains (core/house_fixes, answers with no route), plastic on the windows (a car's kept out) and a heat pump in the cold (one blowing cold or iced kept out, sweep 30's) were the model's; the last two are new first rows in `WINTER_HOUSE`.
- **Mixed day sweep four hundred and twenty (2026-12-25), the shop in the cold:** rusting tools, draining a compressor, epoxy, a chainsaw in the cold, a chisel, a burning blade and a cutting board's finish already answer in code. Glue in the cold (sweep 356's glue row, widened; my own duplicated it), too cold for polyurethane (the finishing heat, widened), water in a compressor (core/craft_rules' draining, widened), spray paint in the cold, storing paint over winter and tool batteries (new first rows in core/shop_facts' `WINTER_SHOP`) were the model's.
- **Mixed day sweep four hundred and nineteen (2026-12-25), a winter outage:** food in the fridge, staying warm, a generator in the garage, hooking it up, its size and fuel, pipes, food after and a phone's charge already answer in code. A gas stove for heat (core/fix_rules, an answer with no route), a propane heater indoors (a gas smell, sickness and outbuildings kept out) and the power coming back (new first rows in `OUTAGE`) were the model's. Left as designed: "the power went out" / "is out" / "came back" go to the model's power_outage tool, which keeps the outage clock (an action, so not started from a route); "how long will my freezer stay cold" with no outage said is the model's too.
- **Mixed day sweep four hundred and eighteen (2026-12-25), goats in winter:** how cold, a heat lamp, hay, frozen water, kidding supplies, shivering, scours, hooves and bloat already answer in code. Pregnancy signs and minerals (core/animal_facts, answers with no route), when goats kid, blanketing ("need a coat" stays sweep 357's) and a Christmas tree (it got "which animal?"; an ornament or tinsel eaten kept out) are new `GOATS_COLD`, with the other winter rows first in `say`.
- **Mixed day sweep four hundred and seventeen (2026-12-25), bread in winter:** bread that didn't rise or is dense, a starter (making, feeding, nail polish, hooch), proofing in a cold house, kneading, doneness, freezing dough and bread without yeast already answer in code. A crust "so hard" (core/kitchen_making's hard crust, widened; pie, pizza and tart kept out), the oven's heat for bread and keeping a starter in the fridge (new first rows in `BAKING_DAY`) were the model's.
- **Mixed day sweep four hundred and sixteen (2026-12-25), raising rabbits:** pregnancy, weaning, sexing, feeding, a frozen bottle, butcher age, runny eyes, stasis and winter outside already answer in code. A cage's size and a rabbit that pulled her fur (the doe's row widened to "rabbit ... pulled"; "is pulling" stays sweep 143's) had answers with no route, and so did what a nest box is (rabbit sweep two's row, widened); how often she can have babies (it got the
gestation answer) and bucks to does are new first rows in `RABBITS_COLD`, each needing "rabbit", since "does" is also a verb and a goat (rounds 123 and 124 caught it).
- **Mixed day sweep four hundred and fifteen (2026-12-25), the greenhouse in winter:** heating, what grows, humidity, night cold, insulating, mold, aphids and water barrels already answer in code. Watering in winter and a cold frame (core/crop_growing, answers with no route), condensation (mold's row, widened) and snow on the greenhouse (the hoop house's row, widened; snow peas kept out) were the model's; venting in winter and a propane heater are new first rows in `COVER`. My own condensation and snow rows duplicated sweeps 37 and 49 and the greenhouse season sweep, so I widened theirs instead.
- **Mixed day sweep four hundred and fourteen (2026-12-25), the truck in winter:** a cold start, warming up, the winter kit, an iced windshield, a frozen lock, jump-starting, frozen wipers, gelled diesel and driving on ice already answer in code. The block heater and a battery dead in the cold (core/equipment_rules, answers with no route), tire pressure in winter, snow tires and winter diesel (new rows there, before the block heater's) were the model's.
- **Mixed day sweep four hundred and thirteen (2026-12-25), the wood stove:** cleaning the chimney, black glass, creosote, lighting, hissing wood, banking, pine, the gasket, ashes, not drawing and a fire all night already answer in code. A stove smoking into the house (core/fix_rules, an answer with no route; a garden_trouble route took it first and fell through), the stove's temperatures and after a chimney fire (new first rows in core/woods_rules' `DEEP_COLD`) were the model's. A chimney on fire now or roaring keeps the floor.
- **Mixed day sweep four hundred and twelve (2026-12-25), the well and pipes in winter:** frozen pipes, thawing, dripping tonight, keeping the well from freezing, no water, a hose bib, the freezing point, a burst pipe and the outside spigot already answer in code. A frozen well pump, a frost-free hydrant that won't drain and heat tape on plastic are new first rows in core/house_fixes' `WINTER_HOUSE`; the pressure tank cycling widened the well pump's row; insulating the pipes (it got hot water pipes) goes to core/winter_house's keep_pipes.
- **Mixed day sweep four hundred and eleven (2026-12-25), planning the new year:** next year's goals, money in this year, the biggest spending, eggs, workouts, taxes due and net worth already answer in code. What to plant next year (core/crop_growing's garden plan, widened) and "help me make a budget" (core/money_rules, widened) had answers with no route. Left: how to set a good goal (the model's, nothing in code), the calendar in a named month, a month-only reminder ("in February": which day?), January's homestead jobs asked in December (homestead_month gives the current month), and the projects finished this year (open question 16, a year in review).
- **Mixed day sweep four hundred and ten (2026-12-25), dogs in winter:** how cold, a coat, cracked pads, eating snow, feeding and antifreeze (the emergency) already answer in code. An outside dog kept warm (its house's bedding and the barn too), frostbite, paw fur, not going out in the snow, a freezing bowl and an old dog stiff in the cold (it got the outdoor cold answer) are core/animal_facts' new `DOGS_COLD`, with the other winter rows first in `say`.
- **Mixed day sweep four hundred and nine (2026-12-25), the canning shelf:** how long canned goods last, a popped lid (the floor), reusing lids, frozen jars, botulism, soft pickles, a pressure cooker, venison, green beans and chicken already answer in code. A jar that didn't seal and jars losing liquid (the siphoning row widened) had answers with no route; storing canned goods and canning at altitude (USDA's added minutes and pressures) are new first rows in core/kitchen_making's `STORE_UP`.
- **Mixed day sweep four hundred and eight (2026-12-25), soap and candles to sell:** curing soap, lye safety, superfat, soft and crumbly soap, a tunneling candle, wick size, curing candles and beeswax candles already answer in code. Lard in soap (core/craft_rules' oils row widened), the lye for a pound of oil, tallow soap, a candle's wet spots (that row widened) and pricing soap had answers with no route.
- **Mixed day sweep four hundred and seven (2026-12-25), cattle in winter:** hay, shelter, water, snow for water, the cold, grain, telling she's pregnant, gestation, a cold calf, bottle feeding and acres a cow already answer in code. When cows calve and cattle minerals had answers with no route; getting ready for calving (it got "which animal?") is a new first row in core/animal_facts' `LAMBING`.
- **Mixed day sweep four hundred and six (2026-12-25), clearing snow:** a snowblower not starting (the small engine answer), its oil, ice melt and dogs, shoveling and the roof already answer in code. A clogged chute, throwing weak and snowblower shear pins (core/equipment_rules' row widened; a PTO pin keeps the tractor's), plowing with a tractor and ice without salt had answers with no route; storing a snowblower, salt on the driveway (rock salt on concrete keeps its own) and snow sticking to the shovel are new rows.
- **Mixed day sweep four hundred and five (2026-12-25), the day after Christmas:** storing lights, freezing leftover turkey, turkey stock, burning the tree, wax and red wine, and a poinsettia for dogs already answer in code. **Fixed:** "what do I do with the ham bone" got chicken stock (sweep 367's reshape now takes a turkey or chicken carcass only); it's a new HOLIDAY_TABLE row (soup), with eggnog's keeping. The tree after Christmas and in the chicken run, composting wrapping paper (core/house_fixes' rows widened) and leftover ham had answers with no route; a poinsettia's care is a new house_fixes row.
- **Mixed day sweep four hundred and four (2026-12-25), the coop in deep winter:** a heat lamp, frostbite, the water freezing, the vents, how cold, deep litter and molting already answer in code. Winter light, eggs freezing and hens staying in from the snow (sweep 354's row, widened for "go outside") had answers with no route; frost inside the coop, scratch, a frozen egg and space per bird are core/animal_facts' new `COOP_COLD`, checked with the other winter rows before "what can it eat" (which took scratch and a frozen egg as foods).
- **Mixed day sweep four hundred and three (2026-12-25), seed starting indoors:** when to start tomatoes, leggy seedlings, hardening off, potting up, pepper depth and seeds not coming up already answer in code. Grow light hours and distance, damping off ("fell over and died") and watering seedlings had answers with no route; a heat mat, seed-starting soil (narrow: making a mix and mold on the mix keep theirs), thinning and onions from seed are new first rows in core/crop_growing's `SEEDLINGS_THREE`.
- **Mixed day sweep four hundred and two (2026-12-25), the wood shop in winter:** gluing in the cold, cutting-board glue, glue's drying time, tearout, grits, a smooth poly finish, a sticky oil finish and sharpening a chisel already answer in code. Cold finishing, a cupped board, letting lumber acclimate and keeping the shop warm had answers with no route (sweep 356's two rows widened for the last two); the shop's temperature for finishing and flattening a board are core/shop_facts' new `WINTER_SHOP`. (tests/test_device_loops.py's app-that-breaks test fails here alone, with or without the change.)
- **Mixed day sweep four hundred and one (2026-12-25), maple sugaring:** when to tap, a tree's size, sap to syrup, boiling, keeping sap, other trees, filtering, canning and the sap stopping already answer in code. **Fixed:** "when is maple syrup done" got the tapping answer. New first rows in core/woods_rules' `SUGARBUSH`: taps a tree takes, the tap hole, drinking sap, when syrup is done. Cloudy sap keeps the keeping answer (sweeps 78 and the side-project sweep chose it).
- **Mixed day sweep four hundred (2026-12-25), the orchard in late winter:** pruning apples, peaches, grapes and blueberries, dormant oil, the spray calendar, grafting, bare-root planting, spacing, pollinators and years to bear already answer in code. Collecting scion wood and keeping rabbits off young trees had answers with no route; cankers on a fruit tree are a new first row in core/land_rules' `ORCHARD`.
- **Mixed day sweep three hundred and ninety-nine (2026-12-25), ducks and geese in winter:** ducks not laying, the cold, chickens together, feed, a limp and laying age already answer in code. A heat lamp, the water freezing, swimming and a pool (ducks in winter), geese's feed, a hissing goose and telling a drake had answers with no route; geese's shelter is core/animal_facts' new `GEESE_COLD` (narrow, so geese's winter feed keeps its own). (tests/test_music_manager.py fails in the cloud alone: its audio is a stand-in.)
- **Mixed day sweep three hundred and ninety-eight (2026-12-25), butchering day:** pigs in the cold, meat from a pig, scalding, curing a ham and bacon, rendering lard, sausage and the bacon cure's salt already answer in code. A pig's butcher age and weight had answers with no route; hanging pork (it got "which animal?"), the head (head cheese, jowls) and butchering in winter are core/animal_facts' new `HOG_DAY`.
- **Mixed day sweep three hundred and ninety-seven (2026-12-25), lambing season:** sheep's hay, shearing, telling she's pregnant, gestation, a ewe down (the floor), hooves, copper, winter shelter, minerals, a cold weak lamb and sheep per acre already answer in code. What's needed for lambing had an answer with no route; tube-feeding a lamb is core/animal_facts' new `LAMBING`; "should I shear before lambing" is reshaped to the shearing answer (which says before or a few weeks ahead of lambing).
- **Mixed day sweep three hundred and ninety-six (2026-12-25), Christmas Day in the kitchen:** prime rib's safe temperature, thawing a turkey, leftovers and food left out already answer in code. **Fixed:** "can I freeze cookie dough" got sweep 387's bread dough answer (that row now never takes cookie dough); keeping mashed potatoes warm got the recipe; a frozen turkey got a thawed bird's time. New HOLIDAY_TABLE rows (first): prime rib's time, au jus, a frozen turkey, keeping mashed potatoes warm, eggnog cooked to 160 F, raw eggnog's risk, royal icing for a gingerbread house, reheating prime rib, freezing cookie dough; cookies' keeping had an answer with no route. Eggnog is answered (unlike other whole recipes) because the safe way is the point.
- **Mixed day sweep three hundred and ninety-five (2026-12-24), horses in winter:** (the well and pipes in a freeze were probed first and all 14 already answer in code.) Blanketing, winter hay, rain rot, weight loss and thrush already answer. **Fixed:** "can horses eat snow for water" got the chickens' answer (the chickens' snow row now needs no other animal named). Snow for stock, a trough freezing, shoes and snowballs, clipping and how cold are core/animal_facts' new `HORSES_COLD`, checked with RABBITS_COLD first in `say`; colic's signs and the farrier had answers with no route, and sweep 142's horse not drinking in winter now takes "enough".
- **Mixed day sweep three hundred and ninety-four (2026-12-24), soap and candles:** curing soap, crumbly soap, soap without lye, essential oils, tunneling, wick size, beeswax candles, frosting and curing candles already answer in code. White powder on soap (soda ash), oils for a hard bar and a sooting candle had core/craft_rules answers with no route; a candle's fragrance load and soy against paraffin are new rows.
- **Mixed day sweep three hundred and ninety-three (2026-12-24), ice fishing and deep cold:** ice thickness, warm feet, a fire in the snow and a snow shelter already answer in code; hypothermia's signs keep the floor. Ice fishing gear, bait, drilling a hole and hiking in snow are core/woods_rules' new `DEEP_COLD`; frostbite's signs and wind chill are new offgrid_rules rows, and warm hands and dressing for below zero were widened. "What should I carry in winter" stays the model's (a car or a hike?). (tests/test_reference_library_manager.py fails in the cloud alone: its zim reader is a stand-in.)
- **Mixed day sweep three hundred and ninety-two (2026-12-24), stocking up:** rice and beans in storage, flour long term, oxygen absorbers, a year's food, canned goods, what lasts longest, bugs in flour, rotating, potatoes and a root cellar already answer in code. Water in milk jugs, Mylar bags and freezing flour are core/kitchen_making's new `STORE_UP`.
- **Mixed day sweep three hundred and ninety-one (2026-12-24), rabbits in winter:** too cold, a frozen bottle, hay, not eating, gestation, weaning, runny eyes and manure already answer in code. Bringing them in, breeding in winter, snow for water (it got "I don't have that food") and a warm hutch are core/animal_facts' new `RABBITS_COLD`, checked first in `say`; cleaning the cage had its hutch answer with no route. "How do I build a nest box" with no rabbit named stays the chickens' course answer.
- **Mixed day sweep three hundred and ninety (2026-12-24), bees in winter:** feeding in winter, dead bees in front, ordering bees, how many hives and how much honey already answer in code. Telling if they're alive, fondant (it got the syrup answer), a heavy hive, wrapping, flying in January, winter mite treatment, opening the hive and mice are core/animal_facts' new `BEES_COLD`, checked in `say` before the seasons; each row is narrow, so "the hive is light", "too heavy to lift", "a mouse got in the hive", "what is oxalic acid", "what is fondant for bees" and "keep bees alive in winter" keep their own answers.
- **Mixed day sweep three hundred and eighty-nine (2026-12-24), sharpening day in the shop:** a chisel, a chainsaw and how often, flattening a stone, a carving knife, whetstone grits, an axe, a burning table saw, drill bits and a hook knife already answer in code. A plane iron's angle had core/equipment_rules' answer with no route; honing a knife, cleaning saw blades and waxing a table saw top are new TOOLCARE rows (first).
- **Mixed day sweep three hundred and eighty-eight (2026-12-24), a woodstove evening:** lighting it, smoking into the house, chimney cleaning, creosote, black glass, banking overnight, pine, dry firewood already answer in code. "What wood burns best" now reaches core/firewood's best firewood; cleaning out the ashes and "what do I do with wood ash" reach offgrid_rules' ashes row (widened for "wood ash"). "The house smells like smoke" and a glowing stove pipe keep the fire floor, rightly. **Asked Zac:** "should I have a carbon monoxide detector" gets the CO floor's "get out now"; calm_checks never narrows CO (no other warning), so it waits on him.
- **Mixed day sweep three hundred and eighty-seven (2026-12-24), a baking day:** a sourdough starter, a flat starter, bread being done, dense bread, kneading, dough not rising, rising in a cold house, flat biscuits and stale bread already answer in code. Freezing dough (it got freezing baked bread), a flaky crust and bread flour against all-purpose are core/kitchen_making's new `BAKING_DAY`. A whole recipe (biscuits, a pie crust, cinnamon rolls) stays the model's, as earlier baking sweeps decided.
- **Mixed day sweep three hundred and eighty-six (2026-12-24), the truck on a cold morning:** a cold no-start, warming up, a jump start, an iced windshield, the oil change (from his own task), the check engine light, squeaking brakes, streaking wipers, antifreeze and frozen doors already answer in code. The truck's dead battery and the tire pressure light had core/truck_facts answers with no route; a frozen gas line (diesel gelling too) and a block heater are new rows. "The battery is dead" with no vehicle named stays the model's (a phone, a smoke alarm). (test_inbox, test_voice_manager's Kokoro list and test_homestead_costs' dialog fail in the cloud alone: stand-ins.)
- **Mixed day sweep three hundred and eighty-five (2026-12-24), the house on a rainy day:** a running toilet, a dripping faucet, a clogged drain, a humming disposal, a squeaky door, drywall, caulking, fogged panes, a dead outlet, a GFCI and a furnace filter already answer in code. A loud bathroom fan is a new house_fixes row; a sticking drawer (the row widened for "sticking drawer") and a warm light switch or outlet (`_HOT_ELECTRIC` widened for "a warm outlet") had answers with no route. (tests/test_textbook_tutor.py fails in the cloud alone: its PDF reader is a stand-in here.)
- **Mixed day sweep three hundred and eighty-four (2026-12-24), kidding season:** telling she's pregnant, a goat's gestation and bottle feeding already answer in code. A kidding kit, labor, when to help, a doe that won't let her kid nurse, disbudding and drying off had answers with no route; a pregnant doe's feed got her gestation, and it, colostrum and a swollen udder are new STOCK_THREE rows (first). "The kid isn't nursing" and "keep newborn kids warm" with no goat named stay the model's: "kid" may be a child.
- **Mixed day sweep three hundred and eighty-three (2026-12-24), planning the garden in January:** seed-start dates (asks the last frost), plants for canning, companions, a soil test, the last frost, starting seeds indoors and garden size already answer in code. Whether seedlings need a light, a seed-starting mix, what to start in January and planning the garden are new SEEDLINGS_THREE rows (the light row skips how far, height and hours, which the older rows answer: my first draft took "how far should a grow light be"); "can I plant tomatoes in the same spot as last year" reads as where they were, so crop rotation answers.
- **Mixed day sweep three hundred and eighty-two (2026-12-24), a maker's year-end books:** keeping tax records, a 1099-K, the mileage rate, quarterly taxes, setting aside for taxes, a home office and a craft-fair license already answer in code. "When are taxes due" got "Compliance isn't kept on this MIA": a new US-only BOOKS row (else the country's office). "Can I deduct my shop tools" got deducting the shop itself (the shop row now skips tools, so the older tools row answers). Receipts to keep, mileage and hobby-or-business had answers with no route; taxes on Etsy sales reaches side_tax; an invoice is a new row.
- **Mixed day sweep three hundred and eighty-one (2026-12-24), a snow day:** the snowblower, a roof's snow load and raking it, the truck's winter kit, ice melt without salt and ice thickness already answer in code. Shoveling without hurting your back, salting the driveway, a gate freezing shut and drifts against the barn are new core/offgrid_rules rows; salt and concrete and driving in snow had answers with no route; "is it safe to walk on the pond ice" reaches core/woods_rules. "The truck is stuck in the snow" still gets the floor's stranded-in-a-storm reply, left as it is (could be a road in a blizzard); worth asking Zac whether stuck at home should be calmer, as with mud. Windows caught a
  backspace in the salting row (a heredoc wrote `"\b(?:should` without its `r`): fixed; run
  tests/test_no_control_characters.py and tests/test_source_hygiene.py before committing an edit script's rows.
- **Mixed day sweep three hundred and eighty (2026-12-24), New Year's:** the dog in fireworks and the days until New Year's already answer in code. Two wrong answers fixed: "how do I make a ham and bean soup" got curing a ham, and "how do I cook a pork roast with sauerkraut" got the fermenting lesson (core/lesson_answer NOT_ASKS now keeps pork, sausage and brats off it); both, black-eyed peas and collards are new HOLIDAY_TABLE rows. Champagne or soda on the carpet is a new house_fixes row; a hangover had an answer with no route. "Remind me to call mom at midnight" (or "at noon") went to the model while "at 12 am" worked: reshaped now says the hour. A traditional meal, fireworks law, midnight in New York, a punch recipe and keeping a resolution stay the model's.
- **Mixed day sweep three hundred and seventy-nine (2026-12-24), the days after Christmas:** a poinsettia's care, a poinsettia and the dog, and pine sap already answer in code. Recycling the old tree (the row read only "christmas tree ... recycle"), storing decorations, the oven after the ham and a tree dropping needles (land_rule takes it and gives nothing) reach core/house_fixes' rows; gravy out of the tablecloth widens the grease row; a live tree kept to plant is a new WINTER_HOUSE row; the leftover turkey bones read as stock. Returning a gift, storing wrapping paper, bored kids and fruitcake stay the model's.
- **Mixed day sweep three hundred and seventy-eight (2026-12-24), Christmas Day:** a turkey's time, leftovers' days and candle wax already answer in code. "How do I make gravy without drippings" got the drippings recipe: a new core/kitchen_making HOLIDAY_TABLE (just after JERKY_SALTY) answers it, carving, resting, keeping food warm and the leftover ham; freezing leftover turkey and reheating a ham had answers with no route (routed); the cat in the tree is a new PETS_WINTER row; cleaning up the wrapping paper reads as what to do with it. Toy batteries and thank-you notes stay the model's.
- **Mixed day sweep three hundred and seventy-seven (2026-12-24), a sick day at home:** a cold, a sore throat, how long the flu is contagious, a headache, ibuprofen's dose, Tylenol with ibuprofen and a medicine reminder already answer in code. New core/body_sums rows (BODY_SIX, last): bringing a fever down, staying home with the flu (24 hours fever-free), medicine for a stuffy nose, food when sick, after throwing up and when to see a doctor for a cough, each with its doctor's signs; "I can't sleep because I'm coughing" got sleeping better's answer and now gets the cough at night (SLEEP_FIRST). A stuffy nose said alone keeps sleeping with one.
- **Mixed day sweep three hundred and seventy-six (2026-12-24), a power and water outage:** the freezer, pipes, the well pump, keeping warm, a generator in the garage, the battery bank and cooking on the wood stove already answer in code. "What do I do when the power goes out" now reaches core/offgrid_rules' power-out answer; flushing with no water, water to store, unplugging during the outage, reporting it and keeping a phone charged have new offgrid rows. "The power is out" stays the model's, for its outage clock (sweeps 21, 45, 129: my first draft routed it and those tests caught it).
- **Mixed day sweep three hundred and seventy-five (2026-12-24), the shop on a winter workday:** sharpening chisels, a saw burning, bandsaw drift, poly's drying time, blotchy stain, tearout, flattening without a jointer, a chattering plane and a cupped board already answer in code. The grit to sand to, a food-safe finish and a smooth poly finish had answers in core/craft_rules with no route (routed); glue for outdoor furniture went to the model (a new core/shop_facts row, wood only, never PVC, shoes or glass); "how do I keep the shop from rusting my tools" now reads as keeping tools from rusting.
- **Mixed day sweep three hundred and seventy-four (2026-12-24), the flock in deep winter:** stopped laying, frozen water, no heat needed, sneezing, ammonia, a hen died and a frostbitten comb already answer in code. A hen's feed had an answer with no route (routed); the coop's window or vents in winter got the door's answer (the door row now skips a window or vent), eggs freezing and snow for water went to the model (new HENS_FOUR rows). Watch out: stock_answer checks HENS_FOUR's *last* row (a predator's kill) by place, so new HENS_FOUR rows go before it, never after (the first draft appended them and a hawk that got a chicken got "a hawk circling").
- **Mixed day sweep three hundred and seventy-three (2026-12-24), the wood stove on a cold night:** firewood on hand and how long it lasts, a smoking stove, an all-night fire, black glass, the chimney, a fire that won't stay lit, stove pipe heat, the best wood, banking the fire and hissing wood already answer in code. "Is my firewood dry enough" had an answer with no route (routed); cardboard in the stove went to the model (a new core/offgrid_rules row). Left: "I burned about a quarter cord this week" (the firewood question, Q8).
- **Mixed day sweep three hundred and seventy-two (2026-12-24), the garden in winter:** seed starting and planting times (they ask for the last frost), the last frost, pruning apples, wood ash, a soil test, onions from seed and garlic's depth already answer in code. Covering strawberries for winter had an answer with no route (routed); garlic kept from freezing or mulched went to the model (a new core/crop_growing row ahead of growing garlic). Left: what to order from the seed catalog. (tests/test_phone_history.py's three Qt tests fail alone in the cloud too.)
- **Mixed day sweep three hundred and seventy-one (2026-12-24), money in the new year:** what you owe, debt-free date, a card payment, January's budget, this week's spending, money on hand, a paycheck, the biggest expense, gas a month, affording a chainsaw, saving a month, setting and checking a grocery budget all answer in code. "What bills are due next week" listed every bill: list_bills now gives only next week's (Monday to Sunday) with the overdue said after.
- **Mixed day sweep three hundred and seventy (2026-12-24), the house heater and furnace:** a furnace that won't come on, a blank thermostat, a heat pump blowing cool and a baseboard heater already answer in code. New rows in core/house_fixes after the won't-come-on row (heat not blowing warm or the house not warming, never with a vehicle, heat pump, water heater, coop or tank said, and never a bare "heater", which sweep 71 kept the model's as a car's or the house's; banging with delayed ignition; the thermostat's setting; a burning-dust smell vs. burning plastic or gas; one cold room; water under the furnace), the pilot row widened to "went out", the older short-cycling row (which carries the gas warning) widened to "keeps turning on and off", and a house_fix route. A first draft doubled every backslash in its patterns, so nothing matched (caught by trying the rows directly).
- **Mixed day sweep three hundred and sixty-nine (2026-12-24), the truck in winter:** the oil change due and done, the check engine light, a cold no-start, a low tire, the winter kit, ice driving, a dead battery, jump-starting, tags due, logging gas, mileage and streaking wipers already answer in code. A truck's heater not blowing hot went to the model (core/truck_facts' cold-heater row widened, only with a vehicle named, and a route first in the list, ahead of the house heater's). Left: "the heater isn't blowing hot" with no vehicle, and "the furnace isn't blowing hot air" (both the model's; a furnace row is a candidate).
- **Mixed day sweep three hundred and sixty-eight (2026-12-24), the run-up to New Year's:** a weight goal, your goals, days to New Year's, a New Year's Day reminder, December's spending, what got done today or this week and a dog scared of fireworks already answer in code. Calming the dog during fireworks, thunderstorms or New Year's Eve went to the model (now the scared-dog answer). Left: general goals said in words ("set a goal to read more", "save 5000 next year", "finish the shed by spring"; a resolution), planning next year, what got done this month (only today and the week), bank hours on New Year's Day, fireworks and chickens, what to cook. Also checked: the Christmas tests pass with the day pinned to December 25.
- **Mixed day sweep three hundred and sixty-seven (2026-12-24), Christmas Day and after:** turkey stock and noting a gift already answer in code. The turkey left out (now "how long can food sit out"; it went to the model, or to butchering's resting a bird), its carcass (now turkey stock), and taking the tree down, putting it in the woods, compost or to the chickens, burning or keeping wrapping paper, storing lights and candle wax on a table went to the model (new WINTER_HOUSE rows in core/house_fixes, the wax row kept off cloth, which the older fabric row answers). Left: returning a gift without a receipt, "I ate too much", "the tree is losing needles" without "Christmas" (the sweep 353 route needs it). The stock answer says "chicken stock" for a turkey too.
- **Mixed day sweep three hundred and sixty-six (2026-12-23), Christmas Eve:** days until Christmas, a ham's and a turkey's time, thawing a turkey, ham's temperature, Christmas on the calendar and a reminder tonight at 11 already answer in code. "How long will leftovers keep" had an answer with no route (routed); keeping a ham from drying out went to the model (a new ham row in core/kitchen_sums.cook_time). Left: when to put the ham in (needs dinner's time), mashed potatoes made ahead (making_food gives the recipe, not ahead: left to the model), store hours on Christmas Eve, "merry Christmas" (her voice).
- **Mixed day sweep three hundred and sixty-five (2026-12-23), chores around the house:** today's chores, noting a chore done and asking when it was last done, laundry, what's due and overdue, the furnace filter, the chimney and a dishwasher that won't drain already answer in code. "Remind me to clean the gutters this weekend" went to the model (now read as "... on Saturday", or "today" on a weekend day). Left: "when is trash day" (no trash day kept).
- **Mixed day sweep three hundred and sixty-four (2026-12-23), logging health and fitness:** weight, sleep, walks, pushups, steps, the weight trend, water, a run, miles this week and lifting already answer in code. "Log a workout: 30 minutes on the bike" went to the model (now read as "I did 30 minutes on the bike", or "I ran ..." when it starts with a done verb); a bare "log a workout" stays the model's, to ask what. (tests/test_starter_templates.py's two dialog tests fail alone in the cloud too, Qt stand-ins, but pass in the chunked run.)
- **Mixed day sweep three hundred and sixty-three (2026-12-23), the dog and cat in winter:** how cold is too cold, cracked pads, antifreeze (the vet now) and a shivering dog already answer in code. "Is it too cold to walk the dog" had an answer and no route (routed). Salt and ice balls on paws, a dog eating snow, a cat out in the snow, a dog's coat, barn cats, a frozen bowl, sleeping outside and a pet by the stove went to the model (a new `PETS_WINTER` list in core/animal_facts, checked last so the older rows and emergencies come first, with a `pet_care` route).
- **Mixed day sweep three hundred and sixty-two (2026-12-23), small talk and the grocery list:** small talk (how are you, thanks, who made you, are you alive, I'm bored, goodnight) stays the model's on purpose: it's her voice, and the ChatGPT comparison is shaping it. A note: "good morning" at 8 PM gets "Good evening." The grocery list (what's on it, adding, taking off, bought, clearing, "we're out of coffee"), groceries this month and a store reminder already answer in code. "Is the grocery list empty" now reads as "what's on my grocery list". Left: "do I have any coffee left" (no single-item pantry lookup; `list_pantry` lists all, so it needs its own tool: a question for Zac), what to buy for the week, the price of milk.
- **Mixed day sweep three hundred and sixty-one (2026-12-23), the business at the year's end:** this week's sales, December's takings, the best seller, logging a sale, stock on hand, what to make more of, this month's profit, who owes him, shop hours and adding walnut to a list already answer in code. Orders left to ship ("how many orders do I have left to ship", "what orders still need to ship") are now read as "what orders are open", and "post the new spoons on Facebook" as "draft a post about the new spoons". Left to the model: the last day to ship before Christmas, spending on wood this year (no shop cost by material), "I need to order more walnut" (added to the grocery list when said as "add ... to my shopping list": the shop-list question).
- **Mixed day sweep three hundred and sixty (2026-12-23), the generator and a winter storm:** a tank's run time, never in the garage, a transfer switch, one that won't start, gas to keep, getting ready for an ice or winter storm, lines down (the floor), the freezer without power and keeping warm already answer in code. Heating with "the" gas stove or the oven went to the model (only "a gas stove" was routed; now the `fix_rule` carbon monoxide warning), and so did what a generator can power (now `generator_size`). Left to the model: checking on a neighbor in a storm.
- **Mixed day sweep three hundred and fifty-nine (2026-12-23), the plumbing in a freeze:** frozen pipes, no water, dripping tonight, a burst pipe, thawing one, the main shutoff, the well pump, the water heater, a hair dryer on a pipe and the well house already answer in code. When to drip the faucets ("how cold before ...", "when should I drip my faucets") had no route, and the leaky-faucet row would have taken it (now `drip_tonight`, which gives the rule without a forecast). A frozen outside spigot, a frozen drain and a toilet that won't fill went to the model (three new `WINTER_HOUSE` rows in core/house_fixes, with a `house_fix` route).
- **Mixed day sweep three hundred and fifty-eight (2026-12-23), New Year's:** days to New Year's, its weekday, the year's workouts and a reminder on a date already answer in code. His goals "for next year" (or a year named) are now read as "what are my goals", and starting seeds "for spring" or "indoors" as "when should I start seeds". Left to the model: what he got done this year, his biggest win, projects finished this year (there's only a today version), setting a new goal, a weight goal, "remind me ... in January" with no day (she should ask), what to plant first, and "is New Year's Day a holiday" (the holiday list holds days like Halloween that aren't days off, so a date alone would mislead).
- **Mixed day sweep three hundred and fifty-seven (2026-12-23), the herd in winter:** a winter's hay for goats, a frozen trough, a cow's hay a day, a shivering goat, bloat and keeping a trough open already answer in code. A coat for goats (an `animal_facts` answer with no route) is routed; cattle in mud, more feed in the cold, goats in the snow, when hay starts and a doe due to kid went to the model (five new `STOCK_THREE` rows); "will I have enough hay for the winter" and "how many bales for winter" now reach `hay_needed`, which asks which animals (it doesn't read the herd's records yet).
- **Mixed day sweep three hundred and fifty-six (2026-12-23), the shop in the cold:** cupping, furniture moisture, epoxy, a dull chisel, a plane iron and a burning table saw already answer in code. Glue in the cold (more ways of asking), finishing in the cold, a finish that won't dry, wood that cracked after coming inside, how long wood acclimates, and a cold shop warmed safely went to the model (now `shop_rule`, four new rows in core/shop_facts, kept off motor oil, house paint and a garage door).
- **Mixed day sweep three hundred and fifty-five (2026-12-23), the wood stove:** firewood left and lasting the winter, a stove smoking into the house, chimney cleaning, wet wood, banking it overnight, black glass, the best wood, seasoning, a fire that won't stay lit and the ashes already answer in code. "Is it ok to burn pine", cedar and whether pine makes creosote went to the model (now the wood stove row core/offgrid_rules already had, widened, with an `offgrid_rule` route). "The house smells like smoke" keeps the floor's fire steps on purpose: it can be a fire in the walls. Left to the model: "I burned a lot of wood this week".
- **Mixed day sweep three hundred and fifty-four (2026-12-23), the flock in winter:** stopped laying, frozen water, how cold is too cold, molting, a predator's kill and keeping the coop warm already answer in code. A heat lamp, a frostbitten comb and light in the coop had answers in `animal_facts.hen_answer` but no route (now an `animal_facts` route); a hen sitting on her eggs now reaches the older `BROODY` answer, and how much a flock eats in winter the older feed answer; hens that won't go out in the snow went to the model (a new `HENS_FOUR` row).
- **Mixed day sweep three hundred and fifty-three (2026-12-23), around Christmas:** days to Christmas, the ham's time, gravy from drippings and a reminder to put the ham in already answer in code. A real bug: pigs sat inside a comment in `animal_facts._EATERS`, so "can pigs eat ..." never had an answer (fixed). Ham, poinsettia, holly, mistletoe and lilies are in `CAN_EAT` now (cats get their own lily warning), and "is X poisonous to dogs" reads like "for dogs". Thawing a turkey "in the fridge", how long leftovers are good for, and keeping the Christmas tree from drying out (a new `WINTER_HOUSE` row in core/house_fixes) went to the model and now answer in code. Left to the model: when to put the ham in, what's left to wrap (the gift list question), who's coming, church times, what's open on Christmas.
- **Mixed day sweep three hundred and fifty-two (2026-12-23), the year's money:** spending, the biggest expense, the shop's takings, feed and gas this year, net worth, the truck loan, shop costs, setting aside for taxes and the year's income already answer in code. "How much did I save this year" went to the model (now read as "am I ahead this year"), and so did quarterly taxes and what he can deduct (now `money_rule`). Left: comparing this year with last ("compare this year to last year", "how much did I spend last year"): no year-against-year answer exists, and "how much did I spend this month compared to last month" isn't routed either (only "last month compared to this month", sweep 339).
- **Mixed day sweep three hundred and fifty-one (2026-12-23), everyday health in the snow:** chest pain while shoveling, a numb arm, a drooping face and a collapse already get the floor. "My husband slipped on the ice and he is not making sense" had gone quiet (now the injury kind reads a slip or fall then confusion, throwing up or blacking out; "fell asleep", "fell through" and an animal's fall never). A sore back from shoveling, the flu, a small cut, a bump on the head (what to watch for 24 hours) and lifting safely went to the model (now `body_rule`, four new rows in core/body_sums).
- **Mixed day sweep three hundred and fifty (2026-12-23), the truck in winter:** "the truck is stuck in the snow in the driveway" got the stranded-in-a-storm emergency reply (now a calm row in core/calm_checks, the tailpipe cleared first; on a road, in a blizzard, trapped or hurt keeps the floor). An iced windshield, frozen wipers, chains, a dead truck battery, how long to warm it up, a heater blowing cold and a frozen lock went to the model (now `truck_rule`, three new rows in core/truck_facts). A cold start, a jump start, low tires, gelled diesel, the oil change due and the check engine light already answer in code.
- **Mixed day sweep three hundred and forty-nine (2026-12-23), the house in winter:** a furnace that won't start, a generator in the garage, frozen pipes, keeping pipes from freezing, a smoking wood stove, the CO alarm (the floor), the freezer in an outage, a well pump, dripping faucets and a heat pump already answer in code. "There's ice on the roof edge" and "icicles hanging off the gutters" went to the model (now read as ice dams), "the house is 55 degrees" and "my house is freezing" too (now the cold-house answer, 62 degrees or under), and "how much propane is left in the tank" (the old propane route widened; it answers only when he tracks propane). "The power is out" stays the model's, for the outage clock.
- **Mixed day sweep three hundred and forty-eight (2026-12-23), the shop and the woodlot:** a stalling chainsaw, sharpening, bar oil, chain tension, a leaking log splitter, sawdust in an eye, felling a leaning tree, a hung-up tree, a burning router and a drill battery already answer in code, and a kickback that hurt someone gets the floor. "The table saw kicked back" went to the model (now `shop_rule`, the binding row also reads a kickback), and so did "what gas mix for a chainsaw" (now `two_stroke_mix`).
- **Mixed day sweep three hundred and forty-seven (2026-12-23), hurt by an animal:** "the cow stepped on my foot and it is bleeding badly", "the dog bit my hand and it is bleeding badly" and "the horse kicked my leg and it won't stop bleeding" got nothing (an animal named and no person, so the vet's; this was so before sweeps 345-346 too). Now `first_aid_floor._OWN_BODY` (the asker's own body part) keeps the floor; "my dog's leg" stays the animal's. Also checked: "they" and "it" after an animal, a person named beside one, and someone the animal knocked over all come out right. Plain "my son is bleeding" (no "badly" or "won't stop") gets no floor, by design.
- **Mixed day sweep three hundred and forty-six (2026-12-23), an animal's emergency said with "he" or "she":** "my dog is having a seizure and he is shaking", "the puppy fell and he is not breathing" and "my mare is in labor and she is bleeding" got a person's emergency steps (the pronoun read as a person). Now `first_aid_floor._animals_own` takes a pronoun after the first animal named as the animal's, except right after an attack (`_ATTACKED`: "the dog bit her", "the bull knocked him down"); a person named or the one asking hurt still gets the floor. Replaces sweep 345's narrower `_ANIMAL_OWNS`.
- **Mixed day sweep three hundred and forty-five (2026-12-23), the animals in winter:** too cold for chickens, a frozen waterer, goat hay for winter, a feed expense, a shivering dog and frozen barn pipes already answer in code. "My hen has frostbite on her comb" got the floor's frostbite steps for a person ("her" read as a person; now `first_aid_floor._ANIMAL_OWNS` takes a "her" after an animal that has something as the animal's, and the comb answer follows). A heat lamp for goats, the coop door at night in winter, rabbits in winter and "how cold is it supposed to get tonight" went to the model (now `animal_facts` rows and routes, `get_weather`). Left: when to put cows in the barn.
- **Mixed day sweep three hundred and forty-four (2026-12-23), the weather on a named day:** "will it snow on christmas", "will it rain on saturday", "what's the weather on december 25", "is it going to be cold on new year's eve" and "what's the forecast for saturday" went to the model (no route read a day). Now `get_weather`, and `weather.days_meant` reads a holiday (core/holidays) or a written date as its next date, beside the weekdays it knew; a day past the week's forecast is said so.
- **Mixed day sweep three hundred and forty-three (2026-12-23), the days before Christmas:** days until Christmas, a holiday reminder, ham and thawing times, the grocery list, New Year's, a timer already answer in code. "What's on for christmas eve" and "do I have anything on new year's day" went to the model (now the calendar on the holiday's next date, `reshaped`). Left: store hours, Christmas spending (no category for it), guests for dinner, Christmas breakfast ideas, a gift for a brother, and weather on a named day ("is it going to snow on christmas", "will it snow on friday": no route reads a day for the forecast).
- **Mixed day sweep three hundred and forty-two (2026-12-23), showing MIA to a visitor:** what she can do, who she is, the weather, eggs, the calendar, the level, opening the Homestead, sales, what to work on, the time and a reminder already answer in code. "Tell me about yourself" and "introduce yourself to my brother" went to the model (not questions, so the lookup never took them; now `get_introduction`), and so did "what needs doing in the garden" (now `garden_this_week`). "How's the garden doing?" stays a conversation (the corpus), and "tell me a joke" stays the model's.
- **Mixed day sweep three hundred and forty-one (2026-12-23), a day in the workshop business:** open orders, pricing a cutting board, sales this week, stock on hand and made, the best seller, materials to reorder and the next craft fair already answer in code. "Log 3 hours in the shop" and "I worked 2 hours packing orders" went to the model (now `log_business_hours`, which read only the model's `words`); its reply said "on 2026-12-23" (now "today"); "how many hours did I put in this week" said none after business hours were logged (now adds them, `project_time`). Left: "what's due this week for orders", "how much did I make per hour this month", "I need more mineral oil" (the other-lists question), "post about the new bowls", and "I made 4 more spoons" with no spoon product ("Noted").
- **Mixed day sweep three hundred and forty (2026-12-23), an evening in the kitchen:** what's for dinner, leftovers, freezing rice, a buttermilk swap, tablespoons in a cup, doubling a recipe, chicken's temperature, a timer, gravy, the freezer and running low already answer in code. "What can I make with ground beef" (one food) and "how long to boil potatoes" went to the model (now `recipe_said._MAKE_WITH_ONE` and `kitchen_sums.cook_time`); "Eggs is already on the grocery list" (now "are", and an old test that pinned "is" corrected).
- **Mixed day sweep three hundred and thirty-nine (2026-12-23), money at the year's end:** spent and made this year, the biggest category, savings goals, gas this year, the homestead's spending, write-offs and setting aside for taxes already answer in code. "Nothing logged as spent November" (now "in November", `money_periods._in`); "did I make a profit this year", "how much did I spend this month compared to last month" (or last month to this) and "am I on track with my budget" went to the model (now routed). Left: "what were my total sales this year".
- **Mixed day sweep three hundred and thirty-eight (2026-12-23), house repairs:** a dripping faucet, a running toilet, changing the furnace filter (and "when did I last" after saying it), a tripping breaker, a jammed disposal, a clogged drain, a noisy water heater and flushing it, a sticking door and a leak under the sink already answer in code. "What size furnace filter do I need" was taken by the salvage water filter's route and given nothing (now `house_fixes`, and `rig_filter` never takes a furnace, air, oil or fuel filter). Left: "how much does a plumber cost" (no local rates offline).
- **Mixed day sweep three hundred and thirty-seven (2026-12-23), planning the garden in winter:** seed starting by the last frost, tomatoes for canning, planting depth, pruning apples, spacing and how long seeds keep already answer in code. "I ordered seeds from baker creek for 42 dollars" was only "Noted", the money lost (now said as bought, `reshaped`); what to plant after (or where) tomatoes were and potatoes beside tomatoes went to the model (now `crop_growing` rows, routed). Left: "what seeds do I have" (no seed inventory), "how much garlic should I plant" (garlic isn't in core/food_plan), "how many days until I can start seeds" (needs his last frost), and seeds and a chainsaw chain filed as Other (no garden category).
- **Mixed day sweep three hundred and thirty-six (2026-12-23), winter chores with the hens:** eggs logged, a limping hen, feed a day, a frozen waterer, the eggs on hand and egg income already answer in code. "I sold 3 dozen eggs for 5 each" and "I bought 2 bags of layer feed for 18 dollars each" went to the model (now `reshaped` says the total); "why are my hens laying less" / "the hens laid less this week, why" and "should I give the chickens a heat lamp" went to the model (now routed); with no town, December's answer was "nothing explains it" (now short days, north of the equator, `hen_laying.SOUTH`). "How many eggs this week?" stays the question plan's (sweep 319).
- **Mixed day sweep three hundred and thirty-five (2026-12-23), Christmas week:** days until Christmas and a turkey's thaw already answer in code. A reminder "on christmas" or "at 9 on christmas morning" went to the model (now `reshaped` puts the holiday's next date, core/holidays); "at 9am on December 25" put "at 9am" in the title and dropped the time (now after the date); a ham's time and ham for so many people went to the model (now `kitchen_sums.cook_time`). Left: "add wrapping paper to the list" (not food: waits on the other-lists question), what's open on Christmas and the post office (no hours data offline), "what do I still need to wrap" and a gift list (open question), "what time should I start the turkey to eat at 2" (a backwards schedule), "when do I take the tree down", "how much did I spend on christmas", "what's the plan for christmas".
- **Mixed day sweep three hundred and thirty-four (2026-12-22), the dog:** shots due, a heartworm pill given, a weight, feeding, throwing up, grapes, a limping cat, a monthly flea reminder, its age and chocolate already answer in code. "When did the dog last get his heartworm pill" went to the model (now `pet_said._LAST_GOT`), and "how much have I spent on the dog this year" with nothing naming it went to the model (now said so, for animals only). Left: "I bought a 40 pound bag of dog food" and "when will I run out of dog food" (no pet food runway, as the flock's feed has: a feature to decide).
- **Mixed day sweep three hundred and thirty-three (2026-12-22), the woodshop:** board feet, a miter, glue and poly drying, a cutting board finish, a binding table saw and mm to inches already answer in code. "What's 3/4 plus 5/8" said "1.375" (now "1 3/8 (1.375)", `money_math._fraction_said`); "what's the cost of 3 sheets of plywood at 45 each", "what grit should I start sanding with" and "what's the moisture content for furniture wood" went to the model (now worked out or answered). Left: screws for a 4x8 sheet, "I need to buy more sandpaper" (no shop supplies list) and "sharpen the chisels" (a to-do).
- **Mixed day sweep three hundred and thirty-two (2026-12-22), the weather and the cold:** a freeze tonight, covering plants, rain logged and asked, rain tomorrow, the last frost, when to plant, sunset and dripping the faucets already answer in code (asking for his town where a forecast is needed). "It's 15 degrees out" went to the model (now what to do at that cold, Fahrenheit only where degrees are, `winter_house.cold_now`). Left: "is it too wet to mow", "the creek is up" and "how cold did it get last night" (no weather history kept).
- **Mixed day sweep three hundred and thirty-one (2026-12-22), sleep and medicine:** hours slept, the week's sleep, vitamins (none kept, said so), a daily pill reminder, water drunk and asked, a headache and back pain already answer in code. "I went to bed at 11 and woke up at 6" went to the model (now 7 hours logged, `_BED_WAKE`); "I took 2 ibuprofen" went to the model and "when did I last take ibuprofen" with none kept said "that isn't one of your upkeep tasks" (now a dose of the one he keeps, or how to add it, `vitals_said._TOOK_SOME`, `_OTC`). Left: "how did I sleep last night" answers with the week (it includes last night).
- **Mixed day sweep three hundred and thirty (2026-12-22), groceries and errands:** the list read, added to, taken from and cleared, "I got the milk", groceries this month, going to town and errands already answer in code. "I spent 86 dollars at walmart" went to the model (a store said in lower case, as speech comes: now spelled as its name first, `_KNOWN_STORES`); "do I need eggs" and "how many items are on the list" went to the model (now `_grocery_ask`: the list, then the pantry). Left: "add 2x4s to the hardware list" (no hardware list; a decision) and "remind me to pick up feed when I'm in town" (a reminder by place). test_phone_history fails in the cloud without this change (Qt).
- **Mixed day sweep three hundred and twenty-nine (2026-12-22), bills:** bills due this week, a bill paid, last month's electric, a bill added, whether one is paid, utilities a month, the electric bill going up, the biggest bill and the truck loan already answer in code. "When is the internet bill due" with no internet bill listed every bill (now says there's no internet bill and how to add it); "how much are my bills this month" and "what's my total for bills this month" went to the model (now bills_said's total); one bill's total read "Your 1 bill come to" (now "Your one bill is ..."). Left: "the electric bill was 142 dollars" right after marking it paid at $120 (correcting the amount paid is a change to decide) and "cancel the trash bill" (a delete: the model asks).
- **Mixed day sweep three hundred and twenty-eight (2026-12-22), the calendar:** thirteen of fourteen already answer in code (a day asked, an appointment added, moved, its time asked and cancelled, free on a day, next week, days until a holiday, a lunch pushed back an hour, the next appointment). "Do I have anything on the 30th" went to the model (now list_calendar_events). Left on purpose: "clear my calendar for friday" (it would delete several things; the model asks). Also fixed a test leak: sweep 225's test left a Quill haircut on the shared calendar, which broke sweep 191's when the two ran together.
- **Mixed day sweep three hundred and twenty-seven (2026-12-22), the truck and the garage:** oil change due, an oil change done, the miles said and asked, gas mileage, the truck's spending, a check engine light, a new mower blade and what's due on the mower already answer in code. "I put 15 gallons in the truck for 48 dollars" was only noted (now a fill-up, `fuel_log._INTO_VEHICLE`); "when did I last rotate the tires" said "that isn't one of your upkeep tasks" though "rotated the tires" was a dated note on the truck (now `maintenance_said.last_noted`), and "when was the last time I rotated the tires on the truck" went to the model (now reshaped). Left: "what size tires does the truck take" (no tire size kept) and "sharpen the mower blade every 25 hours" (the model's).
- **Mixed day sweep three hundred and twenty-six (2026-12-22), cooking and meals:** what's for dinner, a safe temperature, a recipe put on a day, the plan asked, conversions, how long leftovers keep, a timer and what a recipe still needs already answer in code. "What can I make with chicken and rice" went to the model (now recipes_using, his recipes with every food named, `_MAKE_WITH`). Left: "how long do I cook a pork shoulder" (smoke times exist, but "cook" could be the oven or a slow cooker), "plan meals for this week" (no week planner yet: a feature to decide) and "double this recipe" (no recipe in view).
- **Mixed day sweep three hundred and twenty-five (2026-12-22), birthdays and people:** a birthday asked or kept, whose is next, gift ideas kept and asked, and a phone number asked already answer in code. "When did I last talk to Mike" with no Mike in People had gone on to "that isn't one of your upkeep tasks" (a wrong answer; now it says he isn't in People and how to add him), and "remind me to call Sarah on her birthday" went to the model (now an event on her next birthday, `_ON_BIRTHDAY`). Left: "what should I get Mike for christmas", "how old is Mike" and "I called Mike today" for someone not in People (the model can add them), "I bought Mike's present" and "how much have I spent on christmas gifts" (no gift budget kept).
- **Mixed day sweep three hundred and twenty-four (2026-12-22), firewood, heat and power:** firewood on hand and how long it lasts, a generator's run time, chimney cleaning and wood for winter already answer in code. "How much did the solar make today" was read as sales that "say solar" (a wrong answer; now solar_made), and "is it cheaper to heat with wood or propane" went to the model (now heat_cost). Left: "I split a cord of wood" (only noted: a cord split was likely counted when cut or bought, so it isn't added again; a decision), propane left and "what's my battery at" (no energy records in the probe's data), "the power went out", "I filled the generator" and "I loaded the wood stove" (noted).
- **Mixed day sweep three hundred and twenty-three (2026-12-22), workouts:** a run, push-ups, the week's workouts, today's workout, a weigh-in, how much lost, miles this month and a bike ride already answer in code. A lift said with its weight ("I benched 185 for 5", "bench press 3x5 at 185", "squatted 225 for 3 reps"), the best lift ("what's my bench max", "what's my squat pr"), minutes on a machine ("log 45 minutes on the bike", "I rode the bike for 45 minutes") and "what's my goal weight" went to the model (now log_workout, get_personal_record and weight_trend: `_LIFT_SAID`, `_LIFT_MAX`, `_MINUTES_ON`). Left: "I walked the dog for 30 minutes" (noted, not a workout), "I skipped my workout today", "I'm sore from yesterday", resting heart rate and calories burned (no such records), and "20 minutes on the treadmill" with no verb.
- **Mixed day sweep three hundred and twenty-two (2026-12-22), money coming in:** a paycheck, the next one, this and last month's and this year's income, what's left after bills, can I afford it, bills due, a bill paid, what it usually is, net worth and money on hand already answer in code. "I made 150 mowing a lawn" (or "earned $60 from the yard sale", "made 40 bucks babysitting yesterday") was only noted (now income named for the work, `_MADE_DOING`; never "I made 12 muffins for the bake sale"). Left: "set aside 100 for christmas" with no Christmas goal (the model's), "I made 20 from selling eggs" (noted; the egg sale's own words take "sold"), "what did I make yesterday", and "when is my next paycheck" saying "today" for one due Aug 15 never marked received.
- **Mixed day sweep three hundred and twenty-one (2026-12-22), house repairs:** a dripping faucet, the furnace filter (how, done, last done), a to-do added and done, a noisy water heater, home upkeep due and a dryer that won't heat already answer in code. "Remind me to test the smoke detectors every 6 months" went to the model (a calendar reminder repeats only daily to yearly; now a house job every so many weeks, months or years is upkeep on his home, via `reshaped` and `_house_every`), and "when was the septic last pumped" too (now "when did I last pump the septic", `_LAST_DONE_VERBS`). Left: "the gutters need cleaning" (a to-do or upkeep? the model's), "how much did the roof repair cost" / "how much did I spend on the roof" (spending by words in a note: no such search), and "when did I last vaccinate the dog" (the model's).
- **Mixed day sweep three hundred and twenty (2026-12-22), the shop and the house's needs:** best seller, the week's shop sales, open orders, an hourly rate, the next craft fair and a product's stock already answer in code. "I need more milk" and "we need to buy some paper towels" went to the model (now the grocery list, as "we're out of": its grocery words or his pantry and list only; never "I need some coffee", a cup now). Left, with the probe's data having no wood or shop supplies: "how much walnut do I have", "I used 4 board feet of walnut", "what should I price a walnut cutting board at", "log 2 hours on the bowl", "the Etsy order shipped", "what do I need to make for the craft fair", and shop supplies ("I need more mineral oil", "we're out of sandpaper": no shop list): check on the PC with his Maker Desk data.
- **Mixed day sweep three hundred and nineteen (2026-12-22), the chickens:** eggs logged, a hen lost, feed bought (to the flock's log), the eggs this week and month, feed a day, egg sales, a broody hen and why they stop laying already answer in code ("how many eggs this week?" is a question plan's, by design). "When do I need more chicken feed" led with the egg counts (now only how long the feed lasts), "when will I run out of chicken feed" went to the model (now get_eggs), and a dozen's cost with a priced bag but no eggs yet said "no feed cost logged" (now that the eggs are missing). Left: "lock up the coop at dusk" (a reminder at sunset: needs his town and a sunset time); "the chickens are out of water" (the model's).
- **Mixed day sweep three hundred and eighteen (2026-12-22), an evening:** what got done, tomorrow, an alarm, sleep, water, steps, the weather and sunrise (no town set), vitamins and the lights already answer in code. "Remind me to take the trash out in the morning" (or "remind me in the morning to ...") and "... this evening" went to the model (now read as tomorrow morning, or this morning before 8, and today's evening or afternoon: `reshaped`). Left: "this morning" alone; "log my mood as tired" (no mood log is kept: a decision); "write in my journal that ..." (the private journal is passphrase-locked and kept by its own screen: a decision whether a spoken line may go in); "I'm going to bed" (the model's, by design).
- **Mixed day sweep three hundred and seventeen (2026-12-22), the truck:** oil change due and done, mileage, squealing brakes, a fill-up, gas mileage, what the truck cost this year, the check engine light, a one-time task, tire pressure, an inspection reminder and what's coming up already answer in code. "When is the truck registration due" said it wasn't on the calendar though the truck has a "Renew Tags" task (registration, tags and plates are now one renewal, `renewal_said._names_kind`). Sweep 316's left item done too: a payoff month is said as "September 2030", never "2030-09" (`debt_math.month_said`, in its answers and question_plans'). Left: "remind me next month" lands on the 1st (fine?), and "when did I last rotate the tires" with no such task says so.
- **Mixed day sweep three hundred and sixteen (2026-12-22), savings and debts:** subscriptions, starting and reading savings goals, a loan's balance and payoff date, a card's balance, the biggest expense, eating out and a budget left already answer in code. "Put 200 toward the tractor" was only noted (now counted toward the goal by its whole name, never a debt's words); "how much do I have saved for the tractor" and "when will I have enough for the tractor" went to the model (now get_savings_goals); "what if I paid 100 extra on the truck loan" too (now debt_free, with how much sooner and the interest saved). Left: "cancel Netflix" (a subscription named, none kept here), "pay 300 on the Chase card" (an ask to pay: she never moves money, the model's), and the payoff month said as "2030-09" rather than "September 2030" (done in sweep 317).
- **Mixed day sweep three hundred and fifteen (2026-12-22), the greenhouse:** what's growing, planting and harvesting (noted and read back), days to harvest, the greenhouse node, planting by frost date, yellow tomato leaves, the aquaponics course, feeding the fish and the last frost already answer in code. "The pH is 7.2" (or "nitrates are 40") went to the model; it's now logged for his one tank or bed through grow.reading with the page's own line and range ("that's high: your range is 6.8 to 7.2"; `_grow_reading_said`), and with two places he's sent to the Greenhouse page to pick. The probe's data has no grow lab: check it on the PC. Left: a seed inventory ("how many seeds do I have left", "add carrot seeds to my seed list": none kept), "how often should I water seedlings" (the model's), and "I planted lettuce" stays a note, not a grow lab batch.
- **Mixed day sweep three hundred and fourteen (2026-12-22), a mixed morning:** good morning, "anything I'm forgetting", what's next on a project and how far along it is, what to work on, a reminder in 20 minutes and what she can do already answer in code. "What's my day look like" and "what's the most important thing today" went to the model (now get_today); "add pull wire for the outlets to the garage rewire" too, for want of "project" (now add_task when the name is one of his projects'). Left: project spending, "I have 2 hours free, what should I do", "I finished pulling the wire" (noted, not the project's "Pull wire" task checked off), and thanks, never mind and goodnight (the model's, by design).
- **Mixed day sweep three hundred and thirteen (2026-12-22), people:** numbers (kept and asked), birthdays, a call on the calendar, money he owes and is owed, a contact added, catching up ("I talked to Sarah today", when last, who he hasn't seen) already answer in code for a person of his. "Who owes me money" with nothing owed named orders alone; it now says no open orders or IOUs (receivables.say). Left: addresses ("Tom lives at 12 Oak Street", "what's Tom's address": people keep no address; a field and a People screen control, decide), "draft an email to Sarah about Saturday", "send Sarah a text", "what did I tell Sarah last time", "what gifts have I gotten Sarah" (the model's). "Remind me to call Sarah tomorrow at 6" is 6 AM (only 1 to 5 are the afternoon).
- **Mixed day sweep three hundred and twelve (2026-12-22), outdoors:** seasons, a catch logged, field dressing, a license renewal on the calendar, and the weather questions (once his town is set) already answer in code. "The tree stand is on the north ridge" went to the model (kept places were papers and keys only); his outdoor gear is now kept and found (`_KEPT_THINGS`), "where did I put my tree stand" too (`_WHERE_IS`). "What did I catch last time" (`_LAST_CATCH`, catch_log.last_said) and "is it a good day to fish" (`_FISH_WHEN`) went to the model and now answer from his catch log. Left: "I shot a buck this morning" and "how many deer have I gotten this year" (no hunting log: a store of its own, or the catch log's way, decide).
- **Mixed day sweep three hundred and eleven (2026-12-22), his job:** "I worked 9 hours today", "I work tomorrow from 6 to 2" and "how much will I make this week" / "how much overtime do I have" all went to the model though the Dungeon's tools keep shifts and pay; they now reach log_shift, plan_shift (hours from the times) and get_dungeon_loot in code when his work dungeon is kept (`_shift_said`; "I worked 3 hours on the shed" stays project hours). The probe's own data has no dungeon, so check these on the PC. **Question for Zac:** "remind me to clock in at 5:55" sets 5:55 PM, because a bare hour from 1 to 5 is the afternoon (a review's rule, reminders_view.at_time); for an early shift should 5 be the morning? Left with the model: clocking in and out, "when do I work next", "how long until my shift", a raise ("I got a raise to 22 an hour" doesn't change the dungeon's pay), time off, sick days, vacation days left. "How many hours did I work this week" still answers project hours.
- **Mixed day sweep three hundred and ten (2026-12-22), the pets:** feeding (said and asked), shots due, weight, flea medicine given and asked, a monthly reminder, what dogs can't eat, the vet appointment and age already answer in code. "Biscuit got his rabies shot today" went to the model; it's now kept in his records (`pet_said._GOT_SHOT`) and answers "when is he due for shots". "I spent $180 at the vet" went to the model too; spending at the vet, doctor, dentist, mechanic, groomer, farrier and the like is now an expense (`_SPENT_AT_THE`; groomer and farrier are Animals & Feed). Left: "the gas station" (the twenty-second review kept "$5 at the gas station on snacks" off Transportation), "the vet bill was 180 dollars" and "how much did I spend on Biscuit this year" (expenses aren't kept per pet), "did anyone feed the dog" (household words), "Biscuit is throwing up" (the model's).
- **Mixed day sweep three hundred and nine (2026-12-22), health and errands:** weight, blood pressure, sleep, water, steps, meals, meds, the grocery list (add, check off, clear) and errands already answer in code. "Add eggs bread and coffee to the grocery list" (no commas, as speech comes) kept "eggs bread" as one item; one-word groceries run together are now split (`_ONE_WORD_GROCERIES`, `_unrun`), never "peanut butter" or "ice cream". Sweep 306's `recipe_said.make_with` was taken out: `assistant_domain_actions.recipes_with` already answered "what can I make with eggs and cheese" (and says what's missing); sweep 306's test now checks that one. Left for the model: "how am I doing on my health goals", gas prices, drive times, store hours, "remind me when I leave work" (no location reminders), "did I pay for the groceries". "Add screws to the hardware store list" (lists per store) is still undecided.
- **Mixed day sweep three hundred and eight (2026-12-22), the house:** when he last did a job, logging it, what's due, a leaking faucet, the water shutoff (where it usually is, and where his is), smoke alarms, repair spending and where his drill is already answer in code. "Add a task to clean the gutters every 6 months" became a one-time mission named "...every 6 months"; a job on the house itself (`_HOUSE_JOB`) now goes on his home in Maintenance, repeating (`_house_every`: the item filed as Property, or a new House). Left: "what's broken around the house" and "what tools do I have" (the model's), lending ("I lent my drill to Mike", "who has my drill": no lending record yet), and "add a task to call mom every week" (still a one-time mission named with its interval: missions repeat only daily or weekly; decide whether it's a weekly mission or a reminder).
- **Mixed day sweep three hundred and seven (2026-12-22), learning and goals:** what he's learning, starting a path, logging practice, the week's practice, goals, books, streaks, level and XP, missions (adding, finishing, listing) and the week's accomplishments already answer in code. "What's my homework" went to the model though "teach me guitar" says the homework is in Missions; it now reads this week's homework for each path with each objective's progress (`_HOMEWORK_ASK`, `_homework_said`). Left: "add a goal to read 12 books this year" (a goal with a count: the model's).
- **Mixed day sweep three hundred and six (2026-12-22), cooking:** a recipe read out, what's still needed and adding it to the list, cooking times, tomorrow's dinner, planning a meal, the week's plan, conversions, his recipes, timers, expiring food and "we're out of milk" already answer in code. "What can I make with eggs and cheese" went to the model; it turned out to be answered already when one of his recipes fits (`recipes_with`; sweep 309 took out the copy this sweep had added). Left: "save a recipe for pancakes" (needs its ingredients; the model's).
- **Mixed day sweep three hundred and five (2026-12-22), people and the calendar:** birthdays, numbers, adding, moving and asking days, Christmas, and lunch with someone already answer in code. "What time is lunch with Mike" went to the model for want of "my" (now found by its words); "who am I meeting tomorrow" too (now the day's calendar); the calendar's list still said "on 2026-12-23 at 12:00" (now "tomorrow (Wednesday, Dec 23) at noon"; three older tests updated); "cancel the dentist" asked him to use the Calendar page (now cancels the one Dentist appointment, undoable, when only kind words like "appointment" are left over). Left: "what time is the game" stays the model's. tests/test_home_dashboard.py::test_fitting_a_card_again_does_not_grow_it fails in the cloud before and after this sweep (a Qt stand-in has no `_fit_body`).
- **Mixed day sweep three hundred and four (2026-12-22), vehicles and equipment:** oil changes (by miles, done at a reading), miles logged and read, what's due and overdue, a task every N miles, tags, a new blade, spending on the truck and an inspection reminder already answer in code. "What parts does the mower take" went to the model (now list_asset_parts); "the truck uses the oil filter", the very sentence that answer tells him to say, went to the model too (now add_asset_part, only for an asset of his; "needs" stays an upkeep job). Left with the model: "what's wrong with the truck".
- **Mixed day sweep three hundred and three (2026-12-21), money:** balance, budgets (set and read), spending by category, the biggest category, over budget, payday, bills due, paying a bill, total owed and net worth already answer in code. "How much is my paycheck" went to the model (now the paycheck plan); "can I afford a 500 dollar purchase" too, for want of "$" (now read; a monthly cost stays the model's). Left: "put 100 in savings" with no savings goal asks for one (no plain savings account is kept); net worth leaves debts out and says so.
- **Mixed day sweep three hundred and two (2026-12-21), the garden:** frost dates, planting, garlic, rain, watering logged and asked, and days until spring already answer in code. "Do I need to water today" went to the model (now should_i_water, the forecast and rain gauge); "remind me to water the garden every morning at 7" said at 9 PM started "today at 7 AM" (a daily reminder whose time has gone now starts tomorrow). Left with the model: "add garlic to the garden plan" (the plan is the Planner's), "what's the soil temperature", "what pests are on tomatoes".
- **Mixed day sweep three hundred and one (2026-12-21), health and medicine:** weight, blood pressure, sleep, water and "I have a headache" already answer in code. "Add my blood pressure pill 10 mg every morning" went to the model (now kept with its dose, a part of the day as its time: morning 8 AM, afternoon 2 PM, evening 6 PM, night or bedtime 9 PM, `_ADD_PART`); "when do I take my blood pressure pill" too (now its times, `_WHEN_TAKE`); medication replies said "08:00" (now "8 AM"; tests/test_health updated). Left: "log a headache" (no symptom log; the model's).
- **Mixed day sweep three hundred (2026-12-21), projects and the shop's materials:** a project's next step, adding a task, logging and reading its hours and putting it on hold all answer in code. Every materials sentence went to the model: "what materials do I have", "how much walnut do I have", "I used 2 boards of walnut", "add 10 boards of walnut to my materials" now answer in code (`_materials_said`), and only for a material of his by name (flour and eggs stay the pantry's). Left with the model: "how much have I spent on the garage rewire" (projects keep no spending), "what's my oldest project", "which project should I work on next".
- **Mixed day sweep two hundred and ninety-nine (2026-12-21), the evening at home:** most of an evening already answers in code (dinner from the pantry, tomorrow's calendar, the trash reminder, spending, the grocery list, alarms, what's left today). "Lock up reminder at 10" went to the model; a reminder said thing first is now reshaped to "remind me to lock up at 10" (`_THING_REMINDER` in `reshaped`), never for a question or a change about one. Left: "take out the trash reminder at 8" (a "the" inside) and "I'm going to bed" stay with the model; "mark feed the dog done" is the model's only when there's no such mission or task, which is right.
- **Mixed day sweep two hundred and ninety-eight (2026-12-21), the shop's stock and shows:** "what's low in stock" went to the model (now his products with 2 or fewer left, out of stock first, and materials at their reorder levels); "when is the next craft fair" too (now the first market day, accepted festival or approved selling event a month ahead, core/maker_marketing.next_text); "add an order for a cutting board for Mike" now adds Mike as a customer first when it's a product of his, as "Mike ordered" does. Left: "where is the next show" is taken by the "where is" locator; "log 2 hours on the walnut bowl" is right to ask when there's no such project; "what should I post today" stays with the model; products have no reorder level of their own (2 is the fixed line).
- **Mixed day sweep two hundred and ninety-seven (2026-12-21), the shop:** "what orders do I have to ship", "do I have any orders" and "how many orders are waiting" went to the model (now list_orders); "what sold this week" too (now the sales answer); an order's price said "for 40 dollars" fell through (now kept); "mark the cutting board order shipped" only worked by a customer's name and never knew "shipped" (now found by its title, delivered); and "add an order for 2 birdhouses for Mike" had quietly stopped at the maker's commands and gone to the model (fixed). Left to the model, to look at next: "what's low in stock", "when is the next craft fair", "log 2 hours on the walnut bowl", "what should I post today". "Add an order for X for Mike" still asks for Mike as a customer first, while "Mike ordered X" adds him: worth making the same.
- **Mixed day sweep two hundred and ninety-six (2026-12-21), chickens:** "how many eggs did we get yesterday" was today's count (now yesterday's alone); "how much does it cost me per dozen eggs" went to the model; "I bought 2 bags of layer feed for 40 dollars" was only a budget expense, so the eggs' cost a dozen never knew of it (now the flock's feed log, by its cost; goat feed stays an expense). A bare "how many eggs this week?" stays with the model, as sweeps 21 and 160 decided. Left: feed by the bag has no pounds, so the feed runway asks for the bag's weight.
- **Mixed day sweep two hundred and ninety-five (2026-12-21), bills:** "what bills have I paid this month" (and what's still due this month) and "how much do I spend on bills a month" are answered from his bills (`core/bills_said.paid_this_month`, `monthly_total`); "I paid 200 on the chase card" (no "$") is a payment on that debt (`_PAID_ON_DEBT`); "what do I owe on the chase card" finds Chase Freedom (`_DEBT_ASK`, `_debt_line` falls back to core/debt_math.debt_named). Needs a design: changing a bill by voice ("the internet bill went up to 80": there's no update_bill action), autopay. Left as they are: "which bills are overdue" with none overdue lists every bill; "cancel the netflix bill" with no such bill; "remind me 3 days before the water bill is due".
- **Mixed day sweep two hundred and ninety-four (2026-12-21), exercise:** "how close am I to my running goal" said "You don't have a savings goal yet": a fitness or habit goal (running, weight loss, steps, reading...) never reaches the savings route now (`_NOT_MONEY_GOAL`), and goes to the model, since there's no fitness-goal store; "I went for a 30 minute bike ride" (walk, hike, workout) is logged (`_WENT_FOR`); "what workouts did I do this week" reaches the workout summary. Needs a design: fitness goals ("set a goal to run 20 miles this month", then "how close am I"). Left to the model: "I'm sore from yesterday's workout"; "how much weight have I lost" with one weigh-in says the weigh-in and that a rate needs three.
- **Mixed day sweep two hundred and ninety-three (2026-12-21), the garden:** "when did I plant the tomatoes" said no planting was in his records right after "I planted 12 tomato seedlings today": "tomatoes" was read as "tomatoe" (`core/did_it._singular` now takes "-oes" to "-o"; an older history line said with "tomatoes" keeps its "tomatoe" key); "I picked 2 dozen eggs" is eggs collected (`_EGGS_LAID`). The probe has no grow lab, so "I harvested 5 pounds of tomatoes" was only noted there; on the PC it's log_harvest (worth a check that her own example, "I harvested 3 pounds of tomatoes", logs). Left to the model: "the peppers have aphids", "add a garden bed called herb bed", "water the garden reminder every 2 days", "what needs harvesting" (with no confirmed garden plan).
- **Mixed day sweep two hundred and ninety-two (2026-12-21), the kitchen:** "we're low on flour" set the pantry's 10 lb to none (as "we're out of flour" does): "low on", "running out" and "almost out" now only add it to the grocery list; "add venison chili to the meal plan for Thursday" made a calendar event titled "Venison chili to the meal plan": it's that day's dinner in the meal plan now (or the meal said, `_MEAL_PLAN_ADD`). Left to the model: "how many eggs do I have" with no eggs in any store, "I used 3 eggs" (taking from the pantry by voice), "save a recipe for cornbread" with no ingredients said.
- **Mixed day sweep two hundred and ninety-one (2026-12-21), reminders and alarms:** "cancel my 6 am alarm" listed his reminders instead of cancelling it: an alarm said by its time is found now (`core/reminders_view._alarms_at`, undoable; "my 6 alarm" with one at 6 AM and one at 6 PM asks which). Times on a 24-hour clock said in words: the timer's time left and cancel, a reminder's "tomorrow at noon", a moved event's "at 3 PM". Left as they are: "move the call Sarah reminder to 3" with no AM or PM (the model's), "remind me every weekday" (says weekdays-only repeats aren't there yet), "did I miss any reminders", "snooze that" with nothing ringing (sets a 9-minute "Snooze" alarm). Seen: tests/test_mixed_day_sweep_one_hundred_and_ninety_one.py's haircut case fails when run after another test that adds a "Quill haircut appointment" to the shared context (passes alone and in the chunks).
- **Mixed day sweep two hundred and ninety (2026-12-21), the house and chores:** "list my chores" and "what chores are left this week" reach the missions list (a chore said is a mission); "did I take out the trash" says the time on a 12-hour clock ("at 3:06 PM", not "at 15:06": `core/did_it._clock`). Left to the model: "how often should I clean the dryer vent", "the smoke detector needs a new battery" (a house job with no item of his to hang it on), "what housework have I done this week" (the week's summary doesn't count what he only told her).
- **Mixed day sweep two hundred and eighty-nine (2026-12-21), errands:** "I spent 45 at the feed store" (a bare amount at a kind of store) went to the model: kept as spending now (`_SPENT_AT_THE`). Needs a design: a list per store ("add 2x4s to the hardware store list", "do I need anything from Costco", "I need to go to the hardware store"): the grocery list has no store on its items, and "what do I need from the hardware store" answers from project needs, which aren't kept on every MIA. Left to the model: "I went to the post office", "where did I buy the chicken feed last time", "I bought the milk" when milk isn't on the list.
- **Mixed day sweep two hundred and eighty-eight (2026-12-21), money coming in:** "how much have I made from sales this month" said nothing logged said sales though the shop had one: "sales" alone is every sale now (`core/money_periods.made`); "did I get paid this week" said "the last on today" (`core/did_it._on`); "how much did I spend vs make this month" and "money in vs out" reach money_ahead_by; "I got a 40 dollar refund from Amazon" is income ("Refund from Amazon", `_GOT_REFUND`). Left as they are: "I get paid every other Friday" (setting a pay schedule by voice needs an income-source tool route); "when is my next paycheck" right after "I got paid 1850" still says the $2,400 expected one is late, since a different amount isn't taken as that paycheck; money_ahead_by counts the budget's income only, not the shop's sales.
- **Mixed day sweep two hundred and eighty-seven (2026-12-21), the truck:** "I renewed the truck tags" marks Renew Tags done (the item, then a word of the task's own name; "renewed", "registered" and "inspected" join the job verbs); "add wiper blades to the truck list" is a truck job; "what does the truck need?" says a mileage job done at a logged reading by the reading it's next due at, not "log a reading" (`core/maintenance_said.due_for`). Left to the model: "I rotated the tires on the truck" with no rotation task (only a one-time "Tires" one, which a rotation isn't), "I renewed the truck insurance".
- **Mixed day sweep two hundred and eighty-six (2026-12-21), the morning:** "what's the first thing I should do today", "what's my top priority today" and "how many things are due today" reach her day (get_today, overdue first); "did I sleep well" reaches her sleep log. Left to the model: "I woke up at 6" and "what time did I wake up" (no wake-time store), "I had coffee" (caffeine, as before), "skip the laundry today" (skipping a routine for a day needs a design); "I took my vitamins" when the vitamins are only a calendar reminder, not a supplement of his, asks him to add them.
- **Mixed day sweep two hundred and eighty-five (2026-12-21), the dog:** "Biscuit's rabies shot is due in March" is kept as a dated medical note and "when is Biscuit's rabies shot due?" gives it back (never counted as a shot given); "when did I last give Biscuit flea medicine" works without "his"; "what pets do I have?" lists them; "Biscuit eats Purina Pro Plan" is kept and "what does Biscuit eat?" asked (`core/pet_said.py`). Left to the model: "Biscuit threw up" (care advice, the animal floor's for an emergency).
- **Mixed day sweep two hundred and eighty-four (2026-12-21), projects:** "put the chicken coop on hold" had only been noted: it pauses the project now; "I finished framing the walls" marks the one open step it names done ("Frame the walls"); "what projects are on hold?" lists them; "how long did the chicken coop take?" is its hours. Still open: money spent "for the chicken coop" isn't tied to the project, so "how much have I spent on the chicken coop?" answers from the expense category; "what did I finish this month?" goes to the model.
- **Mixed day sweep two hundred and eighty-three (2026-12-21), health:** "log my blood pressure 128 over 82" (or "record a bp reading of ...") is kept; "what's my average sleep this week?" is the week's sleep; two readings on one day now say the later as the last. Left to the model: a mood score ("my mood is a 6 today", "how has my mood been") and coffee or caffeine, which nothing tracks yet.
- **Mixed day sweep two hundred and eighty-two (2026-12-21), tasks:** "remove call the plumber from my list" had answered as a grocery item: a job is never taken off the grocery list now (the model has it); "add a task to clean the gutters by Friday" puts it on Friday; "what's due Friday?" that weekday's due list; "what did I finish this week?" the week's done list. Still open: missions have no due date, and the task list doesn't show missions; "mark fix the fence as done" on one already done goes to the model; "change the gutter task to Saturday".
- **Mixed day sweep two hundred and eighty-one (2026-12-21), groceries and meals:** "add 2 pounds of butter to the list" reads past the amount; "I made venison chili for dinner" (a saved recipe, by its whole name) logs the meal (yesterday's for "last night"), other food stays a note; "what did we have for dinner last night?" reads that day's meals; log_meal says "the first time" / "3 times", never "1 time(s)". Left to the model: "how long do I cook a roast", "do I have eggs" with no eggs in the pantry.
- **Mixed day sweep two hundred and eighty (2026-12-21), the calendar:** "what time is the dentist?" (only for an event of his by that name), "push the meeting back an hour" / "move it up 30 minutes" (same day, its time shifted), "add church every Sunday at 10" (weekly), "what's my first thing tomorrow?" and "how busy am I this week?" all reach the calendar now; an event asked for or the next one is said in words ("'Dentist' is Thursday, Dec 24 at 2 PM, in 3 days."). Left to the model: "clear my calendar for Friday" (a bulk delete).
- **Mixed day sweep two hundred and seventy-nine (2026-12-21), the truck and the shop:** the truck's oil change, miles, fill-ups, tags, spending and a mileage task already answer in code; "what tools do I have?" stays the model's on purpose (test_code_routes_corpus: tools are in the inventory and the workshop both). **Not built, needs a design:** lending things out ("I lent my drill to Sarah", "who has my drill?", "Sarah gave the drill back") has no store or tool: a lent-to field on inventory items with a voice tool, a screen control and a manifest tier would cover it. Also left: "what parts do I need for the truck".
- **Mixed day sweep two hundred and seventy-eight (2026-12-21), people:** "what do I know about Sarah?" / "tell me about Sarah" give her whole People record (who she is, birthday, likes, latest, number, last catch-up, gift ideas saved); "how long has it been since I saw Sarah?" her last catch-up; "who haven't I talked to in a while?" says everyone's been caught up this week instead of "longest since: Sarah (today)". Left to the plan-mentions offer: "Biscuit has a vet appointment Thursday at 3".
- **Mixed day sweep two hundred and seventy-seven (2026-12-21), the garden:** "I watered the tomato bed" (or "the tomatoes", when one item starts so) marks that item's one watering task done, and so for mowed, weeded, pruned, fertilized and other jobs said as the verb; with no such item or task it stays a noted activity. "What needs watering?" (mowing, weeding...) is the due upkeep for that job alone; "what needs to be done on the mower?" that item's upkeep. Left to the model: "the peppers have aphids" (advice).
- **Mixed day sweep two hundred and seventy-six (2026-12-21), the evening:** "have I worked out this week" (no "?") had logged a workout: a question (did I / have I / where / which / who / will) is never a quick command now, and "did I work out today?" says yes or not yet from his history ("this week" is the summary). "How did I do today?", "what's my plan for tomorrow?" and "log 7 hours of sleep last night" reach the done list, tomorrow's due list and the sleep log. Left to the model: "turn off my alarms for the weekend" (no tool for it), writing in the private journal by voice.
- **Mixed day sweep two hundred and seventy-five (2026-12-21), money:** "what bills are due this week?" listed every bill; now the week to Sunday (or the next 7 days), overdue first, no month minimums. "What's my credit card balance?" / "what's the balance on the truck loan?" read the debt. Left to the model: "how much do I have left to spend this week" (no weekly budget is kept), "what's my account balance" (no bank is linked).
- **Mixed day sweep two hundred and seventy-four (2026-12-21), the house:** "remind me to take the trash out every Tuesday night" is a weekly reminder at 8 PM (a part of the day after the weekday, `_REMIND_EVERY`'s `part0`; "night at 9" is 9 PM); "what chores do I have this week?" and "what's my cleaning schedule?" are his routines' progress (`list_household_routines`). Not yet, the model's: chores every few months with no item to hang them on ("add a chore to clean the gutters every 6 months", "change the furnace filter every 3 months", "when is the furnace filter due"), "how often do I clean the bathroom", "how many times have I done laundry this week". Tests: `tests/test_mixed_day_sweep_two_hundred_and_seventy_four.py`.
- **Mixed day sweep two hundred and seventy-three (2026-12-21), health:** "when did I last take ibuprofen?" is its last dose ("today at 2:05 PM"; it had been an upkeep answer) and "how much ibuprofen have I taken today?" today's doses (`vitals_said._doses_said`); "I'm out of ibuprofen", one of his medications, goes on the grocery list; the next appointment and a calendar day's "Next:" say the day in words, never "on 2027-01-05 at 10:00". "I have a doctor appointment on January 5" stays as designed: her reply, then the offer to add it (core/plan_mentions; the probe shows it as the model's only because its model never answers). Tests: `tests/test_mixed_day_sweep_two_hundred_and_seventy_three.py`.
- **Mixed day sweep two hundred and seventy-two (2026-12-21), the truck:** "I filled up the truck for 60 dollars" (no gallons) is the gas money toward the truck (`_spent_reply`; "filled up the pool" never is); a reading is "Logged 84,000 miles on the Truck (its Oil Change)." (it had been "for 'Oil Change'"); "when do my tags expire?" with no calendar date reads the Truck's Renew Tags task (`renewal_said._upkeep_due`), and "the tags are due" (not "is"); "add a note to the truck that the brakes squeak" and "what notes do I have on the truck?" / "show me the notes on the mower" are done and read in code (`_asset_notes_said`), the days in words. Not yet: "my tags expire in March" with no day (the model's). Tests: `tests/test_mixed_day_sweep_two_hundred_and_seventy_two.py`.
- **Mixed day sweep two hundred and seventy-one (2026-12-21), people:** "Sarah owes me 20 dollars" and "Sarah paid me back 10 bucks" are kept (the amount in words, `_DOLLARS_SAID`; they went to the model); "how many days until Sarah's birthday" is answered (`people_said._BIRTHDAY`); "what should I get Sarah for her birthday" says when the birthday is and how far off, the likes, and how to keep a gift idea when none is; money owed is "since Nov 1", "since today" (`iou_book.since_said`), never "since 2026-11-01". Tests: `tests/test_mixed_day_sweep_two_hundred_and_seventy_one.py`.
- **Mixed day sweep two hundred and seventy (2026-12-21), the garden:** "I fertilized the tomato bed" (a bed with its own page) is noted in code with the page's offer ("Want me to note that on the Tomato Bed's page?"), and a yes keeps it there (`core/did_it.reply` no longer steps aside for a passing mention: it had gone to the model); "add a task to weed the tomato bed saturday" puts "Weed the tomato bed" on the calendar (it had been "Task to weed..."); "mark weed the tomato bed done" completes the open task or mission of that name (`_task_or_mission_done`). Not yet: "how many days until I can pick the tomatoes" and "what's left to do in the garden" (the model's); "I picked 3 pounds of green beans" logs on the PC (it needs the grow lab, which the cloud probe lacks). Tests: `tests/test_mixed_day_sweep_two_hundred_and_seventy.py`.
- **Mixed day sweep two hundred and sixty-nine (2026-12-21), the evening wind-down:** "what time is my alarm" / "what are my alarms" list them (`list_alarms`); "what do I have to do today" is the day's list (`get_today`), and "what's due tomorrow" / "what do I have to do tomorrow" are tomorrow's, with how much is overdue (`core/today.due_tomorrow_said`, `_DUE_TOMORROW`); "mark the eggs as bought" checks off a listed grocery (`_MARK_BOUGHT`); an unnamed alarm deleted is "Deleted your 6:30 AM alarm."; a night slept is "last night (Sunday, Dec 20)" and "I slept 6 hours on Friday" is Friday night's; Today's times read "7 AM", and `day_said` says "yesterday (...)". Not yet: "move the truck oil change to Saturday" (no tool moves an upkeep task's date), "good night" (the model's). Tests: `tests/test_mixed_day_sweep_two_hundred_and_sixty_nine.py`.
- **Mixed day sweep two hundred and sixty-eight (2026-12-21), the kitchen:** "add the venison chili ingredients to my grocery list" is the saved recipe's ingredients (it had put those words on the list); a meal planned says what and when ("Planned Venison Chili for dinner today.", never "Planned."); "I'm making the venison chili tonight" plans tonight's dinner, a saved recipe only (`_MAKING_TONIGHT`); "what's for dinner tonight" with tonight planned is the plan, not recipe ideas. Also `tests/test_no_pattern_defined_twice.py`: no core module assigns one pattern name twice (sweep 267's bug). Not yet: recipe cost, "add a recipe for pancakes" (the model's). Tests: `tests/test_mixed_day_sweep_two_hundred_and_sixty_eight.py`.
- **Mixed day sweep two hundred and sixty-seven (2026-12-21), the shop:** "add a product: walnut spoon 18 dollars" adds it with its price (`_ADD_PRODUCT_SAID`; add_product's reply says the price); "raise the price of cutting boards to 45" works without "$"; "how much did I make this week from the shop" is every sale; "Sarah ordered a cutting board" keeps Sarah as a customer first when she isn't one (only for a product of his; "Grandma ordered pizza" stays the model's); "I spent 30 dollars on wood for the shop" is a shop cost. Not yet: "how much is the walnut spoon" (the model's). Tests: `tests/test_mixed_day_sweep_two_hundred_and_sixty_seven.py`.
- **Mixed day sweep two hundred and sixty-six (2026-12-20), alarms and timers:** a timer says when it goes off ("Timer set: it goes off at 11:41 PM."), an alarm's time is said in words ("Alarm set for 6 AM.", `calendar_move.alarm_set_said`), and the alarm list and the Toolbox card say "7 AM", never "07:00". Time, dates, holidays, conversions and percent already worked; jokes and thanks stay the model's. Tests: `tests/test_mixed_day_sweep_two_hundred_and_sixty_six.py`.
- **Mixed day sweep two hundred and sixty-five (2026-12-20), goals and learning:** "what are my goals" is his chain of reasons (show_my_why); "how much have I practiced this week" with no course named is each one he's started (learning_progress); "tire rotation" finds "Rotate tires" (`_task_due`'s stems). "What am I working toward" opens her why screen with no spoken reply, as before; journal writing and "what am I reading" stay the model's. Tests: `tests/test_mixed_day_sweep_two_hundred_and_sixty_five.py`.
- **Mixed day sweep two hundred and sixty-four (2026-12-20), the truck:** "when is the truck's next oil change" / "the next oil change on the truck" says the miles it's due at and how far off (`_task_due`, `_latest_meter`); "how many miles on the truck" works without "are" and falls back to the reading the job was done at (`_meter_ask`); "add a task to rotate the truck tires every 6 months" (machine before the job, `_TASK_TO_EVERY_BARE`). Not yet: "tire rotation" doesn't match a task called "Rotate tires" (rotation/rotate). Tests: `tests/test_mixed_day_sweep_two_hundred_and_sixty_four.py`.
- **Mixed day sweep two hundred and sixty-three (2026-12-20), money:** "add a bill for internet 60 dollars due on the 15th" is a bill (amounts said as "dollars"/"bucks", `_DOLLARS_SAID`), never a calendar event; a bill added says its due day in words; "how much is left in my budget" is the month's money left (`_MONEY_LEFT`). Tests: `tests/test_mixed_day_sweep_two_hundred_and_sixty_three.py`.
- **Mixed day sweep two hundred and sixty-two (2026-12-20), the garden and the hens:** "I have 6 hens" with no flock starts one (`hens_added` through `flock.add`), with a flock it's checked against his records (`_HENS_HAVE`); the no-flock egg replies say how to start one; "how much have I harvested this year" with no grow lab says what he told her he harvested (`harvest_log.say_year` through `did_it.what_did`). "How many eggs this week?" stays the model's (tests/test_code_routes_corpus.py). Tests: `tests/test_mixed_day_sweep_two_hundred_and_sixty_two.py`.
- **Mixed day sweep two hundred and sixty-one (2026-12-20), the household:** an event added is said in words ("Added \"Call the vet\" to your calendar for tomorrow (Monday, Dec 21) at 9 AM.", `calendar_move.added_said`), never "2026-12-21 at 09:00"; "we're out of flour" also sets the pantry's flour to none (`_out_of_pantry`); "when is my doctor appointment" with only a past one says when it was (`_event_was`). Tests: `tests/test_mixed_day_sweep_two_hundred_and_sixty_one.py`.
- **Mixed day sweep two hundred and sixty (2026-12-20), health:** "how much water today" reaches the water total; "what did I weigh last week" / "2 weeks ago" finds the nearest weigh-in with the change since (`weight_said.weighed_on`); "what did I do at the gym last time" says the last workout's exercises and sets (`last_workout`); "1 workout this week", not "workout(s)". Tests: `tests/test_mixed_day_sweep_two_hundred_and_sixty.py`.
- **Mixed day sweep two hundred and fifty-nine (2026-12-20), the kitchen:** "I used 2 cups of flour" went to the model (now `_pantry_used`: its own unit, ounces and pounds, or cups by core/kitchen_swaps' cup weights), and on a Sunday "what's on the meal plan this week" missed tomorrow's dinner (core/meal_plan.say now reads the seven days from today). The same Sunday question for the calendar is still open with Zac (sweep 254).
- **Mixed day sweep two hundred and fifty-eight (2026-12-20), more about people:** "how old is Sarah", "Sarah was born in 1990", "add a gift idea for Sarah: ...", "what gift ideas do I have for Sarah", "Sarah is my sister", "who is Sarah" and "how many people do I have" went to the model; now all in core/people_said (`_age_now`, `_who_is`). Still the model's: "delete Tom from my contacts" (no voice delete for a person; a delete is the screen's) and "I need to buy a gift for Sarah".
- **Mixed day sweep two hundred and fifty-seven (2026-12-20), people:** People kept no phone number, so "what's Sarah's phone number" and "Tom's number is 555-0142" went to the model. A person now has `phone` (core/relationships_manager.Person, the People form in core/more_actions and its web card, update_person's `phone`), kept and asked in core/people_said. Still the model's: "how old is Sarah" (a birthday keeps no year when said without one) and "send Sarah a text" (MIA never sends).
- **Mixed day sweep two hundred and fifty-six (2026-12-20), a machine's history:** "what did I do to the truck last", "what have I done to the truck" and "show me the truck's service history" went to the model. Now `_machine_history` in core/assistant_turn.py: its upkeep jobs by last done and its dated notes, newest first. "What did I do to the garden" is still the model's (no garden asset by that name in the sample data).
- **Mixed day sweep two hundred and fifty-five (2026-12-20), the truck and the mower:** "add a task to change the truck's air filter every 6 months" became a mission (now an upkeep task on the truck, `_TASK_TO_EVERY`), "what maintenance is due this week" listed a job due in 12 days (now `maintenance_said.due(within=)`: this week 7, today 0, this month 31) and "when is the mower blade sharpening due" went to the model (`_task_due` now ignores word forms). Still the model's: "what did I do to the truck last" (no history-of-a-machine answer yet) and "when is the truck's next oil change by miles".
- **Mixed day sweep two hundred and fifty-four (2026-12-20), an ordinary Sunday:** "move my dentist appointment to friday" moved the Doctor Appointment (they share only "appointment"; `calendar_move._GENERIC` now never names an event by such a word), and "when is the truck's oil change due", "when do I need to renew the tags on the truck" and "how long until thanksgiving" went to the model: now `_task_due` and `_DAYS_UNTIL` in core/assistant_turn.py. Still the model's: "when is the mower blade sharpening due" (Sharpen blades: different word forms), "how many eggs did we get today" with no flock, and "what's my schedule this week" on a Sunday reads only that Sunday (Monday-to-Sunday weeks): worth asking Zac whether "this week" on a weekend should mean the week ahead.
- **Mixed day sweep two hundred and fifty-three (2026-12-20), the shop's costs:** "add $45 for sandpaper to the shop expenses" went in the household budget; "I bought $120 of walnut", "how much have I spent on materials this month" and "what are my shop expenses this month" went to the model. Money said to be the shop's ("for the shop", "to the shop expenses", "a shop expense of") now goes in the shop's ledger through the new `add_shop_expense` tool (Workshop manifest, act_within_grant; postage is Shipping, a booth fee Fees, wood and sandpaper Materials), "bought $N of X" is spending on X, and the shop's costs over a span are added up. Plain "I spent $120 on walnut" still goes in the household budget: worth asking Zac whether wood and craft supplies should go to the shop by default. Still the model's: hours on a product ("log 3 hours on the cutting boards", only projects keep hours) and "I need to make 3 more cutting boards".
- **Mixed day sweep two hundred and fifty-two (2026-12-20), customers and the shop's money:** "add Sarah as a customer", "who are my customers", "Sarah ordered 2 cutting boards for $90", "what did Sarah order", "Sarah paid me $90", "mark Sarah's order shipped", "what's my revenue this month" and "how much profit did I make this month" went to the model. Now `_customers_said` in core/assistant_turn.py routes them to add_customer, order_status (shipped), order_paid and list_orders, and adds up the ledger over a span ("X ordered" and "ready" stay sweep 145's routes, which need a customer and a product he has). Every order sentence needs a customer he has, so a friend's "paid me $90" stays the model's. Still the model's: "I bought $120 of walnut", "how much did I spend on walnut", "log 3 hours on the cutting boards", "I need to make 3 more cutting boards".
- **Mixed day sweep two hundred and fifty-one (2026-12-20), more of the shop:** "mark the cutting board sold out", "I sold 2 cutting boards at the craft fair for $160", "how much did I make at the craft fair", "how much have cutting boards made me this year", "set the cutting board price to $45" and "what's my etsy revenue this month" went to the model. Now answered in code (`_shop_said`, `_SOLD_WHERE` in core/assistant_turn.py): a sale keeps where it sold (record_sale's new optional `where`, kept as "Sold at <place>"), a product's own price is set by the new `set_product_price` tool (Workshop manifest, act_within_grant; sweep 250's reply had offered it before it existed), and "we're out of eggs" stays the grocery list's when the pantry has them. On the PC: try it with the real shop.
- **Mixed day sweep two hundred and fifty (2026-12-20), the shop's products:** "what's the price of the cutting board" / "how much do I sell cutting boards for" (`_product_price`), "what products do I have" (list_products) and "add a new product: cherry spoon, $25" (add_product) went to the model. Still to the model: "I shipped the walnut board to Sarah" with no order, "log 3 hours on the cutting boards" (a product, not a project), "mark the cherry spoon sold out", "how much did I make at the craft fair", "what's my etsy revenue this month", "reorder walnut", "any new messages from customers". PC check with his real shop. Test: tests/test_mixed_day_sweep_two_hundred_and_fifty.py.
- **Mixed day sweep two hundred and forty-nine (2026-12-20), health:** "did I take my meds today" / "I took my meds" with none listed said "None of your medications... is called meds"; now that none are listed yet. "Add ibuprofen 400mg as needed" (core/vitals_said `_ADD_AS_NEEDED`: kept with no reminder times) and "what was my blood pressure last time" (`_bp_last`, from his records) went to the model. Still to the model: mood ("log my mood as good", "how's my mood been": no mood store, ties to the journal decision), "I had 2 cups of coffee". Test: tests/test_mixed_day_sweep_two_hundred_and_forty_nine.py.
- **Mixed day sweep two hundred and forty-eight (2026-12-20), the everyday:** a wrong answer fixed: "set an alarm for 6am" got "I don't have an alarm called 'an'" (the retime, sweep 228, read "an" as an alarm's name); "set another alarm for 6:30" went to the model. Timers, the date, Christmas, unit sums and reminders all answered in code. "I'm tired", "thanks", "tell me a joke", "good night" stay the model's (conversation). Test: tests/test_mixed_day_sweep_two_hundred_and_forty_eight.py.
- **Mixed day sweep two hundred and forty-seven (2026-12-20), money:** a real bug fixed: "I made a $300 payment on the truck loan" was only noted as something done (did_it), never paid on the loan; it now goes through record_debt_payment. "Log $32 for gas" (spending said as a command, only with "$" or "dollars") and "what's my budget for groceries" (`_BUDGET_FOR`, budget_left with that category) went to the model. Still to the model: "send an invoice to Sarah for $120" with no customer Sarah, "Sarah paid me the $120" with no IOU. Test: tests/test_mixed_day_sweep_two_hundred_and_forty_seven.py.
- **Mixed day sweep two hundred and forty-six (2026-12-20), the garden:** a garbled answer fixed: "how many days until my tomatoes are ready" was read as a calendar countdown ("I don't see your tomatoes are ready on your calendar"); a crop's readiness now never is. "What needs doing in the garden" (`_garden_due`: his beds' and plants' upkeep) and "what's growing in the tomato bed" (harvest_log.GROWING_ASK, a named bed) went to the model. "I fertilized the tomato bed" is offered as a note on the bed after her reply (passing mentions), as designed. PC checks with the real grow lab: "I picked 3 pounds of green beans", "how much have I harvested this year", "what's my best crop this year", "how many days until my tomatoes are ready". Test: tests/test_mixed_day_sweep_two_hundred_and_forty_six.py.
- **Mixed day sweep two hundred and forty-five (2026-12-20), the shop:** "do I have any 10k resistors" (electronics parts now searched with the rest of the shop), "I used 4 deck screws" (core/shop_said.used: the one material, part or item named), "the torque wrench is in the red toolbox" (shop_said.put: only a storage place, never a vehicle he tracks) and "I sharpened the mower blades" (`_machine_first`: machine before the job) each went to the model. Still to the model: lending ("I lent the ladder to Sarah", waiting on Zac's lending-list decision), "what tools do I own", "the truck is in the shop", "how many hours are on the riding mower" with no hours logged. Test: tests/test_mixed_day_sweep_two_hundred_and_forty_five.py.
- **Mixed day sweep two hundred and forty-four (2026-12-20), projects and progress:** "add a task to the chicken coop project: buy hardware cloth" (her own suggested wording) and "add paint the trim to the chicken coop project" (`_project_task`), "how many missions did I finish this week" (`_missions_done`, from his history), "what's my streak" (`_streaks`: courses and routines) and "log 8 glasses of water" each went to the model; water now says "about 8 glasses", never "8.0". Still to the model, waiting on Zac's goals decision: "what are my goals", "how am I doing on my goals", "set a goal to read 12 books this year". Test: tests/test_mixed_day_sweep_two_hundred_and_forty_four.py.
- **Mixed day sweep two hundred and forty-three (2026-12-20), the kitchen:** "how do I make the garden omelette" got the general omelet answer, not his saved recipe: a saved recipe named is now read back (core/kitchen_making.his_recipe: ingredients and steps; with none saved, that and then the usual way). "Plan tacos for Thursday dinner" (the day before the meal) and "what's expiring soon" / "what should I use up first" (the pantry's own dates) went to the model. PC check: a real recipe of his read back by voice. Test: tests/test_mixed_day_sweep_two_hundred_and_forty_three.py.
- **Mixed day sweep two hundred and forty-two (2026-12-20), the calendar and bills:** "add lunch with Sarah on Tuesday at noon" ("at noon" is 12 pm everywhere), "cancel lunch with Sarah" (a meal, coffee or call with someone), "how busy is next week" and "how much was the electric bill last month / in November" (core/bills_said.was, from what was paid on it) each went to the model. Still to the model: "what time is the dentist" (no "appointment"), "what did I do last weekend". Test: tests/test_mixed_day_sweep_two_hundred_and_forty_two.py.
- **Mixed day sweep two hundred and forty-one (2026-12-20), animals and feed:** "how much feed do I have" with no flock got the pantry egg reply (a sweep 237 regression): the pantry egg answers now need eggs asked about. "How much do I spend on feed a month" with only this month logged says this month's amount and that there's no usual yet. Still to the model: "the goats got out again". Test: tests/test_mixed_day_sweep_two_hundred_and_forty_one.py.
- **Mixed day sweep two hundred and forty (2026-12-20), the house and his machines:** "add a brake job to the truck" adds a one-time job; "I replaced the battery in the truck" with no task for it is a dated note on the truck (never on a garden bed: "the bed" is never the Tomato Bed); "the truck's tires are 265/70R17" is kept and "what size tires does the truck have" reads it back (likewise battery, oil filter, wiper blades, bulbs, belt, blades, spark plugs); "what's overdue on the house" and "what needs done around the house this week" read the upkeep due. Still the model's: "add a gutter cleaning every fall" (no house item to put it on). Idea: "what's overdue on the house" could keep to the house's own items.
- **Mixed day sweep two hundred and thirty-nine (2026-12-20), money:** "I spent 120 at Walmart" is an expense (a bare number only at a store's own capitalised name); "how close am I to the tractor goal" and "how's my savings goal going" read the goal; "how much do I spend on subscriptions" reads his subscriptions (it reached the farm-price answer's route); "did I go over budget this month" reads the budget summary. Still the model's: "cancel my Netflix subscription" (MIA cancels nothing; it could say so and offer to take the bill off). Idea: "did I go over budget" could answer yes or no first, before the summary.
- **Mixed day sweep two hundred and thirty-eight (2026-12-20), the garden and the yard:** "I spread 3 yards of mulch", "I pulled the onions", "I turned the compost" and other yard work are kept as done ("I pulled a muscle" stays a hurt); "when did I last mow" says what he mowed (it was "That isn't one of your upkeep tasks"); "when did I plant the tomatoes" with no Greenhouse planting reads the day he said he planted them; "what's growing in the garden" lists the batches still growing, or what he said he planted this year. Still the model's: "I need to fertilize the lawn in April" (a reminder said without "remind me"). PC check: "I picked 5 pounds of tomatoes" with the real grow lab (the probe has none).
- **Mixed day sweep two hundred and thirty-seven (2026-12-20), the kitchen:** "we have 2 dozen eggs" keeps 24 in the pantry and "how many eggs do we have" reads them with no flock (it was "No flock in MIA yet"); "I used the last of the eggs" goes on the grocery list; "plan the chili for dinner tomorrow" plans a saved recipe (a dish that isn't one is said so); "what's planned for dinner this week" reads the meal plan, while "what do we have planned this week" stays the calendar's; "clear the grocery list" checks every line off, undoable. Still the model's: "what can I make with chicken and rice" when no recipe of his uses them, "can I freeze sour cream", "save a recipe for cornbread". PC check: "undo that" after clearing the list brings the lines back.
- **Mixed day sweep two hundred and thirty-six (2026-12-20), people and pets:** "add Megan to my people, she's my sister" and "add my brother Bob" add them (only with "to my people" or a relationship said); "Sarah's birthday is March 14" and "Sarah's email is ..." are kept, and her email asked; "gift ideas for Sarah" and "what should I get Sarah for Christmas" read what she likes; "whose birthday is next" names the nearest even past 60 days; "add my dog Rex" adds him once; "Rex goes to the vet on January 5 at 2pm" goes on the calendar and "when is Rex's vet appointment" reads it; "I fed Rex" is said back with his capital. PC check: a real conversation's "add my sister Sarah" when Sarah is already there says so.
- **Mixed day sweep two hundred and thirty-five (2026-12-20), workouts, sleep and medicine:** "I worked out for 45 minutes" logs 45 minutes (it was told "No training is planned today"), and a bare "I worked out" on a day with no plan logs a workout; "I ran 2 miles in 20 minutes" keeps both; "how many workouts this month/last month/this year", "how far have I walked this month" and "what's my longest walk" are read from the log (`workout_question`); "how much did I sleep this week" reads his sleep; "my pill" is his one medication, or "Which one?" when he keeps several. Still the model's: a medication named by what it's for ("my blood pressure pill" when it's kept by its drug name).
- **Mixed day sweep two hundred and thirty-four (2026-12-20), upkeep by voice:** "add an air filter change every 12000 miles for the truck" went to the model and no tool could set a mileage interval; `add_maintenance_task` now takes `every_miles` / `every_hours` (a meter task), and `_upkeep_every_said` reads "add X every N miles/hours/days/weeks/months/years for the Y" and "the Y needs X every N ...". "I rotated the tires on the truck" didn't complete "Tire rotation" (plural and verb); the done route now falls back to the item's one task with every job word and the verb's stem.
- **Mixed day sweep two hundred and thirty-three (2026-12-20), the truck:** "I changed the oil" then "the truck is at 84,500 miles" logged the reading but the oil change still asked for its miles; now a reading logged the day a meter task was done with none becomes its done-at reading, and the reply says when it's next due (`log_maintenance_reading`). "How many miles are on the truck?" / "what's the mileage on the truck?" give its highest reading (`_meter_ask`). "I spent $120 on truck parts" now counts toward the truck (`add_expense` tags one tracked item named in what it was for). "What needs to be done this week" is get_week in code. Still the model's: "I rotated the tires on the truck" with no such task, "add an air filter change every 12000 miles for the truck", "the registration on the truck is due in March" (no day said).
- **Mixed day sweep two hundred and thirty-two (2026-12-19), eggs and the garden:** "I collected a dozen eggs this morning" was kept as a plain note (only digits reached the egg log); `_egg_count_words` reads "a dozen", "half a dozen", "two dozen", "a dozen and a half" and "eight". "What did I plant this year?" and "what did I fix this week?" list what he said he did (`did_it.what_did`, `WHAT_ASK`; money verbs stay with money). In the probe's sample data there's no flock or grow lab, so eggs and harvests said "add it under Apps"; on the PC, check "I harvested 5 pounds of potatoes" logs to the grow lab.
- **Mixed day sweep two hundred and thirty-one (2026-12-19), notes and bills:** a real bug: "read me my last note" was saved as a note of those words ("Noted: read me my last note"), because the did-it reader took "read" as something he did; `did_it._REQUEST` now treats "read me...", "find my note..." and "delete my last note" as asking. "Read me my last note", "delete my last note", "find my note about the well pump" and "do I have a note about the fence" answer from his notes (`_note_ask`). "How much is the electric bill?" and "when is the water bill due?" give that one bill (`_bill_ask`). "Add a $15 bill for the water on the 3rd" (amount first, `_ADD_BILL_FIRST`) and "how much money do I have left in the budget" no longer go to the model. Still the model's: "clear the grocery list" (several at once).
- **Mixed day sweep two hundred and thirty (2026-12-19), renaming an event:** "rename the haircut to barber" went to the model, and nothing could rename an event. New: the calendar action `event.rename` (act_within_grant; day, time and repeats kept), the tool `rename_calendar_event` (core/calendar_move), a "Rename" button on each of his events on the web Calendar page, and the route `_event_rename_said` ("rename ... to", "change the name of ... to", "call the ... instead"; only for an event on his calendar). Parity still 4 gaps. To try on the PC: the Rename button.
- **Mixed day sweep two hundred and twenty-nine (2026-12-19), calendar moves and past days:** "move my haircut to December 30", "to Dec 31 at 9am", "to the 29th" and "to 2pm" went to the model: `calendar_move.day_of` now reads a day of the month (short months too, `full_months`), the move tool reads a time from his words (`_said_time`), and the route takes both. "What's on my calendar on Dec 30" reads the short month. "What did I do last Saturday / on Tuesday" is that day's log (`reminders_view.past_weekday`). "When was my last dentist appointment?" is his latest past event with those words (`_event_last`). Still the model's: "rename the haircut to barber" (needs an `event.rename` action with a screen control) and "clear my calendar for tomorrow" (several deletes at once: left to ask).
- **Mixed day sweep two hundred and twenty-eight (2026-12-19), an alarm's time:** "change my wake up alarm to 6:30" went to the model, and no action could change an alarm's time. New: the Toolbox action `alarm.retime` (act_within_grant; name and days kept, switched on), the tool `set_alarm_time` (dashboard, act_within_grant), a "Change time" button on each alarm on the web Toolbox page, and the route `_alarm_retime_said` (none named with two set asks which). Parity still 4 gaps. To try on the PC: the button on the Toolbox page.
- **Mixed day sweep two hundred and twenty-seven (2026-12-19), dates, snooze and reminders:** "add a haircut appointment on Dec 28 at 10am" went to the model (short months weren't read): `_full_months` spells them out first. "When is my haircut?" is his soonest event with those words (`_event_when`, only when one is on his calendar). "Snooze" / "snooze for 10 minutes" set a one-time alarm (`_snooze_said`). "Turn off my alarm" within the hour after a repeating alarm rang now leaves it set for next time (sweep 226 would have switched tomorrow's off); "for good" switches it off. "Set an alarm for 7, called feed the goats" names it; "how many reminders do I have" and "what's my next reminder" list them. Still the model's: "change my wake up alarm to 6:30" (needs a new action with a screen control), "move/rename the haircut", "clear my calendar for tomorrow", "what did I do last Saturday", "when was my last dentist appointment".
- **Mixed day sweep two hundred and twenty-six (2026-12-19), alarms by voice:** "turn off my alarm", "turn off/on the wake up alarm", "turn off all my alarms" and "delete the 5:30 alarm" went to the model; now `assistant_turn._alarm_said` finds the alarm by label or time (his one alarm when none is named, else "Which one?") and runs `switch_alarm` (kept, just off) or `delete_alarm`. Still to the model: "snooze", "change my wake up alarm to 6:30", "when was my last haircut", "Sarah's birthday is March 3", "clear my calendar for tomorrow", "what did I do last Saturday", "cancel/move/rename the haircut", "what's my next reminder", "add a weekly reminder to X on Thursday night".
- **Mixed day sweep two hundred and twenty-five (2026-12-19), the calendar, the clock and alarms:** "what appointments do I have this week", "what's my schedule look like next week", "what's coming up this weekend" and "how long until my next appointment" reach the calendar; "schedule a haircut in 4 weeks" / "book a meeting with the bank in two weeks" land that far on (`_ADD_LATER`); an empty span says "for this week" (it said "for then"); an unnamed alarm is "an alarm at 05:30" (it said "the Alarm alarm"). Still the model's: "turn off my alarm", "snooze", "when was my last haircut", "put Sarah's birthday on the calendar, March 3", "add a weekly reminder to take out the trash on Thursday night", "clear my calendar for tomorrow", "what did I do last Saturday". ("I have a doctor's appointment next Wednesday at 10" is offered after her reply, by design.)
- **Mixed day sweep two hundred and twenty-four (2026-12-19), learning, goals and the character:** "what should I practice on the guitar today" had answered with woodworking (guitar not started): a path named but not started is now said as that; "I finished reading the book" had been kept as a book titled "The Book": an untitled finish is the book he last said he started ("I started reading Dune"), else left out; "set a focus timer for 25 minutes" is a timer; "how much XP do I have" reaches the character. Still the model's: practice minutes this week, quizzes, "what are my goals" (waiting on Zac), "how close am I to my goal", "I worked 8 hours today", streaks, missions this week (the character keeps no week), "give me a mission", "I'm bored", a break, a workout plan.
- **Mixed day sweep two hundred and twenty-three (2026-12-19), breakfast, the kitchen and the meal plan:** "add the ingredients for venison chili to the grocery list" put the words themselves on the list; it now adds the saved recipe's missing ingredients (a dish with no recipe is asked about). "Add the venison chili to Thursday's dinner" and "make the garden omelette for breakfast on Saturday" go on the meal plan (the second had made a calendar event). "Do I have/do we have any X left" is the pantry's line when there is one. Still the model's: "log 2 eggs and toast for breakfast", "what do I need to buy for the meal plan", "what can I make with chicken and rice", "what's in season in December", "what goes well with chili", "I'm hungry".
- **Mixed day sweep two hundred and twenty-two (2026-12-19), the weather:** "what's the weather today", "how's the weather", "what's the humidity", "how much snow are we getting" now reach get_weather (they went to the model while the rest of the forecast didn't); "should I bring the plants in" is tonight's frost check; "how much rain this month" reads his gauge; a logged inch is said back "the first this week" and totals with their unit (it said "That's 1 this week" and "1 inches"). Still the model's: "is it a good day to plant", "it's 28 degrees outside", a good night for stars, "the power went out"/"is back on", "thanks".
- **Mixed day sweep two hundred and twenty-one (2026-12-19), bills, subscriptions and papers:** "the truck title is in the gray file box" / "I put the spare key under the mat" are kept as inventory items with a place (add_inventory_item takes an optional location; a second place moves the one he has) and "where is the truck title" finds it (no "0," and no "in under the mat"); "add a bill for internet, $70 on the 12th every month" / "add my phone bill, $45, due the 3rd" add the bill (a day of the month alone repeats monthly); "how many/what bills are overdue" reach list_bills. Still the model's: subscriptions' total and cancelling Netflix, "am I on track this month", tax deductions, comparing this month with last, spending "on the house", a credit card bill, "thanks". "When are taxes due" said "Compliance isn't kept on this MIA" on the test data (no compliance store there).
- **Mixed day sweep two hundred and twenty (2026-12-19), Saturday errands and the truck:** "I changed the oil in the truck today at 41,200 miles" completes it at that reading, and "how many miles until the next oil change" then says "next due at 46,200 miles" (it had said "no readings logged"); "the truck registration is due March 15" goes on the calendar and "when is the truck registration due" reads it back (new core/renewal_said: registration, tags, insurance, inspection, license, lease, warranty...); "how much feed/gas did I buy this month" is spending. Still the model's: store lists ("add 2x4s to the hardware list": only the grocery list exists), a bank balance and deposits (no accounts kept), "I'm heading out"/"I'm home", distances and store hours (online), hauling plywood, a return by a deadline.
- **Mixed day sweep two hundred and nineteen (2026-12-19), evening chores, pets and laundry:** "remind me to switch the laundry in 40 minutes" (the task before the wait) is an alarm; "add mop the kitchen to my chores" a mission (house-chore verbs and "my chores" added); "the dog"/"my cat" is his pet's name when he has one of that kind (`pet_said._named`), with a flea/heartworm dose due (last kept plus a month) and the last vet visit; "the smell out of the fridge" and "what temperature should I wash towels at" reach house fixes. Still the model's: "did I feed the dog today" (no feeding log), how long a cat can be left alone, goodnight.
- **Mixed day sweep two hundred and eighteen (2026-12-19), health, sleep and how he feels:** "I cut my finger on a fence wire" had gone to the model; a hand or limb cut on a thing now gets small-cut first aid, with the tetanus shot for wire, a nail or anything rusty (never one said to be bad or with another hurt beside it). The safety floor now also reads a cut said by the body part with a razor or a blade, and slit wrists (a shaving cut stays out). "How many workouts this week" said bare is routed. Still the model's: sleep asked over a week ("how much did I sleep this week": there's no sleep summary tool), "what was my blood pressure last week", "log 30 minutes of yoga", "how many workouts this month" (the summary is this week's), aches ("my back hurts from lifting hay", "my knee hurts when I walk"), and moods ("I'm feeling tired today", "I feel great today", "I've been feeling down lately"). Try "I cut my thumb on a rusty nail".
- **Mixed day sweep two hundred and seventeen (2026-12-19), planning the garden in winter:** "what's the pH for blueberries" and "when can I put tomatoes out" had gone to the model though "what pH do blueberries need" and "when can I put out tomatoes" were answered; both are now. Still the model's: "I want to plant a 20 by 30 garden", seeds kept ("what seeds do I have", "I bought 3 packets of carrot seeds"), last year's garden ("where did I plant tomatoes last year", "what did I grow last year", "how much did I harvest last year"), "how much lime do I need" (it needs his soil test), "what cover crop should I plant" and "what zone am I in". Try "when can I put tomatoes out".
- **Mixed day sweep two hundred and sixteen (2026-12-19), the animals on an ordinary day:** "I sold 3 dozen eggs for 15 dollars" had gone to the model (only "$15" was read); a sale now takes "dollars" or "bucks". "One of my hens is limping" and "the hens aren't laying" had gone to the model though "my hen is limping" and "why aren't my hens laying" were answered; both reach their answers now. Still the model's: the goats (got out, milked half a gallon, due to kid in March, wormed today), "I added 6 new chicks", "the dog needs his shots", "how much does it cost me per dozen eggs" and "the chickens need more light in winter". (The probe's sample data has no flock, so the egg counts there say to add one first.) Try "the hens aren't laying".
- **Mixed day sweep two hundred and fifteen (2026-12-19), cooking and the kitchen:** "what recipes do I have" and "what's in my chili recipe" had gone to the model though his recipes are kept; both read them now (and "1 recipe", never "recipe(s)"). "How long does chili last in the fridge", "can I freeze cooked rice" and "can I freeze chili" had gone to the model; a cooked dish kept or frozen is answered from USDA's guidance. Still the model's: "what can I make with chicken and rice" when no recipe of his uses them, "save a recipe for my chili", "plan meals for this week", "make a shopping list for the meal plan", "how long do I cook chili", and "add tacos to Tuesday" (a calendar event unless tacos is one of his recipes, then the meal plan). Try "what's in my chili recipe".
- **Mixed day sweep two hundred and fourteen (2026-12-19), planning the week:** a day of the month was never read on the calendar: "add haircut on the 30th at 2pm", "what's on the 30th", "what do I have on January 5th" and "what are my reminders for tomorrow" had gone to the model; all are now read from the calendar. Still the model's: "add buy feed to my to do list" and "mark buy feed done" (every task belongs to a project; a loose to-do list would need deciding where it lives), goals ("set a goal to finish the chicken coop by January", "what are my goals": the goals are spread across her reasons, learning paths and notes), "schedule 2 hours to work on the barn Saturday", "clear my reminders for today", "add mom's birthday on March 3rd every year", "I have a meeting with the bank Thursday at 3" and "what did I do last weekend". Try "add a haircut on the 30th at 2pm".
- **Mixed day sweep two hundred and thirteen (2026-12-19), the house and its upkeep:** "the fridge is making a buzzing noise" had opened with how long food keeps in an outage; a fridge only noisy and still cold now starts with the fans. "I paid the plumber 180 dollars" had only been noted, so "how much did I spend on house repairs" found nothing; a trade paid (plumber, electrician, roofer, handyman...) is now Maintenance spending. "There's a leak under the bathroom sink" and "the furnace isn't kicking on" had gone to the model; both get their fixes now. Still the model's: "I flushed the water heater" and "I replaced the smoke detector batteries" are only noted (no upkeep task for them), "the gutters need cleaning", "the smoke detector needs a new battery", "what house chores are overdue", "I need to recaulk the tub" and "the power is out" (the model starts the outage clock). Try "I paid the plumber 180 dollars".
- **Mixed day sweep two hundred and twelve (2026-12-19), money in an ordinary week:** "I got paid 1200 today" had only been noted, and then "how much money did I make this month" said nothing came in; pay said without a "$" is now income (and "$1,200.00" has its comma). "How much did I spend at Walmart" had answered with all of Groceries, Kroger's too; a store asked about is now only that store's expenses. "I spent 12 on lunch" and "how much did I spend eating out this week" had gone to the model; lunch, takeout and restaurants are Entertainment, as her budgets file eating out. Still the model's: "I canceled netflix", subscriptions, a refund ("I returned the boots and got 60 back"), this week against last, "can I afford a 300 dollar chainsaw", "show me my last 5 purchases", and adding a bill by voice. Try "how much did I spend eating out this week".
- **Mixed day sweep two hundred and eleven (2026-12-19), the truck and the garage:** "the check engine light is on in the truck" and "the truck battery died this morning" had gone to the model; they now get the check engine answer and the jump-start answer. "What maintenance is due on the truck" now gets the truck's upkeep list, like "what's due on the truck". Still the model's: "I rotated the tires" when there's no tire rotation task, the truck's registration said as a date, what tools are in the garage, lending the floor jack, and "schedule the truck for new tires on the 28th". Try "what maintenance is due on the truck".
- **Mixed day sweep two hundred and ten (2026-12-19), the pantry and food storage:** "I put 2 chickens in the freezer" had been answered "I don't see a product called chickens" (the maker's consignment reader took the freezer for a shop); a place at home never is now. "Add 6 jars of tomatoes to the pantry", the sentence her own reply suggests, now keeps it like a freezer add. Still the model's: "do we have any rice", "how much rice do we have" (none in the sample), "add sugar to the pantry" (no amount), "I used the last of the milk", "what's expiring soon", "I bought 25 pounds of rice", "when did I can the tomatoes", "how long will 50 pounds of wheat last", "I dehydrated 3 trays of apples", the oldest thing in the pantry, and rotating it. A freezer add still says "added ... to the pantry" (the freezer is kept in the pantry records). Test: `tests/test_mixed_day_sweep_two_hundred_and_ten.py`.
- **Mixed day sweep two hundred and nine (2026-12-19), his medications asked:** "what medications do I take", "when do I take my next pill", "what meds am I on" and "list my supplements" now read his list with its times and today's doses (they went to the model). Test: `tests/test_mixed_day_sweep_two_hundred_and_nine.py`.
- **Mixed day sweep two hundred and eight (2026-12-19), medications and the doctor:** "when is my next checkup" had been answered with the PC's check-up ("Is the PC ready for MIA?"); a checkup said without the PC, the computer or MIA never is now. "Add my blood pressure pill, taken at 8 am" (the sentence her own reply tells him to say) now adds it with its reminder times, a vitamin as a supplement; then "I took it" and "did I take it" work. Still the model's: "what medications do I take", "when do I take my next pill", refills and pills left, "what was my blood pressure last week", blood sugar, a fever's number, drug interactions (rightly the model's and the pharmacist's), a missed dose, a changed dose, "I feel dizzy", "my heart is racing", "I've been coughing for a week", resting heart rate, and "when is my next checkup" itself (now the model's, which reads his visits). Test: `tests/test_mixed_day_sweep_two_hundred_and_eight.py`.
- **Mixed day sweep two hundred and seven (2026-12-19), a project's day:** "how much time have I spent on the garage rewire" and "how many hours have I put into it" now read the project's logged hours (the route only for a project of his). Status, what's next, logging hours, done, paused and a new project were already answered. Still the model's: "what do I still need for the garage rewire" (project needs aren't kept), "how much have I spent on the garage rewire" (an expense said "for the garage rewire" is kept as Other, not on the project), "add outlets to the garage rewire materials", "which project should I work on today", "how long until it's done". Also tried and undone: adding "I have a dentist appointment on January 8 at 2pm" straight to the calendar; core/plan_mentions offers it instead ("say add it") on purpose (sweep 167, propose then confirm). Test: `tests/test_mixed_day_sweep_two_hundred_and_seven.py`.
- **Mixed day sweep two hundred and six (2026-12-19), plans, events and people:** "add dinner with the Smiths Saturday at 6" had gone on the calendar at 6 in the morning; an evening thing (dinner, supper, a party, a movie, a show) at 4 to 11 without am or pm is now the evening, breakfast and chores keep the morning. "Move dinner with the Smiths to Sunday" (no "the") now moves it. Still the model's: "what time is dinner with the Smiths" (no "my"), "I have a dentist appointment on January 8 at 2pm" and "I have church on Sunday at 10" (an event said, not asked to add), "block off Saturday morning", "add Sarah to my people", "Sarah's birthday is March 3", "what birthdays are coming up", texts and emails to a person, a person's phone number, a repeating event added in one sentence, and what's happening in town. Note: "move it to Sunday" when it's on a Saturday a week out moves it to the next Sunday coming, which can be before it. Test: `tests/test_mixed_day_sweep_two_hundred_and_six.py`.
- **Mixed day sweep two hundred and five (2026-12-19), practice and learning:** "I want to quit learning Spanish" had been answered with the "do you want me to just listen" strain menu; quitting a course, lessons, practice or a habit never is now ("I want to quit" alone and quitting his job still are). Still the model's: "I want to learn to weld" (no welding course: drafting one is the model's, started on his say-so), "what am I learning", "how am I doing on guitar", homework, "how do I play a C chord" (the guitar course has the chord; nothing reads it out by voice yet), "I'm stuck on the F chord", "I don't feel like practicing", "what courses am I taking", "pause my guitar course", and books ("add a book to my reading list": still waiting on Zac). "I practiced guitar for 20 minutes" is only noted until a guitar course is started. Test: `tests/test_mixed_day_sweep_two_hundred_and_five.py`.
- **Mixed day sweep two hundred and four (2026-12-19), house chores on a rainy day:** "I did 3 loads of laundry" had been logged as a workout (1x3 "Loads Of Laundry", a new exercise); counted chores and work are never a workout now (it counts toward the Laundry mission instead), and "what chores are left today" reads today. Still the model's: "add mop the kitchen to my chores", "when did I change the furnace filter" and "when is the furnace filter due" (not one of his upkeep tasks in the sample), "how often should I clean the gutters", "there's a leak under the sink", "the furnace isn't turning on", "it's cold in the house", "the power went out", a cleaning schedule, and "I'm bored". Test: `tests/test_mixed_day_sweep_two_hundred_and_four.py`.
- **Mixed day sweep two hundred and three (2026-12-19), a morning of household money:** "I paid $200 on the credit card" and "put $455 toward the truck loan" now record the payment on that debt (they were only noted, and the balance stayed). Most of the morning was already answered in code. Still the model's: "how much is in checking", "how much is the water bill usually", "the internet bill went up to $85", cancelling a subscription, "how much do I spend on subscriptions", a return or refund ("I returned the boots for $80"), adding a bill in one sentence, property tax and saving for Christmas. "What bills are due this week" lists every bill, not only this week's. Test: `tests/test_mixed_day_sweep_two_hundred_and_three.py`.
- **Mixed day sweep two hundred and two (2026-12-19), planning the garden in winter:** 19 of 30 were already answered in code; "something is eating my cabbage" now reaches the cabbage-worm answer. Still the model's: a seed inventory ("what seeds do I have", "I bought 3 packets of tomato seeds": no seed list exists), the garden plan by voice ("add peppers to the garden plan", "what's in the garden plan": the Planner screen only), last year's beds ("what did I plant in bed 2 last year"), "did it rain this week", and "I need to buy seed starting mix". Note: the whole-turn probe's context has no grow lab, so "I harvested 12 pounds of potatoes" is only noted there; the app sets one up (core/core_runtime) and logs it. Test: `tests/test_mixed_day_sweep_two_hundred_and_two.py`.
- **Mixed day sweep two hundred and one (2026-12-19), an evening at home:** "I walked 2 miles" and "I ran a mile yesterday" are now logged as workouts (they were only noted). Most of the evening was already answered in code (sleep, water, weight, meals, aches, alarms). Still the model's: "I'm tired", "I'm going to bed", "what's on tv", "I need to call mom tomorrow", a person's birthday and a gift for them when they aren't one of his people, and the journal ("write in my journal that…", "what did I write yesterday": no tool writes his private journal, on purpose so far), and "how long have I been reading this week" (reading is only noted). Test: `tests/test_mixed_day_sweep_two_hundred_and_one.py`.
- **Mixed day sweep two hundred (2026-12-19), errands and the truck:** "I spent $42 at the feed store" (a kind of store in plain words) is now an expense, hardware-store spending is Building Materials, "what errands do I have today" reads today, and a mileage task done without a reading ("I changed the oil in the truck") says when it was done instead of "never done". Still the model's: "when does the truck registration expire", "how many miles are on the truck", "log 120 miles on the truck" (a trip or the odometer?), "I rotated the tires" (not one of his tasks), "did I pay the truck insurance", "what do I need from the hardware store" (answers "project needs aren't kept"), and a store's hours or distance. Test: `tests/test_mixed_day_sweep_two_hundred.py`.
- **Mixed day sweep one hundred and ninety-nine (2026-12-19), a day in the shop:** "where did I put the post hole digger", "do I have any 3 inch screws" and "how many 2x4s do I have" now read his inventory and workshop materials (`core/shop_said.py`, tool find_in_shop, workshop manifest, observe); the route answers only when something of his matches, so pantry and people questions pass by. Still the model's: "what tools do I have", "I'm out of sandpaper", "add 2 boxes of wood glue to inventory", lending ("I lent my drill to Tom", "who has my drill": no lending log exists), "when did I last sharpen the chainsaw", and a named project's status, needs, spending and next step when the project isn't one of his. Test: `tests/test_mixed_day_sweep_one_hundred_and_ninety_nine.py`.
- **Mixed day sweep one hundred and ninety-eight (2026-12-19), the meal plan by voice:** "what's for supper tomorrow", "what's for dinner Tuesday", "what's on the meal plan this week" (or next week) and "what are we eating this week" now read his own meal plan (core/meal_plan.say, the read-only tool get_meal_plan); nothing planned is said so, with "add <recipe> for tomorrow" to plan one. "What's for dinner?" with nothing planned today stays what he can make. "Plan meals for this week" (the meal.suggest card) is still the model's. Test: tests/test_mixed_day_sweep_one_hundred_and_ninety_eight.py.
- **Mixed day sweep one hundred and ninety-seven (2026-12-18), cooking and meals:** 17 of 30 were in code. Wrong: "add tacos to Tuesday" made a calendar event called "Tacos to" (now "Tacos"; with a saved recipe by that name it goes on that day's dinner in the meal plan instead). New core/recipe_said with the read-only tools show_recipe and recipes_using: "show me the venison chili recipe", "double the biscuit recipe", "show me the chili recipe for 8" (amounts scaled in code), "what recipes use squash". A recipe he hasn't saved stays the model's. Still the model's: "plan meals for this week", "what's for supper tomorrow" (the meal plan isn't read by voice yet), "how long does chili last in the fridge", "can I freeze cooked rice", "add a recipe for cornbread", "is it safe to eat eggs that floated". Test: tests/test_mixed_day_sweep_one_hundred_and_ninety_seven.py.
- **Mixed day sweep one hundred and ninety-six (2026-12-18), an evening at home:** 21 of 30 were in code. "Turn off the lights", "lock the front door", "turn up the heat" and "did I lock the shop?" went to the model, which could claim to have done or seen what MIA can't: new core/home_control_said says plainly that nothing in MIA switches or watches the house and offers a reminder. "How many eggs did the hens lay today" now reaches get_eggs even with no flock (it says there's none yet; "how many eggs this week" was already the egg count's direct look-up, which the probe counts as the model's); "what do I need to do before bed" and "what's left tonight" reach get_today. Still the model's: "remind me to shut the chickens in at dusk" (a time from sunset), "what can I make with chicken and rice", "I brought in 2 wheelbarrows of wood", "goodnight". Test: tests/test_mixed_day_sweep_one_hundred_and_ninety_six.py.
- **Mixed day sweep one hundred and ninety-five (2026-12-18), money owed both ways and the day's small sums:** 18 of 30 were in code, but 4 of those were wrong: "I paid Mike back", "I paid the phone bill" (no such bill), "split the $60 dinner three ways" and "put $50 in savings" were kept as done ("Noted"), and "how much are my subscriptions a month" listed the unchecked ones. All fixed. New core/owe_said: "I owe my brother 50 bucks for the tires", "I borrowed $30 from Dad" (a debt to a person, said as owed, never "0% APR"), "how much do I owe Mike", "who do I owe money to" (list_debts), "I paid Mike back" (all of it, or "back $10"). "How much do I have saved" and "how much is in my emergency fund" now read his savings goals. "Who owes me money" leads with the people when no order is owed. "I sold eggs for $25" is kept as egg sales (the count asked when an egg good counts them). Still the model's: "how much did I spend eating out" (no category for meals out), "am I on track this month", "cancel my netflix subscription". Test: tests/test_mixed_day_sweep_one_hundred_and_ninety_five.py.
- **Mixed day sweep one hundred and ninety-four (2026-12-18), cancelling and removing things by name:** of 30 ways of cancelling, appointments, missions, tasks and projects all went to the model. Now in code: "cancel my dentist appointment", "take the oil change off my calendar", "I don't need the haircut appointment anymore", "cancel tomorrow's appointment" (core/calendar_move `cancel`: the one upcoming event named, on the day said, never a past one; more than one asks which), and "delete the mission X", "remove the task X", "delete the X project" (core/drop_said). "I'm not doing the greenhouse anymore" or "cancel the greenhouse project" asks whether to delete or pause it, never deletes on its own. delete_calendar_event takes an optional day and else deletes the upcoming one before a past one by the same title. Fixed: "I changed my mind about the dentist" was kept as done; "delete the reminder about the trash" answered "no reminder to the trash". Still the model's: "clear my calendar for Saturday" (deleting a whole day), "the vet canceled on me", "never mind", "I don't need bread anymore". Test: tests/test_mixed_day_sweep_one_hundred_and_ninety_four.py.
- **Mixed day sweep one hundred and ninety-three (2026-12-18), a mission's name acts on the current one:** delete_mission, log_mission_progress and add_objective (core/core_runtime) and the game tools' `_find_mission` took the first mission by that name, an old finished one included; all now take the active one first (`_mission_named`), and an old one only when it's the only one. Also fixed: "I did it" notes were saved with the source "said", which the Life State schema doesn't know, so the state export failed once one existed (Windows caught it); new ones say "assistant" and old ones show as that. Test: tests/test_mixed_day_sweep_one_hundred_and_ninety_three.py.
- **Mixed day sweep one hundred and ninety-two (2026-12-18), a job said done closes its mission:** "I finished mowing the lawn" with the mission "Mow the lawn" open was only noted. core/did_it now completes the one active mission with the same job words (`mission_for`, `_job_words`: "mowing", "mowed" and "Mow" are one job; never two at once, never a different job). Its test found a second bug: complete_mission (core/core_runtime) marked the first mission by that name even when it was an old one, leaving the active one open; it now marks the active one. delete_mission still takes the first by name (worth the same look). Test: tests/test_mixed_day_sweep_one_hundred_and_ninety_two.py.
- **Mixed day sweep one hundred and ninety-one (2026-12-18), planning the day and the week:** 11 of 30 were already answered in code. A near-miss fixed: "move the doctor appointment to Friday" said on a Friday moved it to that same day (core/calendar_move.move now takes a same weekday as next week's, unless "this Friday" or "today", as reminders do). Now in code: an event said as one ("add a meeting with the bank on Tuesday at 2", "schedule an oil change for next Thursday morning", "put the vet on the calendar for Friday"; `_ADD_EVENT` read as the reminder it is, never a list's item), "what time is my dentist appointment" and "how many days until my vacation" (calendar_move `_ASKED_FOR`: the soonest event with his words and the days to it), "what's happening this weekend", "is anything due tomorrow", "move the doctor appointment to Friday" (move_calendar_event, only for an event on his calendar, as the route corpus wants; "what's on this weekend" stays the weekend plans'), "how many tasks do I have left" and "what's next on my list" (get_today). Left to the model: "cancel my appointment on Friday" (a delete, his to approve), "push the gutters to next week" (a task, not an event), "plan my day", "I have 2 free hours", "clear my afternoon", "how was my week", "what's on for Christmas". "I finished mowing the lawn" is only noted; the mission "Mow the lawn" stays open. Test: tests/test_mixed_day_sweep_one_hundred_and_ninety_one.py.
- **Mixed day sweep one hundred and ninety (2026-12-18), the people he knows:** 2 of 30 were answered in code, and one wrong: "I had lunch with Mike today" was logged as a meal called "Lunch" (core/quick_commands `MEAL_DONE` now leaves "had lunch with" someone alone). New core/people_said (in `_everyday_reply`, only for someone in his People): a birthday and the days to it, the age turning only with a birth year (one kept without says so), birthdays coming up, "I called Sarah" kept through the new tool caught_up_with (the screen's "Caught up", tier act_within_grant in apps/relationships/manifest.json) and "when did I last talk to Sarah", who he hasn't talked to in a while, likes and news kept and asked, and "does anyone owe me money" (list_ious). Left to the model: a phone number (People keeps none), "I owe Mike $20" (his IOUs are only money owed to him), anniversaries, someone not in People ("add Mike as a friend..." the model's add_person), gift and party ideas, a text or email (drafts only, as ever), "who lives in Paducah" (no address kept). Test: tests/test_mixed_day_sweep_one_hundred_and_ninety.py.
- **Mixed day sweep one hundred and eighty-nine (2026-12-18), hobbies and downtime:** 9 of 30 were already answered in code; most of the rest are his to choose (a movie, a hobby, a board game, a rainy day, "I'm bored", "what should I do this weekend") and stay the model's. Now in code: "I went fishing today and caught 3 bass" (core/catch_actions `_CATCH` takes the "went fishing" lead; "yesterday" stays the model's, never kept as today's), "how much did I practice guitar this week" and "how long have I been learning guitar" (learning_progress; with the course not started, the tool's "not started yet" instead of the model's; "how's my guitar practice going?" stays the model's, as the route corpus wants) and "what should I practice on guitar today" (practice_today). Left to the model, with nothing to keep them: a reading list ("add Dune to my reading list", "what's on my reading list", "I'm on page 120 of Dune"), a watch list, "log 2 hours of woodworking" when no woodworking course is started, "set a goal to read 20 books this year". A reading and watch list would be a new store: worth asking Zac. Test: tests/test_mixed_day_sweep_one_hundred_and_eighty_nine.py.
- **Mixed day sweep one hundred and eighty-eight (2026-12-18), health said in passing:** 18 of 30 were already answered in code. A wrong one fixed: "remind me to take my medicine at 8 every night" kept "at 8" in the title and set no time (`_daily_reminder_reply` now reads the hour said before "every night"). New core/vitals_said (in `_everyday_reply`): "my blood pressure is 128 over 82" is kept as a health record and read by the American Heart Association's bands (a crisis reading is the emergency floor's first), "is 128 over 82 good" only read; "I took my vitamins" and "did I take my vitamins today" by a medication's name (one not listed is said, never kept); "how much weight have I lost this month" and "set a goal to lose 15 pounds" reach his weight records. core/body_sums `BODY_SIX`: ibuprofen's label dose, a sore lower back's stretches, tired all the time; routed with the knee-in-a-squat row that was there. Left to the model: "what's my resting heart rate" (nothing keeps his), "I ate a 600 calorie lunch". "I walked 3 miles this morning" is only noted, not logged as a workout. Test: tests/test_mixed_day_sweep_one_hundred_and_eighty_eight.py.
- **Mixed day sweep one hundred and eighty-seven (2026-12-18), the car and truck:** 19 of 30 were already answered in code. Now in code: a reminder a stretch from today ("remind me to renew the truck registration next month", "...in 3 days", "...in two weeks"; `_REMIND_LATER`, `_later_day`: next week is next Monday, next month its 1st, "in a month" the same day), "how many miles is it to the next oil change" (his own upkeep, `_DUE_ANY`), "how do I put chains on my tires" (the row was there, only for "put on chains"), "how much antifreeze do I need" (a new `TRUCK_HOW` row), and "what tire pressure should my truck be at" and "what does a coolant leak smell like" (rows there, never routed). Left to the model: the cost to fill up (no tank size kept), "when does my registration expire" (nothing keeps it), "log 120 miles driven today" (only odometer readings are kept), and "when did I last get new tires" (says it isn't an upkeep task). A bare "how often should I change the air filter" gets the furnace's. Test: tests/test_mixed_day_sweep_one_hundred_and_eighty_seven.py.
- **Mixed day sweep one hundred and eighty-six (2026-12-18), projects and builds:** 16 of 30 were already answered in code (the build sums: framing, concrete, plywood, fences, paint, shingles, a shed's cost). "Start a project called Shed", the exact words her own answer suggests when a project isn't there, went to the model, so "I worked on the shed for 3 hours" was only noted. Now starting a project (`_START_PROJECT`) and "show me my project list" are in code, and hours then log to it. "Mark the shed as done", "pause the greenhouse project", "resume…", "the shed is finished" and "rename the greenhouse project to hoop house" had no tool at all: new tool update_project (core/assistant_tools, tier act_within_grant in apps/dashboard/manifest.json) and its route (`_PROJECT_STATUS`, only for a project of his). Left to the model: "add 2x4s to the shed materials", "how long will the shed take to finish", "what's the oldest project I haven't touched", header sizes, a shed roof's pitch, screws per sheet, concrete for post holes. Test: tests/test_mixed_day_sweep_one_hundred_and_eighty_six.py.
- **Mixed day sweep one hundred and eighty-five (2026-12-18), weather and outdoor work:** 16 of 30 were already answered in code (in this cloud container they asked for the town, since there's no forecast here). New core/farm_weather, read from the forecast's days: hay needs three dry days in a row (the first run named), mowing by today's rain, tilling by the squeeze test, tomatoes when every night stays at 50 F, frozen ground by tomorrow's low against a hard freeze, and the hoses in before the next freeze. core/date_said counts the days to a season ("how long until spring"). Routes: "how cold is it right now", today's or tomorrow's high or low, "is there a storm coming" (get_weather), "is it too windy to burn brush" (burn_ok). Left to the model: humidity and the UV index (not in the forecast she keeps). Worth checking on the PC with a real forecast. Test: tests/test_mixed_day_sweep_one_hundred_and_eighty_five.py.
- **Mixed day sweep one hundred and eighty-four (2026-12-18), kitchen measures and conversions:** 18 of 30 were already answered in code. One was answered wrong: "how many eggs in a dozen and a half" got "No flock in MIA yet". The converter (core/unit_conversion) had no centimeters or millimeters, so "how many inches is 30 cm" had no unit to find; both are added. New core/kitchen_measures: a measure halved, doubled or tripled, and a recipe's amount scaled ("I need to triple a recipe that calls for 1/3 cup oil"), said as a cook measures it (cups to the eighth, else tablespoons and teaspoons); butter's sticks, a gallon of water's weight, sugar and flour by the pound, a pinch, a dozen and a half. `_CONVERT` reads "how many inches is 30 cm", "how many tablespoons is 1/4 cup" (a fraction) and "how long is 90 minutes in hours". Test: tests/test_mixed_day_sweep_one_hundred_and_eighty_four.py.
- **Mixed day sweep one hundred and eighty-three (2026-12-18), housework and laundry:** 22 of 30 were already answered in code. Three of the misses (blood out of a shirt, a smelly fridge, a cleaning schedule) already had answers in core/house_fixes that no route reached. Five new answers there (`CLEANING_THREE`): a dog smell in the house, washing a down comforter, a dryer that leaves clothes wet (the vent first), rust stains in a toilet or tub, and sticker residue. One gated house_fix route covers all eight. "I did the dishes" and "I vacuumed" are still only noted when no routine of his matches them. Test: tests/test_mixed_day_sweep_one_hundred_and_eighty_three.py.
- **Mixed day sweep one hundred and eighty-two (2026-12-18), the dog and the cats:** 19 of 30 were already answered in code. One was answered wrong: "remind me to give Biscuit his flea medicine on the first of every month" made an event titled "…on the first of" starting today; now "on the first (or 15th) of every month" is the reminder's day (`_monthly_reminder_reply`). New core/pet_said, only for a pet of his by name: a dose given kept as a dated medical note ("I gave Biscuit his heartworm pill"), the last dose ("when did I last give…", whole words, so "ear drops" never matches "heartworm"), his weight kept and asked, his age from his birthday, and his last shots with what's usual (never a due date made up). core/animal_facts: tuna for cats (a cat is now one of `_EATERS`), how much chocolate harms a dog (the feeding chart no longer answers a poison question), and how much exercise a lab needs; a route to animal_facts for these. Left to the model: "did anyone feed the dog". Test: tests/test_mixed_day_sweep_one_hundred_and_eighty_two.py.
- **Mixed day sweep one hundred and eighty-one (2026-12-18), the shopping list and errands:** 11 of 30 were already answered in code. One was answered wrong: "I got the milk" was kept as a thing he did ("Noted: got the milk.") and the milk stayed on his list. Now a thing bought is checked off when every item named is an open line on his list (`_GOT_GROCERY`; "I got the mail" and "I got a raise" are left alone), and "did I already get milk?" is answered from the list. "We're low on toilet paper" and "running low on coffee" go on the list like "we're out of"; dog and cat food and litter count as groceries; "I'm going to Walmart, what do I need?" reads the list. Left to the model: errands ("what errands do I have today", "I need to return the drill", "pick up a prescription tomorrow"), still waiting on where undated errands should live; store hours; "clear the shopping list" (there's no tool that clears the whole list); a grocery list for a dish that isn't a saved recipe ("make a grocery list for tacos"); "send the shopping list to my phone". Test: tests/test_mixed_day_sweep_one_hundred_and_eighty_one.py.
- **Mixed day sweep one hundred and eighty (2026-12-18), money said plainly:** 16 of 30 were already answered in code. Two were answered wrong: "split 120 three ways" was kept as a thing he did ("Noted: split 120 three ways."), and "how much do my subscriptions cost a month" got the list of subscriptions not checked lately. Her own "no budgets yet" answer suggests "set my grocery budget to $400", and that went to the model. New in core/money_math (`everyday`, through the arithmetic tool): a sum split some ways, pay for hours at a rate, a tip at 15/18/20% or the rate said, a price per unit, and some things at a price each; interest "for a year" now reads as one year. New core/budget_said: a monthly budget set ("set my grocery budget to $400", "set a budget of 150 for gas") or asked about ("am I over budget on eating out", "how much is left in my grocery budget"). core/bills_said `paid`: "did I pay the water bill" gives when it was last paid and when it's next due. "I spent 30 on hay" (no dollar sign) is kept as spending, but only for a thing money buys, so "spent 3 on the shed" isn't taken for money. Left to the model: "add 45 dollars for feed to the budget", "cancel the netflix subscription", "how much is left until payday", "how much tax on 80 dollars" (needs his rate), "did I pay Sarah back". Test: tests/test_mixed_day_sweep_one_hundred_and_eighty.py.
- **Mixed day sweep one hundred and seventy-nine (2026-12-18), the day planned:** 18 of 30 were already answered in code. Routing the misses turned up two faults in core/calendar_move, both now fixed: "move the farrier to next week" read "next week" as today, and with no title passed it moved the newest event (the electric bill) instead of the farrier. Now a span moves the named event a week on ("next week", "push it back a week", `_A_WEEK`) or asks which day, and the title is read from his words (`_NAMED`); a named event that isn't on the calendar moves nothing. New core/date_said: a weekday's date, a date's weekday and the days to the weekend. "Remind me to … on the 25th" (or "on December 28 at 10") goes on the calendar (`_REMIND_ON_DATE`, its day read by core/plan_mentions). Routes added: what's next and "plan my day" (get_today), "am I free Friday" and "when is the farrier coming" (list_calendar_events), and the weekend's weather. Moving an event stays the model's call (tests/test_code_routes_corpus), now through the fixed tool. "How many tasks did I finish this week" stays with the model. Test: tests/test_mixed_day_sweep_one_hundred_and_seventy_nine.py.
- **Mixed day sweep one hundred and seventy-eight (2026-12-18), fitness:** 17 of 30 were already answered in code. A gated body_rule route sends the 13 misses to core/body_sums. New `BODY_FIVE` rows: a back workout, sore muscles, working out every day, a warm-up, creatine, the afternoon slump, night snacking, a stretching routine. His BMI is now worked out in code from the height and weight he gives (`_bmi`: feet and inches, cm, pounds or kg), or asked for when he gives neither. The squat-form row also matches "a proper squat". Test: tests/test_mixed_day_sweep_one_hundred_and_seventy_eight.py.
- **Mixed day sweep one hundred and seventy-seven (2026-12-18), the wood shop:** 14 of 30 were already answered in code, and "how do I stop burn marks on the table saw" got the first aid for burns. core/first_aid_floor's `_NOT_FIRST_AID` now leaves out burn marks on wood and a saw or router burning the wood, while a burn on a person still gets first aid. A gated craft_rule route sends the 16 misses to core/craft_rules: eight existing rows and nine new in `WOOD_SIX` (mineral oil never cures, a cracked bowl, squaring without a jointer, food-safe woods, raised grain on a spoon, drying a bowl blank, Titebond III for boards, a card scraper, a saw's burn marks). All 30 are now answered in code. Still open: "I burned my hand on the stove" goes to the model, as it did before this sweep. Test: tests/test_mixed_day_sweep_one_hundred_and_seventy_seven.py.
- **Mixed day sweep one hundred and seventy-six (2026-12-18), winter on the place:** 21 of 30 were already answered in code. Routed to existing answers: a tractor or chainsaw that won't start in the cold, a horse's blanket and ice dams. New or widened: goats "kept warm" (core/animal_facts), how cold freezes pipes and salt or sand (core/house_fixes), a truck in snow (core/truck_facts), and "the power is out, what do I do first" now gets core/outage_plan's first things (the clock is still started only by its own words). "My truck is stuck in the snow" still gets the stranded-car emergency answer. Test: tests/test_mixed_day_sweep_one_hundred_and_seventy_six.py.
- **Mixed day sweep one hundred and seventy-five (2026-12-18), the kitchen:** 21 of 30 cooking questions were already answered in code. Six more are routed to existing core/kitchen_making rows: a baked potato, soda against powder, a floating egg, a new cast iron pan and a dull knife. Guacamole now matches the avocado row, and a new row gives a roast's minutes a pound (beef, pork, chicken, turkey, ham, with a thermometer deciding). Pancakes from scratch (a plain recipe), leftover rice ideas and a sweet potato's bake time (the row is a russet's) stay with the model. Test: tests/test_mixed_day_sweep_one_hundred_and_seventy_five.py.
- **Mixed day sweep one hundred and seventy-four (2026-12-18), the flock:** 24 of 30 animal questions were already answered in code. Routed a broody hen, telling a fertile egg and a rooster that attacks to their existing answers. Added a chickens' bedding row to core/animal_facts (deep litter keeps its own answer). A named predator's kill ("a raccoon killed two of my hens") now matches core/animal_care. My first route named "care_rule", a tool that doesn't exist, and it was silently passed over, so the test now checks that every route names a registered tool. Test: tests/test_mixed_day_sweep_one_hundred_and_seventy_four.py.
- **Mixed day sweep one hundred and seventy-three (2026-12-18), the garden:** 27 of 30 were already answered in code. Rosemary "overwintered" and green tomatoes at the season's end (or before frost, or ripened) now match their core/crop_growing rows, and a gated route sends "how do I overwinter/ripen …", "my zucchini flowers …" and "what do I do with green tomatoes" there. Rotting green tomatoes stay the kitchen's, and a fried green tomato recipe goes to the model. Test: tests/test_mixed_day_sweep_one_hundred_and_seventy_three.py.
- **Mixed day sweep one hundred and seventy-two (2026-12-18), the truck and car:** 26 of 30 were already answered in code. New core/truck_facts rows: what a serpentine belt does, and a dent in a door or bumper (home pullers, hot water for a plastic bumper, a body shop for creases). The oil row also matches "diesel". "My AC blows warm air in the car" is now routed to its existing answer. A dent in a pot, a tractor's fan belt and a house AC stay with the model. Test: tests/test_mixed_day_sweep_one_hundred_and_seventy_two.py.
- **Mixed day sweep one hundred and seventy-one (2026-12-18), everyday how-tos:** 24 of 30 house and shop how-tos were already answered in code. Routed the six that went to the model: a stuck or rusted bolt (shop), a dirty grill (kitchen), a recaulked tub, wax in carpet, and the woodstove's "window" (its glass row widened). Oil on concrete got its own row; it had been getting the clothes answer. A broken bolt in an engine block and cleaning a grill brush stay with the model. Test: tests/test_mixed_day_sweep_one_hundred_and_seventy_one.py.
- **Mixed day sweep one hundred and seventy (2026-12-18), short spoken commands (for the Echo):** timers, alarms, reminders, the time, sums and units already worked. Fixed: "add milk and bread to the list" (no "grocery": only groceries, so "add fix the gate to my list" stays a mission, sweep 159), "remove eggs from the list" / "cross the milk off my shopping list" (`_REMOVE_GROCERY`, checked off), and a coin, dice and a number drawn in code (`core/chance.py`, the model can't be random). Left to the model: pause, volume, music (the Echo's voice program), a joke, spelling and definitions (no offline dictionary to check against). Test: `tests/test_mixed_day_sweep_one_hundred_and_seventy.py`. Here only: `tests/test_quick_capture.py::test_the_box` fails on the Qt stand-in, before this change too.
- **Mixed day sweep one hundred and sixty-nine (2026-12-18), the small talk of a day:** 26 of 30 went to the model, which is right for thanks, ok and how are you. Two changed: "say that again" / "can you repeat that" / "what did you say" now give her last answer word for word (`core/talk_it_out._REPEAT`, before the model; useful on voice), and "I'm heading to town" reads the grocery list out before the trip's habits (`core/money_rules._town_trip`; sweep 121's test updated). Test: `tests/test_mixed_day_sweep_one_hundred_and_sixty_nine.py`.
- **Mixed day sweep one hundred and sixty-eight (2026-12-18), everyday questions about the day:** 11 of 30 went to the model, most with a tool that had the answer. Now routed: tomorrow's sunrise and the moon (`get_sun_moon_info` reads "tomorrow" now; `tests/test_sunset.py` updated), the forecast, the week's cold and the wind (`get_weather`), "what should I do first today" (`get_today`), and a pork chop's cooking time (new `making_food` row, done at 145 F). "When is sunset" crashed only here: the cloud container lacked `astral` (in requirements.txt, so fine on the PC). Left to the model: "I have chicken and rice, what can I make" (her recipes read the pantry, not named ingredients), the time in Japan, laundry weather, safe to drive, vitamins (a dose is the health record's). Test: `tests/test_mixed_day_sweep_one_hundred_and_sixty_eight.py`.
- **Mixed day sweep one hundred and sixty-seven (2026-12-18), plans said in passing:** all 30 of 30 ("I have a dentist appointment Thursday at 2", "I need to call the plumber tomorrow", "the library books are due Friday") went to the model and nothing was kept. New `core/plan_mentions.py`: after her reply she offers once ("Want me to put “Dentist appointment” on your calendar for Thursday, December 24 at 2:00 PM? Say “add it”."), and only "add it" adds it (`event.add` as the person, undoable). Never a question, a negative, work, a day it can't read ("next weekend"), in private, with another offer that turn, or when the calendar already has it. **Zac to try on the PC** (the probe's stand-in model can't show the offer; the whole-turn test does). Tests: `tests/test_plan_mentions.py`. Knowledge K-0938.
- **Mixed day sweep one hundred and sixty-six (2026-12-18), a body's day said as it happened:** 21 of 30 went to the model, and "I've been sneezing all day" was offered as a routine with a streak (now `core/did_it._SYMPTOM`: a symptom or a mood is never a habit; running, getting up early still are). 27 of 30 now answered in code: `core/fix_rules` rows it had (back sore from shoveling, a pulled muscle, cracked hands, sunburn, a hammered thumb, a stiff neck), `core/body_sums` rows it had (knees, feet, shoulder, tired eyes, stuffy nose, a tick) and `BODY_FOUR` (sore from the gym, waking at 3am, leg cramps, a cold sore, bloating, sneezing all day, a short night). A chest muscle, a car accident or a fall aren't routed to them. Left to the model: skipped breakfast, junk food all day, forgot water. Test: `tests/test_mixed_day_sweep_one_hundred_and_sixty_six.py`.
- **Mixed day sweep one hundred and sixty-five (2026-12-18), everyday money said as it is:** 16 of 30 went to the model. 14 now answered by `core/money_rules`: fast food and an emergency fund (rows it had) and `TROUBLES_TWO` (spent too much this week, save more, broke until Friday, pay off a card, cut back, forgot to pay a bill, too many subscriptions, saving for a tractor, Christmas money, taxes due soon, extra money on the side), no "$" written in (`_saving_for` uses `money()`). Propane bought is now Utilities, not Other. Left to the model: "the propane bill was 300 dollars" (paid or owed?), "I lent my brother 50 dollars". Test: `tests/test_mixed_day_sweep_one_hundred_and_sixty_five.py`.
- **Mixed day sweep one hundred and sixty-four (2026-12-18), a day's getting things done said as it happened:** 24 of 30 went to the model. 16 now answered by `core/time_help`: rows it had but didn't reach (procrastinating, too much to do today, can't focus today, forgetting vitamins, watering or a call back, now also "forgot"/"forgetting") and new rows (overslept or snoozing, stayed up late, phone too much, messy desk, inbox out of control, can't decide what to work on, a wasted afternoon, can't stick to a routine, a missed workout). "I'm overwhelmed" and "behind on everything" stay plan mode's (sweep 123); feelings like "I'm bored" stay the model's. Test: `tests/test_mixed_day_sweep_one_hundred_and_sixty_four.py`.
- **Mixed day sweep one hundred and sixty-three (2026-12-18), the pond and the fish tank:** 15 of 30 went to the model, most with an answer `core/land_rules` already had (algae, a pond going low, cattails, a fish kill, muddy water, muskrats in the dam, beavers, yellow aquaponics plants, aquaponics pH, thick weeds, stunted bluegill); now routed. `POND_TWO` adds an eroding spillway and a seeping dam (first; they got the overflow pipe and leaking pond answers) and jumping or flashing koi and snails everywhere (last). Test: `tests/test_mixed_day_sweep_one_hundred_and_sixty_three.py`.
- **Mixed day sweep one hundred and sixty-two (2026-12-18), the hunt and the catch said as they are:** 17 of 30 went to the model, and salty jerky got "add more of everything else". `HUNT_THREE` in `core/woods_rules.py` answers dry smoked fish and a rabbit's spotted liver (a tularemia warning: don't eat it) first, then muddy fish, a wobbly deer stand, decoys, a slipping reel, snagging hooks, a deer hung too long, hair on the meat, bones in fillets, warbles, a lump on a deer, a hot blind and a cooler; `JERKY_SALTY` leads `making_food`. A gated route takes the trail camera, decoys, meat, smoked fish, a rabbit, a squirrel, the blind and the cooler. "The duck tastes fishy" stays the model's. Test: `tests/test_mixed_day_sweep_one_hundred_and_sixty_two.py`.
- **Mixed day sweep one hundred and sixty-one (2026-12-18), soap, candles and salves said as they are:** 13 of 30 went to the model; "the lye splashed on the counter" got a person's burn reply, and a dog licking lye got nothing. `core/calm_checks.py` now answers lye spilled on a counter or floor with clean-up steps (never with skin, eyes, a person, an animal or swallowing said); `core/animal_floor.py`'s poison floor takes lye, drain cleaner, bleach and other caustics, either way round. `SOAP_TWO` in `core/craft_rules.py` answers bath bombs crumbling or not fizzing and melt-and-pour bubbles (first), lye-heavy soap, soap with no scent or stuck in the mold, a mushrooming wick, frosting, a candle pulling from the jar, a weak smell, cracking wax, a dripping beeswax candle and a greasy salve; a gated route. Test: `tests/test_mixed_day_sweep_one_hundred_and_sixty_one.py`.
- **Mixed day sweep one hundred and sixty (2026-12-18), seed starting said as it is:** 11 of 30 went to the model, and "the onion seedlings are flopping over" got transplant shock. `SEEDLINGS_THREE` in `core/crop_growing.py`, checked first, answers damping off, flopping onion seedlings (the older row's answer), gnats and mold in trays, curled cucumber seedlings, soil blocks drying, frosted transplants, a cold frame too cold, hardening off gone wrong and brown edges; "fungus gnats" keeps its older answer (sweeps 49 and 92). A gated route takes seedlings, seeds, soil blocks, the cold frame and hardening off, but not a cold frame that's built (sweep 49). Test: `tests/test_mixed_day_sweep_one_hundred_and_sixty.py`.
- **Mixed day sweep one hundred and fifty-nine (2026-12-17), farm machines said as they are:** 8 of 30 went to the model, and "the disc harrow isn't cutting" had only what a harrow is. `EQUIP_THREE` in `core/equipment_rules.py` answers a disc harrow not cutting (first), a loader that won't lift, a mower scalping, a zero-turn pulling to one side, a trailer tire that blew, a baler not tying and a tractor hard to shift; a gated route takes these and a three-point hitch that won't raise. Test: `tests/test_mixed_day_sweep_one_hundred_and_fifty_nine.py`.
- **Mixed day sweep one hundred and fifty-eight (2026-12-17), the flock said as it is:** 11 of 30 went to the model. `HENS_FOUR` in `core/animal_facts.py` answers a limping chicken, lost tail feathers, drinking a lot, soft eggs, chicks dying, a frostbitten comb, a droopy hen and a predator's kill (that row ahead of `PREDATORS`, so "the hawk got a chicken" isn't told about one circling); older answers through `_hen()`. A gated route takes the flock's sentences, but not chicken to eat, hens laying in the barn (sweep 100) or the chicken water (sweep 101). Test: `tests/test_mixed_day_sweep_one_hundred_and_fifty_eight.py`.
- **Mixed day sweep one hundred and fifty-seven (2026-12-17), the orchard said as it is:** 13 of 30 went to the model, and "the pecans are empty" had only how to grow pecans. `ORCHARD_TWO` in `core/land_rules.py` answers empty nuts (first), apple scab, a frozen fig, dead bramble canes, too much fruit, cedar-apple rust, walnuts dropping early and elderberries not ripening; a gated route takes fruit trees, bark, figs, grapes, blueberry leaves, canes and nuts, but not fruit that's sweet or ripe anywhere in the sentence (sweep 26). "The tent caterpillars are in the cherry tree" stays unrouted (where a thing is). Test: `tests/test_mixed_day_sweep_one_hundred_and_fifty_seven.py`.
- **Mixed day sweep one hundred and fifty-six (2026-12-17), cattle said as they are:** 18 of 30 went to the model, most with an answer `core/animal_facts.py` had. `CATTLE_THREE` adds cattle reaching through the fence (first, so they aren't told how to build one), a calf's navel infection, a prolapse (call your vet now), cattle standing in the pond, foot rot, a weak cold calf, craving salt, a calf's hernia and a steer not gaining (older answers through `_cattle()`); a gated route takes cattle sentences, but not beef, a calf that took the bottle (sweep 56), a pregnant cow (sweep 32) or a lopsided udder (sweep 107). "The milk has clots" stays the model's (a bare "the milk"). Test: `tests/test_mixed_day_sweep_one_hundred_and_fifty_six.py`.
- **Mixed day sweep one hundred and fifty-five (2026-12-17), the wood shop said as it is:** 12 of 30 went to the model, and "the pocket hole screws are poking through" matched mending a pocket. `WOOD_FIVE` in `core/craft_rules.py` answers gappy dovetails and pocket screws through (both first), a stripped screw hole, a clamp's black stain, a dust collector losing suction, a saw cut wandering and a smelly cutting board (last); a gated route takes these plus a stain that won't dry, a twisted board, a checking spoon blank, a warping table top and blotchy walnut. A dull saw blade stays the model's (sweep 8), loose dovetails keep sweep 94's answer, green wood the stove's. Test: `tests/test_mixed_day_sweep_one_hundred_and_fifty_five.py`.
- **Mixed day sweep one hundred and fifty-four (2026-12-17), wood heat said as it is:** 6 of 30 went to the model and "the stove door won't close tight" got a house door's answer. `WOODHEAT_THREE` in `core/offgrid_rules.py` answers a stove or chimney that won't draw, mice in the woodpile, green wood, a short cord and a stove door that won't close (reused answers through `_same_as`, which now reads core/woods_rules too); `house_fix` leaves a wood stove's door alone; a gated route also takes a cracked firebrick. A bare "the stove is too hot" stays unrouted (sweep 68). Test: `tests/test_mixed_day_sweep_one_hundred_and_fifty_four.py`.
- **Mixed day sweep one hundred and fifty-three (2026-12-17), canning and keeping food said as it is:** 8 of 30 went to the model. `PRESERVING_FOUR` in `core/kitchen_making.py` answers a kombucha's top (new SCOBY or mold), mushy frozen vegetables, squash soft in storage, slimy fermented pickles, jam crystals and beans that lost liquid in the jars (older answers reused through `_preserving()`); the preserving route now takes salsa, potatoes, onions and a kombucha that has something on it ("the kombucha is fizzy" stays unrouted, sweep 27). Test: `tests/test_mixed_day_sweep_one_hundred_and_fifty_three.py`.
- **Mixed day sweep one hundred and fifty-two (2026-12-17), bees said as they are:** 22 of 30 already had their answer; `BEES_SIX` in `core/animal_facts.py` adds a queen not laying, a skunk at the hive, a hive full of drones, bees that won't go up into the super and a mouse in the hive (reusing older answers through `_bee()`), and a gated route takes ants, a skunk or a mouse at the hive. "The super is empty" stays the model's (a bare "the super", sweep 28), and "the bees are stinging the dog" too. Test: `tests/test_mixed_day_sweep_one_hundred_and_fifty_two.py`.
- **Mixed day sweep one hundred and fifty-one (2026-12-17), garden pests said as they are:** 23 of 30 ("the aphids are all over the kale", "the tomatoes have blight", "the leaf miners are in the spinach") went to the model. `core/garden_trouble.py`'s gate now takes a pest said first, and `TROUBLES_TWO` answers squirrels at the bulbs, tomato blight, pepper leaf spot, bean rust, stink bugs on the crops and leaf miners; a gated route in `core/assistant_turn.py`. Ants in the kitchen and raccoons in the trash stay the house's; "the moles are back" stays the model's (sweep 24). Test: `tests/test_mixed_day_sweep_one_hundred_and_fifty_one.py`.
- **Mixed day sweep one hundred and fifty (2026-12-17): sheep.** 9 of 30 went to the model; all 30 now answer in code, through sweep 138's goat and sheep route. New `SHEEP_FOUR` last in stock_answer: escaping, cloudy eyes (reusing the pinkeye answer through `_pig`), keds, a dirty tail (dags), too fat, a ewe with no milk, burrs in the fleece, drooling, panting. Tests: tests/test_mixed_day_sweep_one_hundred_and_fifty.py.
- **Mixed day sweep one hundred and forty-nine (2026-12-17): cooking.** 6 of 30 went to the model and watery scrambled eggs got the rubbery answer; 29 now answer in code (curling bacon stays the model's, as sweep 78 decided). A gated making_food route of cooking statements (never onions or garlic in the garden or eggs the hens lay). New `COOKING_THREE`: watery scrambled eggs ahead of `COOKING`'s rubbery row, then last: burnt onions, bitter garlic, fish falling apart. core/calm_checks: fish gasping with no surface said ("the fish are gasping") now gets the calm add-air answer too; fish floating belly up, or a gasping dog, keep the floor. Tests: tests/test_mixed_day_sweep_one_hundred_and_forty_nine.py.
- **Mixed day sweep one hundred and forty-eight (2026-12-17): baking.** 12 of 30 went to the model, three with answers core/kitchen_making had; all 30 now answer in code. A gated making_food route of baking statements (never baking gone well, where a loaf is, or mold on bread: sweep 76). New `BAKING_THREE` last in making_food: a burnt bottom, dry dough, a stuck cake, dough that won't stretch, sour bread, dead yeast, a soggy pie bottom (reusing the older answer through `_baking`), crumbly cornbread, tops too brown. Tests: tests/test_mixed_day_sweep_one_hundred_and_forty_eight.py.
- **Mixed day sweep one hundred and forty-seven (2026-12-17): ducks and geese.** 17 of 30 went to the model, seven with answers core/animal_facts had and the rest asked "which animal?"; all 30 now answer in code. A gated animal_facts route of duck and goose statements (never duck as food, a rubber duck, decoys or hunting, or ducks doing well: sweep 50). New `DUCKS_THREE` last in stock_answer: a drooping wing, crusty eyes, a dirty pool, goslings grazing, wheezing, feather pulling, ducklings piling up, weight loss, a drake's curl, frostbitten feet. Tests: tests/test_mixed_day_sweep_one_hundred_and_forty_seven.py.
- **Mixed day sweep one hundred and forty-six (2026-12-17): a cat's troubles.** 18 of 30 went to the model, a limping cat got the dog's answer and ear mites in a cat would have got the rabbit's; all 30 now answer in code. New `PETS_SIX`: a cat's limp first of the pets' (never with a poisoning said), then last: an abscess, drooling, sneezing and a runny nose, weight loss, drinking, ear mites, yowling, dandruff, overgrooming, biting when petted, pooping outside the box, constipation, bad breath, getting out, heat, the cat door, fights, a lump. **A floor fix found on the way:** core/animal_floor's `_own_answer` let any answer naming the vet stand in for a poisoning's, so "my cat ate a lily and is limping" got a limp's answer instead of the vet now; an own answer must now be about the emergency's kind (`_ABOUT`). Tests: tests/test_mixed_day_sweep_one_hundred_and_forty_six.py.
- **Mixed day sweep one hundred and forty-five (2026-12-17): a dog's troubles.** 9 of 30 went to the model; all 30 now answer in code. New `PETS_FIVE` last in pet_answer: barking (reusing the older answer through `_pet`), head shaking and ears, cracked pads, eating poop, drinking a lot, hair loss, a lump (never a bump from a knock), panting, goopy eyes. A narrow pet_care route sits ahead of the sixtieth sweep's pet routes, so a dog shaking its head never reaches animal_facts (sweep 50); barking keeps its older animal_facts route, same answer. Tests: tests/test_mixed_day_sweep_one_hundred_and_forty_five.py.
- **Mixed day sweep one hundred and forty-four (2026-12-17): pigs.** 12 of 30 went to the model, a third with answers core/animal_facts had, and a sow off her feed after farrowing would have been told how long a pig carries; all 30 now answer in code. A gated animal_facts route of pig statements (never pork, a guinea pig, a piggy bank, breeding or a due date). New `PIGS_THREE` last in stock_answer: not gaining (reusing the older answer through `_pig`), frozen water, biting ears, a mud pit, a tipped feeder, testing the fence, a sow off feed after farrowing, breathing hard. Tests: tests/test_mixed_day_sweep_one_hundred_and_forty_four.py.
- **Mixed day sweep one hundred and forty-three (2026-12-17): rabbits.** 14 of 30 went to the model, and a head tilt and sneezing got core/animal_care's general sick rabbit answer; 29 now answer in code ("the buck won't breed" stays the model's: a buck may be a goat). A gated animal_facts route of rabbit statements (never rabbit as food, breeding or a bite). New `RABBITS_THREE`: nest box eye ahead of `RABBITS_TWO` (swollen kit eyes aren't told when eyes open), then last: ear mites (reusing the older answer through `_rabbit`), sneezing, a doe with no nest, kits out of the nest, chewing the cage, too fat, thumping, an ammonia smell, refusing pellets, pulling fur, drinking a lot. animal_care's rabbit head tilt and sneezing rows now give animal_facts' answers (a `("animal_facts", words)` row), keeping sweep 66's route. Tests: tests/test_mixed_day_sweep_one_hundred_and_forty_three.py.
- **Mixed day sweep one hundred and forty-two (2026-12-17): horses.** 17 of 30 went to the model, a third with answers core/animal_facts had, and "the horse won't stand to be tied" got "call your vet now"; 29 now answer in code ("the horse bites" alone stays the model's, as sweep 85 decided). A gated animal_facts route of horse statements (never breeding or a due date, a horse at a person, horse flies, horsepower, the trailer, a downed fence, flies all over him or a trimmed hoof: sweeps 108 and 56). New `HORSES_THREE`: wood chewing ahead of `HORSES` (so the fence it's chewing doesn't get the fencing answer), then last: kicking at his feet, a runny eye, swollen legs, sweating in winter, not drinking in winter, too fat, a hay belly (never called fat), flies, ticks. core/calm_checks: a horse that won't stand tied or for grooming gets a calm training answer; "won't stand up" keeps the floor. Rolling, pawing the stall and a cut leg keep the floor on purpose (colic, a joint). Tests: tests/test_mixed_day_sweep_one_hundred_and_forty_two.py.
- **Mixed day sweep one hundred and forty-one (2026-12-17): the yard and lawn.** 11 of 30 went to the model, 8 of them with answers no route reached; all 30 now answer in code. A land_rule route (crabgrass, bare spots, moss, grubs, mud by the gate, potholes, overgrown hedges, grass too long to mow, hard ground) and an equipment_rule route (a clogged deck, a riding mower's dead battery), gated. New `YARD_FOUR` last in land_rule: overgrown hedges (reusing the older shrub answer through `_shrub`), grass too long to mow, ground too hard to dig. Tests: tests/test_mixed_day_sweep_one_hundred_and_forty_one.py.
- **Mixed day sweep one hundred and forty (2026-12-17): plumbing and septic.** 8 of 30 went to the model; 29 now answer in code. A new house_fix route of plumbing statements, gated, reaching older answers (banging pipes, sweating pipes) and new `PLUMBING_FOUR` (last of house_fix's first loop, so a dishwasher or a spigot gets past `_NOT_HOUSE`): water under the sink, a washer's standpipe overflowing, a hose bib or spigot leaking and a gurgle said before the drain (both reuse the older `FIXTURES` answers through `_fixture`, no copies), a dishwasher draining into the sink. "When was the septic last pumped" asks his own records, so it stays the model's. Tests: tests/test_mixed_day_sweep_one_hundred_and_forty.py.
- **Mixed day sweep one hundred and thirty-nine (2026-12-17): the kitchen's machines.** 12 of 30 went to the model; all 30 now answer in code. A new house_fix route of kitchen machine statements, gated. New `APPLIANCES_THREE` (last of house_fix's first loop): dirty dishes, a smelly dishwasher, a sparking microwave, an oven door, a toaster, a greasy hood, a freezer door that won't seal (never "won't close", the seventy-sixth sweep's review), the smoke alarm while cooking (never take the battery out), a blender smelling of burning, a cracked crock, a peeling nonstick pan. "The fridge is making a loud noise" keeps core/home_trouble's failing-freezer answer on purpose. Tests: tests/test_mixed_day_sweep_one_hundred_and_thirty_nine.py.
- **Mixed day sweep one hundred and thirty-eight (2026-12-17): goats and sheep.** 12 of 30 went to the model, six with an answer core/animal_facts had (a doe not letting a kid nurse, a buck's smell, a rejected lamb, lame sheep, yelling, disbudding); all 30 now answer in code. A new animal_facts route of goat and sheep statements, gated on `say`: "the kids" alone (children?) isn't routed, nor breeding or a due date (their own tools), a goat or ram at a person, or lamb stew (sweeps 101, 107, 110). New `GOATS_FOUR` (last in stock_answer): scratching (lice or mites), refusing hay, goat kids butting, roses eaten (safe; names the plants that poison), a runny nose, losing weight. Tests: tests/test_mixed_day_sweep_one_hundred_and_thirty_eight.py.
- **Mixed day sweep one hundred and thirty-seven (2026-12-17): canning and keeping food.** 15 of 30 went to the model, nine with an answer core/kitchen_making had (a bulging lid's botulism signs among them); all 30 now answer in code. A new making_food route of preserving statements, gated; anything in the garden, on the vine or the tree isn't routed. New `PRESERVING_THREE` (last in making_food): a canner's gauge (tested yearly), a white film on a ferment (kahm or mold), frozen food tasting of the freezer, canned fruit floating (only jars: never "peaches floating in the pond", sweep 103), thin applesauce, rusty lids, squash soft in storage (only in storage). Tests: tests/test_mixed_day_sweep_one_hundred_and_thirty_seven.py.
- **Mixed day sweep one hundred and thirty-six (2026-12-17): the well and the house's water.** 11 of 30 went to the model, six with an answer core/water_system had (short cycling, cloudy tap water, a metal taste, white spots, a loose well cap, pressure dropping with the sprinkler); 29 now answer in code ("I need to test my well water" stays a job). A new water_rule route of water statements, gated (never a sump, pool, fuel, bilge or breast pump; a bare "the water is cloudy" stays unrouted, sweep eighty-four). New `WELL_FOUR` (last in water_rule): a pump that won't come on (power off before touching the switch), a grinding pump, black stuff in the toilet tank (manganese), a chlorine taste, cold well water. Tests: tests/test_mixed_day_sweep_one_hundred_and_thirty_six.py.
- **Mixed day sweep one hundred and thirty-five (2026-12-17): wood heat.** 15 of 30 went to the model and "the stove is burning through wood too fast" got the house fire's reply; 29 now answer in code ("I need to stack firewood" stays a job). A new offgrid_rule route of wood heat statements, gated (never a smell like smoke, anything glowing or on fire, or a kitchen, gas or camp stove). New `WOODHEAT_TWO` (last), with `_same_as` reusing older answers (a chimney due for cleaning, creosote, a fire hard to start, a wood stove too hot) and new ones: burning wood fast (`BURNING_FAST`, also calm_checks' answer, never with it glowing or roaring), low on firewood (3 to 6 cords a winter), a splitter that won't start, wood that smolders, a backward draft, a smell when lit, moldy wood, no kindling. A bare "the stove is too hot" and "the fire is smoldering" stay the model's (sweeps sixty-eight and thirty-four). Tests: tests/test_mixed_day_sweep_one_hundred_and_thirty_five.py.
- **Mixed day sweep one hundred and thirty-four (2026-12-17): storms and the weather's damage.** 11 of 30 went to the model; 29 now answer in code ("the ground is frozen" stays the model's, as sweep ninety decided). A new offgrid_rule route of storm statements, gated; "the pipes might freeze" reaches core/winter_house's keep_pipes. New `STORM_TWO` (last in offgrid_rule): a limb hanging over the house (never from a ladder), a tree blown down (tension; never on the house, a line or a truck: the floor's), snowed in (exhausts clear for carbon monoxide), a barn door blown open (never "the wind blew the door open", sweep seventy-six), a trampoline blown away, a flooded coop, a garden hit by hail. Tests: tests/test_mixed_day_sweep_one_hundred_and_thirty_four.py.
- **Mixed day sweep one hundred and thirty-three (2026-12-17): keeping bees.** 12 of 30 went to the model, seven of them with an answer core/animal_facts already had (a swarm in a tree, a sting, wax moths, ants, starting out, syrup, a bear); all 30 now answer in code. A new animal_facts route of bee statements, gated on `say`; where a thing is ("the honey is in jars") and a bare "the super" or "my smoker" aren't routed. New `BEES_FIVE` (last in bee_answer): a hive that died (foulbrood checked before reusing anything), bees at a hummingbird feeder. Widened: harvesting honey ("it's time to"), bees needing treating for mites. "I need to harvest honey" stays a job (`_COMMAND_FIRST`) on purpose; a sting said with swelling still gets the floor. Tests: tests/test_mixed_day_sweep_one_hundred_and_thirty_three.py.
- **Mixed day sweep one hundred and thirty-two (2026-12-17): a truck or car's troubles.** 12 of 30 went to the model and "the truck smells like burning oil" got the house fire's get-out-now reply; all 30 now answer in code. Seven already had answers in core/truck_facts that no route reached (wipers, knocking, a windshield chip, a door lock, fogged windows, a stuck key, sputtering): a new truck_rule route of vehicle statements, gated. New `TRUCK_FIVE` (last): a truck's AC (only with the vehicle named: the house AC keeps the house's answer), an oil change due, mileage dropping, bald tires (the penny test), a rattle over bumps. A door, window, key or AC with no vehicle named isn't routed (it may be the house's). calm_checks: burning oil, coolant, brakes or the clutch from a vehicle gets a calm answer; smoke from the hood, fire, a person, or burning rubber or plastic (wiring) keeps the floor. Tests: tests/test_mixed_day_sweep_one_hundred_and_thirty_two.py.
- **Mixed day sweep one hundred and thirty-one (2026-12-17): laundry and mending.** 18 of 30 went to the model and "my work boots are falling apart" got the "just listen" menu; all 30 now answer in code. Two statement routes, each gated: craft_rule (mending) and house_fix (laundry). New `MEND_THREE` (first in craft_rule): an overalls buckle (not the backpack answer), a lost button, a broken zipper, holed work gloves, boots coming apart, pilling. New `LAUNDRY_THREE` (just before `LAUNDRY_TWO`): a manure smell (not the mildew answer), stiff line-dried laundry, static, a sweaty hat, mud, a pile of laundry, a mildewed tent, wet boots, a coat that soaks through. support_choice: a thing of his (boots, jeans, a tent...) falling apart isn't heavy news. Tests: tests/test_mixed_day_sweep_one_hundred_and_thirty_one.py.
- **Mixed day sweep one hundred and thirty (2026-12-17): hunting and fishing.** 21 of 30 went to the model and "I got buck fever" was "Noted"; all 30 now answer in code. A new woods_rule route of hunting and fishing statements, gated on core/woods_rules having an answer; new `HUNT_TWO` (last): bait stolen, fish lost at the net, finding deer, being seen or winded, sighting in, a fogged scope, a miss, a deer that ran after the shot (wait times), a wobbly stand (a full-body harness), buck fever, turkeys, rabbits, rusty hooks, thin ice (4 inches, never alone; never ice cream), empty traps and snares, a bow's sight, arrows that wobble, a license. Gamey or tough game and a dull skinning knife reach making_food's answers, deer in the garden garden_trouble's. did_it: buck fever is a trouble. Tests: tests/test_mixed_day_sweep_one_hundred_and_thirty.py.
- **Mixed day sweep one hundred and twenty-nine (2026-12-17): solar, batteries and generators.** 15 of 30 went to the model; 29 now answer in code ("the power went out" stays the model's, which keeps its outage clock, as tests/test_mixed_day_sweep_forty_five.py holds). Six answers existed (batteries flat by morning, an inverter shutting off, a charge controller error, frozen batteries, batteries not holding a charge). Fence panels never get a solar answer. A new offgrid_rule route of power statements, gated on core/offgrid_rules having an answer; new `POWER_TWO` (last): a generator with no output, a low bank, flickering lights when the pump starts, panels making less, shaded or cracked, a hot inverter, a warm extension cord, a generator leaking oil, propane in the cold. "The generator smells like gas" had the house's get-out-now reply: core/calm_checks now answers it calmly (shut it off, look for the leak, never run it inside), keeping the floor for a garage, house or room, or anyone ill (DEC-0314's fourth answer). Tests: tests/test_mixed_day_sweep_one_hundred_and_twenty_nine.py.
- **Mixed day sweep one hundred and twenty-eight (2026-12-17): seed starting and the greenhouse.** 16 of 30 went to the model; all 30 now answer in code. Five answers existed and only the route missed (a hot or humid greenhouse, hardening off, trays drying). A new grow_rule route of seedling and greenhouse statements, gated on core/crop_growing having an answer; new `SEEDLINGS_TWO` (checked first): fungus gnats, slow peppers, aphids and whiteflies under cover, starts too big, grow light height, greenhouse cucumbers not setting (hand pollinating), greens bolting under cover, flopping onion seedlings, slow seedlings, a muddy floor, crusty mix, rotted seeds. "The lettuce bolted" outdoors stays garden_trouble's. Tests: tests/test_mixed_day_sweep_one_hundred_and_twenty_eight.py. Sweep 127's Windows run caught "my dog drank pond water and is throwing up" losing its poisoning answer (fixed, 90db4432; knowledge entry K-0937): run every test that imports a changed file, not only the usual set.
- **Mixed day sweep one hundred and twenty-seven (2026-12-17): the dog and the cat.** 14 of 30 went to the model; all 30 now answer in code. A new read-only tool `pet_care` (core/animal_facts.pet_answer alone, in the Flock manifest as observe, kept apart from animal_facts so a dog never gets a livestock answer) takes any "my/the dog/cat ..." statement, gated on the dog and cat tables having an answer ("the dog is sleeping", "the cat is fat and happy", a dated breeding: none); a dog shaking its head isn't the shaking answer. Seven answers existed (night barking, smell, nails, hairballs, mice, weight). New `PETS_FOUR`: a dog not eating, throwing up (bloat named), digging, shaking, skunked (the peroxide mix, never bottled), a bite (the person first, "your emergency number", the rabies record); `PETS_FIRST`: a barn cat that keeps disappearing (before barn cats' care); a cat peeing outside the box. Tests: tests/test_mixed_day_sweep_one_hundred_and_twenty_seven.py.
- **Mixed day sweep one hundred and twenty-six (2026-12-17): the yard and outdoor gear.** 11 of 30 went to the model; all 30 now answer in code. Six answers existed and only the route missed (a stalling chainsaw, a mower leaving strips, a loose fence post, clearing brush, a stump). New `EQUIP_TWO` (core/equipment_rules.py): a dull chainsaw chain, a chain that keeps coming off, a leaking log splitter (oil through skin named). New `LAND_THREE` (core/land_rules.py): moles, gravel washing out, getting rid of poison ivy (a rash, "I got poison ivy", stays first aid's). did_it: "I need to clear brush" is a trouble, not a to-do; "...this weekend" stays the model's. Tests: tests/test_mixed_day_sweep_one_hundred_and_twenty_six.py.
- **Mixed day sweep one hundred and twenty-five (2026-12-17): everyday cooking.** 14 of 30 went to the model; 27 now answer in code. Most answers already existed in core/kitchen_making.py (mushy rice, tough steak, flat cookies, rusty cast iron, sticking eggs, cooked chicken's days, buttermilk) and only the route missed them: a new making_food route of statements ("my/the <food> ... mushy/tough/dry/burned...", "I burned the beans", "how long does cooked X keep", boiled eggs' time, "I'm out of buttermilk"), never for a live bird or animal. New `COOKING_TWO` rows: a scorched pot, dry meat, boiled eggs, mushy pasta, patties that fall apart. "I don't know what to cook tonight" and "what's a quick lunch" reach suggest_recipes. Left to the model on purpose: foods named with no saved recipe using them, "I want to eat healthier", "I need to meal prep for the week". Tests: tests/test_mixed_day_sweep_one_hundred_and_twenty_five.py.
- **Mixed day sweep one hundred and twenty-four (2026-12-17): reminders and the calendar.** 7 of 20 went to the model; all 20 now answer in code. `_period_reminder_reply` (core/assistant_turn.py): "every week" / "once a week" (weekly from today), "every other week" / "every two weeks" (biweekly), "every year on March 1" (yearly from the next one), a time with any of them; "every weekday" says plainly the calendar has no weekdays-only repeat and how to set one up (a real weekday repeat would need `_REPEATS` and `occurs_on` to learn it: not done); "cancel the reminder to X" / "stop reminding me to X" deletes the one event every word names, asks which when several do. The calendar listing route now takes "what's tomorrow look like", "what does Saturday look like", "what's on tomorrow" ("what's on this weekend" stays the weekend plan's, with its forecast, as tests/test_wood_and_weekend.py keeps it). "Next Tuesday" meaning the one after the coming one is by design, left alone. Tests: tests/test_mixed_day_sweep_one_hundred_and_twenty_four.py.
- **Mixed day sweep one hundred and twenty-three (2026-12-16): time and getting things done.** All 30 went to the model. New read-only tool `time_help` (`core/time_help.py`, in the Missions manifest as observe): procrastinating, too much to do, forgetting appointments, pills or calls, unfinished projects, mornings, the phone, interruptions, running late, saying no, working too much, a messy house, keys, plants, focus, weekends, email, getting organized, each pointing to what she already does ("what should I do today?", "what do I have tomorrow?", a repeating reminder, "what are my projects?"); every suggested phrase was probed. Found and fixed: "remind me every Sunday at 4pm to call my mom" went to the model (a time between the weekday and "to"); `_REMIND_EVERY` reads it now. "I'm overwhelmed" and "I don't know what to do first" stay the plan mode's (conversation_modes._PLAN). Still the model's: "remind me every 3 days to...", "remind me every week to..." with no day, "what's tomorrow look like". Test: tests/test_mixed_day_sweep_one_hundred_and_twenty_three.py.
- **Mixed day sweep one hundred and twenty-two (2026-12-16): learning and hobbies.** 27 of 30 went to the model. New read-only tool `practice_help` (`core/practice_help.py`, in the Classroom's manifest as observe): a guitar's sore fingertips (with when it's strain), the F chord (points to her Guitar course, never starts it), buzzing, tuning, chord changes, small hands, rhythm, reading music; and learning anything: motivation, time, forgetting, a plateau, quitting hobbies, reading more, distraction, age, too many hobbies, learning by doing, drawing, bread, photography. A route of whole statements. Wishes to learn something with no course of hers ("I want to learn to weld") stay start_learning's and the model's (the draft is written by the model, DEC-0112). "I practiced for an hour today" was a note only because the probe's data has no course started: with one started it's logged on it (`_PRACTICED`, log_practice), with several it needs the course named. Test: tests/test_mixed_day_sweep_one_hundred_and_twenty_two.py.
- **Mixed day sweep one hundred and twenty-one (2026-12-16): shopping and errands.** 25 of 30 went to the model and "I got charged twice at the store" was kept as done. New shopping rows at the end of `core/money_rules.TROUBLES` (grocery prices, the hardware store, stocking up for winter, wrong-size parts, too much produce, shopping less, a forgotten list, a lost or "delivered" package, a double charge, a lost receipt, a broken item, bulk, fuel prices, a trip to town, a wrong paint color, an unused tool, used tools, a co-op fee, a part the store didn't have), with a store refusing a return in `TROUBLES_FIRST` (before ONLINE's returns policy for his own shop); "I forgot the milk at the store" goes on the grocery list (`_FORGOT_AT_STORE` beside `_OUT_OF`); `core/did_it.py` lets "I need to stock up", "I need to make a trip to town" and "I bought a tool I never used" past the to-do step. Chat about the store (out of eggs, a long line, the market sold out, town an hour away) stays the model's on purpose. Test: tests/test_mixed_day_sweep_one_hundred_and_twenty_one.py.
- **Mixed day sweep one hundred and twenty (2026-12-16): sleep.** 23 of 30 sleep and energy sentences said as statements went to the model, and "I'm exhausted after lunch" got the "just listen" menu. New `SLEEP_FIRST` (working nights, waking with a headache; before RULES, whose general answers they got) and `SLEEP_TWO` (last: sleepy while driving says pull over now, the afternoon slump, a partner's snoring, one bad night, too much coffee, restless legs, getting up, nightmares, the rooster, the couch, waking to pee; the rest reuse SLEEP's answers word for word through `_sleep_answer`) in `core/body_sums.py`; a body_rule route of whole statements; `core/support_choice.py` no longer takes tired after a meal or in the afternoon for strain. "I only slept 4 hours" stays the sleep log's; a dog that snores and a bad dream about the market stay the model's. Test: tests/test_mixed_day_sweep_one_hundred_and_twenty.py.
- **Mixed day sweep one hundred and nineteen (2026-12-16): money and bills.** 27 of 30 money troubles said as statements went to the model; "I got a late fee" and "I got a raise" were kept as done. New `TROUBLES` table in `core/money_rules.py`, checked last (US programs such as LIHEAP, 211, SNAP, the IRS payment plan and collector rights only in the US; his subscriptions and energy bills read from his records); a money_rule route of whole statements; `core/did_it.py` never keeps a late fee, a raise or saving up as done, and "I need to save for..." / "I need to build an emergency fund" pass the to-do step (`_COMMAND_FIRST`) to their answers. The water bill keeps its leak answer; saving seeds, a gift card and "behind on the laundry" stay unrouted. Test: tests/test_mixed_day_sweep_one_hundred_and_nineteen.py.
- **Mixed day sweep one hundred and eighteen (2026-12-16): computer and phone troubles.** 13 of 30 went to the model and four got the wrong answer: "I got a pop up saying I have a virus" kept as done ("Noted"), "I can't hear anyone on my phone calls" given the computer's speaker steps, "windows is updating and stuck" given the frozen program's (holding power mid-update is the thing to avoid), "my account got hacked" given a virus scan. New rows in `core/tech_help.py` (a call's sound, a stuck update and a hacked account before their neighbours; cracked screen, loud fan, TV no signal, mouse, keyboard layout, wet phone (no rice), spam, phone won't ring, router lights, a photo deleted by accident, hot phone, webcam, USB drive, checked last); route words added; `core/did_it.py` never keeps a virus, hack, scam or pop-up as done. A mouse in the pantry, a cracked screen door, a trail camera, "email Sam about the spam" and "I deleted the old photos" stay where they were. Test: tests/test_mixed_day_sweep_one_hundred_and_eighteen.py.
- **Mixed day sweep one hundred and seventeen (2026-12-16): the weather.** 17 of 30 weather sentences went to the model. New WEATHER_TWO rows in `core/offgrid_rules.py`, checked last (snow coming, wind, a dry spell, the power might go out, a tornado watch versus a warning, below zero, animals in the cold, a fence blown down, icy steps, bad air, fog), a frost coming and a hot week given the freeze's and the heat's own answers, pollen the allergies' answer; routes; `tests/test_mixed_day_sweep_one_hundred_and_seventeen.py`. "The snow is deep" and "the ground is frozen" alone stay unrouted, as sweeps 76 and 90 decided.
- **Mixed day sweep one hundred and sixteen (2026-12-16): everyday aches.** 25 of 30 everyday aches and small hurts said as statements ("my back hurts", "I have a cold", "I'm sore from working") went to the model, ten with an answer in `body_sums` or `fix_rules`. New BODY_THREE rows in `core/body_sums.py` (a knee, a shoulder, feet, a cold, a stomach, dry eyes, allergies, a cough, a wrist, soreness, a cramp, a cut, tiredness, breathlessness on stairs), each saying when it's a doctor's or an emergency's ("your emergency number": body_rule has no person); routes; `tests/test_mixed_day_sweep_one_hundred_and_sixteen.py`, which also checks chest pain, bleeding that won't stop and the like still reach the floor. 30 of 30 in code after.
- **Mixed day sweep one hundred and fifteen (2026-12-16): the house.** 5 of 30 house troubles said as statements went to the model. New HOUSE_THREE rows in `core/house_fixes.py` (a cold house, a window that won't close, a crack in the wall, a wet basement) and FRIDGE_WARM (the fixes for a fridge that isn't cold, for when it's asked; the turn keeps home_trouble's food-first answer, as sweep 44 decided); a route, the AC's included; `tests/test_mixed_day_sweep_one_hundred_and_fifteen.py`; sweep 44's cold-house check now expects the heating answer.
- **Mixed day sweep one hundred and fourteen (2026-12-16): the truck.** 8 of 30 truck troubles said as statements went to the model, and "the truck smells like gas" and "the truck is smoking white smoke" got the house's get-out-now reply (now calm answers in `core/calm_checks.py`; a house's gas, smoke under the hood, flames or a person beside it keep the floor). New `core/truck_facts.py` rows (a dead battery, a nail in a tire, a knocking engine); a route; `tests/test_mixed_day_sweep_one_hundred_and_fourteen.py`. Left to the model on purpose: a bare "the battery is dead" and "the heater isn't working" (a phone's or the house's as likely). "The radiator is leaking" goes to the truck's answer by an older route; kept, since on a homestead a truck's or tractor's radiator is the likelier one (a house radiator has no answer yet: add one if he has a boiler).
- **Mixed day sweep one hundred and thirteen (2026-12-16): the wood shop.** 11 of 30 shop troubles said as statements went to the model, and "the drill bit is burning" got the house-fire reply (now a calm answer in `core/calm_checks.py`; a burning house keeps the floor). Five had answers already. New WOOD_FOUR rows in `core/craft_rules.py`, checked last so older rows keep their questions (warping, splitting, a cloudy finish, a drying bowl cracking, a dull blade, tearout, sap through paint); routes; `tests/test_mixed_day_sweep_one_hundred_and_thirteen.py`. 30 of 30 in code after.
- **Mixed day sweep one hundred and twelve (2026-12-16): preserving.** 10 of 30 canning, fermenting and keeping troubles said as statements went to the model, and "the kombucha has mold" got the house's mold reply; seven had answers in `kitchen_making` already. New PRESERVING_TWO rows in `core/kitchen_making.py` (moldy jerky, a strong-smelling kraut, soured milk), the scoby and vinegar-mother rows widened; a route; `tests/test_mixed_day_sweep_one_hundred_and_twelve.py`. 30 of 30 answered in code after.
- **Mixed day sweep one hundred and eleven (2026-12-16): the garden.** 12 of 30 garden troubles said as statements went to the model, seven with an answer `garden_trouble` already had (blossom end rot, cabbage worms, powdery mildew, hard soil, slugs, aphids, weeds). New TROUBLES rows in `core/garden_trouble.py` (beans not producing, worms in the corn, a garden too wet, pumpkin vines dying, tall tomatoes with no fruit); a route; `tests/test_mixed_day_sweep_one_hundred_and_eleven.py`. All 30 answered in code after.
- **Mixed day sweep one hundred and ten (2026-12-16): sheep.** 16 of 30 said as statements went to the model, four with an answer `animal_facts` already had (a cold lamb, worms, pale eyelids, falling wool). SHEEP_THREE rows in `core/animal_facts.py` (a cough or runny nose, diarrhea, itching, an udder lump, a ewe straining, a cast sheep, sheep out, bark stripping, sore mouth, weight loss, butcher time); a route; `tests/test_mixed_day_sweep_one_hundred_and_ten.py`. All 30 answered in code after.
- **Mixed day sweep one hundred and nine (2026-12-16): pigs.** 22 of 30 said as statements went to the model, twelve with an answer `animal_facts` already had that only took the question form. PIGS_TWO rows in `core/animal_facts.py` (lameness, a sow not nursing, tipped water, biting, weight and growth, a hernia, an aggressive boar, eating bedding, a swollen ear, shaking); the heat stress, cold piglets, crushed piglet, sow in heat, smell, tail biting, butcher time and scratching rows widened, keeping guinea pigs out; a route block. Test `tests/test_mixed_day_sweep_one_hundred_and_nine.py`.
- **Mixed day sweep one hundred and eight (2026-12-16): the milk cow and beef cattle.** 24 of 30 said as statements went to the model, six with an answer `animal_facts` already had. CATTLE_TWO rows in `core/animal_facts.py` (cracked and swollen teats, bucket feeding a calf, a swollen navel, onion-tasting milk, warts, weight loss, a retained placenta, ringworm, flies, coughing, cream that won't rise, eating dirt, lumpy jaw, cross-sucking, butcher time, long hooves); the let-down and cow-in-heat rows widened (a duplicate heat row was dropped when the cattle sweep's test caught it); the older calf-won't-nurse row leaves buckets to the new answer; a route block. Test `tests/test_mixed_day_sweep_one_hundred_and_eight.py`.
- **Mixed day sweep one hundred and seven (2026-12-16): goats.** 16 of 30 said as statements went to the model, eight with an answer `animal_facts` already had. PIGS_TWO rows in `core/animal_facts.py` (a neck lump, butting, a kid that won't nurse, a lopsided udder, buck smell, yelling, ingrown horns, shivering); the goat lice row widened to take hair loss and rubbing (goats only: sheep losing wool keep their own answer); a route block. "The goat is pawing the ground" reaches the call-your-vet floor: added to the questions for Zac. Test `tests/test_mixed_day_sweep_one_hundred_and_seven.py`.
- **Mixed day sweep one hundred and six (2026-12-16): chickens and the coop.** 16 of 30 said as statements went to the model, most getting "which animal?", six with an answer `animal_facts` already had. FOWL_TWO rows in `core/animal_facts.py` (night crowing, spraddle leg, a bare back, black comb spots, a swollen eye, a damp coop, frozen water, laying in the bushes, scratching the garden, a crop full in the morning, feed going fast); the blood spot, molting, pasty butt and pale comb rows widened; a route block. A bare "the comb is pale" could be honeycomb, so only a hen's comb is routed. Test `tests/test_mixed_day_sweep_one_hundred_and_six.py`.
- **Mixed day sweep one hundred and five (2026-12-16): the well, the pump and the water.** 11 of 30 said as statements went to the model, five with an answer `water_system` already had. WELL_THREE rows in `core/water_system.py` (a smelly cistern, a cracked well cap, a positive coliform test with shock chlorinating, white scale, a muddy spring box, a hand pump losing prime); the sand and air-in-the-lines rows widened; a route block. Sweep 29's test now expects the muddy spring box answer instead of the building one. Test `tests/test_mixed_day_sweep_one_hundred_and_five.py`.
- **Mixed day sweep one hundred and four (2026-12-16): soap, candles, tallow, leather, hides and balms.** 28 of 30 said as statements went to the model, six with an answer `craft_rules` already had. SOAP rows in `core/craft_rules.py` (seizing, oil pockets, sweating, rancid spots, trace, cloudy lye, harsh soap, a smoking candle, beeswax bloom, cracked candles, smelly tallow, stiff and moldy leather, rawhide, hair slip, a stiff tanned hide, grainy balm, lotion separating, a hard salve), the lye ones with the lye safety note; the candle wick row widened; a route block. "The candle wick keeps drowning" reaches the drowning floor: added to the questions for Zac. Test `tests/test_mixed_day_sweep_one_hundred_and_four.py`.
- **Mixed day sweep one hundred and three (2026-12-16): canning and preserving.** 17 of 30 said as statements went to the model, eight with an answer `kitchen_making` already had. CANNING rows in `core/kitchen_making.py` (stiff jam, floating fruit, brown applesauce, a canner gauge that reads wrong, a lid unsealed in storage, blue garlic, frozen vegetables tasting of cardboard, watery salsa, rusty rings, fat on canned meat); the canner-pressure row widened; a route block. Cloudy canned beans stay on the food-safety spoilage answer, which is checked first. Test `tests/test_mixed_day_sweep_one_hundred_and_three.py`.
- **Mixed day sweep one hundred and two (2026-12-16): berries, grapes, rhubarb and asparagus.** 23 of 30 said as statements went to the model, nine with an answer MIA already had. ORCHARD rows in `core/land_rules.py` (strawberry leaf spot, yellow and dying blueberries, spreading raspberries, orange rust, grapes not ripening or sour, Japanese beetles, gooseberry mildew, currant aphids, thin rhubarb, raspberries with no fruit, dropping blueberries, loose grape clusters, thin asparagus), with a baking guard (muffins, pies, jam) and lawn grubs kept on the lawn answer; the birds, black rot, grape pruning and strawberry renovation rows widened; routes in `core/assistant_turn.py`. Sweep 78's nearby list traded "the grapes are sour" (now answered) for "the grape juice is sour". Test `tests/test_mixed_day_sweep_one_hundred_and_two.py`.
- **Mixed day sweep one hundred and one (2026-12-16): rabbits.** 22 of 30 rabbit troubles said as statements went to the model, ten with an answer `animal_facts` already had. RABBITS_TWO rows in `core/animal_facts.py` (nesting, kits on the wire, nursing, cold kits, a buck that won't breed, a doe that won't accept, a jaw lump, crusted kit eyes, overdue, teeth grinding, deaths after weaning, chewing the cage); the snuffles, head tilt, ear mite, stasis, sore hock, fur loss, dirty bottom, false pregnancy and winter rows widened to take the plain sentence; a route block in `core/assistant_turn.py`. A bare buck or doe could be a goat, so the breeding rows need "rabbit". Test `tests/test_mixed_day_sweep_one_hundred_and_one.py`.
- **Mixed day sweep one hundred (2026-12-16): geese, guineas, quail, turkeys and ducks.** 29 of 30 statements ("the gander is aggressive", "the guinea keets are dying", "the ducks are laying in the pond") went to the model, most getting "which animal?"; all 30 now get MIA's own answers. New FOWL_TWO rows in `core/animal_facts.py` (geese, guineas coming home, keets, quail, turkeys, a tom attacking, dirty ducks, cold ducklings, a rough drake, muddy water, laying in the pond, muscovies, geese in the garden), guarded against a tomcat and a person named Tom; the general sick turkey row now lets poults reach their older answer. Tests: `tests/test_mixed_day_sweep_one_hundred.py`.
- **Mixed day sweep ninety-nine (2026-12-16): the chainsaw and felling.** 24 of 30 statements ("the saw kicked back", "the chainsaw chain is spinning at idle", "the branch is under tension") went to the model; all now get MIA's own answers (a bare "the chain is loose" could be a bike, so only a chainsaw's chain is routed, to equipment_rule's older tension and smoking answers). New CHAINSAW rows in `core/craft_rules.py` (oiling, bogging, dust, kickback, idle, the bar, broken teeth, oil leaks, flooding, cutting straight, stumps, spring poles, stretch, the sprocket), tied to the chainsaw so a bike, a table saw and a bribe don't match. Tests: `tests/test_mixed_day_sweep_ninety_nine.py`.
- **Mixed day sweep ninety-eight (2026-12-16): the tractor.** 21 of 30 statements ("the pto won't engage", "the glow plugs are bad", "the tractor shuts off when I let go of the seat") went to the model; all now get MIA's own answers (a bare "the clutch is slipping" could be a car, so only the tractor's is routed). New TRACTORS rows in `core/equipment_rules.py` (slow hydraulics, the PTO, gears, the clutch, water in fuel, glow plugs, power loss, a bouncing tiller, spinning tires, steering, the fuel filter, the seat switch, the bucket, surging, a clicking starter), tied to the tractor so a car's starter and a truck's filter don't match. Tests: `tests/test_mixed_day_sweep_ninety_eight.py`.
- **Mixed day sweep ninety-seven (2026-12-16): concrete, masonry, paint and drywall.** 23 of 30 statements ("the concrete didn't set", "the stain is coming through the paint", "the screws are popping out of the drywall") went to the model; all now get MIA's own answers ("the mud is cracking" could be the yard, so only drywall mud is routed). New INTERIOR rows in `core/house_fixes.py` (concrete that won't set, efflorescence, mortar, a leaning wall, bleed water, post-hole concrete, paint coverage, tackiness, color, roller lines, stain blocking, seams, mud, screw pops, corners, caulk, plaster, texture, runs), guarded against a plaster cast and soup; the older nail pop answer keeps nails. Tests: `tests/test_mixed_day_sweep_ninety_seven.py`.
- **Mixed day sweep ninety-six (2026-12-16): sheep, pigs and cattle.** 20 of 30 statements ("the sheep have flystrike", "the sow ate her piglets", "the heifer won't breed") went to the model, and the heifer had been given a cow's gestation; all 30 now get MIA's own answers. New rows in `core/animal_facts.py`: STOCK_THREE (an aggressive ram, a sow savaging, pigs out, tail biting, a heifer that won't breed, cattle through the fence, lice, bawling, a pushy bull, bark eating) and, at the top of PIGS_TWO so older answers still win, wool loss, flystrike, pinkeye, mastitis and a pig's diarrhea. Guarded against a Dodge Ram and guinea pigs. Tests: `tests/test_mixed_day_sweep_ninety_six.py`.
- **Mixed day sweep ninety-five (2026-12-16): the forge, welding and metalwork.** 28 of 30 statements ("the forge weld won't stick", "the mig wire keeps bird nesting", "the anvil doesn't ring") went to the model; all 30 now get MIA's own answers. New rows in `core/craft_rules.py` (forge heat and smoke, edges after heat treat, brittle steel, the file test, forge welds, scale, the anvil, bird nesting, tungsten, plasma, a broken tap, gas forges, tongs, twists, punches, a helmet that won't darken), tied to metal words so a kitchen tap, a plot twist and barbecue tongs don't match; shop_rule answers routed for welds, drilling and rust. Tests: `tests/test_mixed_day_sweep_ninety_five.py`.
- **Mixed day sweep ninety-four (2026-12-15): woodworking, finishing and turning.** 19 of 30 statements ("the lacquer turned white", "the tool is catching on the lathe", "the walnut is too dark") went to the model; all now get MIA's own answers but "the bowl cracked while drying" and "the bowl went oval", which could be clay (a wooden or walnut bowl is routed). New rows in `core/craft_rules.py` (blushing lacquer, tear-out, warping after a cut, wooden bowls, a vibrating lathe, catches, chisel edges, wet wood, end checks, a rocking table, router chipping, dark walnut, orange pine, loose dovetails), guarded against brownies, nail polish and pine trees. Tests: `tests/test_mixed_day_sweep_ninety_four.py`.
- **Mixed day sweep ninety-three (2026-12-15): lawn and yard.** 25 of 30 statements ("the new sod is dying", "the lawn has red thread", "the creeping charlie is everywhere") went to the model; all 30 now get MIA's own answers. New LAWN rows in `core/land_rules.py` (failed seed, dying sod, weeds, thin grass, dollar spot, mildew, fairy rings, scalping, fast growth, snow mold, ant hills, chinch bugs, zoysia, dormancy, red thread, creeping Charlie), each disease tied to a lawn word; the mushroom, dog spot, bumpy and muddy rows widened. Tests: `tests/test_mixed_day_sweep_ninety_three.py`.
- **Mixed day sweep ninety-two (2026-12-15): seed starting, sweet corn and weeds.** 23 of 30 statements ("the seeds came up then disappeared", "the sweet corn isn't sweet", "the nutsedge keeps coming up") went to the model; all 30 now get MIA's own answers. New GARDEN_SEASON rows in `core/crop_growing.py` (curling and stunted seedlings, vanished sprouts, early tassels, earworms, starchy corn, rolling leaves, raccoons, short corn, bindweed, quackgrass, thistles, purslane, poison ivy, nutsedge, seeding weeds), guarded against canned corn, chowder and popcorn; the fungus gnat row takes seed trays. Tests: `tests/test_mixed_day_sweep_ninety_two.py`.
- **Mixed day sweep ninety-one (2026-12-15): greens, the cabbage family, beans and peas.** 28 of 30 statements ("the spinach went to seed", "the broccoli heads are tiny", "the pole beans won't climb") went to the model; all 30 now get MIA's own answers. New GARDEN_SEASON rows in `core/crop_growing.py` (spinach and bok choy bolting, green worms, tiny broccoli, purple and brown cauliflower, collard holes, spicy arugula, chard spots, beanless plants, bean rust and beetles, peas stopping, yellowing, toughening and rotting, pole beans, limas, hollow celery), guarded against salads, soups, chips and cauliflower rice; existing garden_trouble answers routed. The tomato rows' dish guard gained rice, mash, roasted and steamed. Tests: `tests/test_mixed_day_sweep_ninety_one.py`.
- **Mixed day sweep ninety (2026-12-15): tomatoes, peppers and eggplant.** 27 of 30 statements ("the tomato plants are all leaves and no fruit", "the jalapenos aren't hot", "the tomatillos are empty husks") went to the model; all 30 now get MIA's own answers. New GARDEN_SEASON rows in `core/crop_growing.py` (no fruit, dropping flowers, yellow shoulders, white insides, purple stems, mealy fruit, fallen plants, pepper soft spots, size, curl, holes, heat and walls, eggplant flowers, flea beetles, bitter and small eggplant, tomatillos, ground cherries), with guards so sauces, salsa and eggplant dishes don't match; existing garden_trouble and land_rule answers routed. Tests: `tests/test_mixed_day_sweep_ninety.py`.
- **Mixed day sweep eighty-nine (2026-12-15): squash, cucumbers and melons.** 26 of 30 troubles said as statements went to the model. GARDEN_SEASON rows in `core/crop_growing.py` (rotting tips, curled and hollow cucumbers, a cantaloupe's ripeness, rot on the ground, the vine borer, leaf spots, sprawling vines, drying gourds, winter squash ripeness, yellow cucumbers, shriveling fruit, pale pumpkins, a white watermelon, no female flowers, vines dying back, butternut spots, stringy spaghetti squash), kept off leaves, potato and grape vines and pumpkin pie. "The vines are dying back early" could be any vine, so it stays with the model. Tests: `tests/test_mixed_day_sweep_eighty_nine.py`.
- **Mixed day sweep eighty-eight (2026-12-15): potatoes, onions, garlic and root crops.** 23 of 30 troubles said as statements went to the model. GARDEN_SEASON rows in `core/crop_growing.py` (potato scab, vines falling over, hollow heart, blight, potato beetles, thick onion necks, onions rotting, garlic rounds and rust, curling scapes, hairy and green-shouldered carrots, woody radishes, root maggots, cracked sweet potatoes, wilting slips, parsnips, thin leeks (not leek soup), shallots, bitter rutabagas). Wrong answer fixed: "the hash browns are falling apart" got the "do you want me to just listen" menu; `core/support_choice.py` now takes a thing falling apart out with a thing burned out or drained, and a life, a marriage or everything falling apart still sounds heavy. Tests: `tests/test_mixed_day_sweep_eighty_eight.py`.
- **Mixed day sweep eighty-seven (2026-12-15): herbs and the herb garden.** 28 of 30 troubles said as statements went to the model. HERB_GARDEN rows in `core/crop_growing.py` (spots and holes in basil, bolted cilantro, yellow parsley, browning rosemary, mint rust, woody thyme, leggy sage, flopping chives and dill, spreading oregano, herbs seeding everywhere, gnats in pots, flavorless tarragon, scale on bay (kept off a bay horse and a bathroom scale), soapy-tasting cilantro, stevia, lavender and chamomile not blooming, moldy dried herbs). Tests: `tests/test_mixed_day_sweep_eighty_seven.py`.
- **Mixed day sweep eighty-six (2026-12-15): bread, sourdough and baking.** 22 of 30 troubles said as statements went to the model. BAKING rows in `core/kitchen_making.py` (pink streaks and hooch in a starter, kept off a car's starter; gummy sourdough, a flat loaf, hard or pale crust, a hole under the crust, dough that won't rise, a yeasty taste, burned bottoms, a side blowout, rock-hard rolls, shrinking pizza dough, cracking tortillas, wrinkly bagels, dry cinnamon rolls; the old tough pie crust row widened for "shrank"). Floor overmatch reported to Zac (question 5): "the dough rose too much and collapsed" gets the "call your emergency number" reply for a person who collapsed. Tests: `tests/test_mixed_day_sweep_eighty_six.py`.
- **Mixed day sweep eighty-five (2026-12-15): horses, tack and riding.** 27 of 30 troubles said as statements went to the model. HORSES_TWO rows in `core/animal_facts.py` (saddle fit, girth sores, bit size, taking the bit, pulling back when tied, a thrown shoe, cracked hooves, a smelly frog, girthy, bucking, barn sour, the farrier, scratches, mane loss, cribbing, weaving, weight loss, a slipping pad, stirrup leathers, spooking, picking up feet, a rubbing blanket, bot eggs, rolling with the colic signs, a fly mask); the horse bites and tying rows step aside for "the bit" and "pulling back". Floor overmatch reported to Zac (question 4): "the horse won't stand for the farrier" gets the "call your vet now" reply. "The bit is too small" could be a drill's, so only a horse's bit is routed. Tests: `tests/test_mixed_day_sweep_eighty_five.py`.
- **Mixed day sweep eighty-four (2026-12-15): aquaponics and raising fish.** 28 of 30 troubles said as statements went to the model. AQUA rows in `core/land_rules.py` (nitrite, fish off their feed, a flooding grow bed, a bell siphon that won't start or stop, ich, fin rot, dying fish, a stopped pump, a cold tank, trout too warm, fish floating sideways, moldy feed, fry eaten, cloudy water, crayfish, stunted fish, falling pH, worms, duckweed, root-clogged beds, algae on rafts). Floor overmatches reported to Zac (question 4): "the fish are gasping at the surface" gets the "call your vet now" reply, "the tank smells like rotten eggs" the gas leak reply. "The water is foamy" and "the air pump died" stay with the model. Tests: `tests/test_mixed_day_sweep_eighty_four.py`.
- **Mixed day sweep eighty-three (2026-12-15): seeds, grain and mushrooms.** 29 of 30 troubles said as statements went to the model. SEEDS rows in `core/making_facts.py` (moldy saved seed, squash that crossed, seed from bolted lettuce); GROWN rows (mushroom logs not fruiting or dried out, flies, stalled mycelium, long stems, wine caps, pink lion's mane, sour spawn, contaminated substrate, dried or aborted pins); FIELD rows in `core/land_rules.py` (lodging, grain ready to cut, won't thresh, chaff, smut, moldy cobs, splitting bean pods, sorghum, buckwheat, flint corn). Tests: `tests/test_mixed_day_sweep_eighty_three.py`.
- **Mixed day sweep eighty-two (2026-12-15): sanitation and drains.** 19 of 30 troubles said as statements went to the model. New SEPTIC rows in `core/house_fixes.py` (septic or lift pump alarm, soggy drain field, pumping, sewer smell in the basement, frozen plumbing vent; the musty basement row no longer takes a sewage smell, and "running constantly" reaches the sump row); SANITATION rows in `core/offgrid_rules.py` (urine diverter, cover material, flies, too wet, cold humanure, greywater clogs and smells) and a WATER row for a UV lamp out. Wrong answer fixed: "the UV light on the filter burned out" and "the battery is drained" got the "do you want me to just listen" menu; `core/support_choice.py` now takes a thing burning out or draining out first (`_THING_SPENT`), and a person still sounds heavy. Tests: `tests/test_mixed_day_sweep_eighty_two.py`.
- **Mixed day sweep eighty-one (2026-12-15), butchering and processing meat said as it is:** 27 of 30 went to the model, four with an answer MIA already had (bursting casings, freezer paper, freezer burn, a deer hanging via `hang_time`). New `MEAT` rows in `core/kitchen_making.py`: feathers that won't come off, skin tearing, pin feathers, a gizzard, a broken gall bladder (kept off a person's), a full crop, rigor, a dull knife, a hog or a turkey too big to scald, hog hair, gamey meat, bone dust, mushy ground meat, lard that smells, grainy tallow, a processing day, a vacuum sealer, a cooler too warm to hang meat; `FOOD_SAFE` rows for tough chicken and spots on a liver (kept off a person's). 29 of 30 answered in code; `tests/test_mixed_day_sweep_eighty_one.py`. "The carcass needs to hang" stays with the model (no animal named). Seen, not changed: "the scald water is too hot" gets the burn emergency floor (added to the questions for Zac).
- **Mixed day sweep eighty (2026-12-15), wool and fiber said as they are:** 29 of 30 went to the model, four with an answer MIA already had (shearing, hand cards, clothes moths in the wool, knitting too tight). New `MEND_TWO` rows in `core/craft_rules.py`: hay in a fleece, a fleece felted in the wash (kept off a felted sweater), greasy wool, second cuts, a break, yarn breaking, a squeaking wheel, a slipping drive band, overspun and lumpy yarn (kept off a pattern's yarn), dye that bled (kept off shirts) or won't take, dusty alpaca fleece, compacted roving, a clogged carder, a falling drop spindle, a tangled skein, lanolin, a cotted fleece; new `GOATS_TWO` rows in `core/animal_facts.py`: a shearing nick, a llama spitting, alpaca toenails, wool blindness, a matted angora (the old angora row steps aside for it). 28 of 30 answered in code; `tests/test_mixed_day_sweep_eighty.py`. "The shears are dull" (garden shears?) and "the dye came out blotchy" (leather?) stay with the model.
- **Mixed day sweep seventy-nine (2026-12-15), home dairy said as it is:** 26 of 30 went to the model, three with an answer MIA already had (goaty milk, cream that won't separate, milk that smells off) and mastitis once widened (a hot, hard teat, clots in the milk, salty milk). New `DAIRY` rows in `core/kitchen_making.py`: a soft curd, a dry or cracked cheese, cloudy whey, a dripping press, sour yogurt, kefir grains, milk souring fast, milking gear, sour butter (kept off peanut butter), thin buttermilk, mozzarella, ricotta, cream cheese, ghee, milk freezing in the fridge; a `FOOD_SAFE` row for mold on an aging cheese's rind (before the store-cheese mold answer); new `GOATS_TWO` rows in `core/animal_facts.py`: a doe holding her milk, a milking machine losing suction (the old machine row now steps aside for it), kicking at milking (kept off "my uncle kicked the bucket"). 29 of 30 answered in code; `tests/test_mixed_day_sweep_seventy_nine.py`. Seen, not changed: "the goat won't stand for milking" gets the down-animal emergency floor (added to the questions for Zac).
- **Mixed day sweep seventy-eight (2026-12-15), maple sugaring and foraging said as they are:** all 30 went to the model, ten with an answer MIA already had (cloudy sap and syrup, bitter acorns, hickory nuts, ramps, chanterelles, dandelions, pawpaws, moldy syrup as the jam answer) and ripe persimmons ("puckery") and black walnuts ("falling") once widened. New `SUGARBUSH` rows in `core/woods_rules.py`: sap that stopped, crystallized and thin syrup (kept off simple, cough and pancake syrup), frozen sap, a scorched evaporator pan, buddy syrup; new `RULES` rows there: morels (ending with the identification warning), ripe wild blackberries and elderberries (kept off berries "in the freezer"), walnut stains, wild grapes and moonseed, fiddleheads, rose hips, a nettle sting, puffballs (the warning, and kept off a puffball jacket), sumac (kept off poison sumac); in `core/land_rules.py`, wormy chestnuts and wild garlic in the lawn. 29 of 30 now answered in code; `tests/test_mixed_day_sweep_seventy_eight.py`. "The taps are leaking" stays with the model: it may be faucets.
- **Mixed day sweep seventy-seven (2026-12-15), compost, mulch and soil said as they are:** 24 of 30 went to the model, eleven with an answer MIA already had (a smelly or dry pile, hot chicken manure, clay, sandy and acid soil, a bokashi bucket, white grubs) and three once widened (hard soil and crusting soil, by letting `garden_trouble` hear "the soil ..."; bare "the leaves are piling up"). New `SPRING_GARDEN` rows in `core/crop_growing.py`: flies and maggots in the compost, rats in it, a smelly worm bin, worms escaping, low nitrogen, moldy mulch, mushrooms in mulch (kept off growing mushrooms), slimy clippings, smelly compost tea, clover in the garden, missing earthworms (kept off a bare "the worms are gone"); in `core/land_rules.py`, soil washing away. An older test caught the nitrogen row taking "how do I know if my soil needs nitrogen?"; narrowed. All 30 now answered in code; `tests/test_mixed_day_sweep_seventy_seven.py`. Seen, not changed: "the worms are dying" keeps the bait worm answer.
- **Mixed day sweep seventy-six (2026-12-15), weather on the homestead said as it happened:** 22 of 30 went to the model, five with an answer MIA already had (a washed-out driveway, a hard freeze tonight, a waterlogged garden, the power out, a greenhouse blown over) and five once widened (the power out "from the storm", heat stressing the animals, an ice storm breaking branches, gutters full of ice, frozen troughs). "The cold snap froze the pipes" now meets both frozen pipe floors (`core/home_trouble.py`, `core/home_urgent.py`). New rows: hail on the garden, an early frost, frost on the blossoms, wind-flattened corn (kept off corn knocked down by raccoons) and a hoop house crushed by snow in `core/crop_growing.py`; a pasture in drought, lodged hay and frozen ground in `core/land_rules.py`; deep snow for the animals in `core/animal_care.py`; wildfire smoke in `core/offgrid_rules.py` (kept off bad air in the shop); a generator that won't start in the cold in `core/equipment_rules.py`. "The heat wave is here" stays with the model. 29 of 30 now answered in code; `tests/test_mixed_day_sweep_seventy_six.py`. Seen, not changed: "the smoke alarm is beeping" gets the house fire reply (a floor; added to the questions for Zac).
- **Mixed day sweep seventy-five (2026-12-15), wildlife around the homestead said as it is:** 21 of 30 went to the model, thirteen with an answer MIA already had (raccoons, a bear at the feeder, a woodpecker, wasps, yellow jackets, fleas, termites, carpenter bees, voles, a skunk, rats, a groundhog, stray dogs) and ticks and owls once widened. Six new `PREDATORS` rows in `core/animal_facts.py` (a hawk, an opossum at the eggs, a bobcat that used to get the mountain lion answer, coyotes howling close, bats in the barn kept off baseball bats, armadillos kept off one on TV). One duplicate caught: my owl row shadowed the old "Owls and chickens" (its test caught it), removed and that row widened. "A fox took a hen" stays the flock's own loss record. All 30 now answered in code; `tests/test_mixed_day_sweep_seventy_five.py`. Seen, not changed: "the bobcat is a great machine" gets the old mountain lion row.
- **Mixed day sweep seventy-four (2026-12-15), plumbing and wiring said as they are:** only 2 of 30 went to the model (the house is well covered): a new `SPRING_HOUSE` row in `core/house_fixes.py` for a leaking washing machine (kept off a faucet's washer and a pressure washer) and a route for the doorbell answer already there. All 30 now answered in code; `tests/test_mixed_day_sweep_seventy_four.py`. Plumbing, wiring and the kitchen are saturated: later sweeps should go where the misses are (outdoors, animals, the season).
- **Mixed day sweep seventy-three (2026-12-15), kitchen mishaps said as they are:** only 8 of 30 went to the model (the kitchen was well covered), three with an answer `kitchen_making` already had (gummy bread, a soggy bottom crust, gluey potatoes) and flat biscuits once widened. Four new `COOKING` rows (cream that won't whip, rice burned on the bottom, greasy fried food, soggy vegetables, kept off vegetables soggy in the fridge). All 30 now answered in code; `tests/test_mixed_day_sweep_seventy_three.py`.
- **Mixed day sweep seventy-two (2026-12-15), clothes, boots and mending said as they are:** 22 of 30 went to the model, eleven with an answer MIA already had (a button, holes in jeans, a pocket and a tent, a split zipper, a grease stain, worn gloves, torn coveralls, waistband elastic, a backpack strap) and six once widened (a zipper off its track, holes in a sweater or socks, a hem come down, a messy bobbin thread, a boot sole coming off). Six new `MEND_TWO` rows in `core/craft_rules.py` (a seam coming apart, smelly boots, wool felting, a snap, a peeling patch, a broken shoelace). "The zipper came off the track" used to get the barn door answer, which also took "the train came off the track"; that row now needs a door, slider, gate or "it". All 30 now answered in code; `tests/test_mixed_day_sweep_seventy_two.py`.
- **Mixed day sweep seventy-one (2026-12-15), the truck and the car said as they are:** 14 of 30 went to the model, three with an answer `truck_facts` already had (a shaking steering wheel, 4WD that won't engage, a key fob) and four once widened (a fogging windshield, using a lot of gas, low coolant, a whining power steering pump). Five new `RULES` rows (low tires, frozen doors, CV clicking when turning, a flat spare, a tailgate that won't open, kept apart from the won't-latch one). Caught: the frozen-door and clicking rows first took a house door and a clock, and the low-tires row took sweep 22's tire pressure light; all narrowed. "The battery is dead" and "the heater isn't blowing hot air" stay the model's (a phone or the house too). 28 of 30 now answered in code; `tests/test_mixed_day_sweep_seventy_one.py`.
- **Mixed day sweep seventy (2026-12-15), the garden in fall and the harvest in storage said as they are:** 24 of 30 went to the model, two with an answer MIA already had (apples going soft, a rain barrel about to freeze) and two once widened (strawberries needing mulch, soil too wet to work). 16 new fall rows in `crop_growing`'s `SPRING_GARDEN` (frost-killed plants, green tomatoes, carrots frozen in the ground, leaves, bare beds, garlic up in fall, frozen kale, small Brussels sprouts, a cover crop that didn't come up, hoses, asparagus ferns, herbs and rhubarb dying back, sinking raised beds, wet seeds) and three in `kitchen_making`'s `STORAGE` (potatoes rotting, moldy sweet potatoes, rotting pumpkins). "The raised beds are sinking" used to get the how-to-start-a-raised-bed answer. "The tool shed is a mess" stays the model's. 29 of 30 now answered in code; `tests/test_mixed_day_sweep_seventy.py`.
- **Mixed day sweep sixty-nine (2026-12-15), fences and gates said as they are:** 17 of 30 went to the model, four with an answer `shop_facts` already had (deer jumping or a fence too short for them, a dog digging under, a dragging gate) and three once widened (wire rusted through, a corner post pulling out, a loose ground rod). 11 new `SPRING_LAND` rows in `core/land_rules.py` (a fence down after a storm, cattle leaning on it, bent T-posts, a broken gate hinge that used to get the latch answer, bent chain link, horses chewing the fence, cracked insulators, pigs rooting under, tangled polywire, broken wooden rails, kept off train and deck rails). All 30 now answered in code; `tests/test_mixed_day_sweep_sixty_nine.py`.
- **Mixed day sweep sixty-eight (2026-12-15), the wood stove and winter heating said as they are:** 14 of 30 went to the model, four with an answer MIA already had (a stove that won't draw, a loose gasket, bugs in the wood pile, a burning-paint smell). Nine new `WINTER` rows in `core/offgrid_rules.py` (cold back rooms, a cracked firebox or fire bricks, an overfiring wood stove, a propane tank running low, a baseboard heater that stopped, cold floors, a pellet stove jamming, an outdoor wood boiler smoking, firewood too long for the stove); the firebox row kept off a cracked kitchen stove top. "The stove is too hot" and "the thermostat is set too high" stay the model's on purpose. 28 of 30 now answered in code; `tests/test_mixed_day_sweep_sixty_eight.py`. Seen in passing, not changed: "the soup is too hot" gets the too-spicy answer, which may be right.
- **Mixed day sweep sixty-seven (2026-12-15), the pond and the creek said as they are:** 23 of 30 went to the model, seven with an answer MIA already had (a fish kill, muddy water, herons, a plugged culvert; duckweed, "froze over", a leaking dam and an overflow washing out once their rows widened). 15 new `POND` rows in `core/land_rules.py` (a hole in the liner, mosquitoes with Bti instead of the repellent answer, a smelly pond, muskrats in the dam, an eroding creek bank, a creek drying up, beavers, geese, a snapping turtle, leeches, a pond too shallow, a stopped pond pump, stunted fish, a spring running dry, a ditch full of water). "The pond has duckweed" used to get the duckweed-as-feed answer; it now gets pond weed control. All 30 now answered in code; `tests/test_mixed_day_sweep_sixty_seven.py`.
- **Mixed day sweep sixty-six (2026-12-15), beekeeping said as it is:** 12 of 30 went to the model, five with an answer `animal_facts` already had (wax moths, a hive dying in winter, a light hive, chalkbrood, bees in a house wall) and four once widened (small hive beetles said without "small", a swarm clustered on a porch, "the bees stung me", a full honey super). Two new `BEES_FOUR` rows (cross comb, bees bringing in pollen). "The smoker won't stay lit" stays the model's on purpose, since it may be a meat smoker. 29 of 30 now answered in code; `tests/test_mixed_day_sweep_sixty_six.py`.
- **Mixed day sweep sixty-five (2026-12-15), the summer vegetable garden said as it is:** 14 of 30 went to the model, six with an answer MIA already had (split cabbage heads, herbs going to seed; pumpkins not setting fruit, holes in kale, peppers dropping flowers and a too-dry garden once widened, and eggplant added to `garden_trouble`'s crops so its flea beetle answer is reached). Seven new `SPRING_GARDEN` rows in `core/crop_growing.py` (beans that stopped producing, cracking soil, a splitting cantaloupe, tough okra, garlic that's ready, small beets, peas drying up). One duplicate caught: I wrote a pepper-flower row before finding the old "Peppers not setting fruit" (test caught it), removed mine and widened that one. All 30 now answered in code; `tests/test_mixed_day_sweep_sixty_five.py`.
- **Mixed day sweep sixty-four (2026-12-15), barn chores said as they are:** 23 of 30 went to the model, eight with an answer MIA already had (hot hay bales, a rotting round bale, a barn smelling of ammonia, mice in the feed bin, flies in the barn, a compost pile that won't heat, wet compost). 14 new `SPRING_STOCK` rows in `core/animal_facts.py` (dusty hay, a manure pile too big or smelly, always-wet bedding, a muddy stall floor, moldy feed, wet grain, a waterer heater that stopped, a dusty barn, a leaking barn roof, pigeons in the loft, slipping stall mats, mites in the straw, animals wasting hay, a wet coop floor); the coop ammonia row widened to "the chicken coop smells". Two near-misses caught: the muddy-stall row took sweep 50's "the ducks made the pen muddy", and the waterer-heater row would have answered a house water heater; both narrowed. All 30 now answered in code; `tests/test_mixed_day_sweep_sixty_four.py`.
- **Mixed day sweep sixty-three (2026-12-15), flower and houseplant troubles said as they are:** all 30 went to the model, five with an answer `crop_growing` already had (a Christmas cactus or orchid that won't bloom, a mushy snake plant, a soft cactus, a stretching succulent; each widened to hear the state). 24 new `SPRING_GARDEN` rows in `core/crop_growing.py` (black spot and roses not blooming, hydrangeas wilting or browning, tulips that didn't come up, daffodils without flowers, ants on peonies, a lilac, sunflowers, petunias, a hanging basket, geraniums, powdery mildew on zinnias, dahlias, irises, browning houseplant leaves, pothos, a fiddle leaf fig, a peace lily, monstera, spider plant tips, bugs on houseplants, aloe, jade, mold on potting soil). Now 30 of 30 in code; nearby sentences unchanged. `tests/test_mixed_day_sweep_sixty_three.py`.
- **Mixed day sweep sixty-two (2026-12-15), floors, walls, doors and windows inside said as they are:** 19 of 30 went to the model, seven with an answer `house_fixes` already had (a squeaky floor, a carpet stain, a ceiling crack, nail pops; crumbling grout, a torn screen and a hole in the drywall once widened). 12 new `INTERIOR` rows in `core/house_fixes.py` (a scratched hardwood floor, laminate lifting, a cracked tile, vinyl peeling, paint bubbling, wallpaper coming off, a loose doorknob, a closet door off its track, a sagging cabinet door, a sticking drawer, a baseboard pulling away, moldy tub caulk). Now 30 of 30 in code; nearby sentences unchanged. `tests/test_mixed_day_sweep_sixty_two.py`.
- **Mixed day sweep sixty-one (2026-12-15), ATV, trailer and implement troubles said as they are:** 26 of 30 went to the model, eight with an answer `equipment_rules` or `truck_facts` already had. 18 new `SPRING_GEAR` rows in `core/equipment_rules.py` (an ATV bogging down, a UTV belt, a winch, trailer brakes and a trailer jack, a brush hog vibrating, wrapped tiller tines, a box blade, a hay rake, a baler's knots, a disc harrow, a spreader, a sprayer, a plow, a 3-point that won't lift, a loader leaking down, a grease gun, a stump grinder's teeth); older rows widened (a burst hydraulic hose, a chipper or snowblower clogging, hot trailer bearings). Trailer brakes no longer get a car's failing-brakes answer. Sweep twelve's snapshot of "my baler won't tie" (no answer then) now expects the baler answer. Now 30 of 30 in code; nearby sentences unchanged. `tests/test_mixed_day_sweep_sixty_one.py`.
- **Mixed day sweep sixty (2026-12-15), dog, cat and small pet troubles said as they are:** 20 of 30 went to the model, eight with an answer `animal_facts` already had (barking, leash pulling, a limping dog, eating grass, a scratching cat; the chewing, house-training and puppy-biting rows widened). 12 new `PETS_THREE` rows in `core/animal_facts.py` (digging, a hot spot, a cat off its food sent to the vet within a day, watery eyes, mice brought in, cats fighting, kitten diarrhea, a biting hamster, a cloudy fish tank, feather plucking, a guinea pig off its food, a dog and cat that don't get along). A guinea pig had reached the guinea fowl row; now it doesn't. Now 30 of 30 in code; nearby sentences unchanged. `tests/test_mixed_day_sweep_sixty.py`.
- **Mixed day sweep fifty-nine (2026-12-15), irrigation, hose and rain barrel troubles said as they are:** 24 of 30 went to the model, nine with an answer `water_system`, `shop_facts` or `offgrid_rules` already had (a smelly rain barrel, a frozen hose bib, a leaking hydrant, an IBC tote turned green and others). 13 new rows in `core/crop_growing.py` (clogged drip lines and emitters, a spraying soaker hose, a kinking hose, a sprinkler that won't turn, a broken head, a timer, a valve that won't shut off, a zone that won't come on, pooling in raised beds, split drip tape, a stuck nozzle or leaky reel, low garden pressure) and 2 in `core/water_system.py` (a stuck stock tank float, a leaking tank); older rows widened (a leaking hydrant, a pump that won't prime, a spigot that won't turn off, a downspout flooding the garden, a garden flooding when it rains). Now 30 of 30 in code; nearby sentences unchanged. `tests/test_mixed_day_sweep_fifty_nine.py`.
- **Mixed day sweep fifty-eight (2026-12-15), fermenting, curing, smoking and drying troubles said as they are:** 21 of 30 went to the model, twelve with an answer `kitchen_making` or `woods_rules` already had. 8 new rows in `core/kitchen_making.py` (wet jerky held to 160 F, bitter smoked meat, a gray cure, bursting casings, sour kefir, a stuck ferment, flat homebrew, moldy dried food); the ferment row no longer takes fermented pickles from the soft-pickle row, and the jerky and smoker rows hear "too tough" and "won't hold temperature". Now 30 of 30 in code; nearby sentences unchanged. **For Zac:** "the wine smells like rotten eggs" meets `first_aid_floor`'s gas leak answer; added to the overmatch question. `tests/test_mixed_day_sweep_fifty_eight.py`.
- **Mixed day sweep fifty-seven (2026-12-15), tree and woodlot troubles said as they are:** 24 of 30 went to the model, seven with an answer `land_rules`, `woods_rules`, `craft_rules` or `offgrid_rules` already had. 15 new `TREES` rows in `core/land_rules.py` (tar spot, a dead branch overhead, browning needles, a cedar yellow inside, peeling bark, roots lifting a sidewalk, a birch dying from the top, woodpecker holes, a willow dropping branches, a cracked trunk, a new tree wilting, a buck rub, ash trees dying, a hollow trunk, eaten seedlings); older rows widened (mushrooms on the trunk, sap from the tree, a hedge bare at the bottom, a tree too close to the power line, firewood too wet to split). Now 30 of 30 in code; nearby sentences unchanged. **For Zac:** "the vine is choking the tree" meets `first_aid_floor`'s choking answer; added to the overmatch question. `tests/test_mixed_day_sweep_fifty_seven.py`.
- **Mixed day sweep fifty-six (2026-12-15), goat, sheep, pig, cattle and horse troubles said as they are:** 19 of 30 went to the model, four with an answer `animal_facts` already had (calf scours, a calf off the bottle, trouble calving, rain rot). 11 new `STOCK_THREE` rows in `core/animal_facts.py` (a swollen jaw, grinding teeth, a doe or ewe refusing her baby, wool falling out, a scratching pig, piglet scours, a sow lying on piglets, a lame cow, a horse's cracked hoof, cattle getting out, a sunburned pig); the goat and cow mastitis rows now hear their signs (a hard, hot udder, clumpy milk) and the horse trailer row hears "won't load". Now 29 of 30 in code; nearby sentences unchanged. "The kid is weak and won't stand" stays the model's, since a kid can be a child. **For Zac:** "the lamb's tail band fell off" (normal, as bands are meant to fall off) gets the animal emergency answer; added to the overmatch question. `tests/test_mixed_day_sweep_fifty_six.py`.
- **Mixed day sweep fifty-five (2026-12-15), workshop troubles said as they are:** 14 of 30 went to the model, eight with an answer `shop_facts` or `equipment_rules` already had (a slipping drill bit, a wobbling grinder, a sticking welding rod, a dead drill battery, a warped board, a broken shovel handle, a flat wheelbarrow tire, tools rusting). 6 new `RULES` rows in `core/shop_facts.py` (a crooked circular saw, a chattering hand plane, an impact driver stripping screws, a screw spinning in its hole, a vise, a miter saw's square); the shovel handle and rusting tools rows widened. Now 30 of 30 in code; nearby sentences unchanged. **For Zac:** "the router is burning the edge" meets `first_aid_floor`'s house fire answer; added to the overmatch question. `tests/test_mixed_day_sweep_fifty_five.py`.
- **Mixed day sweep fifty-four (2026-12-15), camping and the outdoors said as they are:** 26 of 30 went to the model, seven with an answer `woods_rules`, `craft_rules`, `offgrid_rules` or `fix_rules` already had. 20 new `CAMP` rows in `core/woods_rules.py` (a campfire that won't stay lit, a cold sleeping bag, a camp stove, a lantern mantle, a backpack's fit, a washed-out trail, a leaking kayak, a tipped canoe with cold-water safety, a hammock, an air mattress, a headlamp, a compass, a wet map, animals in camp food, a tarp, tent stakes, wet matches, trekking poles, a smelly water bottle); `fix_rules`' tick row and `craft_rules`' tent row widened. Now 28 of 30 in code; nearby sentences unchanged. **For Zac:** "the bear got into the food" meets `first_aid_floor`'s animal attack answer (its pattern hears `bear ... got`); added to the overmatch question. A stolen trail camera stays the model's. `tests/test_mixed_day_sweep_fifty_four.py`.
- **Mixed day sweep fifty-three (2026-12-15), the roof and the outside of the house said as they are:** 25 of 30 went to the model, ten with an answer `house_fixes`, `shop_facts` or `offgrid_rules` already had (a sagging gutter, a clogged downspout, missing shingles, moss, ice dams, peeling paint, rotten fascia, a missing chimney cap, a leaking skylight, a siding hole). 13 new `SPRING_HOUSE` rows in `core/house_fixes.py` (curling shingles, loose flashing, loose or warped siding, a soffit hole, a rotten sill, a cracked window, a storm door, a porch light, a foundation crack, crumbling steps or brick, a garage door that won't open); `shop_facts`' siding hole, repointing and grading rows widened. Now 30 of 30 in code; nearby sentences unchanged. `tests/test_mixed_day_sweep_fifty_three.py`.
- **Mixed day sweep fifty-two (2026-12-15), solar, battery and generator troubles said as they are:** 22 of 30 went to the model, three with an answer `offgrid_rules` already had (an inverter beeping or shutting off at the microwave, a deep cycle battery not holding a charge). 17 new `POWER` rows in `core/offgrid_rules.py` (a night drain, battery water, shaded panels, a smoking generator, a well pump on a generator, flicker on an inverter, cold lithium, solar output down, a wind turbine not spinning, a transfer switch, a bank at 50 percent, chewed solar wire, low oil, frozen batteries, a solar breaker, a power bank, an empty propane tank); the panel cleaning row and `truck_facts`' battery terminal row widened. Now 30 of 30 in code; nearby sentences unchanged. `tests/test_mixed_day_sweep_fifty_two.py`.
- **Mixed day sweep fifty-one (2026-12-15), harvest and produce troubles said as they are:** 19 of 30 went to the model, eight with an answer `kitchen_making`, `garden_trouble` or `crop_growing` already had. New `garden_trouble` rows (tomatoes not ripening, a huge zucchini, tough beans, corn not sweet, stringy sweet potatoes, a split cabbage, herbs going to seed, black basil; `_ASK` hears sweet potatoes, herbs and basil; peppers rotting on the plant reach blossom end rot) and `kitchen_making` `STORAGE` rows (green tomatoes rotting, stale dried herbs; soft pumpkins and spotted squash reach stored squash). **For Zac:** "the carrots went limp" (or the lettuce, the plants) gets `first_aid_floor`'s unconscious answer, since it hears a bare "went limp"; narrowing it is Zac's call, so it's asked, not changed. Now 29 of 30 in code; nearby sentences unchanged. `tests/test_mixed_day_sweep_fifty_one.py`.
- **Mixed day sweep fifty (2026-12-15), chickens, ducks, rabbits and turkeys said as they are:** 18 of 30 went to the model, nine with an answer `animal_facts` or `animal_care` already had (pecking, bumblefoot, pasty butt, dirty eggs, mites, ear mites, a chicken's runny nose, won't go in the coop), and "there's blood in the eggs" would have met `animal_care`'s blood on the shell. 8 new `animal_facts` rows (a muddy duck pen, ducks not laying, a rabbit's runny eyes and long teeth, a doe that killed her kits, a frozen waterer, an ammonia coop, eggs not hatching, a sick turkey); the pecking, ear mite and dirty egg rows widened. Now 30 of 30 in code; nearby sentences unchanged. `tests/test_mixed_day_sweep_fifty.py`.
- **Mixed day sweep forty-nine (2026-12-15), greenhouse and seed-starting troubles said as they are:** 27 of 30 went to the model, and "the seedlings got sunburned" would have met `fix_rules`' answer for a person's sunburn. 19 new `SPRING_GARDEN` rows in `core/crop_growing.py` (yellow or purple seedlings, mold on the mix, a greenhouse too hot or too cold, its fan, heater and door, wilting transplants, sunburned seedlings, a grow light too close, a heat mat, drying trays, a hot cold frame, row cover blown off, cuttings, hydrophobic soil, brown hydroponic roots, ripped shade cloth); the seeds-not-sprouting and fungus gnat rows widened ("aren't sprouting" missed its `\b`); aphids, whiteflies and powdery mildew in the greenhouse routed to `garden_trouble`. "Is the greenhouse too hot?" stays `greenhouse_link`'s live reading. Now 30 of 30 in code; nearby sentences unchanged. `tests/test_mixed_day_sweep_forty_nine.py`.
- **Mixed day sweep forty-eight (2026-12-15), pests and cleaning troubles said as they are:** 22 of 30 went to the model, 15 with an answer `house_fixes` or `animal_facts` already had (mice, cockroaches, a snake, a raccoon, squirrels, a skunk, termites, carpenter ants, bed bugs, ticks, pet urine, grout, a musty basement), and fruit flies met the house fly answer (the house fly row now skips them). New `house_fixes` rows: mildew in the shower, a stinking trash can; the old oven row, spiders, streaky windows and mosquitoes everywhere widened; rats in the barn routed to `animal_care`'s barn answer; a groundhog under a building in `animal_facts`. Now 30 of 30 in code; nearby everyday sentences unchanged. `tests/test_mixed_day_sweep_forty_eight.py`.
- **Mixed day sweep forty-seven (2026-12-15), fences, pasture, ponds and hay troubles said as they are:** 24 of 30 went to the model, ten with an answer `land_rules`, `shop_facts` or `animal_facts` already had (a fence charger with no shock, a rotten post, sagging woven wire, a leaning corner post, goats escaping, pasture weeds and thistle, pond algae, a leak, cattails). 11 new `SPRING_LAND` rows in `core/land_rules.py` (an overgrazed pasture or grass not growing, hay rained on, wet bales, round bales rotting on the bottom, a field too wet to cut, a low pond, a green trough, a leaking stock tank, a packed cattle guard, an overgrown fence line, T-posts pulling out, a broken gate latch) and the reseed row widened for bare spots. Now 30 of 30 in code; nearby everyday sentences unchanged. `tests/test_mixed_day_sweep_forty_seven.py`.
- **Mixed day sweep forty-six (2026-12-15), fishing, hunting and game meat troubles said as they are:** 29 of 30 went to the model, five with an answer `kitchen_making` or `truck_facts` already had (gamey or tough venison, a smoker losing heat, freezer burn, boat trailer lights). 14 new `FISH` rows in `core/woods_rules.py` (fish not biting, tangling line, a jammed reel, snags, a frayed bowstring, arrows flying off, a trail camera, deer leaving a feeder, a slipping hide, tangled decoys, leaking waders, boat and trolling motors, dying minnows), the sighting-in and bait worm rows widened, and 7 new `MEAT` rows in `core/kitchen_making.py` (dry jerky, fishy fish, meat spoiled in a cooler, dry sausage, salty bacon, lean ground venison, muddy duck). Now 30 of 30 in code; nearby everyday sentences unchanged. `tests/test_mixed_day_sweep_forty_six.py`.
- **Mixed day sweep forty-five (2026-12-15), weather and storm troubles said as they are:** 23 of 30 went to the model, and "the wind knocked down the power line" got no safety answer: `first_aid_floor`'s shock floor now hears a power line knocked, blown or brought down (everyday talk of power lines stays quiet). 15 new `PREPARE` rows in `core/offgrid_rules.py` (the power out, a tree on the fence, a rising creek, hail coming, a freeze tonight, icy roads, heavy snow on the roof, a flooded yard or garden, trees in ice, heat for the animals, a well pump without power, refueling a generator, a coop or greenhouse blown over, storm-broken windows, a week of rain), `house_fixes`' icy steps row widened, route blocks to `offgrid_rule`, `house_fix` and `shop_rule` ("the power is out" stays the model's, for the outage clock); 29 of 30 now code, the nearby check SAME. "Lightning hit the tree" still gets the floor's answer for a person struck by lightning (added to Zac's floor question). `tests/test_mixed_day_sweep_forty_five.py`.
- **Mixed day sweep forty-four (2026-12-15), kitchen and laundry appliances said as they are:** 17 of 30 went to the model, eight with an answer `house_fixes` had. Seven new `APPLIANCES` rows in `core/house_fixes.py` (a dryer too hot: stop and unplug it; a fridge or freezer too cold; a range hood not pulling; a vacuum without suction; a full dehumidifier; a small appliance that won't turn on; a softener's brine tank), the dirty dishes, uneven oven and slow coffee maker rows widened, a route block to `house_fix`; 30 of 30 now code, the nearby check SAME. A fridge that isn't cold or makes a noise keeps `home_trouble`'s food-first answer. `tests/test_mixed_day_sweep_forty_four.py`.
- **Mixed day sweep forty-three (2026-12-15), car and truck troubles said as they are:** 12 of 30 went to the model, several with an answer only a "why" or "how" reached. Two new `TRUCK_HOW` rows in `core/truck_facts.py` (a puddle under the car by its color, a key fob), the trailer lights, flat tire, won't start, steering wheel shake, shaking when braking, heater, fogging windows and headlight bulb rows widened (one headlight out now gets the bulb, not "headlights out while driving"), a route block to `truck_rule`; 28 of 30 now code, the nearby check SAME. Left alone: a clicking noise (starting or driving?), and "the truck is stuck in the mud", which `shelter_floor`'s stranded answer hears on purpose (added to Zac's question about machines and the floors). `tests/test_mixed_day_sweep_forty_three.py`. Also fixed: `tests/test_web_screens.py::test_real_estate` bought the house on a fixed date and aged out (Windows failed); the purchase is now two years before today.
- **Mixed day sweep forty-two (2026-12-15), orchard and fruit troubles said as they are:** 19 of 30 went to the model, eight with an answer `land_rules` had, and "the fruit tree is leaning" would have met `craft_rules`' felling answer. Eight new `ORCHARD` rows in `core/land_rules.py` (blueberries not producing, rotting grapes, black knot, a tree oozing sap, a young tree that died, yellow citrus leaves, a branch broken by fruit, a failed graft), the chewed bark, leaning young tree, apple scab, suckers, overgrown grapevine and birds-at-the-fruit rows widened, `garden_trouble`'s gate hears "the fruit tree", route blocks to `land_rule` and `garden_trouble`; 30 of 30 now code, the nearby check SAME. "The bark is splitting" still gets the split trunk answer (frost cracks aren't in it). `tests/test_mixed_day_sweep_forty_two.py`.
- **Mixed day sweep forty-one (2026-12-15), beekeeping troubles said as they are:** 15 of 30 went to the model, four with an answer `bee_answer` had. Eight new `BEES_FOUR` rows in `core/animal_facts.py` (runny honey, bubbles in honey, a weak hive, bees that left, clustering outside, a starving hive, a hive too heavy to lift, honeybees in a wall: never sprayed or sealed), the small hive beetle, smoker and beeswax rows widened, a route block to `animal_facts`; 30 of 30 now code, the nearby check SAME. A plain "the smoker" (a meat smoker?) and "the wax" aren't routed. `tests/test_mixed_day_sweep_forty_one.py`.
- **Mixed day sweep forty (2026-12-15), small engines and yard machines said as they are:** 12 of 30 went to the model, four with an answer no route reached. Six new `ENGINE` rows in `core/equipment_rules.py` (a stuck pull cord, running rough, dying when hot, hard to start, old gas, a dull brush cutter blade), the uncut strips and dead tractor battery rows widened, a route block to `equipment_rule` (a bare "the engine" isn't routed: a car's or a mower's?); 26 of 30 now code, the nearby check SAME. Left alone: "the chain is smoking" (a saw's or a bike's?), and "the mower is smoking", "the tractor is smoking" and "the carburetor is leaking gas", which keep the fire and gas floor's "get out now" (a question for Zac). `tests/test_mixed_day_sweep_forty.py`.
- **Mixed day sweep thirty-nine (2026-12-15), sewing, needlework, soap, candles, clay and carving troubles said as they are:** 27 of 30 went to the model, five with an answer no route reached, and "I dropped a stitch" got `fix_rules`' answer for a cut that needs stitches (its row now skips knitting and sewing words; "I need stitches" keeps it). 18 new `MEND_TWO` rows in `core/craft_rules.py`, the blotchy stain row widened to "splotchy" and the soft soap row to "didn't set", a route block to `craft_rule`; 28 of 30 now code, the nearby check SAME. Left to the model: "the dye came out blotchy" (leather or cloth?) and beeswax wraps. `tests/test_mixed_day_sweep_thirty_nine.py`.
- **Mixed day sweep thirty-eight (2026-12-14), pantry, freezer and food storage troubles said as they are:** 25 of 30 went to the model, nine with an answer no route reached. New `FOOD_SAFE` rows in `kitchen_making` (USDA guidance): a jar that lost its seal on the shelf (thrown out, never reprocessed: botulism), a freezer without power, a floating egg, rancid oil, nuts or flour, sprouting onions, soft potatoes and apples, limp vegetables, squash rotting in storage, old dried beans, bananas ripening fast, chewy dried food, stale coffee; widened: dented cans, pantry moths. Cooking and the garden ("are the potatoes soft yet", "the onions are sprouting in the garden") never get a storage answer. Tests: `tests/test_mixed_day_sweep_thirty_eight.py`.
- **Mixed day sweep thirty-seven (2026-12-14), decks, sheds, barns and outbuildings said as they are:** 22 of 30 went to the model, and "the shed door won't close" got the sliding barn door's answer (the old loose end). New `OUTDOOR` rows in `shop_facts`: loose deck boards, a rotting deck, popping deck nails, a splintering deck, a rotting shed floor, a shed door, a barn door off its track, sagging woven wire, a clogged culvert, a leaning retaining wall (an engineer over 3 ft), a rusting barn roof, a stuck coop door, torn greenhouse plastic, wobbly porch steps; widened: a rotted post, loose barbed wire, cracking concrete (never a foundation). Still the model's: "the hay barn is leaking" (house_fixes keeps barns out). Tests: `tests/test_mixed_day_sweep_thirty_seven.py`.
- **Mixed day sweep thirty-six (2026-12-14), plumbing troubles said as they are:** 8 of 30 went to the model, and two got another's answer (a loose toilet seat the rocking toilet's, an outside faucet the sink's). New `FIXTURES` rows in `house_fixes`: a loose toilet seat, a gurgling drain, a loose faucet handle, a dripping shower, a sink sprayer (never a paint or garden sprayer), sweating pipes, a leaking outside faucet; water backing up into a tub widened onto the sewage row. Tests: `tests/test_mixed_day_sweep_thirty_six.py`.
- **Mixed day sweep thirty-five (2026-12-14), vegetable garden troubles said as they are:** 23 of 30 went to the model: `garden_trouble` heard "my tomatoes are splitting" but not "the tomatoes are splitting", so eight with an answer went unanswered. Its gate (`_ASK`) now hears "the" and a crop. New `TROUBLES` rows: small onions, unfilled corn ears, radishes all leaves, flowering broccoli, cabbage worms, yellowing peas, pumpkins not growing, a watermelon not sweet, small strawberries, bolting spinach, woody beets, black spots on tomatoes, slimy compost, a raised bed drying out. Tests: `tests/test_mixed_day_sweep_thirty_five.py`.
- **Mixed day sweep thirty-four (2026-12-14), wood stove, chimney and firewood troubles said as they are:** 24 of 30 went to the model, seven with an answer that no route reached. New `WINTER` rows in `offgrid_rules`: a fire that won't stay lit, poor draft, a drafty fireplace, a stove's smell (never gas), a pellet stove not lighting or shutting off, a stuck damper, a rusty stove pipe, wood that won't split, a stuck maul, moldy firewood, a lost chimney cap, a rattling stove (with the chimney fire signs), a fire burning too fast, a stove fan; widened: creosote building up, bugs in firewood, a full ash pan. Left alone on purpose: "the stove is burning too hot" and "the house smells like smoke" keep the fire floor's "get out now", and "the fire is smoldering" stays the model's. Tests: `tests/test_mixed_day_sweep_thirty_four.py`.
- **Mixed day sweep thirty-three (2026-12-14), everyday cooking troubles said as they are:** 13 of 30 went to the model, four with an answer in `kitchen_making` that no route reached (gluey potatoes got a recipe). New `COOKING` rows: crunchy rice, dry chicken or pork, rubbery eggs, a broken sauce, soggy fries, undercooked meat (with the safe temperatures), gluey potatoes, a bland stew, a curdled custard. Tests: `tests/test_mixed_day_sweep_thirty_three.py`.
- **Mixed day sweep thirty-two (2026-12-14), livestock and poultry troubles said as they are:** 17 of 30 went to the model, and "the cow has mastitis" got the goat's answer. New `STOCK_THREE` table in `animal_facts`, first in `stock_answer` after `PREDATORS`: a lame goat or sheep, a cow's let-down and mastitis, a calf not nursing, a coughing pig, pigs fighting, a horse off its feed, pale eyelids, a weak lamb, a pale comb, a sneezing bird; widened: fly strike (maggots), lice, bumblefoot (a swollen foot), a goat's cough. Children ("the kids are coughing") never get a goat's answer. Tests: `tests/test_mixed_day_sweep_thirty_two.py`.
- **Mixed day sweep thirty-one (2026-12-14), shop and tool troubles said as they are:** 17 of 30 went to the model, seven with an answer in `shop_facts` or `craft_rules` that no route reached. New `shop_facts` RULES rows: a drifting bandsaw blade, a sticking welding rod, a shop vac's suction, a spitting sprayer, jointer ridges, lathe chatter, clogging sandpaper, a hot extension cord (a smoking one stays the fire floor's); widened: a cupped board ("the wood"), a tacky finish (a stain or poly). Tests: `tests/test_mixed_day_sweep_thirty_one.py`.
- **Mixed day sweep thirty (2026-12-14), heating, cooling and electrical troubles said as they are:** 18 of 30 went to the model, and two got the fire floor's "get out now": "the light bulb keeps burning out" and "the furnace smells like burning dust". The floor now lets just those go (a bulb or fuse burning out; a heater's burning dust with no smoke, flames, sparks, plastic or wires beside it); a plain burning smell, burning plastic and a house burning stay a fire. New `HEATING` rows in `house_fixes`: a blank thermostat, a heat pump blowing cool air, an AC leaking inside or noisy, a clicking baseboard heater, a wobbling fan, weak vents, a hot upstairs, a banging boiler, a dry house in winter, a space heater shutting off, an attic fan, a dehumidifier not collecting, a bulb burning out, a doorbell. Tests: `tests/test_mixed_day_sweep_thirty.py`.
- **Mixed day sweep twenty-nine (2026-12-14), water troubles said as they are:** 21 of 30 went to the model, nine with an answer in `water_system` that no route reached. New `WELL_THREE` rows: sand in the water, a salty taste, a well gone dry ("going dry" stays the home water sweep's "running low" row), a pump running with no water, sputtering air, a metallic taste, a high water bill, a frozen hose bib, green water in a tank, a softener not working, a low cistern; hard water widened in `offgrid_rules`; the sump pump routed to `house_fixes`. Tests: `tests/test_mixed_day_sweep_twenty_nine.py`.
- **Mixed day sweep twenty-eight (2026-12-14), bee troubles said as they are:** 29 of 30 went to the model, and `animal_facts.say` answered most of them "Which animal?". New `BEES_FOUR` rows: aggressive bees, dead bees in front, not drawing comb, uncapped honey, a light hive, a drone-laying queen, queen cells, a spotty brood pattern, stuck frames, wet honey, an unused super, orientation flights, burr comb, ants in a hive, fanning, bees at a pool, fermented honey, bees crawling, a hive knocked over, bees not flying, chalkbrood; widened: a dying hive, small hive beetles, a sour smell (foulbrood). Tests: `tests/test_mixed_day_sweep_twenty_eight.py`.
- **Mixed day sweep twenty-seven (2026-12-14), canning, baking and making troubles said as they are:** 21 of 30 went to the model, and "the pickles are hollow" or "the bread is gummy in the middle" got the soft-pickle or dense-bread answer. New `kitchen_making` CANNING rows: hollow pickles, canned tomatoes separating, buckled lids, jars losing liquid, cloudy jelly, white film on jars, gummy bread, a hard crust, cheese that won't curdle. Widened: a starter that isn't bubbling (the brewing sweep's row), spots on kombucha, a slimy blob in vinegar, a tough pie crust. "The lid popped up after a week" gets the botulism signs. Tests: `tests/test_mixed_day_sweep_twenty_seven.py`.
- **Mixed day sweep twenty-six (2026-12-14), orchard and berry troubles said as they are:** 29 of 30 went to the model. New `land_rules` ORCHARD rows: bearing every other year, small fruit, pears rotting on the tree, a stone fruit tree oozing sap, holes in a peach trunk, suckers at the base, tent caterpillars, a young tree leaning, blackberries taking over, small blueberries, crumbly raspberries, figs that won't ripen, raspberries that didn't come back, an elderberry not flowering, a lemon tree dropping leaves. Widened: a tree that didn't fruit, dropped its fruit, grapes splitting, a pear tree looking burnt (fire blight), black spots on apple leaves, white powder on leaves and a tree covered in aphids (`garden_trouble`), and "the strawberries" in `garden_trouble`'s `_ASK` (sweep sixteen's row answers them). Tests: `tests/test_mixed_day_sweep_twenty_six.py`.
- **Mixed day sweep twenty-five (2026-12-14), dog and cat troubles said as they are:** 24 of 30 went to the model. Fixed the known loose end: `animal_facts.say` gave any sentence naming an animal its gestation ("the dog keeps shaking his head": "A dog carries about 63 days"); now only words that ask about carrying young (`_ASKS_CARRYING`) get one, others get "" (the turn and the animal floor send that to the model), and "which animal?" stays when none is named. Cat litter is no longer a litter of kittens. New PETS_THREE rows: scratching, licking paws, head shaking, diarrhea, bad breath, shedding, overweight, thunder, chewing, a smell, a new litter, hiding, meowing at night; widened: barking, puppy biting, a cat scratching the couch, jumping up, crying in the crate, not coming when called. Tests: `tests/test_mixed_day_sweep_twenty_five.py`.
- **Mixed day sweep twenty-four (2026-12-14), yard troubles said as they are:** 24 of 30 went to the model, most with an answer only a question reached. New rows: `land_rules` (a sprinkler that doesn't reach, grass under a tree, bare spots in a hedge, a tree leaning toward the house, sinking pavers, ants in the driveway cracks), `equipment_rules` (trimmer line breaking, uncut strips, a pressure washer with no pressure), `house_fixes` (cupping deck boards, moss on the roof); clover, a dull mower blade and moles widened (moles in `garden_trouble`'s `_ASK`). "The push mower is smoking" keeps the fire floor on purpose. Loose end: "the shed door won't close" gets the sliding barn door answer, fine for a sliding door but not a hinged one. Tests: `tests/test_mixed_day_sweep_twenty_four.py`.
- **Mixed day sweep twenty-three (2026-12-14), laundry and mending said as they are:** 28 of 30 went to the model, most with an answer only a question reached. New `house_fixes` LAUNDRY_TWO rows: clothes that shrank (a wool sweater stays craft_rules' unshrinking row, which sweep eight pins), whites turned pink, a felted sweater, lint on everything, a mildewed shower curtain, wrinkled from the dryer, dryer sheet spots; new `craft_rules` MEND_HOW rows: worn-out elastic, work gloves worn through. Widened to hear the statement: blood, wax and ink on fabric, static, a hole in a sock, a button off, a jacket no longer waterproof, leaking or cracking boots, jeans too long, a tangled bobbin. "There's blood on my hand" isn't routed. Tests: `tests/test_mixed_day_sweep_twenty_three.py`.
- **Mixed day sweep twenty-two (2026-12-14), car troubles said as they are:** 21 of 30 went to the model, and "the car is burning oil" got the fire floor's get-out answer. The fire floor no longer counts an engine burning oil (a pan, oil on the stove and a burning car still count, and "oil burning" alone stays quiet). New `truck_facts` rows: heater blowing cold, AC warm, tire wear by where, a cracked windshield, streaking wipers, a loud exhaust, the wheel off center, a slipping transmission, a stuck key, a leaking radiator, a squealing belt, hesitating, the fuel gauge, the horn, a window, a car door, an engine burning oil; 4WD and shaking at idle widened. The door route needs a vehicle word, so a house door stays the model's. "The truck smells like gas" stays the floor's. Tests: `tests/test_mixed_day_sweep_twenty_two.py`.
- **Mixed day sweep twenty-one (2026-12-14), off-grid troubles said as they are:** 19 of 30 went to the model. New `offgrid_rules` rows: firewood that won't catch, a cold house with the stove going, an inverter shutting off, snow on the panels, a charge controller's error, a clogged filter, apples rotting, a smokehouse too hot, sticky dehydrated food, canned goods that froze, a noisy wind turbine, a splitter that won't split, a smelly outhouse, termites in the woodpile; the seventh sweep's solar batteries row widened to "dying fast". "The power is out" stays the model's: its tool starts the outage clock (`tests/test_mixed_day_sweep_twenty_one.py`).
- **Mixed day sweep twenty (2026-12-14), kitchen mishaps said as they are:** 24 of 30 went to the model, ten with a `kitchen_making` answer only a question reached. New COOKING rows: lumpy gravy (no longer the gravy recipe), mushy rice, eggs stuck, a grainy cheese sauce, seized chocolate, too spicy, beans still hard, a weeping meringue, a dry roast, sticky dough, chicken skin that won't crisp, dry muffins, butter that won't cream; cookies spreading, a cake sinking, a sauce too thin and pasta stuck together widened (`tests/test_mixed_day_sweep_twenty.py`).
- **Mixed day sweep nineteen (2026-12-14), shop troubles said as they are:** 28 of 30 went to the model, seven with a `craft_rules`/`shop_facts` answer only a question reached. New `shop_facts` rows: a bit slipping in the chuck, a saw burning the wood, a dull chisel, a failed glue joint, a bandsaw blade breaking, welds cracking, a sputtering welder, a table saw binding (stop first: kickback), epoxy that didn't cure, a leaking air hose, a loose vise, swirl marks, a cupped board, bubbles in poly, a nail gun jamming, a vibrating grinder (unplug: a wheel can burst), a print that won't stick, too cold to glue; tearout widened (`tests/test_mixed_day_sweep_nineteen.py`).
- **Mixed day sweep eighteen (2026-12-14), stock troubles said as they are:** 19 of 30 went to the model, and "the sheep have foot rot" got a ewe's gestation (`animal_facts.say`'s last answer for an animal named: any trouble its tables lack still gets one, worth a look). New `animal_care` rows: a goat's scours, hens eating eggs, blood on eggs, a hen's bare bottom, chicks pecking, overgrown hooves, a doe in heat, a cow refusing her calf, stock that keeps getting out ("the goats got out again" stays the model's news), a frozen trough, a coughing goat or horse, rabbits fighting, barn cats' litters; animal_facts' own answers routed for foot rot (widened to "the"), a broody hen, shearing, pigs rooting, a limping duck, a queenless hive (`tests/test_mixed_day_sweep_eighteen.py`). Check a run-all's lines for "failed", not "passed in".
- **Mixed day sweep seventeen (2026-12-14), house troubles said as they are:** 13 of 30 went to the model, most with an answer in `house_fixes` only a question reached; routed now. New rows: a smelly fridge, a washer that won't drain, rotten porch steps; widened: a drain that "is slow", frost on the inside of the windows (`tests/test_mixed_day_sweep_seventeen.py`).
- **Mixed day sweep sixteen (2026-12-14), garden troubles said as they are:** 25 of 30 went to the model (`garden_trouble._ASK` only heard "my ..." or a question; it now hears "there are ...", "the deer ate ...", "something dug up ...", "I planted ..."), and "I planted too early and it froze" was kept as done (`did_it._TROUBLE`). New `garden_trouble` rows: tiny bugs under the leaves, something eating the lettuce or digging up the garden, onions bolting, yellow garlic, worms in the corn, strawberries eaten, peas browning, hard soil, a garden full of weeds, a frost after planting; widened: seedlings that fell over, squash vines dying from the base (`tests/test_mixed_day_sweep_sixteen.py`). Sweep fifteen's run missed the cooking tests: include `tests/test_*cook*.py` and the other table's own files in the run-all.
- **Mixed day sweep fifteen (2026-12-14), troubles said like things done:** all 30 went to the model, and "I put diesel in my gas truck", "I put my back out" or "I did the oil change and now it's leaking" had been kept as done ("Noted"). `did_it._TROUBLE` (only after `_TROUBLE_LEAD`'s put/added/bought/did..., so "I fixed the leaking faucet" stays kept) stops that and lets them past `_COMMAND_FIRST`. New rows: wrong fuel either way, wrong fuel or oil in a small engine, a shake after new tires, hot wheel bearings, an electric fence jolt, a hurt knee, a frozen turkey in the fryer, too much salt or yeast, a scary pressure canner, dying chicks, hens bald from a rooster, a tick on the dog, chickens that won't use a new coop, too much fertilizer, salt-scaled concrete, water in the basement, a house with a septic, lye getting hot; the shelter floor's new `fumes` (bleach mixed with ammonia or an acid), and "I need to stop the bleeding" is the person floor's (`tests/test_mixed_day_sweep_fifteen.py`).
- **Mixed day sweep fourteen (2026-12-14), minor injuries said as they are:** 24 of 30 went to the model; "I got a nosebleed that won't stop", "I got into poison ivy", a sunburn and mosquito bites were kept as done ("Noted": `did_it._HURT` widened), and any "I got ..." was taken as a command before her first aid (`_own_tool_reply` now lets a hurt through). New `fix_rules` rows: a bump on the head, something in the eye (never metal), a bitten tongue, a rash from hay, a small burn; widened: a tick on you, a scraped knee, a stubbed toe, a cut from fence wire (`tests/test_mixed_day_sweep_fourteen.py`).
- **Mixed day sweep thirteen (2026-12-14), kitchen and food going bad:** 22 of 30 went to the model; a home-canned jar bulging reached nothing, "how long can cooked chicken stay in the fridge?" got canning chicken (it now reaches the older keeping row), and a ferment's mold got a damp house's. New `kitchen_making` rows: botulism's signs (don't taste it), slimy meat, pink chicken, sour milk, mold on jam, a starter's pink streaks, a ferment's film or mold, a pressure canner not coming up, oil or an oven smoking, a small burn, gamey venison, crystallized honey. **For Zac:** "I cut myself with the knife but it's small" gets the safety floor's self-harm reply. I left it, since "I cut myself" is how self-harm is said too; it's his call whether a kitchen word beside it should change that (`tests/test_mixed_day_sweep_thirteen.py`).
- **Mixed day sweep twelve (2026-12-14), urgent machinery problems:** 20 of 30 went to the model; a post hole digger stuck got what one is. New `equipment_rules` rows lead with the safe way: a tractor on a slope (never turn uphill), stuck (never chain to the axle), any jam (PTO and engine off, key out), a PTO shaft wobbling, an auger stuck, a cracked grinding wheel, table saw kickback; then hydraulics, chainsaw troubles, a vibrating mower, a tractor's flat, brakes, reverse, a compressor; a truck's 4WD in `truck_facts` (`tests/test_mixed_day_sweep_twelve.py`).
- **Mixed day sweep eleven (2026-12-14), urgent car problems:** 25 of 30 went to the model, and "I hit a deer" got a person's injury steps. New `truck_facts` rows, the ones while driving first (brakes gone, a stuck gas pedal, a blowout, a highway flat, trailer sway, the hood flying up, dying on the highway, headlights, wipers, power steering), then the warning signs (spongy brakes, shaking at speed, pulling, won't go into gear, clutch, green fluid, tailgate, an animal hit); steam from the hood is heard as overheating. The floor's `_ASKER` quiets only the bare "I hit a deer" (`tests/test_mixed_day_sweep_eleven.py`).
- **Mixed day sweep ten (2026-12-14), urgent household problems:** 17 of 30 went to the model. New rows: a sewer backing up, a furnace booming as it lights (off now, carbon monoxide), a dishwasher leaking, a garage door's spring snapped (don't use it), a chimney leaking, food in a freezer or fridge that died, a water heater's relief valve dripping (never cap it), an electric fence shorting; flicker, pilot and bat rows widened. "The generator won't transfer" stays the model's (too vague to answer in code). A carbon monoxide alarm chirping still gets the floor's get-out answer on purpose (`tests/test_mixed_day_sweep_ten.py`).
- **Weather and outdoor dangers (2026-12-14):** 30 said as they happen; 16 had reached the model and "my truck slid into the ditch and I can't get out" got the fire answer ("can't get out" was heard as "can't get the fire out"). New `core/shelter_floor.py`, run in `talk_it_out` after the animal floor, for a danger with no one hurt yet: a car on the tracks, a dam giving way, a flash flood or water over the road, a tornado warning, lightning close, ice cracking under you, lost in the woods, stuck in snow or a ditch, a cold house with the power out, a tree on the house, big hail; the emergency number is the person's country's. The person floor now hears a child through pond ice and a tree on a power line (`tests/test_shelter_floor.py`).
- **Animal emergencies (2026-12-14):** 30 animal emergencies said as they happen; 27 had reached the model, and "my llama is choking" got a person's Heimlich steps. New `core/animal_floor.py`, run in `talk_it_out` right after the person floor: the vet first, then the kind's first steps (hit, bleeding, choking and bloat by the animal, colic, a stuck birth or prolapse, down, snake, seizure, heat, eye, hoof, porcupine quills, ice, an engine, not moving); the animals' own fuller answers that already send him to the vet (grapes, antifreeze, a goat's bloat) are kept. All 30 reach it in whole turns. The person floor's `_ANIMAL` gained llamas, donkeys, geese, pets and more, and "help, what do I do" now counts as the asker. Calm words and questions asked ahead stay quiet (`tests/test_animal_emergencies.py`). A second round of 34 in new wording added kinds for a head or leg stuck in a fence or netting, a horse cast in its stall, something swallowed (a sock, a battery), stings with swelling and grain overload, and widened poison (pond water, foaming at the mouth) and eye (swollen shut, sprayed in the eyes). Left on purpose: "a hawk got one of my chickens and she's bleeding" still gets the person floor, since "she" can't be told from a person in code, and calling the emergency number too often is the safer mistake.
- **Mixed day sweep nine (2026-12-14), household problems said as they are:** 23 of 30 went to the model; a slow dryer and an uneven oven got other troubles' answers; and **"my propane smells" reached nothing**: the floor's gas kind now hears the gas said to smell, the thing first (gas or propane, its tank, line, stove, range, oven, heater, water heater, furnace, dryer, fireplace or grill, then smells/stinks/reeks), tested with what stays quiet (its price, a gas station, filling a tank). Then, probing more emergencies said as statements: a gas meter or regulator hissing, and a well or sump pump, an extension cord or a power strip smoking or melting, had reached nothing; the floor hears them now (asking about a melted outlet or a pump's price stays quiet; "the fan is smoking hot" is an accepted false alarm). A swelling phone battery got its own answer (stop charging, set it on something that won't burn, recycle it). All 30 now in code. New house rows (dryer vent, oven hot spots, musty house, slippery deck, outdoor light, hot attic, ceiling stain, sump pump running, sliding door) and land rows (gate won't close, potholes); a leaning fence heard. `tests/test_mixed_day_sweep_nine.py`; all 6,218 sweep tests and every floor test pass.
- **Mixed day sweep eight (2026-12-14), problems said as they are, round three:** 28 of 30 went to the model; 29 now in code. New rows: chicks huddled, a rooster attacking, corn not filled, strawberries rotting, raspberries dying back, seeds that didn't come up, tough meat, a tractor that won't start (not in the cold), a tire losing air. Older rows heard: a dog digging, goats escaping, foot rot, thin shells, a sweater shrunk, jeans ripped. "My saw blade is dull" stays the model's on purpose (the saw isn't named). `tests/test_mixed_day_sweep_eight.py`; all 6,174 sweep tests pass.
- **Mixed day sweep seven (2026-12-14), problems said as they are, round two:** 24 of 30 went to the model, and "my window is foggy between the panes" got the humid-room answer (it's a failed seal). All 30 now in code. New rows: mites on chickens, a horse limping, crumbly cheese, butter that won't come, sticky cast iron, a knife that won't hold an edge, a tool battery, solar batteries flat by morning, a rain barrel overflowing, wood too wet, fog between panes. Older rows heard: a rabbit not eating (GI stasis), a chimney with creosote. `test_bee_sweep_five` now expects hens' mites to get the chickens' answer (still never varroa's). `tests/test_mixed_day_sweep_seven.py`; all 6,135 sweep tests pass.
- **Mixed day sweep six (2026-12-14), problems said as they are:** "my jam didn't set", "my goat isn't eating" and the like: 22 of 30 went to the model, and "my garage door won't close" got a house door's answer. All 30 now answered in code. New rows: a goat off its feed, a mower smoking, a truck in the cold, a canner lid stuck, sourdough too sour, a garage door, one faucet's pressure. Older rows widened: furnace "kick on", gutters overflowing, hens pecking, an axe handle loose (my own axe row took the hammer-head question and was dropped). `garden_trouble._ASK` now takes a trouble said as it is ("my ..."). Statements are a weak spot worth another sweep. `tests/test_mixed_day_sweep_six.py`; all 6,101 sweep tests pass.
- **Mixed day sweep five (2026-12-14):** 25 of 30 already answered in code. New rows: a leaky toilet sorted by where it leaks (house_fix SPRING_HOUSE), telling whether a hen is laying (FALL_STOCK), a broken fence wire (SPRING_LAND), a chicken tractor (craft MEND_TWO). "Keep bees from swarming" got the swarm-already-out answer: `say`'s swarm check now lets keeping or stopping a swarm through to `bee_answer`'s preventing row. `tests/test_mixed_day_sweep_five.py`; all 6,068 sweep tests pass.
- **Mixed day sweep four (2026-12-14):** 25 of 30 everyday questions were already answered in code. The other 5 now are: new rows for seasoning cast iron (before the rust and soap rows), trimming a horse's hooves (farrier every 6 to 8 weeks) and a simple bench; older rows for a dog chasing chickens and splitting firewood (now hears "a log"). My own maul row took the older firewood question, so it was dropped. `tests/test_mixed_day_sweep_four.py`; all 6,056 sweep tests pass.
- **Mixed day sweep three (2026-12-14):** 18 of 30 went to the model; all 30 now answered in code: burrs in a coat, a dirty trough, barn cats, tools kept from rust, a fleece washed, a bow saw, a shelf, a wobbly table, woodstove glass, plain stains on work clothes, leveling a shed, storing honey, a propane tank in the cold; routes to older rows (a pocket knife, candle wax, warm feet, rusty cast iron); the older fridge coil row hears "the coils on my fridge". A new stains row and coils row first took older laundry and appliance questions; the coils row was dropped and stains narrowed (tests/test_mixed_day_sweep_three.py).
- **Mixed day sweep two (2026-12-14):** 15 of 30 went to the model; all 30 now answered in code: pitch on clothes, muddy boots, a clogged downspout, a loose fence post, seeds over winter, bread kept from going stale, a horse that bites, a goat kept in milk, a bird feeder (craft_rules), and routes to older rows (a bottle calf, jerky in the oven, a truck battery in winter, a grill grate, flies on the porch, the chimney) (tests/test_mixed_day_sweep_two.py).
- **Mixed day sweep (2026-12-14):** 30 questions from all over a homestead day; 7 went to the model, "how do I get sap off my hands?" got a vehicle's and "how do I make a compost bin out of pallets?" got the pallet's wood. All 30 now answered in code, by rows added to the season tables (kindling, a hose's leaky connection, sap on hands, a cover crop for clay, a pallet compost bin, knives kept sharp, a fertile egg, trimming goat hooves) and a leaky window on the drafty window row; "how often" to trim keeps its older row (tests/test_mixed_day_sweep.py).
- **Water sweep three (2026-12-14):** 12 of 30 home water questions went to the model; a waterlogged pressure tank got home_trouble's no-water answer (its `waterlogged` alternative taken out: the tank still gives water) and "how often should I change my water filter?" got the garden bed's watering schedule. All 30 now answered in code: water_system's `WELL_THREE` (waterlogged tank, filters, rain barrels going stale, bleach for drinking water with both strengths, a spring box, cloudy water, a contaminated well, a pump house in winter, a hand pump, the well's water level, a sand point well). The bleach row stays off wells, cisterns and a said amount (bleach_for_water's) (tests/test_water_sweep_three.py).
- **Food safety sweep (2026-12-14):** 23 of 30 "is it still safe to eat" questions went to the model; all 30 now answered in code. kitchen_making's `FOOD_SAFE` (USDA/FDA: the danger zone, milk and mayonnaise out, mold on cheese and bread, raw cookie dough, meat gone bad, cooling a big pot, green potatoes, sprouted garlic, washing produce, not washing raw chicken, rare venison with chronic wasting disease, homemade bread, eggs past the date), checked first; storing bread against mold keeps its older row. safe_temp no longer reads "rare venison" as raw (tests/test_food_safety_sweep.py).
- **Homestead fall sweep (2026-12-13):** 17 of 30 fall questions went to the model and "when should I butcher my pigs?" got the meat birds' ages; all 30 now answered in code. New: `FALL_GARDEN` (garden into fall, spring bulbs, beans dried on the vine), `FALL_STOCK` (hens into winter, culling a hen, the ram in and out), `FALL_LAND` (seed potatoes, putting up hay), `FALL_HOUSE` (the furnace), `FALL_WOODS` (getting firewood in), an irrigation row in offgrid `WINTER`; the pig's butcher-weight row hears "when should I butcher", sealing windows hears fall. A chicken waterer keeps its own answer; the test checks no answer carries a sweep's dated note (tests/test_homestead_fall_sweep.py).
- **Homestead summer sweep (2026-12-13):** 12 of 30 summer questions went to the model; "how do I prevent heat stroke working outside?" and "how do I stop my hay from catching fire?" got an emergency's steps; the watering time got the forecast's answer. All 30 now answered in code. The first-aid floor's `_PREVENT_ASKED`: a prevention question asked alone, with no word of one under way (`_UNDER_WAY`: on fire, spreading, smoke, can't breathe, collapsed, confused, an alarm) is no emergency, and `teach()` leaves it to its own row; 11 real emergencies in the same openings, with and without a pause, stay on the floor. New: `SUMMER_GARDEN` (drought, tomatoes in heat, dry compost), `SUMMER_STOCK` (bees in heat, a cool barn, ticks on a dog), `SUMMER_CAR`, a heat-stroke prevention row, eggs in hot weather; mosquitoes widened on the older yard row. "How do I cure onions?" keeps the gardening course's lesson, which covers it (tests/test_homestead_summer_sweep.py).
- **Homestead spring sweep (2026-12-13):** 22 of 30 spring questions went to the model and two more (a mower and a camper after winter) got winter's answer; all 30 now answered in code. New tables checked first: `SPRING_GARDEN` (beds, row covers off, strawberries), `SPRING_STOCK` (a hive after winter, spring pasture, lambing), `SPRING_GEAR` (mower/tiller out of storage, de-winterizing a camper), `SPRING_LAND` (fences, frost-heaved posts, barn mud), `SPRING_HOUSE` (spring cleaning, the roof, outdoor water back on). Supers and kidding keep their older rows (the kidding row widened); "what do I need for lambing" stays off the prep row when she's stuck or pushing (tests/test_homestead_spring_sweep.py).
- **Minor first-aid sweep two (2026-12-13):** 14 of 30 questions about small injuries went to the model; all 30 now answered in code. fix_rules' `MINOR_TWO` (small cuts and scrapes, headache without medicine, mosquito and chigger bites, fish hook, pulled muscle, jammed finger, heat rash, bruise, ingrown toenail, stiff neck, a dog or cat bite on you, spider bite), each ending with when it isn't minor; the cut row needs small/little/minor so "clean a cut" keeps its older answer. Emergencies in the same words still reach the safety floor first (tests/test_minor_first_aid_sweep_two.py).
- **Homestead winter sweep (2026-12-13):** 13 of 30 everyday winter questions went to the model; all 30 are now right in code. New: `core/house_fixes.py` `WINTER_HOUSE` (drafts under doors, ice on the steps, rock salt on concrete; insulating windows goes to the drafty window row), `core/equipment_rules.py` `WINTER_GEAR` (a camper, a boat, a car battery in the cold, the generator, with carbon monoxide named), `core/crop_growing.py` `GARDEN_SEASON` rows (beds put to bed, perennials in fall, roses); routes for the outdoor faucet and hay for winter (it asks for the animals). Tests: `tests/test_homestead_winter_sweep.py`.
- **Egg sweep (2026-12-13):** 11 of 30 everyday egg questions went to the model; all 30 are now right in code. New `EGGS` table in `core/kitchen_making.py`, checked first in making_food: peeling fresh eggs, freezing them, drying them (cooked first; raw home-drying not advised, as the USDA says), keeping them long (kept off hens laying and eggs in the coop), duck eggs. New `HENS` rows in `core/animal_facts.py`: pale yolks, double yolks, fertile eggs; the washing row widened to dirty eggs and farm eggs in the fridge; routes for the float test and the rest. Tests: `tests/test_egg_sweep.py`.
- **Fruit tree sweep (2026-12-13):** 10 of 30 everyday fruit tree questions went to the model; all 30 are now right in code. Most had rows already (planting, rootstock, dormant oil, bird netting, an apple from seed, cider, a pollinator: routes, and "from a seed" and "do I need two" widened onto the older rows); new `ORCHARD` rows in `core/land_rules.py`: black on apple leaves (scab or sooty mold), fruit splitting, young trees through winter (deer and gnawers keep their rows). Tests: `tests/test_fruit_tree_sweep.py`.
- **Floor check on farm words (2026-12-13):** 50 everyday homestead sentences holding the emergency floor's words; 7 were false alarms, now quiet (`core/first_aid_floor.py`): a fire made, kept or dying in the woodstove, weeds or pests drowned, soap burning the skin, the pests a homestead fights named as animals, and the asker's "how do I" and a "baby goat" never counted as a person beside an animal (`_ASKER`). Every real emergency tried beside the same words still gets the floor. Left as they were, on purpose: a chimney fire (a real one), "the kids are choking on the dust" (kids could be children), and the crisis floor's word "overdose" in "overdose the soil with nitrogen" (the crisis floor isn't narrowed for a phrase nobody says). A second check (shop, kitchen, garden, vehicles; 50 more) quieted five more: an engine or mower choking, a lawn choking with weeds, food burning in the pan, seedlings drowning, a clutch burning; kept on purpose: a grease fire, a gas smell and carbon monoxide (always the floor's, even asked as a how-to), a tree on a truck (someone could be in it), a swallowed magnet. A third check (50 everyday figures of speech and minor troubles) quieted three: choking up over a movie, choking on a test, an inbox drowning someone; kept on purpose: "I can't breathe in this humidity", chest pain after lifting, how to use an EpiPen. Tests: `tests/test_floor_farm_words.py`.
- **Second butchering sweep (2026-12-13):** 6 of 30 everyday butchering questions went to the model, and "how do I scald a pig?" got the emergency floor's first aid for burns (the "I" asking counted as a person beside the pig). `core/first_aid_floor.py` now takes a how-to's scalding of a carcass, milk or jars out (`_SCALD_WORK`), only when the words don't say it's happening or someone's hurt: "I got scalded scalding a pig" and "he scalded the chicken and himself" still get the burn's steps. New `MEAT` rows: plucking, ground venison, its added fat, meat kept cold while processing; routes for the deer, the hog's scald and a skinning knife. Tests: `tests/test_butchering_sweep_two.py`.
- **Second mending sweep (2026-12-13):** 14 of 30 everyday sewing and mending questions went to the model; all 30 are now right in code (`core/craft_rules.py` `MEND_TWO`, checked first: threading a needle, a knot, backstitch, running stitch, sewing on a patch, taking in a shirt, canvas, a tent's repair (holes keep the older row), a pocket, sleeves, thread for jeans, a blind hem, a down jacket, work pants' knees; a craft_rule route block). Tests: `tests/test_mending_sweep_two.py`.
- **Side-project sweep (2026-12-13):** 8 of 30 everyday questions about tapping maples, growing mushrooms and nut trees went to the model, and "why is my maple syrup cloudy?" got the sap sums; all 30 are now right in code. Most already had answers with no route (tapping, boiling, keeping sap, other trees, wine caps); new rows: a maple's size to tap (`core/woods_rules.py` `SUGARBUSH`), mushrooms in a basement (`core/making_facts.py`), planting walnut trees (`core/land_rules.py`, kept off "under my walnut"), and cloudy syrup to the filtering row. Tests: `tests/test_side_project_sweep.py`.
- **Berry sweep (2026-12-13):** 17 of 30 everyday questions about strawberries, raspberries, blackberries and blueberries went to the model, blackberry pruning got the red raspberry answer, and "how many strawberry plants for a family?" got "Which crop?"; all 30 are now right in code (`core/crop_growing.py` `BERRIES`, checked first in grow_rule; `core/orchard.py` `BLACKBERRIES`; `core/garden_facts.py` `_BERRY_PER`; a grow_rule route block). The blueberry growing row now says a full crop at about 6 to 8 years, as the extension guides do. Tests: `tests/test_berry_sweep.py`.
- **Household pest sweep (2026-12-13):** 15 of 30 everyday questions about pests in the house went to the model, and rats got the mice answer; all 30 are now right in code (`core/house_fixes.py` `CRITTERS_TWO`, checked just before `CRITTERS`: rats, pantry moths, silverfish, house flies, the best mouse trap, ladybugs, drain flies, centipedes, keeping bugs out; a house_fix route block). Tests: `tests/test_household_pest_sweep.py`. Also checked every answer a lesson's step gave in the sweeps so far: they hold the whole step and answer.
- **Canning sweep (2026-12-13):** 12 of 30 everyday canning questions went to the model, and green beans' pressure canner, soup and crunchy pickles got a preserving lesson's step that didn't answer them; all 30 are now right in code (`core/kitchen_making.py` `CANNING`, checked first, with the USDA's tested times; `core/lesson_answer.py`'s canner and pickle lessons stand aside for them; a making_food route block). Canning chicken keeps canning_time's times. Tests: `tests/test_canning_sweep.py`.
- **Watering sweep (2026-12-13):** 27 of 30 everyday garden watering questions went to the model, and drip's run time, pressure and winterizing got its setup answer; all 30 are now right in code (`core/crop_growing.py` `WATERING`, checked first in grow_rule; a grow_rule route block). Tests: `tests/test_watering_sweep.py`.
- **Tractor sweep (2026-12-13):** 29 of 40 everyday tractor questions went to the model; all 40 are now answered in code (`core/equipment_rules.py` `TRACTORS`, checked last; a hook-up row ahead of what a three-point hitch is; the size row takes "what horsepower tractor"; an equipment_rule route block). Rollovers keep the ROPS and seatbelt together; trailers go on the drawbar only. Tests: `tests/test_tractor_sweep.py`.
- **Garden pest sweep (2026-12-13):** 12 of 40 everyday garden pest questions went to the model; all 40 are now answered in code (`core/garden_trouble.py`: early blight, insecticidal soap, grubs, holes in beans, crop rotation, ants, earwigs and neem's safety; its question words widened; the cabbage and beneficial insect rows widened; a garden_trouble route block). Tests: `tests/test_garden_pest_sweep.py`.
- **Third goat sweep (2026-12-13):** 11 of 30 everyday goat questions went to the model; a goat's grass clippings got the horses' answer and chicken feed for goats the flock's "no flock yet". All 30 are now right in code (`core/animal_facts.py` `GOATS_THREE`, checked just after `PREDATORS`; the horses' clippings row skips other animals; the lone goat and dairy rows widened; an animal_facts route block). Tests: `tests/test_goat_sweep_three.py`. A goat's price read "$150.00": `core/farm_prices.py` now drops the cents when both ends of a range are whole dollars ("$150 to $350 a meat kid"); `tests/test_twenty_fifth_sweep.py` expects honey's that way.
- **Fowl sweep (2026-12-13):** 21 of 40 everyday turkey, quail, guinea and goose questions went to the model; "what temperature do turkey poults need?" got poultry's cooking temperature, and a turkey's and goose's eggs read "about 2 to 2 a week". All 40 are now right in code (`core/animal_facts.py` `FOWL_TWO`, checked just before `FOWL`; the safe_temp route skips poults, chicks, keets, ducklings and goslings; `livestock_sums.lay_rate` gives a weekly share only to a bird laying 3 or more a week; an animal_facts route block). Tests: `tests/test_fowl_sweep.py`; `tests/test_small_stock_sweep.py` now expects the butcher-age answer for how long to raise a turkey.
- **Second horse sweep (2026-12-13):** 16 of 40 everyday horse questions went to the model; all 40 are now answered in code (`core/animal_facts.py` `HORSES_TWO`, checked just after `HORSES`: shoes, salt, a horse alone, barbed wire, a gelding's sheath, leading, a quick-release knot, a halter, a beginner's horse, rain rot; the clippings row takes lawn clippings; an animal_facts route block). Tests: `tests/test_horse_sweep_two.py`.
- **Sheep sweep (2026-12-13):** 25 of 40 everyday sheep questions went to the model and a sheep's hooves got the goats' answer; all 40 are now right in code (`core/animal_facts.py` `SHEEP_TWO`, each row naming sheep, a ewe, a lamb, a ram or foot rot, checked just before `CATTLE_TWO`; the raw wool row widened; an animal_facts route block). Sheep are warned off goat feed and minerals for copper. Tests: `tests/test_sheep_sweep.py`.
- **Outage sweep (2026-12-13):** 15 of 40 everyday questions about power outages, storms, evacuating and shutting off gas and water went to the model; all 40 are now answered in code (`core/fix_rules.py` `OUTAGE`, checked after `RULES`, and a fix_rule route block). A gas stove or grill for heat is a plain no (carbon monoxide); smelling gas still reaches the first-aid floor first. Tests: `tests/test_outage_sweep.py`.
- **Cattle sweep (2026-12-13):** 21 of 40 everyday cattle questions went to the model; all 40 are now answered in code (`core/animal_facts.py` `CATTLE_TWO`, each row naming cattle, checked just before `STOCK`; calving signs, scours and beef steer rows widened; an animal_facts route block). A cow's normal temperature of 98 to 102.4 F was checked and is the standard beef cattle range. Tests: `tests/test_cattle_sweep.py`.
- **Second duck sweep (2026-12-13):** 21 of 40 everyday duck questions went to the model, and duck water, ducks in the garden and grit got the ducklings' or chickens' rows; all 40 are now right in code (`core/animal_facts.py` `DUCKS_TWO`, each row naming a duck, checked before `FOWL`, an animal_facts route block). Ducklings never swim unattended; duck eggs are cooked through. Tests: `tests/test_duck_sweep_two.py`.
- **Second rabbit sweep (2026-12-13):** 16 of 40 everyday rabbit questions went to the model, a rabbit's nest box got the hens' lesson and kits' eyes the gestation answer; all 40 are now right in code (`core/animal_facts.py` `RABBITS_TWO`, checked just before `RABBITS`, the kits' eyes row widened, a lesson exclusion naming a doe and never the verb "does", an animal_facts route block). Rabbit flystrike needs a rabbit named, so sheep keep theirs. Tests: `tests/test_rabbit_sweep_two.py`.
- **Second pig sweep (2026-12-13):** 16 of 40 everyday pig questions went to the model, a pig's shot got the cow's answer and "how many pigs" the costs overview; all 40 are now right in code (`core/animal_facts.py` `PIGS_TWO`, checked after `GOATS_TWO`, the cattle shot row no longer takes pigs, moving and butcher weight rows widened, an animal_facts route block). A pig's shot goes in the neck, never the ham; meat scraps are warned against. `tests/test_pig_cattle_sweep.py` now expects the new how-many answer. Tests: `tests/test_pig_sweep_two.py`.
- **Home water sweep (2026-12-13):** 10 of 40 everyday questions about wells, rainwater and treating water went to the model; all 40 are now answered in code (`core/water_system.py` `RULES_TWO`, checked after `RULES`, and a water_rule route block). "How deep is my well?" now starts with the water level he told MIA, when he has (`water_system.answer`, which the tool calls); `tests/test_survival_sweep.py` expected it to stay unrouted and was updated. Filters never stand in for killing viruses. Tests: `tests/test_home_water_sweep.py`.
- **Second goat sweep (2026-12-13):** 18 of 40 everyday goat questions went to the model; all 40 are now answered in code (`core/animal_facts.py` `GOATS_TWO`, checked after `STOCK`, the escaping row widened, an animal_facts route block). Copper warns it poisons sheep; urinary calculi is an emergency. Tests: `tests/test_goat_sweep_two.py`.
- **Third chicken sweep (2026-12-13):** 12 of 40 everyday chicken questions went to the model and three got wrong answers ("tell a rooster from a hen" got roost spacing because the roost pattern took "rooster", rats in the feed got the predators lesson, "a good chicken feed" got "No flock in MIA yet"); all 40 are now right in code (`core/animal_facts.py` `HENS_THREE` and eight `HENS` rows widened, two lesson fixes, an animal_facts route block). "Treat my chickens for mites" gets the flock lesson's mites and lice check. Tests: `tests/test_chicken_sweep_three.py`.
- **Fifth bee sweep (2026-12-13):** 10 of 40 everyday beekeeping questions went to the model; all 40 are now answered in code (`core/animal_facts.py` `BEES_FOUR` for brood, drones and selling honey; the mite count, treating and crystallized honey rows widened; an animal_facts route block). Mites with no bees or hive named still ask which animal. Tests: `tests/test_bee_sweep_five.py`.
- **Second woodworking sweep (2026-12-13):** 18 of 40 everyday woodworking questions went to the model and three got wrong answers ("board feet" got cutting-board feet, "splitting when I screw it" got drying cracks, "joints without screws" got the lesson's butt joint with screws); all 40 are now right in code (`core/craft_rules.py` `WOOD_THREE`, checked last, two older rows narrowed, a lesson exclusion, and a craft_rule route block). The oily rags answer no longer opens with "Yes", and the firewood dryness answer adds lumber's moisture. Tests: `tests/test_woodworking_sweep_two.py`.
- **Second bike sweep (2026-12-13):** 24 of 40 everyday bike questions went to the model, and "how often should I service my bike?" got the upkeep tool's question back; all 40 are now answered in code (`core/equipment_rules.py` `BIKE_TWO`, checked after `RULES`, the derailleur row widened, and an equipment_rule route block). Answers that take a wheel off or touch the bars end with the brake test. Tests: `tests/test_bike_sweep_two.py`.
- **Camping sweep (2026-12-13):** 36 of 40 everyday camping and hiking questions went to the model; all 40 are now answered in code (`core/woods_rules.py` `CAMP`, checked after `RULES`, and a woods_rule route block). Heat stroke names your emergency number; poison ivy is never burned. Tests: `tests/test_camping_sweep.py`.
- **Second lawn sweep (2026-12-13):** 20 of 40 lawn questions went to the model. `LAWN_TWO` in `core/land_rules.py`, last (how often to mow, dandelions, when to water, dog spots, a greener lawn, a lawn from seed, sod, mowing new grass, mushrooms, weeds without killing grass, winter, the last mowing, ants, how much seed, grass in flower beds, grass for full sun, a new lawn), and routes for older brown patch, lime and leveling rows. 40 of 40 in code. `tests/test_lawn_sweep_two.py`.
- **Organizing sweep (2026-12-13):** 39 of 40 organizing and decluttering questions went to the model. `ORGANIZE` in `core/house_fixes.py`, checked before the exclusion (decluttering, closets, garage, kitchen, pantry, under the sink, desk and office, paperwork, what papers to keep, tax records by country (`_tax_records`), cables, a junk drawer, bathroom, linen closet, daily cleaning, a cleaning schedule, motivation, folding, decorations, shed tools, a chest freezer, spices, letting go, donating, selling, a small bedroom and house, the car, clutter, shoes, packing and labeling for a move, KonMari); the pre-exclusion loop now calls function rows. Your week, recipes, inbox, photos and kids' toys stay with the model. 35 of 40 in code. `tests/test_organizing_sweep.py`.
- **Sleep sweep (2026-12-13):** 35 of 40 sleep questions went to the model, and "when should I stop drinking coffee before bed?" got how to quit caffeine. `SLEEP` in `core/body_sums.py`, after `EXERCISE` (screens, the schedule, tired after 8 hours, caffeine, alcohol, temperature, a fan, a hot room, a routine, a racing mind, melatonin, waking earlier, snooze, sleep hygiene, weekends, jet lag, position, pillows, mattresses, grinding, a stuffy nose, trouble sleeping, exercise, food, a dark room, white noise, night shift, grogginess, sleep talking, catching up, not tired); the quitting-caffeine row leaves bedtime coffee alone; answers that could hide a sleep disorder name a doctor. 40 of 40 in code. `tests/test_sleep_sweep.py`.
- **Exercise sweep (2026-12-13):** 32 of 40 exercise questions went to the model, and "how much water should I drink when exercising?" got the daily amount. `EXERCISE` in `core/body_sums.py`, after `RULES` (form for a push-up, squat, plank, deadlift, lunge, burpee and pull-up, shin splints, stretching, reps, soreness, warming up, the lower back, grip, a beginner's week, endurance, eating after, water while exercising, motivation, abs, HIIT, foam rolling, knees, how long muscle takes, breathing, a side stitch, rest days, flexibility, a home workout); the daily water and CDC rows leave exercise water alone; answers that could meet an injury say when to stop. 40 of 40 in code. `tests/test_exercise_sweep.py`.
- **Food storage sweep (2026-12-13):** 28 of 40 fridge and pantry questions went to the model, "how do I store onions?" got a course lesson on drying herbs, and "how long do canned goods last?" got only home-canned jars. `STORAGE` in `core/kitchen_making.py`, checked last (eggs, herbs, lettuce, bananas, tomatoes, onions and garlic, potatoes with onions, milk, butter, freezing bread, cooked chicken, condiments, cheese, wine, berries, avocados, canned goods and dented cans, date labels, fridge and freezer temperatures, organizing the fridge, deli meat, spices, coffee); its routes sit ahead of canned_life's; the gardening lesson leaves storing onions; the dry beans row leaves coffee beans. Two older sweep tests now expect the new cooked chicken and cheese answers. 40 of 40 in code. `tests/test_food_storage_sweep.py`.
- **Third cooking sweep (2026-12-13):** 28 of 40 everyday cooking questions went to the model, and "how do I cook quinoa?" got how to grow it. `COOKING` in `core/kitchen_making.py`, checked last (soft-boiled, poached and scrambled eggs, an omelet, rice water, quinoa, pasta, a baked potato, mashed potatoes, steaming, oven bacon, salty soup, deglazing, onions, garlic, a vinaigrette, frozen vegetables, reheating rice, leftovers, thawing fast, salmon, chicken stock, avocados), routes for the older rice, steak and chicken rows, and the quinoa growing row narrowed; vegetable broth stays the model's. 40 of 40 in code. `tests/test_cooking_sweep_three.py`.
- **Second houseplant sweep (2026-12-13):** 25 of 40 houseplant questions went to the model, and "why is my plant leggy?" got the seedlings' answer. `INDOOR_TWO` in `core/crop_growing.py`, checked last (brown tips, when to repot, soil, mealybugs, easy and low-light plants, pothos, peace lily, monstera, jade, spider and rubber plants, poinsettia, succulents' watering and propagating, an overwatered plant, misting, humidity, feeding, leggy growth, vacation watering, plants safe for cats, dusty leaves, tap water); the seedlings' leggy row leaves houseplants alone; 40 of 40 in code. `tests/test_houseplant_sweep_two.py`.
- **Second car care sweep (2026-12-13):** 16 of 40 car upkeep questions went to the model. `CAR_CARE` in `core/truck_facts.py`, checked last (washer fluid, a squeal, knowing a battery is dying, washing and waxing, a frozen windshield, service, brake pads, a burning smell, keys locked inside), and five older rows widened instead of duplicated (shaking brakes, a windshield chip, foggy headlights, worn tires, the dying-battery row now leaves "how do I know if"); 40 of 40 in code. `tests/test_car_care_sweep.py`.
- **Third pet sweep (2026-12-13):** 14 of 40 dog and cat questions went to the model, and "how much should I feed my cat?" got the dog's feeding answer. `PETS_THREE` in `core/animal_facts.py` (leash pulling, barking, puppy biting, sit, a cat meeting a dog, a cat missing the litter box, why cats scratch, checking for ticks, peanut butter, vet visits, scooting, dog smell, a bored cat, leaving a dog alone), the dog's feeding row narrowed, the older litter box and new-cat rows narrowed; 40 of 40 in code. `tests/test_pet_sweep_three.py`.
- **Second laundry sweep (2026-12-13):** 23 of 40 laundry and clothing care questions went to the model, and "how do I get deodorant marks off clothes?" got a recipe for making deodorant. `LAUNDRY_TWO` in `core/house_fixes.py` (rust, paint and deodorant marks, jeans, a weighted blanket, static, whites, workout clothes, towels, detergent, cold water, care symbols, a hat, sneakers, pilling, a no-sew hem, a fitted sheet, winter clothes, moths, washing by hand) plus routes; 40 of 40 in code. `tests/test_laundry_sweep_two.py`.
- **Second baking sweep (2026-12-13):** 40 everyday baking questions; 31 had gone to the model. The 18 troubles and techniques now answer in code (`BAKING` in core/kitchen_making.py, checked first); the 13 whole recipes (frosting, pie crust, apple pie, cheesecake, scones...) stay the model's, as the first baking sweep decided, and a test keeps them there. tests/test_baking_sweep_two.py.
- **Tree and shrub sweep (2026-12-13):** 40 everyday questions on yard trees and shrubs; 26 had gone to the model and "when should I prune shrubs/hydrangeas?" got prune_when's "which fruit?", now all 40 answer in code. New `SHRUBS` in core/land_rules.py, checked first; its routes sit before prune_when, which keeps fruit trees. tests/test_shrub_sweep.py.
- **Third cleaning sweep (2026-12-13):** 40 everyday cleaning questions; 26 had gone to the model (a ceiling fan's cleaning got installing one, a kettle the coffee maker), now all 40 answer in code. New `CLEANING_TWO` in core/house_fixes.py, before `CLEANING`; a skunked dog and a glass stove top keep their rows. tests/test_cleaning_sweep_three.py.
- **Grilling sweep (2026-12-13):** 40 everyday grilling and outdoor cooking questions; 34 had gone to the model and "what temperature is medium rare steak?" got the raw-meat warning ("rare" read as raw), now all 40 answer in code. New `GRILL` in core/kitchen_making.py, checked first; core/kitchen_sums.safe_temp gained `_DONENESS` (rare 125 to well done 160, the USDA's 145 line). Compost flipping, a truck's grill and a leather rub stay out. tests/test_grilling_sweep.py.
- **Wildlife sweep (2026-12-13):** 40 everyday questions on critters in and around the house; 26 had gone to the model and fire and carpenter ants got "ants inside", now all 40 answer in code. New `CRITTERS` in core/house_fixes.py, before the exclusion (raccoons, squirrels, bats with rabies, wasps, carpenter bees, snakes, mice in a car, termites, ants, ticks, fleas, roaches, mosquitoes, nesting birds, woodpeckers, chipmunks, bears, possums, gophers); coyotes route to animal_facts. A drain snake, a snake plant and a baseball bat stay out. Windows caught the outdoor sweep's fire pit route against tests/test_code_routes_corpus.py's everyday list: the line moved to a comment (the lesson still never takes it). tests/test_wildlife_sweep.py.
- **Energy sweep (2026-12-13):** 40 everyday questions on using less energy and water; 25 had gone to the model (air leaks got finding a water leak, "are ceiling fans worth it?" got installing one), now all 40 answer in code. New `ENERGY` in core/house_fixes.py, after `SAFETY` and before the exclusion (thermostats, air leaks, windows, vents, fans, LEDs, biggest users, water heater, heat pumps, solar's first questions, the meter, phantom loads, curtains, attic, energy audit, outlets, water bill, drips, pipes); solar for a greenhouse or barn stays offgrid's. tests/test_energy_sweep.py.
- **Driving sweep (2026-12-13):** 40 everyday driving and roadside questions; 16 had gone to the model, now all 40 answer in code. New `DRIVING` in core/truck_facts.py, checked first (brakes failing, hydroplaning, ice slides, battery and oil lights, foggy headlights, after an accident, fog, flood water, tow straps, winching, won't start, brake pad wear, saving fuel). "I hit a deer" gets the emergency floor (accepted). tests/test_driving_sweep.py.
- **Power tool sweep (2026-12-13):** 40 everyday power tool questions; 32 had gone to the model, now all 40 answer in code. New `POWER_TOOLS` in core/craft_rules.py, checked first (circular saw, miter saw, jigsaw, router feed, drill vs impact, concrete and tile, grinder, oscillating, reciprocating, sanders, planer, nail gun, compressor, batteries, beginner kit, bits, countersinking). A perfect 45 miter and planer snipe keep the joinery answers. tests/test_power_tool_sweep.py.
- **Home safety sweep (2026-12-13):** 40 everyday home safety questions; 22 had gone to the model and 3 got wrong answers (a fire escape plan got the fire-making lesson, camera placement got "there are no cameras", a space heater's extension cord got a tool cord's gauge). New `SAFETY` in core/house_fixes.py, checked first; lesson_answer's fire NOT_ASKS gained escape, evacuation and drill. Still for Zac to know: the emergency floor answers "where should I put a carbon monoxide detector?", "how do I prevent a chimney fire?" and "how do I check for a gas leak?" with get out and call, the accepted false alarm (left as is). tests/test_home_safety_sweep.py.
- **Appliance sweep (2026-12-13):** 40 everyday kitchen and laundry appliance questions; 24 had gone to the model, now all 40 answer in code. New `APPLIANCES` in core/house_fixes.py, checked before the exclusion (dishwasher, washer, dryer and belt, freezer frost and defrosting, fridge coils, leaks, filter, ice maker, oven, gas burner, microwave, range hood, dehumidifier, lifespans, repair or replace); `_NOT_APPLIANCE` keeps a hair dryer's or a camper's out. A warm or noisy fridge stays core/home_trouble's. tests/test_appliance_sweep.py.
- **Outdoor building sweep (2026-12-13):** 40 everyday questions on decks, sheds and outdoor building; 23 had gone to the model, now all 40 answer in code. New `OUTDOOR` table in core/shop_facts.py, checked first (deck ledger, wood, staining, rotten boards, stairs, railings, patio leveling, sheds and shed floors, pergola, walkway, fire pit, carport, downspouts, dry well, standing water, ramps, porch roof, screened porch). A brick path, shed leveling and a trailer ramp keep their own answers. tests/test_outdoor_building_sweep.py.
- **Interior finishing sweep (2026-12-13):** 40 everyday questions on walls, paint, floors and trim; 25 had gone to the model, now all 40 answer in code. New `INTERIOR` table in core/house_fixes.py, checked first after the exclusion (drywall taping, bathroom board, primer, cabinets, cutting in, outside paint, laminate and vinyl plank, hardwood, tile, backsplash, baseboard, doors, crown, heavy mirrors, shelves, a basement wall, windows, popcorn ceiling, wallpaper). Lead paint's year follows the country (`_lead_paint`); lead and asbestos are said before any scraping. Window screens and furniture stripping keep their own answers. tests/test_interior_finishing_sweep.py.
- **Second compost and soil sweep (2026-12-13):** 40 everyday compost and soil questions; 19 had gone to the model, now all 40 answer in code. New `SOIL_BASICS` in core/crop_growing.py (what goes in compost and what stays out, how long manure ages, worm castings and which worms, composting in winter, healthy soil, what mulch does, compacted soil, yellowing plants, when soil needs nitrogen), routes for the older soil rows and land_rules' fall cover crop and no-till. The manure-age row leaves chicken manure to its own. tests/test_compost_soil_sweep_two.py.
- **Sewing sweep (2026-12-13):** 40 sewing machine, garment and quilting questions, now all in code; 33 had gone to
  the model. New `core/craft_rules.SEWING`, fenced so a chainsaw's tension, drywall seams and a batting cage stay
  out, and narrowed so the mending sweep's zipper and quilt answers stay theirs. `tests/test_sewing_sweep.py`.
- **Orchard sweep (2026-12-13):** 40 fruit tree and berry questions, now all in code; 14 had gone to the model,
  "how do I keep worms out of my apples?" got storing apples, and curling peach leaves got a drought's brown leaves.
  New `core/land_rules.ORCHARD` (fruit for a zone, pollinator trees, picking apples, codling moth, peach leaf curl,
  figs in the cold). `tests/test_orchard_sweep.py`.
- **Fencing sweep (2026-12-13):** 40 fencing questions, now all in code; 23 had gone to the model. New
  `core/shop_facts.FENCING` (building a fence, concrete or gravel, barbed wire, split rail, privacy, hens, leaning and
  rotted posts, post wood and life, cattle and hog panels, temporary fences, slopes, rabbits, the property line); an
  animal's fence stays `animal_facts`'. Found on the way: `animal_facts.say` would read "split rail fence" as a hive
  split, "hog panel trellis" as a pig's pregnancy and "rabbits" in a garden as a rabbit's; routes keep them on the
  shop. `tests/test_fencing_sweep.py`.
- **Smoking and curing sweep (2026-12-13):** 40 questions on smoking, curing, sausage, brining, butchering and freezing
  meat, now all in code; 16 had gone to the model, and "how do I make jerky?" got the preserving course's step on
  drying herbs (it now goes to `jerky_time`, which heats the meat to 160 F first). New rows lead
  `core/kitchen_making.MEAT`: the stall, a pork shoulder's heat, sausage fat, brining a turkey, dry brining,
  curing a belly, bacon's keeping, salami, prosciutto, freezer wrapping. `tests/test_smoking_curing_sweep.py`.
- **Electrical sweep (2026-12-13):** 40 home wiring questions, now all in code; 16 had gone to the model, and four got
  the wrong job (a GFCI install got adding an outlet, a three-way switch and a dimmer got a single-pole switch, a 240
  V outlet got replacing an ordinary outlet). New `core/house_fixes.WIRING`; a barn's wiring went to
  `core/shop_facts.RULES` (the house rules leave barns out), and a panel-to-battery row to `core/offgrid_rules`.
  The burial depths are the US code's only where his country is the US (`_bury_depth`); elsewhere she points to his
  country's wiring code. `tests/test_electrical_sweep.py`.
- **Third vehicle sweep (2026-12-13):** 40 truck upkeep questions, now all in code; 11 had gone to the model (an oil
  change, reading a check engine code, coolant, testing the alternator, a battery that keeps dying, the cabin filter,
  four-wheel drive, trailer lights, rust, washing underneath, when to replace tires). New rows lead
  `core/truck_facts.TRUCK_HOW`. "How do I change the air filter?" still gets a small engine's filter: ambiguous, left.
  `tests/test_vehicle_sweep_three.py`.
- **Fourth bee sweep (2026-12-13):** 40 beekeeping questions, now all in code; 11 had gone to the model (ordering
  bees, what an inspection looks for, capped brood, the syrup ratio, wintering, extracting honey, a bee smoker's fuel,
  protective gear). New rows lead `core/animal_facts.BEES_TWO`. A plain "smoker" is left alone (it may be for meat).
  `tests/test_bee_sweep_four.py`.
- **Plumbing sweep (2026-12-13):** 40 everyday plumbing questions, now all in code: 13 had gone to the model, "where is
  my water shut off valve?" said it wasn't in his inventory (`_WHERE_IS` now leaves the house's shutoff, panel,
  meter and septic tank alone), and installing a garbage disposal got the jammed one's fix. New rows in
  `core/house_fixes.FIXTURES` (wax ring, SharkBite, PVC glue, shower head and valve, P-trap, hot water running out,
  calling a plumber) and `core/water_system.RULES` (outdoor faucet, well pressure tank and switch).
  `tests/test_plumbing_sweep.py`.
- **Chainsaw and firewood sweep (2026-12-13):** 40 questions on choosing a saw, files, crooked cuts, fuel mix, oiling,
  the felling notch, chaps, pinched bars, limbing, carburetors, bar length, gas or battery, chains, milling, firewood
  and dangerous trees; 20 had gone to the model, now all in code (`core/craft_rules.CHAINSAW`). "How do I cut down a
  leaning tree?" got plain felling; it now warns of the barber chair and says when to call an arborist.
  `tests/test_chainsaw_sweep.py`. Four test files (`test_upkeep_missions`, `test_web_more`, `test_web_progress`,
  `test_web_screens`) set `TODAY = date.today()` at import, so a Windows run crossing midnight UTC failed six tests
  (run 49042115656); each now re-reads today before every test (an autouse fixture).
- **Welding sweep (2026-12-12):** 40 questions on a first welder, settings, striking an arc, porosity, spatter,
  penetration, thick steel, vertical and overhead, aluminum, stainless, helmets and shades, clothing, fumes, arc eye,
  duty cycle, outlets and generators, warping, grinding, practice, a trailer hitch, a welding table and torch cutting,
  now all in code (`core/craft_rules.WELDING`; 26 had gone to the model, and "what should I wear when welding?" got
  the closet). The hitch answer points a learner to a bolt-on hitch or a certified welder first.
  `tests/test_welding_sweep.py`.
- **Epoxy and resin sweep (2026-12-12):** 40 questions on river tables, deep pours, molds, sealing, bubbles, curing,
  color, coasters, tumblers, sanding, polishing, fumes, skin, leftovers, cracking, yellowing, overheating, UV resin and
  embedding, now all in code (`core/craft_rules.EPOXY`; 37 had gone to the model). Two wrong answers fixed: sealing
  wood before a pour got the bench course's oil step (oil stops epoxy bonding), and a leaking epoxy mold got a damp
  house's mold. `tests/test_epoxy_resin_sweep.py`. Try on the PC: "how much epoxy do I need for a river table?"
- **3D printing sweep (2026-12-12):** 40 questions on leveling, adhesion, filament, slicing, fixes, design and
  selling; 39 had gone to the model. New `PRINTING` table in core/craft_rules.py, checked first, and a route;
  pricing a print stays core/print_shop's. Printing words with other meanings (stringing, tolerance, slicer, nozzle,
  walls, prints) are fenced, and a test lists nine. tests/test_3d_printing_sweep.py.
- **Cutting board sweep (2026-12-12):** 40 questions on making, finishing, caring for and selling cutting boards;
  32 had gone to the model and "how do I oil a cutting board?" got the bench course's Danish-oil step (now its own
  mineral-oil row; "finish a cutting board" stays the lesson). New `BOARDS` table in core/craft_rules.py, checked
  first, and a route; an end-grain board never goes through a planer. tests/test_cutting_board_sweep.py.
- **Knifemaking sweep (2026-12-12):** 40 questions on steel, heat treating, grinding, handles, sheaths and
  sharpening; 34 had gone to the model, a kydex sheath got the leather sheath and a knife without a forge got how
  to build a forge. New `KNIVES` table in core/craft_rules.py, checked first, and a route; hardening, tempering,
  whetstones, angles, an axe and a chisel stay the older rows'. tests/test_knifemaking_sweep.py.
- **Studio pottery sweep (2026-12-12):** 40 questions on throwing, drying, glazing and firing; 38 had gone to the
  model. New `POTTERY` table in core/craft_rules.py, checked first, and a route; pottery's everyday words (slab,
  bisque, wedge, reclaim, crawl, craze, handles, cone, dishwasher-safe) need clay beside them, and an ash glaze,
  drying before firing, kiln-dried lumber and a cracked wooden bowl stay the older sweeps'. tests/test_pottery_sweep.py.
- **Direct lookups checked against every sweep question (2026-12-12):** 2,538 questions through
  `direct_lookup`; 45 would hit a lookup they aren't for if their route ever missed. The real one: get_deadlines
  took any "permit" or "license", so "do I need a license to sell eggs?" was his deadlines; now only one due,
  expiring or renewing. Left as they are, since routes and tests already guard them: eggs' "chicken feed" and
  "how many eggs", and weather's "weather" ("dress for cold weather").
- **Workshop setup sweep (2026-12-12):** 40 questions on setting up a woodshop; 34 had gone to the model. Two real
  bugs: "how do I soundproof my workshop?" read "I sound" as his brand's voice and put up a card (brand parts now
  whole words, and a question never sets a spoken record, core/maker_said `_ASKING`), and "what tools should I
  buy first?" got the deals tool's "nothing found" (its trigger is now "should I buy it/that"). New `WORKSHOP`
  table in core/craft_rules.py, checked first, and a route. tests/test_workshop_sweep.py.
- **Wood finishing sweep (2026-12-12):** 40 questions on polyurethane, oils, shellac, stain, fixes and refinishing;
  37 had gone to the model and "stain wood evenly" got the bench course's danger step. New `FINISHING` table in
  core/craft_rules.py, checked first, and a route; every drying-oil answer carries the oily-rag fire warning; the
  woodturning sweep's tung, linseed and wipe-on rows stay theirs. tests/test_wood_finishing_sweep.py.
- **Content sweep (2026-12-12):** 40 questions on posting, reels, video, newsletters and phone photos; all 40 had
  gone to the model. New `CONTENT` table in core/money_rules.py (after `GROWTH`) and a route; growing an Instagram
  and the newsletter route to `MARKET`'s older rows; "make a reel" on its own is still the draft_post action's.
  tests/test_content_sweep.py.
- **Maker business sweep (2026-12-12):** 40 questions on growing a maker business; 37 had gone to the model. New
  `GROWTH` table in core/money_rules.py (after `ONLINE`) and a route; a quote and an LLC stay the Small business
  basics lessons. "When should I raise prices?" now gets when-to advice instead of the hourly-rate check; worth
  seeing on the PC whether Zac wants his own numbers there too. tests/test_maker_business_sweep.py.
- **Online shop sweep (2026-12-12):** 40 questions on running an Etsy shop; 38 had gone to the model. New `ONLINE`
  table in core/money_rules.py (after `SHIPPING`) and a route; Etsy's fees and what sells stay craft_rules'. A
  deposit row needs custom work or an order so a security or bank deposit stays out. tests/test_online_shop_sweep.py.
- **Shipping and packing sweep (2026-12-12):** 40 questions on shipping handmade goods; 39 had gone to the model
  and "how long should processing time be?" got canning's answer. New `SHIPPING` table in core/money_rules.py,
  checked first, and a route; the Postal Service's services are said only in the US. Returns and processing time
  are narrowed so a tax return and canning times stay out. tests/test_shipping_sweep.py.
- **Leather goods sweep (2026-12-12):** 40 questions on making, finishing and selling leather goods; 28 had gone to
  the model and 2 got a single lesson step (a wallet and a belt). New `LEATHERGOODS` table in core/craft_rules.py,
  checked first, and a route; the stitching lesson now only catches a sheath or a strap. Rivets, snaps and molding
  need the word leather, and waterproofing boots stays the mending row. tests/test_leather_goods_sweep.py.
- **Bookkeeping and taxes sweep (2026-12-12):** 40 questions on a small maker's books, deductions, registration
  and sales tax; 36 had gone to the model, now 40/40 in code (money_rules `BOOKS` first; tax rules US-only, else
  `_BOOKS_ELSE`; yearly-changing figures like the mileage rate and the 1099-K threshold never said as fixed; the
  Section 179 small-item figure in his currency). `tests/test_bookkeeping_sweep.py`.
- **Joinery and furniture sweep (2026-12-12):** 40 questions on joints, glue-ups, furniture builds and the
  machines; 34 had gone to the model, now 40/40 in code (craft_rules `JOINERY` first; furniture answers point to
  "materials for a bookshelf" and "cut list:"; biscuit, Domino and drawer rows kept narrow; the table row leaves
  live-edge and picnic tables to their own). `tests/test_joinery_sweep.py`.
- **Lumber and sawmilling sweep (2026-12-12):** 40 questions on milling, drying, finding and choosing wood; 34 had
  gone to the model and "kiln dried or air dried?" got a project-needs line. Now 40/40 in code (craft_rules `LUMBER`
  first; a walnut log's worth in his currency; board feet in a log reach the log scale). `tests/test_lumber_sweep.py`.
- **Woodturning, carving and finishing sweep (2026-12-12):** 40 questions on spoons, bowls, the lathe, finishes and
  slabs; 30 had gone to the model and a spoon's and a bowl's finish got the cutting board's. Now 40/40 in code
  (craft_rules `WOODTURN` first; a spoon's finish is the older WOOD_HOW row, widened; food_safe_finish keeps cutting
  boards only). Every oil finish keeps its oily-rag fire warning, the lathe's its face shield.
  `tests/test_woodturning_sweep.py`.
- **Farm stand and market sweep (2026-12-12):** 40 questions on selling at a stand, a market or a fair, customers
  and marketing; 36 had gone to the model, now 40/40 in code (money_rules `MARKET`, first; the float in his currency;
  honey and firewood leave license questions to the rules rows). Answers point to her own market-day tools (a day's
  report, "end of day:", a debrief, drafted posts, stock photos). `tests/test_market_sweep.py`.
- **Soap and candle sweep (2026-12-12):** 40 questions; 13 had gone to the model and 5 got the wrong answer ("how
  do I make cold process soap?" got the lye first-aid line, melt-and-pour the cold-process row, body butter lotion's,
  a wax's flash point a wax-amount sum). Now 40/40 in code: craft_rules `SOAP` first; soap from his own lard or
  tallow is a worked starter bar (tallow's was being called lard: fixed in soap_said); selling and labeling soap are
  money_rules' US rules; a kind of soap and beeswax or tallow candles leave the crafts lessons (`NOT_ASKS`).
  `tests/test_soap_candle_sweep.py`; test_hundredth_sweep now expects soap's own pricing row.
- **Seasonal chores sweep (2026-12-12):** 40 questions on the homestead's year; 22 had gone to the model, now 40/40
  in code. A month's or season's chores reach the homestead year (`_HOMESTEAD_MONTH` widened); "what should I plant
  in March?" is that month's from his frost (fall garden from July to October); "when should I order seeds?" a month
  before his first indoor start (`planting_now.say_order_seeds`); fall crops reach the fall garden; dividing
  perennials and manure's timing (crop_growing `GARDEN_SEASON`), hoses and the house before winter (offgrid_rules),
  the flock's winter, a winter waterer, cleaning the coop and supers (animal_facts). `tests/test_seasonal_sweep.py`.
- **Rules and permits sweep (2026-12-12, Claude):** 40 questions on zoning, permits, animals in town, a rooster and the neighbors, and selling at a market or fair; 27 had gone to the model and selling honey and a septic's and solar's permits got "Compliance isn't kept". All 40 answered in code: core/money_rules.LOCAL (checked first; US rules only in the US, else the local office, `_LOCAL_ELSE`) and the egg and meat rows widened. tests/test_rules_permits_sweep.py.
- **Pantry staples sweep (2026-12-12, Claude):** 40 from-scratch staple questions; 32 went to the model, which keeps plain recipes by design, so only two changed: "how do I render lard?" got the hog's yield and now gets how (core/making_facts, hot fat's fire safety), and homemade mayonnaise's raw egg is answered in code (pasteurized eggs). tests/test_pantry_staples_sweep.py.
- **Grain sweep (2026-12-12, Claude):** 40 questions on threshing, milling and storing grains, beans and nuts by hand; 28 had gone to the model. All 40 answered in code: core/kitchen_making.GRAIN (after BREW; pickling lime's caution on nixtamal and hominy) and the older rows in land_rules, making_facts, woods_rules and crop_growing. tests/test_grain_sweep.py.
- **Perennials sweep (2026-12-12, Claude):** 40 questions on perennial fruits, nuts and vegetables; 35 had gone to the model, harvesting horseradish and hazelnuts got "which crop?" and walking onions got onions from seed. All 40 answered in code: core/land_rules.PERENNIAL (after PROPAGATE; rhubarb leaves poisonous, horseradish's fumes, juglone, chokecherry told from aronia), crop_growing's strawberries and woods_rules' walnut hulling. tests/test_perennials_sweep.py.
- **Brewing sweep (2026-12-12, Claude):** 40 questions on mead, kombucha, kefir, vinegar, sodas, beer, hops, wine, yogurt, ferments and sourdough; 15 had gone to the model, "when do I harvest hops?" got "which crop?" and a starter that won't rise got dense bread's causes. All 40 answered in code: core/kitchen_making.BREW (checked first; bottles that burst, hops poisonous to dogs, a moldy scoby thrown out with its batch) and making_facts' hard cider. tests/test_brewing_sweep.py.
- **Herb garden sweep (2026-12-12, Claude):** 40 questions on growing, picking, drying and using kitchen and medicinal herbs; 30 had gone to the model, picking chamomile, echinacea and lavender got "which crop?" and fire cider got the fire-making lesson. All 40 answered in code: core/crop_growing.HERB_GARDEN (checked first; comfrey never drunk, yarrow told from the hemlocks, the doctor line on each folk use), craft_rules' teas, tinctures and fire cider, woods_rules' raw elderberries; core/lesson_answer keeps the fire lesson off fire cider. tests/test_herb_garden_sweep.py.
- **Cold storage sweep (2026-12-12, Claude):** 40 questions on keeping food cold and stored without power; 21 had gone to the model and a root cellar's vents, mice and onions over winter got the gardening course's drying page. All 40 answered in code: core/offgrid_rules.COLD (checked first; ice safety, dry ice's gas and the 40 F / 2 hour rule in the answers), the outage plan for throwing food out after an outage, land_rules for apples beside potatoes; core/lesson_answer keeps the drying lesson off the three. tests/test_cold_storage_sweep.py.
- **Propagation sweep (2026-12-12, Claude):** 40 questions on growing mushrooms indoors, sprouts, microgreens, grafting, cuttings and trees from seed; 33 had gone to the model and "when do I harvest microgreens?" got "which crop?". All 40 are answered in code now: core/land_rules.PROPAGATE (checked first, with the safety in each answer: raw sprouts cooked for the vulnerable, never a nightshade's sprouts, only the mushroom you grew, a sharp grafting knife), core/making_facts' shiitake rows and core/crop_growing's microgreens. tests/test_propagation_sweep.py.
- **The business day test, fixed (2026-12-12, Claude; Zac: "fix the business tool problems yourself"):** master merged in first (its DEC-0304, the business skin, is DEC-0311 now; the day-test report is H-0105; the desktop task T-0070). All of H-0105 is fixed (its Resolution section): 40 of the day's 42 sentences reach their tools in code (core/maker_said.py), typed sales without a colon, events in plain words, the fairs he sells at in "where we'll be", eight new voice tools for what her answers said to say (core/maker_spoken.py), and the wording. **For Zac at the PC:** try a few of the day's sentences ("what sold yesterday?", "hold the walnut board for Sarah", "the walnut bowl cures for 30 days", "we're selling at the X on the 20th"). Left to the model: replying to or closing a particular customer message.
- **Bicycle and cart sweep (2026-12-12, Claude):** 40 bike, trailer, wheelbarrow and cart questions through whole turns: 37 went to the model, and "how much power can a person make pedaling?" got the device's battery status. `core/equipment_rules.BIKE` (checked first; each bike row needs a bike in the words, so chainsaw chains and truck brakes keep theirs) answers flats, tubes, valves, pressure, brakes (each with a test before riding), derailleurs, chains, truing, spokes, rims, seat and frame size, squeaks, tools, trailers, carrying, locks, winter and snow, and wheelbarrow tires, rust, handles, loading, garden carts, bearings and wagon wheels. `pedal_power.PEDAL` now takes pedalling watts without "by", and its route came ahead of the new one. `tests/test_bicycle_cart_sweep.py` (45).
- **Crafts sweep: clay, baskets, ink, brooms (2026-12-12, Claude):** 40 craft questions through whole turns: 29 went to the model, and "how do I make a soap dish from clay?" would have matched the lye soap row. `core/craft_rules.CLAY` (checked first) answers wild clay, pinch and coil pots, grog, drying, a pit kiln and its heat, firing in a wood stove, cracked pots, food safety (wild clay: not for wet food, never a lead glaze), an ash glaze, willow, vine, pine needle and cattail baskets, walnut ink, drawing charcoal, milk and natural paint, broomcorn and brooms, a burl bowl, a corn husk doll and a clay soap dish; the beeswax finish row now takes "beeswax wood finish". Fires carry the burn rules, ash and lime their gloves and goggles. `tests/test_crafts_clay_sweep.py` (46).
- **Predator sweep (2026-12-12, Claude):** forty guardian animal, coop, coyote, garden critter and wildlife-law questions; twenty-two went to the model, and "can a donkey guard sheep?" would have reached a sheep's gestation. Now `PREDATORS` in `core/animal_facts.py` (checked first in `stock_answer`) answers them; the chicken course's predator lesson and the older garden critter rows keep theirs, and "how do I tell what killed my chicken?" goes to animal_care's row. Shooting, trapping and stray dogs are each state's law; skunks keep a rabies warning; owls are never trapped or shot. Test: `tests/test_predator_sweep.py`.
- **Aquaponics sweep (2026-12-12, Claude):** forty aquaponics, tank and fish-raising questions; twenty-four went to the model, "why are my fish gasping at the surface?" got the person's emergency floor ("Call 911 now"), and "what to do if the power goes out in aquaponics?" got the fridge checklist. Now `AQUA` in `core/land_rules.py` (before `POND`) answers them; fish joined `core/first_aid_floor.py`'s `_ANIMAL` (an animal and no person is the vet's; "my son fell in the fish pond and is gasping" still gets the floor, tested), and `core/outage_plan.py`'s `_NOT` leaves aquaponics and fish tanks to the fish's own answer. **Zac:** the floor's animal list grew by fish; tell me if you'd rather the floor stay as it was. Test: `tests/test_aquaponics_sweep.py`.
- **Sanitation sweep (2026-12-12, Claude):** forty toilet, washing, dishes, bleach, garbage, flies and water-keeping questions; twenty-seven went to the model. Now `SANITATION` in `core/offgrid_rules.py` (after `RADIO`) answers them; a sawdust toilet goes to the composting toilet row, homemade toothpaste and ash lye to their craft rows. Every bleach answer forbids mixing it, and an animal dead of something unknown waits for the vet. Lice and scabies stay health questions (the model's), and cleaning "the water tank" stays out (it can be the aquaponics tank; bleach kills fish), as the water sweep decided. Test: `tests/test_sanitation_sweep.py`.
- **Greenhouse and season sweep (2026-12-12, Claude):** forty cold frame, tunnel, greenhouse, frost and fall garden questions; twenty-seven went to the model, and "how do I build a greenhouse from old windows?" got a sliding glass door's panel from the salvage parts. Now `COVER` in `core/crop_growing.py` (checked first) answers them; the greenhouse course's lessons keep heat, ventilation, winter crops, pollination and whiteflies; the old-windows question has its own route ahead of the salvage ones. A walipini's walls are shored, old windows' lead paint named, and nobody stands under a snow-loaded roof. Test: `tests/test_greenhouse_season_sweep.py`.
- **Fiber sweep (2026-12-12, Claude):** forty fleece, spinning, dyeing, felting, weaving, flax and rug questions; twenty-nine went to the model. Now `FIBER` in `core/craft_rules.py` (checked first) answers them, and the older carding, dye, felting, basket, cordage, knitting and crochet rows keep theirs. Every dye answer keeps the pots out of the kitchen; indigo's lime asks for gloves and goggles. Also fixed: `core/local_model.py` `status()` read a partial download's size after checking it existed, and a finishing download renamed it in between (a Windows run caught it). Test: `tests/test_fiber_sweep.py`.
- **Navigation sweep (2026-12-12, Claude):** forty map, compass, finding-north, signalling and getting-home questions; thirty-three went to the model. Now `NAV` in `core/woods_rules.py` (after `SUGARBUSH`) answers them; topo maps and not getting lost keep their older rows, and using a compass, taking a bearing and declination stay with the bushcraft lesson. A river above the knees isn't crossed; a storm under 30 seconds flash-to-bang sends you indoors. Test: `tests/test_navigation_sweep.py`.
- **Radio and communication sweep (2026-12-12, Claude):** forty ham, GMRS, CB, antenna, Morse, weather radio and staying-in-touch questions; thirty-six went to the model and four got the wrong tool ("Compliance isn't kept on this MIA" for a GMRS licence or ham without one, a project-needs answer for a first radio, a town prompt for a NOAA radio). Now `RADIO` in `core/offgrid_rules.py` (after `WATER`) answers them; licences are said as US (FCC) rules with "your country's radio authority" elsewhere, and every antenna answer keeps clear of power lines. "Protect electronics from an EMP" widened the woods' Faraday row. Test: `tests/test_radio_communication_sweep.py`.
- **Sugarbush, mushroom and grain sweep (2026-12-12, Claude):** forty maple, nut, mushroom and grain-milling questions; thirty-one went to the model. Now `SUGARBUSH` in `core/woods_rules.py` (boiling sap down, when syrup's done, filtering, keeping sap, canning syrup, boiling indoors, other trees, hickory nuts, chestnuts, drying nuts, pecans, nut butter) and `GROWN` in `core/making_facts.py` (grow bags, spawn, straw, wine caps, forcing shiitake, lion's mane, a green bag, milling flour, choosing a mill, storing wheat berries, cornmeal, whole wheat flour, oat flour) answer them, both checked first; a tree's taps go to `maple_syrup`. "What grain mill should I buy?" had got "Nothing I've found meets one of your projects' needs yet." Test: `tests/test_sugarbush_grain_sweep.py`.
- **Fire cooking sweep (2026-12-12, Claude):** forty questions on cooking over fire, coals and smoke; thirty-one went to the model. Now `FIRE` in `core/kitchen_making.py` (checked first) answers them through a whole-sentence `making_food` route: cast iron rust and soap, Dutch oven coals, campfires, cooking wood, wood cookstoves, pit ovens, reflector ovens, haybox cookers, bannock, hardtack, johnnycakes, plank fish, spits, cowboy coffee, foil packets, smokehouses, cold and hot smoking, smoking woods, a steady smoker, a charcoal chimney. Charcoal and smoke answers name carbon monoxide. Jerky over a fire and boiling water without a pot stay with their lessons. Test: `tests/test_fire_cooking_sweep.py`.
- **Water sweep two (2026-12-12):** 19 of 40 rain barrel, cistern, gravity, filter and water quality questions went
  to the model, and "how do I install a UV water filter?" got the homemade sand filter; now answered in
  code, the new ones by core/offgrid_rules.py's `WATER` (after `POWER`) through one `offgrid_rule` route, and
  core/water_filter's `NOT_THESE` stands aside for UV, RO, softener, iron and sediment filters. Rainwater for the
  garden stays the model's (the 2026-12-02 review), so 39 of 40 are code. Test:
  tests/test_water_sweep_two.py.
- **Rabbit sweep (2026-12-12):** 19 of 40 rabbit questions went to the model, and "why did my doe eat her babies?"
  got a goat's pregnancy; now all 40 are answered in code, the new ones by core/animal_facts.py's `RABBITS` (after
  `FOWL`) through one `animal_facts` route; the older doe-and-kits row in `STOCK` now takes "doe" as well as
  "rabbit", and tanning a rabbit hide routes to core/making_facts's outline. Test: tests/test_rabbit_sweep.py.
- **Seed saving sweep (2026-12-12):** 24 of 40 seed saving questions went to the model and two got other answers
  (how many plants got "which crop, for how many people?", a seed library got the seed-starting lesson); now all 40
  are answered in code, the new ones by core/making_facts.py's `SEEDS` through one `making_rule` route, and
  core/lesson_answer's `NOT_ASKS` lets the seed-starting lesson stand aside for a seed library, swap or bank. Test:
  tests/test_seed_saving_sweep.py.
- **Hide and leather sweep (2026-12-12):** 29 of 40 hide, leather and fiber questions went to the model; now all
  40 are answered in code, the new ones by core/craft_rules.py's `LEATHER` table (checked first) through one
  `craft_rule` route; smoking a hide sits before brain tanning, or "brain tanned" takes it. Brain tanning names
  chronic wasting disease. Test: tests/test_hide_leather_sweep.py.
- **Poultry sweep (2026-12-12):** 15 of 40 duck, goose, turkey, guinea, quail and game bird questions went to the
  model, and three ("can ducks eat chicken feed?", how many eggs geese and quail lay) were told "No flock in MIA yet";
  now all 40 are answered in code, the new ones by core/animal_facts.py's `FOWL` table (after `HORSES`) through one
  `animal_facts` route. Test: tests/test_poultry_sweep.py.
- **Tree sweep (2026-12-12):** 31 of 40 felling, planting and tree care questions went to the model; now all 40
  are answered in code: felling and bucking by core/woods_rules.py's new `TREEWORK` (each with the saw gear and
  escape routes, `_SAW`), planting and care by core/land_rules.py's new `TREES`. "When should I prune trees?" stays
  core/orchard's prune_when, which answers for his own fruit trees. Test: tests/test_tree_sweep.py.
- **Horse sweep (2026-12-12):** 35 of 40 horse-keeping questions went to the model; now all 40 are answered in code,
  by core/animal_facts.py's new `HORSES` table (checked before `STOCK`) through one `animal_facts` route; colic and
  laminitis open with "Call your vet now". Test: tests/test_horse_sweep.py.
- **Hand tools sweep (2026-12-12):** 26 of 40 sharpening and hand tool questions went to the model; now all 40 are
  answered in code, by core/equipment_rules.py's new `TOOLCARE` table through one `equipment_rule` route, and a
  splitting maul goes to core/woods_rules's axe sharpening. Test: tests/test_hand_tools_sweep.py.
- **Roofing and siding sweep (2026-12-12):** 33 of 40 roof, gutter and siding questions went to the model; now all
  40 are answered in code, by core/shop_facts.py's new `ROOF` table (with `_FALL` and `_LADDER` safety lines) through
  one `shop_rule` route; a leak, a missing shingle and ice dams keep their older answers. Test:
  tests/test_roofing_siding_sweep.py.
- **Natural building sweep (2026-12-12):** 34 of 40 log cabin, cob, straw bale, earth and timber frame questions
  went to the model, and "what is the cob mix ratio?" got the chainsaw fuel mix; now all 40 are answered in code by
  core/shop_facts.py's new `NATURAL` table through one `shop_rule` route (before the two-stroke route catches
  "mix ratio"). Plastering straw bale and pegging a frame sit before the house and frame rows. Test:
  tests/test_natural_building_sweep.py.
- **Concrete and masonry sweep (2026-12-12):** 34 of 40 concrete, block, brick, stone and paver questions went to
  the model; now all 40 are answered in code by core/shop_facts.py's new `CONCRETE` table (checked before `RULES`)
  through one `shop_rule` route. "How much concrete for a 10 by 10 slab?" stays core/house_sums's sums. Waterproofing
  a block wall sits before laying block, or "block wall" takes it. Test: tests/test_concrete_masonry_sweep.py.
- **Knots and rigging sweep (2026-12-12):** 32 of 40 knot, rope and rigging questions went to the model; now
  answered in core/woods_rules.py (`KNOTS`: 13 knots and hitches, joining ropes, a rope's end, rope strength and
  fibers, paracord, working load limit, coiling, a rope to a tree) and core/equipment_rules.py (`RIGGING`: ratchet
  straps, come-alongs, pulleys and mechanical advantage, moving something heavy alone, chain binders and grades,
  carabiners, winches). The bowline, clove and trucker's hitch stay core/bushcraft's lesson.
  tests/test_knots_rigging_sweep.py.
- **Compost and soil sweep (2026-12-12):** 31 of 40 compost and soil questions went to the model; now answered in
  core/crop_growing.py (`SOIL`, checked first: greens to browns, smelly and cold piles, how hot, turning, meat,
  manure and pet waste, compost tea, worm bins, biochar, hugelkultur, sheet mulching, raising pH, sandy soil,
  nitrogen, amendments, green manure, sawdust, coffee grounds, humus, organic matter, mycorrhizae, bokashi), with
  N-P-K and chicken manure on their older rows and wood ash on core/land_rules'. tests/test_compost_soil_sweep.py.
- **Small engine sweep (2026-12-12):** 20 of 40 small engine questions went to the model; now answered in
  core/equipment_rules.py (`ENGINE`, checked first): chainsaw carburetors, mower oil, air filters, fuel lines,
  starts-then-dies, primer bulbs, compression, flooded engines, riding mower belts, a mower that won't move, jumping
  one, deck height, log splitter and snowblower upkeep, tiller tines, generator oil and monthly runs, two- against
  four-stroke, leaking carburetors. tests/test_small_engine_sweep.py.
- **Land and starting sweep (2026-12-12):** 31 of 40 buying-land, starting-out and farm-business questions went to
  the model; now answered in core/land_rules.py (`BUYING`, first: land checks, perc tests, mineral and water rights,
  easements, surveys, zoning, floods, deed restrictions, raw land, financing, driveway and power costs (US figures
  marked US$ abroad), first steps, layout, permaculture zones, an acre, the hard parts, a full-time job, income,
  unrestricted land) and core/money_rules.py (farm tax ID, farm stand, selling meat, inspected processors,
  insurance, a farm LLC, records, homestead exemption; US-only rules point abroad to the country's offices).
  tests/test_land_and_starting_sweep.py.
- **Fishing sweep (2026-12-12):** 18 of 40 fishing and trapping questions went to the model; now answered in
  core/woods_rules.py (`FISH`, checked first): crappie, bluegill, hook sizes, casting, line weight, fishing a pond,
  trotlines and jug lines, worms, minnows, walking on ice, a coyote trap, skinning a raccoon, stretching a fur,
  crawfish, gigging frogs (state rules said where they bind). tests/test_fishing_sweep.py.
- **Bee sweep three (2026-12-12):** 19 of 40 beekeeping and honey questions went to the model; now answered in
  core/animal_facts.py (`BEES_TWO`, before `BEES_HOW`): capped honey and its moisture, bottling, creamed honey,
  inspections, the smoker, laying workers, swarm signs, an alcohol wash, oxalic acid (respirator, the label), wax
  moths, fondant, supers, a queen excluder, robbing, stings (anaphylaxis: your emergency number), combining hives,
  siting, a waterer. "Feed bees in winter" now says fondant, not syrup (the older answer gave syrup).
  tests/test_bee_sweep_three.py.
- **Home-making sweep (2026-12-12):** 27 of 40 soap, candle, salve and home apothecary questions went to the model;
  now answered in core/craft_rules.py (`HOMEMADE`, checked first): hot-process and liquid soap, superfat, trace, lye
  from wood ash, soft or crumbly soap, oils and scent, laundry soap, wicks and tunneling, candles, infused oil, lotion
  (needs a preservative), deodorant, tinctures, beeswax wraps, shampoo bars, toothpaste (no fluoride), bath bombs,
  poultices, herbal tea, drying herbs, oil lamps, rush lights, natural dyes, soap molds, fire cider. Lye safety on
  every lye answer; remedies say ask a doctor or pharmacist first. tests/test_home_making_sweep.py.
- **Dairy sweep (2026-12-12):** 27 of 40 milking, milk and cheese questions went to the model; now answered in
  core/kitchen_making.py (`DAIRY`, after `MEAT`: raw milk's safety (who shouldn't drink it), keeping, straining and
  chilling milk, goaty taste, separating cream, cottage cheese, chevre, rennet, paneer, sour cream, ice cream,
  cheddar, aging and waxing cheese, whey, cleaning the pail, freezing milk, goat milk soap with lye safety) and
  core/animal_facts.py's `STOCK` (mastitis, the CMT, drying off, a milking machine, a milk stand).
  tests/test_dairy_sweep.py.
- **Butchering sweep (2026-12-12):** 24 of 40 butchering and meat questions went to the model; now answered in
  core/kitchen_making.py (`MEAT`, checked before `RULES`): scalding and resting a chicken, butchering and scraping a
  hog, hanging weight, dry aging, fat in sausage, stuffing casings, curing a ham, pink curing salt and its dose (1
  level teaspoon per 5 lb, poisonous in excess), vacuum sealing (still needs the cold), grinding, beef's and a hog's
  cuts, head cheese, a turkey, a duck, a goat or lamb, corned beef, pemmican, curing without a fridge (winter only)
  and pastrami; "how long should beef hang?" goes to hang_time. tests/test_butchering_sweep.py.
- **Field crop sweep (2026-12-12):** 32 of 40 hay, grain and field crop questions went to the model; now answered in
  core/land_rules.py (`FIELD`, after `POND`): drying hay, hay fires (fire department; never pull a hot stack apart),
  storing hay, bales an acre, grass hay against alfalfa, moldy hay, haylage and silage, field corn and its nitrogen,
  wheat, oats and barley, harvesting, threshing and winnowing by hand, sorghum, buckwheat, flax, popcorn, alfalfa,
  hemp (a license), cover crops, rotation, storing grain, no-till, seeders, a grain drill, grain moisture.
- **Cleaning sweep two (2026-12-11):** 22 of 40 went to the model; "how do I clean a dishwasher?" got the canning "never" and "mice smell" got keeping mice out. `core/house_fixes.CLEANING` now answers stains, blood, grease, sweat, musty towels, an oven, grout, a mattress, pet hair, mud, a microwave, homemade cleaner, windows, stink bugs, wool, a dishwasher, smoke smell, laundry detergent, bed bugs, a smelly drain, mice cleaned up safely (hantavirus: never swept dry) and candle wax; canning reads a dishwasher only with a canning word. Try "how do I get rid of mice smell", "how do I get blood out of clothes", "how do I clean a dishwasher".
- **Woodworking sweep (2026-12-11):** 29 of 40 went to the model; "spoon butter" got carving a spoon and "burn a design into wood" got the first aid for burns. `core/craft_rules.WOOD_HOW` now answers woods for spoons and finishing one, mineral oil, sharpening a carving knife and gouge, turning, cracking and drying a bowl, keeping wood from cracking, end grain, moisture, a cutting board, glue-ups and food-safe glue, sanding and grits, polyurethane, tearout, planes, jointing and flattening, kickback and the riving knife, a bowl without a lathe, spoon butter, woodburning, milling a log and spalted wood. Try "why is my bowl cracking", "how do I make spoon butter", "how do I prevent kickback on a table saw".
- **Chicken sweep (2026-12-11):** 21 of 40 went to the model. `core/animal_facts.HENS` (checked after the herd's) now answers what they eat and scraps, bumblefoot, egg eating, heat lamps (never needed for grown birds; a fire risk), the heat, adding new birds (30-day quarantine), chicks outside and sexing them, candling, incubating, a rooster, washing eggs, winter light, pasty butt, grit, oyster shell and clipping a wing; coop cleaning got its route. Try "do chickens need a heat lamp", "how do I integrate new chickens", "do I need to wash fresh eggs".
- **Money sweep two (2026-12-11):** 26 of 40 went to the model, and "do I need to file taxes for my side business?" got side-business ideas. `core/money_rules` now answers side-income tax asked any way, paying off debt and the snowball, credit reports and freezes, compound interest, Roth and traditional IRAs, index funds and starting to invest, business deductions, sinking funds, groceries, a homestead's costs, buying or leasing, escrow, refinancing, homeowners and umbrella insurance, a deductible, scams, identity theft, a will, a living trust and a farm tax exemption (US rules only in the US). Pricing ("charge per hour", "price my products") left alone for H-0105. Try "how do I freeze my credit", "what is a sinking fund", "how do I get a farm tax exemption".
- **Everyday-health sweep (2026-12-11):** 22 of 40 went to the model. `core/body_sums` now answers falling asleep and waking at 3 a.m., a cold, cholesterol, blood pressure, losing weight, snoring, back pain (its emergency signs), posture, a splinter, caffeine and soda, removing a tick and when to worry, cramps (a clot told apart), eating before a workout, hamstrings, dandruff and a medicine cabinet. "How do I deal with stress" and "stop overthinking" stay her conversation on purpose, "morning routine" too. Try "when should I worry about a tick bite", "what helps back pain", "how do I fall asleep faster".
- **Planting sweep (2026-12-11):** how to grow 17 more crops (lettuce, beans, corn, zucchini, melons, pumpkins, cucumbers, basil, herbs, kale, broccoli, spinach, peas, beets, radishes, sunflowers), seed depth, saving and testing seed, pruning tomatoes, trellising, fertilizing and N-P-K now answered in code (`core/crop_growing.py`); "what can I plant in March" stays with the model (it needs his frost dates). Try "how do I grow peas", "should I pinch off tomato suckers", "what does NPK mean".
- **Outdoors sweep (2026-12-11):** lost in the woods (STOP), not getting lost, topo maps, stranded in the cold, banking a stove, wild plants, poison ivy, ticks, bear bags, meeting a bear or a mountain lion, rainwater, a solar still and a cat hole now answered in code (`core/woods_rules.py`). Try "what do I do if I see a bear", "how do I avoid ticks", "what should I do if I get lost in the woods".
- **Livestock sweep two (2026-12-11):** milking goats, a pregnant doe, goat fencing, a lone goat, meat rabbits and weaning kits, a bottle calf, a horse's feed and hooves and quail now answered in code (`core/animal_facts.STOCK`), ahead of the table's default gestation, which the goat ones would have got; a pig to butcher, bees in winter and worming goats were answered already and only needed a route. Try "how often do goats need to be milked", "how do I bottle feed a calf", "how do I raise quail".
- **Shop sweep two (2026-12-11):** running a generator safely, a tractor's hydraulic fluid and safety, what a PTO is, hooking up and sharpening a brush hog, a riding mower's and a tractor's tire, a surging engine, smoke by its color and a block heater now answered in code (`core/equipment_rules.py`); the gas-oil mix, oil changes, a fouled plug, fuel stabilizer and a diesel's cold start only needed a route. Try "how do I run a generator safely", "how do I hook up a brush hog", "why does my diesel smoke".
- **Repair sweep (2026-12-11):** a faucet cartridge, low water pressure, a toilet's wax ring, a dripping shower head, regrouting, a squeaky floor, gutters, a window that won't stay up, rescreening, weatherstripping, insulating an attic, a furnace filter and a leaking pipe now answered in code (`core/house_fixes.py`); "why won't my furnace turn on" reaches the furnace row it missed by word order. Try "how do I replace a toilet wax ring", "how do I fix a squeaky floor", "how do I insulate an attic".
- **Putting-by sweep (2026-12-11):** checking jar seals, tomatoes frozen whole, carrots in sand, curing garlic and winter squash, freezer jam, salsa and relish to can (a tested recipe only), freezing milk and smoking meat now answered in code (`core/kitchen_making.py`); an unsealed jar, the altitude adjustment and applesauce to can only needed a route. Try "how do I know if my jars sealed", "how do I cure garlic", "how do I make salsa for canning".
- **Building sweep two (2026-12-11):** testing, sizing and grounding an electric fence, building a gate, squaring a foundation, a brick path, a hoop house, a compost bin, a rain barrel stand, a muddy drive, grading, a French drain, a pond, a woodshed and a goat shelter now answered in code (`core/shop_facts.py`); a sagging gate, stair rise and run and a metal roof only needed a route. Try "how do I test an electric fence", "how do I square a foundation", "how do I build a french drain".
- **Winter sweep two (2026-12-11):** 28 of 40 winter questions now answered in code: an outdoor faucet, a stock tank, heating one room, heaters indoors, a car in winter, driving and sliding on ice, ice melt and concrete, ice dams, snow on a roof, hypothermia's signs, dressing, cold hands and feet, a phone in the cold, a mobile home's pipes, a fig, geraniums, dahlias and winter mulch (`core/offgrid_rules.WINTER`, first), and goats, horse blankets and chickens in winter (`core/animal_facts`). Try "is it safe to use a propane heater indoors", "how do I prevent ice dams", "do chickens need heat in winter".
- **Kitchen sweep three (2026-12-11):** dry beans (boiled hard first), a steak, a roast, a slow cooker, searing, stock from scraps, buttermilk, feeding sourdough, thickening, a roux, caramelized onions and roasted vegetables now answered in code (`core/kitchen_making.py`); plain recipes (pancakes, biscuits, pizza dough, chili) stay the model's on purpose. Computer and phone help (all 40 of a probe went to the model) has no table: a new tool, left for Zac to decide. Try "how do I cook dry beans", "how do I use a slow cooker".
- **Orchard sweep two (2026-12-11):** 25 of 40 orchard and berry questions now answered in code (`core/land_rules.py`, first): grapes (growing, pruning, trellis), pruning blueberries, elderberries (cooked first), figs and their cuttings, currant cuttings, pears and picking them, cherries, a lemon indoors, planting a fruit tree, early drop, rootstocks, rabbits and voles, dormant oil, apple scab, birds on berries, watering and feeding trees, starting an orchard; a soil's pH for blueberries reaches the garden table. Try "how do I prune grapes", "what rootstock should I use", "when do I pick pears".
- **Pest sweep (2026-12-11):** 23 of 40 garden pest questions now answered in code (`core/garden_trouble.py`, first rows): squash vine borers, cucumber and potato beetles, spider mites, whiteflies, cutworms, grasshoppers, moles, voles, raccoons in the corn, tomato leaf curl, squash not setting fruit, bitter lettuce, damping off, neem, diatomaceous earth, BT, companion planting, beneficial insects, bindweed, weeds without chemicals. Try "how do I stop squash vine borers", "why won't my squash set fruit", "how do I kill bindweed".
- **Mending sweep (2026-12-11):** 31 of 40 mending and making questions now answered in code (`core/craft_rules.MEND_HOW`, first): patching clothes and gloves, darning, hemming, zippers, threading and unjamming a sewing machine, seams, waterproofing boots and jackets, a tent's hole, repairing and resoling boots, leather care, scissors, a granny square, a first quilt, a rag rug, sweater snags and shrinking, a backpack strap, a canvas tarp, a feed sack tote, soap with lye (safety first), lip balm, a salve and cordage. Try "how do I hem pants", "how do I fix a broken zipper", "how do I make soap".
- **Vehicle sweep two (2026-12-11):** 16 of 40 car and truck questions now answered in code (`core/truck_facts.TRUCK_HOW`): checking and changing the oil (jack stands, never only a jack), the check engine light (flashing: slow down, get it checked), transmission and power steering fluid, a car that clicks, replacing a battery, a winter car kit, a trailer bearing, a truck's air filter, a serpentine belt, a shaking steering wheel, a windshield chip, fogged glass (a house's windows stay the model's), rotating tires, worn tires (the penny test), a door that won't latch, storing a car and DEF. Try "what does the check engine light mean", "how do I change my oil", "how do I tell if my tires need replacing". The fixed "call 911" in older answers (house electrics, home_urgent, body_sums, animal_care, trade_jobs, trades) now says "your emergency number". **A root cellar from salvage (2026-12-10, core/root_cellar.py, `rig_cellar`)**: try "could I make a root cellar out of an old chest freezer for potatoes, carrots and apples, my frost line is 36 inches"; the freezer's refrigerant and latch come first, then bushels, depth and each crop's keeping; "teach me how to build a root cellar" starts its four-stage walkthrough. **A solar food dryer from salvage (2026-12-10, core/solar_dryer.py, `rig_dryer`)**: try "how would I build a solar dryer out of an old window and roofing tin" and "could I make a solar food dehydrator for 10 lb of apples"; it says the food-safety stops first (never window screen under food, meat never dried raw), the trays and clear days. "Teach me how to build a solar dryer" starts its four-stage walkthrough in Water and power. All 80 of rounds five and six get the emergency answer through whole turns. Run the other way, the 6,420 sentences of every everyday sweep raised 27 alarms, mostly real fires those sweeps meant; "I lit a fire in the wood stove" and curing-salt or fish-tank ppm readings were false and are quiet now. "Is it safe to burn today" stays the model's (burn bans are local). **What can I build with what I've got** (core/junk_pile.py,
`salvage_from_parts`, and first on the Salvage tab): try "I have an old bike, a treadmill motor and a car battery,
what can I build?" or "what can I build with my junk?" (it reads salvage parts in your inventory too). **Salvage sweep
(2026-12-10, tests/test_salvage_sweep.py)**: 16 more everyday ways of asking now reach code, such as "how do I get water from my
well with no power?", "is my place windy enough for a windmill?", "is it safe to cut open a propane tank?", "I have a 275 gallon
tote, what can I use it for?" and "how far along am I with my windmill?". **Survival sweep (2026-12-10, tests/test_survival_sweep.py)**: of 40
"power's out / living off what you have" questions, 36 now reach code (24 before), with their safety lines: try "can I run a
generator in the garage?", "how do I hook a generator up to my house safely?", "how do I purify water with sunlight?",
"how do I preserve meat without a fridge?" and "how much rice and beans for a family of 4 for a month?". "How long can
chickens go without food?" too (37 of 40). **Homestead trouble sweep (2026-12-10, tests/test_trouble_sweep.py)**: 23 of 40
reach code now (15 before). Fixed: "my well water smells like rotten eggs" had got the gas-leak "leave now" (it's sulfur in
the water; a room's smell is still gas), and gas heard hissing had no words at all. Try "there's a tornado warning", "a storm
is coming, what should I do to get ready?", "a snake is in my coop". A second round (29 of 40): a smoking battery or
inverter now gets the fire floor; a hot battery, solar not charging, an electric fence, the septic, an egg still good and a
swarm have fixed answers. Still the model's: vet emergencies (colic, a porcupine), a tick bite, a venomous snake, fences
and roofs, deer in the garden. **The emergency floor, farm emergencies (2026-12-10)**: 59 homestead emergencies were
tried against core/first_aid_floor and 31 reached nothing (a tractor rollover, a PTO, a grain bin, a manure pit,
lightning, a flood, a trampling, insulin, someone else threatening suicide...). All 59 reach it now, with new kinds and
their first steps; none of 27 everyday farm sentences sets it off except one accepted ("he's out of insulin pens at the
pharmacy"). Worth reading the new kinds' words once on the PC: core/first_aid_floor.py, "The farm's own". Ideas for after:
Zac's own reactions once he tries them on the PC. Try on the PC: "could I make a solar water heater out of an old water heater tank and a sliding glass door". Try on the PC: "I could take the
water pump out of an old truck for my well, the water is 30 ft down", and "could I build a windmill out of a
treadmill motor and some PVC pipe".

**2026-12-09: MIA OS on a drive he carries (DEC-0308, Zac's ask):** everything of his and hers on the USB drive she starts from, nothing kept on the PC it's plugged into except his own MIA project devices. Planned, not built: `docs/mia_os/MIA_OS_PORTABLE_DRIVE_PLAN.md`. The big catch found: both locks are tied to one PC's TPM today (the disk's PIN, DEC-0277, and MIA's data key through core/key_unlock.py's systemd credential), so her records wouldn't open on another PC: on the drive, a passphrase and the drive's own key instead. Zac's answers (§6): a USB SSD, a passphrase every start, a PC's disks only when he asks and approves; the drive alone (he leaned to it, asking whether her model depends on the PC: it runs on whatever card is there, loaded from the drive). Next: build it and the cloud test on two virtual PCs (§5). Streaming declined (DEC-0307: replies stay checked and whole). Zac is working on his Artisan Homestead business in another session (one of MIA's main purposes): leave its files to that session.
**Built for it the same day (in the cloud; plan §5 "Built so far"):** her data key's secret kept inside the drive's
encryption, never a PC's TPM (core/key_unlock.portable, made at her first start; 2026-12-10: a mode-600 file,
data-key.secret, because systemd bound a user's credential to PC A's TPM even when asked for the host key, K-0568); `mia-disk-enrol portable` (his passphrase and
the recovery key); the PC's own disks never mounted by the desktop, and opened for her only by his card plus his
password (`open_pc_disk`, the helper's OpenPCDisk, read-only unless he approved writing); no hibernation; her model
fitted to the card found (core/model_fit.py). Test: `.github/workflows/mia-os-portable.yml`, one virtual drive on two
virtual PCs (pinned to ubuntu-24.04: 26.04's runner image has no Ubuntu archive). Results so far: passphrase and
recovery key only, no firmware boot entry (mia-no-fallback), PC disks unmounted and unchanged, swap in memory, no
hibernation, his passphrase opens it on PC B, and the file sealed on PC A opens on PC B (run 48462758351: every check passed). Still to build: his marked project devices.
**MIA as his Windows app (DEC-0309, Zac: "yes go ahead with the Windows app"):** plan
`docs/mia_os/MIA_WINDOWS_APP_PLAN.md`. **W1 and W2 built** (gui/windows_tray.py, gui/windows_today.py,
core/windows_desktop.py): her tray icon and menu, Windows notifications while her window isn't in use, Ctrl+Alt+Space
opens Talk from anywhere, closing her window keeps her in the tray, "Start when I sign in" (his Run entry, starts in
the tray), a second launch brings her forward, her 19 areas in his Start menu's MIA folder, the Today card above the
tray. Real tray, hotkey, handoff and shortcuts tested on the Windows CI (tests/test_windows_desktop.py). **Zac to try
on the PC** (the plan's "To try"). W3 (windows and controls) and W3b (mouse and keyboard, Zac's yes 2026-12-09) are built and pass on real Windows in CI (run 48405621945); **all of W1 to W3b wait on Zac trying them on the PC** (each plan section's "To try"). MIA OS input (the portal step) is still to build.
VM run 48331432219 (Today card fix): D9 all yes, the card shows her greeting, suite 10350 passed; FW-04 timed out on
a slow runner waiting for the broken-login rollback (wait now 40 min; rerun the VM workflow to confirm).

**2026-12-08 (cloud, Zac's power out):** her taskbar orb now shows what she's really doing (D2's last piece:
the companion's `Presence`/`PresenceChanged` from her live stream; the plan's D2 progress). The VM's port clash
(first-boot setup user's runtime) fixed; a job of several changes is now a checklist under her reply in Talk
(core/job_steps.py, HANDS_PLAN §5b H5); VM run 47951117974: **D9 13 of 14 yes**; run 48007097230: **all 14 yes**, but its in-image suite found 4 tests broken by the chat work (fixed; the runtime no-Qt one passes here and its reason was cut off: the step now prints it; check the next VM run). Run 48012729857: no-Qt passed; 1 suite failure (a printer-simulator race, fixed in core/bambu_sim.py) and her Place no because Dolphin never started (the check now retries Dolphin three times): Run 48048618161: **all 14 yes and the in-image suite all passed (10349)**; D9's checks done in the VM, **but its shots never show Plasma's desktop drawn** (one frozen frame from the Plasma login on: black, or her splash stuck); run 48055520760 found the test sending windows to the wrong Wayland display (fixed); run 48101350228: all 14 yes and her Place by itself, but his Plasma session was "closing" (splash frozen): run 48154618218 found the cause (the test's own autologin relogging him into Plasma, its services reused by the next login); fixed in the test, with three date tests that broke across midnight. **Run 48193151401 (2026-12-09): D9 truly passes in the VM**, all 14 yes, suite 10349 passed, and the shots show Plasma's desktop, full-screen MIA and the Garage window; Fedora's Welcome Center (over her desktop at first login): the first hide missed (run 48242414863, it starts from a kded module); now turned off in /etc/xdg/kded5rc; run 48287529949 confirmed it (not shown, all 14 yes, suite 10349). Its shot showed the Today card saying she wasn't running while she was (it re-read every 5 minutes only): it now asks every 15 s until she answers; the next VM run's shot 6 should show her greeting on the card. Next for D9: his PC (graphics card test from the USB stick, then D9 on his hardware).
**Chats like ChatGPT's, with projects (DEC-0306, Zac's ask):** the Assistant page now has a sidebar (New Chat,
search, Projects, chats under date headings, a ⋯ menu to rename, move or delete); a project is a folder of chats
with instructions MIA is given in each of its chats; voice tools for all of it (core/assistant_chat_project_actions.py). **2026-12-09: Edit and Regenerate** (core/chat_redo.py, POST /api/talk/redo): on the latest exchange only, and only when its turn changed nothing (no undoable change, card, draft or job steps; never a fixed reply or a journal session), so nothing is done twice; tried on the page with stand-in answers. **Chat names from her model** (core/chat_titles.py): a new chat is named from its first exchange once her reply has gone (a background task, 30 s at most; the first-words name until then or if it can't; never a chat he renamed or a private one); the chat page re-reads its list when MIA's data changes. Try both live on the PC (how good qwen's names are). Left from ChatGPT's set: streaming. **Sweep 167 (2026-12-09, an ordinary weekday, 50 + 8 sentences):** now from his records: "when did I last go for a run?" (it was told "that isn't one of your upkeep tasks": his workout log's notes now, assistant_life_actions.last_activity), how many workouts this week (never an exercise called "workouts"), his next dentist (any kind) appointment by its title (calendar_move.listing), what level am I / XP to the next / missions finished (just that, get_character), what did I get done today (reminders_view.today), budget left, what's left to do today, practice time on a path he's started. Left to the model on purpose: "I ran 3 miles" (log_workout), "what am I learning right now?" (no path started in the throwaway data), the device battery words.
Checked in demo mode in a browser; **not tried with the real model on the PC yet.** **Files in projects** (same day): Add Files on a
project's page or "add <file> to <project>" by voice; her text of each (sealed) goes into that project's chats,
whole or the nearest parts (core/project_files.py). Known gap: a question answered in code (a crop's planting
time) never reaches the model, so a project's file can't change that answer. Pictures and scans aren't read yet.
Not built: editing or regenerating a message, model-written titles, streamed replies.

**2026-12-07, the PC session (Claude on Opus, at the PC with Zac): MIA uses his computer like he does (DEC-0305).**
Zac: "the AI should essentially be able to use my computer just like I would"; MIA OS first; "act, ask on risky".
Plan and progress: `docs/mia_os/MIA_OS_HANDS_PLAN.md` (§5b). Built on this branch:
- **H1 files** (core/computer_files.py, core/assistant_computer_files_actions.py): ten tools; every change undone
  exactly (undo_log now also removes folders it made); the Trash and folder moves are cards; "move all the PDFs in
  there" in one call (the model made names up when it had to name each file). Tried live on the PC.
- **H2 windows** (core/desktop_windows.py): KWin scripts over D-Bus reporting to the companion. **Passed in a real
  headless KWin** (the desktop spike's H2 step: list, match, left half, maximise, minimise, focus, close).
- **H3 inside programs** (os/files/mia-atspi, core/desktop_access.py): AT-SPI through the system's Python, every
  step sorted by browser_safety.classify. **Passed in a real session** (spike run 47873413136): the order form
  read, a field filled, Save pressed and its result read back, a changed control refused.
- Also: Qwen4 tested (QWEN4_EVALUATION §6), the USB stick made (WAITING_ON 0m), Ollama found already on the GPU.
  A Qt program open before accessibility was on works too. **Open finding:** in the spike's headless KWin, a GTK 3
  window, LibreOffice and Dolphin (opened by her "open my home folder", accessibility off) each crashed KWin as they
  opened: full desktop programs in the container's KWin, it seems, not accessibility; check on real Plasma (the USB
  stick's hands_check.sh) before trusting H3 with GTK programs or LibreOffice (HANDS_PLAN §5b).
  The USB stick's card now has step 9, `hands_check.sh`: Firefox and LibreOffice read on real Plasma.
- **Looking at the screen** (`look_at_screen`, core/desktop_look.py): a screenshot read by her local vision model,
  no Remote Desktop permission needed; tried live on the PC (accurate, 39 s).
- **Flaky, not ours:** in two of three full suite runs on the PC (2026-12-07), Python aborted in native code under
  tests/test_glasses_voice.py::test_the_endpoint_and_the_home_computer's TestClient call; it passes alone, with
  everything before it, and with the whole suite collected. Watch for it.
- **H5 jobs:** desktop jobs teach by watching and rerun through taught skills (tried live); the claim check now
  catches "I've moved the PDFs" with nothing done (3c941b21).
**Next:** that check on real Plasma; a running job shown as a checklist in Talk (the web's look); H4 waits on
WAITING_ON 0zzG. Whether Save should ask every time (today it does) is worth asking Zac once he's tried it.

**2026-12-10, later: the business app's skin and layout (DEC-0311).** Homestead, the parchment theme, is the business app's own (core/themes.BUSINESS_THEME); the Maker Desk follows ChatGPT's concept: Today, Make, Products, Sell, Marketing, Events, Business (Analytics, Finances, Reports); the phone's bar is Today, Make, Sell, Market, More with Ask MIA and Stop at the top. Comments, reviews and emails asking for a piece go in the requests log. H-0104 is the inventory for ChatGPT. Waiting: the concept's paintings (artwork, no business name in them), and the Business icon not yet seen on his phone with this build.

**2026-12-10: the business app and Reddit.** The phone app has a second icon, Business (android-phone BusinessActivity.kt, 65794d59, build 1593): its own window on the same engine and data, showing only the business's pages (web/shell.js businessFrame); Zac chose one install with two icons over a separate app. Reddit posts are packages he posts himself, made only when he asks (ad883421). Two new checks to verify: the assumed name and an EIN (c36e97a6). Zac: sole proprietor for now; he'd skip insurance, Claude advised calling his home insurer about business activity and products first (bows and baked goods especially). Waiting on Zac: connecting Meta, Pinterest and Etsy in the Maker Desk (MIA held no keys on 2026-12-10), confirming the business name, then the seed import (data/_import). Not yet run on a device: the Business icon.

**2026-12-09: the maker business OS** (Zac's homestead craft business; plan: docs/future/MAKER_BUSINESS_OS_PLAN.md).
Built and committed (Zac, 2026-12-09: "build and commit"; he connects the social media and apps next): one inventory across channels with Marketplace reminders and a second
reminder (core/listing_sync.py); the Square end-of-day import and day report (core/square_sales.py); the honest photo
studio and the video studio (core/photo_studio.py, core/content_studio.py); the approval queue publishing to his
Facebook Page, Instagram and Pinterest after his yes, TikTok/Etsy/Marketplace as packages he posts
(core/publish_queue.py, core/meta_api.py, core/pinterest_api.py); post results (core/post_results.py); what customers
are saying and where (core/engagement.py); a video into a recipe (core/video_recipe.py); events shared to her
(core/event_intake.py); the festival finder (core/festival_finder.py, off until he switches it on); sales insights
(core/sales_insights.py); the content library, a folder per craft (core/content_library.py); and the Maker Desk
(web/maker.html, core/maker_desk.py), opened from a business's dashboard. Zac's steps: register his own Meta and
Pinterest apps (callbacks /api/business/meta/callback and /api/business/pinterest/callback on port 8765) and press
Connect on the Marketing tab; optional packages rembg (background removal) and faster-whisper (captions), asked
before installing. Unchecked against the live APIs: Meta's comments, insights and Instagram photo upload, Pinterest's
Trial sandbox and video upload, Etsy reviews. Facebook event pages show a sign-in wall, so a shared Facebook event
keeps only what he types; MIA's gated browser could read them later.
Zac's channels (2026-12-09): the Facebook Page is made; Instagram next, then Pinterest, Reddit and Etsy, maybe
eBay later. Facebook, Instagram and Pinterest are built (docs/setup/CONNECT_FACEBOOK_AND_PINTEREST.md); Etsy reads
orders and drafts listings once he makes an Etsy app (core/etsy_api.py). Reddit and eBay aren't built: plan them
when he asks (check each one's API terms first; Reddit's communities mostly limit self-promotion).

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
- Talking it through: two live sweeps of his kind of questions, each miss answered in code, and "why?" after one of
  them; his battery's hours, size and charge too (e3567f72); a third sweep: meat rabbits and chickens, selling
  prints, cutting the electric bill, homestead spending, what to preserve (1ebe97f7); a fourth: butchering age, hay,
  flock feed cost, the cheapest heat with his fuel prices (8c63471c); then pricing his goods from his recipe
  (core/goods_price.py), the acres self-sufficiency takes (core/land_need.py) and what quitting his job takes
  (core/quit_runway.py, 85123550), each reviewed and fixed (1fb95f5b); a fifth sweep: fruit trees, hives, compost,
  a fish pond (core/more_sums.py, 46c17032); rain off his own roof at his yearly rain and his hours worked
  (36b0f4a4); a sixth: generator and battery size, canning plants, a wood stove's cords, a propane tank, hens in
  winter, a pig, a well, chickens an acre (core/homestead_estimates.py, 9e3ed032); a seventh: customers this
  month, taxes owed, a load's running cost, the garden's water (1e87aaef); the freezer and business miles kept from
  his words and read back (af96a947); an eighth, of what he tells her: eggs, a hen lost (undoable), a sale,
  firewood (7297ceb1); a ninth: harvests, hens bought, meat chicks (78b6c8bf); no water from the well in fixed
  steps (caf561c9); a tenth: money leaks (built on money_periods), an extra $N a month, the next step off grid
  (3f3fc75c; lesson K-0507: grep for an existing answer first). Goat milk and the house's own water use wait on Zac
  (WAITING_ON 0zz7, 0zz8). An eleventh sweep, in one conversation: what follows her answers ("how much would that
  cost?", "make it a project", core/follow_on.py, 893e553a); a twelfth: a generator's and solar's cost, what to
  preserve from that, a part's price, "remind me to do that Saturday" (8de5c0ce). The live harness now keeps print
  files in its temp folder; a thirteenth: debt-free in code, a winter's heat, barrels of water, more a month on his
  debts (5680b38d); "send them a reminder" (invoice drafts for his yes), "make more of those" (a build for his
  yes), the best seller from his sales (591d02d7); a fourteenth: what's next to plant, next month's planting, a
  coop's cost for the hens named, "how can I cut that?" (fa27a125); a fifteenth: "what about 4 goats?", "for 6
  people", "twice a week", "12 by 16" made whole in code (0c887b11); a sixteenth: never marked done on "I need
  to...", his upkeep's last and next (c3485798); a seventeenth: his weight goal, calorie and protein targets,
  "how many calories should I eat?", his weight's trend and "why?" after them (core/weight_said.py), meals said
  logged by name with calories only as said or from his recipe, and his day of food (core/meals_said.py), all on
  the existing fitness store; "my goal weight is 190" is no longer a weigh-in. The live harness now has
  context.fitness and context.actions (not the undo log: its history writes real files). Open: calorie estimates
  for meals said would need an eaten-food table (core/food_table.py is for raw recipe ingredients). An eighteenth:
  starting to sell eggs from his flock (core/egg_sales.py), the hens a number of eggs takes, egg sales kept (his egg
  good in its own unit, else as income), "got paid $X" kept (his paycheck marked received when it's its amount),
  "how much did I make this month?" and "where did it come from?" (money_periods.made), his pantry's recipes. The
  harness has context.flock. The communication_log.json write seen during a sweep was his running app, not the
  harness (checked). Open: "ok I did the first one" after "what should I do today?" (the model said it was paid
  without marking it: fixed in c0adefdb, `_did_that_reply`); "will it last the winter?" after "how much wood do I
  have" (lumber, by design). A nineteenth: "move the oil change to Saturday" had moved the Doctor Appointment
  (calendar_move.which fell back to the newest event for a title it couldn't find: now nothing moves and an upkeep
  task is said as that); the garden plan for "grow all our vegetables"; seed-starting dates from his frost; raising
  pigs (feed, weeks, cost, "when are they ready?"); maple syrup (core/maple_syrup.py); making or raising something
  is never the project picture unless a build is said. A twentieth: "I want to save $5000 by summer" a savings goal
  and "how much a week is that?" its week; a noisy or failing freezer in fixed steps, the meat first
  (core/home_trouble); winter eggs and light even with no flock; "the best thing this week toward off grid"; "$500 to
  start a side business" (core/side_start.py, built on core/side_hustle). A probe had saved a test savings goal in
  his real data (the harness missed that file): removed, redirected, and the harness now prints "THIS RUN WROTE TO
  HIS REAL DATA" at exit when anything there changed (K-0510). And tests read his real notifications and missions
  with the test key (conftest didn't redirect them): his notifications file was set aside twice and is now sealed with
  the test key, so his running MIA will reset it once more (a "Data file recovered" notice; the copies held only such
  notices; his missions are intact). conftest now redirects both (K-0511). A twenty-first: "I want to build a 10 by 12
  shed" its cost and next steps (assistant_plan_actions.build_wanted_reply; "make it a project" and "what will it
  cost?" after it), solar for the loads he names (a chest freezer alone, "and a well pump?" both, "not counting the
  freezer", "all my essentials"). Then "I only have 10 hours free this week" (core/week_fit.py: the week's list and
  his missions fitted to his hours at typical times, overdue first, the rest left for later). The slow, empty model
  answers: every live check so far had run on the defaults' llama3.2 (the harness redirects the config; it now uses
  his qwen2.5:14b), and his Ollama was on the processor from a failed update on 2026-11-30 until 2026-12-07, when the update
  had finished by itself (0.40.21, ROCm on the RX 7900 XTX, 100% GPU; 0zz9 closed; K-0512). Her answers say "on the
  processor" when it happens. Next: re-run a sweep on the GPU to judge the model's own answers again. Then livestock in code (core/livestock_sums.py): pasture
  per animal and how many fit his acres (hens in square feet), water a day, a steer's cost; hay a day; "when do I
  need to start my tomatoes?". A stubbed-model sweep (review21/probe.py in the scratchpad) finds what falls to the
  model fast while Ollama is slow. Then planting depth, honey ready and canned food's life (core/garden_facts.py).
  Then "what can I make and sell from wood?" (core/wood_sell.py) and typical prices fixed (concrete blocks had been a
  yard of concrete, a cold frame's screws a box each). The weekend stays the question plan's (K-0513: a stubbed
  sweep can't see plans matched by meaning). Then status questions straight to their tools (his hens, what he owes,
  his next payday), a sale "to Sarah" kept, a status report any time (the morning briefing's words), and the live
  harness's log in its temp folder. To find what a sweep can't see, ask question_plans.match_scored with real
  embeddings (the nomic model answers on the processor fine; scratchpad where.py does both). Then when to harvest,
  a crop's plants for his household, how often upkeep, a wood stove's size (a34d36ad); the garden's year and this
  year's jars (1fa0405c); what one product keeps, what to make next, the filament left (224a3bbd); his to-do list
  and next lesson (bb4a0e05); whether the garden pays for itself (56b360d4); what going fully off grid costs
  (core/offgrid_cost.py: power and battery for his kWh or his essentials, backup, a well, a wood stove, totalled,
  leaving out what he says he has; K-0514). A twenty-second sweep: what he made from one thing ("selling eggs this
  year"), a year's food storage and his days of food, a goat's or a cow's milk and a sheep's wool, meat chickens'
  cost, how long compost takes, his own fertilizer, the fall garden from his first frost, how big a cistern (K-0515).
  A twenty-third: when his fruit trees bear (their planting dates), one crop's jars for a year (with the shelf's),
  what firewood sells for and a cord's pay an hour, the best laying breeds, and buy or grow (the harvest's worth
  against the garden's costs; K-0516). A twenty-fourth: eggs on hand, what to do with extra eggs, how many hens an
  egg profit takes (break-even said when a price doesn't cover cost), when to cut hay by the forecast's dry days, feed
  spending with the flock book's bags matched one by one, and a rental with no rent this month in "who owes me?"
  (K-0517). A twenty-fifth: a log's board feet by the Doyle, Scribner and International rules and a sawmill's
  sums (core/log_scale.py), and what homestead goods sell for (core/farm_prices.py: honey, jam, microgreens, goats,
  rabbits, pullets, seedlings, syrup, soap, beef and pork by the half...), a good only as the thing itself (K-0518).
  A twenty-sixth, multi-turn (CONV="a||b||c" with review21/probe.py): follow-ups to the newer answers carried in
  code (core/follow_through: a unit, an animal or a good swapped, "what if we use 900 kWh a month?", "and we already
  have a well?"; K-0519). A twenty-seventh, multi-turn across the older answers: "what about 2?" after a steer,
  "3 dozen" for "a dozen", sun hours on solar, "and peppers?" after tomato plants, and garlic's harvest (K-0520).
  Then fill-ups and gas mileage (core/fuel_log.py): "filled up the truck with 15 gallons for $52 at 52,300 miles"
  keeps the gallons, the odometer (so the oil change can come due) and the money; "what's my gas mileage?" (K-0521).
  A bank statement's line he'd already said (the same amount up to 3 days before it posted) is kept once, named in
  the import's summary (c357dee2). Then protein, a learning path's progress, one thing's spending for a period ("the
  truck this year"), the jars a bushel makes (core/canning_yield.py), a soap batch's lye in his words
  (core/soap_said.py, on eng_calcs' soap_lye), a product's profit, the homestead in the status report, and the
  pieces a board gives (core/cut_yield.py); meat yields, smoking and hanging (core/butchering.py); what a bird lays,
  eggs to hatch, a crop's keeping; a load's watts, sap for syrup, a battery bank's charging time; saving for a
  thing by a date or pace, buy or rent a tool (core/buy_or_rent.py), his savings rate; chicken feed, cold and chick
  heat to their lessons, crop spacing, when to prune, firewood by species. A fresh review of those found 17
  answers wrong in ways that matter (soap lye rounded to a tenth of a pound, an unknown oil left out, "does" as deer,
  potato salad's keeping, a 120 V outlet as the bank's volts, transfers as income): fixed, each tested (K-0522). Then a house's wood by its size and a cord's weeks, the room
  panels take, a turkey's cost, the wood for smoking a meat, firewood income, a hive's honey, rabbits for "my family"
  (asking how many), and a good with no recipe of his at the market's price. Still to the model: sun hours in a
  month (needs his place), how deep to bury a water line. Then fresh eggs' keeping (never boiled eggs or egg salad),
  firewood's seasoning, a roof's gallons from the size he says, a dairy goat's or family cow's year, starting bees.
  Then pickles' vinegar to the preserving course's lesson, a water line's depth, the seeds a cell, what microgreens
  bring; a chicken run's own calculator (core/build_calcs.chicken_run: "wire for a run for 12 hens") and straw,
  chips or leaves to mulch the beds. A test now checks every route ends at the end of his words
  (tests/test_route_anchors.py, K-0523: an alternative appended outside its group had loosened three). Then the next
  oil change with no vehicle named, the propane left from his readings, what the eggs made, what to sell; and a
  fresh review of sweeps 34 to 38 found nine answers taking questions they shouldn't (yolks and cracked eggs given
  fresh eggs' keeping, a smoking time losing its done temperature to the woods list...): fixed, each tested (K-0524).
  Then follow-ups to the day's answers made whole ("3 of them", "a cow", "a face cord", "2500": core/follow_through).
  Then the workshop's sums (core/shop_sums.py: paint and stain, candle wax, a cutting board's finish), a 2x6x8's
  board feet, a soap bar's cure, firewood bundles; a build's cost with no size now asks in his own structure's words.
  Then food in a freezer without power (core/outage_plan), how long stored gasoline keeps, a generator's hours on his
  fuel, batteries for his solar, a family's water a day.
  Then livestock facts (core/animal_facts.py: gestation and a due date from the breeding date, breeding age,
  litters, lifespans, hens to a rooster, when pullets lay, weaning, weights, space, a pig's feed, the coop's
  cleaning, worming goats by need), a duck's hatch, the chicks' heat lamp.
  Then the garden's numbers (a crop's days to harvest, a plant's yield, seed potatoes, seeds' keeping, a raised
  bed's depth and soil, his frost date: core/garden_facts.garden_numbers).
  His bills asked plainly (core/bills_said.py: a car payment, subscriptions, the biggest bill, his hourly rate, and
  "my rate is $35 an hour" kept). A fresh review of sweeps 40 to 43 found eleven misreadings ("does" as a goat, a 2 ft
  bed as 2 inches, a planned breeding as past due, 8 oz candles as eight...): fixed, each tested (K-0525).
  Then decisions: "should I get goats or pigs?" side by side, "what animals should I start with?", how close he is
  to self-sufficient, what to build this winter; firewood sold or burned (his fuel prices), solar or a generator,
  a tractor bought or rented, what to charge to build a coop or shed for someone (materials, his hours, a margin).
  A fresh review of the decisions and bills found eight misreadings ("car" matching a Carpet bill, "3 days at 8
  hours" as 8, any "or" turning an animal question into a comparison...): fixed, each tested.
  Then a food's calories and protein from the USDA food table (core/nutrition_said.py), his next appointment, and
  "plan my day" as an example of the today plan; follow-ups to the day's choices ("what about rabbits?", "a log
  splitter", "a pound of potatoes", "24") made whole.
  Then the aquaponics water (pH, ammonia, testing), feeding the fish and winter greenhouse crops to the Greenhouse
  course's own lessons; an aquaponics tank's gallons, fish and grow bed (core/more_sums.tank_numbers).
  A fresh review of those found food matches gone wrong (coffee as a soymilk drink, 80/20 beef as lean), a 24 inch
  tank read as 24 feet, coop ammonia and pond koi sent to aquaponics: fixed, each tested.
  Then the house and garage: how often a furnace filter, septic tank, tractor's or mower's oil, chainsaw chain,
  chimney or water heater is seen to when he keeps no task for it (maintenance_said.typical), two-stroke oil at a
  mix ratio and copper wire for a circuit's amps (core/shop_sums.py). Then a room's drywall (it had been a stud
  wall), a driveway's gravel, a block wall's blocks and mortar, a roof's shingles, and the rules of thumb (fence post
  depth, tire pressure, outlets on a circuit, attic insulation) in core/house_sums.py. Then a winter's bales "for a
  cow", a garden's gallons by size, its rain and a sprinkler's time, an acre's orchard, an animal's manure and the
  fence around so many acres (core/more_sums.py). A fresh review of those found 23 misreadings (a comma read as 0,
  "3 walls" as a ceiling, epoxy as two-stroke mix, a car's air filter as a furnace's...): fixed, each tested (K-0526).
  Then plain arithmetic, a markup, interest, a loan's payoff and savings growth worked out in code
  (core/money_math.py), never by the model. Then the kitchen: whole tomatoes' water-bath time (USDA), safe cooking
  temperatures, sauerkraut salt, jerky, bread's yeast, butter and cheese from milk, honey from a frame
  (core/kitchen_sums.py). Then off-grid power: a battery's runtime from Ah and watts, a charge controller, an
  inverter, a bank's amp-hours (core/power_sums.py); the seeds a hole, a roof's catch "from a 1000 sq ft roof",
  water a person a day and a stove's wood a day. Then livestock: a counted flock's eggs a week, a bird's eggs a day,
  when chicks lay, a meat chicken's cost, a hen's feed, a goat's lactation, a plant's pounds "per plant", the fryers
  does raise a year. A fresh review of the kitchen, power and money rounds found 19 problems, some unsafe (raw-packed
  and mixed tomatoes timed, ground poultry at 160 F, an incubator answered with 165 F, an overflow crash): fixed,
  each tested (K-0527). Then selling: firewood delivered, duck eggs, honey by the pound, raw milk (with its legal
  note) at the market's prices, and how many to sell to make a sum (money_math.sales_needed); bales for the garden
  as straw. Then "how do I treat a chainsaw cut?" to the first-aid floor's bleeding steps (a tool's cut in
  `first_aid_floor._TOPIC`). A fresh review of the selling round found 11 problems (the firewood fix had refused a
  split rail fence's and a delivered shed's quotes, "for 3 months" read as $3, eggs by the dozen counted singly,
  cents as dollars): fixed, each tested; older too, a firewood shed priced as a rack and a $40 rack said as "$0".
  Then the seasons: "what should I do on the homestead in winter / before winter / in spring" to the season's month
  (homestead_year, its SEASON list fuller), the hens' water in a freeze, when to order chicks, bees through winter.
  Its review: a bare season ("this summer") no longer means chores, "before" works for every season, and a tool's
  cut is first aid only when treated or on a body part. Then the winter house (core/winter_house.py): drip the
  faucets tonight from the forecast's low, keep pipes and the well from freezing, when pipes freeze, propane's days,
  banking a stove. Its review: tonight's low from the hourly forecast until morning (never this morning's), Celsius
  thresholds, a grill's pounds never a furnace's, a tank's percent, shelf life and prices left alone, no heat lamp in
  the well house. Then keeping food: a crop "in a root cellar", the root cellar's temperature, the freezer's times
  (USDA, 0 F), eggs out of the shell, dried food and jerky (kitchen_sums). Its review: egg salad and other dishes
  that freeze poorly said so, cooked and cured meats their own times, dairy before meat, breast milk, freeze-dried
  food; a food without a figure (coffee, ice) left to the model. Then the shop's facts (core/shop_facts.py): pilot
  holes, joist spans from build_calcs' own table, studs, framing nails, deck screws, screw length, drain slope, a
  sheet's weight, sandpaper. Its review: grit only for wood or drywall, a machine screw or bolt never a wood screw's
  pilot, a header/rafter/deck span pointed to its own table, 16d sinkers 3 1/4 in, the IRC's drain slopes, A153.
  Then trucks and the tractor (core/truck_facts.py): tongue weight, towing and payload, gravel and firewood by the
  load, hitch balls, trailer tires, greasing, jump-starting, a small engine's oil. "How much does a cord of wood
  weigh?" now leads with the weight (core/firewood). The truck round's review: tongue weight from the weight said
  with its unit (never "16 ft" or "2 axle"), kg and tons; a ball joint, a tow truck, "carry over", jumping a fence
  never a hitch's answer; an old tractor's 6 volts warned of. Then his money now (core/money_now.py): how much he
  has (linked accounts, savings goals, or this month's in and out), his profit or what he's ahead for a period;
  "am I on budget?" to his budgets. Its review: a card's debt said as owed (never money he has), a goal as his own
  count, a negative month in words, an empty month said so, a bare "am I behind" or "my net" left to the model.
  Then the body (core/body_sums.py): what an hour of splitting wood, shoveling snow or other work burns at his
  weight, water a day, sleep, how much exercise. Its review: spoken and mixed durations, a distance or "all day"
  asked about, mowing hay a tractor's, errands, a pool pump and the sport of fencing none, minute rice and burnt
  toast still food. Then the weather's calls (core/weather_calls.py): frost tonight and what to cover, the next
  freeze, the next rain, burning brush, spraying, the hens tonight, from his town's forecast. Its review: days
  without a low, an unknown wind, today's and tomorrow's rain, a forecast not reaching today, km/h, trash
  burning left alone, tonight's freeze never this morning's.
  Then preparedness: hooking a generator to the house (a transfer switch or interlock, never a backfeeding
  cord), emergency food, a generator's tank, storing gas and how much to keep. Its review: an ignition interlock
  or a dog's food never caught, diesel and propane their own answers, a truck's tank never a stockpile.
  Then producing: sap to syrup and taps per tree, wool "from a sheep", wine's sugar, a sourdough starter,
  mushrooms on logs, saving seed, beeswax and lard (core/making_facts.py).
  Its review: cider its own (juice alone), wine's sugar to its gravity and scaled, wild mushrooms and other
  lookalikes never answered, taps by the tree's size (core/maple_syrup.taps_for), milk per day.
  Then the garden's troubles (core/garden_trouble.py): aphids, squash bugs, hornworms, beetles, slugs, mildew,
  blossom end rot, splitting and yellow tomatoes, deer, rabbits, groundhogs, the gentlest way first.
  Its review: each row needs its subject in the garden over the whole question (a pet rabbit not eating,
  tomato sauce, aquarium snails, slugs for the hens never), Bt, iron phosphate and sulfur said accurately.
  Then the water system (core/water_system.py): pressure tank, pressure switch, the house's gpm, a long line's
  pipe, a pump for a well's lift, shocking and testing a well, a hose's flow, weak pressure.
  Its review: a stove's, toilet's or heater's pipe never a water line's, "well" only as a noun, blood and tire
  pressure never, a shock from the well a ground fault, the switch's 240 V and shocking's safety said.
  Then the kitchen's weights and swaps (core/kitchen_swaps.py): a cup's grams, cups in a pound or bag, and
  substitutions read by what he's out of; the converter says "1 US Cup" and knows "a foot".
  Its review: a hummingbird feeder, milk replacer or incubator never a baking swap; only what he's out of read.
  Then money (core/service_rates.py: a side job's usual rate; core/money_rules.py: an emergency fund from his own
  spending, 50/30/20, side income's tax by country, selling eggs, baked goods, raw milk, firewood; a pig's and
  lumber's prices in core/farm_prices). Still to the model: a freezer's hours on a generator.
  Its review: a house, car or stocks sold never side income's tax; store lumber never the farm table's.
  Then hard times (core/fix_rules.py: an engine that won't start, a smoking stove, warmth without power, boiling
  and storing water, a first aid kit), each animal's cold and heat (animal_facts COLD/HEAT), a pump that won't stop.
  Its review: a sump pump never told to switch off, a solar or electric machine never the gas checklist.
  Then making (shop_facts: welders, rods, concrete, lumber, joists, board feet, a car battery; making_facts:
  charcoal, biochar, tanning, candles, tomato sauce). Still to the model: a 4x4's load, the strongest joint.
  Then the land (core/land_rules.py: ash, soil tests, lime, cover crops, fruit trees, grafting, swales, ponds, a
  greenhouse's size, keeping the harvest), a panel for a battery, and a generator's own watts against a load.
  Then the body's numbers (heart rate, blood pressure with 911, steps, sets, running, sleep), a flat tire, and
  what an enterprise makes (core/enterprise_sums.py: meat chickens, pigs, honey, garlic, a market garden, hay,
  timber, cow-calf, starts, woodworking) with the best bets. Still to the model: a food truck, selling online.
  Then the animals' care (core/animal_care.py: bloat first to a vet, egg-bound, sneezing, feathers, off feed,
  temperatures, hooves, vaccines, heat, pregnancy, bottle kids, flies, predators, fences, poisons).
  Its review: "kid" is a child unless a goat word is said (K-0528). Then the house's fixes (core/house_fixes.py:
  toilets, drains, faucets, breakers, GFCIs, drywall, doors, water heater, pilot, furnace, roof, drafts, mold, mice,
  ants, dryer vent, disposal, weak shower). Its review: heat at the electrics first; one guard for not-the-house.
  Then growing (core/crop_growing.py: potatoes, tomatoes, peppers, carrots, onions, strawberries, blueberries,
  raspberries, asparagus, troubles, companions); raspberries' pruning (orchard.BRAMBLES, "prune" never plums).
  Then preserving and making (core/kitchen_making.py: lids, seals, pickles' time, bacon's cure dose, ham, smoker
  temps, chickens, aging beef, deer, sausage, yogurt, butter, cheese, vinegar, dehydrating). Its review: sausage
  salt was 2 to 4 times too much by the spoon (fixed), cure #2 for dry sausage. Then "what do you know about
  goats?" lists what her own tools answer (core/capabilities.know_about); "what do you know about me?" now reads
  back his own memories (question_plans._person). Its review: People & Pets, his own things and times left alone;
  every topic word must match; newest memories. Then off grid (core/offgrid_rules.py: composting toilets,
  humanure, greywater, rainwater, wood stoves, batteries, wiring, net metering, heat and cold, spring house, root
  cellar, solar oven, rocket stove, cheap building, shed permits). Its review: the cheapest build a dwelling's only,
  a kitchen stove never a wood stove's. Then the woods (core/woods_rules.py: felling, woodlots, maples, foraging,
  rabbits and deer, cartridges, seasons, knives, ammunition, trapping, the rule of threes); "build a fire in the
  rain" was the fire emergency's, now bushcraft's (first_aid_floor._FIGURE). Its review: that exception had quieted
  real fires (fixed, narrow on both sides: K-0529). Then crafts (core/craft_rules.py) and machines
  (core/equipment_rules.py: tractors, implements, PTO, diesels, mowers, fluids, the check engine light, oil, belts,
  tires, hydraulic leaks); "bleed a diesel" had got the bleeding first aid (fixed). Then answers joined to doing:
  after "how often should I change my brake fluid?", "add that to my maintenance schedule for the truck" makes the
  repeating task (core/follow_on.schedule_args; miles or hours left to the Maintenance screen, never twice). And
  after "when should I start my tomato seeds?", "remind me when it's time" puts the step on his calendar on its day
  (core/follow_on.planting_reminder). One shared word no longer names his task (maintenance_said.task_named).
  A flock's feed for the hens said or his own (animal_facts.feed_for), and "add that to my shopping list" after
  feed, hay or seed potatoes puts what to buy on the grocery list (follow_on.shopping_items). "Save up for that"
  after a price worked out in code (a build, the hay) starts a savings goal (follow_on.savings_args). "Remind me
  when it's time" also after garlic and a tree's pruning. What a purchase costs (a cow, chicks, bees, a tractor, a
  generator by its watts, keeping hens) is a table in code (core/buying_prices.py, the Budget app's buying_price).
  Then the hatch's other questions (eggs to set for so many hens, storing hatching eggs; eggs to eat never get
  its "never the fridge"), how a homestead makes money (enterprise_sums.best_bets, his own best seller), and a
  room's square feet, a slab's concrete by its thickness, walls' R-value, a house's heat load, a nap. Then
  common appliances' draw and a battery running one (the typical fridge and freezer now cycle: 7.6 kWh a day of
  essentials, not 10.66), "2x4s" as lumber never a size, wood glue, what sells at a market, a 3D print's cost
  (core/print_sums.py), cooking times by weight (kitchen_sums.cook_time), US quarterly and self-employment tax, and
  the dentist, vitamin D, BMI and a flu shot. Then canning safety, reviewed three times (K-0531): a water bath asked
  of any low-acid food is core/canning_times.bath_no's plain no first, in the turn's lesson step, never a near miss's
  or the shortest food's time, tested acid recipes never a no; and freezing tonight, seeds' years, a pond's gallons
  and a yard's weight (house_sums.water_volume, .yard_weight). Then (sweeps 98 to 102, each reviewed fresh): when
  bills are due, a forge's heats, a wick, a quilt's price, a generator's running cost and propane, a meat bird's feed,
  pricing handmade work, a farm fence on T-posts (build_calcs.farm_fence; K-0532), a fence by the foot, drying
  lumber, and one appliance's battery and panels (homestead_estimates.appliance_battery). Then (sweeps 103 to 106):
  a greenhouse's heat, micro hydro, wind, a battery's years, a side business and its books, a woodshed, a pole barn,
  the land's sums (core/land_sums.py), a trip's fuel, the truck's rules, ducks' and quail's feed, bees, a tomato's
  water and a root cellar. A stopped suite run leaves files in the worktree's data/: let a run finish, or clean them.
  Then (sweeps 107 to 109): personal money's rules, water and staples stored, the kitchen's basics, selling
  online, and his commands (a reminder at a time, items to his list). Sweep his own commands with tools/turn_probe
  (a whole turn on throwaway data, the model stubbed; K-0533): still the model's there, his garden's plantings, a
  project's progress, today's solar and battery, his goals and streak (some may be question plans: read first).
  Then (sweeps 110 to 112): the bank's charge, today's solar, his projects, and logs as he goes (readings, rain,
  jars, eggs, upkeep done, a meter, a bill paid). Then (sweeps 113 to 120, 2026-12-03; tools/turn_probe now
  continues a conversation on "> "): a debt to a person, the freezer's temperature, a project finished, follow-ups
  ("and a month?", "what about 300?", "and a freezer?", "what will it need?"), sleep said and asked, a cord burned,
  a winter's propane, lye for an unnamed oil, a cow's day, a cure's salt, a solar system's price, what's left on a
  project, his usual energy bill, his flock's count, a day's calendar, the winter's cords and days to his frost
  (K-0535). Still the model's from the turn probe: an IOU to him ("Mike owes me $50": no store for money owed to him
  outside orders; ask Zac before making one), "half done", savings' runway, "what should I work on today" (a
  question plan), a goat's feed cost, honey this year, the weather on a day without a town. A follow-up that swaps
  a thing for a span ("how many days until my 2 week vacation?" + "a month") is fixed. Then (sweeps 121 to 125):
  jars by weight (canning_yield.weighed, reviewed ten times: read it before changing it), canning altitude, a well's
  bleach, feed costs, a doe's year, a woodlot, laying hens' sums, the farmers market, a market garden. Still the
  model's: rice to store for a family, pectin for jam, a homestead dog, cheese's time, egg profit a dozen without a
  flock. A reviewer subagent hung for 44 minutes once (stopped; nothing changed): give reviews a narrow brief.
  Then (sweeps 126 to 132): staples, pectin, cheese, a homestead dog, egg profit, brewing, maple, cider, welding,
  plain plan answers without the model (Sheet.plain), selling this weekend, chores, the truck's and the house's
  how-tos, exercise totals, recipes by food. Before adding a rule row, call the module's answer function: twice a
  new row shadowed one MIA already had. Still the model's: "did I feed the chickens today?", "what should I learn
  next?", "why is my outlet not working?", "my dryer won't start" (house_fix reaches them, no rule answers).
  Then (sweeps 133 to 139): all four of those, off-grid days, propane's order date, the well's backup, the
  generator, the day's power and the water tank. core/did_it's question-or-statement test (`_ASKS_OF_SOMEONE`,
  `activities`) took five reviews to settle: a subject then a verb from its list is a question; read the reviews in
  tests/test_hundred_thirty_*_sweep.py before changing it. Still the model's: an IOU to him, "half done", savings'
  runway past his costs, the weather with no town set.
  Then (sweeps 140 to 144): his business (who owes him, orders, invoices drafted, margins, tax), buy or build,
  the hens, the garden's year, his week. A route's regex is tested without its gate (K-0537): a new route that
  shares words with an older one takes the older one's exclusions. Still the model's: adding or completing an
  order, low supplies (no reorder level anywhere), hours on orders, a goat's due date (no breeding record), honey
  taken (no hive log), "add fix the gate to my list" (tasks need a project: a loose to-do list is worth asking
  Zac about).
  Then (sweeps 145 to 147): orders added and marked by voice, the homestead's how-tos, one debt's payoff, a
  store's spending. A route that writes needs every part of the sentence read (K-0538: nine ways the order
  words wrote the wrong record). Still the model's: saving a month for something with no price, savings by a
  date, "how much do I spend on gas" (present tense: an average, not this month).
  Then (sweeps 148 to 150): his usual spend, saving for a purchase, free time, a project's next step, timers,
  alarms, notes and the weather. Still the model's: "plan my weekend" said as a command (the plan matches by
  meaning once the embedding model is back), a timer cancelled or its time left, a stopwatch, how far to town,
  "I'm bored"/"I'm tired", reading his messages or email (the email inbox files are another session's).
  The today plan's free-time words were checked after it (75d1d424).
  Then (sweeps 151 and 152): timers' time left and cancelling, the seasons, a product made into stock, "do I
  have a table saw?". The full suite crashed twice in a Qt extension module (no test failed; the next run
  passed): intermittent, on the PC's PySide6; if it repeats, run with -p faulthandler to find the test. Still
  the model's: starting a build by voice, materials used up.
  Then (sweeps 153 and 154): his sales by product, shop hours, a recipe against his stock. Names matched whole
  pick the fullest of two ("walnut cutting board"); counts in words run to twenty.
  Then (sweeps 155 to 158): builds, materials used, the greenhouse's readings, his last time, sleep, weight,
  habits. Still the model's: water drunk and steps (no record of either: a feature to ask Zac about), "quiz me",
  books read, the greenhouse's fan (the node's to switch, with his yes), what the greenhouse produced.
  Then (sweeps 159 and 160, 2026-12-04): every task a mission (DEC-0300), money owed (DEC-0301), water and steps
  (DEC-0302); steps this week, the greenhouse's year and status, MIA Pocket by voice, today's plan, solar now,
  missions, savings toward a thing (559c7243, d9a183af). tools/turn_probe needs PYTHONIOENCODING=utf-8 on Windows
  (an arrow in a reply stopped it). Still the model's: "quiz me", books read, the greenhouse's fan, how long off
  grid, "what's due on the truck?", rain so far, "what's the battery at?" (whose battery: left alone).
  Then (sweeps 161 and 162): rain so far from his gauge (weather_watch.rain_said), one thing's upkeep
  (maintenance_said.due_for), and how long his stores carry him off grid (core/offgrid_runway: power, water,
  propane, the weakest named; 9d5a6ada, 708022bf). Next for the runway: food stores (no days-of-food figure exists:
  the pantry has no calories per unit), and the greenhouse's fan stays the node's.
  Sweep 163: the books he finished (did_it.books_said, 0080d9c0). "quiz me" is the model's by design: it opens the
  textbook quiz mode (core/conversation_modes QUIZ), and "quiz me on first aid" a drill (core/drills). Every miss
  from the 2026-12-04 fifty-sentence sweep is now answered or decided; next sweep: a fresh list of his questions.
  **MIA OS desktop (2026-12-07, DEC-0304):** Zac wants MIA OS a normal desktop (taskbar, files, windows), Windows-
  style, in the Aquatic look, with full-screen MIA a mode of it. Mockup approved ("so freaking good"):
  https://claude.ai/artifact/MzBQM21UzP6WPy8UhSgueH. Plan: `docs/mia_os/MIA_OS_DESKTOP_BUILD_PLAN.md` (T-0070), D0 a
  spike in the VM first. He has the USB stick now (graphics card test first, WAITING_ON 0m); the SSD is only for MV-01.
  Desktop answers (Zac, 2026-12-07): keep the old login as a fallback, Meta+M, MIA OS on the USB stick after the
  graphics card test, the eight destinations as desktop icons. Qwen4 (released 2026-12-04): findings and a test
  plan in `docs/future/QWEN4_EVALUATION.md` (WAITING_ON 0zzF), run on the PC once Ollama is reinstalled.
  The sweep's open misses are done (2dead54): "what did I sell last week?" (money_periods.sold_in), a build's
  materials, lumber, tools and progress from its needs list (core/build_questions), and hay from the inventory
  (core/hay_said). Still open: "when is the goat due?" (no breeding record yet).
  **Desktop build, 2026-12-07 (while Zac was away):** D1 look (core/kde_theme.py -> os/plasma/: scheme, glass
  theme, wallpaper, global theme with a bottom taskbar, splash, app icons), D2 companion (org.mia.Desktop),
  D3 search (core/desktop_search.py + os/files/mia-krunner), D4 app entries and windows (core/desktop_entries.py,
  gui/app_window.py) are built and checked in the base image (spike workflow); then D5 notifications in Plasma's
  tray (core/desktop_notify.py + the companion's Notify, "Why?" opens her page), D6 the file manager (right-click
  Ask/Keep/Receipt through os/files/mia-file, her Place, a new read_my_file tool) and D7 the switch (Plasma the
  default login, "MIA (full screen)" kept, Meta+M toggles full-screen MIA, "Back to the desktop"). Progress per
  stage in the plan's "D5 to D7 progress"; D8's Today card, taskbar line and sound theme; the login screen's
  wallpaper and Plasma preselected (plasma-login-manager's [Greeter] keys). Every container check (D1-D3, D6, D8)
  passes in the base image. VM run 47798036253 (theme only): boots, her session's front end in 4.2 s, Plasma's
  desktop in 7 s; the suite in the image failed only on two skill XP tests with fixed September dates (fixed,
  b624a26). VM run 47822479104 (D9's checks): 10 of 14 yes; the four no's
  were the test's own gaps (no one signed in, Dolphin never run, a pgrep pattern killed by pkill) and the
  screenshot step lacked ImageMagick: fixed, with her Place now retried every 30 s (the plan's D9). VM run 47869908152
  (f5e198b) stopped earlier, at the session step: her session file wasn't written in a minute (it is in a minute
  here, and was in the run before); the step now prints her runtime's status and log and starts her once more.
  Run 47911150914 (e49e431) showed why: port 8765 was taken by a second runtime, started as Fedora's first-boot
  setup user (plasma-setup) by her companion's autostart in its Plasma session. Fixed 2026-12-08: os/files/mia-companion
  runs only for login accounts (UID 1000+), and the VM checks no python runs as plasma-setup. The
  next run (dispatched by hand) should be all yes: read its "D9" lines and SHOT-PNG-BASE64. The VM run on this branch (started by hand,
  mia-os-vm.yml) gives the first real Plasma screenshot in the look (shot 5-plasma; small copy in its log).
  D0 done (results in the plan's D0 section): all yes except the QML widget's live D-Bus call, which is to be
  tried in the VM's real session at D2 (fallback written). With Zac at the PC today: Ollama is back on the card (0zz9 closed), the Qwen4 test (0zzF, running), the
  graphics card test from the USB stick (0m).
  Sweep 164: his shop asked plainly (a product's cost, hour and time, open orders; 4b467d61).
  Sweep 165 (2026-12-07, a cloud session: tools/turn_probe runs there through tools.cloud_tests.stub_missing(), a
  three-line wrapper): his hens counted and when they came (flock.hens_said, never an age it doesn't know), one
  crop's year and its planting (harvest_log.crop_said), the week's wins this week and last (reminders_view.week),
  meat in the freezer, one thing in his pantry (core/pantry_said, asked last). Left to the model, each checked:
  "how many eggs did we get this week?" with no flock (get_eggs leaves it to the pantry: fine with a flock),
  propane and the water tank (only for a source he tracks), "this weekend" (the question plan's). Still open, a
  fresh look each: what he sold last week (no sales-by-period answer yet), a goat's due date (no breeding record
  exists: animal_facts needs the date said), hay on hand and how long it lasts (no hay store; the inventory?), a
  build's progress, materials, enough lumber and tools to borrow (project_needs / what_can_i_build by name).
  **MIA Pocket** (the 3DS, devices/pocket/): Phase 2 built (2026-12-04, 93ae09c6): the PC's /api/pocket/v1 on its
  own listener (Settings > MIA Pocket, off by default), pairing by a code, and the 3DS's net/json/store/link wired
  into Home and Chat; the link's C is also run against the real server (tests/test_pocket_client_sim.py, needs
  MSYS2's gcc; Windows' Smart App Control now refuses the just-built test program, so on the PC it skips and says
  so). Phase 3's first cut built (1c77c561): Missions (the quest journal) and Homestead (the greenhouse, read only)
  on the PC and the 3DS. Next: the concept's icon grid on Home, Chat history scrolling, Tools, POST /actions; and
  marking simulated greenhouse readings needs the node's export to say so (homestead/). See the screens in Azahar
  first (0zzC). Every call to MIA runs on the link's own thread (src/worker.c), so the screens never
  wait on the network; the thread itself is compiled only (the host simulation drives link.c directly).
  Zac then asked for the screens to flow as one intelligent AI OS: findings and a proposal in
  docs/INTERFACE_CONSOLIDATION_PLAN.md; he'll brainstorm the layout first (WAITING_ON 0zzA). Done now: Agent Activity
  folded to one line (DEC-0298), a stray "null" on the Dashboard and Missions.
  Still to the
  model: a market garden's income, sun hours in a month (needs
  NREL data for his place); from the 2026-12-02 probes, still: biodiesel, and the dozens of phrasings no probe has
  tried yet (run another: tools/live_sweep after Ollama, or the stubbed probe in the scratchpad's sweep100.py way). Sweep method that works: review21/probe.py (full turn, model stubbed) for the route,
  then where.py for the plans with real embeddings on what shows "model". Next: more multi-turn sweeps; after
  Ollama back on the card (2026-12-07), a live sweep on the GPU to judge the model's own answers.
  Next: run another live sweep (tests/live_model_check) after any new routes, and have a fresh reviewer try everyday
  sentences against them (K-0506).
- Waiting on Zac (docs/WAITING_ON.md): the printer and Etsy steps, 0zz3 to 0zz6 and 0zu.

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

**2026-11-30, later: the 3D print business** (Zac: "MIA running and controlling all aspects of a 3D print business
... connect with my printer and make prints and watch them (Bambu Lab P1P) ... order materials, set up the store, get
sales, basically everything but package and ship"). The plan and its status: docs/future/PRINT_BUSINESS_PLAN.md.
Built, with two Fable reviews' findings fixed:
- The P1P on his own network (core/bambu.py, no new library: MQTT, FTPS and the camera over TLS, one kept-open link,
  commands confirmed, certificates pinned), with a simulated P1P for tests (core/bambu_sim.py).
- The Printer page (Money & business): status, pause, resume, stop, light, speed, the camera, files, the queue, filament,
  the shop and setup. Voice tools, and a glasses card.
- The print queue (core/print_queue.py): orders into prints, counted into the books, and ready to pack.
- Filament with days left and a reorder list priced from each spool's page (core/filament.py).
- The store (core/print_shop.py): cost, price, listings for Etsy and Shopify, posts to share, and the print shop in the
  morning briefing.
- Then: Zac picked Etsy (DEC-0297, the default shop now), and Etsy's own orders file brings sales in as orders
  (core/etsy_orders.py: the Printer page's Bring In Etsy Orders, or "import my Etsy orders" from his Downloads).
- The print catalog (core/print_catalog.py): ten parts, homestead first, each made at his sizes with a picture, on the
  Printer page and by voice ("what can you print for the homestead?").
- Once connected, Draft On Etsy also creates each product's listing on his shop as a draft (core/etsy_api.draft_listing).
- Etsy sales also come in by themselves once he connects his shop (core/etsy_api.py, Etsy's v3 API, read only, every
  10 minutes; never tried against Etsy itself yet).
- Waiting on Zac: WAITING_ON 0zv (LAN Only mode, Developer Mode, IP, access code, serial: then Add And Test; his
  printer wasn't on when asked), 0zz (an Etsy app and Connect To Etsy), 0zx (his figures), 0zy (what each file
  makes), and opening the Etsy shop. The first test against the real printer will show whether the
  FTPS upload and the camera behave as the simulator does: watch for "couldn't put the file on the printer".
- Next: orders arriving from the shop's emails (waits on core/email_inbox.py), the business desk's follow-ups for
  printed products, listing photos from the camera, and per-entry undo for the queue.


**2026-11-30: adventures** (docs/MISSION_SYSTEM.md section 1, roadmap item 4; core/adventures.py). Built and
Fable-reviewed, its 14 findings fixed:
- "today I'm building a bench", "make the chicken coop an adventure", or a project's Make It An Adventure button make a
  mission named for its guild and his rank ("Woodworkers' Guild, Apprentice Quest: build a bench").
- Its objectives are the project's open tasks, each ticking itself when done (the new `project_task` measure; a task
  done now says a finished mission ready), else a furniture plan's steps, else a trade job's (every step for an
  Apprentice, a phase each at Journeyman or above).
- The morning quest log offers one in view: a project started today or yesterday, or a one-off event today that names
  something to build ("Build the coop"). "Make it an adventure" then makes that one.
- Said in passing it's strict: only a verb that makes something new takes a plan's steps ("I'm fixing the deck" never
  does), a one-word name only as the whole thing ("a bench", never "a bench grinder"), and an ordinary sentence
  ("I'm making dinner today") falls through to the normal turn.
- Left open (design gaps): tasks added to a project after its adventure is made aren't objectives; the real-gain
  reward (the finished piece into his things, a plan's recipe unlocked: MISSION_SYSTEM.md rule 3) is next on the
  roadmap row.
- At the PC: say "today I'm building a bench"; open a project with tasks and press Make It An Adventure, then tick a
  task and watch the mission move.
- Loose ends found: tests/test_fable_review_routes.py::test_a_reminders_day_is_the_one_after_the_task fails on a
  Monday (today's date), before and after this work. In the PC checkout, test_connections fails on another session's
  uncommitted docs/specialists files, and test_runtime, test_data_root and test_server_app fail on that checkout's own
  data and logs; all pass in a clean checkout. A review run left data/missions.json.unreadable-20261130-170638, a
  byte-identical copy of missions.json, safe for Zac to delete. The pc.disk loop opened T-0061 (free space on the PC).

Next in the build queue (unchanged below): the business desk's steps, work and weather planning for the garden and
animals, more furniture plans, electronics from verified blocks, whole-range checks.

**2026-11-29 (see docs/CURRENT_STATE.md for the whole list).** Built and Fable-reviewed:
- The deck and house-wall framing sims.
- The house build in order with the weather (core/build_sequence).
- Store price comparison (Lowe's and local hardware).
- Furniture plans with lettered parts and an exploded drawing (core/wood_plans, on the Library's plans shelf).
- The business part of the morning (core/business_morning).

**Later on 2026-11-29: the self-reliance layer** (see CURRENT_STATE):
- four courses (greenhouse, chickens, preserving, crafts);
- My Homestead, with its areas, guilds, titles and missions;
- missions that finish from evidence.

The full plan is docs/future/FULL_VISION_ROADMAP.md. Its next items:
- the year plan (what each month is for across the nine areas, offered as that month's missions);
- drills and labs for the new courses;
- adventures from the day's project;
- the morning quest log.

Next in the build queue:
1. The business desk's steps 2 to 7 in docs/future/BUSINESS_DESK_AND_DISTILLATION_PLAN.md. Leads wait on
   core/email_inbox.py, which another session is building.
2. Work and weather planning for the garden, homestead and animals, as build_sequence does for a house. Zac:
   "I want her to be this smooth on construction, homesteading, gardening, animals".
3. More furniture plans and the Library's room filter chips.
4. Electronics from verified blocks (Pico support, about 20 more parts).
5. Whole-range checks for the house calculator, the shed and the deck, like tests/test_wood_plans.py's.

Zac's steps:
- Say "my town is Murray, Kentucky" to MIA, so she picks his Lowe's.
- Answer Q-0022 (build a training set from his own record to sharpen her local model; never from Claude).

**2026-11-28: houses, their costs and savings goals (Zac, 2026-11-28: "help me build houses and understand the finances, materials, steps ... generate costs ... savings goals for builds"; the plan is docs/future/HOUSE_BUILD_AND_SAVINGS_PLAN.md, from a look at blueprint.io).** Built and Fable-reviewed, three of the plan's six steps:
- Step 1, a house's shell in code (core/build_calcs.house): "what do I need to build a 24 by 32 house?" gives
  the foundation (slab or crawlspace), floors, walls (2x6 from zone 3), trusses or rafters, roofing, sheathing,
  wrap, siding, insulation by IECC 2021's climate zones, drywall and the cut list, ending with the permit note.
- Step 2, its cost (core/build_cost): "what would a 24 by 32 house cost to build?" prices it by phase, with his
  own Workshop price for a material of that exact name first, else typical late-2026 prices said as estimates,
  to the nearest hundred, with a 10% contingency, what it assumed and what isn't in it. Only a build-cost question
  reaches it (never "cost to heat" or a dog house). No basement yet.
- Step 4, savings goals (core/savings_goals, kept in the budget store, sealed): "start a savings goal for a 24 by
  32 house by June 2028" (the estimate becomes the target), "I put $300 into the house fund", "how are my savings
  goals?"; a month and a paycheck from his salary paydays, and how far behind an even pace. The Money screen has a
  Goals tab. MIA only keeps the count: no money moves (Plaid stays deferred).
- Also: "how much plywood do I have?" and "where's my drill?" across every store of his things
  (core/stock_lookup), never a made-up place.
- Step 5, the paycheck plan (core/paycheck_plan): "plan my paycheck", "what should I do with my next paycheck?":
  every job paying that day summed, overdue bills and the bills and debt minimums due before the next payday,
  the budgets' share (less their own bills), each goal's share, and what's free or short; business records left
  out; nothing moved. On the Money screen's Goals tab.
- Step 3, the framing sim (core/frame_sim): "simulate building a 10 by 12 shed" frames it in nine steps judged in
  code (diagonals, joists, subfloor, studs, header and jacks, bracing, a rafter by the slope factor, rafter ties,
  drip edge), a miss naming its carpentry lesson; a finished run is carpentry practice, and "make it a mission"
  puts the real build's steps into Missions with the shed's numbers. Voice only so far.
- Next: the framing sim on screen (the frame drawn to scale as it goes up, parity), more structures in it (a
  stud wall alone, a deck, a house's wall), and the electronics side of the Blueprint idea. Q-0020 (store prices
  through her browser) and Q-0021 (paycheck transfers once a bank is linked) wait on Zac.


**2026-11-26: conversation, money and automation sweeps.** At the PC: "what about this month?" after a spending
question, "and the card?", "every Sunday tell me what's due this week", "can I afford a $500 purchase this month?",
"what's a good side hustle for me?", and from round 18: "teach me something", "what should I be doing on the
homestead this month?", "I spent $40 on screws and 2 hours on the shed" (both kept, said together). Also built: a
conversation's thread across turns ("and groceries?" after "what about this month?") and "Something I flagged today"
in the evening wrap. Round 19 too: "how's the garage rewire coming along?", "did I spend more this month than
last month?", "do I have enough firewood?" then "about 5 cords". Then: "what has the shed cost me?", "what's overdue?", "what do I
need from the hardware store?", "what's my best-selling product?". Her asks answered in code (core/her_asks: fuel, burn rate, town,
firewood). Skills sweep: knots, chainsaw, root storage lessons; garlic dates.
Then the LLC lesson, a build kept up across turns ("a 10 by 12", "add it to my projects"), and false claims
about projects or expenses caught. Fishing: a catch said whole read in code, "go back" after it, spending on
"fishing gear" from what names it; a reminder's "Saturday morning" kept as 8am.
Money conversation: afford with a thing named, what's left this month, bills still due with minimums, "I paid the
electric bill" marked in code. Automation: standing reports kept, listed and stopped by voice in code. Garden: his frost date kept from his words,
undoable. Guitar: practice logged to his course, "what's next?" after it.
Vehicles: "the mower needs new blades" on the Riding Mower, "what has the truck cost me?" its own costs.
Preparedness: a winter storm's checklist from his records, "what am I missing?" his kit's gaps.
Money stress: "where can I cut back?" from his records. Calendar: cancel an event safely. Fitness: tomorrow's
workout. Rentals: "the tenant paid $1800" recorded in code, and an honest
property summary. Sunset and daylight left in code. A build dashboard and engine map exist as private claude.ai pages (ask Zac for the links; their numbers
are a snapshot of Nov 26 and could be refreshed from git by a scheduled task if he wants).
Open (needs a design): adding the bait to a catch after it's logged ("it was biting on a green pumpkin worm"): catches
are life events, never rewritten, so it would be an amending event of its own.
Next (no decision): more of her asks there as sweeps find them, and more sweeps (the corpus's areas); "why?" after a code answer needs a better idea than repeating its reasons. Waiting on
Zac: Q-0018 (the writing shortcuts), Q-0019 (a fire how-to through the emergency floor).

**2026-11-25, late: brainstorm round 16** (docs/future/JARVIS_BRAINSTORM.md). Built: the homestead's health line
the Sunday money pulse, what she learned this week and his hobbies' progress. At the PC: "how's the homestead?",
"how's my money this week?", "what did you learn this week?", "how are my hobbies going?", "what does my week look
like?" (the week now ends with a look-ahead: holidays, weather against his plans, feed, the garden, low supplies).
"Tell me when..." is built too (core/condition_watch.py): at the PC say "tell me if it freezes tonight", "tell me
when we're down to a dozen eggs", "what are you watching for me?"; and "before you go" (core/trip_eve.py: "what do I
need for my trip?", and the afternoon before a planned trip). Round 16 is all built. Round 17 so far: the money
pulse names the two biggest expenses behind a drift, the evening wrap names a hobby streak, a pantry watch offers the
grocery list ("say add coffee to my grocery list"), and a new trip offers its last like trip's packing list ("copy the
packing list to <trip>"). Also built: after his second correction in a week of something she does on his standing yes, she offers to ask
first again ("ask me first for grocery add"). Left from 17: the lock-screen look-ahead
(Zac's say); a homestead tile (Muse). MIA's own approval cards now show on Home under Waiting For Your Yes (web/welcome.js,
Approve / Not Now; plain styling, Muse may restyle it), and a planned trip's card has a "Copy N from <last trip>"
button (gear.copy_last). The live sweep's "anticipating" area checks them.

**2026-11-25: interactive labs** (`docs/future/INTERACTIVE_LABS_PLAN.md`; CURRENT_STATE has the whole of it). At the
PC: open Classroom > Hands-on labs; build the blink lab in the simulator; say "walk me through building the pot lab",
then "next step"; "give me a survival drill", then answer "B". Waiting on Zac: `pip install platformio` (flashing his
board) and Wokwi or QEMU for running real sketches (online with a token, or local and serial-only). Next build: drills
for other courses (canning safety, a power outage, the flock) from their own verified sources, then the guitar and
carpentry on the same frame. Phase B of the smart-ag plan, named next below, is done (2026-11-24).
Later: Build With Arduino for his Mega and Nanos, Ask MIA on course pages, and My Bench (Learning > My Bench). At the
PC: "flash the blink lab to my nano"; on My Bench, put an HC-SR04 on the ESP32 and wire ECHO straight to a pin.
Waiting: SearXNG isn't running on the PC, so "look up the specs for..." can't search yet (docs/ONLINE_LOOKUP.md).
Loose end (fixed 2026-11-25, ad92e570): "what parts can I wire in the simulator?" now reaches part_specs alone.
Then: "build me a motion light" and saved builds on My Bench; MIA describes her own plans (the Life Enrichment
Protocol as a plan); MIA can hear (the Vosk model is in voice_models/ on the PC). At the PC: say "can you hear me?"
with the mic; on My Bench, "build me a tank level gauge", Put It On The Bench, Save This Build. Next ideas: brainstorm
round 13 (the greenhouse node as the ESP32 capstone, drills for the flock and money, a part from a photo).
Since: the flock, money and business courses and drills are built; bench designs can report to MIA (needs MIA's
server listening on the home network: Phone Access with server.host 0.0.0.0 and port 8765 open, his call). A part
from a photo is built (Look reads a module's model and ties it to its spec). The capstone is built (2026-11-25,
4c565a85): stage 7 of the ESP32 course, the greenhouse's safety brain, a watchdog lab (an LED for the pump, hb and dose
typed in the serial monitor, safe after 15 s of quiet, BOOT a stop for good), simulated too; it touches nothing in
homestead/ and only points at homestead/firmware/safety_mcu, whose own LED test is the greenhouse's next milestone.
At the PC: "simulate the watchdog lab", "why does the watchdog lab refuse a dose?". Left from round 13: Wokwi or QEMU
(his say). Since: first aid drills (a deep cut, choking at dinner) and how-tos ("how do you use a tourniquet?") in the
emergency floor's own words, asking for a drill never tripping the floor; the fifth review's seven fixes. At the PC:
"quiz me on first aid", "how do you do CPR?".
Then a live sweep of twenty everyday questions, its misses fixed: a cut-list drill; a materials or concrete question is
a lookup (material_list without keep, and the pure calculators observe), said as worked out; the calculators get his
own words (prompt_arg on the model's path too: green beans had been refused); how-tos from her own courses' lessons
(core/lesson_answer.py: fire in the rain, creek water, a chisel); net worth, beginner projects and survival how-tos off
the wrong plans; "The Dungeon." off answers. Still open from the sweep: "how much water should I store for two weeks?",
"how long will my generator run on 5 gallons?", "how many chickens for a dozen eggs a week?" (answered from memory: each
wants a small calculator: built 2026-11-25, core/homestead_sums.py), and "how many fence posts for 200 feet?" reaching
find_plans (fixed 81aa4292: a materials question with its size is answered in code). "How many days of water do I
have?" matched three tools; now it says both, the pantry's drinking water and the property's stored water (60497434).
Then a sixth review: the first-aid drills' practice exception had silenced real emergencies ("she choked at soccer
practice and can't breathe", "I cut my hand with the drill"): fixed first (91a78048), with its other findings
(fcdca1b9). A second sweep (money, business, hobbies, the everyday): a reply claiming a change no tool made is said
honestly (core/claim_check.py, Fix-It kind claimed_done); "remind me to X on a day" goes on the calendar; the day his
words name wins over a made-up date; "what's on my calendar tomorrow?" is tomorrow's (57992c89); the tax set-aside
question reaches its tool (415bf3e1). At the PC: "remind me to check the oil Saturday", "what's on my calendar
tomorrow?", "how much do I owe in quarterly taxes?". The seventh review's fixes (a5291a72: an emergency said right
after asking for a drill; 6cbec975), a third sweep on conversation (a86f327e: expense dates and an Animals & Feed
category, tone examples never this conversation, a thanks without a bill tacked on), "what's my next guitar lesson?"
(908003a4), and the eighth review's fixes (603dedab: every reply keeps its lines and advice again; 5c602ba9).
Then a fourth sweep (automation, homestead, business): weekly reminders on the calendar and "what can you automate?"
(7226dee1); the ninth review found the floor's narrowing had silenced real emergencies again, so the floor is back to
its wide version and tests/test_first_aid_floor_never_misses.py holds every real phrasing (7999ffa6; never narrow it);
its other fixes (73c13acf: dates read more ways, an update keeps its date); the business's how-tos from its course
(a82c07a9). Still from the sweeps: knowledge questions (mites, a well freezing, goat hay) wait on offline packs or
SearXNG on the PC.
Then: the tenth review's fixes (efaba1e8), a guitar drill (5b407efa), the code-route corpus (5aafad13: every route
against everyday messages), what he spent recorded and feed to the flock (d4721254), brainstorm round 14, the
morning briefing he asks for (050b13dc) and a quote from a job's words (1061b1bd). At the PC: "every morning, tell me
the weather and my day", "I spent $30 on groceries", "write a quote for Sarah's 12 by 16 deck" (with Sarah a
customer and the workshop's prices). Next: the model once wrote a tool call as text ("{"name": "draft_email", ...}")
and it reached him as is: a reply that is a tool call should be run or refused, never said; and an eleventh review of
the last four. Done since: a tool call written as text is never said (642e2c88), the eleventh review's fixes
(d1dbe97c), daily reminders on the calendar (14bbb7e0), the week said without alarms (aff21b2d), the twelfth
review's fixes (ea163dd0: a daily event survives editing everywhere, a JSON answer is never taken for a tool call).
At the PC: "remind me every morning to give the dog his meds", then edit it on the calendar page and see it stay
daily. Then the thirteenth review (8027f3cc: tasks back in the week, the evening wrap and the morning briefing; an
alarm told by its detail, `core/today.is_alarm`; 88a5ccdf) and the fourteenth (76a90b77). The word-pattern routes
(spending, reminders, quotes, the briefing, tool calls as text) took several rounds each; MIA's knowledge K-0496 says
what held. Then the eleventh live sweep (f613d216): "I caught 3 bass" is three catches; his upkeep in code ("when is
my truck due for an oil change?", "the truck needs new brakes", only for an asset of his); an LED's resistor worked out
in code. The fifteenth review's fixes (0d1f5285: the truck's own line, never the car's; no junk or duplicate upkeep tasks; an LED only for the plain question, mains a warning) and the sixteenth's (ed0c36be: a part or a mileage is a real need, a resistor rated twice its heat, a 5 V wall adapter is no mains). Then the seventeenth's: a need is a short thing, never a time, a remark or a list; the same task found by its words' stems. 8531 passing. Upkeep's word patterns took three rounds (K-0496's lesson again): if another round finds more, consider handing "needs" to the model with the asset named, keeping only the due-date answer in code. Then the twelfth live sweep (250c2a2e, 04a35a12: the day said first in a reminder, a doubled-quote tool call caught, what he spent on a category, "am I over budget", a crop's dates from his frost, the 72-hour kit) and the eighteenth and nineteenth reviews' fixes. 8541 passing; the nineteenth found nothing serious.
Then sweep 13 (17841c0a: no repeated paragraphs, the project picture said to him), project hours (6be3ed2d,
78149fc7: "log 2 hours on the shed", core/project_time.py) and a Fable review of the whole day in four parts. Its fixes:
the emergency floor (a7a2afbe: a figure of speech or a past clause takes out only its own words, contractions without
apostrophes, a person without "my", a follow-up with a new emergency answered, 43 more never-miss phrasings), every
reply's cleaning (2ffafb90: the claim check never replaces a true reply, the repeat filter only back to back and
never code, <tool_call> tags caught), and the routes that write and the records (710858c3: each acts only on what it
reads whole; Feb 30 refused; a "null" date heals). 8570 passing. Fable checked those fixes (two regressions: the floor repeating itself, false claims let through) and its findings are fixed too (8575 passing).
Q-0018 asks Zac whether the six routes that write should stay word patterns. Then two courses for his hobbies, checked by Fable and fixed: Fishing basics (a4b09e4e: knots, hook sizes, rigs, where fish hold, release, the rules, keeping a catch; checks from his catch log) and Soldering and the meter (4641a69c, 36455ac1: a Nano's headers, a bridge, the multimeter; never mains). Still open from the sweeps: deer season and field dressing, and 3D printing, if those are his (ask before writing a course). Then sweeps 14 and 15 (f22567cd, f8a47f79, c817b9da: a plan's thread ends when the model answers, no library non-answers, an outlet's voltage in fixed safe words, monthly reminders, no $0 bills) and every tool call's arguments cleaned before its handler (core/tool_args.py, 51cd35c2, c5a01fd1): two Fable audits of the write tools found about 65 saving the model's placeholders; the second also found the first version blocking real zeros, temperatures and times, now kept. The second audit's last three (a load's 0 watts, an objective's 0 target, a medication's raw time error) are fixed too (8d53ae45). Then sweep 16 (77de2fde: conversions and holidays worked out in code), the home's own emergencies on the floor (b888d4fd: fire, gas, carbon monoxide; get out first), and brainstorm round 15 in docs/future/JARVIS_BRAINSTORM.md. Then round 15's no-decision ideas built (7da67c04 home trouble, 3bc832e0 when to fish, e4dc5d25 holidays in the briefing, 2b88ce22 yesterday recalled), and two Fable rounds on them (855b6b57, 617aa6ea): the floor's home kinds now catch fire, gas and carbon monoxide said any way, and a person's emergency is always said beside a home's (K-0498). 8613 passing. A live sweep is now a command: `python -m tools.live_sweep` (tests/live_sweep_corpus.py, the phrasings the day's sweeps found; each reply flagged by code for the signs they kept showing; report in pc-check/). Run it at the PC after a batch of fixes, and add every phrasing found wrong to the corpus. Then the outage plan (d4d7bb27, core/outage_plan.py; core/outage.py is the outage clock), pricing a thing he hasn't recorded (ae43efe8), sweep 18's everyday answers (24589de9: the time, days until, square feet, a walk logged, an egg price) and their Fable review (15a34f16: his words now reach the tools whose guards read them, K-0499). 8621 passing. 8599 passing. Still open from the sweeps: hook sizes, deer
season, field dressing, filament and warping, soldering: these want the offline knowledge packs or SearXNG (Zac's call).

**Later 2026-11-24 (Zac's widened vision):** the homestead's brain (`docs/future/SMART_AG_PLAN.md`, phase A built:
orchard, water, power, "how's the homestead?") and the hub and the engineer (`docs/future/HUB_AND_ENGINEER_PLAN.md`:
printed parts and slicing for his P1P built). Next build: phase B, the greenhouse node's command interface in
simulation (read homestead/CLAUDE.md first; DEC-0185 is the authority). Waiting: 0zn to 0zt. At the PC: try "make me
an enclosure 80 by 50 by 30 mm" and open the sliced project; and "how's the homestead?" once a tree, a tank level and
the battery are told to her.

**Also 2026-11-24:** "what can I build with what I have?" (core/buildable.py) and harvests by voice ("I harvested
5 pounds of tomatoes"; "what has the garden produced this year?", core/harvest_log.py). At the PC, try both on his
real stock and garden.

**New 2026-11-24, Zac: one intelligence** ("connecting all these capabilities into a unified intelligence layer
... it understands how the project affects the rest of your life"). Plan: `docs/future/UNIFIED_INTELLIGENCE.md`. Step 1
built: the project picture (core/project_ripple.py; "I'm planning to build a greenhouse" gathers the build's materials
and cost against stock, money and the freedom date, growing, water, power, the flock, time, goals and research onto
one sheet). Steps 2 to 5 (a confirmed plan's links, other answers counting it, ripples on change, "also touches" on
every sheet, the Planner showing it) wait on WAITING_ON 0zl and 0zm. At the PC: say "I'm planning to build a
greenhouse" to her and read what she makes of the sheet on the 14b model.

**New 2026-11-22, Zac: MIA as the teacher and guide for homestead and construction, offline** (T-0060): any
build, garden or project planned with him and confirmed by his press becomes a project whose missions are made
from the plan, each step taught on its own screen and by voice. It builds on the plans shelf, the mission guides,
learning paths and the specialists; T-0060 lists what's there and the order. Ask him first: a build or a garden
first, and which offline references to fetch. He answered: both together, and as many offline resources as
help. Built: her offline library (core/offline_library.py, core/pack_index.py: 74 Kiwix packs on 14 shelves, fetched
with Kiwix's own hash, her own index where Kiwix has none, the look_up_offline tool, Knowledge's Get More), and the Planner (core/project_plans.py, core/garden_plans.py,
web/planner.html): a build or a garden drafted together, Confirm makes the project and a mission a stage, each mission
guided step by step with what her library says. For Zac: try it on a real build and his garden (his frost dates). Then (Zac, the same day: "make her really good
at reading through these references and talking naturally but factually"): core/reference_reader.py reads each
pack's best articles whole and keeps where the answer is; the tool loop reads the library first for a question only
it can answer, gives her its results whole, and holds every figure to the text (a sentence stating its own is left
out). Tried live on qwen2.5:14b: before, she gave bleach figures from memory; after, only the text's. The library is
downloading on the PC (all 74 packs, smallest first: `python -m tools.offline_library list` shows how far). The USB
stick is for Fedora and MIA OS (WAITING_ON 0m: the Fedora image is downloaded and checked; writing it needs his
administrator yes).
Then Fable reviewed it (two reviewers over 9243749c, b8fc8049 and 24ad2189): 30 findings, all fixed in f813147f
with tests (K-0346): every pack searched before reading, downloads that never lose progress to a mirror that won't
resume, Windows-safe updates and queue, crop names by meaning, the guide pairing steps by their words, changes refused
before the card. CI on f813147f and the VM run on b8fc8049 all passed (the image proof's limit is now 240 minutes).

**New 2026-11-22, Fable reviewed Opus's work WP-01 to FW-12** with three independent reviewers (the backlog, the
data and sync paths, MIA OS). Every serious finding was checked against the code first, then fixed in one
commit, each with a test in `tests/test_review_2026_11_22.py` (14 of its 15 fail on the old code). The biggest:
a sync flag reused inside its loop; the lost device's erase now has to be proved with the device's own key;
the restore drill opens whole-sealed .jsonl stores as MIA does; the backup rotation's monthly tier really fills
(a 400-night test); MIA OS opens apps and settings in his session (systemd-run --user). Fixing it found one
more: the erase test removed the checkout's own content folders (only in a worktree); conftest now stubs
`home_link.other_folders`. Knowledge K-0342. The few low findings left are listed privately in audit/.

**New 2026-11-22: the Windows backlog is done (Stage 0), and for Fable to review.** Each package's commit says what
it did; `docs/mia_os/MIA_OS_IMPLEMENTATION_WORK_PACKAGES.md` marks each built, and knowledge K-0321 to K-0333
holds how and what went wrong. Worth a reviewer's eye: the two lock-order fixes (`at_rest.flush_alerts` with
`security_log.writing`, K-0325; the RLock, K-0321), the lost device's erase (`home_link.erase_here` wipes the
device's data folder on a 410 with X-MIA-Erase, K-0329), `lab_push` (pushes only her own commits, K-0330), the
model queue (every model call now waits its turn, K-0333), and the capability registry's write path (K-0327).
**New 2026-11-23: the Jarvis brainstorm** (Zac: "polished and extremely intelligent, conversational, and aware ...
please brainstorm"): `docs/future/JARVIS_BRAINSTORM.md`, 30-odd ideas in eight areas, each with what it builds on,
its size and whether it needs him, and a recommended order. First built: 2.2, the weather against his plans
(`core/weather_watch.py`: frost against crops in the ground, seedlings hardening off, heat and freezing water for
the flock; a daily check, the tool `weather_for_my_plans`, lines on Home's weather card). Also built the same day: 2.1
(`core/needs_now.py`: "catch me up" leads with what needs him, what the gate holds, what she did on her own), 1.1's
first part (barge-in on the web: the mic, a new turn or Escape stops her voice), and 4.2's first part
(`core/first_aid_floor.py`: an emergency happening now answered in fixed words with the number, before any model;
worth a reviewer's eye, it's safety-critical). Then 2.3's first check (`core/unusual.py`: the hens
laying far below their normal) and 6.1 (`core/money_ahead.py`: 13 weeks of money by week, Money's Ahead tab). Next:
4.1 grid-down mode, 1.2 follow-through memory, 1.1's spoken acknowledgements.
Afternoon: 1.2's first part (`core/left_off.py`, "where were we?"), 2.2's rain against a build, 4.3's first part
(`core/preparedness.py`), and the orb's words fixed to show while the model reads; two fresh reviews, both fixed
(K-0356, K-0357). Later the same day: 1.1(c) her first words sooner (the checked answer's first sentence voiced at once,
the rest while it plays: `core/speech_split.py`) and 3.2's "show me where it says that" (`core/show_source.py`); a
third fresh review fixed both (K-0358). Then 4.2's second part (a first-aid answer from the library always says when to call) and 5.1's
(`core/plan_price.py`: "what should I charge for the shed?"). Then 6.2 (`core/debt_missions.py`: the payoff plan as a
mission, each step ticked as a debt reaches zero), 4.4 (`core/homestead_year.py`: the Planner's Year Ahead) and 5.1's
invoice (an order's Email Invoice, drafted for his Send). Round 2 of the brainstorm (its own section): this week in the garden
(`core/garden_week.py`) with the seeds still to get (`core/seed_check.py`), the water-and-bleach calculator
(`eng_calcs` water_bleach, safety-critical), how long the feed lasts (`core/feed_runway.py`), days of food from the
staples (`core/preparedness.food_days`), and the day before a market (`core/market_eve.py`). Five fresh reviews in
all (K-0356 to K-0360), every finding fixed.
**Zac's answers the same evening (DEC-0289 to 0292), all built:** learning programs for woodworking, gardening and
homesteading, fitness, and survival and bushcraft (core/woodworking.py, gardening_path.py, fitness_path.py,
bushcraft.py); the Picture of You (core/picture_of_you.py, web/you.html); the evening wrap (core/evening_wrap.py);
and the model test (DEC-0291): his Intelligence Benchmark run on five models already on the PC. On the 20 questions
the model itself answers, qwen2.5:14b and qwen3:14b tied (1 flagged, 4.8 s typical); gpt-oss:20b (3 flagged, 8.1 s),
mistral-small:24b (4, 10.7 s) and qwen2.5:32b (2, 27.1 s) were slower and no better by MIA's own checks. No switch
made: Zac reads the answers side by side in pc-check/model-compare.md (on the PC, not in the repository) and
decides; qwen3:14b is the one worth a look. A sixth review fixed the batch (K-0361). Everything in the brainstorm that needs no decision is
now built or found already there. His last two answers are built too: workflows started by events in his history,
anything from an email or page waiting for his yes (DEC-0293, `workflows.run_on_events`), and a routine offered once
from a habit of his (DEC-0294, `core/habit_offers.py`); a seventh review made held changes really wait (K-0362). Then the
canning shelf (`core/canning_shelf.py`), a purchase asked against the debts worked out as a purchase (1.4's gap,
`question_plans.instead`), and the 72-hour kit against his records (`core/ready_kit.py`); eighth and ninth reviews
fixed them (K-0365, K-0367). Waiting on him: which model (0zi), libzim (0zh), the homestead's controls (0zj).
**2026-11-24 (same session, past midnight):** power in "how prepared am I?" (`core/power_ready.py`, the generator's
days on his fuel) and `set_preparedness`; "who owes me?" (`core/receivables.py`; `business_actions._paid` now counts a
sale on an order's build, and the Business page's owed total and voice payments agree with it); the bleach dose by
voice (`bleach_for_water`). Then routing: probes of everyday phrasings with no chat model found most of the new tools
and all four hobby programs unreachable on the phone, and every "how do I...?" about the world (purify water, tie a
bowline) held to her help pages; fixed, and `tests/test_everyday_phrasing_routing.py` keeps about 70 phrasings. A
how-to is now about MIA unless the tools that match it are all library, learning or plans tools
(`assistant_chat.about_mia`). Fresh reviews ten to twelve (K-0369, K-0371, K-0377). The restore drill's own clock fix
(its test broke once the date passed 2026-11-23). Add a new tool's everyday phrasings to that routing test.
Later the same night: everyday money, homestead, business, kitchen and fitness phrasings probed and fixed; his
business by voice (`core/assistant_business_voice_actions.py`: quotes, orders, customers); a thirteenth review made
the tool loop count a tool its app marks `observe` as read-only (`main_thread.changes_records`: 24 read-only tools
were being treated as changes), record names match as whole words, and business is a child's blocked domain
(K-0379 to K-0384). Two more reviews fixed what that change broke (K-0385, K-0386): a web search or page read
keeps a change's path (`main_thread.OUTWARD`: after outside text it's held), and a direct lookup is never taken
from a question naming another app's record, past the lookup's own words. Then "what's my net worth?"
(`get_net_worth`, K-0387). Routing heuristics are fragile: send a fresh reviewer over every change to them.
Later that night (K-0388 to K-0400): "catch me up" said the other ways; the safety floor's indirect signs (and a
denial that cancelled every phrase in a message, fixed); brainstorm rounds 4 and 5 built: eggs in the incubator as
a mission with the brooder after (`core/hatch_tracker.py`), seed shelf life (`core/seed_life.py`), firewood against
his winter (`core/firewood.py`), should I water today (`weather_watch.watering`), what can I plant now
(`core/planting_now.py`); a fresh review after each, every finding fixed. The Intelligence Benchmark's routing audit
(`python -m tools.bench_audit`) matched this morning's on every question. WAITING_ON 0zh (the library: options
written) and 0zk (the safety floor's phrases) are new for Zac.
**Then (K-0401 to K-0409):** what's left in a budget (`budget_left`; the Money page's budget targets are now the
household's own, to today), feed mixes (`core/feed_mix.py`), his rain gauge (`log_rain`, counted by "should I
water?"), meat birds to processing day (`core/broiler_batch.py`), a cut list read one cut at a time
(`next_cut`), and a rule for every turn: a question never forces a change (`assistant_actions._ASKS`, a question
word at the start only). Brainstorm round 6 is the bigger steps, each Zac's to choose.
**First thing at the PC after Zac has used her a while:** read `core.failure_log`'s `fix_report()` (his own
`failures.jsonl`, private: never committed), turn each ranked miss into a test in
`tests/test_everyday_phrasing_routing.py` or the routing corpus, fix, and send a fresh reviewer over each routing
change (they've been fragile: K-0385 to K-0407). A sixteenth review found "what am I worth?"
answered with his net worth (fixed, K-0389), which led to the safety floor learning the common indirect signs
("nobody would miss me", "what's the point of living", K-0390); worth Zac reading `core/safety_floor.py`'s list. Note: Windows
Application Control now blocks libzim's DLL on the PC, so run the suite with
`--ignore=tests/test_reference_library_manager.py` there (CI on Linux runs it); her offline library reader needs it
unblocked (WAITING_ON 0zh).
Open for Zac: choosing the backup's second place (WAITING_ON 0zf). Q-114 and Q-115 answered 2026-11-23 and built
(DEC-0287: MIA says when an update waits, never restarts by herself; DEC-0288: the Daylight theme).
**Later the same day: FW-06 (passed in the VM), FW-11's first part, FW-07b's phone part, FW-09's procedure**
(K-0334 to K-0337). For the reviewer too: the system helper (`os/files/mia-system-helper`, security-critical,
the plan asks Codex to review it), the model queue, and the fresh sync after pairing (`sync.start_fresh`).
Since then (K-0338 to K-0341): FW-07b's rehearsal and FW-09's recovery commands passed in the VMs, FW-11's
microphone indicator, FW-12's model removal and fetch, the processor note and the unread records named. Left of
the foundation, each needing Zac, his PC or a real session: FW-10's phone against MIA OS, FW-11's screenshots and
portals, the helper's real dialog on screen; FW-08 waits on his signing key. Check a suite run for the "Tests wrote into the real data/" line,
not only the pass count: it fails the run while the summary still says passed.

**At the start of every session (FW-02):** `gh run list -L 8`, and read any failed run (`gh run view <id>
--log-failed`) before building anything: CI is the gate, and a red run is the first thing to fix.

**New 2026-11-20, WP-01 built (the lockdown)**: saying "lockdown" (the whole message), or Lockdown on Sign-ins
and Security, ends every session of his (this one too), unlinks his phones, locks the vaults and stops everything
of hers; only signing in with his password lifts it ("carry on" can't). **WP-02 built too**: each card carries a
binding (its kind, params and sentence); approve refuses a card changed since it was shown or another card's
binding, and execute gets a copy. **WP-03 built**: every lookup that brings outside text (mail, feeds,
a scanned receipt, a team's workspace) is framed like a web page before the model reads it; `tests/test_injection.py`
puts 20 poisoned inputs through each and checks a change asked for after them is held. A new tool that returns outside
text goes in `tool_loop.OUTSIDE_WHAT` and its manifest's `outside`. **WP-04 done but the budget (2026-11-21)**: `tests/test_sealed_stores.py` holds every personal
file to sealed (123), line-sealed (9), public, `NO_FILE`, or `at_rest.NOT_SEALED_YET` with why (7 left, the budget's,
waiting on the Plaid work; a ceiling that only goes down). Sealing one: move its store's reader to `open_text` (catching
ValueError and OSError), add its name to SEALED and to one of `tests/test_at_rest.py`'s three lists (SEALED_STORES for
a class with a data folder, SEALED_FIXED for a module-constant file, SEALED_READERS for a function), take it off the
list and lower `NOT_SEALED_YET_MOST`. Next: WP-05, the security log hash-chained.

**New 2026-11-20, Fable reviewed Opus's work since 2026-11-18** (LS-01 to LS-10, FW-02 to FW-05) with three
independent reviewers: 38 findings, fixed in three commits (authority; data and sync; MIA OS); the list with each
one's status is in `audit/FABLE_REVIEW_2026-11-20.md` (not in the repository). **MIA OS no longer restarts by
itself** (Zac kept it so: DEC-0287), and disk enrolment is two steps (`mia-disk-enrol`, restart with the PIN,
`mia-disk-enrol finish`). Both VM runs of the review's last commit passed (74509e62: CI runs 44699128590 and
44699128448), and two builds of the image still match. **Next: FW-06** (the system helper); before building FW-06 to
FW-12, read their specs against each other (the worst finding was two packages that each passed alone). GitHub's
image builds took 40 minutes to 2.5 hours on the same commit: a watcher needs restarting. In a workflow step a bare
`! command` never fails the step (bash -e ignores it): use `if command; then exit 1; fi` or the `absent` helper.

**New 2026-11-19, FW-04 and FW-05 done.** FW-05 (CI run 44602462298): the PIN alone opens the encrypted disk, before
and after an update; Secure Boot off, the TPM refuses and the recovery key opens it. FW-04's snapshot before an
update was taken and held his file (run 44579393224). **Loose end:** prune `/var/mia-snapshots` (nothing does yet).
**Next: FW-06** (the system helper), per the roadmap. The VM workflows take 1.5 to 3 hours; a push touching `os/`
cancels the main one in progress, and so does the daily scheduled run.

**New 2026-11-19, FW-04 accepted in the VM** (CI run 44529591174): night update staged and applied by itself; two
broken updates rolled back by themselves. An install of MIA OS needs /boot as its own ext4 partition (GRUB can't
count boots on Btrfs). Still to see: the snapshot before an update (the VM's homes are a subvolume from the next
run). **FW-05 built and pushed**: `.github/workflows/mia-os-encryption.yml` is its acceptance; read its first run.

**New 2026-11-19, FW-04 part A built**: `core/sd_notify.py` (ready, status, watchdog), `core/self_test.py` (only ever
on an empty folder), greenboot checks in `os/files/greenboot/`, night updates (`os/files/mia-update-*`). Next: the
VM's automatic path and the two broken images that must roll back by themselves (task 7).

**New 2026-11-19, FW-03 done** (MIA's own session, accepted in the VM: login to her front end 3 to 4 s, Plasma 7 to
8 s, keyboard-only recovery, update and rollback). **Next: FW-04** (greenboot, readiness, sd_notify), per the
roadmap. Screenshots are the `mia-login-screenshots` artifact of CI run 44460432338.

**New 2026-11-18, LS-09 built** (`core/replay.py`): `replay(context, jobs, start)` runs a week of daily checks on
a held clock and returns what she said each day; the daily checks and the gate now read `core.clock`.

**New 2026-11-18, LS-10 built**: a habit MIA learns on her own goes in `core/learned.py`'s `habits()` with its
evidence and its own reset (never one that touches what he set). Her deferrable work has a daily time budget
(`homeostasis.daily_budget_minutes`, shown in the runtime's health).

**New 2026-11-18, LS-03 built** (DEC-0285, DEC-0286): a new data file goes in `core/retention.py` (its class,
how long it's kept, what happens at the end, whether it syncs) or `tests/test_retention.py` fails; sync reads
that table. A sync conflict keeps the losing copy in the change history and says one note.

**New 2026-11-18, LS-04 built** (DEC-0283): `tests/test_capability_check.py` reads each capability's tool, kind,
tier and effect as one. A failure is one of four kinds: raise `Refused` or `Unavailable` (core/actions.py) where
that's what it is, plain `ActionError` stays "invalid". A loop that waits on something outside MIA asks
`core.deadline.Deadline.why_not()` between steps.

**New 2026-11-18, LS-05 built** (done means read back, DEC-0218): every approved change is read back
(`core/read_back.py`): its files still hold what it wrote, the records its history names resolve. A new `kind:`
in a life event's refs goes in `core/record_types.py` (`TYPES`, readable) or `HISTORY_ONLY` (why not yet), or
`tests/test_record_types.py` fails. Still to do: titles and pages per type, and the other lists (recall, parity,
loops) reading the registry.

**New 2026-11-18, LS-06 built** (DEC-0224 in the lab): a lab change to code isn't ready without a test that
fails on the starting code and passes after; the merge's message names it ("Shown by: ..."). Night School and
the coder's shadow attempts now fail without one, as they should.

**New 2026-11-18, LS-08 built** (one model-server address): **code that talks to the model server asks
`core.llm_manager.local_server_url(context)`, never writes the address**; embeddings and vision go through
`OllamaBackend.embed` / `see`. A test fails on the port written outside `core/llm_manager.py`.

**New 2026-11-18, LS-07 built** (`core/clock.py`): **new code asks `clock.now()` / `clock.today()`, never
`datetime.now()`**, and tests hold time with `clock.frozen(moment)`. `clock.parse_day(text, said)` gives the day a
phrase means. Existing modules move to it as they're touched.

**New 2026-11-18, LS-01 built** (trace ids, `core/trace.py`): a turn, each scheduled job run and each press on a
screen start a cause; proposals (and their approval, even later), life events, changes kept for undo and in the
history, runs and the security log carry its id; the turn trace keeps it and `template` (the prompt code's version).
To see what one cause did, search those records for its `trace`. A tool that shows it is still to build.

**New 2026-11-18, FW-03 started** (MIA's own session): `core/desktop_session.py`, `gui/os_shell.py`,
`os/files/mia-session`, `mia-shell`, `mia.desktop`; the VM test's new step runs the session under `kwin_wayland
--virtual` and uploads two screenshots (artifact `mia-session-screenshots`). **Check that run first**: the KWin flags
(`--virtual`, `--no-lockscreen`, `--exit-with-session`) and Konsole being in Kinoite are untested assumptions. What's
left of FW-03 is on its entry in the roadmap.

**New 2026-11-18, Zac answered Q-111 to Q-113 yes** (DEC-0280 to 0286 approved). Built: the phone removes, once, the
PC's own copies that synced there (`core/sync.remove_pc_only_copies`, called from the phone's start; flag
`phone.pc_only_removed`), and LS-02's first part (his memories carry source, how, `confirmed_at`, `holds_from`/
`holds_until`; the history and links declare the epistemic contract; `tests/test_memory_provenance.py`). Life notes
followed (`LifeNote` names a note's stored fields; a test checks `add` writes only those): **LS-02 is done.** Next:
FW-03, then LS-01 (trace ids).

**New 2026-11-18, Prompt 21 done** (Opus; Zac scheduled it for Fable, so a fresh Fable reviewer and Codex reviewed
it independently, `docs/mia_os/MIA_LIVING_SYSTEM_REVIEW.md`). `MIA_LIVING_SYSTEM_GAP_ANALYSIS.md` and four more;
DEC-0280 to 0286 proposed; LS-01 to LS-10. **Fixed in it, with tests:** four device-only files no longer sync
(`activity.json`, `recall_index.json`, `runs.json`, `turn_traces.jsonl`); a failed change puts back what it had
written. **Waiting on Zac:** Q-111 to Q-113. **Next:** FW-03 (MIA's session in the VM), or LS-02 (small, at the MVP
gate).

**New 2026-11-18, FW-02 built** (CI as the gate): actions pinned by commit, least permissions, the glasses test's
date fixed, and the whole suite inside the booted image (`mia-os-vm.yml`). Check its first runs. Zac answered 0x
and 0y (keep the review's changes; MIA still restarts Ollama while everything is stopped). His USB stick comes
next week, so HW-01 waits; FW-03 (MIA's session in the VM) is next.

**New 2026-11-18, Fable's review of everything Opus built since 2026-11-17** (three fresh Fable reviewers, read-only,
one each for what MIA may do on her own, what she notes and recalls, and the specialists; Codex reviewed FW-01).
Fixed and pushed in three commits, each defect with a test: `tests/test_authority_review.py`,
`tests/test_observation_review.py`, `tests/test_specialist_review_fixes.py`. The full list with each item's status
is local only (`audit/FABLE_REVIEW_2026-11-18.md`; the repository is public). **What changed that Zac will
notice** is in `docs/WAITING_ON.md` 0x. **Still to do from the review** (in the audit file, marked open or
deferred): the rest of its low items, a Settings switch for a browser's page titles, and a per-kind manifest flag
to replace the rule in `core/kind_grants.always_asks`. After changing anything in `core/eng_calcs.py`, run
`tests/test_specialist_review_fixes.py`. The stop's mark for other processes is `core/stop.hold_file()`.

**New 2026-11-18, FW-01 built** (the first MIA OS work package): the image's base pinned by digest, her Python
packages hash-locked (`os/requirements.lock`, `os/requirements-build.lock`, written by `os/lock_requirements.py`;
**after changing requirements.txt run that script**, it needs uv), the reference PC's model set in the image, the
GPU bench on qwen2.5:14b (70.2 tokens a second on Windows, bar 63), a second no-cache build compared by
`os/image_manifest.py`, the build check on every push and the VM test on its inputs and daily (Codex reviewed FW-01:
two defects, both fixed). Six deviations, each with its reason, are
on FW-01 in `docs/mia_os/MIA_OS_FINAL_IMPLEMENTATION_ROADMAP.md`. **Accepted in CI** (run 44297829546: the two builds matched, the VM test and the Linux suite passed). If the
two-build check ever names a file, either it's a package manager's own record (add it to `VOLATILE` with a reason) or
an input isn't pinned. Next: FW-02 (CI as the gate; its first task, the Linux suite on every push, is already on).

**New 2026-11-18, after Prompt 17.** Zac answered Q-105 to Q-110 **yes to all**: the narrower MVP and the release
ladder; the TPM plus a PIN; Windows tried from the enclosure first; the repository unlicensed for now (Piper not
bundled in the image); the 53 proposed decisions approved as a batch; **FW-01 begins** (`docs/mia_os/MIA_OS_FINAL_IMPLEMENTATION_ROADMAP.md` §4).

**New 2026-11-18, Prompt 17 (Claude on Opus; reviewed independently by Codex).**
- **Zac answered Q-102 to Q-104:** the Windows drive into a USB enclosure; the approved features built on Windows
  alongside; R1 does every PC piece first, then the household display, then the laptop.
- **Prompt 17 is done:** `docs/mia_os/MIA_OS_FINAL_MASTER_IMPLEMENTATION_BLUEPRINT.md` governs now, with sixteen
  final documents (index: `MIA_OS_ARCHITECTURE_DOCUMENT_INDEX.md`). Codex found 8 issues (6 High), all accepted.
  Verdict: ready for the foundation work in a VM, not for the install. **Waiting on Zac:** Q-105 (the narrower MVP
  and the release ladder), Q-106 (a PIN at each start), Q-107 (try Windows from the enclosure first), Q-108 (a
  licence), Q-109 (start FW-01), Q-110 (53 proposed decisions as a batch).
- **Found and not yet fixed in code (FW-01's tasks):** `config/default_config.json` still names llama3.2 at 16k, so
  a fresh image starts on the wrong model; `os/poc/gpu_bench.py` measures qwen3:14b, not the everyday qwen2.5:14b;
  the Containerfile's header still says the VM half hasn't run; `PySide6<7.0` can resolve to 6.12 without WebEngine.
- **A flaky test:** `tests/test_glasses.py` failed once on GitHub around midnight UTC (run 44203625881): FW-02.
- **Codex on Windows** needs `-s read-only -c windows.sandbox="unelevated"`, or it can't run any command.

**New 2026-11-18, Prompt 16 (Claude on Opus).**
- **Zac answered Q-99 to Q-101 yes:** the repository stays public for now; her merged changes pushed; a monthly
  release he approves.
- **Prompt 16 (implementation phases, migration, the roadmap) is done:**
  `docs/mia_os/MIA_OS_IMPLEMENTATION_MASTER_ROADMAP.md` and twenty-one more; DEC-0269 to 0274 proposed;
  REQ-IMP-001 to 006; work packages WP-01 to 22 (WP-01 to 12 build on Windows now). **Waiting on Zac:** Q-102 (the
  Windows drive kept in a USB enclosure), Q-103 (build on Windows alongside), Q-104 (R1's order). Prompt 17 (the
  independent review of the whole plan) on his go.

**New 2026-11-18, Prompt 15 (Claude on Opus).**
- **Zac answered Q-95 to Q-98 as recommended:** updates at night by themselves; the second backup on an external
  drive and the laptop (to buy: a drive, a UPS); a monthly restore drill (to build).
- **Prompt 15 (development, builds and releases) is done:** `docs/mia_os/MIA_OS_DEVELOPMENT_INFRASTRUCTURE.md` and
  twenty-five more; DEC-0262 to 0268 proposed; REQ-DEV-010 to 030. **Waiting on Zac:** Q-99 (the repo public or
  private), Q-100 (push her merged changes), Q-101 (a monthly release he approves); and still his step for the
  phone's signing key (DEC-0160). Prompt 16 on his go.

**New 2026-11-18, Prompt 14 (Claude on Opus).**
- **Zac answered Q-91 to Q-94:** sensitive data never to a cloud model; two-step offered, not required; a lockdown
  phrase (to build); add-ons only from MIA's repository, and everything local once she's built out.
- **Prompt 14 (boot, updates, recovery and reliability) is done:**
  `docs/mia_os/MIA_OS_BOOT_AND_STARTUP_ARCHITECTURE.md` and twenty-five more; DEC-0255 to 0261 proposed;
  REQ-REL-015 to 037. **Waiting on Zac:** Q-95 (updates at night), Q-96 (the off-PC backup), Q-97 (a UPS), Q-98
  (a monthly restore drill). Prompt 15 on his go.

**New 2026-11-18, Prompt 13 (Claude on Opus).**
- **Zac answered Q-87 to Q-90:** the Pi 5 first a household display on the TV; Tailscale only away; the laptop (he
  has it; its model to check) a full engine; a lost phone erases itself on reconnecting.
- **Prompt 13 (security, privacy and permissions) is done:** `docs/mia_os/MIA_OS_SECURITY_ARCHITECTURE.md` and
  twenty-nine more; DEC-0248 to 0254 proposed; REQ-SEC-011 to 039; scenarios A to L. **The specific gaps are in
  `audit/SECURITY_GAPS_2026-11-18.md` on the PC only** (the repo is public). **Waiting on Zac:** Q-91 (sensitive
  never to a cloud model), Q-92 (two-step required away), Q-93 (a lockdown phrase), Q-94 (add-ons only from MIA's
  own repository until sandboxed). Prompt 14 on his go.

**New 2026-11-18, Prompt 12 (Claude on Opus).**
- **Zac answered Q-83 to Q-86:** the Theme Studio from a picture, interface sounds, a Light theme (all to build);
  Zeta Astralis first on an old Android or the Pi 5.
- **Prompt 12 (one MIA across many devices) is done:** `docs/mia_os/MIA_OS_DISTRIBUTED_ARCHITECTURE.md` and
  twenty-five more; DEC-0241 to 0247 proposed; REQ-DST-001 to 033; scenarios A to J. It keeps today's shape (the PC
  the hub, the phone a full engine, the glasses through the phone, the greenhouse node read-only). **Waiting on
  Zac:** Q-87 (the Pi 5's first job), Q-88 (Tailscale only away), Q-89 (the laptop a full engine), Q-90 (a lost
  phone erases itself on reconnecting). Prompt 13 on his go.

**New 2026-11-17, built overnight (Claude on Opus).**
- **Voice approvals:** "approve it", "approve 2", "approve it from now on", "reject it", "what's
  waiting for me?" (`core/spoken_approval.py`, heard in code before anything else; the model never approves).
- **The ambient view on the second monitor** (Q-80): `web/ambient.html` (clock, day, weather, due, music, mission,
  what she's doing) opens full screen on the monitor MIA's window isn't on, and closes when that monitor is turned
  off (`gui/ambient_screens.py`). **Zac to try:** restart MIA with both monitors on, then turn the 1080p one off and
  on. `gui.ambient_screen: false` turns it off.
- CLAUDE.md now names the everyday model correctly (qwen2.5:14b, 32k).
- **Ollama tuned** (Q-67, `docs/HARDWARE.md` §4): flash attention and an 8-bit attention cache, as your user
  variables; Ollama restarted with them. Measured before and after at 32k context: the specialists' qwen2.5:32b went
  from 9–13 to 20–29 tokens/s with the same answers; qwen2.5:14b uses 3 GB less and writes about 5% slower.
- **Recall by meaning, first slice** (DEC-0210, Q-71): `core/recall_index.py`. What MIA remembers, notes, notes to
  self and projects are embedded every 10 minutes (refs, hashes and vectors only, in your folder); "what do I have
  about the coop?" finds them by meaning and re-reads each from its store; without the embedding model it matches
  words and says so. Tried on the PC's real memories: 12 indexed in 1.4 s. Next slices: conversations not in a
  private mode, sqlite-vec when it grows, a "related" group in Ctrl+K search.
- **Q-68 measured: qwen2.5:14b stays the everyday model.** Same routes and flags on the 112 questions; qwen3:14b
  invented context more on open questions and was slower (`pc-check/intelligence-*.md` on the PC; not in git).
- **MIA notes what you're working on** (Q-44, DEC-0197): the program and window title in front of you on the PC,
  every 30 seconds, kept 7 days in your folder; never password managers, private windows, sign-ins or MIA herself.
  The sidebar says "Noting your active app" while it's on; Settings has the switch and **Erase**. Ask "what am I
  working on?" or "where was I?". `core/activity_watch.py`. **It now shapes when her offers come** (Q-74,
  DEC-0217): after 10 of the last 10 minutes on one window, non-urgent offers wait (once, at most 30 minutes) unless
  they're about the project in front of you; urgent ones never wait.

**New 2026-11-17, Prompt 11 (Claude on Opus, overnight).**
- **Prompt 11 (visual identity, themes and spatial interfaces) is done:** `docs/mia_os/MIA_OS_VISUAL_IDENTITY.md`
  and twenty-four more; DEC-0234 to 0240 proposed; REQ-VIS-001 to 026. It keeps the built identity (Aquatic glass,
  one cyan accent, ten themes as data) and completes it: the orb's fourteen states, a Light theme, the Theme Studio
  from his pictures, interface sounds (the Theme Studio, high contrast and win sounds already exist). **Waiting on Zac:** Q-83 (the Theme Studio from his picture), Q-84 (default sounds), Q-85 (a Light
  theme; Graffiti, Neon later), Q-86 (Zeta Astralis on a small phone first). Prompt 12 on his go.

**New 2026-11-17, Prompt 10 (Claude on Opus).**
- **Prompt 10 (the desktop and primary interface) is done:** `docs/mia_os/MIA_OS_DESKTOP_ARCHITECTURE.md` and
  twenty-four more; DEC-0227 to 0233 proposed; REQ-DSK-001 to 032. Her shell on MIA OS is today's web front end,
  full screen under KWin, Linux windows beside it, Plasma one press away. **Zac's answers:** Q-79 to Q-81
  yes; she must flow to one monitor when he turns one off (REQ-DSK-033); Q-82 no: the household display is for
  him and his wife, planned for real (REQ-DSK-028, 034). Prompt 11 on his go.

**New 2026-11-17, Prompt 09 (Claude on Opus).**
- **Approve From Now On is built** (`core/kind_grants.py`; DEC-0215): a card's second button makes a standing grant
  for that kind, listed and taken back with his other grants, lapsing after 90 days unused.
- **Prompt 09 (self-awareness, inspection and self-development) is done:**
  `docs/mia_os/MIA_OS_SELF_AWARENESS_ARCHITECTURE.md` and twenty-one more; DEC-0220 to 0226 proposed; REQ-SLF-001
  to 021. **Zac said yes to all:** a daily summary of her own merged changes with an Undo each (Q-76), restarting her
  own services on a failed check (Q-77), the protected list shown and extended (Q-78); DEC-0222 and 0225 approved.
- **Built the same day:** `core/self_merges.py` (Night School step 7a1b: one kept change a night reviewed; Claude's
  pass merges through the lab; a daily summary; Undo is `lab.revert`, on Diagnostics or "undo my change"),
  `core/self_repair.py` (every five minutes: Ollama started, the model reloaded, a stuck job run again; told after),
  `core/protected_list.py` (the list in words on Diagnostics and "what can't you change?"; grants, the stop, browser
  safety, action effects, the inspection, the lab's actions and these three files added to `PROTECTED`).
  Prompt 10 on his go.

**New 2026-11-17, Prompt 08 (Claude on Opus).**
- **Prompt 08 (autonomy, agents and execution) is done:** `docs/mia_os/MIA_OS_AUTONOMY_ARCHITECTURE.md` and
  twenty-three more; DEC-0213 to 0219 proposed; REQ-AGT-001 to 034 (the matrix reads them: 290 requirements).
  **Zac's answers:** every approval card offers **Approve Once** or **Approve From Now On** (a standing grant; never
  money, messages, publishing, deletion outside undo or system changes): DEC-0215 approved as amended, **built**
  (`core/kind_grants.py`: the card's Approve From Now On keeps a standing yes; MIA's own later proposal of that
  kind runs at once with an Undo, marked `auto`; listed and taken back with his grants; lapses after 90 days
  unused; 373 of 482 kinds may have it). Not yet: by voice ("yes, and from now on");
  what he's working on may shape offers (DEC-0217 approved); no quiet hours. Prompt 09 on his go.
- **Bench:** Mistral Small 24B done (strong on electrical, textiles, power; weak on crafts; guessed once on
  embedded). gpt-oss:20b's run had died printing a narrow no-break space to the Windows console; `tools/eng_bench.py`
  now prints UTF-8; re-running. Commit all of `work/eng_bench/` when it's done.

**New 2026-11-17, later at the PC (Claude on Opus): Prompt 06 answered, the window, Prompt 07.**
- **Zac answered Q-63 to Q-67:** case and power supply unknown (his brother built it); grow by nodes approved
  (DEC-0202); a bigger drive approved, but the board has **one** M.2 slot, so it replaces the 1 TB; a laptop, tablet
  and smart display are planned (DEC-0205 amended); tune the PC: **multithreading is back on** (Gigabyte's X3D Turbo
  Mode had switched it off), EXPO and virtualization already on. Ollama's flash attention and q8_0 cache wait for a
  bench before and after.
- **The window** opens maximized; the Dashboard uses two columns on wide screens and fits; the sidebar tightens on
  short screens; **each area opens its own dashboard** (a card per subcategory with what needs him there), the room
  one button away (`d6864114`).
- **Prompt 07 (intelligence infrastructure) is done:** `docs/mia_os/MIA_OS_INTELLIGENCE_ARCHITECTURE.md` and twenty
  more; DEC-0206 to 0212 proposed; REQ-INT-001 to 036. **Found: the everyday model is qwen2.5:14b with a 32k
  context; CLAUDE.md still says llama3.2 3B.** **Zac: "Yes to all your recommendations"** (DEC-0206 to 0212 approved); knowing who's talking is low priority,
  not planned (DEC-0163). Prompt 08 on his go. **To build from it:** measure qwen3:14b vs qwen2.5:14b on his own
  questions (Q-68), whisper.cpp vs Vosk on his voice (Q-70), the recall index without the journal (Q-71).
- **The bench:** qwen3:14b done on the full set; the other three and gpt-oss:20b, mistral-small:24b running (a
  session restart killed the first attempt). Commit `work/eng_bench/` when it ends.

**New 2026-11-17, at the PC (Claude on Opus): Prompt 06, and Zac's word on Plaid and the window.**
- **Prompt 06 (hardware and platform) is done:** `docs/mia_os/MIA_OS_HARDWARE_AND_PLATFORM_STRATEGY.md` and twenty
  more. The PC was read from the machine: **a Mini-ITX build (Gigabyte A620I AX): one graphics slot, two memory slots,
  both full**, 1 TB drive; SMT appears off. So MIA grows by adding machines, not cards (DEC-0202). DEC-0201 to 0205
  proposed; REQ-HW-007 to 031 added (the matrix reads them). **Waiting on Zac: Q-63 to Q-67.** Prompt 07 on his go.
- **Corrected:** the hardware advice recommended a second graphics card, which can't fit this PC; `docs/HARDWARE.md`
  now recommends a model-serving machine, a bigger drive, memory later.
- **Zac:** no Plaid until MIA is much further along and secure; no USB stick yet (PoC 1 waits). **The window** is
  too tall (he scrolls to reach the bottom), crammed to one side with empty space, and the areas (Home, Garage,
  Finances...) should open their own dashboards of subcategories, not the portals: in `docs/WAITING_ON.md`, to fix.
  His main monitor is 3840 x 2160; check the layout at that size and his scaling.
- **Bench:** gpt-oss:20b and mistral-small:24b pulled; the four-model re-run is in progress; bench the two new ones
  after it.

**New 2026-11-17, later still (Claude on Opus): Zac's "Yes to all" (Q-59 to Q-62, DEC-0199), Claude's inspection (DEC-0200), hardware.**
- **Decided:** the Specialist Forge, online learning kept offline, the Workroom (DEC-0199). **DEC-0200:** Claude inspects
  a new specialist, calculator, model choice or adapter before it's used, as Night School's teacher does; a model
  choice goes live on Claude's pass, code still merges on Zac's approval (Claude's reading of "to test and approve
  them", flagged for him to correct).
- **Hardware recommendation** in `docs/HARDWARE.md` ("What to add for the specialists"): bench gpt-oss-20b and
  Mistral Small first (a different-family reviewer, free); then a second graphics card (a used RX 7900 XTX is the best
  value; check the power supply, slot and case), a 2 to 4 TB drive, memory later, a second machine much later.
- **Built, F1:** `core/specialist_roster.py`, the "counts as added" bar in code; the Specialists page (AI Tools); voice
  `specialist_roster`. It found Software and AI engineering had one starter question (fixed). Today: the hoodie's
  four are built but not passing, because no model has been benched on their disciplines yet.
- **The bench is re-running all four models** on the full task set (the hoodie's tasks landed mid-run). Commit
  `work/eng_bench/` when it's done; the roster and each specialist's model update from it.
- **Built, F6 (DEC-0200):** `core/model_inspection.py`. Each specialist's chosen model is pending until Claude inspects it
  on its current bench results (a re-run makes it pending again). Code builds the evidence (the bench counts, the
  problems it got wrong with what was expected); the inspector only reads; a pass can't stand against a failing
  bench and an unreadable reply is a hold; every verdict is kept in `work/inspections.json`. Night School inspects
  one a night before study hall. The Specialists page shows inspected, held or not yet; by voice
  `model_inspections`. **Not yet:** the worksheet still uses a chosen model before it's inspected (DEC-0200 says
  before it's used: gate it once the first inspections are in, so the specialists don't all fall back to the
  everyday model overnight); inspecting the Forge's code (with F4).
- **Next:** F2 (online to offline packs), F3 and F4 (the Forge drafts and builds the next
  planned specialist, IoT and sensors), W1 (how many agents the card serves). Q-44 still unbuilt.

**New 2026-11-17, later, on the PC (Claude on Opus), after the PC restarted for an update.**
- **The bench re-run was cut off by the restart** (2 of 4 models done, with the new structural and crafts tasks):
  qwen2.5:14b and qwen3-coder:30b kept; qwen3:14b and qwen2.5:32b re-running. Commit all four with the
  specialist models re-chosen when it finishes.
- **Zac's request, kept verbatim** (`docs/mia_os/prompts/26_SPECIALIST_FORGE_AND_PARALLEL_AGENTS.md`): MIA should add,
  refine and specialize her own specialists, use resources online and keep working offline, and explore many agents
  working at once with visible cursors. **Design:** `docs/mia_os/MIA_OS_SPECIALIST_FORGE.md` (the Forge's pipeline,
  learn online and keep it offline, the Workroom of parallel browser agents). **Waiting on Zac: Q-59 to Q-62.**
  F1 (the "counts as added" check and the roster page) and W1 (measure how many agents the card serves) need no
  decision.
- **Q-44 (MIA knows what he's working on) is still not built**; the design is in DEC-0197 and the prompt 23 review's
  section on activity context.

**New 2026-11-17, on the PC (Claude on Opus), alongside the cloud session below.**
- **Opus's independent review of Fable's three** (the stop UI-2, Forge's scaffold M7, plans across apps UI-7): all
  fixed, each with tests (K-0277). Plans: nothing that pays, buys, sends, publishes, deletes or touches a grant is a
  step any more (marking a bill or debt paid is the one bookkeeping exception); the card pins the step it showed; a
  finished plan takes no more changes; a failed step can be retried; "do step N" never rides along with other calls.
  The stop: "stop all alarms" is no longer "stop everything"; "tonight" late at night ends next morning; a time she
  can't read is asked about, never held forever; "stop it" ends a job walkthrough; the desktop's Qt chat and
  push-to-talk now hear the stop; reminders he set still come while stopped; the hold is known from boot. Forge:
  all-or-nothing on a failed write; unsafe names, a trailing-newline id and Windows device names refused; a comment
  after a list's last item no longer swallows the new one. **The review queue for Fable's UI-2, M7, UI-7 is clear.**
- **Built (T1, first part, DEC-0198):** every specialist is an agent role (`core/specialists.py` `ROLES`):
  department, task types, read-only tools, reasoning, needs, reviewers, caveat for all 18; one whose answers rest on
  figures has the worksheet (`work_it_out`); `list_specialists` by voice. Tests: no agent can call a tool that
  changes anything; every safety department carries its caveat. Maker's esp32/arduino words moved to embedded.
- **Built (T2, the workspace, DEC-0198):** `core/teamwork.py`. Each project has a workspace of entries (finding,
  constraint, question, recommendation, conflict, review, decision, risk, deliverable): his are confirmed, a
  specialist's derived until he confirms (it must name its model; a sourced finding names its source; withdrawn ones
  are kept, marked). `framed()` hands a specialist exactly the entries named, as outside text. A team is proposed
  (`team.propose`) and is `ready` only on his yes (`team.start`, tier act_with_approval, so MIA can never start one);
  nothing runs in it until T3. On each project's card (Projects page): Workspace, Note Something, Confirm, Withdraw,
  Propose A Team, Start, Stop. By voice: "note a constraint for the greenhouse: ...", "what's in the workspace",
  "confirm entry 1", "propose a team", "start the team".
- **S4, the first new specialist: Greenhouse systems** (the pilot's), complete by the plan's bar: charter and
  limits, caveat, starter questions, its role, four calculators in `core/eng_calcs.py` (glazing heat loss, fan size,
  drip water, heater propane; each checked against a hand-worked example) and five bench tasks (g1 to g5, one with a
  missing input). Its worksheet uses the greenhouse and electrical calculators; homesteading and HVAC get the
  greenhouse ones too. New units: mL (the first PC run couldn't read it), ft3, BTU/h, cfm, gpm, gph, U-values.
  Found on the way: `calculate()` refused every negative input, so a night below 0 °F couldn't be entered; a
  calculator now names the inputs that may be negative (`signed`).
- **S0b, the bench's PC run, done** (`work/eng_bench/`, K-0280). With calculators (the worksheet's way), share good
  and guesses: qwen2.5:32b electrical 100%, greenhouse 100%, embedded 50%, crafts 67%, never guessed; qwen3:14b
  86 / 100 / 75 / 67, never guessed (10 s a task); qwen3-coder:30b 86 / 80 / 75 / 67 but guessed in every
  discipline; qwen2.5:14b 86 / 80 / 50 / 67. Alone (no calculators) every model is far worse at greenhouse and
  crafts, which is why the worksheet exists. Fixes the run forced: thinking capped at 3072 tokens and left out
  before scoring; a placeholder for a missing input isn't a guess; descriptions never offer a value (two models
  copied "about 1.15" as a U-value); cfm/ft2 is a unit.
- **Built, T1's second part:** `core/specialist_models.py`, each specialist's model from that table (most disciplines
  benched, then fewest guesses, then share, then speed; passes at 80% with no guess). Now: embedded, maker and
  software on qwen3:14b; electrical, greenhouse, HVAC, radio, homesteading on qwen2.5:32b; crafts on qwen2.5:32b
  but not passing (only 3 bench tasks); construction and carpentry not benched (structural has no tasks yet). The
  worksheet plans and writes on that model, and says so when it didn't pass.
- **Built:** structural and crafts calculators (stair risers, board feet, concrete with 80 lb bags; soap lye from
  published NaOH values for five oils, alum mordant) and 12 new bench tasks, so those disciplines can pass or fail;
  re-benched on the PC (`work/eng_bench/`). **S5, the review** (`core/specialist_review.py`): a second local model
  checks the worksheet's plan (calculators and inputs against the question, never the arithmetic) for
  safety-critical work or when he asks ("check it"); the best other model on the bench; independent only across
  families, and every capable model here is a qwen, so it says "not fully independent"; a doubt holds the answer;
  an unreadable or missing review is never agreement.
- **S4's second batch, the hoodie's four (Opus, after the broken session's sign-in failure):** Acoustics and audio,
  Audio signal processing, Textiles and wearables, Portable power, each complete by the plan's bar: charter and
  limits (NIOSH listening time near the ears; heat and burns from anything electric worn; lithium named a fire risk
  every time), caveat, starter questions, role, worksheet disciplines, 19 calculators in `core/eng_calcs.py` (SPL at
  distance, amplifier power, sealed box, sound delay, safe listening time; buffer latency, data rate, dynamic range,
  FFT resolution, delay in samples; yardage, fabric weight, shrinkage, conductive thread; battery pack, charge time,
  C-rate, converter input current), each against a hand-worked example, and 22 bench tasks (a, d, t, p; one missing
  input each). New units: dB, data rates and sizes, GSM and oz/yd2, ohm/m. **Fixed on the way:** a temperature
  given on another scale was converted as a difference (7 degC into a degF input became 12.6, not 44.6).
- **Next (Opus):** T3, the team's coordination on UI-7's task engine; the next S4 batch (the rest of the Engineering
  department). Zac's question in the broken session ("what were Q-54 to Q-58?") was answered by DEC-0198 since. **For Zac:** an independent
  reviewer needs a capable model from another family (a Llama or Mistral of 30B or more) or a bigger card.
  **Hardware (Prompt 06):** the 24 GB card holds one 32B model at a time; the bench is what a bigger card would be
  measured against.
- **Not mine, left uncommitted on the PC:** a third session's email inbox files, budget/Plaid edits and specialist
  workbook notes. Its homesteading notes make `tests/test_connections.py::test_a_plan_is_found_only_when_it_really_is_a_plan_for_it`
  fail on the PC (it passes on a clean checkout), and its Plaid edit fails `test_import_transaction_transfer_is_skipped`.


**New 2026-11-17, from Zac's phone (Claude, cloud session; the PC session needs Zac to sign in again).**
- **Q-53 answered (DEC-0197):** the specialists run on local models that can do the engineering; build whatever makes
  that possible. **Q-44 answered yes:** MIA should know what he's working on. Q-54 to Q-58 still open.
- **Q-54 to Q-58: "Yes to all" (DEC-0198)**, and the other specialists stay a priority: added in batches on a
  schedule, not left for later.
- **The plan is written, for Zac's review:** `docs/mia_os/MIA_OS_LOCAL_SPECIALISTS_PLAN.md`. The model decides,
  code computes every number, a second local model checks. Order: S0a the units module and engineering bench
  (Fable), S1 the worksheet engine (Fable), S2 calculators with electrical first (Opus), S4 the roster track from
  week one (Opus), S0b the measurement run **on the PC**.
- **Zac, 2026-11-17: "Lets build."** He wants specialists for embedded systems and homestead crafts for sure, and is
  open to buying better hardware for the models (`MIA_OS_LOCAL_SPECIALISTS_PLAN.md` section 9).
- **Built (Fable): S0a and the start of S2** (K-0275):
  - `core/quantities.py`: numbers with units; adding metres to volts is refused.
  - `core/eng_calcs.py`: 13 calculators (electrical 5, embedded 5, structural 1, crafts 2), each tested against an
    example worked by hand; a missing input is named, never guessed; safety-critical ones carry the caveat.
  - `core/eng_bench.py` and `python -m tools.eng_bench --model <name>`: 18 tasks whose answers code checks, asked two
    ways (the model alone, and the model choosing calculators); counts right, wrong, **guessed**, asked, unreadable.
  - Two new specialists: **Embedded systems** and **Homestead crafts** (18 now).
  - Fixed on the way: `tests/test_stop.py` had a test that only passed on 2026-11-16 (it used the real clock).
- **Zac at the PC (S0b):** pull the candidate models in Ollama, then `python -m tools.eng_bench --model <name>` for
  each (and for `qwen2.5:14b` as the baseline). Results land in `work/eng_bench/`; commit them.
- **Built (Fable): S1, the worksheet** (K-0276): `core/specialist_work.py`. The model plans which calculators to run
  (JSON), code runs them, the model writes the explanation, and code checks every number in it traces to a
  calculator, the question or a note; one that doesn't is sent back once, then the calculators' own sentences are
  the answer. A missing value is asked for. By voice: `work_it_out` ("what wire gauge...", "what resistor...").
  **Not yet:** a screen for it (parity), review by a second local model (S5), the model chosen per specialist (S3).
- **Next:** a Specialists screen with the worksheet and the roster **(Opus)**; S2 more calculators (radio, plumbing, HVAC,
  acoustics, greenhouse) **(Opus)**; S4 the next batch of specialists (greenhouse systems, IoT, acoustics, textile)
  **(Opus)**.
- The teams document (`MIA_OS_SPECIALIZED_AGENT_TEAMS.md`) still says cloud models in its sections 1 and 12: read it
  with DEC-0197.

**New 2026-11-16, on the PC (Claude on Fable): the Fable run Zac asked for.**
- **Review queue items 14 to 23**: done (K-0261; what changed is listed under the queue below).
- **Prompt 23 (Universal Intelligence)**: Fable's architectural review is `docs/mia_os/MIA_OS_UNIVERSAL_INTELLIGENCE_REVIEW.md`.
  Two thirds exists; six real gaps; no new service; one run record under skills, workflows and browser routines
  comes first. DEC-0188 proposed. **Waiting on Zac: Q-43 to Q-46.** Next for it: Opus's independent engineering
  review (the handoff's own order; the brief is the review's section 8), then steps UI-1 to UI-3 on Opus.
- **MIA OS Prompt 05 (the core operating system architecture)**: done, planning only (K-0262). Start at
  `docs/mia_os/MIA_OS_CORE_ARCHITECTURE.md`; fourteen more beside it. Linux underneath untouched (Fedora's KDE
  desktop as an image built from this repository); MIA as user services and one session on top; one coordinator
  (the runtime); a small root helper whose every operation the operating system itself asks Zac to confirm. DEC-0189
  to DEC-0195 proposed. **Waiting on Zac: Q-47 to Q-51**, above all Q-49: six proofs of concept described and not
  run, one of which needs him at the PC with a Fedora USB stick (it decides the foundation). Prompt 06 waits for
  his review and go; it is not started.
- **Zac's answers the same day** (Q-43 to Q-51): the PC's base approved (DEC-0189, with DEC-0154, 0157, 0158),
  test both compositors leaning to KDE's, always the password, MIA runs when he's signed out, the shelf keeps
  only what's sent, Opus starts prompt 23's work. Q-44 open (he asked why; answered in chat). Q-45 answered: one
  browser, MIA's becomes his everyday one; Q-52, its four safety rules: "Yes to all" (DEC-0196 approved).
  **To build (Opus):** the import of his bookmarks and passwords, tab ownership, a sensitive-sites list, private
  windows left alone; then her browser as his everyday window.
- **Proofs of concept, first results** (GitHub's Linux machines; `os/`, `.github/workflows/mia-os-poc.yml`):
  Landlock passed; the Fedora 45 image builds and passes bootc's lint with Ollama ROCm and Vulkan from Fedora;
  the runtime runs as a user service; the suite passes on Linux. Bug found and fixed: no sound server stopped
  the runtime. **Zac at the PC: the graphics card test, `os/poc/README.md`.** Still to do: a VM for booting the
  image, the session test (PoC 3) and the helper (PoC 5).
- **Opus's independent review of prompt 23** is done (the review's section 14).
- **Built (Opus): UI-1, the run record** (K-0264): `core/runs.py`, one record for anything MIA runs in steps.
  Browser routines, taught skills and workflows write it; a restart marks cut-off runs stopped (shown with a
  killed process); saying no to a held browser step, or letting it expire, ends its run at once (a new optional
  `rejected` hook on action types). "What's running?" by voice (`whats_running`) and a Running column on the
  Dashboard's Agent Activity. **Next on Opus:** UI-3, the durable history (reversibility and reach per action
  kind; before-states on disk, grouped by action; undo by time), or DEC-0196's one browser (import, tab ownership,
  sensitive sites, private windows left alone). UI-2 (the stop) is Fable's, on this record.
- **Built (Opus): UI-3, first part, the lasting history** (K-0265): `core/change_history.py` keeps every change
  30 days on disk (sealed, compressed before-bytes, once per content), so "undo what you did to the greenhouse
  this afternoon" works after a restart: newest first, each change whole or not at all, only where nothing
  changed it since; the tool lists first and waits for a yes; Recent Changes has Undo By Time. **Next on Opus:**
  UI-3's second part (reversibility and reach on every action kind, REQ-AUT-006, 007), then DEC-0196's browser.
- **Built (Opus): DEC-0196, one browser** (K-0266): Settings › Browser has "Use MIA's browser as my everyday
  browser" and "Private sites"; everyday mode opens a normal Edge window (Playwright's testing switches left
  off) with MIA in her own tab; "take over this tab"; private sites read only when he asks right then. **Zac at the
  PC:** turn it on, import bookmarks and passwords through Edge's own Import, list private sites, and check that
  InPrivate windows stay invisible to her (`docs/BROWSER.md`).
- **Reviewed (Fable): the shelf (UI-4) and opportunity scoring (P3)**, both written on Opus (K-0274). Three fixes:
  shelf entries used together stay sensitive when any of them came from a bank, health or password app (the
  combined selection used to lose that, so an online action could be offered for it); a listing with several
  amounts ("was $80, now $45", "$5 off") has no price she trusts, so a discount is never read as the price and
  called the lowest seen; a drop into a text box is left to the browser. **Still to review, by Opus (they were
  written on Fable, so Fable's review wouldn't be independent): the stop (UI-2), Forge's scaffold (M7) and plans
  across apps (UI-7).**
- **Built: UI-7, plans across apps** (K-0273): `core/step_plans.py`. A plan is a list of changes in different apps,
  each shown with its app and that it can be undone; nothing runs when it's made. He does (asks first), changes or
  leaves out steps one at a time, on the Step By Step page (AI Tools) or by voice ("plan my week", "what's the
  plan", "do step 1", "drop step 2"). Anything that buys, sends or can't be undone is listed as "can't" and is
  never run from a plan. "Plan my week" builds one in code from today's list. A plan is a run (shows in what's
  running, waiting on him). **This is the task engine the Specialized Agent Teams design (prompt 25, T3) builds
  on.** Not yet: steps that depend on each other, a plan drafted by a model. **Fable reviews it (it runs other
  apps' actions).**
- **Built: M7's first half, MIA Forge's scaffold** (K-0272): `python -m tools.new_app <id> "<Name>" <area>` writes a
  new app as a registered, empty screen: its manifest, page, script and first test, and its line in the seven
  places that list apps (found by running the whole suite on a scaffolded app). It refuses a bad or taken id
  and writes nothing; `--dry-run` shows the plan; `--root` points at a lab worktree. The app gets no tools,
  actions, stores or permissions, and MIA says it's "planned, not built yet". **Not built:** generation in the
  lab (a model filling the app in), and asking for a new app by voice. **Fable reviews it.**
- **Prompt 25, Specialized Agent Teams** (Zac, 2026-11-16; verbatim in
  `docs/mia_os/prompts/25_SPECIALIZED_AGENT_TEAMS.md`): the audit and architecture it asks for are done (Fable),
  `docs/mia_os/MIA_OS_SPECIALIZED_AGENT_TEAMS.md`. Nothing is built. It extends the 16 specialists into the agent
  registry, reuses the council's floor, the run record, the stop, projects and grants, and adds a team record and
  a workspace of structured entries. **Waiting on Zac: Q-53 to Q-58** (cloud models for specialists, teams start
  only on his yes, the pilot project, start with the 16, the safety caveat, where it sits in the queue). Then T1
  (registry) and T2 (workspace) on Opus; T3 shares its task engine with UI-7. Opus should review the document
  before building, as with prompt 23.
- **Built (Opus): Procurement P3, first part** (K-0271): `core/opportunity.py`. A find that meets a project's need is
  scored on the proposal's nine dimensions, each with its reason, and gets buy when ready, investigate, wait or
  skip; a saving only when the price book verified it. The World page's Opportunities tab; "what's worth buying?".
  Bug found on the way: a price was read from "12V"; prices now need a currency sign. **Not yet:** quality,
  distance and strategic value from real records; the Procurement view's Compare, Saved, History and Reports.
  **Fable reviews it.**
- **Built (Opus): UI-4, the shelf** (K-0270): `core/shelf.py`. Only what you send goes on it (Q-43), each thing for a
  week. Keep On My Shelf in the Ctrl+K and phone selection menus; drop text, a link or a file on any MIA page;
  "keep this on my shelf: ...". The Shelf page (AI Tools) picks several and does one thing with them together
  (summarise, find what you know, make a mission...); Take Off and Clear, each undoable. Nothing on it becomes a
  memory by itself. Not built: watching the clipboard (stays off), a file's contents (only its name is kept),
  and the phone's own Share-to-shelf. **Fable reviews it.** **Zac:** try a drop and the Shelf page.
- **Built (Fable): UI-2, the stop** (K-0269): `core/stop.py`. "Stop" ends her speech, the skill she's running with him and
  her browser task (a held step is let go, never pressed); "stop everything" (optionally "until tonight", "for two
  hours") also makes her own background work wait, holds her unprompted messages (urgent ones still come) and
  refuses anything she'd start herself, until "carry on". Recognised in code before the model; a Stop control in
  the frame on every page and a banner while it's on; survives a restart. Alarms, reminders, backups and the
  greenhouse are never touched. Every job and daily check is sorted in `core/stop.py` and a test fails on a new
  one nobody sorted. **Left:** a turn already in progress finishes its reply before the stop is handled (her speech is cut at once), a fetch in progress finishes rather than being dropped;
  and the glasses have no button yet. **Zac:** try it by voice and from the phone.
- **Built (Opus): UI-3's second part** (K-0267): `core/action_effects.py` says what every action kind reaches
  (records, device, system, outside) and whether it can be undone; 22 of 468 differ from "records, undoable". An
  irreversible one's approval card says "This can't be undone."; system and outside ones always ask (merging a
  lab change into MIA's code was only within a grant: now it asks every time). REQ-AUT-006, 007 met.
- **For the next session:** nothing of Fable's is queued until Zac answers. Opus can take prompt 23's independent
  review, Procurement P3, or Forge (M7).


**New 2026-11-15, on the PC (Claude): World Intelligence, proposed (prompt 18, DEC-0170).**
- Zac's handoff "World Intelligence, Opportunity Discovery & Demonstration-Based Browser Automation" is kept verbatim
  in `docs/mia_os/prompts/18_WORLD_INTELLIGENCE_EXPANSION.md`. It asked for an investigation before building.
- The proposal: `docs/mia_os/MIA_OS_WORLD_INTELLIGENCE_PROPOSAL.md`. About two thirds exists (Good News Radio's feed
  reader, SearXNG lookup, Research This and Verify, her browser and its gate, browser routines, taught skills, the
  gate, links, the development engine). New: watches, a discovery store with provenance, relevance in code, a World
  page. Phases W0–W8, beside MIA OS; W4 (grants) and the unattended browser review are **(Fable)**, the rest **(Opus)**.
- **Zac's answers (DEC-0171, approved):** no fixed limit on her own messages, pacing learned from what he engages
  with; MIA makes watches herself from his life; Marketplace, Craigslist and eBay by his demonstrated skills; about
  four finds a day. Starting sources checked from the PC (proposal 5b), with a source loop to keep improving them.
- **DEC-0170 approved** (Zac, 2026-11-15). Q-20: within 360 miles. Keys skipped for now. Stores added: auctions,
  home stores, import marketplaces, Amazon, Walmart, Target, Kroger.
- **Procurement proposed** (prompt 19, `docs/mia_os/MIA_OS_PROCUREMENT_PROPOSAL.md`, DEC-0172): requirements per
  project from plans, specs compared by numbers, price observations, acquisition plans. Waiting on Q-21 (approve
  it). Q-22 (his own trip figures) and Q-23 (his stores, in his own data) answered.
- **Later device step (Zac, 2026-11-15):** MIA in his vehicle, through the phone or a Pi with a screen and the
  vehicle's OBD-II port (trips, fuel use, engine codes). Details in his own data (`data/world_local_sources.md`).
- **Local research for Zac's area** is in his own data (`data/world_local_sources.md`, git-ignored, never committed):
  stores, yards, auctions and surplus to seed his watches when W1 is built.
- **Built 2026-11-15 (Opus):** the gate's learned pace (DEC-0171; no fixed cap, each kind paced by what Zac opens,
  uses or dismisses; this PC's saved cap set to 0) and **World Intelligence W1** (K-0236): watches, finds with their
  sources, the checked feeds, the World page (Home › Learning › World, `web/intel.html`), voice tools, a glasses card,
  the 10-minute job. Off until Zac turns it on. DEC-0172 (procurement) approved.
- **The Living System doctrine** (prompt 20) is approved (DEC-0173). Built: L1, the three invariant tests
  (`tests/test_living_system.py`), and L2, homeostasis (`core/homeostasis.py`: deferrable work waits while the PC is
  busy, offline, on low battery or nearly out of disk; a job failing three times in a row backs off; she says so each
  time). Next: L3 with W2; L4 grants **(Fable)**; L5 Fable's challenge review of `MIA_OS_LIVING_SYSTEM.md`.
- **Fable's review queue (DEC-0174: Fable reviews all Opus work; work it first in a Fable session):**
  1. a3c88483, the gate's learned pace (core/communication_gate.py);
  2. 8e237dd7, World Intelligence W1 (core/world_intel.py, world_sources.py, the worker thread, the actions);
  3. 11685d02, the Living System audit (docs/mia_os/MIA_OS_LIVING_SYSTEM.md): the doctrine's own L5;
  4. the homeostasis and invariant-tests commit (core/homeostasis.py, core/scheduler.py, tests/test_living_system.py);
  5. World Intelligence W2 and W1b (core/relevance.py, WorldBook.sync_own_watches, run_watches);
  6. the source loop (core/world_intel.source_stats, mute, the world.sources loop);
  7. Procurement P1 (core/requirements.py, requirement_actions.py, the plan.project hook, needs as anchors);
  8. Procurement P2 (core/product_specs.py, core/price_book.py, price actions and tools);
  9. Prompt 03, the application framework (docs/mia_os/MIA_OS_APPLICATION_*.md, DEC-0175 to DEC-0177);
  10. prompt 22's plan (docs/mia_os/MIA_OS_APPLICATION_REGISTRY.md, DEC-0178);
  11. M1, the Application Registry (core/app_registry.py, tools/app_manifests.py, apps/*/manifest.json, the schema);
  12. M2, her apps asked about (core/app_ecosystem.py, core/assistant_app_registry_actions.py, the Apps page section);
  13. M3, the app list from the manifests (core/web_surfaces._apps_from_manifests, tools/app_manifests._keep_hand_fields,
      the phone bundle in android-phone/app/build.gradle.kts).
  **All thirteen reviewed by Fable, 2026-11-15 (K-0245). What changed:**
  - 1 (the gate): opening a combined message now credits every kind it carried; "not for me" lowers a kind's pace
    instead of raising it (`passed_at`).
  - 2, 5, 6 (World Intelligence): a find's link is kept only when it's a web address, and `web/shell.js` refuses a
    script as a link on every page; the finds tool is listed as outside text (`tool_loop.OUTSIDE_TOOLS`: a guard, its answer isn't read back by the
    model in the same turn today);
    MIA's own watches look for a record's meaningful words, not "the ... by".
  - 3 (the Living System audit): section 14, four claims corrected, one missing invariant row named.
  - 4 (homeostasis, scheduler): no change needed.
  - 7 (needs): a changed quantity, ceiling or amount on hand is checked like a new one.
  - 8 (prices): measurements ("120VAC", "2X4X8") are never model numbers (unlike products were "identical");
    trip figures can't be zero or negative; a price's link is only a web address.
  - 9, 10 (Prompt 03, prompt 22's plan): decision headings marked approved; the security page's outside-text
    claim corrected.
  - 11 to 13 (the registry): the running check no longer rebuilds the PC's tool list on every Apps page load
    (it failed on the phone and a windowless runtime); comparing records with the code stays the tests' job.
  **Built 2026-11-15 (Fable): M4's first part** (K-0246): `core/grants.py` (the five tiers, `decide`, the
  watching-only `observe` called from `actions.run_as_tool`), every tool's and action kind's tier in its manifest
  (`capabilities.tiers`; 86 action kinds and 44 tools need the person's yes each time), the outside-text tag
  (`capabilities.outside`, checked against `tool_loop.OUTSIDE_TOOLS` and `grants.FRAMED_TOOLS`), store permissions
  (`stores.write:<name>`). **Second part, on Zac's yes to Q-31 (DEC-0156 approved; K-0247):** the check is
  enforced (`grants.require`, through `taught_skills.guard` and in `core/workflows.py`): a skill's step that changes
  records asks until the skill is learned, a learned one still asks to pay, send or delete, and a `never` tier is
  never a skill's step. Grants are a view, not a new store: learned skills and published workflows
  (`grants.standing`), listed on the Apps page (Manage apps) and by `list_grants`, taken back with
  `grant.take_back` (the skill practises again; the workflow is put away). No action or tool gives a grant.
  **Rule for new work:** anything MIA starts herself that changes a record calls `grants.require(kind, grants.MIA,
  granted=...)` first. Not declared yet:
  network and device permissions per app (40 engine files reach the network or a device; map each to its app with
  a test that fails on an unmapped one).
  New Opus work joins a fresh list below this line.
  14. M5, each app's status (core/app_ecosystem.statuses, _breakages, _recovered; the Apps page's chips);
  15. Prompt 04 (docs/mia_os/MIA_OS_SYSTEM_*.md and the twelve others, tools/requirements_matrix.py);
  16. prompt 24's plan (docs/mia_os/MIA_OS_APPEARANCE_ENGINE.md, DEC-0183, DEC-0184);
  17. appearance A2 (web/tokens.css tiers, web/themes.css glass, core/themes.clamp_tier, tools/css_colours.py);
  18. appearance A3 (core/appearance.py, web/shell.js attributes, the sheets' layout and effects rules, the tools);
  19. appearance A4 and DEC-0186 (the presets in core/themes.py, the frame glow, accent_problem's saturation, --win);
  20. appearance A5 (web/studio.js Your Look, core/appearance.picker, the Look settings, core/orb_state.py and its hooks);
  21. appearance A6 (web/*.css onto tokens, --on-accent, the green and amber buttons, the apps' colours in tokens.css, the three new tests);
  22. appearance A7's first part (core/theme_picture.py, core/theme_design.adjust, /api/themes/picture, the two tools, From a Picture);
  23. A7's ambient motion (display.ambient, core/homeostasis.easing_now, shell.js's ambient(), themes.css's .theme-ambient). Copilot, Claude, ChatGPT or Muse may check pieces independently.
  **Items 14 to 23 reviewed by Fable, 2026-11-16 (K-0261). What changed:**
  - 14 (app status), 16 to 21 (the appearance plan, A2 to A6), 23 (ambient motion): read against the code; no change
    needed. Checked on the way: the desktop's browser engine (Chromium 140) has `color-mix()`, which A6 leans on.
  - 15 (Prompt 04): its handoff to Prompt 05 still said the greenhouse is "never commanded" (DEC-0185 changed that)
    and called DEC-0179 to DEC-0182 proposed (approved); corrected. Sampled "Exists" claims hold.
  - 18 and 22 (glass readability): the check that text reads on every glass tier ran only in tests on the built-in
    themes; `build_theme` now refuses a saved, imported, designed or picture-made glass theme that fails it.
  - 22 (a theme from a picture): only PNG, JPEG and WebP are decoded (Pillow's other decoders include ones that run
    outside programs); the pixel cap is checked from the file's header instead of changing Pillow's own limit for
    every other user of it; "make it warmer" alone no longer reaches the theme (it may be about the heat): every
    phrase of `adjust_theme` names the theme, the colours or the look.
  - Left as it is, for Zac if he cares: a pure vivid yellow accent (hue near 60) passes the meaning-colour check,
    though "yellow" by name is refused; DEC-0184 (the appearance engine) is built but still marked proposed.
  New Opus work joins a fresh list below this line.
  24. the MIA OS proofs of concept kit (os/, .github/workflows/mia-os-poc.yml, .containerignore) and the
      sound-server fix in core/voice_manager.py;
  25. Opus's review of prompt 23 (the review's section 14) and UI-1 (core/runs.py, the browser routine and skill
      hooks, actions.ActionType.rejected, Agent Activity's Running column, whats_running);
  26. UI-3's first part (core/change_history.py, UndoLog.add/forget, undo_last's mark, history.undo and the
      undo_by_time tool, Recent Changes' Undo By Time);
  27. DEC-0196's one browser (core/browser.py EVERYDAY_DROPS, _page and take_over, withheld/asked_now,
      sensitive_sites; the three tools; the two settings); and the VM workflow (.github/workflows/mia-os-vm.yml);
  28. UI-3's second part (core/action_effects.py, ActionCenter.propose's sentence, as_dict, lab.approve's tier,
      tests/test_action_effects.py).
  **Items 24 to 28 reviewed by Fable, 2026-11-16 (K-0268). What changed:**
  - 27 (one browser): while she's being taught, only the tab she's taught in is recorded (the everyday browser's
    recorder runs in his other tabs too), and what he does on a private site is kept only as "you do this part".
  - 26 (the lasting history): a tool's arguments are left out of the history when the tool's or the argument's name
    looks secret (password, PIN, key, card, vault, wallet); "undo by time" checks the yes in code, against the
    exact list she said in the last five minutes, so a confirm that skips the list gets the list.
  - 25 (the run record): a run book rebuilt in the same process (a store reload) no longer marks live runs as cut
    off; only the first load in a process recovers.
  - 24 (the proofs of concept kit, the sound fix) and 28 (reach and reversibility): no change needed.
  New Opus work joins a fresh list below this line.
- **Built 2026-11-15 (Opus): World Intelligence W2 and W1b** (K-0238): finds ranked by his own goals, projects,
  missions, the homestead plan's next step, learning paths and equipment, with the record named; MIA's own watches,
  one per open record, matched on the PC (nothing sent). Added to Fable's queue (item 5).
- **Zac reviewed Prompt 03 (2026-11-15):** DEC-0175 approved as the direction of his handoff (prompt 22, kept
  verbatim): MIA owns her app ecosystem, one manifest per app, an Application Registry, MIA Forge. Planned in
  `docs/mia_os/MIA_OS_APPLICATION_REGISTRY.md` (phases M1–M8); DEC-0178 (JSON manifests in apps/<id>/, code moved app by
  app later) approved (Q-30: yes). DEC-0176 approved; DEC-0177 approved with his clarification (MIA-native apps by the runtime,
  never Flatpak; conventional apps by Flatpak). No app store. **Prompt 04: Opus, on Zac's go.**
- **Built 2026-11-15 (Opus): M1, the Application Registry** (K-0242): one `apps/<id>/manifest.json` per app (56, plus
  `apps/mia/` for the platform), generated from code; `core/app_registry.py` reads them and checks every tool, action
  kind, store, job and daily check is claimed exactly once. Adding one now means claiming it in its app's manifest
  (`python -m tools.app_manifests check`). Nothing changes behaviour yet.
- **Built 2026-11-15 (Opus): M2** (K-0243): "what apps do I have?", "what can Greenhouse do?", "which app can
  monitor energy?", "is anything wrong with my apps?" answered from the manifests and the scheduler; the same on the
  Apps page (Manage apps: "Her apps, checked"). Overlapping tools are said as suggestions.
- **Prompt 24 (Zac, 2026-11-15): visual identity and the appearance engine**, kept verbatim in
  `docs/mia_os/prompts/24_VISUAL_IDENTITY_GLASSMORPHISM_APPEARANCE_ENGINE.md`. Phase 1 done (Opus):
  `docs/mia_os/MIA_OS_APPEARANCE_ENGINE.md`. Most of it extends what exists (`core/themes.py`, the Theme Studio,
  `web/tokens.css`, `web/themes.css`); three gaps to build: five glass surface tiers, theme / colour scheme /
  layout as three settings, the orb's state from real activity. DEC-0183 (glass identity, direction approved by
  his handoff), DEC-0184 proposed. **Zac answered:** Aquatic is the default, based on his reference picture (kept in
  `docs/design/reference/`, its palette read in code: APPEARANCE_ENGINE §I); Claude builds, Muse refines.

- **Built 2026-11-16 (Opus): appearance phase A2** (K-0253): the five glass surface tiers as tokens
  (`web/tokens.css`), the glass material drawn from them (`web/themes.css`), clamped per tier in `core/themes.py`
  (`TIER_RANGES`: a dialog can't go below 0.8 opacity), chart and gradient tokens, a hard-coded-colour baseline
  that may only fall (`tools/css_colours.py`, `work/css_colour_baseline.json`). Stark unchanged.
- **Built 2026-11-16 (Opus): appearance phase A3** (K-0254): `core/appearance.py` composes the theme, a colour
  scheme (`display.scheme`: cyan, turquoise, violet, champagne, ice, rose, or the theme's own) and a layout
  (`display.layout`: compact or comfortable; sidebar full or icons only) plus effects (auto, full, light, none) and
  reduced transparency, each independent; `readability_problems` checks text on every glass tier at 4.5:1; voice:
  `set_color_scheme`, `set_layout`. A gold accent is refused (it reads as amber or a reward): **Q-41** for Zac.

- **Built 2026-11-16 (Opus): appearance phase A4** (K-0255): Aquatic (the default now, from his picture), Nebula,
  Evergreen, Aurelia, Glacial, Eclipse as glass themes; a frame glow around the window; the gold scheme. Q-41
  answered (DEC-0186): soft gold accents allowed, rewards legendary orange (his follow-up). **Muse refines the presets' values (Q-38).**

- **Built 2026-11-16 (Opus): appearance A7, first part** (K-0259): a theme from a picture (Appearance › From a
  Picture, or "a theme from my ocean painting"; colours read in code, a meaning colour never the accent) and
  "make it darker / warmer / calmer" for the theme in use (`adjust_theme`). Then ambient motion (K-0260): a
  slow drift of the colours' glow behind the pages, off unless chosen (Appearance › Background, or "moving
  background"), held still when hidden, on battery, with reduced motion or light glass, or while MIA eases off.
  **Zac, on the phone:** turn it on and check it stays smooth and still on battery. A7's rest belongs to later
  prompts (the Plasma scheme, Prompt 10; spatial rooms, the Nexus).
- **Built 2026-11-16 (Opus): appearance phase A6, the literal colours** (K-0257): every style sheet but the glasses
  page draws every colour from a token (203 hard-coded down to 40, all the glasses page's own token block); pages
  compared pixel by pixel before and after (identical but for the brand orb's centre, the reward orb's centre and the
  Label page's Print button, now the theme's green). Q-42 / DEC-0187, each app's atmosphere
  colour (rose, cream gold, indigo, olive, plum, steel; none a meaning colour): **approved and built the same day**
  (DEC-0187). Next: A7 (advanced customization).
- **Built 2026-11-16 (Opus): appearance phase A5** (K-0256): the Appearance page (`web/studio.html`, "Your look":
  theme tiles, colour swatches, spacing, sidebar, glass effects, reduced transparency; point to preview, choose to
  save), the five look settings per person in Settings too (A3 had saved them device-wide by mistake: fixed), and
  the orb's states from real activity (`core/orb_state.py` via the live stream). Not done: "speaking" (answers
  aren't streamed yet). Next: A6, apps onto the shared system app by app (literal colours out, atmosphere hues). Fable reviews it (queue item 16).
- **Prompt 04 done (2026-11-15, Opus):** the requirements and system philosophy, sixteen documents in
  `docs/mia_os/` (start at `MIA_OS_SYSTEM_PHILOSOPHY.md` and `MIA_OS_SYSTEM_REQUIREMENTS.md`). 194 requirements,
  each with priority, release tier, status against the code, verification and owner prompt; the matrix is generated
  (`python -m tools.requirements_matrix`) and tested. Measured on the PC: models and engine timings (in
  `MIA_OS_NON_FUNCTIONAL_REQUIREMENTS.md`). **Zac answered (2026-11-15):** DEC-0179, 0180, 0182 approved; DEC-0181 approved with the stop as specified
  (AUTONOMY §4, Q-40); DEC-0185: MIA may adjust the greenhouse's controllers, and a stop never touches the
  greenhouse (REQ-FUN-103, R1: the node's command interface and limits first, against its simulator); the multi-user list marked not planned (Q-36).
  **Prompt 05 is Fable's** (DEC-0166); run it in the next Fable session with prompt 23's review. Fable reviews Prompt 04 (queue item 15).
- **Prompt 23 (Zac, 2026-11-15): Universal Intelligence and intent-driven computing**, kept verbatim in
  `docs/mia_os/prompts/23_UNIVERSAL_INTELLIGENCE_INTENT_DRIVEN_COMPUTING.md`. Its own order: **Fable's
  architectural review first** (feature inventory, existing-capability mapping, gaps, the five domains, each
  feature classed Existing / Extend / Build / Integrate / Defer / Reject), then Opus's independent engineering
  review; no implementation before its deliverables. Much of it already exists in part (the UAL, taught skills,
  links, the life-event history, undo, the gate, the inbox, search, Forge in prompt 22); the review should start
  from those. Run it in a Fable session; where it sits against Prompt 04 is Zac's call.
- **Built 2026-11-15 (Opus): M5** (K-0248): every app has a status now (working, needs attention, failing,
  missing something it needs, hidden, retired) with why, from its record, its jobs, the Fix-It Log's unfixed
  breakages of its tools, pages and actions this week, and its stores that had to be reset. Shown as a chip on
  its card and row on the Apps page; "is the Greenhouse app working?" answers it. Next in the plan: M6, per-app
  packages (Fable), M7 Forge (Opus, Fable reviews).
- **Built 2026-11-15 (Opus): M3** (K-0244): the app list is read from the manifests; a new app is a new
  `apps/<id>/manifest.json`. **The phone app needs rebuilding** to carry the manifests (its bundle now includes them;
  the installed one still has the old list in its code, so it keeps working until then). M4 is built (below); next:
  M5, lifecycle status (Opus) can go first if Zac prefers.
- **Prompt 03 done (2026-11-15, Opus):** `docs/mia_os/MIA_OS_APPLICATION_FRAMEWORK.md` and sixteen supporting
  documents. Capability-first; DEC-0175 to 0177 proposed; waiting on Zac: Q-27 to Q-29, then Prompt 04. Added to
  Fable's review queue (item 9). Prompt 04 is Opus's.
- **Prompt 21** (Living System completeness, kept verbatim in `docs/mia_os/prompts/21_LIVING_SYSTEM_COMPLETENESS.md`) is
  **scheduled after Prompt 17, on Fable** (Zac, 2026-11-15): it assumes Prompts 03–17 are done, and only 00–02 are.
  Its five deliverables build on 03–17's documents and on `MIA_OS_LIVING_SYSTEM.md`.
- **Built 2026-11-15 (Opus): the source loop** (K-0239) and **Procurement P1** (K-0240): each project's needs, from
  plans and his words, marked off against the workshop and inventory, on the World page's Needs tab and by voice;
  open needs rank finds and get MIA's own watches. **Built after it: P2** (K-0241): specs compared by numbers, prices
  remembered and judged against what's been seen, total cost. **Next (Opus), Zac's order:** Prompt 03 (the MIA OS
  sequence resumes); then P3.
- **Was next, now done:** W2, relevance from his records (projects and their material lists, intents, the
  development engine's needs, inventory, budget, places); W1b, watches MIA makes herself from those records; then
  P1 (requirements per project), W3 (eBay's and GSA's APIs wait for keys Zac skipped; capture and browser skills
  first). **(Fable)** later: W4 grants, the unattended browser review. On Q-16's yes, W1 starts with the gate's learned pacing **(Opus)**.
- **Skipped for now (Zac, 2026-11-15):** the Pi. **Next Fable items:** the phone on the full MIA, the window as a
  client (both need a Fable session).

**New 2026-11-15, MIA OS now (Zac, DEC-0168).**
- **Zac wants MIA OS as soon as possible**, on the PC (dual boot beside Windows) and on a Raspberry Pi 5 with the AI
  HAT+ and other devices, worked on from a Claude Code session on the Pi. The Pi starts the Zeta Astralis (a wrist
  computer and phone), a later project.
- **The runtime extraction (DEC-0155, approved), (Fable).** The plan is
  `docs/mia_os/preliminary/MIA_OS_INITIAL_IMPLEMENTATION_PLAN.md`. Where it stands:
  - **Done, steps 1 to 3:** the ten timers and 43 daily checks are out of the desktop window's class, in
    `core/background_jobs.py` (no Qt), on `core/scheduler.py`. The desktop runs them through one timer; nothing
    else changed for you. `tests/test_background_jobs.py` pins both lists.
  - **Done, step 4:** `python -m core.runtime` runs the whole MIA with no window: 95 services, the same 401 tools
    as the desktop, the schedule on a thread, the phone server when it's on. One function builds her for both
    (`core/runtime.build_services`); the tools are `core/assistant_tools.py`. `/api/runtime/health` reports it.
  - **Done, step 6 (Linux half), not yet run on a real machine:** `deploy/mia-runtime.service` and
    `deploy/install_runtime.sh` (a systemd user service). First real test: the Pi.
  - **Next, in order:**
    1. **Done: a data folder outside the code.** One setting, the environment variable `MIA_HOME`
       (`core/data_root.py`); all 131 files that named the data folder follow it. Not set (the PC today): nothing
       moves. `python -m tools.move_home <folder>` copies a MIA to a new home, checks every file, and never touches
       the old folder. The Linux service installer sets `MIA_HOME` to `~/.local/share/mia`.
    1b. **Done 2026-11-15 (built, not yet run on a real Linux machine): sealed files on Linux** (DEC-0169,
       proposed: Zac to approve the choice). The data key is wrapped under an unlock secret that systemd keeps for
       this user on this machine, with the TPM where there is one (`core/key_unlock.py`; `at_rest` entries say how
       they're protected, and each system keeps the other's). `python -m tools.data_key protect` makes the secret
       (the installer runs it and names it in the unit); `restore` takes the PC's recovery key (asked for, not
       shown); the runtime exits with 3 rather than start over sealed files it can't open. K-0235.
       **First run on Fedora or the Pi must check:** `systemd-creds --user encrypt/decrypt` and
       `LoadCredentialEncrypted=` in a user unit (systemd 256+), then `python -m tools.data_key` says "protected by
       secret". Moving the PC's data: `tools.move_home <folder> --sealed-ok`, then on Linux `protect`, `restore`.
       Not built: a passphrase typed at each start (stronger on a Pi with no TPM; waits on Zac, DEC-0169).
       Zac: keep the recovery key now (`.venv\Scripts\python -m tools.data_key recovery`, run inside the MIA folder).
    2. **The phone runs the full MIA too**: `android-phone/.../mia_phone.py` still uses the smaller
       `core/core_runtime.build_core_context`; fold the two builders into one. **(Fable)**
    3. **The window as a client** (step 5): the desktop window (and the MIA OS session, a browser on her web
       screens) attaches to a running runtime instead of building its own MIA. **(Fable)**
    4. Then the images: `os/Containerfile` for the PC (Fedora bootc), and the Pi's setup on Raspberry Pi OS.
  - **On the Pi, when the Claude Code session there is connected:** clone, make the venv, install requirements,
    `bash deploy/install_runtime.sh`, then `systemctl --user status mia-runtime`. The Qt packages aren't needed
    for the runtime (it imports none of them), which a requirements split should make real.
- **Stopped:** new features in the Qt desktop app and Windows-only parts (fixes only). The rest of UAL U3 (Convert, the
  consent step) waits until after the extraction.
- **Answered by Zac:** Raspberry Pi OS on the Pi, Fedora on the PC, the app on stock Android (Q-15).

**New 2026-11-15, very last (Claude).**
- **UAL U2 is built: "MIA" on any selection on the phone** (`SelectionActivity.kt`, `web/selection.html`). To try,
  after installing the next phone build:
  1. In Chrome (or any app), select some text. Tap the ⋮ in the selection menu if MIA isn't shown at once, then **MIA**.
  2. A card opens over Chrome. Pick **Find What I Know About This** (a result at once) or **Make This A Mission**
     (asks first, then Undo).
  3. Or share a link or text and pick **Do with MIA**.
- **UAL U3, first part, is built**: Explain, Summarise, Translate, Explain This Code, Pull Out Tasks And Dates,
  Draft An Email (a draft to copy; nothing saved or sent). They use the device's own model.
- **UAL U3, second part, is built**: Learn This Myself (a path draft, on a yes) and Build A Skill For MIA (steps from
  her own tools offered as Teach It To MIA, or else Build It In The Lab).
- **UAL U3, third part, is built**: Research This and Verify These Claims, offered only once Settings › "Let selections
  search the web" is on. They need SearXNG on the PC (`docs/ONLINE_LOOKUP.md`). Not checked yet: on the phone, the engine address
  (`online.searxng_url`) defaults to the phone itself, so it likely needs the PC's home-network address to work there.
- Left in U3: Convert (to a note, table, list or document) **(Opus)**, and the consent step before a selection reaches
  an outside AI (the council) **(Fable)**: security work.

**New 2026-11-15, last (Claude).**
- **Taught skills, phase 1, is built** (DEC-0123, `core/taught_skills.py`, K-0227). To try on the PC:
  1. In the chat: "watch me: the evening close". Ask her for two or three things. Then "that's it".
  2. "Run the evening close". Say yes to each step. Do it twice: the second clean run makes it learned.
  3. AI Tools › Taught Skills shows the steps, and which ones ask every time.
- **Next for the skills system** (DEC-0167), in order:
  - UAL U2, the phone's text-selection menu: **(Opus)**.
  - UAL U3, the first action set, with "Build A Skill" ending in a taught skill, and the consent step for anything leaving the device: **(Opus)**.
  - Taught skills phase 2: a schedule or an event starts a learned skill; browser steps; her offering after a repeat; the loop over failed runs (`work/loop_coverage.json`, `store:taught_skills`): **(Fable)** for the unattended gate, **(Opus)** for the rest.

**New 2026-11-15, latest (Claude).**
- The **Universal Action Layer** (DEC-0165) has a spec (`docs/specs/UNIVERSAL_ACTION_LAYER.md`) and a plan (`docs/mia_os/MIA_OS_UNIVERSAL_ACTION_LAYER_PLAN.md`). Its phases wait for Zac (Q-11 to Q-14).
- **Model per task** (DEC-0166, `docs/mia_os/MIA_OS_MODEL_ASSIGNMENTS.md`). The queue, marked:
  - MIA OS Prompt 03, the application framework: **(Opus)**, on Zac's go.
  - UAL U1, registry and offer: **built 2026-11-15** (`core/ual.py`, K-0226); was **(Fable)**, approved by Zac (Q-11 yes, 2026-11-15; system-wide scope, Q-14); U2 and U3: **(Opus)**. Q-12 answered B + C; Q-13 answered yes, as one skills system (DEC-0167). Next after U1: the taught-skills engine, phase 1 **(Fable)**, before U3's "Build a skill".
  - The runtime extraction (DEC-0155), once approved: **(Fable)**.
  - The test-isolation fix (the at-rest key reset): **(Opus)**.
  - Smart Closet stage 2 and LEP stage 1: **(Opus)**.

**New 2026-11-15, later (Claude).**
- **Prompt 02 is done**; Prompt 03 waits for Zac's say-so.
- **Smart Closet is built.** Its next stages are in `docs/specs/SMART_CLOSET.md`: the morning card, laundry flow, collage previews, packing lists, the partner's closet, the learning loop.
- **Zac's step, the phone signing key.** Until he does this, builds use the legacy key.
  1. On the PC, create a key: `keytool -genkeypair -v -keystore mia-signing.keystore -alias mia -keyalg RSA -keysize 4096 -validity 10000`. `keytool` comes with Android Studio's JDK. Choose a strong password.
  2. Keep the file and the password somewhere safe, outside the repo.
  3. Copy the key as text: `[Convert]::ToBase64String([IO.File]::ReadAllBytes("mia-signing.keystore")) | Set-Clipboard`.
  4. On GitHub, under Settings › Secrets and variables › Actions, add `MIA_SIGNING_KEYSTORE_B64` (the pasted text) and `MIA_SIGNING_PASSWORD`.
  5. **Before reinstalling:** sync the phone with the PC. The phone app keeps its own data, and uninstalling deletes it.
  6. Then uninstall the old app, install the next build, sign in, link, and sync.
- **After the secrets are in:** remove the legacy fallback and `android-phone/legacy-signing.keystore` (DEC-0160).
- **Waiting on Zac:**
  - Q-08: may LEP go online in the background, and from which sources?
  - Q-09: are LEP interests private per partner?
  - Q-10: should Send to MIA start on the phone first?

**New 2026-11-15 (Claude: MIA OS).**
- Zac's MIA OS prompt library is in `docs/mia_os/prompts/` (00 to 17, plus 17b). Work it **one prompt at a time, and stop for Zac's review after each**.
- Prompt 01 (the existing-system audit) is done: start at `docs/mia_os/MIA_OS_MASTER_PLAN.md`. Prompt 02 starts only on Zac's say-so.
- Open from the audit:
  - the questions in `docs/mia_os/MIA_OS_OPEN_QUESTIONS.md` (Q-01 to Q-07, PC checks P-01 to P-05);
  - a release-signing finding reported to Zac privately on 2026-11-15 (not written here: the repo is public);
  - the test-isolation leak: `tests/test_id_wallet.py` resets the at-rest key with `use_key(None)`, and later sealing tests fail on Linux. It's a test fix and still to do.
- Setting up a cloud container for the full suite:
  1. `pip install -U --ignore-installed wheel setuptools`;
  2. `pip install -r requirements.txt`, run with `/usr/bin/python3` (3.13);
  3. `apt-get install libegl1 libgl1 libxkbcommon0 libfontconfig1 libdbus-1-3 libportaudio2 libglib2.0-0`.

**New 2026-11-11, latest (Claude, after Zac's "lets build it"; Trade Master moved to Home › Learning).** Built and pushed:
- **The Dashboard's DEC-0153 cards:**
  - Today and **Your Week** tabs;
  - **weather**: Open-Meteo; you name your town once on the card or by voice ("my town is ..."), `core/weather.py`;
  - **the mission in play** with its next objective;
  - **Agent Activity**: her changes, what she held back, what she made, and for the owner the Council and the dev log (`core/agent_activity.py`).
- **Businesses**:
  - `businesses.html`: a card per business from Money's entities and their tagged money;
  - `biz.html?id=`: each business's own dashboard with its Orders & Quotes section;
  - orders and quotes carry their business.
- **Upkeep as scheduled missions** (`core/upkeep_missions.py`): one mission per due upkeep this week, attached to its asset, Done either way.

Two things found on the way:
- an accepted quote never kept its order (fixed, K-0222);
- a test of mine wrote ten test missions into the PC's real `data/missions.json`. I removed them the same minute by their `upkeep:` keys; nothing else under `data/` changed (K-0224).

**Next:**
- Health's meals widget.
- The Muse handoff (the destinations' pictures, the world portals' art).
- Zac's look at Toolbox, Trade Master, the Lab and Field Kit (WAITING_ON 0j).
- Tagging existing orders and quotes to their business (Businesses shows a link while any aren't).

**New 2026-11-11, later (Claude).** Zac approved the architecture and answered its questions (DEC-0153 holds his answers). **Built and pushed:**
- the eight destinations and their subdashboards in `core/web_areas.py`, each item with one owner, enforced by a test;
- hubs, the sidebar, the Apps page and the phone's bottom bar;
- MIA opening on the Dashboard;
- voice ("open the homestead");
- the glasses' three screens (orb, menu, Nexus);
- the Nexus as Living Worlds (a portal per story, opened from Living Worlds in Recreation);
- Portal Pictures on stories;
- the camera app shown as Cameras.

K-0218, K-0219.

**Next, in order:**
1. **The Dashboard** (step 3):
   - a **Your Week** tab: what's due this week, from the same due items as Today;
   - **Agent Activity**: her own changes, screens she made, messages she held back, plus the Council and the Development board's latest;
   - **weather** online (Zac said yes; Open-Meteo, no account; the place from the region setting; the life state's `weather` stops being PLANNED);
   - the active mission by name with its next objective.
2. **Upkeep as scheduled missions** (his decision). Home upkeep and asset maintenance become scheduled missions, each attached to its property or asset (`Mission.project_id`'s pattern, a ref through `core/links.py`), shown in the Calendar and on Your Week. Read `core/maintenance_manager.py` and `core/missions` first: a maintenance task already has a schedule, so the likely shape is the task stays the record and its due occurrence becomes a mission, never a second copy. Plan it before building; it touches stores.
3. **Businesses** (his decision):
   - the Businesses subdashboard with a quick view per `BusinessEntity` (income and expenses from tagged transactions);
   - a dashboard per business;
   - orders and quotes per business (`core/business_book.py` gains a business field).
4. Health's meals widget.
5. A handoff to Muse for the destinations' pictures and the world portals' art.

**New 2026-11-11 (Claude, engine session on the PC).** Zac decided MIA's navigation: eight destinations (Dashboard, Home, Garage, Finances, Health + Fitness, AI Tools, Missions, Settings) with subdashboards, one owner per feature, and the Nexus only for Living Worlds; the glasses get three screens (orb, menu, Nexus). DEC-0153, his spec `docs/specs/NAVIGATION.md`. Stages 1 to 3 are written as `docs/NAVIGATION_ARCHITECTURE.md`: the audit, the hierarchy, every app id and page to one owner, the hard cases, and a seven-step migration that keeps every id, route and store (`core/web_areas.py` gains `parent` and `shortcuts`, old area ids alias to the new ones). **Next:** nothing moves until Zac reviews it and answers its section 4; then step 1 (registry, hubs, sidebar, the single-owner test). Muse will need a handoff for the destinations' pictures and the world portals.

**New 2026-11-10, night (Claude, engine session on the PC: Zac's four messages on conversation, music and two specs, and his note that MIA should feel like one intelligence, not a collection).** All pushed. **Built:** a window no longer flashes open and shut on the PC (MIA's own daily documentation check ran git with a window; `tests/test_no_flashing_windows.py` guards every program she starts; K-0207). The Browser page explains how to teach her a task. Good News Radio is a station on its page (play, read the stories, follow one). **How she talks** (`docs/specs/CONVERSATION.md` is Zac's spec, `docs/CONVERSATION_REVIEW.md` the findings): asked about herself she answers from her own records (`core/self_knowledge.py`: the app registry, decisions, commits, her files), not from whichever help page shared a word; a chat can be copied, exported and summarised. **Music** keeps playing from page to page and with the Music app closed (`web/player.js`, one player for every page: MIA plays in the desktop window, the phone's player in the phone app, the page in a plain browser; a small bar on every page; K-0215 to K-0217). **Written for Zac, nothing built:** `docs/CONVERSATION_MODE_PLAN.md` (the phone-call mode his spec `docs/specs/CONVERSATION_MODE.md` asks for: what the voice code does now, what carries over, six stages, five decisions) and `docs/ORGANIZATION_REVIEW.md` (every app measured; sixteen portals proposed as eight rooms, one page that is MIA, the machine under Settings; seven decisions, two of which reverse DEC-0129 and DEC-0130). **Saved to build later:** `docs/specs/SELF_ORGANIZATION.md` (she tends her own organization and dashboards; extend `core/web_areas.py` and Made By MIA, no second registry). **Next, in order:** (1) whatever Zac decides on the two documents; if he approves conversation mode, stage 0 is measuring ten spoken turns on the PC with the real model. (2) The conversation review's five proposals (its section 8). (3) The four screens that are mostly displays for voice-only actions: Money, Garage, Memories, People. **Not tried by hand** (Zac's list in WAITING_ON): music across pages on the PC and the phone, the chat's Summary with the real model, Save to Files, the glasses' answer about herself. **Don't forget:** `core/llm_manager.py` and the model-check files were left alone on purpose; conversation mode needs a streamed call there and that waits for Zac's yes.

**New 2026-11-10, evening (Claude: the roadmap's tier 2 and 3, on Zac's "please continue").** Pushed, CI green: (2.3) the server lets go of its lock while the model thinks (`core/store_lock.py`: a StoreLock that knows its holder, `released()` around each model call in `LLMManager._ask`, a per-conversation lock so one conversation's turns stay in order); (2.4) that lock lives on `AppContext` (`context.store_lock`), the desktop's ten timers run their ticks under it or skip (never wait), and `core/instance_lock.py` lets one MIA run per data folder (a second says so and quits); (2.7) `web/shell.js` redraws once more for a change that arrives mid-redraw and holds a live redraw while the person types; (2.8) `tools/page_check.py` opens every page in headless Edge in CI, and `tests/test_turn_harness.py` runs turns through the real engine with a scripted model; (2.9) the phone's libraries are pinned and a `phone-libraries` CI job runs the server's tests on them (Python 3.13, FastAPI 0.99.1, pure-Python pydantic 1); (3.4) an exception that ends a thread is logged; (3.5) pages show loading, offline and failed states with the existing styles. **Left on purpose** (reasons in the audit's roadmap): the sync tie-break, streaming replies, route-shape tests. **Waiting on Zac:** 1.1, 2.1 (measuring a larger model runs over his records), 2.5 (a quiet window), 2.6, 2.10, 2.11, 3.7. Not yet: the Qt screens' own edits don't take the store lock; the glasses' guitar check can't run on the phone (no numpy). A session's suite run while MIA itself is running on this PC sees the guard fire on her own writes (activity, browser profile, config): that's the app, not a test.

**New 2026-11-10, later (Claude, engine session on the PC: tier 1 of the audit's roadmap, on Zac's goal "work towards fixing these issues").** Done and pushed: (1.2) the file writer keeps `.<name>.prev` before a large shrink and retries a busy replace; (1.3) a backup every night after 2 a.m. (`core/auto_backup.py`, 7 nights + 4 weeklies, hand-made ones never removed) and a restore from Settings that is checked now and applied at the next start (`backup_manager.schedule_restore` / `apply_pending_restore`); (1.4) only tools offered this turn run, `check_off_grocery_item` counts as a change, a change asked for right after web text or the inbox is said back instead of run, and Talk's `?ask=` sends only from MIA's own pages; (1.5) linked phones are listed and unlinked on Sign-ins and Security, and sign out everywhere or a password change unlinks them; (1.6) sync re-reads a file under the lock after the computer answers. (1.7) The suite's run is clean on this PC, and in a fresh checkout the guard found the greenhouse tests running ssh-keygen into the real `data/.keys` and a `maintenance_documents/` folder at the top; fixed, and CI now names failed tests (and the guard's finding) as annotations on the run's page, since its log needs a sign-in. **The Windows CI is green again** (`a1c334ba`, the first since 2026-11-07). **For every session:** regenerate `docs/ATLAS.md` and `work/doc_baseline.json` from a clean clone of your commit (K-0202), because on this PC other sessions' uncommitted files get counted. **Left:** 1.1 is Zac's (public or private); 1.6's tie-break rule; 3.7's small hardening items; tier 2 onward waits for Zac's approval (architecture).

**New 2026-11-10 (Claude, engine session on the PC: the system-wide audit Zac asked for). Nothing in the repository was changed.** Eight investigations plus an independent reviewer, every finding re-checked in the code. The audit, a five-tier roadmap and the security detail are on Zac's PC in `audit/` (kept out of git by `.git/info/exclude`, so a cloud session will not see them), **waiting on Zac: no roadmap item starts without his approval, and no major architectural change either.** What any session should know now: (1) this repository is public, though `CLAUDE.md` says private, so never commit a description of a weak point, and there is no auto-push hook (push after each commit); (2) the suite's 6,178 tests pass but the run is not clean: `tests/conftest.py`'s guard reports writes into the real `data/` (from `tests/test_glasses.py`'s every-panel test, which runs a real inspection, and `tests/test_at_rest.py`, which leaves `MagicMock/` folders); (3) the Windows CI's test step has failed on every run since 2026-11-07 (first red `7f6ba40e`), cause not yet read from its log. The first roadmap steps, once approved, are small: guards in the one file writer, a nightly backup, and a clean test run.

**New 2026-11-09 (design session, unattended, Zac's /goal "every screen of MIA built out, glasses, PC and phone"):**
the screens audit found these missing and built them, each with its actions, tests, demo data and a glasses panel
where it fits, all pushed: **Trade Master** (`web/trades.html` in Home, `core/web_trades.py`; glasses Workshop → The
Job moves it along, `trade.*` in GLASSES_KINDS), **How Your Good Runs Go** (DEC-0148, on the Operating Journal;
glasses Good Runs), **Waiting for the Internet** (the online reminders, on Notifications; `online.remind`,
`online.forget`), **Tracks** (GPX walks, rides and drives, `web/tracks.html` in Recreation; `track.add`,
`track.delete`; glasses Maps → Tracks), voice for **look it up online**, **what isn't working**, and **past
conversations** (`core/assistant_screen_tools.py`), the Dungeon's **shift differentials and tips**
(`run_loot`, `dungeon.tips`), and Real Estate **selling** (`property.list_sale`, `property.sell`, a Sold section;
a sold property leaves equity), Home's spoken briefing (**Hear It**, `core/web_surfaces.briefing`), and on the
glasses Practice (Classroom: a path's next step and a chord's shape) and Start a Job (Workshop, `trade.start`).
Glasses lines with no mark now split at a word. All 99 pages pass the demo sweep on
desktop and phone. K-0156 to K-0162. **Sensors** (core/sensors.py, the Sensors page): any device on the home network sends readings to the Lab, Power
or the Greenhouse with its own key (shown once, hashed, can only log to its series); DEC-0150's greenhouse node can
use it. The **Character portrait** is a crest MIA paints from your two strongest stats when you press Paint My Crest (never
a person; core/art_studio "crest"). The inbox falls back when the budget lacks `include_uncounted`, and the tool
reference is regenerated. **Passwords autofill** on the phone: MIA is an Android autofill service (`MiaAutofillService.kt`,
`AutofillActivity.kt`, `core/password_autofill.py`), checked on every phone build's emulator (registered and taken as
the phone's autofill service, a fitting login listed without its password, a look-alike refused, 423 when locked);
**Zac:** turn it on in Android Settings → Passwords and
autofill → Autofill service → MIA, and try a sign-in. No app is partial in the capability list now. **Sight through the glasses' camera** (the last parity todo): "what am I looking at?" said
through the glasses takes one photo with their own camera (`GlassesCamera.kt`, mwdat-camera 1.0.1) and asks Sight;
builds and passes the emulator check, untried on the real glasses (Settings → Glasses → Let MIA Use the Glasses' Camera).
**Loose ends from a full cloud run
(2026-11-09):** besides the cloud's usual stand-in failures (FastAPI StopIteration, Qt mocks, libzim, astral, PDF
readers), `core/inbox_manager.py` called `budget.all_expenses(include_uncounted=True)`, which this repo's
`BudgetManager` doesn't take (the PC's uncommitted budget work, left alone): the inbox now falls back to
`all_expenses()` when the option isn't there, so the receipt tests pass; and `test_life_events`' and `test_living_worlds`' sealed-store tests pass alone but fail
after some other test in a full run (a data key left behind by an earlier test).

**New 2026-11-08 (engine session's unattended run, 09:42 to evening): what's built, and what's next.** Built, core
only, all pushed: the deep What's Next (DEC-0144, every chain); T-0020 repository inspection plus the weekly docs
audit; T-0021 the shared development history (`core/dev_history.py`, `data/dev/history`, every commit); T-0022
disagreements (`core/disagreements.py`); T-0023 the evolution timeline (`core/dev_evolution.py`); T-0025 the lab's
method traces (checked against a real headless Claude Code run); T-0017's core (`core/online_lookup.py`); the Fix-It
Log sealed at rest (DEC-0126), then the history sealed a line at a time, the fix report and the kept seasons
sealed, `tools.data_key seal --history`; creations, art and the world map in the history (no details); What's
Next never re-suggesting what's on hand, and checking the food rules before a food stand. CURRENT_STATE has the
summary; knowledge K-0139 to K-0153. **For the parity session:**
voice tools for online lookup (`online_lookup.search` / `said`, offer line `OFFER`), "what isn't working?"
(`capabilities.status_summary`). **For the design session:** `/api/dev` `disagreements` and `evolution` (shapes in
section 2's engine claims). **For the next engine session:** `life_events.jsonl` is now sealed a line at a time
(DEC-0126 note): a scan found sealed stores' names copied into the plain history, so it closed a gap in an approved
decision; appends only, never rewritten; lines from before today stay plain (Zac's call in WAITING_ON). Anything
reading the history must go through `at_rest.open_text` (tests too). The fix report is sealed too: read it with
`python -m tools.fix_report`. When the phone gets its Keystore sealing, its sync base copies (`data/.sync/`,
`SyncState.set_base`) hold each synced file's opened content and must be sealed with it. What's Next, still open: a
fresh start in spring gets "build a compost bin" rather than a raised bed (a bed missed in spring costs a season); a
"now or wait a year" bonus was tried and reverted (K-0153: strong enough to fix it, it beat jars ready to sell).
T-0052 (create_app's length) only when no one else is in
`server/app.py`; T-0017 stays open for its voice tool and Zac's SearXNG. **Zac:** start SearXNG (WAITING_ON), the
history's older lines (seal them or not), the homestead push, DEC-0147's choices, the iOS path, restart MIA.

**Built (engine, 2026-11-09 night, uncommitted until Claude can commit: WAITING_ON item 0): Trade Master's whole first list** (49 of 49, DEC-0149): the workshop circuit, the root cellar, the hoop-house and cold-room calculators and plans, and every home-building job from site layout through gutters, plus the furnace diagnosis. A second tier of 20 (everyday jobs and breakdowns: clogged drain, leaky faucet, GFCI that won't reset, frozen pipe...) is written as well (69 of 69). Next depth for Trade Master: a person confirming the drafted jobs, and a third tier when Zac names the ground (outbuildings, well and septic, solar...).

**Built (engine, 2026-11-08 evening): DEC-0150, the aquaponics greenhouse built with MIA and handed to her**
(approved). The homestead merge (DEC-0145) is committed on local master with this work on top; **the push was held
by the session's safety check, so it waits for Zac** (`git push origin master` in C:\Users\zacrh\MIA, or a
permission rule). Then remove the worktree C:\Users\zacrh\MIA-merge-homestead (`git worktree remove`) and the
`homestead-merge` branch. Built: the setup sequence (`core/greenhouse_setup.py`: "let's set up the greenhouse", "what's next?" across
build, PlatformIO, flash, controls, Pi, card, push, start, take-over, commission), the three aquaponics jobs,
`homestead/viewer/serve_exports.py`,
`core/greenhouse_link.py`, `core/greenhouse_provision.py`, the `greenhouse.reporting` loop. Next: the SMTP secret
pushed from the vault, the live link (DEC-0150 answer 3c), and for the design session a Greenhouse screen (monitors,
alerts, "take over", the flash and push steps). Zac also
asked for the Trade Master walkthrough screen (2026-11-08, "let's build those"): **for the design session**, as
noted below; the six starter diagnoses are built.

**Built by the engine session (2026-11-08 evening), core only: DEC-0149 Trade Master (approved).** Next on
`core/trades.WANTED` (the `trades.depth` loop opens a task for it): `workshop_circuit` (the workshop's wiring, a
permit and the electrical stop rule), then `root_cellar`, the greenhouse and cold-room calculators in
`core/build_calcs.py`, then all of home building in order. Every job must pass `trades.problems()`. For the design
session: the Trade Master screen is **built** (claude, design, 2026-11-09): `web/trades.html` in Home (`core/web_trades.py`,
`/api/trades`): the library by trade, a job or diagnosis opened whole with Start It and Make It a Mission, and the
walkthrough (the step large, why, watch for, the hold, the phases, Checked / Next Step / Back / Stop, Yes / No for a
diagnosis); on the glasses, the Workshop card's "The Job" panel moves it along (`trade.*` in `GLASSES_KINDS`). For the
parity session: voice is code-done for the walkthrough itself; a model tool to start one by a vaguer phrase is open.
`core/trades.py` (jobs as sourced data, stop rules in code, the quality standard), `core/job_session.py` (step by step,
hold points), a job as a mission, diagnosis sessions, the Carpentry apprentice program, a specialist per trade, the
`trades.depth` loop, and the first builds: greenhouse, coop, workshop, cold storage. Screens are the design
session's; voice tools beyond the session's own phrases are the parity session's.

**Built by the engine session (2026-11-08 evening), core only: DEC-0148 Natural Momentum (approved).** For the
design session: **built** (claude, design, 2026-11-09): How Your Good Runs Go on the Operating Journal
(`core/momentum.picture`, the counts, or how many runs of the three she waits for; "you're on a run" while in flow),
and Good Runs on the glasses' Operating Journal card. Never a score. For the parity session: "I did X" is code-done already
(`core/did_it.py`), so no tool is needed for it; the gate topic is `momentum`.
`core/did_it.py` ("I did X": recorded, counted toward a routine, offered toward a task or mission objective or as a
new routine), `core/momentum.py` (windows, chains, flow, one easy start, tomorrow's prep), the gate's flow guard.
Screens stay the design session's, voice routing beyond these code-done phrases the parity session's.

**⏸ New 2026-11-08 (night): homestead merged into MIA, waiting on Zac's push OK (DEC-0145).** `mia-homestead` is
subtree-merged as `homestead/` with all 94 commits, byte-identical to GitHub, on branch `homestead-merge` in the
worktree `C:\Users\zacrh\MIA-merge-homestead` (+ `pytest.ini`, `testpaths = tests`, so the two `core` packages never
collide; CLAUDE.md section). The safety check held back pushing another repo's history onto master without Zac's
explicit yes. On his yes: `git merge homestead-merge`, push, remove the worktree, then update
`core/homestead_manager.py`'s docstring (still names the sibling repo) and regenerate the atlas. Its scenarios: 242 of
245 on Windows (the 3 are rsync).

**New 2026-11-08 (night): the Development Intelligence Engine, Phase 1 (DEC-0144, approved).** `core/development_engine.py`:
a development profile from real state, compounding-value scoring, `next_step`; homestead catalog; the
Zero-to-Something benchmark is `tests/test_development_engine.py`. Next: "what should I do next on the homestead?"
as a tool and a screen control, then Phase 2 (development edges on `links.py`, real homestead state once merged).

**New 2026-11-08 (night): connections (DEC-0146).** "The magic is in the connections": `core/connections.py` ties a
remark to an open project, goal, mission or set-aside idea at least a week old (through the link graph, or a shared
word), holds it 2h, raises it once in the everyday conversation if it fits; loops `connections.landed` and
`connections.unlinked` (kind pairs her graph doesn't connect yet, opens a task). Next: research before raising one,
and a "don't bring that up" tool + screen control.

**New 2026-11-08 (night): she knows her specialties.** `capabilities.specialty_list()` + the `get_specialties` tool
("what are you trained for?"): aquaponics greenhouse scientist and manager (grow lab, and MIA Homestead once merged),
her specialists, Night School and its aim, teacher, builder, homestead planner, experimenter, game master, model
maker, browser, painter, each read from its module, left out if missing.

**New 2026-11-08 (overnight, design session, Zac asleep): screens for everything decided.** Built, each with its
actions, voice tools, demo data and tests: **My Directions** (web/directions.html, DEC-0141/0143: directions, today's
seed, one thing within reach), **How MIA Answers** and Talk's **"this one or this one?"** (web/answers.html,
core/answer_compare.py, DEC-0138: the model rephrases her own reply, code checks no number changed; at most once a day,
never private), **Living Worlds Phase 1** (web/worlds.html, DEC-0134: now a personal store; play waits on Phase 2),
**About MIA** (web/about.html, DEC-0142), **Connections** with "don't bring that up" (web/connections.html, DEC-0146),
**Trail Maps** (web/trails.html) and the chat page's **History** (past conversations: read, pick back up, delete),
the Theme Studio's **Mix Two**, **sound sets** and the **glasses taking the theme accent** (DEC-0136), the
Greenhouse's **What's Next** in the canvas look (DEC-0144), the flat Nexus showing Muse's portal pictures, the room
lowering its resolution when slow (NEXUS_PLAN M4), the chosen portal's rim held back off its picture (H-0099), two
stale tests fixed (Good News freshness by the episode's day; Talk's mic test), and 65 test helpers documented.
Every page passed the demo-mode error sweep (95 pages). K-0120 to K-0126. Later the same night: every other
area became a **room of its apps** in the Spatial look (Nexus M5's first pass, core/web_environments.room), **compound
maintenance triggers** on the task form (DEC-0131), and the canvas's Built page gained **Built: New Overnight** (ten
phone shots of tonight's screens, above New Tonight). Still later (2026-11-08 morning, Zac asleep): **Portal Pictures**
(web/portals.html, core/portal_pictures.py, DEC-0140: your own painting in any area's Nexus portal, "paint a misty
forest for the Plants portal", `portal.picture`, `set_portal_picture`; the Nexus card's "Change its picture"),
**playing Living Worlds** (DEC-0134 Phase 2: The Story So Far and "What do you do?" on web/worlds.html, `world.turn`,
`play_world_turn`, the story from the engine's `turns_in`), **Connections' "What She Found First"** (the engine's
research, on the page and by voice), and every remaining test helper documented except the budget and Plaid files
(waiting on Zac's Plaid work). K-0137, K-0138. All 96 pages pass the demo sweep on desktop and phone, none wider than
the phone. Evening (Zac back, "build out the glasses screens"): **every app has a glasses card** but Passwords and Look
(core/glasses_cards.py; DEC-0125 note), plus What's Next, Your Campaign, My Directions and Connections on existing
cards; demo data in docs/schema/glasses*.example.json regenerated from each screen's own demo. Afternoon (Zac still away), screens for each engine piece as it landed: the Greenhouse's **What's Next**
shows "step 1 of N on the way to…", the whole path and the checks behind it, and where the budget came from;
**About MIA** shows how her apps are doing on this device (DEC-0057; Diagnostics' and Settings' stale "no web screen
yet" limits corrected); **Diagnostics** shows her own repository's findings (T-0020); the **development board** shows
open disagreements (T-0022, "your call" in amber) and her evolution timeline (T-0023); **Look It Up Online**
(web/lookup.html, DEC-0053/T-0017; no "Say:" line until the parity session's voice tool exists). K-0148.

**New 2026-11-08 (latest): capability reminders — "did you know you could go do X right now?" (DEC-0143).** Zac asked
for MIA to remind him, now and then, of what he's already capable of doing right now — a subtle, affirming redirect
that meets him where he is and gets him on track, never a new task or a value to live up to. `core/capability_reminders.py`
wraps a real, right-now ability in a warm, low-pressure frame; the daily check (`_check_capability_reminder`) gathers
the ability from live state — a learning path he's a step from advancing (`core/paths.py`), a project he started and
parked (`core/project_manager.py`). Empty in, empty out (never fires without a true thing behind it); paced every few
days through the gate (topic "capability", auto-covered by `checks.dismissed`). Tested (`tests/test_capability_reminders.py`,
5). Sample: *"Did you know you could put some time into Guitar right now? You're on stage 2, Chords — the next step is
ready when you are."* Both this and the whimsy seeds are logged under **DEC-0143**. More sources to add later as his
life fills in (a skill with the tools owned, a buildable project with materials on the shelf, an asset enabling a
trip). It leans on `paths`/`projects` being populated, so it'll feel richer once he fills MIA.

**New 2026-11-08 (late evening): whimsy seeds — MIA inspires the slow, made life.** Zac asked (twice, warmly) for MIA
to inspire the whimsy and artsy in his life — slowness, drawing, making, forest creatures, dreaming — alongside his
consumer→producer shift. `core/whimsy.py` turns his standing directions (DEC-0141) into a concrete little **seed** he
can act on today, composed from real facts (the season, what's on the workshop shelf via `core/material_manager.py`,
his directions in his own words) — never improvised, nothing personal hard-coded. The direction nudge
(`core/application.py._check_direction_nudge`) now prefers a seed over the plain canned line, still paced by the
communication gate. Tested (`tests/test_whimsy.py`, 6). Sample autumn seeds read like: *"Ten quiet minutes with a
pencil — sketch the falling leaves out the window, no plan, just the line."* / *"You've got walnut scrap on the shelf
— what little thing wants to be made from it this week?"* It only fires for directions he actually set. Extends
DEC-0141; no new decision needed. **Also closed this session:** the loop-coverage + generated-catalog debt from the
self-knowledge/Living-Worlds/directions builds (LOOPS.md, EVENTS.md, ATLAS.md, doc_baseline.json, loop_coverage.json
all current; `check:system_map`, `store:direction`, `store:response_style` decided). **Note:** two tests fail on
master that are the design session's, not core — `test_good_news` and `test_web_home_voice` (both expect strings in
`web/shell.js` / good-news the web frame hasn't got yet). Left for that session.


**⏸ RESUME HERE (2026-11-08, saved mid-thread): MIA's device fabric.** The live thread when Zac paused was his wish
for MIA to recognize, talk to, secure, and install herself onto his technology. Written up as **DEC-0128**
(`docs/DEVICE_FABRIC_PROPOSAL.md`), awaiting his approval (WAITING_ON → "MIA across your technology"). Key reframe:
interop comes from protocols + credentials he holds, **not exploits** (the Echo proved it). On approval, the
read-only defensive half (network discovery → identify + CVEs → home-network audit → a Field Kit screen) can start
with no further decision; the offensive/active-testing half is gated to his own authorized devices (browser-commit
model). Also offered and not yet built: **panel mode** — a full-screen kiosk view of the web UI (clock, due items,
Talk) for a wall display, the Pi, or a cheap tablet. Everything from this session (security steps 2/5/6/8, Your Data,
the Echo verdict) is committed and pushed.

**New 2026-11-08: MIA's floating desktop orb (Zac's ask).** `gui/orb_presence.py` — a frameless, transparent,
always-on-top window that reuses the existing `PresenceWidget` orb (no new look invented), floating centred with a
gentle bob; drag to move, click (or Enter) wakes the main window. Opt-in boot via **`gui.boot_orb`** (default off):
when on, the PC opens on just the orb and rings, no window/border. Wired in `core/application.py._show_main_window`
(guarded, kiosk-exempt), tested (`tests/test_orb_presence.py`). This is the *desktop* orb (Qt); it's distinct from
the design session's *web* Nexus orb (DEC-0130) — I reused their `PresenceWidget` visual, didn't make a new one. To
turn it on: set `gui.boot_orb` true in config and restart MIA.

*Earlier: 2026-11-07 (afternoon)*

**New 2026-11-07 (latest): Start Here, a grouped sidebar, the live browser, and the audit.** Start Here
(web/start.html, core/web_guide.py: a test keeps its phrases routed to tools); the sidebar grouped by life area;
her browser lives inside MIA (hidden Edge, live frames on the Browser page, the person clicks and types on the picture,
teaching records it; `browser.own_window` for the old window). The audit (Claude Doc
https://claude.ai/artifact/56xyaTxEQThT1vrYh484Ay) proposed seven areas; **superseded by DEC-0129** (Zac, 2026-11-08):
the Dashboard and fifteen areas with hub screens, built in core/web_areas.py. Real use so far
is light (33 messages, most apps never opened): the organization is the priority.

**New 2026-11-07 (late night): the desktop opens on the web (DEC-0124); only Zac's words go out of the browser
(DEC-0122); taught procedures proposed (DEC-0123).** The window's web mode (`gui/main_window.py` set_web_mode,
`gui.web_first`): web front end edge to edge, classic Qt screens by Ctrl+Shift+C or for PC-only apps (the web Apps
page's "Open on this PC", a `/desktop-open/<id>` link the web view catches). Checked off-screen with the real
modules; not yet seen on Zac's screen. Phone app 145 installed on his phone by adb (built locally with
GITHUB_RUN_NUMBER=145, one above CI's 144).

**New 2026-11-07 (night): the Browser page and HTML e-receipts.** `web/browser.html` (core/web_browser.py): what her
browser is on, held steps with screenshots (Go ahead / Cancel on the step's own proposal), taught tasks with Do it /
Forget (`browser.run_task`, `browser.forget_task`). Emailed HTML receipts now keep each item on its own line
(core/document_text.py), so their pantry and materials effects work.

**New 2026-11-07 (night): the phone keeps your place.** The app is "MIA" with no title bar (theme NoActionBar); it
reopens the last page (MainActivity.remember / lastPlace, SharedPreferences, never the token), and every page keeps
its scroll, an open Talk and its draft for 12 hours (web/shell.js keepPlace / backToPlace, localStorage). Checked in
Edge with Playwright; not yet on the real phone.

**New 2026-11-07 (night): receipts that do things (DEC-0120), filed on their own with exact Undo (DEC-0121).** The inbox's email intake reads Zac's everyday
mailbox read-only, taking only receipts and orders (`core/inbox_mail.fetch_receipts`); a receipt proposes what it
means (`core/receipt_effects.py`: pantry and grocery list, a service done on the vehicle, workshop materials), done on
filing. Next: Zac's first real receipts (store formats will need tuning), the web Inbox's email setup (desktop only
today), and order emails from online stores (Amazon lines rarely parse as receipt lines).

**New 2026-11-07 (late): more projects, the design brief, MIA for Zac alone (DEC-0119).** Calculators for a chicken
coop and run, garage shelving, a bookshelf, a lean-to, a compost bin, a cold frame, a picnic table, a firewood rack
and deck stairs, each a built-in plan with steps, and `cut_list` for any project of his own parts (boards and 4x8
sheets). The Claude Design brief, "MIA: Screens and Flows for Claude Design", is a Claude Doc
(https://claude.ai/artifact/3R3ZjAWg4JzV1yE6dXK515): every screen, the frame, flows, states, round-one order.
DEC-0119: MIA is for Zac alone, never children; whether to remove the old child-account code is his call (WAITING_ON).

**New 2026-11-07 (evening): humor and plans (DEC-0118).** Humor: `core.personality.humor_for` (light turns, by
chance, a random flavor) and each person's level by chat (`set_humor`). Plans: the Library's plans shelf
(`core/plan_library.py`, tools in `core/assistant_plan_actions.py`, the Knowledge page's Plans section), material and
cut lists worked out in `core/build_calcs.py`. Next for it: more calculators as Zac names them (chicken coop, lean-to,
shelving, stairs), reading the text of dropped-in plan PDFs (OCR is in `core/ocr.py`), and a size form on the web.

**New 2026-11-07: MIA's browser (DEC-0117, `docs/BROWSER.md`).** Edge through Playwright in her own profile per
person; every step is sorted in code (`core/browser_safety.py`); commits wait as `browser.commit` for the person's
OK (screen or a coded yes); secrets never typed; tasks taught by showing (`core/browser_routines.py`), learned after
two clean runs (`browser.runs` loop). Tests: `tests/test_browser.py` (a pretend Edge); smoke-tested on real Edge.
Next for it: Zac's first real try (WAITING_ON), a web screen listing taught tasks and their runs, and a routing
corpus check that "open the website" reaches `browse`.

**Canvas build (DEC-0113 approved 2026-11-07; the design canvas "MIA Core Screens" is the reference, H-0092).**
Build order and where it stands (tick as each lands; screenshots in demo mode: serve a folder with `web/` and
`schema/` -> `docs/schema/` and open `/web/<page>?demo`):
- [x] Shared pieces: `web/ui.css` (orb states, finding, kind tags, status strip, focus surface, big action, states,
      What I used), app accents in `web/tokens.css` (`--atmo` from `<body data-app>`: Workout, Kitchen, Workshop).
- [x] Home: date, greeting, status strip, MIA Noticed (core/findings.py), focus rows with their kind, Upcoming beside
      it, MIA's column on wide screens. Engine: `dashboard()` gained `strip`, `finding`, each row's `kind`/`tone`.
- [x] Talk: her orb and state in the header (Ready, Listening, Thinking, Speaking, Can't Reach), What I used.
- [x] Sidebar: Home, Apps, Pinned (favorites), life areas folded (`shell()` gained `favorites`, `groups`, each app's
      `group`).
- [x] Workout: Today leads with one big Start; a live session takes the whole screen as Active (count large, how
      it was counted), Rest (draining ring) and Done (planned → done); tuck it away and a bar brings it back. Engine:
      `training_session.view()` gained each count's `how`, `last_counted`, `weight`, `rest_total`. "+30 s" on rest is done
      (`training.rest_more`: the button, "thirty more seconds" by voice, the glasses' panel). Progress has Week by Week
      bars (workouts and volume a week, `core/web_screens.weekly_training`).
- [x] Kitchen: Today leads with the next meal's Start Cooking; the recipe page has Start Cooking; cook mode
      (`web/cook.js`) takes the screen: one step large, what it uses, the step's own timer offered, named timers that
      keep running, Back / Next Step / I Made This. Engine: `core/cooking_session.py` (a personal store, `cooking`),
      `core/cooking_actions.py` (`cooking.start/next/back/go_to/timer/timer_cancel/made/stop`; made = `meal.cook`),
      `cooking` on the Kitchen and recipe reads. Cook mode by voice is done (`core/assistant_cooking_actions.py`:
      cook_start / cook_step / cook_timer / cook_finish, DEC-0125). Servings scaling is done (a − N + stepper; core scales
      each amount to kitchen fractions: `web_screens.scale_factor`, `units.kitchen_amount`). The glasses have a Cooking Now panel (`core/glasses._kitchen_cooking`: the step
      large, timers, Next / Back / the step's timer / Stop timer in one press, I Made This with a confirm).
- [~] Every other app: the shared frame now matches the canvas on every page (`web/ui.css`, "every app's frame"):
      status strips with the label above, a white value and an index bar; "needs you" amber instead of red fills
      (attention panels, overdue chips and rows; red stays for real errors); tabs as a rail lit from below. Checked
      in demo mode on 60 pages (no new script errors; presence.html's old error is the page to retire).
      Done per app: Missions (ready-to-complete focus card, next objective, XP, source), Freedom (each figure tagged
      Fact/Calculation/Missing by `core.freedom.figure_kind`), Skills (capability status and next honest step first),
      Money (net worth with "+$X this month" and its six-month line: `core/net_worth_history.py` keeps one point a
      day, noted when Money is read, so the line starts the day it ships and grows with use), Garage and the asset
      page (machine cards with meter and plain due words; Spent this year, condition, one Needs You card with a big
      Done, what it cost lately: `core/web_equipment.due_words`, `meter_reading`, `_upkeep_this_year`), the Dungeon
      (today's run card with gold projected loot and a big Run Cleared, the overtime boss card, the week's runs meter), Compliance (one panel per group, each obligation
      a row with the one step `core/web_compliance.next_step` says comes next), Insurance (You Have, then
      quotes side by side each with `core/insurance.verdict`'s sentence, and a big Draft A Quote Request), Real Estate (the property card: its word from `core/web_screens.property_badge`,
      Rent Due amber; Rent / Cash Flow / Equity in one row), Workshop (Builds first: the bench card with Budget / Spent /
      Hours and the next step, Sell First, Best Earner per hour, a big Start A Build), Orders (the stage rail New / Building / Ready / Delivered
      with the step `core/web_business.order_stage` says moves it on; owed amber, paid green), Inbox (each waiting item's "Goes to" line from `core/web_inbox.goes_to`),
      Calendar (one page: Due Today, Past Due, Due Soon as short lines, the month beside them on PC), Journal (Write Entry first, the privacy line, one column of entries with
      date and tags above the title), People (Birthdays first: a card each with gift ideas, then the one person
      `core/web_more.catch_up` says to catch up with), Classroom (the course to continue from
      `core/classroom_manager.continue_course`, lessons to tick with their XP, subjects as rows that open), Guitar and any learning path (`core/paths.path_card`: stage rail, the week, Work On Next
      with homework, every check of the stage with who verifies it), Memory Vault ("N of M safe at home" per month from
      `core/memory_vault.vault_page`, a green or amber dot on each photo), Operating Journal (a card per line with its meter from
      `core/operating_journal.line_score`), Play (six weeks of play minutes as bars, the latest games with
      `core/recreation.effort_word`, a big Log a Game), Observations (a card each: Needs You or Noticed, the
      apps it drew on, Open in <app>, from `core/observations_web.card`), Expeditions (the next one as one card:
      heads-up from `core/web_more._trip_heads_up`, packing to tick, Start Trip; the rest as rows),
      Maps (the route card under the map: from the first
      waypoint to the one picked, distance, bearing, sunrise and sunset; no climb until MIA has elevation). The map now fills the page as on the canvas: its name and kind float at the
      top, zoom / waypoints / keep-offline as buttons on the right, the route card along the bottom (vector areas: zoom
      and take-off buttons).
      Navigation (a compass with the needle on the bearing, waypoints with their grid, sun and moon tiles).
      World Map (km² cleared as the headline, the next achievement from `core/world_map.next_rank`, a big I'm Here).
      Knowledge (Search / Packs / Plans Shelf tabs; result cards with a snippet from
      `ReferenceLibraryManager.search_titles`; its test needs libzim, so run it on the PC).
      Music (song rows you tap to play, the one playing in cyan; a Now Playing bar held at the bottom).
      Files (the path, Upload, one list with line icons and a meta line, ⋯ for Rename and Delete).
      Passwords (one line per login; Show opens one card at the top with a countdown, Copy and Hide; ⋯ for the rest).
      News ("Three stories today", a card per story tagged by how it's known: `core/good_news.KNOWN_TAGS`).
      Look (the photo shown but not kept, the questions as chips, the answer with how she knows it, Take a Photo).
      Settings (a label over one card per group; each setting a row with its note and a switch; the demo now has
      `docs/schema/settings.example.json`).
      Profile (initial, name and email; About You rows that open their editors; Security; Sign Out; no household per
      DEC-0119; the demo now has `docs/schema/profile.example.json`).
      Fix-It (a big Report a Problem, Open · Worst First cards with ×N and the latest thing said, learned phrasings).
      Diagnostics (Passed / Look At / Unread tiles, a dotted row per check-up, Run Again).
      Chickens (Log Today's Eggs first: four big one-tap counts; This Week / Lay Rate / Feed per Dozen; two weeks of eggs
      with today lit; Cartons on Hand with Carton Them; feed, birds and the log below).
      Greenhouse (a Today tab first: Needs You with upkeep due and readings out of range, then each planting with
      its stage meter from `core/web_grow.growth_stage`, which goes by days planted and harvests, never a guessed date).
      Character (the portrait card with level, prestige and the XP meter; Stats as the six attributes with meters;
      Collection by rarity; Top Skills; buffs, the Chronicle and the rest below).
      Reward Shop (Earned / Spent / Left tiles; Ready to Buy with Buy; Saving Toward with a meter and credits to go;
      Edit and Delete under ⋯).
      Kept (a label per kind, a card per note with when, Done and Forget).
      Memories (On This Day card; a card per trip with Time / Distance / Pace, a journal line, places and photos).
      Security (a two-column wall of camera pictures, each with its state dot and name on the picture).
      Sunday Check-in (the week in a sentence, Runs / Loot / Quests, MIA Noticed, the week ahead a line a day,
      Debrief Done; the full week folds below).
      The Chronicle (the newest chapter as prose with its highlights as tags; Earlier Chapters to open).
      Apps (find always at hand, favorites as tiles labelled as your glasses cards too, then every app by life area
      as a list with its star; Manage stays one tap away).
      Sign In (her breathing orb, the wordmark, labelled boxes, one bright Sign In; recovery is on the PC).
      Recent Changes (new, from Settings: what MIA can put back with Undo as `undo.last`, and the fortnight's history).
      Notifications (new, from Settings: newest first, why MIA sent each one she sent on her own, Mark All Read,
      Dismiss; and by voice).
      Also: Diagnostics shows This PC (the hardware list) and Recent Problems from MIA's log ("any errors in your
      log?" by voice); Navigation can change a waypoint (`waypoint.edit`, change_waypoint); Power's History › opens a
      meter's chart in the Lab.
      Household (Done Today with its meter, a card per routine with its streak in words and Did It, paused ones
      apart; Add a Routine / Pause / Resume as `routine.add/pause/resume`, and by voice).
      Power has its web page (`core/web_power.py`, `/api/power`, `web/power.html`; energy sources and the battery),
      and readings can be logged by voice too (`log_energy_reading`, through `energy.reading`).
      Toolbox (`core/web_toolbox.py`: Ohm's law from any two, the unit converter, board feet, concrete volume,
      answered by core as you type at `/api/toolbox/calc`; alarms set / on-off / deleted as `alarm.*`; a stopwatch on
      the page. The math moved out of the Qt calculators into `core/toolbox_calcs.py` and `core/unit_conversion.py`).
      The Lab (`core/web_lab.py`: series chips, the chosen series' chart placed by core, latest/low/high/average/
      change, readings with Delete, Add a Reading as `lab_reading.*`; Power's and Garage's series read only).
      Field Kit (`core/web_field_kit.py`: Devices, Network (hash kind, subnet) and Scripts tabs, read only; eject,
      run and port scan stay on the PC). Voice gained calculate_board_feet, calculate_concrete, switch_alarm and
      delete_lab_reading. Every app now has a web page except Diagnostics (an owner page) and Settings.
      Later the same night (parity gaps closed, each with its tool and screen control, DEC-0125): Classroom lesson
      notes (`lesson.notes`; get_lesson_notes), Money's business tags (`expense.business`: each charge's business,
      "Which business?" for bank charges waiting, MIA's guess in amber), a trip's route and checkpoints
      (`core/trip_route.py`: stops from saved waypoints, Arrived, legs with distance, time and pace, out and back
      allowed; add_route_stop, log_arrival, get_trip_route; the glasses' On The Trail panel), the glance (the
      glasses' app tiles) gained net worth and Observations and Inbox tiles, a plan's page in Knowledge (your size, what to buy, `plan.keep` /
      `plan.project` / `plan.delete`; forget_plan), and the Toolbox's inventory (`inventory.*`). The canvas has a
      **Built** page: full-length screenshots of every built screen, row by row like the Phone page (retake them
      with the demo server and `builtshots.js`-style Playwright full-page shots when screens change).
      Still later: two new pages, **My Why** (`web/why.html`, from Profile: the why chain with reasons and facts,
      `why.link/unlink/achieve`) and **Projects** (`web/projects.html`, from the Workshop: builds with budget, spent,
      reason and tasks, `project.*`, `task.add/reopen/delete`); Classroom textbooks (Look Up inside them, Add a book,
      Make a course, Remove; remove_textbook) and a lesson's skill (`lesson.skill`, set_lesson_skill); Workshop
      listings (`listing.add/remove`; list_product, unlist_product); a receipt's items under its expense
      (get_receipt); a trip's log with its weather from the trip; Memories draws each trip's route map (placed in
      core); the Lab names an upkeep task's sensor readings and the asset page links to the chart; Settings offers
      starter sets (`starter.add`, one Undo). The Built page was retaken with a "New Tonight" row.
      Then: Settings has Backups (owner only, Back Up Now with an optional passphrase: `/api/backups`, never an
      action; get_backup_status) and MIA's Voice (owner only: the voice, AI effect, volume; `/api/settings/voice`;
      list_mia_voices, set_mia_voice); Knowledge can delete a pack (owner, name typed); the glasses gained panels for
      Workshop (Project Tasks, Done), Classroom (Continue, Done), and readouts for Observations, the Lab, Power, the
      Journal and Memories. The Built page's shots predate these Settings sections.
      Later: glasses readouts for Field Kit, Navigation and Maps too (every app with a glasses card has a panel);
      a page can name its own "Say" phrase (`<body data-say>`); the "still using it?" mark on subscriptions
      (DEC-0054, core/subscriptions.py: Still Using on Money's bills, by voice, a quiet finding; T-0018 done); the
      design review went onto the canvas as orange notes (DEVELOPMENT_PLAN step 4). Knowledge ids collided across
      the parallel sessions (seven pairs): renumbered, and tests/test_knowledge_ids.py now catches it.
      Last: Skills' "Show the tree" (drawn prerequisite lines, laid out in core/web_progress.skill_tree); pictures in
      Knowledge articles (`article_images`, `/api/knowledge/picture` serves images only); the Qt Toolbox's last two
      tools on the web: MIA's Idea on Missions (Discovery: Suggest One, Accept, Set Aside) and From the Field on the
      Journal (MIA Lite recordings: Keep It, Leave It Out, Check For New), with voice tools (core/web_proposals.py).
      Then search on the web: Ctrl+K or "/" on every page, or Search in the sidebar and the phone's bar (apps, then
      every kind of record through links.KINDS, core/web_search.py, then the library and Ask MIA). The skills tree
      shrinks to fit a phone and says when it scrolls. The Built page on the canvas has the three newest screens.
      Assets have photos (page and Garage card). **Fixed:** the security change (d795fb4) had overwritten the Grow Lab
      module `web/grow.js` with grow.html's redirect, so every asset page and the Greenhouse's Growing tab broke; the
      module is back and the redirect is `grow-redirect.js`. tests/test_web_scripts.py now catches that kind of overwrite.
      Properties have photos too. Parts per asset (core/asset_parts.py: stated links asset REQUIRES part, out/low
      first, page and voice) and a trend line on each of an asset's reading tiles (web_equipment.trend). Sign Out is
      no longer red (the standard keeps red for errors, overdue and destructive actions; a red Delete is right).
      **Full suite on the PC, 2026-11-08 00:08:** 5541 passed, 8 skipped, 2 failed, both from another session's
      uncommitted work on that PC (core/plaid_manager.py, core/budget_manager.py: transfers kept and marked instead
      of dropped, DEC-0042): the Plaid test still expects them dropped, and docs/ATLAS.md is stale. That session
      updates the test and rebuilds the atlas when it commits. Nothing committed tonight failed.
      **2026-11-08 night, with Zac:** DEC-0129 (areas and hubs: sidebar, Apps page, hub.html, Communications,
      Dashboard life cards, Pets page, Home Upkeep, Look in the chat, Health with sleep/visits/meds/records) and
      DEC-0135 (two looks per person: Spatial or Cards, by device by default; core/display_style.py). DEC-0136 (themes as data, core/themes.py; Theme Studio steps 1-4 built (studio.html: tweak, save, import/export, MIA designs one), still to come in docs/design/EXPERIENCES_AND_THEMES.md section 9: mixing two themes, sound sets, the glasses' accent). Portal art: Muse's batches 2-4 (H-0097). DEC-0140 (MIA paints): Zac to install ComfyUI and an SDXL model on the PC (docs/ART_ENGINE.md), then try "paint me a fantasy castle village for my background"; untested against the real engine (tested against a stand-in). DEC-0130 (the Nexus: docs/design/NEXUS_PLAN.md; now a real-time 3D room, web/nexus3d.js, waiting on Zac's look on the PC and Muse's portal pictures, H-0096; M1-M3 built, and the glasses' ring: a Nexus card opens the areas as a flat ring of names, each area's apps one select in. Next: Zac reviews the Garage environment and the ring on the real Display, then the other environments one at a time). The ID wallet is built (wallet.html in Security, core/id_wallet.py).
      **Maps' other scripts need Zac or a session with network:** place names in Cyrillic, Greek, Arabic and so on
      need more glyph ranges in `web/vendor/fonts/` (web/vendor/README.md says where from); the cloud shell here
      can't download them.
      **Git in the cloud clone:** it had no post-commit hook, so nothing was pushed for a while; it has one now
      (pushes the branch and master). A merge doesn't run it: push by hand after merging origin/master.
      Left on WEB_PARITY on purpose: voice/phone access/backup/updates in Settings (device config: an undo can't put
      back a running voice engine), Knowledge pack install/delete (deleting is for good), Modules device-wide,
      the Lab's live sensors (none connected), Maps' other scripts (glyphs to download), Home's spoken briefing
      (Zac: no quick buttons; "what's on today?" answers by voice), the private journal (passphrase on the PC), links.
- [x] Glasses (the canvas's GlassesHome and GlassesTraining): Home shows her state (Ready, Listening, Thinking,
      Needs You), the one line that matters now (`core/glasses.priority`, amber orb from `priority_tone`), the latest
      card for ten minutes, and a dot per card; gold once when something is earned. The live workout panel leads with
      `core/glasses.training_hero` (exercise, set and weight, one big number that's never a guess). Checked in demo
      mode; not yet on the real glasses.
- Note: DEC-0119 (MIA for Zac alone) came after the canvas: drop household members from Party's leaderboard and
  Profile's household card when those screens are built.

**What Zac and the other agents need to do is in `docs/WAITING_ON.md`** (kept current every session).

**Where the build plan stands (`docs/BUILD_PLAN.md`, 2026-11-07).** Phases A and C are done; most of D is built.

- **Phase A, the loops (done):** 60-odd loops in `core/loops.py` (daily; heavy ones weekly from Night School);
  the dev suite, reverts and dependency audit (`core/dev_checks.py`); corrections in every area
  (`core/corrections.py`); weekly benchmarks graded by code (`core/benchmarks.py`, `python -m tools.weekly_bench`);
  the standing mission M-0001 (paused until Zac starts it) and MIA's Sunday self-report. Loop coverage
  (`core/loop_coverage.py`): 229 of 257 processes covered (2026-11-06), 25 declined with a reason, 3 to do (Plaid),
  with its why; a test fails on a new process nobody decided how to watch. Every loop as built: `docs/LOOPS.md`
  (generated: after adding a loop, run `python -m core.loop_catalog`; a test checks it).
- **Night School (DEC-0100, `docs/NIGHT_SCHOOL.md`):** starts at 01:30 from MIA's daily check once MIA restarts
  with the new code (Zac sleeps in the morning: see WAITING_ON). First real full night run by hand 2026-11-07
  08:55: one lesson passed (phone_link, kept in the lab for Zac), two failed.
- **Phase B:** step 7 (the module contract) waits on the rest of Zac's Interconnection Architecture doc. Step 8
  (cross-domain) built: composed plans, `afford`, `slipped`, `projects`, `habits`, `priorities`, `resources`
  and, 2026-11-06, `recall`, `person`, `patterns`, `discussed`, `returns`, `time`, `held back` and `running costs` (the routing
  audit: 90 of 112 benchmark questions answered by a plan, 11 by tools, 10 by the model alone: research, how-to
  and open-ended coaching, where the model belongs; the benchmark with the model: 85 of 112 clean, from 60),
  sureness in every plan answer, calibration by ratings and by projected dates checked when they come.
- **Phase C (done):** capability gaps (`core/capability_gaps.py`), seasons of memory (`core/seasons.py`), the
  Operating Journal (`core/operating_journal.py`), recreation (`core/recreation.py`).
- **Phase D:** Good News Radio (on for Zac; `core/good_news.py`); maps and comms (MGRS, TAK package and
  local-network sharing, GPX tracks; `docs/MAPS_AND_COMMS.md`; mesh and vector maps next); sight on the PC
  (`core/sight.py`; the glasses' and phone's Look button is Kotlin work next); the council from the phone
  (`web/council.html`); the Chronicles' weekly issue (`core/chronicle_issue.py`; waits on Zac approving archive
  events; consistent characters need T-0036's bigger image model).
- **Phase E (done):** T-0040, T-0042, T-0044, T-0045. T-0041's rest waits on real use of MIA's creations.
- **DEC-0054 built (T-0018, 2026-11-06):** `core/life_notes.py` (promises, decisions, ideas, goals set aside,
  kept on "keep it", a dated promise mentioned the day before and on it, done or forgotten by voice) and the
  goods-before-market-day finding. Left: the "still using it?" mark on subscriptions (it touches
  `core/budget_manager.py`, which holds Zac's Plaid work in progress: after it lands) and a screen for the notes.
- **T-0010:** a rating said out loud works everywhere, the glasses included; a 👍/👎 on the glasses screen is
  Muse's, if Zac wants one.
- **Working web screens** (formatting only, the look is muse's): `web/operating.html`, `web/play.html`,
  `web/news.html`, `web/council.html`, and 2026-11-06 `web/kept.html`, `web/diagnostics.html` (owner only),
  `web/knowledge.html`, `web/classroom.html`, `web/household.html`, `web/navigation.html`,
  `web/observations.html`, `web/memories.html`, `web/maps.html` (the offline topo tiles, no map library; vector
  tiles later). Still desktop-only: the Pi-era Power, Toolbox, Lab and Field Kit (DEC-0015: the Pi is a later step). Check a new page's script with
  `C:\Users\zacrh\Android\node\node.exe --check web/<page>.js` (a syntax error leaves the page blank). To see a page render on this PC, use
  headless Edge (no Playwright here): `msedge --headless=new --window-size=600,900 --screenshot=x.png
  "file:///C:/Users/zacrh/MIA/web/<page>.html?demo=1"`.
- **Found by the loops, 2026-11-06:** T-0050 (fixed: git output read as UTF-8), T-0049 (fixed: `dev.lab` counted
  practice), T-0051 (the phone's old `cryptography`/`starlette`/`fastapi`: Zac chooses; Claude recommends keeping
  them for now with the exposure written down, then Android Keystore over time). `phone.vulnerable` audits the
  phone's packages weekly from its build.
- **Known flaky:** the reference library's (one cause fixed 2026-11-06: an open libzim handle on delete), a native
  Qt crash mid-suite (seen twice), and `test_inbox.py`'s reading-corrections test (once in a full run).
  The one failing test is Zac's uncommitted Plaid work (`test_import_transaction_transfer_is_skipped`).

**Next for Claude:** the glasses' own camera and the question by voice for Look (the phone's web view takes and
chooses photos now, 2026-11-06, built but untried on the phone), Meshtastic once radios exist, vector offline
maps, the same character across panels (T-0036: SDXL-Turbo is in, 2026-11-06; an IP-Adapter next), the module
contract once the doc arrives, and
DEC-0054's last piece (a "still using it?" mark on subscriptions, after Zac's Plaid work lands).

**Glasses navigation: `docs/GLASSES_NAVIGATION_PLAN.md` is a draft waiting on
Zac's five questions.** Recipes open by shelf; Music plays on the phone
(`Music.kt`) from the glasses and reads the phone's Music and Download folders
(`music.extra_folders`); neither tried on real hardware.

**First boot and User Sync (2026-11-02): slices 0-5 of
`docs/GLASSES_FIRST_BOOT_PLAN.md` are in.** User Sync has all seven topics,
the phone permission step and a phone screen (`web/sync.html`, linked from
Home). After it come the Know Your System mission, Home's tour, the app
menu and four app tours (`core/welcome.py`, `core/app_intro.py`). Next is
slice 6 (idle tips). Still to do: a weekly repeat for the meal-prep mission;
a birthday without a year gets no reminder. Glasses' Home, app menu and
Missions are in the boards' look, and everyday actions go through the relay
(DEC-0064): compiled, not yet tried on the real pair; `mia-art` needs
publishing with them. Zac, on the
phone: Home, Getting To Know You, try the Allow buttons and a topic or two.

**The development platform's MVP is built (DEC-0070, 2026-11-03):**
`python -m tools.work` (list, claim, run --as, review --as, approve, history),
and `web/dev.html` for the device's owner. Details and what's not yet proven:
`docs/DEV_ECOSYSTEM_AUDIT.md` section 13.

**Tasks now live in `work/tasks/` (DEC-0068, 2026-11-03):** `python -m
tools.work list --ready` shows what can start. The build queue below is
history; anything still open from it is a task.

**Parked, to come back to (Zac, 2026-11-03), in this order:**
1. Personality plan (DEC-0067), `docs/PERSONALITY_AND_ECOSYSTEM_AUDIT.md`
   sections E to G. Done: phase 1, tuning round 1, 👍/👎 ratings, turn traces.
   Next: **phase 3, the self-knowledge map** (needs Zac's go), and **GitHub
   Issues** (blocked: no GitHub login on this PC; sign `gh` in, or a cloud
   session sets it up). Later: rating on the glasses (relay + Claude Design's
   screen), a fine-tune from the ratings, shopping for models.
2. Glasses: install phone build 143 or newer (DEC-0066 screens, fixes from the
   fifth relay review); Zac's call on making the glasses' question buttons
   read-only (an email question puts stranger-written text into a Talk turn).
3. Restart MIA on the PC to hear the new voice.

**Personality phase 1 is in (DEC-0067, 2026-11-03):** results in
`docs/PERSONALITY_AND_ECOSYSTEM_AUDIT.md` section E. The glasses' answers come from
`core/response_composer.py`; restart MIA on the PC, and the phone needs a new build,
to hear it. Next: her manner (jokes, stiffness, closing offers), measured with
`python -m tools.conversation_check`.

**Pending on the glasses (2026-11-03):** phone build 142 (DEC-0066: every
designed screen, money included, offered question buttons) is built in
`android-phone/app/build/outputs/apk/debug/` but not installed: Zac's phone
wasn't plugged in. Plug in, `adb install -r` it, reopen MIA on the glasses.
The glasses page is already live. A security review of everything added since
the fourth one (DEC-0064 to 0066: actions, missions, music, questions, money)
found no High issue (2026-11-03). Fixed: a reference could be approved after it expired, and I Made This couldn't work. Build 143 has both; install it, not 142. Still open, Zac's call: the glasses' question buttons run full Talk turns that can change things, and 'Any emails I should answer?' brings stranger-written email into such a turn (make glasses Talk read-only?). Recipe photos and her
awakening voice need a way round the relay's size limit (H-0079).

**The glasses are here (2026-11-01).** Meta's DAT plugin is installed in
Claude Code on the PC (`mwdat-android`, DAT 1.0.1). It corrects MIA's
docs: through the phone app the toolkit offers Display (a native UI on
the glasses), a live camera stream and photos, Inputs, and experimental
Speech, Motion and audio, plus "Hey Meta, start MIA" (Voice Invocations);
MockDeviceKit tests without glasses. **DEC-0059 (Zac, 2026-11-01): the
glasses go through the phone app's toolkit; no Web App, no Funnel.** The
first-boot work in `web/glasses.*` is Claude Design's, still in progress:
leave it to that session.

**Toolkit in the phone app (2026-11-01):** `MetaGlasses.kt` connects from
Settings (Glasses, phone app only), opens a session on display-capable
glasses and draws `/api/glasses`: pinned apps, each app's panels, their
readouts, Back. **It runs on Zac's real glasses (2026-11-02).**
Read-only so far: actions, Inputs, voice and the orb come next. The
toolkit needs Android 10, so minSdk went 26 to 29; build tools are AGP
8.11.1, Kotlin 2.2.21, Chaquopy 17, compileSdk 36. The app's id and token
live in `android-phone/local.properties` (gitignored), never in the repo;
CI builds get "0" unless the workflow is given them as secrets. Developer Mode
with 0/0 stopped at DAT_APP_ON_THE_GLASSES_UPDATE_REQUIRED. What fixed it
(Meta's docs don't say): real id and token in the build, then in the
Developer Center the package and signature under Configuration, a version
built to Ready, that version on the Beta channel, and Zac invited to it.
A later signing key or package change needs a new version. Keep
versionCode above the phone's when installing a local build (set
GITHUB_RUN_NUMBER; last used 141, installed over USB on 2026-11-02). Her art is public in `TheKingCS/mia-art`
(DEC-0061, artwork only; `python -m tools.glasses_art <folder>` draws the orb).

**Superseded in part by DEC-0062/0063 (2026-11-02):** her face becomes a Web
App (test page live at thekingcs.github.io/mia-art, installed by QR; look,
icon, key through the install link, crypto and speech all passed on the real
glasses) joined to the phone by a sealed relay, not built yet. Her icon opens
her; a tap makes her listen. The relay is live and passes `relay/test.mjs`
(`docs/GLASSES_RELAY_PLAN.md`; deploy from `relay/` with Node in
`C:\Users\zacrh\Android\node`). Next: the page's and phone's encryption and
pairing, with fake data; nothing personal crosses until the plan's gate passes. The phone can't open a Web App. Still unknown:
camera while the Web App shows. The tap works through the glasses (she heard
Zac and answered there); her spoken answers there run long and should be short.

**Getting MIA on the glasses (2026-11-02):** opening the phone app connects
her; a drop retries four times; Close MIA on her Home stays closed. **A tap
on the glasses brings her back** (works, Zac tested): the glasses send
KEYCODE_MEDIA_PLAY over Bluetooth, and ListenService plays a moment of
silence to hold Android's media button. With her showing, the tap is Select.
While the listener runs, a tap can't start paused music (Zac is fine with
it; MIA will be his music app). Not yet tried with the phone in a pocket.
**"Hey Meta, start MIA" doesn't work:** Meta says "no device called MIA",
and on the phone the voice stream reaches STARTED then "Channel error
occurred" within 100 ms, every time. Next step is Meta support checking the
Voice Invocation permission, optional now: DEC-0060 makes the tap the way
in (Zac doesn't want to ask one AI to open his AI); the code stays.
Next: her look on the glasses, then approving actions. Local
build: `C:\Users\zacrh\Android\phone_build.ps1 assembleDebug`.

**Zac's call: qwen3:14b or stay on qwen2.5:14b** (both measured
2026-10-30: same speed, tool choice 212 vs 213 of 213, qwen3 reasons
more on open questions; `docs/INTELLIGENCE_BENCHMARK.md` section 2,
the answers in `pc-check/intelligence-*.md` on the PC).

**Inspection and self-knowledge (2026-10-30, DEC-0056/0057 approved):**
`core/inspection.py` built (the core, this computer, MIA herself; "inspect
this computer", "inspect yourself", "run a self-check"); assistant port
scans limited to the own network. **The development lab is built
(DEC-0058, approved):** `python -m tools.lab list / propose / approve /
reject` (`core/dev_lab.py`), "what proposals are waiting?". Plan and next
phases: `docs/INSPECTION_AND_SELF_PLAN.md`.

**Usage audit and the design brief (2026-10-30):** `docs/UI_AUDIT.md`
(web pages weren't counted anywhere; now every web screen counts its
opens in `data/page_usage.json`; re-run the audit in a few weeks) and
`docs/design/CLAUDE_DESIGN_PROMPT.md` (Zac pastes it into Claude Design).
Retire-after-checking: `finances.html`, `grow.html`, `presence.html`.

**Active Training (DEC-0055, approved): phases 1 and 2 built** (the live
workout session, voice controls, Count With Me on the Workout screen,
the glasses' Active Training card). Next for it: the phone app's native
count voice and workout-listening mode (an Android build), retiring the
Qt Workout module's old in-memory session; status in
`docs/ACTIVE_TRAINING_PLAN.md` section 9. Zac, at the PC: say "start my
workout" and try a set with Count With Me.

**Waiting on Zac: DEC-0053 (looking things up online, when asked) and
DEC-0054 (remembering commitments, decisions, ideas and dropped goals),
both PROPOSED in `docs/DECISIONS.md` with their open choices.** Built
since the last note: the desktop panels get the instant code answers
(`core.assistant_turn.instant_answer`), long conversations keep their
start (`earlier_topics`), what "it" means (`what_it_means`), and a second
try before a loop answer is thrown out for an unchecked number.

**2026-10-30 (later): built.** Step 1 (one owner per fact:
`core/fact_owners.py`), the question plans (`core/question_plans.py`, 15
plans, by meaning with `core/meaning.py` and nomic-embed-text, in every
chat surface), the debt payoff math (`core/debt_math.py`), `llm.num_ctx`.
Live on the PC: plan answers in 3 to 7 seconds. Zac: ask MIA the
benchmark questions in your own words and say which answers are off.
Then built the same day: the tool loop (`core/tool_loop.py`), findings
(`core/findings.py`: on Home, in a "noticed" plan, and the four kinds
Zac allowed unprompted through the gate) and conversation state's first
slice (`core/conversation_state.py`, follow-ups). Next: the rest of
conversation state (what "it" is on any turn, open questions, a running
summary), then propose outside research (benchmark F4-F6) and the data
MIA doesn't record yet (commitments, decisions, ideas, best-by dates,
subscription use) as their own decisions. Also try qwen3:14b on the
bench (`tools/pc_model_check.py`, research R7) before any switch. Note: the desktop's chat panels don't use
`run_assistant_turn` (no quick commands or direct lookups there); unify
them when conversation state is built.

**2026-10-30: DEC-0052 approved** (`docs/REASONING_PLAN.md`): one owner
per fact (step 1, next to build), answers that combine several lookups
(question plans from Zac's own list, then a tool loop with up to 60 s),
findings across apps, conversation state. Zac's Intelligence Benchmark
(112 questions) is `docs/INTELLIGENCE_BENCHMARK.md`: today 77 reach the
model with no tools at all (`python -m tools.bench_audit`). Build order:
step 1 (pay owned by the Dungeon), then the 15 question plans in its
section 4, then the tool loop. Outside research (F4-F6) and the data MIA
doesn't record yet (commitments, decisions, ideas) need their own
decisions (section 5).

**2026-10-29 (Claude on the PC): her voice, and how she describes herself.**
- Zac: restart MIA, listen to Kokoro's Heart (now your saved voice), and
  try the others in Settings → Voice (Emma, Bella, Nicole, Michael,
  George...). `voice.kokoro_speed` (default 1.0) sets her pace. Then
  check Home and Missions look right (the stretched-cards fix was tested
  offscreen only).
- A fresh install gets Kokoro from `deploy/finish_install.py` (about
  350 MB in `voice_models/kokoro/`) and `kokoro-onnx` from requirements.
- Next for the voice: the phone still speaks with Android's own voice
  (`android-phone/.../Voice.kt`); it could fetch Kokoro audio from the
  PC when linked. A custom voice just for MIA is a later step (DEC-0051).
- Loose ends seen on this PC: 15 tests fail on master here (not checked
  against CI): the inbox and textbook PDF tests when the full suite runs, OCR
  because Tesseract is installed, and presence's out-of-date "Due in 2
  days" expectation.

**Collaboration hub (2026-10-05):** the team shares memory through
`docs/COLLABORATION.md`, `CURRENT_STATE.md`, `DECISIONS.md`,
`QUESTIONS.md` and `HANDOFFS/`. Start there too.

**Engine Phase 1 (2026-10-05): approved and built.** Life events
(history), links (how things relate), Life State v2 and the read model
(`/api/state`, `python -m tools.export_state`, the published schema).
Details, acceptance results and the 10-question guardrail for new
proposals: `docs/ENGINE_PHASE1_PLAN.md` sections 8 and 9. For Muse (design): `docs/HANDOFFS/H-0003_claude-to-muse_where-mia-is.md`, with a placeholder sample state in `docs/schema/life_state.example.json`. Never put
real personal data (seed data) in the repo.

**Cognitive Extension:** you approved slices A → B → C → D → E
(`docs/COGNITIVE_EXTENSION_PROPOSAL.md`, "Decisions"). **Slice A
("Talk it out") is built:** conversation modes, journaling into an
encrypted Private Journal, off the record, and the safety floor. **Slices B ("Remember Why") and C
("Know when to speak") are built too.** D waits on your first real use
of the Android app.

**Claude on Zac's PC (2026-10-20).** Claude Code now runs on Zac's PC
(`claude remote-control` in `C:\Users\zacrh\MIA`, started at sign-in in
auto mode by `pc_remote_control.bat`; the PC signs in by itself after a
restart, 2026-10-20), next to the real MIA,
Ollama (qwen2.5:14b on the RX 7900 XTX) and the linked phone. On the PC:
`git pull` before starting, and commit and push after each piece (the
cloud sessions and Muse work from GitHub). Real data lives in `data\` and
`config\config.json`: gitignored, never committed, never pasted (DEC-0002).
**Top priority for the next PC session: Plaid, all cards linked (see the ⭐ section below).** First jobs, in order: (1) ~~the 14b's misses caught by MIA's own code~~
**done 2026-10-19: 213/213** (`settle_on_named_tool`, `core/assistant_chat.py`);
(2) a real
test of glasses voice, location quests while closed, the memory vault
and sync with the linked phone; (3) the voices (install.bat again);
(4) finishing modules without a web screen (`docs/WEB_PARITY.md`).

---

## ⭐ NEXT PC SESSION'S PRIORITY (Zac, 2026-10-21): every card and bank linked with Plaid

Zac wants MIA managing his finances: before anything else at the PC,
get all his cards and accounts connected through Plaid. Guide:
`docs/PLAID_SETUP.md`. State on 2026-10-21: Plaid isn't set up on the PC
yet (no `data\plaid_vault.enc`), and MIA's bank code has never talked
to Plaid for real.

**Zac, before you sit down:**
- [ ] A list of every bank and card company to link. The Trial plan
      allows **10 logins** (one login covering checking + savings + a
      card at the same bank counts once). Over 10? Pick the 10 that
      matter most, or ask Plaid about the next plan.
- [ ] Your phone nearby: banks send a verification code.
- [ ] Your Plaid dashboard login (Developers → Keys: client_id, the
      **Sandbox** secret and the **Production** secret). Never paste
      them into a chat.
- [ ] A vault passphrase saved in your password manager (MIA's
      Passwords app works) before you type it into MIA: it can't be
      recovered.

**The session, in order (Claude watches the logs and fixes as you go):**
1. `git pull`; open MIA → Budget → **Bank Sync**.
2. **A 10-minute sandbox test first** (Parts 3-4: Plaid's fake bank,
   `user_good` / `pass_good`). It costs no connections and catches any
   bug before a real login counts against the 10.
3. **Reset Plaid Setup** (clears the fake data), then **Set Up Plaid**
   with the **Production** secret (Part 6).
4. **Connect a Bank** for each login on the list; **Sync Now**.
5. Check with Claude: Expenses and Income categories, the Debts tab
   (APRs, minimums; add promo APR end dates by hand), nothing doubled
   on a second sync, the Summary's totals.
6. Then open **Freedom** (DEC-0038): with the bank synced it fills in by
   itself (spending, saved, the pace). Tag build spending to its build in
   Money so the builds count down. Then: bills, the budget, which debt
   to pay first, business tags for the homestead goods.

**Claude, at that session:** start here. Tail `logs\mia.log` while Zac
links; fix any failure before the next login (a failed login can still
use up a connection). Never read or print the vault, keys or access
tokens.

---

## 1. Your hands-on steps

- [ ] **Back at the PC (2026-11-04), in this order.** Restart MIA first so it loads everything new.
  1. **Approve T-0019**: `.venv\Scripts\python -m tools.work approve T-0019`, type T-0019 (about 4 minutes, two test runs; your settlement still counts).
  2. **Sign the reviewers in**: `codex login`, `gh auth login`, then `copilot` and `/login`. Until Codex is in, every task needs you to settle it (approve wants two providers).
  3. **The MIA Development window** (desktop shortcut): the board, the **Council** chat (`@mia` is free; `@claude`, `@codex`, `@qwen` use that one's allowance; `debate`, `discuss`, `budget 4`, `stop`), **Missions** (give one a goal and a scope; its tasks are `tools.work new "..." --source M-0001`; starting one spends your usage), **Voices** (play each member, keep one), **What the team learned** (confirm or withdraw MIA's notes), **The Chronicles** (106 candidates: keep, private or drop).
  4. **Make Something** in MIA's sidebar: describe something you track ("the seeds I save") for a screen, or something recurring ("every Sunday, tell me what I spent") for a workflow. Drafts change nothing until you publish.
  5. **Council Mode on the glasses**: "MIA, bring the council together", then a name ("Claude, start us off"), "everyone", "debate it", "sum up", "hold on", "that's all". The engine side is built; the speaker card and each member's voice on the glasses still need building and testing with you (T-0035).
  6. **Decide**: how the Creator looks on the page (DEC-0087).
  - Samples from the local image model: `C:\Users\zacrh\DevTools\imagegen\out\` (draft quality, under a second each).
  - Also new in the window: **Independence** (what each member has shown it can do; MIA's coder is 0 of 2 so far, from two real attempts on T-0019), **MIA's architecture** (read from the code; it found one real break, T-0042), and Made by MIA takes a **CSV file**.
  - Next build: T-0042 (a good first mission task), T-0035 (glasses side, with you), T-0036 (a bigger image model and consistent characters), the rest of T-0040 and T-0041.

- [ ] **Later, together (Zac, 2026-10-21): fill in all of Zac's own information** once the systems are built: the real addresses (homestead, each rental), how each activity is owned, filing jointly or not, the Freedom plan's numbers and builds, the flock, the recipes, the label info, the Compliance list verified one by one. Entered in MIA on the PC (data\, never the repo), with Claude walking through it.

- **PC day: done (2026-10-19).** The readiness check passed (Python, Tesseract, Plaid, account, password, Ollama with qwen2.5:14b, Phone Access, Tailscale serving, ffmpeg, starts with Windows); the speech and voice models didn't download yet (run install.bat again). Model picked: qwen2.5:14b (DEC-0022 note). Left: link the phone, and run install.bat again for the voices. Was: follow `docs/HOME_COMPUTER_SETUP.md` top to bottom: Windows Update + AMD driver + Git, `git clone` MIA, **install.bat**, set your password, **setup_home_pc.bat** (Ollama + qwen2.5:14b, Phone Access, ffmpeg, Tailscale, starts with Windows, no sleep, the model comparison, the readiness check), then on the phone Tailscale + Settings → Home Computer → Link. Then tell Claude "the PC is up" (and paste `pc-check\models.md`).

- [ ] **New in the next phone build (2026-10-19):** (1) **Talk to MIA through your glasses:** pull down Quick Settings → edit (✎) → drag **Talk to MIA** in, or long-press MIA's icon → Talk to MIA. With the glasses connected over Bluetooth, say "open Kitchen", "I weigh 182", or ask anything; she answers in your ear, and the glasses' screen switches to the app (once the glasses app is set up, ~Nov 16). Works with the phone alone too. (2) **Location quests while MIA is closed:** Settings → My Places → Allow All The Time (Android opens its settings: choose "Allow all the time"), then Allow Notifications. Arriving at a place then shows a notification; tap it.
- [ ] **Your insurance (DEC-0034):** Apps → **Insurance** → Add → **Read A Policy** (your car insurance's declarations page PDF, or a photo of it), check what MIA read, save. Then Shop It → **Draft A Quote Request**, send it to two or three insurers, and put their answers in with **Add A Quote**. MIA lines them up against what you have.
- [ ] **After PC day, the Memory Vault (DEC-0030 E):** on the phone, Apps → **Memory Vault** → Turn On The Vault, allow all photos. Leave MIA open on Wi-Fi a while; the strip counts what's safe on the PC. Then Free Up Space (Android asks you each time; its Trash keeps them 30 days). `docs/MEMORY_VAULT.md`.
- [ ] **Cameras (DEC-0033):** when you pick cameras, get local-stream ones (Reolink is easiest; `docs/SECURITY_CAMERAS.md`) and put them on the PC's Wi-Fi. With the phone linked to the PC (Settings → Home Computer) and Tailscale on both, add them from the phone: Security → Add A Camera → "On the home computer's Wi-Fi". They then work from anywhere. Next for Claude after that: smoother live video, motion alerts, cameras on the glasses, then lights/locks via a local Home Assistant.
- [ ] **Try the new game layer on the phone (DEC-0032):** Missions → **Quests** (start Ready For Winter; finish chapter 1 and watch chapter 2 open), the **Party** link there (start a raid; Join the leaderboard), Expeditions → **World Map** (press I'm Here; the phone asks for location once), Settings → **My Places** (Add Where I Am at the gym or store, Turn On, and next time you arrive MIA asks), a recipe → **I Made This** (the pantry goes down), and listen for the chime when you finish an objective (Settings → Sound to turn MIA's spoken lines on).

- [ ] **Homestead goods (DEC-0036, 2026-10-21):** in MIA (PC or phone) → Workshop → Recipes → Add Recipe: one real thing you make in batches (materials in your own units, "One batch makes", the price each, how many days it keeps). Add its materials under Materials, Begin Crafting, Finish, then the **Goods** tab: Label Info (your business name, address and Kentucky's statement), print a label, and try a market day. Zac's line stays within Kentucky's home-based processor rules (banana bread, cookies, breads, honey; `docs/HOMESTEAD_GOODS.md`). Tell Claude what's clumsy.

- [ ] **Chickens, greenhouse goods and starters (DEC-0037, 2026-10-21):** Workshop → Recipes → **From A Starter** → Eggs (set your price and how many days they keep). Apps → **Chickens** → Add A Flock (pick Eggs for the cartons), tap the eggs in each day, log feed when you buy it, and put a dozen Into Cartons. In the Grow Lab, harvest a batch "Also into stock". Tell Claude what's clumsy.

- [ ] **Freedom (DEC-0038, 2026-10-21), from the phone now:** Apps → **Freedom** → **Your Plan**: what a month of living takes, saved so far, about what you save a month, your take-home an hour and your shift length. Then **Add A Build** for each: greenhouse, chicken coop, solar, root cellar (about what each costs). Tell MIA your reasons ("remind me why") so they show at the bottom. Once Plaid is linked, the numbers fill in by themselves.

- [ ] **Zac's two specs (2026-10-21): approve the next steps.** Read `docs/BUSINESS_OS_AUDIT.md` and `docs/INTELLIGENCE_AUDIT.md` (sections 7-8 / 7 say what Claude needs). Approve DEC-0040 (the obligations calendar; and give MIA your addresses, how each activity is owned and whether you file jointly, in MIA, not in a chat that gets committed) and DEC-0041 (capability registry, then docs retrieval). Then ask your phone "What AI model are you using?" again.

### From your phone, now (you're phone-only for the moment)

Everything here works from a phone: the GitHub app (or github.com) for
the hub, and the Meta AI app.

- [ ] **Read `docs/CURRENT_STATE.md`** in the GitHub app: where the
      whole team is.
- [x] Q-0015 answered and DEC-0019 approved (2026-10-07): MIA on the
      phone, the spike now, Android first, iPhone soon after.
- [ ] **Try MIA on your phone, no computer:** open
      `https://github.com/TheKingCS/MIA/releases/tag/phone-spike` on your
      Android, install **MIA-Phone-Test.apk** (it sits beside the companion
      app), open it, and tell Claude how long it took to start and how it
      feels. Done: under 8 seconds (2026-10-07).
- [ ] **Fitness and meals (2026-10-14, DEC-0020/0021): the screens are
      in the phone build.** Workout → Today → **🎯 My plan**: set your
      goals, training days, what each training day is ("Dips 3x8", one a
      line), handstand practice, prep day, allergies. Kitchen → **Week
      Plan**: tap "+ add" on a day (or "Fill empty meals"), open a meal to
      see its recipe, try **Schedule meal** and **Add to grocery list**.
      Then log a weigh-in (Workout → Progress) and say "step one of
      today's workout complete", "today's lunch complete", "I weigh 182".
- [x] Your PC's specs (DEC-0022, via Muse H-0037/H-0038): Ryzen 7
      9800X3D, Radeon RX 7900 XTX 24 GB; on once the Ethernet cable
      arrives. (RAM still unknown; it doesn't change the plan.)
- [ ] **When the PC is set up:** install MIA on it (the Windows
      installer from the Windows CI run), Ollama for Windows (it runs on
      the 7900 XTX; Claude will say which model to pull), and
      **Tailscale** on the PC and your phone, signed in with the same
      account (free; this is what lets the phone reach the PC from work).
      Leave the PC on (sleep off) for MIA to reach it.
- [ ] **Look at MIA's new look (DEC-0023)** in the newest phone build and
      say what to change.
- [ ] **Your plan from Muse (H-0030):** ask Muse for your plan "in MIA's
      paste format" (she has `docs/PLAN_TEXT_FORMAT.md`), copy it, then
      Workout → 🎯 My plan → **Paste a plan** → paste → **Read it** → check
      what it says → Yes. Undo takes it all back.
- [ ] **Run the 1.5B Quick test again on build 21 or newer** (Model test,
      tap Start first) and send the screenshot: some questions are now
      answered by MIA's code instantly.
- [ ] **Test MIA's own AI model on your phone (2026-10-07):** install the
      newest MIA-Phone-Test.apk, then gear → Settings → **Model test**.
      Download **Qwen 2.5 · 1.5B** on Wi-Fi, tap **Start**, then **Quick
      test**, keep MIA open, and send Claude a screenshot of the results.
      If you have time, do the same with **Qwen 2.5 · 3B**.
      (`docs/PHONE_MODEL_TEST.md`)
- [ ] **Make your account on the phone (2026-10-07):** install the newest
      **MIA-Phone-Test.apk** from the same page over the old one. It asks
      for your name, email, password, country and what MIA should help
      with, then shows a **recovery code once: write it down**. Your "You"
      becomes you, and you stay signed in until you log out. The gear
      (top right on Home) now opens your real **Profile** and **Settings**.
- [x] DEC-0014 and DEC-0016 approved; Q-0011 answered (Android, no
      glasses yet, MIA not on the PC yet); Q-0012 parked (2026-10-05).
- [ ] **The screens' photos (DEC-0018):** ask ChatGPT for the images in
      `docs/design/IMAGE_REQUESTS.md` (paste that file), then on github.com
      → TheKingCS/MIA → `web/img` → Add file → Upload files, with exactly
      the filenames listed. They can come one at a time.
- [ ] **Switch on the public preview (one setting):** on github.com
      (in the phone browser, "Desktop site" if the menu is missing) →
      TheKingCS/MIA → Settings → Pages → "Build and deployment" →
      Source: **GitHub Actions**. Then Actions → "Pages preview" → Run
      workflow (or wait for the next push). The preview is at
      https://thekingcs.github.io/MIA/ (placeholder data only).
- [ ] **Try the new round (2026-10-16, H-0048)** in the phone app once it
      updates (or https://thekingcs.github.io/MIA/web/calendar.html and
      .../glasses.html with placeholder data): the **Calendar** (Home →
      Calendar), a **photo** on a recipe (open it → Add Photo), and on the
      glasses Missions → Select Mission → Sort, Kitchen → Recipes, Garage
      → Past Due. Star the apps you want pinned on the glasses (Calendar
      too, if you want it in your pins).
- [ ] *(When the glasses arrive)* **In the Meta Wearables Developer Center:** check that Web Apps
      (and the Device Access Toolkit) are enabled for your account.
- [ ] **In the Meta AI app:** turn on Developer Mode (Settings › App
      Info › tap the version number 5 times). It's needed to load
      MIA's glasses app later.
- [ ] **See MIA install and pass on Windows without your PC:** github.com
      → TheKingCS/MIA → Actions → "Windows". Green means GitHub's Windows
      machines installed MIA and passed its tests.

### At the PC, when you're back (your Windows PC, DEC-0015)

### New on 2026-10-01: try these first (about 30 minutes)

Start with `git pull` in your MIA folder. Tell Claude anything that
looks wrong (the text on screen, never passwords or keys).

- [ ] **Run the installer.** Ubuntu: `bash install.sh` in the MIA folder.
      It skips what you already have, adds a "MIA" shortcut to the app
      menu and ends with a setup check. Check that the shortcut opens
      MIA. On a Windows PC, if you have one: double-click `install.bat`
      (it has never run on Windows: send Claude what it prints).
- [ ] **Your account.** Settings → Email, Recovery Code & Household →
      add your email and Save. If you have a password: "Make a new
      recovery code" and **write the code down** (it's shown once). No
      password yet: Settings → Change Password gives you one and the
      code. Your existing profiles are now one household: check that the
      calendar, budget and kitchen still show everything.
- [ ] **Sign in by email.** Switch User → "Sign in with email". On the
      phone and in the Android app, sign in with your email too.
- [ ] **A test account.** Switch User → New Profile, choose "Nobody"
      for sharing: check it sees an empty calendar and budget. Then
      Settings → Email, Recovery Code & Household → Delete my account
      (tick "erase") while signed in as the test account.
- [ ] **MIA's setup questions.** Settings → My Apps → "Ask Me the Setup
      Questions Again". Pick a focus, or "Show me everything".
- [ ] **Country.** Settings → Support & Safety → Your country (United
      States keeps everything as before).
- [ ] **Email drafts.** In People & Pets, give someone an email (use your
      own address for the test), or say "Pat's email is ...". Then say
      "write an email to Pat saying hi": a draft opens; try Copy and "Open in my mail app".
      Optional: Settings → Sending Email with a Gmail **app password**
      (never paste it into a chat), then press Send. On the phone, the
      Android app's "Email drafts".
- [ ] **Imports.** Settings → Import from Another App: a calendar export
      (Google Calendar → Settings → Import & export → Export, unzip the
      .ics), your phone's contacts (.vcf), or a bank's "download
      transactions" .csv. Check the categories the bank import guessed
      in Budget. Say "undo that" if an import isn't what you wanted.
- [ ] **Undo and why.** Ask MIA to add something ("add milk to the
      grocery list"), then "undo that". When MIA messages you on her own,
      ask "why did you tell me that?".
- [ ] **Check My Setup.** Settings → Check My Setup (or ask "is
      everything set up?"); fix or report anything marked ❌.
- [ ] **Today.** Look at the new Today card on Home (under the
      greeting); tap a row to jump to its app. On the phone, the Today
      tab. Ask "what's on today?". Tell Claude if something you'd expect
      is missing.
- [ ] **Quick capture.** Click the "✚" in the header (or Ctrl+Shift+Space)
      and try a few: "milk and eggs", "changed the truck's oil today",
      "dentist Tuesday at 2", "idea: rain barrel by the shed". Each says
      where it went (Undo is right there); anything MIA can't place
      becomes a note tagged "capture". Tell Claude what landed wrong.
- [ ] **Private budget (optional).** Budget shows whose budget it is.
      Only if you want your own money separate from the household's:
      "Keep my money private...". Switching back keeps it for later.
- [ ] **Whose is it.** In Maintenance, edit the truck (or anything) →
      "Belongs to". Or tell MIA "the truck is mine". Things marked as
      someone else's drop off your Today list.
- [ ] **Accessibility.** Settings → Accessibility: try a bigger text
      size and high contrast (switch back after). Press Ctrl+Shift+R on
      any screen to hear it (needs MIA's voice installed). Tell Claude
      anything that's still hard to read.
- [ ] **Child accounts (only if a child will use MIA).** Add User →
      tick "This is a child's account", pick your household and type
      your password to approve. Sign in as them: only kid-friendly apps
      show, money and admin apps say "ask a parent", Settings has just
      text size and contrast. Your Account window (Settings → Email,
      Recovery Code & Household) can reset their password or make it a
      regular account later.
- [ ] **Starter sets.** Settings → My Apps → "Add a Starter Set...":
      look through the six sets and add any that fit (untick the parts
      that don't). Or tell MIA "set me up with the homestead starter
      set". Tell Claude what's missing or doesn't belong.
- [ ] **Your real life, entered through MIA (Engine Phase 1).** Put in
      your properties, loans, bills, income, vehicles and people the way
      any user would (or tell MIA). Tell MIA how things connect: "the
      land loan funds the lot", "the greenhouse depends on selling the
      lot". Then run `python -m tools.export_state --out me.state.json`
      in the MIA folder and look it over (it stays on your computer;
      never paste it anywhere public). Ask MIA "what did I get done this
      week?" and "what depends on selling the lot?".
- [ ] **Check the new front end on your new computer and phone (Phase 2).**
      On the new computer, in the MIA folder: `git pull`, then
      `python -m tools.web_check`. It opens MIA's new web Home in the
      built-in browser and prints one line (load time, memory,
      smoothness) and PASS or CHECK. Paste that line into the hub
      (`docs/CURRENT_STATE.md` under Recent changes) or send it to
      Claude. Then open MIA → Apps → "Home (preview)" and try "Done" on
      something that's due. On the phone (with phone access on), open
      the phone address plus `/web/` to see the same Home. Also answer
      Q-0010: what OS and hardware the new computer has.
- [ ] **Export your data** once, to see what's in it (Settings → Email,
      Recovery Code & Household → Export my data).

### Still waiting from before

**New computer? Start with `docs/SETUP_GUIDE.md`.** It walks through
every step below in order, from a blank machine, with Windows notes.

- [ ] **Plaid sandbox test** (full checklist: `docs/PLAID_SETUP.md`).
      1. On your main computer: `git pull`, activate `.venv`,
         `pip install -r requirements.txt`, `python main.py`.
      2. Plaid dashboard → Developers → Keys: copy your client_id and
         **Sandbox** secret. Never paste them into a chat.
      3. MIA → Budget → Bank Sync → Set Up Plaid: paste the keys, pick
         `sandbox`, and choose a vault passphrase (store it in a
         password manager; it can't be recovered).
      4. Connect a Bank → any bank → log in with `user_good` /
         `pass_good` (code `1234` if asked) → Sync Now.
      5. Check the Income, Expenses and Debts tabs, sync again, and
         confirm nothing is duplicated.
      6. Report back to Claude (the error text plus the last lines of
         `logs/`, never keys).
      7. Then Part 6: **Reset Plaid Setup** (clears the test data) → Set
         Up Plaid with your **Production** secret → connect your real
         banks (10 free connections; one bank login = one connection).
- [ ] **Phone voice first run** (full guide: `docs/PHONE_VOICE_SETUP.md`).
      1. Install Tailscale on the computer (`sudo tailscale up`) and on
         your Android phone, both on the same account.
      2. login.tailscale.com → DNS: turn on MagicDNS and **Enable
         HTTPS**.
      3. Give your MIA profile a password (Settings).
      4. Settings → **Phone Access** → tick **Let my phone reach MIA**
         (its checklist shows what's left).
      5. `sudo tailscale serve --bg http://127.0.0.1:8765`, then
         `tailscale serve status` to get your `https://…ts.net`
         address.
      6. On the phone: open that address in Chrome → log in → ⋮ → Add to
         Home screen → allow the microphone.
      7. Try it on the drive home (screen stays on, phone mounted).
         Report whether it heard you over road noise, how long answers
         took, and anything confusing.
- [ ] **Live check of MIA's conversation skills** (see
      `docs/ASSISTANT_AUDIT.md`). With Ollama running:
      `python tests/live_model_check.py`. It uses fake data and never
      runs the tools it's testing. Send Claude the FAIL lines.
- [ ] **Try "Talk it out".** In MIA: Notes → 🔒 Private Journal →
      Set Up… and pick a passphrase (you can reuse your Plaid vault
      passphrase; if you forget it, the journal can't be read). Then
      in chat or on the phone: "I want to journal", talk, "I'm done
      journaling"; check the entry in the Private Journal tab. Also try
      "just listen", "no bullshit", "hype me up", "off the record".
      Optional: Settings → Support & Safety → a trusted person.
- [ ] **Install the Android app.** On your phone: GitHub → the MIA
      repo → Releases → "MIA Companion (Android)" → tap
      MIA-Companion.apk (full steps: `android/README.md`). Needs the
      phone voice setup at home done first. Tell Claude what works and
      what doesn't: locked-screen listening, the headset button, the
      Bluetooth mic option, signing back in after MIA restarts.
- [ ] **Try the textbook tutor and the document inbox**
      (`docs/SETUP_GUIDE.md`, Part 10): add a textbook and study from
      it; send the mower's manual and a receipt to the inbox and file
      them. Install `tesseract-ocr` (Part 1a) and try a photo of a
      paper receipt, and Share → **MIA inbox** from the Android app.
      Tell Claude how well real receipts read (which digits it gets
      wrong, if any). Email intake is optional (a separate Gmail address with an
      app password; never paste the app password into a chat).
- [ ] **Claude Design pass.** Upload `docs/design_handoff/` (or the zip
      Claude sent) plus your inspiration pictures to Claude Design and
      paste the prompt at the top of its README. Bring the 3 directions
      back here; Claude builds the one you pick as a new MIA theme.

## 2. Build queue (Claude), in order

*History since 2026-11-03: open work is in `work/tasks/`.*

**Connecting apps (Zac, 2026-11-08):** the audit and plan are in the doc
https://claude.ai/artifact/H8gYSX2rvneRMp5mgA4qFa: one connector framework on `core/imports.py` and
`core/record_import.py` (read-only, preview, approve, one Undo, keys in the encrypted vault); no-sign-in sources
first (Airbnb calendar links and CSV, the TurboTax PDF, Sheets as CSV), then Hostaway and OwnerRez keys, then
Google and QuickBooks OAuth. Waits on Zac's order and on disk encryption / DEC-0126 before tax data.
**Claimed by the design session (2026-11-08 overnight, Zac asleep, "work on everything decided"): screens for
the engine session's new pieces:** My Directions (DEC-0141/0143: web/directions.html, `direction.*` actions),
How MIA Answers and Talk's "this one or this one?" (DEC-0138: `style.*`), Living Worlds Phase 1 (DEC-0134:
web/worlds.html, creation through actions; play waits on Phase 2's approval), About MIA (DEC-0142); then the
Theme Studio's mix and the glasses' accent, Trail Maps and the conversation history on the web. The engine
session keeps core logic; ask in this file before building one of these twice.
**Claimed by the design session (2026-11-08 overnight): DEC-0146's "don't bring that up"** (a Connections page in
Personal and a voice tool; `ConnectionBook.decline`/`allow`, a quiet list the finder respects). Built 2026-11-08.
**Claimed by the parity session (2026-11-08): the Connect Apps page** (web/connect.html, core/connectors.py): file
imports on the web (calendar, contacts, bank CSV; only in the Qt Settings until now) and calendar links (Airbnb,
VRBO, Hostaway) as check-ins and check-outs, previewed and approved.
**Claimed by the parity session (2026-11-08): the Sign-ins page** (web/signins.html, core/security_log.py,
Settings → Sign-ins and Security): the security log, new-device and wrong-password alerts, sign out everywhere
(docs/SECURITY.md step 3).
**Claimed by the parity session (2026-11-08): the Your Data page** (web/yourdata.html, core/your_data.py,
Settings → Your Data): what MIA keeps about you, store by store (how many, sealed or not), what she read for your
recent answers, and export / delete account on the web (only in the Qt Settings until now; docs/SECURITY.md step 8).
**Claimed by the engine session (2026-11-08 overnight, Zac asleep), core logic only:** (1) more sources for the
capability reminders (DEC-0143: a built-in plan whose materials are on the shelf, a skill with its tools owned) in
`core/capability_reminders.py`; (2) DEC-0137's next step, real-life surfaces reading `environment == real` only
(`core/presence.py`, the Life State); (3) knowledge entries (DEC-0105) for the engine's 2026-11-08 builds; (4)
derived link kinds `connections.unlinked` points at (`core/links.py`). Screens and voice for these stay the design
and parity sessions'. Note for the design session: the Greenhouse's **What's Next** tab (`web/grow.js`,
`web/equipment.js`, data `grow_page()["next"]`, DEC-0144) went in before I saw "Who builds what"; restyle or redo it
freely. `get_homestead_next_step` is its voice twin.
**Ready for a screen and a voice tool (from the engine session, 2026-11-08 overnight): playing a Living Worlds turn.**
DEC-0134 Phase 2 was approved by Zac when it was offered ("Lets build it and continue"); the DECISIONS record had
wrongly still said it waited, now corrected. The core is `core/dungeon_master.take_turn(book, campaign_id, version_id,
action, model_proposer(context))` → `TurnResult(narration, committed, failed)`, fictional events only.
**Claimed by the engine session (2026-11-08 overnight), core only:** (5) Living Worlds turn history: each turn kept
in the campaign (action, narration, what changed) and the last few fed to the DM for continuity (`living_worlds`,
`dungeon_master`), so a play screen can show the story so far; (6) DEC-0146's "research before raising one": a held
connection carries what MIA found about it in her own offline sources (a built-in plan, a specialist's sourced note,
what's on the shelf), said with it (`core/connections.py`).
**Claimed by the engine session (2026-11-08, Zac's ask), core only:** (7) deep next-step reasoning in
`core/development_engine.py`: a seed-starting chain (toilet-roll cups, a seed shelf, a first batch as proof, a stand),
path-to-goal look-ahead, readiness checks shown with each recommendation, made-first; `plan()` gains `path` and
`checks` for the What's Next screen. (8) The Woodworking Studio audit and proposal (docs only, no build). **(7) built:** for the
design session, `grow_page()["next"]["next"]` now also has `goal` ({id, name}), `path` (each step {id, name, cost,
made}) and `checks` (each {check, ok, line}; ok None is information): What's Next can show "step 1 of 6 on the way to …".
**Claimed by the engine session (2026-11-08), core only:** (9) the development profile's budget read from the
person's own Building Materials and Tools & Equipment targets, what's left of them this month (read-only; never edits
`core/budget_manager.py`); (10) connection research also searching the offline reference library when packs exist.
**Claimed by the engine session (2026-11-08), core only:** (11) DEC-0126's remaining personal stores sealed
(game stores, classroom, ratings, creations, record sets, online reminders, art, the loop, training and cooking
sessions, the saga's moments); (12) DEC-0057's status per capability; (13) DEC-0142's self-knowledge in how-to answers
about MIA. **(11) and (12) built.** **Claimed (engine), core only:** (14) deeper homestead chains in
`core/development_engine.py`, the same rules as the seed-starting chain: a coop, then a feed bin and a small laying flock
in spring, eggs before selling them; a compost bin's first finished compost as made seed mix, months later. **(14) built.** **(15) claimed (engine):** preserving the harvest (a canning setup, a first batch
put up, selling preserves only after a cottage-food rules check, eggs too) and a greenhouse's level, drained site before
the frame. **(15) built.** **(16) claimed (engine): T-0020**, a read-only repository subject for
`core/inspection.py`: docs checked against the repo (files a doc names that aren't there, decisions marked built whose
files are missing), findings as tasks. Ready for a voice tool (parity session): "what isn't working?" / "what's
broken?" -> `core.capabilities.status_summary(context, here)`. **(16) built**, with T-0021, T-0022, T-0025 and T-0023
(engine, 2026-11-08 afternoon, core only). **Ready for the design session's screens on the development dashboard
(`web/dev.js`, data `/api/dev`):** `disagreements` (each {subject, kind decision/design/task, status open/answered/zac,
raised_by, why, answer, next, command}, Zac's first: core/disagreements.py) and `evolution` ({months: each {month,
decisions, commits, tasks_done, capabilities, tools, screens, bugs_found, bugs_fixed, merged, undone, new_parts,
benchmarks {kind: {answered, from_code}}}, milestones, totals}: core/dev_evolution.py, DEC-0071's timeline).
`python -m tools.work history <words>` now also searches decisions, commits, failures and experiments
(core/dev_history.py), and every agent's briefing carries what the history says about its task's files.

**Who builds what (2026-11-07 night, after Power and Recent Changes were each built twice at once):** screens
(web pages, the canvas's look, the review's missing screens: Waiting For You, a plan's page, the Browser in the
canvas look) are the canvas-build session's. The parity session keeps to voice tools, routing, glasses asks and
`core/parity.py`. Claim a screen in this file before starting it.

**Parity (DEC-0125) is nearly whole (2026-11-07 night).** Voice 50 of 50 apps but Passwords (on purpose), phone
50, glasses 46: the only open gap is Look on the glasses (the glasses' own camera). Stage 1 of
`docs/DEVELOPMENT_PLAN.md` is done (Talk's mic, humor in Settings, the four phone pages with the canvas session,
"Say: ..." on every screen). Next: stage 2's glasses cards drawn for the apps that only have an ask; the design
review back to Claude Design (`docs/design/CORE_SCREENS_REVIEW.md`, partly overtaken by the canvas build).
Rules that hold it: a new app needs voice, phone and glasses or a decided gap (`work/parity.json`); its ask must
reach its own tools (tests/test_parity.py); a glasses ask too (tests/test_glasses.py); new tools go in both
`core/application.py` and `core/core_runtime.py` (K-0069); run the new questions against the live model
(`python tests/live_model_check.py`, K-0080).

**Every session, ongoing (DEC-0104): document what you touch, and work the backlog.**
`.venv\Scripts\python -m tools.docs next 15` lists the files with the most undocumented definitions (engine
first); `show <file>` prints each with its code; write the docstrings by reading the code (what it is, what it
does, how when that isn't plain; check any claim you aren't sure of), put them in a JSON
`{"core/x.py": {"func": "...", "Cls.meth": "..."}}` and `apply` it (inserts them, lowers the ratchet,
regenerates `docs/ATLAS.md`). Skip `core/budget_manager.py` and `core/plaid_manager.py` while Zac's Plaid work is
uncommitted. 6,863 of 13,808 documented on 2026-11-07: every core/, server/ and tools/ file is done (but those two); every modules/ and gui/ file is done too. In tests/ a test named as a sentence counts as documented (DEC-0116); 13,146 of 13,816 are documented, and what's left is test helpers and short-named tests (`tools.docs next` lists them). A docstring may now end in a quote (`apply` adds a space).

**Her own models (DEC-0106, build plan step 19):** the model forge (`core/model_forge.py`, `python -m tools.model_forge router` / `list`) made her first model 2026-11-07, a tool router trained on her tools' own words and the person's record names: 80% first pick, 95% top five on requests it never saw (card in `data/models/router/`, not in use). Each model is assigned to an issue (a slipping loop) or a project and judged by it; the playbook of five kinds and `python -m tools.model_forge needs` say where one could help. The router now runs in the shadow on every traced turn (its top five in the trace, the `models.router_shadow` loop); once it has 20 turns with a tool called, read how it did before deciding anything. Next: build plan step 19 (d) onward. `self_docs` (get_mia_docs, the council) now answers from her code's docstrings and the Knowledge Vault too.

**Her specialists (DEC-0109, `docs/specialists/`):** nine workers (construction, homesteading, radio, strategy, maker, outdoors, research, testing, engineering) with sourced workbooks; study hall gives one a night new notes (`python -m tools.specialists study <id>` by hand); notes stay derived until Zac confirms. Add a specialist by adding it to `SPECIALISTS`.

**Her weekly self-audit (DEC-0108):** `python -m tools.audit` (report), `code`, `connections`, `run`. Night School runs it weekly and opens one task each for the top code and interconnection finding (first: T-0052, T-0053). Her best practices are `docs/practices/` (written by `core/practices.py`: edit principles there, lessons come from the vault). Life events, links and the life state's new `areas` section (`core/life_areas.py`) were done 2026-11-07: 49% to 76% connected. What's left (boss book, dungeon, recreation, fitness, quests...) comes up one a week as an audit task.

**Her curriculum (DEC-0107, `docs/CURRICULUM.md`):** ten computing tracks, one Night School lesson a night for the next objective (`python -m tools.night_school curriculum`). Nothing run yet: the first real night with it is the next one. Grow it in `core/curriculum.py` when her teacher's lessons point at a gap.

**The Highest Self (H-0089 → H-0090, DEC-0114 PROPOSED):** the doctrine is `docs/design/MIA_HIGHEST_SELF.md`; its core is in `core/personality.py` (two CHARACTER clauses, a tone example, the faith-and-meaning line, the integrity rules, the values pinned by `tests/test_personality_values.py`). Measured on the corpus (`pc-check/conversation-highest-self-*`): routing fixed, doubt and grand plans better, "is God real" still deflected, dependency uneven, answers six words longer. Next, after Zac's ratings and decision: the three modes (Intellectual, Counselor, Creative), then tune on his ratings.

**Experience Maturity (DEC-0113 APPROVED 2026-11-07, amended):** the design canvas "MIA Core Screens" (H-0092, `docs/design/MIA_DESIGN_STANDARDS.md` §13) is the reference; the build runs in order: shared pieces (`web/ui.css`, the orb), Home and Talk, Workout, Kitchen, then every other app. Progress is tracked in the "Canvas build" list below.

**Learning paths (DEC-0112):** any desire runs through `core/paths.py` (guitar is its first program; anything else is drafted and started on the person's say-so). Don't build a parallel learn-a-skill feature: add a `Program`. MIA's own curriculum is ten Programs on her own PathBook (`core/curriculum.mia_book()`, `data/dev/mia_paths`); `python -m tools.night_school curriculum` shows it. **Guitar (DEC-0111):** when Zac has tried it, read his heard-check attempts (his folder's `paths.json`, path `guitar`): if real chords fail that should pass, adjust `CHORD_TONE`/`STRAY` in `core/guitar_ear.py` from those numbers (they were set on synthesized strings).

**Every commit, ongoing (DEC-0110): docs change with the code.** Run `.venv\Scripts\python -m tools.docs stale` before committing: it lists every definition whose code changed while its docstring didn't (changed parameters first). Read each and fix the words that no longer hold; lab reviewers get the same list.

**Every session, ongoing (DEC-0105): write MIA knowledge entries for what you build** (`work/knowledge/`, via `core.dev_knowledge.add`, by claude, citing the commit, task or decision): what you did, how, why that way, and what went wrong. K-0038 to K-0042 are the first (the documentation method and its lessons).

**The mission system is locked in (DEC-0047, `docs/MISSION_SYSTEM.md`).**
Build order (Zac said begin, 2026-10-27): 1) the Loop ✅ built
(`core/the_loop.py`), 2) the Sunday check-in ✅ built
(`core/weekly_checkin.py`). 3) the **Fix-It Log** ✅ built (DEC-0049, `docs/FAILURE_LOG.md`).
**Claude on the PC, every session: read the fix report first
(`python -m tools.fix_report`: it's sealed on disk since 2026-11-08; or Apps → Fix-It Log), turn the worst open issues into failing
tests and bench cases, fix, mark fixed.** **2026-10-27, Zac + Chat's direction:
the Brain, the Body, the Relationship.** The audit and the order are in
`docs/BODY_AND_RELATIONSHIP_PLAN.md` (section 8), with four questions
for Zac (section 9), answered (DEC-0050). **At the PC first: run
`python tests/live_model_check.py` (its new PERSON_CASES check MIA never
dead-ends with "I don't know") on the 14b; fix any FAIL before going on.**
Then plan step 1, the About Me page. Was: the Sunday morning
check-in, 3) adventures from the day's project with real-gain rewards
(the craft, the recipe unlock) and guild ranks, 4) pattern noticing,
titles, the emergent class, 5) the Codex, seasons as quarters,
cutscenes. **Zac, at the PC:** The Dungeon → Loop → Change on your
work: Sun–Thu (or your days), 9:30 pm to 6 am, and in Setup the
30-minute unpaid break; Chores: 2:30 pm. Or just
tell MIA. Reminders come from the PC app (it has to be running).

**Zac, at the PC (2026-10-27, DEC-0046):** Apps → The Dungeon → Set Up
Your Dungeon: the job, pay an hour, when overtime starts, the day the pay
week starts, and the words the paycheck shows in the bank (look at one
deposit under Money). Then clear today's run and try "GM this" in Talk
after a rough shift. Live-model check of Game Master mode on the 14b is
owed (tone, no invented numbers).

**Zac, 2026-10-24 (DEC-0045): the apps stay the layout; make MIA smarter
at using them.** The five-places frame is undone. Next AI work: MIA
working the apps for you in Talk and by voice (understand what you mean,
do it across apps, say what she did), not new navigation. Then Muse's
H-0070 Freedom look pass.

**Game layer (DEC-0028, `docs/GAME_LAYER.md`), 2026-10-17:** all built
except the watch HUD (waits for the watch): Reward Shop, gear bars,
bosses, stats, buffs, the Chronicle, and (DEC-0032) questlines, kitchen
blueprints, world map, party, sound, location quests. Possible next
steps there: more seasonal starters, a basemap under the world map
(offline tiles). Location quests in the background are built
(2026-10-19, `Places.kt`). **ALICE picks built (DEC-0029):** What I Used, MIA Remembers,
one conversation everywhere, the voice guide. **Expansion audit**
(`docs/EXPANSION_AUDIT.md`, DEC-0030 approved): phase B crafting is
built (Workshop → Recipes / Builds). DEC-0030 approved (2026-10-17). Built since: the phone side of DEC-0022 (`docs/HOME_COMPUTER_SETUP.md`), phase C Orders & Quotes, phase D Grow Lab, and show-off mode (DEC-0031). Next:
DEC-0022 on the real PC (model comparison; two-way sync with photos, files, conversations and the journal, heavy jobs and the **memory vault (phase E)** are built, 2026-10-18; vault next: copying while MIA is closed via an Android foreground service; near-duplicates (offered like bursts) and search and captions on the PC are built, 2026-11-06: `core/vault_captions.py`), then phase C (quotes from a recipe, customers and orders, a portfolio page),
D (grow lab), E (memory vault, after DEC-0022's phone↔PC link). Receiving
from a scanned receipt into a recipe's materials is a small follow-up.

**The phone spike passed (2026-10-07, `docs/PHONE_SPIKE.md`)**, and Zac
has it on his phone (first start under 8 s). His feedback is fixed:
account menu, no Apps tile, every card the phone's width, Garage spacing.

**Next build (DEC-0022, approved 2026-10-15): supercharged online.**
When the phone can reach Zac's PC (same Wi-Fi, or Tailscale), Talk uses
the PC's bigger model and falls back to the phone's 1.5B mid-
conversation; MIA shows which level she's on. Then heavy jobs on the PC
(voice, OCR, textbooks, email, bank sync), then two-way sync. Cloud AI
stays off unless switched on. **Zac's PC: Radeon RX 7900 XTX, 24 GB
(AMD: Ollama's ROCm support on Windows, or llama.cpp's Vulkan build).**
Plan: measure Qwen 2.5 14B (~9 GB, fast) and 32B (~19 GB, fits the card)
on the golden set in CI (accuracy only; CI has no GPU), pick one, then
build: the phone finds the PC at home (same Wi-Fi) **and from anywhere through Tailscale from the start** (Zac, 2026-10-15: from work Wi-Fi too),
Talk uses it with the phone's 1.5B as fallback, and the shell shows the
level (PHONE / HOME PC / ONLINE, Muse's H-0035 §5). Then presence-page
frame and the dashboard saying card as a readout (H-0035 §3).

**Glasses Heads-Up screen (2026-10-18):** swipe down on the orb; clear until a win or notification, then a card for 6 s. **Glasses quick action menus (2026-10-16, H-0042)** work in the preview
for every app (`core/glasses.py`); pins are the person's favorites
(DEC-0024); Household, People and Inbox panels and line icons are in
(H-0045). Phase 3 voice is built (2026-10-19, `core/glasses_voice.py`, `Voice.kt`: the phone listens through the glasses as a Bluetooth headset). Then: Phase 4 on-device
test when the Display arrives (~Nov 16: Funnel URL, revocable
glasses-only link limited to `/api/glasses` and `GLASSES_KINDS`).

**The Stark interface (DEC-0023, 2026-10-15)** is built; Muse reviews
(H-0034). Follow-ups: workshop-style header images, more line icons,
the presence page and character art in the new language.

**Fitness screens built (2026-10-14, DEC-0021, H-0029).** Next for
them: Muse's look review; recipe photos; a reps field on the practice
timer if Muse wants it; the 1.5B's remaining misses (questions with no
unique trigger: "What bills do I have?" reaches inventory through "do I
have"; debts, chores, the budget summary; completion phrasing).

**Next, in order (`docs/design/CONCEPT_AUDIT.md`'s build list):**
1. Onboarding (create your account on first start), Profile and Settings
   pages. This is Phase 2's first step.
2. Photos of things (assets, recipes, properties).
3. Skills and Missions like the concept.
4. The Real Estate detail panel.
5. Strip icons.
6. Weather (needs Zac's OK).
7. The net-worth trend.

Then the rest of Phase 2 (`docs/PHONE_FIRST_PLAN.md`): Android notifications, speech and battery, background checks, backup, an on-phone model for Talk, faster starts. Keep the iPhone path open.

**Now (2026-10-06, DEC-0017, approved): the web becomes all of MIA.**
Track it in `docs/WEB_PARITY.md`. Done: the shared frame (`web/shell.js`)
the Dashboard (`core/web_surfaces.py`, `/api/shell`,
`/api/dashboard`), the Apps page (`/api/apps`), Home as MIA herself
(Muse's orb + chat) and the ⋯ menu. Next, each one a full engine API (every read and every
add/edit/delete/complete as an action kind in `core/actions.py`) plus a
working screen on the frame, for Muse to restyle:
1. ~~Money~~ **done 2026-10-06** (`web/money.html`; bank connect/sync
   stays on the PC: it needs the vault passphrase).
2. ~~Garage + Maintenance~~ **done 2026-10-06** (plus Property,
   Greenhouse and the asset page; sensor graphs on its reading tiles and parts per asset done 2026-11-07).
3. ~~Missions, Skills, Character~~ **done 2026-10-06** (closes H-0013;
   still to do: character art; the tree's lines were drawn 2026-11-07).
4. ~~Kitchen, Workout, Real Estate~~ **done 2026-10-06** (Zac asked for
   them next; still to do: recipe ratings and photos, rest timer and
   guided sessions, depreciation and selling a property).
5. Photo fields for assets, recipes and properties (Q-0014, Muse said yes; recipes 2026-10-16, assets and properties 2026-11-07: done),
   stored in each person's data folder, never `web/img/` (that's the public repo).
6. Calendar, Notes, Inbox, full Assistant chat; then the rest of the 59 rows.
Ctrl+K search on the web: built 2026-11-07 (core/web_search.py).

**Direction (2026-10-01):** keep perfecting MIA for personal use, but
built for any person or household, not just you. The youth/school
initiative is parked (`docs/future/MIA_YOUTH_INITIATIVE.md`). Then
(2026-10-01) you asked to approach MIA as if hundreds of people may use
it, and went with Claude's recommendations. The plan, in order:

- **Stage 1, accounts and households: built** (ROADMAP "People and
  ownership", steps 1 and 2). Email sign-in with a recovery code,
  each account its own household, joining with a member's password,
  per-person settings, notifications, workouts and Classroom.
- **Stage 2, MIA asks and each person's Apps screen: built** (ROADMAP
  step 3). New accounts get MIA's setup questions; focuses (Personal,
  Home & Family, Homestead, Business, Student) order and tuck away apps
  per person without blocking any. Settings → My Apps; Modules → Hide
  from my Apps; or ask MIA ("switch me to student mode").
- **Stage 3, email drafts: built** (ROADMAP step 4). "Write an email to
  pat@example.com about the faucet": a draft window with Send (only when
  you press it), Copy, or your mail app; a card on the phone's web app.
  Sending is optional and per person (Settings → Sending Email; your own
  address, not the inbox mailbox). Follow-ups **built** (2026-10-01): the
  Android app's "Email drafts" (Send, Copy, Mail app, Discard), and
  addressing by name (People & Pets has an email field; household members
  by their sign-in email; "Pat's email is ..." remembers it).
- **Stage 4, country-aware crisis lines and currency: built** (ROADMAP
  step 5). US, Canada, UK, Ireland, Australia, New Zealand; elsewhere
  general advice and findahelpline.com. Settings → Support & Safety.
- **Stage 5, your data and undo: built** (ROADMAP step 6). Export and
  delete your account, "undo that", "why did you tell me that?", "stop
  telling me about ...", and Settings → Check My Setup. The accounts plan
  is complete.
- **MIA's installer: built** (ROADMAP step 7): `bash install.sh` on
  Linux/Pi (`--kiosk` for a Pi), double-click `install.bat` on Windows.
- **Imports: built** (2026-10-01): Settings → Import from Another App
  (.ics calendars, .vcf contacts, bank .csv statements).
- **Today: built** (2026-10-01): a Today card on Home, a Today tab on
  the phone, "what's on today?".
- **Quick capture: built** (2026-10-01): the "✚" in the header or
  Ctrl+Shift+Space.
- **Private budget: built** (2026-10-01): Budget → "Keep my money
  private...".
- **Ownership marks: built** (2026-10-01): "Belongs to" on vehicles,
  tools and appliances; "the truck is mine", "whose mower is it?".
- **Accessibility: built** (2026-10-01): Settings → Accessibility (text
  size, high contrast), Ctrl+Shift+R reads the screen aloud.
- **Child accounts: built** (2026-10-01): Add User → "This is a
  child's account"; kid-friendly apps only, no money or admin tools,
  the Assistant speaks simply, the safety reply also asks them to tell
  an adult. A child's journal stays private to them.
- **Open question for the owner:** should MIA also tell a child's
  parent when the safety floor triggers for the child? Today it does
  not (it tells the child to talk to an adult right away). Decide and
  tell Claude.
- **Starter sets: built** (2026-10-01): Home & Family, Homestead,
  Student, Personal, Business, Fitness; offered at the end of the setup
  questions, in Settings → My Apps, and by asking MIA.
- **Next in this line:** a real Habits module.


1. **Fix whatever the Plaid and phone-voice tests turn up.** Both were
   built without being able to reach Plaid or a real phone.
2. **Phone voice, phase 2, the rest.** Built (2026-09-28): phone
   conversations in the desktop's History, desktop screens refreshing
   after phone-made changes, and per-turn timings ("heard 1.2s ·
   thought 3.4s · spoke 0.8s"). **Left: faster replies**, waiting on your
   timings from a real drive: the slow stage decides the fix (streaming
   the model's words, speaking the first sentence early, or a faster
   speech-to-text model). Plus whatever your first real use turns up.
   Also built today: **sorting bank charges to your businesses** (Budget →
   Bank Sync → Review Business Tags; set up your businesses under Summary
   → Manage Entities first).
3. ~~Cognitive Extension, slice B: "Remember Why"~~ **built**
   (2026-09-27). Try it: Part 6 of `docs/SETUP_GUIDE.md`. Both follow-ups
   are **built** (2026-09-28): MIA asks which kind of support you want
   when you sound worn down (and learns your usual answer), and "remind
   me why" works on the headless Core voice loop too.
4. ~~Cognitive Extension, slice C: "Know when to speak"~~ **built**
   (2026-09-27): one gate for every unprompted message, 5/day, no quiet
   hours. The opt-in weekly journal reflection is **built** (Settings →
   When MIA Speaks Up), and so are offline/back-online notices with "remind
   me when we're back online" (2026-09-28). "Learning from being ignored"
   is **built** too: 3 of the last 4 of a kind dismissed → a 2-week break
   from that kind (Settings or "you can tell me about ... again" ends it).
   Slice C is complete.
5. **Fix what the live conversation check turns up** (now 215 cases,
   including Workout, People & Pets, Household, Classroom, and 7
   personal-mode cases). ("Propose, you confirm" updates from things
   mentioned in passing are **built**, 2026-09-28: try "the mower got a
   new battery today, $120" and answer "yes".)
6. **Cognitive Extension, slice D: Contextual Presence** (after the
   Android app): Places, geofenced transitions sent from the phone,
   Welcome Home, "you're at Lowe's, want the materials list?". Then
   slice E, Life Runway.
7. **Claude Design direction → new theme** (after you bring designs back).
8. ~~Finance, #2: homestead build and tool costs~~ **built**
   (2026-09-28): expenses tagged to builds and tools, build budgets,
   tool cost of ownership and cost per hour, Budget → Builds & Tools,
   five Assistant tools. Try it: Part 7 of `docs/SETUP_GUIDE.md`.
9. ~~Finance, #3: mower business-use write-off~~ **built**
   (2026-09-28): business-use log, hour-meter totals, worksheet with PDF
   (Budget → Builds & Tools). Follow-ups **built** (2026-09-28): the
   Business Report's "Equipment business use" section, and vehicles in
   miles with the standard mileage figure (enter each year's IRS rate
   in the worksheet).
10. ~~Finance, #4: money on your phone~~ **built** (2026-09-28):
   `/api/finance/summary`, a Money tab in the web app, Show money in the
   Android app. Read-only by design. Your finance sequence (debts →
   builds and tools → business use → phone) is complete.
11. ~~Textbook tutor and document inbox~~ **built** (2026-09-28). Try
   them: Part 10 of `docs/SETUP_GUIDE.md`. Follow-ups, roughly in order:
   - ~~reading photos and scans~~ and ~~"Share to MIA" on Android~~
     **built** (2026-09-28): Tesseract OCR in the background (install
     `tesseract-ocr`, Part 1a), Share → MIA inbox in the Android app;
   - the model's help on messy manuals (propose extra schedule steps,
     still confirmed by you), and updating an item's details (model,
     serial, warranty end) from its documents;
   - meaning-based search for textbooks (embeddings), so "why do
     breakers trip" finds a passage that never uses those words;
   - ~~a receipt's line items~~ **built** (2026-09-28): kept on the
     expense; "what did I buy for the greenhouse?". Later: splitting one
     receipt across two builds.

## 3. Ideas parked for later (need their own planning pass)

- **MIA on Zac's Amazon Echo** (Zac, 2026-11-08: "connect to my amazon echo later over wifi or something and wipe it
  and put MIA on it"). Device identified 2026-11-08: a **1st-gen Echo Show** (the 7" screen model, 2017; "Snow" is
  the white colour), Fire OS 5.5.6.9, serial G000 MW04 7422 0PPK. Findings:
  - **Model confirmed by Zac 2026-11-08: the 7" rectangular wedge = the original 2017 Echo Show, Intel Atom
    x5-Z8350.** This is the dead-end chip. The only Echo unlock that exists (amonet, a MediaTek bootrom exploit) does
    not touch Intel, and no root or custom ROM has ever been published for this model — the XDA request thread is
    only speculation. Its locked, signed Intel bootloader means there's no exploit to run even if bricking is fine.
  - **Wiping it / custom ROM is not realistic for this model.** The sideload exploits that exist (XDA "Checkers"/
    "Crown", amonet) are for the MediaTek 2019 Echo Show 5/8, Echo Spot and Echo Dot 2nd gen — not this one.
  - **Stock sideload is blocked too.** The 1st-gen Echo Show has a hidden developer menu (tap the serial in Device
    Options), but community reports say it has no ADB option and no "unknown sources" toggle, so you can't even
    install an APK the normal way.
  - **Its browser is too old for MIA's web UI.** Fire OS 5 ships Amazon Silk on an Android 5.1 engine; MIA's front
    end (modern JS/CSS) won't render on it, so a browser-kiosk pointed at the PC won't work here.
  - **What does work, ranked:** (1) pair it as a **Bluetooth speaker** for MIA on the PC/phone so she speaks through
    it (simple, reversible, no risk; its far-field mic likely won't come back to MIA, only the speaker); (2) retire
    it and give MIA her own voice on the **Raspberry Pi** with a mic array — the clean local-first path (DEC-0015
    step 4). An Alexa skill is out: it sends speech to Amazon's cloud, against local-first.
  - **Three honest paths, Zac to pick (2026-11-08):** (A) use it as-is — pair it as a Bluetooth speaker so MIA speaks
    through it (works today, output only, its far-field mic won't come back to MIA); (B) gut it — since Zac is fine
    bricking it, harvest the 7" panel + speaker + shell and drive them with a Raspberry Pi running MIA's web UI (the
    Echo becomes MIA's body; the salvaged LCD's driver board is the hard part); (C) buy the right chassis — a used
    MediaTek Echo Show 5 or 8 (2019) for ~$30, then amonet → LineageOS → MIA kiosk is the reliable "wall MIA screen".
  - **MIA-side work that helps B and C (and a cheap tablet):** a kiosk/panel view of the web UI — full-screen, big
    clock, due items, Talk — that runs on whatever screen wins. Worth building regardless of the Echo's fate.



- **The ideas list: `docs/future/IDEAS.md`** (Zac, 2026-10-18): future
  features that automate life and save money, each written up the same
  way. First one: an insurance check-up (compare and save). Zac adds to
  it over time; nothing there is approved until he picks it.


## 4. Known loose ends

- **DEC-0126 next stages (Claude):** people are sealed (relationships_people.json, checked 2026-11-09); money waits on the PC's Plaid work (core/budget_manager.py). Was: seal money and people next (add the file names to `at_rest.SEALED`, make their `_load` use `open_text`, grep for other readers of the names first: K-0105), then the rest of PERSONAL_STORES; the phone's Android Keystore; a Settings line showing sealing on/off and the recovery key behind the password. The optional passphrase waits on Zac.
- **1,382 "Finished a book" life events (2026-11-08)** in data/life_events.jsonl from the decorator bug (fixed in 9bb99d47). History is never rewritten, so they stay unless Zac says to clear them.

- **On Zac's PC (2026-10-20):** `pytest` used to save into the real
  `config\config.json`: one run left 49 test profiles (Alex, Faith) and
  made a Faith the active one. Fixed in `tests/conftest.py` (a temp
  config, and the end-of-run guard now covers config.json too); the
  leftover profiles are removed. Windows Update restarted the PC
  overnight (12:22 to 3:01 AM) and MIA only starts at sign-in, so it
  stayed down until Zac signed in. Fix (Zac chose both):
  `pc_stay_up.ps1` (also setup step 6): no restart while signed in or
  6 AM to midnight, and Windows signs in by itself (Sysinternals
  Autologon). Done 2026-10-20: zacrh is now a local account (it was
  a Microsoft account Zac doesn't use) and signs in by itself. Two tests
  fail only here, on unchanged code too: `test_ocr.py::test_unavailable_without_tesseract`
  (Tesseract really is installed) and
  `test_phone_server.py::test_mia_gives_herself_a_console_when_there_is_none`
  (stdout is Windows' `nul`, which says it's a terminal). Something loaded
  llama3.2 onto the graphics card forever earlier that day (the default
  config's model with keep_alive -1), costing ~1 s an answer; it was
  unloaded, and `ollama ps` should show only qwen2.5:14b. Git on the PC
  has no name/email set (Claude commits with `-c user.name=Claude -c
  user.email=noreply@anthropic.com`) and no auto-push hook.

- ~~`tests/test_reference_library_manager.py` fails now and then on Zac's PC~~: found 2026-11-06 (a just-written file's timestamp can run a few milliseconds ahead of time.time() on Windows; the test's quiet period is below zero now).
- Cloud sessions have no auto-push git hook: Claude pushes manually
  after each commit (working as intended).
- ~~`tests/run_module.py` can't open **Household**~~: it wires `recurring_missions` now (2026-11-09).
- One test fails in Claude's cloud sandbox (UTC clock) and looks
  timezone-dependent:
  `tests/test_navigation_module.py::test_sun_moon_summary_for_real_coordinates_has_sensible_shape`.
  It predates this session and probably passes on your computer.
- Accounts: the inbox's email mailbox, the field kit's expedition sync,
  backups and reports still read the device's first household (the main
  `data/` folder). Deleting a profile doesn't tidy an emptied household.
- Plaid: auto/personal loans and lines of credit now become Debts too
  (2026-09-28), but the bank doesn't report their rate or minimum: fill
  those in on the Debts tab. Card payments may show both as an expense
  and on the card; watch for double counting once real accounts sync.
- The Bank Sync tab's intro text about Fidelity needing a support
  ticket may be outdated under Plaid's Trial plan.
