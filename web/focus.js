/*
 * focus.js: the Focus timer (DEC-0318, core/focus_timer.py). The timer is kept by MIA, not this page: this draws where
 * it is, counts the seconds between readings, and chimes when it ends if the sound is on. Closing the page changes
 * nothing. Each button is a focus.* action.
 */
(function () {
  "use strict";
  const { el, act } = MIAShell;
  const $ = (id) => document.getElementById(id);
  const KEY = "mia.focus.sound";
  let page = null, dial = null, read = 0, timer = 0, minutes = 0, ending = false;
  let sound = true;
  try { sound = localStorage.getItem(KEY) !== "off"; } catch (e) { /* on */ }

  const said = (m) => m >= 60 ? Math.floor(m / 60) + " h" + (m % 60 ? " " + (m % 60) + " min" : "") : m + " min";
  const left = (s) => { s = Math.max(0, Math.ceil(s)); return Math.floor(s / 60) + ":" + String(s % 60).padStart(2, "0"); };
  const go = (kind, params) => act({ kind: "focus." + kind, params: params || {} }, { quick: true });

  function chime() {
    if (!sound) return;
    try {
      const a = new AudioContext();
      [523.25, 783.99].forEach((f, i) => {
        const o = a.createOscillator(), g = a.createGain(), t = a.currentTime + i * 0.35;
        o.frequency.value = f; g.gain.setValueAtTime(0, t); g.gain.linearRampToValueAtTime(0.16, t + 0.03); g.gain.exponentialRampToValueAtTime(0.001, t + 1.8);
        o.connect(g).connect(a.destination); o.start(t); o.stop(t + 1.9);
      });
    } catch (e) { /* no sound here */ }
  }
  function count() {
    const r = page && page.running;
    if (!r) return;
    const gone = r.elapsed + (r.paused ? 0 : (performance.now() - read) / 1000), all = r.minutes * 60;
    dial.set(gone / all, left(all - gone), r.paused ? "Paused" : r.what || "Focus time");
    document.title = left(all - gone) + (r.what ? " · " + r.what : "") + " — MIA";
    if (gone >= all && !ending) {
      ending = true;
      chime();
      MIAShell.refresh ? MIAShell.refresh() : draw();
    }
  }

  function setup() {
    const what = el("input", { class: "focus-what", id: "focus-what", maxlength: "80", placeholder: "What are you focusing on?", "aria-label": "What are you focusing on?", autocomplete: "off" });
    const lengths = el("div", { class: "focus-row", role: "group", "aria-label": "How long" }, page.lengths.map((n) =>
      el("button", { type: "button", class: "day-chip", "aria-pressed": String(n === minutes), onclick: () => {
        minutes = n; dial.set(0, n + ":00", "Focus time");
        lengths.querySelectorAll("button").forEach((b) => b.setAttribute("aria-pressed", String(b.textContent === n + " min")));
      } }, n + " min")));
    dial.set(0, minutes + ":00", "Focus time");
    return el("form", { class: "focus-set", onsubmit: (e) => { e.preventDefault(); go("start", { minutes, what: what.value.trim() }); } },
      what,
      page.picks.length ? el("div", { class: "focus-row", "aria-label": "From today" }, page.picks.map((p) =>
        el("button", { type: "button", class: "day-chip", onclick: () => { what.value = p; } }, p))) : null,
      lengths, el("button", { type: "submit", class: "focus-go" }, "Start"));
  }
  function going(r) {
    return el("div", { class: "focus-set" }, el("div", { class: "focus-row" },
      el("button", { type: "button", class: "focus-go", onclick: () => go(r.paused ? "resume" : "pause") }, r.paused ? "Go On" : "Pause"),
      el("button", { type: "button", class: "btn btn-ghost", onclick: () => go("finish") }, "Finish And Save"),
      el("button", { type: "button", class: "btn btn-ghost", onclick: () => act({ kind: "focus.drop", params: {} }) }, "Stop Without Saving")));
  }

  function draw() {
    clearInterval(timer);
    document.title = "Focus — MIA";
    if (!page.available) { $("panel").replaceChildren(el("p", { class: "empty" }, "Focus isn't set up on this MIA.")); return; }
    if (!minutes) minutes = page.usual;
    dial = MIARing.dial();
    ending = false;
    const top = Math.max(30, ...page.week.map((d) => d.minutes));
    $("panel").replaceChildren(el("div", { class: "focus-page" },
      el("section", { class: "glass focus-stage", "aria-label": "Timer" }, dial.node, page.running ? going(page.running) : setup(),
        el("label", { class: "tick-row" }, el("input", { type: "checkbox", checked: sound || null, onchange: (e) => {
          sound = e.target.checked;
          try { localStorage.setItem(KEY, sound ? "on" : "off"); } catch (x) { /* this visit only */ }
        } }), "Soft sound when time is up")),
      el("div", { class: "focus-side" },
        el("section", { class: "glass" }, el("h2", {}, "Today"), el("p", { class: "focus-total" }, said(page.today)),
          page.today_on.length ? el("ul", { class: "focus-on" }, page.today_on.map((o) => el("li", {}, el("span", {}, o.what), el("span", {}, said(o.minutes)))))
            : el("p", { class: "dim" }, "Nothing kept yet today.")),
        el("section", { class: "glass" }, el("h2", {}, "Last 7 Days · " + said(page.week_minutes)),
          el("div", { class: "focus-week" }, page.week.map((d) => el("div", { title: d.label + ": " + said(d.minutes), role: "img", "aria-label": d.label + ": " + said(d.minutes) },
            el("i", { style: "height:" + Math.round(74 * d.minutes / top) + "%" }), d.label === "Today" ? "Today" : d.label)))))));
    if (page.ended) MIAShell.say(page.ended.minutes + " minutes" + (page.ended.what ? " on " + page.ended.what : "") + ", kept.");
    if (page.running) { count(); timer = setInterval(count, 500); }
  }

  MIAShell.start(async () => { page = await MIA.focus(); read = performance.now(); draw(); });
})();
