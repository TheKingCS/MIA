"""Tests for D8's Today card and status line on MIA OS's desktop (core/desktop_today.py, os/files/mia-today and
the widgets core/kde_theme.py makes): only what Home and the greenhouse link already have, nothing guessed."""

import importlib.machinery
import importlib.util
from pathlib import Path

from core import desktop_today, kde_theme

ROOT = Path(__file__).resolve().parent.parent

HOME = {"greeting": "Good morning", "date": "Monday, December 7",
        "weather": {"text": "Frost tonight, 28°", "place": "Home"},
        "focus": [{"title": "Feed the hens"}, {"title": "Pay the power bill"}, {"title": "Check the coop door"},
                  {"title": "Order hay"}, {"title": ""}],
        "upcoming": [{"title": "Farrier visit"}]}


def test_card_counts_what_needs_him_and_shows_the_first_few():
    """Four things need him; three are shown; the weather, the next thing and the greenhouse line come along."""
    card = desktop_today.card(HOME, "Greenhouse: cell A: temperature 21 C; no open alerts; every sensor reporting.")
    assert card["greeting"] == "Good morning" and card["needs"] == 4
    assert card["due"] == ["Feed the hens", "Pay the power bill", "Check the coop door"]
    assert card["weather"] == "Frost tonight, 28°" and card["next"] == "Farrier visit"
    assert card["status"].startswith("Greenhouse: cell A")


def test_missing_parts_are_left_out_not_guessed():
    """No Home and no greenhouse: an empty card; a greenhouse never heard from is no status line."""
    card = desktop_today.card({}, "I haven't heard from the greenhouse yet.")
    assert card == {"greeting": "", "date": "", "weather": "", "needs": 0, "due": [], "next": "", "status": ""}


def test_long_lines_are_cut():
    """A long title is cut to one line with an ellipsis."""
    card = desktop_today.card({"focus": [{"title": "x" * 200}]})
    assert len(card["due"][0]) == 60 and card["due"][0].endswith("…")


def test_today_without_home_is_the_empty_card(monkeypatch):
    """When Home can't be put together the card is empty, never an error on his desktop."""
    import core.web_surfaces as web_surfaces

    monkeypatch.setattr(web_surfaces, "dashboard", lambda context: (_ for _ in ()).throw(RuntimeError("no")))
    assert desktop_today.today(object())["needs"] == 0


def test_mia_today_prints_nothing_without_her(monkeypatch, tmp_path):
    """The widgets' helper gives {} when her runtime isn't running."""
    loader = importlib.machinery.SourceFileLoader("mia_today", str(ROOT / "os" / "files" / "mia-today"))
    spec = importlib.util.spec_from_loader("mia_today", loader)
    module = importlib.util.module_from_spec(spec)
    loader.exec_module(module)
    monkeypatch.setenv("MIA_DESKTOP_SESSION_FILE", str(tmp_path / "missing.json"))
    assert module.card() == {}


def test_widgets_run_the_helper_and_sit_where_the_layout_puts_them():
    """Both widgets read mia-today; the card goes on the desktop and the status line right after the orb."""
    made = kde_theme.files()
    for widget in (kde_theme.TODAY, kde_theme.STATUS):
        assert kde_theme.TODAY_COMMAND in made[f"plasmoids/{widget}/contents/ui/main.qml"]
    layout = kde_theme.layout_js()
    assert f'addWidget("{kde_theme.TODAY}"' in layout
    assert kde_theme.PANEL_WIDGETS.index(kde_theme.STATUS) == kde_theme.PANEL_WIDGETS.index(kde_theme.ORB) + 1
