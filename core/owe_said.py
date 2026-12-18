"""
core.owe_said
=============

What it is: money he owes other people, said plainly (sweep 195): "I owe my brother 50 bucks for the tires", "I
borrowed $30 from Dad", "how much do I owe Mike?", "who do I owe money to?", "I paid Mike back". Each had gone to
the model, and "I paid Mike back" was kept as something done ("Noted") with the debt left open. Money owed to him
is core/iou_book's.
What it does: a new debt to a person is added through add_debt (type Other, no rate asked: a person charges none)
and said as owed, not as "0% APR"; a debt he already has is never added twice (the model's, as before). "How much do
I owe X" says that debt; "who do I owe" lists his debts (list_debts). "I paid X back" pays it all through
record_debt_payment, or the amount said ("I paid Mike back $10"); a person he owes nothing says so.
How: `reply(context, said)` returns the words, or None when it isn't one of these. Every change goes through its
tool, so "undo that" takes it back.
"""

import re

_MONEY = r"\$?\s?(?P<amt>\d[\d,]*(?:\.\d{1,2})?)\s*(?:bucks|dollars)?"
_WHO = r"(?P<my>my\s+|our\s+)?(?P<who>[A-Za-z][A-Za-z']+(?:\s+[A-Z][A-Za-z']+)?)"
_OWE = re.compile(r"^\s*(?:i|we)\s+(?:still\s+)?owe\s+" + _WHO + r"\s+" + _MONEY
                  + r"(?:\s+(?:for|from)\s+(?P<why>[a-z][a-z ]{1,30}?))?\s*[.!]?\s*$", re.I)
_BORROWED = re.compile(r"^\s*(?:i|we)\s+(?:just\s+)?borrowed\s+" + _MONEY + r"\s+from\s+" + _WHO
                       + r"(?:\s+(?:for|to)\s+(?P<why>[a-z][a-z ]{1,30}?))?\s*[.!]?\s*$", re.I)
_HOW_MUCH = re.compile(r"^\s*(?:hey mia,?\s+)?how much (?:do|did) (?:i|we) (?:still )?owe\s+" + _WHO + r"\s*[?.!]*\s*$",
                       re.I)
_LIST = re.compile(r"^\s*(?:hey mia,?\s+)?(?:who do (?:i|we) (?:still )?owe(?: money)?(?: to)?|who am i in debt to|"
                   r"what do (?:i|we) owe(?: people)?)\s*[?.!]*\s*$", re.I)
_PAID_BACK = re.compile(r"^\s*(?:i|we)\s+(?:just\s+|finally\s+)?(?:paid|payed)\s+(?:" + _WHO + r"\s+back|back\s+"
                        + _WHO.replace("my>", "my2>").replace("who>", "who2>") + r")(?:\s+" + _MONEY
                        + r")?(?:\s+(?:today|yesterday))?\s*[.!]?\s*$", re.I)
# not a person: a card, a loan, the bank or a bill ("I owe the IRS" stays the model's; "how much do I owe on my card")
_NOT_A_PERSON = re.compile(r"^(?:the|on|for|in|it|that|them|him|her|you|money|taxes|irs|bank|card|loan|mortgage|rent|"
                           r"everyone|everybody|anyone|anybody|nobody|someone|people)\b", re.I)


def _name(found, who="who", my="my") -> str:
    """The person as kept: "my brother" is Brother, "Mike" Mike."""
    name = found.group(who).strip()
    return name[:1].upper() + name[1:] if found.group(my) else name


def _debt(context, name: str):
    """His debt named exactly that (any case), or None."""
    budget = getattr(context, "budget", None)
    if budget is None:
        return None
    return next((d for d in budget.all_debts() if d.name.lower() == name.lower()), None)


def reply(context, said: str):
    """The answer to money he owes a person, said or asked (see the module's opening), or None."""
    from core.region import money

    said = str(said or "").replace("’", "'").strip()
    actions = getattr(context, "assistant_actions", None)
    if actions is None or getattr(context, "budget", None) is None:
        return None
    found = _OWE.match(said) or _BORROWED.match(said)
    if found and not _NOT_A_PERSON.match(found.group("who")):
        name = _name(found)
        amount = float(found.group("amt").replace(",", ""))
        if _debt(context, name) is not None or amount <= 0:
            return None  # one he already tracks: never a second (updating it is the model's)
        kept = str(actions.execute(context, "add_debt", {"name": name, "balance": amount, "debt_type": "Other"}))
        if not kept.startswith("Added"):
            return kept
        why = f" for {found.group('why').strip()}" if found.group("why") else ""
        said_as = f"your {name.lower()}" if found.group("my") else name
        return (f"Noted: you owe {said_as} {money(amount, ',.2f')}{why}. Say \"I paid {said_as.replace('your ', 'my ')} "
                f"back\" when you do.")
    found = _HOW_MUCH.match(said)
    if found and not _NOT_A_PERSON.match(found.group("who")):
        name = _name(found)
        debt = _debt(context, name)
        if debt is None:
            return f"You don't owe {name} anything in your records."
        if debt.balance <= 0:
            return f"You've paid {debt.name} back in full."
        return f"You owe {debt.name} {money(debt.balance, ',.2f')}."
    if _LIST.match(said):
        return actions.execute(context, "list_debts", {})
    found = _PAID_BACK.match(said)
    if found:
        who, my = ("who", "my") if found.group("who") else ("who2", "my2")
        if _NOT_A_PERSON.match(found.group(who)):
            return None
        name = _name(found, who, my)
        debt = _debt(context, name)
        if debt is None or debt.balance <= 0:
            return f"You don't owe {name} anything in your records, so there's nothing to mark paid."
        amount = float(found.group("amt").replace(",", "")) if found.group("amt") else debt.balance
        return actions.execute(context, "record_debt_payment", {"debt_name": debt.name, "amount": amount})
    return None
