"""
core.store_window
===================

The window her browser checks store prices in (DEC-0295; Zac, 2026-11-29: "Start off Open Minimized but make the
decision toggle able so if I wanted to watch I could"; "She picks it from my town"). Lowe's turns away a browser
with no window, so a price check opens a real Edge window, minimized unless he's chosen to watch
(`MODE_KEY`: "minimized" or "watch"), reads the pages and closes. Nothing is disguised: it's Edge as Edge, through
the same driver as her browser (core/browser.EdgeDriver), in a profile of its own beside hers (`<her profile's
folder>/stores`), so it never collides with her open browser and keeps only the store he shops at.

- **His Lowe's store** (`LOWES_KEY`, his setting: {name, url}): Lowe's shows no price until a store is chosen. The
  first price check picks it from his town (his weather town, core/weather.KEY: "Springfield, Illinois"): Lowe's
  store directory for his state, the store in his town, and its "Set as My Store" (`pick_lowes_store`). A town with
  no Lowe's is said, and he names the store's town ("my Lowe's is in Alton").
- **Steps**: only reading pages, and the one press of "Set as My Store" he approved (DEC-0295), by that exact name;
  nothing else is clicked, typed or bought. `forget_lowes_store` lets a store go (it didn't take, or he named
  another); `state_code` reads a state's name or code.

`StoreWindow(context)` is used as `with StoreWindow(context) as window: window.read(url)` (and `window.structured()`
for the page's own structured data: a filament spool's price, core/filament.py); tests give it a driver factory.
"""

from __future__ import annotations

import re
from pathlib import Path
from typing import Callable, Optional

from core.logger import get_logger

log = get_logger(__name__)

MODE_KEY = "browser.store_window"  # "minimized" (the default) or "watch"
LOWES_KEY = "procurement.lowes_store"  # his Lowe's store: {"name", "url"}
LOWES = "https://www.lowes.com"
STATES = {"alabama": "AL", "alaska": "AK", "arizona": "AZ", "arkansas": "AR", "california": "CA", "colorado": "CO",
          "connecticut": "CT", "delaware": "DE", "district of columbia": "DC", "florida": "FL", "georgia": "GA",
          "hawaii": "HI", "idaho": "ID", "illinois": "IL", "indiana": "IN", "iowa": "IA", "kansas": "KS",
          "kentucky": "KY", "louisiana": "LA", "maine": "ME", "maryland": "MD", "massachusetts": "MA",
          "michigan": "MI", "minnesota": "MN", "mississippi": "MS", "missouri": "MO", "montana": "MT",
          "nebraska": "NE", "nevada": "NV", "new hampshire": "NH", "new jersey": "NJ", "new mexico": "NM",
          "new york": "NY", "north carolina": "NC", "north dakota": "ND", "ohio": "OH", "oklahoma": "OK",
          "oregon": "OR", "pennsylvania": "PA", "rhode island": "RI", "south carolina": "SC", "south dakota": "SD",
          "tennessee": "TN", "texas": "TX", "utah": "UT", "vermont": "VT", "virginia": "VA", "washington": "WA",
          "west virginia": "WV", "wisconsin": "WI", "wyoming": "WY"}
NEEDS_A_STORE = re.compile(r"for pricing and availability", re.I)
_TURNED_AWAY = re.compile(r"access denied|verify (?:that )?you(?:'re| are) (?:a )?human|captcha|unusual traffic", re.I)


def mode(context) -> str:
    """Whether her price checks run minimized (the default) or where he can watch."""
    config = getattr(context, "config", None)
    try:
        chosen = str(config.get(MODE_KEY, "minimized") or "minimized") if config is not None else "minimized"
    except Exception:
        chosen = "minimized"
    return "watch" if chosen == "watch" else "minimized"


def set_mode(context, watch: bool) -> str:
    """Turns watching her price checks on or off (the device's setting: it's this PC's screen); undoable. The voice
    route and the Browser page's toggle (`browser.store_window`) both come here."""
    from core import undo_log
    from core.person_settings import person_id

    config = getattr(context, "config", None)
    if config is None:
        return "There's no settings store here."
    with undo_log.recording("store_window", person_id(context)) as change:
        config.set(MODE_KEY, "watch" if watch else "minimized")
        if hasattr(config, "save"):
            config.save()
    undo = getattr(context, "undo", None)
    if undo is not None:
        undo.add(change)
    return ("Her price checks will open where you can watch them now." if watch
            else "Her price checks will run minimized now, out of your way.")


def _profile(context) -> Path:
    """The price checks' own Edge profile: beside her browser's, in his folder."""
    browsers = getattr(context, "browsers", None)
    from core.person_settings import person_id

    if browsers is not None:
        return Path(browsers.folder(person_id(context))).parent / "stores"
    from core.data_root import DATA_DIR

    return DATA_DIR / "browser" / (person_id(context) or "device") / "stores"


class StoreWindow:
    """A real Edge window for reading store pages, minimized unless he's chosen to watch; opened on entering, closed
    on leaving."""

    def __init__(self, context, driver_factory: Optional[Callable] = None) -> None:
        """Keeps where its profile lives and how to make the driver; nothing opens until entered."""
        self.context = context
        self.factory = driver_factory or self._edge
        self.driver = None

    def _edge(self, folder: Path):
        """Edge in a window (never headless: Lowe's turns that away), minimized unless he's watching."""
        from core.browser import EdgeDriver

        driver = EdgeDriver(folder, headless=False)
        if mode(self.context) == "minimized":
            try:
                driver.minimize()
            except Exception:  # a window that won't minimize is still a window: read on
                log.info("Couldn't minimize the price check window", exc_info=True)
        return driver

    def __enter__(self) -> "StoreWindow":
        """Opens the window."""
        self.driver = self.factory(_profile(self.context))
        return self

    def __exit__(self, *exc) -> None:
        """Closes it."""
        try:
            if self.driver is not None:
                self.driver.close()
        except Exception:
            log.exception("Closing the price check window failed")

    def read(self, url: str):
        """Opens an address and reads it: the page (url, title, text, controls)."""
        self.driver.open(url)
        return self.driver.snapshot()

    def links(self) -> list:
        """Every link's address on the page now."""
        return list(self.driver.links())

    def structured(self) -> str:
        """The page's structured data (its JSON-LD and price meta tags), for a price the page itself states; "" from a
        driver that can't read it."""
        read = getattr(self.driver, "structured", None)
        return str(read()) if read is not None else ""

    def press(self, page, name: str) -> bool:
        """Presses the button whose name is exactly `name` on the page (by its role and name where the driver can,
        else the control read off the page); whether there was one."""
        pressed = getattr(self.driver, "press_named", None)
        if pressed is not None:
            return bool(pressed(name))
        want = " ".join(name.lower().split())  # exactly that name: never "Don't Set as My Store, Sign In Instead"
        control = next((c for c in page.controls if " ".join(c.name.lower().split()) == want), None)
        if control is None:
            return False
        self.driver.click(control.ref)
        return True


def town_and_state(context) -> Optional[tuple[str, str]]:
    """His town and its state's two-letter code, from his weather town ("Springfield, Illinois", or with the country
    after it), or None."""
    from core import person_settings
    from core.weather import KEY

    try:
        place = person_settings.get(context, KEY, None) or {}
    except Exception:
        place = {}
    name = place.get("name", "") if isinstance(place, dict) else str(place or "")
    parts = [p.strip() for p in name.split(",") if p.strip()]
    if len(parts) < 2:
        return None
    code = next((state_code(part) for part in parts[1:] if state_code(part)), None)  # "Alton, Illinois, United States"
    return (parts[0], code) if code else None


def state_code(words: str) -> Optional[str]:
    """Pure logic. A US state's two-letter code from its name or code ("Illinois", "IL"), or None."""
    text = " ".join(str(words or "").replace(".", "").split())
    return STATES.get(text.lower()) or (text.upper() if text.upper() in STATES.values() else None)


def forget_lowes_store(context) -> None:
    """Lets the Lowe's store she picked go (it didn't take, or he named another)."""
    from core import person_settings

    try:
        person_settings.put(context, LOWES_KEY, None)
    except Exception:
        log.exception("Couldn't let the Lowe's store go")


def lowes_store(context) -> Optional[dict]:
    """His Lowe's store as picked: {name, url}, or None."""
    from core import person_settings

    try:
        kept = person_settings.get(context, LOWES_KEY, None)
    except Exception:
        kept = None
    return kept if isinstance(kept, dict) and kept.get("url") else None


def store_links(page_links: list, town: str, state: str) -> list:
    """Pure logic. The store pages for a town among a state directory's links ("/store/IL-Alton/0591"), in order,
    each once."""
    want = f"/store/{state}-{re.sub(r'[^A-Za-z0-9]+', '-', town).strip('-')}/".lower()
    found = []
    for href in page_links:
        if href and href.lower().startswith(want) and href not in found:
            found.append(href)
    return found


def store_link(page_links: list, town: str, state: str) -> Optional[str]:
    """Pure logic. The first store page for a town among a state directory's links, or None."""
    found = store_links(page_links, town, state)
    return found[0] if found else None


def pick_lowes_store(context, window: StoreWindow, town: Optional[str] = None, state: Optional[str] = None) -> str:
    """Picks his Lowe's store from his town (or the town he names): the state directory, the town's store (the first
    of two, said), its "Set as My Store" pressed by that exact name. Returns what happened in words, never a page's
    own words; keeps the store in his settings ("undo that" takes it back). A store that didn't take shows on the
    next search ("for pricing and availability"), and core/store_prices picks it again, once."""
    from core import person_settings, undo_log
    from core.person_settings import person_id

    if not town or not state:
        found = town_and_state(context)
        if found is None:
            return ("I need your town to pick your Lowe's: tell me \"my town is Springfield, Illinois\", or which "
                    "town your Lowe's is in.")
        town, state = found
    full = next((name for name, code in STATES.items() if code == state), "")
    directory = f"{LOWES}/Lowes-Stores/{'-'.join(w.capitalize() for w in full.split())}/{state}"
    listing = window.read(directory)
    links = [re.sub(r"^https?://[^/]+", "", href) for href in window.links()]
    choices = store_links(links, town, state)
    link = choices[0] if choices else None
    if link is None and _TURNED_AWAY.search(f"{listing.title} {str(listing.text)[:300]}"):
        return "Lowe's is turning my browser away right now, so I couldn't pick your store; I'll try again later."
    if link is None and not any("/store/" in href for href in links):
        return "Lowe's store directory didn't load for me just now, so I couldn't pick your store; I'll try again later."
    if link is None:
        return (f"There's no Lowe's listed in {town}, {state}. Which town's Lowe's do you shop at? Say \"my Lowe's is "
                "in Alton\".")
    store_url = link if link.startswith("http") else LOWES + link
    page = window.read(store_url)
    if _TURNED_AWAY.search(f"{page.title} {str(page.text)[:1000]}"):
        return "Lowe's is turning my browser away right now, so I couldn't pick your store; I'll try again later."
    if not window.press(page, "Set as My Store"):
        return f"Lowe's store page for {town} didn't offer \"Set as My Store\", so I couldn't pick it."
    number = link.rstrip("/").rsplit("/", 1)[-1]
    name = f"Lowe's of {town}, {state}" + (f" (store {number})" if len(choices) > 1 else "")
    with undo_log.recording("lowes_store", person_id(context)) as change:
        person_settings.put(context, LOWES_KEY, {"name": name, "url": store_url})
    undo = getattr(context, "undo", None)
    if undo is not None:
        undo.add(change)
    more = (f" {town} has {len(choices)} Lowe's; I picked the first. Say \"my Lowe's is the one in ...\" with a "
            "nearby town to change it." if len(choices) > 1 else "")
    return f"I set your Lowe's to {name}, so the prices are that store's.{more}"


def _describe_mode(context, params) -> str:
    """The approval sentence for `browser.store_window`."""
    return "Let me watch her price checks" if params.get("watch") in (True, "true", "1", 1) else \
        "Run her price checks minimized"


def _do_mode(context, params) -> str:
    """Does `browser.store_window`: watching her price checks on or off."""
    return set_mode(context, params.get("watch") in (True, "true", "1", 1))


def _register_actions() -> None:
    """Puts `browser.store_window` on the action contract (core/actions.py imports this module)."""
    from core.actions import ACTION_TYPES, ActionType

    ACTION_TYPES["browser.store_window"] = ActionType("browser.store_window", "Price Checks",
                                                      {"watch": "true to watch, false to run minimized"},
                                                      _describe_mode, _do_mode)


_register_actions()
