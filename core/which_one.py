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

Pure logic.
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
