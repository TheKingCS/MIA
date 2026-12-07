---
id: K-0542
kind: implementation
title: MIA OS desktop D5 to D7: notifications, the file manager, the switch
status: confirmed
by: claude
created: 2026-12-07T11:00:42+00:00
concerns: core/desktop_notify.py, gui/desktop_companion.py, os/files/mia-file, core/desktop_places.py, core/assistant_records_actions.py, os/files/mia-fullscreen, gui/os_shell.py
from: commit:e9c0bff, commit:51abda2, dec:DEC-0304
---
D5: core/desktop_notify.py subscribes to notification.created when her runtime serves his desktop and sends each through gdbus on a short thread: the companion's Notify first (gui/desktop_companion.py adds Open and Why? and watches ActionInvoked with `gdbus monitor`), else the desktop's own Notify. gdbus and not QtDBus because PySide6 can't send Notify's unsigned replaces_id and its hints dict reliably. D6: os/files/mia-file (Fedora's Python, stdlib only) uploads the chosen files to /api/files/upload or /api/inbox/upload with the session token and opens her page through the companion; two KIO service menus (all files; pictures and PDFs for the receipt). core/desktop_places.py adds her Place to user-places.xbel only once Plasma has made it: writing the file first would leave out Plasma's default Places. read_my_file reads a file through core/document_text and frames it with browser_safety.outside, since a shared document is outside text. D7: Plasma is the default login, Meta+M runs os/files/mia-fullscreen (a toggle, pkill of the over-desktop shell). What went wrong: KIO service menus need MimeType=all/allfiles, not application/octet-stream; gdbus can be missing outside the image, so the helper catches OSError.
