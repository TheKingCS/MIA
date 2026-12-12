/*
 * maker.js — the Maker Desk (claude, 2026-12-09; laid out after Zac's concept pictures 2026-12-10;
 * docs/future/MAKER_BUSINESS_OS_PLAN.md section 7).
 * Draws MIA.makerDesk(id, days) (core/maker_desk.desk): seven tabs, Today, Make, Products, Sell, Marketing, Events and
 * Business, each with its three numbers, its own cards, lists and things to ask MIA. Today is the greeting, Needs Your
 * Attention (the first three, View All for the rest), Your Workshop, MIA's Suggestion and what customers are saying;
 * Make has Projects (each build's steps ticked with craft.step), Recipes and Materials; Products is a filterable,
 * searchable card grid; Events a card per event coming; Business has Analytics (a range picker, four numbers against
 * the period before, the sales line, the channel ring, top products, activity and insights, the charts drawn here as
 * SVG from core's numbers), Finances and Reports. The tab and sub-tab are kept in the address (#make/recipes), so a
 * row on Today links straight to its tab and the phone's bottom bar switches tabs without reloading.
 * Marketing also holds the content library (Zac: "a button in marketing for add photo/video... tag those uploads to a
 * specific craft... all the crafts able to be opened like a folder"): Add Photo/Video uploads files tagged to a craft
 * (/api/maker/content/upload), Content shows a folder per craft, and a folder shows its photos and clips with what the
 * studio made from them. Edit For Selling, Tag, Remove and Make A Post are actions (core/content_actions.py).
 * Formatting only: every number, sentence and list is assembled in core.
 */
(function () {
  "use strict";
  /** "1 photo", "3 photos": a count with its noun in the right number. */
  function count(n, noun) {
    return n + " " + noun + (n === 1 ? "" : "s");
  }
  const { el, act, form } = MIAShell;
  const $ = (id) => document.getElementById(id);
  const id = new URLSearchParams(location.search).get("id") || "";
  let page = null;
  let tab = "today";        // the tab shown
  let sub = "";             // its sub-tab ("" its first)
  let days = 30;            // Business Analytics' range
  let needsAll = false;     // Today's Needs Your Attention opened to the whole list
  let filter = "all";       // Products' filter
  let query = "";           // Products' search
  let openFolder = null;   // the craft folder open in Marketing (its product id; "" is Not tagged yet), or null
  let folderData = null;
  const picked = new Set();  // items chosen for a post

  // Reads the tab and sub-tab from the address ("#make/recipes").
  function fromHash() {
    const [t, s] = (location.hash || "#today").slice(1).split("/");
    tab = t || "today";
    sub = s || "";
  }
  fromHash();

  const glyph = (name) => el("span", { class: "maker-ico", "aria-hidden": "true" },
    (window.MIAIcons && MIAIcons.svg(name)) || "");
  const section = (title, actions, ...body) =>
    el("section", { class: "glass money-section" }, el("div", { class: "sect" }, el("h2", {}, title), actions), ...body);
  // A card on the board: its icon and title, what's on its right (View All, a button), its body.
  const card = (icon, title, actions, cls, ...body) =>
    el("section", { class: "glass money-section maker-card" + (cls ? " " + cls : "") },
      el("div", { class: "sect" }, el("h2", {}, icon ? glyph(icon) : null, title), actions), ...body);
  const empty = (text) => el("p", { class: "empty" }, text);
  const small = (label, onclick, ghost) =>
    el("button", { type: "button", class: "btn btn-small" + (ghost ? " btn-ghost" : ""), onclick }, label);
  const ask = (label, phrase, ghost) => small(label, () => MIAShell.talk(true, phrase), ghost);
  // A row: its title, sub and more lines (a post's sites, a site's numbers); a note is a plain sentence, not a row.
  const row = (r) => {
    if (r.note) return el("p", { class: "maker-note" }, r.title);
    const body = el("div", {}, el("div", { class: "row-title" }, r.title), r.sub ? el("div", { class: "row-sub" }, r.sub) : null,
      ...(r.lines || []).map((line) => el("div", { class: "row-sub row-line" }, line)));
    const right = r.right ? el("span", { class: "chip" + (r.tone === "bad" ? " chip-bad" : r.tone === "soon" ? " chip-soon" : "") }, r.right) : null;
    if (r.link && r.link.startsWith("#")) {
      return el("button", { type: "button", class: "row money-row row-link", onclick: () => go(r.link.slice(1)) }, body, right,
        el("span", { class: "maker-chev", "aria-hidden": "true" }, "›"));
    }
    return el("div", { class: "row money-row" }, body, right);
  };
  const rows = (list, emptyText) => list.length ? el("div", { class: "rows" }, list.map(row)) : (emptyText ? empty(emptyText) : null);
  const askChips = (phrases) => phrases && phrases.length ? el("div", { class: "row-buttons" },
    phrases.map((p) => el("button", { type: "button", class: "btn btn-ghost btn-small", onclick: () => MIAShell.talk(true, p) }, "“" + p + "”"))) : null;
  // A photo from the content library, fetched with the session (MIA.image), else a quiet placeholder.
  function photo(url, cls, icon) {
    const box = el("div", { class: (cls || "maker-photo") + " maker-photo-none" }, glyph(icon || "workshop"));
    if (url) MIA.image(url).then((src) => { if (src) box.replaceWith(el("img", { class: cls || "maker-photo", src, alt: "" })); });
    return box;
  }
  const change = (c) => c ? el("span", { class: "maker-change " + c.dir }, c.text) : null;

  function go(next) {
    const [t, s] = next.split("/");
    tab = t;
    sub = s || "";
    openFolder = null;
    needsAll = false;
    history.replaceState(null, "", location.pathname + location.search + "#" + next);
    draw();
    window.scrollTo(0, 0);
  }

  // ---------------------------------------------------------------- the content library

  const crafts = () => (current().content || {}).crafts || [];
  const current = () => page.tabs.find((t) => t.id === tab) || page.tabs[0];

  async function pickCraft(title, nextLabel) {
    return form(title, [
      { name: "product_id", label: "Craft", type: "pick", options: ["crafts"] },
      { name: "note", label: nextLabel || "Note (what it shows)", type: "text" },
    ], { product_id: openFolder || "" }, { crafts: crafts().map((c) => ({ id: c.product_id, name: c.name })) });
  }

  // Add Photo/Video: choose files, then the craft they're of; each file goes up on its own.
  function addMedia() {
    const input = el("input", { type: "file", accept: "image/*,video/*", multiple: true, hidden: true });
    input.onchange = async () => {
      const files = Array.from(input.files || []);
      input.remove();
      if (!files.length) return;
      const v = await pickCraft(files.length === 1 ? "Add " + files[0].name : "Add " + files.length + " files");
      if (!v) return;
      const limit = ((current().content || {}).max_mb || 200) * 1024 * 1024;
      let added = 0;
      for (const f of files) {
        if (f.size > limit) { MIAShell.say(f.name + " is too big to add."); continue; }
        try {
          MIAShell.say("Adding " + f.name + "…");
          await MIA.upload("/api/maker/content/upload", f,
            { "X-Product": encodeURIComponent(v.product_id || ""), "X-Note": encodeURIComponent(v.note || "") });
          added += 1;
        } catch (e) { MIAShell.say(f.name + ": " + e.message); }
      }
      if (added) MIAShell.say("Added " + added + " to " + (crafts().find((c) => c.product_id === v.product_id) || { name: "Not tagged yet" }).name + ".");
      await reload();
      if (openFolder !== null) await open(openFolder);
    };
    document.body.append(input);
    input.click();
  }

  function thumb(url, kind) {
    const box = el("div", { class: "maker-thumb" }, kind === "video" ? "🎬" : "🖼");
    if (url && kind === "photo") MIA.image(url).then((src) => { if (src) box.replaceWith(el("img", { class: "maker-thumb", src, alt: "" })); });
    return box;
  }

  function folders() {
    const list = (current().content || {}).folders || [];
    return list.length ? el("div", { class: "maker-grid" }, list.map((f) => el("button", { type: "button", class: "maker-tile",
      onclick: () => open(f.product_id) },
      thumb(f.cover, f.cover ? "photo" : ""),
      el("span", { class: "maker-tile-name" }, "📁 " + f.name),
      el("span", { class: "maker-tile-sub" }, count(f.photos, "photo") + " · " + count(f.videos, "clip") + " · " + count(f.posts, "post")),
      f.posted_on && f.posted_on.length ? el("span", { class: "maker-tile-sub" }, "On " + f.posted_on.join(", ")
        + (f.reach != null ? " · reached " + f.reach : "")) : null)))
      : empty("No crafts yet. Add products in the Workshop, then their photos here.");
  }

  async function open(productId) {
    openFolder = productId;
    picked.clear();
    try { folderData = await MIA.makerFolder(productId); } catch (e) { MIAShell.say(e.message); openFolder = null; }
    draw();
  }

  // A post's numbers in a line ("120 reach · 14 likes · 3 saves"), or why there are none.
  const LABELS = ["reach", "views", "likes", "comments", "shares", "saves", "clicks"];
  function numbersLine(pl) {
    if (pl.no_numbers) return pl.name + " doesn't give its numbers to apps";
    if (pl.status !== "posted") return pl.error || pl.status;
    const parts = LABELS.filter((k) => pl.numbers[k] != null).map((k) => pl.numbers[k] + " " + k);
    return parts.length ? parts.join(" · ") : "numbers come within a day";
  }

  // Where a post went, each platform a row: its status, its link, and its numbers.
  function postRows(p) {
    return p.platforms.map((pl) => el("div", { class: "row money-row" },
      el("div", {},
        el("div", { class: "row-title" }, pl.url ? el("a", { href: pl.url, target: "_blank", rel: "noopener" }, pl.name + " ↗") : pl.name),
        el("div", { class: "row-sub" }, numbersLine(pl))),
      el("span", { class: "chip" + (pl.status === "posted" ? "" : pl.status === "didn't go" ? " chip-bad" : " chip-soon") },
        pl.status + (pl.at && pl.status === "posted" ? " " + pl.at.slice(0, 10) : ""))));
  }

  function folderView() {
    const d = folderData;
    const tile = (it) => el("div", { class: "maker-tile" + (picked.has(it.item_id) ? " picked" : "") },
      el("button", { type: "button", class: "btn btn-ghost btn-small", "aria-pressed": String(picked.has(it.item_id)),
        onclick: () => { picked.has(it.item_id) ? picked.delete(it.item_id) : picked.add(it.item_id); draw(); } },
        picked.has(it.item_id) ? "✓ In The Post" : "Use In A Post"),
      thumb(it.url, it.kind),
      el("span", { class: "maker-tile-name" }, it.name),
      it.note ? el("span", { class: "maker-tile-sub" }, it.note) : null,
      el("span", { class: "maker-tile-sub" }, it.posted_on.length ? "Posted on " + it.posted_on.join(", ") : "Not posted yet"),
      it.posts.length ? el("details", {}, el("summary", {}, "Where it went (" + it.posts.length + ")"),
        el("div", { class: "rows" }, it.posts.flatMap(postRows))) : null,
      it.made.length ? el("div", { class: "maker-made" }, it.made.map((m) => {
        const img = el("span", { class: "maker-tile-sub" }, m.name);
        if (m.kind === "photo") MIA.image(m.url).then((src) => { if (src) img.replaceWith(el("img", { src, alt: m.name, title: m.name })); });
        return img;
      })) : null,
      el("div", { class: "row-buttons" },
        small(it.kind === "photo" ? "Edit For Selling" : "Cut For Posting", async () => {
          let params = { item_id: it.item_id };
          if (it.kind === "photo") {
            const v = await form("Edit For Selling", [{ name: "background", label: "Background", type: "choice",
              options: ["white", "transparent", "keep"] }], { background: "white" });
            if (!v) return;
            params.background = v.background;
          }
          if (await act({ kind: "content.studio", params })) open(openFolder);
        }),
        small("Tag", async () => {
          const v = await form("Move To A Craft", [{ name: "product_id", label: "Craft", type: "pick", options: ["crafts"] }],
            { product_id: openFolder || "" }, { crafts: crafts().map((c) => ({ id: c.product_id, name: c.name })) });
          if (v && await act({ kind: "content.tag", params: { item_id: it.item_id, product_id: v.product_id } })) { await reload(); open(openFolder); }
        }, true),
        small("Remove", async () => {
          if (await act({ kind: "content.remove", params: { item_id: it.item_id } })) { await reload(); open(openFolder); }
        }, true)));
    const makePost = picked.size ? small("Make A Post (" + picked.size + ")", async () => {
      if (await act({ kind: "content.post", params: { item_ids: Array.from(picked).join("\n"), product_id: openFolder } })) {
        picked.clear(); await reload(); open(openFolder);
      }
    }) : null;
    return [
      section("📁 " + d.name, el("div", { class: "row-buttons" },
        small("‹ All Crafts", () => { openFolder = null; draw(); }, true),
        small("Add Photo/Video", addMedia), makePost),
        d.items.length ? el("div", { class: "maker-grid" }, d.items.map(tile))
          : empty("Nothing in this folder yet. Press Add Photo/Video.")),
      d.posts.length ? section("Posts For " + d.name + " And How They Did", null,
        el("p", { class: "row-sub" }, d.totals.posted ? d.totals.posted + " posted on " + d.totals.where.join(", ")
          + (Object.keys(d.totals.numbers).length ? " · in all: " + LABELS.filter((k) => d.totals.numbers[k] != null).map((k) => d.totals.numbers[k] + " " + k).join(" · ") : "")
          : "Nothing posted yet."),
        ...d.posts.map((p) => el("div", { class: "glass maker-post" },
          el("div", { class: "row-title" }, "Post of " + p.created.slice(0, 10) + (p.status ? " · " + p.status : "")),
          p.sales ? el("div", { class: "row-sub" }, p.sales) : null,
          el("div", { class: "rows" }, postRows(p))))) : null,
    ];
  }

  // Connect a channel with his own app's keys: the keys once, then the channel's own sign-in page in a new tab.
  async function connect(c) {
    try {
      if (c.connected) {
        if (c.key === "meta") { await act({ kind: "meta.disconnect", params: {} }); }
        else { MIAShell.say((await MIA.channelForget(c.key)).said); }
        await reload(); draw(); return;
      }
      const fields = [{ name: "app_id", label: "App ID", type: "text", required: true },
        { name: "app_secret", label: "App secret", type: "password", required: true }];
      if (c.key === "pinterest") fields.push({ name: "sandbox_token", label: "Sandbox token (Trial access)", type: "password" });
      const v = await form("Connect " + c.name, fields, {});
      if (!v) return;
      MIAShell.say((await MIA.channelKeys(c.key, v)).said);
      const { url } = await MIA.channelConnect(c.key);
      window.open(url, "_blank", "noopener");
    } catch (e) { MIAShell.say(e.message); }
  }

  // After a Facebook sign-in that manages several Pages: the one MIA posts to.
  async function choosePage(c) {
    const v = await form("Which Page Does MIA Post To?", [{ name: "page_id", label: "Page", type: "pick", options: ["pages"], required: true }],
      {}, { pages: c.pages.map((p) => ({ id: p.id, name: p.name })) });
    if (!v) return;
    try { MIAShell.say((await MIA.channelPage(v.page_id)).said); } catch (e) { MIAShell.say(e.message); }
    await reload(); draw();
  }

  // ---------------------------------------------------------------- the pieces every tab has

  // The tab's three numbers, each with how it compares with the period before when that's known.
  function stats(t, cls) {
    return el("div", { class: "strip maker-stats" + (cls ? " " + cls : ""), role: "group", "aria-label": "Numbers" },
      t.numbers.map((n) => el("div", { class: "cell " + (n.tone || "") },
        el("span", { class: "n" }, n.n), el("span", { class: "t" }, n.t, n.change ? " " : null, change(n.change)))));
  }

  // A tab's sub-tabs (Make's Projects, Recipes, Materials; Business's Analytics, Finances, Reports).
  function subTabs(t) {
    const here = (t.sub.find((s) => s.id === sub) || t.sub[0]).id;
    return el("div", { class: "ptabs mini maker-sub", role: "tablist", "aria-label": t.title },
      t.sub.map((s) => el("button", { type: "button", role: "tab", "aria-selected": String(s.id === here),
        onclick: () => go(t.id + "/" + s.id) }, s.title)));
  }
  const currentSub = (t) => t.sub ? (t.sub.find((s) => s.id === sub) || t.sub[0]) : null;

  function lists(ls) {
    return ls.map((l) => section(l.title,
      l.link ? el("a", { class: "btn btn-ghost btn-small", href: l.link }, "Open ›") : null,
      rows(l.rows, l.empty)));
  }

  function chart(t) {
    if (!t.chart || !t.chart.months) return null;
    const top = Math.max(1, ...t.chart.months.map((m) => m.value));
    return section("Sales By Month", null,
      el("div", { class: "maker-chart", role: "img", "aria-label": t.chart.months.map((m) => m.label + " " + m.value).join(", ") },
        t.chart.months.map((m) => el("div", { class: "maker-bar", style: "height:" + Math.round((100 * m.value) / top) + "%" }))),
      el("div", { class: "maker-chart", style: "height:auto" }, t.chart.months.map((m) => el("span", { class: "maker-bar-label" }, m.label))));
  }

  // ---------------------------------------------------------------- Today

  function today(t) {
    const g = t.greeting;
    const needs = needsAll ? t.needs : t.needs.slice(0, 3);
    const w = t.workshop;
    const hello = el("section", { class: "glass money-section maker-card maker-hello" },
      el("p", { class: "maker-date" }, g.date),
      el("h2", { class: "maker-hi" }, g.hello),
      el("p", { class: "maker-line" }, g.line),
      stats(t, "maker-stats-in"));
    const attention = card("issues", "Needs Your Attention",
      t.needs.length > 3 ? small(needsAll ? "Show Less" : "View All (" + t.needs.length + ") →", () => { needsAll = !needsAll; draw(); }, true) : null,
      "", rows(needs, t.needs_empty));
    const workshop = card("workshop", "Your Workshop", null, "maker-workshop",
      w ? el("div", { class: "maker-build" },
        photo(w.cover, "maker-photo maker-build-photo"),
        el("div", { class: "maker-build-body" },
          el("div", { class: "row-title" }, w.name),
          el("div", { class: "row-sub" }, [w.status, w.recipe].filter(Boolean).join(" · ")),
          w.progress != null ? progress(w.progress, w.done + " of " + w.total + " steps") : null,
          w.next ? el("div", { class: "row-sub" }, "Next: " + w.next) : null,
          el("div", { class: "maker-card-foot" }, small("Continue →", () => go("make/projects")))))
        : el("div", {}, empty(t.workshop_empty), el("div", { class: "maker-card-foot" },
          el("a", { class: "btn btn-small", href: "workshop.html" }, "Open The Workshop →"))));
    const s = t.suggestion;
    const suggestion = card("mia", "MIA's Suggestion", null, "maker-suggest",
      el("p", { class: "maker-suggest-text" }, s.text),
      el("div", { class: "maker-card-foot" }, ask("Ask MIA", s.ask)));
    const saying = t.lists.map((l) => card("relationships", l.title, null, "maker-wide", rows(l.rows, l.empty)));
    return [el("div", { class: "maker-board" }, hello, attention, workshop, suggestion, ...saying)];
  }

  function progress(pct, label) {
    return el("div", { class: "maker-progress", role: "progressbar", "aria-valuenow": String(pct), "aria-valuemin": "0", "aria-valuemax": "100", "aria-label": label },
      el("div", { class: "maker-progress-bar" }, el("span", { style: "width:" + pct + "%" })),
      el("span", { class: "maker-progress-n" }, pct + "%"));
  }

  // ---------------------------------------------------------------- Make

  // A build under way: its photo, its recipe's steps (each ticked with craft.step), progress and what's next.
  function project(p) {
    return el("article", { class: "glass maker-project" },
      el("div", { class: "maker-project-head" },
        photo(p.cover, "maker-photo maker-project-photo"),
        el("div", {}, el("div", { class: "row-title" }, p.name),
          el("div", { class: "row-sub" }, [p.status, p.recipe].filter(Boolean).join(" · ")))),
      p.steps.length ? el("ul", { class: "maker-steps" }, p.steps.map((s) => el("li", {},
        el("button", { type: "button", class: "maker-tick" + (s.done ? " done" : ""), "aria-pressed": String(s.done),
          title: s.done ? "Untick" : "Done",
          onclick: async () => { if (await act({ kind: "craft.step", params: { job_id: p.id, index: s.index } })) { await reload(); draw(); } } },
          s.done ? "✓" : ""),
        el("span", { class: s.done ? "maker-step-done" : "" }, s.text))))
        : el("p", { class: "row-sub" }, "No steps written for this build. Add them to its recipe in the Workshop."),
      p.progress != null ? progress(p.progress, p.done + " of " + p.total + " steps") : null,
      p.next ? el("p", { class: "maker-next" }, el("b", {}, "Next Up: "), p.next) : null,
      el("div", { class: "maker-card-foot" }, el("a", { class: "btn btn-small btn-ghost", href: "workshop.html" }, "View In Workshop →")));
  }

  function make(t) {
    const s = currentSub(t);
    const parts = [subTabs(t)];
    if (s.id === "projects") {
      parts.push(t.projects.length ? el("div", { class: "maker-cards" }, t.projects.map(project)) : section("Projects", null, empty(t.projects_empty)));
    }
    parts.push(...lists(s.lists));
    return parts;
  }

  // ---------------------------------------------------------------- Products

  function products(t) {
    const shown = () => t.products.filter((p) => (filter === "all" || p.state === filter)
      && (!query || p.name.toLowerCase().includes(query.toLowerCase())));
    const grid = el("div", { class: "maker-products" });
    const fill = () => {
      const list = shown();
      grid.replaceChildren(...(list.length ? list.map((p) => el("article", { class: "glass maker-product" },
        photo(p.cover, "maker-photo maker-product-photo", "business"),
        el("div", { class: "maker-product-body" },
          el("div", { class: "row-title" }, p.name),
          p.price ? el("div", { class: "maker-price" }, p.price) : null,
          el("span", { class: "maker-stock " + p.state }, p.stock_label),
          el("div", { class: "row-sub" }, p.where))))
        : [empty(t.products.length ? "No product matches." : t.products_empty)]));
    };
    const chips = el("div", { class: "ptabs mini maker-filters", role: "tablist", "aria-label": "Show" },
      t.filters.map((f) => el("button", { type: "button", role: "tab", "aria-selected": String(f.id === filter),
        onclick: () => { filter = f.id; draw(); } }, f.title + " (" + f.count + ")")));
    const search = el("input", { type: "search", class: "maker-search", placeholder: "Search products…", "aria-label": "Search products", value: query });
    search.addEventListener("input", () => { query = search.value; fill(); });
    fill();
    return [card("business", "Products", el("a", { class: "btn btn-small", href: "workshop.html" }, "+ Add Product"), "",
      el("div", { class: "maker-toolbar" }, chips, search), grid)];
  }

  // ---------------------------------------------------------------- Events

  function events(t) {
    const cards = t.events.map((e) => el("article", { class: "glass maker-event" },
      el("div", { class: "maker-event-date" }, glyph("calendar"), el("span", {}, e.when)),
      el("div", { class: "row-title" }, e.link ? el("a", { href: e.link, target: "_blank", rel: "noopener" }, e.name + " ↗") : e.name),
      el("div", { class: "row-sub" }, [e.kind, e.where].filter(Boolean).join(" · ")),
      el("span", { class: "chip" }, e.status),
      e.bringing.length ? el("div", { class: "maker-event-list" }, el("b", {}, "Bringing"), el("ul", {}, e.bringing.map((b) => el("li", {}, b)))) : null,
      e.lessons.length ? el("div", { class: "maker-event-list" }, el("b", {}, "From last time"), el("ul", {}, e.lessons.map((b) => el("li", {}, b)))) : null));
    return [card("calendar", "Events", ask("+ New Event", t.new_event), "",
      cards.length ? el("div", { class: "maker-cards" }, cards) : empty(t.events_empty))];
  }

  // ---------------------------------------------------------------- Business: Analytics

  const NS = "http://www.w3.org/2000/svg";
  function svg(tag, attrs, ...children) {
    const node = document.createElementNS(NS, tag);
    Object.entries(attrs || {}).forEach(([k, v]) => node.setAttribute(k, v));
    children.flat().forEach((c) => c && node.append(c));
    return node;
  }

  // Sales Overview: this period and the one before as two lines over the same days.
  function lineChart(o) {
    const W = 600, H = 200, L = 44, B = 22, T = 8;
    const n = o.now.length;
    const top = o.top || 1;
    const x = (i) => L + (n > 1 ? (i * (W - L - 6)) / (n - 1) : 0);
    const y = (v) => T + (H - T - B) * (1 - v / top);
    const path = (vals) => vals.map((v, i) => (i ? "L" : "M") + x(i).toFixed(1) + " " + y(v).toFixed(1)).join(" ");
    const ticks = [0, 0.5, 1].map((f) => svg("g", {},
      svg("line", { x1: L, x2: W, y1: y(top * f), y2: y(top * f), class: "maker-grid-line" }),
      svg("text", { x: L - 6, y: y(top * f) + 4, "text-anchor": "end", class: "maker-axis" }, document.createTextNode(f === 1 ? o.top_text : f === 0 ? "0" : ""))));
    const every = Math.max(1, Math.ceil(n / 5));
    const labels = o.labels.map((l, i) => (i % every === 0 || i === n - 1) && !(i !== n - 1 && n - 1 - i < every / 2)
      ? svg("text", { x: x(i), y: H - 4, "text-anchor": i === 0 ? "start" : i === n - 1 ? "end" : "middle", class: "maker-axis" }, document.createTextNode(l)) : null);
    const area = path(o.now) + " L" + x(n - 1).toFixed(1) + " " + y(0) + " L" + x(0).toFixed(1) + " " + y(0) + " Z";
    return svg("svg", { viewBox: "0 0 " + W + " " + H, class: "maker-line-chart", role: "img",
      "aria-label": "Sales by " + o.by + ": this period " + o.now.join(", ") + "; the period before " + o.before.join(", ") },
      ...ticks, ...labels,
      svg("path", { d: area, class: "maker-area" }),
      svg("path", { d: path(o.before), class: "maker-line before" }),
      svg("path", { d: path(o.now), class: "maker-line now" }),
      n <= 31 ? o.now.map((v, i) => svg("circle", { cx: x(i), cy: y(v), r: 2.6, class: "maker-dot" })) : null);
  }

  // Sales by Channel: a ring, each channel its share, the total in the middle.
  function donut(a) {
    const R = 54, C = 2 * Math.PI * R;
    let at = 0;
    const arcs = a.channels.map((c, i) => {
      const len = (c.share / 100) * C;
      const arc = svg("circle", { cx: 70, cy: 70, r: R, class: "maker-ring c" + ((i % 6) + 1),
        "stroke-dasharray": len.toFixed(2) + " " + (C - len).toFixed(2), "stroke-dashoffset": (-at).toFixed(2) });
      at += len;
      return arc;
    });
    return svg("svg", { viewBox: "0 0 140 140", class: "maker-donut", role: "img",
      "aria-label": a.channels.map((c) => c.name + " " + c.money + " (" + c.share + "%)").join(", ") },
      svg("circle", { cx: 70, cy: 70, r: R, class: "maker-ring-bg" }), ...arcs,
      svg("text", { x: 70, y: 70, "text-anchor": "middle", class: "maker-donut-n" }, document.createTextNode(a.total)),
      svg("text", { x: 70, y: 88, "text-anchor": "middle", class: "maker-axis" }, document.createTextNode("Total")));
  }

  function analytics(a) {
    const range = el("div", { class: "ptabs mini maker-range", role: "tablist", "aria-label": "Range" },
      a.ranges.map((r) => el("button", { type: "button", role: "tab", "aria-selected": String(r.days === a.days),
        onclick: async () => { days = r.days; await reload(); draw(); } }, r.title)));
    const kpis = el("div", { class: "maker-kpis" }, a.kpis.map((k) => el("div", { class: "glass maker-kpi" },
      el("span", { class: "maker-kpi-n" }, k.value),
      change(k.change),
      el("span", { class: "maker-kpi-t" }, k.label),
      k.note ? el("span", { class: "maker-kpi-note" }, k.note) : null)));
    const overview = card("income", "Sales Overview", null, "maker-span2",
      a.overview.now.some((v) => v) || a.overview.before.some((v) => v) ? lineChart(a.overview) : empty("No sales in this range or the one before."),
      el("div", { class: "maker-legend" }, el("span", { class: "now" }, "This period"), el("span", { class: "before" }, "Period before")));
    const channels = card("budget", "Sales by Channel", null, "",
      a.channels.length ? el("div", { class: "maker-channels" }, donut(a),
        el("ul", { class: "maker-channel-list" }, a.channels.map((c, i) => el("li", {},
          el("i", { class: "maker-key c" + ((i % 6) + 1) }), el("span", {}, c.name),
          el("b", {}, c.money), el("small", {}, c.share + "%")))))
        : empty("No sales in this range."));
    const top = card("reward_shop", "Top Products", null, "",
      a.top.length ? el("div", { class: "rows" }, a.top.map((p) => el("div", { class: "row money-row maker-top-row" },
        el("div", {}, el("div", { class: "row-title" }, p.item), el("div", { class: "row-sub" }, p.pieces)),
        el("div", { class: "maker-right" }, el("b", {}, p.money), change(p.change))))) : empty("Nothing sold in this range."));
    const activity = card("inbox", "Recent Activity", null, "",
      a.activity.length ? el("ul", { class: "maker-feed" }, a.activity.map((x) => el("li", { class: "maker-feed-" + x.kind },
        el("div", {}, el("div", { class: "row-title" }, x.title), el("div", { class: "row-sub" }, [x.sub, x.when].filter(Boolean).join(" · "))),
        x.right ? el("b", {}, x.right) : null))) : empty("Nothing yet in this range."));
    const insights = card("good_news", "Insights & Recommendations", null, "",
      a.insights.length ? el("div", { class: "maker-insights" }, a.insights.map((i) => el("div", { class: "maker-insight" },
        el("div", { class: "row-title" }, i.title), el("p", { class: "row-sub" }, i.text))))
        : empty("Ideas come once there are a few sales to read."));
    return [el("div", { class: "maker-analytics-head" }, range),
      kpis, el("div", { class: "maker-board maker-board-3" }, overview, channels, top, activity, insights)];
  }

  function business(t) {
    const s = currentSub(t);
    const parts = [subTabs(t)];
    if (s.id === "analytics") parts.push(...analytics(t.analytics));
    if (s.id === "reports") parts.push(chart(t));
    parts.push(...lists(s.lists));
    return parts;
  }

  // ---------------------------------------------------------------- Marketing (as it was) and the frame

  function marketing(t) {
    const parts = [];
    const shared = (t.content || {}).shared || [];
    if (shared.length) {
      parts.push(section("Shared From Your Phone", null, el("div", { class: "rows" }, shared.map((s) => el("div", { class: "row money-row" },
        el("div", {}, el("div", { class: "row-title" }, s.names.join(", ")), el("div", { class: "row-sub" }, s.received)),
        small("File Under A Craft", async () => {
          const v = await pickCraft("File " + s.names.length + " file(s)");
          if (v && await act({ kind: "content.from_inbox", params: { inbox_item_id: s.inbox_item_id, product_id: v.product_id, note: v.note } })) { await reload(); draw(); }
        }))))));
    }
    parts.push(section("Upload Media for Content", el("div", { class: "row-buttons" }, small("Add Photo/Video", addMedia)), folders()));
    parts.push(...lists(t.lists));
    parts.push(section("Customers Waiting On You", null, t.customers.length ? el("div", { class: "rows" }, t.customers.map((c) =>
      el("div", { class: "row money-row" },
        el("div", {}, el("div", { class: "row-title" }, c.title), el("div", { class: "row-sub" }, c.where)),
        el("div", { class: "row-buttons" },
          small("Draft Reply", () => act({ kind: "engagement.draft_reply", params: { item_id: c.id } })),
          small("Done", async () => { if (await act({ kind: "engagement.handled", params: { item_id: c.id, how: "answered" } })) { await reload(); draw(); } }, true)))))
      : empty("No customer is waiting on an answer. Ask “what are customers saying?” for everything.")));
    parts.push(section("Channels", null, el("div", { class: "rows" }, t.connections.map((c) => el("div", { class: "row money-row" },
      el("div", {}, el("div", { class: "row-title" }, c.name), el("div", { class: "row-sub" }, c.how + (c.detail ? " · " + c.detail : "")),
        c.callback && !c.connected ? el("div", { class: "row-sub" }, "Redirect address to register: " + c.callback) : null),
      el("div", { class: "row-buttons" },
        el("span", { class: "chip" + (c.connected ? "" : " chip-soon") }, c.connected ? "Connected" : "Not connected"),
        c.pages && c.pages.length ? small("Choose Page", () => choosePage(c)) : null,
        c.key ? small(c.connected ? "Disconnect" : "Connect", () => connect(c), true) : null,
        c.page ? el("a", { class: "btn btn-ghost btn-small", href: c.page }, "Set Up ›") : null))))));
    return parts;
  }

  const DRAW = { today, make, products, events, business, marketing };

  function draw() {
    if (!page) return;
    const t = current();
    tab = t.id;
    $("tabs").replaceChildren(...page.tabs.map((x) => el("button", { type: "button", role: "tab",
      "aria-selected": String(x.id === t.id), onclick: () => go(x.id) }, x.title)));
    document.body.dataset.makerTab = t.id;
    if (t.id === "marketing" && openFolder !== null && folderData) {
      $("panel").replaceChildren(...folderView().filter(Boolean));
      return;
    }
    const parts = [];
    if (t.id !== "today") parts.push(stats(t));
    if (t.attention.length) parts.push(section("Needs Attention", null, el("div", { class: "rows" }, t.attention.map(row))));
    if (DRAW[t.id]) parts.push(...DRAW[t.id](t));
    if (t.id !== "today" && t.id !== "marketing") parts.push(...lists(t.lists));  // the lists under a tab's own cards
    if (t.ask && t.ask.length) parts.push(section("Ask MIA", null, askChips(t.ask)));
    $("panel").replaceChildren(...parts.filter(Boolean));
  }

  async function reload() {
    try { page = await MIA.makerDesk(id, days); } catch (e) { page = null; }
  }

  window.addEventListener("hashchange", () => { fromHash(); openFolder = null; needsAll = false; draw(); });

  MIAShell.start(async () => {
    await reload();
    if (!page) {
      $("panel").replaceChildren(empty("The Maker Desk couldn't be opened. "), el("a", { class: "btn btn-ghost btn-small", href: "businesses.html" }, "‹ Businesses"));
      return;
    }
    if (page.choose && page.choose.length) {  // opened with no business named and he has several: which one?
      $("panel").replaceChildren(section("Which business?", null, el("div", { class: "rows" }, page.choose.map((b) =>
        el("a", { class: "row money-row row-link", href: "maker.html?id=" + encodeURIComponent(b.id) },
          el("div", { class: "row-title" }, b.name))))));
      return;
    }
    days = page.days || days;
    document.title = page.name + " — Maker Desk";
    $("hero-name").textContent = page.name;
    $("desk-sub").textContent = "Maker Desk" + (page.type ? " · " + page.type : "");
    draw();
  });
})();

