"""
core.pet_said
===============

His pets' own records said and asked in his words, in code (the hundred-and-eighty-second mixed sweep, 2026-12-18:
"how old is Biscuit?", "I gave Biscuit his heartworm pill", "when did I last give Biscuit his flea medicine?",
"Biscuit weighs 62 pounds", "how much does Biscuit weigh?" and "when is Biscuit due for shots?" all went to the
model, which has no pet's records). Only for a pet of his by name (core/relationships_manager.Pet), so a person's
name is never taken for one; "the dog" or "my cat" is his pet's name when he has just one of that kind (`_named`,
sweep 219):

- **A dose given** (`_GAVE`): kept as a dated medical note through the tool update_pet ("Gave heartworm pill").
- **The last dose** (`_LAST_GAVE`; asked of the pet, "when did Biscuit last get his heartworm pill", `_LAST_GOT`, sweep
  334): the newest dated medical line naming it, with the days since.
- **His weight** (`_WEIGHS`, `_WEIGH_ASK`): kept as a dated note ("Weighs 62 lb"); asked, the newest one.
- **His age** (`_AGE_ASK`): from his birthday (or adoption day), else asks for it.
- **A dose due** (`_DUE_DOSE`, sweep 219): flea, tick, heartworm or wormer: the last one kept and a month on.
- **The last vet visit** (`_VET_ASK`, sweep 219): the newest dated medical line naming the vet, a checkup or exam.
- **Shots** (`_SHOTS_ASK`): the newest vaccine line and what's usual (yearly or every three years, by the vaccine
  and the vet), never a due date made up.

- **A pet added** (`_ADD_PET`, sweep 235): "add my dog Rex", "we got a puppy named Rex", through add_pet, never twice.
- **A vet appointment** (`_VET_ON`, sweep 235): "Rex goes to the vet on January 5 at 2pm" put on his calendar
  ("Rex vet appointment", add_calendar_event, the day read by core/plan_mentions), and **the next one** asked
  (`_VET_NEXT`), from his calendar.

- **A shot given** (`_GOT_SHOT`, sweep 310): "Rex got his rabies shot today" kept as a dated medical note, so
  "when is Rex due for shots" has it.
- **A shot's due date** (`_SHOT_DUE_SAID`, `_SHOT_DUE_ASK`, sweep 285): "Rex's rabies shot is due in March" kept as a
  dated medical note and given back, never counted as a shot given.
- **His pets and their food** (`_pets_said`, sweep 285): "what pets do I have?", "Rex eats Purina" kept, "what does
  Rex eat?" asked.

`answer` gives None for anything else. Only update_pet, add_pet and add_calendar_event change anything.
"""

from __future__ import annotations

import re
from datetime import date
from typing import Optional

from core.logger import get_logger

log = get_logger(__name__)

_NAME = r"(?P<name>[A-Z][a-zA-Z'-]{1,20})"
_GAVE = re.compile(r"^\s*(?:i |we )?(?:just )?gave " + _NAME + r" (?:his|her|its|the|a|an|their) (?P<what>[a-z][a-z -]{2,40}?)"
                   r"(?: today| this morning| tonight)?\s*[.!]*\s*$", re.I)
# sweep 310: "Biscuit got his rabies shot today" went to the model; kept like a dose given
_GOT_SHOT = re.compile(r"^\s*" + _NAME + r" (?:got|had|just got|just had|has had) (?:his |her |its |their |a |an |the )?"
                       r"(?P<what>(?:(?:rabies|distemper|parvo|dhpp|bordetella|lepto|fvrcp|felv|annual|yearly|puppy|kitten) )?"
                       r"(?:shots?|vaccines?|vaccinations?|booster)|vaccinated)(?: today| this morning| this afternoon)?"
                       r"\s*[.!]*\s*$", re.I)
_LAST_GAVE = re.compile(r"^\s*when (?:did|was the last time) (?:i|we) (?:last )?(?:give|gave) " + _NAME + r" (?:(?:his|her|its|the|"
                        r"a|an|their) )?(?P<what>[a-z][a-z -]{2,40}?)(?: last)?\s*[?.!]*\s*$", re.I)
# "when did Biscuit last get his heartworm pill" (sweep 334: the model's), asked of the pet, read the same way
_LAST_GOT = re.compile(r"^\s*when (?:did|was the last time) " + _NAME + r" (?:last )?(?:get|got|have|had) (?:(?:his|her|its|"
                       r"the|a|an|their) )?(?P<what>[a-z][a-z -]{2,40}?)(?: last)?\s*[?.!]*\s*$", re.I)
# sweep 285: "Biscuit's rabies shot is due in March" kept; "when is Biscuit's rabies shot due?" asked
_SHOT_DUE_SAID = re.compile(r"^\s*" + _NAME + r"'s (?P<what>(?:rabies|distemper|parvo|dhpp|bordetella|lepto|fvrcp|felv|"
                            r"booster)[a-z ]{0,20}?) (?:is|are) due (?P<when>(?:in|on|by|next) [A-Za-z0-9 ,]{2,30}?)"
                            r"\s*[.!]*\s*$")
_SHOT_DUE_ASK = re.compile(r"^\s*when (?:is|are|'s) " + _NAME + r"'s (?:next )?(?:rabies|distemper|parvo|dhpp|bordetella|"
                           r"lepto|fvrcp|felv|booster)?[a-z ]{0,20}?(?:shots?|vaccines?|booster)? due\s*[?.!]*\s*$", re.I)
# sweep 285: "what pets do I have?"; "Biscuit eats Purina" kept and "what does Biscuit eat?" asked
_PETS_ASK = re.compile(r"^\s*(?:what|which) (?:pets|animals) do (?:i|we) have\s*[?.!]*\s*$|^\s*(?:list|show me) "
                       r"(?:my|our) pets\s*[?.!]*\s*$", re.I)
_EATS = re.compile(r"^\s*" + _NAME + r" (?:eats|is (?:on|eating)) (?P<food>(?!\d)[A-Za-z0-9][A-Za-z0-9 &'-]{1,40}?)"
                   r"(?: food)?\s*[.!]*\s*$")
_EATS_ASK = re.compile(r"^\s*what (?:food )?does " + _NAME + r" eat\s*[?.!]*\s*$|^\s*what (?:food )?is "
                       + _NAME.replace("name", "name2") + r" (?:on|eating)\s*[?.!]*\s*$", re.I)
_WEIGHS = re.compile(r"^\s*" + _NAME + r" (?:weighs|is|was|weighed in at) (?P<n>\d{1,3}(?:\.\d)?) ?(?:pounds|lbs?)(?: now| today)?"
                     r"\s*[.!]*\s*$")
_WEIGH_ASK = re.compile(r"^\s*(?:how much does|what does) " + _NAME + r" weigh(?: now)?\s*[?.!]*\s*$", re.I)
_AGE_ASK = re.compile(r"^\s*how old is " + _NAME + r"(?: now)?\s*[?.!]*\s*$", re.I)
_SHOTS_ASK = re.compile(r"^\s*(?:when is|is) " + _NAME + r" due (?:for )?(?:his |her |its )?(?:shots|vaccines|vaccinations|"
                        r"rabies|booster)\s*[?.!]*\s*$|^\s*when (?:did|was) " + _NAME.replace("name", "name2")
                        + r" (?:last )?(?:get|have|got|had) (?:his |her |its )?(?:shots|vaccines|rabies shot)(?: last)?"
                        r"\s*[?.!]*\s*$", re.I)
_VACCINE = re.compile(r"\b(?:shots?|vaccin\w*|rabies|dhpp|distemper|parvo|bordetella|lepto\w*|fvrcp|felv)\b", re.I)


_SPECIES = {"dog": "Dog", "puppy": "Dog", "pup": "Dog", "cat": "Cat", "kitten": "Cat", "horse": "Horse", "goat": "Goat",
            "rabbit": "Rabbit", "bunny": "Rabbit", "bird": "Bird", "parrot": "Bird", "hamster": "Hamster",
            "guinea pig": "Guinea pig", "pig": "Pig", "cow": "Cow", "lizard": "Lizard", "snake": "Snake", "turtle": "Turtle"}
_ADD_PET = re.compile(r"^\s*(?:please )?(?:add|we got|i got|we adopted|i adopted|we have|i have) (?:my|our|a new|a|the) "
                      r"(?:new )?(?P<kind>" + "|".join(sorted(_SPECIES, key=len, reverse=True)) + r")(?: named| called|,)? "
                      r"(?P<name>[A-Z][a-zA-Z'-]{1,20})(?: to (?:my |the )?pets)?\s*[.!]*\s*$", re.I)
_VET_ON = re.compile(r"^\s*(?P<name>[A-Z][a-zA-Z-]{1,20}) (?:goes|is going|has to go|needs to go|has an? (?:vet appointment|"
                     r"appointment at the vet|vet visit)|has a checkup)(?: to the vet)? (?:on |this |next )?(?P<when>[a-z]+"
                     r"(?: \d{1,2}(?:st|nd|rd|th)?)?|the \d{1,2}(?:st|nd|rd|th)?)(?: at (?P<time>\d{1,2}(?::\d\d)? ?"
                     r"(?:am|pm)))?\s*[.!]*\s*$", re.I)
_VET_NEXT = re.compile(r"^\s*when(?:'s| is) (?P<name>[A-Z][a-zA-Z-]{1,20})(?:'s)? (?:next )?(?:vet (?:appointment|visit|"
                       r"checkup)|checkup|appointment at the vet)\s*[?.!]*\s*$", re.I)


def _clock_24(said: str) -> str:
    """"2pm" or "9:30 am" as "14:00" / "09:30"; "" when none is said."""
    found = re.fullmatch(r"(\d{1,2})(?::(\d\d))? ?(am|pm)", (said or "").strip().lower())
    if not found:
        return ""
    hour = int(found.group(1)) % 12 + (12 if found.group(3) == "pm" else 0)
    return f"{hour:02d}:{found.group(2) or '00'}"


def _calendar_said(context, said: str, today: date) -> Optional[str]:
    """A pet added, a vet appointment put on the calendar, or the next one read from it (sweep 235); None otherwise."""
    actions = getattr(context, "assistant_actions", None)
    added = _ADD_PET.match(said)
    if added and actions is not None and getattr(context, "relationships", None) is not None:
        name = added.group("name")[:1].upper() + added.group("name")[1:]
        if _pet(context, name) is not None:
            return f"{name} is already in Pets."
        return actions.execute(context, "add_pet", {"name": name, "species": _SPECIES[added.group("kind").lower()]})
    found = _VET_ON.match(said)
    if found and actions is not None and _pet(context, found.group("name")) is not None:
        from core.plan_mentions import _day

        day = _day(found.group("when").lower(), today)
        if day is None:
            return None
        pet = _pet(context, found.group("name"))
        args = {"title": f"{pet.name} vet appointment", "date": day}
        if _clock_24(found.group("time") or ""):
            args["time"] = _clock_24(found.group("time"))
        return actions.execute(context, "add_calendar_event", args)
    found = _VET_NEXT.match(said)
    if found and _pet(context, found.group("name")) is not None:
        pet = _pet(context, found.group("name"))
        try:
            events = sorted([e for e in context.calendar.all_events() if (e.date or "")[:10] >= today.isoformat()
                             and pet.name.lower() in str(e.title).lower()
                             and re.search(r"\b(?:vet|checkup)\b", str(e.title), re.I)],
                            key=lambda e: (e.date, getattr(e, "time", "") or ""))
        except Exception:  # noqa: BLE001  no calendar to read
            return None
        if not events:
            return (f"I don't have a vet appointment for {pet.name} on your calendar. Say \"{pet.name} goes to the vet "
                    "on January 5\" and I'll put it there.")
        day = date.fromisoformat(events[0].date[:10])
        days = (day - today).days
        at = f" at {events[0].time}" if getattr(events[0], "time", "") else ""
        return (f"{pet.name}'s vet appointment is {day:%A, %b} {day.day}{at}, "
                + ("today." if days == 0 else "tomorrow." if days == 1 else f"in {days} days."))
    return None


def _pet(context, name: str):
    """His pet by that exact name (case aside), or None."""
    rel = getattr(context, "relationships", None)
    if rel is None or not name:
        return None
    try:
        return next((p for p in rel.all_pets() if p.name.lower() == name.lower()), None)
    except Exception:  # noqa: BLE001  no pets then
        return None


_THE_PET = re.compile(r"\b(?:the|my|our) (?P<kind>dog|puppy|pup|cat|kitten|kitty)(?P<own>'s)?(?=\W|$)", re.I)
_KINDS = {"dog": "dog", "puppy": "dog", "pup": "dog", "cat": "cat", "kitten": "cat", "kitty": "cat"}


def _named(context, said: str) -> str:
    """His words with "the dog" (or "my cat", "the dog's") put as his pet's name, when he has exactly one pet of that
    kind (sweep 219: "when was the dog's last vet visit?" went to the model); unchanged otherwise, so two dogs are
    never guessed between."""
    rel = getattr(context, "relationships", None)
    if rel is None:
        return said
    try:
        pets = list(rel.all_pets())
    except Exception:  # noqa: BLE001  no pets then
        return said

    def put(found):
        kind = _KINDS[found.group("kind").lower()]
        same = [p for p in pets if _KINDS.get((p.species or "").strip().lower(), (p.species or "").strip().lower()) == kind]
        if len(same) != 1:
            return found.group(0)
        return same[0].name + (found.group("own") or "")
    return _THE_PET.sub(put, said)


_DUE_DOSE = re.compile(r"^\s*when (?:is|'s) " + _NAME + r" due (?:for )?(?:his |her |its |their |the |a |an )?(?:next )?"
                       r"(?P<what>(?:flea|tick|heartworm|flea and tick|worm(?:ing|er)?|dewormer)[a-z -]{0,25}?)\s*[?.!]*\s*$",
                       re.I)
_VET_ASK = re.compile(r"^\s*when (?:was|did) (?P<name>[A-Z][a-zA-Z-]{1,20})(?:'s)? (?:last )?(?:vet (?:visit|appointment|checkup)|(?:go|went|"
                      r"see|saw) (?:to )?the vet)(?: last)?\s*[?.!]*\s*$", re.I)


def _dated(text: str) -> list[tuple[date, str]]:
    """Pure logic. The dated lines of a pet's notes ("2026-12-18: Gave heartworm pill"), oldest first."""
    rows = []
    for line in str(text or "").splitlines():
        found = re.match(r"^(\d{4}-\d{2}-\d{2}):\s*(.+)$", line.strip())
        if found:
            try:
                rows.append((date.fromisoformat(found.group(1)), found.group(2)))
            except ValueError:
                continue
    return rows


def _ago(day: date, today: date) -> str:
    """Pure logic. "today", "yesterday", "12 days ago"."""
    days = (today - day).days
    return "today" if days == 0 else "yesterday" if days == 1 else f"{days} days ago"


def _key_words(what: str) -> list[str]:
    """Pure logic. The words that name a dose ("heartworm pill" -> heartworm; "flea medicine" -> flea), the generic
    ones (pill, medicine, dose, treatment) left out unless they're all there is."""
    words = [w for w in re.findall(r"[a-z]+", what.lower()) if len(w) > 2]
    named = [w for w in words if w not in {"pill", "pills", "medicine", "medication", "meds", "dose", "treatment",
                                            "chew", "chewable", "drops", "the", "his", "her"}]
    return named or words


def answer(context, words: str, today: Optional[date] = None) -> Optional[str]:
    """For his pets listed or a pet's food said or asked (`_pets_said`, sweep 285), a shot's due date said or asked,
    a pet added, a vet appointment said or asked (`_calendar_said`, sweep 235), a pet's dose (given, last or due; the
    last asked of the pet, "when did Biscuit last get his pill", `_LAST_GOT`, sweep 334), weight, age, shots (given, sweep 310:
    `_GOT_SHOT`) or last vet visit said or asked by his name, or as "the dog" when he has one (see the module's opening): the answer, or None
    when his words aren't one of those or name no pet of his. A dose or weight the update didn't keep (two pets by
    that name) is update_pet's own words, never "Kept" (the sweep 188 Windows run)."""
    today = today or date.today()
    added = _calendar_said(context, str(words or "").replace("’", "'").strip(), today)  # sweep 235
    if added is not None:
        return added
    said = _named(context, str(words or "").replace("’", "'").strip())  # "the dog" as his one dog's name
    pets = _pets_said(context, said)
    if pets is not None:
        return pets
    found = _DUE_DOSE.match(said)
    if found and _pet(context, found.group("name")) is not None:
        # "when is the dog due for her flea medicine?" (sweep 219): the last dose kept, and a month on from it
        from datetime import timedelta

        pet = _pet(context, found.group("name"))
        what = found.group("what").strip()
        keys = _key_words(what)
        rows = [(d, t) for d, t in _dated(pet.medical_notes)
                if all(re.search(rf"\b{re.escape(k)}", t, re.I) for k in keys)]
        usual = "most are monthly, some every 12 weeks: the box says which"
        if not rows:
            return (f"I don't have {pet.name}'s {what} in the records ({usual}). Say \"I gave {pet.name} the {what}\" "
                    "when you do, and I'll keep the day.")
        day, _text = rows[-1]
        nxt = day + timedelta(days=30)
        return (f"{pet.name} last had the {what} on {day:%B} {day.day} ({_ago(day, today)}). If it's a monthly one, "
                f"the next is due about {nxt:%B} {nxt.day}; {usual}.")
    found = _VET_ASK.match(said)
    if found and _pet(context, found.group("name")) is not None:
        pet = _pet(context, found.group("name"))  # "when was the dog's last vet visit?" (sweep 219)
        rows = [(d, t) for d, t in _dated(pet.medical_notes) if re.search(r"\bvet\b|check-?up|exam|visit", t, re.I)]
        if not rows:
            return (f"I don't have a vet visit for {pet.name} in the records. Tell me (\"{pet.name} went to the vet today "
                    "for a checkup\") and I'll keep it.")
        day, text = rows[-1]
        return f"{pet.name}'s last vet visit I have: {day:%B} {day.day}, {day.year} ({_ago(day, today)}): {text}."
    found = _GAVE.match(said)
    if found and _pet(context, found.group("name")) is not None:
        pet = _pet(context, found.group("name"))
        what = found.group("what").strip()
        actions = getattr(context, "assistant_actions", None)
        if actions is None:
            return None
        kept = actions.execute(context, "update_pet", {"name": pet.name, "medical_note": f"Gave {what}"})
        if not str(kept or "").startswith("Updated"):
            return kept  # not kept (two pets by that name, say): her own words, never "Kept"
        return f"Kept: {pet.name} got the {what} today."
    found = _GOT_SHOT.match(said)
    if found and _pet(context, found.group("name")) is not None:
        pet = _pet(context, found.group("name"))  # sweep 310: a shot given today, kept for "when is he due for shots"
        actions = getattr(context, "assistant_actions", None)
        if actions is None:
            return None
        what = found.group("what").strip().lower()
        what = "shots" if what == "vaccinated" else what
        kept = actions.execute(context, "update_pet", {"name": pet.name, "medical_note": f"Had {what}"})
        if not str(kept or "").startswith("Updated"):
            return kept
        return f"Kept: {pet.name} had the {what} today."
    found = _LAST_GAVE.match(said) or _LAST_GOT.match(said)
    if found and _pet(context, found.group("name")) is not None:
        pet = _pet(context, found.group("name"))
        what = found.group("what").strip()
        keys = _key_words(what)
        rows = [(d, t) for d, t in _dated(pet.medical_notes)
                if all(re.search(rf"\b{re.escape(k)}", t, re.I) for k in keys)]  # "ear" never inside "heartworm"
        if not rows:
            return (f"I don't have {pet.name}'s {what} in the records. Say \"I gave {pet.name} the {what}\" when "
                    "you do, and I'll keep the day.")
        day, text = rows[-1]
        return f"{pet.name}'s {what}: {day:%B} {day.day} ({_ago(day, today)}): {text}."
    found = _WEIGHS.match(said)
    if found and _pet(context, found.group("name")) is not None:
        pet = _pet(context, found.group("name"))
        actions = getattr(context, "assistant_actions", None)
        if actions is None:
            return None
        kept = actions.execute(context, "update_pet", {"name": pet.name, "note": f"Weighs {found.group('n')} lb"})
        if not str(kept or "").startswith("Updated"):
            return kept  # not kept: her own words, never "Kept"
        return f"Kept: {pet.name} weighs {found.group('n')} lb."
    found = _WEIGH_ASK.match(said)
    if found and _pet(context, found.group("name")) is not None:
        pet = _pet(context, found.group("name"))
        rows = [(d, t) for d, t in _dated(pet.notes) if re.match(r"weighs \d", t, re.I)]
        if not rows:
            return f"I don't have {pet.name}'s weight. Say \"{pet.name} weighs 60 pounds\" and I'll keep it."
        day, text = rows[-1]
        return f"{pet.name} {text[0].lower() + text[1:]} (as of {day:%B} {day.day})."
    found = _AGE_ASK.match(said)
    if found and _pet(context, found.group("name")) is not None:
        pet = _pet(context, found.group("name"))
        try:
            born = date.fromisoformat(pet.birthday) if pet.birthday else None
        except ValueError:
            born = None
        if born is None:
            return f"I don't have {pet.name}'s birthday. Tell me (\"{pet.name}'s birthday is March 3, 2021\") and I'll know."
        months = (today.year - born.year) * 12 + today.month - born.month - (today.day < born.day)
        if months < 12:
            return f"{pet.name} is {months} month{'s' if months != 1 else ''} old."
        years, rest = divmod(months, 12)
        return f"{pet.name} is {years} year{'s' if years != 1 else ''}" + (
            f" and {rest} month{'s' if rest != 1 else ''}" if rest else "") + " old."
    found = _SHOT_DUE_SAID.match(said)
    if found and _pet(context, found.group("name")) is not None:
        pet = _pet(context, found.group("name"))  # sweep 285: a due date he was told, kept as he said it
        actions = getattr(context, "assistant_actions", None)
        if actions is None:
            return None
        what = found.group("what").strip()
        what = what if re.search(r"shot|vaccine|booster", what, re.I) else what + " shot"
        kept = actions.execute(context, "update_pet", {"name": pet.name,
                                                       "medical_note": f"{what[0].upper() + what[1:]} due {found.group('when').strip()}"})
        if not str(kept or "").startswith("Updated"):
            return kept
        return f"Kept: {pet.name}'s {what} is due {found.group('when').strip()}."
    found = _SHOT_DUE_ASK.match(said)
    if found and _pet(context, found.group("name")) is not None:
        pet = _pet(context, found.group("name"))
        due = [(d, t) for d, t in _dated(pet.medical_notes) if _VACCINE.search(t) and re.search(r"\bdue\b", t, re.I)]
        if due:
            day, text = due[-1]
            text = re.sub(r"\s+due\s+", " is due ", text[0].lower() + text[1:], count=1)
            return f"You told me on {day:%B} {day.day}: {pet.name}'s {text}."
        found = _SHOTS_ASK.match(f"when is {pet.name} due for shots")
    else:
        found = _SHOTS_ASK.match(said)
    name = (found.group("name") or found.group("name2")) if found else None
    if found and _pet(context, name) is not None:
        pet = _pet(context, name)
        rows = [(d, t) for d, t in _dated(pet.medical_notes)
                if _VACCINE.search(t) and not re.search(r"\bdue\b", t, re.I)]  # a due date said isn't a shot given
        usual = ("Most core vaccines (rabies, distemper-parvo) are boosted every year or every three years, by the "
                 "vaccine and your state's rabies rule; your vet's reminder card has the exact date.")
        if not rows:
            due = [t for _d, t in _dated(pet.medical_notes) if _VACCINE.search(t) and re.search(r"\bdue\b", t, re.I)]
            if due:  # sweep 285: only the due date he told her
                return f"You told me {pet.name}'s " + re.sub(r"\s+due\s+", " is due ", due[-1][0].lower() + due[-1][1:],
                                                             count=1) + "."
            return f"I don't have {pet.name}'s shots in the records. {usual}"
        day, text = rows[-1]
        return f"{pet.name}'s last shots I have: {day:%B} {day.day}, {day.year} ({text}). {usual}"
    return None


def _pets_said(context, said: str) -> Optional[str]:
    """Sweep 285: "what pets do I have?" (his pets by name and kind), "Biscuit eats Purina" (kept as a dated note
    through update_pet) and "what does Biscuit eat?" (the newest such note, else how to tell her); None for anything
    else or a name that's no pet of his."""
    if _PETS_ASK.match(said):
        rel = getattr(context, "relationships", None)
        try:
            pets = list(rel.all_pets()) if rel is not None else []
        except Exception:  # noqa: BLE001  no pets then
            pets = []
        if not pets:
            return "You don't have any pets in the records. Say \"add my dog Rex\" and I'll keep him."
        named = [p.name + (f" ({p.species.strip().lower()})" if (p.species or "").strip() else "") for p in pets]
        return (f"You have {len(pets)} pet{'s' if len(pets) != 1 else ''}: "
                + (named[0] if len(named) == 1 else ", ".join(named[:-1]) + " and " + named[-1]) + ".")
    found = _EATS.match(said)
    if found and _pet(context, found.group("name")) is not None:
        pet = _pet(context, found.group("name"))
        actions = getattr(context, "assistant_actions", None)
        if actions is None:
            return None
        food = found.group("food").strip()
        kept = actions.execute(context, "update_pet", {"name": pet.name, "note": f"Eats {food}"})
        if not str(kept or "").startswith("Updated"):
            return kept
        return f"Kept: {pet.name} eats {food}."
    found = _EATS_ASK.match(said)
    name = (found.group("name") or found.group("name2")) if found else None
    if found and _pet(context, name) is not None:
        pet = _pet(context, name)
        rows = [(d, t) for d, t in _dated(pet.notes) if re.match(r"eats ", t, re.I)]
        if not rows:
            return f"I don't have what {pet.name} eats. Say \"{pet.name} eats Purina Pro Plan\" and I'll keep it."
        day, text = rows[-1]
        return f"{pet.name} {text[0].lower() + text[1:]} (as of {day:%B} {day.day})."
    return None
