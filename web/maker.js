/*
 * maker.js — the Maker Desk (claude, 2026-12-09; docs/future/MAKER_BUSINESS_OS_PLAN.md section 7).
 * Draws MIA.makerDesk(id) (core/maker_desk.desk): tabs in the order the work happens (Today, Make, Stock & Listings,
 * Sales, Marketing, Events, Statistics, Office), each the same shape: three numbers, what needs attention, lists, and
 * things to ask MIA. The tab is kept in the address (#marketing), so a row on Today links straight to its tab.
 * Marketing also holds the content library (Zac: "a button in marketing for add photo/video... tag those uploads to a
 * specific craft... all the crafts able to be opened like a folder"): Add Photo/Video uploads files tagged to a craft
 * (/api/maker/content/upload), Content shows a folder per craft, and a folder shows its photos and clips with what the
 * studio made from them. Edit For Selling, Tag, Remove and Make A Post are actions (core/content_actions.py).
 * Formatting only: every number and list is assembled in core.
 */
(function () {
  "use strict";
  const { el, act, form } = MIAShell;
  const $ = (id) => document.getElementById(id);
  const id = new URLSearchParams(location.search).get("id") || "";
  let page = null;
  let tab = (location.hash || "#today").slice(1);
  let openFolder = null;   // the craft folder open in Marketing (its product id; "" is Not tagged yet), or null
  let folderData = null;
  const picked = new Set();  // items chosen for a post

  const section = (title, actions, ...body) =>
    el("section", { class: "glass money-section" }, el("div", { class: "sect" }, el("h2", {}, title), actions), ...body);
  const empty = (text) => el("p", { class: "empty" }, text);
  const small = (label, onclick, ghost) =>
    el("button", { type: "button", class: "btn btn-small" + (ghost ? " btn-ghost" : ""), onclick }, label);
  // A row: its title, sub and more lines (a post's sites, a site's numbers); a note is a plain sentence, not a row.
  const row = (r) => {
    if (r.note) return el("p", { class: "maker-note" }, r.title);
    const body = el("div", {}, el("div", { class: "row-title" }, r.title), r.sub ? el("div", { class: "row-sub" }, r.sub) : null,
      ...(r.lines || []).map((line) => el("div", { class: "row-sub row-line" }, line)));
    const right = r.right ? el("span", { class: "chip" + (r.tone === "bad" ? " chip-bad" : r.tone === "soon" ? " chip-soon" : "") }, r.right) : null;
    if (r.link && r.link.startsWith("#")) {
      return el("button", { type: "button", class: "row money-row row-link", onclick: () => go(r.link.slice(1)) }, body, right);
    }
    return el("div", { class: "row money-row" }, body, right);
  };
  const askChips = (phrases) => phrases && phrases.length ? el("div", { class: "row-buttons" },
    phrases.map((p) => el("button", { type: "button", class: "btn btn-ghost btn-small", onclick: () => MIAShell.talk(true, p) }, "“" + p + "”"))) : null;

  function go(next) {
    tab = next;
    openFolder = null;
    history.replaceState(null, "", location.pathname + location.search + "#" + next);
    draw();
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
      el("span", { class: "maker-tile-sub" }, f.photos + " photo(s) · " + f.videos + " clip(s) · " + f.posts + " post(s)"),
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

  // ---------------------------------------------------------------- the tabs

  function strip(t) {
    $("strip").replaceChildren(...t.numbers.map((n) => el("div", { class: "cell " + (n.tone || "") },
      el("span", { class: "n" }, n.n), el("span", { class: "t" }, n.t))));
  }

  function chart(t) {
    if (!t.chart || !t.chart.months) return null;
    const top = Math.max(1, ...t.chart.months.map((m) => m.value));
    return section("Sales By Month", null,
      el("div", { class: "maker-chart", role: "img", "aria-label": t.chart.months.map((m) => m.label + " " + m.value).join(", ") },
        t.chart.months.map((m) => el("div", { class: "maker-bar", style: "height:" + Math.round((100 * m.value) / top) + "%" }))),
      el("div", { class: "maker-chart", style: "height:auto" }, t.chart.months.map((m) => el("span", { class: "maker-bar-label" }, m.label))));
  }

  function draw() {
    if (!page) return;
    const t = current();
    tab = t.id;
    $("tabs").replaceChildren(...page.tabs.map((x) => el("button", { type: "button", role: "tab",
      "aria-selected": String(x.id === t.id), onclick: () => go(x.id) }, x.title)));
    strip(t);
    if (t.id === "marketing" && openFolder !== null && folderData) {
      $("panel").replaceChildren(...folderView().filter(Boolean));
      return;
    }
    const parts = [];
    if (t.attention.length) parts.push(section("Needs Attention", null, el("div", { class: "rows" }, t.attention.map(row))));
    if (t.id === "marketing") {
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
    }
    parts.push(chart(t));
    t.lists.forEach((l) => parts.push(section(l.title,
      l.link ? el("a", { class: "btn btn-ghost btn-small", href: l.link }, "Open ›") : null,
      l.rows.length ? el("div", { class: "rows" }, l.rows.map(row)) : (l.empty ? empty(l.empty) : null))));
    if (t.customers) {
      parts.push(section("Customers Waiting On You", null, t.customers.length ? el("div", { class: "rows" }, t.customers.map((c) =>
        el("div", { class: "row money-row" },
          el("div", {}, el("div", { class: "row-title" }, c.title), el("div", { class: "row-sub" }, c.where)),
          el("div", { class: "row-buttons" },
            small("Draft Reply", () => act({ kind: "engagement.draft_reply", params: { item_id: c.id } })),
            small("Done", async () => { if (await act({ kind: "engagement.handled", params: { item_id: c.id, how: "answered" } })) { await reload(); draw(); } }, true)))))
        : empty("No customer is waiting on an answer. Ask “what are customers saying?” for everything.")));
    }
    if (t.connections) {
      parts.push(section("Channels", null, el("div", { class: "rows" }, t.connections.map((c) => el("div", { class: "row money-row" },
        el("div", {}, el("div", { class: "row-title" }, c.name), el("div", { class: "row-sub" }, c.how + (c.detail ? " · " + c.detail : "")),
          c.callback && !c.connected ? el("div", { class: "row-sub" }, "Redirect address to register: " + c.callback) : null),
        el("div", { class: "row-buttons" },
          el("span", { class: "chip" + (c.connected ? "" : " chip-soon") }, c.connected ? "Connected" : "Not connected"),
          c.pages && c.pages.length ? small("Choose Page", () => choosePage(c)) : null,
          c.key ? small(c.connected ? "Disconnect" : "Connect", () => connect(c), true) : null,
          c.page ? el("a", { class: "btn btn-ghost btn-small", href: c.page }, "Set Up ›") : null))))));
    }
    if (t.ask && t.ask.length) parts.push(section("Ask MIA", null, askChips(t.ask)));
    $("panel").replaceChildren(...parts.filter(Boolean));
  }

  async function reload() {
    try { page = await MIA.makerDesk(id); } catch (e) { page = null; }
  }

  window.addEventListener("hashchange", () => { tab = (location.hash || "#today").slice(1); openFolder = null; draw(); });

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
    document.title = page.name + " — Maker Desk";
    $("hero-name").textContent = page.name;
    $("desk-sub").textContent = "Maker Desk" + (page.type ? " · " + page.type : "");
    draw();
  });
})();
