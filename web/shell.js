/*
 * shell.js — the frame every MIA web screen shares (claude, 2026-10-06, DEC-0017).
 *
 * Function first; the look is Muse's (components.css). Gives each page:
 *   - sign-in when nobody is signed in on this tab;
 *   - the sidebar: the person's own apps from the engine (MIA.shell(): child-safe,
 *     tucked-away apps hidden), the current page highlighted, level and XP at the
 *     bottom, and how many apps are still only in the PC app;
 *   - MIA, everywhere: the orb button opens a Talk panel (MIA.talk), typed or
 *     spoken: its mic records here and sends MIA.voice, and her answer is said
 *     back (DEC-0125: full use by voice on every device, the PC included);
 *   - MIAShell.act(action): the one way a screen changes anything —
 *     propose → the engine's sentence in a confirm → approve → undo toast;
 *   - where you were: the scroll, an open Talk and its half-typed message,
 *     back when the page reopens (after the phone locks, 2026-11-07).
 *
 * A page:  <body data-app="garage"> ... <script src="mia.js"></script>
 *          <script src="shell.js"></script>
 *          MIAShell.start(async () => { ...render...; }, { refreshOnChange: true });
 * No logic about the person's life here: everything shown comes from the engine.
 */
(function () {
  "use strict";

  // ---------------------------------------------------------------- her presence (prompt 24 A5, core/orb_state.py)
  // What MIA is really doing, from the engine's live stream (thinking, working, council, success, warning,
  // notification) or this device (listening): set on <html data-presence> and on every orb that follows it
  // (.mia-orb[data-presence-orb]); the floating orb button reads the attribute through its styles. Never a timer
  // pretending: nothing changes unless something happened.
  // WP-07: each state's words and still glyph come from the engine (shell.orb, core/orb_state.LOOK), so every orb says
  // the same; with reduced motion the styles show the glyph and the words instead of the movement (REQ-VIS-010).
  // With the state, what she's doing (`detail`, core/orb_state.doing: "Reading your library"), shown after the
  // state's words while she thinks or works (brainstorm 1.1): he knows what the wait is for.
  let presenceServer = "idle", presenceLocal = "", presenceDetail = "", orbLook = {};
  function showPresence() {
    const state = presenceLocal || presenceServer || "idle";
    const base = orbLook[state] || { label: state, glyph: "" };
    const busy = !presenceLocal && presenceDetail && (state === "thinking" || state === "working");
    const look = busy ? { label: base.label + " · " + presenceDetail, glyph: base.glyph } : base;
    document.documentElement.dataset.presence = state;
    if (window.MIASound && MIASound.presence) MIASound.presence(state);  // WP-06: the interface sound, if any
    generating(state === "thinking" || state === "council");
    document.querySelectorAll(".mia-orb[data-presence-orb], #mia-orb").forEach((o) => {
      o.dataset.state = state;
      o.dataset.label = look.label;
      o.dataset.glyph = look.glyph;
      o.setAttribute("aria-label", o.id === "mia-orb" ? "Talk to MIA. " + look.label : "MIA: " + look.label);
      o.title = look.label;
    });
  }
  function presenceHere(state) { presenceLocal = state || ""; showPresence(); }
  window.addEventListener("mia-presence", (e) => {
    presenceServer = (e.detail && e.detail.state) || "idle";
    presenceDetail = (e.detail && e.detail.detail) || "";
    showPresence();
  });

  // ---------------------------------------------------------------- the theme (DEC-0136, core/themes.py)
  // A theme is data: tokens set on the page (every stylesheet follows), a material (themes.css) and the room's light
  // (web/nexus3d.js). It comes with the shell on every page; the last one is kept on this device so the next page
  // opens already themed, before the shell arrives. Meaning colours aren't tokens a theme can set (core checks).
  // The business app (BusinessActivity.kt) keeps its own skin under its own key, so MIA's window never opens in it.
  // DEC-0312: each page may wear its own area's look, so the look is also kept per page (opened again, it opens in it).
  const THEME_CACHE = window.MIABusinessApp ? "mia.business.theme" : "mia.theme";
  const PAGE_CACHE = THEME_CACHE + ":" + (location.pathname.split("/").pop() || "index.html") + location.search;
  let themeApplied = [];
  let themeNow = null;
  function applyTheme(theme, previewOnly) {
    if (!theme || !theme.id) return;
    const root = document.documentElement;
    themeApplied.forEach((k) => root.style.removeProperty(k));
    themeApplied = [];
    // The inks that keep the accent readable (core/themes.readable_inks) go on with the theme's own tokens.
    Object.entries(Object.assign({}, theme.tokens || {}, theme.inks || {})).forEach(([k, v]) => {
      if (k.startsWith("--")) { root.style.setProperty(k, v); themeApplied.push(k); }
    });
    root.dataset.theme = theme.id;
    root.dataset.material = theme.material || "solid";
    root.dataset.light = theme.light ? "1" : "0";  // Q-115: dark ink on light panels (themes.css: color-scheme)
    // The layout and how much glass to draw (DEC-0184, core/appearance.py): each its own choice, independent of the
    // colours. "auto" effects: light (no blur) on a phone-sized screen, full elsewhere.
    const layout = theme.layout || {};
    root.dataset.density = layout.density || "comfortable";
    root.dataset.sidebar = layout.sidebar || "full";
    root.dataset.effects = theme.effects && theme.effects !== "auto" ? theme.effects
      : (window.matchMedia && matchMedia("(max-width: 860px)").matches ? "light" : "full");
    if (root.dataset.generating === "1" && (!theme.effects || theme.effects === "auto") && root.dataset.effects !== "none") {
      root.dataset.effectsBefore = root.dataset.effects; root.dataset.effects = "light";  // a model is still generating
    }
    if (theme.reduce_transparency) root.dataset.transparency = "reduced"; else delete root.dataset.transparency;
    root.dataset.ambient = theme.ambient === "drift" ? "drift" : "off";  // A7: a slow drift of the colours' glow
    ambientHeld.easing = !!theme.easing;  // MIA easing off for a busy computer or low battery: keep it still
    themeNow = theme;
    ambient();
    backdrop(theme.backdrop);
    scene(theme.scene);
    if (window.MIASound && MIASound.useSet) MIASound.useSet(theme.sound || "classic");  // the theme's chimes (opt-in)
    if (previewOnly) return;  // the Theme Studio trying a look on: not kept for the next page
    try {
      localStorage.setItem(THEME_CACHE, JSON.stringify(theme));
      localStorage.setItem(PAGE_CACHE, JSON.stringify(theme));
    } catch (e) { /* fine: it applies when the shell comes */ }
  }
  // Ambient motion (A7, core/appearance.py `display.ambient`): its own fixed layer behind the page, drifting only while
  // nothing holds it still: the page hidden, the device on battery, or MIA easing off (themes.css also stills it for
  // reduced motion, light or no glass effects, and high contrast). Held, it pauses where it is rather than vanishing.
  const ambientHeld = { hidden: false, battery: false, easing: false, generating: false };
  // WP-06 (REQ-VIS-026, REQ-VIS-012): while a local model is generating, auto effects drop to light glass and the
  // ambient drift holds still, so the computer's power goes to her answer; both come back when it ends.
  function generating(on) {
    const root = document.documentElement;
    if (ambientHeld.generating === on) return;
    ambientHeld.generating = on;
    root.dataset.generating = on ? "1" : "";  // applyTheme keeps light glass while it's set
    if (themeNow && (!themeNow.effects || themeNow.effects === "auto") && root.dataset.effects !== "none") {
      if (on) { root.dataset.effectsBefore = root.dataset.effects; root.dataset.effects = "light"; }
      else if (root.dataset.effectsBefore) { root.dataset.effects = root.dataset.effectsBefore; delete root.dataset.effectsBefore; }
    }
    ambient();
  }
  function ambient() {
    const root = document.documentElement;
    let layer = document.querySelector(".theme-ambient");
    if (root.dataset.ambient !== "drift") { if (layer) layer.remove(); delete root.dataset.ambientHeld; return; }
    if (!layer) {
      layer = document.createElement("div");
      layer.className = "theme-ambient";
      layer.setAttribute("aria-hidden", "true");
      (document.body || document.documentElement).prepend(layer);
    }
    const why = Object.keys(ambientHeld).filter((k) => ambientHeld[k]);
    if (why.length) root.dataset.ambientHeld = why.join(" "); else delete root.dataset.ambientHeld;
  }
  document.addEventListener("visibilitychange", () => { ambientHeld.hidden = document.hidden; ambient(); });
  if (navigator.getBattery) {
    navigator.getBattery().then((b) => {
      const watch = () => { ambientHeld.battery = !b.charging; ambient(); };
      b.addEventListener("chargingchange", watch);
      watch();
    }).catch(() => { /* no battery to read: never held for it */ });
  }
  try { applyTheme(JSON.parse(localStorage.getItem(PAGE_CACHE) || localStorage.getItem(THEME_CACHE) || "null")); } catch (e) { /* no cached theme */ }
  // A living scene behind the page (Valley, 2026-12-30): web/scene.js, fetched only when a theme has one. Gone with no
  // glass effects or high contrast; a picture he chose for the backdrop stands in its place.
  function scene(name) {
    const root = document.documentElement;
    const want = name && root.dataset.effects !== "none" && root.dataset.contrast !== "high" && !(themeNow && themeNow.backdrop);
    if (want) root.dataset.scene = name; else delete root.dataset.scene;
    if (!want) { if (window.MIAScene) MIAScene.hide(); return; }
    if (window.MIAScene) { MIAScene.show(name); return; }
    if (document.querySelector("script[data-scene]")) return;
    const s = document.createElement("script");
    s.src = "scene.js"; s.dataset.scene = "1";
    s.onload = () => { if (root.dataset.scene) MIAScene.show(name); };
    document.head.append(s);
  }
  // A picture MIA painted behind every page (DEC-0140): its own fixed layer, faded where you read (themes.css).
  let backdropArt = "";
  function backdrop(b) {
    const art = (b && b.art) || "";
    let layer = document.querySelector(".theme-art");
    if (!art) { if (layer) layer.remove(); backdropArt = ""; return; }
    if (!layer) {
      layer = document.createElement("div");
      layer.className = "theme-art";
      layer.setAttribute("aria-hidden", "true");
      (document.body || document.documentElement).prepend(layer);
    }
    layer.style.setProperty("--art-strength", String(b.strength || 0.6));
    if (art === backdropArt) return;
    backdropArt = art;
    const show = () => window.MIA && MIA.image && MIA.image("/api/art/" + art + "/image").then((url) => {
      if (url && backdropArt === art) layer.style.backgroundImage = "url(\"" + url + "\")";
    });
    if (window.MIA) show(); else addEventListener("DOMContentLoaded", show);
  }
  // The painting's address for a 3D room (a promise of a page-local URL), or null.
  function backdropUrl(b) {
    const art = b && b.art;
    return art && window.MIA && MIA.image ? MIA.image("/api/art/" + art + "/image") : null;
  }
  function roomLight(t) {  // a theme's light for web/nexus3d.js, with its painting on the far wall
    t = t || theme();
    return Object.assign({}, t.room || {}, t.backdrop ? { backdrop: backdropUrl(t.backdrop), backdrop_strength: t.backdrop.strength } : {});
  }
  function theme() { return themeNow || { id: "stark", name: "Stark", tokens: {}, material: "solid", room: {} }; }

  const $ = (sel, root) => (root || document).querySelector(sel);

  function el(tag, attrs, ...children) {
    const node = document.createElement(tag);
    for (const [k, v] of Object.entries(attrs || {})) {
      if (v == null || v === false) continue;
      if (k === "class") node.className = v;
      else if (k.startsWith("on")) node.addEventListener(k.slice(2), v);
      // A link or source only ever goes to a page, a file or an ordinary address: never a script. Titles and links
      // that came from outside MIA (feeds, search results, mail) reach pages as data, so this holds for all of them.
      // (A picture or sound MIA made herself may still be a data: source; a link never is.)
      else if ((k === "href" || k === "src") && (k === "href" ? /^[\s\u0000-\u001f]*(javascript|vbscript|data)\s*:/i : /^[\s\u0000-\u001f]*(javascript|vbscript)\s*:/i).test(String(v))) continue;
      else node.setAttribute(k, v === true ? "" : v);
    }
    for (const c of children.flat()) {
      if (c == null || c === false) continue;
      node.append(c instanceof Node ? c : document.createTextNode(String(c)));
    }
    return node;
  }

  // ---------------------------------------------------------------- status + undo
  let statusTimer = null;
  function say(text, undo) {
    let line = $("#mia-status");
    if (!line) {
      line = el("div", { id: "mia-status", class: "status-line", role: "status", "aria-live": "polite" });
      document.body.append(line);
    }
    line.replaceChildren(text || "");
    if (undo) line.append(" ", el("button", { type: "button", onclick: undo }, "Undo"));
    line.hidden = !text;
    clearTimeout(statusTimer);
    if (text) statusTimer = setTimeout(() => { line.hidden = true; }, undo ? 9000 : 5000);
  }

  // ---------------------------------------------------------------- confirm
  // A card: Not Now, or Yes, Do It; where the kind may have a standing yes (`grantable`, core/kind_grants.py) also
  // Approve From Now On (DEC-0215), which resolves to "always" so the caller approves with from_now_on.
  function confirmBox(summary, grantable) {
    return new Promise((resolve) => {
      let dialog = $("#mia-confirm");
      if (!dialog) {
        dialog = el("dialog", { id: "mia-confirm", class: "confirm", "aria-labelledby": "mia-confirm-text" },
          el("p", { id: "mia-confirm-text" }),
          el("div", { class: "confirm-actions" },
            el("button", { type: "button", class: "btn btn-ghost", id: "mia-confirm-no" }, "Not now"),
            el("button", { type: "button", class: "btn btn-ghost", id: "mia-confirm-always" }, "Approve From Now On"),
            el("button", { type: "button", class: "btn btn-green", id: "mia-confirm-yes" }, "Approve Once")));
        document.body.append(dialog);
      }
      $("#mia-confirm-text").textContent = summary;
      $("#mia-confirm-always").hidden = !grantable;
      $("#mia-confirm-yes").textContent = grantable ? "Approve Once" : "Yes, do it";
      const done = (answer) => { dialog.close(); resolve(answer); };
      $("#mia-confirm-yes").onclick = () => done(true);
      $("#mia-confirm-always").onclick = () => done("always");
      $("#mia-confirm-no").onclick = () => done(false);
      dialog.oncancel = (e) => { e.preventDefault(); done(false); };
      dialog.showModal();
      $("#mia-confirm-yes").focus();
    });
  }

  /**
   * Propose → confirm → approve → undo toast. Returns the executed proposal, or null.
   * `opts.quick` (a tap at the market stand, DEC-0036): pressing the button is the
   * approval, so no confirm box; the toast says what was done, with Undo.
   */
  async function act(action, opts) {
    if (!action) return null;
    try {
      const proposal = await MIA.propose(action.kind, action.params);
      const answer = opts && opts.quick ? true : await confirmBox(proposal.summary, proposal.grantable);
      if (!answer) {
        MIA.reject(proposal.proposal_id).catch(() => {});
        return null;
      }
      const done = await MIA.approve(proposal.proposal_id, answer === "always");
      if (window.MIASound && done.status === "executed") MIASound.celebrate(done.reward);  // DEC-0028 #11
      if (done.status === "executed" && !(opts && opts.plain)) cards.reward(done.reward);  // plain: a tick with no reward, no card
      say((opts && opts.quick ? proposal.summary + "." : done.result) || "Done.", done.undoable ? async () => {
        try { await MIA.undo(done.proposal_id); say("Undone."); refresh(); } catch (e) { say(e.message); }
      } : null);
      refresh();
      return done;
    } catch (e) {
      say(e.message);
      return null;
    }
  }

  // ---------------------------------------------------------------- achievement cards
  /**
   * The card that congratulates him (core/achievement_cards.py): each achievement or mission reward he hasn't seen,
   * one at a time, in the order earned, with its rarity's glow and sound. Each is marked seen by its id as it's
   * closed (/api/achievements/seen: bookkeeping, never an undoable change), so leaving the page mid-way loses none
   * and repeats none. Checks are spaced (`GAP` ms) and a change during one is checked after it, never dropped. A
   * finished mission or a level reached from an action gets its own card too, without a second sound (the action
   * already played one). The same check starts a song MIA was asked to play on YouTube, in a small player.
   */
  const cards = (() => {
    const RARITY = ["r-common", "r-uncommon", "r-rare", "r-epic", "r-legendary"];
    const GAP = 3000;
    const queue = [];
    const waiting = new Set();  // ids queued or open: never twice at once
    let open = false, checking = false, again = false, last = 0, timer = null;
    function seen(c) {
      waiting.delete(c.id);
      if (c.id && !c.replay && !MIA.demo && MIA.achievementsSeen) MIA.achievementsSeen([c.id]).catch(() => { /* offered again: nothing lost */ });
    }
    function next() {
      if (open) return;
      const c = queue.shift();
      if (!c) return;
      open = true;
      const close = el("button", { type: "button", class: "btn btn-primary" }, "Nice");
      const dialog = el("dialog", { class: "ach-card " + (RARITY[c.rarity || 0] || RARITY[0]), "aria-label": c.headline },
        el("p", { class: "ach-headline" }, c.headline),
        el("div", { class: "ach-icon", "aria-hidden": "true" }, c.icon || "🏆"),
        el("h2", { class: "ach-name" }, c.name),
        el("p", { class: "ach-what" }, c.description || ""),
        c.rarity_name ? el("p", { class: "rarity-tag" }, c.rarity_name) : null,
        c.more ? el("p", { class: "ach-more" }, "And " + c.more + " more to come.") : null,
        close);
      close.addEventListener("click", () => dialog.close());
      dialog.addEventListener("close", () => { dialog.remove(); open = false; seen(c); next(); });
      document.body.append(dialog);
      dialog.showModal();
      close.focus();
      if (window.MIASound && !c.quiet) MIASound.play((c.rarity || 0) >= 3 ? "fanfare" : "quest");
    }
    function add(c) {
      if (c.id && waiting.has(c.id)) return;
      if (c.id) waiting.add(c.id);
      queue.push(c);
      next();
    }
    async function check() {
      if (!MIA.achievementsNew || MIA.demo || !MIA.signedIn) return;
      if (checking) { again = true; return; }
      const wait = last + GAP - Date.now();
      if (wait > 0) { if (!timer) timer = setTimeout(() => { timer = null; check(); }, wait); return; }
      checking = true;
      last = Date.now();
      try {
        const got = await MIA.achievementsNew();
        const fresh = (got.cards || []).filter((c) => !waiting.has(c.id));
        if (fresh.length && got.more) fresh[fresh.length - 1] = Object.assign({}, fresh[fresh.length - 1], { more: got.more });
        fresh.forEach(add);
      } catch (e) { /* a card can wait for the next page */ }
      try { if (MIA.youtubeNext) miniYouTube(await MIA.youtubeNext()); } catch (e) { /* the Music page still has it */ }
      finally {
        checking = false;
        if (again) { again = false; check(); }
      }
    }
    // MIA's pick by voice ("play Wagon Wheel on YouTube", core/youtube_actions.py): a small YouTube player on whatever
    // page is open, started at once (the browser may ask for one press), marked played so it isn't started twice.
    function miniYouTube(p) {
      if (!p || !/^[A-Za-z0-9_-]{11}$/.test(p.video_id || "") || document.getElementById("yt-mini")) return;
      const box = el("aside", { class: "yt-mini glass", id: "yt-mini", "aria-label": "Playing from YouTube" },
        el("div", { class: "yt-mini-head" }, el("span", {}, "▶ " + (p.title || "YouTube")),
          el("button", { type: "button", class: "btn btn-ghost btn-small", onclick: () => box.remove() }, "Close")),
        el("div", { class: "yt-frame" }, el("iframe", { title: "YouTube player", allow: "autoplay; encrypted-media; picture-in-picture",
          allowfullscreen: true, referrerpolicy: "strict-origin-when-cross-origin",
          src: "https://www.youtube-nocookie.com/embed/" + p.video_id + "?autoplay=1&rel=0&modestbranding=1" })));
      document.body.append(box);
      MIA.youtubeNextPlayed().catch(() => { /* it may start once more on the next page: harmless */ });
    }
    // A mission finished or a level reached by an action just taken (the action played its sound already).
    function reward(r) {
      if (!r) return;
      if (r.headline === "Mission Complete") {
        add({ headline: "Mission Complete", name: r.name || "Mission", icon: "🏆", rarity: 2, rarity_name: "", quiet: true,
          description: [r.xp ? "+" + r.xp + " XP" : "", r.credits ? "+" + r.credits + " credits" : ""].filter(Boolean).join(" · ") });
      }
      if (r.level_up) add({ headline: "Level Up", name: "Level " + r.level, icon: "⬆", rarity: 3, rarity_name: "", quiet: true,
        description: "Every level is real work done." });
    }
    return { check, reward, show: add };
  })();

  // ---------------------------------------------------------------- forms
  /**
   * Ask for values with the engine's own field list ({name, label, type,
   * required, options, default}; types: text, textarea, money, rate, int,
   * amount, number, date, choice, recurrence, asset — `extra.assets` lists
   * [{id, name}] for that one). Resolves to {name: value} or null if cancelled.
   * Checking the values is the engine's job (the proposal says what's wrong).
   */
  function form(title, fields, values, extra) {
    values = values || {};
    extra = extra || {};
    return new Promise((resolve) => {
      const inputs = {};
      const row = (f) => {
        const id = "f-" + f.name;
        const value = values[f.name] != null ? values[f.name] : (f.default != null ? f.default : "");
        let input;
        if (f.type === "asset" || f.type === "pick") {
          const list = f.type === "asset" ? (extra.assets || []) : (extra[f.options[0]] || []);
          input = el("select", { id, required: f.required || null },
            f.required ? null : el("option", { value: "" }, "—"),
            list.map((a) => el("option", { value: a.id, selected: String(value) === a.id ? true : null }, a.name)));
        } else if (f.type === "choice" || f.type === "recurrence") {
          input = el("select", { id },
            f.options.map((o) => el("option", { value: o, selected: String(value || "none") === o ? true : null },
              o === "none" ? "Doesn't repeat" : o)));
        } else if (f.type === "textarea") {
          input = el("textarea", { id, rows: "2" });
          input.value = value;
        } else {
          const numeric = ["money", "rate", "int", "amount", "number"].includes(f.type);
          const type = f.type === "date" ? "date" : f.type === "password" ? "password" : numeric ? "number" : "text";
          input = el("input", { id, type, step: f.type === "int" ? "1" : numeric ? "any" : null,
            min: numeric && f.type !== "number" ? "0" : null,
            inputmode: type === "number" ? "decimal" : null, required: f.required || null });
          input.value = value;
        }
        inputs[f.name] = input;
        return el("label", { class: "form-row", for: id }, el("span", {}, f.label + (f.required ? "" : " (optional)")), input);
      };
      const dialog = el("dialog", { class: "confirm form-dialog", "aria-label": title });
      const done = (answer) => { dialog.close(); dialog.remove(); resolve(answer); };
      dialog.append(el("form", { method: "dialog", onsubmit: (e) => {
        e.preventDefault();
        const out = {};
        for (const [name, input] of Object.entries(inputs)) out[name] = input.value;
        done(out);
      } },
        el("h3", {}, title),
        ...fields.map(row),
        el("div", { class: "confirm-actions" },
          el("button", { type: "button", class: "btn btn-ghost", onclick: () => done(null) }, "Cancel"),
          el("button", { type: "submit", class: "btn btn-green" }, "Next"))));
      dialog.oncancel = (e) => { e.preventDefault(); done(null); };
      document.body.append(dialog);
      dialog.showModal();
      const first = dialog.querySelector("input, select, textarea");
      if (first) first.focus();
    });
  }

  // ---------------------------------------------------------------- navigation
  // Desktop: the concept's sidebar. Phones: the bottom bar (Home, Apps,
  // Dashboard). No More menu: every app is on the Apps page (Zac, 2026-10-06).
  function levelBlock(p) {
    const pct = p.xp_for_level ? Math.round((100 * p.xp_into_level) / p.xp_for_level) : 0;
    return el("div", { class: "nav-level" },
      el("div", { class: "side-level" },
        el("span", { class: "side-level-n" }, "lvl " + p.level),
        el("span", { class: "side-level-xp" }, p.total_xp + " XP")),
      el("div", { class: "xpbar" }, el("div", { class: "xpbar-track" },
        el("div", { class: "xpbar-fill", style: "width:" + pct + "%" }))));
  }

  /** The concept's level card (avatar, level, XP bar) from a page's `me`
   *  (core.web_progress.level_block); its prestige color shows once earned. */
  function levelCard(node, me) {
    if (!node || !me) return;
    const pct = me.xp_for_level ? Math.round((100 * me.xp_into_level) / me.xp_for_level) : 0;
    node.className = "glass home-level page-level" + (me.prestige_color ? " prestige-" + me.prestige_color : "");
    node.replaceChildren(
      el("span", { class: "home-avatar", "aria-hidden": "true" }, "🧙"),
      el("span", { class: "home-level-text" }, el("strong", {}, "lvl " + me.level + (me.prestige_tier ? " · P" + me.prestige_tier : "")),
        el("small", {}, me.xp_into_level.toLocaleString() + " / " + me.xp_for_level.toLocaleString() + " XP · " + me.credits + " credits")),
      el("span", { class: "xpbar" }, el("span", { class: "xpbar-track" }, el("span", { class: "xpbar-fill", style: "width:" + pct + "%" }))));
  }

  /** The app's line icon (web/icons.js, DEC-0023), or its emoji where there's none. */
  function icon(id, fallback) {
    return (window.MIAIcons && MIAIcons.svg(id)) || fallback || "";
  }

  // The sidebar grouped (Zac, 2026-11-07: a flat list of 46 apps hid what's new): Start Here, the favorites, then
  // each life area as a heading that opens and closes (the one with this page open; what you open is remembered).
  function groupedApps(shell, cls, here) {
    const link = (a) => el("a", { class: cls, href: a.page, "aria-current": a.id === here ? "page" : null },
      el("span", { class: "ico", "aria-hidden": "true" }, icon(a.id, a.icon)), el("span", { class: "label" }, a.name));
    const out = [el("a", { class: cls + " side-start", href: "start.html", "aria-current": here === "start" ? "page" : null },
      el("span", { class: "ico", "aria-hidden": "true" }, "?"), el("span", { class: "label" }, "Start Here"))];
    const home = shell.apps.find((a) => a.id === "web_home");
    if (home) out.push(link(home));
    const favorites = (shell.favorites || []).map((id) => shell.apps.find((a) => a.id === id)).filter(Boolean);
    if (favorites.length) out.push(el("p", { class: "side-heading" }, "Favorites"), ...favorites.map(link));
    for (const group of shell.groups || []) {
      const apps = shell.apps.filter((a) => a.group === group && a.id !== "web_home");
      if (!apps.length) continue;
      const key = "mia.side." + group;
      let open = apps.some((a) => a.id === here);
      try { open = open || localStorage.getItem(key) === "1"; } catch (e) { /* no storage */ }
      const box = el("details", { class: "side-group", open: open || null },
        el("summary", {}, group + " (" + apps.length + ")"), ...apps.map(link));
      box.addEventListener("toggle", () => { try { localStorage.setItem(key, box.open ? "1" : "0"); } catch (e) { /* fine */ } });
      out.push(box);
    }
    return out;
  }

  function appLinks(shell, cls) {
    const here = document.body.dataset.app || "web_home";
    const made = new URLSearchParams(location.search).get("id");
    const apps = shell.groups ? groupedApps(shell, cls, here)
      : shell.apps.map((a) => el("a", { class: cls, href: a.page, "aria-current": a.id === here ? "page" : null },
        el("span", { class: "ico", "aria-hidden": "true" }, icon(a.id, a.icon)), el("span", { class: "label" }, a.name)));
    // What MIA made for this person (core/creations.py, DEC-0091) follows the apps, drawn the same way.
    return apps
      .concat((shell.made || []).map((m) => el("a", { class: cls, href: m.page,
        "aria-current": here === "made" && made === m.id ? "page" : null },
        el("span", { class: "ico", "aria-hidden": "true" }, icon(m.icon, "✦")), el("span", { class: "label" }, m.name))))
      // Pages only the PC's owner has (the council, build plan step 16).
      .concat((shell.owner || []).map((o) => el("a", { class: cls, href: o.page,
        "aria-current": document.body.classList.contains("mod-" + o.id) ? "page" : null },
        el("span", { class: "ico", "aria-hidden": "true" }, icon(o.icon, "✦")), el("span", { class: "label" }, o.name))))
      .concat(shell.person && shell.person.child ? [] : [el("a", { class: cls, href: "made.html",  // ask her for one
        "aria-current": here === "made" && !made ? "page" : null },
        el("span", { class: "ico", "aria-hidden": "true" }, "＋"), el("span", { class: "label" }, "Make Something"))]);
  }

  /** The area (core/web_areas.AREAS id) this page belongs to, the most specific: the hub's own, the Dashboard on the
   *  home page, a subdashboard whose own page this is or that lists it, else the destination listing it; "" when none
   *  does. Picks the page's own look (DEC-0312). */
  function areaHere(shell) {
    const params = new URLSearchParams(location.search);
    const file = location.pathname.split("/").pop() || "index.html";
    if (file === "hub.html" && params.get("area")) return params.get("area");
    if (file === "index.html") return "dashboard";
    const here = document.body.dataset.app || "";
    const page = file + location.search;
    const isHere = (m) => (here && m.id === here) || m.page === page || m.page === file;
    const inSub = (s) => s.id === here || s.page === page || (s.members || []).some(isHere);
    // the most specific first: a subdashboard's own page (the Homestead's, DEC-0313), then a subdashboard listing this
    // page (each has its own look), then a destination
    const own = (shell.areas || []).flatMap((a) => [a, ...(a.subs || [])]).find((a) => a.page === file);
    if (own) return own.id;
    const sub = (shell.areas || []).flatMap((a) => a.subs || []).find(inSub);
    if (sub) return sub.id;
    const area = (shell.areas || []).find((a) => a.id !== "dashboard" && (a.members || []).some(isHere));
    return area ? area.id : "";
  }

  /** The sidebar (DEC-0153): the Dashboard and Start Here, the person's Pinned apps, then the other seven
   *  destinations folded (the one you're in opens to its subdashboards and apps, and the subdashboard you're in to its
   *  apps), then what MIA made, the owner's pages and Make Something. Every app stays a click or two away, as DEC-0045
   *  asks; the Nexus is reached from Living Worlds in Recreation, never from here. */
  function sideLinks(shell) {
    const here = document.body.dataset.app || "web_home";
    const link = (a) => el("a", { class: "nav", href: a.page, title: a.name, "aria-current": a.id === here ? "page" : null },
      el("span", { class: "ico", "aria-hidden": "true" }, icon(a.id, icon(a.icon, a.icon))), el("span", { class: "label" }, a.name));
    const byId = Object.fromEntries(shell.apps.map((a) => [a.id, a]));
    const out = [];
    // DEC-0153: the Dashboard first, in every look; then Start Here.
    if (byId.web_home) out.push(link({ ...byId.web_home, name: "Dashboard", icon: "dashboard", page: "index.html" }));
    out.push(el("a", { class: "nav side-start", href: "start.html", "aria-current": here === "start" ? "page" : null },
      el("span", { class: "ico", "aria-hidden": "true" }, "?"), el("span", { class: "label" }, "Start Here")));
    const pinned = (shell.favorites || []).map((id) => byId[id]).filter((a) => a && a.id !== "web_home");
    if (pinned.length) out.push(el("div", { class: "side-section" }, el("span", { class: "side-head" }, "Pinned"), ...pinned.map(link)));
    // The destinations (core/web_areas.py): each opens its hub; the one this page is in also lists its subdashboards
    // and apps under it, and the subdashboard this page is in its apps.
    const params = new URLSearchParams(location.search);
    const hubHere = location.pathname.endsWith("hub.html") ? params.get("area") : null;
    const page = location.pathname.split("/").pop() + location.search;
    const areas = (shell.areas || []).filter((a) => a.id !== "dashboard");
    const isHere = (m) => m.id === here || m.page === page;
    // a subdashboard with its own page (Businesses, DEC-0153) is "here" on that page and on pages that name it
    const subHere = (s) => s.id === hubHere || s.id === here || s.page === page || s.members.some(isHere);
    const mine = (areas.find((a) => a.id === hubHere || a.members.some(isHere) || (a.subs || []).some(subHere)) || {}).id;
    if (areas.length) {
      out.push(el("span", { class: "side-head side-areas-head" }, "Destinations"));
      const row = (m) => el("a", { class: "nav nav-sub", href: m.page, "aria-current": isHere(m) ? "page" : null },
        el("span", { class: "label" }, m.name));
      areas.forEach((area) => {
        const open = area.id === mine;
        out.push(el("a", { class: "nav side-area" + (open ? " open" : ""), href: area.page, "aria-current": hubHere === area.id ? "page" : null,
          "aria-expanded": String(open) },
          el("span", { class: "ico", "aria-hidden": "true" }, icon(area.icon, "•")), el("span", { class: "label" }, area.name)));
        if (!open) return;
        const inner = [];
        (area.subs || []).forEach((s) => {
          inner.push(el("a", { class: "nav nav-sub side-sub" + (subHere(s) ? " open" : ""), href: s.page,
            "aria-current": s.id === hubHere ? "page" : null }, el("span", { class: "label" }, s.name)));
          if (subHere(s)) inner.push(el("div", { class: "side-area-apps side-sub-apps" }, s.members.map(row)));
        });
        inner.push(...area.members.map(row));
        out.push(el("div", { class: "side-area-apps" }, inner));
      });
    } else {
      out.push(...shell.apps.filter((a) => a.id !== "web_home").map(link));  // older engine: no areas
    }
    // What MIA made, the owner's pages and Make Something keep their place at the end (no groups: just those).
    return out.concat(appLinks({ ...shell, apps: [], groups: null }, "nav"));
  }

  function more(shell) {
    return shell.on_pc_only.length
      ? el("a", { class: "side-more", href: "apps.html", title: shell.on_pc_only.join(", ") },
        shell.on_pc_only.length + " more apps in the PC app for now")
      : null;
  }

  // The person's look (DEC-0135, core/display_style.py): "spatial" (the Nexus and rooms) or "cards" (the Dashboard
  // and cards). "auto" is decided here, since only the page knows it's on a phone.
  const onPhone = () => !!(window.matchMedia && matchMedia("(max-width: 760px)").matches);
  function look() {
    const style = (shellData && shellData.display && shellData.display.style) || "auto";
    return style === "spatial" || style === "cards" ? style : onPhone() ? "cards" : "spatial";
  }

  // While MIA notes which app is in front of him (core/activity_watch.py, DEC-0197): said in the sidebar, with the
  // way to turn it off or erase it (Settings).
  function notingLine(shell) {
    if (!shell.noting) return null;
    return el("a", { class: "side-more side-noting", href: "settings.html#s-activity-on",
      title: "Names and window titles only, kept 7 days on this PC. Turn it off or erase it in Settings." },
      "◉ Noting your active app");
  }

  function renderNav(shell) {
    shellData = shell;
    if (shell.orb) { orbLook = shell.orb; showPresence(); }  // WP-07: the orb's words and glyphs
    const display = shell.display || {};
    // The business app always wears its own skin (core/themes.BUSINESS_THEME); elsewhere, unless the person picked a
    // theme, this page wears its area's own look (DEC-0312, core/appearance.page_looks) with their layout and effects.
    const own = display.theme && (display.theme.page_themes || {})[(display.theme.pages || {})[areaHere(shell)]];
    const theme = window.MIABusinessApp && display.business_theme ? display.business_theme
      : own ? { ...display.theme, ...own, layout: display.theme.layout, effects: display.theme.effects,
        reduce_transparency: display.theme.reduce_transparency, ambient: display.theme.ambient, easing: display.theme.easing }
        : display.theme;
    if (theme) applyTheme(theme);
    document.body.classList.toggle("look-spatial", look() === "spatial");
    document.body.classList.toggle("look-cards", look() === "cards");
    if (window.MIASound) MIASound.configure(shell.sound);
    if (window.MIAPlaces) MIAPlaces.configure(shell.places);  // location quests, checked on this device
    const layout = $(".layout");
    document.body.classList.toggle("has-side", Boolean(layout));
    if (window.MIABusinessApp) { businessFrame(layout); stoppedBanner(shell.stopped); return; }
    if (layout) {
      let side = $("nav.side");
      if (!side) {
        side = el("nav", { class: "side", "aria-label": "Apps" });
        layout.prepend(side);
      }
      side.replaceChildren(
        el("a", { class: "brand", href: "index.html" }, el("span", { class: "brand-mark brand-reactor", "aria-hidden": "true" }),
          el("span", {}, "MIA", el("small", {}, "Your Life. In Sync."))),
        el("button", { type: "button", class: "side-search", onclick: () => openSearch(), "aria-keyshortcuts": "Control+K" },
          el("span", {}, "Search"), el("kbd", {}, "Ctrl K")),
        ...sideLinks(shell),
        el("div", { class: "side-foot" }, levelBlock(shell.person), more(shell), notingLine(shell), stopButton("side-stop")));
    }
    stoppedBanner(shell.stopped);
    // Phone: the concept's bottom bar.
    let bar = $("#mia-bottom-bar");
    if (!bar) {
      bar = el("nav", { id: "mia-bottom-bar", class: "bottom-bar", "aria-label": "Main" });
      document.body.append(bar);
    }
    const here = document.body.dataset.app || "web_home";
    const tab = (href, id, glyph, emoji, label) => el("a", { href, "aria-current": here === id ? "page" : null },
      el("span", { class: "ico", "aria-hidden": "true" }, icon(glyph, emoji)), label);
    // DEC-0153 (Zac, 2026-11-11): Dashboard, Apps, MIA (talk to her, from any page), Search.
    bar.replaceChildren(
      tab("index.html", "web_home", "dashboard", "🏠", "Dashboard"),
      tab("apps.html", "module_browser", "apps", "▦", "Apps"),
      el("button", { type: "button", class: "bottom-search bottom-mia", "aria-label": "Talk to MIA", onclick: () => toggleTalk(true) },
        el("span", { class: "ico", "aria-hidden": "true" }, icon("mia", "◎")), "MIA"),
      el("button", { type: "button", class: "bottom-search", onclick: () => openSearch() },
        el("span", { class: "ico", "aria-hidden": "true" }, icon("search", "⌕")), "Search"),
      stopButton("bottom-search bottom-stop"));
  }

  // ---------------------------------------------------------------- the phone's business app
  // The business icon on the phone (BusinessActivity.kt) shows only the business, laid out after Zac's concept
  // pictures (2026-12-10): the Maker Desk's tabs and the other business pages in the sidebar, a bottom bar of Today,
  // Make, Sell, Market and More, and a slim top bar with Ask MIA and Stop, so both are always in reach (Stop is always
  // in the frame, REQ-AUT-010). No Dashboard, Apps or Search into the rest of MIA. The Maker Desk's tabs:
  // [tab, name, icon (web/icons.js)]; the pages BusinessActivity.kt lets open: [page, name, icon].
  const DESK_TABS = [["today", "Today", "home"], ["make", "Make", "workshop"], ["products", "Products", "business"],
    ["sell", "Sell", "income"], ["marketing", "Marketing", "good_news"], ["events", "Events", "calendar"],
    ["business", "Business", "budget"]];
  const BUSINESS_PAGES = [["business.html", "Orders & Quotes", "business"], ["workshop.html", "Workshop", "workshop"],
    ["compliance.html", "Checklist", "compliance"], ["printer.html", "Etsy & Printer", "toolbox"],
    ["businesses.html", "Businesses", "income"]];
  let businessMenuWired = false;
  let businessMark = null;  // marks the current tab or page in the frame (the latest frame's)

  /** Draws the business app's frame: the desk's tabs and every business page in the sidebar (on a page with one);
   *  the top bar's Ask MIA and Stop; on the bottom bar Today, Make, Sell, Market and More (the other tabs and pages).
   *  On the Maker Desk a tab is only its address's hash (#sell), so switching never reloads the page (maker.js
   *  follows hashchange), and the bar's marks follow the hash. */
  function businessFrame(layout) {
    const here = location.pathname.split("/").pop();
    const onDesk = here === "maker.html";
    const deskHref = (t) => (onDesk ? "#" + t : "maker.html#" + t);
    const deskTab = () => (onDesk ? ((location.hash || "#today").slice(1).split("/")[0] || "today") : "");
    const glyph = (name) => el("span", { class: "ico", "aria-hidden": "true" }, icon(name, "•"));
    if (layout) {
      let side = $("nav.side");
      if (!side) {
        side = el("nav", { class: "side", "aria-label": "Business" });
        layout.prepend(side);
      }
      side.replaceChildren(el("a", { class: "brand", href: "maker.html" },
        el("span", { class: "brand-mark brand-reactor", "aria-hidden": "true" }), el("span", {}, "Business")),
        ...DESK_TABS.map(([t, label, name]) => el("a", { class: "nav", href: deskHref(t), "data-desk": t }, glyph(name), label)),
        el("div", { class: "side-group" }, "More"),
        ...BUSINESS_PAGES.map(([href, label, name]) => el("a", { class: "nav", href, "aria-current": here === href ? "page" : null }, glyph(name), label)));
    }
    // The slim top bar: Ask MIA (opens Talk) and Stop.
    let top = $("#business-top");
    if (!top) {
      top = el("div", { id: "business-top", class: "business-top" });
      const main = $(".layout-main");
      if (main) main.prepend(top); else document.body.prepend(top);
    }
    top.replaceChildren(
      el("button", { type: "button", class: "business-ask", "aria-label": "Ask MIA", onclick: () => toggleTalk(true) },
        el("span", { class: "ico", "aria-hidden": "true" }, icon("mic", "◎")), "Ask MIA…"),
      stopButton("btn btn-small business-stop"));
    let bar = $("#mia-bottom-bar");
    if (!bar) {
      bar = el("nav", { id: "mia-bottom-bar", class: "bottom-bar", "aria-label": "Business" });
      document.body.append(bar);
    }
    const tab = (t, label, name) => el("a", { href: deskHref(t), "data-desk": t }, glyph(name), label);
    const inMore = DESK_TABS.filter(([t]) => !["today", "make", "sell", "marketing"].includes(t));
    const menu = el("div", { class: "account-dropdown business-more", hidden: true },
      ...inMore.map(([t, label, name]) => el("a", { class: "nav", href: deskHref(t), "data-desk": t, onclick: () => { menu.hidden = true; } }, glyph(name), label)),
      ...BUSINESS_PAGES.map(([href, label, name]) => el("a", { class: "nav", href, "aria-current": here === href ? "page" : null }, glyph(name), label)));
    const moreButton = el("button", { type: "button", class: "bottom-search", "aria-haspopup": "true",
      onclick: (e) => { e.stopPropagation(); menu.hidden = !menu.hidden; } }, glyph("apps"), "More");
    const more = el("div", { class: "business-more-wrap" }, moreButton, menu);
    if (!businessMenuWired) {
      businessMenuWired = true;
      document.addEventListener("click", () => { const m = $(".business-more"); if (m) m.hidden = true; });
      window.addEventListener("hashchange", () => { if (businessMark) businessMark(); });
    }
    bar.replaceChildren(tab("today", "Today", "home"), tab("make", "Make", "workshop"), tab("sell", "Sell", "income"),
      tab("marketing", "Market", "good_news"), more);
    // Which tab or page is current, kept in step with the desk's hash.
    businessMark = () => {
      const t = deskTab();
      document.querySelectorAll("[data-desk]").forEach((a) => {
        if (a.dataset.desk === t) a.setAttribute("aria-current", "page"); else a.removeAttribute("aria-current");
      });
      const elsewhere = inMore.some(([x]) => x === t) || BUSINESS_PAGES.some(([h]) => h === here);
      if (elsewhere) moreButton.setAttribute("aria-current", "page"); else moreButton.removeAttribute("aria-current");
    };
    businessMark();
  }

  // ---------------------------------------------------------------- stop (core/stop.py, REQ-AUT-010)
  // Always in the frame: Stop ends what she's doing for you now; Stop Everything also holds everything she'd do on her
  // own until you say Carry On. Done at once by the engine's own code (POST /api/stop), never an approval card and
  // never through the model. While everything is stopped a banner says so on every page.
  async function stopNow(what, until) {
    try {
      const done = await MIA.stop(what, until);
      say(done.said);
      stoppedBanner(done.stopped);
      if (shellData) shellData.stopped = done.stopped;
    } catch (e) { say(e.message); }
  }
  function stopButton(cls) {
    return el("button", { type: "button", class: cls, "aria-label": "Stop MIA", title: "Stop what MIA is doing, or everything",
      onclick: () => stopChoices() }, el("span", { class: "ico", "aria-hidden": "true" }, "■"), "Stop");
  }
  function stopChoices() {
    const dialog = el("dialog", { class: "confirm stop-dialog", "aria-label": "Stop MIA" });
    const close = () => { dialog.close(); dialog.remove(); };
    const pick = (what, until) => { close(); stopNow(what, until); };
    const on = shellData && shellData.stopped;
    dialog.append(el("h3", {}, "Stop MIA"),
      el("p", { class: "dim" }, "Stopping never undoes anything, and never touches alarms, reminders you set, backups or the greenhouse."),
      el("div", { class: "confirm-actions stop-actions" },
        el("button", { type: "button", class: "btn", onclick: () => pick("stop") }, "Stop What She's Doing"),
        on ? el("button", { type: "button", class: "btn btn-green", onclick: () => pick("carry_on") }, "Carry On")
          : el("button", { type: "button", class: "btn btn-amber", onclick: () => pick("everything") }, "Stop Everything"),
        on ? null : el("button", { type: "button", class: "btn btn-ghost", onclick: () => pick("everything", "until tonight") }, "Everything Until Tonight"),
        el("button", { type: "button", class: "btn btn-ghost", onclick: close }, "Close")));
    dialog.oncancel = (ev) => { ev.preventDefault(); close(); };
    document.body.append(dialog);
    dialog.showModal();
  }
  function stoppedBanner(stopped) {
    let bar = $("#mia-stopped");
    document.body.classList.toggle("mia-is-stopped", Boolean(stopped));
    if (!stopped) { if (bar) bar.remove(); return; }
    if (!bar) {
      bar = el("div", { id: "mia-stopped", class: "stopped-banner", role: "status" });
      document.body.prepend(bar);
    }
    bar.replaceChildren(el("span", {}, stopped.line),
      el("button", { type: "button", class: "btn btn-small", onclick: () => stopNow("carry_on") }, "Carry On"));
    document.documentElement.style.setProperty("--stopped-h", bar.offsetHeight + "px");  // the side panels sit below it
  }

  // ---------------------------------------------------------------- MIA, everywhere
  // Speaking to her (DEC-0125): the browser records, and it's turned into the mono 16 kHz 16-bit WAV her voice
  // path expects (/api/voice/turn). Shared by Talk and the Assistant page.
  function wav(samples, rate) {
    const buffer = new ArrayBuffer(44 + samples.length * 2);
    const v = new DataView(buffer);
    const str = (o, s) => [...s].forEach((c, i) => v.setUint8(o + i, c.charCodeAt(0)));
    str(0, "RIFF"); v.setUint32(4, 36 + samples.length * 2, true); str(8, "WAVE"); str(12, "fmt ");
    v.setUint32(16, 16, true); v.setUint16(20, 1, true); v.setUint16(22, 1, true); v.setUint32(24, rate, true);
    v.setUint32(28, rate * 2, true); v.setUint16(32, 2, true); v.setUint16(34, 16, true); str(36, "data");
    v.setUint32(40, samples.length * 2, true);
    samples.forEach((x, i) => v.setInt16(44 + i * 2, Math.max(-1, Math.min(1, x)) * 0x7fff, true));
    return new Blob([buffer], { type: "audio/wav" });
  }
  async function toWav(blob) {
    const ctx = new AudioContext();
    const audio = await ctx.decodeAudioData(await blob.arrayBuffer());
    ctx.close();
    const rate = 16000;
    const offline = new OfflineAudioContext(1, Math.ceil(audio.duration * rate), rate);
    const source = offline.createBufferSource();
    source.buffer = audio;
    source.connect(offline.destination);
    source.start();
    return wav((await offline.startRendering()).getChannelData(0), rate);
  }

  // The microphone or camera in use (FW-11, REQ-DSK-025): whenever a page of MIA's has one open, the frame shows it,
  // and one press on Stop closes every stream at once (each capture says how to close itself). Never hidden while
  // open; gone the moment the last one closes.
  const captures = new Map();
  let capturePill = null;
  function capture(kind, stop) {
    const id = {};
    captures.set(id, { kind, stop });
    drawCapture();
    return () => { if (captures.delete(id)) drawCapture(); };
  }
  function drawCapture() {
    if (!captures.size) { if (capturePill) { capturePill.remove(); capturePill = null; } return; }
    const kinds = [...new Set([...captures.values()].map((c) => c.kind))];
    const words = kinds.map((k) => k === "camera" ? "Camera" : "Microphone").join(" and ") + " on";
    const stopAll = () => { [...captures.values()].forEach((c) => { try { c.stop(); } catch (e) { /* closed */ } }); captures.clear(); drawCapture(); };
    const pill = el("div", { class: "capture-pill", role: "status", "aria-live": "polite" },
      el("span", { class: "capture-dot", "aria-hidden": "true" }), el("span", {}, words),
      el("button", { type: "button", class: "btn btn-ghost btn-small", onclick: stopAll, "aria-label": "Stop: close the " + words.replace(" on", "").toLowerCase() }, "Stop"));
    if (capturePill) capturePill.replaceWith(pill); else document.body.append(pill);
    capturePill = pill;
  }

  /** A recorder: start() asks for the microphone and records; stop() resolves to the WAV. Throws a sentence when
   * this browser can't record or the microphone isn't allowed. While it records, the frame shows the microphone is on
   * (REQ-DSK-025); its Stop ends the recording without sending it and calls `onCancel`. */
  function voiceRecorder(onCancel) {
    let recorder = null, stream = null, chunks = [], release = () => {};
    const cancel = () => {
      if (!recorder) return;
      recorder.onstop = () => { stream.getTracks().forEach((t) => t.stop()); };
      recorder.stop();
      recorder = null;
      release();
      if (onCancel) onCancel();
    };
    return {
      get recording() { return !!recorder && recorder.state === "recording"; },
      cancel,
      async start() {
        stopSpeaking();  // he's cutting in: she stops talking the moment he starts (brainstorm 1.1)
        if (!navigator.mediaDevices || !window.MediaRecorder) {
          throw new Error("This browser can't record here. Voice works in MIA's phone app and on the PC.");
        }
        try { stream = await navigator.mediaDevices.getUserMedia({ audio: true }); }
        catch (e) {
          throw new Error(window.isSecureContext ? "MIA needs permission to use the microphone."
            : "The browser only allows the microphone on a secure address. Voice works in MIA's phone app and on the PC.");
        }
        chunks = [];
        recorder = new MediaRecorder(stream);
        recorder.ondataavailable = (e) => chunks.push(e.data);
        recorder.start();
        release = capture("microphone", cancel);
      },
      stop() {
        return new Promise((resolve, reject) => {
          if (!recorder) { reject(new Error("Not recording.")); return; }
          recorder.onstop = async () => {
            stream.getTracks().forEach((t) => t.stop());
            recorder = null;
            release();
            try { resolve(await toWav(new Blob(chunks))); } catch (e) { reject(e); }
          };
          recorder.stop();
        });
      },
    };
  }

  // Her voice on this page, one at a time (Jarvis brainstorm 1.1: he can cut in). Anything he does to talk to her
  // stops her mid-sentence: the mic (voiceRecorder.start), a new turn (Talk's answer), Escape, or stopSpeaking().
  // `voiceEpoch` moves each time she's cut off: a reply asked for before that is never played (it would talk over
  // him), and an old voice's late pause event never resets the presence of a newer one.
  let speaking = null, speakingEnd = null, voiceEpoch = 0;
  /** Stops her voice if she's speaking on this page; true when she was. */
  function stopSpeaking() {
    voiceEpoch += 1;
    const was = speaking, end = speakingEnd;
    speaking = null;
    speakingEnd = null;
    if (!was) return false;
    try { was.pause(); } catch (e) { /* already stopped */ }
    if (presenceLocal === "speaking") presenceHere("");
    if (end) end();
    return true;
  }
  /** Which turn of hers is current: pass it back to playReply so a reply he's since cut off isn't played. */
  function currentVoice() { return voiceEpoch; }
  /** Her spoken reply, when her computer has a voice. */
  // Her spoken reply; the orb says "speaking" only while it really plays (WP-07: only this device knows). Optional
  // hooks (`onPlay`, `onEnd`) let a page's own orb follow it too. Starting one stops any she was still saying.
  // The rest of a split reply (turn.audio_rest_text, brainstorm 1.1(c)) in parts of whole sentences, each voiced
  // (MIA.speak) while the one before plays.
  function speechParts(text) {
    const sentences = String(text || "").split(/(?<=[.!?])\s+(?=[A-Z0-9"'(])/).filter((s) => s.trim());
    const parts = [];
    sentences.forEach((s) => {
      if (parts.length && (parts[parts.length - 1] + " " + s).length <= 220) parts[parts.length - 1] += " " + s;
      else parts.push(s);
    });
    return parts;
  }
  function playReply(turn, hooks, epoch) {
    if (!(turn && turn.audio_wav_base64)) return null;
    if (epoch != null && epoch !== voiceEpoch) return null;  // he cut in after asking: don't talk over him
    stopSpeaking();
    const mine = voiceEpoch;  // any later stop or reply moves it: the rest is then never said
    const h = hooks || {};
    const rest = speechParts(turn.audio_rest_text);
    const fetchNext = () => (rest.length ? MIA.speak(rest.shift()).catch(() => null) : null);
    let next = fetchNext();  // the second part is being voiced while the first plays
    let first = null;
    const finish = () => {
      speaking = null;
      speakingEnd = null;
      if (presenceLocal === "speaking") presenceHere("");
      if (h.onEnd) h.onEnd();
    };
    const playOne = (b64) => {
      const audio = new Audio("data:audio/wav;base64," + b64);
      let moved = false;  // Edge and Chrome fire pause, then ended, when a clip ends: move on once (review 2026-11-23)
      const done = () => {
        if (moved) return;
        moved = true;
        if (speaking !== audio) return;  // already stopped (stopSpeaking ran its end), or a newer one plays
        if (!next || mine !== voiceEpoch) { finish(); return; }
        const coming = next;
        next = fetchNext();
        coming.then((said) => {
          if (speaking !== audio || mine !== voiceEpoch) return;  // cut off while it was being voiced
          if (said && said.audio_wav_base64) playOne(said.audio_wav_base64); else finish();
        });
      };
      audio.addEventListener("playing", () => { presenceHere("speaking"); if (h.onPlay && audio === first) h.onPlay(); });
      audio.addEventListener("ended", done);
      audio.addEventListener("pause", done);
      audio.addEventListener("error", done);
      speaking = audio;
      speakingEnd = h.onEnd || null;
      audio.play().catch(done);
      return audio;
    };
    first = playOne(turn.audio_wav_base64);
    return first;
  }

  function mountTalk() {
    if ($("#mia-orb")) return;
    const log = el("div", { class: "talk-log", id: "talk-log", "aria-live": "polite" });
    const input = el("input", { id: "talk-input", placeholder: "Talk to MIA…", autocomplete: "off", "aria-label": "Message MIA" });
    // One turn, typed or spoken: her reply in the log, what she used, which brain answered, and 👍/👎.
    async function answer(asked, run) {
      stopSpeaking();  // a new turn: what she was still saying about the last one stops
      const epoch = voiceEpoch;
      const thinking = el("p", { class: "bubble mia thinking" }, "…");
      log.append(thinking);
      log.scrollTop = log.scrollHeight;
      try {
        const turn = await run();
        // what she heard, for a spoken turn only: a typed one is already shown (Zac, 2026-12-16: typed messages showed
        // twice, since /api/voice/text sends the words back as its transcript too)
        if (turn.transcript && !asked) thinking.before(el("p", { class: "bubble me" }, turn.transcript));
        thinking.textContent = turn.reply_text || "Done.";
        playReply(turn, null, epoch);
        if (turn.open) setTimeout(() => { location.href = turn.open; }, 900);  // e.g. show-off mode's tour
        const used = usedList(turn.used);
        if (used) thinking.after(used);
        const steps = stepList(turn.steps);
        if (steps) thinking.after(steps);  // a job of several changes: its checklist, right under her reply
        // Which brain answered (DEC-0022): the home computer's model or this device's.
        if (turn.level) thinking.append(el("small", { class: "talk-level", title: "Answered by the model on " + turn.level.toLowerCase() }, turn.level));
        thinking.append(copyButton(turn.reply_text || ""), notRight(asked || turn.transcript || "", turn.reply_text));
        if (turn.comparable) twoWays(turn.reply_text, thinking, log);  // now and then: "this way or that?" (DEC-0138)
        refresh();
      } catch (err) {
        thinking.textContent = err.message;
      }
      thinking.classList.remove("thinking");
      log.scrollTop = log.scrollHeight;
    }
    // The mic: tap to talk, tap again when done (DEC-0125).
    // Stopped from the frame's microphone indicator: nothing is sent, and the mic button is back to "Speak".
    const recorder = voiceRecorder(() => {
      presenceHere("");
      mic.classList.remove("listening");
      mic.setAttribute("aria-label", "Speak to MIA");
    });
    const mic = el("button", { type: "button", class: "btn btn-ghost chat-mic talk-mic", "aria-label": "Speak to MIA",
      title: "Speak to MIA (tap again when you're done)", onclick: async () => {
        if (recorder.recording) {
          presenceHere("");
          mic.classList.remove("listening");
          mic.setAttribute("aria-label", "Speak to MIA");
          let audio;
          try { audio = await recorder.stop(); } catch (e) { say(e.message); return; }
          await answer("", () => MIA.voice(audio, { split: true }));  // her first words sooner (1.1(c))
          return;
        }
        try { await recorder.start(); } catch (e) { say(e.message); return; }
        presenceHere("listening");  // only this device knows its microphone is open
        mic.classList.add("listening");
        mic.setAttribute("aria-label", "Done speaking");
      } });
    mic.append(icon("mic", "🎙"));
    // Look, from the chat (DEC-0129: "you access Look through the same screen as having a chat"): a photo from the
    // camera or the files, asked about with what's typed (or "What is this?"), answered by the PC's vision model
    // (core/sight.py, /api/sight). The photo shows in this chat only; it isn't kept.
    const look = el("button", { type: "button", class: "btn btn-ghost chat-mic talk-look", "aria-label": "Look: show MIA a photo",
      title: "Show MIA something (a photo, from the camera or your files)", onclick: () => {
        const pick = el("input", { type: "file", hidden: true, accept: "image/*", capture: "environment" });
        pick.addEventListener("change", async () => {
          const file = pick.files && pick.files[0];
          pick.remove();
          if (!file) return;
          const question = input.value.trim() || "What is this?";
          input.value = "";
          const url = URL.createObjectURL(file);
          log.append(el("div", { class: "bubble me talk-photo" }, el("img", { src: url, alt: "Your photo" }), el("span", {}, question)));
          await answer(question, async () => {
            const got = await MIA.upload("/api/sight", file, { "X-Question": encodeURIComponent(question) });
            return { reply_text: got.said || "I couldn't make that out." };
          });
        });
        document.body.append(pick);
        pick.click();
      } });
    look.append(icon("sight", "👁"));
    const panel = el("aside", { class: "talk-panel glass glow", id: "talk-panel", hidden: true, "aria-label": "Talk to MIA" },
      el("div", { class: "talk-head" }, el("span", { class: "mia-line" }, el("span", { class: "mia-dot" }), "MIA"),
        el("span", { class: "row-buttons" },
          el("button", { type: "button", class: "btn btn-ghost btn-small", onclick: async () => {
            try { await MIA.newChat(); log.replaceChildren(el("p", { class: "dim talk-note" }, "New chat. What's on your mind?")); } catch (e) { say(e.message); }
          } }, "New Chat"),
          el("button", { type: "button", class: "btn btn-ghost", onclick: () => toggleTalk(false) }, "Close"))),
      log,
      el("form", { class: "talk-form", onsubmit: async (e) => {
        e.preventDefault();
        const text = input.value.trim();
        if (!text) return;
        input.value = "";
        log.append(el("p", { class: "bubble me" }, text));
        await answer(text, () => MIA.talk(text));
      } }, input, look, mic, el("button", { class: "btn btn-amber", type: "submit" }, "Send")));
    const orb = el("button", { type: "button", id: "mia-orb", class: "mia-orb-button", "aria-label": "Talk to MIA",
      onclick: () => toggleTalk() }, el("span", { class: "mia-orb-core", "aria-hidden": "true" }));
    document.body.append(panel, orb);
  }

  // Copy (docs/specs/CONVERSATION.md, 11B): the selection way first, which works inside the click that asked and
  // needs no permission (so it works in the desktop window and the phone app too), then the browser's clipboard.
  // The button itself says "Copied ✓" for a moment; without a button the status line does.
  function copy(text, button) {
    const told = (ok) => {
      if (ok && button) {
        const was = button.dataset.label || button.textContent;
        button.dataset.label = was;
        button.textContent = "Copied ✓";
        button.classList.add("copied");
        setTimeout(() => { button.textContent = was; button.classList.remove("copied"); }, 1600);
      } else say(ok ? "Copied." : "Couldn't copy here. Select the text to copy it.");
      return ok;
    };
    const had = document.activeElement;
    const box = el("textarea", { class: "copy-box", "aria-hidden": "true", tabindex: "-1", readonly: true });
    box.value = text || "";
    document.body.append(box);
    box.select();
    let ok = false;
    try { ok = document.execCommand("copy"); } catch (e) { ok = false; }
    box.remove();
    if (had && had.focus) had.focus();
    if (ok) return Promise.resolve(told(true));
    return (navigator.clipboard ? navigator.clipboard.writeText(text || "") : Promise.reject()).then(() => told(true), () => told(false));
  }
  /** A Copy button for some text (a string, or a function that gives it when pressed). */
  function copyButton(text, label, cls) {
    const b = el("button", { type: "button", class: cls || "talk-thumb talk-copy", title: "Copy to the clipboard" }, label || "Copy");
    b.onclick = () => copy(typeof text === "function" ? text() : text, b);
    return b;
  }

  // Rating her answers (DEC-0067): 👍 or 👎 under a reply, kept as a rating
  // for tuning her voice. A 👎 also goes to the Fix-It Log (DEC-0049), with
  // what was wrong if the person wants to say, and it's fixed from there.
  function notRight(asked, reply) {
    const surface = window.MIAAndroid ? "phone" : "pc";
    const done = (text) => box.replaceWith(el("small", { class: "talk-thumb done" }, text));
    const rate = (rating, note) => act({ kind: "answer.rate", params: { rating, prompt: asked, reply: reply || "", surface, note } },
      { quick: true });
    const up = el("button", { type: "button", class: "talk-thumb", title: "That was right", "aria-label": "That was right" }, "👍");
    up.onclick = async () => { if (await rate("up", "")) done("Thanks ✓"); };
    const down = el("button", { type: "button", class: "talk-thumb", title: "That wasn't right", "aria-label": "That wasn't right" }, "👎");
    down.onclick = async () => {
      const v = await form("What Was Wrong?", [{ name: "note", label: "What should she have done? (optional)", type: "textarea" }], {});
      if (!v) return;
      if (await rate("down", v.note)) done("Logged ✓");
    };
    const box = el("span", { class: "talk-thumbs" }, up, down);
    return box;
  }

  /** Now and then after a reply (DEC-0138, core/answer_compare.py): the same answer a second way, one thing about its
   * style changed (the engine picks what and checks no fact changed). The person picks one, or "Not now", or stops
   * the offers. Nothing shows when the engine has no offer. */
  async function twoWays(reply, after, log) {
    let offer;
    try { offer = await MIA.compareAnswer(reply); } catch (e) { return; }
    if (!offer || !offer.ways || offer.ways.length !== 2) return;
    const close = (text) => card.replaceWith(el("p", { class: "dim talk-note" }, text));
    const pick = async (way, other) => {
      if (await act({ kind: "style.pick", params: { chosen: way.value, rejected: other.value, dimension: offer.dimension,
        offer_id: offer.id } }, { quick: true })) close("Noted. She'll lean toward " + way.label.toLowerCase() + ".");
    };
    const [one, two] = offer.ways;
    const card = el("div", { class: "talk-compare", role: "group", "aria-label": offer.question },
      el("p", { class: "talk-compare-q" }, offer.question, el("span", { class: "dim" }, " · " + offer.name)),
      ...[[one, two], [two, one]].map(([way, other], i) => el("div", { class: "talk-way" },
        el("p", { class: "talk-way-label" }, (i ? "B" : "A") + " · " + way.label),
        el("p", { class: "talk-way-text" }, way.text),
        el("button", { type: "button", class: "btn btn-ghost btn-small", onclick: () => pick(way, other) }, "This One"))),
      el("div", { class: "talk-compare-foot" },
        el("button", { type: "button", class: "btn btn-quiet btn-small", onclick: () => close("Another time.") }, "Not Now"),
        el("button", { type: "button", class: "btn btn-quiet btn-small", onclick: async () => {
          if (await act({ kind: "style.compare", params: { on: false } }, { quick: true })) close("She won't ask again. Settings → How MIA Answers turns it back on.");
        } }, "Stop Asking")));
    after.after(card);
    log.scrollTop = log.scrollHeight;
  }

  // A page that breaks says so itself (the Fix-It Log), a few times per visit at most.
  let pageErrors = 0;
  function reportPageError(message) {
    if (pageErrors >= 3 || !message || !window.MIA || !MIA.pageError) return;
    pageErrors += 1;
    MIA.pageError(location.pathname.split("/").pop() || "index.html", String(message).slice(0, 300)).catch(() => {});
  }
  window.addEventListener("error", (e) => reportPageError(e.message + (e.filename ? " @" + e.filename.split("/").pop() + ":" + e.lineno : "")));
  window.addEventListener("unhandledrejection", (e) => reportPageError("Unhandled: " + ((e.reason && e.reason.message) || e.reason)));

  // A job of several changes in one reply (core/job_steps.py, DEC-0305 H5): each step as she said it, with how it
  // ended: done, waiting for his yes (a card), or didn't work. Shown by the engine's words, never worked out here.
  const STEP_MARKS = { done: ["\u2713", "Done"], waiting: ["\u2026", "Waiting for your yes"], failed: ["\u2715", "Didn't work"] };
  function stepList(steps) {
    if (!steps || steps.length < 2) return null;
    return el("ol", { class: "talk-steps", "aria-label": "The job's steps" }, steps.map((s) => {
      const [mark, said] = STEP_MARKS[s.status] || STEP_MARKS.done;
      return el("li", { class: "talk-step", "data-status": s.status || "done" },
        el("span", { class: "talk-step-mark", "aria-label": said, title: said }, mark),
        el("span", { class: "talk-step-words" }, s.words || ""));
    }));
  }

  // What I Used (DEC-0029): the memories MIA's answer was given, under the
  // reply; each can be fixed or forgotten (memory.fix / memory.forget).
  function usedList(used) {
    if (!used || !used.length) return null;
    return el("details", { class: "talk-used" },
      el("summary", {}, "What I used (" + used.length + ")"),
      el("ul", {}, used.map((m) => {
        const li = el("li", {}, el("span", { class: "talk-used-text" }, m.text),
          el("span", { class: "row-buttons" },
            el("button", { type: "button", class: "btn btn-ghost btn-small", onclick: async () => {
              const v = await form("Fix What MIA Remembers", [{ name: "text", label: "Remember this instead", type: "textarea", required: true }], { text: m.text });
              if (v && await act({ kind: "memory.fix", params: { memory_id: m.id, text: v.text } })) li.querySelector(".talk-used-text").textContent = v.text;
            } }, "Fix"),
            el("button", { type: "button", class: "btn btn-ghost btn-small", onclick: async () => {
              if (await act({ kind: "memory.forget", params: { memory_id: m.id } })) li.classList.add("forgotten");
            } }, "Forget")));
        return li;
      })));
  }

  function toggleTalk(open, prefill, quiet) {
    const panel = $("#talk-panel");
    if (!panel) return;
    const show = open == null ? panel.hidden : open;
    panel.hidden = !show;
    if (show && !panel.dataset.loaded) {
      // The same conversation as the desktop, the phone and the glasses (DEC-0029).
      panel.dataset.loaded = "1";
      MIA.thread().then((t) => {
        const log = $("#talk-log");
        if (!t.messages.length || log.children.length) return;
        log.append(...t.messages.map((m) => el("p", { class: "bubble " + (m.role === "user" ? "me" : "mia") }, m.content)));
        log.scrollTop = log.scrollHeight;
      }).catch(() => {});
    }
    if (show) {
      const input = $("#talk-input");
      if (prefill != null) input.value = prefill;
      if (!quiet) input.focus();  // quiet: reopened where you left it, without popping the keyboard up
    }
  }

  // ---------------------------------------------------------------- where you were (Zac, 2026-11-07)
  // "Remembers where you were so you don't lose your place every time the phone locks": each page keeps how far it
  // was scrolled, whether Talk was open and what was half typed there, in this device's own storage (never the
  // engine), and goes back to it when the page opens again within PLACE_HOURS. The phone app reopens the last page
  // itself (MainActivity.remember); this puts you back inside it.
  const PLACE_KEY = "mia.place." + location.pathname + location.search;
  const PLACE_HOURS = 12;
  function keepPlace() {
    try {
      const panel = $("#talk-panel"), input = $("#talk-input");
      localStorage.setItem(PLACE_KEY, JSON.stringify({ y: Math.round(window.scrollY), talk: !!(panel && !panel.hidden),
        draft: input ? input.value : "", at: Date.now() }));
    } catch (e) { /* no storage here: nothing kept */ }
  }
  function backToPlace() {
    let place = null;
    try { place = JSON.parse(localStorage.getItem(PLACE_KEY) || "null"); } catch (e) { place = null; }
    if (!place || !place.at || Date.now() - place.at > PLACE_HOURS * 3600e3) return;
    if (place.y) requestAnimationFrame(() => window.scrollTo(0, place.y));
    if (place.talk) toggleTalk(true, place.draft || null, true);
  }
  let placeTimer = null;
  window.addEventListener("scroll", () => { clearTimeout(placeTimer); placeTimer = setTimeout(keepPlace, 400); }, { passive: true });
  document.addEventListener("visibilitychange", () => { if (document.hidden) keepPlace(); });
  window.addEventListener("pagehide", keepPlace);

  // ---------------------------------------------------------------- start
  let render = null;
  let refreshing = false, again = false, heldForTyping = false;
  // A change that arrives mid-redraw redraws once more after (2026-11-10: it used to be dropped until the next one).
  // The page's first draw (2026-11-10): skeleton lines in its panel until it's there, and if it fails, the error
  // state with Try Again in their place, not a blank page. Later redraws that fail just say why.
  let drawn = false;
  function loading() {
    const panel = $("#panel");
    if (panel && !panel.children.length) panel.replaceChildren(...[0, 1, 2].map(() => el("span", { class: "skeleton" })));
  }
  function failedFirst(message) {
    const panel = $("#panel");
    if (!panel) { say(message); return; }
    panel.replaceChildren(el("div", { class: "state-error", role: "alert" },
      el("strong", {}, "This page couldn't load"), el("p", {}, message),
      el("button", { type: "button", class: "btn btn-ghost", onclick: () => { loading(); refresh(); } }, "Try Again")));
  }
  async function refresh() {
    if (!render) return;
    if (refreshing) { again = true; return; }
    refreshing = true;
    try { await render(); if (!drawn) document.querySelectorAll("#panel > .skeleton").forEach((n) => n.remove()); drawn = true; }
    catch (e) { if (drawn) say(e.message); else failedFirst(e.message); }
    finally { refreshing = false; }
    if (again) { again = false; refresh(); }
  }
  // MIA out of reach (web/mia.js): a notice at the top until she answers again, then a redraw.
  function connection(up) {
    let notice = $("#mia-offline");
    if (up) { if (notice) { notice.remove(); refresh(); } return; }
    if (notice) return;
    notice = el("div", { id: "mia-offline", class: "state-offline", role: "status" },
      el("strong", {}, "MIA can't be reached"),
      el("p", {}, "Showing what was last loaded. This page catches up once she answers again."));
    document.body.prepend(notice);
  }
  // While the person types in a field of the page (not Talk, a dialog or sign-in), a live change waits: a redraw
  // would replace the field and what's in it. It redraws once they leave the field.
  function typingOnPage() {
    const a = document.activeElement;
    if (!a || !a.matches || (a.closest && a.closest("#talk-panel, dialog, .sign-in"))) return false;
    if (a.isContentEditable) return true;
    return a.matches("textarea, input:not([type=checkbox]):not([type=radio]):not([type=button]):not([type=submit]):not([type=range])")
      && String(a.value || "") !== "";
  }
  function refreshFromChange() {
    if (typingOnPage()) { heldForTyping = true; return; }
    refresh();
  }
  document.addEventListener("focusout", () => {
    if (!heldForTyping) return;
    setTimeout(() => { if (heldForTyping && !typingOnPage()) { heldForTyping = false; refresh(); } }, 0);
  });

  function signInForm(then) {
    let form = $("#sign-in");
    if (!form) {
      // The design canvas's Sign In (DEC-0113): her orb, the wordmark, labelled boxes, one bright button.
      form = el("form", { class: "sign-in sign-in-canvas", id: "sign-in", "aria-label": "Sign in to MIA" },
        el("div", { class: "si-brand" }, el("span", { class: "si-orb", "aria-hidden": "true" }), el("span", { class: "si-word" }, "MIA"),
          el("p", {}, "Sign in to your own MIA.")),
        el("label", { class: "si-field", for: "who" }, el("span", {}, "Email"),
          el("input", { id: "who", type: "email", autocomplete: "username", placeholder: "you@example.com", required: true })),
        el("label", { class: "si-field", for: "password" }, el("span", {}, "Password"),
          el("input", { id: "password", type: "password", autocomplete: "current-password", required: true })),
        // Two-step sign-in (core/two_step.py): shown when the account asks for the authenticator's code.
        el("label", { class: "si-field", for: "two-step-code", id: "two-step-row", hidden: true }, el("span", {}, "Code from your authenticator app"),
          el("input", { id: "two-step-code", type: "text", inputmode: "numeric", autocomplete: "one-time-code", maxlength: "6", pattern: "[0-9]*" })),
        el("button", { class: "btn btn-green si-go", type: "submit" }, "Sign In"),
        el("p", { class: "si-note" }, "Forgot it? Your recovery code resets it on the PC."));
      document.body.prepend(form);
    }
    form.hidden = false;
    form.onsubmit = async (e) => {
      e.preventDefault();
      try { await MIA.signIn($("#who").value.trim(), $("#password").value, $("#two-step-code").value.trim()); form.hidden = true; then(); }
      catch (err) {
        if (err.twoStep) { $("#two-step-row").hidden = false; $("#two-step-code").focus(); }
        say(err.message);
      }
    };
  }

  // ---------------------------------------------------------------- first start: make your account
  // The phone's first start (DEC-0019 Phase 2, 2026-10-07): name, email,
  // password, country and what MIA should help with; then the recovery
  // code, shown once. The engine checks everything (core/first_account.py).
  function setupForm(info, then) {
    const fields = {};
    const input = (name, attrs) => (fields[name] = el("input", Object.assign({ id: "setup-" + name, name }, attrs)));
    const country = el("select", { id: "setup-country", "aria-label": "Country" },
      info.countries.map((c) => el("option", { value: c.code, selected: c.code === "US" ? true : null }, c.name)));
    const picks = info.interests.map((name) => el("label", { class: "setup-chip" },
      el("input", { type: "checkbox", value: name }), el("span", {}, name)));
    const card = el("form", { class: "setup-card glass", id: "setup", "aria-label": "Make your account" },
      el("div", { class: "setup-head" }, el("span", { class: "home-badge", "aria-hidden": "true" }, "✦"),
        el("div", {}, el("h1", {}, "Welcome to MIA"), el("p", { class: "dim" }, "Let's make your account. It lives on this phone."))),
      el("label", { class: "form-row", for: "setup-name" }, el("span", {}, "What should MIA call you?"),
        input("name", { autocomplete: "given-name", required: true })),
      el("label", { class: "form-row", for: "setup-email" }, el("span", {}, "Email (you sign in with it)"),
        input("email", { type: "email", autocomplete: "email", required: true })),
      el("label", { class: "form-row", for: "setup-password" }, el("span", {}, "Password (at least " + info.min_password + " characters)"),
        input("password", { type: "password", autocomplete: "new-password", required: true, minlength: String(info.min_password) })),
      el("label", { class: "form-row", for: "setup-again" }, el("span", {}, "Password again"),
        input("again", { type: "password", autocomplete: "new-password", required: true })),
      el("label", { class: "form-row", for: "setup-country" }, el("span", {}, "Country (for money and help numbers)"), country),
      picks.length ? el("fieldset", { class: "setup-interests" }, el("legend", {}, "What do you want MIA to help with? (optional)"), picks) : null,
      el("button", { class: "btn btn-green setup-go", type: "submit" }, "Create my account"));
    document.body.prepend(card);
    fields.name.focus();
    card.onsubmit = async (e) => {
      e.preventDefault();
      if (fields.password.value !== fields.again.value) return say("The two passwords don't match.");
      try {
        const done = await MIA.setup({
          name: fields.name.value.trim(), email: fields.email.value.trim(), password: fields.password.value,
          country: country.value, interests: picks.map((p) => p.querySelector("input")).filter((i) => i.checked).map((i) => i.value),
        });
        card.replaceChildren(
          el("div", { class: "setup-head" }, el("span", { class: "home-badge", "aria-hidden": "true" }, "✦"),
            el("div", {}, el("h1", {}, "Hi, " + done.name + "!"), el("p", { class: "dim" }, "One more thing before we start."))),
          el("h2", {}, "Your recovery code"),
          el("p", { class: "setup-code" }, done.recovery_code || ""),
          el("p", {}, "Write it down somewhere safe. If you ever forget your password, it's the way back in. MIA shows it only now."),
          el("button", { class: "btn btn-green setup-go", type: "button", onclick: () => { card.remove(); then(); } }, "I've saved it. Let's go"));
      } catch (err) { say(err.message); }
    };
  }

  async function start(renderPage, options) {
    render = renderPage;
    // The header plate (DEC-0023, H-0036): the app's line icon in the badge,
    // and drawn large and faint as the plate's schematic (no photos).
    if (window.MIAIcons) {
      const glyph = document.body.dataset.icon || document.body.dataset.app;
      MIAIcons.badge($('.hero h1 > span[aria-hidden="true"]:first-child'), glyph);
      const hero = $(".hero");
      const drawing = MIAIcons.svg(glyph);
      if (hero && drawing && !$(".plate-motif", hero)) hero.append(el("span", { class: "plate-motif", "aria-hidden": "true" }, drawing));
    }
    const go = async () => {
      const app = $("#app") || $(".layout");
      if (app) app.hidden = false;
      if (MIA.onConnection) { MIA.onConnection(connection); if (MIA.reachable === false) connection(false); }
      let shell = null;
      try { shell = await MIA.shell(); renderNav(shell); } catch (e) { say(e.message); }
      if (!options || options.talk !== false) { mountTalk(); if (shell) sayLine(shell); }
      mountPlayer();
      if (MIA.pageOpened) MIA.pageOpened(location.pathname.split("/").pop() || "index.html").catch(() => {});  // a count (page-usage audit)
      loading();
      await refresh();
      backToPlace();  // the scroll and Talk you left, after the phone locked or the app was closed
      // ?talk=<words> (MIA OS's start-menu "Ask MIA", D3, through the desktop companion): Talk open with them
      const askedHere = new URLSearchParams(location.search).get("talk");
      if (askedHere != null) toggleTalk(true, askedHere);
      cards.check();  // an achievement earned while away (by voice, on the phone) gets its card here
      if (!options || options.refreshOnChange !== false) {
        MIA.onChange(async () => {
          try { renderNav(await MIA.shell()); } catch (e) { /* keep the old one */ }
          refreshFromChange();
          cards.check();
        });
      }
      if (MIA.demo) say("Demo: placeholder data. Actions and Talk need MIA running.");
    };
    if (MIA.signedIn) return go();
    const info = await MIA.setupStatus();
    if (info.needed) setupForm(info, go);
    else signInForm(go);
  }

  // Every screen's voice twin (DEC-0125): "Say: …" under the title, the page's own phrase (<body data-say>, for a page
  // inside an app, like Projects in the Workshop) or else the app's ask; a tap puts it in Talk.
  function sayLine(shell) {
    const hero = $(".hero");
    const here = (shell.apps || []).find((a) => a.id === document.body.dataset.app);
    const ask = document.body.dataset.say || (here && here.ask);
    if (!hero || !ask || $(".say-line", hero)) return;
    hero.append(el("button", { type: "button", class: "say-line", title: "Try it in Talk",
      onclick: () => toggleTalk(true, ask) }, el("span", { class: "say-label" }, "Say"), "“" + ask + "”"));
  }

  /** The frame alone (sidebar + MIA) for a page that runs its own render and sign-in. */
  // ---------------------------------------------------------------- Search (Ctrl+K, "/")
  // Apps are matched here (the frame has the person's apps); records come from core/web_search.py (/api/search),
  // each opening its own page. The last rows always offer the library (knowledge.html?q=) and asking MIA.
  // It is also the action palette (the Universal Action Layer, DEC-0165, core/ual.py): opened with text selected on
  // the page, or with a long piece pasted in, it lists what MIA can do with that. A read action shows its result
  // here (a prepared one may offer one way to keep it, proposed only when pressed); an act action asks first, as
  // every change does.
  let shellData = null;
  let searchBox = null;
  let picked = "";  // the page's selection when the palette was opened
  const captureOf = (text) => ({ text, source_app: "mia:" + (document.body.dataset.app || "web"),
    url: location.pathname.split("/").pop() || "", title: document.title,
    device: /Android|Mobi/.test(navigator.userAgent) ? "phone" : "pc" });
  // Drop on any page (UI-4, core/shelf.py): text, a link or files' names dragged onto MIA from anywhere are offered
  // to the shelf as a capture (only their names for files: nothing is uploaded). A page with its own drop zone
  // handles its drop first (it calls preventDefault), and that drop never reaches here. A drop into a text box is
  // left to the browser, so dragging words into Talk or a form still puts them there.
  let dragDepth = 0;
  const intoBox = (ev) => ev.target && ev.target.closest && ev.target.closest("input, textarea, select, [contenteditable]");
  const outsideDrag = (ev) => !intoBox(ev) && ev.dataTransfer && [...ev.dataTransfer.types].some((t) => t === "Files" || t === "text/plain" || t === "text/uri-list");
  document.addEventListener("dragenter", (ev) => {
    if (intoBox(ev)) { dragDepth = 0; document.body.classList.remove("mia-dropping"); return; }
    if (outsideDrag(ev)) { dragDepth += 1; document.body.classList.add("mia-dropping"); }
  });
  document.addEventListener("dragleave", () => { dragDepth = Math.max(0, dragDepth - 1); if (!dragDepth) document.body.classList.remove("mia-dropping"); });
  document.addEventListener("dragover", (ev) => { if (outsideDrag(ev)) ev.preventDefault(); });
  document.addEventListener("drop", async (ev) => {
    dragDepth = 0; document.body.classList.remove("mia-dropping");
    if (ev.defaultPrevented || !outsideDrag(ev)) return;
    ev.preventDefault();
    const dt = ev.dataTransfer;
    const files = [...(dt.files || [])].map((f) => f.name).slice(0, 20);
    const link = (dt.getData("text/uri-list") || "").split("\n").find((l) => l && !l.startsWith("#")) || "";
    const text = (dt.getData("text/plain") || link).trim();
    if (!text && !files.length) return;
    const capture = { ...captureOf(text), files, source_app: "drop", url: link };
    try {
      const got = await MIA.ualRun("keep_shelf", capture);
      await finishProposal(got.proposal);
    } catch (e) { say(e.message); }
  });
  async function finishProposal(proposal) {
    if (!(await confirmBox(proposal.summary))) { MIA.reject(proposal.proposal_id).catch(() => {}); return; }
    const done = await MIA.approve(proposal.proposal_id);
    say(done.result || "Done.", done.undoable ? async () => {
      try { await MIA.undo(done.proposal_id); say("Undone."); refresh(); } catch (e) { say(e.message); }
    } : null);
    refresh();
  }
  function appMatches(q) {
    const words = q.toLowerCase().split(/\s+/).filter(Boolean);
    return ((shellData && shellData.apps) || []).filter((a) => {
      const hay = (a.name + " " + (a.tagline || "")).toLowerCase();
      return words.every((w) => hay.includes(w));
    }).sort((a, b) => Number(!a.name.toLowerCase().startsWith(words[0])) - Number(!b.name.toLowerCase().startsWith(words[0]))).slice(0, 5);
  }
  function openSearch() {
    picked = String(window.getSelection ? window.getSelection() : "").trim();
    if (searchBox) {
      searchBox.showModal();
      const again = searchBox.querySelector("input");
      if (picked) again.value = "";
      again.select(); again.dispatchEvent(new Event("input"));
      return;
    }
    const input = el("input", { type: "search", class: "search-input", placeholder: "Search apps, things and notes…",
      "aria-label": "Search", autocomplete: "off", role: "combobox", "aria-controls": "mia-search-list", "aria-expanded": "true" });
    const list = el("ul", { id: "mia-search-list", class: "search-list", role: "listbox", "aria-label": "Results" });
    let seq = 0, active = 0;
    const row = (title, detail, href, glyph) => el("li", { role: "option" },
      el("a", { href }, el("span", { class: "sr-ico", "aria-hidden": "true" }, glyph), el("span", { class: "sr-title" }, title),
        detail ? el("span", { class: "sr-detail" }, detail) : null));
    const mark = () => [...list.children].forEach((li, i) => li.setAttribute("aria-selected", String(i === active)));
    // What MIA can do with a selection (or a long pasted piece): the offer, then the picked action by its tier.
    async function offerFor(text, mine) {
      const capture = captureOf(text);
      const head = el("li", { class: "sr-hint" }, "With “" + (text.length > 60 ? text.slice(0, 60) + "…" : text) + "”:");
      list.replaceChildren(head, el("li", { class: "sr-hint" }, "Looking at what I can do with it…"));
      let found;
      try { found = await MIA.ualOffer(capture); } catch (e) { found = { actions: [], later: [], problem: e.message }; }
      if (mine !== seq) return;
      const pick = (a) => async (event) => {
        event.preventDefault();
        try {
          const got = await MIA.ualRun(a.id, capture);
          if (got.tier === "act") { searchBox.close(); await finishProposal(got.proposal); return; }
          const r = got.result || {};
          // A prepare result may offer one way to keep it (a skill to teach, a lab proposal): proposed only on a press.
          const follow = r.follow ? row(r.follow.label, "Asks first", "#", "✎") : null;
          if (follow) follow.querySelector("a").onclick = async (ev) => {
            ev.preventDefault();
            try { const p = await MIA.propose(r.follow.kind, r.follow.params); searchBox.close(); await finishProposal(p); }
            catch (e) { say(e.message); }
          };
          list.replaceChildren(el("li", { class: "sr-hint sr-result" }, r.text || "Done."),
            ...(r.results || []).map((x) => row(x.title, x.detail, x.href, "•")), follow);
          active = 0; mark();
        } catch (e) { say(e.message); }
      };
      const rows = found.actions.map((a) => { const li = row(a.label, a.needs_approval ? "Asks first" : "Right away", "#", a.needs_approval ? "✎" : "✦"); li.querySelector("a").onclick = pick(a); return li; });
      const note = found.problem ? el("li", { class: "sr-hint" }, found.problem)
        : !rows.length ? el("li", { class: "sr-hint" }, "Nothing I can do with that yet.") : null;
      const later = found.later && found.later.length ? el("li", { class: "sr-hint" }, "Coming: " + found.later.slice(0, 5).join(", ") + ".") : null;
      list.replaceChildren(head, ...rows, ...[note, later].filter(Boolean)); active = rows.length ? 1 : 0; mark();
    }
    async function run() {
      const q = input.value.trim(), mine = ++seq;
      if (!q && picked) { offerFor(picked, mine); return; }
      if (q.length >= 80) { offerFor(q, mine); return; }
      if (!q) { list.replaceChildren(el("li", { class: "sr-hint" }, "Type to search. Enter opens the first result. Select text on a page first to act on it.")); return; }
      const apps = appMatches(q).map((a) => row(a.name, "App", a.page, "▦"));
      const tail = [row("Search the library for \u201c" + q + "\u201d", "Knowledge, offline", "knowledge.html?q=" + encodeURIComponent(q), "📚"),
        row("Ask MIA: \u201c" + q + "\u201d", "Talk", "assistant.html?ask=" + encodeURIComponent(q), "💬")];
      list.replaceChildren(...apps, ...tail); active = 0; mark();
      let found = [];
      try { found = (await MIA.search(q)).results || []; } catch (e) { found = []; }
      if (mine !== seq) return;  // a newer search has started
      list.replaceChildren(...apps, ...found.map((r) => row(r.title, r.detail, r.href, "•")), ...tail); active = 0; mark();
    }
    input.addEventListener("input", run);
    input.addEventListener("keydown", (e) => {
      const n = list.children.length;
      if (e.key === "ArrowDown" || e.key === "ArrowUp") {
        e.preventDefault(); active = (active + (e.key === "ArrowDown" ? 1 : n - 1)) % Math.max(n, 1); mark();
        const li = list.children[active]; if (li) li.scrollIntoView({ block: "nearest" });
      } else if (e.key === "Enter") {
        e.preventDefault(); const a = list.children[active] && list.children[active].querySelector("a"); if (a) a.click();
      }
    });
    searchBox = el("dialog", { class: "confirm search-dialog", "aria-label": "Search", onclick: (e) => { if (e.target === searchBox) searchBox.close(); } },
      el("div", { class: "search-panel" }, input, list));
    document.body.append(searchBox);
    searchBox.showModal(); run();
  }
  document.addEventListener("keydown", (e) => {
    const typing = /^(INPUT|TEXTAREA|SELECT)$/.test(e.target.tagName) || e.target.isContentEditable;
    if (e.key === "Escape" && speaking) { stopSpeaking(); return; }  // Escape: she stops talking (1.1)
    if ((e.key === "k" || e.key === "K") && (e.ctrlKey || e.metaKey)) { e.preventDefault(); openSearch(); }
    else if (e.key === "/" && !typing && !e.ctrlKey && !e.metaKey && !e.altKey) { e.preventDefault(); openSearch(); }
  });

  // The song that's playing, on every page (player.js): what it is, previous, play or pause, next and stop.
  // The Music page has its own, larger one. A page that doesn't name player.js gets it from here.
  let playerAsked = null;
  function mountPlayer() {
    if (document.body.dataset.app === "music") return;
    if (!playerAsked) playerAsked = new Promise((done) => {
      if (window.MIAPlayer) { done(); return; }
      const script = el("script", { src: "player.js" });
      script.onload = script.onerror = done;
      document.head.append(script);
    });
    playerAsked.then(() => {
      if (!window.MIAPlayer || $("#now-playing")) return;
      const bar = el("aside", { class: "now-playing", id: "now-playing", "aria-label": "Now playing", hidden: true });
      document.body.append(bar);
      const ctl = (label, text, what) => el("button", { type: "button", class: "np-ctl", "aria-label": label, title: label,
        onclick: () => MIAPlayer.control(what).catch((e) => say(e.message)) }, text);
      let drawn = "";
      MIAPlayer.on((now) => {
        bar.hidden = !now.track;
        document.body.classList.toggle("has-now-playing", !!now.track);
        const key = now.track + "|" + now.title + "|" + now.playing;
        if (!now.track || key === drawn) return;
        drawn = key;
        bar.replaceChildren(
          el("a", { class: "np-song", href: "music.html", title: "Open Music" },
            el("span", { class: "np-title" }, now.title || "Playing"), now.artist ? el("span", { class: "np-artist" }, now.artist) : null),
          ctl("Previous song", "⏮", "previous"),
          now.playing ? ctl("Pause", "❚❚", "pause") : ctl("Play", "▶", "resume"),
          ctl("Next song", "⏭", "next"), ctl("Stop the music", "■", "stop"));
      });
    });
  }

  async function frame() {
    try { renderNav(await MIA.shell()); } catch (e) { return; }
    if (talkHere) mountTalk();
    mountPlayer();
  }

  // Gear condition (DEC-0028): an asset's upkeep as a health bar, from the
  // engine's `condition` (core/web_equipment.condition). Nothing when it
  // has no recurring upkeep yet.
  function conditionBar(c, big) {
    if (!c) return null;
    return el("div", { class: "gear-condition tone-" + c.tone + (big ? " big" : ""), role: "meter", "aria-valuenow": String(c.percent),
      "aria-valuemin": "0", "aria-valuemax": "100", "aria-label": "Condition " + c.percent + "%, " + c.label },
      el("span", { class: "gc-label" }, "Condition"),
      el("span", { class: "gc-bar" }, el("span", { class: "gc-fill", style: "width:" + c.percent + "%" })),
      el("span", { class: "gc-value" }, c.percent + "% · " + c.label));
  }

  // An email draft (core/email_drafts.py): MIA never sends by herself. Send
  // goes only when pressed (from your own address, once it's set up on the
  // computer); Copy and Mail App always work.
  async function showDraft(d, canSend) {
    const dialog = el("dialog", { class: "confirm form-dialog draft-view", "aria-label": d.subject || "Email draft" });
    const close = () => { dialog.close(); dialog.remove(); };
    const run = async (fn, okText) => { try { await fn(); say(okText); close(); } catch (e) { say(e.message); } };
    dialog.append(el("h3", {}, d.subject || "Email"),
      el("p", { class: "dim" }, d.to && d.to.length ? "To: " + d.to.join(", ") : "No address yet: add one in your mail app."),
      el("pre", { class: "draft-body" }, d.body),
      el("div", { class: "confirm-actions" },
        canSend && d.to && d.to.length ? el("button", { type: "button", class: "btn btn-green", onclick: () => run(() => MIA.sendDraft(d.draft_id), "Sent.") }, "Send") : null,
        el("button", { type: "button", class: "btn btn-ghost", onclick: async () => {
          try { await navigator.clipboard.writeText(d.text || d.body); say("Copied."); } catch (e) { say("Couldn't copy here."); }
        } }, "Copy"),
        el("a", { class: "btn btn-ghost", href: d.mailto }, "Mail App"),
        el("button", { type: "button", class: "btn btn-ghost", onclick: () => run(() => MIA.discardDraft(d.draft_id), "Discarded.") }, "Discard"),
        el("button", { type: "button", class: "btn btn-ghost", onclick: close }, "Close")));
    dialog.oncancel = (ev) => { ev.preventDefault(); close(); };
    document.body.append(dialog);
    dialog.showModal();
  }

  // Buffs (DEC-0028): the good effects you've earned (core/buffs.py), never
  // debuffs. Tapping one says what earned it and how long it lasts.
  function buffChips(list, compact) {
    if (!list || !list.length) return null;
    return el("div", { class: "buff-row" + (compact ? " compact" : ""), role: "list", "aria-label": "Active buffs" }, list.map((b) =>
      el("button", { type: "button", class: "buff", role: "listitem", title: b.why,
        onclick: () => say(b.icon + " " + b.name + ": " + b.why + " +" + b.bonus + " " + b.stat.charAt(0).toUpperCase() + b.stat.slice(1) + ", " + b.lasts + ".") },
        el("span", { class: "buff-ico", "aria-hidden": "true" }, b.icon), el("span", { class: "buff-name" }, b.name),
        el("small", { class: "buff-left" }, b.lasts))));
  }

  // Talk's ?ask= (2026-11-10): a question sent from one of MIA's own pages (a link or the home box) is noted for
  // this tab, and Talk sends only a question so noted; one in a link from anywhere else just fills the box.
  const ASKED = "mia.ask.from-mia";
  function noteAsk(href) {
    try {
      const url = new URL(href, location.href);
      if (url.origin === location.origin && url.pathname.endsWith("/assistant.html") && url.searchParams.get("ask"))
        sessionStorage.setItem(ASKED, url.searchParams.get("ask"));
    } catch (e) { /* storage off: the question just fills the box */ }
  }
  document.addEventListener("click", (e) => { const a = e.target.closest && e.target.closest("a[href]"); if (a) noteAsk(a.href); }, true);
  document.addEventListener("submit", (e) => {
    const f = e.target;
    if (f && f.action && f.elements && f.elements.ask) noteAsk(f.action + "?ask=" + encodeURIComponent(f.elements.ask.value));
  }, true);
  function askedHere(question) {
    try { const noted = sessionStorage.getItem(ASKED); sessionStorage.removeItem(ASKED); return !!question && noted === question; }
    catch (e) { return false; }
  }

  window.MIAShell = { askedHere, look, theme, roomLight, previewTheme: (t) => applyTheme(t, true), start, act, say, el, refresh, frame, form, search: openSearch, levelCard, conditionBar, buffChips, showDraft, confirm: confirmBox, talk: toggleTalk, copy, copyButton,
    notRight, voiceRecorder, playReply, stopSpeaking, currentVoice, twoWays, capture, stepList };
  // An achievement's card shown again (the Achievements log's rows): never counted as a new one seen.
  window.MIAShell.achievementCard = (c) => cards.show(Object.assign({}, c, { id: "", replay: true }));

  // <script src="shell.js" data-frame="garage">: frame an existing page as soon
  // as someone is signed in (now, or when its own sign-in form succeeds).
  const me = document.currentScript;
  // data-talk="own": the page has its own Talk (Home), so no floating one.
  const talkHere = !(me && me.dataset.talk === "own");
  if (me && me.dataset.frame) {
    document.body.dataset.app = me.dataset.frame;
    const signIn = MIA.signIn;
    MIA.signIn = async (...args) => { const r = await signIn(...args); frame(); return r; };
    if (MIA.signedIn) {
      if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", frame);
      else frame();
    }
  }
})();
