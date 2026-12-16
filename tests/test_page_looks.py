"""
Each page's own look (DEC-0312, Zac 2026-12-16): until a theme is picked, every area of MIA wears its own look (the
Garage sharp steel, the Homestead walnut and parchment...), sent with the shell for the page to put on; a picked theme
overrides every page, and "each page's own look" (by voice, in Settings or the Theme Studio) puts them back. Only
colours and surfaces change: the person's layout and effects stay, and their colour scheme goes over each page's look.
"""

import time
from pathlib import Path

import pytest

import core.config_manager as config_module
import core.profile_manager as profile_module
from core import person_settings
from core.app_context import AppContext
from core.appearance import for_shell, picker
from core.assistant_accessibility_actions import _action_set_theme
from core.config_manager import ConfigManager
from core.event_bus import EventBus
from core.profile_manager import ProfileManager
from core.themes import AREA_LOOKS, KEY, PAGES, THEMES, contrast, pages_on, wants_theme
from core.web_areas import AREAS

WEB = Path(__file__).resolve().parent.parent / "web"


@pytest.fixture
def ctx(tmp_path, monkeypatch):
    """A context with profiles on temporary files and one person signed in."""
    monkeypatch.setattr(config_module, "_CONFIG_FILE", tmp_path / "config.json")
    monkeypatch.setattr(profile_module, "_DATA_PROFILES_DIR", tmp_path / "profiles")
    context = AppContext(config=ConfigManager(), events=EventBus())
    context.profiles = ProfileManager(context)
    context.profiles.create_profile("Robin")
    time.sleep(0.01)
    return context


def test_every_area_has_its_own_look_and_each_is_a_real_theme():
    assert {a.id for a in AREAS} <= set(AREA_LOOKS)
    assert set(AREA_LOOKS.values()) <= set(THEMES)
    assert AREA_LOOKS["garage"] == "steel" and AREA_LOOKS["homestead"] == "homestead"


def test_the_steel_theme_is_sharp_and_readable():
    tokens = THEMES["steel"].tokens
    assert int(tokens["--radius"].removesuffix("px")) <= 4
    assert contrast(tokens["--text"], tokens["--surface-solid"]) >= 4.5
    assert contrast(tokens["--text-dim"], tokens["--surface-solid"]) >= 4.5


def test_until_a_theme_is_picked_each_page_wears_its_own(ctx):
    assert pages_on(ctx)
    look = for_shell(ctx)
    assert look["pages"]["garage"] == "steel" and look["pages"]["homestead"] == "homestead"
    assert set(look["page_themes"]) == set(AREA_LOOKS.values())
    assert look["page_themes"]["homestead"]["light"] and not look["page_themes"]["steel"]["light"]
    assert picker(ctx)["pages"] is True


def test_a_picked_theme_overrides_every_page_and_can_be_undone_by_voice(ctx):
    assert _action_set_theme(ctx, {"theme": "cyberpunk"}) == "Switched to the Cyberpunk theme."
    assert not pages_on(ctx) and for_shell(ctx)["page_themes"] == {} and for_shell(ctx)["id"] == "cyberpunk"
    assert "own look again" in _action_set_theme(ctx, {"theme": "back to each page's own look"})
    assert pages_on(ctx) and person_settings.get(ctx, KEY) == PAGES
    assert "already" in _action_set_theme(ctx, {"theme": "pages"})


def test_aquatic_is_a_theme_to_pick_even_though_the_dashboard_wears_it(ctx):
    assert "Switched to the Aquatic theme" in _action_set_theme(ctx, {"theme": "aquatic"})
    assert for_shell(ctx)["pages"] == {}


def test_a_colour_scheme_goes_over_each_pages_own_look(ctx):
    from core.appearance import SCHEMES, set_scheme

    scheme = next(iter(SCHEMES))
    set_scheme(ctx, scheme)
    garage = for_shell(ctx)["page_themes"]["steel"]
    assert garage["scheme"] == scheme and garage["tokens"]["--accent"] != THEMES["steel"].tokens["--accent"]


def test_people_can_ask_for_each_pages_look_or_steel_in_everyday_words():
    assert wants_theme("each page's own look") == PAGES
    assert wants_theme("go back to the default") == PAGES
    assert wants_theme("every app its own look") == PAGES
    assert wants_theme("the steel one") == "steel" and wants_theme("the homestead look") == "homestead"
    assert wants_theme("the ocean one") == "aquatic"


def test_settings_accept_each_pages_own_look(ctx):
    from core.account_actions import _setting
    from core.web_account import SETTINGS_BY_KEY

    assert SETTINGS_BY_KEY[KEY].default == PAGES
    setting, value = _setting(ctx, {"key": KEY, "value": PAGES})
    assert value == PAGES


def test_the_page_puts_on_its_areas_look_and_keeps_it_per_page():
    shell = (WEB / "shell.js").read_text(encoding="utf-8")
    assert "function areaHere(shell)" in shell and "display.theme.page_themes" in shell
    assert "PAGE_CACHE" in shell
    studio = (WEB / "studio.js").read_text(encoding="utf-8")
    assert "function pagesTile()" in studio and 'choose("display.theme", "pages")' in studio
