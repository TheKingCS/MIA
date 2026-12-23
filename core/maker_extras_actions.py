"""
core.maker_extras_actions
===========================

The maker extras' action kinds (docs/future/MAKER_BUSINESS_OS_PLAN.md section 6), on the action contract in
core/actions.py: proposed in plain words, approved, run, undoable (every store here writes through
core/maker_store.py's atomic write; a ledger or product change goes through those stores' own methods).

- Cure and dry timers (core/cure_dry.py): `cure.start`, `dry.start`, `dry.weigh`, `cure.done`.
- Customer requests (core/maker_requests.py): `request.add`, `request.made`, `request.dismiss`.
- Profit settings (core/channel_profit.py): `profit.settings`.
- Marketing (core/maker_marketing.py): `signup.add`, `signup.remove`, `newsletter.draft`, `restock.draft` (email
  drafts only: a person presses Send).
- Debriefs (core/event_debrief.py): `debrief.add`, `lesson.keep`.
- Wood lineage (core/wood_lineage.py): `wood.log`, `wood.link`, `certificate.make`.
- Experiments (core/maker_experiments.py): `experiment.start`, `experiment.close`.
- Classes (core/maker_classes.py): `class.add`, `class.signup`, `class.cancel`.
- Consignment (core/consignment.py): `consign.place`, `consign.sold`, `consign.settle`.
- Brand kit (core/brand_kit.py): `brand.set`, `lore.add`.
- The burnout guard (core/maker_balance.py): `balance.target`, `balance.log`.

How: each kind's `describe` checks what it can without changing anything and says the sentence; its `execute` calls
the module's function, a module's ValueError said back as an ActionError. `_register()` adds them to ACTION_TYPES when
this module is imported (core/actions.py imports it beside the other *_actions modules once wired).
"""

from __future__ import annotations

from core.actions import ACTION_TYPES, ActionError, ActionType


def _run(fn, *args, **kwargs):
    """Calls a module function, a ValueError from it said back as an ActionError."""
    try:
        return fn(*args, **kwargs)
    except ActionError:
        raise
    except ValueError as problem:
        raise ActionError(str(problem)) from None


def _text(params, name: str) -> str:
    """A param as trimmed text."""
    return str(params.get(name) or "").strip()


def _need_text(params, name: str, question: str) -> str:
    """A param that must be given; ActionError with the question when it isn't."""
    value = _text(params, name)
    if not value:
        raise ActionError(question)
    return value


def _num(params, name: str, label: str, required: bool = False):
    """A number param (None when blank); ActionError when it isn't one, is negative, or is missing and required."""
    from core.maker_store import number

    value = _run(number, params.get(name), label)
    if required and not value:
        raise ActionError(f"{label}?")
    return value


def _money(x) -> str:
    """An amount in the person's currency."""
    from core.maker_store import money

    return money(x)


def _product(context, params):
    """The product the params name; ActionError when it isn't there."""
    products = getattr(context, "products", None)
    found = products.get_product(_text(params, "product_id")) if products is not None else None
    if found is None:
        raise ActionError("Which product?")
    return found


# ---------------------------------------------------------------- cure and dry


def _piece_name(context, params) -> str:
    """The piece's name for a sentence: as given, else its build's."""
    from core import cure_dry

    return _run(cure_dry._name, context, _text(params, "name"), _text(params, "job_id"))


def _cure_start_describe(context, params) -> str:
    """The approval sentence for `cure.start`."""
    days = _num(params, "days", "How many days does it cure", True)
    return f"Curing: {_piece_name(context, params)}, ready in {days:g} days"


def _cure_start(context, params) -> str:
    """Does `cure.start`."""
    from core import cure_dry

    p = _run(cure_dry.start_cure, context, _text(params, "name"), params.get("days"), _text(params, "job_id"),
             _text(params, "started"))
    return f"{p['name']} is curing: ready on {cure_dry.ready_on(p['started'], p['days']).isoformat()}."


def _dry_start_describe(context, params) -> str:
    """The approval sentence for `dry.start`."""
    weight = _num(params, "weight", "The weight")
    return f"Drying: {_piece_name(context, params)}" + (f", first weight {weight:g}" if weight else "")


def _dry_start(context, params) -> str:
    """Does `dry.start`."""
    from core import cure_dry

    p = _run(cure_dry.start_dry, context, _text(params, "name"), params.get("weight"), _text(params, "job_id"),
             _text(params, "started"), params.get("window_days"), params.get("threshold_pct"))
    return f"{p['name']} is drying. Weigh it now and then; I'll say when it stops losing weight."


def _dry_weigh_describe(context, params) -> str:
    """The approval sentence for `dry.weigh`."""
    from core import cure_dry

    piece = _run(cure_dry.piece_named, context, _text(params, "piece_id"), _text(params, "name"), cure_dry.DRY)
    weight = _num(params, "weight", "What does it weigh", True)
    return f"{piece['name']} weighs {weight:g}"


def _dry_weigh(context, params) -> str:
    """Does `dry.weigh`."""
    from datetime import date

    from core import cure_dry

    p = _run(cure_dry.weigh, context, _text(params, "piece_id"), params.get("weight"), _text(params, "date"),
             _text(params, "name"))
    return cure_dry.line(p, date.today()) + "."


def _cure_done_describe(context, params) -> str:
    """The approval sentence for `cure.done`."""
    from core import cure_dry

    piece = _run(cure_dry.piece_named, context, _text(params, "piece_id"), _text(params, "name"))
    return f"Take {piece['name']} off the curing and drying list"


def _cure_done(context, params) -> str:
    """Does `cure.done`."""
    from core import cure_dry

    p = _run(cure_dry.done, context, _text(params, "piece_id"), _text(params, "name"))
    return f"{p['name']} is off the list."


# ---------------------------------------------------------------- requests


def _request_add_describe(context, params) -> str:
    """The approval sentence for `request.add`."""
    from core.maker_requests import thing_in

    thing = thing_in(_need_text(params, "thing", "What did they ask for?"))
    who = _text(params, "who")
    return f"Log a request for {thing}" + (f" from {who}" if who else "")


def _request_add(context, params) -> str:
    """Does `request.add`."""
    from core.maker_requests import WORTH_MAKING, add

    r = _run(add, context, _text(params, "thing"), _text(params, "who"), _text(params, "source") or "said",
             _text(params, "date"), _text(params, "note"))
    n = len(r["asks"])
    tail = " That's worth making." if n >= WORTH_MAKING else ""
    return f"{r['thing']}: {n} ask{'s' if n != 1 else ''}.{tail}"


def _request_close_describe(made: bool):
    """The approval sentence for `request.made` or `request.dismiss`."""
    def describe(context, params) -> str:
        """Names the request and what closing it does."""
        from core.maker_requests import request_named

        r = _run(request_named, context, _text(params, "request_id"), _text(params, "thing"))
        return (f"Mark the request for {r['thing']} made" if made else f"Set aside the request for {r['thing']}")
    return describe


def _request_close(made: bool):
    """Does `request.made` or `request.dismiss`."""
    def execute(context, params) -> str:
        """Closes the request."""
        from core.maker_requests import close

        r = _run(close, context, _text(params, "request_id"), _text(params, "thing"), made)
        return f"The request for {r['thing']} is {'made' if made else 'set aside'}."
    return execute


# ---------------------------------------------------------------- profit settings

_PROFIT_KEYS = ("etsy_listing_fee", "etsy_transaction_pct", "etsy_processing_pct", "etsy_processing_fixed",
                "square_pct", "square_fixed", "card_share_pct", "mile_rate", "booth_fee", "miles", "booth_hours")


def _profit_describe(context, params) -> str:
    """The approval sentence for `profit.settings`."""
    given = [k for k in _PROFIT_KEYS if _text(params, k)]
    for k in given:
        _num(params, k, k.replace("_", " "))
    if not given:
        raise ActionError("Nothing to set: give a fee, a rate, or a booth fee and miles for a place.")
    if any(k in given for k in ("booth_fee", "miles", "booth_hours")) and not (
            _text(params, "place") or _text(params, "market_id")):
        raise ActionError("Which place or market day is that booth fee or mileage for?")
    where = _text(params, "place")
    return "Set " + ", ".join(f"{k.replace('_', ' ')} {params[k]}" for k in given) + (f" for {where}" if where else "")


def _profit(context, params) -> str:
    """Does `profit.settings`."""
    from core.channel_profit import set_settings

    values = {k: params.get(k) for k in _PROFIT_KEYS}
    _run(set_settings, context, _text(params, "place"), _text(params, "market_id"), **values)
    return "Saved your cost settings."


# ---------------------------------------------------------------- marketing


def _signup_add_describe(context, params) -> str:
    """The approval sentence for `signup.add`."""
    email, phone = _text(params, "email"), _text(params, "phone")
    if not email and not phone:
        raise ActionError("A sign-up needs an email or a phone number.")
    who = _text(params, "name") or email or phone
    where = _text(params, "where")
    return f"Add {who} to your sign-up list" + (f" (signed up at {where})" if where else "")


def _signup_add(context, params) -> str:
    """Does `signup.add`."""
    from core.maker_marketing import add_signup

    s = _run(add_signup, context, _text(params, "name"), _text(params, "email"), _text(params, "phone"),
             _text(params, "consent_date"), _text(params, "where"))
    return f"{s['name'] or s['email'] or s['phone']} is on your list (agreed {s['consent_date']})."


def _signup_remove_describe(context, params) -> str:
    """The approval sentence for `signup.remove`."""
    from core.maker_marketing import signup_named

    s = _run(signup_named, context, _text(params, "signup_id"), _text(params, "who"))
    return f"Take {s['name'] or s['email'] or s['phone']} off your sign-up list"


def _signup_remove(context, params) -> str:
    """Does `signup.remove`."""
    from core.maker_marketing import remove_signup

    s = _run(remove_signup, context, _text(params, "signup_id"), _text(params, "who"))
    return f"{s['name'] or s['email'] or s['phone']} is off your list."


def _newsletter_describe(context, params) -> str:
    """The approval sentence for `newsletter.draft`; ActionError when there's nothing to write about."""
    from core.maker_marketing import has_news

    if getattr(context, "email_drafts", None) is None:
        raise ActionError("Email drafts aren't available on this MIA.")
    if not has_news(context):
        raise ActionError("Nothing new, no events ahead and no stories yet: nothing to write about this month.")
    return "Draft this month's newsletter for your Send"


def _newsletter(context, params) -> str:
    """Does `newsletter.draft`."""
    from core.maker_marketing import emails, newsletter_draft

    d = _run(newsletter_draft, context)
    n = len(emails(context))
    return (f"Drafted \"{d.subject}\" for your Send. Put your list's {n} address{'es' if n != 1 else ''} in BCC so "
            "no one sees another's.")


def _restock_describe(context, params) -> str:
    """The approval sentence for `restock.draft`."""
    from core.maker_marketing import past_buyers

    product = _product(context, params)
    n = len([c for c in past_buyers(context, product) if c.email])
    if not n:
        raise ActionError(f"No past buyers of {product.name} with an email in your business book.")
    return f"Draft {n} note{'s' if n != 1 else ''}: the {product.name} is back"


def _restock(context, params) -> str:
    """Does `restock.draft`."""
    from core.maker_marketing import restock_drafts

    made = _run(restock_drafts, context, _text(params, "product_id"))
    return f"{len(made)} restock note{'s' if len(made) != 1 else ''} drafted for your Send."


# ---------------------------------------------------------------- debriefs


def _debrief_describe(context, params) -> str:
    """The approval sentence for `debrief.add`."""
    from core.event_debrief import _market

    _need_text(params, "words", "How did it go? Say a few words.")
    m = _run(_market, context, _text(params, "market_id"))
    _num(params, "booth_hours", "The booth hours")
    return f"Keep your debrief of {m.place or 'the market'} on {m.date}"


def _debrief(context, params) -> str:
    """Does `debrief.add`."""
    from core.event_debrief import add, numbers_text

    d = _run(add, context, _text(params, "words"), _text(params, "market_id"), params.get("booth_hours"),
             _text(params, "weather"), _text(params, "photo"))
    tail = (" Lessons to keep? " + " | ".join(f"{i}. {t}" for i, t in enumerate(d["suggested"], 1))
            if d["suggested"] else "")
    return f"Kept: {numbers_text(d)}.{tail}"


def _lesson_describe(context, params) -> str:
    """The approval sentence for `lesson.keep`."""
    from core.event_debrief import book

    text = _text(params, "text")
    d = book(context).get("debriefs", _text(params, "debrief_id")) if _text(params, "debrief_id") else None
    if not text and d is not None and _text(params, "index"):
        n = int(_num(params, "index", "The lesson's number") or 0)
        if not 1 <= n <= len(d["suggested"]):
            raise ActionError(f"That debrief has {len(d['suggested'])} suggested lessons.")
        text = d["suggested"][n - 1]
    where = _text(params, "place") or (d["place"] if d else "")
    if not text or not where:
        raise ActionError("A lesson needs its words and the place it's for.")
    return f"Keep for {where}: {text}"


def _lesson(context, params) -> str:
    """Does `lesson.keep`."""
    from core.event_debrief import keep_lesson

    x = _run(keep_lesson, context, _text(params, "text"), _text(params, "debrief_id"), params.get("index"),
             _text(params, "place"))
    return f"Kept for next time at {x['place']}."


# ---------------------------------------------------------------- wood lineage


def _wood_log_describe(context, params) -> str:
    """The approval sentence for `wood.log`."""
    species = _need_text(params, "species", "What wood is it?")
    where = _text(params, "where")
    return f"Log a {species}" + (f" from {where}" if where else "") + (
        f", cut {params['cut_on']}" if _text(params, "cut_on") else "")


def _wood_log(context, params) -> str:
    """Does `wood.log`."""
    from core.wood_lineage import log_tree

    t = _run(log_tree, context, _text(params, "species"), _text(params, "where"), _text(params, "cut_on"),
             _text(params, "photo"), _text(params, "note"))
    return f"Logged the {t['species']} (cut {t['cut_on']}). Link each build made from it."


def _wood_link_describe(context, params) -> str:
    """The approval sentence for `wood.link`."""
    from core.wood_lineage import tree_named

    t = _run(tree_named, context, _text(params, "tree_id"), _text(params, "tree"))
    jobs, products = getattr(context, "jobs", None), getattr(context, "products", None)
    job = jobs.get_job(_text(params, "job_id")) if jobs is not None and _text(params, "job_id") else None
    product = products.get_product(_text(params, "product_id")) if products is not None and _text(
        params, "product_id") else None
    if job is None and product is None:
        raise ActionError("Which build or product came from it?")
    return f"{(job or product).name} came from the {t['species']} cut {t['cut_on']}"


def _wood_link(context, params) -> str:
    """Does `wood.link`."""
    from core.wood_lineage import link, pieces_from

    x = _run(link, context, _text(params, "tree_id"), _text(params, "job_id"), _text(params, "product_id"),
             _text(params, "tree"))
    count, _names = pieces_from(context, x["tree_id"])
    return f"Linked. That tree has become {count:g} piece{'s' if count != 1 else ''}."


def _certificate_describe(context, params) -> str:
    """The approval sentence for `certificate.make`."""
    from core.wood_lineage import tree_named

    t = _run(tree_named, context, _text(params, "tree_id"), _text(params, "tree"))
    jobs = getattr(context, "jobs", None)
    job = jobs.get_job(_text(params, "job_id")) if jobs is not None and _text(params, "job_id") else None
    piece = _text(params, "piece") or (job.name if job is not None else "")
    if not piece:
        raise ActionError("Which piece is the certificate for?")
    return f"Make a certificate of authenticity for {piece} ({t['species']})"


def _certificate(context, params) -> str:
    """Does `certificate.make`."""
    from core.wood_lineage import make_certificate

    c = _run(make_certificate, context, _text(params, "piece"), _text(params, "tree_id"), _text(params, "made_on"),
             _text(params, "job_id"), _text(params, "tree"))
    return f"Certificate {c['serial']} for {c['piece']}: {c['png'] or c['html']}"


# ---------------------------------------------------------------- experiments


def _experiment_start_describe(context, params) -> str:
    """The approval sentence for `experiment.start`."""
    from core.maker_experiments import OPEN, book

    product = _product(context, params)
    pieces = _num(params, "pieces", "How many did you make", True)
    if any(x["product_id"] == product.product_id and x["status"] == OPEN for x in book(context).items("experiments")):
        raise ActionError(f"{product.name} already has an experiment running.")
    days = _num(params, "days", "The days")
    until = _text(params, "ends") or f"{days or 30:g} days"
    return f"Start an experiment: {pieces:g} {product.name}, tracked for {until}"


def _experiment_start(context, params) -> str:
    """Does `experiment.start`."""
    from core.maker_experiments import start

    x = _run(start, context, _text(params, "product_id"), params.get("pieces"), _text(params, "started"),
             _text(params, "ends"), params.get("days"), params.get("cost_each"), _text(params, "name"))
    return f"Tracking {x['name']} until {x['ends']}: I'll give you the verdict then."


def _experiment_close_describe(context, params) -> str:
    """The approval sentence for `experiment.close`."""
    from core.maker_experiments import book

    x = book(context).get("experiments", _text(params, "experiment_id"))
    if x is None or x["status"] != "open":
        raise ActionError("That experiment isn't running.")
    return f"Close the experiment {x['name']} with its verdict"


def _experiment_close(context, params) -> str:
    """Does `experiment.close`."""
    from core.maker_experiments import close, numbers_text

    x = _run(close, context, _text(params, "experiment_id"))
    return f"{x['name']}: {x['verdict']} ({numbers_text(x, x['numbers'])})."


# ---------------------------------------------------------------- classes


def _class_add_describe(context, params) -> str:
    """The approval sentence for `class.add`."""
    from core.maker_store import day

    title = _need_text(params, "title", "What's the class?")
    when = day(params.get("date"))
    if when is None:
        raise ActionError("Which day (YYYY-MM-DD)?")
    seats = _num(params, "seats", "How many seats", True)
    price = _num(params, "price", "The price") or 0
    return f"Add {title} on {when.isoformat()}: {seats:g} seats at {_money(price)}"


def _class_add(context, params) -> str:
    """Does `class.add`."""
    from core.maker_classes import add

    c = _run(add, context, _text(params, "title"), _text(params, "date"), params.get("seats"), params.get("price"),
             _text(params, "time"), _text(params, "place"), _text(params, "recipe_id"))
    return f"{c['title']} is on for {c['date']}, {c['seats']} seats."


def _class_of(context, params) -> dict:
    """The class the params name; ActionError when it isn't there."""
    from core.maker_classes import book

    c = book(context).get("classes", _text(params, "class_id"))
    if c is None:
        raise ActionError("Which class?")
    return c


def _class_signup_describe(context, params) -> str:
    """The approval sentence for `class.signup`."""
    from core.maker_classes import OPEN, students

    c = _class_of(context, params)
    name = _need_text(params, "name", "Who's signing up?")
    if c["status"] != OPEN:
        raise ActionError(f"{c['title']} is cancelled.")
    if len(students(c)) >= c["seats"]:
        raise ActionError(f"{c['title']} is full ({c['seats']} seats).")
    return f"Sign {name} up for {c['title']} on {c['date']}"


def _class_signup(context, params) -> str:
    """Does `class.signup`."""
    from core.maker_classes import signup, students

    c = _run(signup, context, _text(params, "class_id"), _text(params, "name"), _text(params, "contact"),
             params.get("paid"))
    return f"{_text(params, 'name')} is in: {len(students(c))} of {c['seats']} seats."


def _class_cancel_describe(context, params) -> str:
    """The approval sentence for `class.cancel`."""
    c = _class_of(context, params)
    sid = _text(params, "signup_id")
    if sid:
        s = next((x for x in c["signups"] if x["id"] == sid), None)
        if s is None:
            raise ActionError("That sign-up isn't on the class.")
        return f"Cancel {s['name']}'s seat in {c['title']}"
    return f"Cancel {c['title']} on {c['date']}"


def _class_cancel(context, params) -> str:
    """Does `class.cancel`."""
    from core.maker_classes import cancel

    c = _run(cancel, context, _text(params, "class_id"), _text(params, "signup_id"))
    return "Cancelled." + (f" Let the {len(c['signups'])} signed up know." if not _text(params, "signup_id")
                           and c["signups"] else "")


# ---------------------------------------------------------------- consignment


def _consign_place_describe(context, params) -> str:
    """The approval sentence for `consign.place`."""
    from core.consignment import shop_named

    product = _product(context, params)
    count = _num(params, "quantity", "How many", True)
    if count > float(product.quantity_in_stock or 0):
        raise ActionError(f"Only {float(product.quantity_in_stock or 0):g} {product.name} in stock.")
    shop = shop_named(context, _text(params, "shop_id"), _text(params, "shop"))
    name = shop["name"] if shop else _need_text(params, "shop", "Which shop?")
    cut = _num(params, "cut_pct", "The shop's cut")
    if shop is None and cut is None:
        raise ActionError(f"What's {name}'s cut (a percent)?")
    return (f"Leave {count:g} {product.name} at {name}" + (f" ({cut:g}% cut)" if cut is not None else "")
            + ", out of your stock on hand")


def _consign_place(context, params) -> str:
    """Does `consign.place`."""
    from core.consignment import place

    p = _run(place, context, _text(params, "product_id"), params.get("quantity"), _text(params, "shop"),
             _text(params, "shop_id"), params.get("cut_pct"), params.get("price"), _text(params, "date"))
    return f"{p['quantity']:g} {p['name']} at the shop, {_money(p['price'])} each."


def _consign_sold_describe(context, params) -> str:
    """The approval sentence for `consign.sold`."""
    from core.consignment import book

    p = book(context).get("placements", _text(params, "placement_id"))
    if p is None:
        raise ActionError("Which pieces at which shop?")
    count = _num(params, "quantity", "How many") or 1
    amount = _num(params, "amount", "What they sold for")
    total = amount if amount is not None else count * p["price"]
    return f"Sold {count:g} {p['name']} at the shop for {_money(total)}"


def _consign_sold(context, params) -> str:
    """Does `consign.sold`."""
    from core.consignment import on_shelf, sold

    p = _run(sold, context, _text(params, "placement_id"), params.get("quantity") or 1, params.get("amount"),
             _text(params, "date"))
    return f"Recorded. {on_shelf(p):g} {p['name']} still at the shop."


def _consign_settle_describe(context, params) -> str:
    """The approval sentence for `consign.settle`."""
    from datetime import date, timedelta

    from core.consignment import owed, shop_named

    s = shop_named(context, _text(params, "shop_id"), _text(params, "shop"))
    if s is None:
        raise ActionError("Which shop?")
    month = _text(params, "month") or (date.today().replace(day=1) - timedelta(days=1)).strftime("%Y-%m")
    o = owed(context, s["id"], month)
    if not o["sales"]:
        raise ActionError(f"{s['name']} has no unsettled sales in {month}.")
    return f"{s['name']} paid {_money(o['owed'])} for {month} (their cut {_money(o['cut'])} goes in as a fee)"


def _consign_settle(context, params) -> str:
    """Does `consign.settle`."""
    from core.consignment import settle

    o = _run(settle, context, _text(params, "shop_id"), _text(params, "month"), _text(params, "shop"))
    return f"{o['shop']} is settled for {o['month']}: {_money(o['owed'])}."


# ---------------------------------------------------------------- brand and lore

_BRAND_KEYS = ("name", "logo", "colours", "fonts", "voice", "banned", "mark")


def _brand_describe(context, params) -> str:
    """The approval sentence for `brand.set`."""
    given = [k for k in _BRAND_KEYS if _text(params, k)]
    if not given:
        raise ActionError("Nothing to set: give a name, logo, colours, fonts, voice words, banned words or a mark.")
    return "Set your brand's " + ", ".join(f"{k} ({_text(params, k)[:40]})" for k in given)


def _brand(context, params) -> str:
    """Does `brand.set`."""
    from core.brand_kit import set_kit

    _run(set_kit, context, **{k: params.get(k) for k in _BRAND_KEYS})
    return "Brand kit saved."


def _lore_describe(context, params) -> str:
    """The approval sentence for `lore.add`."""
    title = _need_text(params, "title", "What's the lore entry called?")
    _need_text(params, "text", "And in your words?")
    reuse = _text(params, "reuse").lower() in ("yes", "y", "true", "1", "ok")
    return f"Keep your lore on {title}" + (", for drafts to use" if reuse else ", kept to yourself")


def _lore(context, params) -> str:
    """Does `lore.add`."""
    from core.brand_kit import add_lore

    r = _run(add_lore, context, _text(params, "title"), _text(params, "text"), _text(params, "category"),
             params.get("reuse"))
    return f"Kept: {r['title']}" + (" (drafts may use it)." if r["reuse"] else " (yours only).")


# ---------------------------------------------------------------- balance


def _target_describe(context, params) -> str:
    """The approval sentence for `balance.target`."""
    hours = _num(params, "hours", "The hours a week")
    return f"Keep the business to {hours:g} hours a week" if hours else "Clear your weekly hours target"


def _target(context, params) -> str:
    """Does `balance.target`."""
    from core.maker_balance import set_target

    _run(set_target, context, params.get("hours"))
    return "Target saved."


def _log_describe(context, params) -> str:
    """The approval sentence for `balance.log`."""
    hours = _num(params, "hours", "How many hours", True)
    what = _text(params, "what")
    return f"Log {hours:g} business hours" + (f" ({what})" if what else "")


def _log(context, params) -> str:
    """Does `balance.log`; said as "today" for today's, never its ISO date (sweep 341)."""
    from core.maker_balance import log_hours

    from datetime import date as _date

    x = _run(log_hours, context, params.get("hours"), _text(params, "date"), _text(params, "what"))
    when = "today" if str(x["date"]) == _date.today().isoformat() else f"on {x['date']}"  # never an ISO date (sweep 341)
    return f"Logged {x['hours']:g} business hours {when}."


def _register() -> None:
    """Adds every maker-extras kind to ACTION_TYPES. Runs once, when this module is imported."""
    for kind in (
        ActionType("cure.start", "Start Curing", {"name": "the piece", "job_id": "or its build", "days":
                                                  "days to cure (the finish's label)", "started": "from (blank: today)"},
                   _cure_start_describe, _cure_start),
        ActionType("dry.start", "Start Drying", {"name": "the piece", "job_id": "or its build", "weight":
                                                 "first weight (optional)", "started": "from (blank: today)",
                                                 "window_days": "days to compare over (typical 7)",
                                                 "threshold_pct": "dry under this % lost (typical 1)"},
                   _dry_start_describe, _dry_start),
        ActionType("dry.weigh", "Weigh", {"piece_id": "the piece", "name": "or its name", "weight": "what it weighs",
                                          "date": "the day (blank: today)"}, _dry_weigh_describe, _dry_weigh),
        ActionType("cure.done", "Done", {"piece_id": "the piece", "name": "or its name"},
                   _cure_done_describe, _cure_done),
        ActionType("request.add", "Log Request", {"thing": "what they asked for", "who": "who (optional)",
                                                  "source": "where it came from", "date": "the day",
                                                  "note": "a note"}, _request_add_describe, _request_add),
        ActionType("request.made", "Made It", {"request_id": "the request", "thing": "or what it was"},
                   _request_close_describe(True), _request_close(True)),
        ActionType("request.dismiss", "Not For Me", {"request_id": "the request", "thing": "or what it was"},
                   _request_close_describe(False), _request_close(False)),
        ActionType("profit.settings", "Save Costs", {k: k.replace("_", " ") for k in _PROFIT_KEYS}
                   | {"place": "the place a booth fee or miles is for", "market_id": "or the market day"},
                   _profit_describe, _profit),
        ActionType("signup.add", "Add To List", {"name": "their name", "email": "email", "phone": "phone",
                                                 "consent_date": "the day they agreed (blank: today)",
                                                 "where": "where they signed up"}, _signup_add_describe, _signup_add),
        ActionType("signup.remove", "Take Off List", {"signup_id": "the sign-up", "who": "or their name, email or "
                                                      "phone"}, _signup_remove_describe, _signup_remove),
        ActionType("newsletter.draft", "Draft Newsletter", {}, _newsletter_describe, _newsletter),
        ActionType("restock.draft", "Draft Restock Notes", {"product_id": "the product back in stock"},
                   _restock_describe, _restock),
        ActionType("debrief.add", "Keep Debrief", {"market_id": "the market day (blank: the latest)", "words":
                                                   "how it went", "booth_hours": "hours the booth was open",
                                                   "weather": "the weather", "photo": "booth layout photo"},
                   _debrief_describe, _debrief),
        ActionType("lesson.keep", "Keep Lesson", {"debrief_id": "the debrief", "index": "its suggested lesson number",
                                                  "text": "or your own words", "place": "the place it's for"},
                   _lesson_describe, _lesson),
        ActionType("wood.log", "Log Wood", {"species": "the wood", "where": "where it grew, your words",
                                            "cut_on": "the day cut", "photo": "a photo", "note": "a note"},
                   _wood_log_describe, _wood_log),
        ActionType("wood.link", "Link To Tree", {"tree_id": "the tree", "tree": "or its species", "job_id":
                                                 "the build", "product_id": "or the product"},
                   _wood_link_describe, _wood_link),
        ActionType("certificate.make", "Make Certificate", {"piece": "the piece", "job_id": "or its build",
                                                            "tree_id": "the tree", "tree": "or its species",
                                                            "made_on": "the day made"},
                   _certificate_describe, _certificate),
        ActionType("experiment.start", "Start Experiment", {"product_id": "the product", "pieces": "how many made",
                                                            "started": "from (blank: today)", "ends": "until",
                                                            "days": "or for how many days (30)",
                                                            "cost_each": "what one cost (optional)", "name": "a name"},
                   _experiment_start_describe, _experiment_start),
        ActionType("experiment.close", "Close Experiment", {"experiment_id": "the experiment"},
                   _experiment_close_describe, _experiment_close),
        ActionType("class.add", "Add Class", {"title": "the class", "date": "the day", "time": "the time",
                                              "place": "where", "seats": "seats", "price": "price a seat",
                                              "recipe_id": "what each student makes"}, _class_add_describe, _class_add),
        ActionType("class.signup", "Sign Up", {"class_id": "the class", "name": "the student", "contact":
                                               "email or phone", "paid": "yes if paid"},
                   _class_signup_describe, _class_signup),
        ActionType("class.cancel", "Cancel", {"class_id": "the class", "signup_id": "one sign-up (blank: the class)"},
                   _class_cancel_describe, _class_cancel),
        ActionType("consign.place", "Leave At Shop", {"product_id": "the product", "quantity": "how many",
                                                      "shop": "the shop", "shop_id": "or its id",
                                                      "cut_pct": "the shop's cut %", "price": "price each",
                                                      "date": "the day"}, _consign_place_describe, _consign_place),
        ActionType("consign.sold", "Sold At Shop", {"placement_id": "the pieces at the shop", "quantity": "how many",
                                                    "amount": "what they sold for", "date": "the day"},
                   _consign_sold_describe, _consign_sold),
        ActionType("consign.settle", "Shop Paid", {"shop_id": "the shop", "shop": "or its name",
                                                   "month": "YYYY-MM (blank: last month)"},
                   _consign_settle_describe, _consign_settle),
        ActionType("brand.set", "Save Brand", {k: k for k in _BRAND_KEYS}, _brand_describe, _brand),
        ActionType("lore.add", "Keep Lore", {"title": "its name", "text": "your words", "category":
                                             "wood meaning, totem animal...", "reuse": "yes: drafts may use it"},
                   _lore_describe, _lore),
        ActionType("balance.target", "Set Target", {"hours": "business hours a week (blank clears)"},
                   _target_describe, _target),
        ActionType("balance.log", "Log Hours", {"hours": "hours", "date": "the day", "what": "what for"},
                   _log_describe, _log),
    ):
        ACTION_TYPES[kind.kind] = kind


_register()
