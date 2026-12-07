"""
tests.test_desktop_entries
============================

Her destinations and apps as desktop apps on MIA OS (D4, core/desktop_entries.py; gui/app_window.py's app id): an
entry per destination and app with her icon and its page in a window of its own, the eight destinations on his
desktop in Zac's order and only once, her old entries removed and anyone else's left alone, and nothing an entry's
words could do to the Exec line.
"""

from __future__ import annotations

from types import SimpleNamespace

from core import desktop_entries as d
from core import kde_theme
from gui import app_window


def test_each_destination_has_an_entry_with_her_icon_and_its_page():
    """Garage opens its hub in its own window, matched to the taskbar by its app id."""
    made = d.entries(SimpleNamespace())
    garage = made["org.mia.garage.desktop"]
    assert "Name=Garage\n" in garage and "Icon=mia-garage\n" in garage
    assert 'Exec=/usr/lib/mia/os/files/mia-open garage "hub.html?area=garage"\n' in garage
    assert f"StartupWMClass={app_window.app_id('garage')}\n" in garage
    icons = set(kde_theme.web_icons())
    for text in made.values():
        icon = next(line for line in text.splitlines() if line.startswith("Icon="))[len("Icon=mia-"):]
        assert icon in icons, icon  # every entry's icon is one core/kde_theme exports


def test_the_eight_destinations_go_on_the_desktop_in_zac_s_order():
    """Dashboard, AI Tools, Settings, Garage, Home, Finances, Health and Fitness, Missions."""
    names = [t.split("Name=")[1].split("\n")[0] for t in d.desktop_icons(d.entries(SimpleNamespace())).values()]
    assert names == ["Dashboard", "AI Tools", "Settings", "Garage", "Home", "Finances", "Health and Fitness", "Missions"]


def test_writing_places_icons_once_and_removes_only_her_stale_entries(tmp_path):
    """A deleted desktop icon stays deleted; a stale entry of hers goes; someone else's org.mia-looking file stays."""
    apps, desk, marker = tmp_path / "apps", tmp_path / "Desktop", tmp_path / "mia" / "placed"
    apps.mkdir()
    (apps / "org.mia.gone.desktop").write_text("[Desktop Entry]\nX-MIA-Generated=true\n")
    (apps / "org.mia.his_own.desktop").write_text("[Desktop Entry]\nName=His\n")
    count = d.write(SimpleNamespace(), apps, desk, marker)
    assert count == len(list(apps.glob("org.mia.*.desktop"))) - 1  # his own one is still there
    assert not (apps / "org.mia.gone.desktop").exists() and (apps / "org.mia.his_own.desktop").exists()
    assert len(list(desk.iterdir())) == 8 and marker.exists()
    (desk / "04-org.mia.garage.desktop").unlink()
    d.write(SimpleNamespace(), apps, desk, marker)
    assert not (desk / "04-org.mia.garage.desktop").exists()


def test_an_entry_s_words_can_t_reach_its_exec_line():
    """Quotes, $ and backticks are dropped from the page, the id keeps only safe characters, names stay on one line."""
    text = d.entry('x"; rm -rf ~ #', "Two\nlines", "line", "nope", 'a.html"`$(boom)`')
    exec_line = next(line for line in text.splitlines() if line.startswith("Exec="))
    assert exec_line == 'Exec=/usr/lib/mia/os/files/mia-open x___rm__rf____ "a.html(boom)"'
    assert "Name=Two lines\n" in text and "Icon=mia-mia\n" in text
    assert app_window.app_id("health") == "org.mia.health" and app_window.app_id("../x") == "org.mia.___x"
