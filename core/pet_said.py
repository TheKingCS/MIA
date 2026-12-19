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
- **The last dose** (`_LAST_GAVE`): the newest dated medical line naming it, with the days since.
- **His weight** (`_WEIGHS`, `_WEIGH_ASK`): kept as a dated note ("Weighs 62 lb"); asked, the newest one.
- **His age** (`_AGE_ASK`): from his birthday (or adoption day), else asks for it.
- **A dose due** (`_DUE_DOSE`, sweep 219): flea, tick, heartworm or wormer: the last one kept and a month on.
- **The last vet visit** (`_VET_ASK`, sweep 219): the newest dated medical line naming the vet, a checkup or exam.
- **Shots** (`_SHOTS_ASK`): the newest vaccine line and what's usual (yearly or every three years, by the vaccine
  and the vet), never a due date made up.

`answer` gives None for anything else. Only update_pet changes anything.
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
_LAST_GAVE = re.compile(r"^\s*when (?:did|was the last time) (?:i|we) (?:last )?(?:give|gave) " + _NAME + r" (?:his|her|its|the|"
                        r"a|an|their) (?P<what>[a-z][a-z -]{2,40}?)(?: last)?\s*[?.!]*\s*$", re.I)
_WEIGHS = re.compile(r"^\s*" + _NAME + r" (?:weighs|is|was|weighed in at) (?P<n>\d{1,3}(?:\.\d)?) ?(?:pounds|lbs?)(?: now| today)?"
                     r"\s*[.!]*\s*$")
_WEIGH_ASK = re.compile(r"^\s*(?:how much does|what does) " + _NAME + r" weigh(?: now)?\s*[?.!]*\s*$", re.I)
_AGE_ASK = re.compile(r"^\s*how old is " + _NAME + r"(?: now)?\s*[?.!]*\s*$", re.I)
_SHOTS_ASK = re.compile(r"^\s*(?:when is|is) " + _NAME + r" due (?:for )?(?:his |her |its )?(?:shots|vaccines|vaccinations|"
                        r"rabies|booster)\s*[?.!]*\s*$|^\s*when (?:did|was) " + _NAME.replace("name", "name2")
                        + r" (?:last )?(?:get|have|got|had) (?:his |her |its )?(?:shots|vaccines|rabies shot)(?: last)?"
                        r"\s*[?.!]*\s*$", re.I)
_VACCINE = re.compile(r"\b(?:shots?|vaccin\w*|rabies|dhpp|distemper|parvo|bordetella|lepto\w*|fvrcp|felv)\b", re.I)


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
    """For a pet's dose (given, last or due), weight, age, shots or last vet visit said or asked by his name, or as
    "the dog" when he has one (see the module's opening): the answer, or None
    when his words aren't one of those or name no pet of his. A dose or weight the update didn't keep (two pets by
    that name) is update_pet's own words, never "Kept" (the sweep 188 Windows run)."""
    said = _named(context, str(words or "").replace("’", "'").strip())  # "the dog" as his one dog's name
    today = today or date.today()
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
    found = _LAST_GAVE.match(said)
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
    found = _SHOTS_ASK.match(said)
    name = (found.group("name") or found.group("name2")) if found else None
    if found and _pet(context, name) is not None:
        pet = _pet(context, name)
        rows = [(d, t) for d, t in _dated(pet.medical_notes) if _VACCINE.search(t)]
        usual = ("Most core vaccines (rabies, distemper-parvo) are boosted every year or every three years, by the "
                 "vaccine and your state's rabies rule; your vet's reminder card has the exact date.")
        if not rows:
            return f"I don't have {pet.name}'s shots in the records. {usual}"
        day, text = rows[-1]
        return f"{pet.name}'s last shots I have: {day:%B} {day.day}, {day.year} ({text}). {usual}"
    return None
