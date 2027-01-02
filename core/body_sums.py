"""
core.body_sums
================

His body's everyday figures, in code (a health sweep, 2026-12-02: each went to the model). A hundred-and-twentieth
mixed sweep (2026-12-16) added sleep said as it is: `SLEEP_FIRST` before the rules and `SLEEP_TWO` last, reusing
`SLEEP`'s answers word for word where one fits (`_sleep_answer`):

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
  dandruff and a medicine cabinet. A hundred-and-eighty-eighth mixed day (2026-12-18, `BODY_SIX`, last): ibuprofen's
  label dose, stretches for a sore lower back (its emergency signs said) and being tired all the time.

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
    # sweep 351: the flu, a small cut, a bump on the head and lifting without hurting the back (the model's)
    (r"\b(?:i|we|he|she) (?:think (?:i|we|he|she) )?(?:have|has|got|caught|am coming down with|is coming down with) (?:the |a )?"
     r"flu\b|\bflu symptoms\b",
     "The flu: rest, lots of fluids, and acetaminophen or ibuprofen for the fever and aches, as the label says. Stay "
     "home until a day after the fever's gone without medicine. A doctor can give an antiviral that helps most in the "
     "first 2 days, worth a call for anyone over 65, pregnant, or with asthma, diabetes or heart trouble. Trouble "
     "breathing, chest pain, confusion, not peeing, or getting better then worse again: that's a doctor today, or the "
     "emergency room."),
    (r"\bcut (?:my|his|her|their) (?:finger|thumb|hand|arm|leg|knee|toe|foot)\b[^?]*\b(?:a little|a bit|small|not bad|"
     r"barely|slightly)\b|\b(?:small|little|minor|shallow) cut\b",
     "A small cut: press on it with a clean cloth for a few minutes until it stops, rinse it under clean running water, "
     "put on a thin layer of petroleum jelly and a bandage, and change it daily. Stitches are needed if it gapes open, "
     "is deeper than about a quarter inch, won't stop after 10 minutes of pressure, or is on a joint or the face; a "
     "dirty or deep cut needs a tetanus shot if yours is more than 5 years old. Redness spreading, warmth, pus or a "
     "fever in the next few days is an infection: see a doctor."),
    (r"\b(?:hit|bumped|banged|smacked|whacked) (?:my|his|her|their) head\b",
     "A bump on the head with no knockout and no other signs: ice wrapped in a cloth for 20 minutes at a time, and "
     "acetaminophen rather than ibuprofen for the first day. Watch closely for the next 24 hours, and have someone "
     "check on you: a headache that gets worse, throwing up more than once, confusion or acting strange, unusual "
     "sleepiness or being hard to wake, a seizure, slurred speech, one pupil bigger than the other, weakness or "
     "numbness, or clear fluid from the nose or ears is an emergency. On a blood thinner, or 65 and over, get checked "
     "today even if you feel fine."),
    (r"\bhow (?:do|can|should) (?:i|we|you) (?:lift|pick up|carry)\b[^?]*\b(?:without hurting|safely|not hurt|save)\b[^?]*"
     r"\bback\b|\blift(?:ing)? (?:safely|properly|right)\b",
     "Lifting without hurting your back: get close to the load, feet wide, then squat down by bending your knees and "
     "hips, back straight and chest up. Tighten your stomach, grip it firmly, and stand up with your legs, keeping it "
     "against your body. Turn with your feet, never by twisting your back, and set it down the same way. Over about "
     "50 lb or awkward: get help, a dolly or a cart, and split it into smaller loads. Shoveling: push the snow rather "
     "than lift it, small scoops, and rest often."),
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
    # sweep 587: a daytime cough asked about (it went to the model); at night keeps the row before
    (r"^(?![^?]*\b(?:night|sleep|bed|baby|infant|dog|cat|horse|goat|chickens?|calf|cow)\b)[^?]*\bwhat (?:helps|is good for|(?:can|should) (?:i|we) (?:take|do|use) for)\b[^?]*\bcough\w*\b",
     "A cough: honey in warm tea or a spoonful on its own (never to a baby under 1), plenty of warm fluids, steam from "
     "a shower or a humidifier, and lozenges for a tickle. From the pharmacy, dextromethorphan quiets a dry cough and "
     "guaifenesin loosens a wet one; read the label. A doctor for one past 3 weeks, coughing blood, wheezing, a high "
     "fever, chest pain or getting short of breath; trouble breathing is your emergency number."),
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
    (r"^(?![^?]*\b(?:exercis\w*|work(?:ing)? out|workouts?|running|run|hik\w*|training)\b)(?:[^?]*\b(?:water|fluids?)\b[^?]*\b(?:drink|need)\b|[^?]*\b(?:drink|need)\b[^?]*\b(?:water|fluids?)\b)",
     "About 3.7 liters (15 cups) of fluid a day for a man and 2.7 (11 cups) for a woman, all drinks and food together "
     "(the National Academies' figure); about 80% of that from drinks. Working outside in heat, about a cup every 15 "
     "to 20 minutes, and pale urine is the check. Don't wait for thirst in the heat or the cold."),
    (r"\b(?:how much|how many hours of|enough)\b[^?]*\bsleep\b|\bsleep\b[^?]*\b(?:do i need|should i get)\b",
     "Adults need 7 or more hours of sleep a night (the CDC's guidance), most do best at 7 to 9; the same bedtime "
     "and wake time every day helps more than catching up on weekends. Loud snoring or waking tired after enough hours "
     "is worth a doctor's look."),
    (r"^(?![^?]*\b(?:water|fluids?|drink|protein|eat)\b)(?:[^?]*\bhow (?:often|much|many days)\b[^?]*\b(?:work(?:ing)? ?out|exercis\w*|train\w*)\b|[^?]*\b(?:work(?:ing)? ?out|"
     r"exercis\w*)\b[^?]*\bhow (?:often|much)\b)",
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
    (r"^(?![^?]*\b(?:before bed|bedtime|before sleep\w*|at night)\b)[^?]*\b(?:quit|stop|cut back on|cut down on|give up|wean off)\b (?:drinking )?(?:caffeine|coffee)\b",
     "Quitting caffeine: cut back slowly, about a quarter less each week (half-caf, or smaller cups), to avoid the "
     "headaches, tiredness and fog of stopping cold; those peak in 1 to 2 days and pass in about a week. Remember the "
     "hidden caffeine in tea, soda, energy drinks and some pain relievers. Drink water, sleep, and get outside in the "
     "morning light. Up to 400 mg a day (about 4 cups of coffee) is fine for most adults."),
    (r"\b(?:quit|stop|cut back on|cut down on|give up)\b (?:drinking )?(?:soda|pop|coke|soft drinks|sugary drinks)\b",
     "Stopping soda: cut back one a day each week rather than all at once, especially with caffeinated soda. Swap in "
     "sparkling water with a splash of juice or lemon, unsweetened iced tea, or water with fruit in it. Don't keep it "
     "in the house, and drink a glass of water when the craving hits. Diet soda can be a step down. Your taste for "
     "sweet fades in a few weeks."),
    (r"\b(?:get rid of|remove|take off|pull off|pull out|get out|get off)\b (?:a |the )?ticks?\b|\b(?:have|got|found) (?:a "
     r"|another )?ticks? (?:on|in|stuck in|attached to|embedded in|biting) (?:me|my)\b|\bthere'?s a tick (?:on|in) (?:me|my)\b",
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


# Exercise, how to do it (an exercise sweep, 2026-12-13: 32 of 40 went to the model): form for a push-up, squat,
# plank, deadlift, lunge, burpee and pull-up, shin splints, stretching, reps, soreness, warming up, the lower back,
# grip, a beginner's week, endurance, eating after, water while exercising, motivation, abs, HIIT, foam rolling, knees
# in a squat, how long muscle takes, breathing and a side stitch, rest days, flexibility and a home workout. Checked
# after `RULES`, so its answers stay theirs. Sharp pain, chest pain or dizziness means stopping, in every answer
# that could meet them.
EXERCISE = (
    (r"\b(?:proper|correct\w*|good|right)\b[^?]*\bpush[- ]?ups?\b|\bhow (?:do|to)\b[^?]*\bdo (?:a )?(?:proper )?push[- ]?ups?\b",
     "A push-up: hands a little wider than the shoulders, under them, body in one straight line from head to heels "
     "(squeeze the glutes and brace the belly, no sagging hips). Lower until the chest is a fist above the floor, elbows "
     "about 45 degrees from the body, then press up. Too hard: hands on a bench or the wall, or knees down."),
    (r"\bsquats?\b[^?]*\b(?:correct\w*|proper\w*|right|form)\b|\bhow (?:do|to)\b[^?]*\bdo (?:a )?(?:proper |correct |good |"
     r"right )?squats?\b",
     "A squat: feet shoulder-width, toes turned out a little. Push the hips back and bend the knees together, chest up, "
     "knees tracking over the toes, weight in the whole foot. Down until the thighs are about level with the floor (or "
     "as deep as you can with a flat back), then stand by pushing the floor away. A chair behind you to sit to helps learn it."),
    (r"\bhow long\b[^?]*\bplank\b",
     "How long to hold a plank: 20 to 30 seconds with good form is a fine start; work up to 60 seconds. Past about 2 "
     "minutes adds little: make it harder instead (lift a leg or an arm, or a side plank). Stop when the hips sag or the "
     "back aches."),
    (r"\b(?:how (?:do|to)\b[^?]*\bdo (?:a )?planks?|planks?\b[^?]*\b(?:form|correct\w*|proper\w*))\b",
     "A plank: forearms on the floor, elbows under the shoulders, legs straight back on the toes, body in one straight "
     "line. Squeeze the glutes, brace the belly as if for a punch, keep the neck long (eyes on the floor), and breathe. "
     "Hold 20 to 30 seconds to start; on the knees if it's too hard."),
    (r"\bshin splints?\b",
     "Shin splints: build up running slowly (no more than about 10% more a week), run on softer ground, wear shoes "
     "that fit and aren't worn out, and strengthen the calves and hips. When they hurt: rest or switch to biking or "
     "swimming for a week or two, ice 15 minutes a few times a day. Pain in one spot that hurts at rest can be a stress "
     "fracture: see a doctor."),
    (r"\bstretch\w*\b[^?]*\b(?:before|after)\b[^?]*\b(?:workouts?|exercis\w*|run\w*|lifting)\b",
     "Stretching before or after: before, a dynamic warm-up (leg swings, arm circles, walking lunges, easy cardio) for "
     "5 to 10 minutes; long held stretches before lifting or sprinting can make you weaker for a bit. After, or on "
     "their own, static stretches held 20 to 30 seconds each, when the muscles are warm."),
    (r"\bhow many reps\b|\breps?\b[^?]*\b(?:build|gain|grow)\w*\b[^?]*\bmuscle\b",
     "Reps to build muscle: 6 to 12 reps a set is the classic range, but anything from about 5 to 30 builds muscle if "
     "the last couple of reps are hard (one or two left in the tank). 3 or 4 sets per exercise, 10 to 20 hard sets a "
     "week for each muscle, adding weight or reps over time."),
    (r"\b(?:work ?out|exercis\w*|lift\w*|train\w*)\b[^?]*\bsore\b|\bsore\b[^?]*\b(?:work ?out|exercis\w*|lift\w*)\b",
     "Working out when sore: yes, for normal soreness (stiff and tender for a day or three): light movement and a "
     "different muscle group help it pass. Skip hard work on the sore muscles until it eases. Sharp pain, swelling, "
     "pain in a joint, or dark urine with extreme soreness is not normal: rest and see a doctor."),
    (r"\bwarm(?:ing)? up\b[^?]*\b(?:lift\w*|weights?|workouts?|exercis\w*)\b|\bhow\b[^?]*\bwarm up\b",
     "Warming up before lifting: 5 minutes of easy cardio to get warm, then dynamic moves for what you'll train (hip "
     "circles, bodyweight squats, arm circles, band pull-aparts), then 2 or 3 lighter sets of your first lift, working "
     "up to the working weight."),
    (r"\bdeadlifts?\b",
     "A deadlift: bar over the middle of the foot, feet hip-width. Hinge at the hips to grip it just outside the legs, "
     "shins to the bar, back flat (chest up, shoulders over the bar), brace the belly hard. Stand by pushing the floor "
     "away, the bar sliding up the legs, then lower it the same way. Learn it light, filmed from the side; a rounded "
     "back under load is how backs get hurt."),
    (r"\bstrengthen\w*\b[^?]*\blower back\b|\blower back\b[^?]*\bstrong\w*\b",
     "Strengthening the lower back: bird dogs, glute bridges, side planks, dead bugs and back extensions (on the floor "
     "as \"supermans\"), a few sets of each, 2 or 3 times a week, then hip hinges and deadlifts with good form. Strong "
     "hips and belly protect the back too. Back pain with numbness, weakness in a leg, or after a fall: a doctor first."),
    (r"\bgrip strength\b|\b(?:stronger|strengthen\w*|improve)\b[^?]*\bgrip\b",
     "Grip strength: dead hangs from a bar (work up to a minute), farmer's carries with heavy dumbbells or buckets, "
     "holding the last rep of deadlifts and rows, towel hangs, and squeezing a grip trainer or a tennis ball. 2 or 3 "
     "times a week; it grows fast."),
    (r"\bbeginner\b[^?]*\b(?:workout|routine|program|plan)\b|\b(?:workout|routine)\b[^?]*\bbeginner\b",
     "A beginner's week: 3 full-body days with a rest day between (Mon, Wed, Fri). Each day: squats, push-ups (on a "
     "bench if needed), rows (a dumbbell or a band), a hip hinge (glute bridges or a light deadlift), and a plank, 2 to "
     "3 sets of 8 to 12. Add walking on the other days. Add weight or reps a little each week."),
    (r"\bpull[- ]?ups?\b",
     "Working up to a pull-up: dead hangs (shoulders pulled down, 20 to 30 seconds), negatives (jump or step to the top "
     "and lower yourself as slowly as you can, 3 to 5 reps), inverted rows under a table or a low bar, and band-assisted "
     "pull-ups. 2 or 3 times a week; most people get their first in 4 to 8 weeks."),
    (r"\b(?:increase|build|improve)\w*\b[^?]*\b(?:endurance|stamina)\b",
     "Building endurance: most of your cardio easy (you can talk in full sentences), done often, adding about 10% more "
     "time a week, with one harder session a week (intervals or a faster tempo). Consistency beats hard days; sleep and "
     "food let it build."),
    (r"\b(?:eat|food)\b[^?]*\bafter\b[^?]*\b(?:workout|exercis\w*|lifting|run\w*)\b|\bpost[- ]workout (?:meal|food|snack)\b",
     "After a workout: within a couple of hours, a meal with protein (about 20 to 40 g: eggs, chicken, Greek yogurt, a "
     "shake) and carbs to refill (rice, potatoes, fruit, bread), plus water. Chocolate milk works. The total for the day "
     "matters more than the timing."),
    (r"\b(?:water|drink)\b[^?]*\b(?:exercis\w*|work(?:ing)? out|workouts?|running|training)\b",
     "Water while exercising: drink to thirst before you start, then about a cup (7 to 10 oz) every 10 to 20 minutes "
     "during, more in heat. Over an hour of hard sweating, a sports drink or salty snack replaces salt. Weigh before "
     "and after: drink about 2 to 3 cups per pound lost. Dizziness, confusion or no sweat in the heat: stop and cool down."),
    (r"\bmotivat\w*\b[^?]*\b(?:exercis\w*|work ?out|gym|run\w*)\b",
     "Staying motivated: make it small and set (the same days and time, written down), pick something you like, a "
     "partner or a class that expects you, and track it so you can see the streak. On bad days, the deal is only 10 "
     "minutes; you can stop after. Results come in weeks, the habit first."),
    (r"\b(?:build|get|six[- ]pack)\w*\b[^?]*\babs\b|\babs\b[^?]*\b(?:build|show|visible)\b",
     "Building abs: train them 2 or 3 times a week (planks, dead bugs, hanging knee raises, cable or band crunches, "
     "side planks, ab wheel), heavier over time like any muscle. Seeing them is body fat: that comes from eating a "
     "little less than you burn and the whole body's training, not from crunches."),
    (r"\bwhat(?:'s| is)\b[^?]*\bhiit\b|\bhiit\b",
     "HIIT (high-intensity interval training): short hard bursts with rest between, like 30 seconds all-out and 60 "
     "seconds easy, 6 to 10 times, on a bike, running, a rower or bodyweight moves. About 20 minutes, 1 to 3 times a "
     "week, not on back-to-back days. Start easier if you're new or have heart trouble (ask your doctor)."),
    (r"\bburpees?\b",
     "A burpee: from standing, squat and put your hands on the floor, jump or step the feet back to a plank, (a push-up "
     "if you like), jump or step the feet back in, then stand and jump with arms up. Step instead of jumping to make it "
     "easier, and land softly."),
    (r"\blunges?\b",
     "A lunge: step forward far enough that both knees bend to about 90 degrees, the front knee over the ankle (not past "
     "the toes much), back knee just above the floor, torso upright. Push back up through the front heel. Reverse "
     "lunges (stepping back) are easier on the knees."),
    (r"\bfoam roll\w*\b",
     "Foam rolling: roll slowly over a muscle (calves, quads, hamstrings, glutes, upper back), about 30 to 60 seconds "
     "each, pausing on tender spots for a few breaths. It should feel like pressure, not sharp pain. Not on joints, the "
     "lower back or the neck. Before a workout or after."),
    (r"\bknees?\b[^?]*\b(?:squat\w*|lunge\w*)\b|\bsquat\w*\b[^?]*\bknees?\b",
     "Knee pain when squatting: knees track over the toes (not caving in), hips back first, weight through the whole "
     "foot, depth only as low as you can with good form, and a warm-up first. Strengthen the hips (bridges, side-lying "
     "leg raises). Sharp pain, swelling, locking or a knee giving way: stop and see a doctor or physical therapist."),
    # sweep 610: how to build muscle, and whether coffee is bad (each went to the model)
    (r"^(?![^?]*\bhow long\b)[^?]*\b(?:how (?:do|can|should) (?:i|you|we)|best way to)\b[^?]*\b(?:build|gain|put on|grow)\b[^?]*\bmuscles?\b",
     "Building muscle: lift 2 to 4 times a week, each muscle at least twice, with the big moves (squats, deadlifts or "
     "hinges, presses, rows, pull-ups) for 3 or 4 sets of about 6 to 12 reps, the last couple hard. Add a little "
     "weight or a rep each week. Eat enough: about 0.7 to 1 gram of protein per pound of the weight you want, spread "
     "over the day, and a small calorie surplus. Sleep 7 to 9 hours. Expect changes in 6 to 8 weeks, and steady gains "
     "for the first year."),
    (r"^(?![^?]*\b(?:dogs?|cats?|pets?|chickens?|hens?|horses?|goats?|animals?|plants?|gardens?|soil|compost|grounds)\b)[^?]*\b(?:is|are)\b[^?]*\b(?:coffee|caffeine)\b[^?]*\b(?:bad|good|healthy|unhealthy)\b(?:[^?]*\bfor (?:you|me|your health)\b)?",
     "Coffee for most healthy adults: fine and maybe good, up to about 400 mg of caffeine a day (about 4 cups of "
     "brewed coffee); it's linked to lower risks of some diseases. Less is better if it upsets your stomach, raises "
     "your heart rate or blood pressure, makes you anxious, or hurts your sleep (none after about noon). Pregnant: 200 "
     "mg or less. Watch the sugar and cream, and energy drinks."),
    (r"\bhow long\b[^?]*\b(?:build|gain|see)\b[^?]*\bmuscle\b",
     "How long muscle takes: a beginner feels stronger in 2 to 4 weeks (mostly the nerves learning), sees changes in 6 "
     "to 12 weeks of steady training, and can gain about 1 to 2 lb of muscle a month in the first year, slower after. "
     "Enough protein and sleep matter as much as the workouts."),
    (r"\bbreath\w*\b[^?]*\brun\w*\b",
     "Breathing while running: through the mouth and nose both, deep into the belly, in a rhythm with your steps (like "
     "in for 3 steps, out for 2). If you can't speak a sentence, slow down; most running should be that easy."),
    (r"\bside (?:stitch|cramp)\b|\bstitch\b[^?]*\b(?:side|run\w*)\b",
     "A side stitch: slow down or walk, breathe deeply and slowly, and press your fingers into the sore spot while "
     "bending a little toward it; breathing out as the opposite foot lands helps. To avoid them: no big meal or a lot "
     "to drink in the hour before, and warm up."),
    (r"\bwhat(?:'s| is)\b[^?]*\brest days?\b|\brest days?\b",
     "A rest day: a day off hard training so muscles repair and grow (they get stronger between workouts, not during). "
     "Take 1 or 2 a week, more if you're sore, sleeping poorly or getting weaker. Light walking, stretching or easy "
     "biking on rest days helps."),
    (r"\b(?:improve|increase|more|better)\b[^?]*\bflexib\w*\b",
     "Improving flexibility: stretch most days when warm, holding each stretch 30 to 60 seconds without bouncing, "
     "easing further as it lets go (mild tension, never pain). Hamstrings, hips, calves, chest and shoulders. Yoga helps, "
     "and strength training through a full range does too. It takes weeks of steady practice."),
    (r"\bbodyweight\b[^?]*\b(?:workout|routine)\b|\b(?:workout|exercise)\b[^?]*\bat home\b|\bhome workout\b",
     "A bodyweight workout at home: a circuit of squats (15), push-ups (8 to 12), lunges (10 each leg), a plank (30 "
     "seconds), glute bridges (15) and jumping jacks or burpees (30 seconds). Rest a minute, then 2 to 4 rounds. 3 times "
     "a week; harder over time with more reps, slower lowering, or one-leg versions."),
)


# Sleep (a sleep sweep, 2026-12-13: 35 of 40 went to the model, and "when should I stop drinking coffee before bed?"
# got how to quit caffeine): screens, the schedule, tiredness after 8 hours, caffeine and alcohol, the room's
# temperature, a fan and a hot room, a routine, a racing mind, melatonin, waking earlier and the snooze button,
# quality and sleep hygiene, weekends, jet lag, position, pillows and mattresses, grinding, a stuffy nose, trouble
# sleeping, exercise and food, a dark room, white noise, night shift, grogginess, sleep talking, catching up and not
# being tired. After `RULES` and `EXERCISE`. Loud snoring with gasping, or weeks of bad sleep, is a doctor's.
SLEEP = (
    (r"\b(?:phone|screens?|tv|tablet)\b[^?]*\bbefore (?:bed|sleep\w*)\b|\bscreens?\b[^?]*\bsleep\b",
     "Phones before bed: they keep the mind busy and the light (blue most) tells the brain it's still day, which "
     "delays sleep. Put screens away 30 to 60 minutes before bed, or at least dim them, use night mode and skip "
     "anything stressful, and charge the phone outside the bedroom so it isn't the first and last thing you see."),
    (r"\b(?:fix|reset|change|get back on)\b[^?]*\bsleep (?:schedule|cycle|routine)\b",
     "Fixing a sleep schedule: pick a wake time and keep it every day, weekends too (that sets the clock more than "
     "bedtime). Bright light, outdoors if you can, within an hour of waking; dim lights in the evening. Move bedtime "
     "15 to 30 minutes earlier every few days. No long naps, and no caffeine after noon while you reset."),
    (r"\btired\b[^?]*\bafter\b[^?]*\b(?:sleep\w*|8 hours|eight hours)\b|\bwhy am i (?:so |always )?tired\b",
     "Tired after 8 hours: the quality may be poor (alcohol, a late meal, a warm room, a pet or partner waking you), "
     "the schedule may shift (a different wake time each day), or something like sleep apnea (loud snoring, gasping), "
     "low iron, thyroid trouble or depression. Keep a steady schedule for two weeks; if you're still tired, see a doctor."),
    (r"\b(?:caffeine|coffee)\b[^?]*\b(?:affect|sleep|bed)\w*\b",
     "Caffeine and sleep: it lasts long in the body, about half still there 5 to 6 hours later, so it can make it "
     "harder to fall asleep and sleep lighter even when you don't notice. Stop coffee, tea, soda and energy drinks "
     "about 8 hours before bed (early afternoon for most); people sensitive to it, earlier."),
    (r"\balcohol\b[^?]*\bsleep\b|\b(?:drink\w*|nightcap)\b[^?]*\bhelp\b[^?]*\bsleep\b",
     "Alcohol and sleep: it makes you sleepy at first, but it breaks up sleep later in the night (more waking, "
     "less deep and dream sleep, more snoring), so you wake less rested. Finish drinking at least 3 hours before bed, "
     "and less helps more."),
    (r"\b(?:best|ideal|good)\b[^?]*\btemperature\b[^?]*\bsleep\w*\b|\btemperature\b[^?]*\bbedroom\b",
     "The best temperature for sleeping: a cool room, about 60 to 67 F (16 to 19 C) for most adults, with "
     "breathable bedding. A warm shower an hour before bed also helps, since the body cooling afterward brings sleep."),
    (r"\bsleep\w*\b[^?]*\bfan\b|\bfan\b[^?]*\bsleep\w*\b",
     "Sleeping with a fan on: fine for most people, and it helps: it cools you and its steady sound covers noises. "
     "Point it so it isn't blowing straight on your face all night (it can dry the eyes and throat), and keep it clean, "
     "since a dusty fan stirs up allergens."),
    (r"\bhot (?:room|bedroom|night)\b|\bwithout (?:ac|a\.?c\.?|air conditioning)\b",
     "Sleeping in a hot room without AC: close blinds and windows by day, open them at night with a fan in the window "
     "blowing out and another drawing cool air in; cotton or linen sheets, a damp sheet or a cool shower before bed, "
     "a frozen water bottle near your feet, and sleep low (the downstairs or the floor is cooler). Drink water."),
    (r"\bbedtime routine\b|\broutine\b[^?]*\b(?:before bed|bedtime|sleep)\b",
     "A bedtime routine: the same steps at the same time, 30 to 60 minutes before bed: lights dimmed, screens away, "
     "something calm (a shower, reading a paper book, stretching, writing tomorrow's list), then into bed at the "
     "same time. The body learns the routine means sleep."),
    (r"\bmind\b[^?]*\b(?:racing|won'?t stop|busy)\b|\bracing (?:mind|thoughts)\b|\bstop (?:thinking|overthinking)\b[^?]*\bnight\b",
     "A racing mind at night: write down what's on it, and tomorrow's to-do list, an hour before bed so it's parked. In "
     "bed, slow breathing (in for 4, out for 6 or 8), relaxing each muscle from the feet up, or a boring mental task "
     "(name an animal for each letter). If you're awake over 20 minutes, get up and read in dim light until sleepy."),
    (r"\bmelatonin\b",
     "Melatonin: it shifts the body's clock more than it knocks you out, so it helps most for jet lag and night shift "
     "or a delayed schedule: a low dose (0.5 to 3 mg) a couple of hours before the bedtime you want. More isn't better. "
     "Ask a doctor or pharmacist first if you're pregnant, take other medicines, or want it for a child; it's not "
     "regulated like a drug in the US, so doses vary."),
    (r"\bwake up earlier\b|\bget up earlier\b|\b(?:wake|get) up\b[^?]*\bearl(?:y|ier)\b",
     "Waking up earlier: move the alarm 15 minutes earlier every few days, with bedtime moving too, and keep it on "
     "weekends. Light right away (open the blinds or go outside), the alarm across the room, and something you look "
     "forward to first. Enough sleep first: an earlier wake time needs an earlier bed."),
    (r"\bsnooze\b",
     "Stopping the snooze habit: put the alarm across the room so you have to stand, and get light right away. Set it "
     "for the time you really need to get up, not earlier (snoozing gives broken, poor sleep). Going to bed early "
     "enough is what makes it stick."),
    (r"^(?![^?]*\b(?:white|brown|pink) noise\b)(?:[^?]*\b(?:better|quality|deeper|good)\b[^?]*\bsleep\b|[^?]*\bsleep hygiene\b)",
     "Better sleep (sleep hygiene): the same wake time every day; light in the morning, dim in the evening; a cool, dark, "
     "quiet bedroom for sleep only; no caffeine after early afternoon, no alcohol or big meals in the last 3 hours; "
     "exercise most days, not right before bed; screens away an hour before; and if you can't sleep in 20 minutes, get "
     "up until sleepy. Snoring with gasping, or weeks of bad sleep: a doctor."),
    (r"\bsleep(?:ing)? in\b[^?]*\bweekends?\b|\bweekends?\b[^?]*\bsleep(?:ing)? in\b",
     "Sleeping in on weekends: an hour later is fine, but more shifts your clock (like jet lag) and makes Sunday night "
     "and Monday morning hard. Keep the wake time within about an hour; if you're short on sleep, a short early-"
     "afternoon nap or an earlier bedtime is better."),
    (r"\bjet ?lag\b",
     "Jet lag: start shifting a few days before by going to bed and waking an hour closer to the new time each day. On "
     "arrival, live on local time: daylight in the morning when flying east, in the evening when flying west, meals "
     "at local times, a short nap at most. Melatonin at the new bedtime helps going east. Roughly a day per time zone."),
    (r"\b(?:best|good)\b[^?]*\bsleep(?:ing)? position\b|\bposition\b[^?]*\bsleep\w*\b",
     "Sleeping positions: on the side is best for most (less snoring and reflux; the left side for heartburn and in "
     "pregnancy), with a pillow between the knees. On the back is good for the spine, with a pillow under the knees, "
     "but worse for snoring. On the stomach strains the neck and lower back."),
    (r"\breplace\w*\b[^?]*\bpillows?\b|\bpillows?\b[^?]*\b(?:replace|last|old)\b",
     "Replacing a pillow: about every 1 to 2 years (memory foam and latex up to 3). Fold it in half: if it doesn't "
     "spring back, or it's lumpy, flat or stained, or you wake with a stiff neck, it's time. A pillow cover and "
     "washing it helps it last."),
    (r"\breplace\w*\b[^?]*\bmattress\b|\bmattress\b[^?]*\b(?:replace|last|old)\b",
     "Replacing a mattress: about every 7 to 10 years. Sooner if it sags or has lumps, you wake stiff or sore and feel "
     "better elsewhere, or allergies are worse in bed. Rotating it every few months evens the wear."),
    (r"\b(?:grind\w*|clench\w*)\b[^?]*\bteeth\b",
     "Grinding teeth at night: a dentist can confirm it and make a night guard, which protects the teeth. Lower stress "
     "before bed, less caffeine and alcohol, and notice clenching in the day (lips together, teeth apart). Jaw pain, "
     "headaches or worn teeth: see the dentist; grinding with loud snoring can be sleep apnea."),
    (r"^(?![^?]*\b(?:take|medicine|meds?|spray|decongestant|good for|helps?)\b)(?:[^?]*\bstuffy nose\b|[^?]*\bcongest\w*\b[^?]*\bsleep\b)",  # medicine: BODY_SIX (sweep 377)
     "Sleeping with a stuffy nose: raise your head on an extra pillow, run a humidifier, take a hot shower or steam "
     "before bed, rinse with saline spray or a neti pot (with distilled or boiled water), and try nasal strips. A "
     "decongestant pill can keep you awake; ask a pharmacist which fits your other medicines."),
    (r"\b(?:trouble|hard|can'?t)\b[^?]*\b(?:sleep\w*|fall\w* asleep)\b|\binsomnia\b",
     "Trouble sleeping, the usual causes: stress and worry, an uneven schedule, caffeine or alcohol, screens late, a "
     "warm or noisy room, naps, pain, and some medicines. Steady wake time, a cool dark room, and getting up if you're "
     "awake 20 minutes fix most of it. Weeks of it, or it's ruining your days: see a doctor; CBT for insomnia works "
     "better than sleeping pills."),
    (r"\bexercis\w*\b[^?]*\bsleep\b|\bsleep\b[^?]*\bexercis\w*\b",
     "Exercise and sleep: yes, regular exercise helps you fall asleep faster and sleep deeper, especially outdoors "
     "and in the morning or afternoon. Hard workouts in the last hour or two before bed keep some people up; gentle "
     "stretching then is fine."),
    (r"\b(?:eat|food|snack)\b[^?]*\bbefore bed\b|\bbedtime snack\b",
     "Eating before bed: nothing big within 2 to 3 hours (it can cause reflux and lighter sleep). If you're hungry, a "
     "small snack: a banana, a little yogurt, a handful of nuts, oatmeal, toast with peanut butter, or warm milk. Skip "
     "spicy, fatty food, chocolate and a lot of liquid."),
    (r"\b(?:darker|dark)\b[^?]*\bbedroom\b|\bbedroom\b[^?]*\bdark\w*\b|\bblackout\b",
     "A darker bedroom: blackout curtains or blinds (or blackout film or foil on the glass for a cheap fix), tape or "
     "cover small LED lights on chargers and electronics, a towel under the door, and a sleep mask meanwhile."),
    (r"\bwhite noise\b|\bbrown noise\b|\bpink noise\b",
     "White noise for sleep: it helps many people by covering sudden sounds (traffic, a partner, neighbors). A fan or "
     "a machine at a low, steady volume (under about 50 dB, like a quiet conversation), across the room, not at your "
     "ear. Pink or brown noise, which is deeper, many find more pleasant."),
    (r"\bnight shifts?\b|\bshift work\b|\bworking nights\b",
     "Adjusting to night shift: keep the same sleep time even on days off, if you can, or as close as possible. "
     "Blackout curtains, earplugs or white noise, and the phone silenced; wear dark sunglasses on the way home. Bright "
     "light at the start of the shift, caffeine early in it only. A short nap before work helps; drowsy driving home "
     "is the real danger."),
    (r"\bgroggy\b|\bsleep inertia\b",
     "Grogginess in the morning: it's normal for 15 to 30 minutes (sleep inertia), worse when an alarm wakes you from "
     "deep sleep or you're short on sleep. Get light right away, move, drink water, and keep a steady wake time; an "
     "earlier bedtime helps most. Groggy for hours every day can mean poor sleep: a doctor."),
    (r"\bsleep ?talk\w*\b|\btalk\w* in (?:my|your|his|her) sleep\b",
     "Sleep talking: common and harmless. It comes more with stress, too little sleep, alcohol or fever. A steady "
     "schedule, enough sleep and less alcohol make it rarer. Acting out dreams (hitting, kicking, shouting), sleep "
     "walking into danger, or it starting late in life: a doctor."),
    (r"\bcatch up\b[^?]*\bsleep\b|\bsleep debt\b",
     "Catching up on sleep: partly. A night or two of extra sleep (an hour or two more, or a short nap) helps after a "
     "short night, but it doesn't undo weeks of too little. The fix is getting enough most nights."),
    (r"\b(?:not|aren'?t|isn'?t) (?:tired|sleepy)\b",
     "Getting to sleep when you're not tired: don't lie in bed trying. Keep the same wake time tomorrow, dim the lights "
     "and do something calm until you feel sleepy, then go to bed. Daylight in the morning and exercise in the day make "
     "you sleepy at night; long late naps and caffeine do the opposite."),
)


def _sleep_answer(start: str) -> str:
    """The answer of the `SLEEP` (or `RULES`) row that starts with `start`, so a statement reuses it word for word."""
    for _pattern, answer in SLEEP + RULES:
        if isinstance(answer, str) and answer.startswith(start):
            return answer
    raise KeyError(start)


# sleep said as it is (a hundred-and-twentieth mixed sweep, 2026-12-16: 23 of 30 went to the model); `SLEEP_FIRST`
# before `RULES` (working nights and waking with a headache had RULES' general answers), `SLEEP_TWO` last
SLEEP_FIRST = (
    # sweep 377: "I can't sleep because I'm coughing" got sleeping better's answer; it's the cough at night
    (r"\bcan'?t sleep\b[^?]*\bcough\w*\b|\bcough\w*\b[^?]*\b(?:keeps? me (?:up|awake)|can'?t sleep|keeping me (?:up|awake))\b",
     "A cough at night: a spoon of honey before bed (never to a baby under 1), your head raised on an extra pillow, a "
     "humidifier or a steamy shower, and warm drinks. A doctor for a cough past 3 weeks, coughing blood, wheezing, "
     "fever, or shortness of breath."),
    (r"\bi work (?:nights|night shift|the night shift|overnights?|third shift)\b|\bcan'?t sleep during the day\b",
     _sleep_answer("Adjusting to night shift")),
    (r"\bwak(?:e|ing) up with (?:a )?headaches?\b|\bheadaches? (?:when|as soon as) i wake\b|\bmorning headaches?\b",
     "Waking with a headache: the usual causes are too little or broken sleep, grinding your teeth (a sore jaw too), "
     "dehydration or alcohol the night before, missing your morning coffee, or a stuffy nose. Drink water before bed "
     "and on waking, and keep a steady schedule. Morning headaches with loud snoring or gasping can be sleep apnea: a "
     "doctor. A sudden, worst-ever headache, or one with a stiff neck, fever, confusion or weakness, is an emergency."),
)

SLEEP_TWO = (
    (r"\b(?:sleepy|drowsy|nodding off|dozing off|falling asleep|fall asleep|tired)\b.*\b(?:driving|behind the wheel|"
     r"at the wheel|on the road)\b",
     "Sleepy while driving: pull over somewhere safe now, not at the next exit. Take a 15 to 20 minute nap, and a "
     "coffee before it if you can (it starts working as you wake). Opening the window or loud music doesn't work. If "
     "it keeps happening, it's a doctor's question (sleep apnea is common), and don't drive tired until then."),
    (r"\b(?:exhausted|tired|sleepy|no energy|crash|slump|wiped out|drag)\b.*\b(?:after (?:lunch|eating|dinner|a meal)|"
     r"in the afternoons?|afternoon)\b",
     "The afternoon slump is normal (the body clock dips after lunch) and a big lunch makes it worse. Eat a lighter "
     "lunch with protein and vegetables, fewer white carbs, drink water, and get outside or move for 10 minutes after "
     "eating. A 10 to 20 minute nap before 3 helps; a long one leaves you groggy. If you're short on sleep at night, "
     "that's the real fix."),
    (r"\bi snore\b|\bmy snoring\b",
     _sleep_answer("Snoring, the usual fixes")),
    (r"\b(?:my )?(?:partner|husband|wife|spouse|boyfriend|girlfriend)(?: really)? snores?\b",
     "When a partner snores: earplugs or a white-noise machine for you, and going to sleep first. For them: sleeping "
     "on the side (a pillow behind the back), the head of the bed raised, no alcohol in the evening, nasal strips. "
     "Loud snoring with gasping or stops in breathing can be sleep apnea, so they should see a doctor. Separate rooms "
     "on bad nights is fine and common."),
    (r"\bslept (?:badly|bad|poorly|terribly|terrible|awful|like crap)\b|\b(?:bad|rough|terrible|awful) night'?s? sleep\b|"
     r"\bdidn'?t sleep (?:well|much|at all)\b",
     "After one bad night: get up at your usual time anyway, get daylight early, have coffee before noon only, and "
     "keep a nap short and before 3. Skip going to bed hours early; go at your usual time and you'll sleep deeper. "
     "Go easy on the chainsaw and the road today. Many bad nights in a row is worth looking at with a doctor."),
    (r"\bwake up tired\b|\bwak(?:e|ing) up (?:exhausted|groggy|unrested)\b|\btired (?:every|each) morning\b",
     _sleep_answer("Tired after 8 hours")),
    (r"\b(?:too much|so much|a lot of|too many)\b.*\b(?:coffee|caffeine|energy drinks?|soda|cups)\b"
     r"|\bhow much (?:caffeine|coffee)\b[^?]*\btoo much\b",  # "how much is too much": sweep 576
     "Cutting back on caffeine: go slowly (a cup less every few days, or half-caf) to dodge the headaches. Have a "
     "glass of water first in the morning, and none after noon. About 400 mg a day (roughly four cups of brewed coffee) "
     "is the usual upper limit for healthy adults; less if it makes you jittery, your heart race or your sleep poor."),
    (r"\brestless legs?\b|\blegs? (?:are |is |feel |get )?(?:restless|jumpy|twitchy|crawly)\b|\blegs? won'?t (?:stop|"
     r"keep still)\b",
     "Restless legs: walking, stretching the calves, a warm bath or massaging them eases it. Cut caffeine and alcohol "
     "in the evening and keep a regular sleep time. Low iron is a common cause, so a doctor can check your iron and "
     "your medicines (some antihistamines and others make it worse); there's treatment if it's stealing your sleep."),
    (r"\bcan'?t (?:get|wake) up in the mornings?\b|\b(?:hard|struggle) to (?:get|wake) up\b",
     "Getting up in the morning: enough sleep comes first (count back 7 to 9 hours from the alarm for bedtime). Then the "
     "alarm across the room, light right away (open the blinds or step outside), the same wake time every day, and "
     "something you look forward to first. Waking unrefreshed after enough hours is a doctor's question."),
    (r"\b(?:stay|staying|up) (?:up )?(?:too )?late\b.*\b(?:phone|screen|tv|scrolling|youtube|games?)\b|"
     r"\b(?:phone|scrolling)\b.*\b(?:too late|late at night|at night)\b",
     _sleep_answer("Phones before bed")),
    (r"\bnightmares?\b|\bbad dreams?\b",
     "Nightmares now and then are common with stress, alcohol, a late meal, poor sleep or some medicines. Wind down "
     "before bed, skip alcohol and scary shows late, and write down what's worrying you. One that comes back can be "
     "rewritten: in the day, write it with a new, better ending and picture that. Nightmares often, or after something "
     "frightening happened, are worth telling a doctor; there's good treatment."),
    (r"\bmy mind (?:races|is racing|won'?t (?:stop|shut off))\b|\b(?:can'?t|cannot) (?:stop|turn off) my (?:brain|mind|"
     r"thoughts)\b",
     _sleep_answer("A racing mind at night")),
    (r"\broosters?\b.*\b(?:wakes?|waking|woke|crow\w*)\b",
     "A rooster crows at first light, so keep him in the dark longer: a coop with no windows facing east or covered "
     "ones, let out after you're up, and a coop farther from the bedroom. Earplugs, a fan or white noise and blackout "
     "curtains for you. A low ceiling over his roost so he can't stretch to crow can quiet him a little. Some breeds "
     "crow less; a rooster box at night is another way."),
    (r"\b(?:too hot|so hot|hot)\b.*\b(?:to sleep|sleep|bedroom)\b|\bbedroom is (?:too |so )?hot\b",
     _sleep_answer("Sleeping in a hot room without AC")),
    (r"\b(?:fall|falling|fell) asleep (?:on|in front of) the (?:couch|sofa|tv|recliner)\b",
     "Falling asleep on the couch usually means bedtime is later than your body wants, or nights are short. Go to bed "
     "when you're first sleepy instead of pushing through; get up and do the dishes after dinner instead of sitting "
     "down; and dim the lights. The couch nap steals the sleep you'd get in bed and leaves you awake at midnight."),
    (r"\b(?:wake up|get up|up) (?:at night )?to (?:pee|go to the bathroom|use the bathroom|urinate)\b|\bpee(?:ing)? (?:at|"
     r"every) night\b",
     "Waking to pee: drink most of your water earlier in the day and little in the last 2 hours, cut evening coffee, "
     "tea and alcohol, and go right before bed. Raising swollen legs in the evening helps too. Twice or more every "
     "night, or with burning, blood, a weak stream or great thirst, see a doctor (prostate, bladder or blood sugar)."),
)


BODY_THREE = (  # a hundred-and-sixteenth mixed day (2026-12-16): everyday aches said as they are, last, each with
    # when it's a doctor's (or an emergency's) instead
    (r"\bmy (?:knee|knees)\b[^?]*\b(?:hurts?|is sore|are sore|aches?|is aching|is killing me|is swollen)\b",
     "A sore knee: rest it from what hurts, ice 15 to 20 minutes a few times a day for the first couple of days, "
     "and an over-the-counter pain reliever if it's safe for you. Kneel on a pad, and ease back into squats, stairs "
     "and ladders. See a doctor if it's badly swollen, gives way or locks, you can't put weight on it, it's hot and "
     "red with a fever, or it isn't better in about two weeks."),
    (r"\bmy (?:shoulder|shoulders)\b[^?]*\b(?:hurts?|is sore|are sore|aches?|is aching|is stiff|is killing me)\b",
     "A sore shoulder from work: rest it from overhead work and heavy lifting a few days, ice early on and heat "
     "once it's stiff, and keep it moving gently (arm circles, a slow pendulum swing) so it doesn't freeze up. See a "
     "doctor if you can't lift your arm, it's weak, it hurts at night for weeks, or it came on after a fall. Shoulder "
     "or arm pain with chest pressure, shortness of breath or sweating is an emergency: call {emergency}."),
    (r"\bmy (?:feet|foot|heels?|arches?)\b[^?]*\b(?:hurts?|hurt|are sore|is sore|ache|aches|are killing me|is killing me)\b",
     "Sore feet: good boots with support, replaced once the soles wear (about a year of daily work), a cushioned "
     "insole, socks that wick, and rest with your feet up at night. Sharp heel pain with your first steps in the "
     "morning is plantar fasciitis: calf and foot stretches, and rolling your foot on a frozen water bottle. See a "
     "doctor for swelling, numbness, a sore that won't heal (above all with diabetes), or pain that lasts weeks."),
    (r"^\s*(?:hey mia,? )?i (?:have|got|caught|think i have) (?:a |the )?(?:cold|head cold|chest cold)\b|\bmy nose is (?:stuffy|stuffed up|runny|congested)\b|^\s*(?:hey mia,? )?i'?m (?:stuffed up|congested)\b"
     r"|^(?![^?]*\b(?:sleep|night|bed|baby|infant|dog|cat)\b)[^?]*\bwhat(?:'s| is)? (?:good for|helps?(?: with)?) (?:a )?(?:stuffy|stuffed.?up|runny) nose\b",  # sweep 594
     "A cold: rest, plenty of fluids, warm drinks and soup, honey for a cough (never for a baby under 1), salt-water "
     "gargles, and a saline rinse or steam for a stuffy nose. It usually runs 7 to 10 days. See a doctor for a fever "
     "over 103 F or lasting more than 3 days, trouble breathing, symptoms past 10 days, or getting better then much "
     "worse."),
    # sweep 594: a cold or the flu, and antibiotics for a sinus infection (each went to the model)
    (r"\b(?:a )?cold or (?:the )?flu\b|\b(?:the )?flu or (?:a )?cold\b|\bdifference between (?:a )?cold and (?:the )?flu\b",
     "A cold or the flu: a cold comes on slowly, mostly in the nose and throat, with little or no fever, and you can "
     "still get around. The flu hits fast, often within hours, with fever, chills, body aches and exhaustion that put "
     "you in bed; the cough is usually dry. A home test (many test for flu and COVID together) tells you for sure. "
     "Flu medicine works best in the first 48 hours, so call a doctor early if you're over 65, pregnant, or have "
     "asthma, diabetes or heart trouble. Trouble breathing, chest pain or confusion: get care now."),
    (r"\bantibiotics?\b[^?]*\bsinus\w*\b|\bsinus\w*\b[^?]*\bantibiotics?\b",
     "Antibiotics for a sinus infection: usually not. Most are viruses and clear in 7 to 10 days on their own; "
     "antibiotics don't touch a virus. Saline rinses, steam, fluids, and a decongestant or pain reliever help "
     "meanwhile. A doctor may give antibiotics if it lasts past 10 days without improving, gets better then worse, "
     "or comes with a fever over 102 F for 3 or more days or bad facial pain or swelling. Swelling around the eye, a "
     "stiff neck or confusion: get care now."),
    (r"\bmy (?:stomach|belly|tummy|gut)\b[^?]*\b(?:hurts?|is upset|aches?|is killing me|feels (?:bad|off|sick))\b"
     r"|^(?![^?]*\b(?:baby|infant|dog|cat|horse|goat|cow|calf)\b)[^?]*\bwhat (?:helps|is good for|(?:can|should) (?:i|we) (?:take|eat|do) for)\b"
     r"[^?]*\b(?:an? )?(?:upset|sick|sour) (?:stomach|tummy|belly)\b",  # what helps one: sweep 594
     "An upset stomach: sip water or an electrolyte drink, eat bland food (rice, toast, bananas, crackers) in small "
     "amounts, and skip alcohol, fat and coffee for a day. See a doctor if it lasts more than a couple of days or "
     "keeps coming back. Severe pain, pain low on the right side, a hard swollen belly, blood in vomit or stool, or "
     "pain with a high fever is an emergency: call {emergency} or go in now."),
    (r"\bmy eyes (?:are|feel) (?:dry|gritty|scratchy|tired|burning)\b",
     "Dry eyes: blink on purpose and look away from a screen every 20 minutes, use preservative-free artificial "
     "tears, drink water, wear safety glasses in wind and dust, and run a humidifier in winter. See an eye doctor for "
     "pain, a red eye that doesn't clear, changes in vision, or something in your eye you can't rinse out."),
    (r"\bmy allergies (?:are|have been) (?:bad|terrible|awful|acting up|killing me)\b|\ballergies are (?:bad|acting up)\b|\b(?:a lot of|lots of|high|heavy|so much) pollen\b|\bpollen (?:is|count is) (?:high|bad|terrible)\b",
     "Bad allergies: a non-drowsy antihistamine (loratadine, cetirizine or fexofenadine) and a steroid nose spray "
     "used daily through the season work best. Shower and change after outdoor work, keep windows shut on high "
     "pollen days, and wear a mask mowing or haying. Trouble breathing, wheezing, or swelling of the lips or throat "
     "is an emergency: call {emergency}."),
    (r"^\s*(?:hey mia,? )?i (?:have|got|'ve got|have got) (?:a |this )?(?:cough|nagging cough|dry cough|hacking cough)\b|^\s*(?:hey mia,? )?i (?:can'?t stop|keep) cough\w*\b",
     "A cough: fluids, honey in warm tea, steam, and a humidifier at night; most go in 2 to 3 weeks after a cold. "
     "Dust, hay and smoke make it worse: wear an N95 for dusty work. See a doctor for a cough past 3 weeks, with a "
     "fever, green or bloody phlegm, wheezing or night sweats. Trouble breathing or chest pain: call {emergency}."),
    (r"\bmy (?:wrist|wrists|hand|hands|elbow|forearm|thumb)\b[^?]*\b(?:hurts?|hurt|is sore|are sore|aches?|is numb|are numb|tingl\w*)\b",
     "A sore wrist or elbow from work: rest it from the motion that hurts, ice it, and keep your wrist straight "
     "when you grip; a wrist brace at night helps. Numbness or tingling in the fingers, worse at night, is often "
     "carpal tunnel. Pain on the outside of the elbow when you grip is tennis elbow. See a doctor if it's swollen, "
     "weak, numb, or not better in two weeks."),
    (r"^\s*(?:hey mia,? )?i'?m (?:so |really |all )?(?:sore|stiff|beat up) (?:from|after) (?:work|working|the work|yesterday|lifting|splitting|chopping|haying|building)\b"
     r"|^\s*(?:hey mia,? )?what (?:helps?|is good for|'s good for) (?:with )?sore (?:muscles|arms|legs|shoulders) (?:from|after) (?:work|working|a long day|a day'?s work)\b",  # sweep 576
     "Sore from work: it peaks a day or two after and fades in a few days. Keep moving gently (a walk, easy "
     "stretching), drink water, get a good night's sleep, and use heat or a warm shower on stiff muscles. Ramp up "
     "hard work over a couple of weeks. See a doctor for sharp pain, swelling, dark brown pee after very hard work, "
     "or pain that doesn't ease in about a week."),
    (r"^\s*(?:hey mia,? )?i (?:have|got|keep getting) (?:a )?(?:cramps?|charley horses?) in my (?:leg|legs|calf|calves|foot|feet|thigh)\b|\bmy (?:leg|calf|foot) (?:is cramping|keeps cramping|cramped up)\b",
     "A leg cramp: stretch it now (straighten the leg and pull your toes toward you), massage it, and walk on it. "
     "To prevent them: drink more water, especially working in heat, stretch your calves before bed, and eat foods "
     "with potassium and magnesium (bananas, beans, greens, nuts). See a doctor for cramps that come often, a calf "
     "that stays swollen, red and warm (a clot is possible), or cramps with weakness."),
    (r"^\s*(?:hey mia,? )?i (?:got|have) (?:a )?(?:small |little )?cut on my (?:hand|finger|arm|leg|thumb)\b",
     "A cut: press on it with a clean cloth for 10 minutes without peeking to stop the bleeding. Rinse it under "
     "running water, put on an antibiotic ointment and a bandage, and change it daily. See a doctor if it's deep or "
     "gaping, won't stop bleeding after 10 minutes of pressure, was from something rusty or dirty and your tetanus "
     "shot is over 5 years old, or gets red, hot and swollen. Bleeding that soaks through or spurts: call {emergency}."),
    (r"^\s*(?:hey mia,? )?i'?m (?:always|so|really|constantly) tired\b|^\s*(?:hey mia,? )?i'?m tired all the time\b",
     "Always tired: start with the basics: 7 to 9 hours of sleep on a regular schedule, water through the day, "
     "regular meals with protein, less caffeine after noon and less alcohol, and some daylight in the morning. If "
     "it's been weeks, see a doctor: low iron, thyroid, blood sugar, sleep apnea (loud snoring) and depression are "
     "common causes and all treatable."),
    (r"^\s*(?:hey mia,? )?i'?m (?:out of breath|short of breath|winded) (?:going up|on|climbing|walking up) (?:the )?(?:stairs|steps|a hill|hills)\b",
     "Getting out of breath on stairs is worth a doctor's visit, even if it's just being out of shape: they can "
     "check your heart, lungs and blood count. Build up with regular walking, a little farther each week. Shortness "
     "of breath that's sudden, at rest, or comes with chest pain, pressure, fainting or a racing heart is an "
     "emergency: call {emergency}."),
)


BODY_FOUR = (  # a hundred-and-sixty-sixth mixed day (2026-12-18): a body's day said as it happened, last
    (r"\b(?:sore|stiff|aching) (?:from|after) (?:the gym|working out|my workout|lifting|exercise|leg day|a run|running)\b",
     "Sore a day or two after exercise is normal (it peaks around 48 hours): keep moving gently (a walk, light "
     "stretching), drink water, eat some protein, and sleep. Work a different part or go lighter until it eases. "
     "Sharp pain, swelling, or dark urine with severe soreness after a hard session is a doctor's, today."),
    (r"\bwoke up (?:at \d{1,2}(?::\d\d)? ?(?:am|a\.m\.)?|in the middle of the night|too early)\b.*\b(?:couldn'?t|could not|can'?t) "
     r"(?:get back to|fall back) (?:to )?sleep\b|\b(?:keep|always) waking up (?:at night|in the night|at \d|too early)\b",
     "Waking in the night: don't check the clock or the phone. If you're awake more than about 20 minutes, get up, "
     "keep the lights low and do something dull until sleepy, then go back. Keep the room cool and dark, skip "
     "alcohol and caffeine late in the day, and get up at the same time anyway. If it's most nights for weeks, a "
     "doctor can help (CBT for insomnia works well)."),
    (r"\b(?:leg|calf|foot) cramps?\b|\bcharley horses?\b",
     "Leg cramps at night: stretch the calf before bed (lean into a wall, heel down, 30 seconds a side), drink "
     "enough during the day, and when one hits, pull your toes toward you or stand on that leg. Working hard in "
     "the heat without enough water and salt brings them on. Cramps most nights, with swelling or a leg that's "
     "red and warm, are a doctor's."),
    (r"\b(?:getting|have|got) a cold sore\b|\bcold sores?\b",
     "A cold sore: start a cream (docosanol, over the counter) or ask a doctor for an antiviral at the first "
     "tingle; it shortens it. Don't touch or pick it, wash your hands, and don't share cups or kiss until it's "
     "healed. Lip balm with sunscreen helps stop the next one, since sun and colds set them off."),
    (r"\b(?:feel|feeling|i'?m) (?:so |really )?bloated\b",
     "Bloating: usually gas from what you ate (beans, onions, cabbage, carbonated drinks, eating fast) and it passes "
     "in hours. A walk helps it move, and peppermint tea eases it. Keeping a note of what came before shows what "
     "sets it off. Bloating that lasts weeks, with weight loss, blood, or a hard painful belly, is a doctor's."),
    (r"\bsneezing (?:all day|a lot|nonstop|so much)\b",
     "Sneezing all day: if it's itchy eyes and a clear runny nose, it's likely allergies (dust, hay, mold, pollen): "
     "an over-the-counter antihistamine and a saline rinse help, and a mask for hay and dusty jobs. With a sore "
     "throat, aches or a fever, it's a cold: rest and fluids."),
    (r"\b(?:didn'?t|did not) (?:get|sleep) (?:much|enough|well)(?: sleep)?(?: last night)?\b|\bonly (?:got|slept) "
     r"(?:\d|a few|three|four|five) hours?\b",
     "A short night: get daylight early and move around, have caffeine in the morning only, and do the hardest "
     "thinking work first. A 20-minute nap before 3pm helps; a long one makes tonight worse. Be careful with "
     "chainsaws, driving and heavy machines when you're short on sleep. Go to bed at your usual time, not hours early."),
)
BODY_FIVE = (  # a hundred-and-seventy-eighth mixed day (2026-12-18): fitness asked about, last of all
    (r"\b(?:workouts?|exercises?|routine)\b[^?]*\b(?:for (?:my |the )?(?:back|lats|upper back))\b|\bback (?:workout|exercises?|day)\b",
     "A back workout: rows (dumbbell, barbell or a band, 3 sets of 8 to 12), pull-ups or lat pulldowns (assisted or "
     "negatives to start), face pulls or reverse flyes for the upper back and shoulders, and for the lower back a "
     "hip hinge (Romanian deadlift, light) and back extensions or bird dogs. Twice a week, a day of rest between, "
     "the weight light enough to keep a flat back. Sharp pain or pain down a leg means stop."),
    (r"\b(?:get rid of|relieve|help|ease|fix|cure)\b[^?]*\bsore (?:muscles?|legs?|arms?)\b|\bsore muscles?\b[^?]*\b(?:help|remedy|relief)\b",
     "Sore muscles (it peaks a day or two after): keep moving gently, a walk or an easy version of the same exercise, "
     "which eases it faster than resting still. Light stretching, a foam roller, a warm bath or shower, water, protein "
     "and sleep help; an anti-inflammatory takes the edge off if you need it. It goes in 3 to 5 days, less as you get "
     "used to the work. Sharp pain, swelling, or dark urine with severe soreness is a doctor's, today."),
    (r"\b(?:ok|okay|bad|safe|fine|good)\b[^?]*\b(?:work ?out|exercis\w*|lift\w*|train\w*) every day\b|\b(?:work ?out|"
     r"exercis\w*|lift\w*) every day\b[^?]*\b(?:ok|okay|bad|safe|fine)\b",
     "Working out every day: moving every day is good (walking, easy cardio, mobility). Hard training of the same "
     "muscles wants about 48 hours between, so a daily lifter splits it (upper one day, lower the next) and keeps one "
     "or two easy days a week. Signs you need more rest: soreness that doesn't clear, worse sleep, a higher resting "
     "heart rate, and lifts going backward."),
    (r"\bwhat(?:'s| is) a good warm[- ]?up\b|\bhow (?:do|should) (?:i|you) warm up\b|\bwarm[- ]?up routine\b",
     "A good warm-up, 5 to 10 minutes: a few minutes of easy cardio (a brisk walk, a bike, jumping jacks) until "
     "you're a little warm, then moving stretches for what you'll use (leg swings, arm circles, hip circles, walking "
     "lunges, bodyweight squats), then a light set or two of your first lift before the real ones. Hold-still "
     "stretches belong after."),
    (r"\bcreatine\b",
     "Creatine monohydrate is the most studied supplement there is: about 3 to 5 grams a day, any time, with water, "
     "no loading needed. It helps strength and short, hard efforts a little, and adds a few pounds of water to the "
     "muscles. It's considered safe for healthy adults; with kidney disease, or on medicines for the kidneys, ask a "
     "doctor first. Food, sleep and training matter far more."),
    (r"\b(?:more energy|tired|sleepy|slump|crash|drag\w*)\b[^?]*\bafternoon\b|\bafternoon\b[^?]*\b(?:slump|crash|tired|sleepy|energy)\b",
     "The afternoon slump: a lunch with protein and fiber rather than mostly sugar or white bread, water (thirst feels "
     "like tiredness), a 10-minute walk outside in daylight, and caffeine before about 2 pm only, so it doesn't cost "
     "tonight's sleep. A 10 to 20 minute nap works if you can. A slump every day despite enough sleep is worth a "
     "doctor's look (iron, thyroid, sleep apnea)."),
    (r"\b(?:stop|quit|cut out|curb)\b[^?]*\b(?:snack\w*|eating)\b[^?]*\b(?:at )?night\b|\b(?:late[- ]night|night ?time|night) snack\w*\b",
     "Night snacking: eat enough in the day, with protein at each meal, since most of it is plain hunger by evening. "
     "Have a set end to the kitchen (brush your teeth after dinner), keep the snacks you graze on out of the house, "
     "and plan one small evening snack if you want one. Tired and bored count too: a walk, tea, or bed earlier."),
    (r"\b(?:good|simple|daily|basic|easy)\b[^?]*\bstretch\w* (?:routine|program)\b|\bstretch\w* routine\b",
     "A simple stretching routine, after exercise or before bed, each held 30 seconds, breathing slowly, never to "
     "pain: hamstrings (one leg out, reach to the toes), hip flexors (a long lunge, hips forward), quads (heel to "
     "glute), glutes (figure four), calves (against a wall), chest (a hand on a doorway, turn away), shoulders (arm "
     "across the body), and the back (child's pose, then a gentle twist lying down). Ten minutes, most days, "
     "is what makes it work."),
)


_MY_BMI = re.compile(r"\b(?:my|i)\b[^?]*\bbmi\b|\bbmi\b[^?]*\b(?:i'?m|i am|for me|at)\b", re.I)


def _bmi(said: str) -> Optional[str]:
    """His BMI from the height and weight in his words ("I'm 6 foot and 200 pounds, what's my BMI?": 27.1, the
    overweight range), or the ask for them when "my BMI" comes without both; None when the words aren't his BMI."""
    if not _MY_BMI.search(said):
        return None
    inches = None
    feet = re.search(r"\b(\d)\s*(?:'|ft|foot|feet)\s*(?:(\d{1,2})(?!\d)\s*(?:\"|in(?:ch(?:es)?)?)?)?", said, re.I)
    if feet:
        inches = int(feet.group(1)) * 12 + int(feet.group(2) or 0)
    elif re.search(r"\b(\d{2,3})\s*(?:in|inches)\b", said, re.I):
        inches = int(re.search(r"\b(\d{2,3})\s*(?:in|inches)\b", said, re.I).group(1))
    elif re.search(r"\b(\d{3})\s*cm\b", said, re.I):
        inches = int(re.search(r"\b(\d{3})\s*cm\b", said, re.I).group(1)) / 2.54
    pounds = None
    lb = re.search(r"\b(\d{2,3}(?:\.\d)?)\s*(?:pounds?|lbs?)\b", said, re.I)
    kg = re.search(r"\b(\d{2,3}(?:\.\d)?)\s*(?:kg|kilos?|kilograms?)\b", said, re.I)
    if lb:
        pounds = float(lb.group(1))
    elif kg:
        pounds = float(kg.group(1)) * 2.20462
    if not inches or not pounds or not 48 <= inches <= 90:
        return ("Tell me your height and weight (\"I'm 5 foot 10 and 180 pounds, what's my BMI?\") and I'll work it "
                "out: 18.5 to 24.9 is the usual healthy range.")
    value = 703 * pounds / inches ** 2
    band = ("underweight" if value < 18.5 else "the healthy range" if value < 25 else "overweight" if value < 30
            else "obese")
    return (f"Your BMI is {value:.1f}, {band} by the usual bands (18.5 to 24.9 healthy, 25 to 29.9 overweight, 30 and up "
            "obese). It misjudges muscular people and older adults; a waist under half your height is another quick "
            "check.")


BODY_SIX = (  # a hundred-and-eighty-eighth mixed day (2026-12-18): each went to the model; medicines only as labeled
    (r"\bhow (?:much|many) (?:ibuprofen|advil|motrin)\b|\b(?:ibuprofen|advil|motrin)\b[^?]*\b(?:max\w*|how many|a day|"
     r"too much|limit|dose)\b",
     "Ibuprofen (Advil, Motrin), adults, over the counter: follow the package. Usually 200 to 400 mg every 4 to 6 "
     "hours, with food, and no more than 1,200 mg in 24 hours unless a doctor says otherwise. Ask a pharmacist or "
     "doctor first with kidney or stomach trouble, ulcers, a blood thinner, high blood pressure, heart trouble, or "
     "pregnancy. Took too much: poison control now, even if you feel fine."),
    (r"\bhow (?:do|can|should) (?:i|we|you) stretch (?:my |the |your |a )?(?:lower|low) back\b|"  # sweep 576
     r"\b(?:stretch(?:es)?|exercises?)\b[^?]*\b(?:lower |low )?back (?:pain|ache|hurts?)\b|\b(?:lower |low )?back "
     r"(?:pain|ache)\b[^?]*\b(?:stretch(?:es)?|exercises?)\b",
     "Stretches for a sore lower back, gently, never into sharp pain: knee to chest (lying down, one knee at a time, "
     "30 seconds), cat-cow on hands and knees (10 slow rounds), child's pose (30 seconds), pelvic tilts (lying with "
     "knees bent, flatten the back to the floor, 10 times), and a figure-four stretch for the hips. Keep walking a "
     "little each day; bed rest makes it slower. Numbness in the groin, trouble with your bladder or bowels, or a leg "
     "going weak: your emergency number. Pain past 4 to 6 weeks, after a fall, or with a fever: a doctor."),
    (r"\b(?:i(?:'m| am)?|i feel|feeling|always|so) (?:tired|exhausted|worn out|wiped out) (?:all the time|constantly|"
     r"every day|no matter (?:how much|what))\b|\bwhy am i (?:always|so) (?:tired|exhausted)\b",
     "Tired all the time: the usual causes first. Sleep (7 to 9 hours, at the same times), water, meals with protein "
     "and not just sugar, caffeine before noon only, alcohol, a screen in bed, and moving every day. If it's gone on "
     "two weeks or more with good sleep, see a doctor: a blood test checks for low iron (anemia), thyroid, blood sugar "
     "and vitamin D, and snoring with daytime sleepiness can be sleep apnea. Feeling down or not enjoying things too "
     "is worth saying to them as well."),
    # sweep 377: a sick day (each went to the model); medicines only as labeled, a doctor's signs with each
    (r"\b(?:break|bring down|lower|get (?:rid of|down))\b[^?]*\bfever\b|\bfever\b[^?]*\b(?:go down|come down|break)\b",
     "Bringing a fever down: acetaminophen (Tylenol) or ibuprofen (Advil) at the label dose, plenty of fluids, rest, "
     "light clothes and a light blanket, and a lukewarm (not cold) washcloth or bath. A fever is the body fighting the "
     "illness, so it only needs bringing down for comfort. A doctor for 103 F or higher, over 3 days, or with a stiff "
     "neck, rash, confusion or trouble breathing."),
    (r"\b(?:go|going) (?:in )?to (?:work|school|church)\b[^?]*\b(?:flu|cold|sick|fever|covid|stomach bug)\b|\b(?:stay|staying) home\b"
     r"[^?]*\b(?:flu|cold|sick|fever|covid|stomach bug)\b",
     "Stay home with the flu or any fever: until you've gone 24 hours without a fever and without fever medicine, and "
     "feel better (most people miss 3 to 5 days). With a stomach bug, 48 hours after the last vomiting or diarrhea. A "
     "plain cold without fever is your call: wash your hands often, cough into your elbow, and wear a mask around "
     "others."),
    (r"\b(?:take|medicine|meds?|decongestant|spray)\b[^?]*\b(?:stuffy|stuffed.?up|congest\w*|blocked) (?:nose|sinuses?)?\b|\b(?:stuffy|"
     r"stuffed.?up|congested) nose\b[^?]*\b(?:take|medicine|meds?)\b",
     "A stuffy nose: saline spray or rinses (distilled or boiled water in a neti pot), steam, and fluids help anyone. "
     "Pseudoephedrine (Sudafed, from behind the pharmacy counter) works best; phenylephrine pills barely work. A "
     "decongestant nose spray (oxymetazoline, Afrin) works fast but only 3 days at most, or it rebounds worse. Ask the "
     "pharmacist first with high blood pressure, heart trouble or other medicines."),
    (r"\bwhat (?:should|can|do) (?:i|you) eat\b[^?]*\b(?:sick|ill|flu|cold|stomach bug|nauseous|upset stomach)\b|\b(?:food|eat\w*)\b"
     r"[^?]*\bwhen (?:i'?m|you'?re|you are|i am) (?:sick|ill)\b",
     "Eating when you're sick: fluids matter most (water, broth, tea, an electrolyte drink). Then what sounds good: "
     "chicken soup, broth, toast, crackers, rice, bananas, applesauce, eggs, oatmeal, yogurt. With an upset stomach, "
     "bland and small, starting with sips and crackers. Skip greasy, spicy food and alcohol until you're better."),
    (r"^\s*(?:hey mia,? )?i (?:just )?(?:threw up|vomited|puked|have been (?:throwing up|vomiting)|keep (?:throwing up|vomiting)|"
     r"can'?t stop (?:throwing up|vomiting))\b",
     "After throwing up: rest your stomach for an hour, then small sips of water or an electrolyte drink every few "
     "minutes, and bland food (crackers, toast, rice, bananas) once that stays down. Get care for vomiting over 24 "
     "hours (12 for a child), no keeping liquids down, signs of dehydration (no pee for 8 hours, dizziness), blood or "
     "what looks like coffee grounds, a hard belly, or a bad headache with a stiff neck."),
    (r"\bwhen\b[^?]*\b(?:doctor|urgent care|er|clinic)\b[^?]*\bcough\w*\b|\bcough\w*\b[^?]*\b(?:see|go to|call) (?:a |the )?(?:doctor|"
     r"urgent care|clinic)\b",
     "A cough and the doctor: see one for a cough past 3 weeks, a fever over 3 days or 103 F or more, green, brown or "
     "bloody phlegm, wheezing, night sweats or weight loss, or one that came back worse after you were getting "
     "better. Trouble breathing, chest pain or blue lips: call your emergency number."),
)


def body_rule(words: str) -> Optional[str]:
    """Pure logic. The rule of thumb his words ask about (`SLEEP_FIRST`, a cough keeping him awake (sweep 377), working nights and waking with a headache,
    then `RULES`, then `EXERCISE`, an exercise sweep's how-tos, then `SLEEP`, a sleep sweep's, then `BODY_THREE`,
    everyday aches said as they are, each with when it's a doctor's, then `SLEEP_TWO` (a stuffy nose asked with medicine is BODY_SIX's, sweep 377), sleep said as it is, then `BODY_FOUR`, a body's day said as it happened (sweep 166), then `BODY_FIVE`, fitness asked about (sweep 178), then `BODY_SIX`, ibuprofen's dose, a sore back's stretches and being tired all the time (sweep 188);
    his own BMI first, worked out from the height and weight he gives (`_bmi`);
    "{emergency}" is said as "your emergency number": body_rule has no person to read the country from), or None."""
    said = str(words or "")
    worked = _bmi(said)  # his own BMI from his height and weight (sweep 178)
    if worked:
        return worked
    for pattern, answer in SLEEP_FIRST + RULES + EXERCISE + SLEEP + BODY_THREE + SLEEP_TWO + BODY_FOUR + BODY_FIVE + BODY_SIX:
        if re.search(pattern, said, re.I):
            return answer.replace("call {emergency}", "call your emergency number").replace("{emergency}", "your emergency number")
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
