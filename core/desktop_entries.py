"""
core.desktop_entries
======================

Her destinations and apps as real apps on the MIA OS desktop (DEC-0304, docs/mia_os/MIA_OS_DESKTOP_BUILD_PLAN.md
D4): a freedesktop desktop entry for each, so the start menu, its search and the taskbar treat them like any app
(pin them, search them, Alt+Tab to them), and the eight destinations as icons on his desktop (Zac, 2026-12-07:
"Dashboard, AI Tools, Settings, Garage, Home, Finances, Health and Fitness, and Missions and we may add more later").

- `entries(context)`: {filename: text} for every destination, subdashboard, and app or page the person can open
  (core/web_areas, the same visibility as her sidebar), each `org.mia.<id>.desktop`: its name, line, her icon
  (`mia-<icon>`, exported from web/icons.js by core/kde_theme.py), category "MIA", and `Exec` that opens its page in
  a window of its own (os/files/mia-open -> gui/app_window.py), whose Wayland app id is the entry's name, so each
  has its own taskbar icon.
- `desktop_icons()`: the eight destinations' entries for his desktop folder, in Zac's order.
- `write(context, apps_dir, desktop_dir, placed_marker)`: writes the entries into his applications folder (removing
  ones of hers for apps that are gone), and puts the desktop icons on his desktop once: after that, an icon he
  deleted stays deleted. `write_for_session(context)` does it in his session's own folders; her runtime runs it
  when it serves his desktop session (core/runtime.py, beside the session file).

Nothing here opens or changes a record: an entry only opens a page.
"""

from __future__ import annotations

import re
from functools import lru_cache
from pathlib import Path
from typing import Optional

from core.atomic_write import atomic_write_text
from core.logger import get_logger

log = get_logger(__name__)

PREFIX = "org.mia."
OPENER = "/usr/lib/mia/os/files/mia-open"
DESTINATIONS = ("dashboard", "ai_tools", "settings", "garage", "home", "finances", "health", "missions")


def _escape(text: str) -> str:
    """A value safe for a desktop entry line: one line, no control characters, backslashes doubled."""
    return re.sub(r"[\x00-\x1f]", " ", str(text or "")).replace("\\", "\\\\").strip()


def _safe_id(value: str) -> str:
    """An id usable in a file name and an app id: letters, digits and underscores only."""
    return re.sub(r"[^A-Za-z0-9_]", "_", str(value or ""))


@lru_cache(maxsize=1)
def _known_icons() -> frozenset:
    """The icon names web/icons.js draws (read once)."""
    from core.kde_theme import web_icons

    return frozenset(web_icons())


def _icon(icon: str, known: Optional[set] = None) -> str:
    """Her icon's name for the desktop (`mia-<icon>`, core/kde_theme exports each one web/icons.js draws), or her
    own orb's when web/icons.js has none by that name."""
    known = _known_icons() if known is None else known
    icon = _safe_id(icon)
    return f"mia-{icon}" if icon in known else "mia-mia"


def entry(entry_id: str, name: str, line: str, icon: str, page: str, keywords: str = "") -> str:
    """Pure logic. One desktop entry: her page opened in its own window, under the MIA category, with her icon. The
    page is passed as one argument, quoted for the Exec line."""
    page = str(page or "").replace('"', "").replace("`", "").replace("$", "").replace("\\", "")
    return ("[Desktop Entry]\n"
            "Type=Application\n"
            f"Name={_escape(name)}\n"
            f"Comment={_escape(line)}\n"
            f"Icon={_icon(icon)}\n"
            f'Exec={OPENER} {_safe_id(entry_id)} "{page}"\n'
            f"StartupWMClass={PREFIX}{_safe_id(entry_id)}\n"
            "Categories=MIA;Utility;\n"
            + (f"Keywords={_escape(keywords)};\n" if keywords else "")
            + "X-MIA-Generated=true\n")


def entries(context) -> dict[str, str]:
    """Every destination, subdashboard and app or page the person can open, as {filename: desktop entry}."""
    from core import web_areas

    out: dict[str, str] = {}
    for area in web_areas.AREAS:
        out[f"{PREFIX}{_safe_id(area.id)}.desktop"] = entry(area.id, area.name, area.tagline, area.icon,
                                                            web_areas._page(area), keywords="MIA")
        for member in web_areas._entries(context, area.members):
            name = f"{PREFIX}{_safe_id(member['id'])}.desktop"
            if name not in out:
                out[name] = entry(member["id"], member["name"], member["tagline"], member["icon"], member["page"],
                                  keywords=f"MIA;{area.name}")
    return out


def desktop_icons(all_entries: dict[str, str]) -> dict[str, str]:
    """Pure logic. The eight destinations' entries for his desktop, in Zac's order (numbered so the desktop's
    name sort keeps it)."""
    return {f"{i + 1:02d}-{PREFIX}{d}.desktop": all_entries[f"{PREFIX}{d}.desktop"]
            for i, d in enumerate(DESTINATIONS) if f"{PREFIX}{d}.desktop" in all_entries}


def write(context, apps_dir: Path, desktop_dir: Optional[Path] = None, placed_marker: Optional[Path] = None) -> int:
    """Writes her entries into `apps_dir` and removes generated ones of hers that are no longer made; puts the
    desktop icons in `desktop_dir` once (`placed_marker` remembers it). Returns how many entries there are."""
    made = entries(context)
    apps_dir.mkdir(parents=True, exist_ok=True)
    for name, text in made.items():
        path = apps_dir / name
        if not path.exists() or path.read_text(encoding="utf-8") != text:
            atomic_write_text(path, text, live=False)  # not one of her stores: nothing to re-read or undo
            path.chmod(0o644)
    for old in apps_dir.glob(f"{PREFIX}*.desktop"):
        if old.name not in made and "X-MIA-Generated=true" in old.read_text(encoding="utf-8", errors="replace"):
            old.unlink()
    if desktop_dir is not None and placed_marker is not None and not placed_marker.exists():
        desktop_dir.mkdir(parents=True, exist_ok=True)
        for name, text in desktop_icons(made).items():
            path = desktop_dir / name
            atomic_write_text(path, text, live=False)
            path.chmod(0o755)  # Plasma runs a desktop file on the desktop only when it's marked executable
        placed_marker.parent.mkdir(parents=True, exist_ok=True)
        atomic_write_text(placed_marker, "The eight destinations were put on the desktop once (D4).\n", live=False)
    return len(made)


def write_for_session(context) -> int:
    """Writes her entries where his desktop session reads them: $XDG_DATA_HOME/applications (or
    ~/.local/share/applications), the desktop icons in ~/Desktop once, remembered in her home. 0 when the folders
    can't be written (logged; his desktop works without them)."""
    import os

    home = Path(os.environ.get("HOME") or Path.home())
    data = Path(os.environ.get("XDG_DATA_HOME") or home / ".local" / "share")
    mia_home = Path(os.environ.get("MIA_HOME") or data / "mia")
    try:
        return write(context, data / "applications", home / "Desktop", mia_home / "desktop-icons-placed")
    except OSError:
        log.exception("Her desktop entries couldn't be written")
        return 0
