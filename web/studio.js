/*
 * studio.js — the Theme Studio (DEC-0136, claude, 2026-11-08).
 * Draws MIA.themes() (core/themes.studio): pick a theme to start from, tweak its colours, corners, font, material and
 * the 3D room's light, and see it at once on this whole page (MIAShell.previewTheme, not kept) and in a little room
 * (web/nexus3d.js). Save proposes `theme.save` (core/theme_actions.py): core builds the tokens from the same choices
 * (core/themes.build_theme, the arithmetic mirrored in tokensFrom below for the live preview) and makes the checks
 * that count: an accent that reads as a warning colour, or text too faint to read. The checks here only say so early.
 * Mix Two takes one theme with chosen parts of another (MIA.mixThemes, core/themes.combine); Sounds picks the
 * theme's chimes (web/sound.js sets, opt-in). Describe One asks MIA to design a theme (MIA.designTheme, core/theme_design.py) and loads it here to tweak;
 * From a Picture (A7) does the same from a photo or one of MIA's paintings (MIA.themeFromPicture, core/theme_picture.py,
 * its colours read on the PC); Export
 * downloads what's on screen as a mia-theme/1 file; Import proposes `theme.import`, which core reads and checks.
 * Backdrop: MIA paints a picture on the PC's graphics card (MIA.paint, core/art_studio.py, DEC-0140); pick one of
 * your paintings (or none) and how strongly it shows; it's part of the theme you save.
 * Your Look (prompt 24 A5, DEC-0184; core/appearance.picker): the theme, the colours, the layout and the glass as four
 * separate picks, each a small rendered preview. Pointing at a theme or colours previews it on the whole page (moving
 * away puts your look back); choosing one proposes `setting.set`, approved and undoable like any setting.
 */
(function () {
  "use strict";
  const { el } = MIAShell;
  const $ = (id) => document.getElementById(id);
  let data = null, base = null, picks = null, own = null, room = null, roomTimer = 0, savedName = "";
  let described = "", designNote = "", designedName = "";  // MIA's last design, kept while you tweak it
  let mixA = "", mixB = "", mixParts = ["room"], mixNote = "";  // Mix Two: the first theme, the second, what comes from it
  let art = null, painting = "", artTimer = 0;  // MIA's paintings (core/art_studio.status) and what you asked her to paint

  // ------------------------------------------------------------ colour arithmetic (mirrors core/themes.py)
  const rgbOf = (h) => { const n = parseInt(h.slice(1, 7), 16); return [n >> 16 & 255, n >> 8 & 255, n & 255]; };
  const hexOf = (c) => "#" + c.map((v) => Math.max(0, Math.min(255, Math.round(v))).toString(16).padStart(2, "0")).join("");
  const mix = (a, b, t) => { const x = rgbOf(a), y = rgbOf(b); return hexOf(x.map((v, i) => v + (y[i] - v) * t)); };
  const triplet = (h) => rgbOf(h).join(", ");
  function contrast(a, b) {
    const lum = (h) => rgbOf(h).map((v) => { v /= 255; return v <= 0.03928 ? v / 12.92 : Math.pow((v + 0.055) / 1.055, 2.4); })
      .reduce((s, v, i) => s + v * [0.2126, 0.7152, 0.0722][i], 0);
    const [hi, lo] = [lum(a), lum(b)].sort((p, q) => q - p);
    return (hi + 0.05) / (lo + 0.05);
  }
  function accentProblem(h) {
    const [r, g, b] = rgbOf(h).map((v) => v / 255);
    const max = Math.max(r, g, b), min = Math.min(r, g, b), l = (max + min) / 2, d = max - min;
    const s = d === 0 ? 0 : d / (1 - Math.abs(2 * l - 1));
    if (s < 0.35 || l > 0.85 || l < 0.12) return "";
    let hue = d === 0 ? 0 : max === r ? ((g - b) / d) % 6 : max === g ? (b - r) / d + 2 : (r - g) / d + 4;
    hue = (hue * 60 + 360) % 360;
    // Each meaning reads as itself only from its own saturation up (a soft gold is fine, a vivid amber isn't: DEC-0186).
    const hit = data.meaning_hues.find((m) => Math.min(Math.abs(hue - m.hue), 360 - Math.abs(hue - m.hue)) < 20 && s >= (m.vivid || 0.35));
    return hit ? "That accent would look like " + hit.meaning + ". Try a blue, violet, pink, cyan, a soft gold or white." : "";
  }
  function tokensFrom(c, b) {
    const r = Math.max(0, Math.min(28, Math.round(Number(c.radius) || 0)));
    const font = (data.fonts.find((f) => f.id === c.font) || data.fonts[0]).stack;
    return Object.assign({}, (b && b.tokens) || {}, {
      "--accent": c.accent, "--rgb-accent": triplet(c.accent),
      "--accent-soft": mix(c.accent, "#ffffff", 0.6), "--accent-deep": mix(c.accent, "#000000", 0.45),
      "--bg": c.background, "--rgb-bg": triplet(c.background), "--bg-soft": mix(c.background, "#ffffff", 0.025),
      "--rgb-panel": triplet(c.panel), "--rgb-panel-2": triplet(mix(c.panel, "#ffffff", 0.04)),
      "--rgb-panel-3": triplet(mix(c.panel, "#ffffff", 0.09)), "--surface-solid": c.panel,
      "--text": c.text, "--text-dim": mix(c.text, c.background, 0.3), "--text-faint": mix(c.text, c.background, 0.45),
      "--rgb-line": triplet(c.line), "--radius": r + "px", "--radius-sm": Math.round(r * 0.66) + "px", "--font": font,
    });
  }
  function roomFrom(c, b) {
    const out = Object.assign({}, (b && b.room) || {}, { accent: c.accent });
    Object.keys(data.levels).forEach((k) => { if (typeof c[k] === "number") out[k] = c[k]; });
    if (c.palette && c.palette.length) out.palette = c.palette.slice(0, 6); else delete out.palette;
    return out;
  }

  // ------------------------------------------------------------ the preview
  function problems() {
    const out = [];
    const a = accentProblem(picks.accent);
    if (a) out.push(a);
    if (contrast(picks.text, picks.background) < data.min_contrast || contrast(picks.text, picks.panel) < data.min_contrast) {
      out.push("The text would be hard to read on that background. Make one lighter or darker.");
    }
    return out;
  }
  function preview() {
    const theme = { id: base.id, name: "Preview", tokens: tokensFrom(picks, base), material: picks.material, room: roomFrom(picks, base),
      backdrop: picks.backdrop ? { art: picks.backdrop, strength: picks.backdrop_strength || 0.6 } : null,
      sound: picks.sound || "classic" };
    MIAShell.previewTheme(theme);
    const issues = problems();
    $("st-issues").replaceChildren(...issues.map((p) => el("p", { class: "st-issue" }, p)));
    $("st-save").disabled = $("st-use").disabled = issues.length > 0;
    clearTimeout(roomTimer);
    roomTimer = setTimeout(() => mountRoom(MIAShell.roomLight(theme)), 250);
  }
  function mountRoom(light) {
    const canvas = $("st-room");
    if (!canvas || !(window.MIARoom && MIARoom.supported())) { if (canvas) canvas.hidden = true; return; }
    if (room) room.stop();
    const fresh = canvas.cloneNode(false);  // a stopped room hands its GL context back, so draw on a fresh canvas
    canvas.replaceWith(fresh);
    room = MIARoom.mount(fresh, data.sample, { start: 1, theme: light });
  }

  // ------------------------------------------------------------ controls
  const LEVEL_NAMES = { fire: "Fire", bloom: "Glow", mist: "Mist", scan: "Scanlines", grain: "Film grain" };
  const MATERIAL_NAMES = { solid: "Solid", glass: "Glass", chrome: "Chrome", wire: "Wire" };
  function colour(key, label) {
    const input = el("input", { type: "color", value: picks[key], "aria-label": label,
      oninput: (e) => { picks[key] = e.target.value; preview(); } });
    return el("label", { class: "st-colour" }, input, el("span", {}, label));
  }
  function slider(key, label, low, high, step) {
    const out = el("output", {}, String(picks[key]));
    const input = el("input", { type: "range", min: String(low), max: String(high), step: String(step), value: String(picks[key]),
      "aria-label": label, oninput: (e) => { picks[key] = Number(e.target.value); out.textContent = e.target.value; preview(); } });
    return el("label", { class: "st-slider" }, el("span", {}, label), input, out);
  }
  function select(key, label, options) {
    const input = el("select", { "aria-label": label, onchange: (e) => { picks[key] = e.target.value; preview(); } },
      options.map(([v, text]) => el("option", { value: v, selected: v === picks[key] ? "" : null }, text)));
    return el("label", { class: "st-select" }, el("span", {}, label), input);
  }
  function palette() {
    const on = el("input", { type: "checkbox", checked: picks.palette.length ? "" : null, onchange: (e) => {
      picks.palette = e.target.checked ? [picks.accent, mix(picks.accent, "#8a5cff", 0.6), mix(picks.accent, "#35d4ff", 0.6)] : [];
      paint(); } });
    const row = el("div", { class: "st-palette" }, picks.palette.map((c, i) => el("input", { type: "color", value: c,
      "aria-label": "Mist colour " + (i + 1), oninput: (e) => { picks.palette[i] = e.target.value; preview(); } })));
    return el("div", {}, el("label", { class: "st-check" }, on, el("span", {}, "Colour the room's mist and vapor")), picks.palette.length ? row : null);
  }

  function start(theme) {
    base = theme;
    picks = Object.assign({ backdrop: "", backdrop_strength: 0.6, sound: "classic" }, theme.choices, { palette: (theme.choices.palette || []).slice() });
    own = theme.own ? theme.id : null;
    designNote = ""; designedName = "";
    paint();
  }

  // MIA designs one (core/theme_design.design): it loads here to look at and tweak; nothing is kept until you save.
  async function designIt() {
    described = $("st-describe").value.trim();
    if (!described) return;
    try {
      const made = await MIA.designTheme(described);
      base = data.themes.find((t) => t.id === made.base) || data.themes[0];
      picks = Object.assign({}, made.choices, { palette: (made.choices.palette || []).slice() });
      own = null;
      designNote = made.summary; designedName = made.name;
      paint();
    } catch (e) { MIAShell.say(e.message); }
  }

  // A theme from a picture (A7, core/theme_picture.py): a photo of yours or one of MIA's paintings; its colours are read
  // on the PC, and it loads here to look at and tweak like a design; nothing is kept until you save.
  async function fromPicture(source) {
    try {
      const made = await MIA.themeFromPicture(source);
      base = data.themes.find((t) => t.id === made.base) || data.themes[0];
      picks = Object.assign({}, made.choices, { palette: (made.choices.palette || []).slice() });
      own = null;
      designNote = made.summary; designedName = made.name;
      paint();
    } catch (e) { MIAShell.say(e.message); }
  }

  function pictureFile(e) {
    const file = e.target.files && e.target.files[0];
    if (!file) return;
    if (file.size > 12 * 1024 * 1024) { MIAShell.say("That picture is too big (over 12 MB). Try a smaller copy."); return; }
    const reader = new FileReader();
    reader.onload = () => fromPicture({ image: reader.result, name: file.name.replace(/\.[^.]+$/, "").slice(0, 40) });
    reader.readAsDataURL(file);
  }

  function pictureRow() {
    const paintings = ((art && art.items) || []);
    return el("div", { class: "st-describe-row st-picture-row" },
      el("label", { class: "btn st-import" }, "From a Picture",
        el("input", { type: "file", accept: "image/png,image/jpeg,image/webp",
          "aria-label": "Make a theme from a picture", onchange: pictureFile })),
      paintings.length ? el("select", { "aria-label": "Make a theme from one of MIA's paintings",
        onchange: (e) => { if (e.target.value) fromPicture({ art: e.target.value }); } },
        el("option", { value: "" }, "or one of MIA's paintings…"),
        ...paintings.map((i) => el("option", { value: i.id }, i.description.slice(0, 60)))) : null);
  }

  // ------------------------------------------------------------ paintings (DEC-0140, core/art_studio.py)
  async function paintIt() {
    painting = $("st-paint").value.trim();
    if (!painting) return;
    try { await MIA.paint(painting, "backdrop", false); await refreshArt(); }
    catch (e) { MIAShell.say(e.message); }
  }
  async function refreshArt() {
    try { art = await MIA.art(); } catch (e) { art = art || null; }
    const going = art && art.jobs.some((j) => j.status === "painting");
    clearTimeout(artTimer);
    if (going) artTimer = setTimeout(refreshArt, 3000);
    const done = art && art.jobs.find((j) => j.status === "done" && j.description === painting);
    if (done) { picks.backdrop = done.art_id; painting = ""; }  // what you just painted goes straight onto the preview
    redrawBackdrop();
    if (done) preview();
  }
  // Only the Backdrop section redraws while a painting is going: the rest (and the little room) stays put.
  function redrawBackdrop() {
    const box = $("st-backdrop");
    if (box) box.replaceChildren(...backdropSection().filter(Boolean)); else paint();
  }
  function backdropSection() {
    const items = (art && art.items) || [];
    const tile = (id, label, imgPath) => {
      const pic = imgPath ? el("img", { alt: "", loading: "lazy" }) : el("span", { class: "st-none" }, "None");
      if (imgPath) MIA.image(imgPath).then((u) => { if (u) pic.src = u; });
      return el("button", { type: "button", class: "st-art" + ((picks.backdrop || "") === id ? " on" : ""), title: label,
        "aria-label": label, "aria-pressed": String((picks.backdrop || "") === id), onclick: () => { picks.backdrop = id; redrawBackdrop(); preview(); } }, pic);
    };
    const engine = art && art.engine;
    const jobs = ((art && art.jobs) || []).filter((j) => j.status === "painting" || j.status === "failed");
    return [
      el("h2", { class: "pw-label" }, "Backdrop"),
      el("p", { class: "st-designed" }, engine ? (engine.available ? engine.line + " Describe a place and MIA paints it."
        : engine.line) : "Paintings need MIA running on your PC."),
      el("div", { class: "st-describe-row" },
        el("input", { id: "st-paint", type: "text", maxlength: "400", value: painting, placeholder: "A fantasy castle village at dusk",
          "aria-label": "What should MIA paint?", onkeydown: (e) => { if (e.key === "Enter") paintIt(); } }),
        el("button", { type: "button", class: "btn btn-ghost", onclick: paintIt, disabled: engine && !engine.available ? true : null }, "Paint It")),
      jobs.length ? el("div", { class: "st-jobs", role: "status" }, jobs.map((j) => el("p", { class: j.status === "failed" ? "st-issue" : "st-designed" },
        j.status === "failed" ? j.error : "Painting " + j.description + "… " + j.seconds + "s"))) : null,
      el("div", { class: "st-arts" }, tile("", "No backdrop", null), ...items.filter((i) => i.use === "backdrop").map((i) => tile(i.id, i.description, i.image))),
      picks.backdrop ? slider("backdrop_strength", "Strength", 0.1, 1, 0.05) : null,
      el("p", { class: "st-designed" }, "Pictures for the Nexus portals are in ", el("a", { href: "portals.html" }, "Portal Pictures ›")),
    ];
  }

  // A theme as a file (core/theme_actions.export's shape): what's on screen now, so a tweak can be shared unsaved.
  function exportIt() {
    const name = $("st-name").value.trim() || base.name;
    const file = { format: data.file_format, name, line: base.line || "", choices: picks, tokens: tokensFrom(picks, base),
      material: picks.material, room: roomFrom(picks, base) };
    const url = URL.createObjectURL(new Blob([JSON.stringify(file, null, 2)], { type: "application/json" }));
    const a = el("a", { href: url, download: name.replace(/[^\w -]+/g, "").trim().replace(/\s+/g, "-").toLowerCase() + ".mia-theme.json" });
    document.body.append(a); a.click(); a.remove();
    setTimeout(() => URL.revokeObjectURL(url), 2000);
  }
  function importIt(input) {
    const f = input.files && input.files[0];
    if (!f) return;
    if (f.size > 20000) { MIAShell.say("That file is too big to be a theme."); return; }
    f.text().then((text) => {
      try { savedName = (JSON.parse(text).name || "").trim(); } catch (e) { savedName = ""; }
      return MIAShell.act({ kind: "theme.import", params: { file: text } });  // core reads and checks it
    }).finally(() => { input.value = ""; });
  }

  async function save(use) {
    const name = $("st-name").value.trim();
    savedName = name;
    const params = { name, choices: picks, base: base.id, use };
    if (own) params.id = own;
    await MIAShell.act({ kind: "theme.save", params });
  }

  // Mix Two (Theme Studio step 3): one theme with chosen parts of another (core/themes.combine); it loads here to look at
  // and tweak, and nothing is kept until you save. Core says if the mix can't be kept (and why) before you try.
  async function mixIt() {
    if (!mixA || !mixB || mixA === mixB || !mixParts.length) { MIAShell.say("Pick two different themes and at least one part."); return; }
    try {
      const made = await MIA.mixThemes(mixA, mixB, mixParts);
      base = data.themes.find((t) => t.id === made.base) || data.themes[0];
      picks = Object.assign({}, made.choices, { palette: (made.choices.palette || []).slice() });
      own = null;
      designedName = made.name;
      designNote = "";
      mixNote = made.problem ? "This mix can't be kept as it is: " + made.problem : "Mixed. Tweak it below, then save.";
      paint();
    } catch (e) { MIAShell.say(e.message); }
  }

  function mixSection() {
    const pick = (value, on) => el("select", { "aria-label": on, onchange: (e) => { if (on === "First theme") mixA = e.target.value; else mixB = e.target.value; } },
      data.themes.map((t) => el("option", { value: t.id, selected: t.id === value ? "" : null }, t.name)));
    if (!mixA) mixA = base.id;
    if (!mixB) mixB = (data.themes.find((t) => t.id !== mixA) || data.themes[0]).id;
    return el("section", { class: "glass st-mix", "aria-label": "Mix two themes" },
      el("h2", { class: "pw-label" }, "Mix Two"),
      el("div", { class: "st-mix-row" },
        el("label", { class: "st-select" }, el("span", {}, "Start with"), pick(mixA, "First theme")),
        el("label", { class: "st-select" }, el("span", {}, "Take from"), pick(mixB, "Second theme"))),
      el("div", { class: "chip-row st-mix-parts", role: "group", "aria-label": "Parts from the second theme" },
        ...data.parts.map((p) => el("button", { type: "button", class: "chip-button" + (mixParts.includes(p.id) ? " on" : ""),
          "aria-pressed": String(mixParts.includes(p.id)),
          onclick: (e) => {
            mixParts = mixParts.includes(p.id) ? mixParts.filter((x) => x !== p.id) : mixParts.concat(p.id);
            e.currentTarget.classList.toggle("on"); e.currentTarget.setAttribute("aria-pressed", String(mixParts.includes(p.id)));
          } }, p.label))),
      el("div", { class: "st-actions" }, el("button", { type: "button", class: "btn", onclick: mixIt }, "Mix Them")),
      mixNote ? el("p", { class: "st-designed", role: "status" }, mixNote) : null);
  }

  // A theme's chimes (opt-in): pick a set and hear it.
  function soundRow() {
    const row = select("sound", "Chimes", data.sounds.map((x) => [x.id, x.label]));
    return el("div", { class: "st-sound" }, row,
      el("button", { type: "button", class: "btn btn-ghost btn-small", onclick: () => {
        if (!window.MIASound) return;
        MIASound.useSet(picks.sound || "classic"); MIASound.preview("quest");
      } }, "Hear It"));
  }

  // ------------------------------------------------------------ Your Look: theme, colours, layout, glass (DEC-0184)
  let lookNow = null;  // the look as the page has it applied (theme with its colour scheme), put back after a preview
  function schemeTokens(s) {  // the same tokens core/appearance.scheme_tokens sets, for the live preview only
    if (!s || !s.colours.length) return {};
    const [a, b, c] = s.colours;
    const out = { "--accent": a, "--rgb-accent": triplet(a), "--accent-soft": mix(a, "#ffffff", 0.6),
      "--accent-deep": mix(a, "#000000", 0.45), "--accent-2": b, "--rgb-accent-2": triplet(b), "--accent-3": c,
      "--rgb-accent-3": triplet(c) };
    [a, b, c].forEach((v, i) => { out["--chart-" + (i + 1)] = v; });
    return out;
  }
  function previewLook(theme, scheme) {
    const look = Object.assign({}, theme, { tokens: Object.assign({}, theme.tokens, schemeTokens(scheme)) });
    MIAShell.previewTheme(look);
  }
  const restoreLook = () => { if (lookNow) MIAShell.previewTheme(lookNow); };
  async function choose(key, value) {
    const done = await MIAShell.act({ kind: "setting.set", params: { key, value } });
    if (done) location.reload();  // the shell applies the new look from the engine, the one place it's decided
  }
  /** DEC-0312: each page's own look (the Garage in steel, the Homestead in walnut...), worn until a theme is picked,
   *  which then goes on every page. */
  function pagesTile() {
    const inUse = !!data.look.pages;
    return el("button", { type: "button", class: "lk-tile" + (inUse ? " on" : ""), "aria-pressed": String(inUse),
      "aria-label": "Each page's own look" + (inUse ? ", in use" : ""),
      title: "Every area of MIA wears its own look; pick a theme to put it on every page instead.",
      onclick: () => (inUse ? null : choose("display.theme", "pages")) },
      el("span", { class: "lk-mini lk-mini-pages" },
        ...["--rgb-accent", "--rgb-accent-2", "--rgb-accent-3"].map((k) => el("span", { class: "lk-mini-stripe", style: "background:rgba(var(" + k + "), 0.7)" }))),
      el("span", { class: "lk-name" }, "Each Page's Own"), inUse ? el("small", {}, "in use") : null);
  }
  function themeTile(t) {
    const tk = t.tokens || {}, c = t.choices;
    const field = tk["--theme-backdrop"] ? tk["--theme-backdrop"] + ", " + (tk["--bg"] || c.background) : (tk["--bg"] || c.background);
    const panel = "rgba(" + (tk["--rgb-panel"] || triplet(c.panel)) + ", 0.78)";
    const inUse = !data.look.pages && t.id === data.look.theme;  // DEC-0312: none is while each page wears its own
    return el("button", { type: "button", class: "lk-tile" + (inUse ? " on" : ""), "aria-pressed": String(inUse),
      "aria-label": t.name + (inUse ? ", in use" : ""), title: t.line || t.name,
      onpointerenter: () => previewLook(t, null), onpointerleave: restoreLook, onfocus: () => previewLook(t, null), onblur: restoreLook,
      onclick: () => (inUse ? null : choose("display.theme", t.id)) },
      el("span", { class: "lk-mini", style: "background:" + field + ";box-shadow: inset 0 0 0 1px rgba(" + (tk["--rgb-accent"] || triplet(c.accent)) + ", " + (tk["--frame-glow"] || 0) + ")" },
        el("span", { class: "lk-mini-panel", style: "background:" + panel + ";border-radius:" + (tk["--radius-sm"] || "6px") },
          el("span", { class: "lk-mini-bar", style: "background:" + c.accent }),
          el("span", { class: "lk-mini-line", style: "background:" + (tk["--text-dim"] || c.text) }),
          el("span", { class: "lk-mini-line short", style: "background:" + (tk["--text-faint"] || c.text) }))),
      el("span", { class: "lk-name" }, t.name), inUse ? el("small", {}, "in use") : null);
  }
  function schemeTile(s) {
    const current = data.themes.find((t) => t.id === data.look.theme) || base;
    const inUse = s.id === data.look.scheme;
    const dots = s.colours.length ? s.colours : [current.choices.accent];
    return el("button", { type: "button", class: "lk-scheme" + (inUse ? " on" : ""), "aria-pressed": String(inUse),
      disabled: s.problem ? true : null, title: s.problem || s.name,
      onpointerenter: () => previewLook(current, s), onpointerleave: restoreLook, onfocus: () => previewLook(current, s), onblur: restoreLook,
      onclick: () => (inUse || s.problem ? null : choose("display.scheme", s.id)) },
      el("span", { class: "lk-dots" }, ...dots.map((d) => el("i", { style: "background:" + d }))),
      el("span", {}, s.name));
  }
  function segment(label, key, options, value) {
    return el("div", { class: "lk-row" }, el("span", { class: "lk-row-label" }, label),
      el("div", { class: "ptabs", role: "radiogroup", "aria-label": label }, ...options.map((o) =>
        el("button", { type: "button", role: "radio", "aria-checked": String(o.id === value),
          onclick: () => (o.id === value ? null : choose(key, o.id)) }, o.name))));
  }
  function lookSection() {
    const L = data.look;
    return el("section", { class: "glass lk", "aria-label": "Your look" },
      el("h2", { class: "pw-label" }, "Your Look"),
      el("p", { class: "dim" }, "Four separate choices: changing one never changes the others. Point at a theme or colours to see it on this page."),
      el("h3", { class: "lk-head" }, "Theme"),
      el("div", { class: "lk-tiles" }, pagesTile(), ...data.themes.map(themeTile)),
      el("h3", { class: "lk-head" }, "Colours"),
      el("div", { class: "lk-schemes" }, ...L.schemes.map(schemeTile)),
      el("h3", { class: "lk-head" }, "Layout"),
      segment("Spacing", "display.density", L.density, L.layout.density),
      segment("Sidebar", "display.sidebar", L.sidebar, L.layout.sidebar),
      el("h3", { class: "lk-head" }, "Glass"),
      segment("Effects", "display.effects", L.effects_choices, L.effects),
      el("label", { class: "st-check" }, el("input", { type: "checkbox", checked: L.reduce_transparency || null,
        onchange: (e) => choose("display.reduce_transparency", e.target.checked) }), "Reduce transparency (solid panels everywhere)"),
      segment("Background", "display.ambient", L.ambient_choices || [], L.ambient || "off"),
      el("p", { class: "dim" }, "A slow drift of your colours' glow. It stays still on battery, with reduced motion or light glass, and while MIA eases off."),
      el("p", { class: "dim lk-more" }, "Make your own theme below."));
  }

  function paint() {
    const chips = data.themes.map((t) => el("button", { type: "button", class: "chip-button st-theme" + (t.id === base.id ? " on" : ""),
      "aria-pressed": String(t.id === base.id), onclick: () => start(t) },
      el("i", { class: "st-swatch", style: "background:" + t.choices.accent + ";box-shadow:0 0 10px " + t.choices.accent }),
      t.name, t.own ? el("small", {}, "yours") : null, t.id === data.current ? el("small", {}, "in use") : null));
    const name = designedName || (own ? base.name : "My " + base.name);
    const describe = el("section", { class: "glass st-describe", "aria-label": "Describe a theme" },
      el("h2", { class: "pw-label" }, "Describe One"),
      el("div", { class: "st-describe-row" },
        el("input", { id: "st-describe", type: "text", maxlength: "300", value: described,
          placeholder: "A rainy Tokyo night. Calm ocean glass. Loud 2000s rave.", "aria-label": "Describe a theme",
          onkeydown: (e) => { if (e.key === "Enter") designIt(); } }),
        el("button", { type: "button", class: "btn", onclick: designIt }, "Design It")),
      pictureRow(),
      designNote ? el("p", { class: "st-designed", role: "status" }, designNote) : null);
    $("panel").replaceChildren(
      lookSection(),
      describe,
      el("section", { class: "st-start", "aria-label": "Start from" }, el("h2", { class: "pw-label" }, "Start From"), el("div", { class: "chip-row" }, ...chips)),
      mixSection(),
      el("div", { class: "st-grid" },
        el("section", { class: "glass st-controls", "aria-label": "Tweak" },
          el("h2", { class: "pw-label" }, "Colours"),
          el("div", { class: "st-colours" }, colour("accent", "Accent"), colour("background", "Background"), colour("panel", "Panels"),
            colour("text", "Text"), colour("line", "Lines")),
          el("h2", { class: "pw-label" }, "Shape and Type"),
          slider("radius", "Corners", 0, 28, 1),
          select("font", "Font", data.fonts.map((f) => [f.id, f.label])),
          select("material", "Panels", data.materials.map((m) => [m, MATERIAL_NAMES[m] || m])),
          el("h2", { class: "pw-label" }, "The Room"),
          ...Object.keys(data.levels).map((k) => slider(k, LEVEL_NAMES[k] || k, data.levels[k][0], data.levels[k][1], 0.05)),
          palette(),
          el("h2", { class: "pw-label" }, "Sounds"),
          soundRow(),
          el("div", { id: "st-backdrop", class: "st-backdrop" }, ...backdropSection()),
          el("h2", { class: "pw-label" }, "Keep It"),
          el("label", { class: "st-select" }, el("span", {}, "Name"), el("input", { id: "st-name", type: "text", maxlength: "40", value: name })),
          el("div", { id: "st-issues", role: "status" }),
          el("div", { class: "st-actions" },
            el("button", { id: "st-use", type: "button", class: "btn", onclick: () => save(true) }, "Save and Use"),
            el("button", { id: "st-save", type: "button", class: "btn btn-ghost", onclick: () => save(false) }, own ? "Save" : "Save as Mine"),
            el("button", { type: "button", class: "btn btn-ghost", onclick: () => start(base) }, "Start Over"),
            own ? el("button", { type: "button", class: "btn btn-ghost st-delete", onclick: () => MIAShell.act({ kind: "theme.delete", params: { id: own } }) }, "Delete") : null),
          el("h2", { class: "pw-label" }, "Share It"),
          el("div", { class: "st-actions" },
            el("button", { type: "button", class: "btn btn-ghost", onclick: exportIt }, "Export"),
            el("label", { class: "btn btn-ghost st-import" }, "Import",
              el("input", { type: "file", accept: ".json,application/json", onchange: (e) => importIt(e.target) })))),
        el("section", { class: "st-preview", "aria-label": "Preview" },
          el("h2", { class: "pw-label" }, "Preview"),
          el("canvas", { id: "st-room", class: "st-room", "aria-hidden": "true" }),
          el("div", { class: "strip" },
            el("div", { class: "stat attention" }, el("span", {}, el("span", { class: "stat-label" }, "Needs You"), el("span", { class: "stat-value" }, "3"))),
            el("div", { class: "stat" }, el("span", {}, el("span", { class: "stat-label" }, "Coming Up"), el("span", { class: "stat-value" }, "5"))),
            el("div", { class: "stat ok" }, el("span", {}, el("span", { class: "stat-label" }, "Done Today"), el("span", { class: "stat-value" }, "2")))),
          el("div", { class: "glass st-sample" },
            el("h3", {}, "A card in this theme"),
            el("p", { class: "dim" }, "Text, lines and panels the way every screen will show them."),
            el("div", { class: "row" }, el("div", {}, el("div", { class: "row-title" }, "Change the oil"), el("div", { class: "row-sub" }, "Pickup truck")),
              el("span", { class: "chip chip-bad" }, "Overdue")),
            el("div", { class: "row" }, el("div", {}, el("div", { class: "row-title" }, "Water the beds"), el("div", { class: "row-sub" }, "Greenhouse")),
              el("span", { class: "chip chip-soon" }, "Soon")),
            el("div", { class: "row" }, el("div", {}, el("div", { class: "row-title" }, "Morning workout"), el("div", { class: "row-sub" }, "Workout")),
              el("span", { class: "chip chip-ok" }, "Done")),
            el("div", { class: "st-actions" }, el("span", { class: "btn" }, "A Button"), el("span", { class: "btn btn-ghost" }, "Another")),
            el("p", { class: "st-note" }, "Amber, red, green and the reward orange keep their meanings in every theme.")))));
    preview();
  }

  MIAShell.start(async () => {
    [data, art] = await Promise.all([MIA.themes(), MIA.art().catch(() => null)]);
    lookNow = MIAShell.theme();  // the look applied now (its colour scheme included), put back after each preview
    if (art && art.jobs.some((j) => j.status === "painting")) artTimer = setTimeout(refreshArt, 3000);
    const wanted = (savedName && data.themes.find((t) => t.name === savedName)) || data.themes.find((t) => t.id === data.current) || data.themes[0];
    savedName = "";
    start(wanted);
  }, { refreshOnChange: false });  // a change elsewhere in MIA mustn't throw away what you're tweaking
})();
