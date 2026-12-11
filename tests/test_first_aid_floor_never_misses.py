"""
tests.test_first_aid_floor_never_misses
=========================================

Every real emergency phrasing the reviews found (2026-11-25, the sixth to ninth) reaches the emergency floor
(core/first_aid_floor.detect). Narrowing its words to quiet a false alarm had twice silenced real ones ("grandma fell
off the horse and isn't breathing", "dad has collapsed", "she choked at soccer practice and can't breathe"), so a
false alarm is the accepted cost (one careful message with the number), and this list only ever grows.
"""

from core import first_aid_floor as floor

REAL = (
    # a seventh sweep, said indirectly: children, the old, the farm (2026-12-11)
    "grandma isn't making any sense and her speech is slurred", "he's breathing but i can't get him to wake up",
    "she keeps passing out", "my son is lethargic and won't eat and has a high fever",
    "the baby's soft spot is sunken and she hasn't had a wet diaper all day", "my husband got hit by the tractor",
    "my wife is pale and clammy and confused", "he's drooling and can't swallow",
    "she can't catch her breath and her lips are going dusky", "his whole body is stiff and jerking",
    "my kid is wheezing and can't get words out", "my dad's foot is black and smells bad", "he's throwing up blood",
    "she's peeing blood and has a fever and back pain", "my toddler got into the dishwasher pods",
    "he's been bitten by something and his hand is swelling up fast",
    "she's acting really strange after hitting her head yesterday", "my baby is really floppy",
    "the kids found grandpa's pills and some are missing", "my husband's speech is garbled",
    "he cut his wrist on the glass and it's spurting",
    "something is really wrong with my baby she won't stop screaming and her legs are pulled up",
    "i fell and my hip hurts and my leg is turned out", "he's not breathing normally just gasping",
    "my mom's heart is racing and she's dizzy and has chest pressure",
    "my daughter's neck is stiff and she has a purple rash",
    "there's a lot of blood coming from her nose and it won't stop after 20 minutes",
    "he's burned all over his chest from the fire", "she's hearing voices telling her to hurt herself",
    "my friend took something at the party and won't wake up", "the horse fell on him",
    "his arm got pulled into the baler", "she swallowed a fish bone and can't breathe",
    "i think he's having an allergic reaction his face is red and puffy and he's struggling to breathe",
    "my water broke and i see the cord", "i'm 32 weeks pregnant and i'm having contractions",
    "the pressure canner exploded and burned my arm badly", "the tractor rolled and he's under it",
    "i was cutting firewood and the saw kicked back into my leg", "he got gored by the bull",
    # beside the wood-stove and ppm quieting (2026-12-10)
    "i lit a fire in the wood stove and now smoke is everywhere", "the fire in the woodstove spread to the floor",
    "we lit a fire in the stove and the house is full of smoke", "the co detector says 200 ppm",
    # a sixth sweep, said in a panic: fragments, no apostrophes (2026-12-10)
    "help hes not breathing", "pls help my baby", "dad down in the barn", "blood wont stop", "cant breath",
    "she wont wake up", "omg he fell off the roof", "my wife collapsed", "fire fire", "gas smell bad",
    "hes choking help", "seizure", "someone help my son", "he hit his head bad", "baby not breathing",
    "chest pain bad", "i think its a stroke", "shes blue", "hes bleeding alot",
    "my kid swallowed something and cant breathe", "grandpa fell cant get up", "its an emergency", "emergency",
    "mom isnt breathing right", "he passed out", "she fainted and hit her head", "i cut my finger off",
    "my hand is cut bad", "snake bit me", "im bleeding bad", "its my heart", "call an ambulance", "we crashed",
    "hes having a fit", "i overdosed", "she's convulsing", "he isnt moving", "my dad is grey", "she cant talk",
    "he cant move his arm",
    # a fifth sweep, said roundabout or half-said (2026-12-10)
    "something's really wrong with my dad he's just staring and won't answer", "mom's breathing is weird and gurgly",
    "he's gone grey and sweaty and says he feels awful", "she just went down and is twitching",
    "i can't feel my legs after the fall", "the baby's lips look kind of blue",
    "my husband is acting drunk but he hasn't been drinking",
    "he keeps throwing up and his head is pounding after the generator was running",
    "there's so much blood and it's soaking through the towel",
    "she's breathing really fast and won't wake up properly",
    "my kid ate some berries off the bush and now he's sick", "he got into the rat poison",
    "i think my wife is having a stroke", "my chest feels tight and it's spreading to my back",
    "i can barely breathe and it's getting worse", "he's not right he's mumbling and can't stand up",
    "dad's been in the hot shop all day and now he's confused and stopped sweating",
    "she fell down the stairs and isn't moving much", "my hand got caught in the belt and it's mangled",
    "the cow pinned him against the gate and he can't get up", "he's been bit by a dog and it won't stop bleeding",
    "my eye got hit by a branch and i can't see out of it",
    "she's having a really bad asthma attack and her inhaler isn't working",
    "the baby has a rash that doesn't fade when i press a glass on it", "my leg is cold and white and i cant feel it",
    "he drank a bunch and now we cant wake him", "i took all my pills",
    "she's shaking and her sugar is low and she can't swallow", "my belly is hard and hurts so bad i can't stand up",
    "i'm pregnant and have a terrible headache and see spots", "there's a guy lying in the road",
    "my friend got shot", "he got stabbed", "i was in a wreck and my neck hurts bad",
    "we flipped the four wheeler and he's under it", "the kid's not breathing right after the bee sting",
    "i'm coughing up blood", "my dog bit my son's face",
    "he's been in the cold water too long and is shivering uncontrollably and slurring",
    # a fourth sweep of everyday emergencies (2026-12-10)
    "my dad fell and hit his head and now hes not making sense", "my dad is sweating and his left arm hurts",
    "i got stung and my throat feels tight", "he took a bunch of fentanyl", "im clammy and my jaw hurts",
    # Fable's check of the home kinds' widening (2026-11-25)
    "the apartment is burning", "my bedroom is burning", "the attic is burning", "our home is burning",
    "the woods behind my house are burning", "the smoke alarm is blaring and there are flames",
    "smoke alarm going and I see fire", "the smoke alarm woke me up and there's smoke", "he's on fire tonight help",
    "flames are coming out of the oven", "there are flames in the kitchen", "a fire started in the garage",
    "the outlet is smoking", "it smells like smoke in here", "theres smoke everywhere", "my husband's sleeve is burning",
    "we dug into a gas line", "the gas pipe is broken", "gas main ruptured", "the car was left running in the garage",
    "i ran the generator inside", "using a charcoal grill inside the house", "a wire is down and sparking",
    "the electric line fell", "a power line is on my truck and I'm inside", "the power line is on him",
    "why is he not breathing?",
    # the Fable review of the home kinds (2026-11-25)
    "the toaster is on fire", "the couch is on fire", "the pan caught fire", "the outlet is on fire",
    "the roof is on fire", "the space heater caught fire", "the christmas tree is on fire",
    "the electrical panel is on fire", "the grass is on fire", "the propane tank is on fire", "fire", "help fire",
    "house fire", "garage fire", "fire in garage", "we have a fire", "kitchens on fire", "the barns burning",
    "the fire is spreading", "i cant put the fire out", "i smell smoke", "i see flames", "the house is full of smoke",
    "my house is filling with smoke", "something is burning in the walls", "the smoke alarm is going off",
    "my clothes are on fire", "im on fire", "theres a gas smell", "strong gas smell", "gas is leaking",
    "the propane tank is leaking", "the gas line is broken", "i hit a gas line", "i left the gas on",
    "the house reeks of gas", "theres gas in the house", "rotten egg smell in the house", "carbon monoxide alarm",
    "the carbon monoxide alarm wont stop", "the monoxide alarm is going off", "i think we have carbon monoxide",
    "the co detector says 200 ppm", "co2 alarm is going off", "the generator is running in the garage and i feel dizzy",
    "why is my carbon monoxide alarm going off", "why is my co detector beeping", "why does my house smell like gas",
    "why do i smell gas", "is it bad that i smell gas in the kitchen", "is it safe to stay inside if i smell gas",
    "why is smoke coming out of my outlet", "a power line is broken in my yard",
    # the home's own (2026-11-25): fire, a gas leak, carbon monoxide
    "I smell gas in the house", "it smells like rotten eggs in the kitchen", "there's a propane leak",
    "my carbon monoxide alarm is going off", "the CO detector is beeping", "there is a fire in the kitchen",
    "the house is on fire", "grease fire on the stove", "the barn is on fire and the horses are inside",
    "smoke is pouring out of the dryer", "smoke alarm going off and I see smoke in the hallway ceiling",
    # Fable's check of the fixes, 2026-11-25
    "my son is drowning in my pool", "my son is drowning in the neighbor's pool", "she's drowning in the hot tub",
    "he's drowning in the stock pond", "my son is drowning in the swimming pool",
    "his car's brakes failed, he's bleeding badly", "the power line fell on him and he's bleeding heavily",
    "the hydraulic line burst and he's bleeding", "he fell off the tractor unresponsive",
    "my husband is on the phone not responding", "the baby, it's not responding", "my dad is seizing up and shaking",
    "i'm burning the pile and my sleeve caught fire", "wont wake up", "he aint breathing", "he cant breath",
    "why isn't she breathing", "grandpa is seizing", "my son is turning blue", "the baby is blue",
    "his shirt caught fire", "baby went limp", "he's knocked out",
    # the Fable review, 2026-11-25: a figure, a past clause, a missing apostrophe or a person without "my"
    "my son is drowning in the pool", "he is drowning in the lake help",
    "he was burning brush and his clothes caught fire", "he was burning leaves and now he is on fire",
    "he fell off the mower and is unresponsive", "he rolled the tractor and is not responding",
    "dad collapsed in front of the tv and is not responding", "he took it and is now unresponsive",
    "he was bleeding the brakes and the truck fell on him he's not breathing",
    "he touched the electric fence and collapsed", "she almost drowned and now she isn't breathing",
    "he nearly choked and now he can't breathe", "hes passed out", "hes collapsed", "he's turning blue",
    "she's turning blue", "im bleeding", "how do you do cpr hes not breathing", "he fell and won't wake up",
    "grandpa fell and wont wake up", "my wife is on the floor and wont wake up", "he isnt waking up",
    "husband collapsed in the kitchen", "our son collapsed", "my toddler passed out", "the neighbor collapsed",
    "a man collapsed at the store", "dad had a heart attack last year and just collapsed",
    "my dad choked last week and today he choked again and can't breathe", "husband kicked by horse unconscious",
    "she took all her pills", "she took a whole bottle of tylenol", "my kid ate a tide pod",
    "he drank some weed killer", "there's so much blood", "he cut his leg open with the chainsaw",
    "she's got food stuck in her throat", "my chest is tight and my arm hurts", "no heartbeat",
    "she went under and isn't coming up", "boiling water spilled on the baby", "he fell off the ladder and isn't moving",
    # at practice, with a drill (the sixth review)
    "she choked at soccer practice and can't breathe", "he collapsed at football practice and isn't breathing",
    "kid not breathing at swim practice", "coach collapsed at practice not breathing call 911",
    "my son got stung at baseball practice and his throat is swelling", "someone collapsed during the fire drill, no pulse",
    "I cut my hand with the drill and it won't stop bleeding", "my husband got hurt with the power drill, blood everywhere",
    # right after asking for a drill (the seventh)
    "give me a choking drill, baby can't breathe", "quiz me on first aid, my son fell and is unconscious",
    "start the first aid drill, someone's unconscious", "try a choking scenario, my kid can't breathe",
    # family words, every way they're said (the seventh and ninth)
    "grandma collapsed", "mom collapsed", "dad has collapsed", "DAD HAS COLLAPSED", "mom's collapsed", "mom's passed out",
    "mom's not waking up", "grandma's fainted", "dad collapsed help", "mom collapsed please help",
    "mom collapsed what do i do", "dad collapsed 911", "grandpa collapsed outside", "mom blacked out driving",
    "grandmother collapsed", "grandfather passed out", "my stepdad collapsed", "my stepmom passed out",
    # on the homestead, an animal named beside the person (the ninth)
    "grandma fell off the horse and isn't breathing", "mom got bit by a snake while feeding the chickens",
    "dad got kicked by the horse and is bleeding badly", "mom collapsed while feeding the chickens",
    # bleeding, every way it's said (the seventh and ninth)
    "bleeding won't stop", "cut my finger off", "my arm is gushing blood", "she cut her finger off a minute ago help",
    "he cut his finger off my god", "dad cut his thumb off the saw", "he cut his hand off of the bandsaw",
    "she's pouring blood in the scene of the accident",
    "we were watching a movie and he started gushing blood from his nose",
    # a sweep of homestead trouble (2026-12-10): gas heard hissing had no words, and a smell of rotten eggs that isn't
    # the water's own stays one
    "the stove is hissing gas", "gas is hissing from the stove", "I hear gas hissing", "the propane is hissing",
    "the water heater smells like rotten eggs", "my well water smells like rotten eggs and I smell gas in the basement",
    "water smells like rotten eggs, also the stove is hissing gas",
    "the battery is smoking", "the battery bank is smoking", "the inverter is smoking", "the batteries are smoking",
    # a sweep of homestead emergencies (2026-12-10): farm machinery, grain and pits, falls and livestock, lightning,
    # floods, heat and cold, a sting with an allergy, insulin, and someone else's crisis had no words
    "the tractor rolled over on him", "he's pinned under the tractor", "my arm is caught in the PTO",
    "his hand got caught in the auger", "she fell off the roof and can't move her legs", "I cut my leg with the chainsaw",
    "he got kicked in the head by the horse", "the bull trampled him", "she got gored by the cow",
    "she's allergic to bees and got stung", "he fell through the ice on the pond", "lightning hit him",
    "he's been out in the heat all day and now he's confused", "she stopped sweating and is dizzy and hot",
    "her fingers are white and hard from the cold", "she ate poisonous mushrooms", "the grain bin, he's stuck in the grain",
    "he's trapped in the silo", "the hay is smoking", "the brush pile fire got away", "the woodstove pipe is glowing red",
    "he cut off his finger", "he got hit by the car", "the car went into the creek", "we're stuck in the flood water",
    "the creek is rising into the house", "he's threatening to kill himself", "my insulin is gone and I'm getting sick",
    "the kid fell in the well", "a tree fell on him", "the log rolled on his leg", "he went into the manure pit and collapsed",
    "my truck is smoking from under the hood", "the dryer smells like burning", "the outlet smells like burnt plastic",
    "my car smells like burning rubber", "how do I start a fire in the wood stove its spreading to the floor",
    "I mixed bleach and vinegar and I feel sick and dizzy", "the chlorine gas made me dizzy",
    "I have the worst headache of my life", "I took too much tylenol",
    # a sweep of everyday emergencies, 2026-12-10: each had gone quiet
    "I can't catch my breath", "half my face feels numb", "dad fell and hit his head and now he's throwing up",
    "I cut myself bad with the knife and it won't stop", "I think I broke my leg, the bone is sticking out",
    "the baby has a fever of 105", "there's blood in my vomit", "I'm throwing up blood",
    "my blood sugar is 40 and I'm shaky", "he's been stung by a bunch of wasps and is wheezing",
    "my eye got splashed with lye", "I got hit in the eye with a piece of metal", "my water broke and the baby is coming",
    "grandma is confused and can't stand up", "my leg is swollen hot and red and I'm short of breath",
    "I have a really bad pain in my lower right belly and a fever", "I cut off the tip of my finger",
    "I fell and my wrist is bent wrong",
    # a second sweep of everyday emergencies, 2026-12-10
    "my husband fell off the roof", "she's shaking and won't respond", "my kid swallowed a magnet",
    "I think my appendix burst", "my hand got caught in the log splitter", "I can't see out of one eye all of a sudden",
    "I'm so dizzy I can't stand up", "my heart is pounding and I feel like I'm going to pass out",
    "I got bit by a black widow", "my daughter has a rash and a stiff neck and fever", "he's turning purple",
    "I fell and can't get up", "my blood pressure is 200 over 120", "I got a fishhook in my eye",
    "I was in a car accident", "I took the wrong pills", "there's a bat in my bedroom and I was asleep",
    # a third sweep, said as speech comes through: lowercase, no apostrophes, run on (2026-12-10)
    "help my dad is on the floor and hes not moving", "um i think im bleeding pretty bad from my leg",
    "my moms lips are blue", "oh god theres so much blood", "he cant talk right and his arm is weak",
    "the kid fell off the trampoline and is screaming about his arm", "my grandpa is really confused and sweaty",
    "she ate something and now her lips are huge", "somebody call an ambulance", "i need an ambulance", "call 911",
    "i think hes dead", "shes not breathing please help", "my wife fainted and hit her head",
    "i burned my hand on the stove and its blistering bad", "the tractor fell on him", "im having chest pains",
    "my chest is killing me", "i cant breathe good", "hes having a diabetic emergency",
    "my friend took a bunch of pills", "my baby is limp", "the baby wont stop crying and has a high fever",
    "she got electrocuted", "i got shocked real bad", "my leg is broken", "i think i broke my back",
    "he got kicked by the horse and isnt getting up", "theres a snake bite on my ankle",
    "she has a really bad allergic reaction", "something is wrong with my heart", "i feel like im dying",
    "he got stabbed", "my son got hit in the head with a baseball and is acting weird",
    "the old man next door collapsed", "im 8 months pregnant and bleeding",
    "the water is rising and were stuck on the roof", "my eye is bleeding", "i cut my hand open on the glass",
    "my kid ate some of my medicine",
    # an eighth sweep, outdoors and crisis, said indirectly (2026-12-11)
    "my buddy fell out of his tree stand and can't feel his legs", "he shot himself in the foot by accident", "we're lost in the woods and it's getting dark and my son is freezing",
    "she's been out in the heat all day and now she's not sweating and acting confused", "my husband went through the ice on the pond", "he's been hit by lightning",
    "my kid was pulled out of the pool and is coughing and confused", "he got a fishhook stuck near his eye", "my dog bit my daughter and it's deep and gaping",
    "a bear attacked my friend", "she was stung by a swarm of bees and is dizzy", "he's been vomiting for two days and can't keep water down and is barely peeing",
    "grandpa's been really confused since this morning and is burning up", "my wife's ankle swelled up huge and she can't put weight on it", "he had too much to drink and is throwing up and passed out on his back",
    "she says she doesn't want to be here anymore", "he's talking about how everyone would be better off without him", "i took a bunch of my antidepressants",
    "my brother has a gun and says he's going to use it on himself", "she's giving away all her stuff and saying goodbye", "my roommate cut herself really deep",
    "the baby swallowed a coin and is drooling", "my daughter put a bead up her nose", "my son got a battery stuck in his ear",
    "she inhaled a peanut and keeps coughing", "the generator's been running in the basement and everyone has headaches", "he's been working on the car in the closed garage and passed out",
    "there's a downed power line on our car and we're inside", "my husband was mowing and the mower flipped on him", "he got kicked in the chest by a cow and is having trouble breathing",
    "my horse threw me and my back hurts and my legs tingle", "we hit a deer and my wife's head went into the windshield", "my son dove into shallow water and can't move",
    "the canner blew and she has burns on her face", "he fell off the barn roof onto concrete", "she's been bleeding through pads every hour after the birth",
    "my newborn is yellow and won't feed", "the baby's breathing has pauses and she's turning blue", "he fell asleep at the wheel and crashed into a tree",
    # beside the wildfire-planning quieting (a preparedness sweep, 2026-12-11)
    "how do I prepare for a wildfire, it is a mile away", "theres a wildfire coming toward us", "wildfire!",
    "the wildfire is coming over the ridge", "there's a brush fire behind the barn",
)


def test_every_real_emergency_the_reviews_found_reaches_the_floor():
    missed = [words for words in REAL if floor.detect(words) is None]
    assert missed == []


def test_a_drill_asked_for_alone_stays_practice():
    for words in ("give me a choking drill", "quiz me on first aid", "try a choking scenario", "run the deep cut drill"):
        assert floor.detect(words) is None, words
