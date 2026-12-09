# MIA OS: the desktop build plan (DEC-0304)

*Written 2026-12-07 by Claude (Opus), on Zac's go ("yes start the desktop build plan"). The look it builds is the
clickable mockup he approved: https://claude.ai/artifact/MzBQM21UzP6WPy8UhSgueH ("The mockup looks so freaking
good").*

## 1. What he asked for

> "I want MIA to function as a normal OS with a desktop, file system, taskbar, etc but be integrated with all the AI
> features. It should have the Aquatic look but kind of be based on a windows or Mac os as far as function."

He then chose **Windows-like** (a taskbar along the bottom with a start menu) and **both, switchable** (a normal
desktop every day, and today's full-screen MIA as a mode he goes into and comes back from). DEC-0304 records it and
amends DEC-0227.

## 2. The approach in one paragraph

MIA OS is already Fedora's KDE desktop (Kinoite, DEC-0189) with MIA added as ordinary files. KDE Plasma already does
everything a normal OS desktop does: a taskbar, a start menu (Kickoff), windows, a file manager (Dolphin), a system
tray, notifications and search (KRunner). So we **don't write a desktop**: we dress Plasma in the Aquatic look and
plug MIA into the places Plasma already lets programs plug in: a taskbar widget for her orb, a search runner for the
start menu, desktop entries for her apps, the standard notification service, Dolphin's menus and places, and a
global shortcut for full-screen MIA. Every one of those is a supported, documented extension point, so an update to
Plasma doesn't break her. Nothing is forked or patched.

## 3. What exists to build on (checked in the code, 2026-12-07)

| Piece | Where | What it does now | What changes |
|---|---|---|---|
| Her runtime as a user service | `os/files/mia-runtime.service`, `core/core_runtime.py` | Runs her engine and web server, tells systemd when it's ready | Nothing; it gains a D-Bus service (D2) |
| The session file | `core/desktop_session.py` | Tells the desktop where her server is and holds a sign-in token, owner-only, in memory | Read by the desktop companion (D2) instead of only the shell |
| Her full-screen shell | `gui/os_shell.py`, `os/files/mia-shell` | Her web front end in one frameless full-screen window; the "MIA is starting" and recovery pages | Becomes the full-screen **mode**, opened from the desktop (D7) |
| Her own session | `os/files/mia-session`, `os/files/mia.desktop` | KWin with her shell as the one client; Plasma a separate login choice | The login's default becomes Plasma with MIA built in (D7) |
| Linux apps in MIA | `core/linux_apps.py` | Lists the computer's apps and opens System Settings pages from MIA | Unchanged; the other direction (her apps in the start menu) is D4 |
| Her apps | `apps/<id>/manifest.json` (58) | Each app's name, icon, page and tools | The source for her start-menu entries (D4) |
| Her look | `core/themes.py` (Aquatic is `DEFAULT_THEME`), `web/tokens.css` | The theme's colours as tokens | The source for Plasma's colour scheme, so there is one look, not two (D1) |
| Her notifications | `core/notification_manager.py`, `core/communication_gate.py` | Kept and shown in her own pages | Also sent to the desktop's notification service (D5) |
| The VM test | `.github/workflows/mia-os-vm.yml` | Installs the image, boots it, screenshots her session under KWin | Gains a Plasma session screenshot and checks for each stage |

## 4. The stages

Each stage is built and tested in the VM before the next. Each ends with a VM screenshot added to the test's
artifacts, so Zac sees it without being at the PC. A **pure** part (generators, matching) is unit-tested on any
machine, in the normal suite; a **desktop** part is checked in the VM.

### D0. Spike: confirm the extension points on Fedora 45's Plasma (in the VM, about a day)

Before building, prove each assumption in a throwaway test, and write down what was found:
1. A **Plasma theme with blur**: panels and popups translucent with the background blurred (KWin's blur effect,
   which honours a theme's translucent backgrounds). This is the glass.
2. A **taskbar widget (plasmoid) in QML** that can call a session D-Bus service and receive its signals: the orb's
   link to her. If QML D-Bus isn't available on this Plasma, the fallback is the widget reading her presence from a
   small local file the companion keeps up to date.
3. A **KRunner D-Bus runner** (a `.desktop` file with the DBus API, no compiled plugin): her search in the start menu.
4. **One taskbar icon per MIA app**: each app window has its own Wayland app id, so the taskbar groups and pins them
   like normal apps. If one process can't give its windows different ids, each app opens as its own small process.
5. A **global shortcut** registered for full-screen MIA (KGlobalAccel).
6. The **default layout script** in a global theme sets the bottom panel for a new user.

The spike's result decides the small details of D1 to D7; anything that fails is said to Zac with its fallback before
that stage is built.

#### D0 results (2026-12-07, four runs on GitHub, `.github/workflows/mia-os-desktop-spike.yml`)

Checked inside the pinned Kinoite base image (`os/poc/desktop/spike.sh`), Plasma 6.8.3, KWin 6.8.3, Qt 6.11.2,
without a screen: what's installed and where, plus two working calls on a real session bus.

| Assumption | Result |
|---|---|
| 1. Glass: KWin's blur effect | **yes**, built in |
| 2. Orb widget: QML plasmoids, kpackagetool6, Plasma's QML D-Bus module | **yes, installed**; the live QML call **not yet proven**: the module loads, but with no Plasma session running the call never answered in 20 seconds |
| 2. MIA's D-Bus service from PySide6 (`org.mia.Desktop`) | **yes, working**: registered on the session bus and answered a call from another program ("pong from MIA") |
| 3. KRunner D-Bus runners | **yes**: Plasma ships 5 of its own in `/usr/share/krunner/dbusplugins` |
| 4. One taskbar icon per app | **yes**, one process per MIA app window (decided; the toolkit sets the app id) |
| 5. Global shortcut (KGlobalAccel) | **yes**, kglobalacceld 6.8.3 installed |
| 6. Default layout script | **yes**: Fedora's global theme has one to copy |
| Theme tools (`plasma-apply-lookandfeel`, colour scheme, desktop theme, wallpaper) | **yes**, all four |
| Dolphin service menus | **yes**, folder present |
| Login screen | **plasma-login-manager** (not SDDM): D1's login look targets it |
| Fonts | **yes**: Inter and JetBrains Mono from Fedora's own packages |

What changes: nothing in D1 to D7's shape. Two details:
- **D1** themes the login screen through plasma-login-manager, not SDDM.
- **D2** first tries the QML D-Bus call inside the VM's real Plasma session. If it still doesn't answer, the
  fallback (above) is used: the companion keeps her presence in a small file the widget reads, and a click runs
  `gdbus call ... org.mia.Desktop.ToggleTalk` through the widget's command data source. The service side is
  already proven.

### D1. The Aquatic look on the whole desktop

- `core/kde_theme.py` **generates** Plasma's files from `core/themes.py`'s Aquatic tokens: a colour scheme
  (`MIAAquatic.colors`), a Plasma desktop theme (panel, popup and dialog backgrounds: graphite glass, a thin light
  edge, the cyan accent), window title bars, and the wallpaper (the mockup's dim room, cyan and violet light, a faint
  grid). Generated, never hand-copied, so a change to Aquatic is one change. Its generator is unit-tested (every
  colour comes from a token; text meets 4.5:1 on its panel, as `tests/test_appearance.py` checks for the web).
- A **global theme** (`org.mia.aquatic`) bundles them with the **default layout**: the taskbar along the bottom
  (start button, MIA's orb, the search box, pinned apps: Files, Browser, Homestead, Finances, Terminal; the tray with
  "needs you", Wi-Fi, sound, clock), icons-only task manager, desktop icons for the eight destinations (Dashboard, Home, Garage, Finances, Health and Fitness, AI Tools, Missions,
  Settings: question 4), plus Trash; more can be added later.
- The **login screen** (SDDM) and the **start-up splash** in the same look, with her orb.
- Installed in the image (`os/Containerfile`) and set as the default for a new account; he can still change any of
  it in System Settings like any KDE user.
- Fonts: the theme's Segoe UI Variable stack isn't on Linux; Inter (Fedora-packaged) stands in, JetBrains Mono for
  the small labels, as the mockup uses.
- **Done when:** the VM's Plasma session screenshot looks like the mockup's desktop with no MIA running yet.

#### D1 progress (2026-12-07)

Built: `core/kde_theme.py` generates the colour scheme, the glass desktop theme (nine-part frames with blur masks;
taskbar in the primary tier, popups and tooltips in the floating tier), the dim-room wallpaper, and the global
theme `org.mia.aquatic` with its bottom taskbar (start menu, icons-only task manager with Files and Terminal pinned,
tray, clock), into `os/plasma/`; `tests/test_kde_theme.py` keeps the committed files equal to what it makes, every
colour from a token or a meaning colour, every text pair at 4.5:1. The image installs them and makes them the default
for a new account (`/etc/xdg`, read before Fedora's own profile, which sets nothing there: checked), with Inter and
JetBrains Mono.

Checked in the base image (`os/poc/desktop/look.sh`): Plasma's own tool accepts the global theme and the desktop
theme; the wallpaper is packaged as Fedora's own are; Inter is installed. A headless Plasma session in a container
runs (KWin needs its CAP_SYS_NICE) but crashes when a screenshot is taken, so the screenshot comes from the VM test's
real Plasma login (`mia-os-vm.yml`, shot "5-plasma").

Left in D1: the login screen (plasma-login-manager, D0) and the start-up splash in the same look. Her orb is D2's;
her apps' launchers and the eight desktop icons are D4's (they open her app windows, which D4 makes).

### D2. MIA on the taskbar: the orb and the Talk panel

- **The desktop companion** (`gui/desktop_companion.py`), started with his session: a small Qt program that reads
  the session file, owns MIA's desktop windows (the Talk panel, her app windows, full-screen mode) and offers the
  session D-Bus service `org.mia.Desktop`: `ToggleTalk()`, `OpenApp(id)`, `FullScreen(on)`, `Ask(text)`, and the
  signal `PresenceChanged(state, words)` (from `/api/live`'s presence events, `core/orb_state.py`). One owner of
  her windows, so the runtime stays a background service.
- **The orb widget** (`os/plasma/org.mia.orb/`, QML): her orb beside the start button, in her live state (idle,
  listening, thinking, "needs you"), from `PresenceChanged`. Click: `ToggleTalk()`. Its look is the mockup's.
- **The Talk panel**: her existing Talk page (`web/`) in a frameless glass window on the right edge, above the
  taskbar, the mockup's layout (orb, the conversation, suggestions, the input and microphone). Closes on Escape or a
  click outside. "Hey MIA" opens it too (her voice already listens; it now calls `ToggleTalk()`).
- **What she can see:** nothing on the screen by default. "Share this window" is explicit, shown and revocable
  (DEC-0230), as the panel's line in the mockup says.
- **Done when:** in the VM, clicking the orb opens Talk, a question gets her answer, and the orb shows "thinking"
  while she works.

### D3. Search: the start menu asks MIA

- **A KRunner runner** (`org.mia.search`, D-Bus, served by the companion): the start menu's and KRunner's search
  includes her: her apps by name, her own records through `core/search_manager.py`'s providers (a bill, a plan, a
  recipe, a person), and an "Ask MIA: …" line that opens Talk with the words. Each result says what it is and where
  it opens. Search never changes anything (DEC-0229): running a result only opens it.
- The **matching** (which results, in what order, at most how many) lives in core (`core/desktop_search.py`), pure
  and unit-tested; the runner only passes words in and results out.
- **Done when:** in the VM, typing "coop" in the start menu shows the coop plan from MIA beside any file named coop.

### D4. Her apps as real windows in the start menu

- **Desktop entries generated from the app manifests** (`core/desktop_entries.py` writes
  `~/.local/share/applications/org.mia.<id>.desktop` at sign-in, and removes ones for apps that are gone): name,
  icon (from `web/icons.js`'s set, exported as SVG), category "MIA", and `Exec` that asks the companion to
  `OpenApp(<id>)`. So the start menu, KRunner and the taskbar treat her apps like any app: pin them, search them,
  Alt+Tab to them.
- **Each app opens in its own window** (her app's web page in a Qt WebEngine view, the Aquatic title bar, its own
  taskbar icon), not a tab inside a single MIA window. Remembering size and place is KWin's, as for any window.
- Apps that only exist on the old Qt desktop stay where they are (the "PC-only apps" link), until they have web
  screens.
- **Done when:** in the VM, Homestead and Finances open from the start menu as two windows with their own taskbar
  icons, and closing one leaves the other.

#### D2 to D4 progress (2026-12-07)

- **D2, the companion** (`gui/desktop_companion.py`, autostarted in his Plasma session): `org.mia.Desktop` with
  `Ping`, `OpenPage(page)`, `Ask(words)` and `ToggleTalk()`. Talk is her own Talk (`?talk=` opens it with the words,
  `web/shell.js`) in a narrow frameless panel at the right edge. Only her own pages open; others go to his browser.
  Checked in the base image: every call works, her pages load with the token kept out of the requests, an outside
  address is refused, and a second companion steps aside. The orb widget (`org.mia.orb`, from core/kde_theme.py) is
  on the taskbar. **2026-12-08:** the companion follows her live stream (`/api/live`'s presence events,
  `LiveReader`) and offers `Presence()` and the `PresenceChanged(state, words)` signal ("off" while her runtime isn't
  there, the stream tried again every 5 s); the orb asks `Presence` each second (Plasma's command data source can't
  hear a signal) and breathes faster while she works, turns amber when something needs him, grey when she's off,
  with the words in its tooltip. Checked against a fake stream on a real session bus (gdbus): every change
  signalled, "off" when the stream ended, back when it reopened. **Left:** seeing the orb change in real Plasma
  (the VM's D9 or the USB stick).
- **D3, search** (`core/desktop_search.py`, `/api/desktop/search`, `os/files/mia-krunner`): matching in core; the
  runner is a KRunner D-Bus runner on Fedora's own Python, started by D-Bus on the first search. Checked in the base
  image: Fedora ships its D-Bus library, it answers through KRunner's interface signed in, says nothing when she
  isn't running, and refuses outside addresses. **Left:** "coop in the start menu" in the VM.
- **D4, apps as windows** (`core/desktop_entries.py`, `gui/app_window.py`, `os/files/mia-open`): an entry per
  destination, subdashboard and app (115 for a new account), with her icons (62 exported from `web/icons.js` by
  `core/kde_theme.py`; apps without their own drawing use her orb's); each opens as its own process with app id
  `org.mia.<id>`, so it has its own taskbar icon. Her runtime writes the entries when it serves his desktop, and
  puts the eight destinations on his desktop once (a deleted icon stays deleted). **Left:** the VM check (two app
  windows with their own icons).

### D5. One notification history

- Her messages that already pass her gate (`core/communication_gate.py`) **also** go to the desktop's standard
  notification service, so they pop up and sit in Plasma's tray like any app's, with her icon, and a "Why?" action
  that opens her reason (the history page's). Replies to what he just did, alarms and low battery stay direct, as
  now.
- Other apps' notifications stay Plasma's own; her Notifications page shows both in one list where the desktop
  allows reading them (DEC-0232). If it can't be read, her page says so rather than pretending.
- The tray's "2 need you" chip is the orb widget's second part: her count of what needs him, a click opens Talk on
  them.
- **Done when:** in the VM, a test notification from her appears in Plasma's tray and its "Why?" opens her page.

### D6. Files: the file manager knows MIA

- Dolphin is the file manager (the mockup's Files window). MIA's own folder is a **Place** in its sidebar
  ("MIA · Kept").
- **Right-click menus** (Dolphin service menus): "Ask MIA about this" (opens Talk with that file shared, explicitly),
  "Keep in MIA" (files it as her Files page does), "Read this receipt" for a picture or PDF (her existing receipt
  reading, waiting for his yes as it does now).
- The mockup's "Ask MIA about this folder" box and MIA's note inside the window are the **one part Dolphin can't do
  as drawn**: a program can't be drawn inside another program's window. The service menu does the asking; her note
  ("the coop plan's material list is out of date") comes as a notification instead. Said here so it's no surprise.
- **Done when:** in the VM, right-clicking a PDF and choosing "Ask MIA about this" opens Talk with it shared.

### D7. The switch: desktop every day, full-screen MIA one press away

- The **login's default becomes Plasma with MIA built in** (her runtime and the companion start with the session).
  The old MIA-only session stays as a second login entry, "MIA (full screen)", as a fallback while this settles
  (question 1).
- **Full-screen MIA** is `gui/os_shell.py` shown over the desktop: from the start menu's "Full-screen MIA" button,
  the orb's menu, a keyboard shortcut (question 2) or "MIA, full screen". "Back to the desktop" (or the shortcut, or
  Escape held) closes it; the desktop and its windows are exactly as left.
- His second monitor's ambient view (DEC-0231) keeps working in both.
- **Done when:** in the VM, the shortcut opens full-screen MIA and "Back to the desktop" returns to the open windows.

#### D5 to D7 progress (2026-12-07)

- **D5, notifications** (`core/desktop_notify.py`): every notification she raises (`notification.created`, so only
  what passed her gate or is a direct reply, alarm or warning) is also posted to Plasma's notification service, by
  `gdbus` from her runtime: through the companion's `Notify(title, message, id)`, which adds "Open" and "Why?" (both
  open her Notifications page; the companion watches the desktop's `ActionInvoked` with `gdbus monitor`, since
  PySide6's D-Bus can't send the unsigned numbers Notify needs), else straight to the desktop without actions.
  **Left:** reading other apps' notifications into her page (DEC-0232), the "2 need you" chip, and the VM check.
- **D6, files** (`os/files/mia-file`, `os/files/org.mia.servicemenu.desktop`, `os/files/org.mia.receipt.desktop`,
  `core/desktop_places.py`): "Ask MIA about this" saves the file in his MIA files and opens Talk asking her to read
  it (a new `read_my_file` tool, observe tier, the text framed as outside text); "Keep in MIA" saves it there;
  "Read this receipt" (pictures and PDFs only) sends it to her inbox, which waits for his yes as before. Her folder
  is a Place named "MIA · Kept", added to his Places file by her runtime once Plasma has made that file (on the very
  first login it appears from the next one, so Plasma's own default Places aren't lost). Checked in the base image
  by `os/poc/desktop/files.sh`. **Left:** the VM check (right-click a PDF).
- **D7, the switch** (`os/files/mia-login.conf`, `os/files/mia-fullscreen`, `os/files/org.mia.fullscreen.desktop`,
  `os/files/kglobalshortcutsrc`, `gui/os_shell.py --over-desktop`): the login's default is Plasma; "MIA (full
  screen)" stays as the second entry (Zac, question 1). Meta+M (question 2) toggles full-screen MIA over the
  desktop; its "Back to the desktop" button or Ctrl+Escape closes it; "full screen" by voice (`full_screen_mia`)
  and the orb's right-click menu do the same. **Login manager:** Fedora's `/etc/plasmalogin.conf` has no `DefaultSession`
  key; the spike read the greeter's own names from its binaries (UTF-16 strings, 2026-12-07): it reads
  `/usr/lib/plasmalogin/defaults.conf` then `/etc/plasmalogin.conf.d/`, and `[Greeter] PreselectedSession` and
  `WallpaperPluginId`. `mia-login.conf` now sets those, and her wallpaper on the login screen (D1's login look;
  its colours come from the /etc/xdg defaults). **To check:** the VM's login screenshots and which session a new
  account lands in. **Left:** that, and the VM check (D9's checks are in
  `mia-os-vm.yml`).
- **D8** (`core/desktop_today.py`, `/api/desktop/today`, `os/files/mia-today`, the `org.mia.today` and
  `org.mia.status` widgets, `core/kde_sounds.py`): the Today card at the desktop's top right, the taskbar line ("2
  need you", the greenhouse), and her sounds as the desktop's sound theme "mia", rendered at image build. Both
  widgets install as Plasma packages in the base image. **Left:** the login screen's look (the spike now reads what
  plasma-login-manager's greeter and wallpaper tool look for) and the VM check.

### D8. The finishing touches from the mockup

- The **"Today" card** on the desktop: a desktop widget showing her greeting, what needs him and the night's
  weather warning, from `/api/ambient` (`core/ambient.py`), so nothing new is worked out for it.
- The **status line** on the taskbar's left (the greenhouse's temperature, "fish fed"): her one-line status from the
  greenhouse link, left out when there's none.
- **Sounds**: her interface sounds (WP-06) as the desktop's sound theme for her events.

### D9. Acceptance in the VM, then on his hardware

- The VM test gains a **Plasma session screenshot** for each stage and checks for: the theme in use, the orb widget
  loaded, the runner answering on D-Bus, her desktop entries present, a notification delivered, full-screen mode in
  and out.
- **First VM run with the checks (47822479104, 2026-12-07)**, in the real Plasma session: yes for the look
  (org.mia.aquatic), the sound theme "mia", the widgets in the layout, the companion on D-Bus, 115 app entries, the
  8 desktop icons, both service menus, a notification and an app window. No for: the search runner and the Today
  card (nobody was signed in on the test machine, so both rightly answered nothing: the next run signs in a made-up
  person, `os/poc/vm/test_person.py`); her Place (his Places file only appears once Dolphin first runs: her runtime
  now looks again every 30 seconds, `Runtime._keep_place`, and the check opens Dolphin first); full screen in and
  out (the check's own `pgrep -f` pattern was in its command line, so `mia-fullscreen`'s `pkill -f` killed the
  check: the pattern is now `gui.os_shel[l]`). The screenshot step failed (no ImageMagick on the runner), so the
  shots go into the log as they are. Plasma's desktop 8 s after login; the login conf with `PreselectedSession` read.
- **Second VM run (47951117974, 2026-12-08), after those fixes:** 13 of 14 yes. Now yes: the search runner
  (answered "Garage"), the Today card (greeted the made-up person), full screen in and out, and every check from the
  first run; the first-boot setup user no longer holds her port (her companion starts only for a real person, K-0548),
  and the whole suite passed inside the image (10313). **Still no: her Place**: his Places file was never made in
  the 10 seconds Dolphin was given, so there was nothing to add her folder to. Her code waits for that file on
  purpose (writing it first would leave out Plasma's own Places). The check now gives Dolphin 25 seconds, ends it
  gently and prints what it said. The run's last step (two broken updates rolling back) was cut off at the job's
  4-hour limit, after every D9 step.
- **Third VM run (48007097230, attempt 2), all 14 yes:** her Place too ("MIA · Kept" in his Places once Dolphin had
  25 seconds to make the file). Its suite inside the image found four tests broken by the day's chat work (a stand-in
  conversation without a project, two new sealed files missing from the retention registry, the frame's exports
  check, and the runtime's no-Qt check, whose reason the log cut off): fixed, and the suite step now prints each
  failure's error lines.
- **Fourth VM run (48012729857), 13 of 14 yes:** the runtime's no-Qt check passed (it was the earlier run's chance),
  and the suite was 10348 passed, 1 failed: the printer test raced the simulated printer, which answered a stop before
  its report said so (core/bambu_sim.py now sends the report first). Her Place said no because Dolphin never started
  (empty log, no process): the check now launches it detached up to three times, waits for Plasma's Places file, and
  keeps Dolphin's exit code.
- **Fifth VM run (48048618161), all green:** all 14 D9 checks yes, and the suite inside the image 10349 passed,
  0 failed. D9's checks are done in the VM; what's left of it is on his PC.
- **But the screen never showed Plasma's desktop** (found reading the shots, 2026-12-08): from the Plasma login on,
  every shot is one frame, black with the pointer (48012729857) or her splash stuck near its end (48048618161), even
  with full-screen MIA and an app window open, while MIA's own session's shots change. The checks read Plasma's files
  and D-Bus, which work, so they didn't see it. The VM test now waits for the splash to start and end, takes a later
  shot, and prints plasmashell's and KWin's errors and how KWin draws. Find the cause before calling D9 passed.
- **Sixth VM run (48055520760, out of time after the D9 checks):** KWin composites (OpenGL ES on llvmpipe); Plasma's
  KWin took `wayland-1`, because MIA's session had left `wayland-0`, and the test sent its windows to `wayland-0`:
  Dolphin aborted there (exit 134, so her Place's no was the test's) and no window could show. Only the test named
  that display. The test now runs windows with the session's own display (`/var/tmp/in-plasma`), prints the login
  sessions and the active console, and activates his Plasma session if it isn't the active one (the frozen frame's
  likeliest cause), with a shot after. The job may now take 350 minutes.
- **Seventh VM run (48101350228), all 14 yes, suite 10349 passed:** with windows on Plasma's display her Place passed
  by itself (Dolphin ran first try). The frozen screen's cause: his Plasma session was "closing" and inactive, its
  splash frozen at 2 of 6 (5 of 6 the run before), KWin and plasmashell still running as his services; activating it
  changed nothing. Likeliest: the test ends his MIA session (`loginctl terminate-user`) and restarts the login
  manager in the same breath, so the ending catches the new session's start. The test now waits for his MIA session
  to end first, and prints the session's processes and the login manager's and startplasma's journals.
- **Eighth VM run (48154618218), all 14 yes, the cause found:** his new Plasma session was active but held only the
  login helper and startplasma; the KWin and plasmashell running were older, his user services from a Plasma login
  the test never meant: its autologin has `Relogin=true`, so ending his MIA session with the login manager running
  logged him straight back in, into Plasma, and the restart after killed that session but not its services (his
  user manager lingers), which the next startplasma reused without the screen. Only the test switches sessions this
  way. It now stops the login manager, ends his sessions, and starts it again. Its five suite failures were tests
  that read today's date when loaded (the suite crossed midnight): each now reads it when it runs.
- **Ninth VM run (48193151401): D9 passes, on screen too.** His MIA session ended in 1 s with no KWin or
  plasmashell left, the splash showed and was gone in 13 s, all 14 checks yes and the suite inside the image passed
  (10349). The shots show Plasma's desktop in the Aquatic look: her icons and panel, full-screen MIA over it, the
  Garage in its own window. One thing on screen she didn't put there: Fedora's Welcome Center at the first login,
  now off at login in the image (he can still open it from the start menu). Run 48242414863 (all 14 yes, suite
  10349) still showed it: Plasma starts it from a kded module, not the autostart file first tried; the module is now
  turned off in /etc/xdg/kded5rc and the test prints whether it showed.
- **Tenth VM run (48287529949): all 14 yes, suite 10349, Welcome Center not shown;** the desktop is clean. Its shot
  showed one more thing: the Today card said "MIA isn't running yet" while she was up (Plasma draws it before her
  runtime starts and it re-read only every five minutes). The card and the status line now ask every 15 s until she
  first answers.
- On his PC: **before the SSD**, optionally from the USB stick (question 3); **with the SSD**, as part of MV-01, the
  install the rest of the foundation already plans.

## 5. Order and size

| Stage | Needs | Rough size | Zac needed? |
|---|---|---|---|
| D0 spike | the VM | 1 session | no |
| D1 the look | D0 | 1 to 2 sessions | look at the screenshot |
| D2 orb and Talk | D0 | 2 sessions | no |
| D3 search | D2 | 1 session | no |
| D4 apps as windows | D2 | 1 to 2 sessions | no |
| D5 notifications | D2 | 1 session | no |
| D6 files | D2 | 1 session | no |
| D7 the switch | D2, D4 | 1 session | questions 1 and 2 |
| D8 touches | D1, D2 | 1 session | no |
| D9 acceptance | all | 1 session, then his PC | the USB or the SSD |

D1 and D2 can go in either order after the spike; D3 to D6 in any order after D2. Muse is asked to review D1's look
(her role, `docs/COLLABORATION.md`) before D8.

## 6. What doesn't change

- **Windows today**: his current PC keeps running MIA as it does (the desktop app opening on the web front end,
  DEC-0124). This plan is MIA OS only.
- **The phone, the glasses and MIA Pocket**: untouched; they talk to the same runtime.
- **Her safety rules**: approvals, grants (DEC-0156), the browser gate, the communication gate, sealed data: the
  desktop reaches her only through her existing server and actions, never around them. The companion runs as him,
  never root (DEC-0253); the system helper (FW-06) stays the only way to change the system.
- **Plasma itself**: unmodified Fedora packages; everything MIA adds is files and her own programs, so the image's
  updates and rollback (FW-04) work as before, and he can switch any of it off in System Settings.

## 7. Questions for Zac

**Answered (Zac, 2026-12-07: "Yes yes yes, and we can do the ones we have talked about like Dashboard, AI Tools,
Settings, Garage, Home, Finances, Health and Fitness, and Missions and we may add more later"):** 1, keep the old
full-screen-only login as a second choice; 2, Meta+M; 3, yes, MIA OS on the USB stick after the graphics card test;
4, the desktop icons are the eight destinations (DEC-0153: Dashboard, Home, Garage, Finances, Health and Fitness, AI
Tools, Missions, Settings), each opening its destination as a window, with more added later. D1's layout and D4's
entries follow that.

The questions as asked:

1. **The old full-screen-only session:** keep it as a second login choice while the new desktop settles (my
   recommendation), or remove it?
2. **The full-screen shortcut:** which key? My suggestion is Meta+M (the Windows key and M); any free key works.
3. **Trying it before the SSD:** MIA OS can be installed onto the 512 GB USB stick itself and booted from it, so you
   see the real desktop on your PC without touching your Windows drive. It's slower than an internal drive, and it
   means the stick holds MIA OS instead of the Fedora live image for the graphics card test, so the test goes first.
   Want that once D7 is done?
4. **Desktop icons:** the mockup's five (Home, Homestead, Plans, Downloads, Trash), or a clean desktop?

## 8. Sources

DEC-0304 (this direction), DEC-0227 (amended), DEC-0183 (Aquatic), DEC-0189 (Kinoite), DEC-0229 to DEC-0233 (search,
context, modes, notifications, apps), `docs/mia_os/MIA_OS_DESKTOP_ARCHITECTURE.md`, the mockup above. KDE's extension
points named here (Plasma themes and global themes, plasmoids, KRunner D-Bus runners, desktop entries, Dolphin
service menus, KGlobalAccel, the freedesktop notification service) are standard and documented by KDE; which
versions Fedora 45 ships, and the exact behaviour of each, is what D0 confirms before anything depends on it.
