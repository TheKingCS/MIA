/*
 * mia.js — the engine client every MIA surface shares (Phase 2, DEC-0012).
 *
 * The ONLY place the web front end talks to MIA's engine. Screens call
 * these functions and render what comes back; they never compute facts,
 * totals or permissions themselves (DEC-0004, DEC-0013).
 *
 *   MIA.state()                 -> Life State v2 (docs/schema/life_state.schema.json)
 *   MIA.propose(kind, params)   -> a proposal (docs/schema/action.schema.json)
 *   MIA.approve(id) / reject(id) / undo(id)
 *   MIA.onChange(callback)      -> calls back whenever MIA's data changes
 *   MIA.talk(text)              -> one Assistant turn: {replies, reply_text, draft, ...}
 *   MIA.redo(text)              -> the latest exchange again (Edit/Regenerate), when its turn said can_redo
 *   MIA.voice(wavBlob)          -> the same, spoken (mono 16-bit WAV): {transcript, reply_text, audio_wav_base64}
 *   MIA.shell()                 -> the sidebar: the person's apps, level and XP (core/web_surfaces.py)
 *   MIA.dashboard()             -> the Dashboard: greeting, Today's Focus, glance cards
 *   MIA.apps()                  -> every app, grouped, with what MIA can do in each
 *   MIA.journal() / workshop() / expeditions() / music() / files(folder)
 *                               -> those screens (core/web_more.py); a song plays from
 *                                  /api/music/track/<id>/audio, a file opens from /api/files/file?path=
 *   MIA.calendar(month)         -> everything with a date: Past Due, Today, Due Soon, a month (core/calendar_view.py)
 *   MIA.glasses() / glassesPanel(app, item) -> the glasses' app cards and a quick action's panel
 *   MIA.money(strategy)         -> the Money screen: bills, income, expenses, debts, budgets, trends
 *   MIA.kitchen() / MIA.workout() / MIA.realEstate() -> those screens (core/web_screens.py)
 *   MIA.missions() / MIA.skills() / MIA.character() -> those screens (core/web_progress.py)
 *   MIA.profile() / MIA.settings() -> the gear's screens (core/web_account.py)
 *   MIA.equipment(scope)        -> Garage / Property / Greenhouse / Maintenance
 *   MIA.asset(id)               -> one asset's page (tasks, stats, missions, documents, costs, history)
 *   MIA.download(path) / MIA.upload(path, file) -> files (an asset's documents)
 *   MIA.demo                    -> true when showing the placeholder example
 *
 * Sign-in: the desktop opens this page with #token=... (its own session);
 * on the phone, MIA.signIn(email, password). The token is kept for this
 * tab only. With ?demo (always, on the public GitHub Pages preview), it
 * reads the published placeholder example instead, and actions are
 * disabled.
 * No dependencies, no network beyond MIA itself (offline-first).
 */
(function () {
  "use strict";

  const params = new URLSearchParams(location.search);
  // The public preview on GitHub Pages has no MIA behind it: placeholder data only.
  const demo = params.has("demo") || location.hostname.endsWith(".github.io");
  const fromHash = new URLSearchParams(location.hash.slice(1)).get("token");
  if (fromHash) {
    try { sessionStorage.setItem("mia.token", fromHash); } catch (e) { /* private mode */ }
    history.replaceState(null, "", location.pathname + location.search);
  }
  // Shown inside MIA's desktop window (it passes ?desktop=1 once; kept for the pages after): apps that live only in
  // the PC app open there (a /desktop-open/<id> link the window catches, modules/web_home).
  let desktop = params.get("desktop") === "1";
  try {
    if (desktop) sessionStorage.setItem("mia.desktop", "1");
    else desktop = sessionStorage.getItem("mia.desktop") === "1";
  } catch (e) { /* no storage: only the first page knows */ }
  // The person's look, passed by the desktop (text size, high contrast).
  if (params.get("scale")) document.documentElement.style.setProperty("--scale", params.get("scale"));
  if (params.get("contrast") === "high") document.documentElement.dataset.contrast = "high";

  let token = fromHash;
  if (!token) {
    try { token = sessionStorage.getItem("mia.token"); } catch (e) { token = null; }
  }

  const DEMO_THREAD = [  // placeholder words for the demo's conversation log
    { role: "user", content: "Hey MIA, what's on today?" },
    { role: "assistant", content: "This is the demo, so here's a placeholder: two things on the calendar and one mission step." },
    { role: "user", content: "Remind me about the step at lunch." },
    { role: "assistant", content: "Placeholder answer: with MIA running, the whole conversation you've had shows here, and it's the same one on your phone and computer." },
  ];
  const DEMO_BOOT = { done: false, phase: "awakening", beats: [  // the shape of /api/first-boot
    { look: "swarm", say: "A new connection is forming…", seconds: 7, phase: "awakening" },
    { look: "flare", say: "", seconds: 5, phase: "awakening" },
    { look: "core", say: "", seconds: 6, phase: "connecting" },
    { look: "voice", say: "Hello.", seconds: 4, speak: true, phase: "introduction" },
    { look: "voice", say: "I'm MIA, your Multifunctional Intelligent Assistant.", seconds: 6, speak: true, phase: "introduction" },
    { look: "voice", say: "I'm here to help you organize your life, reach your goals, and make the most of every day.", seconds: 9, speak: true, phase: "introduction" },
    { look: "voice", say: "Next, I'd like to get to know you.", seconds: 6, speak: true, phase: "introduction" },
  ] };
  class MiaError extends Error {
    constructor(status, message) { super(message); this.status = status; }
  }

  // The shape of /api/user-sync, for trying the screen with ?demo&sync.
  const DEMO_SYNC = { active: true, begun: true, offer: false, done: false, paused: false, topic: "meals", title: "Meals", number: 1, topics: 1, step: "ask",
    question: "What do you usually eat on weeknights?", heard: "", chips: [], percent: 0, say: "" };
  const DEMO_REVIEW = Object.assign({}, DEMO_SYNC, { step: "review", question: "Here's what I've got. Does that look right?", percent: 50,
    heard: "Chicken and rice, sometimes tacos. I meal prep on Sundays.",
    chips: [{ app: "Recipe book", text: "Chicken and rice" }, { app: "Recipe book", text: "Tacos" }, { app: "Missions", text: "Sunday meal prep" }] });
  const DEMO_PHONE = Object.assign({}, DEMO_SYNC, { step: "phone", title: "Your phone", number: 1, question: "First, your phone. Tap Allow on it for each of these.",
    rows: [{ id: "microphone", label: "Microphone", status: "allowed" }, { id: "notifications", label: "Notifications", status: "allowed" },
      { id: "location", label: "Location", status: "not yet" }, { id: "photos", label: "Photos", status: "waiting" }, { id: "glasses", label: "Glasses", status: "waiting" }] });
  const DEMO_NEXT = Object.assign({}, DEMO_SYNC, { step: "next", question: "Next is work. Keep going, or finish later?", percent: 14 });
  const demoSync = () => ({ review: DEMO_REVIEW, phone: DEMO_PHONE, next: DEMO_NEXT })[params.get("sync")] || DEMO_SYNC;
  // The shape of /api/welcome, for trying the screens with ?demo&welcome=mission, home, apps, tour or explore.
  const DEMO_MISSION = { name: "Know your system", summary: "Learn MIA by using her. Finishing this tour is your first completed mission.", xp: 100, percent: 25,
    objectives: [{ text: "Meet MIA", done: true }, { text: "Tour your Home", done: false }, { text: "Explore the app menu", done: false }, { text: "Talk to MIA on your own", done: false }] };
  const DEMO_PLAYING = { track: "demo", number: 2, total: 12, playing: true, seconds: 74, length: 212 };
  const DEMO_TILES = ["Missions", "Calendar", "Kitchen", "Workout"];
  const demoWelcome = () => {
    const stage = params.get("welcome");
    const out = { stage, paused: false, left: true, ready: false, mission: DEMO_MISSION, tour: null, apps: [], ideas: [] };
    if (stage === "home") out.tour = { app: "home", name: "Home", number: 1, of: 4, text: "Your missions live here: real goals broken into steps, each worth XP. Your first one is already running.",
      tiles: DEMO_TILES.map((label, i) => ({ label, on: i === 0 })) };
    if (stage === "tour") out.tour = { app: "kitchen", name: "Kitchen", number: 2, of: 4, text: "What's planned to eat today.",
      tiles: ["Recipes", "Today's Meal Plan", "My Pantry", "Grocery List"].map((label, i) => ({ label, on: i === 1 })) };
    if (stage === "apps") out.apps = [["budget", "Budget", "Tour ready", "Spending, bills and savings goals.", ["Save for a van is on your missions, from earlier."]],
      ["missions", "Missions", "Tour done", "Your goals, broken into steps, each worth XP.", []], ["workout", "Workout", "Paused · step 2", "Your training plan, what's on today and how it's going.", []],
      ["kitchen", "Kitchen", "Tour ready", "Your recipes, your pantry, and what's for dinner.", []]].map(([id, name, status, what, yours]) => ({ id, name, status, intro: { what, yours } }));
    if (stage === "explore") out.ideas = [{ label: "Plan my week", say: "" }, { label: "Set a goal", say: "" }, { label: "Just talk", say: "" }];
    return out;
  };
  // Whether MIA answers (2026-11-10): a request that can't reach her at all says so to onConnection's listeners
  // (the shell shows it), and the next one that does says she's back.
  let reachable = true;
  const connectionListeners = [];
  function reached(now) {
    if (now === reachable) return;
    reachable = now;
    window.MIA.reachable = now;
    connectionListeners.forEach((fn) => { try { fn(now); } catch (e) { /* one listener can't stop the rest */ } });
  }

  async function call(method, path, body) {
    if (!token) throw new MiaError(401, "Not signed in.");
    let response;
    try {
      response = await fetch(path, {
        method,
        headers: Object.assign({ Authorization: "Bearer " + token },
                               body ? { "Content-Type": "application/json" } : {}),
        body: body ? JSON.stringify(body) : undefined,
      });
    } catch (e) {
      reached(false);
      throw new MiaError(0, "MIA can't be reached right now.");
    }
    reached(true);
    const data = await response.json().catch(() => ({}));
    if (!response.ok) throw new MiaError(response.status, data.detail || response.statusText);
    return data;
  }

  // A read: the engine, or in the demo its published placeholder example.
  function read(path, example) {
    // no-cache: the preview's examples change when a screen is added; never show a stale copy.
    if (demo) return fetch(new URL("../schema/" + example + ".example.json", location.href), { cache: "no-cache" })
      .then((r) => r.json());
    return call("GET", path);
  }

  const images = {};

  function demoOnly() { return Promise.reject(new MiaError(400, "Actions are off in the demo.")); }

  function onChange(callback) {
    if (demo || !token) return () => {};
    let version = -1, source = null, timer = null, closed = false;
    function connect() {
      if (closed) return;
      source = new EventSource("/api/live?token=" + encodeURIComponent(token) + "&since=" + version);
      source.addEventListener("state", (event) => {
        const next = JSON.parse(event.data).version;
        const first = version === -1;
        version = next;
        if (!first) callback(next);
      });
      // What MIA is really doing (core/orb_state.py): the page's orbs follow it (web/shell.js).
      source.addEventListener("presence", (event) => {
        try { window.dispatchEvent(new CustomEvent("mia-presence", { detail: JSON.parse(event.data) })); } catch (e) { /* ignore */ }
      });
      source.onerror = () => {
        source.close();
        timer = setTimeout(connect, 3000); // MIA restarting, or the network blinked
      };
    }
    connect();
    return () => { closed = true; if (source) source.close(); clearTimeout(timer); };
  }

  // The phone (and any browser): sign in with the person's email (or
  // name) and password, the same as the phone app (POST /api/login).
  // Two-step sign-in (core/two_step.py): a 401 marked X-MIA-Two-Step asks for the authenticator's code (err.twoStep).
  async function signIn(who, password, code) {
    const response = await fetch("/api/login", {
      method: "POST", headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ profile_id: who, password: password, code: code || "" }),
    });
    const data = await response.json().catch(() => ({}));
    if (!response.ok) {
      const err = new MiaError(response.status, data.detail || "Couldn't sign in.");
      err.twoStep = !!response.headers.get("X-MIA-Two-Step");
      throw err;
    }
    token = data.token;
    try { sessionStorage.setItem("mia.token", token); } catch (e) { /* this tab only */ }
    window.MIA.signedIn = true;
    return data;
  }

  // The phone's first start: does this device still need its first
  // account? Then make it, signed in (POST /api/setup; the phone app only).
  async function setupStatus() {
    if (demo) return { needed: false };
    try {
      const response = await fetch("/api/setup");
      return response.ok ? await response.json() : { needed: false };
    } catch (e) { return { needed: false }; }
  }
  async function setup(details) {
    const response = await fetch("/api/setup", {
      method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(details),
    });
    const data = await response.json().catch(() => ({}));
    if (!response.ok) throw new MiaError(response.status, data.detail || "Couldn't make your account.");
    token = data.token;
    try { sessionStorage.setItem("mia.token", token); } catch (e) { /* this tab only */ }
    window.MIA.signedIn = true;
    return data;
  }

  // The account menu's "Log out": ends the session here and forgets it.
  async function signOut() {
    if (token && !demo) {
      await fetch("/api/logout", { method: "POST", headers: { Authorization: "Bearer " + token } }).catch(() => {});
    }
    token = null;
    try { sessionStorage.removeItem("mia.token"); } catch (e) { /* this tab only */ }
    window.MIA.signedIn = false;
  }

  // The cards this page was shown, by id: their binding goes with the approval (WP-02, core/actions.binding_of).
  const bindings = {};
  function shown(p) { if (p && p.proposal_id && p.binding) bindings[p.proposal_id] = p.binding; return p; }

  window.MIA = {
    demo,
    reachable: true,  // false while MIA can't be reached; onConnection(fn) hears each change
    onConnection: (fn) => { connectionListeners.push(fn); },
    desktop,  // inside MIA's desktop window: PC-only apps open there
    signIn,
    signOut,
    setupStatus,
    setup,
    signedIn: Boolean(token) || demo,
    MiaError,
    state: () => read("/api/state", "life_state"),
    shell: () => read("/api/shell", "shell"),
    health: () => read("/api/health", "health"),
    nexus: () => read("/api/nexus", "nexus"),
    themes: () => read("/api/themes", "themes"),  // the Theme Studio (DEC-0136)
    stop: (what, until) => demo ? demoOnly() : call("POST", "/api/stop", { what: what || "stop", until: until || null }),  // core/stop.py
    designTheme: (description) => demo ? demoOnly() : call("POST", "/api/themes/design", { description }),
    themeFromPicture: (source) => demo ? demoOnly() : call("POST", "/api/themes/picture", source),  // {image: data URL} or {art: id} (A7)
    mixThemes: (first, second, parts) => demo ? demoOnly() : call("POST", "/api/themes/mix", { first, second, parts }),  // Mix Two
    art: () => read("/api/art", "art"),  // MIA's paintings (DEC-0140)
    directions: () => read("/api/directions", "directions"),  // My Directions (DEC-0141)
    answers: () => read("/api/answers", "answers"),  // How MIA Answers (DEC-0138)
    picture: () => read("/api/picture", "picture"),  // The Picture of You (DEC-0290, core/picture_of_you.py)
    about: (here) => read("/api/about?here=" + encodeURIComponent(here || "pc"), "about"),  // About MIA (DEC-0142), how her apps are on this device (DEC-0057)
    trailMaps: () => read("/api/trail-maps", "trail_maps"),  // Trail Maps (core/web_trails.py)
    connections: () => read("/api/connections", "connections"),  // Connections (DEC-0146)
    trailMapFetch: (park, state, url, notes) => demo ? demoOnly() : call("POST", "/api/trail-maps/fetch", { park, state, url, notes: notes || "" }),
    worlds: (campaign) => read("/api/worlds" + (campaign ? "?campaign=" + encodeURIComponent(campaign) : ""), "worlds"),  // Living Worlds (DEC-0134)
    // After a reply in Talk, now and then: the same answer a second way to pick from ({} when none; never in the demo).
    compareAnswer: (reply, isPrivate) => demo ? Promise.resolve({}) : call("POST", "/api/talk/compare", { reply, private: !!isPrivate }),
    paint: (description, use, apply, area) => demo ? demoOnly() : call("POST", "/api/art/paint", { description, use: use || "backdrop", apply: !!apply, area: area || "" }),
    portals: () => read("/api/portals", "portals"),  // Portal Pictures: your paintings in the Nexus portals (DEC-0140)
    lookup: () => read("/api/lookup", "lookup"),  // Look It Up Online (DEC-0053)
    tracks: () => read("/api/tracks", "tracks"),
    // Sensors (core/sensors.py): the person's sensors; adding one returns its key, shown once (never an action).
    sensors: () => read("/api/sensors", "sensors"),
    sensorAdd: (body) => demo ? demoOnly() : call("POST", "/api/sensors", body),  // Tracks: walks, rides and drives from GPX (DEC-0099)
    trades: (item) => read("/api/trades" + (item ? "?item=" + encodeURIComponent(item) : ""), "trades"),  // Trade Master (DEC-0149)
    lookupSearch: (words) => demo ? read("/api/lookup", "lookup_results") : call("POST", "/api/lookup", { words }),
    mealLookup: (words, place) => demo ? demoOnly() : call("POST", "/api/meals/lookup", { words, place: place || "" }),
    // The ID wallet (core/id_wallet.py): numbers travel only in these calls, never in an action.
    wallet: () => read("/api/wallet", "wallet"),
    walletCard: (id) => demo ? read("", "wallet").then((d) => ({ ...d.cards.find((c) => c.id === id), number: "D1234-5678-9012" })) : call("GET", "/api/wallet/" + encodeURIComponent(id)),
    walletSave: (id, card) => demo ? demoOnly() : call(id ? "PUT" : "POST", "/api/wallet" + (id ? "/" + encodeURIComponent(id) : ""), card),
    communications: () => read("/api/communications", "communications"),
    hub: (area) => demo ? read("", "hub").then((d) => ({ ...d, ...(d.by_area[area] || d.by_area.home) })) : call("GET", "/api/hub/" + encodeURIComponent(area)),
    dayRead: (text, flip) => demo ? Promise.resolve({ things: [] }) : call("POST", "/api/day/read", { text, flip: flip || [] }),  // Home's one line
    goalRead: (text) => demo ? Promise.resolve({ goal: null }) : call("POST", "/api/goals/read", { text }),  // Missions' goal line
    calendarWeek: (start) => read("/api/calendar/week" + (start ? "?start=" + encodeURIComponent(start) : ""), "calendar_week"),
    focus: () => read("/api/focus", "focus"),
    dashboard: () => read("/api/dashboard", "dashboard"),
    ambient: () => read("/api/ambient", "ambient"),  // the second monitor's view (core/ambient.py, DEC-0231)
    apps: () => read("/api/apps", "apps"),
    calendar: (month) => read("/api/calendar" + (month ? "?month=" + encodeURIComponent(month) : ""), "calendar"),
    // The glasses' app cards and one menu item's panel (core/glasses.py).
    // In the demo every panel comes from one example file, keyed "app/item".
    // `mission`: the mission the glasses' Missions card shows (optional).
    glasses: (mission) => read("/api/glasses" + (mission ? "?mission=" + encodeURIComponent(mission) : ""), "glasses"),
    // Meeting MIA (core/first_boot.py): what's left. In the demo, only with ?boot.
    firstBoot: () => demo ? Promise.resolve(params.has("boot") ? DEMO_BOOT : { done: true, beats: [] }) : call("GET", "/api/first-boot"),
    // User Sync (core/user_sync.py). In the demo, only with ?sync; ?sync=review, =phone or =next starts there.
    userSync: () => demo ? Promise.resolve(params.has("sync") ? demoSync() : { done: true, offer: false, active: false }) : call("GET", "/api/user-sync"),
    userSyncStep: (step) => demo ? Promise.resolve({ ...demoSync(), say: "" }) : call("POST", "/api/user-sync", step),
    // The council (core/council.py, build plan step 16): the PC owner's only.
    council: () => demo ? Promise.resolve({ messages: [], members: [] }) : call("GET", "/api/council"),
    councilSay: (body) => demo ? Promise.resolve({}) : call("POST", "/api/council", body),
    // The Operating Journal, games played and Good News Radio (DEC-0097, 0098, 0096); changes go through actions.
    maps: () => demo ? Promise.resolve({ center: { lat: 40.005, lon: -105.0 }, zoom: 13, max_zoom: 16, osm_max_zoom: 4, vector: [],
      waypoints: [{ id: "w1", name: "Spring", category: "Water", lat: 40.01, lon: -105.0 },
                  { id: "w2", name: "Trailhead", category: "Trail", lat: 40.0, lon: -105.0 }] })
      : call("GET", "/api/maps"),
    memories: () => demo ? (() => {
      const elk = { id: "e1", name: "Elk Creek", where: "the high country", start: "2025-11-06", end: "2025-11-08", days: 3, km: 18.4,
        photos: 42, activities: [{ kind: "hike", trips: 2, km: 18.4, kmh: 3.1 }], places: [{ kind: "Camp", count: 3 }, { kind: "Water", count: 2 }],
        highlights: ["Saw a moose at dawn"],
        map: { w: 100, h: 62.4, points: [{ x: 8, y: 54.4, name: "Trailhead" }, { x: 31.5, y: 40.2, name: "Elk meadow" },
          { x: 55, y: 28.9, name: "Lower falls" }, { x: 92, y: 8, name: "Ridge camp" }] } };
      return Promise.resolve({ recaps: [elk], on_this_day: [elk] });
    })() : call("GET", "/api/memories"),
    observations: () => demo ? Promise.resolve({
      findings: [{ title: "A bill before payday", claim: "Rent is due Friday; your pay comes Monday, and the account is $120 short.",
        why: "Paid late, it costs a fee.", next: "Move it to Monday, or move $120 over.", app: "budget", sure: "DERIVED",
        kind: "Needs You", tone: "attention", used: "Money", open: { label: "Open in Money", href: "money.html" } },
        { title: "A heavy work week", claim: "Long shifts this week; two workouts were cut short.", why: "both short sessions followed 12-hour runs",
          next: "Move a training day to your day off.", app: "workout", sure: "DERIVED", kind: "Noticed", tone: "accent",
          used: "Workout · The Dungeon", open: { label: "Open in Workout", href: "workout.html" } }],
      insights: [{ source: "Upkeep", items: [{ title: "Oil change is overdue", message: "The mower's oil change was due 12 days ago.",
        next: "Mark it done, or reschedule it.", since: "2026-11-01", kind: "Noticed", tone: "accent", used: "Maintenance",
        open: { label: "Open in Maintenance", href: "maintenance.html" } }] }] })
      : call("GET", "/api/observations"),
    navigation: (start = "", end = "") => demo ? Promise.resolve({ day: "2026-11-06", waypoints: [
      { id: "w1", name: "Spring", category: "Water", lat: 40.01, lon: -105.0, grid: "13T DE 91476 30318" },
      { id: "w2", name: "Trailhead", category: "Trail", lat: 40.0, lon: -105.0, grid: "13T DE 91497 29207" }],
      route: start && end ? { from: start, to: end, km: 1.11, miles: 0.69, bearing: 0, toward: "N" } : null,
      sky: { at: "w2", name: "Trailhead", sunrise: "06:31", sunset: "16:51", moon: "Full moon" } })
      : call("GET", "/api/navigation?start=" + encodeURIComponent(start) + "&end=" + encodeURIComponent(end)),
    // The Household (core/household_routines.py): routines, Done Today, paused ones (DEC-0113 canvas).
    household: () => read("/api/household", "household"),
    classroom: () => demo ? Promise.resolve({ available: true, subjects: [
      { id: "s1", name: "Welding", category: "Trade skills", done: 2, total: 4, courses: [
        { id: "c1", name: "MIG basics", done: 2, total: 3, lessons: [
          { id: "l1", name: "Safety and setup", done: true, done_at: "2026-10-20", xp: 30 },
          { id: "l2", name: "Bead on plate", done: true, done_at: "2026-10-27", xp: 30, notes: "Push angle 10 to 15 degrees.\nListen for the bacon sizzle.",
            skill: { id: "welding", name: "Welding", xp: 30 } },
          { id: "l3", name: "Butt joints", done: false, done_at: "", xp: 30 }] },
        { id: "c2", name: "Stick welding", done: 0, total: 1, lessons: [{ id: "l4", name: "Striking an arc", done: false, done_at: "", xp: 30 }] }] }],
      continue: { subject: "Welding", course_id: "c1", course: "MIG basics", done: 2, total: 3, lessons: [
        { id: "l2", name: "Bead on plate", done: true, done_at: "2026-10-27", xp: 30 },
        { id: "l3", name: "Butt joints", done: false, done_at: "", xp: 30 }] },
      skills: [{ id: "welding", name: "Welding" }, { id: "metalwork", name: "Metalwork" }],
      textbooks: { available: true, books: [{ id: "b1", title: "Welding Fundamentals", pages: 312, added: "2026-10-12", reading: false, error: "",
        course: "", chapters: [{ title: "Chapter 1: Safety", page: 9 }, { title: "Chapter 6: Gas Metal Arc Welding", page: 101 }] }] },
      hands_on: [{ id: "esp32", name: "Build With ESP32", icon: "🔌", what: "Wiring, sketches, a simulator and checks from your board" },
        { id: "bushcraft", name: "Survival and bushcraft", icon: "🔥", what: "Lessons, and 3 drills that judge each call" }] })
      : call("GET", "/api/classroom"),
    knowledge: (q = "") => demo ? Promise.resolve({ available: true, root: "reference_library", packs: [
      { id: "wikipedia_en_medicine", title: "Wikipedia: Medicine", description: "Medical articles, offline", articles: 52000 }],
      hits: q ? [{ pack_id: "wikipedia_en_medicine", pack_title: "Wikipedia: Medicine", path: "A/Hypothermia", title: "Hypothermia", snippet: "Hypothermia is a body core temperature below 35.0 °C. Shivering and confusion come first…" }] : [] })
      : call("GET", "/api/knowledge?q=" + encodeURIComponent(q)),
    knowledgeArticle: (pack, path, page) => demo ? Promise.resolve({ title: "Hypothermia",
      text: "Hypothermia is defined as a body core temperature below 35.0 °C. Symptoms depend on the temperature..." })
      : call("GET", "/api/knowledge/article?pack=" + encodeURIComponent(pack) + "&path=" + encodeURIComponent(path)
        + (page ? "&page=" + encodeURIComponent(page) : "")),
    // MIA's own browser (core/web_browser.py): what it's on, steps waiting with their screenshots (MIA.download
    // "/api/browser/shot?id="), and the tasks she was taught.
    browser: () => demo ? Promise.resolve({ available: true, open: { title: "County Tax Office", url: "https://tax.example.gov/pay" },
      learning: null,
      waiting: [{ id: "p1", proposal_id: "", summary: "On tax.example.gov, press \"Pay now\" (\"Pay now\" changes something)",
        why: "\"Pay now\" changes something", site: "tax.example.gov", shot: false }],
      tasks: [{ id: "t1", name: "Pay the property tax", start: "https://tax.example.gov", state: "practising",
        summary: "Pay the property tax: 6 steps, practising, last run finished", steps: ["open https://tax.example.gov", "sign in yourself", "press \"Pay now\""],
        last: { at: "2026-11-07T10:00:00", clean: true, note: "" } }] })
      : call("GET", "/api/browser"),
    // The person working her browser from the live view (frames: MIA.download("/api/browser/frame")).
    browserInput: (body) => demo ? demoOnly() : call("POST", "/api/browser/input", body),
    // The Library's plans shelf (core/plan_library.py): the plans, one plan, and a plan's file (MIA.download).
    knowledgePlans: (q = "") => demo ? Promise.resolve({ available: true, folder: "reference_library/plans",
      sources: [{ name: "University of Tennessee Extension plan file", what: "300+ farm building plans", url: "https://trace.tennessee.edu/utk_agexfarmbld/" }],
      plans: [{ id: "builtin:gable-shed", title: "Gable shed", kind: "structure", summary: "A floor, four walls and a gable roof; any size.", where: "Built in, any size", file: false },
        { id: "builtin:raised-bed", title: "Raised garden bed", kind: "garden", summary: "Two boards tall with corner posts; any size.", where: "Built in, any size", file: false }] })
      : call("GET", "/api/knowledge/plans?q=" + encodeURIComponent(q)),
    knowledgePlan: (id, sizes) => demo ? Promise.resolve({ id, title: "Raised garden bed", kind: "garden", summary: "Two boards tall with corner posts.",
      where: "Built in, any size", file: false, materials_title: "8 x 4 ft raised bed, 11 in tall",
      items: [{ name: "2x6 x 8 ft", qty: 6, unit: "", note: "" }, { name: "soil and compost mix", qty: 1.09, unit: "cu yd", note: "29.3 cu ft" }],
      cuts: [{ part: "side", qty: 4, length: "8 ft", stock: "2x6 x 8 ft" }], notes: [], tools: ["saw", "drill/driver"],
      steps: ["Cut the sides, ends and corner posts.", "Screw it together and fill it."], source: { name: "MIA (worked out in code)" },
      sizes: [{ name: "length_ft", label: "Length", unit: "ft", value: 8 }, { name: "width_ft", label: "Width", unit: "ft", value: 4 },
        { name: "height_in", label: "Height", unit: "in", value: 11 }], sized: false, problem: "", kept: false,
      shopping: { rows: [{ item: "2x6 x 8 ft", unit: "", need: 6, have: 2, buy: 4, cost: 31.92, cost_text: "$31.92" },
        { item: "soil and compost mix", unit: "cu yd", need: 1.09, have: 0, buy: 1.09 }], to_buy: [], known_cost: 31.92, known_cost_text: "$31.92", priced: 1 } })
      : call("GET", "/api/knowledge/plan?id=" + encodeURIComponent(id) +
        (sizes ? "&sizes=" + encodeURIComponent(Object.entries(sizes).map(([k, v]) => k + "=" + v).join(",")) : "")),
    diagnostics: () => demo ? Promise.resolve({ error: "", checks: [
      { id: "pc_ready", title: "Is the PC ready for MIA?", ok: true, passed: 5, failed: [], unknown: [] },
      { id: "network", title: "The network", ok: false, passed: 2, failed: ["The wired connection is running at 100 Mb/s, under a gigabit."], unknown: [] },
      { id: "big_download", title: "Room for a big download", ok: true, passed: 2, failed: [], unknown: ["disk.D.free_gb"] }],
      hardware: [{ name: "Computer", value: "shop-pc", note: "x86_64" }, { name: "Processor", value: "AMD Ryzen 7 7700", note: "8 cores · 16 threads" },
        { name: "Memory", value: "32 GB", note: "38% in use" }, { name: "Drive C", value: "953.9 GB", note: "412 GB free · 56.8% full" },
        { name: "Network Wi-Fi", value: "192.168.1.20", note: "" }, { name: "Python", value: "3.12.4", note: "" }],
      problems: [{ when: "2026-11-07 18:02:00", level: "warning", where: "core.music_manager", text: "A song in the library couldn't be read; it was skipped." }],
      repository: { available: true, why: "", findings: 1, groups: [{ title: "Listed Requirements Not Installed",
        items: ["requirements.txt lists astral, which isn't installed in this Python"] }] } })
      : call("GET", "/api/diagnostics"),
    lifeNotes: () => demo ? Promise.resolve({ kinds: [
      { kind: "commitment", title: "Promises", notes: [
        { id: "n1", line: "a promise to Sam: fix his gate (by Saturday)", status: "open", at: "2026-11-06", due: "2026-11-07" },
        { id: "n2", line: "a promise to my sister: call her", status: "done", at: "2026-10-30", due: "" }] },
      { kind: "decision", title: "Decisions", notes: [
        { id: "n3", line: "a decision: the metal roof, because it lasts longer", status: "open", at: "2026-11-02", due: "" }] },
      { kind: "idea", title: "Ideas", notes: [
        { id: "n4", line: "an idea: selling honey at the market", status: "open", at: "2026-11-01", due: "" }] },
      { kind: "dropped_goal", title: "Goals set aside", notes: [] }] }) : call("GET", "/api/life-notes"),
    operatingJournal: () => demo ? Promise.resolve({ sections: { values: "What I value", priorities: "My priorities", day: "My ideal day", week: "My ideal week", rules: "Rules I keep" }, lines: [
      { id: "o1", text: "Pay myself first on payday.", section: "rules", how: "checked against what's spent on Savings each month", self_rated: false, score: { pct: 75, text: "3 of 4 months" } },
      { id: "o2", text: "Train on the days the plan says.", section: "week", how: "checked against your workouts each week", self_rated: false, score: { pct: 75, text: "3 of 4 weeks" } },
      { id: "o3", text: "No phone at dinner.", section: "rules", how: "yours to rate, 1 to 5, each week", self_rated: true, score: { pct: 80, text: "4 / 5 last week" } }],
      momentum: { runs: 7, need: 3, in_flow: false, words: "", standard: "Counts from what you've done, never a score or a schedule: what your good runs have in common, said once they've happened a few times.",
        findings: ["5 of your 7 runs of getting things done began with making coffee.", "6 of 7 began in the morning.", "5 of 7 were on a day off.", "4 of the 5 with sleep logged came after a full night."] } })
      : call("GET", "/api/operating-journal"),
    // Sign-ins and Security (core/security_log.py): this account's sign-ins and changes, and sign out everywhere.
    // `seen`: the newest hash of the log this device kept last time (WP-05), so the computer says whether it still holds it.
    securityLog: (seen) => demo ? Promise.resolve({ available: true, other_sessions: 1, two_step: false, on_this_pc: true,
      chain: { ok: true, chained: 3, before_chain: 0, head: { h: "demo", at: "2026-11-08T08:12:00" }, broken: null, seen: "held" },
      linked_devices: [{ id: "3f2a9c41d0be", name: "Android phone", kind: "phone", scope: "person", linked: "2026-10-12T19:20:00", last_seen: "2026-11-08", stale: false }],
      at_rest: { sealing: true, protection: "dpapi", why_not: "", files: 10 }, events: [
      { at: "2026-11-08T08:12:00", kind: "sign_in", what: "Signed in", device: "Android phone · 100.64.0.7", detail: "" },
      { at: "2026-11-07T22:40:00", kind: "sign_in_failed", what: "Wrong password", device: "Edge on Windows · 100.64.0.9", detail: "" },
      { at: "2026-11-07T19:03:00", kind: "sign_in", what: "Signed in", device: "Edge on Windows · 100.64.0.9", detail: "a new device" }] })
      : call("GET", "/api/security/log" + (seen ? "?seen=" + encodeURIComponent(seen) : "")),
    signOutEverywhere: () => demo ? demoOnly() : call("POST", "/api/security/sign-out-everywhere"),
    lockdown: () => demo ? demoOnly() : call("POST", "/api/security/lockdown"),
    // One linked phone unlinked from the computer (core/linked_devices.py): its key stops working.
    unlinkDevice: (device) => demo ? demoOnly() : call("POST", "/api/security/devices/unlink", { device }),
    // WP-10: a device reported lost: its key refused at once, told to erase MIA's data when it next reaches the computer.
    lostDevice: (device) => demo ? demoOnly() : call("POST", "/api/security/devices/lost", { device }),
    // Your Data (core/your_data.py): what MIA keeps about you and what she read to answer you.
    yourData: () => demo ? Promise.resolve({ sealing: true, mine: [
      { file: "conversations.json", what: "Conversations with MIA", records: 42, bytes: 81234, sealed: true },
      { file: "user_memories.json", what: "What MIA remembers about you", records: 17, bytes: 6120, sealed: true },
      { file: "workouts.json", what: "Workouts", records: 9, bytes: 2210, sealed: false }],
      home: [{ file: "kitchen.json", what: "Kitchen", records: 64, bytes: 15800, sealed: false }],
      answers: [{ at: "2026-11-08T14:02:00+00:00", asked: "What's on my calendar tomorrow?", route: "tools", tools: ["get_calendar"], memories: 1 },
        { at: "2026-11-08T13:40:00+00:00", asked: "How much did I spend on food this week?", route: "plan", tools: ["get_budget"], memories: 0 }] })
      : call("GET", "/api/your-data"),
    // Everything of yours as a .zip (a Blob), after the password; and deleting the account. Not actions: a password
    // never sits in a proposal.
    exportData: async (password, includeHousehold) => {
      if (demo) return demoOnly();
      if (!token) throw new MiaError(401, "Not signed in.");
      const response = await fetch("/api/account/export", { method: "POST",
        headers: { Authorization: "Bearer " + token, "Content-Type": "application/json" },
        body: JSON.stringify({ password: password, include_household: !!includeHousehold }) });
      if (!response.ok) throw new MiaError(response.status, (await response.json().catch(() => ({}))).detail || response.statusText);
      return response.blob();
    },
    deleteAccount: (password, erase) => demo ? demoOnly() : call("POST", "/api/account/delete", { password: password, erase: !!erase }),
    // Sealed files (core/at_rest.py, DEC-0126): the recovery key, with the password, on the PC itself only.
    recoveryKey: (password) => demo ? demoOnly() : call("POST", "/api/security/recovery-key", { password }),
    // Connect Apps (core/connectors.py): the sources to import from, and an import's preview before it's approved.
    connect: () => demo ? Promise.resolve({ connectors: [
      { id: "file", name: "A file from another app", how: "Choose the file you downloaded", lands: "Calendar, People & Pets, or Money",
        examples: ["Google Calendar or Outlook (.ics)", "phone or Google contacts (.vcf)", "your bank's \"download transactions\" (.csv)"] },
      { id: "rental_calendar", name: "A rental's calendar link", how: "Paste the listing's private calendar link (.ics)",
        lands: "Calendar: a check-in and a check-out for each booked stay", examples: ["Airbnb", "VRBO", "Hostaway", "OwnerRez"] }],
      properties: ["Maple Duplex", "Oak Street House"], coming: ["Hostaway and OwnerRez (a key from their settings)", "Google Sheets", "QuickBooks"] })
      : call("GET", "/api/connect"),
    connectPreview: (body) => demo ? demoOnly() : call("POST", "/api/connect/preview", body),
    // Power (core/web_power.py, DEC-0125): the battery and the energy sources tracked by hand.
    power: () => read("/api/power", "power"),
    powerSalvage: (build, words) => demo ? Promise.resolve({ error: "The demo can't work out a build." })
      : call("GET", "/api/power/salvage?" + new URLSearchParams({ build, words }).toString()),
    // The Lab (core/web_lab.py, DEC-0125): the Data Logger's series, and one in full (?series=).
    lab: (series = "") => read("/api/lab?series=" + encodeURIComponent(series), "lab"),
    // Notifications (core/web_notifications.py): newest first, with why MIA sent each one she sent on her own.
    notifications: () => read("/api/notifications", "notifications"),
    // Recent Changes (core/web_changes.py): what can be undone, and the fortnight's history.
    changes: () => read("/api/changes", "changes"),
    // The Field Kit (core/web_field_kit.py, DEC-0125): devices, network checks (worked out in core), scripts.
    fieldKit: () => read("/api/field-kit", "field_kit"),
    fieldKitCheck: (tool, value) => demo
      ? read("", "field_kit").then((f) => Object.assign({ demo: true }, (f.demo_answers || {})[tool] || { error: "The demo can't check." }))
      : call("GET", "/api/field-kit/check?" + new URLSearchParams({ tool, value }).toString()),
    // The Toolbox (core/web_toolbox.py, DEC-0125): calculators, alarms, tools; a calculator is worked out in core.
    // The demo can't calculate, so it answers with the example's own result.
    toolbox: () => read("/api/toolbox", "toolbox"),
    why: () => read("/api/why", "why"),
    projects: () => read("/api/projects", "projects"),
    backups: () => demo ? Promise.resolve({ folder: "C:\\Users\\you\\MIA Backups", count: 3, last: "12 days ago", days: 12,
      backups: [{ name: "mia_backup_2026-10-26_2130.miabackup", size: "48.2 MB", when: "Oct 26, 2026 21:30", locked: true }] })
      : call("GET", "/api/backups"),
    voiceChoice: () => demo ? Promise.resolve({ available: true, current: "kokoro:af_heart", effect: true, volume: 100, voices: [
      { id: "kokoro:af_heart", name: "Heart (American)", engine: "kokoro" }, { id: "kokoro:bf_emma", name: "Emma (British)", engine: "kokoro" },
      { id: "en_US-amy-medium", name: "Amy", engine: "piper" }] }) : call("GET", "/api/settings/voice"),
    chooseVoice: (change) => demo ? demoOnly() : call("POST", "/api/settings/voice", change),
    search: (q) => demo ? read("", "search").then((d) => ({ query: q, results: d.results.filter((r) =>
      q.toLowerCase().split(/\s+/).filter(Boolean).every((w) => r.title.toLowerCase().includes(w))) }))
      : call("GET", "/api/search?q=" + encodeURIComponent(q)),
    suggestMission: () => demo ? demoOnly() : call("POST", "/api/missions/idea", {}),
    checkCaptures: () => demo ? demoOnly() : call("POST", "/api/journal/captures/check", {}),
    deletePack: (id, confirm) => demo ? demoOnly() : call("POST", "/api/knowledge/pack/delete", { id, confirm }),
    // Plans made together (core/project_plans.py, T-0060): drafts and confirmed, builds, crops, frost dates.
    planner: () => demo ? Promise.resolve({ available: true, plans: [{ plan_id: "p1", kind: "garden", title: "Garden: Bed 1", status: "draft",
      shelf_plan: "", sizes: {}, beds: [{ name: "Bed 1", length_ft: 8, width_ft: 4, depth_in: 12 }], crops: [{ crop: "tomato", bed: "Bed 1", sqft: 8 }],
      last_frost: "April 20", first_frost: "October 10", left_out: [], warnings: ["General planting-chart figures: the seed packet's own dates and spacing come first."],
      stages: [{ name: "Prepare the beds", steps: [{ do: "Test the soil for pH and nutrients.", why: "Most vegetables want a pH of about 6 to 7.", when: "the week of February 2" }] },
        { name: "Start seeds indoors", steps: [{ do: "Start tomatoes indoors: 8 for Bed 1, plus a few spares.", why: "It needs a head start: about 7 weeks before your last frost.", when: "the week of March 2" }] }] }], builds: [{ id: "raised_bed", title: "Raised garden bed", walked: true }],
      crops: [{ id: "tomato", name: "Tomatoes", per_sqft: 1, days: 75 }, { id: "lettuce", name: "Lettuce", per_sqft: 4, days: 50 }],
      last_frost: "", first_frost: "", sources: [] }) : call("GET", "/api/planner"),
    plannerTouches: (id) => demo ? Promise.resolve({ lines: [{ kind: "fact", text: "The garden plan: 1 bed, 2 crops.", source: "the Planner" },
      { kind: "missing", text: "No rain logged this week.", source: "the rain gauge" },
      { kind: "estimate", text: "A garden needs about an inch of water a week, from rain or from him.", source: "general guidance" }] })
      : call("GET", "/api/planner/touches?plan_id=" + encodeURIComponent(id)),
    // Her offline library's shelves (core/offline_library.py): what she should have, what's here, downloads.
    knowledgeLibrary: () => demo ? Promise.resolve({ available: true, free_gb: 500, packs: [
      { key: "appropedia_en_all_maxi", title: "Appropedia", shelf: "Homestead and growing", set: "essential", why: "appropriate technology", size_gb: 0.58, here: true, newer: false, published: true, state: "" },
      { key: "usda-2015_en", title: "USDA Guide to Home Canning", shelf: "Food and water", set: "essential", why: "safe home canning", size_gb: 0.02, here: false, newer: false, published: true, state: "" }] })
      : call("GET", "/api/knowledge/library"),
    // FW-11: MIA OS's Linux apps and System Settings pages (core/linux_apps.py); opened on the computer only.
    desktop: () => demo ? Promise.resolve({ here: true, apps: [{ id: "org.kde.krita.desktop", name: "Krita", comment: "Digital painting", flatpak: true }],
      settings: [{ key: "display", label: "Display and monitors" }, { key: "network", label: "Wi-Fi and network" }] })
      : call("GET", "/api/desktop"),
    desktopOpen: (what) => demo ? demoOnly() : call("POST", "/api/desktop/open", what),
    // REQ-HW-014: her models, removed and fetched again through the model server (core/model_store.py).
    modelStore: () => demo ? Promise.resolve({ installed: [{ name: "qwen2.5:14b", size_gb: 9.0, in_use: true },
      { name: "qwen2.5:7b", size_gb: 4.7, in_use: false }], fetchable: ["qwen2.5:3b"], fetching: {} })
      : call("GET", "/api/models/store"),
    backupNow: (passphrase) => demo ? demoOnly() : call("POST", "/api/backups", { passphrase: passphrase || "" }),
    textbookSearch: (q, book) => demo ? Promise.resolve({ query: q, hits: q ? [{ book_id: "b1", book: "Welding Fundamentals", page: 112,
      chapter: "Chapter 6: Gas Metal Arc Welding", text: "Hold the gun at a 10 to 15 degree push angle. Too steep an angle traps gas and leaves porosity in the bead…" }] : [] })
      : call("GET", "/api/classroom/textbooks/search?q=" + encodeURIComponent(q) + (book ? "&book=" + encodeURIComponent(book) : "")),
    toolboxCalc: (id, values) => demo
      ? read("", "toolbox").then((t) => Object.assign({ demo: true }, (t.demo_answers || {})[id] || { error: "The demo can't calculate." }))
      : call("GET", "/api/toolbox/calc?" + new URLSearchParams(Object.assign({ id }, values)).toString()),
    play: () => demo ? Promise.resolve({ efforts: { easy: 3, moderate: 5, hard: 7 }, lines: [],
      weeks: [60, 90, 45, 120, 75, 100].map((m, i) => ({ week: ["2026-09-28", "2026-10-05", "2026-10-12", "2026-10-19", "2026-10-26", "2026-11-02"][i], played: 2, play_minutes: m, play_load: m * 5, workouts: 2, workout_minutes: 90 })),
      played: [{ id: "g1", what: "Pickup basketball", minutes: 60, effort: 7, effort_word: "Hard", with: [], date: "2026-11-05", load: 420 },
        { id: "g2", what: "Disc golf, 18 holes", minutes: 40, effort: 3, effort_word: "Easy", with: [], date: "2026-11-01", load: 120 }] })
      : call("GET", "/api/play"),
    // Good News Radio (core/good_news.py screen): the latest episode's stories, each personality's script and
    // recording, the stories followed with what was reported since, and the outlets it reads.
    news: () => {
      if (!demo) return call("GET", "/api/news");
      const stories = [
        { id: "d1a2b3c4e5", title: "A river cleanup removed 12 tons of trash in a weekend", topic: "Environment", known: "confirmed",
          tag: "Confirmed by two outlets", tone: "ok", published: "2026-11-09T14:00:00+00:00", followed: true, misleading: false,
          summary: "Four hundred volunteers worked a nine-mile stretch over two days. Crews say the fish count at the lower weir is already higher than last spring.",
          how: "Reported by Example News and Example Daily.", caveats: ["Numbers are the organizers' count."],
          reads: [{ outlet: "Example News", href: "https://example.org/a" }, { outlet: "Example Daily", href: "https://example.org/b" }],
          links: ["https://example.org/a", "https://example.org/b"], outlets: ["Example Daily", "Example News"] },
        { id: "f6a7b8c9d0", title: "A seed library opens its third rural branch", topic: "Community", known: "from the source",
          tag: "From the source itself", tone: "", published: "2026-11-09T10:00:00+00:00", followed: false, misleading: false,
          summary: "Anyone can borrow seed in spring and return some from their own harvest in the fall. The new branch shares a room with the town's tool shed.",
          how: "From The Library itself.", caveats: ["Announced by the library; not yet reported elsewhere."],
          reads: [{ outlet: "The Library", href: "https://example.org/c" }], links: ["https://example.org/c"], outlets: ["The Library"] },
        { id: "0a1b2c3d4e", title: "Monarch counts are up along the eastern route", topic: "Nature", known: "one outlet",
          tag: "One outlet", tone: "attention", published: "2026-11-08T18:00:00+00:00", followed: false, misleading: false,
          summary: "Counters at three stations logged more butterflies than in any of the last six autumns.",
          how: "Reported by Example Weekly so far.", caveats: ["Early estimate; the full survey comes in spring."],
          reads: [{ outlet: "Example Weekly", href: "https://example.org/d" }], links: ["https://example.org/d"], outlets: ["Example Weekly"] }];
      const told = stories.map((s) => s.title + ". " + s.summary + " " + s.how + " Worth knowing: " + s.caveats.join("; "));
      const script = (open, close) => [open, ...told, close].join("\n\n");
      return Promise.resolve({ on: true, day: "2026-11-10", today: true, fresh: true, made: "2026-11-10T06:30:00", stories,
        scripts: { morning: script("Good morning! This is Good News Radio, and the world did some good things.", "That's your good news. Go have a great day!"),
          afternoon: script("Hello, curious people. This is Good News Radio, and I've been reading.", "That's what's going right today. Stay curious."),
          evening: script("Good evening. Let's take a few quiet minutes for what went well.", "That's the good in today. Rest well."),
          "late night": script("It's late, so I'll keep it soft. Here's what went right.", "Sleep well.") },
        tracks: {}, audio: {}, failed: [], now: "morning", making: false, can_make: false,
        personalities: [{ key: "morning", name: "Sunny", when: "morning" }, { key: "afternoon", name: "Spark", when: "afternoon" },
          { key: "evening", name: "Still", when: "evening" }, { key: "late night", name: "Night Owl", when: "late night" }],
        following: [{ id: "d1a2b3c4e5", title: "A river cleanup removed 12 tons of trash in a weekend", topic: "Environment", since: "2026-11-10",
          reads: [{ outlet: "Example News", href: "https://example.org/a" }],
          updates: [{ title: "River cleanup crews plan a second weekend after record turnout", outlet: "Example Daily", published: "2026-11-10T08:00:00+00:00",
            found: "2026-11-10", summary: "Organizers say twice as many people have signed up for the next one.", good: true, href: "https://example.org/e" }] }],
        sources: [{ name: "Example News", kind: "journalism" }, { name: "Example Daily", kind: "journalism" },
          { name: "Example Weekly", kind: "solutions" }, { name: "The Library", kind: "primary" }] });
    },
    // The radio's page played its episode: counted as heard once a day (core.good_news.note_listened).
    newsHeard: (personality) => demo ? Promise.resolve({ counted: false }) : call("POST", "/api/news/heard", { personality }),
    // Guitar (core/guitar.py, DEC-0111): the stage, stats and open checks; a check heard from a WAV recording.
    guitar: (pathId) => demo ? Promise.resolve({ id: "guitar", name: "Guitar", stats: { started: "2026-11-02", stage: 1, stage_name: "First sounds",
        plan: { minutes_a_day: 15, days_a_week: 5 }, week_days: 3, week_minutes: 55, streak: 2, hours: 1.2,
        checks_passed: 2, checks: 18, stages: 5, bests: { changes_em_am: 16 } },
      next: "Stage 1, First sounds: next is \"Play A minor so every note rings\" (play it to me and I'll listen).",
      open: [{ id: "tuned", what: "Tune all six strings; let MIA hear each one", how: "heard_tuning", chord: "" },
             { id: "am_clean", what: "Play A minor so every note rings", how: "heard_chord", chord: "Am" },
             { id: "changes_em_am", what: "One-minute changes: E minor to A minor and back", how: "counted", chord: "" }],
      stage_checks: [{ id: "em_clean", what: "Play E minor so every note rings", how: "heard_chord", passed: true, state: "Passed · MIA heard it" },
             { id: "tuned", what: "Tune all six strings; let MIA hear each one", how: "heard_tuning", passed: false, state: "Open · MIA listens" },
             { id: "am_clean", what: "Play A minor so every note rings", how: "heard_chord", passed: false, state: "Open · MIA listens" },
             { id: "changes_em_am", what: "One-minute changes: E minor to A minor and back", how: "counted", passed: false, state: "Open · counted by you" }],
      homework: "Practise on 5 days; Practise 75 minutes in all this week." })
      : call("GET", "/api/paths").then((all) => {
        const one = all.paths.find((p) => p.id === (pathId || "guitar")) || all.paths[0];
        return one ? { stats: one.stats, next: one.next, open: one.open.map((c) => Object.assign({ chord: c.about }, c)),
                       id: one.id, name: one.name, stage_checks: one.stage_checks || [], homework: one.homework || "" }
          : { name: "Learning", stats: { started: false }, next: "Tell MIA what you'd like to learn.", open: [] };
      }),
    // Learning paths (core/paths.py, DEC-0112): every path started, and a check its program verifies (a recording).
    paths: () => demo ? Promise.resolve({ paths: [], drafts: [] }) : call("GET", "/api/paths"),
    guitarListen: (check, file, string, pathId) => MIA.upload("/api/paths/" + (pathId || "guitar") + "/verify", file,
      Object.assign({ "X-Check": check }, string ? { "X-String": String(string) } : {})),
    // Her voice saying one line; rejected where this MIA has none (the words still show).
    // Music on the glasses: the phone plays it (Music.kt), through the relay. Elsewhere, the Music screen.
    musicPlay: () => demo ? Promise.resolve(DEMO_PLAYING) : Promise.reject(new MiaError(400, "Music plays from the glasses' page.")),
    musicControl: () => demo ? Promise.resolve(DEMO_PLAYING) : Promise.reject(new MiaError(400, "Music plays from the glasses' page.")),
    musicNow: () => Promise.resolve(demo ? DEMO_PLAYING : {}),
    // MIA's own player on the computer (core/music_manager.py): the desktop window's pages play through it,
    // so a song keeps playing from page to page (player.js). here: false where the page has to play.
    playerNow: () => demo ? Promise.resolve({ here: false, track: "", playing: false }) : call("GET", "/api/music/now"),
    playerPlay: (ids, at) => call("POST", "/api/music/play", { ids, at: at || 0 }),
    playerControl: (what) => call("POST", "/api/music/control", { do: what }),
    // The glasses' log: the thread and the conversations before it.
    history: (limit) => demo ? MIA.thread(limit) : call("GET", "/api/talk/thread?limit=" + (limit || 200) + "&earlier=1"),
    // The first mission and tours (core/welcome.py). In the demo, only with ?welcome=<stage>.
    welcome: () => demo ? Promise.resolve(params.has("welcome") ? demoWelcome() : { stage: "none", left: false }) : call("GET", "/api/welcome"),
    welcomeStep: (step) => demo ? Promise.resolve(demoWelcome()) : call("POST", "/api/welcome", step),
    speak: (text) => demo ? demoOnly() : call("POST", "/api/heavy/speak", { text }),
    // What her orb is doing (core/glasses_feed.py), polled while the glasses are on.
    glassesOrb: () => demo ? Promise.resolve({ state: "idle" }) : call("GET", "/api/glasses/orb"),
    glassesPanel: (app, item, mission) => demo
      ? read("", "glasses_panels").then((all) => all[app + "/" + item] || Promise.reject(new MiaError(404, "No such menu item.")))
      : call("GET", "/api/glasses/" + encodeURIComponent(app) + "/" + encodeURIComponent(item) +
             (mission ? "?mission=" + encodeURIComponent(mission) : "")),
    // The Heads-Up screen's new cards since `since` (core/glasses_feed.py). In the
    // demo, the example's cards arrive once, a few seconds after it starts.
    glassesFeed: (since) => demo
      ? read("", "glasses_feed").then((ex) => {
          const first = !since || MIA._feedShown;
          MIA._feedShown = MIA._feedShown || !!since;
          return { now: ex.now, items: first ? [] : ex.items };
        })
      : call("GET", "/api/glasses/feed" + (since ? "?since=" + encodeURIComponent(since) : "")),
    kitchen: () => read("/api/kitchen", "kitchen"),
    recipe: (id, servings) => read("/api/kitchen/recipe/" + encodeURIComponent(id) + (servings ? "?servings=" + servings : ""), "recipe"),
    fitness: () => read("/api/fitness", "fitness"),
    fitnessWeek: (day) => read("/api/fitness/week" + (day ? "?day=" + encodeURIComponent(day) : ""), "fitness_week"),
    workout: () => read("/api/workout", "workout"),
    realEstate: () => read("/api/real-estate", "real_estate"),
    missions: () => read("/api/missions", "missions"),
    skills: () => read("/api/skills", "skills"),
    // The achievements log (core/achievement_cards.py), and the unlocks not yet shown as a card (web/cards.js).
    achievements: () => read("/api/achievements", "achievements"),
    // His 3D printer (core/printer.py): the page, setting it up (the access code goes only here, never an action),
    // forgetting it, and the camera's frame (an image URL).
    printer: () => demo ? Promise.resolve({ printer: null, status: { state: "offline", problem: "The demo has no printer." },
      said: "The demo has no printer.", busy: false, free: false, files: [], snapshot: false, folder: "", queue: [], next: null,
      orders: [], recipes: [], history: [], filament: { spools: [], reorder: { rows: [], total: null, total_text: "", unknown: [] } },
      shop: { platform: "", platforms: [], products: [] }, etsy: { has_keys: false, connected: false }, catalog: { areas: [] } })
      : call("GET", "/api/printer"),
    printerSetup: (form) => demo ? demoOnly() : call("POST", "/api/printer/setup", form),
    printerForget: () => demo ? demoOnly() : call("POST", "/api/printer/forget", {}),
    filamentPrices: () => demo ? demoOnly() : call("POST", "/api/printer/filament/prices", {}),
    etsySheet: (recipeId) => demo ? demoOnly() : call("GET", "/api/printer/shop/etsy/" + encodeURIComponent(recipeId)),
    shopPost: (recipeId) => demo ? demoOnly() : call("GET", "/api/printer/shop/post/" + encodeURIComponent(recipeId)),
    // His Etsy shop connected (core/etsy_api.py): its keys (only here, never an action), its sign-in page, sign out.
    etsyKeys: (form) => demo ? demoOnly() : call("POST", "/api/printer/etsy/keys", form),
    etsyConnect: () => demo ? demoOnly() : call("GET", "/api/printer/etsy/connect"),
    etsyForget: () => demo ? demoOnly() : call("POST", "/api/printer/etsy/forget", {}),
    // My Homestead, the self-reliance map (core/self_reliance.py).
    growth: () => read("/api/growth", "growth"),
    // Inventions (core/inventions.py): his homestead tech ideas, sketch to design.
    inventions: () => demo ? Promise.resolve({ available: true, inventions: [], blocks: [], rules: {}, stages: [] })
      : call("GET", "/api/inventions"),
    inventionConnect: (id) => demo ? demoOnly() : call("POST", "/api/inventions/connect", { invention_id: id }),
    // A course's labs (web/course.html, core/lab_page.py): the course, the lab chosen and the board; reading the
    // board checks the lab. (Not the Data Logger's Lab above, MIA.lab.)
    course: (course, lesson, board) => read("/api/labs/" + encodeURIComponent(course || "esp32") +
      "?lesson=" + encodeURIComponent(lesson || "") + "&board=" + encodeURIComponent(board || ""), "course"),
    // The free build (web/bench.html, core/free_build.py): the page, a check of his wiring, a part's spec drafted.
    bench: (board) => demo ? Promise.resolve({ boards: [], board: null, specs: [], components: [], lookup: { allowed: false, why: "The bench needs MIA's computer." } })
      : call("GET", "/api/bench?board=" + encodeURIComponent(board || "")),
    benchCheck: (board, parts, wires) => demo ? demoOnly() : call("POST", "/api/bench/check", { board, parts, wires }),
    benchDraft: (part) => demo ? demoOnly() : call("POST", "/api/bench/draft", { part }),
    benchDesign: (goal, board, report) => demo ? demoOnly() : call("POST", "/api/bench/design", { goal, board, report: !!report }),
    courseAsk: (course, lesson, question, drill, n) => demo ? demoOnly()
      : call("POST", "/api/labs/" + encodeURIComponent(course || "esp32") + "/ask", { lesson, question, drill: drill || "", n: n || 0 }),
    courseSim: (course, lesson, wires, inputs, seconds, board) => demo ? demoOnly()
      : call("POST", "/api/labs/" + encodeURIComponent(course || "esp32") + "/sim", { lesson, wires, inputs, seconds, board: board || "" }),
    framingSim: (width, length, answers, kind) => demo ? demoOnly()
      : call("POST", "/api/framing/sim", { width, length, kind: kind || "shed", answers: answers || [] }),
    courseRead: (course, lesson, seconds, board) => demo ? demoOnly()
      : call("POST", "/api/labs/" + encodeURIComponent(course || "esp32") + "/read", { lesson, seconds: seconds || 0, board: board || "" }),
    achievementsNew: () => demo ? Promise.resolve({ cards: [], more: 0 }) : call("GET", "/api/achievements/new"),
    achievementsSeen: (ids) => demo ? Promise.resolve({}) : call("POST", "/api/achievements/seen", { ids }),
    character: () => read("/api/character", "character"),
    profile: () => read("/api/profile", "profile"),
    modelTest: () => demo ? Promise.resolve({ available: false, models: [] }) : call("GET", "/api/model-test"),
    modelStep: (step, body) => demo ? demoOnly() : call("POST", "/api/model-test/" + step, body || {}),
    settings: () => read("/api/settings", "settings"),
    // Not actions: a password never sits in a proposal (server/app.py).
    changePassword: (current, next) => demo ? demoOnly() : call("POST", "/api/account/password", { current: current, new: next }),
    newRecoveryCode: (password) => demo ? demoOnly() : call("POST", "/api/account/recovery-code", { password: password }),
    equipment: (scope) => read("/api/equipment?scope=" + encodeURIComponent(scope || "maintenance"), "equipment_" + (scope || "maintenance")),
    asset: (id) => read("/api/assets/" + encodeURIComponent(id), "asset"),
    // A stored file (an asset's document) as a Blob, with this tab's sign-in.
    download: async (path) => {
      if (demo) throw new MiaError(400, "Documents need MIA running — this is the placeholder demo.");
      if (!token) throw new MiaError(401, "Not signed in.");
      const response = await fetch(path, { headers: { Authorization: "Bearer " + token } });
      if (!response.ok) throw new MiaError(response.status, (await response.json().catch(() => ({}))).detail || response.statusText);
      return response.blob();
    },
    // This tab's sign-in as a header, for a library that fetches by itself (the map's PMTiles reader).
    authHeaders: () => (token ? { Authorization: "Bearer " + token } : {}),
    // A stored picture (a recipe's photo) as an object URL for an <img>,
    // fetched with this tab's sign-in; null when there isn't one (or in the demo).
    image: (path) => {
      if (!path) return Promise.resolve(null);
      images[path] = images[path] || MIA.download(path).then((blob) => URL.createObjectURL(blob)).catch(() => null);
      return images[path];
    },
    // Send a file (raw body + X-Filename), e.g. a manual onto an asset.
    upload: (path, file, headers) => demo ? demoOnly() : (async () => {
      if (!token) throw new MiaError(401, "Not signed in.");
      const response = await fetch(path, { method: "POST", body: file,
        headers: Object.assign({ Authorization: "Bearer " + token, "X-Filename": encodeURIComponent(file.name) }, headers || {}) });
      const data = await response.json().catch(() => ({}));
      if (!response.ok) throw new MiaError(response.status, data.detail || response.statusText);
      return data;
    })(),
    inbox: () => read("/api/inbox", "inbox"),
    // Start Here (core/web_guide.py): what she does and how, and what's new.
    guide: () => demo ? Promise.resolve({ topics: [{ id: "talk", title: "Talk to her", icon: "mia",
      how: "The glowing orb at the bottom right of every page opens Talk.", say: ["What can you do?", "What's on today?"],
      page: "index.html" }], new: [{ when: "2026-11-07", what: "This Start Here page.", page: "start.html" }] })
      : call("GET", "/api/guide"),
    // The inbox's mailbox (core/inbox_mail.py): set up, unlock, check now. Each answers with its status.
    inboxEmailSetup: (fields) => demo ? demoOnly() : call("POST", "/api/inbox/email", fields),
    inboxEmailUnlock: (passphrase) => demo ? demoOnly() : call("POST", "/api/inbox/email/unlock", { passphrase }),
    inboxEmailCheck: () => demo ? demoOnly() : call("POST", "/api/inbox/email/check"),
    // Is this message a scam (core/scam_check.py, DEC-0314): read only, nothing kept
    scamCheck: (text, sender) => demo ? Promise.resolve({ verdict: "be careful", answer: "Sample: on your own MIA, the "
      + "signs she finds in it are named here." }) : call("POST", "/api/scam-check", { text, sender: sender || "" }),
    shop: () => read("/api/shop", "shop"),
    journal: () => read("/api/journal", "journal"),
    people: () => read("/api/people", "people"),
    business: (id) => demo ? read("", "business") : call("GET", "/api/business" + (id ? "?business=" + encodeURIComponent(id) : "")),
    businesses: () => read("/api/businesses", "businesses"),
    oneBusiness: (id) => demo ? read("", "biz").then((d) => d.by_id[id] || Object.values(d.by_id)[0])
      : call("GET", "/api/businesses/" + encodeURIComponent(id)),
    // The Maker Desk (core/maker_desk.desk): one maker business's tabs, Business Analytics over `days` (7, 30, 90 or
    // 365); a craft's folder in its content library.
    makerDesk: (id, days) => demo ? demoOnly()
      : call("GET", "/api/maker" + (id ? "/" + encodeURIComponent(id) : "") + (days ? "?days=" + encodeURIComponent(days) : "")),
    // The Homestead and maker business dashboards (core/homestead_boards.py, DEC-0313).
    homesteadBoard: () => read("/api/boards/homestead", "homestead_board"),
    makerBoard: () => read("/api/boards/maker", "maker_board"),
    // A sales or social channel connected with his own app's keys ("meta" or "pinterest"): keep the keys, get its
    // sign-in page, or sign out (server/app.py /api/business/<channel>/...).
    channelKeys: (name, body) => demo ? demoOnly() : call("POST", "/api/business/" + name + "/keys", body),
    channelConnect: (name) => demo ? demoOnly() : call("GET", "/api/business/" + name + "/connect"),
    channelPage: (pageId) => demo ? demoOnly() : call("POST", "/api/business/meta/page", { page_id: pageId }),
    channelForget: (name) => demo ? demoOnly() : call("POST", "/api/business/" + name + "/forget"),
    makerFolder: (productId) => demo ? demoOnly()
      : call("GET", "/api/maker/content/folder?product_id=" + encodeURIComponent(productId || "")),
    // Email drafts (core/email_drafts.py): MIA only drafts; an email goes only when Send is pressed.
    emailDrafts: () => demo ? Promise.resolve({ drafts: [], can_send: false }) : call("GET", "/api/email/drafts"),
    sendDraft: (id) => demo ? demoOnly() : call("POST", "/api/email/drafts/" + encodeURIComponent(id) + "/send"),
    discardDraft: (id) => demo ? demoOnly() : call("POST", "/api/email/drafts/" + encodeURIComponent(id) + "/discard"),
    receiptMatch: (recipeId, receipt) => demo ? demoOnly()
      : call("GET", "/api/workshop/receipt_match?recipe_id=" + encodeURIComponent(recipeId) + "&receipt=" + encodeURIComponent(receipt)),
    showoff: () => read("/api/showoff", "showoff"),
    grow: () => read("/api/grow", "grow"),
    // What to build next on the homestead, weighed with a budget (DEC-0144); in the demo, the grow example's plan.
    homesteadNext: (budget) => demo ? read("", "grow").then((g) => g.next)
      : call("GET", "/api/homestead/next" + (budget != null && budget !== "" ? "?budget=" + encodeURIComponent(budget) : "")),
    chronicle: () => read("/api/chronicle", "chronicle"),
    worldmap: () => read("/api/worldmap", "worldmap"),
    party: () => read("/api/party", "party"),
    places: () => read("/api/places", "places"),
    security: () => read("/api/security", "security"),
    // Compliance (core/web_compliance.py, DEC-0040): tax and compliance deadlines.
    compliance: () => read("/api/compliance", "compliance"),
    // Freedom (core/freedom.py, DEC-0038): the plan, the date, progress, the shift, the builds.
    freedom: () => read("/api/freedom", "freedom"),
    // The Fix-It Log (core/failure_log.py, DEC-0049): where MIA stumbled; a page reports its own errors.
    failures: () => read("/api/failures", "failures"),
    // The development dashboard (core/work_dashboard.py): the device's owner only.
    // What MIA made (core/creations.py, DEC-0091): the list, one drawn, and making a draft from a need.
    madeList: () => demo ? Promise.resolve({ creations: [] }) : call("GET", "/api/made"),
    made: (id) => demo ? Promise.reject(new MiaError(400, "Not in the demo.")) : call("GET", "/api/made/" + encodeURIComponent(id)),
    make: (need) => demo ? demoOnly() : call("POST", "/api/made", { need }),
    madeImport: (name, csv) => demo ? demoOnly() : call("POST", "/api/made/import", { name, csv }),
    madeDry: (id) => demo ? demoOnly() : call("POST", "/api/made/" + encodeURIComponent(id) + "/dry"),
    dev: (query) => demo ? Promise.resolve({ available: false }) : call("GET", "/api/dev" + (query ? "?q=" + encodeURIComponent(query) : "")),
    pageError: (page, message) => demo || !token ? Promise.resolve(null) : call("POST", "/api/failures/page", { page, message }),
    pageOpened: (page) => demo || !token ? Promise.resolve(null) : call("POST", "/api/usage/page", { page }),
    // The Sunday check-in (core/weekly_checkin.py, DEC-0047): last week's recap, this week laid out.
    checkin: () => read("/api/checkin", "checkin"),
    // The Dungeon (core/web_dungeon.py, DEC-0046): runs, loot earned / projected / banked, bosses, hard mode.
    dungeon: () => read("/api/dungeon", "dungeon"),
    // Smart Closet (core/web_closet.py, DEC-0162): today's picks, pieces, outfits, insights.
    closet: () => read("/api/closet", "closet"),
    // World Intelligence (core/web_world_intel.py, DEC-0170): finds with their sources, watches, areas.
    worldIntel: () => read("/api/world-intel", "world_intel"),
    // Taught skills (core/taught_skills.py, DEC-0123): the screen, and a run's moves (each step passes its own gate).
    taughtSkills: () => read("/api/taught-skills", "taught-skills"),
    taughtSkillRun: (skill_id) => demo ? demoOnly() : call("POST", "/api/taught-skills/run", { skill_id }),
    taughtSkillAnswer: (text) => demo ? demoOnly() : call("POST", "/api/taught-skills/answer", { text }),
    taughtSkillStop: () => demo ? demoOnly() : call("POST", "/api/taught-skills/stop"),
    // Chickens (core/web_flock.py, DEC-0037): eggs, lay rate, feed cost per dozen, cartons.
    flock: () => read("/api/flock", "flock"),
    // The insurance check-up (core/insurance.py): policies, checks, quotes side by side.
    insurance: () => read("/api/insurance", "insurance"),
    // Passwords (core/password_vault.py): never through actions; a password comes back only from reveal.
    passwords: () => read("/api/passwords", "passwords"),
    vaultSetup: (master) => demo ? demoOnly() : call("POST", "/api/passwords/setup", { master }),
    vaultUnlock: (master, recovery, fresh) => demo ? demoOnly() : call("POST", "/api/passwords/unlock", { master, recovery, new: fresh || "" }),
    vaultLock: () => demo ? demoOnly() : call("POST", "/api/passwords/lock"),
    vaultChange: (master, fresh) => demo ? demoOnly() : call("POST", "/api/passwords/change", { master, new: fresh }),
    vaultSave: (login) => demo ? demoOnly() : call("POST", "/api/passwords/login", login),
    vaultDelete: (id) => demo ? demoOnly() : call("DELETE", "/api/passwords/login/" + encodeURIComponent(id)),
    vaultReveal: (id) => demo ? demoOnly() : call("POST", "/api/passwords/login/" + encodeURIComponent(id) + "/reveal"),
    vaultImport: (text) => demo ? demoOnly() : call("POST", "/api/passwords/import", { text }),
    // The memory vault (core/memory_vault.py): one month of photos at a time.
    vault: (month) => read("/api/vault" + (month ? "?month=" + encodeURIComponent(month) : ""), "vault"),
    vaultFreePlan: (what) => demo ? demoOnly() : call("POST", "/api/vault/free/plan", { what }),
    vaultFreeDone: (paths, what) => demo ? demoOnly() : call("POST", "/api/vault/free/done", { paths, what }),
    vaultNow: () => demo ? demoOnly() : call("POST", "/api/vault/now"),
    saveCamera: (camera) => demo ? demoOnly() : call("POST", "/api/security/camera", camera),
    // One MIA everywhere (DEC-0029): the conversation Talk continues, and a fresh one.
    thread: (limit) => demo ? Promise.resolve({ messages: limit ? DEMO_THREAD : [] })
      : call("GET", "/api/talk/thread" + (limit ? "?limit=" + limit : "")),
    homeConnect: (url, who, password, code) => demo ? demoOnly() : call("POST", "/api/home_pc/connect", { url, who, password, code: code || "" }),
    // Two-step sign-in (core/two_step.py): start (password: a key and a link), confirm (a code turns it on), off.
    twoStepStart: (password) => demo ? demoOnly() : call("POST", "/api/account/two-step/start", { password }),
    twoStepConfirm: (code) => demo ? demoOnly() : call("POST", "/api/account/two-step/confirm", { code }),
    twoStepOff: (password, code) => demo ? demoOnly() : call("POST", "/api/account/two-step/off", { password, code }),
    homeDisconnect: () => demo ? demoOnly() : call("POST", "/api/home_pc/disconnect"),
    syncNow: () => demo ? demoOnly() : call("POST", "/api/sync/now"),
    // New chat, inside a project when one is given (core/conversation_manager.py's projects).
    // A file put in a chat project (core/project_files.py): its text is read and kept; answers the file's row.
    projectFile: (projectId, file) => window.MIA.upload("/api/talk/projects/" + encodeURIComponent(projectId)
      + "/files?name=" + encodeURIComponent(file.name || "file"), file),
    newChat: (projectId) => demo ? Promise.resolve({ reset: true }) : call("POST", "/api/voice/reset", { project_id: projectId || "" }),
    // Past conversations under their date headings, with the projects (core/web_conversations.py); q searches them,
    // project lists one project's.
    conversations: (q, project) => demo
      ? read("", "conversations").then((d) => project
        ? ((list) => Object.assign({}, d, { conversations: list, total: list.length }))(
          (d.conversations || []).filter((c) => c.project_id === project)) : d)
      : read("/api/talk/conversations?q=" + encodeURIComponent(q || "") + "&project="
        + encodeURIComponent(project || ""), "conversations"),
    conversation: (id) => demo ? read("", "conversation") : call("GET", "/api/talk/conversations/" + encodeURIComponent(id)),
    continueChat: (id) => demo ? Promise.resolve({ conversation_id: id }) : call("POST", "/api/talk/continue", { conversation_id: id }),
    // Talk's Edit and Regenerate (core/chat_redo.py): the latest exchange again, on `text` when he edited it.
    redo: (text) => demo ? Promise.reject(new MiaError(400, "Talk needs MIA running — this is the placeholder demo."))
      : call("POST", "/api/talk/redo", { text: text || "" }),
    // One conversation taken out of the chat (core/conversation_export.py); id "current" is the one Talk is in.
    exportConversation: (id, form) => demo ? read("", "conversation_export")
      : call("GET", "/api/talk/conversations/" + encodeURIComponent(id) + "/export?form=" + encodeURIComponent(form || "markdown")),
    summarize: (id) => demo ? read("", "conversation_summary") : call("POST", "/api/talk/conversations/" + encodeURIComponent(id) + "/summary"),
    workshop: () => read("/api/workshop", "workshop"),
    expeditions: () => read("/api/expeditions", "expeditions"),
    music: () => read("/api/music", "music"),
    // YouTube in Music (core/youtube_music.py): a search ({songs} or {problem, needs_key}) and his key, set once.
    youtubeSearch: (q) => demo ? Promise.resolve({ songs: [], problem: "The demo can't search YouTube.", needs_key: false })
      : call("GET", "/api/music/youtube/search?q=" + encodeURIComponent(q)),
    youtubeKey: (key) => demo ? demoOnly() : call("POST", "/api/music/youtube/key", { key }),
    // MIA's pick by voice (play_on_youtube) for the frame's small player, and that it was started.
    youtubeNext: () => demo ? Promise.resolve({}) : call("GET", "/api/music/youtube/next"),
    youtubeNextPlayed: () => demo ? Promise.resolve({}) : call("POST", "/api/music/youtube/next/played"),
    files: (folder) => read("/api/files" + (folder ? "?path=" + encodeURIComponent(folder) : ""), "files"),
    money: (strategy) => read("/api/money" + (strategy ? "?strategy=" + encodeURIComponent(strategy) : ""), "money"),
    kinds: () => call("GET", "/api/actions/kinds"),
    pending: () => demo ? Promise.resolve({ proposals: [] })
      : call("GET", "/api/actions").then((r) => { ((r && r.proposals) || []).forEach(shown); return r; }),
    // The Universal Action Layer (core/ual.py, DEC-0165): what MIA can do with a selection, and doing the pick.
    ualOffer: (capture) => demo ? Promise.resolve({ capture: { kind: "text", characters: (capture.text || "").length, from: "this page", missing: [] }, actions: [["find_known", "Find What I Know About This", false], ["explain", "Explain This", false], ["summarise", "Summarise This", false], ["draft_email", "Draft An Email From This", false], ["build_skill", "Build A Skill For MIA", false], ["learn_path", "Learn This Myself", true], ["save_inbox", "Save To My Inbox", true], ["make_mission", "Make This A Mission", true], ["make_project", "Start A Project From This", true]].map(([id, label, needs_approval]) => ({ id, label, needs_approval })), later: ["Research This", "Verify These Claims", "Convert This", "Have The Council Review This"] })
      : call("POST", "/api/ual/offer", { capture }),
    // The shelf (core/shelf.py, UI-4): what's on it, and several entries used together as one selection.
    // Plans across apps (core/step_plans.py, UI-7): the open plans and their steps.
    // The specialists' roster (core/specialist_roster.py): standing, model and bench of each, and the planned ones.
    specialistRoster: () => demo ? Promise.resolve({ specialists: [], planned: [], counts: {} }) : call("GET", "/api/specialists/roster"),
    stepPlans: () => demo ? Promise.resolve({ open: [], finished: [] }) : call("GET", "/api/steps"),
    shelf: () => demo ? Promise.resolve({ entries: [], keep_days: 7 }) : call("GET", "/api/shelf"),
    shelfUse: (which, action_id) => demo ? demoOnly() : call("POST", "/api/shelf/use", { which: which || [], action_id: action_id || "" }),
    ualRun: (action_id, capture) => demo ? demoOnly() : call("POST", "/api/ual/run", { action_id, capture }),
    propose: (kind, params) => demo ? demoOnly() : call("POST", "/api/actions/propose", { kind, params: params || {} }).then(shown),
    // WP-02: an approval names the card this page was shown (its binding), so it's for that card and nothing else.
    approve: (id, fromNowOn) => demo ? demoOnly() : call("POST", "/api/actions/" + id + "/approve?"
      + new URLSearchParams(Object.assign(fromNowOn ? { from_now_on: "true" } : {}, bindings[id] ? { binding: bindings[id] } : {}))),
    reject: (id) => demo ? demoOnly() : call("POST", "/api/actions/" + id + "/reject"),
    undo: (id) => demo ? demoOnly() : call("POST", "/api/actions/" + id + "/undo"),
    onChange,
    // Talk (H-0009's TODO for claude): one Assistant turn, the same
    // engine path as the phone's chat (POST /api/voice/text). Any change
    // MIA makes in a turn is recorded and undoable like everything else.
    // Voice (the phone's path): a mono 16-bit WAV in, MIA's reply (and her
    // spoken reply as WAV, when voice is set up on her computer) out.
    // opts.split (brainstorm 1.1(c)): the reply's first part comes voiced, the rest as `audio_rest_text` for the page
    // to voice while it plays (web/shell.js playReply), so her first words come sooner.
    voice: (wavBlob, opts) => demo ? Promise.reject(new MiaError(400, "Voice needs MIA running — this is the placeholder demo."))
      : (async () => {
        if (!token) throw new MiaError(401, "Not signed in.");
        const response = await fetch("/api/voice/turn" + (opts && opts.split ? "?split=1" : ""), { method: "POST", body: wavBlob,
          headers: { Authorization: "Bearer " + token, "Content-Type": "audio/wav" } });
        const data = await response.json().catch(() => ({}));
        if (!response.ok) throw new MiaError(response.status, data.detail || response.statusText);
        return data;
      })(),
    talk: (text) => demo ? Promise.reject(new MiaError(400, "Talk needs MIA running — this is the placeholder demo."))
                         : call("POST", "/api/voice/text", { text }),
  };
})();
