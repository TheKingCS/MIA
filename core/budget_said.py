"""
core.budget_said
==================

Monthly budgets set and asked about in his own words, in code (the hundred-and-eightieth mixed sweep, 2026-12-18:
"set my grocery budget to $400", the very sentence her own "no budgets yet" answer suggests, went to the model, as
did "set a budget of 400 for groceries", "am I over budget on eating out" and "how much is left in my grocery
budget"):

- **Setting one** (`_SET`, `_SET_OF`): the tool set_budget_target with the category his words name (the words he'd
  use mapped first, `assistant_domain_actions._BUDGET_WORDS`: "grocery" is Groceries, "eating out" Entertainment)
  and the amount.
- **Asking about one** (`_ASK`): the tool budget_left for that category, spent against its budget and what's left
  or over.

`answer` gives None for anything else, so the turn goes on as before. Only the tools change anything.
"""

from __future__ import annotations

import re
from typing import Optional

from core.logger import get_logger

log = get_logger(__name__)

_AMT = r"\$?\s?(?P<amount>\d[\d,]*(?:\.\d{1,2})?)\s*(?:dollars|bucks)?"
_CAT = r"(?P<cat>[a-z][a-z &/'-]{1,30}?)"
_LEAD = r"^\s*(?:hey mia,?\s*)?(?:please\s+)?(?:can you\s+)?"
# "set my grocery budget to $400 (a month)", "make the gas budget 150"
_SET = re.compile(_LEAD + r"(?:set|make|put|change)\s+(?:my|the|our)\s+(?:monthly\s+)?" + _CAT + r"\s+budget\s+(?:to|at|"
                  r"as)?\s*" + _AMT + r"(?:\s*(?:a|per|each)\s+month|\s+monthly)?\s*[.!]*\s*$", re.I)
# "set a budget of 400 for groceries", "budget $150 a month for gas"
_SET_OF = re.compile(_LEAD + r"(?:(?:set|make|put)\s+(?:a|my|the)\s+(?:monthly\s+)?budget\s+(?:of|to|at)\s+|budget\s+)"
                     + _AMT + r"(?:\s*(?:a|per|each)\s+month)?\s+(?:for|on)\s+" + _CAT + r"(?:\s*(?:a|per|each)\s+"
                     r"month)?\s*[.!]*\s*$", re.I)
# "am I over budget on eating out", "how much is left in my grocery budget", "how's my gas budget"
_ASK = re.compile(_LEAD + r"(?:(?:am i|are we) (?:over|under|within|on) (?:my |the |our )?budget (?:on|for|with) " + _CAT +
                  r"|how much (?:is|do i have|do we have|have i got) left (?:in|on|of) (?:my|the|our) "
                  + _CAT.replace("cat", "cat2") + r" budget|how(?:'s| is) (?:my|the|our) " + _CAT.replace("cat", "cat3")
                  + r" budget(?: doing| looking)?|(?:did|have) (?:i|we) (?:go|gone|went) over (?:my|the|our) "
                  + _CAT.replace("cat", "cat4") + r" budget)"
                  r"(?: this month)?\s*[?.!]*\s*$", re.I)


def _category(words: str) -> str:
    """Pure logic. The budget category his words name, as the budget tools take it: the words he'd use mapped first
    ("grocery" to groceries, "eating out" to entertainment), else his words as they are."""
    from core.assistant_domain_actions import _BUDGET_WORDS

    said = " ".join(str(words or "").lower().split())
    said = re.sub(r"^(?:the|my|our)\s+", "", said)
    return _BUDGET_WORDS.get(said, _BUDGET_WORDS.get(said.rstrip("s"), said))


def answer(context, words: str) -> Optional[str]:
    """For a budget set or asked about in his words (see the module's opening): the tool's own answer, or None when
    his words are neither or no tools are at hand."""
    said = str(words or "").replace("’", "'").strip()
    actions = getattr(context, "assistant_actions", None)
    if actions is None or not said:
        return None
    found = _SET.match(said) or _SET_OF.match(said)
    if found:
        category = _category(found.group("cat"))
        if category in ("monthly", "a", "the"):
            return None
        amount = float(found.group("amount").replace(",", ""))
        return actions.execute(context, "set_budget_target", {"category": category, "monthly_amount": amount})
    found = _ASK.match(said)
    if found:
        cat = next(found.group(n) for n in ("cat", "cat2", "cat3", "cat4") if found.group(n))
        return actions.execute(context, "budget_left", {"category": _category(cat)})
    return None
