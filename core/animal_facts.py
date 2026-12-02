"""
core.animal_facts
===================

The livestock facts a homesteader asks every season, in code (a sweep of animal care, 2026-12-01: each went to the
model, and "how old do pullets start laying?" had reached "why aren't my hens laying?"). Typical figures from
land-grant extension guides, said as typical:

- **Gestation** (`GESTATION`): each animal's days carrying, and with a breeding date said ("she was bred on March
  3", "bred 3/14") the due date and the days left (`due_date`).
- **Breeding age** (`BREED_AGE`): when a female is first bred, by age and size.
- **Litters** (`LITTER`): the young a birth usually brings.
- **Lifespans** (`LIFESPAN`): how long each lives, and its productive years.
- **Hens and a rooster** (`HENS_PER_ROOSTER`) and **when pullets lay** (`POINT_OF_LAY`).

`say(context, words)` answers whichever his words ask, for the animal they name; asked of one it doesn't have, it
says which it knows. Read only.
"""

from __future__ import annotations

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
POINT_OF_LAY = ("Pullets start laying at about 18 to 22 weeks: sex-links and Leghorns near 18, heavy breeds like "
                "Orpingtons and Brahmas near 24 to 28. Shortening days in fall can hold off a late pullet until "
                "spring. The first eggs are small; a red, swollen comb and squatting when you reach down mean it's "
                "close. Switch to layer feed and set out oyster shell then, not before.")

_MONTHS = ("january", "february", "march", "april", "may", "june", "july", "august", "september", "october",
           "november", "december")


def animal_in(words: str, table: dict) -> Optional[str]:
    """Pure logic. The table's animal his words name, or None ("does" is a goat only where breeding or carrying is
    asked, never "how long does it take": the word is looked for after the question's own "does")."""
    said = re.sub(r"^\s*(?:hey mia,? )?(?:how (?:long|old|many|much)|when|what)\s+(?:does|do|is|are|can|should)\b",
                  "", str(words or ""), flags=re.I)
    for name, row in table.items():
        pattern = row[0] if isinstance(row, tuple) else name
        if re.search(rf"\b(?:{pattern})\b", said, re.I):
            return name
    return None


def bred_on(words: str, today: date) -> Optional[date]:
    """Pure logic. The breeding date his words give ("bred on March 3", "bred 3/14", "on the 3rd of March"), in the
    last year (a date ahead of today is last year's), or None."""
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
    try:
        when = date(today.year, month, day)
    except ValueError:
        return None
    return when if when <= today else date(today.year - 1, month, day)


def due_date(animal: str, bred: date, today: date) -> str:
    """Pure logic. The due date and window from a breeding date, and the days left (or past)."""
    typical, low, high = GESTATION[animal][1]
    due = bred + timedelta(days=typical)
    left = (due - today).days
    when = f"{due:%B} {due.day}"
    tail = (f", {left} days from now" if left > 0 else " today" if left == 0 else f", {-left} days ago: past due")
    return (f"Bred {bred:%B} {bred.day}, she's due about {when}{tail} (anywhere from {(bred + timedelta(days=low)):%B} "
            f"{(bred + timedelta(days=low)).day} to {(bred + timedelta(days=high)):%B} {(bred + timedelta(days=high)).day}).")


def say(context, words: str = "", today: Optional[date] = None) -> str:
    """The fact his words ask for the animal they name (see the module's opening)."""
    today = today or date.today()
    said = str(words or "")
    if re.search(r"\bhens? (?:per|to|for) (?:a|one|each) rooster|\brooster (?:per|for|to) (?:how many )?hens?\b|"
                 r"\bhow many hens (?:per|for|to|does|can) (?:a|one)? ?rooster", said, re.I):
        return HENS_PER_ROOSTER
    if re.search(r"\b(?:pullets?|hens?|chickens?)\b", said, re.I) and re.search(
            r"\bhow old\b|\bwhat age\b|\bwhen (?:do|will|does|should)\b[^?]*\bstart (?:laying|to lay)", said, re.I):
        return POINT_OF_LAY
    if re.search(r"\bhow long (?:do|does|will|can)\b[^?]*\blive\b|\blife ?span\b|\blife expectancy\b", said, re.I):
        animal = animal_in(said, LIFESPAN)
        if animal is None:
            return "Which animal? I have " + ", ".join(LIFESPAN) + "."
        return f"A {animal} lives {LIFESPAN[animal][1]}."
    if re.search(r"\b(?:litter|how many (?:babies|kids|kits|piglets|lambs|calves|puppies|kittens|young))\b", said, re.I):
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
    animal = animal_in(said, GESTATION)
    if animal is None:
        return "Which animal? I have " + ", ".join(GESTATION) + "."
    (typical, low, high), note = GESTATION[animal][1], GESTATION[animal][2]
    bred = bred_on(said, today)
    if bred:
        return due_date(animal, bred, today) + (f" ({note.capitalize()}.)" if note else "")
    return (f"A {animal} carries about {typical} days ({low} to {high})" + (f": {note}" if note else "") +
            ". Tell me when she was bred (\"bred on March 3\") and I'll say her due date.")


def register_animal_fact_actions(registry) -> None:
    """Registers animal_facts (read only)."""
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
