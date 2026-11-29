/*
 * growth.js — My Homestead (claude, 2026-11-29): the self-reliance map. Renders MIA.growth()
 * (core/self_reliance.py): the nine areas' tiers as a radar, the land (every structure built,
 * being built or still to come), what to work on next and why, each area's courses and record,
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

  function land(page) {
    const built = page.land.filter((s) => s.state === "built").length;
    return section("Your land",
      el("p", { class: "dim" }, built ? built + " of " + page.land.length + " built. Each appears here when its Workshop project is marked Complete."
        : "Nothing built yet. A structure appears here when its Workshop project (\"Build the chicken coop\") is marked Complete."),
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
          a.tier < 5 ? el("button", { type: "button", class: "btn btn-ghost btn-small",
            onclick: () => MIAShell.act({ kind: "homestead.mission", params: { area: a.id } }) }, a.trial ? "Take The " + a.trial + " Trial" : "Make It A Mission") : null)))));
  }

  function titlesSection(page) {
    return section("Titles",
      el("p", { class: "dim" }, page.class ? "You're living as a " + page.class + ": the class comes from what you do, never picked." : "Your class comes from what you do: begin an area and it shows."),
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
      nextSteps(page), land(page), titlesSection(page), areaRows(page), timeline(page));
  });
})();
