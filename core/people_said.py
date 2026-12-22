"""
core.people_said
================

What it is: the people he knows, said and asked about, answered in code (a hundred-and-ninetieth mixed day,
2026-12-18: of thirty sentences about people, twenty-eight went to the model). What it does, only for someone in
his People by name (first name or whole name, case aside):

- **A birthday** ("when is Sarah's birthday?"), with the days until it and the age turning when the year is known
  ("how old is Sarah turning?"); a birthday kept with no year says so rather than guess.
- **Whose birthday is coming up**, through list_upcoming_birthdays.
- **Caught up** ("I called Sarah today", "I talked to Sarah", "had lunch with Sarah") through caught_up_with, so the
  last contact is today; and **when he last talked to someone**, from that day (a name not in his People said so,
  with how to add them, sweep 325).
- **Who he hasn't talked to in a while**: the three longest since a contact (never contacted first).
- **What someone likes**, kept ("Sarah likes gardening and coffee", through update_person's favorite_thing) and asked
  ("what does Sarah like?"), and **news** ("Sarah got a new job", a dated note through update_person), with "what's
  new with Sarah?" read from the newest notes.
- **Who owes him money** ("does anyone owe me money?"), through list_ious (his IOUs, DEC-0301).
- Sweep 235 (2026-12-20, each went to the model): **someone added** ("add Sarah to my people, she's my sister", "add
  my sister Sarah") through add_person, only with "to my people" or a relationship said, so "add Eggs" stays the
  list's; **a birthday kept** ("Sarah's birthday is March 14") and **an email** kept or asked, through update_person
  (**a phone number** too, "Tom's number is 555-0142", sweep 257);
  **a reminder on a birthday** ("remind me to call Sarah on her birthday", `_ON_BIRTHDAY`, sweep 325);
  **gift ideas** asked ("gift ideas for Sarah", "what should I get Sarah for Christmas?"), from what she likes and
  the ideas kept; and **whose birthday is next** named however far off it is.

How: `answer(context, words)` tries each in that order and returns None for anything else (a name not in his
People, a question that isn't one of these), so the turn goes on. Changes go through the tools, so "undo that"
works; reads are read only.
"""

from __future__ import annotations

import re
from datetime import date
from typing import Optional

from core.logger import get_logger

log = get_logger(__name__)

_NAME = r"(?P<name>[A-Z][a-zA-Z'-]+(?: [A-Z][a-zA-Z'-]+)?)"
_LEAD = r"^\s*(?:hey mia,? )?"
_END = r"\s*[?.!]*\s*$"
_BIRTHDAY = re.compile(_LEAD + r"(?:(?:when(?:'s| is)|what(?:'s| is)(?: the date of)?) |how (?:many days|long)(?: is it| do i "
                       r"have)? (?:until|till|til|to|before) )" + _NAME + r"'s? birthday" + _END, re.I)  # "how many days
# until Sarah's birthday" (sweep 271: the model's)
_TURNING = re.compile(_LEAD + r"how old (?:is|will) " + _NAME + r" (?:turning|going to be|be|turn)(?: this year| on "
                      r"(?:his|her|their) birthday)?" + _END, re.I)
_UPCOMING = re.compile(_LEAD + r"(?:(?:whose|who(?:'s| has a| has)) birthdays? (?:is |are )?(?:coming up|next|soon)|"
                       r"(?:any|are there any) birthdays (?:coming up|soon|this month))" + _END, re.I)
_CAUGHT = re.compile(_LEAD + r"i (?:just )?(?:called|phoned|texted|talked to|talked with|spoke (?:to|with)|saw|visited|"
                     r"caught up with|had (?:lunch|dinner|breakfast|coffee|a beer|drinks) with|went (?:out )?to "
                     r"(?:lunch|dinner) with) " + _NAME + r"(?: (?:today|this (?:morning|afternoon|evening)|tonight|"
                     r"just now|earlier))?" + _END, re.I)
_LAST = re.compile(_LEAD + r"(?:when (?:did|was the last time) i (?:last )?|how long (?:has it been|is it) since i (?:last )?)"
                   r"(?:talk(?:ed)? to|talk(?:ed)? with|call(?:ed)?|"  # "how long has it been since I saw X" (sweep 278)
                   r"see|saw|speak to|spoke to|catch up with|caught up with|hear from|heard from) " + _NAME +
                   r"(?: last)?" + _END, re.I)
_STALE = re.compile(_LEAD + r"(?:who (?:haven't|havent) i (?:talked to|called|seen|caught up with|heard from) in "
                    r"(?:a while|a long time|ages|forever)|who should i (?:call|catch up with|reach out to))" + _END,
                    re.I)
_LIKES = re.compile(_LEAD + _NAME + r" (?:likes|loves|really likes|is into|enjoys) (?P<what>[a-z][a-z ,'&-]{2,60})" +
                    _END, re.I)
_LIKES_ASK = re.compile(_LEAD + r"what (?:does|do) " + _NAME + r" (?:like|love|enjoy|like to do|collect|want)" + _END, re.I)
_NEWS = re.compile(_LEAD + _NAME + r" (?:just )?(?P<what>(?:got|is getting|has) (?:a new job|a new (?:car|house|truck|"
                   r"puppy|dog|cat)|married|engaged|divorced|a promotion|promoted|pregnant|a baby)|is (?:pregnant|"
                   r"engaged|retiring|moving|in the hospital|sick)|had (?:a baby|surgery)|retired|moved(?: to [A-Z]"
                   r"[a-zA-Z ]{1,30})?|graduated)" + _END, re.I)
_OWED = re.compile(_LEAD + r"(?:does anyone|do any of them|who|who all|does anybody) (?:still )?owes? me(?: any)?(?: money| "
                   r"anything)?" + _END, re.I)
_REL = (r"(?:best friend|friend|sister|brother|mom|mother|dad|father|wife|husband|son|daughter|aunt|uncle|cousin|niece|"
        r"nephew|grandma|grandmother|grandpa|grandfather|neighbor|coworker|boss|girlfriend|boyfriend|partner|"
        r"(?:sister|brother|mother|father|son|daughter)-in-law|stepmom|stepdad|godmother|godfather)")
_ADD = re.compile(_LEAD + r"(?:add|save|put) (?:my (?P<rel1>" + _REL + r") )?" + _NAME + r"(?P<to> to (?:my )?(?:people|"
                  r"contacts))?(?:,? (?:she's|he's|they're|she is|he is|they are|as|who's|-) (?:my |a )?(?P<rel2>" + _REL +
                  r"))?" + _END, re.I)
_BIRTHDAY_SET = re.compile(_LEAD + _NAME + r"'s birthday is (?:on )?(?P<when>[a-z]+\.? \d{1,2}(?:st|nd|rd|th)?(?:,? \d{4})?|"
                           r"\d{4}-\d\d-\d\d|\d{1,2}/\d{1,2}(?:/\d{2,4})?)" + _END, re.I)
# "remind me to call Sarah on her birthday" (sweep 325: the model's): the reminder on that birthday's next day
_ON_BIRTHDAY = re.compile(_LEAD + r"remind me to (?P<what>(?:call|text|wish|email|write|visit|send|mail|buy|get) [a-z' ,-]*?"
                          + _NAME.replace("?P<name>", "?P<name>") + r"[a-z' ,-]*?) on (?:(?:his|her|their) |"
                          r"(?P<name2>[A-Z][a-zA-Z'-]+)'s )birthday" + _END, re.I)
_EMAIL_ASK = re.compile(_LEAD + r"what(?:'s| is) " + _NAME + r"'s email(?: address)?" + _END, re.I)
# a phone number kept or asked (sweep 257: both went to the model)
_PHONE_ASK = re.compile(_LEAD + r"what(?:'s| is) " + _NAME + r"'s (?:phone |cell |cell phone |mobile )?number" + _END, re.I)
_PHONE_SET = re.compile(_LEAD + _NAME + r"'s (?:phone |cell |cell phone |mobile |new )?(?:number|phone) is (?P<phone>\+?[\d(]"
                        r"[\d ().-]{5,20}\d)" + _END, re.I)
_EMAIL_SET = re.compile(_LEAD + _NAME + r"'s email(?: address)? is (?P<email>[\w.+-]+@[\w-]+(?:\.[\w-]+)+)" + _END, re.I)
_GIFT_ASK = re.compile(_LEAD + r"(?:(?:any |got any |what are some )?gift ideas? for|what (?:should|can|could) i (?:get|buy|"
                       r"give)) " + _NAME + r"(?: for (?:(?:his|her|their) birthday|christmas|the holidays))?" + _END, re.I)
# sweep 258 (each went to the model): how old someone is now, the year they were born, a gift idea kept and the ideas
# asked, who they are to him, who someone is, how many people he has and someone taken off
_AGE_NOW = re.compile(_LEAD + r"how old is " + _NAME + r"(?: now)?" + _END, re.I)
_BORN_IN = re.compile(_LEAD + _NAME + r" was born in (?P<year>(?:19|20)\d\d)" + _END, re.I)
_GIFT_SET = re.compile(_LEAD + r"(?:add|save|put down|note) (?:a )?gift idea for " + _NAME + r"(?::|,| -)? (?:an? |the |some )?"
                       r"(?P<what>[a-z][a-z0-9 ,'&-]{2,60}?)" + _END, re.I)
_GIFT_IDEAS_ASK = re.compile(_LEAD + r"what gift ideas? (?:do i have|have i got|did i save) for " + _NAME + _END, re.I)
_IS_MY = re.compile(_LEAD + _NAME + r" is my (?P<rel>" + r"(?:best friend|friend|sister|brother|mom|mother|dad|father|wife|"
                    r"husband|son|daughter|aunt|uncle|cousin|niece|nephew|grandma|grandmother|grandpa|grandfather|"
                    r"neighbor|coworker|boss|girlfriend|boyfriend|partner)" + r")" + _END, re.I)
_WHO_IS = re.compile(_LEAD + r"(?:who(?:'s| is)|what do (?:i|you) know about|tell me about) " + _NAME + _END, re.I)
# "what do I know about Sarah?" is what his People holds on her (sweep 278: it went to the model)
_PEOPLE_COUNT = re.compile(_LEAD + r"how many (?:people|contacts) (?:do i have|are in my (?:people|contacts)|have i "
                           r"(?:got|saved))" + _END, re.I)
_NEWS_ASK = re.compile(_LEAD + r"what(?:'s| is) (?:new|going on|happening) with " + _NAME + _END, re.I)


def _person(context, name: str):
    """The one person of his the name means (whole name, or a first name only one of them has; the said name's first
    word when two were caught, "Sarah really"), or None."""
    rel = getattr(context, "relationships", None)
    if rel is None or not name:
        return None
    try:
        people = list(rel.all_people())
    except Exception:  # noqa: BLE001  no people then
        return None
    wanted = name.strip().lower()
    exact = [p for p in people if p.name.lower() == wanted]
    if len(exact) == 1:
        return exact[0]
    for said in (wanted, wanted.split()[0]):  # "Sarah really likes...": the name is the first word
        first = [p for p in people if p.name.lower() == said or p.name.lower().split()[0] == said]
        if len(first) == 1:
            return first[0]
    return None


def _run(context, tool: str, arguments: dict) -> Optional[str]:
    """A tool run on his words' behalf, or None when it can't be."""
    actions = getattr(context, "assistant_actions", None)
    if actions is None:
        return None
    try:
        return actions.execute(context, tool, arguments)
    except Exception:
        log.exception("Couldn't run %s", tool)
        return None


def _away(person, today: date) -> str:
    """Pure logic. How far off a person's birthday is: "today", "tomorrow", "in 83 days" (sweep 271)."""
    from core.assistant_life_actions import days_until

    days = days_until(person.birthday, today)
    return "" if days is None else "today" if days == 0 else "tomorrow" if days == 1 else f"in {days} days"


def _remind_on_birthday(context, person, what: str, today: date) -> str:
    """"Remind me to call Sarah on her birthday" (sweep 325): an event on her next birthday through add_calendar_event
    (undoable), titled with what he said; with no birthday kept, how to give it."""
    from datetime import timedelta

    from core.assistant_life_actions import days_until

    days = days_until(person.birthday, today) if person.birthday else None
    if days is None:
        return (f"I don't have {person.name}'s birthday. Say \"{person.name}'s birthday is March 3\" and I'll put the "
                "reminder on it.")
    title = what.strip()
    return _run(context, "add_calendar_event", {"title": title[:1].upper() + title[1:],
                                               "date": (today + timedelta(days=days)).isoformat()})


def _birthday(person, today: date, age: bool = False) -> str:
    """A person's birthday said: the day, the days until it and the age turning when the year is known; asked the
    age (`age`) with no year kept, that the year isn't known and how to give it."""
    from core.assistant_life_actions import _NO_YEAR, days_until, speak_birthday

    if not person.birthday:
        return (f"I don't have {person.name}'s birthday. Say \"{person.name}'s birthday is March 3\" and I'll keep "
                "it.")
    days = days_until(person.birthday, today)
    when = "" if days is None else (" That's today!" if days == 0 else f" That's in {days} day{'s' if days != 1 else ''}.")
    out = f"{person.name}'s birthday is {speak_birthday(person.birthday).split(',')[0]}.{when}"
    try:
        born = date.fromisoformat(person.birthday)
    except ValueError:
        return out
    if born.year != _NO_YEAR and days is not None:
        turning = (today.year + (1 if (today.month, today.day) > (born.month, born.day) else 0)) - born.year
        out += f" {person.name} turns {turning}."
    elif age:
        day = speak_birthday(person.birthday).split(",")[0]
        out += (f" I don't have the year {person.name} was born: say \"{person.name}'s birthday is {day}\" with the year "
                "and I'll know the age.")
    return out


def _age_now(person, today: date) -> str:
    """How old someone is today, from a birthday with its year; without one, what's known and how to give the year
    (sweep 258)."""
    from core.assistant_life_actions import _NO_YEAR

    if not person.birthday:
        return (f"I don't have {person.name}'s birthday. Say \"{person.name}'s birthday is March 3, 1990\" and I'll "
                "know the age.")
    try:
        born = date.fromisoformat(person.birthday)
    except ValueError:
        return f"I can't read {person.name}'s birthday ({person.birthday}) as a date."
    if born.year == _NO_YEAR:
        return (f"I have {person.name}'s birthday ({born:%B} {born.day}) but not the year. Say \"{person.name} was "
                "born in 1990\" and I'll know the age.")
    age = today.year - born.year - (1 if (today.month, today.day) < (born.month, born.day) else 0)
    return f"{person.name} is {age}."


def _who_is(person, today: date) -> str:
    """Who someone is to him, from his People: who they are, their birthday, what they like and their latest news
    (sweep 258); with their number, when he last caught up with them and how many gift ideas he's saved (sweep 278,
    for "what do I know about Sarah?")."""
    from core.assistant_life_actions import speak_birthday

    parts = [f"{person.name} is your {person.relationship.lower()}." if person.relationship else
             f"{person.name} is in your People."]
    if person.birthday:
        parts.append(f"Birthday {speak_birthday(person.birthday).split(',')[0]}.")
    likes = [ln for ln in person.favorite_things.strip().splitlines() if ln.strip()]
    if likes:
        parts.append("Likes " + ", ".join(likes[-3:]) + ".")
    news = [ln for ln in person.notes.strip().splitlines() if ln.strip()]
    if news:
        parts.append("Latest: " + news[-1] + ".")
    if getattr(person, "phone", ""):
        parts.append(f"Number {person.phone}.")
    days = _since(getattr(person, "last_contact", "") or "", today)
    if days is not None:
        parts.append("Last caught up " + ("today." if days == 0 else "yesterday." if days == 1 else f"{days} days ago."))
    ideas = [ln for ln in (getattr(person, "gift_ideas", "") or "").strip().splitlines() if ln.strip()]
    if ideas:
        parts.append(f"{len(ideas)} gift idea{'s' if len(ideas) != 1 else ''} saved.")
    return " ".join(parts)


def _since(iso: str, today: date) -> Optional[int]:
    """Days since an ISO date, or None when there's none."""
    try:
        return (today - date.fromisoformat(iso)).days
    except (TypeError, ValueError):
        return None


def answer(context, words: str, today: Optional[date] = None) -> Optional[str]:
    """Who owes him money, a birthday (asked, or kept, sweep 235; "how many days until X's birthday", and a gift asked
    for a birthday said with when it is and how to keep an idea, sweep 271), the age turning, birthdays coming up (whose is next),
    someone added, a contact kept or asked about ("how long has it been since I saw X", sweep 278), who he hasn't
    talked to (everyone caught up this week said so, sweep 278), what someone likes (kept or asked) or gift
    ideas for them, their email or phone number (kept or asked) and their news (kept or asked), for someone in his People (see the
    module); how old someone is now, the year they were born, a gift idea kept and the ideas asked, who they are to
    him, who someone is and how many people he has (sweep 258); a reminder on someone's next birthday, and "when did I
    last talk to X" with no X in his People said so (sweep 325); None otherwise."""
    said = str(words or "").replace("’", "'").strip()
    today = today or date.today()
    if _OWED.match(said):  # "does anyone owe me money?": his IOUs (DEC-0301)
        return _run(context, "list_ious", {})
    if _UPCOMING.match(said):
        if re.search(r"\bnext\b", said, re.I):  # "whose birthday is next": the nearest, however far off (sweep 235)
            from core.assistant_life_actions import days_until

            rel = getattr(context, "relationships", None)
            ahead = sorted(((days_until(p.birthday, today), p.name, p) for p in (rel.all_people() if rel else [])
                            if p.birthday), key=lambda t: (t[0] is None, t[0] or 0, t[1]))
            if ahead and ahead[0][0] is not None:
                return "Next up: " + _birthday(ahead[0][2], today)
            return "I don't have anyone's birthday yet. Say \"Sarah's birthday is March 3\" and I'll keep it."
        return _run(context, "list_upcoming_birthdays", {})
    added = _ADD.match(said)
    if added and (added.group("to") or added.group("rel1") or added.group("rel2")):
        name = added.group("name").strip()
        rel = (added.group("rel1") or added.group("rel2") or "").title()
        return _run(context, "add_person", {"name": name[:1].upper() + name[1:], "relationship": rel})
    if _STALE.match(said):
        rel = getattr(context, "relationships", None)
        people = list(rel.all_people()) if rel is not None else []
        if not people:
            return None
        ranked = sorted(people, key=lambda p: (p.last_contact or "0000-00-00", p.name))[:3]
        if all(_since(p.last_contact, today) is not None and _since(p.last_contact, today) <= 7 for p in ranked):
            return "You've caught up with everyone in the last week."  # never "longest since: Sarah (today)" (sweep 278)
        parts = []
        for p in ranked:
            days = _since(p.last_contact, today)
            parts.append(f"{p.name} (" + ("no catch-up logged" if days is None else "today" if days == 0 else
                                          "yesterday" if days == 1 else f"{days} days ago") + ")")
        return "Longest since you caught up: " + ", ".join(parts) + "."
    people_store = getattr(context, "relationships", None)
    if _PEOPLE_COUNT.match(said) and people_store is not None:
        names = sorted(p.name for p in people_store.all_people())
        if not names:
            return "You don't have anyone in People yet. Say \"add my sister Sarah\" to start."
        return (f"{len(names)} {'person' if len(names) == 1 else 'people'} in your People: " + ", ".join(names[:10])
                + (f", and {len(names) - 10} more." if len(names) > 10 else "."))
    found = _ON_BIRTHDAY.match(said)
    if found:  # sweep 325: the reminder on the person's next birthday
        person = _person(context, found.group("name2") or found.group("name"))
        if person is not None:
            return _remind_on_birthday(context, person, found.group("what"), today)
    for pattern in (_BIRTHDAY, _TURNING, _CAUGHT, _LAST, _LIKES, _LIKES_ASK, _NEWS, _NEWS_ASK, _BIRTHDAY_SET, _EMAIL_ASK,
                    _EMAIL_SET, _GIFT_ASK, _PHONE_ASK, _PHONE_SET, _AGE_NOW, _BORN_IN, _GIFT_SET, _GIFT_IDEAS_ASK,
                    _IS_MY, _WHO_IS):
        found = pattern.match(said)
        if not found:
            continue
        person = _person(context, found.group("name"))
        if person is None:
            named = found.group("name").strip()
            if pattern is _LAST and named[:1].isupper() and " " not in named:
                # sweep 325: "when did I last talk to Mike" with no Mike had gone on to "that isn't one of your
                # upkeep tasks"; a name said as a name (capitalized) gets how to start keeping it
                return (f"{named} isn't in your People, so I have no catch-up logged. Say \"add {named} to my people\", "
                        f"then \"I called {named}\" when you do, and I'll keep the day.")
            return None  # someone not in his People: the model's (it can add them)
        if pattern in (_BIRTHDAY, _TURNING):
            return _birthday(person, today, age=pattern is _TURNING)
        if pattern is _CAUGHT:
            return _run(context, "caught_up_with", {"name": person.name})
        if pattern is _LAST:
            days = _since(person.last_contact, today)
            if days is None:
                return (f"I don't have a catch-up with {person.name} logged. Say \"I called {person.name}\" when you "
                        "do, and I'll keep the day.")
            return f"You last caught up with {person.name} " + ("today." if days == 0 else
                                                                 "yesterday." if days == 1 else f"{days} days ago.")
        if pattern is _LIKES:
            return _run(context, "update_person", {"name": person.name, "favorite_thing": found.group("what").strip()})
        if pattern is _BIRTHDAY_SET:
            return _run(context, "update_person", {"name": person.name, "birthday": found.group("when")})
        if pattern is _EMAIL_SET:
            return _run(context, "update_person", {"name": person.name, "email": found.group("email")})
        if pattern is _AGE_NOW:
            return _age_now(person, today)
        if pattern is _BORN_IN:
            from core.assistant_life_actions import _NO_YEAR

            if not person.birthday:
                return (f"I don't have {person.name}'s birthday yet, only the year. Say \"{person.name}'s birthday is "
                        f"March 3, {found.group('year')}\" and I'll keep it whole.")
            day = date.fromisoformat(person.birthday)
            if day.year != _NO_YEAR and day.year != int(found.group("year")):
                return (f"I have {person.name}'s birthday as {person.birthday}. Say \"{person.name}'s birthday is "
                        f"{day:%B} {day.day}, {found.group('year')}\" to change it.")
            return _run(context, "update_person", {"name": person.name,
                                                   "birthday": f"{found.group('year')}-{day:%m-%d}"})
        if pattern is _GIFT_SET:
            return _run(context, "update_person", {"name": person.name, "gift_idea": found.group("what").strip()})
        if pattern is _IS_MY:
            return _run(context, "update_person", {"name": person.name, "relationship": found.group("rel").lower()})
        if pattern is _WHO_IS:
            return _who_is(person, today)
        if pattern is _GIFT_IDEAS_ASK:
            ideas = [ln for ln in person.gift_ideas.strip().splitlines() if ln.strip()]
            if not ideas:
                return (f"No gift ideas saved for {person.name} yet. Say \"add a gift idea for {person.name}: a cast "
                        "iron skillet\" and I'll keep it.")
            return f"Gift ideas for {person.name}: " + "; ".join(ideas[-6:]) + "."
        if pattern is _PHONE_SET:
            return _run(context, "update_person", {"name": person.name, "phone": found.group("phone")})
        if pattern is _PHONE_ASK:
            return (f"{person.name}'s number is {person.phone}." if getattr(person, "phone", "") else
                    f"I don't have {person.name}'s number. Say \"{person.name}'s number is ...\" and I'll keep it.")
        if pattern is _EMAIL_ASK:
            return (f"{person.name}'s email is {person.email}." if person.email else
                    f"I don't have {person.name}'s email. Say \"{person.name}'s email is ...\" and I'll keep it.")
        if pattern in (_LIKES_ASK, _GIFT_ASK):
            likes = [ln for ln in person.favorite_things.strip().splitlines() if ln.strip()]
            ideas = [ln for ln in person.gift_ideas.strip().splitlines() if ln.strip()]
            if not likes and not ideas:
                return (f"I don't have anything {person.name} likes yet. Say \"{person.name} likes gardening\" and "
                        "I'll keep it.")
            out = f"{person.name} likes: {'; '.join(likes)}." if likes else ""
            out = (out + (f" Gift ideas: {'; '.join(ideas)}." if ideas else "")).strip()
            if pattern is _GIFT_ASK:  # the day it's for and how to keep an idea (sweep 271: only the likes were said)
                if person.birthday and re.search(r"\bbirthday\b", said, re.I):
                    out = _birthday(person, today).split(" That's")[0].rstrip(".") + f" ({_away(person, today)}). " + out
                if not ideas:
                    out += (f" No gift ideas saved for {person.name} yet: say \"add a gift idea for {person.name}: ...\" "
                            "and I'll keep it.")
            return out
        if pattern is _NEWS:
            return _run(context, "update_person", {"name": person.name, "note": found.group("what").strip()})
        notes = [ln for ln in person.notes.strip().splitlines() if ln.strip()]
        if not notes:
            return f"I don't have any news about {person.name} yet."
        return f"The latest on {person.name}: " + " / ".join(notes[-3:]) + "."
    return None
