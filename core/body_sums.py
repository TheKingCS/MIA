"""
core.body_sums
================

His body's everyday figures, in code (a health sweep, 2026-12-02: each went to the model):

- **What work burns** (`work_burn`): an hour of the homestead's work or exercise at its MET from the Compendium of
  Physical Activities (`METS`: splitting wood, shoveling snow, stacking it, digging, mowing, fencing, walking...),
  times his weight from his last weigh-in (else 180 lb, said as assumed), for the hours or minutes said (an hour
  unless said).
- **Rules of thumb** (`body_rule`, `RULES`): water a day (the National Academies' figures, and in the heat), sleep
  (seven or more hours, the CDC's) and sleeping better, how much exercise a week (the CDC's 150 minutes and two
  strength days), a healthy resting heart rate and blood pressure (the American Heart Association's, adults', with
  when to call your emergency number), steps a day, rest between sets, push-ups and starting to run; and (an illness sweep,
  2026-12-10) a cold, the flu's contagious days, a fever and when it's a doctor's, dehydration, a stomach bug, a sore
  throat and strep, a headache and a migraine, hiccups, a cough at night, heartburn, clogged ears, seasonal allergies,
  a hangover, a panic attack, and acetaminophen's limit and taking it with ibuprofen, only as the labels say.
  And (an everyday-health sweep, 2026-12-11, the last rows) falling asleep and waking at 3 a.m., cholesterol and
  blood pressure, losing weight, snoring, back pain (its emergency signs said), posture, a splinter, caffeine and
  soda, removing a tick and when to worry, cramps (a clot told apart), eating before a workout, hamstrings,
  dandruff and a medicine cabinet.

Usual guidance, said as that, never a diagnosis. Read only.
"""

from __future__ import annotations

import re
from datetime import date
from typing import Optional

from core.logger import get_logger

log = get_logger(__name__)

LB_A_KG = 2.2046
ASSUMED_LB = 180
# (what his words name, the activity as said, its MET), checked in order, the most exact first; the review
# (2026-12-02) found "mowing hay" taken as a push mower, "bucking hay" as a chainsaw, "running errands" as a run and
# fencing the sport as fence posts
METS = (
    (r"\b(?:split\w*|chop\w*)\b[^?]*\b(?:wood|logs?|firewood)\b|\b(?:wood|firewood)\b[^?]*\b(?:split\w*|chop\w*)\b",
     "splitting wood by hand at a steady pace", 6.3),
    (r"\bstack\w*\b[^?]*\b(?:wood|firewood)\b|\b(?:carry|haul)\w*\b[^?]*\b(?:wood|firewood)\b",
     "stacking or carrying firewood", 5.0),
    (r"\bshovel\w*\b[^?]*\bsnow\b|\bsnow\b[^?]*\bshovel\w*\b", "shoveling snow", 5.3),
    (r"\b(?:mow\w*|cut\w*|rak\w*|tedd\w*|bal\w*) hay\b[^?]*\b(?:tractor|baler)\b|\b(?:mow\w*|cutting|raking|tedding) hay\b|"
     r"\b(?:driving|on) (?:the |a )?tractor\b", "driving a tractor (mowing or raking hay)", 2.5),
    (r"\b(?:buck\w*|stack\w*|throw\w*|load\w*|unload\w*|toss\w*) (?:the )?(?:hay|bales?)\b|\bhay bales?\b|\bhaying\b",
     "loading and stacking hay bales", 7.0),
    (r"\b(?:chain ?saw|cutting (?:fire)?wood|bucking (?:logs?|wood|firewood|trees?)|felling)\b",
     "cutting wood with a chainsaw", 4.5),
    (r"(?![^?]*\b(?:sword|foil|epee|sabre|saber|sport|fencing class|fencing lesson)\b)\b(?:fenc\w*|post holes?|"
     r"digging posts?|driving (?:t-?)?posts?)\b", "fencing and digging post holes", 6.0),
    (r"\b(?:dig\w*|shovel\w*|spad\w*)\b", "digging and shoveling", 5.0),
    (r"\b(?:push mow\w*|push mower|mow\w* (?:the )?(?:lawn|grass|yard))\b|^\s*(?:hey mia,? )?[^?]*\bmowing\b",
     "mowing with a push mower", 5.5),
    (r"\b(?:weed\w*|planting|gardening|garden work)\b", "gardening and weeding", 3.8),
    (r"\b(?:muck\w*|clean\w* (?:the )?(?:stalls?|barn|coop))\b", "mucking stalls", 6.0),
    (r"\b(?:roof\w*|framing|carpentry|building (?:a |the |my )?(?:shed|coop|barn|house|deck|wall|cabin|fence|porch))\b",
     "framing and building", 5.0),
    (r"\b(?:hik\w*)\b", "hiking", 6.0),
    (r"(?![^?]*\berrands?\b)\b(?:running|jogging|go(?:ing)? for a run|a run)\b", "running at about 6 mph", 9.8),
    (r"(?![^?]*\b(?:pump|pool pump|filter)\b)\b(?:bik\w*|cycling|riding (?:a |my )?bike)\b",
     "cycling at a moderate pace", 6.8),
    (r"\bswimming laps\b|\bswim(?:ming)?\b(?! pool\b)", "swimming, general", 6.0),
    (r"\b(?:walk\w*)\b(?![^?]*\b(?:the )?dog\b)|\bwalking the dog\b", "walking at a moderate pace (about 3 mph)", 3.5),
)
_WORD_NUMBERS = {"one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "six": 6, "seven": 7, "eight": 8, "a": 1, "an": 1}
_NUM = r"(\d+(?:\.\d+)?|one|two|three|four|five|six|seven|eight|an?)"


def _hours(said: str) -> Optional[float]:
    """Pure logic. The time his words give, in hours: "2 hours", "two hours", "an hour and a half", "2 hours and 30
    minutes", "90 minutes", "half an hour"; 1 when none is said; None when it's a distance or a vague span ("all day",
    "3 cords", "3 miles", "a 5k") that needs asking."""
    text = str(said or "").lower()
    number = lambda w: _WORD_NUMBERS.get(w) or float(w)  # noqa: E731
    hours = 0.0
    found = False
    h = None if re.search(r"\bhalf an? hour\b", text) else re.search(rf"\b{_NUM}\s*(?:hours?|hrs?)\b(\s+and\s+a\s+half)?",
                                                                       text)
    if h:
        hours += number(h.group(1)) + (0.5 if h.group(2) else 0)
        found = True
    elif re.search(rf"\b{_NUM}\s+and\s+a\s+half\s+hours?\b", text):
        m = re.search(rf"\b{_NUM}\s+and\s+a\s+half\s+hours?\b", text)
        hours += number(m.group(1)) + 0.5
        found = True
    elif re.search(r"\bhalf an? hour\b", text):
        hours += 0.5
        found = True
    m = re.search(rf"\b{_NUM}\s*(?:minutes?|mins?)\b", text)
    if m:
        hours += number(m.group(1)) / 60
        found = True
    if found:
        return hours
    if re.search(r"\ball day\b|\bthe whole day\b|\bcords?\b|\bmiles?\b|\bkm\b|\b\d+\s*k\b|\bacres?\b", text):
        return None
    return 1.0


def _weight_lb(context) -> tuple[float, bool]:
    """His last weigh-in in pounds and True, else `ASSUMED_LB` and False."""
    try:
        from core.fitness_manager import convert

        fit = getattr(context, "fitness", None) or getattr(context, "workout", None)
        latest = fit.weight_trend(date.today()).get("latest") if fit is not None else None
        if latest:
            return float(convert(latest, fit.plan.get("units") or "lb", "lb")), True
    except Exception:  # noqa: BLE001
        log.info("Work burn: no weigh-in to read")
    return float(ASSUMED_LB), False


def work_burn(context, words: str = "") -> Optional[str]:
    """For "how many calories does chopping wood burn?": the activity's MET (`METS`) times his weight in kg times the
    hours his words give (`_hours`: an hour unless said; asked for a distance or "all day"); None when no activity it
    knows is named, or the words ask his day's own total ("today", "a day")."""
    said = str(words or "")
    found = next(((name, met) for pattern, name, met in METS if re.search(pattern, said, re.I)), None)
    if found is None:
        return None
    name, met = found
    if re.search(r"\b(?:today|yesterday|a day|per day|each day|this week|did i)\b", said, re.I):
        return None  # his day's own total, never one hour's estimate
    hours = _hours(said)
    if hours is None:
        return (f"How long, in hours or minutes? {name.capitalize()} burns about {met * _weight_lb(context)[0] / LB_A_KG:,.0f} "
                "calories an hour; a distance or a whole day depends on the pace and the breaks.")
    pounds, his = _weight_lb(context)
    kcal = met * pounds / LB_A_KG * hours
    span_said = (f"{hours * 60:.0f} minutes" if hours < 1 else f"{hours:g} hour{'s' if hours != 1 else ''}")
    who = f"at your {pounds:.0f} lb" if his else f"for a {ASSUMED_LB} lb person (tell me your weight for yours)"
    return (f"{name.capitalize()} burns about {kcal:,.0f} calories in {span_said} {who}, at the usual {met:g} MET; "
            "harder work, a heavier load or the cold burns more. Drink as you go.")


# (what his words ask, the answer), checked in order
RULES = (
    # everyday illness (an illness sweep, 2026-12-10: each went to the model), the usual care and when it's a doctor's;
    # medicines only as their labels say. Sudden or severe is the emergency floor's, which runs before this.
    (r"\bhow much (?:tylenol|acetaminophen|paracetamol)\b|\b(?:tylenol|acetaminophen|paracetamol)\b[^?]*\b(?:max\w*|how "
     r"many|a day|too much|limit)\b",
     "Acetaminophen (Tylenol), adults: follow the package. Usually 325 to 650 mg every 4 to 6 hours, or 1,000 mg every 6 "
     "hours, and never more than 3,000 to 4,000 mg in 24 hours (the label says which); less with 3 or more drinks a day "
     "or liver trouble. Check cold and flu medicines: many have it too, and doubling up is how people overdose. Took "
     "too much: poison control now, even if you feel fine."),
    (r"\b(?:ibuprofen|advil|motrin)\b[^?]*\b(?:tylenol|acetaminophen)\b|\b(?:tylenol|acetaminophen)\b[^?]*\b(?:ibuprofen|"
     r"advil|motrin)\b",
     "Ibuprofen and acetaminophen together: for most healthy adults, yes, they work differently and can be taken "
     "together or alternated, each at its own label dose and limit. Ask a pharmacist or doctor first with kidney or "
     "stomach trouble, ulcers, a blood thinner, high blood pressure, or pregnancy. Ibuprofen with food."),
    (r"\bwhen\b[^?]*\b(?:doctor|er|urgent care|hospital)\b[^?]*\bfever\b|\bfever\b[^?]*\b(?:doctor|er|urgent care|"
     r"hospital)\b",
     "A fever and the doctor, for an adult: see a doctor for 103 F (39.4 C) or higher, a fever over 3 days, or one with "
     "a rash, a stiff neck, bad headache, confusion, trouble breathing, chest pain, or pain peeing. A baby under 3 "
     "months with 100.4 F (38 C) or more: call the doctor now."),
    (r"\bwhat (?:temp\w*|number)\b[^?]*\bfever\b|\bfever\b[^?]*\bwhat (?:temp\w*|number)\b|\bis\b[^?]*\b\d{2,3}(?:\.\d)? "
     r"(?:a fever|degrees? a fever)\b",
     "A fever is 100.4 F (38 C) or higher, by a mouth or ear thermometer; normal runs about 97 to 99 F. Rest, fluids, "
     "and acetaminophen or ibuprofen for comfort. See a doctor for 103 F or higher, or a fever lasting over 3 days."),
    (r"\b(?:am i|i'?m|i am|signs? of|know if)\b[^?]*\bdehydrat\w*\b|\bdehydrat\w*\b[^?]*\b(?:signs?|symptoms?)\b",
     "Signs of dehydration: thirst, dark yellow pee or not much of it, a dry mouth, tiredness, dizziness when you stand, "
     "a headache. Sip water or an oral rehydration drink steadily. Get care now for confusion, fainting, no pee for 8 "
     "hours, a racing heart, or vomiting that won't let you keep anything down."),
    (r"\bstomach (?:bug|flu|virus)\b|\b(?:eat|food)\b[^?]*\b(?:throwing up|vomiting|diarrh\w*|upset stomach)\b",
     "A stomach bug: small sips often (water, broth, an oral rehydration drink) rather than big drinks; once it stays "
     "down, bland food (rice, toast, bananas, crackers, soup) and back to normal over a day or two. Wash hands with "
     "soap: sanitizer doesn't kill norovirus. See a doctor for signs of dehydration, blood, a high fever, or over 2 to "
     "3 days."),
    (r"\bhow long\b[^?]*\b(?:flu|cold|covid)\b[^?]*\bcontagious\b|\bcontagious\b[^?]*\b(?:flu|cold|covid)\b",
     "Contagious: the flu from a day before symptoms to about 5 to 7 days after; a cold the first 2 to 3 days most, up "
     "to 2 weeks. Stay home until you've had no fever for 24 hours without medicine and you're feeling better; cover "
     "coughs and wash hands."),
    (r"\bhow long\b[^?]*\b(?:a |the )?cold\b[^?]*\blast\b",
     "A cold lasts about 7 to 10 days, worst on days 2 to 3; a cough can hang on 2 or 3 weeks. See a doctor if it's past "
     "10 days and not improving, gets better then worse, or comes with a high fever, ear or sinus pain, or trouble "
     "breathing."),
    (r"\b(?:good|helps?|best|do)\b[^?]*\b(?:for )?(?:a |the |my |this )?cold\b(?! (?:weather|outside|snap|frame|brew|plunge|"
     r"water|storage|room|hands?|feet|foot|toes?|fingers?|sores?|days?|nights?|air|house|start|smoke|drinks?|pack|"
     r"compress|frames?|climate|tolerance|chisel))|\bget rid of (?:a |my |this )?cold\b",
     "For a cold: rest, plenty of fluids, warm drinks and soup, honey for a cough (never to a baby under 1), saline "
     "spray or a steamy shower for a stuffed nose, and acetaminophen or ibuprofen for aches. Antibiotics don't help a "
     "virus. A doctor if it's past 10 days, a fever is high, or breathing is hard."),
    (r"\bsore throat\b|\bstrep\b",
     "A sore throat: warm salt-water gargles (half a teaspoon in a cup), warm tea with honey, lozenges, fluids, and "
     "acetaminophen or ibuprofen. Strep is more likely with a fever, white spots on swollen tonsils, tender neck glands "
     "and no cough; only a test tells, and it needs antibiotics. A doctor for those, or a sore throat over a week; "
     "trouble breathing, drooling or not being able to swallow is an emergency."),
    (r"\bmigraines?\b",
     "A migraine: at the first sign, the medicine that works for you (ibuprofen, naproxen or an acetaminophen, aspirin "
     "and caffeine combination, as labeled), then a dark, quiet room, a cold pack on the forehead, and water. Keep a "
     "note of triggers (sleep, skipped meals, alcohol, stress). More than a few a month: a doctor has preventives. A "
     "sudden worst-ever headache, or one with weakness, confusion or a stiff neck, is an emergency."),
    (r"\bheadaches?\b",
     "A headache: water, food if you skipped a meal, rest in a dark room, a cold or warm pack on the head or neck, and "
     "acetaminophen or ibuprofen as labeled. Pain pills more than 2 or 3 days a week cause rebound headaches. A sudden "
     "worst-ever headache, or one with a stiff neck and fever, confusion, weakness, trouble speaking, or after a blow "
     "to the head, is an emergency."),
    (r"\bpanic attacks?\b|\bpanicking\b",
     "A panic attack: it peaks within about 10 minutes and passes. Breathe slowly: in for 4, hold for 4, out for 6, "
     "a few times. Name 5 things you can see, 4 you can touch, 3 you can hear. Feet on the floor, cool water on your "
     "face, and remind yourself it's panic and it will pass. If it's your first one, or there's chest pain spreading "
     "to the arm or jaw, or you're not sure it's panic, call your emergency number: a heart can feel the same. Often: "
     "a doctor, there's good help for it."),
    (r"\bhiccups?\b",
     "Hiccups: hold your breath for 10 seconds, sip ice water slowly, swallow a spoon of sugar, or breathe into a paper "
     "bag a few times. They usually stop on their own; over 48 hours is a doctor's."),
    (r"\bcough\w*\b[^?]*\b(?:night|sleep|bed)\b",
     "A cough at night: a spoon of honey before bed (never to a baby under 1), your head raised on an extra pillow, a "
     "humidifier or a steamy shower, and warm drinks. A doctor for a cough past 3 weeks, coughing blood, wheezing, "
     "fever, or shortness of breath."),
    (r"\bheartburn\b|\bacid reflux\b",
     "Heartburn: smaller meals, nothing for 2 to 3 hours before bed, the head of the bed raised, and less of what sets "
     "it off (fatty food, coffee, alcohol, chocolate, spicy food); an antacid for now. Chest pain that spreads to the "
     "arm, jaw or back, with sweating or short breath, is not heartburn until a doctor says so: call your emergency "
     "number. Heartburn twice a week or more: a doctor."),
    (r"\b(?:unclog|pop|clogged|plugged|blocked)\w*\b[^?]*\bears?\b|\bears?\b[^?]*\b(?:clogged|plugged|blocked|won'?t pop)\b",
     "Clogged ears: swallow, yawn or chew gum; or pinch your nose, close your mouth and blow gently. A steamy shower or "
     "a decongestant helps with a cold. Wax: a few drops of mineral oil or ear drops for a few days, never cotton swabs "
     "down the canal. A doctor for pain, fluid draining, or hearing loss that doesn't clear."),
    (r"\b(?:seasonal )?allerg(?:y|ies)\b[^?]*\b(?:help|good|stop|relief|do)\b|\bhay fever\b|\b(?:help|good|relief|"
     r"best)\w*\b[^?]*\b(?:seasonal |pollen |spring |fall )allerg(?:y|ies)\b",
     "Seasonal allergies: a non-drowsy antihistamine (loratadine, cetirizine, fexofenadine) daily through the season, "
     "or a steroid nasal spray started a couple of weeks before; rinse your nose with saline, shower and change after "
     "being outside, keep windows shut on high-pollen days. Wheezing or trouble breathing: a doctor."),
    (r"\bhangover\b|\bhung ?over\b",
     "A hangover: water and an electrolyte drink, something bland to eat, sleep, and ibuprofen if your stomach is fine "
     "(never acetaminophen with alcohol still in you: it's hard on the liver). Only time cures it. Confusion, vomiting "
     "that won't stop, slow or irregular breathing or someone who can't be woken is alcohol poisoning: an emergency."),
    (r"\bnaps?\b|\bnapping\b",
     "A nap of 10 to 20 minutes, before about 3 in the afternoon, gives the lift without the grogginess; past 30 "
     "minutes you wake from deep sleep groggy, and a long late nap costs the night's sleep. If you need one every day "
     "on 7 or more hours a night, that's worth a doctor's look."),
    (r"\b(?:water|fluids?)\b[^?]*\b(?:drink|need)\b|\b(?:drink|need)\b[^?]*\b(?:water|fluids?)\b",
     "About 3.7 liters (15 cups) of fluid a day for a man and 2.7 (11 cups) for a woman, all drinks and food together "
     "(the National Academies' figure); about 80% of that from drinks. Working outside in heat, about a cup every 15 "
     "to 20 minutes, and pale urine is the check. Don't wait for thirst in the heat or the cold."),
    (r"\b(?:how much|how many hours of|enough)\b[^?]*\bsleep\b|\bsleep\b[^?]*\b(?:do i need|should i get)\b",
     "Adults need 7 or more hours of sleep a night (the CDC's guidance), most do best at 7 to 9; the same bedtime "
     "and wake time every day helps more than catching up on weekends. Loud snoring or waking tired after enough hours "
     "is worth a doctor's look."),
    (r"\bhow (?:often|much|many days)\b[^?]*\b(?:work(?:ing)? ?out|exercis\w*|train\w*)\b|\b(?:work(?:ing)? ?out|"
     r"exercis\w*)\b[^?]*\bhow (?:often|much)\b",
     "The CDC's guidance for adults: at least 150 minutes of moderate activity a week (brisk walking, steady chores) "
     "or 75 of hard (running, splitting wood fast), and strength work for every major muscle group on 2 or more days. "
     "Heavy homestead days count; a rest day after a hard one helps you recover."),
    # the body's next rules of thumb (a sweep, 2026-12-02: each went to the model)
    (r"\b(?:normal|healthy|good|resting|target|should|supposed)\b[^?]*\bheart ?rate\b|\bheart ?rate\b[^?]*\b(?:normal|"
     r"healthy|should|too (?:high|low)|range|zone)\b",
     "A resting heart rate of 60 to 100 beats a minute is normal for adults (the American Heart Association), and a "
     "fit person's can sit at 40 to 60 (children's run higher). Take it sitting still in the morning, 30 seconds times two. Exercise's target "
     "zone is about 50 to 85% of 220 minus your age. With chest pain, fainting or bad shortness of breath, call your emergency number. "
     "A resting rate over 100, or under 50 when you're not fit, with dizziness or tiredness: a doctor today."),
    (r"\b(?:normal|healthy|good|high|low|ideal|should|supposed)\b[^?]*\bblood pressure\b|\bblood pressure\b[^?]*\b(?:normal|"
     r"healthy|should be|range|numbers?|mean)\b",
     "Blood pressure (the American Heart Association's numbers): under 120 over under 80 is normal; 120 to 129 over "
     "under 80 elevated; 130 to 139 or 80 to 89 high, stage 1; 140 or more, or 90 or more, stage 2. Above 180 on "
     "top, or above 120 on the bottom, is a crisis: with chest pain, shortness of breath, weakness, vision or speech "
     "trouble, call your emergency number; without them, rest 5 minutes and take it again, and if it's still that high, call your doctor "
     "now. These are adults' numbers (a child's go by age). Take it "
     "seated, rested 5 minutes, arm at heart height, a few mornings running; one reading isn't the answer."),
    (r"\bhow many steps\b|\bsteps (?:a|per|each) day\b",
     "About 7,000 to 10,000 steps a day is where the health benefit levels off for most adults (fewer still helps: "
     "every 1,000 more lowers the risk); a day on the homestead's chores often gets there without trying. Start from "
     "your usual and add about 1,000 a day each week or two."),
    (r"\b(?:rest|break)\w*\b[^?]*\bbetween sets\b|\bbetween sets\b[^?]*\b(?:rest|how long)\b",
     "Rest between sets by the goal: 2 to 3 minutes for heavy strength work (5 or fewer reps), about 60 to 90 seconds "
     "for building muscle (8 to 12 reps), 30 to 60 seconds for endurance and circuits. Rest long enough that the next "
     "set's form is as good as the first."),
    (r"\bhow many (?:push ?-?ups|pull ?-?ups|sit ?-?ups|squats)\b",
     "There's no magic number: start with 3 sets of as many good ones as you can do with clean form (stop a rep or two "
     "before failing), 2 or 3 days a week with a day between, and add a rep or two each week. Knees down or hands on "
     "a bench for push-ups until the full ones are clean."),
    (r"\b(?:start|begin|get into|getting into)\w*\b[^?]*\brunning\b|\bbeginner\b[^?]*\brunn\w*\b",
     "Starting to run: walk-run intervals, like 1 minute running and 2 walking for 20 to 30 minutes, 3 days a week "
     "with a rest day between; each week a little more running, the whole week's total up no more than about 10%. "
     "Easy enough that you can talk (that's the right pace), good shoes, and a few weeks of it before any speed. A "
     "couch-to-5K plan follows the same idea over about 9 weeks."),
    (r"\b(?:better|more|deeper|good) sleep\b|\bsleep better\b|\b(?:can'?t|cannot|trouble|hard to) (?:fall |stay )?(?:a)?sleep\b",
     "Sleeping better: the same bedtime and wake time every day, weekends too; a dark, quiet, cool room (about 65 F); "
     "screens off and lights low the last hour; caffeine done by about noon and alcohol not close to bed (it breaks "
     "sleep later); daylight and work outside in the morning; a short nap before 3 if any. If you snore loudly, stop "
     "breathing in your sleep or wake tired after 8 hours, see a doctor."),
    # a sweep, 2026-12-02: each went to the model; after the older rows, each asked as its own question (the review:
    # "water after the dentist" is the water's, "vitamin d for chickens" never a person's)
    (r"\bhow often\b[^?]*\b(?:dentist|dental (?:cleaning|checkup|check-up)|(?:teeth )?cleaning)\b",
     "A cleaning and checkup every 6 months suits most adults; a dentist may stretch it to a year for a healthy, "
     "low-risk mouth, or ask for 3 to 4 months with gum disease. Bleeding gums, a toothache or a broken tooth: sooner."),
    (r"^(?![^?]*\b(?:chickens?|hens?|eggs?|dogs?|cats?|goats?|animals?|in)\b)[^?]*\bhow much vitamin d\b",
     "The US recommended amount is 600 IU (15 mcg) a day for adults up to 70 and 800 IU over 70; the safe upper limit "
     "is 4,000 IU a day without a doctor's say. Sun on bare skin makes it in summer, little in winter up north. A blood "
     "test shows whether you're low; take more than the upper limit only on a doctor's word."),
    (r"\bwhat(?:'s| is) (?:a |the )?(?:good|healthy|normal) bmi\b|\bwhat bmi\b|\bwhat(?:'s| is) (?:a |the )?bmi\b|"
     r"\bbody mass index\b",
     "BMI is your weight in kilograms over your height in meters squared: 18.5 to 24.9 is the usual healthy range, 25 "
     "to 29.9 overweight, 30 and up obese. It misjudges muscular people and older adults; a waist under half your "
     "height is another quick check."),
    (r"\bwhen\b[^?]*\bflu (?:shot|vaccine|jab)\b",
     "The CDC's advice: a flu shot every year, best in September or October before flu season; later in the season "
     "still helps. It takes about 2 weeks to protect you."),
    # an everyday-health sweep (2026-12-11: 22 of 40 went to the model), each by its subject; never a diagnosis
    (r"\b(?:fall a?sleep|get to sleep) (?:faster|quicker|easier)\b|\bcan'?t fall asleep\b|\btrouble falling asleep\b",
     "Falling asleep faster: the same bedtime and wake time every day, weekends too. A cool, dark, quiet room. No "
     "screens for the last 30 to 60 minutes, no caffeine after noon, no alcohol or big meals late. A wind-down routine "
     "(a warm shower, reading). In bed, slow breathing: in for 4, hold 7, out for 8. Not asleep in about 20 minutes, "
     "get up and do something dull in dim light until sleepy. Trouble most nights for 3 months or more: a doctor; "
     "therapy for insomnia (CBT-I) works better than pills."),
    (r"\bwak\w* up (?:at|around) (?:3|three|2|two|4|four)(?: ?am| in the morning)?\b|\bwak\w* up in the middle of the night\b",
     "Waking at 3 a.m. is common: sleep is lighter in the early morning, and stress, alcohol (it wears off and wakes "
     "you), a late meal or heartburn, needing to pee, a warm room, or a stressful mind do it. Keep the room cool and "
     "dark, skip alcohol and fluids for a couple of hours before bed, and don't check the clock or your phone. Awake "
     "more than 20 minutes, get up for something dull until sleepy. Loud snoring, gasping, or waking unrefreshed every "
     "day: ask a doctor about sleep apnea."),
    (r"\b(?:lower|reduce|bring down|improve)\b (?:my |your )?(?:ldl |bad |high )?cholesterol\b",
     "Lowering cholesterol, the usual ways: less saturated fat (fatty meat, butter, cheese) and no trans fat; more "
     "soluble fiber (oats, beans, lentils, apples, barley); nuts, olive oil and fish; 150 minutes of exercise a week; "
     "a healthier weight and no smoking. It's checked by a blood test, and your doctor weighs it with your other risks: "
     "some people need medicine whatever they eat, as much of it is genetic. Don't stop a prescribed statin on your own."),
    (r"\b(?:lower|reduce|bring down)\b (?:my |your )?(?:high )?blood pressure\b",
     "Lowering blood pressure without medicine (the American Heart Association's): less salt (under 1,500 mg of sodium "
     "a day is ideal; most of it is in packaged and restaurant food), more vegetables, fruit, beans and low-fat dairy "
     "(the DASH diet), 150 minutes of exercise a week, a healthier weight, limiting alcohol, not smoking, and sleep. "
     "Check it at home at the same time of day. Keep taking any prescribed medicine and talk to your doctor before "
     "changing it. 180 over 120 or higher with chest pain, shortness of breath, weakness or trouble speaking: call your "
     "emergency number."),
    (r"\b(?:lose|losing|drop)\b (?:some )?(?:weight|pounds|lbs|fat|belly fat)\b",
     "Losing weight, what works for most: eat a little less than you burn, about 500 calories a day under for a pound a "
     "week. Fill up on protein, vegetables and fiber, drink water instead of sugary drinks, and cut back on snacks and "
     "alcohol; no food has to be forbidden. Move more every day, and lift weights twice a week to keep muscle. Sleep "
     "matters. Weigh in weekly and log meals for a while: I can track both. Slow and steady (0.5 to 2 lb a week) lasts. "
     "A doctor first if you have health conditions or take medicines."),
    (r"\b(?:stop|quit|prevent|reduce|less)\w*\b (?:my |me from |his |her )?snor\w*\b|\bsnoring\b[^?]*\b(?:stop|help|fix)\b",
     "Snoring, the usual fixes: sleep on your side (a pillow behind your back), raise the head of the bed, skip alcohol "
     "and sedatives in the evening, keep your nose clear (saline rinse, nasal strips), and lose weight if you carry "
     "extra. Loud snoring with gasping or pauses in breathing, or daytime sleepiness, can be sleep apnea, which strains "
     "the heart: a doctor and a sleep test."),
    (r"\b(?:what helps?|relieve|ease|fix|help with|treat|get rid of)\b[^?]*\b(?:lower |upper )?back pain\b|\bmy back hurts\b",
     "Back pain, most of it strain that eases in a few weeks: keep moving gently (bed rest makes it worse), heat or ice "
     "for 15 to 20 minutes, ibuprofen or acetaminophen as the label says, and walking. Lift with your legs, the load "
     "close. See a doctor if it lasts more than a few weeks, or comes with fever, weight loss, or pain down a leg below "
     "the knee. Call your emergency number for numbness in the groin or inner thighs, loss of bladder or bowel control, "
     "or new weakness in the legs."),
    (r"\b(?:fix|improve|correct|better)\b (?:my |your |bad )?posture\b",
     "Better posture: ears over shoulders over hips. Set the screen at eye level and the chair so feet are flat and "
     "knees about level with hips. Get up and move every 30 to 45 minutes. Strengthen the upper back and core (rows, "
     "planks, band pull-aparts) and stretch the chest in a doorway. Phone up to your eyes, not your head down to it."),
    (r"\b(?:get rid of|get|take|remove|pull)\w*\b (?:out )?(?:a |the )?splinters?\b|\bsplinters?\b[^?]*\b(?:out|remove)\b",
     "Getting a splinter out: wash your hands and the spot. A sticking-out end: tweezers cleaned with rubbing alcohol, "
     "pulled out at the angle it went in. Under the skin: a needle cleaned the same way to lift the skin over it, then "
     "tweezers. Tiny ones: tape pressed on and pulled off, or a baking soda paste overnight. Then wash and bandage it. "
     "A doctor for one deep, under a nail, in an eye, or with redness spreading, pus or fever later; a tetanus shot if "
     "yours is over 5 years for a dirty one."),
    (r"\b(?:quit|stop|cut back on|cut down on|give up|wean off)\b (?:drinking )?(?:caffeine|coffee)\b",
     "Quitting caffeine: cut back slowly, about a quarter less each week (half-caf, or smaller cups), to avoid the "
     "headaches, tiredness and fog of stopping cold; those peak in 1 to 2 days and pass in about a week. Remember the "
     "hidden caffeine in tea, soda, energy drinks and some pain relievers. Drink water, sleep, and get outside in the "
     "morning light. Up to 400 mg a day (about 4 cups of coffee) is fine for most adults."),
    (r"\b(?:quit|stop|cut back on|cut down on|give up)\b (?:drinking )?(?:soda|pop|coke|soft drinks|sugary drinks)\b",
     "Stopping soda: cut back one a day each week rather than all at once, especially with caffeinated soda. Swap in "
     "sparkling water with a splash of juice or lemon, unsweetened iced tea, or water with fruit in it. Don't keep it "
     "in the house, and drink a glass of water when the craving hits. Diet soda can be a step down. Your taste for "
     "sweet fades in a few weeks."),
    (r"\b(?:get rid of|remove|take off|pull off|pull out|get out|get off)\b (?:a |the )?ticks?\b",
     "Removing a tick (the CDC's way): fine-tipped tweezers, grabbing it as close to the skin as you can, and pulling "
     "straight up with steady pressure, no twisting or jerking. If mouthparts stay in, take them out if easy, else leave "
     "them. Clean the bite and your hands with rubbing alcohol or soap. Never use heat, nail polish or petroleum jelly. "
     "Keep the tick in a sealed bag or tape with the date, and watch the spot for 30 days."),
    (r"\b(?:when|should)\b[^?]*\b(?:worry|doctor)\b[^?]*\btick bites?\b|\btick bites?\b[^?]*\b(?:worry|doctor|symptoms)\b",
     "After a tick bite, see a doctor if within 30 days you get a rash, especially a growing red one or a bull's-eye, or "
     "fever, chills, aches, tiredness, a headache or swollen glands: early antibiotics for Lyme and other tick diseases "
     "work best. Tell them about the bite and when. A tick attached more than a day in a Lyme area may call for a single "
     "preventive dose: ask. Trouble breathing, swelling of the face, or severe weakness: call your emergency number."),
    (r"\b(?:what helps?|stop|relieve|prevent|get rid of|ease)\b[^?]*\b(?:muscle |leg |calf |foot )?cramps?\b(?![^?]*\b(?:period|menstrual)\b)",
     "Muscle cramps: stretch the muscle gently and hold it (for a calf, pull your toes toward you), massage it, and heat "
     "afterward. Drink enough water, especially in heat or hard work, with some salt and potassium (a banana, a sports "
     "drink). Stretch before bed for night cramps. Frequent cramps, or with swelling, redness or weakness, see a "
     "doctor; a calf that's hot, swollen and painful (not a passing cramp) can be a clot and needs one today."),
    (r"\bwhat (?:should|do) (?:i|you) eat before (?:a |my |the )?(?:workout|run|lift|gym|exercise|training)\b",
     "Before a workout: 1 to 3 hours ahead, a meal with carbs and some protein (oatmeal and a banana, toast and eggs, "
     "yogurt and fruit); 30 to 60 minutes ahead, something small and easy (a banana, a granola bar). Water too, about "
     "2 cups an hour or two before. Skip heavy, fatty or high-fiber food right before. Short, easy sessions don't need "
     "anything special."),
    (r"\bstretch\w*\b (?:my |your |the |tight )?hamstrings?\b",
     "Stretching the hamstrings: lie on your back and raise one straight leg, holding behind the thigh (or with a strap "
     "round the foot) until you feel a stretch, not pain; hold 30 seconds, 2 to 3 times each leg. Or stand with a heel "
     "on a low step and hinge forward from the hips with a straight back. Never bounce. Daily, after you're warm, works "
     "best. Sudden sharp pain at the back of the thigh during a sprint is a strain: rest and ice."),
    (r"\b(?:get rid of|stop|treat|cure)\b (?:my )?dandruff\b",
     "Dandruff: a medicated shampoo, used 2 to 3 times a week and left on 5 minutes before rinsing: zinc pyrithione "
     "(Head & Shoulders), selenium sulfide (Selsun), ketoconazole (Nizoral) or coal tar; switch between two if one "
     "stops working. Wash often enough to keep oil down. A red, scaly, itchy rash beyond the scalp, or no better after "
     "a few weeks: a doctor."),
    (r"\b(?:medicine cabinet|first aid supplies at home|home medicine kit)\b",
     "A home medicine cabinet: a pain and fever reliever (acetaminophen and ibuprofen), an antihistamine, an antacid, "
     "an anti-diarrheal, hydrocortisone cream, antibiotic ointment, bandages and gauze, tape, tweezers, a thermometer, "
     "saline for eyes or nose, and oral rehydration salts; children's doses kept separate for any children. Check the "
     "dates each year. Kept up high or locked, out of children's reach, in a cool, dry place (not the bathroom). Your "
     "doctor's and the poison control number on the door."),
)


def body_rule(words: str) -> Optional[str]:
    """Pure logic. The rule of thumb his words ask about (`RULES`), or None."""
    said = str(words or "")
    for pattern, answer in RULES:
        if re.search(pattern, said, re.I):
            return answer
    return None


def register_body_sum_actions(registry) -> None:
    """Registers work_burn and body_rule (the Workout app's): read only; body_rule's ask names every subject it knows. body_rule's description names the dentist, vitamin D, BMI and a flu shot too."""
    from core.assistant_actions import AssistantAction

    words = {"type": "object", "properties": {"question": {"type": "string", "description": "his words"}},
             "required": []}
    for name, fn, description, phrases in (
        ("work_burn", lambda c, w: work_burn(c, w) or "Which work, and for how long? Like \"an hour of splitting "
                                                      "wood\".",
         "The calories an hour of homestead work or exercise burns at his weight.",
         ("calories does", "calories burned", "calories do i burn")),
        ("body_rule", lambda c, w: body_rule(w) or ("Which one? I know water a day, sleep and sleeping better, how "
                                                    "much to exercise, a healthy heart rate and blood pressure, steps a "
                                                    "day, rest between sets, push-ups and starting to run, naps, the "
                                                    "dentist, vitamin D, BMI and a flu shot."),
         "A body rule of thumb: water a day, sleep, exercise, heart rate, blood pressure, steps, sets, push-ups, running, "
         "naps, how often the dentist, vitamin D, BMI, when to get a flu shot.",
         ("how much sleep", "how much water should i drink")),
    ):
        registry.register(AssistantAction(name=name, domain="workout", description=description, parameters=words,
                                          handler=lambda c, a, fn=fn: fn(c, str(a.get("question") or "")),
                                          prompt_arg="question", trigger_phrases=phrases))
