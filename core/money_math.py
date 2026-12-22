"""
core.money_math
=================

Arithmetic and money sums said in his words, worked out in code (a money sweep, 2026-12-02: "what is 15% of 2400?",
"how long to pay off a 5000 dollar loan at 200 a month?", "the interest on 10000 at 5% for 3 years", "if I save 500
a month how much will I have in 5 years?" all went to the model, and a local model's arithmetic can't be trusted;
"what's the markup if I buy at 10 and sell at 15?" got a course lesson):

- **Arithmetic** (`arithmetic`): plus, minus, times, divided by, a percent of, a percent off or on, what percent one
  number is of another; the words turned into an expression and evaluated by walking its syntax tree (numbers and
  the four operations only, never `eval`).
- **Everyday sums** (`everyday`, sweep 180): a sum split some ways, pay for hours at a rate, a tip, a price per
  unit from a quantity's cost, and some things at a price each.
- **Markup and margin** (`markup`): from a buying and a selling price.
- **Interest** (`interest`): simple, and compounded yearly and monthly, on a sum at a rate for some years.
- **Paying something off** (`payoff`): the months a balance takes at a monthly payment, at its rate when said
  (core/boss_battles.months_to_defeat), and the interest paid along the way.
- **Saving a month** (`savings_growth`): what a monthly amount comes to in some years, plain and at the rate he says
  (else at 4% as an example, said as that).
- **Sales a target takes** (`sales_needed`): how many to sell to make a sum, by the price and cost said, his own
  product's price less its materials, or a farm good's usual price as a range.

Money is said through core.region.money. Read only.
"""

from __future__ import annotations

import ast
import math
import operator
import re
from typing import Optional

from core.logger import get_logger

log = get_logger(__name__)

_NUM = r"\$?\d[\d,]*(?:\.\d+)?|\$?\.\d+"
_OPS = {ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul, ast.Div: operator.truediv,
        ast.Pow: operator.pow}
MAX_POWER = 100  # "2 to the power of 3" yes, a number with a million digits never


def _n(text: str) -> float:
    """Pure logic. A number as said: "$1,200.50" -> 1200.5."""
    return float(str(text).replace("$", "").replace(",", ""))


def _money(amount: float) -> str:
    """The amount in his currency, whole when it's whole."""
    from core.region import money

    return money(amount, ",.0f" if abs(amount - round(amount)) < 0.005 else ",.2f")


def _plain(value: float) -> str:
    """Pure logic. A result as said: whole numbers with commas, else up to four decimals without trailing zeros."""
    if abs(value - round(value)) < 1e-9:
        return f"{round(value):,}"
    return f"{value:,.4f}".rstrip("0").rstrip(".")


def _fraction_said(value: float) -> Optional[str]:
    """Pure logic. A result as a tape measure says it, "1 3/8" for 1.375, when it's a whole number of 64ths (sweep 333:
    "what's 3/4 plus 5/8" was "1.375"); None otherwise."""
    from fractions import Fraction

    sixty_fourths = value * 64
    if abs(sixty_fourths - round(sixty_fourths)) > 1e-9:
        return None
    exact = Fraction(round(sixty_fourths), 64)
    whole, part = divmod(abs(exact.numerator), exact.denominator)
    sign = "-" if exact < 0 else ""
    if not part:
        return None
    return sign + (f"{whole} " if whole else "") + f"{part}/{exact.denominator}"


def _walk(node) -> float:
    """Pure logic. The value of a parsed expression of numbers and + - * / and powers (an exponent of at most
    `MAX_POWER`) only; ValueError for anything else."""
    if isinstance(node, ast.Expression):
        return _walk(node.body)
    if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)) and not isinstance(node.value, bool):
        return float(node.value)
    if isinstance(node, ast.UnaryOp) and isinstance(node.op, (ast.USub, ast.UAdd)):
        value = _walk(node.operand)
        return -value if isinstance(node.op, ast.USub) else value
    if isinstance(node, ast.BinOp) and type(node.op) in _OPS:
        left, right = _walk(node.left), _walk(node.right)
        if isinstance(node.op, ast.Div) and right == 0:
            raise ZeroDivisionError
        if isinstance(node.op, ast.Pow) and (abs(right) > MAX_POWER or abs(left) > 1e6):
            raise ValueError("too big a power")
        return _OPS[type(node.op)](left, right)
    raise ValueError("not plain arithmetic")


MAX_EXPRESSION = 120  # characters: a sum said aloud, never a pasted wall of them
_FRACTION_BOTTOMS = {2, 3, 4, 5, 8, 10, 16, 32, 64, 100}


def _lookalike(said: str) -> bool:
    """Pure logic. True when his words are a number that only looks like a sum (the review, 2026-12-02): a phone
    number or a pair joined by a hyphen with no spaces ("555-1234", "7-11", "10-4"), a date or a "24/7" written with
    a slash unless it's a usual fraction ("3/4", "1/16"), or a board size ("2x4", "4x4")."""
    if re.search(r"\d-\d", said):
        return True
    for top, bottom in re.findall(r"(\d+)/(\d+)", said):
        if int(bottom) not in _FRACTION_BOTTOMS or int(top) >= int(bottom) * 4:
            return True
    return bool(re.search(r"\b[124]x(?:2|3|4|6|8|10|12)\b", said))


def _expression(words: str) -> Optional[str]:
    """Pure logic. His words as an arithmetic expression ("15% of 2400" -> "(15/100)*(2400)", "128 divided by 50" ->
    "128 / 50", "4 1/2 times 2", "3 squared", "2 to the power of 3"), or None when anything else is in them, when it
    only looks like a sum (`_lookalike`) or runs past `MAX_EXPRESSION`."""
    said = str(words or "").lower().strip()
    said = re.sub(r"^\s*(?:hey mia,?\s*)?(?:what(?:'s| is)|how much is|calculate|compute|work out|figure)\s+", "", said)
    said = re.sub(r"\s*[?.!=]+\s*$", "", said)
    if len(said) > MAX_EXPRESSION or _lookalike(said):
        return None
    said = said.replace("$", "").replace("×", "*").replace("÷", "/")
    said = re.sub(r"(?<=\d),(?=\d{3}\b)", "", said)
    said = re.sub(r"\s*(?:percent|per cent)\b", "%", said)
    said = re.sub(r"(\d)\s+%", r"\1%", said)
    said = re.sub(r"\b(\d+)\s+(\d+)/(\d+)\b", r"(\1+\2/\3)", said)  # "4 1/2"
    said = re.sub(r"\s*\bsquared\b", "**2", said)
    said = re.sub(r"\s*\bcubed\b", "**3", said)
    said = re.sub(r"\s*\b(?:to the power of|to the|raised to)\s*(\d+)(?:st|nd|rd|th)?(?: power)?", r"**\1", said)
    # "15% of 2400", "15% off 80", "80 plus 15%", "80 with 15% added"
    said = re.sub(r"(\d+(?:\.\d+)?)%\s*off\s*(\d+(?:\.\d+)?)", r"(\2)*(1-\1/100)", said)
    said = re.sub(r"(\d+(?:\.\d+)?)%\s*of\s*", r"(\1/100)*", said)
    said = re.sub(r"(\d+(?:\.\d+)?)\s*(?:plus|\+)\s*(\d+(?:\.\d+)?)%", r"(\1)*(1+\2/100)", said)
    said = re.sub(r"(\d+(?:\.\d+)?)\s*(?:minus|-)\s*(\d+(?:\.\d+)?)%", r"(\1)*(1-\2/100)", said)
    for spoken, symbol in ((r"\bmultiplied by\b", "*"), (r"\btimes\b", "*"), (r"\bdivided by\b", "/"),
                           (r"\bover\b", "/"), (r"\bplus\b", "+"), (r"\bminus\b", "-"), (r"(?<=\d)\s*x\s*(?=\d)", "*"),
                           (r"\band\b", "")):
        said = re.sub(spoken, symbol, said)
    if "%" in said or not re.search(r"\d", said) or not re.fullmatch(r"[\d\s.()+\-*/]+", said):
        return None
    if not re.search(r"[+\-*/]", said.strip().lstrip("-")) or "***" in said:
        return None  # a bare number isn't a sum
    return said.strip()


def _percent_of(words: str) -> Optional[str]:
    """Pure logic. "what percent is 30 of 120?", "30 is what percent of 120?" and "what percent of 120 is 30?" ->
    "30 is 25% of 120."; None otherwise."""
    said = str(words or "").lower().replace(",", "")
    num = r"(\d+(?:\.\d+)?)"
    part = whole = None
    found = re.search(rf"what (?:percent|percentage|%) of {num} is {num}", said)
    if found:
        whole, part = found.group(1), found.group(2)
    else:
        found = (re.search(rf"what (?:percent|percentage|%) is {num} (?:of|out of) {num}", said)
                 or re.search(rf"{num} (?:is|out of) what (?:percent|percentage|%) of {num}", said))
        if found:
            part, whole = found.group(1), found.group(2)
    if part is None or float(whole) == 0:
        return None
    part_n, whole_n = float(part), float(whole)
    return f"{_plain(part_n)} is {_plain(round(part_n / whole_n * 100, 2))}% of {_plain(whole_n)}."


_COUNT_WORDS = {"two": 2, "three": 3, "four": 4, "five": 5, "six": 6, "seven": 7, "eight": 8, "nine": 9, "ten": 10}
_COUNT = r"(\d+|two|three|four|five|six|seven|eight|nine|ten)"
_SUM = r"\$?(\d[\d,]*(?:\.\d{1,2})?)(?:\s*(?:dollars|bucks))?"
# "what's the cost of 3 sheets at 45 each", "what do 3 sheets at $45 each cost" (sweep 333: the model's)
_EV_LEAD = (r"^\s*(?:hey mia,?\s*)?(?:what(?:'s| is| would be)(?: the (?:cost|price|total) (?:of|for))?|what (?:do|does|would|"
            r"will)|how much (?:is|are|would|will|do|does)|calculate|work out)?\s*")
_SPLIT = re.compile(r"^\s*(?:hey mia,?\s*)?(?:how much is (?:it|that) (?:if (?:we|i|you) )?|can you |please )?split(?:ting)? "
                    # "split the $60 dinner three ways" (sweep 195: kept as done, "Noted")
                    r"(?:the |a |our |this |that )?" + _SUM + r"(?: (?:dinner|lunch|breakfast|bill|check|tab|meal|"
                    r"pizza|order|gas|groceries|rent|fee|ticket|tickets|cost|total)(?: bill)?)? (?:" + _COUNT + r" ways|(?:between|among|by) " + _COUNT + r"(?: (?:people|of us|ways))?)"
                    r"(?: each)?\s*[?.!]*\s*$", re.I)
_WAGE = re.compile(_EV_LEAD + _SUM + r" (?:an|per|a|/) ?(?:hour|hr) (?:for|times|x) (\d+(?:\.\d+)?) (?:hours|hrs)"
                   r"(?: of work)?\s*[?.!]*\s*$", re.I)
_WAGE_HOURS = re.compile(_EV_LEAD + r"(\d+(?:\.\d+)?) (?:hours|hrs) at " + _SUM + r" (?:an|per|a|/) ?(?:hour|hr)"
                         r"\s*[?.!]*\s*$", re.I)
_TIP = re.compile(_EV_LEAD + r"(?:(?:a|the) )?(?:(\d+(?:\.\d+)?) ?(?:%|percent) )?tip (?:on|for) (?:a |the )?" + _SUM
                  + r"(?: (?:bill|check|meal|tab))?\s*[?.!]*\s*$", re.I)
_UNIT = r"(pounds?|lbs?|ounces?|oz|gallons?|quarts?|pints?|bags?|bales?|feet|foot|ft|yards?|dozens?|jars?|boards?)"
_UNIT_PRICE = re.compile(_EV_LEAD + r"(?:the )?(?:price|cost) (?:per|a) " + _UNIT + r" (?:if|when) (\d+(?:\.\d+)?) "
                       + _UNIT + r" (?:costs?|is|are|was|were|for) " + _SUM + r"\s*[?.!]*\s*$", re.I)
_EACH = re.compile(_EV_LEAD + r"(\d+|two|three|four|five|six|seven|eight|nine|ten) ([a-z][a-z' ]{0,30}?) at " + _SUM
                   + r" (?:each|apiece|a piece|a bag|a bale|a board|a jar)(?: (?:cost|be|come to|run))?\s*[?.!]*\s*$",
                   re.I)


def _count(word: str) -> float:
    """Pure logic. A count said as a digit or a word ("three" -> 3)."""
    return float(_COUNT_WORDS.get(word.lower(), 0) or word)


def everyday(words: str) -> Optional[str]:
    """Pure logic. The everyday money sums said in his words (the hundred-and-eightieth mixed sweep, 2026-12-18, each
    had gone to the model): splitting a sum some ways (`_SPLIT`), pay for some hours at a rate (`_WAGE`,
    `_WAGE_HOURS`), a tip at 15, 18 and 20% or at the rate said (`_TIP`), a price per unit from a quantity's cost
    (`_UNIT_PRICE`), and some things at a price each (`_EACH`); None for anything else."""
    from core.region import money

    said = str(words or "").replace("’", "'").replace(",", "").strip()
    found = _SPLIT.match(said)
    if found:
        ways = _count(found.group(2) or found.group(3))
        if ways < 2:
            return None
        return f"{_money(_n(found.group(1)))} split {_plain(ways)} ways is {money(_n(found.group(1)) / ways, ',.2f')} each."
    found = _WAGE.match(said)
    if found:
        rate, hours = _n(found.group(1)), float(found.group(2))
    else:
        found = _WAGE_HOURS.match(said)
        if found:
            hours, rate = float(found.group(1)), _n(found.group(2))
    if found:
        return (f"{_plain(hours)} hours at {_money(rate)} an hour is {money(rate * hours, ',.2f')} (before any taxes "
                "come out).")
    found = _TIP.match(said)
    if found:
        bill = _n(found.group(2))
        rates = [float(found.group(1))] if found.group(1) else [15.0, 18.0, 20.0]
        parts = [f"{_plain(r)}% is {money(bill * r / 100, ',.2f')} ({money(bill * (1 + r / 100), ',.2f')} in all)"
                 for r in rates]
        return f"On {_money(bill)}: " + "; ".join(parts) + "."
    found = _UNIT_PRICE.match(said)
    if found:
        quantity, cost = float(found.group(2)), _n(found.group(4))
        if quantity <= 0:
            return None
        unit = found.group(1).lower()
        unit = {"lbs": "lb", "feet": "foot", "ft": "foot"}.get(unit, unit.rstrip("s") if unit not in ("oz",) else unit)
        return (f"{_money(cost)} for {_plain(quantity)} {found.group(3).lower()} is {money(cost / quantity, ',.2f')} "
                f"a {unit}.")
    found = _EACH.match(said)
    if found:
        count, price = _count(found.group(1)), _n(found.group(3))
        return f"{_plain(count)} {found.group(2).strip()} at {money(price, ',.2f')} each is {money(count * price, ',.2f')}."
    return None


def arithmetic(context, words: str = "") -> Optional[str]:
    """For "what is 15% of 2400?" or "128 divided by 50": the answer worked out in code (`_expression`, `_walk`), or
    what percent one number is of another (`_percent_of`), or an everyday money sum ("split 120 three ways", "the
    tip on 64 dollars", `everyday`); a sum of inch fractions said in fractions too ("1 3/8 (1.375)", sweep 333);
    None when his words aren't plain arithmetic, and "too big to work out" when the numbers overflow (never a crash)."""
    share = _percent_of(words) or everyday(words)
    if share:
        return share
    expression = _expression(words)
    if expression is None:
        return None
    try:
        value = _walk(ast.parse(expression, mode="eval"))
    except ZeroDivisionError:
        return "That divides by zero, so there's no answer."
    except (OverflowError, RecursionError, MemoryError):
        return "That's too big a number for me to work out."
    except (SyntaxError, ValueError, TypeError):
        return None
    if value != value or value in (float("inf"), float("-inf")):
        return "That's too big a number for me to work out."
    if re.search(r"\b\d+/(?:2|4|8|16|32|64)\b", str(words or "")) and re.search(
            r"\b(?:plus|minus|times|divided|and|less)\b|[-+*]", str(words or "")):  # a sum of fractions: said in them
        # (sweep 333), never "what is 3/4" said back as "3/4"
        fraction = _fraction_said(value)
        if fraction:
            return f"That's {fraction} ({_plain(value)})."
    return f"That's {_plain(value)}."


def markup(context, words: str = "") -> Optional[str]:
    """For "what's the markup if I buy at 10 and sell at 15?" (or "buy eggs at 3 a dozen and sell them for 6"): the
    markup on cost and the margin on the price, and the profit each (and on so many sold, or a loss said as one); a
    dozen bought and sold each counted alike; None without both prices."""
    said = str(words or "").lower()
    buy = (re.search(rf"\b(?:buy|get|make)\b(?: [a-z]+){{0,3}}? (?:at|for) ({_NUM})", said)
           or re.search(rf"\b(?:pay|costs?(?: me)?|spend)\s+({_NUM})", said))
    sell = re.search(rf"\bsell\b(?: [a-z0-9]+){{0,4}}? (?:at|for) ({_NUM})", said)
    if not buy or not sell:
        return None
    cost, price = _n(buy.group(1)), _n(sell.group(1))
    if cost <= 0 or price <= 0:
        return None
    buy_part, sell_part = said[:sell.start()], said[sell.start():]
    if re.search(r"\bdozen\b", buy_part) and re.search(r"\beach\b|\bapiece\b|\ba piece\b", sell_part):
        cost /= 12  # bought by the dozen, sold one at a time
    elif re.search(r"\beach\b|\bapiece\b", buy_part) and re.search(r"\bdozen\b", sell_part):
        price /= 12
    profit = price - cost
    sold = re.search(r"\bsell (\d+)\b", said)
    if profit < 0:
        return (f"Bought at {_money(cost)}, sold at {_money(price)}: a loss of {_money(-profit)} each. Price it at "
                f"least at {_money(cost)}, plus your fees, shipping and time.")
    total = ""
    if sold and int(sold.group(1)) > 1:
        total = f" ({_money(profit * int(sold.group(1)))} on {int(sold.group(1))})"
    return (f"Bought at {_money(cost)}, sold at {_money(price)}: {_money(profit)} profit each{total}, a "
            f"{profit / cost * 100:,.0f}% markup on the cost and a {profit / price * 100:,.0f}% margin on the price. "
            "Take out fees, shipping and your time before calling it profit.")


_AMOUNT = r"\$?(\d+(?:\.\d+)?)(?![\d.])\s*(k|thousand|m|million|mil)?\b"


def _amounts(said: str) -> list[float]:
    """Pure logic. Every sum of money in his words ("5000", "5k", "$1.2 million"), leaving out rates, years, months,
    weeks and a payment said by the month."""
    found = []
    for m in re.finditer(_AMOUNT, said):
        after = said[m.end():m.end() + 16]
        if re.match(r"\s*(?:%|percent|per cent|years?|yrs?|months?|weeks?|days?|year-old)\b", after) or \
                re.match(r"\s*%", after) or re.match(r"\s*(?:dollars?\s*)?(?:a|per|each|every)\s*(?:month|week)\b",
                                                      after):
            continue
        if re.match(r"\s*-?\s*year\b", after):
            continue
        scale = {"k": 1e3, "thousand": 1e3, "m": 1e6, "million": 1e6, "mil": 1e6}.get((m.group(2) or "").lower(), 1)
        found.append(float(m.group(1)) * scale)
    return found


def _rate(said: str) -> Optional[float]:
    """Pure logic. The yearly percent his words give ("at 5%", "5 percent", "6.5% interest"); a rate said by the
    month ("2% a month", "monthly") made yearly; None when there's none."""
    found = re.search(r"(\d+(?:\.\d+)?)\s*(?:%|percent\b|per cent\b)(\s*(?:interest\s*)?(?:a|per|each|every)\s*month|"
                      r"\s*monthly)?", said)
    if not found:
        return None
    return float(found.group(1)) * (12 if found.group(2) else 1)


def _years(said: str) -> Optional[float]:
    """Pure logic. The years his words give ("for 3 years", "for a year" as 1, "in 18 months" as 1.5, "a year and a half", "2 and a
    half years"), the one after "in", "for", "after" or "over" first ("starting in 2 months ... in 3 years" is 3);
    None when there's none."""
    if re.search(r"\b(?:a|one) year and a half\b", said):
        return 1.5
    if re.search(r"\b(?:for|in|after|over) (?:a|one) year\b|\ba year\s*[?.!]*$", said):
        return 1.0
    half = re.search(r"\b(\d+) and a half years?\b", said)
    if half:
        return float(half.group(1)) + 0.5
    spans = list(re.finditer(r"(?:\b(in|for|after|over|within)\s+)?(\d+(?:\.\d+)?)\s*(years?|yrs?|months?)\b", said))
    if not spans:
        return None
    pick = next((m for m in reversed(spans) if m.group(1)), spans[-1])
    value = float(pick.group(2))
    return value / 12 if pick.group(3).startswith("month") else value


def _rate_said(rate: float, said: str) -> str:
    """Pure logic. "5%", or "2% a month (24% a year)" when he said it by the month."""
    monthly = re.search(r"(\d+(?:\.\d+)?)\s*(?:%|percent)\s*(?:interest\s*)?(?:a|per|each|every)\s*month|monthly", said)
    if monthly and re.search(r"(?:%|percent)\s*(?:interest\s*)?(?:(?:a|per|each|every)\s*month|monthly)", said):
        return f"{_plain(rate / 12)}% a month ({_plain(rate)}% a year)"
    return f"{_plain(rate)}%"


def interest(context, words: str = "") -> Optional[str]:
    """For "what's the interest on 10000 at 5% for 3 years?" (or "10k", "0.5% a month"): simple interest, and
    compounded yearly and monthly, with what it comes to; None without a sum, a rate and a time."""
    said = str(words or "").lower().replace(",", "")
    rate, years = _rate(said), _years(said)
    amounts = _amounts(said)
    if rate is None or years is None or not amounts:
        return None
    p, r = max(amounts), rate / 100
    simple = p * r * years
    yearly = p * (1 + r) ** years - p
    monthly = p * (1 + r / 12) ** (years * 12) - p
    span = f"{_plain(years)} year{'s' if years != 1 else ''}"
    return (f"{_money(p)} at {_rate_said(rate, said)} for {span}: {_money(simple)} simple interest "
            f"({_money(p + simple)} in all); compounded yearly {_money(yearly)} ({_money(p + yearly)}), compounded "
            f"monthly {_money(monthly)} ({_money(p + monthly)}).")


def payoff(context, words: str = "") -> Optional[str]:
    """For "how long to pay off a 5000 dollar loan at 200 a month?" (or "a 30 year mortgage of 300000 at 1800 a month",
    "5k", "2% a month"): the months at that payment, at the rate said (else none, said as that), and the interest
    paid; None without a balance and a monthly payment, or with either at zero."""
    from core.boss_battles import months_to_defeat

    said = str(words or "").lower().replace(",", "")
    payment = re.search(r"\$?(\d+(?:\.\d+)?)\s*(k)?\s*(?:dollars?\s*)?(?:a|per|each|every)\s*month", said)
    amounts = _amounts(said)
    if not payment or not amounts:
        return None
    monthly = float(payment.group(1)) * (1000 if payment.group(2) else 1)
    owed = max(amounts)
    if owed <= 0 or monthly <= 0:
        return None
    rate = _rate(said) or 0.0
    months = months_to_defeat(owed, rate, monthly)
    if months is None:
        return (f"At {_rate_said(rate, said)}, {_money(monthly)} a month doesn't cover the interest on {_money(owed)}: "
                "the balance would never come down. It needs more than "
                f"{_money(owed * rate / 100 / 12)} a month just to stand still.")
    paid = interest_paid = 0.0
    left = owed
    for _ in range(months):
        charge = left * rate / 100 / 12
        step = min(monthly, left + charge)
        interest_paid += charge
        paid += step
        left = left + charge - step
    span = f"{months} month{'s' if months != 1 else ''}" + (f" ({months / 12:.1f} years)" if months >= 12 else "")
    rate_said = (f" at {_rate_said(rate, said)}: {_money(interest_paid)} of interest along the way, {_money(paid)} in "
                 "all" if rate else " with no interest counted; tell me its rate and I'll add the interest")
    return f"{_money(owed)} at {_money(monthly)} a month: about {span}{rate_said}."


def savings_growth(context, words: str = "") -> Optional[str]:
    """For "if I save 500 a month how much will I have in 5 years?" (or "200 a week ... in a year and a half"): the
    plain total, and with interest at the rate said (else at 4% as an example, said as that), compounded monthly on
    the monthly equivalent; None without an amount a month or a week and a time."""
    said = str(words or "").lower().replace(",", "")
    found = re.search(r"\$?(\d+(?:\.\d+)?)\s*(?:dollars?\s*)?(?:a|per|each|every)\s*(month|week)", said)
    rest = re.sub(r"\b(?:a|per|each|every)\s*(?:month|week)\b", "", said)
    years = _years(rest)
    if years is None and re.search(r"\b(?:in|for|after) (?:a|one) year\b", rest):
        years = 1.0
    if not found or years is None or years <= 0:
        return None
    monthly = float(found.group(1)) * (52 / 12 if found.group(2) == "week" else 1)
    months = round(years * 12)
    plain = monthly * months
    rate = _rate(said)
    shown = rate if rate is not None else 4.0
    r = shown / 100 / 12
    grown = monthly * (((1 + r) ** months - 1) / r) if r else plain
    which = f"at {_plain(shown)}%" if rate is not None else "at 4% (a high-yield savings account's rate, as an example)"
    span = f"{_plain(years)} year{'s' if years != 1 else ''}"
    per = (f"{_money(float(found.group(1)))} a week (about {_money(monthly)} a month)" if found.group(2) == "week"
           else f"{_money(monthly)} a month")
    return (f"{per} for {span} is {_money(plain)} put away; {which}, compounded monthly, about "
            f"{_money(grown)}.")


_SELL_ASK = re.compile(r"\bhow many (?P<what>[a-z' ]{2,40}?) (?:do|would|will|should|must) (?:i|we) (?:need to |have to )?"
                       r"sell\b", re.I)
_PER_UNIT = r"(?:each|apiece|a piece|a (?:dozen|pound|lb|jar|bar|loaf|pint|quart|gallon|bundle|cord|bag|bunch|bouquet))"
_MONEY_SAID = r"(?:\$?(\d+(?:\.\d+)?|\.\d+)\s*(cents?|c\b)?)"
_SCALE = {"k": 1e3, "grand": 1e3, "thousand": 1e3, "m": 1e6, "mil": 1e6, "million": 1e6}


def _money_said(number: str, cents: Optional[str]) -> float:
    """Pure logic. A price as said: "6" is $6, ".50" 50 cents, "50 cents" 50 cents."""
    value = float(number)
    return value / 100 if cents else value


def _price_said(said: str) -> Optional[tuple[float, str]]:
    """Pure logic. (the price, its unit: "each" or "a dozen"...) his words give: "at 40 each", "for 6 a dozen", "at 50
    cents each", "at .50", "at 40"; never "for 3 months", "for 4 weeks" or "at 2 markets" (the review, 2026-12-02)."""
    for found in re.finditer(rf"\b(?:at|for)\s+{_MONEY_SAID}\s*({_PER_UNIT})?", said):
        after = said[found.end():found.end() + 12]
        if not found.group(3) and re.match(r"\s*(?:months?|weeks?|days?|years?|markets?|hours?|people|customers|%|"
                                           r"percent|times)\b", after):
            continue
        if not found.group(3) and found.group(0).lstrip().startswith("for") and not found.group(2):
            continue  # "for 40" alone is too often something else; "at 40" or "for 40 each" is a price
        return _money_said(found.group(1), found.group(2)), (found.group(3) or "each")
    return None


def _cost_said(said: str) -> Optional[float]:
    """Pure logic. What each costs him, however said: "costing 12", "that cost 12", "they cost me 12", "12 in
    materials", "after 12 dollars of wood"."""
    found = (re.search(rf"\b(?:cost(?:s|ing)?(?: me| us)?|they cost(?: me)?)\s+{_MONEY_SAID}", said)
             or re.search(rf"{_MONEY_SAID}\s*(?:dollars?\s*)?(?:in|of|for)\s+(?:materials?|wood|parts|supplies|feed|"
                          r"ingredients|lumber|costs?)\b", said)
             or re.search(rf"\bafter\s+{_MONEY_SAID}\s*(?:dollars?\s*)?(?:of|in)\s+\w+", said))
    return _money_said(found.group(1), found.group(2)) if found else None


def _target_said(said: str) -> Optional[float]:
    """Pure logic. The sum to make: "to make 500", "to make 10 grand", "to clear 5k", "to pay for a 1500 table saw";
    None for a percent ("20% profit") or nothing."""
    found = re.search(r"\bto (?:make|earn|net|clear|bring in|cover|pay for)\s+(?:a |an |the )?\$?(\d+(?:\.\d+)?)\s*"
                      r"(k|grand|thousand|m|mil|million)?\b(?!\s*%|\s*percent)", said)
    if not found:
        return None
    return float(found.group(1)) * _SCALE.get((found.group(2) or "").lower(), 1)


def sales_needed(context, words: str = "") -> Optional[str]:
    """For "how many cutting boards do I need to sell to make 500?": the sales a target takes, by what each keeps: the
    price his words give (each, or a dozen, a pound...; cents read as cents) less the cost said however it's said,
    else his own product's price less its materials (core/product_pricing; the whole price said as such when no
    build logged its materials), else a farm good's typical price (core/farm_prices) as a range; "a month" or "a week"
    carried through; a loss each said as a loss; None without a target, with a target of nothing, or a thing to
    sell."""
    said = str(words or "").lower().replace(",", "")
    asked = _SELL_ASK.search(said)
    goal = _target_said(said)
    if not asked or not goal:
        return None
    target_at = re.search(r"\bto (?:make|earn|net|clear|bring in|cover|pay for)\b", said)
    per = re.search(r"\b(?:a|per|each|every) (week|month|year)\b", said[target_at.end():]) if target_at else None
    period = f" a {per.group(1)}" if per else ""
    what = re.sub(r"^(?:of )?(?:my |the |our )", "", asked.group("what")).strip()
    priced = _price_said(said[asked.end():])
    cost = _cost_said(said)
    if priced is not None:
        price, unit = priced
        if price <= 0:
            return "At nothing each, no number sold makes money: what's your price?"
        each = price - (cost or 0.0)
        unit_word = re.sub(r"^a\s+", "", unit) if unit not in ("each", "apiece", "a piece") else ""
        if each <= 0:
            loss = f"a loss of {_money(-each)}" if each < 0 else "nothing"
            return (f"At {_money(price)} {unit} and {_money(cost or 0)} of cost, each makes {loss}: no number sold "
                    f"makes {_money(goal)}. Price it above its cost first.")
        n = math.ceil(goal / each)
        counted = (f"{n:,} {unit_word} {what}" if unit_word and unit_word not in what
                   else f"{n:,} {what if n != 1 else what.rstrip('s')}")
        return (counted + f"{period} at {_money(price)} {unit}"
                + (f" ({_money(each)} kept {'a ' + unit_word if unit_word else 'a piece'} after {_money(cost)} of "
                   "cost)" if cost else "")
                + f" to {'keep' if cost else 'make'} {_money(goal)}{period}.")
    from core import product_pricing

    product = product_pricing.product_named(context, what)
    if product is not None and float(product.base_price or 0) > 0:
        piece = product_pricing.per_piece(context).get(product.product_id) or {}
        price_each = float(product.base_price)
        keeps = price_each - float(cost if cost is not None else (piece.get("materials") or 0))
        if keeps <= 0:
            return f"{product.name} sells for less than it costs, so selling more makes no money: price it up first."
        n = math.ceil(goal / keeps)
        name = what if n != 1 else what.rstrip("s")
        hours = float(piece.get("hours") or 0) * n
        if not piece and cost is None:
            return (f"{n:,} {name}{period} at your {_money(price_each)} price to bring in {_money(goal)}{period}; no "
                    "finished build of it has its materials logged, so that counts the whole price. Log the next "
                    "build's materials in the Workshop and I'll count what each keeps.")
        return (f"{n:,} {name}{period}: each sells at {_money(price_each)} and keeps about {_money(keeps)} after "
                f"its cost" + (f", about {hours:,.0f} hours of work" if hours else "") + f" to make {_money(goal)}"
                f"{period}.")
    from core import farm_prices

    good = farm_prices.named(what) or farm_prices.named(f"how much do {what} sell for")
    if good:
        _pattern, units, note = farm_prices.GOODS[good]
        unit, low, high = units[0]
        unit = unit.split(",")[0]  # "a pound, heirloom": a pound
        noun = re.sub(r"^an?\s+", "", unit)
        many = noun if noun.endswith("dozen") else noun + "s"
        legal = f" ({note})" if good == "raw milk" else ""
        return (f"{good.capitalize()} at the usual {_money(low)} to {_money(high)} {unit}: about "
                f"{math.ceil(goal / high):,} to {math.ceil(goal / low):,} {many}{period} to bring in "
                f"{_money(goal)}{period} before costs{legal}. Say your price and cost (\"at 8 {unit}, costing 3\") and "
                "I'll count what you keep.")
    return (f"At what price, and what does each cost you? Like \"how many {what} to make {_money(goal)} at 40 each, "
            "costing 12\".")


def register_money_math_actions(registry) -> None:
    """Registers arithmetic, markup, interest, loan_payoff, savings_growth and sales_needed (the Budget's): read
    only."""
    from core.assistant_actions import AssistantAction

    words = {"type": "object", "properties": {"question": {"type": "string", "description": "his words"}},
             "required": []}
    for name, fn, description, phrases, ask in (
        ("arithmetic", arithmetic, "Plain arithmetic said in words: plus, minus, times, divided by, a percent of.",
         ("percent of", "divided by", "multiplied by"), "What's the sum? Like \"what is 15% of 2400?\""),
        ("markup", markup, "The markup and margin from a buying and a selling price.",
         ("markup", "profit margin"), "What do you buy it for and sell it for?"),
        ("interest", interest, "Simple and compound interest on a sum at a rate for some years.",
         ("interest on", "compound interest"), "How much, at what rate, for how long? Like \"10000 at 5% for 3 years\"."),
        ("loan_payoff", payoff, "How long a balance takes to pay off at a monthly payment, and the interest.",
         ("how long to pay off", "months to pay off"), "How much is owed and what do you pay a month?"),
        ("savings_growth", savings_growth, "What saving so much a month comes to in some years.",
         ("save a month", "how much will i have"), "How much a month, and for how long?"),
        ("sales_needed", sales_needed, "How many of a thing to sell to make a sum, by what each keeps.",
         ("do i need to sell", "how many to sell"), "How much do you want to make, and selling what?"),
    ):
        registry.register(AssistantAction(name=name, domain="budget", description=description, parameters=words,
                                          handler=lambda c, a, fn=fn, ask=ask: fn(c, str(a.get("question") or "")) or ask,
                                          prompt_arg="question", trigger_phrases=phrases))
