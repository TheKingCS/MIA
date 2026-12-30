/*
 * growth.js — My Homestead (claude, 2026-11-29): the self-reliance map. Renders MIA.growth()
 * (core/self_reliance.py): the nine areas' tiers as a radar, the land drawn as a scene and as
 * plots (every structure built, being built, planned or still to come), what to work on next and why, each area's courses and record,
 * and the timeline of what's been done. Every number is core's; a course to start is the
 * path.start card (MIAShell.act). Nothing here works anything out.
 */
(function () {
  "use strict";
  const { el } = MIAShell;
  const $ = (id) => document.getElementById(id);
  const NS = "http://www.w3.org/2000/svg";
  const section = (title, ...body) =>
    el("section", { class: "glass money-section" }, el("div", { class: "sect" }, el("h2", {}, title)), ...body);
  const day = (when) => when ? new Date(when).toLocaleDateString(undefined, { year: "numeric", month: "short", day: "numeric" }) : "";

  function svg(name, attrs, ...kids) {
    const node = document.createElementNS(NS, name);
    for (const [k, v] of Object.entries(attrs || {})) node.setAttribute(k, v);
    for (const k of kids) if (k) node.appendChild(k);
    return node;
  }

  // The nine areas round a circle, each tier (0 to 5) out from the middle.
  function radar(areas) {
    const R = 100, C = 130, n = areas.length;
    const at = (i, r) => {
      const a = -Math.PI / 2 + (2 * Math.PI * i) / n;
      return [C + Math.cos(a) * r, C + Math.sin(a) * r];
    };
    const ring = (k) => svg("polygon", { class: "gr-ring", points: areas.map((_, i) => at(i, (R * k) / 5).join(",")).join(" ") });
    const shape = svg("polygon", { class: "gr-shape", points: areas.map((a, i) => at(i, Math.max(4, (R * a.tier) / 5)).join(",")).join(" ") });
    const spokes = areas.map((_, i) => svg("line", { class: "gr-spoke", x1: C, y1: C, x2: at(i, R)[0], y2: at(i, R)[1] }));
    const dots = areas.map((a, i) => a.tier ? svg("circle", { class: "gr-dot", cx: at(i, (R * a.tier) / 5)[0], cy: at(i, (R * a.tier) / 5)[1], r: 3.5 }) : null);
    const labels = areas.map((a, i) => {
      const [x, y] = at(i, R + 18);
      const t = svg("text", { class: "gr-label", x, y });
      t.textContent = a.icon;
      const title = svg("title");
      title.textContent = a.name + ": " + a.tier_name;
      t.appendChild(title);
      return t;
    });
    const box = svg("svg", { class: "gr-radar", viewBox: "0 0 260 260", role: "img",
      "aria-label": "Your nine areas: " + areas.map((a) => a.name + " " + a.tier_name).join(", ") },
      ...[1, 2, 3, 4, 5].map(ring), ...spokes, shape, ...dots, ...labels);
    return box;
  }

  function pips(tier) {
    return el("span", { class: "gr-pips", "aria-hidden": "true" }, [1, 2, 3, 4, 5].map((k) => el("span", { class: "gr-pip" + (k <= tier ? " on" : "") })));
  }

  // The land drawn (2026-11-29): every structure in its place on a scene, drawn solid once built, outlined while
  // planned or being built, a ghost before; the beds' plants, the orchard's trees and the hens grow with their areas'
  // tiers. Only draws what core worked out (page.land, page.areas); nothing is decided here.
  function sceneOf(page) {
    const W = 640, H = 300;
    const tierOf = (id) => (page.areas.find((a) => a.id === id) || { tier: 0 }).tier;
    const stateOf = (id) => (page.land.find((s) => s.id === id) || { state: "" }).state;
    const cls = (id) => "sc-" + (stateOf(id) || "todo");
    const g = (id, label, ...kids) => {
      const t = svg("title");
      t.textContent = label + ": " + ({ built: "built", building: "being built", planned: "planned" }[stateOf(id)] || "still to come");
      return svg("g", { class: cls(id) }, t, ...kids);
    };
    const rect = (x, y, w, h, extra) => svg("rect", Object.assign({ x, y, width: w, height: h, rx: 2 }, extra || {}));
    const poly = (pts) => svg("polygon", { points: pts.map((p) => p.join(",")).join(" ") });
    const kids = [
      svg("rect", { class: "sc-sky", x: 0, y: 0, width: W, height: H }),
      svg("path", { class: "sc-hill", d: "M0 150 Q160 110 320 140 T640 130 L640 300 L0 300 Z" }),
      svg("rect", { class: "sc-ground", x: 0, y: 170, width: W, height: 130 }),
      // the house, always there: the place it all grows round
      svg("g", { class: "sc-house" }, rect(285, 120, 70, 50), poly([[278, 122], [320, 92], [362, 122]]), rect(312, 145, 14, 25, { class: "sc-door" })),
      g("built_greenhouse", "Greenhouse", svg("path", { d: "M40 175 L40 140 Q85 105 130 140 L130 175 Z" }),
        svg("line", { x1: 70, y1: 175, x2: 70, y2: 124 }), svg("line", { x1: 100, y1: 175, x2: 100, y2: 124 })),
      g("built_aquaponics", "Aquaponics", rect(140, 158, 40, 17), svg("ellipse", { cx: 160, cy: 158, rx: 20, ry: 5 })),
      g("built_chicken_coop", "Chicken coop", rect(400, 150, 44, 28), poly([[396, 152], [422, 132], [448, 152]]),
        svg("line", { x1: 444, y1: 172, x2: 462, y2: 182 })),
      g("built_barn", "Barn", rect(480, 120, 90, 60), poly([[474, 122], [492, 98], [558, 98], [576, 122]]),
        rect(512, 145, 26, 35, { class: "sc-door" })),
      g("built_shed", "Shed", rect(205, 150, 34, 26), poly([[201, 152], [222, 136], [243, 152]])),
      g("built_workshop", "Workshop", rect(585, 145, 48, 34), poly([[581, 147], [609, 126], [637, 147]]),
        rect(595, 154, 12, 10, { class: "sc-window" })),
      g("built_garage", "Garage", rect(250, 236, 60, 32), rect(260, 246, 40, 22, { class: "sc-door" })),
      g("built_cold_room", "Cold room or root cellar", svg("path", { d: "M450 225 Q475 192 500 225 Z" }),
        rect(469, 212, 12, 13, { class: "sc-door" })),
      g("built_power_station", "Solar or power station", poly([[240, 205], [290, 205], [282, 222], [232, 222]]),
        poly([[296, 205], [346, 205], [338, 222], [288, 222]])),
      g("built_water_system", "Rain catchment or water system", rect(250, 150, 18, 26), svg("ellipse", { cx: 259, cy: 150, rx: 9, ry: 3 })),
      g("built_well_pump", "Well pump", rect(530, 205, 10, 22), svg("line", { x1: 535, y1: 210, x2: 552, y2: 202 })),
      g("built_fence", "Fence", svg("polyline", { points: "10,285 630,285" }),
        ...Array.from({ length: 16 }, (_, i) => svg("line", { x1: 10 + i * 41, y1: 274, x2: 10 + i * 41, y2: 290 }))),
    ];
    // the beds, and their plants by Grow food's tier
    const beds = svg("g", { class: cls("built_raised_beds") }, svg("title"));
    beds.firstChild.textContent = "Raised beds: " + (stateOf("built_raised_beds") || "still to come");
    for (let i = 0; i < 3; i++) {
      beds.appendChild(rect(30 + i * 62, 215, 52, 16));
      if (stateOf("built_raised_beds") === "built") {  // plants only in beds that are there
        for (let k = 0; k < tierOf("grow"); k++) beds.appendChild(svg("circle", { class: "sc-plant", cx: 38 + i * 62 + k * 9, cy: 212, r: 4 }));
      }
    }
    kids.push(beds);
    // the orchard, a tree for each tier (a ghost tree before)
    const orchard = svg("g", { class: cls("built_orchard") }, svg("title"));
    orchard.firstChild.textContent = "Orchard: " + (stateOf("built_orchard") || "still to come");
    const trees = stateOf("built_orchard") === "built" ? Math.max(1, tierOf("grow")) : 1;
    for (let i = 0; i < trees; i++) {  // one row of up to five
      orchard.appendChild(svg("line", { x1: 548 + i * 19, y1: 262, x2: 548 + i * 19, y2: 249 }));
      orchard.appendChild(svg("circle", { class: stateOf("built_orchard") === "built" ? "sc-canopy" : "", cx: 548 + i * 19, cy: 243, r: 8 }));
    }
    kids.push(orchard);
    // the hens, by Animals' tier, once there's a coop
    if (stateOf("built_chicken_coop") === "built") {
      for (let i = 0; i < tierOf("animals"); i++) {
        kids.push(svg("ellipse", { class: "sc-hen", cx: 402 + i * 13, cy: 190 + (i % 2) * 5, rx: 5, ry: 4 }));
      }
    }
    return svg("svg", { class: "gr-scene", viewBox: "0 0 " + W + " " + H, role: "img",
      "aria-label": "Your land: " + page.land.map((s) => s.name.replace(/^(the|a) /, "") + ": " +
        ({ built: "built", building: "being built", planned: "planned" }[s.state] || "still to come")).join(", ") }, ...kids);
  }

  function land(page) {
    const built = page.land.filter((s) => s.state === "built").length;
    return section("Your land",
      el("p", { class: "dim" }, built ? built + " of " + page.land.length + " built. Each appears here when its Workshop project is marked Complete."
        : "Nothing built yet. A structure appears here when its Workshop project (\"Build the chicken coop\") is marked Complete."),
      sceneOf(page),
      el("div", { class: "gr-land" }, page.land.map((s) => el("div", { class: "gr-plot gr-" + (s.state || "todo"),
        title: s.name + (s.state === "built" ? ": built" : s.state === "building" ? ": being built" : s.state === "planned" ? ": planned" : ": still to come") },
        el("span", { class: "gr-plot-icon", "aria-hidden": "true" }, s.icon),
        el("span", { class: "gr-plot-name" }, s.name.replace(/^(the|a) /, "")),
        el("span", { class: "gr-plot-state" }, s.state === "built" ? "Built" : s.state === "building" ? "Building" : s.state === "planned" ? "Planned" : "To come")))));
  }

  function nextSteps(page) {
    if (!page.next.length) return section("Next", el("p", { class: "empty" }, "Every area's courses, structures and marks are done."));
    return section("What to work on next",
      el("div", { class: "rows" }, page.next.map((s, i) => el("div", { class: "row" },
        el("div", {},
          el("div", { class: "row-title" }, (i + 1) + ". " + s.icon + " " + s.title),
          el("div", { class: "row-sub" }, s.name + ": " + s.why.join("; ") + "."),
          s.action ? el("button", { type: "button", class: "btn btn-small", onclick: () => MIAShell.act(s.action) }, "Start This Course") : null)))));
  }

  function areaRows(page) {
    return section("The nine areas",
      el("div", { class: "rows" }, page.areas.map((a) => el("div", { class: "row" + (a.tier ? "" : " locked") },
        el("div", {},
          el("div", { class: "row-title" }, a.icon + " " + a.name + " ", pips(a.tier), " " + a.tier_name),
          el("div", { class: "row-sub" }, "🛡️ " + (a.rank ? a.rank + " of " + a.guild : a.guild.charAt(0).toUpperCase() + a.guild.slice(1) + ": not yet joined") +
            (a.trial ? " · next: the " + a.trial + " trial" : "")),
          el("div", { class: "row-sub" }, a.about),
          ...a.courses.map((c) => el("div", { class: "row-sub" }, c.icon + " " + c.name + ": " +
            (c.started ? "stage " + c.stage + " of " + c.stages + ", " + c.passed + " of " + c.checks + " checks passed" : "not started"))),
          a.record ? el("div", { class: "row-sub" }, "📈 " + a.record.value.toLocaleString() + " " + a.record.unit + " " + a.record.what +
            (a.record.next != null ? " · next mark " + a.record.next.toLocaleString() : " · every mark crossed")) : null,
          a.tier < 5 ? (() => { const said = a.trial ? "Take The " + a.trial + " Trial" : "Make It A Mission";
            return el("button", { type: "button", class: "btn btn-ghost btn-small", "aria-label": said + (a.trial ? " in " : " for ") + a.name,
              onclick: () => MIAShell.act({ kind: "homestead.mission", params: { area: a.id } }) }, said); })() : null)))));
  }

  function monthSection(page) {
    const m = page.month;
    const rows = [
      ...m.areas.map((r) => el("li", {}, r.icon + " " + r.title, el("span", { class: "dim" }, " · " + r.why))),
      ...m.records.map((w) => el("li", {}, "📒 " + w, el("span", { class: "dim" }, " · from your records"))),
      ...m.usual.map((w) => el("li", {}, "🗓️ " + w, el("span", { class: "dim" }, " · the season's usual work")))];
    return section("This month",
      rows.length ? el("ul", { class: "gr-month" }, rows) : el("p", { class: "empty" }, "Nothing falls this month."),
      m.mission ? el("p", { class: "dim" }, "\"" + m.mission + "\" is in your Missions.")
        : rows.length ? el("button", { type: "button", class: "btn btn-small", onclick: () => MIAShell.act({ kind: "homestead.month", params: {} }) }, "Make This Month A Mission") : null);
  }

  // What the homestead made this month (core/production.py), and his store prices that value it (production.price).
  function productionSection(page) {
    const p = page.production;
    if (!p) return null;
    const btn = (label, onclick) => el("button", { type: "button", class: "btn btn-ghost btn-small", onclick }, label);
    const setPrice = async (kind, unit) => {
      const v = await MIAShell.form("What " + kind + " cost at the store", [{ name: "price", label: "Price " + unit, type: "money", required: true }],
        { price: p.prices[kind] || "" });
      if (v) MIAShell.act({ kind: "production.price", params: { kind, price: v.price } });
    };
    return section("Made this month", el("p", {}, p.said),
      el("div", { class: "row-buttons" },
        btn("Egg Price", () => setPrice("eggs", "a dozen")), btn("Harvest Price", () => setPrice("harvest", "a pound")),
        btn("Jar Price", () => setPrice("jars", "a jar"))));
  }

  // A year's vegetables for his household (core/food_plan.py): plants, space, yield and jars, from core's numbers.
  function foodPlanSection(page) {
    const f = page.food_plan;
    if (!f) return null;
    return section("Grow a year's food",
      el("p", { class: "dim" }, "For " + f.people + (f.people === 1 ? " person" : " people") + ": about " + f.sqft.toLocaleString() +
        " sq ft, " + f.beds + " beds of 4 by 8, about " + f.lb.toLocaleString() + " lb" + (f.jars ? ", " + f.jars + " quarts put up" : "") +
        ". Typical planting-guide figures: your own weighed harvests refine them."),
      el("div", { class: "rows" }, f.rows.map((r) => el("div", { class: "row money-row" },
        el("div", {}, el("div", { class: "row-title" }, r.name), el("div", { class: "row-sub" },
          r.plants + " plants (" + r.fresh + " fresh" + (r.put_by ? ", " + r.put_by + " to put up" + (r.how ? ", " + r.how : "") : "") + ")")),
        el("span", { class: "dim" }, r.sqft + " sq ft")))),
      el("div", { class: "row-buttons" }, el("button", { type: "button", class: "btn btn-amber btn-small",
        onclick: () => MIAShell.act({ kind: "projectplan.draft", params: f.garden }) }, "Make It My Garden Plan")));
  }

  // Next year's beds, rotated (core/crop_rotation.py): each bed's next family and why, and any bed repeating one.
  function rotationSection(page) {
    const r = page.rotation;
    if (!r || !r.beds.length) return null;
    return section("Next year's beds",
      r.repeats.length ? el("p", { class: "warn" }, "Repeating a family: " + r.repeats.map((x) => x.bed + " (" + x.family + ")").join(", ") +
        ". Swap it with a bed of another family.") : null,
      el("div", { class: "rows" }, r.beds.map((b) => el("div", { class: "row" },
        el("div", {}, el("div", { class: "row-title" }, b.bed + ": " + b.what),
          el("div", { class: "row-sub" }, "This year " + (b.had.length ? b.had.join(", ").toLowerCase() : "nothing yet") + "; " + b.why))))));
  }

  function titlesSection(page) {
    return section("Titles",
      el("p", { class: "dim" }, page.class ? "Your class: " + page.class + ". It comes from what you do, never picked." : "Your class comes from what you do: begin an area and it shows."),
      el("div", { class: "gr-titles" }, page.titles.map((t) => el("span", { class: "gr-title" + (t.earned ? " earned" : ""),
        title: t.earned ? "Earned" : "Takes: " + t.takes }, (t.earned ? "🏅 " : "🔒 ") + t.name + (t.earned ? "" : " · " + t.takes)))));
  }

  function timeline(page) {
    if (!page.timeline.length) return section("Your story so far", el("p", { class: "empty" }, "Start a course, finish a build or log a harvest, and it's written here, dated."));
    return section("Your story so far",
      el("ol", { class: "gr-timeline" }, page.timeline.map((t) => el("li", {},
        el("span", { class: "gr-when" }, day(t.when)), el("span", { "aria-hidden": "true" }, t.icon), " " + t.text))));
  }

  MIAShell.start(async () => {
    const page = await MIA.growth();
    $("strip").replaceChildren(
      el("div", { class: "cell ok" }, el("span", { class: "n" }, page.level.sum + "/" + page.level.most), el("span", { class: "t" }, "Homestead level")),
      el("div", { class: "cell soon" }, el("span", { class: "n" }, page.areas.filter((a) => a.tier).length + "/" + page.areas.length), el("span", { class: "t" }, "Areas begun")),
      el("div", { class: "cell" }, el("span", { class: "n" }, page.land.filter((s) => s.state === "built").length + "/" + page.land.length), el("span", { class: "t" }, "Built")),
      el("div", { class: "cell" }, el("span", { class: "n" }, page.class || "—"), el("span", { class: "t" }, "Class")));
    $("panel").replaceChildren(
      section("At a glance", el("div", { class: "gr-glance" }, radar(page.areas),
        el("div", { class: "gr-legend" }, page.areas.map((a) => el("div", {}, a.icon + " " + a.name + " · ", el("strong", {}, a.tier_name)))))),
      nextSteps(page), productionSection(page), foodPlanSection(page), rotationSection(page), monthSection(page), land(page), titlesSection(page), areaRows(page), timeline(page));
  });
})();
