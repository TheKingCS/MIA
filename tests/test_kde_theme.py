"""
tests.test_kde_theme
======================

MIA OS's desktop look (D1, core/kde_theme.py): the Plasma files in os/plasma/ are exactly what the generator makes
from Aquatic's tokens (so nobody hand-edits one look into two), every text colour reads at 4.5:1, every colour in the
scheme comes from the theme or the fixed meaning colours, the frames carry the nine parts Plasma looks for with their
blur masks, the default layout puts one taskbar along the bottom with Files and Terminal pinned, and the taskbar
orb asks her companion what she's doing each second (D2); the Today card and status line ask every 15 s until she
first answers.
"""

from __future__ import annotations

import json
import re
import xml.dom.minidom

from core import kde_theme, themes


def test_the_committed_plasma_files_are_exactly_what_the_generator_makes():
    """os/plasma/ matches core/kde_theme.files(); run `python -m core.kde_theme` after changing Aquatic or the generator."""
    made = kde_theme.files()
    on_disk = {p.relative_to(kde_theme.OUT).as_posix(): p.read_text(encoding="utf-8")
               for p in kde_theme.OUT.rglob("*") if p.is_file()}
    assert set(on_disk) == set(made)
    stale = [rel for rel in made if on_disk[rel] != made[rel]]
    assert not stale, f"regenerate with python -m core.kde_theme: {stale}"


def test_every_text_colour_reads_at_four_and_a_half_to_one():
    """No text pair the scheme uses falls under the web's own 4.5:1 rule."""
    assert kde_theme.contrast_problems(kde_theme.palette()) == []


def test_every_scheme_colour_comes_from_a_token_or_a_meaning_colour():
    """Each r,g,b in the colour scheme is a palette colour (from Aquatic's tokens) or a fixed meaning colour."""
    p = kde_theme.palette()
    allowed = {kde_theme._kde(v) for v in p.values() if isinstance(v, str) and v.startswith("#")}
    allowed |= {kde_theme._kde(v) for v in themes.MEANING_BASE.values()}
    scheme = kde_theme.files()[f"color-schemes/{kde_theme.SCHEME}.colors"]
    used = set(re.findall(r"=(\d+,\d+,\d+)$", scheme, re.M))
    assert used and used <= allowed, used - allowed
    assert f"ForegroundNegative={kde_theme._kde(themes.MEANING_BASE['--bad'])}" in scheme


def test_each_frame_has_plasma_s_nine_parts_and_their_blur_masks():
    """Every desktop-theme SVG parses and names topleft..bottomright and mask-topleft..mask-bottomright."""
    names = ("topleft", "top", "topright", "left", "center", "right", "bottomleft", "bottom", "bottomright")
    frames = [text for rel, text in kde_theme.files().items() if rel.startswith("desktoptheme/") and rel.endswith(".svg")]
    assert len(frames) == 8
    for text in frames:
        ids = {g.getAttribute("id") for g in xml.dom.minidom.parseString(text).getElementsByTagName("g")}
        assert set(names) <= ids and {f"mask-{n}" for n in names} <= ids


def test_the_default_layout_is_one_bottom_taskbar_with_files_and_terminal_pinned():
    """The layout script adds Plasma's start menu, task manager, tray and clock to a bottom panel, and the global
    theme and system defaults all name the generated pieces."""
    made = kde_theme.files()
    js = made[f"look-and-feel/{kde_theme.LOOK}/contents/layouts/org.kde.plasma.desktop-layout.js"]
    assert 'panel.location = "bottom"' in js
    for widget in ("org.kde.plasma.kickoff", "org.kde.plasma.icontasks", "org.kde.plasma.systemtray",
                   "org.kde.plasma.digitalclock"):
        assert f'addWidget("{widget}")' in js
    assert "org.kde.dolphin.desktop" in js and "org.kde.konsole.desktop" in js
    assert json.loads(made[f"look-and-feel/{kde_theme.LOOK}/metadata.json"])["KPlugin"]["Id"] == kde_theme.LOOK
    assert f"LookAndFeelPackage={kde_theme.LOOK}" in made["xdg/kdeglobals"]
    assert f"name={kde_theme.DESKTOP_THEME}" in made["xdg/plasmarc"]
    assert kde_theme.WALLPAPER in js


def test_the_taskbar_orb_asks_her_companion_what_she_is_doing_each_second():
    """The orb polls org.mia.Desktop.Presence, shows its words, tints amber for needs-you and grey when she's off,
    and its click still opens Talk."""
    from core import kde_theme as k

    qml = k.orb_qml(k.palette())
    assert k.PRESENCE_COMMAND in qml and f"interval: {k.PRESENCE_EVERY_MS}" in qml
    assert "org.mia.Desktop.Presence" in k.PRESENCE_COMMAND and "org.mia.Desktop.ToggleTalk" in qml
    assert '"needs-you"' in qml and k.palette()["soon"] in qml and '"off"' in qml
    assert "toolTipSubText: words" in qml
    for state in k.BUSY_STATES:
        assert f'"{state}"' in qml


def test_the_today_card_and_status_line_ask_often_until_she_first_answers():
    """At login Plasma draws them before her runtime is up: each re-reads every 15 s until she answers, then every
    five minutes (the card said she wasn't running for five minutes in the VM test, run 48287529949)."""
    from core import kde_theme as k

    assert k.TODAY_WAITING_MS < k.TODAY_EVERY_MS
    today = k.today_qml(k.palette())
    assert f"interval: root.card.greeting ? {k.TODAY_EVERY_MS} : {k.TODAY_WAITING_MS}" in today
    status = k.status_qml(k.palette())
    assert f"interval: root.answered ? {k.TODAY_EVERY_MS} : {k.TODAY_WAITING_MS}" in status
    assert "root.answered = !!card.greeting" in status
