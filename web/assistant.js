/*
 * assistant.js — MIA Assistant (DEC-0018, claude; the canvas's Talk, DEC-0113:
 * her orb and state in the header, What I used under each answer). Typed
 * turns go through MIA.talk; spoken ones are recorded with the shell's
 * recorder (the mono 16-bit WAV MIA's voice path expects) and sent with
 * MIA.voice. Her spoken reply plays when her computer has a voice.
 * Every answer of hers has Copy; Summary and Export take the whole
 * conversation out of the chat (core/conversation_export.py). Only the
 * conversation scrolls (web/concept.css), so the text box stays in view.
 *
 * As ChatGPT's chat (Zac, 2026-12-08): the chat list beside the conversation
 * (New Chat, search, projects, then the chats under their date headings, all
 * worked out in core/web_conversations.py); a chat opens in place and Talk
 * continues it; each chat's menu renames it, moves it into a project or out,
 * or deletes it; a project's page shows its instructions (said to her in each
 * of its chats) and its chats, and starts a new chat inside it. Every change
 * is an action (MIAShell.act), so each is undoable.
 * A project's files (core/project_files.py): Add Files sends each to
 * POST /api/talk/projects/{id}/files (MIA.projectFile), where its text is read
 * and kept for her to use in the project's chats; Remove is the action
 * chat_project.remove_file.
 */
(function () {
  "use strict";
  const { el, say } = MIAShell;
  const $ = (id) => document.getElementById(id);
  const params = new URLSearchParams(location.search);
  const SUGGESTIONS = ["What should I focus on today?", "What's due this week?", "How are my finances?", "What did I get done?"];
  // What's open: a chat (its id once it has one, its title, its project) or a project's page.
  const state = { chat: "", title: "", project: "", projectName: "", view: "chat", projects: [], searching: "" };

  // Scrolls the conversation, never the page, to its newest: the end of it, or the top of `from` (her answer) when
  // what follows from there is taller than the window, so a long answer is read from its first line.
  function follow(from) {
    const log = $("log");
    const end = log.scrollHeight - log.clientHeight;
    const top = from ? log.scrollTop + from.getBoundingClientRect().top - log.getBoundingClientRect().top - 14 : end;
    log.scrollTo({ top: Math.min(end, top), behavior: "auto" });
  }

  function bubble(who, text) {
    const b = el("div", { class: "chat-bubble " + who }, who === "mia" ? el("span", { class: "chat-who", "aria-hidden": "true" }, el("span", { class: "brand-reactor" })) : null,
      el("p", {}, text));
    $("log").append(b);
    follow();
    return b.querySelector("p");
  }

  // Under each answer of hers: Copy (the whole message, as she wrote it) and, for an answer to something asked,
  // 👍/👎 (the Fix-It Log, DEC-0049).
  function tools(reply, asked) {
    const row = el("div", { class: "chat-tools" }, MIAShell.copyButton(() => reply.textContent));
    if (asked != null) row.append(MIAShell.notRight(asked, reply.textContent));
    reply.parentElement.append(row);
  }
  const past = (m) => {
    const mine = m.role === "user";
    const b = el("div", { class: "chat-bubble " + (mine ? "me" : "mia"), title: when(m.at) },
      mine ? null : el("span", { class: "chat-who", "aria-hidden": "true" }, el("span", { class: "brand-reactor" })),
      el("p", {}, m.content));
    if (!mine) b.append(el("div", { class: "chat-tools" }, MIAShell.copyButton(m.content)));
    return b;
  };

  // Her orb and its label in the header follow the turn (DEC-0113: one orb, one set of states).
  function orb(state, label) {
    const o = $("chat-orb");
    if (o) o.dataset.state = state;
    if ($("chat-state")) $("chat-state").textContent = label;
  }

  // What I Used (DEC-0029): the memories this answer was given, shown under it; a page she opened, as a link.
  function usedLine(turn) {
    const used = turn.used || [];
    if (!used.length && !turn.open) return null;
    const line = el("details", { class: "used" },
      el("summary", {}, used.length ? "What I used: " + used.length + (used.length === 1 ? " memory" : " memories") : "Opened"));
    used.forEach((m) => line.append(el("div", {}, el("b", {}, m.category ? m.category + ": " : ""), m.text)));
    if (turn.open) line.append(el("a", { href: turn.open }, "Open it"));
    return line;
  }

  // Her reply and what goes under it: a job's checklist (core/job_steps.py), What I used, Copy and 👍/👎.
  function answered(reply, turn, asked) {
    reply.textContent = turn.reply_text || "Done.";
    const steps = MIAShell.stepList ? MIAShell.stepList(turn.steps) : null;
    if (steps) reply.after(steps);
    const used = usedLine(turn);
    if (used) reply.after(used);
    tools(reply, asked);
  }

  // Edit and Regenerate, as ChatGPT's chats have them (core/chat_redo.py): on the latest exchange only, and only
  // when the engine says it changed nothing (`can_redo`): asked again, a change would happen twice.
  function clearRedo() { document.querySelectorAll("#log .redo").forEach((b) => b.remove()); }
  function redoControls(mine, reply, turn) {
    clearRedo();
    if (!turn.can_redo || !mine) return;
    const row = reply.parentElement.querySelector(".chat-tools");
    if (row) row.append(el("button", { type: "button", class: "btn btn-ghost btn-small redo", title: "Ask her again",
      onclick: () => again(mine, reply.parentElement, "") }, "↻ Regenerate"));
    mine.append(el("div", { class: "chat-tools redo" }, el("button", { type: "button", class: "btn btn-ghost btn-small",
      title: "Change what you said, and she answers that instead", onclick: () => editMine(mine, reply.parentElement) }, "✎ Edit")));
  }
  function editMine(mine, hers) {
    clearRedo();
    const said = mine.querySelector("p");
    const box = el("textarea", { class: "chat-edit", rows: "3", "aria-label": "Your message" });
    box.value = said.textContent;
    const done = (text) => { row.remove(); box.remove(); said.hidden = false; if (text) { said.textContent = text; again(mine, hers, text); } };
    const row = el("div", { class: "chat-tools" },
      el("button", { type: "button", class: "btn btn-small", onclick: () => done(box.value.trim()) }, "Send"),
      el("button", { type: "button", class: "btn btn-ghost btn-small", onclick: () => done("") }, "Cancel"));
    box.addEventListener("keydown", (e) => {
      if (e.key === "Enter" && !e.shiftKey) { e.preventDefault(); done(box.value.trim()); }
      if (e.key === "Escape") done("");
    });
    said.hidden = true;
    said.after(box, row);
    box.focus();
  }
  // Her answer (and anything after it) taken off, and the turn run again on what he said or his edit.
  async function again(mine, hers, text) {
    clearRedo();
    MIAShell.stopSpeaking();
    let next = hers;
    while (next) { const after = next.nextElementSibling; next.remove(); next = after; }
    const reply = bubble("mia thinking", "…");
    orb("thinking", "Thinking");
    try {
      const turn = await MIA.redo(text);
      answered(reply, turn, text || mine.querySelector("p").textContent);
      redoControls(mine, reply, turn);
      MIAShell.refresh();
      orb("idle", "Ready");
      loadList();
    } catch (e) {
      reply.textContent = e.message;
      orb("idle", "Ready");
    }
    reply.parentElement.classList.remove("thinking");
  }

  async function send(text) {
    text = (text || "").trim();
    if (!text) return;
    showChat();
    MIAShell.stopSpeaking();  // a new turn: she stops what she was saying (brainstorm 1.1)
    $("chips").hidden = true;
    clearRedo();
    const mine = bubble("me", text).parentElement;
    const reply = bubble("mia thinking", "…");
    orb("thinking", "Thinking");
    try {
      const turn = await MIA.talk(text);
      answered(reply, turn, text);
      redoControls(mine, reply, turn);
      if (turn.comparable) MIAShell.twoWays(turn.reply_text, reply.parentElement, reply.parentElement.parentElement);  // DEC-0138
      MIAShell.refresh();
      orb("idle", "Ready");
      loadList();  // a new chat shows in the list, named from what was said
    } catch (e) {
      reply.textContent = e.message;
      orb("offline", "Can't Reach MIA");
    }
    reply.parentElement.classList.remove("thinking");
    follow(reply.parentElement);
  }

  // ------------------------------------------------------------ voice (the shared recorder, web/shell.js)
  // Stopped from the frame's microphone indicator (REQ-DSK-025): nothing sent, the mic and orb back to ready.
  const recorder = MIAShell.voiceRecorder(() => { $("mic").classList.remove("listening"); orb("idle", "Ready"); note(""); });
  async function toggleMic() {
    if (!recorder.recording) {
      try { await recorder.start(); } catch (e) { note(e.message); return; }
      $("mic").classList.add("listening");
      orb("listening", "Listening");
      note("Listening… tap the mic again when you're done.");
      return;
    }
    $("mic").classList.remove("listening");
    note("");
    showChat();
    $("chips").hidden = true;
    clearRedo();
    const reply = bubble("mia thinking", "…");
    orb("thinking", "Thinking");
    const epoch = MIAShell.currentVoice();  // cut in again before she answers, and this answer isn't spoken
    try {
      const turn = await MIA.voice(await recorder.stop(), { split: true });  // her first words sooner (1.1(c))
      const mine = turn.transcript ? el("div", { class: "chat-bubble me" }, el("p", {}, turn.transcript)) : null;
      if (mine) reply.parentElement.before(mine);
      answered(reply, turn, turn.transcript || "");
      redoControls(mine, reply, turn);
      orb("idle", "Ready");
      // her voice, with the orb speaking while it plays; through the shell's one voice, so the mic, a new turn or
      // Escape cuts her off (brainstorm 1.1)
      MIAShell.playReply(turn, { onPlay: () => orb("speaking", "Speaking"), onEnd: () => orb("idle", "Ready") }, epoch);
      MIAShell.refresh();
      loadList();
    } catch (e) { reply.textContent = e.message; orb("offline", "Can't Reach MIA"); }
    reply.parentElement.classList.remove("thinking");
    follow(reply.parentElement);
  }
  function note(text) { $("note").textContent = text; $("note").hidden = !text; }
  function when(iso) { return iso ? new Date(iso).toLocaleString(undefined, { month: "short", day: "numeric", hour: "numeric", minute: "2-digit" }) : ""; }

  // ------------------------------------------------------------ the chat list (core/web_conversations.history)
  // New Chat, search, projects, then the chats under their date headings. Outside a search, a chat kept in a project
  // shows under its project (its page), as ChatGPT's do; a search finds every chat, each with its project named.
  let listing = 0;
  async function loadList() {
    const mine = ++listing;
    let page;
    try { page = await MIA.conversations(state.searching); } catch (e) { say(e.message); return; }
    if (mine !== listing) return;  // a newer search came first
    state.projects = page.projects || [];
    const current = (page.conversations || []).find((c) => c.current);
    if (current && state.view === "chat" && (!state.chat || state.chat === current.id)) {
      setChat(current.id, current.title, current.project_id, current.project);
    }
    drawProjects();
    drawChats(page);
    if (state.view === "project") drawProject();
  }

  function drawProjects() {
    const box = $("project-list");
    box.replaceChildren(...state.projects.map((p) => el("button", {
      type: "button", class: "chat-project-row" + (state.view === "project" && state.project === p.id ? " on" : ""),
      onclick: () => openProject(p.id) },
      el("span", { class: "chat-project-icon", "aria-hidden": "true" }, "▸"),
      el("span", { class: "chat-row-title" }, p.name),
      el("span", { class: "dim chat-row-count" }, String(p.count)))));
    if (!state.projects.length) box.append(el("p", { class: "dim chat-list-empty" }, "Keep chats together in a project, with instructions for me in each."));
  }

  function chatRow(c, showProject) {
    const row = el("div", { class: "chat-row" + (c.id === state.chat ? " on" : "") },
      el("button", { type: "button", class: "chat-row-open", onclick: () => openChat(c.id), title: c.first || c.title },
        el("span", { class: "chat-row-title" }, c.title),
        showProject && c.project ? el("span", { class: "dim chat-row-project" }, c.project) : null),
      el("button", { type: "button", class: "chat-row-menu", "aria-haspopup": "menu", "aria-label": "Rename, move or delete “" + c.title + "”",
        onclick: (e) => { e.stopPropagation(); chatMenu(e.currentTarget, c); } }, "⋯"));
    return row;
  }

  function drawChats(page) {
    const box = $("chat-groups");
    const all = page.conversations || [];
    const shown = state.searching ? all : all.filter((c) => !c.project_id);
    if (!shown.length) {
      box.replaceChildren(el("p", { class: "dim chat-list-empty" }, state.searching ? "No chats match “" + state.searching + "”."
        : all.length ? "Every chat is in a project." : "Your chats show here once you've talked."));
      return;
    }
    const groups = [];
    shown.forEach((c) => {
      const label = state.searching ? "Found " + shown.length : (c.group || "Earlier");
      let g = groups.find((x) => x.label === label);
      if (!g) groups.push(g = { label, rows: [] });
      g.rows.push(c);
    });
    box.replaceChildren(...groups.map((g) => el("section", { class: "chat-group", "aria-label": g.label },
      el("p", { class: "pw-label chat-group-label" }, g.label),
      ...g.rows.map((c) => chatRow(c, Boolean(state.searching))))));
  }

  // One chat's menu: Rename, Move to a project (or out), Delete. Closed by Escape or a click elsewhere.
  function chatMenu(anchor, c) {
    closeMenu();
    const item = (label, run, danger) => el("button", { type: "button", role: "menuitem", class: "chat-menu-item" + (danger ? " danger" : ""),
      onclick: () => { closeMenu(); run(); } }, label);
    const menu = el("div", { class: "glass chat-menu", role: "menu", id: "chat-menu" },
      item("Rename", () => renameChat(c)),
      item(c.project_id ? "Move to Another Project" : "Move to a Project", () => moveChat(c)),
      c.project_id ? item("Take Out of “" + c.project + "”", () => moveTo(c, "none")) : null,
      item("Delete", () => deleteChat(c), true));
    document.body.append(menu);
    const r = anchor.getBoundingClientRect();
    menu.style.top = Math.min(window.innerHeight - menu.offsetHeight - 8, r.bottom + 4) + "px";
    menu.style.left = Math.max(8, Math.min(window.innerWidth - menu.offsetWidth - 8, r.right - menu.offsetWidth)) + "px";
    menu.querySelector("button").focus();
  }
  function closeMenu() { const m = $("chat-menu"); if (m) m.remove(); }
  document.addEventListener("click", (e) => { if (!e.target.closest || !e.target.closest("#chat-menu")) closeMenu(); });
  document.addEventListener("keydown", (e) => { if (e.key === "Escape") closeMenu(); });

  async function renameChat(c) {
    const v = await MIAShell.form("Rename Chat", [{ name: "title", label: "Name", required: true }], { title: c.title });
    if (!v || !v.title.trim() || v.title.trim() === c.title) return;
    if (await MIAShell.act({ kind: "conversation.rename", params: { conversation_id: c.id, title: v.title } }, { quick: true })) {
      if (c.id === state.chat) setChat(c.id, v.title.trim(), state.project, state.projectName);
      loadList();
    }
  }
  async function moveChat(c) {
    const choices = [{ id: "none", name: "No project" }].concat(state.projects.filter((p) => p.id !== c.project_id).map((p) => ({ id: p.id, name: p.name })),
      [{ id: "new", name: "+ New project…" }]);
    const v = await MIAShell.form("Move “" + c.title + "”", [{ name: "project", label: "Project", type: "pick", options: ["choices"], required: true }],
      { project: choices.length > 2 ? choices[1].id : "new" }, { choices });
    if (!v) return;
    if (v.project === "new") {
      const p = await newProject(c.id);
      if (p) loadList();
      return;
    }
    moveTo(c, v.project);
  }
  async function moveTo(c, projectId) {
    if (await MIAShell.act({ kind: "conversation.move", params: { conversation_id: c.id, project_id: projectId } }, { quick: true })) {
      if (c.id === state.chat) {
        const p = state.projects.find((x) => x.id === projectId);
        setChat(c.id, c.title, p ? p.id : "", p ? p.name : "");
      }
      loadList();
    }
  }
  async function deleteChat(c) {
    if (!await MIAShell.act({ kind: "conversation.delete", params: { conversation_id: c.id } })) return;
    if (c.id === state.chat) startNew(state.project);
    loadList();
  }

  // ------------------------------------------------------------ projects
  async function newProject(conversationId) {
    const v = await MIAShell.form("New Project", [
      { name: "name", label: "Name", required: true },
      { name: "instructions", label: "Instructions for MIA in this project's chats", type: "textarea" }], {});
    if (!v || !v.name.trim()) return null;
    const params = { name: v.name, instructions: v.instructions || "" };
    if (conversationId) params.conversation_id = conversationId;
    const done = await MIAShell.act({ kind: "chat_project.create", params }, { quick: true });
    return done ? v.name.trim() : null;
  }
  $("new-project").addEventListener("click", async () => {
    const name = await newProject("");
    if (!name) return;
    await loadList();
    const made = state.projects.find((p) => p.name.toLowerCase() === name.toLowerCase());
    if (made) openProject(made.id);
  });

  function openProject(id) {
    state.view = "project";
    state.project = id;
    closeListOnPhone();
    put({ p: id });
    drawProjects();
    drawProject();
  }

  // A project's page: its name, its instructions (what she's told in each of its chats), New Chat in it, its chats.
  async function drawProject() {
    const p = state.projects.find((x) => x.id === state.project);
    const view = $("project-view");
    if (!p) { showChat(); return; }
    $("chat-title").textContent = p.name;
    $("chat-crumb").hidden = true;
    $("chat-menu-btn").hidden = true;
    for (const id of ["log", "chips", "panel", "summary-btn", "export-btn"]) $(id).hidden = true;
    view.hidden = false;
    let page;
    try { page = await MIA.conversations("", p.id); } catch (e) { say(e.message); return; }
    if (state.view !== "project" || state.project !== p.id) return;
    view.replaceChildren(
      el("div", { class: "glass chat-project-card" },
        el("p", { class: "pw-label" }, "Instructions"),
        el("p", { class: p.instructions ? "chat-project-instructions" : "dim chat-project-instructions" },
          p.instructions || "None yet. Instructions here are given to me in every chat in this project."),
        el("div", { class: "row-buttons" },
          el("button", { type: "button", class: "btn btn-small", onclick: () => startNew(p.id) }, "+ New Chat in " + p.name),
          el("button", { type: "button", class: "btn btn-ghost btn-small", onclick: () => editProject(p) }, "Edit"),
          el("button", { type: "button", class: "btn btn-quiet btn-small", onclick: () => deleteProject(p) }, "Delete Project"))),
      filesCard(p),
      el("p", { class: "pw-label" }, "Chats in this project" + (page.total ? " · " + page.total : "")),
      ...(page.conversations.length ? page.conversations.map((c) => el("div", { class: "chat-project-chat" },
        el("button", { type: "button", class: "chat-past", onclick: () => openChat(c.id) },
          el("span", { class: "chat-past-title" }, c.title),
          el("span", { class: "dim chat-past-meta" }, when(c.when) + " · " + c.count + " messages" + (c.first ? " · " + c.first : ""))),
        el("button", { type: "button", class: "chat-row-menu", "aria-label": "Rename, move or delete “" + c.title + "”",
          onclick: (e) => { e.stopPropagation(); chatMenu(e.currentTarget, c); } }, "⋯")))
        : [el("p", { class: "dim" }, "No chats here yet. Start one above, or move one in from its ⋯ menu.")]));
  }
  // The project's files: what's in each (its name, size), Add Files, and Remove on each.
  const FILE_KINDS = ".pdf,.txt,.md,.markdown,.csv,.html,.htm,.eml";
  function fileSize(bytes) {
    if (!bytes) return "";
    if (bytes < 1024) return bytes + " bytes";
    if (bytes < 1024 * 1024) return Math.round(bytes / 1024) + " KB";
    return (bytes / (1024 * 1024)).toFixed(1) + " MB";
  }
  function filesCard(p) {
    const files = p.files || [];
    const picker = el("input", { type: "file", multiple: true, accept: FILE_KINDS, hidden: true,
      onchange: () => { addFiles(p, Array.from(picker.files || [])); picker.value = ""; } });
    return el("div", { class: "glass chat-project-card" },
      el("p", { class: "pw-label" }, "Files" + (files.length ? " · " + files.length : "")),
      files.length ? el("ul", { class: "chat-project-files" }, ...files.map((f) => el("li", { class: "chat-project-file" },
        el("span", { class: "chat-project-file-name" }, f.name),
        el("span", { class: "dim" }, fileSize(f.size)),
        el("button", { type: "button", class: "btn btn-quiet btn-small", "aria-label": "Remove “" + f.name + "”",
          onclick: () => removeFile(f) }, "Remove"))))
        : el("p", { class: "dim" }, "None yet. Files here (PDF, text, Markdown, CSV, web pages, emails) are read, and I use what's in them in every chat in this project."),
      el("div", { class: "row-buttons" },
        el("button", { type: "button", class: "btn btn-ghost btn-small", onclick: () => picker.click() }, "+ Add Files"),
        picker));
  }
  async function addFiles(p, files) {
    let added = 0;
    for (const f of files) {
      say("Reading " + f.name + "…");
      try { await MIA.projectFile(p.id, f); added += 1; } catch (e) { say(f.name + ": " + e.message); }
    }
    if (added) { say(added === 1 ? "Added." : "Added " + added + " files."); await loadList(); }
  }
  async function removeFile(f) {
    if (await MIAShell.act({ kind: "chat_project.remove_file", params: { file_id: f.id } }, { quick: true })) loadList();
  }

  async function editProject(p) {
    const v = await MIAShell.form("Edit Project", [
      { name: "name", label: "Name", required: true },
      { name: "instructions", label: "Instructions for MIA in this project's chats", type: "textarea" }],
      { name: p.name, instructions: p.instructions });
    if (!v) return;
    if (await MIAShell.act({ kind: "chat_project.update", params: { project_id: p.id, name: v.name, instructions: v.instructions || "" } }, { quick: true })) loadList();
  }
  async function deleteProject(p) {
    if (!await MIAShell.act({ kind: "chat_project.delete", params: { project_id: p.id } })) return;
    state.project = "";
    startNew("");
    loadList();
  }

  // ------------------------------------------------------------ opening a chat, a new chat
  function setChat(id, title, projectId, projectName) {
    state.chat = id || "";
    state.title = title || "New chat";
    state.project = projectId || "";
    state.projectName = projectName || "";
    $("chat-title").textContent = state.title;
    document.title = state.title + " · MIA";
    const crumb = $("chat-crumb");
    crumb.hidden = !state.project;
    crumb.textContent = state.projectName ? state.projectName + " ›" : "";
    $("chat-menu-btn").hidden = !state.chat;
    if (state.chat) put({ c: state.chat });
  }
  function showChat() {
    if (state.view === "chat") return;
    state.view = "chat";
    $("project-view").hidden = true;
    for (const id of ["log", "summary-btn", "export-btn"]) $(id).hidden = false;
    setChat(state.chat, state.title, state.project, state.projectName);
    drawProjects();
  }
  async function openChat(id) {
    closeListOnPhone();
    let c;
    try {
      c = await MIA.conversation(id);
      await MIA.continueChat(id);  // the next turn, here or on the phone, continues it
    } catch (e) { say(e.message); return; }
    state.view = "project";  // so showChat redraws the chat view
    state.chat = id;
    showChat();
    setChat(c.id, c.title, c.project_id, c.project);
    $("panel").hidden = true;
    $("chips").hidden = true;
    $("log").replaceChildren(...c.messages.map(past));
    follow();  // the conversation scrolls to its newest, never the page (master, 2026-12-30)
    loadList();
    $("input").focus();
  }
  async function startNew(projectId) {
    try { await MIA.newChat(projectId || ""); } catch (e) { say(e.message); return; }
    const p = state.projects.find((x) => x.id === projectId);
    state.view = "project";
    state.chat = "";
    showChat();
    setChat("", "New chat", p ? p.id : "", p ? p.name : "");
    put({});
    $("log").replaceChildren();
    $("panel").hidden = true;
    $("chips").hidden = false;
    bubble("mia", p ? "New chat in " + p.name + ". What's on your mind?" : "New chat. What's on your mind?");
    loadList();
    closeListOnPhone();
    $("input").focus();
  }
  $("new-chat").addEventListener("click", () => startNew(""));
  $("chat-crumb").addEventListener("click", (e) => { e.preventDefault(); if (state.project) openProject(state.project); });
  $("chat-menu-btn").addEventListener("click", (e) => {
    e.stopPropagation();
    chatMenu(e.currentTarget, { id: state.chat, title: state.title, project_id: state.project, project: state.projectName });
  });

  // The page's address names what's open (?c= a chat, ?p= a project), so a reload or a link comes back to it.
  function put(q) {
    const u = new URL(location.href);
    u.search = new URLSearchParams(q).toString();
    history.replaceState(null, "", u.pathname + u.search);
  }

  // Search: as he types, a moment after the last key.
  let searchTimer = null;
  $("chat-search").addEventListener("input", () => {
    clearTimeout(searchTimer);
    searchTimer = setTimeout(() => { state.searching = $("chat-search").value.trim(); loadList(); }, 250);
  });

  // On a narrow screen the list is a drawer: ☰ opens it, ✕ or choosing something closes it.
  const narrow = () => window.matchMedia("(max-width: 900px)").matches;
  function closeListOnPhone() { if (narrow()) $("chat-list").classList.remove("open"); }
  $("list-open").addEventListener("click", () => $("chat-list").classList.toggle("open"));
  $("list-close").addEventListener("click", () => $("chat-list").classList.remove("open"));

  // ------------------------------------------------------------ summary and export (core/conversation_export.py)
  // Either one is of the conversation Talk is in (id "current"). The summary is the model's reading of the whole
  // conversation, with a first line counted in code; the export is the record itself, as Markdown or JSON, to copy
  // or to save in Files (conversation.export).
  function panel(title, ...body) {
    const box = $("panel");
    box.hidden = false;
    box.replaceChildren(el("div", { class: "chat-history-head" }, el("p", { class: "pw-label" }, title),
      el("button", { type: "button", class: "btn btn-quiet btn-small", onclick: () => { box.hidden = true; } }, "Close")), ...body);
  }
  async function showSummary(id, title) {
    const text = el("p", { class: "chat-summary dim" }, "Reading the whole conversation…");
    panel("Summary" + (title ? " · " + title : ""), text);
    orb("thinking", "Summarizing");
    try {
      const s = await MIA.summarize(id || "current");
      text.textContent = s.text;
      text.classList.remove("dim");
      if (s.count) text.after(el("div", { class: "row-buttons" }, MIAShell.copyButton(s.text, "Copy Summary", "btn btn-small")),
        s.by === "model" ? el("p", { class: "dim" }, "My reading of the whole conversation. The export is the exact record.") : null);
    } catch (e) { text.textContent = e.message; }
    orb("idle", "Ready");
  }
  async function showExport(id, title, form) {
    form = form === "json" ? "json" : "markdown";
    let made = null;
    const text = el("textarea", { class: "chat-export-text", readonly: true, rows: "9", "aria-label": "The conversation, exported" });
    const told = el("p", { class: "dim", role: "status" });
    const pick = (f, label) => el("button", { type: "button", class: "btn btn-small" + (f === form ? "" : " btn-ghost"),
      "aria-pressed": String(f === form), onclick: () => showExport(id, title, f) }, label);
    const save = el("button", { type: "button", class: "btn btn-small", onclick: async () => {
      if (!made) return;
      const done = await MIAShell.act({ kind: "conversation.export", params: { conversation_id: made.id, form } }, { quick: true });
      if (done) told.replaceChildren((done.result || "Saved") + ". ", el("a", { href: "files.html#Conversations" }, "Open Files"));
    } }, "Save to Files");
    panel("Export" + (title ? " · " + title : ""), el("div", { class: "row-buttons" }, pick("markdown", "Markdown"), pick("json", "JSON")),
      text, el("div", { class: "row-buttons" }, MIAShell.copyButton(() => text.value, "Copy", "btn btn-small"), save), told);
    try {
      made = await MIA.exportConversation(id || "current", form);
      text.value = made.text;
      told.textContent = made.count ? made.count + (made.count === 1 ? " message" : " messages") + ", in order, each with who said it and when."
        : "Nothing has been said in this conversation yet.";
      if (!made.count) made = null;
    } catch (e) { told.textContent = e.message; }
  }
  $("summary-btn").addEventListener("click", () => showSummary("current", ""));
  $("export-btn").addEventListener("click", () => showExport("current", ""));

  // ------------------------------------------------------------ start
  $("form").addEventListener("submit", (e) => { e.preventDefault(); const t = $("input").value; $("input").value = ""; send(t); });
  if (window.MIAIcons) MIAIcons.badge($("mic"), "mic"); else $("mic").textContent = "🎙";  // the line icon (DEC-0023)
  $("mic").addEventListener("click", toggleMic);
  $("chips").replaceChildren(...SUGGESTIONS.map((s) => el("button", { type: "button", class: "chip-button", onclick: () => send(s) }, s)));

  MIAShell.start(async () => {
    if ($("log").children.length) { loadList(); return; }
    const chat = params.get("c"), project = params.get("p");
    const ask = params.get("ask");  // sent at once from MIA's own pages; a link from elsewhere only fills the box
    if (chat) {
      openChat(chat);
    } else if (project) {
      await loadList();
      openProject(project);
    } else {
      // The chat Talk is in now (one MIA everywhere, DEC-0029: what's typed here continues it) opens with its
      // messages; with none, her greeting.
      await loadList();
      if (state.chat) await openChat(state.chat);
      else bubble("mia", "Hi. What can I help with? Ask me anything, or tell me what you did.");
      if (ask && MIAShell.askedHere(ask)) send(ask); else if (ask) { $("input").value = ask; $("input").focus(); }
      if (params.get("draft")) { $("input").value = params.get("draft"); $("input").focus(); }
      if (params.get("voice")) toggleMic();  // ?voice=1: start listening (startListening() no longer exists)
      if (!state.chat) history.replaceState(null, "", location.pathname);
    }
  }, { refreshOnChange: false, talk: false });
  // A chat's name from her model arrives a few seconds after her reply (core/chat_titles.py): the list (and the
  // open chat's title) are re-read when MIA's data changes, at most once a second.
  let relist = 0;
  MIA.onChange(() => { clearTimeout(relist); relist = setTimeout(loadList, 1000); });
})();
