"""
core.assistant_printer_actions
================================

His 3D printer by voice (docs/future/PRINT_BUSINESS_PLAN.md step 1; DEC-0125: every feature both ways), on the same
code as the Printer page (core/printer.py):

- printer_status: "how's the print going?", "what's the printer doing?", "is my print done?": what it's doing, how
  far, the time left, the temperatures and the spool, or why it can't be reached;
- print_files: "what can I print?": his sliced projects with their time and grams;
- printer_print: "print the soil box": a card to start that file, for his yes (it reaches the printer);
- printer_control: pause at once ("pause the print"); resume and stop as a card for his yes; the light and the
  speed at once.
- filament (core/filament.py): "how much filament do I have?", "do I need to order filament?", "check filament
  prices" (each low spool's page read for its price; nothing bought);
- print_catalog (core/print_catalog.py): "what can you print for the homestead?", "make a hoop house film clip for
  3/4 inch EMT";
- print_shop (core/print_shop.py): "what should I charge for my prints?", "I sell on Etsy", "my margin is 40%",
  "import my Etsy orders" (core/etsy_orders.py: his newest Etsy orders download, brought in as orders);
- print_queue (core/print_queue.py): "what's in the print queue?" (what's waiting, what's next, orders not queued),
  "queue the prints for Sarah's order", "print 4 mini planters for stock" (records, at once, undoable), and "print
  the next one" (a card: it starts the printer).

Starting, resuming and stopping are always a card (`propose`), never run on the model's say-so; a pause, the light
and the speed run as the page's buttons do (`run_as_tool`).
"""

from __future__ import annotations

from core.assistant_actions import AssistantAction, AssistantActionRegistry


def _listing_photo(context, arguments: dict) -> str:
    """Tool listing_photo: the newest finished print's picture made a listing photo (printphoto.edit,
    core/print_photos.py), in his prints folder; nothing posted."""
    from core.actions import ActionError, run_as_tool

    try:
        return run_as_tool(context, "printphoto.edit", {})
    except ActionError as problem:
        return str(problem)


def _shelf_plan(context, arguments: dict) -> str:
    """Tool shelf_plan: what to print for stock from what sold (core/shelf_plan.py)."""
    from core import shelf_plan

    return shelf_plan.say(context)


def _printer_status(context, arguments: dict) -> str:
    """Tool printer_status: what the printer is doing, in words (core/printer.say_status)."""
    from core import printer

    if printer.the_printer(context) is None:
        return "No printer is set up yet: open the Printer page and add it (its address, serial and access code)."
    return printer.say_status(printer.status(context))


def _print_files(context, arguments: dict) -> str:
    """Tool print_files: his sliced projects, newest first, each with its time and grams."""
    from core import printer

    files = printer.print_files(context, many=8)
    if not files:
        return ("No sliced print files yet: slice a part in Bambu Studio and save the project in your prints folder, "
                "or ask me to make and slice one.")
    rows = []
    for f in files:
        how = [x for x in (f["time"], f"{f['grams']:g} g" if f["grams"] else "") if x]
        rows.append(f["name"] + (f" ({', '.join(how)})" if how else ""))
    return "Ready to print: " + "; ".join(rows) + "."


def _propose(context, kind: str, params: dict) -> str:
    """A card for his yes, said; or what's in the way."""
    from core.actions import ActionError

    actions = getattr(context, "actions", None)
    if actions is None:
        return "I can't put that to you from here: use the Printer page."
    try:
        card = actions.propose(context, kind, params)
    except ActionError as problem:
        return str(problem)
    return f"{card.summary}. It's waiting for your yes: press Approve, or say \"approve it\"."


def _printer_print(context, arguments: dict) -> str:
    """Tool printer_print: a card to start the print file his words name."""
    from core import printer

    wanted = str((arguments or {}).get("file") or "").strip()
    row = printer.file_named(context, wanted) if wanted else None
    if row is None:
        files = printer.print_files(context, many=5)
        names = "; ".join(f["name"] for f in files)
        return (f"I don't see a print file called {wanted or 'that'}." + (f" Ready to print: {names}." if names else
                                                                          " Your prints folder has no sliced files."))
    return _propose(context, "printer.print", {"file": row["id"]})


def _printer_control(context, arguments: dict) -> str:
    """Tool printer_control: pause (at once), resume or stop (a card), the light on or off, or the speed."""
    from core.actions import run_as_tool

    what = str((arguments or {}).get("what") or "").lower().strip()
    if what == "pause":
        return run_as_tool(context, "printer.pause", {})
    if what in ("resume", "stop"):
        return _propose(context, f"printer.{what}", {})
    if what in ("light on", "light off", "light_on", "light_off"):
        return run_as_tool(context, "printer.light", {"on": what.endswith("on")})
    if what in ("silent", "standard", "sport", "ludicrous"):
        return run_as_tool(context, "printer.speed", {"speed": what})
    return "I can pause, resume or stop the print, turn the light on or off, or set the speed."


def _words(text: str) -> set:
    """Pure logic. The naming words in what he said (three letters or more, not the queue's own words)."""
    import re

    skip = {"the", "for", "and", "order", "orders", "print", "prints", "queue", "stock", "some", "more", "please"}
    return {w for w in re.findall(r"[a-z0-9]+", str(text or "").lower()) if len(w) > 2 and w not in skip}


def _named(rows, name_of, wanted: str):
    """The one row whose name holds every word he said (plurals as one: "mini planters" is "Mini planter"), or None
    (none, or more than one)."""
    def one(words: set) -> set:
        return {w[:-1] if w.endswith("s") and len(w) > 3 else w for w in words}

    said = one(_words(wanted))
    if not said:
        return None
    found = [r for r in rows if said <= one(_words(name_of(r)))]
    return found[0] if len(found) == 1 else None


def _print_queue(context, arguments: dict) -> str:
    """Tool print_queue: list it; queue an order's prints or a recipe's for stock (at once: records, undoable); queue
    another of something printed before (what=again); or a card to start the next print."""
    from core import print_queue
    from core.actions import run_as_tool

    arguments = arguments or {}
    what = str(arguments.get("what") or "list").lower()
    name = str(arguments.get("name") or "")
    if what == "next":
        nxt = print_queue.up_next(context)
        if nxt is None:
            return "Nothing is waiting in the print queue."
        return _propose(context, "printqueue.next", {"entry_id": nxt["entry_id"]})
    if what == "again":  # "print another egg rack"
        try:
            return print_queue.again(context, name)
        except ValueError as problem:
            return str(problem)
    if what == "order":
        book = getattr(context, "business", None)
        orders = [o for o in (book.orders if book is not None else []) if o.status in ("Open", "Building")]
        order = _named(orders, lambda o: o.title, name)
        if order is None:
            return f"I don't see one open order called {name or 'that'}."
        return run_as_tool(context, "printqueue.order", {"order_id": order.order_id})
    if what == "stock":
        recipe = _named(print_queue.recipes_printed(context), lambda r: r.name, name)
        if recipe is None:
            return f"I don't see one product that prints called {name or 'that'}: choose its file on the Printer page."
        params = {"recipe_id": recipe.recipe_id}
        if arguments.get("pieces") not in (None, ""):
            params["pieces"] = arguments["pieces"]
        else:
            params["plates"] = arguments.get("plates") or 1
        return run_as_tool(context, "printqueue.recipe", params)
    waiting = print_queue.entries(context)
    lines = [f"{e['name']} ({e['printed']} of {e['plates']} printed{', on the printer' if e['status'] == 'printing' else ''})"
             for e in waiting]
    said = ("In the print queue: " + "; ".join(lines) + ".") if lines else "The print queue is empty."
    nxt = print_queue.up_next(context)
    if nxt is not None:
        said += f" Next up: {nxt['name']}; say \"print the next one\" when the plate is clear."
    orders = print_queue.orders_to_print(context)
    if orders:
        said += " Orders not queued yet: " + "; ".join(
            f"{o['title']} ({o['plates']} print{'s' if o['plates'] != 1 else ''}, {o['pieces']} pieces of "
            f"{o['recipe']})" for o in orders) + "."
    return said


def _filament(context, arguments: dict) -> str:
    """Tool filament: his spools' grams and days left and what to reorder (core/filament.say). Reads his records
    only."""
    from core import filament

    return filament.say(context)


def _filament_prices(context, arguments: dict) -> str:
    """Tool filament_prices: each low spool's product page read for its price in her price check window (core/filament:
    reads pages, keeps the prices in his price book, buys nothing), then his filament said."""
    from core import filament

    return filament.check_prices(context) + " " + filament.say(context)


def _print_shop(context, arguments: dict) -> str:
    """Tool print_shop: his printed products' cost and price (core/print_shop.say); with any of platform, machine_rate,
    margin or packaging, those settings set (printshop.settings, at once: records, undoable); with post, a post about
    that product drafted for him to share; with import_orders, his new Etsy orders brought in: from Etsy itself once
    he's connected it (core/etsy_api.sync), else his newest orders download (printshop.import_orders); with
    draft_on_etsy, a card to draft that product's listing on his Etsy shop (printshop.etsy_draft)."""
    from core import print_shop
    from core.actions import run_as_tool

    arguments = arguments or {}
    if arguments.get("import_orders"):  # "import my Etsy orders": from Etsy itself once connected, else his download
        from core import etsy_api

        if etsy_api.connected(context):
            return etsy_api.sync(context) or "No new paid Etsy orders since I last looked."
        return run_as_tool(context, "printshop.import_orders", {})
    if arguments.get("draft_on_etsy"):  # "put the mini planter on Etsy": a draft there, his yes first
        recipe = _named(print_shop.printed_products(context), lambda r: r.name, str(arguments["draft_on_etsy"]))
        if recipe is None:
            return f"I don't see one printed product called {arguments['draft_on_etsy']}."
        return _propose(context, "printshop.etsy_draft", {"recipe_id": recipe.recipe_id})
    if arguments.get("post"):
        recipe = _named(print_shop.printed_products(context), lambda r: r.name, str(arguments["post"]))
        if recipe is None:
            return f"I don't see one printed product called {arguments['post']}."
        return "Here's a post to share (I don't post it): " + print_shop.post(context, recipe.recipe_id)
    wanted = {k: arguments[k] for k in ("platform", "machine_rate", "margin", "packaging")
              if arguments.get(k) not in (None, "")}
    if wanted:
        return run_as_tool(context, "printshop.settings", wanted)
    return print_shop.say(context)


def _print_to_sell(context, arguments: dict) -> str:
    """Tool print_to_sell: what he can make and sell from his printer (core/print_sell.say)."""
    from core import print_sell

    return print_sell.say(context)


def _print_catalog(context, arguments: dict) -> str:
    """Tool print_catalog: what MIA can make and print (homestead first, or one area); with an item, that part made at
    his sizes in his prints folder (printcatalog.make, at once: files of his own, deletable); with a need in his words
    instead of a part's name, the part that answers it at the size he said (core/print_catalog.suggest)."""
    from core import print_catalog
    from core.actions import run_as_tool

    arguments = arguments or {}
    wanted = str(arguments.get("item") or "").strip()
    if not wanted:
        area = str(arguments.get("area") or "").lower()
        return print_catalog.say(context, area if area in dict(print_catalog.AREAS) else "")
    item = print_catalog.named(wanted)
    sizes = arguments.get("sizes") if isinstance(arguments.get("sizes"), dict) else {}
    if item is None:  # a need, said in his words: the part that answers it (Jarvis round 20)
        found = print_catalog.suggest(wanted)
        if found is None:
            return f"I don't have a part for \"{wanted}\" yet. " + print_catalog.say(context)
        item, sizes = found["item"], {**found["sizes"], **sizes}
        made = run_as_tool(context, "printcatalog.make", {"item": item.id, "sizes": sizes})
        return f"A {item.name.lower()} would do it: {found['why']} {made}"
    return run_as_tool(context, "printcatalog.make", {"item": item.id, "sizes": sizes})


def register_printer_actions(registry: AssistantActionRegistry) -> None:
    """Registers printer_status, print_files, printer_print, printer_control, print_queue, filament, filament_prices,
    print_shop, shelf_plan (what to print for stock from what sold, core/shelf_plan.py), listing_photo (a finished
    print's picture edited for a listing, core/print_photos.py), print_to_sell (what he can make and sell,
    core/print_sell.py) and print_catalog (its
    trigger phrases reach "import my Etsy orders" too, and its draft_on_etsy puts up a card)."""
    registry.register(AssistantAction(
        name="printer_status", domain="printer",
        description="What his 3D printer is doing: printing (how far, the layer, the time left), paused, finished, "
                    "failed or idle, the temperatures and the filament loaded, or why it can't be reached.",
        parameters={"type": "object", "properties": {}},
        handler=_printer_status,
        trigger_phrases=("the print going", "the printer doing", "print done", "print finished", "printer status",
                         "how's the print", "how is the print", "is the printer"),
    ))
    registry.register(AssistantAction(
        name="print_files", domain="printer",
        description="His sliced print files ready to print, newest first, each with its print time and grams.",
        parameters={"type": "object", "properties": {}},
        handler=_print_files,
        trigger_phrases=("what can i print", "print files", "ready to print", "files to print"),
    ))
    registry.register(AssistantAction(
        name="printer_print", domain="printer",
        description="Start printing one of his sliced print files on his 3D printer (a card for his yes).",
        parameters={"type": "object", "properties": {
            "file": {"type": "string", "description": "The print file's name, as he said it."}},
            "required": ["file"]},
        handler=_printer_print,
        trigger_phrases=("start printing", "start a print", "send it to the printer", "on the printer"),
    ))
    registry.register(AssistantAction(
        name="printer_control", domain="printer",
        description="Control the running print: pause, resume or stop it, turn the printer's light on or off, or set "
                    "the speed (silent, standard, sport, ludicrous).",
        parameters={"type": "object", "properties": {
            "what": {"type": "string", "description": "pause, resume, stop, light on, light off, silent, standard, "
                                                      "sport or ludicrous"}},
            "required": ["what"]},
        handler=_printer_control,
        trigger_phrases=("pause the print", "resume the print", "stop the print", "cancel the print",
                         "printer light", "print speed"),
    ))
    registry.register(AssistantAction(
        name="print_queue", domain="printer",
        description="His print queue: what's waiting and what's next (what=list); queue an open order's prints "
                    "(what=order, name=the order); queue prints of a product for stock (what=stock, name=the product, "
                    "pieces=how many pieces he said, or plates=how many prints); or start the next print (what=next, a "
                    "card for his yes).",
        parameters={"type": "object", "properties": {
            "what": {"type": "string", "description": "list, order, stock, next, or again (print another of "
                                                      "something printed before)"},
            "name": {"type": "string", "description": "the order's or product's name, as he said it"},
            "plates": {"type": "integer", "description": "how many prints, for stock (each makes the product's "
                                                       "pieces a print)"},
            "pieces": {"type": "integer", "description": "or how many pieces he wants, for stock"}}},
        handler=_print_queue,
        trigger_phrases=("print queue", "queue the prints", "queue prints", "print the next", "next print",
                         "for stock", "prints for", "print another", "print one more"),
    ))
    registry.register(AssistantAction(
        name="filament", domain="printer",
        description="His 3D printer filament: each spool's grams and days left at his pace, and what to reorder with "
                    "the price last seen.",
        parameters={"type": "object", "properties": {}},
        handler=_filament,
        trigger_phrases=("filament", "spools", "order filament"),
    ))
    registry.register(AssistantAction(
        name="filament_prices", domain="printer",
        description="Check the prices of his low filament spools now, on each spool's own product page (nothing is "
                    "bought), then say what to reorder.",
        parameters={"type": "object", "properties": {}},
        handler=_filament_prices,
        trigger_phrases=("filament prices", "price my filament", "check filament prices"),
    ))
    registry.register(AssistantAction(
        name="print_shop", domain="printer",
        description="His 3D printed products' cost a piece (material, printer time, his time, packaging) and the "
                    "price that covers it after the shop's fees at his margin; or set where he sells (etsy, shopify, "
                    "local), his printer's hourly rate, his margin or packaging a piece; or draft a post about one "
                    "product for him to share (post=its name); or bring in his Etsy sales (import_orders=true); or "
                    "draft a product's listing on his Etsy shop for him to publish (draft_on_etsy=its name).",
        parameters={"type": "object", "properties": {
            "platform": {"type": "string", "description": "etsy, shopify or local"},
            "machine_rate": {"type": "number", "description": "the printer's cost an hour"},
            "margin": {"type": "number", "description": "margin in percent"},
            "packaging": {"type": "number", "description": "packaging cost a piece"},
            "post": {"type": "string", "description": "a product to draft a post about, as he named it"},
            "import_orders": {"type": "boolean", "description": "true to bring in his Etsy sales from the orders "
                                                                "file he downloaded"},
            "draft_on_etsy": {"type": "string", "description": "a product to draft as a listing on his Etsy shop, as "
                                                               "he named it"}}},
        handler=_print_shop,
        trigger_phrases=("print shop", "printed products", "price my prints", "sell on etsy", "my margin",
                         "what should i charge for", "etsy orders", "import my orders"),
    ))
    registry.register(AssistantAction(
        name="listing_photo", domain="printer",
        description="Make a listing photo from the last finished print's picture: colour, levels, a square crop, "
                    "sharpened, saved in his prints folder (nothing is posted).",
        parameters={"type": "object", "properties": {}},
        handler=_listing_photo,
        trigger_phrases=("listing photo", "photo of the print", "picture of the print", "photo for the listing",
                         "edit the photo"),
    ))
    registry.register(AssistantAction(
        name="shelf_plan", domain="printer",
        description="What to print for stock: each printed product's sales over eight weeks, how many to keep on the "
                    "shelf, what's on hand and how many prints are short.",
        parameters={"type": "object", "properties": {}},
        handler=_shelf_plan,
        trigger_phrases=("print for stock", "for the shelf", "keep on the shelf", "print for the shelf"),
    ))
    registry.register(AssistantAction(
        name="print_to_sell", domain="printer",
        description="What he can make and sell from his 3D printer: what already sells, his printed products' prices, "
                    "and the catalog parts homesteaders buy with their plastic cost.",
        parameters={"type": "object", "properties": {}}, handler=_print_to_sell,
        trigger_phrases=("sell from my printer", "sell from my 3d printer", "print to sell", "prints to sell",
                         "make and sell with my printer", "sell with my 3d printer"),
    ))
    registry.register(AssistantAction(
        name="print_catalog", domain="printer",
        description="What MIA can make and print, homestead first: hoop house film clips, seed pots, plant labels, a "
                    "twine winder, a seed dibber, an egg rack, pipe wall clips, tool hooks, a sensor enclosure, a "
                    "spacer. With item (and sizes in mm, e.g. {\"pipe\": 23.4}), that part is made at his sizes and "
                    "sliced in his prints folder.",
        parameters={"type": "object", "properties": {
            "item": {"type": "string", "description": "the part to make as he named it, or the problem it should "
                                                      "solve in his words (\"the hose keeps falling off the post\"); "
                                                      "empty to list"},
            "area": {"type": "string", "description": "greenhouse, garden, chickens, water, workshop or electronics"},
            "sizes": {"type": "object", "description": "its sizes by name (pipe, width, diameter, height, length...)"}}},
        handler=_print_catalog,
        trigger_phrases=("what can you print", "print catalog", "things to print", "make me a", "print for the "
                         "homestead", "useful prints", "print something", "could i print", "can you print",
                         "keeps falling", "blows loose"),
    ))

