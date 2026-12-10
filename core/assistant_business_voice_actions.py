"""
core.assistant_business_voice_actions
=======================================

His business by voice (DEC-0125: every feature by voice and on screen), the Business page's quotes, orders and
customers: what quotes are still out, what orders are open, a customer's details, adding a customer, making a quote,
a quote accepted (it becomes an order), an order added from his words (add_order, a sweep 2026-12-03: a
product of his found by its whole name, `product_exactly`), and an order marked ready, delivered or cancelled. Before these, only a payment,
an invoice draft and "who owes me?" could be done by voice.

How: each change runs the Business page's own action kind (core/business_actions.py: customer.add, quote.add,
quote.accept, order.add, order.status) through `_run` (propose, then approve, as the screen does, with its checks, its sentence
and "undo that"); a record is found by the words said (`_one`: a customer by name, a quote or order by its title or
its customer's name: `_pick`, an exact one first, "the" and "'s" dropped); a due day may be a month and day
(`due_day`). Reading is plain code over the business book; money through `core.region.money`. Business is never a
child's (core/child_accounts.py).
"""

from __future__ import annotations

import re
from datetime import date
from typing import Optional

from core.assistant_actions import AssistantAction, AssistantActionRegistry
from core.assistant_correction_actions import _one, _run, day_of

OPEN_QUOTES = ("Draft", "Sent")
DONE_ORDERS = ("Delivered", "Cancelled")
# What he'd call these, so a business question reaches them on the phone (no embedding model). Not "customer"
# alone: "customer service was terrible" is small talk; customers are reached by name and by "new customer".
# Nor "quote" alone ("give me a quote to start the day"), nor "my orders" (online shopping).
WORDS = ("quotes", "commission", "commissions")


def _customers_this_month(context, arguments: dict) -> str:
    """Tool customers_this_month: this month's orders and customers (core/business_book.say_customers)."""
    from core.business_book import say_customers

    return say_customers(context)


def _book(context):
    """The business book, or None."""
    return getattr(context, "business", None)


def _names(book) -> dict:
    """Customer id to name."""
    return {c.customer_id: c.name for c in getattr(book, "customers", [])}


def _money(amount) -> str:
    """Money as he reads it."""
    from core.region import money

    return money(float(amount or 0), ",.2f")


FOLLOW_UP_DAYS = 7  # a sent quote this old with no answer is worth a call


def _age_note(q, today: date) -> str:
    """Pure logic. What a quote's dates say: expired or expiring soon (its good-until date), or, sent a week ago (by
    when it was sent, else made) with no answer, worth a follow-up."""
    try:
        until = date.fromisoformat(str(q.valid_until)[:10]) if q.valid_until else None
    except ValueError:
        until = None
    if until is not None and until < today:
        return f", expired {until:%b} {until.day}"
    if until is not None and (until - today).days <= 3:
        return f", good until {until:%b} {until.day}"
    try:
        sent = getattr(q, "sent_at", "") or q.created_at  # when it went out; an older quote by its making
        made = date.fromisoformat(str(sent)[:10]) if sent else None
    except ValueError:
        made = None
    if q.status == "Sent" and made is not None and (today - made).days >= FOLLOW_UP_DAYS:
        return f", {(today - made).days} days with no answer: worth a follow-up"
    return ""


def _action_list_quotes(context, arguments: dict) -> str:
    """Tool list_quotes: the quotes still out (draft or sent), each with its customer and price, and what its dates
    say (`_age_note`: expired, expiring soon, or a week sent with no answer); the ones to follow up named last."""
    from core.business_actions import quote_figures

    book = _book(context)
    if book is None:
        return "There's no business book here."
    names = _names(book)
    out = [q for q in book.quotes if q.status in OPEN_QUOTES]
    if not out:
        return "No quotes are out right now."
    today = date.today()
    lines, chase = [], []
    for q in out:
        price = quote_figures(context, q)["price"]
        who = f" for {names[q.customer_id]}" if q.customer_id in names else ""
        note = _age_note(q, today)
        lines.append(f"{q.title}{who}, {_money(price)} ({q.status.lower()}{note})")
        if "follow-up" in note:
            chase.append(q.title)
    said = f"{len(out)} quote{'s' if len(out) != 1 else ''} out: " + "; ".join(lines) + "."
    if chase:
        said += " Worth a call: " + ", ".join(chase) + "."
    return said


def _action_list_orders(context, arguments: dict) -> str:
    """Tool list_orders: the open orders (not delivered or cancelled), soonest due first, with customer, price and
    status; with `customer` ("when is Mike's order due?", a sweep, 2026-12-03), only that customer's, said by name
    when none is open."""
    book = _book(context)
    if book is None:
        return "There's no business book here."
    names = _names(book)
    open_ = sorted((o for o in book.orders if o.status not in DONE_ORDERS), key=lambda o: (o.due_date or "9999", o.title))
    who = [w for w in str((arguments or {}).get("customer") or "").lower().split() if len(w) > 1]
    if who:
        open_ = [o for o in open_ if all(w in names.get(o.customer_id, "").lower().split() for w in who)]
        if not open_:
            return f"No open order for {' '.join(who).title()} right now."
    if not open_:
        return "No open orders right now."
    lines = [f"{o.title}" + (f" for {names[o.customer_id]}" if o.customer_id in names else "")
             + f", {_money(o.price)}, {o.status.lower()}" + (f", due {o.due_date}" if o.due_date else "") for o in open_]
    return f"{len(open_)} open order{'s' if len(open_) != 1 else ''}: " + "; ".join(lines) + "."


def _action_customer_details(context, arguments: dict) -> str:
    """Tool get_customer_details: one customer's phone, email and notes, found by name."""
    book = _book(context)
    if book is None:
        return "There's no business book here."
    who = _one(list(book.customers), _plain_words(arguments.get("customer")), lambda c: c.name, "customer")
    if isinstance(who, str):
        return who
    parts = [f"phone {who.phone}" if who.phone else "", f"email {who.email}" if who.email else "",
             f"notes: {who.notes}" if who.notes else ""]
    shown = "; ".join(p for p in parts if p)
    return f"{who.name}: {shown}." if shown else f"I have {who.name} as a customer, with no phone or email yet."


_COUNTS = {"a": 1, "an": 1, "one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "six": 6, "seven": 7, "eight": 8,
           "nine": 9, "ten": 10, "eleven": 11, "twelve": 12, "fifteen": 15, "twenty": 20, "a dozen": 12, "dozen": 12,
           "a couple": 2, "a couple of": 2}


def product_exactly(context, words: str):
    """His one product whose whole name his words say (each of its name's words, a plural's s aside), or None: never
    a product sharing one word ("a serving board" is never the Cutting board's price: the review); of two whole
    matches, the one with the most words ("walnut cutting board" is the Walnut Cutting Board's, the next review)."""
    import re

    products = getattr(context, "products", None)
    if products is None:
        return None
    said = set(w.rstrip("s") for w in re.findall(r"[a-z]+", str(words or "").lower()))
    whole = [p for p in products.all_products() if p.name and re.findall(r"[a-z]+", p.name.lower())
             and all(w.rstrip("s") in said for w in re.findall(r"[a-z]+", p.name.lower()))]
    most = max((len(re.findall(r"[a-z]+", p.name.lower())) for p in whole), default=0)
    whole = [p for p in whole if len(re.findall(r"[a-z]+", p.name.lower())) == most]
    return whole[0] if len(whole) == 1 else None


def _action_add_order(context, arguments: dict) -> str:
    """Tool add_order: a customer's order (order.add, undoable) from what he said: what and how many, for a customer
    of his (by name: never a new customer made up; asked to add them first), the agreed price (the whole order's said,
    or `each` times how many, else his product's price by its whole name times how many: `product_exactly`; else
    asked for, never guessed) and the day it's due (a weekday, "tomorrow" or a date: `day_of`; "next Friday" is asked,
    it reads two ways). A whole-turn sweep, 2026-12-03: "add an order for 2 birdhouses for Mike" went to the model, which
    had no tool to keep it."""
    book = _book(context)
    if book is None:
        return "There's no business book here."
    what = " ".join(str(arguments.get("what") or "").split()).strip(" .")
    if not what:
        return "What's the order for?"
    said_count = str(arguments.get("quantity") or "1").strip().lower()
    try:
        quantity = int(float(said_count)) if said_count.replace(".", "", 1).isdigit() else _COUNTS.get(said_count, 0)
    except ValueError:
        quantity = 0
    if not 1 <= quantity <= 999:
        return "How many?"
    name = _plain_words(arguments.get("customer"))
    if not name:
        return "Who's the order for?"
    customers = [c for c in book.customers if name.split() and all(w in c.name.lower().split() for w in name.split())]
    if len(customers) != 1:
        return (f"Which {name.title()}? I have " + ", ".join(c.name for c in customers) + "." if customers else
                f"I don't have {name.title()} as a customer yet: say \"add a customer named {name.title()}\" first, "
                "then the order.")
    price = arguments.get("price")
    try:
        price = float(str(price).replace(",", "").replace("$", "")) if price not in (None, "") else None
    except ValueError:
        price = None
    each_said = str(arguments.get("each") or "").replace(",", "").replace("$", "").strip()
    if price is None and each_said:
        try:
            price = float(each_said) * quantity  # "3 birdhouses at $25" is $75 (the review)
        except ValueError:
            price = None
    if price is None:
        product = product_exactly(context, what)
        each = float(getattr(product, "base_price", 0) or 0) if product is not None else 0.0
        if not each:
            return f"What's the agreed price for {what}? Say it with the order (\"... for {_money(80)}\")."
        price = each * quantity
    params = {"title": (f"{quantity} {what}" if quantity > 1 else what)[:1].upper() + (f"{quantity} {what}" if
              quantity > 1 else what)[1:], "customer_id": customers[0].customer_id, "quantity": quantity,
              "price": round(price, 2)}
    due = str(arguments.get("due") or "").strip()
    if due.lower().startswith("next "):
        return f"This coming {due[5:].strip().title()} or the one after? Say the date, and I'll keep the order."
    if due:
        day = day_of(due)
        if day is None:
            return "When is it due? A day (\"Friday\", \"tomorrow\") or a date."
        params["due_date"] = day
    return _run(context, "order.add", params)


def _action_add_customer(context, arguments: dict) -> str:
    """Tool add_customer: a new customer (customer.add), with a phone, email or notes if said."""
    params = {k: str(arguments.get(k) or "").strip() for k in ("name", "phone", "email", "notes")}
    if not params["name"]:
        return "What's the customer's name?"
    return _run(context, "customer.add", {k: v for k, v in params.items() if v})


def _action_make_quote(context, arguments: dict) -> str:
    """Tool make_quote: a new quote (quote.add): what it's for, for a customer he already has (by name, "the" and
    "'s" dropped), how many, and a price if he set one (else the Business page's suggested price, from a recipe,
    applies)."""
    book = _book(context)
    if book is None:
        return "There's no business book here."
    title = str(arguments.get("title") or "").strip()
    if not title:
        return "What's the quote for?"
    params = {"title": title}
    said = str(arguments.get("customer") or "").strip()
    if said:
        who = _one(list(book.customers), _plain_words(said), lambda c: c.name, "customer")
        if isinstance(who, str):
            return who + " Say \"add a customer named ...\" first, or make the quote without one."
        params["customer_id"] = who.customer_id
    for key in ("quantity", "price"):
        if arguments.get(key) not in (None, ""):
            params[key] = arguments[key]
    return _run(context, "quote.add", params)


def _plain_words(said: str) -> str:
    """Pure logic. What he said without a leading "the/my/a/that" or a trailing "'s" ("dana's" is Dana)."""
    said = " ".join(str(said or "").lower().split())
    said = re.sub(r"^(the|my|a|an|that|this)\s+", "", said)
    return re.sub(r"(?:'s|’s|s')$", "", said)


def _pick(items, said: str, title, customer, what: str):
    """One record by what he said: an exact title or customer name wins (so "bench" isn't "Bench Seat"), then the
    words in either; else a question as a str."""
    said = _plain_words(said)
    exact = [i for i in items if said in (title(i).lower(), customer(i).lower())]
    if len(exact) == 1:
        return exact[0]
    return _one(exact or items, said, lambda i: f"{title(i)} {customer(i)}".strip(), what)


def _quote_named(book, said: str):
    """An open quote by its title or its customer's name (`_pick`: an exact one first), or a question as a str."""
    names = _names(book)
    return _pick([q for q in book.quotes if q.status in OPEN_QUOTES], said, lambda q: q.title,
                 lambda q: names.get(q.customer_id, ""), "quote")


_MONTHS = {m: i for i, m in enumerate(("jan", "feb", "mar", "apr", "may", "jun", "jul", "aug", "sep", "oct", "nov",
                                         "dec"), start=1)}


def due_day(said: str, today: Optional[date] = None) -> Optional[str]:
    """Pure logic. A due day as an ISO date: what `day_of` reads (today, tomorrow, a weekday, an ISO date), or a month
    and day ("December 5", "dec 5th", "12/5"), the next one coming; None when it isn't a day."""
    today = today or date.today()
    found = day_of(said, today)
    if found:
        return found
    text = " ".join(str(said or "").lower().replace(",", " ").split()).removeprefix("on ")
    m = re.fullmatch(r"([a-z]{3})[a-z]*\.? (\d{1,2})(?:st|nd|rd|th)?", text)
    n = re.fullmatch(r"(\d{1,2})/(\d{1,2})", text)
    month, day = (_MONTHS.get(m.group(1)), int(m.group(2))) if m else (int(n.group(1)), int(n.group(2))) if n else (0, 0)
    if not month:
        return None
    for year in (today.year, today.year + 1):
        try:
            when = date(year, month, day)
        except ValueError:
            return None
        if when >= today:
            return when.isoformat()
    return None


def _action_follow_up_quote(context, arguments: dict) -> str:
    """Tool follow_up_quote: a follow-up email drafted for a sent quote (quote.followup, core/quote_followups.py): he
    presses Send."""
    book = _book(context)
    if book is None:
        return "There's no business book here."
    quote = _quote_named(book, str(arguments.get("quote") or ""))
    if isinstance(quote, str):
        return quote
    return _run(context, "quote.followup", {"quote_id": quote.quote_id})


def _action_ask_for_review(context, arguments: dict) -> str:
    """Tool ask_for_review: a review request drafted for a delivered order (order.review_request,
    core/customer_care.py), by its title or its customer's name; he presses Send."""
    book = _book(context)
    if book is None:
        return "There's no business book here."
    said = str(arguments.get("order") or "").lower()
    names = _names(book)
    found = [o for o in book.orders if o.status == "Delivered" and said and (
        said in o.title.lower() or said in names.get(o.customer_id, "").lower())]
    if not found:
        return f"I don't see a delivered order for {arguments.get('order') or 'that'}."
    return _run(context, "order.review_request", {"order_id": sorted(found, key=lambda o: o.created_at or "")[-1]
                                                  .order_id})


def _action_write_to_quiet(context, arguments: dict) -> str:
    """Tool write_to_quiet_customers: a note drafted to each regular gone quiet (customer.winback,
    core/customer_care.quiet); he presses Send on each."""
    from datetime import date

    from core import customer_care

    quiet = customer_care.quiet(context, date.today())
    if not quiet:
        return "No regular has gone quiet (two orders or more, none in half a year), or each was written to already."
    return " ".join(_run(context, "customer.winback", {"customer_id": c.customer_id}) for c in quiet[:5])


def _action_accept_quote(context, arguments: dict) -> str:
    """Tool accept_quote: a quote accepted (quote.accept): it becomes an order, due when he says (`due_day`: a
    weekday, "tomorrow", "December 5", "12/5"); a day it can't read is asked again."""
    book = _book(context)
    if book is None:
        return "There's no business book here."
    quote = _quote_named(book, str(arguments.get("quote") or ""))
    if isinstance(quote, str):
        return quote
    due = due_day(str(arguments.get("due") or "")) if arguments.get("due") else ""
    if arguments.get("due") and not due:
        return "When is it due? A day like \"friday\" or a date."
    return _run(context, "quote.accept", {"quote_id": quote.quote_id, "due_date": due or ""})


def _action_order_status(context, arguments: dict) -> str:
    """Tool order_status: an order marked ready, delivered or cancelled (order.status), read from the first word
    said ("ready for pickup" is Ready, "picked up" Delivered); delivered says what's still to be paid."""
    book = _book(context)
    if book is None:
        return "There's no business book here."
    first = (str(arguments.get("status") or "").strip().lower().split() or [""])[0]
    status = {"ready": "Ready", "delivered": "Delivered", "done": "Delivered", "finished": "Delivered",
              "picked": "Delivered", "cancelled": "Cancelled", "canceled": "Cancelled"}.get(first, "")
    if status not in ("Ready", "Delivered", "Cancelled"):
        return "Ready, delivered or cancelled?"
    names = _names(book)
    order = _pick([o for o in book.orders if o.status not in DONE_ORDERS], str(arguments.get("order") or ""),
                  lambda o: o.title, lambda o: names.get(o.customer_id, ""), "order")
    if isinstance(order, str):
        return order
    return _run(context, "order.status", {"order_id": order.order_id, "status": status})


def _hourly(context, arguments: dict) -> str:
    """Tool earnings_per_hour: what his finished jobs really made an hour (core/hourly_earnings.say), the person's
    words passed so a day-job pay question is told it's the workshop's."""
    from core import hourly_earnings

    return hourly_earnings.say(context, str(arguments.get("question") or ""))


def _prices_check(context, arguments: dict) -> str:
    """Tool check_my_prices: products selling under their materials and time at his rate (core/product_pricing)."""
    from core import product_pricing

    return product_pricing.say(context)


def _business_morning(context, arguments: dict) -> str:
    """Tool business_morning: what came in yesterday and what's waiting on him (core/business_morning), by his own
    clock's day (core/clock)."""
    from core import business_morning, clock

    return business_morning.say(context, clock.today(context))


def _posts_ready(context, arguments: dict) -> str:
    """Tool posts_ready: the posts waiting for him to share (core/post_queue.py); with `skip` or `posted` naming one,
    that one marked (post.skip, post.done)."""
    from core import post_queue

    words = str(arguments.get("skip") or arguments.get("posted") or "").lower().strip()
    if not words:
        return post_queue.say(context)
    said = [w for w in words.replace("'s", "").split() if w not in ("the", "my", "a", "post", "about", "one", "that")]
    found = [p for p in post_queue.queue(context) if said and all(w in p["name"].lower().split() for w in said)]
    if not found:
        return f"No post about {words} is waiting."
    return _run(context, "post.skip" if arguments.get("skip") else "post.done", {"source": found[0]["source"]})


def _ready_to_buy(context, arguments: dict) -> str:
    """Tool ready_to_buy: repeat customers due for another order, each scored with why and the next offer
    (core/ready_to_buy.py)."""
    from core import ready_to_buy

    return ready_to_buy.say(context)


def _business_cash(context, arguments: dict) -> str:
    """Tool business_cash: the business's money watched (core/business_cash.py): odd charges, payments late, the
    month's pace."""
    from core import business_cash

    return business_cash.say(context)


def _best_customers(context, arguments: dict) -> str:
    """Tool best_customers: his customers by what they've paid, and the regulars gone quiet (core/best_customers)."""
    from core import best_customers

    return best_customers.say(context)


def _sales_insights(context, arguments: dict) -> str:
    """Tool sales_insights: what sells best, where and when over the last year, and ideas from it
    (core/sales_insights.py)."""
    from core import sales_insights

    return sales_insights.say(context, str(arguments.get("question") or ""))


def register_business_voice_actions(registry: AssistantActionRegistry) -> None:
    """Registers customers_this_month (core/business_book.say_customers), check_my_prices (products selling under
    their materials and time at his rate,
    core/product_pricing.py), business_morning (what came in yesterday and what's waiting on him,
    core/business_morning.py), business_cash (the business's money against its usual, core/business_cash.py),
    ready_to_buy (repeat customers due for another order, scored, core/ready_to_buy.py), posts_ready (posts to
    share from his finished builds, core/post_queue.py),
    sales_insights (what sells best, where and when, and ideas from it, core/sales_insights.py),
    best_customers (who's paid most on orders, all time, who's gone quiet, core/best_customers.py; a
    market's "regulars" aren't its), earnings_per_hour (what
    his work really makes an hour, core/hourly_earnings.py; the person's words
    passed so a day-job pay question is told it's the workshop's), list_quotes, list_orders (one customer's with
    `customer`), add_order (a customer's order, its price said, each times how many, or from his product by its whole name), get_customer_details, add_customer, make_quote, accept_quote, order_status,
    follow_up_quote (core/quote_followups.py), ask_for_review and write_to_quiet_customers (core/customer_care.py) (domain business; list_quotes also says which quotes are worth a
    follow-up), the words that reach them (`WORDS`), and his customers' names and open quotes' and orders'
    titles (`_record_names`)."""
    registry.register(AssistantAction(
        name="ask_for_review", domain="business",
        description="Draft a review request email for a delivered order, by its title or customer (he presses Send).",
        parameters={"type": "object", "properties": {
            "order": {"type": "string", "description": "The order's title or the customer's name, as he said it."}},
            "required": ["order"]},
        handler=_action_ask_for_review,
        trigger_phrases=("ask for a review", "review request", "ask them for a review"),
    ))
    registry.register(AssistantAction(
        name="customers_this_month", domain="business",
        description="How many customers and orders he had this month, how many new, against last month.",
        parameters={"type": "object", "properties": {}, "required": []}, handler=_customers_this_month,
        trigger_phrases=("customers did i have", "customers this month", "new customers this month"),
    ))
    registry.register(AssistantAction(
        name="write_to_quiet_customers", domain="business",
        description="Draft a short note to each regular customer who's gone quiet (he presses Send on each).",
        parameters={"type": "object", "properties": {}},
        handler=_action_write_to_quiet,
        trigger_phrases=("quiet customers", "customers who stopped", "win back", "haven't ordered"),
    ))
    registry.register(AssistantAction(
        name="follow_up_quote", domain="business",
        description="Draft a follow-up email for a quote he sent that hasn't been answered (he presses Send).",
        parameters={"type": "object", "properties": {
            "quote": {"type": "string", "description": "The quote's title or the customer's name, as he said it."}},
            "required": ["quote"]},
        handler=_action_follow_up_quote,
        trigger_phrases=("follow up on", "follow-up on", "chase the quote", "chase up"),
    ))
    s = {"type": "string"}

    def tool(name, description, properties, required, handler, phrases, prompt_arg=""):
        """One business tool (`prompt_arg`: the parameter a direct lookup fills with the person's words)."""
        registry.register(AssistantAction(
            name=name, domain="business", description=description,
            parameters={"type": "object", "properties": properties, "required": required},
            handler=handler, trigger_phrases=phrases, prompt_arg=prompt_arg))

    tool("earnings_per_hour", "What his workshop and business jobs really make an hour (not his day job's pay): "
         "finished jobs' sales less materials and expenses, over their hours, the best and lowest, and his quoting "
         "rate beside it.", {"question": {"type": "string", "description": "the person's words"}}, [], _hourly,
         ("really make an hour", "really making an hour", "really make per hour", "real hourly", "make an hour on",
          "make per hour on", "workshop worth my time", "shop worth my time", "business worth my time",
          "jobs worth my time", "per hour on jobs", "per hour on my jobs", "hourly on jobs", "hourly on my builds",
          "builds make per hour", "builds make an hour", "hourly on the workshop", "business make an hour",
          "effective hourly", "making per hour on", "making money on my builds"), prompt_arg="question")
    tool("check_my_prices", "Which of his products sell for less than their materials and his time at his quoting "
         "rate, from the finished jobs that made them, and what each would be at that rate.", {}, [], _prices_check,
         ("raise prices", "raise my prices", "charging enough", "charge enough", "underpriced", "under priced",
          "priced too low", "prices too low", "check my prices", "my prices right", "pricing my products"))
    tool("business_morning", "The business this morning: what came in yesterday (payments, new orders and "
         "customers) and what's waiting on him (quotes with no answer, orders due or late, money owed on delivered "
         "orders).", {}, [], _business_morning,
         ("business this morning", "business update", "business doing", "how's the business",
          "how is the business", "came in to the business", "came into the business", "waiting on me in the business",
          "business briefing", "business rundown", "state of the business", "business do yesterday"))
    tool("posts_ready", "Posts drafted from his finished builds and products, waiting for him to share; or one "
         "skipped or marked posted, by its name.",
         {"skip": {**s, "description": "the build or product whose post to skip"},
          "posted": {**s, "description": "the build or product whose post he's put up"}}, [], _posts_ready,
         ("posts ready", "post to share", "posts to share", "anything to post", "skip the post", "skip that post",
          "i posted", "marked posted"))
    tool("ready_to_buy", "Repeat customers due for another order: a score out of 100 from their usual gap between "
         "orders and how long it's been, with why, and what they order most.", {}, [], _ready_to_buy,
         ("ready to buy", "ready to order", "due for another order", "customers due", "who might order"))
    tool("business_cash", "The business's money watched against its own usual: a charge out of pattern, money owed "
         "late on delivered orders, and whether this month's sales are on pace.", {}, [], _business_cash,
         ("business money", "business's money", "business cash", "money in the business", "business on pace",
          "business month", "odd charges"))
    tool("sales_insights", "What sells best, where it sells best (each market, festival, Etsy, orders) and when (months, "
         "weekdays, seasons) over the last year, with ideas worked out from those numbers to sell more.",
         {"question": {"type": "string", "description": "the person's words"}}, [], _sales_insights,
         ("sells best where", "where does it sell", "where do my things sell", "where things sell best",
          "where it sells best", "where's it selling", "sells best at", "when does it sell", "when do my things sell",
          "when things sell", "when it sells best", "selling best", "sales patterns", "sales trends",
          "ideas to sell more", "sell more of", "capitalize on my sales", "what should i sell where",
          "best market for", "which market sells", "which festival", "best selling month", "sales insights"),
         prompt_arg="question")
    tool("best_customers", "His customers ranked by what they've paid on their orders, each one's share, and the "
         "regulars who haven't ordered in six months.", {}, [], _best_customers,
         ("best customers", "top customers", "biggest customers", "best clients", "top clients",
          "customers haven't ordered", "customers gone quiet", "haven't heard from customers", "lapsed customers",
          "who buys the most", "who spends the most with me", "repeat customers", "best customer", "top customer",
          "biggest customer"))
    tool("list_quotes", "The quotes still out (draft or sent), with customer and price.", {}, [],
         _action_list_quotes, ("quotes out", "quotes are out", "open quotes", "my quotes", "what quotes",
                               "quotes still out", "pending quotes", "quotes i've sent", "quotes to follow up",
                               "follow up on quotes"))
    tool("list_orders", "The open orders (not delivered or cancelled), soonest due first; one customer's with "
         "`customer`.", {"customer": {**s, "description": "a customer's name, only when he names one"}}, [],
         _action_list_orders, ("open orders", "what orders are", "orders due", "orders are due",
                               "what am i building for", "customer orders", "orders do i have"))
    tool("get_customer_details", "One customer's phone, email and notes, by name.",
         {"customer": {**s, "description": "the customer's name"}}, ["customer"], _action_customer_details,
         ("customer's phone", "customer's email", "customer's number", "customer's contact"))
    tool("add_customer", "Add a customer, with a phone, email or notes if given.",
         {"name": {**s, "description": "their name"}, "phone": s, "email": s, "notes": s}, ["name"],
         _action_add_customer, ("new customer", "add a customer", "add customer", "customer named"))
    tool("make_quote", "Make a quote: what it's for, the customer (one he has), how many, and a price if he set one.",
         {"title": {**s, "description": "what it's for, e.g. 'cedar chest'"},
          "customer": {**s, "description": "the customer's name, if any"},
          "quantity": {"type": "number"}, "price": {"type": "number", "description": "only if he named one"}},
         ["title"], _action_make_quote, ("make a quote", "make up a quote", "new quote", "write up a quote",
                                         "quote her", "quote him", "quote them", "draw up a quote"))
    tool("accept_quote", "A quote was accepted: it becomes an order, due when he says.",
         {"quote": {**s, "description": "the quote's title or the customer's name"},
          "due": {**s, "description": "when it's due, e.g. 'friday' or a date"}}, ["quote"], _action_accept_quote,
         ("accepted the quote", "took the quote", "said yes to the quote", "quote was accepted", "accepted my quote"))
    tool("add_order", "Add a customer's order: what and how many, for a customer he has, the agreed price (else his "
         "product's price times how many) and when it's due.",
         {"what": {**s, "description": "what's ordered, e.g. 'birdhouses'"},
          "quantity": {**s, "description": "how many; 1 when not said"},
          "customer": {**s, "description": "the customer's name"},
          "price": {**s, "description": "the agreed price for the whole order, only when he says it"},
          "each": {**s, "description": "the price of each one, only when he says it that way"},
          "due": {**s, "description": "when it's due: a weekday, 'tomorrow' or a date, only when he says it"}},
         ["what", "customer"], _action_add_order,
         ("add an order", "new order", "take an order", "ordered from me", "put in an order for"))
    tool("order_status", "Mark an order ready, delivered or cancelled.",
         {"order": {**s, "description": "the order's title or the customer's name"},
          "status": {**s, "description": "ready, delivered or cancelled"}}, ["order", "status"], _action_order_status,
         ("delivered the order", "mark it delivered", "marked delivered", "cancelled the order",
          "canceled the order", "mark the order", "order is ready", "order was picked up"))
    registry.register_domain_keywords("business", WORDS)
    registry.register_entity_names("business", _record_names, match_all_words=True)


def _record_names(context) -> list:
    """His customers' names and his open quotes' and orders' titles, so "mark the bench delivered" or "Dana accepted
    the quote" reaches these tools by the record it names."""
    book = _book(context)
    if book is None:
        return []
    return ([c.name for c in getattr(book, "customers", [])]
            + [q.title for q in getattr(book, "quotes", []) if q.status in OPEN_QUOTES]
            + [o.title for o in getattr(book, "orders", []) if o.status not in DONE_ORDERS])
