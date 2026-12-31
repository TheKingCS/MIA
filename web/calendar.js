/*
 * calendar.js — the Calendar screen (claude, 2026-10-16).
 * Renders MIA.calendar(month) (core/calendar_view.py) as the design canvas's
 * one page (DEC-0113): Past Due and Due Today with their actions, Due Soon as
 * short lines, and the month with its dots beside them. Each item says what
 * it is and offers its own action (Done, Mark Paid...); your own
 * events can be removed; Add Event proposes event.add. Formatting only.
 * Since 2026-12-30 (DEC-0318) the week by hour comes first (web/week.js, MIA.calendarWeek); this page is Month.
 */
(function () {
  "use strict";
  const { el, act, form } = MIAShell;
  const $ = (id) => document.getElementById(id);
  let page = null, month = "", picked = null, week = null, start = "";
  // Week first (DEC-0318); the month and the lists are one press away, and he comes back to the one he used last.
  let view = "week";
  try { view = localStorage.getItem("mia.calendar.view") === "month" ? "month" : "week"; } catch (e) { /* the week */ }
  if (location.hash === "#month") view = "month";

  const btn = (label, cls, onclick) => el("button", { type: "button", class: "btn " + cls, onclick }, label);
  const section = (title, actions, ...body) =>
    el("section", { class: "glass money-section" }, el("div", { class: "sect" }, el("h2", {}, title), actions), ...body);
  const longDay = (iso) => new Date(iso + "T00:00:00").toLocaleDateString(undefined, { weekday: "short", month: "short", day: "numeric" });

  function row(item, showDate) {
    const icon = (window.MIAIcons && MIAIcons.svg(item.app)) || null;
    const sub = [showDate ? longDay(item.date) : null, item.time || null, item.detail || null].filter(Boolean).join(" · ");
    const actions = [];
    if (item.action) actions.push(btn(item.action.label, "btn-green", () => act({ kind: item.action.kind, params: item.action.params })));
    if (item.event_id) actions.push(btn("Rename", "btn-ghost", () => renameEvent(item)));  // event.rename (sweep 230)
    if (item.event_id) actions.push(btn("Remove", "btn-ghost", () => act({ kind: "event.delete", params: { event_id: item.event_id } })));
    return el("div", { class: "row cal-row" + (item.due && item.date < page.as_of ? " overdue" : "") },
      el("span", { class: "cal-ico", "aria-hidden": "true" }, icon),
      el("div", { class: "cal-main" },
        el("div", { class: "row-title" }, item.title),
        sub ? el("div", { class: "row-sub" }, sub) : null),
      el("span", { class: "chip cal-kind" }, item.kind_label),
      actions.length ? el("div", { class: "row-buttons" }, actions) : null);
  }
  const list = (items, showDate, empty) => items.length
    ? el("div", { class: "rows" }, items.map((i) => row(i, showDate))) : el("p", { class: "empty" }, empty);

  async function renameEvent(item) {
    const v = await form("Rename " + item.title, [{ name: "title", label: "New name", type: "text", required: true,
      options: [], default: item.title }], {});
    if (v) act({ kind: "event.rename", params: { event_id: item.event_id, title: v.title } });
  }

  async function addEvent(day, time) {
    const v = await form("Add Event", page.forms.event.fields, Object.assign({}, day ? { date: day } : {}, time ? { time } : {}));
    if (v) act({ kind: "event.add", params: v });
  }

  function monthView() {
    const m = page.month;
    const grid = el("div", { class: "cal-grid", role: "group", "aria-label": m.label },
      m.weekdays.map((w) => el("div", { class: "cal-wd" }, w)),
      m.days.map((d) => el("button", {
        type: "button", class: "cal-day" + (d.in_month ? "" : " out") + (d.today ? " today" : "") +
          (picked === d.date ? " picked" : "") + (d.late ? " late" : ""),
        "aria-label": longDay(d.date) + (d.count ? ", " + d.count + " things" : ""),
        onclick: () => { picked = d.date; draw(); },
      }, el("span", { class: "n" }, String(d.day)),
        el("span", { class: "dots" }, (d.kinds || []).slice(0, 4).map((k) => el("i", { class: "dot k-" + k }))))));
    const day = picked && m.by_date[picked] ? m.by_date[picked] : picked ? [] : null;
    return [el("section", { class: "glass cal-panel" }, el("div", { class: "cal-nav" },
        el("button", { type: "button", class: "cal-arrow", "aria-label": "Previous month", onclick: () => go(m.prev) }, "‹"),
        el("span", { class: "cal-month-name" }, m.label),
        el("button", { type: "button", class: "cal-arrow", "aria-label": "Next month", onclick: () => go(m.next) }, "›")), grid),
      picked ? section(longDay(picked), btn("Add Event", "btn-amber", () => addEvent(picked)),
        list(day || [], false, "Nothing on this day.")) : null];
  }

  async function go(m) { month = m; picked = null; page = await MIA.calendar(month); draw(); }

  // The canvas's one page (DEC-0113): what's past due and due today with their actions, the month with its dots,
  // and what's coming as short lines (when, what, which app). Tapping a day lists it under the month.
  const shortDay = (iso) => new Date(iso + "T00:00:00").toLocaleDateString(undefined, { weekday: "short", day: "numeric" });
  function soonLine(item) {
    return el("div", { class: "cal-soon-row" },
      el("span", { class: "cal-when" }, shortDay(item.date) + (item.time ? " " + item.time : "")),
      el("span", { class: "cal-what" }, item.title),
      el("span", { class: "cal-app k-" + item.kind }, item.kind_label));
  }
  // The week's bar: its dates as the page's title, the weeks either side, and Week or Month.
  async function goWeek(to) { start = to; week = await MIA.calendarWeek(start); draw(); }
  function show(which) {
    view = which;
    try { localStorage.setItem("mia.calendar.view", view); } catch (e) { /* this visit only */ }
    draw();
  }
  function bar() {
    const seg = el("div", { class: "seg", role: "tablist", "aria-label": "Week or month" }, [["week", "Week"], ["month", "Month"]].map(([id, label]) =>
      el("button", { type: "button", role: "tab", "aria-selected": String(view === id), onclick: () => show(id) }, label)));
    const arrow = (label, sign, to) => el("button", { type: "button", class: "cal-arrow", "aria-label": label, onclick: () => goWeek(to) }, sign);
    $("hero-name").textContent = view === "week" && week ? week.title : "Calendar";
    $("cal-bar").replaceChildren(...[
      view === "week" ? arrow("Previous week", "‹", week.prev) : null, view === "week" ? arrow("Next week", "›", week.next) : null,
      view === "week" && !week.this_week ? btn("This Week", "btn-ghost btn-small", () => goWeek("")) : null,
      view === "week" && page.past_due.length ? el("button", { type: "button", class: "chip chip-soon", onclick: () => show("month") }, page.past_due.length + " past due") : null,
      el("span", { class: "spacer" }), seg, btn("Add Event", "btn-ghost btn-small", () => addEvent(null))].filter(Boolean));
  }
  function draw() {
    bar();
    $("strip").hidden = view === "week";
    if (view === "week") {
      $("tabs").hidden = true;
      MIAWeek.draw($("panel"), week, { add: (at) => addEvent(at.date, at.time), form });
      return;
    }
    const soonItems = page.soon.flatMap((d) => d.items);
    $("strip").replaceChildren(
      el("div", { class: "cell " + (page.past_due.length ? "bad" : "ok") }, el("span", { class: "n" }, page.past_due.length), el("span", { class: "t" }, "Past Due")),
      el("div", { class: "cell soon" }, el("span", { class: "n" }, page.today.length), el("span", { class: "t" }, "Today")),
      el("div", { class: "cell ok" }, el("span", { class: "n" }, soonItems.length), el("span", { class: "t" }, "Next 2 Weeks")));
    $("tabs").hidden = true;
    const add = btn("Add Event", "btn-ghost btn-small", () => addEvent(null));
    const lists = [
      el("section", { class: "glass cal-panel cal-today" }, el("div", { class: "cal-panel-head" }, el("h2", { class: "cal-label" }, "Due Today"), add),
        list(page.today, false, "Nothing on today.")),
      page.past_due.length ? el("section", { class: "glass cal-panel cal-past needs" }, el("h2", { class: "cal-label" }, "Past Due · " + page.past_due.length),
        list(page.past_due, true, "")) : null,
      el("section", { class: "glass cal-panel cal-soon-panel" }, el("h2", { class: "cal-label" }, "Due Soon"),
        soonItems.length ? el("div", { class: "cal-soon" }, soonItems.slice(0, 12).map(soonLine))
          : el("p", { class: "empty" }, "Nothing in the next two weeks."),
        soonItems.length > 12 ? el("p", { class: "dim" }, "+" + (soonItems.length - 12) + " more: tap a day on the month.") : null),
    ];
    $("panel").replaceChildren(el("div", { class: "cal-layout" },
      ...lists.filter(Boolean), el("div", { class: "cal-month" }, ...monthView().filter(Boolean))));
  }

  MIAShell.start(async () => {
    [page, week] = await Promise.all([MIA.calendar(month), MIA.calendarWeek(start)]);
    draw();
  });
})();
