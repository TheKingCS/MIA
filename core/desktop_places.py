"""
core.desktop_places
=====================

Her folder in the MIA OS file manager's sidebar (DEC-0304, docs/mia_os/MIA_OS_DESKTOP_BUILD_PLAN.md D6): the
signed-in person's own MIA files folder (core/my_files.py, the one her Files page shows) as a Place named
"MIA · Kept", with her icon, beside Home, Desktop and Downloads in Dolphin and every file dialog.

How: Plasma keeps the Places in one file, $XDG_DATA_HOME/user-places.xbel (an XBEL bookmark list). `with_place(...)`
adds one bookmark to that text, and only when it isn't there yet (pure, tested); `write_for_session(context)` does it
when her runtime starts on his desktop. The file is only added to once it exists: Plasma fills a missing one with its
own default Places the first time a file window opens, and a file written first would leave those out, so on the
very first login the Place appears from the next one. Everything else in the file (his own Places, their order) is
left exactly as it is.
"""

from __future__ import annotations

import os
from pathlib import Path
from typing import Optional
from urllib.parse import quote
from xml.sax.saxutils import escape, quoteattr

from core.atomic_write import atomic_write_text
from core.logger import get_logger

log = get_logger(__name__)

TITLE = "MIA · Kept"
ICON = "mia-mia"


def href_of(folder: Path) -> str:
    """Pure logic. A folder as the file:// address a Place uses (forward slashes, spaces and the like
    percent-encoded), the same whichever system works it out."""
    return "file://" + quote(Path(folder).as_posix())


def with_place(xbel: str, href: str, title: str = TITLE, icon: str = ICON) -> Optional[str]:
    """Pure logic. The Places file's text with her Place added at the end, or None when it already has a Place at
    that address or the text isn't a Places file."""
    if "<xbel" not in xbel or "</xbel>" not in xbel:
        return None
    if f"href={quoteattr(href)}" in xbel or f'href="{href}"' in xbel:
        return None
    bookmark = (f" <bookmark href={quoteattr(href)}>\n"
                f"  <title>{escape(title)}</title>\n"
                f"  <info>\n"
                f"   <metadata owner=\"http://freedesktop.org\">\n"
                f"    <bookmark:icon name={quoteattr(icon)}/>\n"
                f"   </metadata>\n"
                f"  </info>\n"
                f" </bookmark>\n")
    at = xbel.rindex("</xbel>")
    return xbel[:at] + bookmark + xbel[at:]


def write_for_session(context) -> bool:
    """Adds her Place for the signed-in person's files folder to his Places file when it exists (making the folder
    if needed); True when her Place is in it (added now or already there), False while there's no Places file yet
    (his file manager hasn't run: her runtime tries again, `Runtime._keep_place`) or it couldn't be written. Never
    raises: his file manager works without it."""
    from core.my_files import MyFiles

    try:
        folder = MyFiles.for_context(context).root
        home = Path(os.environ.get("HOME") or Path.home())
        places = Path(os.environ.get("XDG_DATA_HOME") or home / ".local" / "share") / "user-places.xbel"
        if not places.is_file():
            return False
        text = places.read_text(encoding="utf-8")
        updated = with_place(text, href_of(folder))
        if updated is None:
            return href_of(folder) in text
        folder.mkdir(parents=True, exist_ok=True)
        atomic_write_text(places, updated, live=False)  # his settings, not one of her stores
        return True
    except (OSError, ValueError):
        log.exception("Her Place in the file manager couldn't be added")
        return False
