"""
core.follow_through
=====================

A short follow-up to one of her code answers, made whole (the live sweep, 2026-11-26: "What about this month?"
after "How much did I spend last month?" got "check your bank statements", and "And the card?" after the truck
loan's balance got a made-up balance). His last question and the new words are joined in code (`merged`), and the
joined question goes to the same code answers that took the first one:

- a period for a period: "what about this month?" after a spending question asks it for this month;
- a thing for a thing: "and the card?" after "how much is my truck loan?" asks "how much is my card?", "how about
  water?" after "how much feed do I have left?", "and until New Year's?" after the days until Christmas;
- a size for a size: "and a 10 by 12?" after "the square footage of a 12 by 16 shed?" (only the question's own
  shapes are swapped).

`follow_on(text)` is the new words of a follow-up ("what about X", "how about X", "and X", "same for X"), or None; `merged(prev,
x)` the whole question, or None when it can't be joined (then the model has it, as before). Only a question is
joined, never a command (the Fable review: "cancel the dentist reminder" then "what about today?"), and a debt
follow-up stays a debt question ("and the mortgage?" is what he owes on it).

- a count for a count (the fifteenth sweep): "what about 4 goats?" after the hay for 2 goats, "for 6 people" after
  a household answer (added when the question named none), "twice a week" for its "once a week" (`_count_swap`).
- a number and unit for its own (the twenty-sixth sweep, `_unit_swap`): "what about 20 inches?" after a log's board
  feet, "what if we use 900 kWh a month?" after the off-grid cost ("what if" leads only what he uses or has,
  `_IF_LEAD`); a thing for one of its kind (`_kind_swap`): "what about a cow?" after a goat's milk, "and jam?" after
  honey's price; and "and we already have a well?" said with the off-grid cost question only (`_HAS`); "what about
  2?" the question's one animal counted, "3 dozen" for "a dozen", "5 sun hours" on a solar question, and one crop
  for its one crop ("and peppers?" after tomato plants: `_CROP`); "what about 2500?" a house's square feet or a
  system's kW (`_bare_figure`), "a face cord" for a cord (`_cord_swap`), "3 of them" a bed's count in a mulch
  question (a multi-turn sweep, 2026-12-01).

`thread(asked, x)` follows a conversation's thread (brainstorm round 18): the question his follow-ups lean on, each
follow-up since folded in turn ("how much did I spend on gas last month?", "what about this month?", "and
groceries?" is groceries this month), then the new words; at most `THREAD_TURNS` follow-ups back.
"""

from __future__ import annotations

import re
from typing import Optional

_LEAD = re.compile(r"^\s*(?:ok(?:ay)?,?\s+|so,?\s+|and\s+|but\s+)?(?:what about|how about|and what about|and how about|"
                   r"(?:and |now )?(?:do |say )?(?:the )?same (?:thing |question )?for|and for|and)\s+"
                   r"(?P<x>[^?]{1,40}?)\s*[?.!]*\s*$", re.I)
_THING_ASKS = (
    # "when should I start tomatoes?" then "and peppers?" (the garden conversation check, 2026-11-26)
    re.compile(r"^(?P<ask>\s*when (?:should|do|can|would) (?:i|we) (?:start|plant|sow|transplant|put out|set out) )"
               r"(?P<thing>(?!\w+ing\b(?<!spring)(?<!string))[\w' -]+?)(?P<end>(?: seeds| indoors| inside| outside| out)?\s*\??\s*)$",
               re.I),  # never "when should I start selling eggs?" (the Fable review)
    # "how much did I spend on gas last month?" then "and groceries?": the thing swapped, its period kept (a thread;
    # the debt question is [2], the days-until question last)
    re.compile(r"^(?P<ask>\s*how much (?:did|have) (?:i|we) (?:spent|spend) on )(?P<thing>[\w' -]+?)(?P<end>(?:\s+(?:this|"
               r"last|so far|yesterday|today|in (?:january|february|march|april|may|june|july|august|september|"
               r"october|november|december))\b[\w ]*?)?\s*\??\s*)$", re.I),
    re.compile(r"^(?P<ask>\s*how much (?:is|do (?:i|we) (?:still )?owe on|is left on) (?:my|the|our) )(?P<thing>[\w' -]+?)"
               r"(?P<end>\s*\??\s*)$", re.I),
    re.compile(r"^(?P<ask>\s*did (?:i|we) (?:already )?pay (?:the |my |our )?)(?P<thing>[\w' -]+?)(?P<end>(?: bill)?"
               r"(?: yet| already| this month)?\s*\??\s*)$", re.I),
    re.compile(r"^(?P<ask>\s*how many )(?P<thing>[\w' -]+?)(?P<end> (?:do|have) (?:i|we) (?:have|got|got left|left)"
               r"(?: in stock| on hand| left)?\s*\??\s*)$", re.I),
    # "how much feed do I have left?" then "how about water?" (the live sweep, 2026-11-26)
    re.compile(r"^(?P<ask>\s*how much )(?P<thing>[\w' -]+?)(?P<end> (?:do|have) (?:i|we) (?:have|got)(?: left)?\s*\??\s*)$",
               re.I),
    # "how many days until Christmas?" then "and until New Year's?"
    re.compile(r"^(?P<ask>\s*how (?:many|much) (?:days|weeks|time)(?: is it| are there| left| do i have)? (?:until|till|"
               r"til|to|before) )(?P<thing>[\w' -]+?)(?P<end>\s*\??\s*)$", re.I),
)
# A follow-up's words that are a sentence of his, never a thing to swap in ("and the truck needs gas", "and add milk
# to the list", "and remind me to get gas": the Fable review, 2026-11-26)
_NOT_A_THING = re.compile(r"\b(?:i|i'm|im|we|you|he|she|it|they|me|needs?|is|are|was|were|hate|love|want|wants|make|"
                          r"making|get|getting|got|add|remind|log|put|then|record|please|thanks?|if|so|not)\b", re.I)
_MONTH_NAMES = ("january", "february", "march", "april", "may", "june", "july", "august", "september", "october",
                "november", "december")
_SIZE = re.compile(r"\b\d+(?:\.\d+)?\s*(?:by|x)\s*\d+(?:\.\d+)?\b", re.I)


THREAD_TURNS = 4


def thread(asked: list, x: str) -> Optional[str]:
    """Pure logic. His questions so far (oldest first, the new follow-up not among them) and the new follow-up's
    words: the last question that wasn't a follow-up, with each follow-up after it folded in (one that can't be
    joined leaves it as it was), then `x`; None when there's no such question, it's more than `THREAD_TURNS`
    follow-ups back, or `x` can't be joined."""
    base = next((i for i in range(len(asked) - 1, -1, -1) if follow_on(asked[i]) is None), None)
    if base is None or len(asked) - 1 - base > THREAD_TURNS:
        return None
    whole = asked[base]
    for said in asked[base + 1:]:
        whole = merged(whole, follow_on(said) or "") or whole
    return merged(whole, x)


def follow_on(text: str) -> Optional[str]:
    """Pure logic. The new words of a short follow-up ("what about this month?" -> "this month"), or None. "What if"
    and "and if" lead one only when what follows is what he uses or has ("what if we use 900 kWh a month?" -> "we use
    900 kWh a month", `_IF_LEAD`): "what if it rains?" or "what if I want to build a coop?" is never one."""
    found = _LEAD.match(text or "") or _IF_LEAD.match(text or "")
    return found.group("x").strip() if found else None


_IF_LEAD = re.compile(r"^\s*(?:and |but |so )?(?:what if|and if|if)\s+(?P<x>(?:we|i) (?:already )?(?:use|used|have|had|own|"
                      r"got) [^?]{1,40}?)\s*[?.!]*\s*$", re.I)


_COUNT = r"(\d+|two|three|four|five|six|seven|eight|nine|ten|twelve|twenty)"
_OFTEN = re.compile(r"\b(?:once|twice|(?:\d+|two|three|four|five) (?:times|meals))(?: a| per) (?:week|month)\b", re.I)


def _stem(word: str) -> str:
    """Pure logic. A word as one of it ("goats" goat, "people" person, "ponies" pony)."""
    word = word.lower()
    if word in ("people", "persons"):
        return "person"
    if word.endswith("ies") and len(word) > 4:
        return word[:-3] + "y"
    return word[:-1] if word.endswith("s") and not word.endswith("ss") else word


# a question sized by his household: water to store, food, a garden, rabbits, fruit trees, land; never spending, a
# debt or the days of water on hand
_BY_HOUSEHOLD = re.compile(r"\b(?:water (?:should|do|would) (?:i|we) store|store|plant|grow|feed (?:a|my|our)|rabbits|"
                           r"meat (?:chickens|birds)|fruit trees|acres|land|preserve|can |put up|food)\b", re.I)
_NOT_BY_HOUSEHOLD = re.compile(r"\b(?:spen[dt]|owe|paid|pay|days of water|days until|how many days|cost)\b", re.I)


def _count_swap(prev: str, x: str) -> Optional[str]:
    """Pure logic. A count or how often in place of his question's own: "4 goats" for its "2 goats", "3 dozen" for its
    "a dozen" (never a size's
    number: "16 shed" in "a 12 by 16 shed"), "for 6 people" for its people (or added when it named none and it's a
    question sized by household, `_BY_HOUSEHOLD`), "twice a week" for its "once a week" (or added when it has no
    period of its own); "" for people a question can't take (nothing to merge); None otherwise."""
    often = _OFTEN.fullmatch(x.strip())
    if often:
        found = _OFTEN.search(prev)
        if found:
            return prev[:found.start()] + often.group(0) + prev[found.end():]
        if re.search(r"\b(?:week|month|day|daily|weekly)\b", prev, re.I):
            return None  # its own period ("this week", "a week"): never "this week, twice a week"
        return prev.rstrip(" ?.!") + f", {often.group(0)}?"
    people = re.fullmatch(rf"(?:for )?(?:a family of {_COUNT}|{_COUNT} (?:people|persons|of us))", x.strip(), re.I)
    if people:
        n = people.group(1) or people.group(2)
        found = re.search(rf"\b(?:a family of {_COUNT}|{_COUNT} (?:people|persons|of us))\b", prev, re.I)
        if found:
            return prev[:found.start()] + f"{n} people" + prev[found.end():]
        if _BY_HOUSEHOLD.search(prev) and not _NOT_BY_HOUSEHOLD.search(prev):
            return prev.rstrip(" ?.!") + f" for {n} people?"
        return ""  # spending, a debt, the days of water on hand: never "for 4 people" tacked on, nor swapped in
    thing = re.fullmatch(rf"(?:for )?{_COUNT} ([a-z][a-z'-]{{1,20}}(?: [a-z][a-z'-]{{1,20}})?)", x.strip(), re.I)
    if thing and not re.search(r"\b(?:more|less|extra|for|of|the|this|that)\b", thing.group(2), re.I):
        n, noun = thing.group(1), thing.group(2)
        sizes = [m.span() for m in _SIZE.finditer(prev)]
        for found in re.finditer(rf"\b{_COUNT} ([a-z][a-z'-]+)", prev, re.I):
            if any(a <= found.start() < b for a, b in sizes):
                continue  # "16 shed" in "a 12 by 16 shed" is its size, never a count of sheds
            if _stem(found.group(2)) == _stem(noun.split()[-1]) or _stem(found.group(2)) == _stem(noun.split()[0]):
                return prev[:found.start()] + f"{n} {noun}" + prev[found.start() + len(found.group(0)):]
        for found in re.finditer(r"\b(?:a|an|one) ([a-z][a-z'-]+)", prev, re.I):  # "3 dozen" for "a dozen"
            if re.fullmatch(r"(?:day|week|month|year|hour|minute)s?", found.group(1), re.I):
                continue  # "a dozen eggs a day" is a rate: "2 days" never makes it a count
            if _stem(found.group(1)) == _stem(noun.split()[-1]):
                return prev[:found.start()] + f"{n} {noun}" + prev[found.end():]
    return None


def merged(prev: str, x: str) -> Optional[str]:
    """Pure logic. His last question with the follow-up's words in place: a period for its period, or a thing for
    its thing (a debt follow-up kept a debt question; a spending one keeps its period, a planting one swaps
    its crop; never a "before ..." or
    "that"; a sentence of his, `_NOT_A_THING`, never), a bare month as a period, a voltage for its one voltage ("and on 12 volts?", his unit kept), or a size for the thing's
    own (the last) size; None when they can't be joined or his last words weren't a
    question. A number and unit for its own (`_unit_swap`), a bare number for a house's square feet or a system's
    kilowatts or a count of candles, jars or beds, or the one figure in feet, miles, gallons, acres, hours or pounds
    (`_bare_figure`), a cord for its cord (`_cord_swap`), a length of time for its one length of time ("and a
    month?": `_span_swap`), an appliance for its one appliance ("and a freezer?": `_appliance_swap`), a choice's
    thing, a tool or a food for its own ("should I get..." is a question too: `_swap_choice`), an animal or a farm good for its own kind
    (`_kind_swap`), "we already have a well" said with the question (`_HAS`), and a count, people or how often
    swapped for its own (`_count_swap`: "3 dozen" for "a dozen" too); a bare number
    never lands as a thing ("what about 2?" after a spending question), and counts only the animal of a question an
    animal sizes (a steer's cost, a goat's milk, the hay: `_SIZED_BY_ANIMALS`), never one named in passing; and a
    length of time is never the day a days-until question counts to ("a month" after "my 2 week vacation").
    """
    from core.money_periods import _PERIOD_WORDS, only_period

    prev, x = (prev or "").strip(), (x or "").strip()
    if not prev or not x:
        return None
    # "should I..." is a question too (2026-12-02: "should I get goats or pigs?" then "what about rabbits?")
    if not re.match(r"^\s*(?:hey mia,?\s+)?(?:what|how|did|do|does|is|are|was|were|when|where|who|which|have|has|"
                    r"should (?:i|we))\b", prev, re.I):
        return None  # only a question is asked again: never a command re-run ("cancel the dentist reminder today?")
    if x.lower() in _MONTH_NAMES:
        x = f"in {x}"  # "and November?" after "...in October?" is a month, never a thing
    if only_period(" " + x) and _PERIOD_WORDS.search(x):
        if _PERIOD_WORDS.search(prev):
            return _PERIOD_WORDS.sub(x, prev, count=1)
        return prev.rstrip(" ?.!") + f" {x}?"
    volts = re.fullmatch(r"(?:on |at |with |for )?(?:a |an )?(\d+(?:\.\d+)?)\s*(?:v|volts?)(?: supply| battery)?", x, re.I)
    said_volts = list(re.finditer(r"\b(\d+(?:\.\d+)?)(\s*(?:v|volts?))\b", prev, re.I))
    if volts and len(said_volts) == 1:  # "and on 12 volts?" after the LED's resistor on 5 (the electronics check):
        found = said_volts[0]  # the number swapped, his own unit kept ("a 20v drill" -> "a 18v drill")
        return prev[:found.start(1)] + volts.group(1) + prev[found.end(1):]
    size = re.fullmatch(r"(?:an? |the )?(\d+(?:\.\d+)?\s*(?:by|x)\s*\d+(?:\.\d+)?)(?: one)?", x, re.I)
    if size and _SIZE.search(prev):  # "and a 10 by 12?" after "the square footage of a 12 by 16 shed?"
        last = list(_SIZE.finditer(prev))[-1]  # the thing's size, never a lumber size before it ("2 by 4 studs")
        return prev[:last.start()] + size.group(1) + prev[last.end():]
    unit = _unit_swap(prev, x)  # "what about 20 inches?" after a 16 inch log (the twenty-sixth sweep)
    if unit is not None:
        return unit
    swapped = (_bare_figure(prev, x) or _cord_swap(prev, x)  # "what about 2500?", "a face cord?" (a sweep, 2026-12-01)
               or _span_swap(prev, x) or _appliance_swap(prev, x))  # "and a month?", "and a freezer?" (2026-12-03)
    swapped = swapped or _swap_choice(prev, x)  # "what about rabbits?" after goats or pigs (2026-12-02)
    if swapped:
        return swapped
    kind = _kind_swap(prev, x)  # "what about a cow?" after a goat's milk, "and jam?" after honey's price
    if kind is not None:
        return kind
    has = _HAS.fullmatch(x)  # "and we already have a well?" after the off-grid cost: said with the question
    if has:  # only there: the off-grid cost reads the clause; anywhere else it would be re-read as a new count
        return prev.rstrip(" ?.!") + f", {x}?" if _OFF_GRID_COST.search(prev) and _OFF_GRID_PART.search(x) else None
    counted = _count_swap(prev, x)  # "what about 4 goats?", "for 6 people?", "twice a week?" (the fifteenth sweep)
    if counted is not None:
        return counted or None  # "" is people a question can't take: nothing to merge
    for shape in _THING_ASKS:
        found = shape.match(prev)
        if found:
            days = shape is _THING_ASKS[-1]
            if not days and re.match(r"(?:before|after|with|without|for|in|on|at|by|until|till|that|then|it)\b", x,
                                     re.I):
                return None  # "and before interest?", "and before that?": not a thing to swap in
            words = r"(?:the|my|our|until|till|til|to|before)" if days else r"(?:the|my|our)"
            thing = re.sub(rf"^{words}\s+", "", x, flags=re.I)  # "until" only for the days-until question
            end = found.group("end")
            if shape is _THING_ASKS[1]:  # "and groceries in October?": its own period in place of the question's
                period = list(_PERIOD_WORDS.finditer(thing))
                if period and period[-1].end() == len(thing.rstrip()) and thing[:period[-1].start()].strip():
                    end = f" {period[-1].group(0)}?"
                    thing = thing[:period[-1].start()].strip()
            if days and re.fullmatch(_SPAN, thing.strip(" ?.!"), re.I):
                return None  # "a month" after "days until my 2 week vacation?" is never a day to count to (2026-12-03)
            if len(thing.split()) > 3 or _NOT_A_THING.search(thing) or thing.strip().isdigit():
                return None  # a sentence of his after the question, never a thing in it (the model has it)
            if shape is _THING_ASKS[2] and re.search(r"\b(?:loan|card|debt|balance|owe|left on)\b", prev, re.I) and \
                    not re.search(r"\b(?:loan|card|debt|balance)\b", thing, re.I):
                return f"How much do I owe on my {thing}?"  # "and the mortgage?" after a loan: still a debt question
            return f"{found.group('ask')}{thing}{end}"
    return None


# a number and its unit, by kind: one swapped for the question's own of the same kind ("what about 20 inches?" after
# "a 16 inch log 10 feet long"; "we use 900 kWh a month" after the off-grid cost, said with it when it had none)
_UNITS = (("sun", r"(?:peak\s*)?sun\s*hours?"), ("inch", r"(?:inch(?:es)?|in\b|\")"), ("foot", r"(?:feet|foot|ft\b|')"),
          ("kwh", r"kwh(?:\s*(?:a|per|/)\s*(?:month|day))?"), ("acre", r"acres?"), ("gallon", r"gallons?"),
          ("hour", r"hours?"))
_NUMBER_UNIT = r"(\d[\d,]*(?:\.\d+)?)\s*-?\s*"
_HAS = re.compile(r"(?:we|i) (?:already )?(?:have|own|use|got) [a-z0-9' ,-]{2,40}", re.I)
_OFF_GRID_COST = re.compile(r"\b(?:cost|price|run)\b.*\boff(?: the)?[- ]grid\b|\boff(?: the)?[- ]grid\b.*\bcost\b", re.I)
_OFF_GRID_PART = re.compile(r"\b(?:well|solar|panels|generator|wood ?stove|wood burner|kwh)\b", re.I)
# the kinds a thing is swapped within: animals, and the goods core/farm_prices prices
_ANIMALS = r"goats?|cows?|cattle|steers?|sheep|ewes?|pigs?|hogs?|horses?|chickens?|hens?|rabbits?|ducks?|turkeys?"


def _unit_swap(prev: str, x: str) -> Optional[str]:
    """Pure logic. A number with its unit in place of the question's own of that unit, the number only, his unit word
    kept ("20 inches" makes "a 16 inch log" "a 20 inch log"); with a qualifier ("20 inches long", "wide", "thick"),
    only the figure the question gives with it; never a guess between two of the same unit ("a 12 foot by 16 foot
    shed"). Kilowatt hours a month or a day ("we use 900 kWh a month") are added to the off-grid cost question when
    it had none, and peak sun hours to a solar question ("what about 5 sun hours?"). None when the follow-up is more than a number and unit, or the question has no one place for it."""
    for kind, unit in _UNITS:
        said = re.search(_NUMBER_UNIT + unit, x, re.I)
        if not said:
            continue
        rest = (x[:said.start()] + x[said.end():]).strip(" ,?.!")
        if rest and not re.fullmatch(r"(?:(?:if )?(?:we|i) (?:use|used|had|have)|a|an|it'?s|it is)?\s*(?:long|wide|"
                                     r"across|in diameter|thick|high|tall|deep)?", rest, re.I):
            return None  # more than a number and its unit ("20 inches of rain last week"): the model's
        qualifier = re.search(r"\b(long|wide|across|in diameter|thick|high|tall|deep)\b", rest, re.I)
        own = list(re.finditer(_NUMBER_UNIT + unit, prev, re.I))
        if qualifier:  # "20 inches long": only a figure the question gives as long
            own = [m for m in own if re.match(rf"\s*{qualifier.group(1)}\b", prev[m.end():], re.I)]
        if len(own) == 1:  # never a guess between two figures of the same unit ("a 12 foot by 16 foot shed")
            found = own[0]
            return prev[:found.start(1)] + said.group(1) + prev[found.end(1):]  # his unit word kept: "a 20 inch log"
        if own:
            return None
        if kind == "kwh" and re.search(r"\b(?:a|per|/)\s*(?:month|day)\b", said.group(0), re.I) \
                and _OFF_GRID_COST.search(prev):
            return prev.rstrip(" ?.!") + f", we use {said.group(0)}?"
        if kind == "sun" and _SOLAR_SIZING.search(prev):  # "what about 5 sun hours?" after sizing solar
            other = _OTHER_SUN.search(prev)  # "with 4 hours of sun", "4 PSH": that figure replaced, never two
            if other:
                return prev[:other.start(1)] + said.group(1) + prev[other.end(1):]
            return prev.rstrip(" ?.!") + f" at {said.group(1)} peak sun hours?"
        return None
    return None


_FIGURE_UNIT = re.compile(r"\s*(?:square[- ]f(?:ee|oo)t|sq\.? ?ft|sqft|kw\b|kilowatts?|"
                          # a count of a thing his sums count (2026-12-02: "what about 24?" after 12 candles)
                          # (never animals: those are `_kind_swap`'s, which leaves "2 goats and a horse" unclear)
                          r"(?:\w+\s+)?(?:candles|jars|tins|trays|hives|bales|beds|panels)\b|"
                          # a run, a trip, fuel or land in its own unit (a whole-turn sweep, 2026-12-03: "what about
                          # 300?" after "how many fence posts for 200 feet?")
                          r"(?:feet|foot|ft\b|miles?\b|mi\b|gallons?|gal\b|acres?|hours?\b|lb\b|pounds?))", re.I)


def _swap_choice(prev: str, x: str) -> Optional[str]:
    """Pure logic. A follow-up's own thing in place of the question's chosen ones: "what about rabbits?" after
    "should I get goats or pigs?" asks about rabbits; "what about a log splitter?" after "should I buy a tractor?"
    the splitter; "what about a pound of potatoes?" after "how many calories in a dozen eggs?" the potatoes, only an
    amount of a food after a food's question, never "tomorrow", a person or "cooked" (a follow-up sweep, 2026-12-02,
    and its review). None otherwise."""
    thing = re.sub(r"^(?:the|my|our)\s+", "", x.strip(" ?.!"), flags=re.I)
    if not thing or len(thing.split()) > 5:
        return None
    lead = re.match(r"^\s*(?:hey mia,? )?(should (?:i|we) (?:get|raise|keep|buy|start|rent)(?: or (?:buy|rent))?)\b",
                    prev, re.I)
    if lead and re.search(rf"\b(?:{_ANIMALS})\b", prev, re.I) and re.fullmatch(rf"(?:(?:some|a|an) )?(?:meat |dairy )?"
                                                                             rf"(?:{_ANIMALS})", thing, re.I):
        return f"{lead.group(1)} {thing}?"
    if lead:
        from core.buy_or_rent import tool_in

        if tool_in(prev) and tool_in(thing):  # "a log splitter": "log" here is the tool, never the verb
            return f"{lead.group(1)} {thing if re.match(r'(?:a|an|the)\b', thing, re.I) else 'a ' + thing}?"
    if _NOT_A_THING.search(thing):
        return None
    nutrition = re.match(r"^(.*\b(?:calories|kcal|protein|carbs?|fat|nutrition|macros)\b[^?]*?\bin )", prev, re.I)
    if nutrition:
        from core.nutrition_said import parse

        # only a food's question (never "how much protein should I eat in a day?"), and only an amount of a food in
        # its place ("a pound of potatoes"), never "tomorrow", a person or "cooked" (the review, 2026-12-02)
        if parse(prev) is None or not re.match(r"(?:a|an|one|half|some|\d+(?:\.\d+)?)\s+\S", thing, re.I) \
                or re.search(r"\b(?:today|tomorrow|tonight|yesterday|week|day|lunch|dinner|breakfast)\b", thing, re.I):
            return None
        whole = f"{nutrition.group(1)}{thing}?"
        return whole if parse(whole) else None
    return None


def _bare_figure(prev: str, x: str) -> Optional[str]:
    """Pure logic. A bare number ("what about 2500?") for the question's one number when that number is a house's
    square feet or a system's kilowatts ("a 1500 square foot house", "5 kw"); None when the question has any other
    number, or the follow-up is more than a number."""
    bare = re.fullmatch(r"(\d[\d,]*(?:\.\d+)?)", x.strip(" ?.!"))
    numbers = list(re.finditer(r"\d[\d,]*(?:\.\d+)?", prev))
    if not bare or len(numbers) != 1 or not _FIGURE_UNIT.match(prev[numbers[0].end():]):
        return None
    return prev[:numbers[0].start()] + bare.group(1) + prev[numbers[0].end():]


_SPAN = r"(?:a|an|one|two|three|four|five|six|\d{1,3})\s+(?:days?|weeks?|months?|years?)"


def _span_swap(prev: str, x: str) -> Optional[str]:
    """Pure logic. A length of time for the question's one length of time ("a month" for "2 weeks", after "how much
    water should I store for 2 weeks?"); None when the follow-up isn't one, the question has none or two, or nothing
    would change. Never a period of his records ("this month" is `only_period`'s), and never a rate ("a dozen eggs a
    day"): a length said with "a" counts only after "for", "over", "in" or "through"; never one after "every", an age
    ("a 6 month old pig") or a thing's size ("my 2 week vacation", the review), though one before "for", "of" or
    the like stays a length ("1 week for 4 people", the second review)."""
    said = re.fullmatch(rf"(?:for |over |about )?({_SPAN})", x.strip(" ?.!"), re.I)
    own = [m for m in re.finditer(rf"\b{_SPAN}\b", prev, re.I)
           if (not re.match(r"an?\b", m.group(0), re.I)  # "a dozen eggs a day" is a rate, never a length (the suite)
               or re.search(r"\b(?:for|over|in|through|lasting)\s+$", prev[:m.start()], re.I))
           and not re.search(r"\bevery\s+$", prev[:m.start()], re.I)  # "paid every 2 weeks": how often (the review)
           and not re.match(r"[\s-]*old\b", prev[m.end():], re.I)  # "a 6 month old pig": an age
           and not re.match(r"(?:\d+|two|three|four|five|six)\s+(?:day|week|month|year)\s+(?!(?:for|of|in|to|and|or|"
                            r"with|on|at|from|before|after|by|per)\b)[a-z]", m.group(0) + prev[m.end():m.end() + 9],
                            re.I)]  # "my 2 week vacation": a thing's size; "1 week for 4 people" stays a length
    if not said or len(own) != 1:
        return None
    out = prev[:own[0].start()] + said.group(1) + prev[own[0].end():]
    return out if out.lower() != prev.lower() else None


_APPLIANCES = (r"(?:chest |upright |mini )?(?:fridge|refrigerator|freezer)|well pump|sump pump|cpap|incubator|heat lamp|"
               r"(?:electric )?fence charger|dehumidifier|space heater|window air conditioner|tv|laptop")


def _appliance_swap(prev: str, x: str) -> Optional[str]:
    """Pure logic. An appliance for the question's one appliance ("a freezer" for "a fridge", after "how many solar
    panels do I need for a fridge?"), its article kept as said; None otherwise."""
    said = re.fullmatch(rf"(?:a |an |the |my )?({_APPLIANCES})", x.strip(" ?.!"), re.I)
    own = list(re.finditer(rf"\b({_APPLIANCES})\b", prev, re.I))
    if not said or len(own) != 1:
        return None
    out = prev[:own[0].start()] + said.group(1) + prev[own[0].end():]
    return out if out.lower() != prev.lower() else None


def _cord_swap(prev: str, x: str) -> Optional[str]:
    """Pure logic. A cord said for the question's one cord ("a face cord" for "a cord of wood", "3 cords" for "a
    cord"); None otherwise."""
    said = re.fullmatch(r"(?:a|an|one|\d+(?:\.\d+)?)\s+(?:full |face )?cords?", x.strip(" ?.!"), re.I)
    own = list(re.finditer(r"\b(?:a|an|one|\d+(?:\.\d+)?)\s+(?:full |face )?cords?\b", prev, re.I))
    if not said or len(own) != 1:
        return None
    out = prev[:own[0].start()] + said.group(0) + prev[own[0].end():]
    return out if out.lower() != prev.lower() else None


def _kind_swap(prev: str, x: str) -> Optional[str]:
    """Pure logic. A thing in place of the question's own thing of the same kind: an animal for its one animal ("a
    cow" for "a goat", its article dropped after "my" or a kind like "dairy"), or a counted one for the same animal ("4 goats" for "2 goats"
    beside a horse); a bare count for its one animal ("2" makes "a steer" "2 steers"), or for a bed in a mulch or
    compost question ("3 of them" makes "a 4x8 bed" "3 beds of 4x8"); a crop for its one crop, as
    one or many as the question had it ("peppers" makes "tomato plants" "pepper plants"); a farm good for its good in
    a price question only ("jam" for "a jar of honey"); None when the follow-up names no such thing, the question has
    none or two, or nothing would change."""
    from core.farm_prices import GOODS

    thing = re.sub(r"^(?:the|my|our)\s+", "", x.strip(" ?.!"), flags=re.I)
    if len(thing.split()) > 3 or _NOT_A_THING.search(thing):
        return None
    out = None
    bare = re.fullmatch(r"(\d{1,4}|two|three|four|five|six|seven|eight|nine|ten)(?: of (?:them|those))?", thing, re.I)
    if bare:  # "what about 2?" after "how much does it cost to raise a steer?": the one animal, counted
        bed = re.search(r"\b(?:a|an|one) (\d+(?:\.\d+)?\s*(?:x|by)\s*\d+(?:\.\d+)?)\s*(?:ft |foot |')?\s*((?:raised )?"
                        r"(?:garden )?bed)\b", prev, re.I)
        if bed and re.search(r"\b(?:compost|straw|mulch|wood ?chips|leaves|soil|water)\b", prev, re.I):
            # "3 of them" after "how much straw for a 4x8 bed?" (a sweep, 2026-12-01): that many beds of that size
            return prev[:bed.start()] + f"{bare.group(1)} {bed.group(2)}s of {bed.group(1)}" + prev[bed.end():]
        if not _SIZED_BY_ANIMALS.search(prev) or _NOT_SIZED.search(prev):
            return None  # "chicken feed", "the feed left for the chickens": the animal is in passing, never counted
        found = list(re.finditer(rf"\b(?:(?:a|an|one|\d+|two|three|four|five|six) )?({_ANIMALS})\b", prev, re.I))
        if len(found) != 1:
            return None
        noun = found[0].group(1)
        many = noun if re.search(r"(?:s|sheep|cattle)$", noun, re.I) else noun + "s"
        out = prev[:found[0].start()] + f"{bare.group(1)} {many}" + prev[found[0].end():]
        return out if out.strip().lower() != prev.strip().lower() else None
    crop = _CROP.fullmatch(thing)
    if crop:  # "and peppers?" after "how many tomato plants do I need for 4 people?": its one crop swapped
        found = list(_CROP.finditer(prev))
        if len(found) == 1 and _CROP_ITSELF.match(prev[found[0].end():]):  # never "corn feed", "tomato cages"
            one = found[0]
            said = _crop_one(thing) if re.match(r"\s+(?:plants?|seeds?|starts?|seedlings?)\b", prev[one.end():], re.I) else thing
            out = prev[:one.start()] + said + prev[one.end():]
        return out if out and out.strip().lower() != prev.strip().lower() else None
    animal = rf"(?:(?:a|an|one|\d+|two|three|four|five|six) )?(?:{_ANIMALS})"
    if re.fullmatch(animal, thing, re.I):
        found = list(re.finditer(rf"\b{animal}\b", prev, re.I))
        counted = re.match(r"(?:\d+|one|two|three|four|five|six)\b", thing, re.I)
        same = [m for m in found if _stem(m.group(0).split()[-1]) == _stem(thing.split()[-1])]
        if same and counted:  # "4 goats" for "2 goats" in "2 goats and a horse"; "a horse" there is unclear
            out = prev[:same[0].start()] + thing + prev[same[0].end():]
        elif len(found) == 1 and not same:  # "a cow" for the question's one animal
            start = found[0].start()
            if re.search(r"\b(?:my|our|the|his|her)\s+$", prev[:start], re.I) or \
                    re.search(r"\b(?:dairy|milk|milking|meat|beef|family|laying|pet|breeding)\s+$", prev[:start], re.I):
                thing = re.sub(r"^(?:a|an|one)\s+", "", thing, flags=re.I)  # "my a cow", "a dairy a cow" never
            out = prev[:start] + thing + prev[found[0].end():]
    else:
        goods = "|".join(pattern for pattern, _units, _note in GOODS.values())
        if re.fullmatch(rf"(?:(?:a|an) )?(?:{goods})", thing, re.I) \
                and re.search(r"\b(?:worth|sells? for|selling for|go for|goes for|charge|price|going rate)\b", prev, re.I):
            found = list(re.finditer(rf"\b(?:(?:a|an) )?(?:(?:jar|pound|pint|quart|bar|loaf|dozen) of )?(?:{goods})\b",
                                     prev, re.I))  # only in a price question: the goods farm_prices answers
            if found:
                last = found[-1]
                out = prev[:last.start()] + thing + prev[last.end():]
    return out if out and out.strip().lower() != prev.strip().lower() else None  # the same question is no follow-up


# the garden's crops, by the words people say for them (core/garden_plans.CROPS and garlic)
_CROP = re.compile(r"\b(?:tomato(?:es)?|peppers?|eggplants?|okra|melons?|watermelons?|cucumbers?|zucchinis?|"
                   r"(?:winter )?squash(?:es)?|pumpkins?|(?:bush |pole |green )?beans?|(?:sweet )?corn|"
                   r"sweet potato(?:es)?|lettuce|spinach|(?:swiss )?chard|kale|broccoli|cabbages?|cauliflower|peas?|"
                   r"carrots?|beets?|radish(?:es)?|turnips?|onions?|leeks?|potato(?:es)?|cilantro|parsley|dill|"
                   r"garlic|basil)\b", re.I)


def _crop_one(crop: str) -> str:
    """Pure logic. A crop said as one ("peppers" pepper, "tomatoes" tomato, "radishes" radish), for "pepper plants"."""
    word = crop.strip()
    if re.search(r"(?:tomato|potato)es$", word, re.I) or re.search(r"(?:sh|ch)es$", word, re.I):
        return word[:-2]
    return word[:-1] if re.search(r"[^s]s$", word, re.I) else word


# the questions a bare count sizes ("what about 2?" after a steer's cost, a goat's milk, a cow's water or land, the hay)
_SIZED_BY_ANIMALS = re.compile(r"\b(?:cost (?:me |us )?to raise|raise|milk|wool|water|drink|acres?|land|pasture|hay)\b",
                               re.I)
_NOT_SIZED = re.compile(r"\b(?:spen[dt]|left|have|lay|laid|cold|hot|kid|pregnant|old|weigh|feed|sick|eat)\b", re.I)
# what may follow a crop for it to be the crop itself: "tomato plants", "peppers?", "beans for 4 people"
_CROP_ITSELF = re.compile(r"\s*(?:$|[?.!,]|(?:plants?|seeds?|starts?|seedlings?|for|in|to|this|next|do|does|should|"
                          r"from|and|or|are|is|need|after|before|ready|grow|come|take)\b)", re.I)
_SOLAR_SIZING = re.compile(r"\bhow (?:much|many|big)\b(?!.*\b(?:pay|paid|cost|make|enough|spen[dt])\b).*\b(?:solar|"
                           r"panels?)\b", re.I)
_OTHER_SUN = re.compile(r"\b(\d+(?:\.\d+)?)\s*(?:hours? of (?:full |direct )?sun(?:light|shine)?|peak hours|psh)\b",
                        re.I)
