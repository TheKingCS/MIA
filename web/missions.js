/*
 * missions.js — the Missions screen (claude, 2026-10-06, DEC-0017/0018, H-0013).
 * Renders MIA.missions() (core/web_progress.py): active missions (ready to
 * complete first), daily missions with streaks, and completed ones;
 * each opens to its objectives (+1, add, remove), rewards and the skills it
 * teaches, with Complete, Pick back up (a completed one), Edit and Delete.
 * Zac, 2026-10-16: no Set Aside (no "give up for now"; Delete removes a
 * mission), and the tabs say just their names, no counts. Add Mission and
 * Ask MIA For One are two separate buttons below the list, on Active only.
 * Every change is a mission action (core/mission_actions.py). Formatting only.
 * Quests (2026-10-17, DEC-0028): the season, questlines as a path of
 * chapters (core/questlines.py), MIA's starters, and your own.
 *
 * 2026-11-07 (DEC-0113, the design canvas): a mission ready to complete
 * comes first as a focus card with one big Complete; each card shows its
 * XP, the next objective, its progress count and where it came from.
 * 2026-12-30 (DEC-0318): Active is his goals: a line to add one, and each with its steps on the card (goalCard).
 */
(function () {
  "use strict";
  const { el, act, form } = MIAShell;
  const $ = (id) => document.getElementById(id);
  const TABS = [["active", "Active"], ["quests", "Quests"], ["daily", "Daily"], ["bosses", "Bosses"], ["completed", "Completed"]];
  let page = null;
  let tab = TABS.some(([t]) => t === location.hash.slice(1)) ? location.hash.slice(1) : "active";

  const btn = (label, cls, onclick) => el("button", { type: "button", class: "btn " + cls, onclick }, label);
  const buttons = (...list) => el("div", { class: "row-buttons" }, list.filter(Boolean));
  const day = (iso) => iso ? new Date(iso + "T00:00:00").toLocaleDateString(undefined, { month: "short", day: "numeric" }) : "";
  const DIFF = { EASY: "chip-ok", NORMAL: "", HARD: "" };  // hard is a challenge, not an error: never red (DEC-0113)
  const section = (title, actions, ...body) =>
    el("section", { class: "glass money-section" }, el("div", { class: "sect" }, el("h2", {}, title), actions), ...body);

  function rewards(m) {
    const bits = [m.reward_xp ? "+" + m.reward_xp + " XP" : null, m.reward_credits ? "+" + m.reward_credits + " credits" : null,
      ...m.skill_rewards.map((s) => "+" + s.xp + " " + s.name)].filter(Boolean);
    return bits.length ? bits.join(" · ") : null;
  }
  const bar = (pct, label) => el("div", { class: "bar", role: "progressbar", "aria-valuenow": String(pct), "aria-valuemin": "0", "aria-valuemax": "100",
    "aria-label": label || "Progress" },
    el("div", { class: "bar-fill", style: "width:" + pct + "%" }));

  // ------------------------------------------------------------ changes
  async function add() {
    const v = await form("A new mission", page.forms.mission.fields, {});
    if (v) act({ kind: "mission.add", params: v });
  }
  async function edit(m) {
    const v = await form("Edit " + m.name, page.forms.mission.fields, m.values);
    if (v) act({ kind: "mission.edit", params: Object.assign({ mission_id: m.id }, v) });
  }
  async function addObjective(m) {
    const v = await form("Add an objective to " + m.name, page.forms.objective.fields, {});
    if (v) act({ kind: "objective.add", params: Object.assign({ mission_id: m.id }, v) });
  }
  // The game layer (core/mission_trophies.py): a reward beyond XP, and an objective counted from his records.
  async function addTrophy(m) {
    const v = await form(m.name + " also rewards…", page.forms.trophy.fields, {});
    if (v) act({ kind: "mission.trophy", params: Object.assign({ mission_id: m.id }, v) });
  }
  async function countFrom(m) {
    const v = await form("Count toward " + m.name, page.forms.count.fields, {});
    if (v) act({ kind: "objective.count", params: Object.assign({ mission_id: m.id }, v) });
  }
  async function teaches(m) {
    const v = await form(m.name + " also teaches…", page.forms.skill_reward.fields, {}, { skills: page.skills });
    if (v) act({ kind: "mission.skill_reward", params: Object.assign({ mission_id: m.id }, v) });
  }
  const tick = (m, o) => act({ kind: "objective.tick", params: { mission_id: m.id, index: o.index } });

  // ------------------------------------------------------------ a mission, opened
  // DEC-0152: a mission can be part of a project (one record: the mission names it). The sheet links to the
  // project, and its Part Of A Project button is mission.project ("—" stands it on its own).
  async function partOf(m) {
    const v = await form("Part Of A Project", [{ name: "project_id", label: "Project", type: "pick", required: false,
      options: ["projects"], default: null }], { project_id: m.project ? m.project.id : "" }, { projects: page.projects });
    if (v) act({ kind: "mission.project", params: { mission_id: m.id, project_id: v.project_id || "" } });
  }
  // What guides the mission now (core/mission_guide.py): the step, why, what to watch for, a checkpoint to verify,
  // and the buttons that move it on, the same as saying "next" or "checked".
  function guideBlock(m, close) {
    const g = m.guide;
    if (!g) return null;
    return el("section", { class: "glass gh-needs ms-guide", "aria-label": "Where you are" },
      el("p", { class: "pw-label" }, g.live ? "Step " + g.step + " Of " + g.of + (g.phase ? " · " + g.phase : "") : "Guided"),
      el("p", { class: "gh-what" }, g.do),
      g.why ? el("p", { class: "dim" }, "Why: " + g.why) : null,
      g.needs ? el("p", { class: "dim" }, "You'll need: " + g.needs) : null,
      g.watch.length ? el("p", { class: "dim" }, "Watch for: " + g.watch.join(" ")) : null,
      g.check ? el("p", { class: "attn" }, "Check before going on: " + g.check) : null,
      g.drafted ? el("p", { class: "dim" }, "Drafted from its sources, not yet confirmed by a person.") : null,
      g.actions.length ? el("div", { class: "row-buttons" }, g.actions.map((a, i) =>
        btn(a.label, i === 0 ? "btn-green" : "btn-ghost btn-small", () => { close(); act({ kind: a.kind, params: a.params }); }))) : null,
      g.say ? el("p", { class: "dim" }, g.say) : null,
      g.library && g.library.length ? el("details", { class: "ms-library" }, el("summary", {}, "From Her Offline Library"),
        ...g.library.map((p) => el("p", { class: "dim" }, el("strong", {}, p.pack + ", " + p.article + ": "), p.text))) : null,
      g.steps && g.steps.length ? el("ol", { class: "quest-path ms-steps" }, g.steps.map((st) =>
        el("li", { class: "quest-step " + (st.done ? "done" : st.current ? "current" : "") },
          el("span", { class: "quest-node", "aria-hidden": "true" }, st.done ? "✓" : String(st.n)),
          el("div", { class: "quest-step-body" }, st.title)))) : null);
  }

  function sheet(m) {
    const dialog = el("dialog", { class: "confirm form-dialog mission-sheet", "aria-label": m.name });
    const close = () => { dialog.close(); dialog.remove(); };
    const then = (fn) => () => { close(); fn(m); };
    const active = m.status === "active";
    dialog.append(...[
      el("div", { class: "mission-sheet-head" }, el("span", { class: "mission-icon", "aria-hidden": "true" }, m.icon),
        el("div", {}, el("h3", {}, m.name), el("p", { class: "dim" }, [m.area, m.pathway, m.from_mia ? "From MIA" : null].filter(Boolean).join(" · ")))),
      m.summary ? el("p", { class: "mission-summary" }, m.summary) : null,
      m.project ? el("p", { class: "dim" }, "Part of ", el("a", { href: "projects.html#" + encodeURIComponent(m.project.id) }, m.project.name)) : null,
      guideBlock(m, close),
      el("div", { class: "chip-row" }, el("span", { class: "chip " + (DIFF[m.difficulty] || "") }, m.difficulty.toLowerCase()),
        m.streak ? el("span", { class: "chip chip-soon" }, "🔥 " + m.streak + "-day streak") : null,
        m.party.length ? el("span", { class: "chip" }, "👥 " + m.party.join(", ")) : null,
        m.status !== "active" ? el("span", { class: "chip" }, m.status) : null),
      el("h4", {}, "Objectives " + (m.total ? m.done + "/" + m.total : "")),
      m.objectives.length ? el("ul", { class: "objective-list" }, m.objectives.map((o) => el("li", { class: o.done ? "done" : "" },
        el("span", { class: "objective-check", "aria-hidden": "true" }, o.done ? "✓" : ""),
        el("span", { class: "objective-text" }, o.description + (o.for ? " (" + o.for + ")" : ""),
          o.target > 1 ? el("small", {}, " " + o.progress + "/" + o.target) : null,
          o.from_records ? el("small", { class: "dim" }, " · counts from your records") : null,
          o.toward ? el("small", { class: "dim" }, " · toward " + o.toward.icon + " " + o.toward.name + " (" +
            o.toward.value.toLocaleString() + " of " + o.toward.threshold.toLocaleString() + "; " + o.toward.earned +
            " of " + o.toward.of + " in the chain earned)") : null),
        active && !o.done && !o.counts_itself ? btn("+1", "btn-green btn-small", () => { close(); tick(m, o); }) : null,
        active ? btn("✕", "btn-ghost btn-small", () => { close(); act({ kind: "objective.delete", params: { mission_id: m.id, index: o.index } }); }) : null)))
        : el("p", { class: "dim" }, "No objectives yet. Add one, like “Clean the gutters”."),
      m.my_part ? el("p", { class: "dim" }, "Your part: " + m.my_part.done + "/" + m.my_part.total) : null,
      rewards(m) ? el("p", { class: "mission-rewards" }, "Rewards: " + rewards(m) + (m.rewards_given ? " (earned)" : "")) : null,
      m.trophies.length ? el("p", { class: "mission-rewards" }, "Also earns: " + m.trophies.map((t) => t.said).join(" · ")
        + (m.rewards_given ? " (earned)" : "")) : null,
      m.unlocks_recipes.length ? el("p", { class: "dim" }, "Unlocks the recipe" + (m.unlocks_recipes.length > 1 ? "s " : " ") + m.unlocks_recipes.join(", ")) : null,
      m.asset ? el("p", { class: "dim" }, "For ", el("a", { href: "asset.html?id=" + encodeURIComponent(m.asset.id) }, m.asset.name)) : null,
      el("div", { class: "confirm-actions mission-actions" },
        active ? btn("Complete", "btn-green", then((x) => act({ kind: "mission.complete", params: { mission_id: x.id } }))) : null,
        active ? btn("Add objective", "btn-ghost", then(addObjective)) : null,
        active ? btn("Count from records", "btn-ghost", then(countFrom)) : null,
        active ? btn("Add reward", "btn-ghost", then(addTrophy)) : null,
        btn("Teaches a skill", "btn-ghost", then(teaches)),
        page.projects.length ? btn(m.project ? "Project" : "Part Of A Project", "btn-ghost", then(partOf)) : null,
        active ? null : btn("Pick back up", "btn-amber", then((x) => act({ kind: "mission.reopen", params: { mission_id: x.id } }))),
        btn("Edit", "btn-ghost", then(edit)),
        btn("Delete", "btn-ghost", then((x) => act({ kind: "mission.delete", params: { mission_id: x.id } }))),
        btn("Close", "btn-ghost", close)),
    ].filter(Boolean));
    dialog.oncancel = (e) => { e.preventDefault(); close(); };
    document.body.append(dialog);
    dialog.showModal();
  }

  // ------------------------------------------------------------ cards
  // The canvas's focus card (DEC-0113): a mission whose objectives are all done, one big Complete.
  function readyCard(m) {
    return el("section", { class: "surface-focus ms-ready", "aria-label": "Ready to complete: " + m.name },
      el("div", { class: "ms-ready-head" }, el("span", { class: "wk-label", style: "color: var(--accent)" }, "Ready to Complete"),
        el("span", { class: "chip " + (DIFF[m.difficulty] || "") }, m.difficulty.toLowerCase())),
      el("h2", {}, m.name),
      el("p", { class: "dim" }, [m.total + " / " + m.total + " objectives", rewards(m)].filter(Boolean).join(" · ")),
      el("button", { type: "button", class: "btn-big", onclick: () => act({ kind: "mission.complete", params: { mission_id: m.id } }) },
        "Complete Mission"));
  }

  const source = (m) => m.from_mia ? "MIA Assigned" : m.pathway ? "From a Pathway" : m.daily || m.weekly ? "From Your Plan" : "Yours";

  // The card opens the mission's sheet on a click anywhere on it; for the keyboard and screen readers its title is the
  // one button that does (its click reaches the card's), so the card's own +1 and Complete buttons aren't nested in another.
  function card(m) {
    const meta = [m.area, m.total ? m.done + "/" + m.total + " objectives" : "no objectives yet", m.streak ? "🔥 " + m.streak : null]
      .filter(Boolean).join(" · ");
    const next = m.status === "active" ? m.objectives.find((o) => !o.done) : null;
    return el("article", { class: "glass mission-card" + (m.ready ? " ready" : "") + (m.status !== "active" ? " finished" : ""),
      onclick: () => sheet(m) },
    el("div", { class: "mission-top" },
      el("span", { class: "mission-icon", "aria-hidden": "true" }, m.icon),
      el("div", { class: "mission-title" }, el("h3", {}, el("button", { type: "button", class: "mission-open" }, m.name)), el("p", { class: "dim" }, meta)),
      m.reward_xp ? el("span", { class: "ms-xp" }, "+" + m.reward_xp + " XP") : null),
    next ? el("p", { class: "ms-next" }, "Next: " + next.description) : null,
    m.status === "active" ? el("div", { class: "ms-progress" }, bar(m.percent, m.name + " progress"), el("span", { class: "ms-count" }, m.done + " / " + m.total)) : null,
    el("div", { class: "mission-chips ms-tags" },
      el("span", { class: "kind" + (m.from_mia ? " accent" : "") }, source(m)),
      m.project ? el("span", { class: "kind" }, m.project.name) : null,
      el("span", { class: "kind" }, m.difficulty.toLowerCase())),
    el("div", { class: "mission-foot" },
      el("span", { class: "mission-rewards" }, rewards(m) || ""),
      m.ready ? btn("Complete", "btn-green btn-small", (e) => { e.stopPropagation(); act({ kind: "mission.complete", params: { mission_id: m.id } }); })
        : m.status === "active" ? (() => { const next = m.objectives.find((o) => !o.done && !o.counts_itself);
          return next ? btn("+1 " + next.description, "btn-ghost btn-small", (e) => { e.stopPropagation(); tick(m, next); }) : null; })()
          : el("span", { class: "dim" }, "Done " + day(m.updated))));
  }

  // ------------------------------------------------------------ an active mission as a goal (DEC-0318)
  // Its steps are on the card: ticked where they are, added in place, the line across it moving as they're done. The
  // first is open; opening another keeps it open while he's here. More opens the whole mission (rewards, project...).
  const opened = {};
  function step(m, o) {
    const p = { mission_id: m.id, index: o.index };
    if (o.target > 1 || o.counts_itself) {
      return el("li", { class: o.done ? "done" : "" }, el("span", {}, o.description + (o.for ? " (" + o.for + ")" : "")),
        el("span", { class: "goal-count" }, el("span", { class: "dim" }, o.progress.toLocaleString() + " of " + o.target.toLocaleString()),
          o.counts_itself || o.done ? null : el("button", { type: "button", class: "day-chip", "aria-label": "One more: " + o.description,
            onclick: () => act({ kind: "objective.tick", params: p }, { quick: true, plain: true }) }, "+1")));
    }
    return el("li", { class: o.done ? "done" : "" },
      MIARing.tick({ title: o.description, done: o.done, action: { kind: "objective.tick", params: Object.assign({ amount: o.done ? "-1" : "1" }, p) } }),
      el("span", {}, o.description + (o.for ? " (" + o.for + ")" : "")));
  }
  function goalCard(m, i) {
    const open = opened[m.id] !== undefined ? opened[m.id] : i === 0;
    const one = m.objectives.length === 1 ? m.objectives[0] : null;  // a counted goal moves by its count, not all or nothing
    const part = one && one.target > 1 ? Math.min(100, 100 * one.progress / one.target) : m.percent;
    const far = one && one.target > 1 ? one.progress.toLocaleString() + " of " + one.target.toLocaleString() + " " + one.description.toLowerCase()
      : m.total ? m.done + " of " + m.total + " steps" : "No steps yet";
    const add = el("input", { placeholder: "Add a step", maxlength: "120", "aria-label": "Add a step to " + m.name });
    const id = "goal-" + m.id;
    return el("article", { class: "glass goal-card", id: id + "-card" },
      el("button", { type: "button", class: "goal-head", "aria-expanded": String(open), "aria-controls": id, onclick: () => { opened[m.id] = !open; draw(); } },
        el("h3", {}, m.name), el("span", { class: m.by_passed ? "passed" : "" }, [far, m.by, m.by_passed ? "gone by" : null].filter(Boolean).join(" · "))),
      el("div", { class: "goal-bar", role: "progressbar", "aria-valuenow": String(Math.round(part)), "aria-valuemin": "0", "aria-valuemax": "100", "aria-label": m.name },
        el("i", { style: "width:" + part + "%" })),
      open ? el("div", { class: "goal-body", id }, m.summary ? el("p", {}, m.summary) : null,
        el("ul", { class: "goal-steps" }, m.objectives.map((o) => step(m, o))),
        el("form", { class: "goal-add", onsubmit: (e) => {
          e.preventDefault();
          if (add.value.trim()) act({ kind: "objective.add", params: { mission_id: m.id, description: add.value.trim(), target: 1 } }, { quick: true });
          add.value = "";
        } }, add, el("button", { type: "submit", class: "btn btn-ghost" }, "Add Step")),
        el("div", { class: "goal-foot" }, el("span", { class: "dim" }, [source(m), m.project ? m.project.name : null, rewards(m)].filter(Boolean).join(" · ")),
          btn("Mark Complete", "btn-ghost btn-small", () => act({ kind: "mission.complete", params: { mission_id: m.id } })),
          btn("More", "btn-ghost btn-small", () => sheet(m)))) : null);
  }
  // A goal typed in one line, read as he types (MIA.goalRead, core/goals.py).
  const goalInput = $("goal-input");
  let goalAsk = 0, goalTimer = 0;
  goalInput.addEventListener("input", () => {
    clearTimeout(goalTimer);
    goalTimer = setTimeout(async () => {
      const mine = ++goalAsk, text = goalInput.value;
      const g = text.trim() ? (await MIA.goalRead(text).catch(() => ({}))).goal : null;
      if (mine !== goalAsk) return;
      $("goal-chips").hidden = !g;
      if (g) $("goal-chips").replaceChildren(el("strong", {}, g.name), ...g.chips.map((c) => el("span", { class: "day-chip" }, c)));
    }, 90);
  });
  $("goal-line").addEventListener("submit", async (e) => {
    e.preventDefault();
    if (!goalInput.value.trim()) return;
    const done = await act({ kind: "goal.add", params: { text: goalInput.value.trim() } }, { quick: true });
    if (done && done.status === "executed") { goalInput.value = ""; goalAsk += 1; $("goal-chips").hidden = true; }
  });

  const EMPTY = {
    active: "No active missions. Add one, or ask MIA for one.",
    daily: "No daily missions. Ask MIA: “give me a daily push-up mission”.",
    completed: "Nothing completed in the last two months yet.",
  };

  // ------------------------------------------------------------ boss battles (DEC-0028)
  async function attack(b) {
    const v = await form("Attack " + b.name, page.forms.debt_payment.fields, { amount: b.hit_value || "" });
    if (v) act({ kind: "debt.pay", params: { debt_id: b.id, amount: v.amount } });
  }
  async function pickBoss() {
    const v = await form("Make A Mission A Boss Fight", [{ name: "mission_id", label: "Mission", type: "pick", required: true,
      options: ["missions"], default: null }], {}, { missions: page.bosses.missions_to_pick });
    if (v) act({ kind: "boss.add", params: { mission_id: v.mission_id } });
  }
  function bossCard(b) {
    const m = b.kind === "mission" ? [].concat(page.active, page.daily, page.completed).find((x) => x.id === b.id) : null;
    return el("article", { class: "glass boss-card kind-" + b.kind + (b.defeated ? " defeated" : "") + " phase-" + b.phase.toLowerCase().replace(/\s+/g, "-") },
      el("div", { class: "boss-head" },
        el("span", { class: "boss-icon", "aria-hidden": "true" }, b.defeated ? "🏆" : b.icon),
        el("div", { class: "boss-title" }, el("h3", {}, b.name), el("p", { class: "boss-kind" }, b.kind === "debt" ? "Debt Boss" : "Mission Boss")),
        el("span", { class: "chip boss-phase" }, b.phase)),
      el("div", { class: "boss-hp", role: "meter", "aria-valuenow": String(b.percent), "aria-valuemin": "0", "aria-valuemax": "100",
        "aria-label": b.name + " HP " + b.percent + "%" },
        el("span", { class: "boss-hp-fill", style: "width:" + b.percent + "%" }),
        el("span", { class: "boss-hp-text" }, "HP " + b.hp + " / " + b.max_hp)),
      el("p", { class: "dim boss-lines" }, [b.defeated ? "Defeated " + day(b.defeated_on) : "Damage dealt: " + b.damage,
        b.heal && !b.defeated ? "heals " + b.heal + "/month (interest)" : null,
        b.hits_left && !b.defeated ? "~" + b.hits_left + " monthly hits of " + b.hit + " to go" : null,
        b.reward ? "Reward " + b.reward : null].filter(Boolean).join(" · ")),
      b.defeated ? null : buttons(
        b.kind === "debt" ? btn("⚔ Attack", "btn-amber", () => attack(b)) : null,
        m ? btn("Open", "btn-ghost", () => sheet(m)) : null,
        b.kind === "mission" ? btn("Not A Boss", "btn-ghost btn-small", () => act({ kind: "boss.remove", params: { mission_id: b.id } })) : null));
  }
  function bossesView() {
    const bs = page.bosses;
    return [section("Boss Battles", bs.missions_to_pick.length ? btn("Make A Mission A Boss", "btn-amber", pickBoss) : null,
        bs.active.length ? el("div", { class: "mission-grid" }, bs.active.map(bossCard))
          : el("p", { class: "empty" }, "No bosses right now. Every debt is a boss on its own, and any big mission can become one.")),
      bs.defeated.length ? section("Hall Of Fame", null, el("div", { class: "mission-grid" }, bs.defeated.map(bossCard))) : null].filter(Boolean);
  }

  // ------------------------------------------------------------ questlines and seasons (DEC-0028)
  const allMissions = () => [].concat(page.active, page.daily, page.completed);
  async function ownQuest() {
    const v = await form("Make Your Own Questline", page.forms.quest.fields, {});
    if (v) act({ kind: "quest.add", params: v });
  }
  function questCard(q) {
    return el("article", { class: "glass quest-card" + (q.finished ? " finished" : "") },
      el("div", { class: "quest-head" },
        el("span", { class: "quest-icon", "aria-hidden": "true" }, q.finished ? "🏆" : q.icon),
        el("div", { class: "quest-title" }, el("h3", {}, q.name),
          el("p", { class: "quest-kind" }, [q.season || "Questline", q.finished ? "Complete" : "Chapter " + (q.current + 1) + " of " + q.count].join(" · "))),
        el("span", { class: "chip " + (q.finished ? "chip-ok" : "chip-soon") }, q.percent + "%")),
      q.summary ? el("p", { class: "dim quest-summary" }, q.summary) : null,
      el("ol", { class: "quest-path" }, q.chapters.map((c) => {
        const m = c.mission_id ? allMissions().find((x) => x.id === c.mission_id) : null;
        return el("li", { class: "quest-step " + c.state },
          el("span", { class: "quest-node", "aria-hidden": "true" }, c.state === "done" ? "✓" : String(c.index + 1)),
          el("div", { class: "quest-step-body" },
            el("strong", {}, c.title),
            c.state === "current" && c.story ? el("p", { class: "quest-story" }, "“" + c.story + "”") : null,
            c.state === "current" ? el("p", { class: "dim" }, c.done + "/" + c.total + " objectives") : null,
            c.state === "locked" ? el("p", { class: "dim" }, "Unlocks after chapter " + c.index) : null,
            c.state === "current" && m ? btn("Open Chapter", "btn-amber btn-small", () => sheet(m)) : null));
      })),
      el("p", { class: "dim boss-lines" }, q.finished ? "Finished " + day(q.finished_on) : q.reward),
      q.finished ? null : buttons(btn("Remove", "btn-ghost btn-small", () => act({ kind: "quest.remove", params: { quest_id: q.id } }))));
  }
  function offerCard(o) {
    return el("article", { class: "glass quest-card offer" },
      el("div", { class: "quest-head" },
        el("span", { class: "quest-icon", "aria-hidden": "true" }, o.icon),
        el("div", { class: "quest-title" }, el("h3", {}, o.name),
          el("p", { class: "quest-kind" }, (o.seasonal ? page.quests.season.name + " Questline" : "Any Time") + " · " + o.chapters.length + " chapters"))),
      el("p", { class: "dim quest-summary" }, o.summary),
      el("p", { class: "quest-chapters" }, o.chapters.join(" → ")),
      buttons(btn("Start Questline", "btn-amber btn-small", () => act({ kind: "quest.start", params: { starter_id: o.id } }))));
  }
  function questsView() {
    const qs = page.quests;
    if (!qs.available) return [section("Questlines", null, el("p", { class: "empty" }, "Questlines aren't set up on this MIA."))];
    const s = qs.season;
    return [
      el("section", { class: "glass season-banner" },
        el("span", { class: "season-icon", "aria-hidden": "true" }, s.icon),
        el("div", {}, el("p", { class: "quest-kind" }, "This Season"), el("h2", {}, s.name),
          el("p", { class: "dim" }, day(s.from) + " – " + day(s.to) + ". A questline you start stays yours after the season ends."))),
      section("Your Questlines", null, qs.active.length ? el("div", { class: "mission-grid" }, qs.active.map(questCard))
        : el("p", { class: "empty" }, "No questline going. Start one below: each chapter is a mission, and finishing it opens the next.")),
      section("Play Together", el("a", { class: "btn btn-amber", href: "party.html" }, "Party"),
        el("p", { class: "dim" }, "Household raids everyone works on together, and a friendly leaderboard you can join.")),
      section("MIA Has These For You", btn("Make Your Own", "btn-ghost", ownQuest),
        qs.offers.length ? el("div", { class: "mission-grid" }, qs.offers.map(offerCard))
          : el("p", { class: "empty" }, "You've started everything MIA has this season. Make your own any time.")),
      qs.finished.length ? section("Finished Questlines", null, el("div", { class: "mission-grid" }, qs.finished.map(questCard))) : null,
    ].filter(Boolean);
  }

  // MIA's mission idea (core/web_proposals.py, the Toolbox's Discovery): made from your skills, projects and recent
  // missions, checked in core (it can only name real skills; the rewards are worked out, not picked by the model);
  // Accept makes it a mission (mission_idea.accept), Set Aside drops it. By voice: "suggest a mission", "accept it".
  function ideaCard(box) {
    if (!box || !box.idea) return null;
    const i = box.idea;
    return el("section", { class: "glass money-section mission-idea", "aria-label": "MIA's mission idea" },
      el("span", { class: "pw-label" }, "MIA's Idea · " + i.difficulty.toLowerCase()),
      el("h3", {}, i.name), i.summary ? el("p", {}, i.summary) : null,
      i.why ? el("p", { class: "dim" }, i.why) : null,
      el("p", { class: "dim" }, [i.skills.join(", "), i.xp ? i.xp + " XP" : null, i.credits ? i.credits + " credits" : null].filter(Boolean).join(" · ")),
      el("div", { class: "row-buttons" },
        btn("Accept", "btn-amber", () => MIAShell.act({ kind: "mission_idea.accept", params: { proposal_id: i.id } })),
        btn("Set Aside", "btn-ghost", () => MIAShell.act({ kind: "mission_idea.reject", params: { proposal_id: i.id } }, { quick: true }))));
  }

  async function suggest() {
    MIAShell.say("Thinking one up…");
    const r = await MIA.suggestMission().catch((e) => ({ error: e.message }));
    if (r.error) { MIAShell.say(r.error); return; }
    page = await MIA.missions();
    draw();
  }

  function draw() {
    const c = page.counts;
    $("strip").replaceChildren(
      el("div", { class: "cell ok" }, el("span", { class: "n" }, c.active), el("span", { class: "t" }, "Active")),
      el("div", { class: "cell soon" }, el("span", { class: "n" }, c.ready), el("span", { class: "t" }, "Ready to complete")),
      el("div", { class: "cell ok" }, el("span", { class: "n" }, c.completed), el("span", { class: "t" }, "Completed")));
    $("tabs").hidden = false;
    $("tabs").replaceChildren(...TABS.map(([id, l]) =>
      el("button", { type: "button", role: "tab", "aria-selected": String(id === tab), onclick: () => { tab = id; history.replaceState(null, "", "#" + id); draw(); } },
        l)));
    $("goal-line").hidden = tab !== "active";
    if (tab !== "active") $("goal-chips").hidden = true;
    if (tab === "bosses") { $("panel").replaceChildren(...bossesView()); MIAShell.levelCard($("level"), page.me); return; }
    if (tab === "quests") { $("panel").replaceChildren(...questsView()); MIAShell.levelCard($("level"), page.me); return; }
    const all = page[tab], ready = tab === "active" ? all.filter((m) => m.ready) : [];
    const list = all.filter((m) => !ready.includes(m));
    // no idea card: nothing in its place (replaceChildren writes a null as the text "null", seen 2026-12-01)
    $("panel").replaceChildren(...ready.map(readyCard), ...[tab === "active" ? ideaCard(page.idea) : null].filter(Boolean), section(TABS.find(([t]) => t === tab)[1] + " Missions", null,
      list.length ? el("div", { class: tab === "active" ? "goal-list" : "mission-grid" }, list.map(tab === "active" ? goalCard : card)) : el("p", { class: "empty" }, ready.length ? "Everything else is done." : EMPTY[tab]),
      tab === "active" ? el("div", { class: "mission-add" },
        btn("Add Mission", "btn-amber", add),
        btn("Ask MIA For One", "btn-ghost", () => MIAShell.talk(true, "Give me a new mission based on what's going on in my life.")),
        page.idea && page.idea.available && !page.idea.idea ? btn("Suggest One", "btn-ghost", suggest) : null) : null));
    MIAShell.levelCard($("level"), page.me);
  }

  MIAShell.start(async () => {
    page = await MIA.missions();
    if (!page.available) {
      $("panel").replaceChildren(el("p", { class: "empty" }, el("strong", {}, "Missions aren't set up on this MIA."), ""));
      return;
    }
    draw();
    // missions.html#mission=<id> (a project's mission card) opens that mission's sheet.
    const wanted = (location.hash.match(/^#mission=(.+)$/) || [])[1];
    const found = wanted ? [].concat(page.active, page.daily, page.completed, page.set_aside || []).find((x) => x.id === decodeURIComponent(wanted)) : null;
    if (found) sheet(found);
  });
})();
