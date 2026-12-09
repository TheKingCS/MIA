# MIA as his Windows app

DEC-0309 (2026-12-09). Zac: "I need is for MIA to be usable to me now without the full OS. Like everything that we
are building with the OS but as the MIA app I am able to run on my Windows PC (And this can use my whole PC)."

MIA already runs on Windows: the window opens on her web front end (DEC-0124), and her engine, tools, model and data
are the same everywhere. What MIA OS adds on Plasma is a desktop layer (docs/mia_os/MIA_OS_DESKTOP_BUILD_PLAN.md,
the hands plan for windows and controls). This plan gives the Windows app the same layer through Windows' own parts,
so everything built in her core shows up in both.

| MIA OS (Plasma) | Windows app | Stage |
|---|---|---|
| Her orb and status in the panel | Her icon in the tray, with its menu | W1 (built) |
| Notifications in Plasma's tray, with "Open" | Windows notifications; a click opens her Notifications page | W1 (built) |
| Starting with his session | Starting when he signs in (his own Run entry), into the tray | W1 (built) |
| "Ask MIA" from the start menu's search | A global hotkey, Ctrl+Alt+Space by default | W1 (built) |
| Closing a window keeps her running | Closing her window hides it to the tray; Quit MIA ends her | W1 (built) |
| The Today card on the desktop | A small Today window (her greeting, what's due, what's next) | W2 (built) |
| Her areas as apps (pin, search, Alt+Tab) | Start menu shortcuts that open each area | W2 (built) |
| Windows and controls (KWin scripts, AT-SPI) | UI Automation: list, focus, move, close windows; press buttons | W3 |
| Reading the screen | Already works on Windows | done |
| Updates that roll back by themselves; carrying her on the drive | Not on Windows: MIA OS only | n/a |

## W1: built 2026-12-09

- `core/windows_desktop.py`: whether the tray runs (`wanted`: Windows, `windows.tray`, never kiosk), the hotkey as
  RegisterHotKey reads it (`parse_hotkey`), and the sign-in start (`--background`, pythonw, his own
  `HKCU\...\Run` value "MIA": no administrator).
- `gui/windows_tray.py`: the tray icon and menu (Open MIA, Ask MIA, Notifications, Start when I sign in, Quit MIA),
  Windows notifications for `notification.created` while her window isn't the one he's using, the hotkey through a
  native event filter, and close-to-tray.
- `core/application.py`: makes the tray at the start of `run()`; at a sign-in start every screen (the splash
  skipped) is held until he opens her from the tray.
- `modules/web_home`: `open_talk()` and `open_page()` for the tray and the hotkey.
- Settings (config/default_config.json): `windows.tray`, `windows.ask_hotkey`, `windows.close_to_tray`.
- Tests: tests/test_windows_desktop.py; its last test builds the real tray on the Windows CI runner, registers the
  hotkey and posts a WM_HOTKEY to check a press reaches Ask.

To try on the PC: start MIA as usual; her icon is in the tray (it may be in the overflow "^" at first: drag it out).
Press Ctrl+Alt+Space from any program; close her window and see she keeps running; tick "Start when I sign in" and
sign out and in.

## W2: the Today window and Start menu entries

Built 2026-12-09:
- **One MIA, found again**: the running copy listens on a local channel (a named pipe only his account can open, one
  per data folder); a second launch (the MIA shortcut, a Start menu area, `main.py --ask`, `main.py --page <page>`)
  hands its request there and quits, so her window comes forward instead of the "MIA is already running" box.
- **Start menu**: her 19 areas (core/web_areas.AREAS) as shortcuts in his Start menu's "MIA" folder, each opening
  her window on that area; rewritten only when the set of areas changes.

- **Today** (gui/windows_today.py): MIA OS's Today card (core/desktop_today.py: greeting, date, weather, what
  needs him, what's next, the greenhouse) in a small window above the tray, from the tray menu's "Today", and for 30
  seconds at a sign-in start when something needs him; a click opens her Home.

## W3: windows and controls through UI Automation (after W2)

The Windows half of the hands plan (DEC-0305): list his windows, focus, move, minimise and close them, and press a
named button in another program, through Windows' UI Automation (comtypes, or pywinauto's UIA backend). Every one
is a tool with a tier in its app's manifest and a card for anything that changes something, the same as MIA OS's.
