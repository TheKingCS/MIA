/*
 * week.js: the Calendar's week (DEC-0318, from Zac's video): seven days as columns, each thing a block at its hour,
 * the now line across, what has no hour in a row at the top. Drawn from MIA.calendarWeek() (core/calendar_week.py,
 * which works out every block's place). Pressing an empty hour adds there; pressing a block opens its card; one of his
 * own events drags to another hour or day with a mouse (`event.move`, one Undo), and moves from its card on a phone.
 *
 *   MIAWeek.draw(box, week, {go, add, form})   go(start): another week; add({date, time}): the Add Event form
 */
(function () {
  "use strict";
  const { el, act } = MIAShell;
  const HOUR = 54;  // an hour's height, in pixels
  const STEP = 15;  // dragging lands on quarter hours
  const hourText = (h) => (h % 12 || 12) + (h % 24 < 12 ? " AM" : " PM");
  const hhmm = (m) => String(Math.floor(m / 60)).padStart(2, "0") + ":" + String(m % 60).padStart(2, "0");
  const clock = (m) => (Math.floor(m / 60) % 12 || 12) + ":" + String(m % 60).padStart(2, "0") + (m < 720 ? " AM" : " PM");
  let scrolled = "", ticking = 0;

  function card(item, how) {
    const d = el("dialog", { class: "confirm week-card", "aria-label": item.title });
    const close = () => { d.close(); d.remove(); };
    const btn = (label, cls, fn) => el("button", { type: "button", class: "btn " + cls, onclick: () => { close(); fn(); } }, label);
    const day = new Date(item.date + "T00:00:00").toLocaleDateString(undefined, { weekday: "long", month: "long", day: "numeric" });
    d.append(el("h3", {}, item.title),
      el("p", { class: "dim" }, [day, item.clock, item.minutes ? item.minutes + " min" : null].filter(Boolean).join(" · ")),
      ...[item.detail ? el("p", {}, item.detail) : null,
        item.event_id ? (item.repeats ? el("p", { class: "dim" }, "Repeats " + item.repeats + ".") : null) : el("p", { class: "dim" }, item.kind_label)].filter(Boolean),
      el("div", { class: "confirm-actions" }, ...[
        item.action ? btn(item.action.label, "btn-green", () => act({ kind: item.action.kind, params: item.action.params }, { quick: item.action.kind === "event.done" })) : null,
        item.event_id ? btn("Move", "btn-ghost", async () => {
          const v = await how.form("Move " + item.title, [
            { name: "date", label: "Day", type: "date", required: true, options: [] },
            { name: "time", label: "Time, like 2:30 pm", type: "text", required: false, options: [] }], { date: item.date, time: item.clock });
          if (v) act({ kind: "event.move", params: { event_id: item.event_id, date: v.date || item.date, time: v.time || "anytime" } }, { quick: !item.repeats });
        }) : null,
        item.event_id ? btn("Remove", "btn-ghost", () => act({ kind: "event.delete", params: { event_id: item.event_id } })) : null,
        el("button", { type: "button", class: "btn btn-ghost", onclick: close }, "Close")].filter(Boolean)));
    d.oncancel = (e) => { e.preventDefault(); close(); };
    d.onclick = (e) => { if (e.target === d) close(); };
    document.body.append(d);
    d.showModal();
  }

  // Dragging: the block follows the pointer, saying the time it would land on; let go and it's moved.
  function draggable(node, b, week, how) {
    node.addEventListener("pointerdown", (e) => {
      if (e.pointerType === "touch" || e.button || e.target.closest(".ring")) return;
      const box = node.getBoundingClientRect(), from = { x: e.clientX, y: e.clientY }, grab = e.clientY - box.top;
      let ghost = null, to = null;
      const move = (ev) => {
        if (!ghost && Math.hypot(ev.clientX - from.x, ev.clientY - from.y) < 6) return;
        if (!ghost) {
          ghost = node.cloneNode(true);
          ghost.classList.add("dragging");
          node.classList.add("lifted");
          document.body.classList.add("week-dragging");
        }
        const col = Array.from(document.querySelectorAll(".week-col")).find((c) => {
          const r = c.getBoundingClientRect();
          return ev.clientX >= r.left && ev.clientX < r.right;
        });
        if (!col) return;
        const raw = (ev.clientY - grab - col.getBoundingClientRect().top) / HOUR * 60 + week.from_hour * 60;
        const at = Math.max(week.from_hour * 60, Math.min(week.to_hour * 60 - STEP, Math.round(raw / STEP) * STEP));
        to = { date: col.dataset.date, minutes: at };
        if (ghost.parentNode !== col) col.append(ghost);
        ghost.style.cssText = `top:${(at - week.from_hour * 60) / 60 * HOUR}px;height:${b.length / 60 * HOUR - 3}px;left:2px;width:calc(100% - 4px)`;
        const when = ghost.querySelector(".week-when");
        if (when) when.textContent = clock(at);
      };
      const end = async (ev) => {
        document.removeEventListener("pointermove", move);
        document.removeEventListener("pointerup", end);
        document.removeEventListener("pointercancel", end);
        document.body.classList.remove("week-dragging");
        if (!ghost) return;
        node.dataset.dragged = "1";  // the click that follows a drag isn't a press
        setTimeout(() => { delete node.dataset.dragged; }, 0);
        const same = !to || (to.date === b.date && to.minutes === b.start);
        const done = ev.type === "pointerup" && !same
          ? await act({ kind: "event.move", params: { event_id: b.event_id, date: to.date, time: hhmm(to.minutes) } }, { quick: true }) : null;
        if (!done || done.status !== "executed") { ghost.remove(); node.classList.remove("lifted"); }
      };
      document.addEventListener("pointermove", move);
      document.addEventListener("pointerup", end);
      document.addEventListener("pointercancel", end);
    });
  }

  function block(b, week, how) {
    const wide = 100 / b.columns, short = b.length < 50;
    const node = el("div", { class: "week-block" + (b.done ? " done" : "") + (b.late ? " late" : "") + (short ? " short" : "") + (b.columns > 1 ? " narrow" : "") + (b.movable ? " movable" : "") + (b.event_id ? "" : " from-" + b.kind),
      role: "button", tabindex: "0", "aria-label": b.title + ", " + b.clock,
      style: `top:${(b.start - week.from_hour * 60) / 60 * HOUR}px;height:${b.length / 60 * HOUR - 3}px;left:calc(${b.column * wide}% + 2px);width:calc(${wide}% - 4px)`,
      onclick: (e) => { e.stopPropagation(); if (!node.dataset.dragged) card(b, how); },
      onkeydown: (e) => { if (e.target === node && (e.key === "Enter" || e.key === " ")) { e.preventDefault(); card(b, how); } } },
      b.event_id ? MIARing.tick(b) : null,
      el("span", { class: "week-words" }, el("strong", {}, b.title), el("small", { class: "week-when" }, b.clock)));
    if (b.movable) draggable(node, b, week, how);
    return node;
  }

  function draw(box, week, how) {
    clearInterval(ticking);
    const hours = Array.from({ length: week.to_hour - week.from_hour }, (_, i) => week.from_hour + i);
    const tall = hours.length * HOUR;
    const old = box.querySelector(".week-scroll");
    const was = old ? { top: old.scrollTop, left: old.scrollLeft } : null;
    const now = el("div", { class: "week-now", "aria-hidden": "true" }, el("span", {}, week.now.clock));
    const place = (minutes) => {
      const y = (minutes - week.from_hour * 60) / 60 * HOUR;
      now.style.top = y + "px";
      now.hidden = y < 0 || y > tall;
    };
    place(week.now.minutes);
    const grid = el("div", { class: "week-grid" },
      el("div", { class: "week-corner" }),
      week.days.map((d) => el("div", { class: "week-day-head" + (d.today ? " is-today" : "") }, el("span", {}, d.weekday), el("strong", {}, String(d.day)))),
      el("div", { class: "week-any-label" }, "Any time"),
      week.days.map((d) => el("div", { class: "week-any" + (d.today ? " is-today" : "") },
        d.anytime.map((i) => el("div", { class: "week-chip" + (i.done ? " done" : "") + (i.late ? " late" : ""), role: "button", tabindex: "0",
          onclick: () => card(i, how), onkeydown: (e) => { if (e.target === e.currentTarget && e.key === "Enter") card(i, how); } },
        i.event_id ? MIARing.tick(i) : null, el("span", {}, i.title))),
        el("button", { type: "button", class: "week-plus", "aria-label": "Add to " + d.weekday + " " + d.day, onclick: () => how.add({ date: d.date }) }, "+"))),
      el("div", { class: "week-hours", style: "height:" + tall + "px" }, hours.map((h) => el("span", { style: "height:" + HOUR + "px" }, hourText(h)))),
      week.days.map((d) => el("div", { class: "week-col" + (d.today ? " is-today" : ""), "data-date": d.date, style: `height:${tall}px;--hour:${HOUR}px`,
        onclick: (e) => {
          const at = Math.floor((e.clientY - e.currentTarget.getBoundingClientRect().top) / HOUR * 2) * 30 + week.from_hour * 60;
          how.add({ date: d.date, time: clock(at) });
        } }, d.blocks.map((b) => block(b, week, how)), d.today ? now : null)));
    const scroll = el("div", { class: "week-scroll glass", tabindex: "0", "aria-label": "The week by hour" }, grid);
    box.replaceChildren(scroll);
    if (was && scrolled === week.start) { scroll.scrollTop = was.top; scroll.scrollLeft = was.left; }
    else {
      // open on now (this week), else on the first thing
      const first = Math.min(...week.days.flatMap((d) => d.blocks.map((b) => b.start)), 9 * 60);
      const at = week.this_week ? week.now.minutes - 150 : first - 30;
      scroll.scrollTop = Math.max(0, (at - week.from_hour * 60) / 60 * HOUR);
      const today = scroll.querySelector(".week-day-head.is-today");
      if (today && scroll.scrollWidth > scroll.clientWidth) scroll.scrollLeft = Math.max(0, today.offsetLeft - 60);
      scrolled = week.start;
    }
    if (week.this_week) ticking = setInterval(() => {
      const t = new Date();
      now.firstChild.textContent = clock(t.getHours() * 60 + t.getMinutes());
      place(t.getHours() * 60 + t.getMinutes());
    }, 30000);
  }
  window.MIAWeek = { draw };
})();
