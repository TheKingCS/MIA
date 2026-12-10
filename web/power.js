/*
 * power.js — Power (claude, 2026-11-07, DEC-0125; the design canvas's Power,
 * DEC-0113). Renders MIA.power() (core/web_power.py): the outage clock on top (core/outage.py: The Power's Out /
 * The Power's Back, and what it means for the food, the generator, fish, hens and water), Energy Sources (each
 * with its latest reading per meter, a meter for a percent, when it was
 * logged, Log Reading) and Battery (this device's). Adding a source, logging
 * a reading and taking one out are actions (core/power_actions.py). Readings
 * are entered by hand; no sensors yet. Formatting only.
 */
(function () {
  "use strict";
  const { el, act, form } = MIAShell;
  const $ = (id) => document.getElementById(id);
  const TABS = [["sources", "Energy Sources"], ["battery", "Battery"], ["salvage", "Salvage"]];
  let page = null;
  let tab = TABS.some(([t]) => t === location.hash.slice(1)) ? location.hash.slice(1) : "sources";
  const btn = (label, cls, onclick) => el("button", { type: "button", class: "btn " + cls, onclick }, label);

  async function addSource() {
    const v = await form("Add a Source", page.forms.energy_source.fields, {});
    if (v) act({ kind: "energy_source.add", params: v });
  }
  async function editSource(s) {
    const v = await form("Change " + s.name, page.forms.energy_source.fields, s.values);
    if (v) act({ kind: "energy_source.edit", params: Object.assign({ source_id: s.id }, v) });
  }
  async function logReading(s) {
    const last = s.meters[0];
    const defaults = last ? { meter: last.name, unit: last.unit } : {};
    const v = await form("Log a Reading: " + s.name, page.forms.reading.fields, defaults);
    if (v) act({ kind: "energy.reading", params: Object.assign({ source_id: s.id }, v) });
  }

  // The canvas's source card: the name and its reading, a meter for a percent (amber when low), when it was
  // logged, and Log Reading.
  function sourceCard(s) {
    const main = s.meters[0];
    return el("article", { class: "glass pw-src" + (s.needs_you ? " low" : "") },
      el("div", { class: "pw-src-top" }, el("span", { class: "pw-src-name" }, s.name),
        el("span", { class: "pw-src-read" + (main && main.meter && main.meter.tone === "attention" ? " low" : "") }, main ? main.text : "No reading yet")),
      main && main.meter ? el("div", { class: "meter" }, el("div", { class: "meter-fill " + main.meter.tone, style: "width:" + main.meter.pct + "%" })) : null,
      ...s.meters.slice(1).map((m) => el("div", { class: "pw-src-more" }, el("span", {}, m.name), el("span", {}, m.text + " · " + m.when))),
      el("div", { class: "pw-src-foot" }, el("span", { class: "dim" }, main ? "Logged " + main.when : s.type,
        main && main.count > 1 ? el("a", { class: "pw-hist", href: "lab.html#" + encodeURIComponent(main.series) }, " · History ›") : null),
        el("div", { class: "row-buttons" }, btn("Log Reading", "btn-ghost btn-small", () => logReading(s)),
          btn("Change", "btn-ghost btn-small", () => editSource(s)),
          btn("Remove", "btn-ghost btn-small", () => act({ kind: "energy_source.delete", params: { source_id: s.id } })))));
  }

  function sources() {
    return [
      page.sources.length ? el("div", { class: "pw-srcs" }, page.sources.map(sourceCard))
        : el("p", { class: "empty" }, "Nothing tracked yet. Add your solar, generator, propane or a battery bank, then log a reading now and then."),
      el("p", { class: "dim pw-hand" }, "Readings are entered by hand. No sensors are connected yet."),
      btn("Add a Source", "btn-ghost", addSource),
    ];
  }

  function battery() {
    const b = page.battery;
    if (!b.available) return [el("p", { class: "empty" }, "This device has no battery to read (a desktop on mains power).")];
    return [el("section", { class: "glass pw-src" },
      el("div", { class: "pw-src-top" }, el("span", { class: "pw-src-name" }, "This device"),
        el("span", { class: "pw-src-read" + (b.meter.tone === "attention" ? " low" : "") }, b.percent + "%")),
      el("div", { class: "meter" }, el("div", { class: "meter-fill " + b.meter.tone, style: "width:" + b.meter.pct + "%" })),
      el("p", { class: "dim" }, b.plugged_in ? "Plugged in." : b.minutes_left ? "About " + b.minutes_left + " minutes left." : "On battery."))];
  }

  // The outage clock (core/outage.py): "The Power's Out" starts it; while it's out, what it means now and "The
  // Power's Back".
  function outageCard() {
    const o = page.outage || {};
    if (!o.out) return el("div", { class: "row-buttons" }, btn("The Power's Out", "btn-amber", async () => {
      const v = await MIAShell.form("When did it go out?", [{ name: "when", label: "Time (leave empty for now)", type: "text",
        required: false, options: [], default: null }], {});
      if (v) act({ kind: "outage.start", params: { when: v.when || "" } });
    }));
    return el("section", { class: "glass money-section" }, el("div", { class: "sect" }, el("h2", {}, "The Power's Out"),
      btn("The Power's Back", "btn-green", () => act({ kind: "outage.end", params: {} }))),
      el("p", {}, o.status));
  }

  // Salvage builds: pick one, say what you have, and the answer is the voice tool's own words; then the land.
  let build = null;
  function salvagePanel() {
    const sv = page.salvage || { builds: [], land: "" };
    build = build || (sv.builds[0] || {}).id;
    const chosen = sv.builds.find((b) => b.id === build) || {};
    const answer = el("p", { class: "pw-salvage-answer", "aria-live": "polite" });
    const box = el("textarea", { rows: 3, class: "pw-salvage-words", "aria-label": "What you have",
      placeholder: "For example: " + (chosen.example || "") });
    async function ask() {
      answer.textContent = "Working it out…";
      const r = await MIA.powerSalvage(build, box.value.trim() || chosen.example || "");
      answer.textContent = r.answer || r.error || "";
    }
    return [
      el("section", { class: "glass money-section" },
        el("div", { class: "sect" }, el("h2", {}, "Build from salvage")),
        el("div", { class: "row-buttons" }, sv.builds.map((b) =>
          btn(b.name, b.id === build ? "btn-small" : "btn-ghost btn-small", () => { build = b.id; draw(); }))),
        box, el("div", { class: "row-buttons" }, btn("Work it out", "", ask)), answer),
      el("section", { class: "glass money-section" },
        el("div", { class: "sect" }, el("h2", {}, "What your land could give")), el("p", {}, sv.land || "")),
    ];
  }

  function draw() {
    if (window.MIAIcons) MIAIcons.badge($("hero-icon"), "power");
    $("power-sub").textContent = page.sources.length ? page.sources.length + (page.sources.length === 1 ? " source" : " sources") + " tracked."
      : "Battery and energy sources.";
    $("tabs").hidden = false;
    $("tabs").replaceChildren(...TABS.map(([id, l]) => el("button", { type: "button", role: "tab", "aria-selected": String(id === tab),
      onclick: () => { tab = id; history.replaceState(null, "", "#" + id); draw(); } }, l)));
    $("panel").replaceChildren(outageCard(), ...(tab === "battery" ? battery() : tab === "salvage" ? salvagePanel() : sources()));
  }

  MIAShell.start(async () => {
    page = await MIA.power();
    if (!page.available) { $("panel").replaceChildren(el("p", { class: "empty" }, "Energy tracking isn't set up on this MIA.")); return; }
    draw();
  });
})();
