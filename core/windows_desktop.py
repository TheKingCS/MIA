"""
core.windows_desktop
======================

MIA as an app on his Windows PC, without MIA OS (Zac, 2026-12-09: "everything that we are building with the OS but as
the MIA app I am able to run on my Windows PC"; docs/mia_os/MIA_WINDOWS_APP_PLAN.md, stage W1). What MIA OS's desktop
gives her on Plasma (her tray presence, notifications, starting with his session, "Ask MIA" from anywhere), the
Windows app gives through Windows' own parts; the tray and the hotkey themselves are gui/windows_tray.py. This file
is the part that needs no window, so it tests anywhere:

- `wanted(config, platform)`: whether the tray runs (Windows, `windows.tray` on, never in kiosk mode);
- `parse_hotkey(text)`: "Ctrl+Alt+Space" as RegisterHotKey's (modifiers, virtual key), or None;
- `sign_in_command(python, main)`: what Windows runs when he signs in (pythonw, so no console, and `--background`,
  so she starts in the tray instead of opening her window over whatever he's doing);
- `starts_at_sign_in()` / `set_start_at_sign_in(on)`: that command as the "MIA" value under his own
  HKCU\\Software\\Microsoft\\Windows\\CurrentVersion\\Run (his account only, no administrator), through a `registry`
  object (winreg's few calls, `WinReg`) a test can replace;
- `background(argv)`: whether this start is the one at sign-in.

W2 (a second launch, Start menu entries):
- `launch_request(argv)` / `read_request(line)`: what a launch asks the running copy (`open`, `ask`, or
  `page <her page>`, from `--ask` and `--page <page>`), and that request read back, checked; `channel_name()` is the
  running copy's local channel (a named pipe, gui/windows_tray.py), one per data folder like core/instance_lock;
- `start_menu_links()` / `link_script(...)` / `write_start_menu(...)`: her areas (core/web_areas.AREAS) as shortcuts
  in his own Start menu's "MIA" folder, each opening her window on that area (`--page`), made by PowerShell's
  WScript.Shell as install.ps1 makes the MIA shortcut; rewritten only when the set of areas changed.
"""

from __future__ import annotations

import sys
from pathlib import Path
from typing import Optional

import hashlib
import subprocess

from core.logger import get_logger

log = get_logger(__name__)

RUN_KEY = r"Software\Microsoft\Windows\CurrentVersion\Run"
RUN_VALUE = "MIA"
BACKGROUND_FLAG = "--background"
DEFAULT_HOTKEY = "Ctrl+Alt+Space"

# RegisterHotKey's modifier flags; MOD_NOREPEAT keeps a held key from firing again and again.
MODIFIERS = {"alt": 0x0001, "ctrl": 0x0002, "control": 0x0002, "shift": 0x0004, "win": 0x0008, "meta": 0x0008}
MOD_NOREPEAT = 0x4000
NAMED_KEYS = {"space": 0x20, "enter": 0x0D, "return": 0x0D, "tab": 0x09, "esc": 0x1B, "escape": 0x1B,
              "backspace": 0x08, "insert": 0x2D, "delete": 0x2E, "home": 0x24, "end": 0x23, "pageup": 0x21,
              "pagedown": 0x22, "up": 0x26, "down": 0x28, "left": 0x25, "right": 0x27, "pause": 0x13,
              "scrolllock": 0x91, "`": 0xC0, "backtick": 0xC0, ";": 0xBA, "/": 0xBF, "\\": 0xDC, "'": 0xDE,
              ",": 0xBC, ".": 0xBE, "-": 0xBD, "=": 0xBB, "[": 0xDB, "]": 0xDD}


def wanted(config, platform: str = sys.platform) -> bool:
    """Pure logic. Whether MIA runs as a Windows app with her tray icon and hotkey: on Windows, with `windows.tray`
    on (the default), and never in kiosk mode (a full-screen kiosk has no desktop to sit in)."""
    if platform != "win32":
        return False
    return bool(config.get("windows.tray", True)) and not bool(config.get("system.kiosk_mode", False))


def parse_hotkey(text: str) -> Optional[tuple[int, int]]:
    """Pure logic. A hotkey as written in her settings ("Ctrl+Alt+Space", "Win+Shift+M", "Ctrl+Alt+F9") as
    RegisterHotKey's (modifiers with MOD_NOREPEAT, virtual-key code); None when it has no modifier (a bare key would
    be taken from every program), no key, more than one key, or a key it doesn't know."""
    parts = [p.strip().lower() for p in str(text or "").replace(" ", "").split("+")]
    if len(parts) >= 2 and parts[-1] == "" and parts[-2] == "":  # "Ctrl++": the plus key itself
        parts = parts[:-2] + ["="]
    mods, keys = 0, []
    for part in parts:
        if part in MODIFIERS:
            mods |= MODIFIERS[part]
        elif part:
            keys.append(part)
    if not mods or len(keys) != 1:
        return None
    key = keys[0]
    if len(key) == 1 and (key.isalpha() or key.isdigit()) and key.isascii():
        vk = ord(key.upper())
    elif key in NAMED_KEYS:
        vk = NAMED_KEYS[key]
    elif key.startswith("f") and key[1:].isdigit() and 1 <= int(key[1:]) <= 24:
        vk = 0x70 + int(key[1:]) - 1
    else:
        return None
    return mods | MOD_NOREPEAT, vk


def background(argv: list) -> bool:
    """Pure logic. Whether this start is the one at sign-in (`--background`): she starts in the tray, her window
    hidden until he opens it."""
    return BACKGROUND_FLAG in (argv or [])


def windowless_python(python: str) -> str:
    """Pure logic but for one file check. pythonw.exe beside the given python.exe when it's there (no console window
    at sign-in), else the python given."""
    path = Path(python)
    if path.name.lower() == "python.exe":
        quiet = path.with_name("pythonw.exe")
        if quiet.exists():
            return str(quiet)
    return str(path)


def sign_in_command(python: str, main: str) -> str:
    """Pure logic. What Windows runs when he signs in: her python and main.py, each quoted (paths with spaces), and
    `--background`."""
    return f'"{python}" "{main}" {BACKGROUND_FLAG}'


def this_command() -> str:
    """The sign-in command for this copy of MIA: this python (its windowless twin) and this checkout's main.py."""
    main = Path(__file__).resolve().parent.parent / "main.py"
    return sign_in_command(windowless_python(sys.executable), str(main))


class WinReg:
    """The three registry calls the sign-in start needs, on his own account's Run key (HKCU: no administrator, and
    nobody else's sign-in). Only on Windows; a test passes its own object with the same three methods."""

    def read(self) -> Optional[str]:
        """The "MIA" value under his Run key, or None."""
        import winreg

        try:
            with winreg.OpenKey(winreg.HKEY_CURRENT_USER, RUN_KEY) as key:
                return str(winreg.QueryValueEx(key, RUN_VALUE)[0])
        except OSError:
            return None

    def write(self, command: str) -> None:
        """Sets the "MIA" value under his Run key."""
        import winreg

        with winreg.CreateKey(winreg.HKEY_CURRENT_USER, RUN_KEY) as key:
            winreg.SetValueEx(key, RUN_VALUE, 0, winreg.REG_SZ, command)

    def delete(self) -> None:
        """Removes the "MIA" value under his Run key (nothing when it isn't there)."""
        import winreg

        try:
            with winreg.OpenKey(winreg.HKEY_CURRENT_USER, RUN_KEY, 0, winreg.KEY_SET_VALUE) as key:
                winreg.DeleteValue(key, RUN_VALUE)
        except FileNotFoundError:
            pass


def starts_at_sign_in(registry=None, command: Optional[str] = None) -> bool:
    """Whether Windows starts this copy of MIA when he signs in: the Run value is there and is this copy's command
    (one left by a copy that has moved doesn't count)."""
    registry = registry or WinReg()
    return (registry.read() or "") == (command or this_command())


def set_start_at_sign_in(on: bool, registry=None, command: Optional[str] = None) -> bool:
    """Starts this copy of MIA when he signs in (on) or stops it (off); True when it worked, False (logged) when
    Windows refused."""
    registry = registry or WinReg()
    try:
        if on:
            registry.write(command or this_command())
        else:
            registry.delete()
    except OSError as problem:
        log.warning("Couldn't %s MIA starting at sign-in: %s", "turn on" if on else "turn off", problem)
        return False
    log.info("MIA %s when you sign in to Windows.", "starts" if on else "no longer starts")
    return True


# -- W2: a second launch, and Start menu entries --------------------------------------------------------------------

PAGE_FLAG = "--page"
ASK_FLAG = "--ask"
REQUESTS = ("open", "ask", "page")
START_MENU_FOLDER = "MIA"


def safe_page(page: str) -> Optional[str]:
    """Pure logic. One of her own pages ("garage.html", "hub.html?area=garage"), or None for anything else (an
    address with a scheme, a path up or an absolute path, a script, a line break)."""
    page = str(page or "").strip()
    if (not page or "://" in page or ".." in page or page.startswith(("/", "\\")) or any(c in page for c in "\r\n\\")
            or page.lower().startswith(("javascript:", "data:", "file:"))):
        return None
    return page


def launch_request(argv: list) -> str:
    """Pure logic. What this launch asks of a copy of MIA that's already running: `ask` (--ask), `page <page>`
    (--page and one of her pages after it), else `open`."""
    argv = list(argv or [])
    if ASK_FLAG in argv:
        return "ask"
    if PAGE_FLAG in argv:
        at = argv.index(PAGE_FLAG)
        page = safe_page(argv[at + 1]) if at + 1 < len(argv) else None
        if page:
            return f"page {page}"
    return "open"


def read_request(line: str) -> tuple[str, str]:
    """Pure logic. A request read back from the channel as (kind, page): ("open", ""), ("ask", ""), ("page", page);
    anything else, or a page that isn't hers, is ("open", "")."""
    kind, _, rest = str(line or "").strip().partition(" ")
    if kind == "page":
        page = safe_page(rest)
        return ("page", page) if page else ("open", "")
    return (kind, "") if kind in REQUESTS else ("open", "")


def channel_name(data_dir: Optional[Path] = None) -> str:
    """The running copy's local channel name: one per data folder, so two checkouts on one PC never reach each
    other."""
    if data_dir is None:
        from core.data_root import DATA_DIR

        data_dir = DATA_DIR
    digest = hashlib.sha256(str(Path(data_dir).resolve()).lower().encode("utf-8")).hexdigest()[:12]
    return f"mia-{digest}"


def start_menu_links() -> list[tuple[str, str, str, str]]:
    """Her areas as Start menu shortcuts: (file name, name, line, page) for each of core/web_areas.AREAS, in its
    order."""
    import re

    from core import web_areas

    links = []
    for area in web_areas.AREAS:
        name = re.sub(r'[<>:"/\\|?*\x00-\x1f]', " ", area.name).strip() or area.id
        links.append((f"{name}.lnk", area.name, area.tagline, web_areas._page(area)))
    return links


def _ps(text: str) -> str:
    """Pure logic. A PowerShell single-quoted string (its only escape: a quote doubled), on one line."""
    return "'" + " ".join(str(text or "").split()).replace("'", "''") + "'"


def link_script(links: list, folder: str, python: str, main: str, icon: str) -> str:
    """Pure logic. The PowerShell that makes the Start menu folder hold exactly these shortcuts: its old .lnk files
    removed, then one per link, each running her python on main.py with `--page <page>`, her icon and line. Every
    value is a single-quoted string; nothing in a name or page is run."""
    lines = [f"$folder = {_ps(folder)}",
             "New-Item -ItemType Directory -Force -Path $folder | Out-Null",
             "Get-ChildItem -Path $folder -Filter *.lnk | Remove-Item -Force",
             "$shell = New-Object -ComObject WScript.Shell"]
    from pathlib import PureWindowsPath

    workdir = str(PureWindowsPath(main).parent)  # a Windows path, wherever this is worked out
    for file_name, _name, line, page in links:
        arguments = f'"{main}" {PAGE_FLAG} "{page}"'
        lines += [f"$link = $shell.CreateShortcut((Join-Path $folder {_ps(file_name)}))",
                  f"$link.TargetPath = {_ps(python)}",
                  f"$link.Arguments = {_ps(arguments)}",
                  f"$link.WorkingDirectory = {_ps(workdir)}",
                  f"$link.IconLocation = {_ps(icon)}",
                  f"$link.Description = {_ps(line)}",
                  "$link.Save()"]
    return "\n".join(lines) + "\n"


def start_menu_folder() -> Path:
    """His own Start menu's "MIA" folder (%APPDATA%\\Microsoft\\Windows\\Start Menu\\Programs\\MIA)."""
    import os

    return Path(os.environ.get("APPDATA", str(Path.home() / "AppData" / "Roaming"))) / "Microsoft" / "Windows" / \
        "Start Menu" / "Programs" / START_MENU_FOLDER


def write_start_menu(folder: Optional[Path] = None, run=None) -> bool:
    """Puts her areas in his Start menu's "MIA" folder, unless the shortcuts there are already exactly these; True
    when written. PowerShell gets the script on its input (nothing on a command line); a failure is logged."""
    folder = Path(folder or start_menu_folder())
    links = start_menu_links()
    there = {p.name for p in folder.glob("*.lnk")} if folder.is_dir() else set()
    if there == {link[0] for link in links}:
        return False
    root = Path(__file__).resolve().parent.parent
    script = link_script(links, str(folder), windowless_python(sys.executable), str(root / "main.py"),
                         str(root / "assets" / "mia_icon.ico"))
    run = run or subprocess.run
    try:
        result = run(["powershell", "-NoProfile", "-NonInteractive", "-ExecutionPolicy", "Bypass", "-Command", "-"],
                     input=script, text=True, capture_output=True, timeout=60)
    except (OSError, subprocess.SubprocessError) as problem:
        log.warning("Couldn't put MIA's areas in the Start menu: %s", problem)
        return False
    if getattr(result, "returncode", 1) != 0:
        log.warning("Couldn't put MIA's areas in the Start menu: %s", (getattr(result, "stderr", "") or "")[-300:])
        return False
    log.info("Put MIA's %d areas in the Start menu (%s).", len(links), folder)
    return True
