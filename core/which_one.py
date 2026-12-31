"""
core.which_one
================

"Text him that I'll be late", "Plant them next to the peppers", "Move it to next week": a request that points at
someone or something only by "him", "her", "them" or "it", at the start of a conversation where nothing came before
it to say who or what, is asked about before anything is done or guessed (the C01-T03 live run, 2026-12-30, D-029:
"Text him" asked what to say, never who, and "Plant them" talked about companion planting, never what "them" was).

`unclear(conversation, prompt)` (pure): the pronoun the request leans on with nothing to lean on, or "". Only a
request (it opens on what to do: text, plant, move...), only in a conversation with no earlier message of his, and
never when the request names the thing itself as well ("text him, my brother Sam, ...").
`reply(conversation, prompt)` (pure): the question, or None.

"Put down an oil change for the truck" with two trucks, "Set the price on the jam" with two jams (the C01-T03 re-run,
2026-12-31, D-029): a request that names "the" thing where two or more of his records fit and none is named outright
is asked about before any tool runs, naming the ones that fit (`which_record`, which reads his tracked items and
products; a vehicle word fits his vehicles by their category). Never when the words name one ("the peach jam"), or an
earlier message in the chat named one of them.

Pure logic, but for `which_record`, which reads his records.
"""

from __future__ import annotations

import re
from typing import Optional

_DO = r"(?:text|call|email|e-mail|message|ping|tell|send|remind|invite|pay|thank|ask|plant|transplant|water|move|" \
      r"put|add|remove|delete|cancel|mark|buy|order|reorder|schedule|reschedule|book|set|change|rename|sell|fix|" \
      r"return|give|share|forward|file|log|feed|harvest|pick up|drop off)"
_LEAD = re.compile(r"^\s*(?:(?:hey\s+)?mia[,:]?\s+)?(?:please\s+|can you\s+|could you\s+|would you\s+|go ahead and\s+)?"
                   + _DO + r"\b", re.I)
_PRONOUN = re.compile(r"\b(him|her|them|it)\b", re.I)
_PEOPLE = {"him": "Who do you mean by \u201chim\u201d?", "her": "Who do you mean by \u201cher\u201d?"}


def _earlier(conversation, prompt: str) -> list:
    """Pure logic. His messages in the conversation before this one."""
    said = str(prompt or "").strip()
    return [m for m in getattr(conversation, "messages", []) or []
            if getattr(m, "role", "") == "user" and str(getattr(m, "content", "") or "").strip() != said]


def unclear(conversation, prompt: str) -> str:
    """Pure logic. The pronoun a request leans on with nothing before it to say who or what (see the module's
    opening), lowercased, or ""."""
    said = str(prompt or "").strip()
    lead = _LEAD.match(said)
    if not lead or _earlier(conversation, said):
        return ""
    found = _PRONOUN.search(said, lead.end())
    if not found:
        return ""
    word = found.group(1).lower()
    after = said[found.end():found.end() + 3]
    if after.startswith(","):  # "text him, my brother Sam, that..." names him there
        return ""
    if word == "her" and re.match(r"\s+[a-z]", said[found.end():]) and \
            re.match(r"\s+(?!know|that|to|up|back|about|a\b|the\b)[a-z]+", said[found.end():], re.I):
        return ""  # "her" as "her phone", "her dentist": a thing of hers, which says what
    if word == "it" and re.match(r"\s*(?:is|was|'s)\b", said[found.end():], re.I):
        return ""  # "set an alarm if it is raining": no thing pointed at
    return word


def reply(conversation, prompt: str) -> Optional[str]:
    """Pure logic. The question asked about such a request (`unclear`): who, for "him" and "her"; what, for "them"
    and "it"; None when it isn't one."""
    word = unclear(conversation, prompt)
    if not word:
        return None
    return _PEOPLE.get(word, f"What do you mean by \u201c{word}\u201d?")


# A word for a kind of thing that his tracked items keep as a category, not in their names ("the truck" for a Chevy
# Silverado). Only the vehicles: other kinds are named in the items' own names ("the mower", "the jam").
_KIND_CATEGORY = {"truck": "Vehicle", "pickup": "Vehicle", "car": "Vehicle", "van": "Vehicle", "suv": "Vehicle",
                  "vehicle": "Vehicle", "jeep": "Vehicle"}
_THE = re.compile(r"\bthe\s+([a-z][a-z'-]*(?:\s+[a-z][a-z'-]*)?)\b", re.I)


def _singular(word: str) -> str:
    """Pure logic. A plural noun's singular, lightly ("filters" is "filter", "batteries" is "battery")."""
    w = word.lower()
    if w.endswith("ies") and len(w) > 4:
        return w[:-3] + "y"
    if w.endswith("s") and not w.endswith("ss") and len(w) > 3:
        return w[:-1]
    return w


def _records(context) -> list[tuple[str, str, str]]:
    """His tracked items and products as (kind, name, category): what "the truck" or "the jam" can mean."""
    out = []
    try:
        for a in (context.maintenance.all_assets() if getattr(context, "maintenance", None) else []):
            out.append(("tracked item", a.name, getattr(a, "category", "") or ""))
    except Exception:  # noqa: BLE001 - a store that can't be read fits nothing
        pass
    try:
        for p in (context.products.all_products() if getattr(context, "products", None) else []):
            out.append(("product", p.name, ""))
    except Exception:  # noqa: BLE001
        pass
    return out


def _named(name: str, noun: str, text: str) -> bool:
    """Pure logic. Whether the text names this record by a word of its own name other than the kind's ("clover" for
    Clover honey, "tacoma" for Toyota Tacoma)."""
    own = [w for w in re.findall(r"[a-z0-9]+", name.lower()) if len(w) >= 3 and _singular(w) != noun]
    return any(re.search(r"\b" + re.escape(w) + r"\b", text) for w in own)


def which_record(context, conversation, prompt: str) -> Optional[str]:
    """"Which truck: Chevy Silverado 1500 or Ford F-250 diesel?" for a request naming "the" thing that two or more of
    his records fit and none outright (see the module's opening), or None."""
    said = str(prompt or "").strip()
    if not _LEAD.match(said):
        return None
    records = _records(context)
    if len(records) < 2:
        return None
    earlier = " ".join(str(getattr(m, "content", "") or "") for m in _earlier(conversation, said)).lower()
    lowered = said.lower()
    for found in _THE.finditer(said):
        words = found.group(1).lower().split()
        for phrase in ([" ".join(words)] + ([words[0]] if len(words) > 1 else [])):
            noun = _singular(phrase.split()[-1])
            category = _KIND_CATEGORY.get(noun)
            fits = [(k, n) for k, n, c in records
                    if re.search(r"\b" + re.escape(noun) + r"s?\b", n.lower()) or (category and c == category)]
            kinds = {k for k, _n in fits}
            if len(fits) >= 2 and len(kinds) == 1:
                if any(_named(n, noun, lowered) or _named(n, noun, earlier) for _k, n in fits):
                    return None  # one is named, here ("the clover honey") or earlier in the chat ("the Tacoma")
                names = sorted(n for _k, n in fits)
                listed = ", ".join(names[:-1]) + f" or {names[-1]}" if len(names) <= 4 else \
                    ", ".join(names[:4]) + ", or another"
                return f"Which {noun}: {listed}?"
    return None

