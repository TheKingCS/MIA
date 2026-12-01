/*
 * inventions.js — Inventions (claude, 2026-11-30): his homestead tech ideas, sketch to design. Renders
 * MIA.inventions() (core/inventions.py): a sketch sent here is read by the PC's vision model
 * (POST /api/inventions/sketch) and kept with Keep It (invention.add); each invention shows its building blocks
 * (counts changed with invention.update), the cheaper or simpler choices, the questions to decide, the parts with
 * prices, the ESP32's pins and wiring, the power budget, the rules, the firmware (Copy) and the build steps, with
 * Put On My Bench (invention.bench). Every fact is core's; nothing here works anything out.
 */
(function () {
  "use strict";
  const { el } = MIAShell;
  const $ = (id) => document.getElementById(id);
  const section = (title, ...body) =>
    el("section", { class: "glass money-section" }, el("div", { class: "sect" }, el("h2", {}, title)), ...body);
  const btn = (label, cls, onclick) => el("button", { type: "button", class: "btn " + cls, onclick }, label);
  const dollars = (n) => "$" + Number(n || 0).toFixed(2);
  let page = null;

  // A sketch: sent, read, then kept on his press.
  function sketchSection() {
    const out = el("div", {});
    const file = el("input", { type: "file", accept: "image/*", capture: "environment", hidden: true,
      onchange: async () => {
        const f = file.files && file.files[0];
        if (!f) return;
        out.replaceChildren(el("p", { class: "dim" }, "Reading your sketch…"));
        try {
          const got = await MIA.upload("/api/inventions/sketch", f, {});
          out.replaceChildren(readCard(got));
        } catch (e) {
          out.replaceChildren(el("p", { class: "warn" }, e.message));
        }
        file.value = "";
      } });
    return section("Send A Sketch",
      el("p", { class: "dim" }, "A photo of your drawing: MIA reads its words and what's drawn, and suggests how to build it."),
      el("div", { class: "row-buttons" }, btn("Send A Sketch", "btn-amber", () => file.click()),
        btn("Describe It Instead", "btn-ghost", describe)), file, out);
  }

  function readCard(got) {
    const blocks = Object.entries(got.idea.blocks);
    return el("div", { class: "glass craft-card" },
      el("h3", {}, got.title || "Your sketch"),
      el("pre", { class: "inv-read" }, got.words),
      blocks.length ? el("p", {}, "Blocks: " + blocks.map(([b, c]) => name(b) + (c > 1 ? " ×" + c : "")).join(", ")) : null,
      got.idea.questions.length ? el("ul", {}, got.idea.questions.map((q) => el("li", {}, q))) : null,
      el("div", { class: "row-buttons" }, btn("Keep It", "btn-amber", async () => {
        const v = await MIAShell.form("Keep This Invention", [
          { name: "name", label: "Name", type: "text", required: true },
          { name: "plants", label: "How many plants", type: "int", default: got.plants || 1 },
          { name: "need", label: "What it's for", type: "textarea" }], { name: got.title });
        if (v) MIAShell.act({ kind: "invention.add", params: { name: v.name, need: v.need, plants: v.plants,
          sketch_file: got.file, sketch_words: got.words } });
      })));
  }

  async function describe() {
    const v = await MIAShell.form("Describe Your Idea", [
      { name: "name", label: "Name", type: "text", required: true },
      { name: "need", label: "What should it do?", type: "textarea", required: true },
      { name: "plants", label: "How many plants", type: "int", default: 1 }]);
    if (v) MIAShell.act({ kind: "invention.add", params: v });
  }

  const name = (id) => ((page.blocks || []).find((b) => b.id === id) || { name: id }).name;

  function setBlocks(inv, blocks) {
    MIAShell.act({ kind: "invention.update", params: { invention_id: inv.id, blocks } }, { quick: true });
  }

  function blockRows(inv) {
    const rows = Object.entries(inv.blocks).map(([b, c]) => el("div", { class: "row" },
      el("div", { class: "row-title" }, name(b)),
      el("div", { class: "row-buttons" },
        btn("−", "btn-ghost btn-small", () => setBlocks(inv, Object.assign({}, inv.blocks, { [b]: c - 1 }))),
        el("span", { class: "dim" }, "× " + c),
        btn("+", "btn-ghost btn-small", () => setBlocks(inv, Object.assign({}, inv.blocks, { [b]: c + 1 }))))));
    const missing = (page.blocks || []).filter((b) => !(b.id in inv.blocks));
    const add = missing.length ? el("select", { "aria-label": "Add a block", onchange: (e) => {
      if (e.target.value) setBlocks(inv, Object.assign({}, inv.blocks, { [e.target.value]: 1 }));
    } }, el("option", { value: "" }, "Add a block…"), missing.map((b) => el("option", { value: b.id }, b.name + " · " + dollars(b.cost)))) : null;
    return el("div", {}, el("div", { class: "rows" }, rows), add);
  }

  function alternatives(inv) {
    const usable = inv.alternatives.filter((a) => !(a.use in inv.blocks));
    if (!usable.length) return null;
    return el("div", {}, el("h4", {}, "Cheaper or simpler"), el("div", { class: "rows" }, usable.map((a) => el("div", { class: "row" },
      el("div", {}, el("div", { class: "row-title" }, name(a.use) + " instead of " + name(a.instead_of).toLowerCase()), el("div", { class: "row-sub" }, a.why)),
      btn("Use This", "btn-ghost btn-small", () => {
        const blocks = Object.assign({}, inv.blocks);
        blocks[a.use] = blocks[a.instead_of] || 1;
        delete blocks[a.instead_of];
        setBlocks(inv, blocks);
      })))));
  }

  function designPart(inv) {
    const d = inv.design;
    if (!d) return el("p", { class: "warn" }, inv.problem);
    const p = d.power;
    return el("div", {},
      el("h4", {}, "Parts · about " + dollars(d.cost) + " (typical prices, " + d.prices_as_of + ")"),
      el("div", { class: "rows" }, d.parts.map((r) => el("div", { class: "row money-row" },
        el("div", { class: "row-title" }, r.part + (r.count > 1 ? " × " + r.count : "")), el("span", { class: "dim" }, dollars(r.total))))),
      el("h4", {}, "Wiring"), el("ol", {}, d.wiring.map((w) => el("li", {}, w))),
      el("h4", {}, "Power"), el("p", {}, Object.entries(p.rails).map(([r, a]) => r + " up to " + a + " A").join(" · ") +
        " · " + (p.supply_ok ? "the 12 V 5 A supply covers it" : "more than one 12 V 5 A supply") +
        " · about " + p.wh_a_day + " Wh a day" + (p.solar_ok ? " (a 20 W panel covers it)" : "")),
      el("h4", {}, "Rules"), el("p", {}, "Water below " + d.rules.water_below + "% soil for " + d.rules.water_seconds + " s, at most every " +
        d.rules.water_gap_minutes + " min; feed " + d.rules.dose_ml + " ml every " + d.rules.dose_days + " days; open above " +
        d.rules.open_above + " °C, close below " + d.rules.close_below + " °C."),
      btn("Change The Rules", "btn-ghost btn-small", async () => {
        const v = await MIAShell.form("The Rules", Object.keys(page.rules).map((k) => ({ name: k, label: k.replace(/_/g, " "), type: "number" })), d.rules);
        if (v) MIAShell.act({ kind: "invention.update", params: { invention_id: inv.id, rules: v } });
      }),
      d.notes.length ? el("div", {}, el("h4", {}, "Good to know"), el("ul", {}, d.notes.map((n) => el("li", {}, n)))) : null,
      d.prints && d.prints.length ? el("div", {}, el("h4", {}, "Print these"), el("div", { class: "rows" }, d.prints.map((p) => el("div", { class: "row" },
        el("div", {}, el("div", { class: "row-title" }, p.name + (p.count > 1 ? " × " + p.count : "")), el("div", { class: "row-sub" }, p.why)),
        btn("Make It", "btn-ghost btn-small", () => MIAShell.act({ kind: "printcatalog.make", params: { item: p.item, sizes: p.sizes } })))))) : null,
      el("h4", {}, "Build it"), el("ol", {}, d.steps.map((s) => el("li", {}, s))),
      el("details", {}, el("summary", {}, "The firmware (ESP32)"), el("pre", { class: "inv-code" }, d.firmware)),
      el("p", { class: "dim" }, d.connected ? "Sends " + d.readings.map((r) => r.label).join(", ") + " to MIA once a minute (the Lab graphs them)."
        : d.readings.length ? "Connect it and the firmware sends " + d.readings.map((r) => r.label).join(", ") + " to MIA." : ""),
      el("div", { class: "row-buttons" },
        d.readings.length ? btn(d.connected ? "Reconnect (New Keys)" : "Connect To MIA", "btn-ghost btn-small", async () => {
          try {
            const got = await MIA.inventionConnect(inv.id);
            MIAShell.copy(got.secrets_h);
            MIAShell.say("Made " + got.sensors.length + " Lab sensors. Their keys are copied as secrets.h: paste it into src/secrets.h now, with your Wi-Fi. They're shown only this once.");
            MIAShell.refresh();
          } catch (e) { MIAShell.say(e.message); }
        }) : null,
        btn("Copy The Firmware", "btn-ghost btn-small", () => { MIAShell.copy(d.firmware); MIAShell.say("Copied " + inv.name + "'s firmware."); }),
        btn("Make It A Mission", "btn-ghost btn-small", () => MIAShell.act({ kind: "invention.mission", params: { invention_id: inv.id } })),
        btn("Put On My Bench", "btn-amber btn-small", () => MIAShell.act({ kind: "invention.bench", params: { invention_id: inv.id } }))));
  }

  // A trend line of the last day's values, drawn from core's numbers.
  function trend(values) {
    if (!values || values.length < 2) return null;
    const lo = Math.min(...values), hi = Math.max(...values), span = hi - lo || 1;
    const pts = values.map((v, i) => (i * 100 / (values.length - 1)).toFixed(1) + "," + (28 - ((v - lo) / span) * 24).toFixed(1)).join(" ");
    const NS = "http://www.w3.org/2000/svg";
    const svg = document.createElementNS(NS, "svg");
    svg.setAttribute("viewBox", "0 0 100 30");
    svg.setAttribute("class", "inv-trend");
    svg.setAttribute("aria-hidden", "true");
    const line = document.createElementNS(NS, "polyline");
    line.setAttribute("points", pts);
    svg.appendChild(line);
    return svg;
  }

  function livePanel(inv) {
    const p = inv.panel;
    if (!p) return null;
    return el("div", { class: "glass inv-panel" },
      el("h4", {}, p.quiet ? "Live · not heard from lately" : "Live · heard " + (p.heard || "").replace("T", " ")),
      p.needs.length ? el("ul", { class: "warn" }, p.needs.map((n) => el("li", {}, n))) : null,
      el("div", { class: "inv-tiles" }, p.readings.map((r) => el("div", { class: "inv-tile" },
        el("div", { class: "row-title" }, r.said), trend(r.trend), el("div", { class: "dim" }, r.at ? r.at.replace("T", " ") : "")))));
  }

  function card(inv) {
    const pic = inv.sketch_file ? el("img", { class: "inv-sketch", alt: inv.name + ", your sketch", loading: "lazy" }) : null;
    if (pic) MIA.image("/api/inventions/sketch/" + inv.sketch_file).then((src) => { if (src) pic.src = src; });
    return el("article", { class: "glass craft-card" },
      el("div", { class: "craft-head static" }, el("div", {}, el("h3", {}, inv.name),
        el("p", { class: "dim" }, [inv.stage, inv.design ? "about " + dollars(inv.design.cost) : null].filter(Boolean).join(" · "))),
        el("select", { "aria-label": "Stage", onchange: (e) => MIAShell.act({ kind: "invention.update", params: { invention_id: inv.id, stage: e.target.value } }, { quick: true }) },
          page.stages.map((s) => el("option", { value: s, selected: s === inv.stage ? "" : null }, s)))),
      livePanel(inv), pic, inv.need ? el("p", {}, inv.need) : null,
      el("h4", {}, "Building blocks"), blockRows(inv), alternatives(inv),
      inv.questions.length ? el("div", {}, el("h4", {}, "To decide"), el("ul", {}, inv.questions.map((q) => el("li", {}, q)))) : null,
      designPart(inv),
      el("div", { class: "row-buttons" }, btn("Remove", "btn-ghost btn-small", () => MIAShell.act({ kind: "invention.delete", params: { invention_id: inv.id } }))));
  }

  MIAShell.start(async () => {
    page = await MIA.inventions();
    if (!page.available) {
      $("panel").replaceChildren(el("p", { class: "empty" }, "Inventions aren't on this MIA."));
      return;
    }
    const list = page.inventions;
    $("strip").replaceChildren(
      el("div", { class: "cell ok" }, el("span", { class: "n" }, list.length), el("span", { class: "t" }, "Inventions")),
      el("div", { class: "cell soon" }, el("span", { class: "n" }, list.filter((i) => i.stage === "building").length), el("span", { class: "t" }, "Building")),
      el("div", { class: "cell" }, el("span", { class: "n" }, list.filter((i) => i.stage === "running").length), el("span", { class: "t" }, "Running")));
    $("panel").replaceChildren(sketchSection(),
      list.length ? el("div", { class: "craft-grid" }, list.map(card))
        : section("Your inventions", el("p", { class: "empty" }, "Send a sketch or describe an idea: a self-watering bed, a coop door on a timer, a tank that says when it's low.")));
  });
})();
