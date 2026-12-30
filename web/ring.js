/*
 * ring.js: the round tick and the timer's ring (DEC-0306), shared by Home, the Calendar's week, Missions and Focus so
 * a tick looks and moves the same everywhere (the styles are in ui.css).
 *
 *   MIARing.tick(item)        a tick whose ring closes as it's pressed, then runs item.action. item: {title, done,
 *                             action: {kind, params}, plain}. An event's tick, a plain mission's and a step's happen
 *                             at once with Undo; anything with a reward or money in it still asks first.
 *   MIARing.dial(size)        a ring that fills: {node, set(part, words, small)}
 *   MIARing.svg(tag, attrs, ...kids)
 */
(function () {
  "use strict";
  const svg = (tag, attrs, ...kids) => {
    const n = document.createElementNS("http://www.w3.org/2000/svg", tag);
    Object.entries(attrs || {}).forEach(([k, v]) => n.setAttribute(k, v));
    n.append(...kids.filter(Boolean));
    return n;
  };
  const AT_ONCE = /^(event\.done|mission\.reopen|objective\.tick)$/;

  function tick(item) {
    const b = MIAShell.el("button", { type: "button", class: "ring" + (item.done ? " on" : ""), disabled: !item.action,
      role: "checkbox", "aria-checked": String(!!item.done), "aria-label": item.title });
    b.append(svg("svg", { viewBox: "0 0 24 24", "aria-hidden": "true" },
      svg("circle", { class: "ring-track", cx: 12, cy: 12, r: 10 }), svg("circle", { class: "ring-fill", cx: 12, cy: 12, r: 10, pathLength: 1 }),
      svg("path", { class: "ring-check", d: "M7.5 12.4l3 3 6-6.6", pathLength: 1 })));
    b.onclick = async (e) => {
      e.stopPropagation();
      if (b.classList.contains("busy")) return;
      b.classList.add("busy");
      if (!item.done) b.classList.add("closing");
      const quick = AT_ONCE.test(item.action.kind) || (item.action.kind === "mission.complete" && item.plain);
      const done = await MIAShell.act(item.action, { quick, plain: quick });
      if (!done || done.status !== "executed") b.classList.remove("busy", "closing");
    };
    return b;
  }

  function dial() {
    const fill = svg("circle", { class: "dial-fill", cx: 100, cy: 100, r: 92, pathLength: 1 });
    const words = MIAShell.el("strong", {}), small = MIAShell.el("span", {});
    const node = MIAShell.el("div", { class: "dial" });
    node.append(svg("svg", { viewBox: "0 0 200 200", "aria-hidden": "true" }, svg("circle", { class: "dial-track", cx: 100, cy: 100, r: 92 }), fill),
      MIAShell.el("div", { class: "dial-words" }, words, small));
    return { node, set(part, text, under) {
      fill.style.strokeDashoffset = String(1 - Math.max(0, Math.min(1, part)));
      words.textContent = text; small.textContent = under || "";
    } };
  }
  window.MIARing = { tick, dial, svg };
})();
