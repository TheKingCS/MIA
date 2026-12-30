/*
 * boards.js — the Homestead and maker business dashboards (claude, 2026-12-16, DEC-0313).
 * Draws MIA.homesteadBoard() or MIA.makerBoard() (core/homestead_boards.py), whichever the page's data-board names:
 * today's ring (daily goals done plus goals due today) with its checklist, then each panel as a glass card of rows,
 * with fill bars where a row has a percent and weekly bars for sales, then (with data-area) the area's apps as tiles.
 * Formatting only: every fact comes from core.
 */
(function () {
  "use strict";
  const { el } = MIAShell;
  const $ = (id) => document.getElementById(id);
  const SVG = "http://www.w3.org/2000/svg";

  /** The ring: an SVG circle filled to the percent, the count in the middle. */
  function ring(r) {
    const size = 140, stroke = 12, radius = (size - stroke) / 2, around = 2 * Math.PI * radius;
    const svg = document.createElementNS(SVG, "svg");
    svg.setAttribute("viewBox", "0 0 " + size + " " + size);
    svg.setAttribute("class", "board-ring-svg");
    svg.setAttribute("aria-hidden", "true");
    [["board-ring-track", around], ["board-ring-fill", around * (1 - r.pct / 100)]].forEach(([cls, offset]) => {
      const c = document.createElementNS(SVG, "circle");
      c.setAttribute("cx", size / 2); c.setAttribute("cy", size / 2); c.setAttribute("r", radius);
      c.setAttribute("class", cls);
      c.setAttribute("stroke-dasharray", String(around)); c.setAttribute("stroke-dashoffset", String(offset));
      svg.append(c);
    });
    return el("div", { class: "board-ring", role: "img", "aria-label": r.done + " of " + r.total + " done today" },
      svg, el("div", { class: "board-ring-text" }, el("span", { class: "board-ring-n" }, r.pct + "%"),
        el("span", { class: "dim" }, r.done + " of " + r.total)));
  }

  function today(r) {
    const list = r.items.length
      ? el("ul", { class: "board-checks" }, r.items.map((i) => el("li", { class: i.done ? "done" : "" },
        el("span", { class: "board-tick", "aria-hidden": "true" }, i.done ? "✓" : ""),
        el("span", {}, i.title), el("small", { class: "dim" }, i.kind === "daily" ? "Daily" : "Due today"))))
      : el("p", { class: "dim" }, "No daily goals or anything due today.");
    return el("div", { class: "glass board-today" }, ring(r),
      el("div", { class: "board-today-list" }, el("h2", { class: "pw-label" }, "Today"), list));
  }

  function row(r) {
    return el("li", { class: "board-row" + (r.tone ? " tone-" + r.tone : "") },
      el("div", { class: "board-row-main" }, el("span", { class: "board-row-title" }, r.title),
        r.sub ? el("small", { class: "dim" }, r.sub) : null,
        r.pct !== null && r.pct !== undefined ? el("span", { class: "board-bar", role: "progressbar", "aria-valuenow": String(r.pct),
          "aria-valuemin": "0", "aria-valuemax": "100", "aria-label": r.title }, el("span", { style: "width:" + Math.max(0, Math.min(100, r.pct)) + "%" })) : null),
      r.right ? el("span", { class: "board-row-right" }, r.right) : null);
  }

  function bars(list) {
    return el("div", { class: "board-weeks", role: "img", "aria-label": "Sales by week" },
      list.map((b) => el("div", { class: "board-week", title: b.label + ": " + b.amount },
        el("span", { class: "board-week-bar", style: "height:" + Math.max(2, b.pct) + "%" }),
        el("small", { class: "dim" }, b.label))));
  }

  function panel(p) {
    const head = el("h2", { class: "pw-label" }, p.title,
      p.change !== null && p.change !== undefined ? el("small", { class: p.change >= 0 ? "board-up" : "board-down" },
        " " + (p.change >= 0 ? "▲ " : "▼ ") + Math.abs(p.change) + "% on last month") : null,
      p.waiting ? el("small", { class: "board-up" }, " " + p.waiting + " waiting") : null);
    return el("section", { class: "glass board-panel board-" + p.id, "aria-label": p.title }, head,
      p.rows.length ? el("ul", { class: "board-rows" }, p.rows.map(row)) : el("p", { class: "dim" }, p.empty),
      p.bars ? bars(p.bars) : null);
  }

  /** The area's apps as tiles (the Homestead's dashboard took its hub's place, so its apps are reached from here). */
  function apps(hub) {
    if (!hub || !(hub.apps || []).length) return null;
    return el("section", { class: "hub-shortcuts board-apps" }, el("h2", { class: "hub-head" }, "Open"),
      el("div", { class: "hub-grid" }, hub.apps.map((a) => el("a", { class: "glass hub-tile", href: a.page },
        el("span", { class: "hub-ico", "aria-hidden": "true" }, (window.MIAIcons && (MIAIcons.svg(a.id) || MIAIcons.svg(a.icon))) || "•"),
        el("span", { class: "hub-name" }, a.name), el("span", { class: "hub-line" }, a.tagline || "")))));
  }

  MIAShell.start(async () => {
    const area = document.body.dataset.area;
    const [data, hub] = await Promise.all([MIA[document.body.dataset.board](), area ? MIA.hub(area).catch(() => null) : null]);
    $("hero-name").textContent = data.title;
    $("board-date").textContent = data.date_text;
    $("board-ring").replaceChildren(today(data.ring));
    $("panel").replaceChildren(...data.panels.map(panel));
    $("board-apps").replaceChildren(...[apps(hub)].filter(Boolean));
  });
})();
