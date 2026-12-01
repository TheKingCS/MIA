# The 3D print business, run by MIA

*Zac, 2026-11-30: "One thing I really want to prepare is MIA running and controlling all aspects of a 3D print
business. I want her to be able to connect with my printer and make prints and watch them (it's the Bambu Lab P1P),
help me order materials, set up the store, get sales, basically everything but package and ship."*

This answers WAITING_ON 0zr's printer: a **Bambu Lab P1P**, reached on his own network (LAN mode), never through
Bambu's cloud. It builds on what's there: parts made in code and sliced for the P1P (core/print_parts.py,
core/slicing.py), products with listings (core/product_manager.py), quotes, customers and orders
(core/business_book.py), jobs that consume materials and make products (core/job_manager.py), the business morning
(core/business_morning.py), her browser for store pages (core/browser.py, core/store_window.py) and drafts for his
press (email, never sent by her).

## What she does, and what stays his

| Part | MIA | Zac |
|---|---|---|
| The printer | Connects, reads its state, starts a print on his yes, watches it, pauses or stops it when asked, snapshots the camera, says when it finishes or fails | Clears the plate, loads filament |
| The print queue | Turns orders into print jobs, slices them, starts the next when the plate is clear, credits stock and marks the order ready to pack | Says the plate is clear |
| Materials | Counts filament from what prints use, says days left, makes the reorder list with prices compared | Presses Buy |
| The store | Drafts listings (title, description, tags, price from cost, photos) and keeps them true to stock | Opens the shop account, approves listings |
| Sales | Drafts posts, follow-ups, review requests and win-backs; brings orders in; the morning's business | Sends them |
| Packing and shipping | Says what's ready to pack | Packs and ships |

## Steps, in order

1. **The printer** (`core/bambu.py`): the P1P's local protocol with no new library. MQTT 3.1.1 over TLS on port 8883
   (user `bblp`, his access code) for its reports and commands, implicit FTPS on 990 to put a sliced .3mf on its card,
   and the camera's JPEG stream on 6000. Status (state, percent, time left, layer, temperatures, errors, the spool),
   pause, resume, stop, the light, start a sliced project. The access code is sealed (`printers.json` in
   core/at_rest.SEALED). A watcher every minute says a print finishing, failing or stopping for a problem
   (filament out, a clog), with a snapshot. A Printer page and voice ("how's the print going?", "pause the print").
   A simulated P1P speaks the same protocol for tests and for showing the page before the real one is reachable.
2. **The print queue** (`core/print_queue.py`): an order's product names its print file; the job is sliced (time,
   grams), queued, started on his press (or on a grant once earned), and when it finishes the product's stock goes up
   and the order says ready to pack. The filament each print used is counted.
3. **Materials**: filament spools as materials (type, colour, grams left), used by each print; days left at the
   recent pace; the reorder list priced at the stores he buys from (her browser reads; he presses Buy).
4. **The store**: a product's listing drafted from its real cost (filament grams, machine hours, his rate and margin),
   its photos (the camera's last frame of a finished print, or his), tags; exported for the shop he picks (Q to Zac:
   Etsy, Shopify or his own page). Stock kept true on the listing.
5. **Sales**: orders brought in (from the shop's order emails through core/email_inbox, or entered), the business
   desk's follow-ups (BUSINESS_DESK plan steps 3 to 6), posts drafted for new products, and the morning's business with
   the printer's day in it.

## Status (2026-11-30)

Built, each step reviewed by Fable and its findings fixed:

1. **The printer**: core/bambu.py (the protocol, one kept-open link per printer on its own thread, commands confirmed
   by the printer's reply or its state, each port's certificate pinned), core/bambu_sim.py (a P1P for tests),
   core/printer.py (setup, the page, the watcher, the actions), the Printer page (web/printer.html), a glasses card,
   voice (printer_status, print_files, printer_print, printer_control). Tested end to end against the simulator only:
   the real P1P waits on WAITING_ON 0zv.
2. **The print queue**: core/print_queue.py. An order's quantity is prints (each making the recipe's `makes`
   pieces), the way every workshop build counts; the watcher's count runs as MIA's own undoable change
   (printqueue.printed) under the grant check.
3. **Filament**: core/filament.py. Spools are materials in grams; days left at his pace; a reorder list; prices read
   only from each spool's own product page (its structured data, in his currency, one price only), buying left to
   him.
4. **The store**: core/print_shop.py. Cost a piece from his figures, the price that covers the shop's fees at his
   margin, the listing within Etsy's limits, Etsy's sheet to copy, Shopify's import file; and once his shop is
   connected, each listing drafted on Etsy itself on his yes (core/etsy_api.draft_listing: Etsy's best-fitting
   category, his shipping profile), for him to add photos and publish.
5. **Sales**: a post drafted from a product's records to share, the print shop in the morning briefing, and his
   Etsy sales brought in as orders from Etsy's own orders file (core/etsy_orders.py: from the Printer page, or "import
   my Etsy orders" from his newest download), ready to queue; and by themselves every 10 minutes once he connects his
   shop through Etsy's own API (core/etsy_api.py: his app's keys, Etsy's sign-in, read only; WAITING_ON 0zz).

**The shop is Etsy** (DEC-0297, Zac, 2026-11-30): prices are after Etsy's fees by default.

6. **The catalog** (Zac, 2026-11-30: "a catalog of parts and things she can print ... especially prints that would be
   useful for the homestead"): core/print_catalog.py, on the Printer page with a picture of each and by voice. Hoop
   house film clips, seed pots, plant labels, a twine winder, a seed dibber, an egg rack, pipe wall clips, tool hooks,
   the sensor enclosure and spacer. Each is made in code at his sizes, sliced, and put in his prints folder.

Next:
- More catalog parts as the homestead needs them (a chicken waterer's nipple mount, a seed tray insert, a feeder
  scoop), and threads and holes once the parts maker can cut, not just add.
- Orders arriving by themselves from Etsy's sale emails, once core/email_inbox.py lands (another session's); until
  then, Etsy's orders file brings them in.
- The business desk's follow-ups, review requests and win-backs (docs/future/BUSINESS_DESK_AND_DISTILLATION_PLAN.md
  steps 3 to 6), for printed products too.
- Photos for listings from the camera's frame of a finished print.
- The print queue learning from its history: which files fail, and real times against Bambu's estimates
  (work/loop_coverage.json `action:printqueue`).
- Undoing a queue action puts back only the entries it touched; prints counted since stay
  (core/print_queue.merge_on_undo, 2026-11-30).

## What he does once (WAITING_ON)

- On the P1P: Settings, Network: turn on **LAN Only** mode (and **Developer Mode** where the firmware shows it, which
  newer firmware needs for another program to start prints). Note the **Access Code** and the **IP address**; the
  **serial number** is under the device information. LAN-only mode stops Bambu's phone app reaching the printer
  through the cloud; Bambu Studio still reaches it on the same network.
- Tell MIA on the Printer page (or by voice: "my printer's IP is ...") and press Test.
- Pick the shop (step 4).
