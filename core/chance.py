"""
core.chance
=============

A coin, a die and a number picked at random, in code (a hundred-and-seventieth mixed sweep, 2026-12-18: "flip a
coin", "roll a die" and "pick a number between 1 and 10" went to the model, which can't be random: it tends to give
the same answer).

What it does: `answer(words)` reads the ask ("flip a coin", "toss a coin", "heads or tails", "roll a die", "roll two
dice", "roll a d20", "pick a number between 1 and 10", "pick a number from 1 to 100") and gives the result, drawn
with the operating system's randomness (`random.SystemRandom`); None for anything else. How many dice is kept to 1
to 10, a die's sides to 2 to 1000, and a range to a million numbers wide, so nothing it's asked can hang it.
"""

from __future__ import annotations

import random
import re
from typing import Optional

_DRAW = random.SystemRandom()
_NUMBERS = {"a": 1, "an": 1, "one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "six": 6, "seven": 7, "eight": 8,
            "nine": 9, "ten": 10}
_LEAD = r"^\s*(?:hey mia,? )?(?:please )?(?:can you |could you |will you )?"
_COIN = re.compile(_LEAD + r"(?:flip|toss) (?:a |the )?coin|^\s*(?:hey mia,? )?heads or tails", re.I)
_DICE = re.compile(_LEAD + r"roll (?P<n>a|an|one|two|three|four|five|six|seven|eight|nine|ten|\d{1,2}) ?(?:(?:d(?P<sides>"
                   r"\d{1,4}))|(?:(?P<sides2>\d{1,4})[- ]sided )?(?:die|dice))\b", re.I)
_PICK = re.compile(_LEAD + r"(?:pick|choose|give me|think of) (?:a )?(?:random )?number (?:between|from) (?P<low>-?\d{1,7})"
                   r" (?:and|to|-) (?P<high>-?\d{1,7})", re.I)
_END = re.compile(r"[\s?.!]*$")


def answer(words: str) -> Optional[str]:
    """Pure logic but for the draw. The coin, the dice or the number the words ask for, in words; None when they ask
    none of these (or more than the ask: "flip a coin and tell me a joke" is the model's)."""
    said = " ".join(str(words or "").split())
    coin = _COIN.match(said)
    if coin and not _END.sub("", said[coin.end():]):
        return f"{_DRAW.choice(('Heads', 'Tails'))}."
    dice = _DICE.match(said)
    if dice and not _END.sub("", said[dice.end():]):
        count = _NUMBERS.get(dice.group("n").lower()) or int(dice.group("n"))
        sides = int(dice.group("sides") or dice.group("sides2") or 6)
        if not 1 <= count <= 10 or not 2 <= sides <= 1000:
            return "I can roll 1 to 10 dice, each with 2 to 1000 sides."
        rolls = [_DRAW.randint(1, sides) for _ in range(count)]
        return (f"{rolls[0]}." if count == 1 else
                f"{', '.join(str(r) for r in rolls)}: {sum(rolls)} in all.")
    pick = _PICK.match(said)
    if pick and not _END.sub("", said[pick.end():]):
        low, high = sorted((int(pick.group("low")), int(pick.group("high"))))
        if high - low > 1_000_000:
            return "Pick a range up to a million numbers wide and I'll draw one."
        return f"{_DRAW.randint(low, high)}."
    return None
