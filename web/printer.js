/*
 * printer.js — the Printer page (claude, 2026-11-30; docs/future/PRINT_BUSINESS_PLAN.md step 1). Renders
 * MIA.printer() (core/printer.py): what his Bambu printer is doing, pause, resume and stop, the light and the
 * speed, the print queue (Print Next, Remove), orders waiting to be queued, the camera's frame, his sliced files
 * (Print, Queue or Print For Stock, and which recipe each makes), the filament, the shop (each printed product's
 * cost and price, a listing drafted, copied for Etsy or exported for Shopify, a post to share), recent prints, and
 * setting the printer up. Every change is an
 * action (MIAShell.act) except the setup, whose access code goes only to /api/printer/setup. Nothing is worked out
 * here; while a print runs the page reads again every 20 seconds, never while he's typing in a form.
 */
(function () {
  "use strict";
  const { el } = MIAShell;
  const $ = (id) => document.getElementById(id);
  const section = (title, ...body) =>
    el("section", { class: "glass money-section" }, el("div", { class: "sect" }, el("h2", {}, title)), ...body);
  const btn = (label, cls, onclick, extra) => el("button", Object.assign({ type: "button", class: "btn " + cls, onclick }, extra || {}), label);
  const act = (kind, params) => MIAShell.act({ kind, params: params || {} });
  let timer = null;
  let shown = null;  // the camera picture's object URL, let go when a new one comes

  function strip(page) {
    const s = page.status;
    const cell = (n, t, cls) => el("div", { class: "cell " + (cls || "") }, el("span", { class: "n" }, n), el("span", { class: "t" }, t));
    const temp = (now, target) => now == null ? "—" : Math.round(now) + "°" + (target ? " / " + Math.round(target) + "°" : "");
    $("strip").replaceChildren(
      cell(s.state.charAt(0).toUpperCase() + s.state.slice(1), "Printer", s.state === "offline" || s.state === "failed" ? "warn" : page.busy ? "soon" : "ok"),
      cell(s.percent != null && page.busy ? s.percent + "%" : "—", s.minutes_left ? s.minutes_left + " min left" : "Progress"),
      cell(temp(s.nozzle, s.nozzle_target), "Nozzle"),
      cell(temp(s.bed, s.bed_target), "Bed"));
  }

  function now(page) {
    const s = page.status;
    const controls = [];
    if (s.state === "printing" || s.state === "preparing") controls.push(btn("Pause", "btn-amber", () => act("printer.pause")));
    if (s.state === "paused") controls.push(btn("Resume", "btn-green", () => act("printer.resume")));
    if (page.busy) controls.push(btn("Stop", "btn-ghost", () => act("printer.stop")));
    if (s.state !== "offline") controls.push(btn(s.light ? "Light Off" : "Light On", "btn-ghost", () => act("printer.light", { on: !s.light })));
    const speed = page.busy ? el("label", { class: "dim" }, "Speed ",
      el("select", { onchange: (e) => act("printer.speed", { speed: e.target.value }) },
        s.speed ? null : el("option", { value: "", selected: "" }, "—"),
        ["silent", "standard", "sport", "ludicrous"].map((v) => el("option", { value: v, selected: s.speed === v ? "" : null }, v)))) : null;
    return section("Now",
      el("p", {}, page.said),
      page.busy && s.percent != null ? el("progress", { max: "100", value: String(s.percent), "aria-label": "Print progress" }) : null,
      s.errors && s.errors.length ? el("p", { class: "warn" }, "The printer reports: " + s.errors.join(", ")) : null,
      controls.length ? el("div", { class: "row-buttons" }, controls, speed) : null);
  }

  function camera(page) {
    const img = el("img", { alt: "The printer's camera", class: "pr-camera", hidden: "" });
    const load = (fresh) => MIA.download("/api/printer/snapshot" + (fresh ? "?fresh=1" : "")).then((blob) => {
      if (shown) URL.revokeObjectURL(shown);
      shown = URL.createObjectURL(blob);
      img.src = shown;
      img.hidden = false;
    }).catch((e) => MIAShell.say(fresh ? (e.message || "No picture from the camera.") : ""));
    if (page.snapshot) load(false);
    return section("Camera", img,
      page.status.state !== "offline" ? el("div", { class: "row-buttons" }, btn("Take A Picture", "btn-ghost", () => load(true))) : null,
      !page.snapshot && page.status.state === "offline" ? el("p", { class: "dim" }, "Once the printer is reachable, its camera's picture shows here.") : null);
  }

  // The print queue (core/print_queue.py): what's waiting, Print Next (the printer's own yes), Remove.
  function queue(page) {
    const rows = page.queue.map((e) => el("div", { class: "row money-row" },
      el("div", {}, el("div", { class: "row-title" }, e.name),
        el("div", { class: "row-sub" }, e.printed + " of " + e.plates + " printed" + (e.failed ? " · " + e.failed + " failed" : "") +
          (e.status === "printing" ? " · on the printer" : ""))),
      e.status === "queued" || !page.busy ? btn("Remove", "btn-ghost btn-small", () => act("printqueue.remove", { entry_id: e.entry_id })) : null));
    const free = page.free;
    return section("Print queue",
      rows.length ? el("div", { class: "rows" }, rows) : el("p", { class: "dim" }, "Nothing waiting. Queue an order below, or a file for stock."),
      page.next ? el("div", { class: "row-buttons" }, btn("Print Next: " + page.next.name, "btn-amber", () => act("printqueue.next", { entry_id: page.next.entry_id }),
        free ? {} : { disabled: "" })) : null,
      page.next && !free ? el("p", { class: "dim" }, "Print Next is ready once the printer is free and the plate is clear.") : null);
  }

  function orders(page) {
    if (!page.orders.length) return null;
    return section("Orders to print", el("div", { class: "rows" }, page.orders.map((o) => el("div", { class: "row money-row" },
      el("div", {}, el("div", { class: "row-title" }, o.title), el("div", { class: "row-sub" },
        o.plates + (o.plates === 1 ? " print" : " prints") + " · " + o.pieces + " × " + o.recipe)),
      btn("Queue Prints", "btn-amber btn-small", () => act("printqueue.order", { order_id: o.order_id }))))));
  }

  // Which recipe a file makes (recipe.print_file), and prints of it for stock (printqueue.recipe) or plain (printqueue.file).
  function fileTools(page, f) {
    const makes = page.recipes.filter((r) => r.file === f.id);
    const pick = el("select", { "aria-label": "What " + f.name + " makes", onchange: (e) => {
      if (e.target.value) act("recipe.print_file", { recipe_id: e.target.value, file: f.id });
    } }, el("option", { value: "" }, makes.length ? "Makes: " + makes.map((r) => r.name).join(", ") : "Makes…"),
      page.recipes.filter((r) => r.file !== f.id).map((r) => el("option", { value: r.id }, r.name)));
    const queueIt = async () => {
      const each = makes.length && makes[0].makes > 1 ? " (each makes " + makes[0].makes + ")" : "";
      const v = await MIAShell.form("Queue " + f.name, [{ name: "plates", label: "How many prints" + each, type: "int", default: 1, required: true }]);
      if (!v) return;
      if (makes.length) act("printqueue.recipe", { recipe_id: makes[0].id, plates: v.plates });
      else act("printqueue.file", { file: f.id, plates: v.plates });
    };
    return [page.recipes.length ? pick : null, btn(makes.length ? "Print For Stock" : "Queue", "btn-ghost btn-small", queueIt)];
  }

  // Filament (core/filament.py): each spool's grams and days left, what to reorder with its price, a price check
  // on his ask (her window reads each spool's page), and a spool added as a workshop material (material.add).
  function filament(page) {
    const f = page.filament;
    const spools = f.spools.map((s) => el("div", { class: "row money-row" },
      el("div", {}, el("div", { class: "row-title" }, s.name),
        el("div", { class: "row-sub" }, s.grams + " g" + (s.days_left != null ? " · about " + s.days_left + " days at your pace" : "") +
          (s.low ? " · low: " + s.why : ""))),
      el("span", { class: "chip " + (s.low ? "chip-soon" : "chip-ok") }, s.low ? "Low" : "OK")));
    const order = f.reorder.rows.map((o) => el("div", { class: "row money-row" },
      el("div", {}, el("div", { class: "row-title" }, o.spools + " × " + o.name),
        el("div", { class: "row-sub" }, o.price_text + (o.store ? " at " + o.store : "") + (o.total_text ? " · " + o.total_text : ""))),
      o.url ? el("a", { class: "btn btn-amber btn-small", href: o.url, target: "_blank", rel: "noopener" }, "Buy") : null));
    const addSpool = async () => {
      const v = await MIAShell.form("Add A Spool", [
        { name: "name", label: "What it is (kind and colour, like PLA white)", type: "text", required: true },
        { name: "quantity_on_hand", label: "Grams on it", type: "number", default: 1000 },
        { name: "reorder_threshold", label: "Reorder at (grams)", type: "number", default: 250 },
        { name: "unit_cost", label: "Cost per gram", type: "number" },
        { name: "supplier", label: "Its product page (for prices)", type: "text" }]);
      if (v) act("material.add", Object.assign({ unit: "g" }, v));
    };
    const check = async () => {
      MIAShell.say("Reading the filament pages…");
      try { MIAShell.say((await MIA.filamentPrices()).said); } catch (e) { MIAShell.say(e.message); }
      MIAShell.refresh();
    };
    return section("Filament",
      spools.length ? el("div", { class: "rows" }, spools) : el("p", { class: "dim" }, "No spools yet. Add each one with its grams and product page; prints use them up as they finish."),
      order.length ? [el("h4", {}, "To reorder" + (f.reorder.total_text ? " · " + f.reorder.total_text : "")), el("div", { class: "rows" }, order)] : null,
      el("div", { class: "row-buttons" }, btn("Add A Spool", "btn-ghost", addSpool),
        f.spools.length ? btn("Check Prices", "btn-ghost", check) : null));
  }

  // The shop (core/print_shop.py): which shop, each printed product's cost and price, made a product, a listing
  // drafted on it (listing.add), copied for Etsy, or all of them as Shopify's import file.
  function shop(page) {
    const s = page.shop;
    if (!s.products.length && !page.recipes.length) return null;
    const settings = async () => {
      const v = await MIAShell.form("Your Shop", [
        { name: "platform", label: "Where you sell", type: "choice", options: s.platforms.map((p) => p.id), default: s.platform || "etsy" },
        { name: "machine_rate", label: "Printer's cost an hour (power and wear)", type: "number" },
        { name: "margin", label: "Margin (%)", type: "number" },
        { name: "packaging", label: "Packaging a piece", type: "number" }]);
      if (v) act("printshop.settings", v);
    };
    const copyEtsy = async (r) => {
      try { MIAShell.copy((await MIA.etsySheet(r.recipe_id)).text); MIAShell.say("Copied " + r.name + "'s listing for Etsy."); }
      catch (e) { MIAShell.say(e.message); }
    };
    const rows = s.products.map((r) => el("div", { class: "row money-row" },
      el("div", {}, el("div", { class: "row-title" }, r.title),
        el("div", { class: "row-sub" }, "Costs " + r.cost_text + " a piece" + (r.price_text ? " · " + r.price_text + " covers it on " + r.shop : "") +
          (r.his_price_text ? " · yours " + r.his_price_text + (r.his_margin != null ? " (" + r.his_margin + "%)" : "") : "") +
          (r.cost.not_counted.length ? " · not counted: " + r.cost.not_counted.map((n) => n.split(" (")[0]).join(", ") : "") +
          (r.listed.length ? " · listed on " + r.listed.map((l) => l.platform).join(", ") : "")),
        r.shelf ? el("div", { class: "row-sub" }, r.shelf.sold + " sold in 8 weeks · keep " + r.shelf.keep + " on the shelf, " +
          r.shelf.on_hand + " on hand" + (r.shelf.plates ? " · print " + r.shelf.plates + " for " + r.shelf.pieces + " pieces" : " · covered")) : null),
      el("div", { class: "row-buttons" },
        r.product_id ? btn("Draft Listing", "btn-ghost btn-small", () => act("listing.add", { product_id: r.product_id, platform: r.shop,
          price: r.his_price || r.price, status: "Inactive" }))
          : btn("Make It A Product", "btn-ghost btn-small", () => act("printshop.product", { recipe_id: r.recipe_id })),
        page.etsy && page.etsy.connected ? btn("Draft On Etsy", "btn-amber btn-small", () => act("printshop.etsy_draft", { recipe_id: r.recipe_id })) : null,
        r.shelf && r.shelf.plates ? btn("Print For Stock", "btn-amber btn-small", () => act("printqueue.recipe", { recipe_id: r.recipe_id, plates: r.shelf.plates })) : null,
        btn("Copy For Etsy", "btn-ghost btn-small", () => copyEtsy(r)),
        btn("Copy A Post", "btn-ghost btn-small", async () => {
          try { MIAShell.copy((await MIA.shopPost(r.recipe_id)).text); MIAShell.say("Copied a post about " + r.name + " to share."); }
          catch (e) { MIAShell.say(e.message); }
        }))));
    return section("Shop",
      el("p", { class: "dim" }, s.platform ? "Selling on " + s.platforms.find((p) => p.id === s.platform).name + ": " +
        s.platforms.find((p) => p.id === s.platform).fees + "." : "Pick where you sell; until then prices use Etsy's fees."),
      rows.length ? el("div", { class: "rows" }, rows) : el("p", { class: "dim" }, "Choose what a sliced file makes (Makes, above) and it shows here with its cost and price."),
      el("div", { class: "row-buttons" }, btn("Shop Settings", "btn-ghost", settings),
        // His Etsy sales (core/etsy_orders.py): the orders file he downloaded from Etsy, brought in as orders.
        rows.length ? el("label", { class: "btn btn-ghost" }, "Bring In Etsy Orders",
          el("input", { type: "file", accept: ".csv,text/csv", hidden: "", onchange: async (e) => {
            const file = e.target.files[0];
            if (!file) return;
            if (file.size > 1000000) { MIAShell.say("That file is too big to be an Etsy orders file."); return; }
            act("printshop.import_orders", { text: await file.text() });
          } })) : null,
        rows.length ? el("a", { class: "btn btn-ghost", href: "#", onclick: async (e) => {
          e.preventDefault();
          try {
            const blob = await MIA.download("/api/printer/shop.csv");
            const a = el("a", { href: URL.createObjectURL(blob), download: "printed-products.csv" });
            document.body.append(a); a.click(); a.remove();
          } catch (err) { MIAShell.say(err.message); }
        } }, "Export For Shopify") : null));
  }

  // His Etsy shop connected (core/etsy_api.py): his app's keys, then Etsy's own sign-in; then paid orders come in
  // by themselves every 10 minutes.
  function etsy(page) {
    const e = page.etsy || {};
    const keys = async () => {
      const v = await MIAShell.form("Your Etsy App", [
        { name: "keystring", label: "Keystring", type: "text", required: true },
        { name: "shared_secret", label: "Shared secret", type: "password", required: true }]);
      if (!v) return;
      try { MIAShell.say((await MIA.etsyKeys(v)).said); } catch (err) { MIAShell.say(err.message); }
      MIAShell.refresh();
    };
    const connect = async () => {
      try { window.open((await MIA.etsyConnect()).url, "_blank", "noopener"); MIAShell.say("Sign in on Etsy's page, then come back here."); }
      catch (err) { MIAShell.say(err.message); }
    };
    const forget = async () => {
      try { MIAShell.say((await MIA.etsyForget()).said); } catch (err) { MIAShell.say(err.message); }
      MIAShell.refresh();
    };
    return section("Etsy",
      el("p", { class: "dim" }, e.connected ? "Connected to " + (e.shop || "your shop") + ": paid orders come in by themselves" +
        (e.last_sync ? " (last checked " + new Date(e.last_sync).toLocaleString() + ")" : "") + "."
        : "Connect your Etsy shop and paid orders come in by themselves. On etsy.com/developers, create an app with this " +
          "callback address: " + (e.callback || "") + ". Then enter its keystring and shared secret here and press Connect To Etsy, " +
          "from MIA on this PC (Etsy sends you back to it)."),
      e.said ? el("p", { class: "dim" }, e.said) : null,
      el("div", { class: "row-buttons" },
        btn(e.has_keys ? "Change App Keys" : "Enter App Keys", "btn-ghost", keys),
        e.has_keys && !e.connected ? btn("Connect To Etsy", "btn-amber", connect) : null,
        e.has_keys ? btn("Disconnect", "btn-ghost", forget) : null));
  }

  // The print catalog (core/print_catalog.py): what MIA can make and print, homestead first, each with its picture;
  // Make It asks its sizes (defaults filled in) and makes the part sliced in his prints folder (printcatalog.make).
  // His finished prints' pictures (core/print_photos.py): each made a listing photo (white balance, levels, a square
  // crop, sharpened) in his prints folder on his press (printphoto.edit). Nothing is posted.
  function photos(page) {
    if (!page.photos || !page.photos.length) return null;
    return section("Listing photos",
      el("p", { class: "dim" }, "The printer keeps a picture when a print finishes. MIA can edit one for a listing or a post."),
      el("div", { class: "rows" }, page.photos.map((p) => el("div", { class: "row" },
        el("div", { class: "row-title" }, "Finished " + p.when),
        btn("Make A Listing Photo", "btn-ghost btn-small", () => act("printphoto.edit", { frame: p.frame }))))));
  }

  function catalog(page) {
    const areas = (page.catalog && page.catalog.areas) || [];
    if (!areas.length) return null;
    const makeIt = async (item) => {
      const v = await MIAShell.form(item.name, item.sizes.map((s) => ({ name: s.key,
        label: s.label + " (" + s.least + "–" + s.most + (s.unit === "mm" ? " mm" : s.unit) + ")", type: "number", default: s.default })));
      if (v) act("printcatalog.make", { item: item.id, sizes: v });
    };
    const card = (item) => {
      const picture = el("div", { class: "pr-picture", "aria-hidden": "true" });
      picture.innerHTML = item.picture || "";  // drawn in core (print_catalog.preview), never from outside
      return el("div", { class: "pr-item" }, picture,
        el("div", {}, el("div", { class: "row-title" }, item.name),
          el("div", { class: "row-sub" }, item.what),
          el("div", { class: "dim" }, "Print in " + item.material.split(" (")[0] + ". " + item.how),
          el("div", { class: "row-buttons" }, btn("Make It", "btn-amber btn-small", () => makeIt(item)))));
    };
    return section("Catalog: what MIA can print",
      el("p", { class: "dim" }, "Made at your sizes, sliced for your printer, and put in your prints folder: then Print, Queue, or choose what it makes to sell it."),
      areas.filter((a) => a.items.length).map((a) => [el("h4", {}, a.name), el("div", { class: "pr-catalog" }, a.items.map(card))]));
  }

  function recent(page) {
    if (!page.history.length) return null;
    return section("Recent prints", el("ul", { class: "gear-list" }, page.history.map((h) =>
      el("li", {}, (h.ok ? "✓ " : "✗ ") + h.name, el("span", { class: "dim" }, " · " + new Date(h.at).toLocaleString() +
        (h.seconds ? " · " + Math.round(h.seconds / 60) + " min" : ""))))));
  }

  function files(page) {
    const rows = page.files.map((f) => el("div", { class: "row money-row" },
      el("div", {}, el("div", { class: "row-title" }, f.name),
        el("div", { class: "row-sub" }, [f.time, f.grams ? f.grams + " g" : ""].filter(Boolean).join(" · ") || "sliced")),
      // A file a recipe makes prints through the queue (Print For Stock), so its pieces and filament are counted once.
      el("div", { class: "row-buttons" }, fileTools(page, f),
        page.recipes.some((r) => r.file === f.id) ? null : btn("Print", "btn-amber btn-small", () => act("printer.print", { file: f.id }),
          page.free ? {} : { disabled: "" }))));
    return section("Ready to print",
      rows.length ? el("div", { class: "rows" }, rows)
        : el("p", { class: "dim" }, "No sliced files yet. Save a sliced project (.3mf) from Bambu Studio in your prints folder" +
          (page.folder ? " (" + page.folder + ")" : "") + ", or ask MIA to make and slice a part."));
  }

  function setup(page) {
    const p = page.printer;
    const field = (label, name, value, type, hint) => el("label", { class: "form-row" }, el("span", {}, label),
      el("input", { name, value: value || "", type: type || "text", autocomplete: "off", placeholder: hint || "" }));
    const form = el("form", { class: "pr-setup", onsubmit: async (e) => {
      e.preventDefault();
      const data = Object.fromEntries(new FormData(form).entries());
      MIAShell.say("Testing the printer…");
      try { MIAShell.say((await MIA.printerSetup(data)).said); } catch (err) { MIAShell.say(err.message); }
      MIAShell.refresh();
    } },
      field("Name", "name", p ? p.name : "P1P", "text", "P1P"),
      field("IP address", "host", p ? p.host : "", "text", "192.168.1.50"),
      field("Serial number", "serial", p ? p.serial : "", "text", "on the printer's device information"),
      field("Access code", "access_code", "", "password", p && p.has_code ? "kept (type a new one to change it)" : "8 characters"),
      el("div", { class: "row-buttons" }, el("button", { type: "submit", class: "btn btn-amber" }, p ? "Save And Test" : "Add And Test"),
        p ? btn("Forget It", "btn-ghost", async () => { try { MIAShell.say((await MIA.printerForget()).said); } catch (err) { MIAShell.say(err.message); } MIAShell.refresh(); }) : null));
    return section(p ? "Your printer" : "Add your printer",
      el("p", { class: "dim" }, "On the printer: Settings, Network. Turn on LAN Only mode (and Developer Mode where it's offered), " +
        "then copy its IP address and Access Code here; the serial number is on its device information. " +
        "The access code is kept sealed on this computer."),
      p && p.fingerprint ? el("p", { class: "dim" }, "Connected before: MIA will only talk to this same printer at that address.") : null,
      form);
  }

  // A refresh while he's typing in the setup form (or has a menu open) waits, so nothing he typed is lost.
  const typing = () => { const a = document.activeElement; return !!(a && a.closest && a.closest("form, select")); };

  MIAShell.start(async () => {
    if (typing() && $("panel").childElementCount) {
      clearTimeout(timer);
      timer = setTimeout(() => MIAShell.refresh(), 5000);
      return;
    }
    const page = await MIA.printer();
    strip(page);
    $("panel").replaceChildren(...[now(page), queue(page), orders(page), camera(page), photos(page), files(page), catalog(page), filament(page), shop(page), etsy(page), recent(page), setup(page)].filter(Boolean));
    clearTimeout(timer);
    if (page.busy) timer = setTimeout(() => MIAShell.refresh(), 20000);
  });
})();
