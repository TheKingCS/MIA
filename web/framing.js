/*
 * framing.js — the framing sim (claude, 2026-11-28; core/frame_sim.py, the house plan's step 3).
 * The page keeps his answers; MIA.framingSim(width, length, answers) (POST /api/framing/sim) judges them in core
 * exactly as by voice and returns each verdict, the next question and the frame's parts in inches. This only scales
 * and draws them: the floor plan, the side wall with the door, and the gable end (y up). Words that aren't an answer
 * are dropped (core says which); a failed call drops only the last answer; a new size applies on Start Over; one
 * press at a time. A finished run's "Make It a Mission" is the framing.mission action. Formatting only.
 */
(function () {
  "use strict";
  const { el } = MIAShell;
  const $ = (id) => document.getElementById(id);
  const NS = "http://www.w3.org/2000/svg";
  let width = 10, length = 12, pendingWidth = 10, pendingLength = 12, kind = "shed", pendingKind = "shed";
  let answers = [], data = null, problem = "", busy = false;

  const btn = (label, onclick, cls) => el("button", { type: "button", class: "btn " + (cls || "btn-ghost"), onclick }, label);

  // One view's parts as an SVG, scaled to fit; `up` flips y so a wall stands on its subfloor.
  function view(v, up, newest) {
    const pad = 24, below = v.below || 0;
    const svg = document.createElementNS(NS, "svg");
    const left = up ? pad + 90 : pad;
    svg.setAttribute("viewBox", (-left) + " " + (-pad) + " " + (v.w + left + pad) + " " + (v.h + below + 2 * pad));
    svg.setAttribute("role", "img");
    svg.setAttribute("aria-label", v.label);
    const y = (n) => (up ? v.h - n : n);
    for (const p of v.parts) {
      const node = document.createElementNS(NS, p.kind === "line" ? "line" : "rect");
      if (p.kind === "line") {
        node.setAttribute("x1", p.x1); node.setAttribute("y1", y(p.y1));
        node.setAttribute("x2", p.x2); node.setAttribute("y2", y(p.y2));
      } else {
        node.setAttribute("x", p.x); node.setAttribute("y", up ? v.h - p.y - p.h : p.y);
        node.setAttribute("width", p.w); node.setAttribute("height", p.h);
      }
      node.setAttribute("class", "p-" + p.role + (p.step === newest ? " new" : ""));
      svg.appendChild(node);
    }
    return el("figure", { class: "glass fs-view" }, svg, el("figcaption", { class: "dim" }, v.label));
  }

  function sizes() {
    const range = { shed: [6, 16, 6, 24], deck: [6, 16, 6, 40], wall: [8, 10, 6, 24] }[pendingKind] || [6, 16, 6, 24];
    const input = (label, value, set, first) => el("label", {}, label,
      el("input", { type: "number", min: String(range[first ? 0 : 2]), max: String(range[first ? 1 : 3]),
        step: pendingKind === "wall" && first ? "1" : "0.5", value: String(value), oninput: (e) => set(Number(e.target.value)) }));
    const changed = pendingWidth !== width || pendingLength !== length || pendingKind !== kind;
    const pick = el("select", { "aria-label": "What to build", onchange: (e) => { pendingKind = e.target.value; paint(); } },
      ...[["shed", "A shed"], ["deck", "A deck"], ["wall", "A house wall"]].map(([v, t]) => el("option", { value: v, selected: v === pendingKind }, t)));
    return el("section", { class: "glass fs-size" },
      el("label", {}, "Build", pick),
      input(pendingKind === "deck" ? "Out from the house, ft" : pendingKind === "wall" ? "Tall, ft" : "Width, ft", pendingWidth, (n) => { pendingWidth = n; }, true),
      input(pendingKind === "deck" ? "Along the house, ft" : pendingKind === "wall" ? "Long, ft" : "Length, ft", pendingLength, (n) => { pendingLength = n; }),
      btn("Start Over", () => { width = pendingWidth; length = pendingLength; kind = pendingKind; answers = []; refresh(); }, "btn-primary"),
      el("p", { class: "dim" }, changed ? "The change starts on Start Over."
        : (kind === "wall" ? "A 2x6 house wall 8, 9 or 10 ft tall, up to 24 ft long, with a window."
          : kind === "deck" ? "A deck 6 to 16 ft out from the house (the joists' span), up to 40 ft along it."
          : "A shed 6 to 16 ft wide, up to 24 ft long; the short side is the joists' span.")));
  }

  function send(said) {
    if (busy || !said || !said.trim()) return;
    busy = true;
    answers.push(said.trim());
    refresh();
  }

  function asking(next) {
    const box = el("input", { type: "text", "aria-label": "Your answer", placeholder: "Your answer", autocomplete: "off" });
    const hint = el("p", { class: "dim", hidden: true }, "Hint: " + next.hint + ".");
    return el("section", { class: "glass fs-ask", "aria-live": "polite" },
      el("p", { class: "pw-label" }, "Step " + next.n + " of " + data.of + " · " + next.title),
      el("p", { class: "fs-q" }, next.question),
      el("form", { onsubmit: (e) => { e.preventDefault(); send(box.value); } }, box,
        el("button", { type: "submit", class: "btn btn-primary" }, "Answer"),
        btn("Hint", () => { hint.hidden = false; }),
        btn("Skip", () => send("skip"))),
      hint,
      data.unread ? el("p", { class: "tm-instead" }, data.unread) : null);
  }

  function finished() {
    return el("section", { class: "glass fs-ask" },
      el("p", { class: "pw-label" }, "Done · " + data.shed.title),
      el("p", { class: "fs-q" }, ({ deck: "Built: ", wall: "Framed, sheathed and wrapped: " }[data.shed.kind] || "Framed and dried in: ") + data.right + " of " + data.of + " right."),
      el("div", { class: "tm-row" },
        btn("Make It a Mission", () => MIAShell.act({ kind: "framing.mission", params: { width: data.shed.width, length: data.shed.length, kind: data.shed.kind } }), "btn-primary"),
        btn("Run It Again", () => { answers = []; refresh(); })),
      el("p", { class: "dim" }, "A run here is practice; the carpentry course's checks are passed on real wood."));
  }

  function verdicts() {
    if (!data.steps.length) return null;
    return el("ol", { class: "fs-steps", "aria-label": "Your answers" }, ...data.steps.slice().reverse().map((s) =>
      el("li", { class: s.ok ? "ok" : "miss" }, el("b", {}, s.n + ". " + s.title + ": " + s.answer),
        el("span", {}, s.verdict), s.lesson ? el("span", { class: "dim" }, " Lesson: " + s.lesson + ".") : null)));
  }

  function paint() {
    const trouble = problem ? el("p", { class: "tm-instead", role: "alert" }, problem) : null;
    if (!data) {
      $("panel").replaceChildren(...[sizes(), trouble || el("p", { class: "dim" }, "Loading the framing sim…")].filter(Boolean));
      return;
    }
    const newest = data.steps.length;
    const d = data.drawing;
    $("panel").replaceChildren(...[
      sizes(),
      trouble,
      data.done ? finished() : asking(data.next),
      el("div", { class: "fs-views" }, view(d.plan, !!d.plan.up, newest), d.side ? view(d.side, true, newest) : null, d.end ? view(d.end, true, newest) : null),
      verdicts(),
      el("p", { class: "dim" }, data.note),
    ].filter(Boolean));
    const box = document.querySelector(".fs-ask input[type=text]");
    if (box) box.focus();
  }

  async function refresh() {
    try {
      const got = await MIA.framingSim(width, length, answers, kind);
      if (got.unread) answers = answers.slice(0, got.steps.length);  // words that weren't an answer are dropped
      data = got;
      problem = "";
    } catch (e) {
      answers.pop();  // only the last answer, never the run
      problem = ((e && e.message) || "That didn't go through.") + " Your answers so far are kept.";
    } finally {
      busy = false;
    }
    paint();
  }

  MIAShell.start(refresh);
})();
