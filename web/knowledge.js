/*
 * knowledge.js — the offline reference library (claude, 2026-11-06).
 * Renders MIA.knowledge(q) (core/reference_library_manager.py): the installed
 * packs, a search across all of them, and an article read as plain text
 * (MIA.knowledgeArticle), and the plans shelf (MIA.knowledgePlans, core/plan_library.py):
 * plans, blueprints and material lists. Works with no internet. Formatting only; the look
 * is muse's.
 */
(function () {
  "use strict";
  const { el } = MIAShell;
  const $ = (id) => document.getElementById(id);
  let query = new URLSearchParams(location.search).get("q") || "";  // ?q= from the frame's search (Ctrl+K)

  async function read(hit) {
    const a = await MIA.knowledgeArticle(hit.pack_id, hit.path, hit.page);
    $("panel").replaceChildren(
      el("section", { class: "glass money-section" },
        el("div", { class: "row-buttons" }, el("button", { type: "button", class: "btn btn-ghost btn-small", onclick: () => draw() }, "← Back")),
        el("h2", {}, a.title), el("p", { class: "dim" }, hit.pack_title),
        ...a.text.split(/(?<=[.!?])\s+(?=[A-Z])/).reduce((paras, s, i) => {
          if (i % 4 === 0) paras.push([]);
          paras[paras.length - 1].push(s);
          return paras;
        }, []).map((p) => el("p", {}, p.join(" "))),
        pictures(hit.pack_id, a.images || [])));
  }

  // An article's pictures (core/reference_library_manager.article_images): fetched one by one from the pack (only
  // images are served), shown in a strip under the text with their captions.
  function pictures(pack, images) {
    if (!images.length) return null;
    return el("div", { class: "kn-pictures" }, images.map((im) => {
      const img = el("img", { alt: im.alt || "", loading: "lazy" });
      MIA.image("/api/knowledge/picture?pack=" + encodeURIComponent(pack) + "&path=" + encodeURIComponent(im.path))
        .then((src) => { if (src) img.src = src; else img.closest("figure").remove(); });
      return el("figure", {}, img, im.alt ? el("figcaption", { class: "dim" }, im.alt) : null);
    }));
  }

  // A pack's row: its title and size, and Delete (the PC owner's; the file is gone for good, so its name is typed to
  // confirm, as on the desktop: /api/knowledge/pack/delete, not an action).
  function packRow(p) {
    return el("div", { class: "sync-row" },
      el("div", {}, el("p", { class: "council-text" }, p.title), el("p", { class: "dim" }, p.articles.toLocaleString() + " articles" + (p.description ? " · " + p.description : ""))),
      el("button", { type: "button", class: "btn btn-ghost btn-small", onclick: async () => {
        const v = await MIAShell.form("Delete " + p.title + "?", [{ name: "confirm", label: "It's deleted for good. Type its name to confirm: " + p.title, type: "text", required: true }], {});
        if (!v) return;
        try { MIAShell.say((await MIA.deletePack(p.id, v.confirm)).message); draw(); } catch (e) { MIAShell.say(e.message); }
      } }, "Delete"));
  }

  // The plans shelf: plans, blueprints and material lists (core/plan_library.py).
  // A plan's page (core/plan_library.detail): at your size when it has a calculator, its materials, cuts, tools and
  // steps, what to buy against the workshop's stock, and Keep This Size / Start A Project / Let It Go (plan.*).
  let planSizes = null;
  async function openPlan(p, sizes) {
    if (p.file) {
      const blob = await MIA.download("/api/knowledge/plan/file?id=" + encodeURIComponent(p.id));
      window.open(URL.createObjectURL(blob), "_blank");
      return;
    }
    planSizes = sizes || null;
    const d = await MIA.knowledgePlan(p.id, planSizes);
    const list = (title, rows) => rows.length ? [el("h3", {}, title), el("ul", {}, rows.map((r) => el("li", {}, r)))] : [];
    const n = (q) => (Number.isInteger(q) ? String(q) : String(Math.round(q * 100) / 100));
    const params = Object.assign({ plan_id: d.id }, planSizes || {});
    const sizeForm = d.sizes.length ? el("form", { class: "plan-sizes", onsubmit: (ev) => {
      ev.preventDefault();
      const asked = {};
      d.sizes.forEach((f) => { const v = ev.target.elements[f.name].value.trim(); if (v) asked[f.name] = v; });
      openPlan(p, asked);
    } },
      ...d.sizes.map((f) => el("label", { class: "plan-size" }, el("span", {}, f.label + (f.unit ? " (" + f.unit + ")" : "")),
        el("input", { name: f.name, type: "number", inputmode: "decimal", min: "0", step: "any", value: String(f.value) }))),
      el("button", { type: "submit", class: "btn btn-amber btn-small" }, "Work It Out")) : null;
    const shop = d.shopping;
    const shopping = shop ? [el("h3", {}, "To Buy" + (shop.known_cost_text ? " · about " + shop.known_cost_text + " where priced" : "")),
      el("div", { class: "sync-rows" }, shop.rows.map((r) => el("div", { class: "sync-row plan-buy" + (r.buy > 0 ? "" : " done") },
        el("span", {}, n(r.need) + " " + (r.unit ? r.unit + " " : "") + r.item),
        el("span", { class: "dim" }, r.buy > 0 ? "buy " + n(r.buy) + (r.have ? " · have " + n(r.have) : "") + (r.cost_text ? " · " + r.cost_text : "") : "on hand"))))] : [];
    $("panel").replaceChildren(
      el("section", { class: "glass money-section plan-page" },
        el("div", { class: "row-buttons" }, el("button", { type: "button", class: "btn btn-ghost btn-small", onclick: () => draw() }, "← Back")),
        el("h2", {}, d.title), el("p", { class: "dim" }, d.where + (d.summary ? " · " + d.summary : "")),
        sizeForm, d.problem ? el("p", { class: "plan-problem" }, d.problem) : null,
        ...list(d.materials_title || "Materials", d.items.map((i) => n(i.qty) + " " + (i.unit ? i.unit + " " : "") + i.name + (i.note ? " (" + i.note + ")" : ""))),
        d.drawing ? exploded(d.drawing, d.title) : null,
        ...(d.parts ? [el("h3", {}, "Parts"), el("div", { class: "sync-rows" }, d.parts.map((x) => el("div", { class: "sync-row" },
          el("span", {}, el("strong", { class: "wp-letter" }, x.letter), " " + x.count + " × " + x.name),
          el("span", { class: "dim" }, x.size + " · " + x.stock))))] : []),
        ...(d.parts ? [] : list("Cuts", d.cuts.map((c) => c.qty + " × " + c.part + " at " + c.length + (c.stock ? " from " + c.stock : "")))),
        ...shopping,
        ...list("Tools", d.tools),
        ...(d.steps.length ? [el("h3", {}, "Steps"), el("ol", {}, d.steps.map((s) => el("li", {}, s)))] : []),
        ...d.notes.map((x) => el("p", { class: "dim" }, x)),
        el("div", { class: "row-buttons" },
          d.sizes.length || !d.kept ? el("button", { type: "button", class: "btn btn-ghost", onclick: () => MIAShell.act({ kind: "plan.keep", params }) },
            d.sized ? "Keep This Size" : "Keep It") : null,
          el("button", { type: "button", class: "btn btn-amber", onclick: () => MIAShell.act({ kind: "projectplan.draft",
            params: { kind: "build", shelf_plan: d.id, sizes: planSizes || {} } }).then((done) => {
              if (done && done.status === "executed") location.href = "planner.html"; }) }, "Plan It With MIA"),
          el("button", { type: "button", class: "btn btn-ghost", onclick: () => MIAShell.act({ kind: "plan.project", params }) }, "Start A Project"),
          d.kept ? el("button", { type: "button", class: "btn btn-ghost", onclick: () => MIAShell.act({ kind: "plan.delete", params: { plan_id: d.id } }) }, "Let It Go") : null),
        el("p", { class: "dim" }, "Or say \"what would a 10 by 12 one need?\" or \"what do I still need to buy for it?\"")));
  }

  // A furniture plan's exploded drawing (core/wood_plans.exploded): polygons worked out in core, drawn here with each
  // part's letter; faces shaded top, front, side.
  function exploded(dw, title) {
    const NS = "http://www.w3.org/2000/svg";
    const [x0, y0, x1, y1] = dw.box, pad = 6;
    const svg = document.createElementNS(NS, "svg");
    svg.setAttribute("viewBox", (x0 - pad) + " " + (y0 - pad) + " " + (x1 - x0 + 2 * pad) + " " + (y1 - y0 + 2 * pad));
    svg.setAttribute("role", "img");
    svg.setAttribute("aria-label", title + ", exploded, its parts lettered");
    svg.setAttribute("class", "wp-drawing");
    for (const p of dw.polygons) {
      const poly = document.createElementNS(NS, "polygon");
      poly.setAttribute("points", p.points.map((q) => q.join(",")).join(" "));
      poly.setAttribute("class", "wp-" + p.face);
      svg.appendChild(poly);
    }
    for (const l of dw.labels) {
      const t = document.createElementNS(NS, "text");
      t.setAttribute("x", l.x); t.setAttribute("y", l.y);
      t.setAttribute("class", "wp-label");
      t.textContent = l.letter;
      svg.appendChild(t);
    }
    return el("figure", { class: "wp-figure" }, svg, el("figcaption", { class: "dim" }, "Exploded: each part pulled out the way it goes on, lettered as in the parts and steps."));
  }

  // Get More (core/offline_library.py): the packs she should have, shelf by shelf, with their size, here or not,
  // newer or downloading; Fetch for one, or a whole set (library.fetch: his yes, then downloaded in the background).
  async function getMore() {
    const lib = await MIA.knowledgeLibrary().catch(() => ({ available: false }));
    if (!lib.available) return null;
    const gb = (n) => n >= 10 ? Math.round(n) + " GB" : n >= 1 ? n.toFixed(1) + " GB" : Math.max(1, Math.round(n * 1000)) + " MB";
    const sets = [["essential", "The Essentials"], ["standard", "The Standard Library"], ["all", "All Of It"]];
    const inSet = (p, s) => s === "all" || (s === "standard" ? p.set !== "big" : p.set === s);
    const missing = (s) => lib.packs.filter((p) => inSet(p, s) && p.published && (!p.here || p.newer));
    const shelves = [...new Set(lib.packs.map((p) => p.shelf))];
    const row = (p) => el("div", { class: "sync-row" },
      el("div", {}, el("p", { class: "council-text" }, p.title), el("p", { class: "dim" }, p.why + " · " + gb(p.size_gb) + (p.state ? " · " + p.state : ""))),
      p.here && !p.newer ? el("span", { class: "dim" }, "Here")
        : p.published && !/^(waiting|fetching)/.test(p.state) ? el("button", { type: "button", class: "btn btn-ghost btn-small",
          onclick: () => MIAShell.act({ kind: "library.fetch", params: { keys: [p.key] } }) }, p.newer ? "Update" : "Fetch") : null);
    return el("section", { class: "glass money-section" }, el("h2", {}, "Get More"),
      el("p", { class: "dim" }, "Chosen for what MIA helps with: homestead, building, food, health, preparedness and more. Downloaded from Kiwix and checked before use; " + lib.free_gb + " GB free."),
      el("div", { class: "row-buttons" }, sets.map(([s, label]) => {
        const left = missing(s);
        return left.length ? el("button", { type: "button", class: "btn btn-amber btn-small",
          onclick: () => MIAShell.act({ kind: "library.fetch", params: { set: s } }) },
          "Fetch " + label + " (" + gb(left.reduce((n, p) => n + p.size_gb, 0)) + ")") : null;
      })),
      ...shelves.map((s) => el("details", {}, el("summary", {}, s + " · " + lib.packs.filter((p) => p.shelf === s && p.here).length + " of " + lib.packs.filter((p) => p.shelf === s).length + " here"),
        el("div", { class: "sync-rows" }, lib.packs.filter((p) => p.shelf === s).map(row)))),
      el("p", { class: "dim" }, "Or say \"fetch the essentials\". Ask her anything after: she looks here first."));
  }

  function plansSection(shelf) {
    if (!shelf.available) return null;
    return el("section", { class: "glass money-section" }, el("h2", {}, "Plans"),
      el("p", { class: "dim" }, "Woodworking plans, structure blueprints and material lists. Built-in plans work out for any size; save your own PDFs and drawings into " + shelf.folder + "."),
      el("div", { class: "row-buttons" }, el("a", { class: "btn btn-amber btn-small", href: "planner.html" }, "Open The Planner"),
        el("span", { class: "dim" }, "Plan a build or a garden together; confirmed, every step becomes a mission.")),
      el("div", { class: "sync-rows" }, shelf.plans.map((p) => el("div", { class: "sync-row" },
        el("div", {}, el("p", { class: "council-text" }, p.title), el("p", { class: "dim" }, (p.room ? p.room + " · " : "") + p.where + (p.summary ? " · " + p.summary : ""))),
        el("button", { type: "button", class: "btn btn-ghost btn-small", onclick: () => openPlan(p) }, "Open")))),
      shelf.sources.length ? el("details", {}, el("summary", {}, "Where to get more free plans"),
        el("ul", {}, shelf.sources.map((s) => el("li", {}, el("a", { href: s.url, target: "_blank", rel: "noopener" }, s.name), " · " + s.what)))) : null);
  }

  // The design canvas (DEC-0113): Search, Packs and the Plans Shelf as tabs; Search is a big box, "works with no
  // internet", then a card per hit (its pack, title and a snippet), and matching plans with them.
  const TABS = [["search", "Search"], ["packs", "Packs"], ["plans", "Plans Shelf"]];
  let tab = TABS.some(([t]) => t === location.hash.slice(1)) ? location.hash.slice(1) : "search";
  function hitCard(pack, title, snippet, onclick) {
    return el("button", { type: "button", class: "glass kn-hit", onclick },
      el("span", { class: "kn-pack" }, pack), el("span", { class: "kn-title" }, title), snippet ? el("span", { class: "kn-snip" }, snippet) : null);
  }
  async function draw() {
    const [data, shelf] = await Promise.all([MIA.knowledge(query), MIA.knowledgePlans(query).catch(() => ({ available: false }))]);
    $("know-sub").textContent = data.packs.length ? data.packs.length + (data.packs.length === 1 ? " pack" : " packs") + ", offline."
      : "No packs yet.";
    $("tabs").hidden = false;
    $("tabs").replaceChildren(...TABS.map(([id, l]) => el("button", { type: "button", role: "tab", "aria-selected": String(id === tab),
      onclick: () => { tab = id; history.replaceState(null, "", "#" + id); draw(); } }, l)));
    if (tab === "plans") { $("panel").replaceChildren(plansSection(shelf) || el("p", { class: "empty" }, "The plans shelf isn't on this MIA.")); return; }
    if (tab === "packs") {
      $("panel").replaceChildren(el("section", { class: "glass money-section" }, el("h2", {}, "Packs"),
        data.packs.length ? el("div", { class: "sync-rows" }, data.packs.map(packRow)) : null,
        el("p", { class: "dim" }, "To add a pack, copy its .zim file (Wikipedia, iFixit, medical and survival guides from kiwix.org) into " + (data.root || "the library folder") + " on the PC; it shows here next time.")),
        await getMore());
      return;
    }
    const input = el("input", { type: "search", class: "input kn-search", placeholder: "Search the library", value: query, "aria-label": "Search the library" });
    const form = el("form", { class: "kn-form", onsubmit: (e) => { e.preventDefault(); query = input.value.trim(); draw(); } }, input);
    const plans = query && shelf.available ? shelf.plans.slice(0, 3) : [];
    $("panel").replaceChildren(...[
      form,
      el("p", { class: "kn-note" }, data.packs.length ? "Works with no internet · " + data.packs.length + (data.packs.length === 1 ? " pack" : " packs") + " installed"
        : "No packs yet: add some under Packs. Ask MIA too: she looks here first."),
      query ? el("div", { class: "kn-hits" },
        ...data.hits.map((h) => hitCard(h.pack_title, h.title, h.snippet, () => read(h))),
        ...plans.map((p) => hitCard("Plans Shelf", p.title, [p.where, p.summary].filter(Boolean).join(" · "), () => openPlan(p))),
        data.hits.length || plans.length ? null : el("p", { class: "dim" }, "Nothing in the library for that.")) : null,
    ].filter(Boolean));
  }

  // ?ref=pack|path|page (core/show_source.py): "show me where it says that" opens the article her answer came from.
  const ref = new URLSearchParams(location.search).get("ref");
  if (ref) {
    const [packId, path, page] = ref.split("|");
    MIAShell.start(() => read({ pack_id: packId, path: path || "", page: Number(page || 0), pack_title: "" })
      .catch(() => { draw(); MIAShell.say("That source isn't in the library now."); }));
  } else {
    MIAShell.start(draw);
  }
})();
