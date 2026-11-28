/*
 * framing.js — the framing sim (claude, 2026-11-28; core/frame_sim.py, the house plan's step 3).
 * The page keeps his answers; MIA.framingSim(width, length, answers) (POST /api/framing/sim) judges them in core
 * exactly as by voice and returns each verdict, the next question and the frame's parts in inches. This only scales
 * and draws them: the floor plan (along the length, across the width) and the end wall with the door (y up). A
 * finished run's "Make It a Mission" is the framing.mission action. Formatting only.
 */
(function () {
  "use strict";
  const { el } = MIAShell;
  const $ = (id) => document.getElementById(id);
  const NS = "http://www.w3.org/2000/svg";
  let width = 10, length = 12, answers = [], data = null, problem = "";

  const btn = (label, onclick, cls) => el("button", { type: "button", class: "btn " + (cls || "btn-ghost"), onclick }, label);

  // One view's parts as an SVG, scaled to fit; `up` flips y so the end wall stands on its subfloor.
  function view(v, up, newest) {
    const pad = 24, below = v.below || 0;
    const svg = document.createElementNS(NS, "svg");
    const vw = v.w + 2 * pad + (up ? 40 : 0), vh = v.h + below + 2 * pad;
    svg.setAttribute("viewBox", (up ? -pad - 20 : -pad) + " " + (-pad) + " " + vw + " " + vh);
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
    const input = (label, value, set) => el("label", {}, label,
      el("input", { type: "number", min: "6", max: "24", step: "1", value: String(value), oninput: (e) => set(Number(e.target.value)) }));
    return el("section", { class: "glass fs-size" },
      input("Width, ft", width, (n) => { width = n; }),
      input("Length, ft", length, (n) => { length = n; }),
      btn("Start Over", () => { answers = []; refresh(); }, "btn-primary"),
      el("p", { class: "dim" }, "6 to 16 ft wide, up to 24 ft long. The short side is the joists' span."));
  }

  function asking(next) {
    const box = el("input", { type: "text", "aria-label": "Your answer", placeholder: "Your answer", autocomplete: "off" });
    const send = (said) => { if (said && said.trim()) { answers.push(said.trim()); refresh(); } };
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
      el("p", { class: "fs-q" }, "Framed and dried in: " + data.right + " of " + data.of + " right."),
      el("div", { class: "tm-row" },
        btn("Make It a Mission", () => MIAShell.act({ kind: "framing.mission", params: { width: data.shed.width, length: data.shed.length } }), "btn-primary"),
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
    if (!data) {
      $("panel").replaceChildren(sizes(), el("p", { class: "tm-instead" }, problem || "The framing sim isn't on this MIA."));
      return;
    }
    const newest = data.steps.length;
    $("panel").replaceChildren(...[
      sizes(),
      data.done ? finished() : asking(data.next),
      el("div", { class: "fs-views" }, view(data.drawing.plan, false, newest), view(data.drawing.end, true, newest)),
      verdicts(),
      el("p", { class: "dim" }, data.note),
    ].filter(Boolean));
    const box = document.querySelector(".fs-ask input[type=text]");
    if (box) box.focus();
  }

  async function refresh() {
    try {
      data = await MIA.framingSim(width, length, answers);
      problem = "";
    } catch (e) {
      data = null;
      problem = (e && e.message) || "";
      answers = [];
    }
    paint();
  }

  MIAShell.start(refresh);
})();
