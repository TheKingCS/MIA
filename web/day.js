/*
 * day.js: the top of Home (Zac's video, 2026-12-30): his day typed in one line, and the board under it.
 *
 * The line shows what it was read as while he types (MIA.dayRead, core/day_line.read: no reading is done here), a
 * guessed time wears a "?" and changes when tapped, and Enter keeps it all as one action (`day.add`, one Undo). Each
 * thing then flies from the line to its place on the Today card, so what happened is seen, not announced. The board is
 * the dashboard's `board` (core/day_line.board): Today with the now line, water as a glass that fills, habits with
 * their run of days, and the days ahead. Every tick is the item's own action. Motion is off under reduced motion.
 *
 *   MIADay.render(home)   draws it from MIA.dashboard()
 */
(function () {
  "use strict";
  const { el, act } = MIAShell;
  const $ = (id) => document.getElementById(id);
  const calm = () => !window.matchMedia || matchMedia("(prefers-reduced-motion: reduce)").matches;
  const svg = (tag, attrs, ...kids) => {
    const n = document.createElementNS("http://www.w3.org/2000/svg", tag);
    Object.entries(attrs || {}).forEach(([k, v]) => n.setAttribute(k, v));
    n.append(...kids.filter(Boolean));
    return n;
  };

  // ---------------------------------------------------------------- the line
  const line = $("day-line"), input = $("day-input"), chips = $("day-chips");
  let flip = [], said = null, asked = 0, timer = 0, flying = null, sending = false;

  function drawChips(things) {
    chips.hidden = !things.length;
    chips.replaceChildren(...things.map((t) => el("li", { class: "day-thing", "data-title": t.title },
      el("strong", {}, t.title), t.chips.map((c) => c.endsWith("?")
        ? el("button", { type: "button", class: "day-chip guess", "aria-label": c.slice(0, -1) + ", a guess. Change it",
          onclick: () => { flip = flip.includes(t.n) ? flip.filter((n) => n !== t.n) : flip.concat(t.n); ask(true); input.focus(); } },
        c, el("small", {}, "tap to change"))
        : el("span", { class: "day-chip" }, c)))));
  }
  async function ask(now) {
    clearTimeout(timer);
    const text = input.value;
    if (!text.trim()) { flip = []; said = null; asked += 1; drawChips([]); return; }
    if (!now) { timer = setTimeout(() => ask(true), 90); return; }
    const mine = ++asked;
    try {
      const found = await MIA.dayRead(text, flip);
      if (mine !== asked) return;  // he has typed on since
      said = { text, at: found.said_at };
      drawChips(found.things || []);
    } catch (e) { /* the chips stay as they were; Enter still says what's wrong */ }
  }
  input.addEventListener("input", () => ask());
  line.addEventListener("submit", async (e) => {
    e.preventDefault();
    const text = input.value.trim();
    if (!text || sending) return;
    sending = true;
    // where each thing is now, so it can fly from here to its row
    flying = Array.from(chips.children).map((c) => ({ title: c.dataset.title, from: c.querySelector("strong").getBoundingClientRect() }));
    const params = { text, flip };
    if (said && said.text.trim() === text && said.at) params.said_at = said.at;
    try {
      const done = await act({ kind: "day.add", params }, { quick: true });
      if (done && done.status === "executed") { input.value = ""; flip = []; ask(); } else flying = null;
    } finally { sending = false; }
  });

  /** Each new thing as a small pill, from where it was typed to its row on the Today card. */
  function fly() {
    const all = flying; flying = null;
    if (!all || calm()) return;
    all.forEach((f, i) => {
      const row = Array.from(document.querySelectorAll("#board-today li")).find((r) => r.dataset.title === f.title);
      const to = (row || $("board-days")).getBoundingClientRect();
      const pill = el("span", { class: "day-fly", "aria-hidden": "true" }, f.title);
      document.body.append(pill);
      const x = to.left + (row ? 34 : to.width / 3), y = to.top + 4, delay = i * 90;
      if (row) row.animate([{ opacity: 0 }, { opacity: 0, offset: 0.8 }, { opacity: 1 }], { duration: 720 + delay, easing: "linear" });
      pill.animate([
        { transform: `translate(${f.from.left}px, ${f.from.top}px)`, opacity: 0 },
        { transform: `translate(${f.from.left + 10}px, ${f.from.top - 14}px) scale(1.06)`, opacity: 1, offset: 0.2 },
        { transform: `translate(${x}px, ${y}px)`, opacity: 0.9, offset: 0.92 },
        { transform: `translate(${x}px, ${y}px)`, opacity: 0 },
      ], { duration: 720, delay, easing: "cubic-bezier(0.5, 0, 0.15, 1)", fill: "both" }).onfinish = () => pill.remove();
    });
  }

  // ---------------------------------------------------------------- ticks
  /** A round tick whose ring closes as it's pressed, then the item's own action runs. */
  function tick(item) {
    const b = el("button", { type: "button", class: "ring" + (item.done ? " on" : ""), disabled: !item.action,
      role: "checkbox", "aria-checked": String(!!item.done), "aria-label": item.title });
    b.append(svg("svg", { viewBox: "0 0 24 24", "aria-hidden": "true" },
      svg("circle", { class: "ring-track", cx: 12, cy: 12, r: 10 }), svg("circle", { class: "ring-fill", cx: 12, cy: 12, r: 10, pathLength: 1 }),
      svg("path", { class: "ring-check", d: "M7.5 12.4l3 3 6-6.6", pathLength: 1 })));
    b.onclick = async () => {
      if (b.classList.contains("busy")) return;
      b.classList.add("busy");
      if (!item.done) b.classList.add("closing");
      // a mission with rewards, a bill, upkeep: those still ask first; a plain tick doesn't
      const quick = /^(event\.done|mission\.reopen)$/.test(item.action.kind) || (item.action.kind === "mission.complete" && item.plain);
      const done = await act(item.action, { quick, plain: quick });
      if (!done || done.status !== "executed") b.classList.remove("busy", "closing");
    };
    return b;
  }
  const row = (item, end) => el("li", { class: (item.done ? "done " : "") + (item.late ? "late" : ""), "data-title": item.title },
    tick(item), el("span", { class: "board-what" }, item.page ? el("a", { href: item.page }, item.title) : item.title,
      item.detail ? el("small", {}, item.detail) : null), end ? el("span", { class: "board-end" }, end) : null);

  function today(b) {
    const items = b.today || [], out = [];
    // the now line sits between what has gone by and what's ahead
    const now = el("li", { class: "now", "aria-label": "Now, " + b.now.clock }, el("span", {}, "Now"), el("i"), el("time", {}, b.now.clock));
    let placed = false;
    items.forEach((i) => {
      if (!placed && !(i.time && i.time <= b.now.time)) { out.push(now); placed = true; }
      out.push(row(i, i.clock));
    });
    if (!placed && items.length) out.push(now);
    $("board-today").replaceChildren(...out);
    const done = items.filter((i) => i.done).length;
    $("board-today-count").textContent = items.length ? done + " of " + items.length + " done" : "";
    $("board-today-empty").hidden = items.length > 0;
  }

  function habits(b) {
    const list = b.habits || [];
    $("board-habits").replaceChildren(...list.map((h) => row(h, h.days === 1 ? "1 day" : h.days + " days")));
    $("board-habits-count").textContent = list.length ? list.filter((h) => h.done).length + " of " + list.length : "";
    $("board-habits-empty").hidden = list.length > 0;
  }

  // ---------------------------------------------------------------- the glass of water
  let level = null, glass = null;
  const TOP = 18, FOOT = 132;  // the inside of the glass, in the drawing's own units
  function buildGlass() {
    const wave = (y, amp, cls) => svg("path", { class: cls, d: "M-120 " + y + " q 15 " + -amp + " 30 0" + " t 30 0".repeat(8) + " V 170 H -120 Z" });
    const water = svg("g", { class: "glass-level" }, wave(2, 5, "wave back"), wave(3, 6, "wave front"));
    const bubbles = svg("g", { class: "glass-bubbles" }, ...[[42, 0], [50, 0.12], [46, 0.24], [55, 0.34], [38, 0.44]].map(([x, d]) =>
      svg("circle", { cx: x, cy: 96, r: 1.6 + (x % 3) * 0.5, style: "animation-delay:" + d + "s" })));
    glass = svg("svg", { class: "water-glass", viewBox: "0 0 96 146", "aria-hidden": "true" },
      svg("defs", {}, svg("clipPath", { id: "glass-in" }, svg("path", { d: "M11 12 L19 130 Q20 134 24 134 H72 Q76 134 77 130 L85 12 Z" }))),
      svg("g", { "clip-path": "url(#glass-in)" }, water, bubbles),
      svg("rect", { class: "glass-pour", x: 46, y: -24, width: 4, height: 150, rx: 2 }),
      svg("path", { class: "glass-wall", d: "M8 8 L17 132 Q18 138 24 138 H72 Q78 138 79 132 L88 8" }),
      svg("ellipse", { class: "glass-rim", cx: 48, cy: 8, rx: 40, ry: 4 }),
      svg("path", { class: "glass-shine", d: "M20 26 L26 118" }),
      ...[0.25, 0.5, 0.75].map((k) => svg("path", { class: "glass-mark", d: "M" + (76 + 6 * k) + " " + (FOOT - (FOOT - TOP) * k) + " h-7" })));
    $("water-glass").replaceChildren(glass);
  }
  function water(w) {
    $("board-water").hidden = !w;
    if (!w) return;
    if (!glass) buildGlass();
    const next = Math.max(0, Math.min(1, w.oz / w.goal)), rose = level !== null && next > level;
    glass.style.setProperty("--level", (FOOT + 4 - (FOOT - TOP) * next) + "px");
    glass.classList.toggle("dry", next === 0);
    if (rose && !calm()) {
      glass.classList.remove("pouring"); void glass.getBoundingClientRect(); glass.classList.add("pouring");
      setTimeout(() => glass.classList.remove("pouring"), 1700);
    }
    level = next;
    $("water-oz").textContent = String(w.oz);
    $("water-of").textContent = " of " + w.goal + " oz";
    $("water-left").textContent = w.left ? w.left + " oz to go" : "Target reached";
    $("water-adds").replaceChildren(...w.adds.map((a) => el("button", { type: "button", class: "day-chip",
      "aria-label": "Add " + a.params.amount + " ounces of water",
      onclick: () => act({ kind: a.kind, params: a.params }, { quick: true }) }, a.label)));
  }

  function days(list) {
    $("board-days").replaceChildren(...(list || []).map((d, i) => el("a", { class: "day-of" + (i ? "" : " is-today"), href: "calendar.html",
      "aria-label": d.label + " " + d.day + ", " + (d.count === 1 ? "1 thing" : d.count + " things") },
      el("span", {}, d.label + (d.month ? ", " + d.month : "")), el("strong", {}, String(d.day)),
      el("span", { class: "dots", "aria-hidden": "true" }, Array.from({ length: Math.min(4, d.count) }, () => el("i")),
        d.count > 4 ? el("small", {}, "+" + (d.count - 4)) : null))));
  }

  document.querySelectorAll("[data-day-try]").forEach((b) => b.addEventListener("click", () => {
    input.value = b.dataset.dayTry; input.focus(); ask(true);
  }));

  function render(home) {
    const b = home.board;
    $("board").hidden = !b;
    if (!b) return;
    today(b); habits(b); water(b.water); days(b.days);
    if (flying) fly();
  }
  window.MIADay = { render };
})();
