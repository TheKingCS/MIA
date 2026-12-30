/*
 * grow.js — the Grow Lab (claude, 2026-10-17, DEC-0030 phase D). Renders
 * MIA.grow() (core/web_grow.py), as tabs of the Greenhouse (Zac, 2026-10-17:
 * "Isn't Grow Lab essentially what the Greenhouse app is"): equipment.js
 * shows them beside the greenhouse's equipment through window.MIAGrow. Tabs: Growing (batches: Harvest, Lost
 * Some, days to harvest, yield per plant), Water (each place's latest
 * readings against your ranges, a small trend, Log Reading, Set Range;
 * MIA only warns, people run the equipment), Experiments (batches side by
 * side, Conclude) and Harvests (totals by crop). Formatting only.
 */
(function () {
  "use strict";
  const { el, act, form } = MIAShell;
  const $ = (id) => document.getElementById(id);
  const TABS = [["growing", "Growing"], ["water", "Water"], ["experiments", "Experiments"], ["harvests", "Harvests"],
    ["next", "What's Next"]];
  let page = null;
  let tab = TABS.some(([t]) => t === location.hash.slice(1)) ? location.hash.slice(1) : "growing";

  const btn = (label, cls, onclick) => el("button", { type: "button", class: "btn " + cls, onclick }, label);
  const buttons = (...list) => el("div", { class: "row-buttons" }, list.filter(Boolean));
  const chip = (text, cls) => el("span", { class: "chip " + (cls || "") }, text);
  const section = (title, actions, ...body) =>
    el("section", { class: "glass money-section" }, el("div", { class: "sect" }, el("h2", {}, title), actions), ...body);
  const day = (iso) => iso ? new Date(iso + "T00:00:00").toLocaleDateString(undefined, { month: "short", day: "numeric" }) : "";
  const f = (name, label, type, extra) => Object.assign({ name, label, type, required: false, options: [], default: null }, extra || {});
  const measureChoice = () => f("measure", "What you measured", "choice", { required: true, options: page.measures.map((m) => m.id), default: "ph" });
  const label = (id) => (page.measures.find((m) => m.id === id) || { label: id }).label;

  async function add(key, title) {
    const v = await form(title, page.forms[key].fields, {}, page.picks);
    if (v) act({ kind: key + ".add", params: v });
  }
  async function edit(key, item, name) {
    const v = await form("Edit " + name, page.forms[key].fields, item.values, page.picks);
    if (v) act({ kind: key + ".edit", params: Object.assign({ [page.forms[key].id_param]: item.id }, v) });
  }
  async function harvest(b) {
    const fields = [f("amount", "How much", "amount", { required: true }), f("unit", "Unit (lb, heads, bunches…)", "text", { default: b.harvests[0] ? b.harvests[0].unit : "" }),
      f("note", "Notes", "text"), f("done", "Was that the last of it?", "choice", { options: ["no", "yes"], default: "no" })];
    // DEC-0037: straight into stock: goods to sell (microgreens, starts) or an ingredient (dried herbs).
    const goods = page.goods || [];
    if (goods.length) fields.push(f("into", "Also into stock? (goods = to sell, materials = an ingredient)", "choice", { options: ["no", "goods", "materials"], default: "no" }),
      f("recipe_id", "Goods: which one", "pick", { options: ["goods"], default: goods[0].id }),
      f("stock_qty", "Goods: how many of them (blank: work it out from the amount)", "amount"),
      f("material", "Materials: its name (blank: " + b.crop + ")", "text"));
    const v = await form("Harvest " + b.crop, fields, {}, { goods });
    if (!v) return;
    if (v.into !== "goods") { delete v.recipe_id; delete v.stock_qty; }
    if (v.into === "no") delete v.into;
    act({ kind: "batch.harvest", params: Object.assign({ batch_id: b.id }, v) });
  }
  async function lost(b) {
    const v = await form("Lost Some " + b.crop, [f("how_many", "How many", "int"), f("why", "Why (if you know)", "text"),
      f("all", "All of it?", "choice", { options: ["no", "yes"], default: "no" })], {});
    if (v) act({ kind: "batch.lost", params: Object.assign({ batch_id: b.id }, v) });
  }
  // Where: a tank or bed (each is a Greenhouse asset, Zac 2026-10-17).
  const placePick = (place) => f("place", "Where", "pick", { required: true, options: ["places"], default: place || null });
  async function reading(place) {
    if (!page.picks.places.length) { MIAShell.say("Add your tanks and beds under Assets first."); return; }
    const v = await form("Log A Reading", [placePick(place || page.picks.places[0].id),
      measureChoice(), f("value", "The reading", "number", { required: true }), f("note", "Notes", "text")], {}, page.picks);
    if (v) act({ kind: "grow.reading", params: v });
  }
  async function range(place, row) {
    const v = await form("Your Range: " + label(row ? row.measure : "ph"), [placePick(place),
      Object.assign(measureChoice(), { default: row ? row.measure : "ph" }),
      f("low", "Low end", "number", { default: row ? row.low : null }), f("high", "High end", "number", { default: row ? row.high : null })], {}, page.picks);
    if (v) act({ kind: "grow.range", params: v });
  }
  async function plantHere(place) {
    const v = await form("Plant A Batch", page.forms.batch.fields, { asset_id: place }, page.picks);
    if (v) act({ kind: "batch.add", params: v });
  }

  function batchCard(b) {
    const fig = b.figures;
    return el("article", { class: "glass craft-card" },
      el("div", { class: "craft-head static" },
        el("div", {}, el("h3", {}, b.crop + (b.variety ? " · " + b.variety : "")),
          el("p", { class: "dim" }, [b.system, b.method, b.count ? b.count + " planted" : null, "since " + day(b.planted)].filter(Boolean).join(" · "))),
        chip(b.status, b.status === "Growing" ? "chip-soon" : b.status === "Lost" ? "chip-bad" : "chip-ok")),
      el("div", { class: "craft-tiles" },
        fig.days_growing != null ? el("div", { class: "craft-tile" }, el("span", { class: "dim" }, "Days"), el("strong", {}, String(fig.days_growing))) : null,
        fig.days_to_harvest != null ? el("div", { class: "craft-tile" }, el("span", { class: "dim" }, "To Harvest"), el("strong", {}, fig.days_to_harvest + " d")) : null,
        fig.main_yield ? el("div", { class: "craft-tile ok" }, el("span", { class: "dim" }, "Yield"), el("strong", {}, fig.main_yield + " " + fig.main_unit)) : null,
        fig.per_plant != null ? el("div", { class: "craft-tile" }, el("span", { class: "dim" }, "Per Plant"), el("strong", {}, fig.per_plant + " " + fig.main_unit)) : null,
        fig.survival != null && b.lost ? el("div", { class: "craft-tile" }, el("span", { class: "dim" }, "Survived"), el("strong", {}, fig.survival + "%")) : null),
      b.loss_note ? el("p", { class: "dim" }, "Losses: " + b.loss_note) : null,
      b.notes ? el("p", { class: "dim" }, b.notes) : null,
      buttons(b.status === "Growing" ? btn("Harvest", "btn-green btn-small", () => harvest(b)) : null,
        b.status === "Growing" ? btn("Lost Some", "btn-ghost btn-small", () => lost(b)) : null,
        btn("Edit", "btn-ghost btn-small", () => edit("batch", b, b.crop)),
        btn("Delete", "btn-ghost btn-small", () => act({ kind: "batch.delete", params: { batch_id: b.id } }))));
  }

  function spark(values) {
    if (values.length < 2) return null;
    const lo = Math.min(...values), hi = Math.max(...values), span = hi - lo || 1;
    const pts = values.map((v, i) => (i * 100 / (values.length - 1)).toFixed(1) + "," + (28 - (v - lo) * 24 / span).toFixed(1)).join(" ");
    const svg = document.createElementNS("http://www.w3.org/2000/svg", "svg");
    svg.setAttribute("viewBox", "0 0 100 30"); svg.setAttribute("class", "grow-spark"); svg.setAttribute("aria-hidden", "true");
    const line = document.createElementNS("http://www.w3.org/2000/svg", "polyline");
    line.setAttribute("points", pts);
    svg.append(line);
    return svg;
  }

  function systemCard(s) {
    return el("article", { class: "glass craft-card" },
      el("div", { class: "craft-head static" }, el("div", {}, el("h3", {}, s.name), el("p", { class: "dim" }, s.growing === 1 ? "1 batch growing" : s.growing + " batches growing")),
        btn("Log Reading", "btn-amber btn-small", () => reading(s.id))),
      s.readings.length ? el("ul", { class: "craft-needs grow-readings" }, s.readings.map((r) => el("li", { class: r.side ? "missing" : "" },
        el("span", {}, r.label + ": ", el("strong", {}, r.value == null ? "—" : r.value + (r.unit ? " " + r.unit : "")),
          r.side ? " " : "", r.side ? chip(r.side === "high" ? "High" : "Low", "chip-bad") : null),
        spark(r.trend) || el("span", { "aria-hidden": "true" }),  // keep the 70px slot so the rows line up (H-0057)
        el("button", { type: "button", class: "btn btn-ghost btn-small", onclick: () => range(s.id, r) },
          (r.low != null ? r.low : "–") + " to " + (r.high != null ? r.high : "–") + (r.mine ? "" : " (starter)")))))
        : el("p", { class: "dim" }, "No readings yet."));
  }

  // The greenhouse node's targets (DEC-0185, core/greenhouse_adjust.py): what MIA may set (its targets, schedule and mode, never a
  // dose or a pump), Set Target on an approval card (greenhouse.adjust), and what became of her latest directions.
  function nodeCard() {
    const n = page.node;
    if (!n || !n.linked) return null;
    const setTarget = async (cell) => {
      const params = Object.keys(n.params);
      const v = await MIAShell.form("Set A Greenhouse Target", [
        { name: "param", label: "Target", type: "choice", required: true, options: params, default: params[0] },
        { name: "value", label: "New value", type: "number", required: true, options: [], default: null }], {});
      if (v) act({ kind: "greenhouse.adjust", params: { param: v.param, value: v.value, cell: cell.id } });
    };
    return section("The Node's Targets", null,
      el("div", { class: "rows" }, n.cells.map((c) => el("div", { class: "row money-row" },
        el("div", {}, el("div", { class: "row-title" }, c.name), el("div", { class: "row-sub" },
          Object.entries(c.targets).map(([k, v]) => n.params[k] + " " + v).join(" · "))),
        btn("Set Target", "btn-ghost btn-small", () => setTarget(c))))),
      n.recent.length ? el("ul", { class: "craft-needs" }, n.recent.map((r) => el("li", {},
        el("span", {}, r.param + " → " + r.value + ": " + r.outcome), r.reason ? el("span", { class: "dim" }, r.reason) : null))) : null,
      el("p", { class: "dim" }, "The node checks every change against its own limits, and holds it for your Approve on its dashboard unless you've told it otherwise."));
  }

  const VIEWS = {
    growing: () => {
      const now = page.batches.filter((b) => b.status === "Growing"), done = page.batches.filter((b) => b.status !== "Growing");
      return [section("Growing", btn("Plant A Batch", "btn-amber", () => add("batch", "Plant A Batch")),
        now.length ? el("div", { class: "craft-grid" }, now.map(batchCard))
          : el("p", { class: "empty" }, "Nothing growing yet. Plant a batch: what, where, how many.")),
      done.length ? section("Done", null, el("div", { class: "craft-grid" }, done.map(batchCard))) : null].filter(Boolean);
    },
    water: () => [
      nodeCard(),
      page.alerts.length ? section("Outside Your Range", null, el("ul", { class: "craft-needs" }, page.alerts.map((a) => el("li", { class: "missing" },
        el("span", {}, a.system + ": " + a.label + " " + a.value + (a.unit ? " " + a.unit : "") + " is " + a.side),
        el("span", { class: "dim" }, "range " + (a.low != null ? a.low : "–") + " to " + (a.high != null ? a.high : "–") + (a.mine ? "" : " (starter)"))))),
        el("p", { class: "dim" }, "MIA only flags readings. You decide what to do with the fish, the plants and the equipment.")) : null,
      section("Tanks And Beds", btn("Log Reading", "btn-amber", () => reading("")),
        page.systems.length ? el("div", { class: "craft-grid" }, page.systems.map(systemCard))
          : el("p", { class: "empty" }, "Add each tank and bed under Assets, then log its readings. Starter ranges are common starting points: set your own.")),
    ].filter(Boolean),
    experiments: () => section("Experiments", btn("New Experiment", "btn-amber", () => add("experiment", "New Experiment")),
      page.experiments.length ? el("div", { class: "craft-grid" }, page.experiments.map((e) => el("article", { class: "glass craft-card" },
        el("div", { class: "craft-head static" }, el("h3", {}, e.question), chip(e.status, e.status === "Concluded" ? "chip-ok" : "chip-soon")),
        e.batches.length ? el("div", { class: "grow-compare" }, e.batches.map((b) => el("div", { class: "craft-tile" },
          el("strong", {}, b.crop + (b.variety ? " · " + b.variety : "")),
          el("span", { class: "dim" }, [b.system, b.figures.days_to_harvest != null ? b.figures.days_to_harvest + " d to harvest" : null,
            b.figures.main_yield ? b.figures.main_yield + " " + b.figures.main_unit : null,
            b.figures.per_plant != null ? b.figures.per_plant + " / plant" : null,
            b.figures.survival != null ? b.figures.survival + "% survived" : null].filter(Boolean).join(" · ")))))
          : el("p", { class: "dim" }, "Add the batches you're comparing."),
        e.conclusion ? el("p", {}, "Found: " + e.conclusion) : null,
        buttons(btn("Add A Batch", "btn-ghost btn-small", async () => {
          const v = await form("Add A Batch To The Experiment", [f("batch_id", "Batch", "pick", { required: true, options: ["batches"] })], {}, page.picks);
          if (v) act({ kind: "experiment.include", params: { experiment_id: e.id, batch_id: v.batch_id } });
        }), e.status !== "Concluded" ? btn("Conclude", "btn-green btn-small", async () => {
          const v = await form("What Did You Find?", [f("conclusion", "What you found", "textarea", { required: true })], {});
          if (v) act({ kind: "experiment.conclude", params: { experiment_id: e.id, conclusion: v.conclusion } });
        }) : null, btn("Delete", "btn-ghost btn-small", () => act({ kind: "experiment.delete", params: { experiment_id: e.id } }))))))
        : el("p", { class: "empty" }, "Ask a question, like which variety grows best in Tank A, and compare the batches that answer it.")),
    harvests: () => section("Harvests", null, page.harvests.length ? el("div", { class: "rows" }, page.harvests.map((h) =>
      el("div", { class: "row money-row" }, el("div", { class: "row-title" }, h.crop), chip(h.amount + (h.unit ? " " + h.unit : "")))))
      : el("p", { class: "empty" }, "No harvests yet.")),
    next: () => {
      // What to build next on the homestead (core/development_engine.py, DEC-0144), in the canvas's look: one Next
      // Move card (why, what it opens, cost and payback, Start It as a project; when it's the first step toward a bigger
      // goal, "step 1 of N on the way to…" with the whole path, made or upcycled before bought, and the checks behind it:
      // ✓ met, ! needs you, · worth knowing), your budget weighed in, what's already yours, then the options as cards.
      // Advice only: the one change here is a project you approve.
      const n = nextPlan || page.next;
      if (!n || !n.next) return section("What's Next", null, el("p", { class: "empty" }, "No homestead projects to weigh yet."));
      const pick = n.options.find((o) => o.id === n.next.id) || {};
      const longPath = (n.next.path || []).length > 1;
      const budget = el("input", { type: "number", min: "0", step: "10", inputmode: "decimal", placeholder: "Any", value: n.budget != null ? String(n.budget) : "",
        "aria-label": "What you can spend" });
      const weigh = async () => {
        try { nextPlan = await MIA.homesteadNext(budget.value.trim()); draw(); } catch (e) { MIAShell.say(e.message); }
      };
      budget.addEventListener("keydown", (e) => { if (e.key === "Enter") weigh(); });
      const start = (o) => act({ kind: "project.add", params: { name: o.name, status: "Planning", description: o.note || "" } });
      return [
        el("section", { class: "glass gn-move" },
          el("p", { class: "pw-label" }, n.next.kind === "do" ? "Your Next Move" : "Next, When It's Time"),
          (n.next.path || []).length > 1 && n.next.goal ? el("p", { class: "gn-step" },
            "Step 1 of " + n.next.path.length + " on the way to ", el("b", {}, n.next.goal.name)) : null,
          el("h2", { class: "gn-name" }, n.next.name),
          el("p", { class: "gn-why" }, longPath ? n.next.reason.split(" It's step 1 of")[0] : n.next.reason),  // the list says the rest
          (n.next.path || []).length > 1 ? el("ol", { class: "gn-path", "aria-label": "The whole path" }, ...n.next.path.map((s, i) =>
            el("li", { class: "gn-path-step" + (i === 0 ? " on" : "") },
              el("span", { class: "gn-path-name" }, s.name),
              el("span", { class: "dim gn-path-meta" }, (s.cost || "") + (s.made ? (s.cost ? " · " : "") + "make it" : ""))))) : null,
          (n.next.checks || []).length ? el("ul", { class: "gn-checks", "aria-label": "Why this step, checked" }, ...n.next.checks.map((c) =>
            el("li", { class: "gn-check " + (c.ok === true ? "ok" : c.ok === false ? "attn" : "info") },
              el("span", { class: "gn-check-mark", "aria-hidden": "true" }, c.ok === true ? "✓" : c.ok === false ? "!" : "·"),
              el("span", {}, (c.ok === false ? "Needs you: " : "") + c.line)))) : null,
          !longPath && pick.unlocks && pick.unlocks.length ? el("div", { class: "gn-chain", role: "group", "aria-label": "What it opens" },
            el("span", { class: "gn-node on" }, n.next.name), ...pick.unlocks.flatMap((u) => [el("span", { class: "gn-arrow", "aria-hidden": "true" }, "→"), el("span", { class: "gn-node" }, u)])) : null,
          el("div", { class: "gn-figs" },
            pick.cost ? el("div", { class: "gn-fig" }, el("span", { class: "gn-n" }, pick.cost), el("span", { class: "dim" }, "to start")) : null,
            pick.payoff_months ? el("div", { class: "gn-fig" }, el("span", { class: "gn-n" }, "~" + pick.payoff_months + " mo"), el("span", { class: "dim" }, "pays itself back")) : null,
            pick.needs_professional ? el("div", { class: "gn-fig" }, el("span", { class: "gn-n" }, "Pro"), el("span", { class: "dim" }, "have one check it")) : null),
          el("div", { class: "row-buttons" }, btn("Start It as a Project", "btn-green", () => start(pick.id ? pick : n.next)))),
        el("section", { class: "glass gn-budget" },
          el("label", { class: "gn-budget-row" }, el("span", {}, "What can you spend?"), budget,
            el("button", { type: "button", class: "btn btn-ghost btn-small", onclick: weigh }, "Weigh It")),
          n.budget_from === "your build budget" ? el("p", { class: "dim gn-have" },
            "That's what's left this month of your Building Materials and Tools & Equipment targets in Money. Type another amount to weigh that instead.") : null,
          n.have.length ? el("p", { class: "dim gn-have" }, "Already yours, from your records: " + n.have.map((h) => h.name + " (" + h.found_in + ")").join(", ") + ".") : null,
          el("p", { class: "dim gn-note" }, n.note + " Or ask: \u201cWhat should I build next with $300?\u201d")),
        el("p", { class: "pw-label gn-label" }, "Your Options"),
        el("div", { class: "gn-options" }, ...n.options.map((o) => el("article", { class: "glass gn-opt" + (o.id === n.next.id ? " on" : "") },
          el("div", { class: "gn-opt-head" }, el("h3", {}, o.name), el("span", { class: "gn-tag" + (o.ready ? " ready" : "") }, o.ready ? "Ready" : o.why_not)),
          o.note ? el("p", { class: "dim gn-opt-note" }, o.note) : null,
          el("p", { class: "gn-opt-figs" }, o.cost + (o.payoff_months ? " · pays back in ~" + o.payoff_months + " mo" : "") +
            (o.needs_professional ? " · have a pro check it" : "")),
          o.unlocks.length ? el("p", { class: "dim gn-opt-opens" }, "Opens " + o.unlocks.join(", ")) : null))),
      ];
    },
  };

  let nextPlan = null;  // What's Next weighed with a budget (MIA.homesteadNext); the page's own plan until then

  function draw() {
    const c = page.counts;
    $("strip").replaceChildren(
      el("div", { class: "cell ok" }, el("span", { class: "n" }, c.growing), el("span", { class: "t" }, "Growing")),
      el("div", { class: "cell " + (c.alerts ? "bad" : "ok") }, el("span", { class: "n" }, c.alerts), el("span", { class: "t" }, "Out Of Range")),
      el("div", { class: "cell soon" }, el("span", { class: "n" }, c.experiments), el("span", { class: "t" }, "Experiments")));
    $("tabs").hidden = false;
    $("tabs").replaceChildren(...TABS.map(([id, l]) => el("button", { type: "button", role: "tab", "aria-selected": String(id === tab),
      onclick: () => { tab = id; history.replaceState(null, "", "#" + id); draw(); } }, l)));
    $("panel").replaceChildren(...[].concat(VIEWS[tab]()));
  }

  // Inside the Greenhouse (equipment.js draws the frame, tabs and strip).
  if (document.body.dataset.scope === "greenhouse" || document.body.dataset.grow === "embed") {
    window.MIAGrow = {
      load: async () => { page = await MIA.grow(); return page; },
      views: VIEWS,
      // On a Greenhouse asset card: what's growing there and its latest readings.
      summary: (id) => {
        const s = page && page.places[id];
        if (!s || (!s.growing && !s.readings.length && !s.yield.length)) return null;
        const shown = s.readings.filter((r) => r.value != null).slice(0, 4);
        return el("div", { class: "grow-mini" },
          el("p", { class: "dim" }, [s.growing ? s.growing + " growing" : null, s.yield.length ? s.yield.map((y) => y.amount + " " + y.unit).join(", ") + " harvested" : null].filter(Boolean).join(" · ")),
          shown.length ? el("div", { class: "chip-row" }, shown.map((r) => chip(r.label + " " + r.value + (r.unit ? " " + r.unit : ""), r.side ? "chip-bad" : ""))) : null);
      },
      // On the asset's own page: everything grown and measured there.
      place: (id) => {
        const s = page && page.places[id];
        if (!s) return [el("p", { class: "dim" }, "Nothing growing or measured here yet.")];
        const here = page.batches.filter((b) => b.place === id);
        const now = here.filter((b) => b.status === "Growing"), done = here.filter((b) => b.status !== "Growing");
        return [
          section("Growing Here", btn("Plant Here", "btn-amber", () => plantHere(id)),
            now.length ? el("div", { class: "craft-grid" }, now.map(batchCard)) : el("p", { class: "dim" }, "Nothing growing here right now.")),
          el("div", { class: "craft-grid" }, (() => { const c = systemCard(s); c.querySelector("h3").textContent = "Water"; return c; })()),
          s.yield.length || done.length ? section("Harvested Here", null,
            s.yield.length ? el("div", { class: "chip-row" }, s.yield.map((y) => chip(y.amount + " " + y.unit, "chip-ok"))) : null,
            done.length ? el("div", { class: "craft-grid" }, done.map(batchCard)) : null) : null,
        ].filter(Boolean);
      },
    };
    return;
  }

  MIAShell.start(async () => {
    page = await MIA.grow();
    if (!page.available) {
      $("panel").replaceChildren(el("p", { class: "empty" }, "The Grow Lab isn't set up on this MIA."));
      return;
    }
    draw();
  });
})();
