"""
core.assistant_maker_extras
=============================

The maker extras' assistant tools (docs/future/MAKER_BUSINESS_OS_PLAN.md section 6), by voice as on the Maker Desk
(DEC-0125): cure and dry timers, customer requests, true profit and break-even, "where we'll be", debrief lessons,
wood lineage, experiments, the trend radar, classes, consignment, the brand check and the hours guard.

How: each read tool answers from its module's `say` (facts assembled in code; the model only phrases them). A change
that only touches his own records and is plain in his words (a request someone made, hours he worked, his weekly
target, a sign-up he read out, a cure or drying timer, a class, a debrief, a tree, an experiment: `_spoken`, read by
core/maker_spoken) runs through the screen's action kind (`core.assistant_correction_actions._run`: propose then
approve, undoable); consignment and the brand kit are cards for his yes, as on the screen. Registered
with `register_maker_extras_tools(registry)` beside the other business tools.
"""

from __future__ import annotations

import re

from core.assistant_actions import AssistantAction, AssistantActionRegistry
from core.logger import get_logger

log = get_logger(__name__)


def _said(arguments: dict, name: str = "question") -> str:
    """The person's words from the tool's arguments."""
    return str(arguments.get(name) or "")


def _reader(module: str):
    """A tool handler answering with `core.<module>.say(context, words)`."""
    def handler(context, arguments: dict) -> str:
        """Answers from the module's say()."""
        import importlib

        return importlib.import_module(f"core.{module}").say(context, _said(arguments))
    handler.__doc__ = f"Answers from core/{module}.py's say()."
    return handler


def _log_request(context, arguments: dict) -> str:
    """Tool log_request: "someone asked for a dragon staff" logged as an ask (records only, undoable)."""
    from core.assistant_correction_actions import _run

    words = _said(arguments, "words")
    return _run(context, "request.add", {"thing": words, "who": str(arguments.get("who") or "")})


def _log_hours(context, arguments: dict) -> str:
    """Tool log_business_hours: hours he worked on the business, from his words ("3 hours packing"; the model's
    `words` or a code route's `question`, sweep 341)."""
    from core.assistant_correction_actions import _run

    words = _said(arguments, "words") or _said(arguments)
    found = re.search(r"(\d+(?:\.\d+)?)\s*(?:hours?|hrs?)", words, re.I)
    if not found:
        return "How many hours?"
    what = re.sub(r".*?(?:hours?|hrs?)\s*(?:of|on|doing)?\s*", "", words, count=1, flags=re.I).strip(" .")
    return _run(context, "balance.log", {"hours": found.group(1), "what": what})


def _hours_target(context, arguments: dict) -> str:
    """Tool set_business_hours_target: his weekly hours target from his words ("25 hours a week")."""
    from core.assistant_correction_actions import _run

    found = re.search(r"(\d+(?:\.\d+)?)", _said(arguments, "words"))
    if not found:
        return "How many hours a week?"
    return _run(context, "balance.target", {"hours": found.group(1)})


def _add_signup(context, arguments: dict) -> str:
    """Tool add_signup: someone he read out for the booth list (an email or phone in his words, and a name), as a card
    held for his yes: it keeps a person's contact details and their consent."""
    from core.assistant_maker_actions import _card

    words = _said(arguments, "words")
    email = re.search(r"[^@\s,;]+@[^@\s,;]+\.[^@\s,;]+", words)
    phone = re.search(r"\+?\d[\d\s().-]{8,}\d", words)
    if not email and not phone:
        return "What's their email or phone number?"
    return _card(context, "signup.add", {"name": str(arguments.get("name") or ""),
                                        "email": email.group(0).rstrip(".") if email else "",
                                        "phone": phone.group(0) if phone else "",
                                        "where": str(arguments.get("where") or "")})


def _spoken(kind: str, reader, example: str, product: bool = False, ask_first: bool = False):
    """A tool that keeps one of the maker's records from his sentence (core/maker_spoken, a day test, H-0105): the
    sentence read in code into `kind`'s params (a product named found among his products, as said or in the singular), then run as the screen's
    press (records only, undoable) or, for `ask_first` kinds, put up as a card for his yes; how to say it when the
    sentence isn't one."""
    def handler(context, arguments: dict) -> str:
        """Reads his words into the action's params and runs or proposes it."""
        from core.assistant_correction_actions import _run

        words = _said(arguments, "words")
        params = reader(words)
        if not params:
            return f"Say it like \"{example}\"."
        if product:
            from core.assistant_maker_actions import _product_id

            named = params.pop("product")
            pid, ask = _product_id(context, named)
            for single in (named[:-1], named[:-2]) if named.lower().endswith("s") else ():  # "4 birdhouses", "boxes"
                if not ask:
                    break
                pid, again = _product_id(context, single)
                ask = again and ask
            if ask:
                return ask
            params["product_id"] = pid
        if ask_first:
            from core.assistant_maker_actions import _card

            return _card(context, kind, params)
        return _run(context, kind, params)
    handler.__doc__ = f"Keeps `{kind}` from his words (core/maker_spoken)."
    return handler


def register_maker_extras_tools(registry: AssistantActionRegistry) -> None:
    """Registers the maker extras' tools (domain business): cure_dry_status, customer_requests, channel_profit,
    where_we_will_be, event_lessons, wood_story, experiments_status, season_trends, classes_status,
    consignment_status, brand_check, business_hours (read), and log_request, log_business_hours,
    set_business_hours_target, add_signup, start_curing, start_drying, add_class, keep_debrief, log_wood and
    start_experiment (records only, read by core/maker_spoken), and leave_on_consignment and set_brand (cards). season_trends answers what to make for a season or a holiday, never crops (best_bets's), each description
    saying so."""
    s = {"type": "string"}
    words = {"question": {**s, "description": "the person's words"}}

    def tool(name, description, properties, handler, phrases, prompt_arg="question"):
        """One maker-extras tool."""
        registry.register(AssistantAction(
            name=name, domain="business", description=description,
            parameters={"type": "object", "properties": properties, "required": []},
            handler=handler, trigger_phrases=phrases, prompt_arg=prompt_arg))

    tool("cure_dry_status", "What's curing (oil and wax finishes) and drying (green wood, staves, bow blanks), and "
         "when each is ready.", words, _reader("cure_dry"),
         ("curing", "drying", "is it dry", "ready to sell", "bow blank", "stave dry", "finish cured", "cure time"))
    tool("customer_requests", "What customers have asked for that he doesn't have, counted; three asks make it worth "
         "making.", words, _reader("maker_requests"),
         ("people asked for", "customer requests", "what have people asked", "worth making", "requests log"))
    tool("channel_profit", "True profit by channel and by event after Etsy fees, card fees, booth fees, gas and "
         "materials; or an event's break-even from a booth fee and miles.", words, _reader("channel_profit"),
         ("profit by channel", "true profit", "after fees", "break even", "worth applying", "worth it at",
          "which channel makes", "which event made"))
    tool("where_we_will_be", "\"Where we'll be this month\" post text from his market days and accepted festivals, "
         "and his sign-up list's size.", words, _reader("maker_marketing"),
         ("where we'll be", "where will we be", "events this month post", "sign-up list", "my mailing list"))
    tool("event_lessons", "His debriefs and the lessons kept for a market or event place, for next time there.",
         words, _reader("event_debrief"),
         ("what did i learn at", "lessons from", "last time at", "my debrief", "how did the last market"))
    tool("wood_story", "Where a tree or log went: the pieces made from it, and its story card.", words,
         _reader("wood_lineage"), ("come from the", "pieces from the", "story card", "wood lineage", "that walnut",
                                   "that tree"))
    tool("experiments_status", "His small-batch experiments: sell-through so far and the verdict they point to.",
         words, _reader("maker_experiments"), ("experiment", "sell-through", "small batch", "test batch"))
    tool("season_trends", "What crafts and goods to make for a coming season or holiday (Christmas, the holidays, "
         "Halloween, Mother's Day...): the seasons that sell his kinds of goods, when to start making, and his own best "
         "months. Not crops or livestock (best_bets).", words, _reader("maker_trends"),
         ("what's trending", "make for the season", "make for halloween", "make for christmas", "seasonal",
          "trend radar", "for the holidays", "make for the holidays", "sell for the holidays"))
    tool("classes_status", "His classes ahead: seats filled, money, who hasn't paid, materials short.", words,
         _reader("maker_classes"), ("class filling", "my classes", "carving class", "workshop class", "how many signed up"))
    tool("consignment_status", "What's at each consignment shop and what they owe this month.", words,
         _reader("consignment"), ("consignment", "at the shop", "shops owe", "gallery owe", "on consignment"))
    tool("brand_check", "His brand kit, or a post's text checked against it (length per platform, banned words).",
         words, _reader("brand_kit"), ("brand kit", "brand check", "check this post", "check my caption", "my brand"))
    tool("business_hours", "His business hours this week and last against his weekly target.", words,
         _reader("maker_balance"), ("hours this week", "hours did i put in", "how much am i working", "burnout",
                                    "working too much"))
    tool("log_request", "Log that someone asked for a thing he doesn't have (\"someone asked for a dragon staff\").",
         {"words": {**s, "description": "the person's words"}, "who": {**s, "description": "who asked, if said"}},
         _log_request, ("asked for a", "asked me for", "someone wanted a", "asking for a", "requested a"), "words")
    tool("log_business_hours", "Log hours he worked on the business (\"3 hours packing orders\").",
         {"words": {**s, "description": "the person's words"}}, _log_hours,
         ("hours packing", "hours on the business", "log my hours", "worked hours on", "hours posting"), "words")
    tool("set_business_hours_target", "His weekly target for business hours (\"keep it to 25 hours a week\").",
         {"words": {**s, "description": "the person's words"}}, _hours_target,
         ("hours a week target", "keep the business to", "my weekly target", "no more than"), "words")
    tool("add_signup", "Add someone to his booth sign-up list (an email or phone he reads out).",
         {"words": {**s, "description": "the person's words"}, "name": {**s, "description": "their name"},
          "where": {**s, "description": "where they signed up"}}, _add_signup,
         ("add to my list", "signed up at the booth", "to my mailing list", "add to the newsletter"), "words")
    # the records her answers say to keep by voice (a day test, H-0105: no tool did them); each read in code
    from core import maker_spoken as spoken

    said = {"words": {**s, "description": "the person's words, whole"}}
    tool("start_curing", "Start a cure timer on a finished piece (\"the walnut bowl cures for 30 days\").", said,
         _spoken("cure.start", spoken.cure_params, "the walnut bowl cures for 30 days"),
         ("cures for", "start curing", "needs to cure"), "words")
    tool("start_drying", "Start tracking green wood drying by weight (\"start drying an osage stave, 2400 grams\").",
         said, _spoken("dry.start", spoken.dry_params, "start drying an osage stave, 2400 grams"),
         ("start drying",), "words")
    tool("leave_on_consignment", "Pieces left at a shop on consignment, with the shop's cut (\"I left 4 walnut spoons "
         "at the gallery, they take 30%\"). A card for his yes.", said,
         _spoken("consign.place", spoken.consign_params, "I left 4 walnut spoons at the gallery, they take 30%",
                 product=True, ask_first=True), ("left at the gallery", "on consignment at", "dropped off at"), "words")
    tool("add_class", "Set up a class he teaches (\"add a spoon carving class on 2027-01-16, 6 seats, $65\").", said,
         _spoken("class.add", lambda w: spoken.class_params(w), "add a spoon carving class on 2027-01-16, 6 seats, $65"),
         ("add a class", "carving class on", "set up a class"), "words")
    tool("keep_debrief", "How the last market day went, in his words, kept with its numbers (\"the market went well, "
         "sold out of spoons\").", said,
         _spoken("debrief.add", spoken.debrief_params, "the market went well, sold out of spoons by noon"),
         ("the market went", "the fair went", "the show went"), "words")
    tool("log_wood", "Log a tree or log he cut, where it grew and when (\"log a walnut from the creek bank, cut in "
         "March\").", said, _spoken("wood.log", lambda w: spoken.wood_params(w),
                                    "log a walnut from the creek bank, cut in March"),
         ("from the creek", "log a walnut", "log a tree"), "words")
    tool("start_experiment", "Start a small-batch experiment on one of his products (\"start an experiment: 5 "
         "mushroom stakes for 30 days\").", said,
         _spoken("experiment.start", spoken.experiment_params, "start an experiment: 5 mushroom stakes for 30 days",
                 product=True), ("start an experiment", "small batch experiment"), "words")
    tool("set_brand", "Save his brand kit from his words: business name, colours, fonts, voice, words never used, "
         "logo, maker's mark. A card for his yes.", said,
         _spoken("brand.set", spoken.brand_params, "my business name is Walnut Hollow, our colours are green and "
                 "cream, never say cheap", ask_first=True), ("business name is", "our colours are", "never say"),
         "words")
