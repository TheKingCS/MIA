"""
core.themes
=============

MIA's themes (DEC-0136, Zac 2026-11-08: "One MIA. Multiple interface
experiences. Unlimited visual possibilities."). A theme is data, not code:
the design tokens it changes (colours, panels, type, shape, motion, an
extra backdrop layer), the material its panels are made of, and the 3D
room's light. The page applies it (web/shell.js), so every screen in both
experiences (DEC-0135: Spatial and Cards) follows, with nothing duplicated.
Plan: docs/design/EXPERIENCES_AND_THEMES.md.

- `THEMES`: the built-in ones: Stark (DEC-0023), Y2K Cyber, Cyberpunk, Glass,
  and the six glass presets of prompt 24 (Aquatic, the default from DEC-0183
  until Valley, from Zac's picture; Nebula, Evergreen, Aurelia, Glacial, Eclipse), Homestead, the
  phone's business app's own skin (`BUSINESS_THEME`, 2026-12-10), and Steel, the Garage's (DEC-0312), and Valley, the
  default look since Zac's video of 2026-12-30, with its living scene (`SCENES`). First cuts
  for Muse to refine (DEC-0017, Q-38).
- Each page's own look (DEC-0312, Zac 2026-12-16): `AREA_LOOKS` gives every area of MIA its own theme (the Garage
  Steel, the Homestead walnut and parchment...), worn while `pages_on(context)` (no theme picked, or `PAGES` picked);
  `area_looks(context)` is that map, or {} once a theme is picked, which then overrides every page. The page puts its
  area's look on (core/appearance.page_looks, web/shell.js `areaHere`).
- `TOKENS`, `MATERIALS`, `ROOM`: what a theme may change. A light theme (Daylight; `Theme.light`) may also set the
  meaning colours to darker shades of the same hues, each checked (`MEANING_TOKENS`, `meaning_problems`; Q-115). Since prompt 24 (DEC-0184) that includes the five glass
  surface tiers' values (`TIER_RANGES`, clamped by `clamp_tier`), the second and third accents and the chart colours. Meaning colours
  (amber needs you, red errors, green ok, gold rewards, rarity, area hues)
  are not in the list, so no theme can hide a warning (DEC-0014, DEC-0130);
  high contrast still overrides every theme (web/tokens.css).
- `readable_inks(tokens)` (pure): the two inks that keep a theme's accent readable at WCAG AA (text on an accent fill,
  text drawn in the accent), worked out from the theme, never set by it; core/appearance.compose sends them as `inks`.
- `clean_theme(data)` (pure): a theme's data checked against those lists,
  values that could break out of CSS refused, numbers clamped. Every theme
  goes through it, built-in or (later) made in the Theme Studio or imported.
- `theme_of(context)`: the person's theme id (`DEFAULT_THEME`, Valley, when unset or wearing each page's own look):
  what anything that wears one theme for everything uses (the room, the glasses, the Studio's base).
- `for_shell(context)`: the person's theme, cleaned, for /api/shell.
- `wants_theme(words)` (pure): a theme id from how someone says it
  ("the Y2K one", "make it cyberpunk", "back to Stark"), else None.

The Theme Studio (step 2: preview, tweak, save your own; web/studio.html):
- `choices_of(theme)` (pure): a theme as the Studio's few choices (accent,
  background, panels, text, lines, corners, font, material, the room's
  levels and palette).
- `build_theme(choices, base, theme_id, name)` (pure): the tokens and room
  from those choices (the same arithmetic as web/studio.js's live preview),
  refused when the accent would read as a warning colour (`accent_problem`)
  or the text would be hard to read (`contrast` under 4.5:1).
- `custom_themes(context)`, `all_themes(context)`, `choices(context)`: a
  person's own saved themes (person_settings `display.custom_themes`, up to
  12) beside the built-in ones.
- `studio(context)`: the Studio's screen: every theme with its choices, the
  one in use, the fonts, materials and level ranges.
Saving and deleting go through actions (core/theme_actions.py), so they're
approved and undoable.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from typing import Optional

KEY = "display.theme"
CUSTOM_KEY = "display.custom_themes"
MAX_CUSTOM = 12
DEFAULT_THEME = "valley"  # Zac's video, 2026-12-30 (DEC-0318; DEC-0306 on master before the join): Valley takes Aquatic's place (DEC-0183) as
# the Dashboard's own look and the fallback. DEC-0312 (Zac, 2026-12-16): unless a theme is picked, each area of MIA
# wears its own look; a picked theme overrides. Which of the two is everyone's default waits on Zac (the join of the
# two code lines, 2026-12-31).
PAGES = "pages"
PAGES_NAME = "Each Page's Own Look"
SCENES = ("valley",)  # the living scenes web/scene.js can draw behind a theme
BUSINESS_THEME = "homestead"  # the phone's business app always wears it (Zac, 2026-12-10), whatever MIA's theme

# The tokens a theme may set (web/tokens.css). Meaning colours aren't here on purpose.
TOKENS = frozenset({
    "--rgb-bg", "--rgb-panel", "--rgb-panel-2", "--rgb-panel-3", "--bg", "--bg-soft", "--surface-solid",
    "--rgb-line", "--text", "--text-dim", "--text-faint",
    "--rgb-accent", "--accent", "--accent-soft", "--accent-deep",
    "--radius", "--radius-sm", "--font", "--font-mono", "--label-track", "--ease", "--dur-fast", "--dur",
    "--theme-backdrop", "--frame-glow",
    "--rgb-accent-2", "--accent-2", "--rgb-accent-3", "--accent-3",
    "--chart-1", "--chart-2", "--chart-3", "--chart-4", "--chart-5", "--chart-6",
})
# Q-115 (Zac, 2026-11-23: "Yes, darker shades"): a light theme may set the meaning colours to darker shades of the
# same hues, so they read on light panels. Only a theme marked light, and only a shade that keeps its meaning's hue
# and reads at 4.5:1 on white (`meaning_problems`); any other theme setting them has them dropped (DEC-0014, DEC-0136).
MEANING_TOKENS = frozenset({
    "--rgb-amber", "--attention", "--soon", "--soon-deep", "--rgb-ok", "--ok", "--ok-deep", "--rgb-bad", "--bad",
    "--bad-deep", "--rgb-win", "--win", "--win-deep"})
# Each meaning's colour as tokens.css sets it on dark glass: the hue a light theme's shade must keep.
MEANING_BASE = {"--attention": "#f2b33d", "--soon": "#f2b33d", "--ok": "#4fc48c", "--bad": "#ef5350", "--win": "#ff8a1f"}
MEANING_DEEP = {"--soon-deep": "--soon", "--ok-deep": "--ok", "--bad-deep": "--bad", "--win-deep": "--win"}
MEANING_RGB = {"--rgb-amber": "--attention", "--rgb-ok": "--ok", "--rgb-bad": "--bad", "--rgb-win": "--win"}


def is_light(tokens: dict) -> bool:
    """Pure logic. Whether a theme's panels are light (dark ink on them): its panel colour at 10:1 or more against
    black. A theme that says it's light but isn't is treated as dark (Q-115)."""
    try:
        panel = _hex(tuple(int(v) for v in str(tokens.get("--rgb-panel", "")).split(",")))
    except ValueError:
        return False
    return contrast(panel, "#000000") >= 10


def deepen(hex_colour: str, on: str = "#ffffff", ratio: float = 4.5) -> str:
    """Pure logic. The colour taken darker, in small steps toward black, until it reads at `ratio` on `on`: the same
    hue on a light theme (Q-115). Already dark enough, it's returned as it is."""
    out = hex_colour
    for step in range(1, 21):
        if contrast(out, on) >= ratio:
            break
        out = mix(hex_colour, "#000000", step * 0.05)
    return out
TIER_TOKENS = frozenset(f"--surface-{tier}-{part}" for tier in ("primary", "secondary", "floating", "deep", "interactive")
                        for part in ("alpha", "tint", "blur", "border", "light", "shadow"))
TOKENS = TOKENS | TIER_TOKENS
# The glass tiers' ranges (DEC-0184; docs/mia_os/MIA_OS_APPEARANCE_ENGINE.md C): a theme's value is clamped into them,
# so no tier can be made unreadable (floating, what he must read now, is always nearly opaque). Blur in px.
TIER_RANGES = {
    "alpha": {"primary": (0.0, 0.92), "secondary": (0.0, 0.85), "floating": (0.80, 0.97), "deep": (0.0, 0.95),
              "interactive": (0.0, 0.80)},
    "blur": {"primary": (0, 24), "secondary": (0, 16), "floating": (0, 28), "deep": (0, 32), "interactive": (0, 12)},
    "tint": (0.0, 0.20), "border": (0.0, 0.40), "light": (0.0, 0.40), "shadow": (0.0, 0.70),
}


def clamp_tier(key: str, value: str) -> str:
    """Pure logic. A tier token's value clamped into TIER_RANGES ("" when it isn't a number): `--surface-floating-alpha`
    "0.3" becomes "0.8"; a blur keeps its px."""
    _, _, rest = key.partition("--surface-")
    tier, _, part = rest.partition("-")
    try:
        number = float(str(value).strip().removesuffix("px"))
    except ValueError:
        return ""
    span = TIER_RANGES[part]
    low, high = span[tier] if isinstance(span, dict) else span
    number = max(low, min(high, number))
    return f"{number:g}px" if part == "blur" else f"{number:g}"
# What panels are made of (web/themes.css draws each): solid graphite, glass, chrome, wire.
MATERIALS = ("solid", "glass", "chrome", "wire")
# A theme's chimes for wins (web/sound.js, Theme Studio step 5): "classic" is MIA's own; the others are opt-in, picked
# in the Studio. Only these names are kept, so a theme file can't name anything else.
SOUND_SETS = {"classic": "Classic chimes", "bubbly": "Bubbly (Y2K)", "synth": "Synth (Cyberpunk)",
              "soft": "Soft glass", "quiet": "Quiet ticks"}
# The room's light (web/nexus3d.js): colours, a palette for the vapor and mist, and effect strengths.
ROOM_COLOURS = ("accent", "back_top", "back_bottom")
ROOM_LEVELS = {"fire": (0.0, 2.0), "bloom": (0.0, 2.0), "mist": (0.0, 2.5), "scan": (0.0, 1.0), "grain": (0.0, 1.0)}

_HEX = re.compile(r"^#[0-9a-fA-F]{6}$")
_BAD = re.compile(r"url\(|expression|@import|javascript:|[;{}<>\\]", re.I)


@dataclass(frozen=True)
class Theme:
    """One theme: its id, name, a line about it, the tokens it sets, its panels' material, the room's light, its
    living scene if any, and whether it's light (dark ink on light panels: only then may it set the meaning colours' darker shades, Q-115)."""
    id: str
    name: str
    line: str
    tokens: dict = field(default_factory=dict)
    material: str = "solid"
    room: dict = field(default_factory=dict)
    scene: str = ""  # a living scene behind the page (SCENES; web/scene.js), "" for none
    light: bool = False  # dark text on light panels: only such a theme may set MEANING_TOKENS (Q-115)


THEMES: dict[str, Theme] = {t.id: t for t in (
    Theme("stark", "Stark", "Cyan holographic engineering: graphite panels, fine lines, one electric accent."),
    Theme("y2k", "Y2K Cyber", "Early-2000s internet: chrome, neon magenta and violet, liquid light, rounder edges.",
          tokens={
              "--rgb-bg": "8, 4, 18", "--bg": "#080412", "--bg-soft": "#0d0620",
              "--rgb-panel": "22, 12, 44", "--rgb-panel-2": "34, 18, 64", "--rgb-panel-3": "48, 26, 86",
              "--surface-solid": "#160c2c", "--rgb-line": "214, 176, 255",
              "--text": "#f6eeff", "--text-dim": "#c8b6e6", "--text-faint": "#a896c8",
              "--rgb-accent": "255, 92, 230", "--accent": "#ff5ce6", "--accent-soft": "#ffc4f6", "--accent-deep": "#a31f8f",
              "--radius": "14px", "--radius-sm": "10px",
              "--font": '"Trebuchet MS", Verdana, "Segoe UI", system-ui, sans-serif',
              "--theme-backdrop": "radial-gradient(900px 620px at 12% 8%, rgba(255, 92, 230, 0.20), transparent 60%), "
                                  "radial-gradient(820px 600px at 88% 26%, rgba(90, 140, 255, 0.18), transparent 60%), "
                                  "radial-gradient(760px 520px at 50% 104%, rgba(150, 80, 255, 0.20), transparent 62%)",
          },
          material="chrome",
          room={"accent": "#ff5ce6", "palette": ["#ff5ce6", "#8a5cff", "#4a8cff", "#ff8ad8", "#5cf2ff", "#c86bff"],
                "back_top": "#120626", "back_bottom": "#040108", "fire": 1.4, "bloom": 1.25, "mist": 1.6, "grain": 0.6}),
    Theme("cyberpunk", "Cyberpunk", "A dark neon city: hot magenta and electric blue, hard edges, scanlines.",
          tokens={
              "--rgb-bg": "6, 3, 12", "--bg": "#06030c", "--bg-soft": "#0a0514",
              "--rgb-panel": "16, 10, 26", "--rgb-panel-2": "24, 14, 38", "--rgb-panel-3": "34, 20, 52",
              "--surface-solid": "#100a1a", "--rgb-line": "110, 196, 255",
              "--text": "#eaf2ff", "--text-dim": "#a9b6d8", "--text-faint": "#8a96ba",
              "--rgb-accent": "255, 46, 166", "--accent": "#ff2ea6", "--accent-soft": "#ff9fd6", "--accent-deep": "#9e1466",
              "--radius": "2px", "--radius-sm": "1px", "--label-track": "0.2em",
              "--font": 'Bahnschrift, "DIN Alternate", "Roboto Condensed", "Arial Narrow", system-ui, sans-serif',
              "--theme-backdrop": "repeating-linear-gradient(0deg, rgba(110, 196, 255, 0.025) 0 1px, transparent 1px 4px), "
                                  "radial-gradient(900px 500px at 80% -10%, rgba(255, 46, 166, 0.16), transparent 62%), "
                                  "radial-gradient(800px 520px at 10% 110%, rgba(46, 155, 255, 0.14), transparent 62%)",
          },
          material="wire",
          room={"accent": "#ff2ea6", "palette": ["#ff2ea6", "#2e9bff", "#7a2eff", "#00e5ff"],
                "back_top": "#160822", "back_bottom": "#030106", "fire": 1.1, "bloom": 1.3, "mist": 1.9, "scan": 0.55,
                "grain": 0.3}),
    Theme("glass", "Glass", "Minimal and calm: frosted translucent panels, soft light, wide curves, gentle motion.",
          tokens={
              "--rgb-bg": "9, 13, 19", "--bg": "#090d13", "--bg-soft": "#0d121a",
              "--rgb-panel": "30, 38, 50", "--rgb-panel-2": "38, 47, 61", "--rgb-panel-3": "48, 58, 74",
              "--surface-solid": "#1e2632", "--rgb-line": "220, 232, 245",
              "--text": "#f2f6fa", "--text-dim": "#b6c2cf", "--text-faint": "#93a1b0",
              "--rgb-accent": "150, 214, 255", "--accent": "#96d6ff", "--accent-soft": "#d6efff", "--accent-deep": "#3d82b0",
              "--radius": "18px", "--radius-sm": "12px", "--label-track": "0.08em",
              "--font": '"Segoe UI Variable Display", "Segoe UI", system-ui, -apple-system, "Helvetica Neue", sans-serif',
              "--dur": "320ms", "--dur-fast": "180ms",
              "--theme-backdrop": "radial-gradient(700px 520px at 20% 15%, rgba(150, 214, 255, 0.12), transparent 65%), "
                                  "radial-gradient(760px 560px at 82% 70%, rgba(200, 170, 255, 0.10), transparent 65%)",
          },
          material="glass",
          room={"accent": "#96d6ff", "palette": ["#96d6ff", "#c8b4ff", "#dfe9f2"], "back_top": "#0e141d",
                "back_bottom": "#05070b", "fire": 0.45, "bloom": 0.8, "mist": 0.7}),

    # Prompt 24 (DEC-0183, DEC-0184): the glass presets, Aquatic the default (Q-37: from Zac's picture). First
    # values; Muse refines them (Q-38). Each passes core/appearance.readability_problems and the accent check.
    Theme("daylight", "Daylight", "Light glass for a bright room: white panels, dark ink, a deep blue accent; "
          "warnings in darker shades of their own colours (Q-115).",
          tokens={
              "--rgb-bg": "234, 240, 246", "--bg": "#eaf0f6", "--bg-soft": "#e2e9f1",
              "--rgb-panel": "255, 255, 255", "--rgb-panel-2": "246, 249, 252", "--rgb-panel-3": "236, 242, 248",
              "--surface-solid": "#ffffff", "--rgb-line": "30, 55, 85",
              "--text": "#0f1b28", "--text-dim": "#33465a", "--text-faint": "#4f6175",
              "--rgb-accent": "10, 106, 168", "--accent": "#0a6aa8", "--accent-soft": "#0a5d93", "--accent-deep": "#074b78",
              "--rgb-accent-2": "47, 95, 201", "--accent-2": "#2f5fc9", "--rgb-accent-3": "90, 79, 196",
              "--accent-3": "#5a4fc4", "--chart-1": "#0a6aa8", "--chart-2": "#2f5fc9", "--chart-3": "#5a4fc4",
              "--radius": "16px", "--radius-sm": "10px", "--label-track": "0.08em",
              "--font": '"Segoe UI Variable Display", "Segoe UI", system-ui, -apple-system, "Helvetica Neue", sans-serif',
              "--theme-backdrop": "radial-gradient(900px 620px at 82% 8%, rgba(10, 106, 168, 0.08), transparent 62%), "
                                  "radial-gradient(820px 600px at 8% 92%, rgba(90, 79, 196, 0.06), transparent 62%), "
                                  "linear-gradient(180deg, #f2f6fa, #e6edf4)",
              "--frame-glow": "0.2",
              "--surface-primary-alpha": "0.82", "--surface-primary-tint": "0", "--surface-primary-blur": "18px",
              "--surface-primary-border": "0.14", "--surface-primary-light": "0.2", "--surface-primary-shadow": "0.12",
              "--surface-secondary-alpha": "0.7", "--surface-secondary-tint": "0",
              "--surface-secondary-blur": "0px", "--surface-secondary-border": "0.12",
              "--surface-secondary-light": "0.12", "--surface-secondary-shadow": "0.08",
              "--surface-floating-alpha": "0.96", "--surface-floating-tint": "0", "--surface-floating-blur": "22px",
              "--surface-floating-border": "0.16", "--surface-floating-light": "0.2", "--surface-floating-shadow": "0.18",
              "--surface-deep-alpha": "0.85", "--surface-deep-tint": "0", "--surface-deep-blur": "24px",
              "--surface-deep-border": "0.12", "--surface-deep-light": "0.14", "--surface-deep-shadow": "0.12",
              "--surface-interactive-alpha": "0.7", "--surface-interactive-tint": "0",
              "--surface-interactive-blur": "8px", "--surface-interactive-border": "0.18",
              "--surface-interactive-light": "0.12", "--surface-interactive-shadow": "0.1",
              # Q-115: the same meanings in darker shades, so they read on white (each checked: `meaning_problems`)
              "--rgb-amber": "138, 86, 0", "--attention": "#8a5600", "--soon": "#8a5600", "--soon-deep": "#5c3a00",
              "--rgb-ok": "19, 115, 66", "--ok": "#137342", "--ok-deep": "#0c4a2b",
              "--rgb-bad": "176, 32, 32", "--bad": "#b02020", "--bad-deep": "#6e1414",
              "--rgb-win": "166, 77, 0", "--win": "#a64d00", "--win-deep": "#6b3200",
          },
          material="glass", light=True,
          room={"accent": "#0a6aa8", "palette": ["#0a6aa8", "#2f5fc9", "#5a4fc4"], "back_top": "#f2f6fa",
                "back_bottom": "#e2e9f1", "fire": 0.3, "bloom": 0.3, "mist": 0.4, "grain": 0.1}),
    # The business app's own skin (Zac, 2026-12-10, from his concept pictures: "a second skin for the business app"):
    # warm parchment panels, walnut ink, a forest-green accent (a yellow-green, well clear of "done" green), soft
    # gold, a book face. The business app always uses it (BUSINESS_THEME); anyone may pick it for all of MIA.
    Theme("homestead", "Homestead", "Parchment and walnut for a maker's workshop: cream panels, dark brown ink, a "
          "forest-green accent and soft gold; warnings in darker shades of their own colours (Q-115).",
          tokens={
              "--rgb-bg": "239, 228, 203", "--bg": "#efe4cb", "--bg-soft": "#e6d7b6",
              "--rgb-panel": "250, 243, 226", "--rgb-panel-2": "245, 235, 212", "--rgb-panel-3": "236, 222, 192",
              "--surface-solid": "#faf3e2", "--rgb-line": "92, 64, 38",
              "--text": "#33240f", "--text-dim": "#56412a", "--text-faint": "#6a5438",
              "--rgb-accent": "63, 102, 40", "--accent": "#3f6628", "--accent-soft": "#365a22", "--accent-deep": "#27421a",
              "--rgb-accent-2": "122, 78, 42", "--accent-2": "#7a4e2a", "--rgb-accent-3": "164, 128, 58",
              "--accent-3": "#a4803a", "--chart-1": "#3f6628", "--chart-2": "#7a4e2a", "--chart-3": "#a4803a",
              "--chart-4": "#6f8f4a", "--chart-5": "#a8714a", "--chart-6": "#c9a86a",
              "--radius": "14px", "--radius-sm": "9px", "--label-track": "0.06em",
              "--font": '"Iowan Old Style", "Palatino Linotype", Palatino, "Book Antiqua", Georgia, "Noto Serif", serif',
              "--font-mono": 'Georgia, "Iowan Old Style", "Noto Serif", serif',  # labels and figures in the book face too
              "--theme-backdrop": "radial-gradient(900px 640px at 85% 0%, rgba(111, 143, 74, 0.22), transparent 60%), "
                                  "radial-gradient(800px 600px at 0% 100%, rgba(122, 78, 42, 0.20), transparent 62%), "
                                  "linear-gradient(180deg, #efe4cb, #e0cda4)",
              "--frame-glow": "0",
              "--surface-primary-alpha": "0.92", "--surface-primary-tint": "0", "--surface-primary-blur": "0px",
              "--surface-primary-border": "0.22", "--surface-primary-light": "0.25", "--surface-primary-shadow": "0.14",
              "--surface-secondary-alpha": "0.85", "--surface-secondary-tint": "0",
              "--surface-secondary-blur": "0px", "--surface-secondary-border": "0.18",
              "--surface-secondary-light": "0.2", "--surface-secondary-shadow": "0.08",
              "--surface-floating-alpha": "0.97", "--surface-floating-tint": "0", "--surface-floating-blur": "0px",
              "--surface-floating-border": "0.24", "--surface-floating-light": "0.25", "--surface-floating-shadow": "0.2",
              "--surface-deep-alpha": "0.94", "--surface-deep-tint": "0", "--surface-deep-blur": "0px",
              "--surface-deep-border": "0.2", "--surface-deep-light": "0.2", "--surface-deep-shadow": "0.14",
              "--surface-interactive-alpha": "0.8", "--surface-interactive-tint": "0",
              "--surface-interactive-blur": "0px", "--surface-interactive-border": "0.24",
              "--surface-interactive-light": "0.2", "--surface-interactive-shadow": "0.06",
              # Q-115: the same meanings in darker shades, so they read on parchment (each checked: `meaning_problems`)
              "--rgb-amber": "138, 86, 0", "--attention": "#8a5600", "--soon": "#8a5600", "--soon-deep": "#5c3a00",
              "--rgb-ok": "19, 115, 66", "--ok": "#137342", "--ok-deep": "#0c4a2b",
              "--rgb-bad": "176, 32, 32", "--bad": "#b02020", "--bad-deep": "#6e1414",
              "--rgb-win": "166, 77, 0", "--win": "#a64d00", "--win-deep": "#6b3200",
          },
          material="glass", light=True,
          room={"accent": "#3f6628", "palette": ["#3f6628", "#7a4e2a", "#a4803a"], "back_top": "#efe4cb",
                "back_bottom": "#e0cda4", "fire": 0.5, "bloom": 0.25, "mist": 0.3, "grain": 0.2}),
    Theme("valley", "Valley", "A misty mountain valley that moves with the hour, behind clear, quiet glass.",
          tokens={
              "--rgb-bg": "16, 22, 36", "--bg": "#101624", "--bg-soft": "#101624",
              "--rgb-panel": "28, 36, 56", "--rgb-panel-2": "36, 46, 70", "--rgb-panel-3": "50, 62, 90",
              "--surface-solid": "#1c2438", "--rgb-line": "206, 220, 246",
              "--text": "#f5f8ff", "--text-dim": "#dce5f6", "--text-faint": "#cfdaee",
              "--rgb-accent": "168, 200, 255", "--accent": "#a8c8ff", "--accent-soft": "#dde9ff", "--accent-deep": "#4a6ca8",
              "--rgb-accent-2": "122, 162, 226", "--accent-2": "#7aa2e2", "--rgb-accent-3": "150, 146, 220", "--accent-3": "#9692dc",
              "--chart-1": "#a8c8ff", "--chart-2": "#7aa2e2", "--chart-3": "#9692dc",
              "--radius": "20px", "--radius-sm": "12px", "--label-track": "0.02em",
              "--font": '"Segoe UI Variable Display", "Segoe UI", system-ui, -apple-system, "Helvetica Neue", sans-serif',
              "--font-mono": '"Segoe UI Variable Text", "Segoe UI", system-ui, -apple-system, sans-serif',
              "--dur": "320ms", "--dur-fast": "180ms", "--ease": "cubic-bezier(0.22, 1, 0.36, 1)",
              "--theme-backdrop": "linear-gradient(180deg, #1c2a49 0%, #46587d 46%, #2b3753 66%, #101624 100%)",
              "--frame-glow": "0.25",
              "--surface-primary-alpha": "0.58",
              "--surface-primary-tint": "0.06",
              "--surface-primary-blur": "18px",
              "--surface-primary-border": "0.14",
              "--surface-primary-light": "0.12",
              "--surface-primary-shadow": "0.35",
              "--surface-secondary-alpha": "0.6",
              "--surface-secondary-tint": "0.05",
              "--surface-secondary-blur": "0px",
              "--surface-secondary-border": "0.11",
              "--surface-secondary-light": "0.08",
              "--surface-secondary-shadow": "0.25",
              "--surface-floating-alpha": "0.92",
              "--surface-floating-tint": "0.06",
              "--surface-floating-blur": "22px",
              "--surface-floating-border": "0.18",
              "--surface-floating-light": "0.14",
              "--surface-floating-shadow": "0.45",
              "--surface-deep-alpha": "0.7",
              "--surface-deep-tint": "0.07",
              "--surface-deep-blur": "22px",
              "--surface-deep-border": "0.16",
              "--surface-deep-light": "0.14",
              "--surface-deep-shadow": "0.4",
              "--surface-interactive-alpha": "0.3",
              "--surface-interactive-tint": "0.06",
              "--surface-interactive-blur": "0px",
              "--surface-interactive-border": "0.18",
              "--surface-interactive-light": "0.1",
              "--surface-interactive-shadow": "0",
          },
          material="glass", scene="valley",
          room={"accent": "#a8c8ff", "palette": ["#a8c8ff", "#7aa2e2", "#9692dc"], "back_top": "#1c2a49",
                "back_bottom": "#101624", "fire": 0.3, "bloom": 0.7, "mist": 1.4}),
    Theme("aquatic", "Aquatic", "Glass over a calm, dim room: blue-graphite panels, a bright cyan frame, charts from cyan to violet.",
          tokens={
              "--rgb-bg": "11, 17, 22",
              "--bg": "#0b1116",
              "--bg-soft": "#0b1116",
              "--rgb-panel": "40, 50, 62",
              "--rgb-panel-2": "48, 58, 70",
              "--rgb-panel-3": "58, 68, 80",
              "--surface-solid": "#28323e",
              "--rgb-line": "200, 225, 240",
              "--text": "#f2f7fa",
              "--text-dim": "#b9c6d2",
              "--text-faint": "#93a3b2",
              "--rgb-accent": "53, 212, 255",
              "--accent": "#35d4ff",
              "--accent-soft": "#aeeeff",
              "--accent-deep": "#0b86ad",
              "--rgb-accent-2": "63, 121, 229",
              "--accent-2": "#3f79e5",
              "--rgb-accent-3": "89, 85, 203",
              "--accent-3": "#5955cb",
              "--chart-1": "#35d4ff",
              "--chart-2": "#3f79e5",
              "--chart-3": "#5955cb",
              "--radius": "16px",
              "--radius-sm": "10px",
              "--label-track": "0.08em",
              "--font": '"Segoe UI Variable Display", "Segoe UI", system-ui, -apple-system, "Helvetica Neue", sans-serif',
              "--dur": "300ms",
              "--dur-fast": "170ms",
              "--theme-backdrop": "radial-gradient(900px 620px at 82% 8%, rgba(53, 212, 255, 0.12), transparent 62%), radial-gradient(820px 600px at 8% 92%, rgba(63, 121, 229, 0.10), transparent 62%), linear-gradient(180deg, #121a22, #0a0f14)",
              "--frame-glow": "0.55",
              "--surface-primary-alpha": "0.62",
              "--surface-primary-tint": "0.06",
              "--surface-primary-blur": "18px",
              "--surface-primary-border": "0.14",
              "--surface-primary-light": "0.12",
              "--surface-primary-shadow": "0.35",
              "--surface-secondary-alpha": "0.5",
              "--surface-secondary-tint": "0.05",
              "--surface-secondary-blur": "0px",
              "--surface-secondary-border": "0.11",
              "--surface-secondary-light": "0.08",
              "--surface-secondary-shadow": "0.25",
              "--surface-floating-alpha": "0.92",
              "--surface-floating-tint": "0.06",
              "--surface-floating-blur": "22px",
              "--surface-floating-border": "0.18",
              "--surface-floating-light": "0.14",
              "--surface-floating-shadow": "0.45",
              "--surface-deep-alpha": "0.7",
              "--surface-deep-tint": "0.07",
              "--surface-deep-blur": "22px",
              "--surface-deep-border": "0.16",
              "--surface-deep-light": "0.14",
              "--surface-deep-shadow": "0.4",
              "--surface-interactive-alpha": "0.3",
              "--surface-interactive-tint": "0.06",
              "--surface-interactive-blur": "0px",
              "--surface-interactive-border": "0.18",
              "--surface-interactive-light": "0.1",
              "--surface-interactive-shadow": "0",
          },
          material="glass",
          room={"accent": "#35d4ff", "palette": ["#35d4ff", "#3f79e5", "#5955cb"], "back_top": "#101820",
                "back_bottom": "#06090c", "fire": 0.4, "bloom": 0.8, "mist": 0.8}),
    Theme("nebula", "Nebula", "Deep space glass: indigo panels, violet and lavender light, cosmic gradients.",
          tokens={
              "--rgb-bg": "12, 10, 24",
              "--bg": "#0c0a18",
              "--bg-soft": "#0c0a18",
              "--rgb-panel": "34, 30, 58",
              "--rgb-panel-2": "42, 38, 66",
              "--rgb-panel-3": "52, 48, 76",
              "--surface-solid": "#221e3a",
              "--rgb-line": "215, 205, 255",
              "--text": "#f4f1ff",
              "--text-dim": "#c2bbe0",
              "--text-faint": "#9d95c0",
              "--rgb-accent": "164, 139, 255",
              "--accent": "#a48bff",
              "--accent-soft": "#d8ccff",
              "--accent-deep": "#5b44c7",
              "--rgb-accent-2": "108, 92, 231",
              "--accent-2": "#6c5ce7",
              "--rgb-accent-3": "210, 184, 255",
              "--accent-3": "#d2b8ff",
              "--chart-1": "#a48bff",
              "--chart-2": "#6c5ce7",
              "--chart-3": "#d2b8ff",
              "--radius": "16px",
              "--radius-sm": "10px",
              "--label-track": "0.08em",
              "--font": '"Segoe UI Variable Display", "Segoe UI", system-ui, -apple-system, "Helvetica Neue", sans-serif',
              "--dur": "300ms",
              "--dur-fast": "170ms",
              "--theme-backdrop": "radial-gradient(900px 640px at 78% 12%, rgba(164, 139, 255, 0.16), transparent 62%), radial-gradient(760px 560px at 12% 85%, rgba(226, 110, 220, 0.10), transparent 62%), linear-gradient(180deg, #120f24, #07060f)",
              "--frame-glow": "0.45",
              "--surface-primary-alpha": "0.62",
              "--surface-primary-tint": "0.06",
              "--surface-primary-blur": "18px",
              "--surface-primary-border": "0.14",
              "--surface-primary-light": "0.12",
              "--surface-primary-shadow": "0.35",
              "--surface-secondary-alpha": "0.5",
              "--surface-secondary-tint": "0.05",
              "--surface-secondary-blur": "0px",
              "--surface-secondary-border": "0.11",
              "--surface-secondary-light": "0.08",
              "--surface-secondary-shadow": "0.25",
              "--surface-floating-alpha": "0.92",
              "--surface-floating-tint": "0.06",
              "--surface-floating-blur": "22px",
              "--surface-floating-border": "0.18",
              "--surface-floating-light": "0.14",
              "--surface-floating-shadow": "0.45",
              "--surface-deep-alpha": "0.7",
              "--surface-deep-tint": "0.07",
              "--surface-deep-blur": "22px",
              "--surface-deep-border": "0.16",
              "--surface-deep-light": "0.14",
              "--surface-deep-shadow": "0.4",
              "--surface-interactive-alpha": "0.3",
              "--surface-interactive-tint": "0.06",
              "--surface-interactive-blur": "0px",
              "--surface-interactive-border": "0.18",
              "--surface-interactive-light": "0.1",
              "--surface-interactive-shadow": "0",
          },
          material="glass",
          room={"accent": "#a48bff", "palette": ["#a48bff", "#6c5ce7", "#e26edc"], "back_top": "#140f28",
                "back_bottom": "#05040a", "fire": 0.4, "bloom": 0.8, "mist": 0.8}),
    Theme("evergreen", "Evergreen", "Forest glass: emerald and pine panels, muted gold light, a natural calm.",
          tokens={
              "--rgb-bg": "8, 17, 13",
              "--bg": "#08110d",
              "--bg-soft": "#08110d",
              "--rgb-panel": "28, 44, 36",
              "--rgb-panel-2": "36, 52, 44",
              "--rgb-panel-3": "46, 62, 54",
              "--surface-solid": "#1c2c24",
              "--rgb-line": "205, 235, 215",
              "--text": "#f1f7f2",
              "--text-dim": "#b6c9bd",
              "--text-faint": "#90a699",
              "--rgb-accent": "217, 184, 103",
              "--accent": "#d9b867",
              "--accent-soft": "#efe0b8",
              "--accent-deep": "#8a6d2a",
              "--rgb-accent-2": "143, 184, 160",
              "--accent-2": "#8fb8a0",
              "--rgb-accent-3": "232, 217, 168",
              "--accent-3": "#e8d9a8",
              "--chart-1": "#d9b867",
              "--chart-2": "#8fb8a0",
              "--chart-3": "#e8d9a8",
              "--radius": "16px",
              "--radius-sm": "10px",
              "--label-track": "0.08em",
              "--font": '"Segoe UI Variable Display", "Segoe UI", system-ui, -apple-system, "Helvetica Neue", sans-serif',
              "--dur": "300ms",
              "--dur-fast": "170ms",
              "--theme-backdrop": "radial-gradient(900px 640px at 80% 10%, rgba(217, 184, 103, 0.10), transparent 62%), radial-gradient(820px 600px at 10% 90%, rgba(46, 125, 90, 0.18), transparent 62%), linear-gradient(180deg, #0f1a14, #060c09)",
              "--frame-glow": "0.35",
              "--surface-primary-alpha": "0.62",
              "--surface-primary-tint": "0.06",
              "--surface-primary-blur": "18px",
              "--surface-primary-border": "0.14",
              "--surface-primary-light": "0.12",
              "--surface-primary-shadow": "0.35",
              "--surface-secondary-alpha": "0.5",
              "--surface-secondary-tint": "0.05",
              "--surface-secondary-blur": "0px",
              "--surface-secondary-border": "0.11",
              "--surface-secondary-light": "0.08",
              "--surface-secondary-shadow": "0.25",
              "--surface-floating-alpha": "0.92",
              "--surface-floating-tint": "0.06",
              "--surface-floating-blur": "22px",
              "--surface-floating-border": "0.18",
              "--surface-floating-light": "0.14",
              "--surface-floating-shadow": "0.45",
              "--surface-deep-alpha": "0.7",
              "--surface-deep-tint": "0.07",
              "--surface-deep-blur": "22px",
              "--surface-deep-border": "0.16",
              "--surface-deep-light": "0.14",
              "--surface-deep-shadow": "0.4",
              "--surface-interactive-alpha": "0.3",
              "--surface-interactive-tint": "0.06",
              "--surface-interactive-blur": "0px",
              "--surface-interactive-border": "0.18",
              "--surface-interactive-light": "0.1",
              "--surface-interactive-shadow": "0",
          },
          material="glass",
          room={"accent": "#d9b867", "palette": ["#d9b867", "#2e7d5a", "#8fb8a0"], "back_top": "#0e1912",
                "back_bottom": "#040806", "fire": 0.4, "bloom": 0.8, "mist": 0.8}),
    Theme("aurelia", "Aurelia", "Warm, luxurious glass: champagne and bronze panels, soft gold light.",
          tokens={
              "--rgb-bg": "18, 14, 9",
              "--bg": "#120e09",
              "--bg-soft": "#120e09",
              "--rgb-panel": "51, 41, 30",
              "--rgb-panel-2": "59, 49, 38",
              "--rgb-panel-3": "69, 59, 48",
              "--surface-solid": "#33291e",
              "--rgb-line": "245, 228, 200",
              "--text": "#fbf6ee",
              "--text-dim": "#d6c9b6",
              "--text-faint": "#b09f88",
              "--rgb-accent": "232, 194, 122",
              "--accent": "#e8c27a",
              "--accent-soft": "#f5e3c0",
              "--accent-deep": "#9a7230",
              "--rgb-accent-2": "192, 138, 74",
              "--accent-2": "#c08a4a",
              "--rgb-accent-3": "243, 220, 174",
              "--accent-3": "#f3dcae",
              "--chart-1": "#e8c27a",
              "--chart-2": "#c08a4a",
              "--chart-3": "#f3dcae",
              "--radius": "16px",
              "--radius-sm": "10px",
              "--label-track": "0.08em",
              "--font": '"Segoe UI Variable Display", "Segoe UI", system-ui, -apple-system, "Helvetica Neue", sans-serif',
              "--dur": "300ms",
              "--dur-fast": "170ms",
              "--theme-backdrop": "radial-gradient(900px 640px at 78% 10%, rgba(232, 194, 122, 0.14), transparent 62%), radial-gradient(780px 580px at 12% 88%, rgba(192, 138, 74, 0.12), transparent 62%), linear-gradient(180deg, #1a140d, #0a0805)",
              "--frame-glow": "0.45",
              "--surface-primary-alpha": "0.62",
              "--surface-primary-tint": "0.06",
              "--surface-primary-blur": "18px",
              "--surface-primary-border": "0.14",
              "--surface-primary-light": "0.12",
              "--surface-primary-shadow": "0.35",
              "--surface-secondary-alpha": "0.5",
              "--surface-secondary-tint": "0.05",
              "--surface-secondary-blur": "0px",
              "--surface-secondary-border": "0.11",
              "--surface-secondary-light": "0.08",
              "--surface-secondary-shadow": "0.25",
              "--surface-floating-alpha": "0.92",
              "--surface-floating-tint": "0.06",
              "--surface-floating-blur": "22px",
              "--surface-floating-border": "0.18",
              "--surface-floating-light": "0.14",
              "--surface-floating-shadow": "0.45",
              "--surface-deep-alpha": "0.7",
              "--surface-deep-tint": "0.07",
              "--surface-deep-blur": "22px",
              "--surface-deep-border": "0.16",
              "--surface-deep-light": "0.14",
              "--surface-deep-shadow": "0.4",
              "--surface-interactive-alpha": "0.3",
              "--surface-interactive-tint": "0.06",
              "--surface-interactive-blur": "0px",
              "--surface-interactive-border": "0.18",
              "--surface-interactive-light": "0.1",
              "--surface-interactive-shadow": "0",
          },
          material="glass",
          room={"accent": "#e8c27a", "palette": ["#e8c27a", "#c08a4a", "#f3dcae"], "back_top": "#1a130b",
                "back_bottom": "#060403", "fire": 0.4, "bloom": 0.8, "mist": 0.8}),
    Theme("glacial", "Glacial", "Crystalline glass: ice-blue and silver panels, cool white light, clean edges.",
          tokens={
              "--rgb-bg": "13, 18, 24",
              "--bg": "#0d1218",
              "--bg-soft": "#0d1218",
              "--rgb-panel": "42, 52, 64",
              "--rgb-panel-2": "50, 60, 72",
              "--rgb-panel-3": "60, 70, 82",
              "--surface-solid": "#2a3440",
              "--rgb-line": "225, 240, 255",
              "--text": "#f7fbff",
              "--text-dim": "#c5d3e0",
              "--text-faint": "#9eaebe",
              "--rgb-accent": "191, 230, 255",
              "--accent": "#bfe6ff",
              "--accent-soft": "#e6f4ff",
              "--accent-deep": "#5e8db4",
              "--rgb-accent-2": "143, 184, 221",
              "--accent-2": "#8fb8dd",
              "--rgb-accent-3": "230, 244, 255",
              "--accent-3": "#e6f4ff",
              "--chart-1": "#bfe6ff",
              "--chart-2": "#8fb8dd",
              "--chart-3": "#e6f4ff",
              "--radius": "18px",
              "--radius-sm": "10px",
              "--label-track": "0.08em",
              "--font": '"Segoe UI Variable Display", "Segoe UI", system-ui, -apple-system, "Helvetica Neue", sans-serif',
              "--dur": "300ms",
              "--dur-fast": "170ms",
              "--theme-backdrop": "radial-gradient(900px 640px at 80% 8%, rgba(191, 230, 255, 0.14), transparent 62%), radial-gradient(800px 600px at 10% 90%, rgba(143, 184, 221, 0.10), transparent 62%), linear-gradient(180deg, #141b23, #090d12)",
              "--frame-glow": "0.4",
              "--surface-primary-alpha": "0.62",
              "--surface-primary-tint": "0.06",
              "--surface-primary-blur": "18px",
              "--surface-primary-border": "0.14",
              "--surface-primary-light": "0.12",
              "--surface-primary-shadow": "0.35",
              "--surface-secondary-alpha": "0.5",
              "--surface-secondary-tint": "0.05",
              "--surface-secondary-blur": "0px",
              "--surface-secondary-border": "0.11",
              "--surface-secondary-light": "0.08",
              "--surface-secondary-shadow": "0.25",
              "--surface-floating-alpha": "0.92",
              "--surface-floating-tint": "0.06",
              "--surface-floating-blur": "22px",
              "--surface-floating-border": "0.18",
              "--surface-floating-light": "0.14",
              "--surface-floating-shadow": "0.45",
              "--surface-deep-alpha": "0.7",
              "--surface-deep-tint": "0.07",
              "--surface-deep-blur": "22px",
              "--surface-deep-border": "0.16",
              "--surface-deep-light": "0.14",
              "--surface-deep-shadow": "0.4",
              "--surface-interactive-alpha": "0.3",
              "--surface-interactive-tint": "0.06",
              "--surface-interactive-blur": "0px",
              "--surface-interactive-border": "0.18",
              "--surface-interactive-light": "0.1",
              "--surface-interactive-shadow": "0",
          },
          material="glass",
          room={"accent": "#bfe6ff", "palette": ["#bfe6ff", "#8fb8dd", "#e6f4ff"], "back_top": "#131a22",
                "back_bottom": "#06090c", "fire": 0.4, "bloom": 0.8, "mist": 0.8}),
    Theme("eclipse", "Eclipse", "Cinematic glass: charcoal and black panels, restrained crimson light.",
          tokens={
              "--rgb-bg": "7, 7, 7",
              "--bg": "#070707",
              "--bg-soft": "#070707",
              "--rgb-panel": "29, 27, 28",
              "--rgb-panel-2": "37, 35, 36",
              "--rgb-panel-3": "47, 45, 46",
              "--surface-solid": "#1d1b1c",
              "--rgb-line": "235, 220, 222",
              "--text": "#f5f2f2",
              "--text-dim": "#c4bcbd",
              "--text-faint": "#9a9192",
              "--rgb-accent": "224, 48, 106",
              "--accent": "#e0306a",
              "--accent-soft": "#f2a3bd",
              "--accent-deep": "#8c1a40",
              "--rgb-accent-2": "142, 42, 68",
              "--accent-2": "#8e2a44",
              "--rgb-accent-3": "242, 184, 198",
              "--accent-3": "#f2b8c6",
              "--chart-1": "#e0306a",
              "--chart-2": "#8e2a44",
              "--chart-3": "#f2b8c6",
              "--radius": "16px",
              "--radius-sm": "10px",
              "--label-track": "0.08em",
              "--font": '"Segoe UI Variable Display", "Segoe UI", system-ui, -apple-system, "Helvetica Neue", sans-serif',
              "--dur": "300ms",
              "--dur-fast": "170ms",
              "--theme-backdrop": "radial-gradient(860px 620px at 82% 10%, rgba(224, 48, 106, 0.12), transparent 60%), radial-gradient(760px 560px at 10% 90%, rgba(120, 20, 40, 0.14), transparent 60%), linear-gradient(180deg, #0e0c0c, #040404)",
              "--frame-glow": "0.35",
              "--surface-primary-alpha": "0.62",
              "--surface-primary-tint": "0.06",
              "--surface-primary-blur": "18px",
              "--surface-primary-border": "0.14",
              "--surface-primary-light": "0.12",
              "--surface-primary-shadow": "0.35",
              "--surface-secondary-alpha": "0.5",
              "--surface-secondary-tint": "0.05",
              "--surface-secondary-blur": "0px",
              "--surface-secondary-border": "0.11",
              "--surface-secondary-light": "0.08",
              "--surface-secondary-shadow": "0.25",
              "--surface-floating-alpha": "0.92",
              "--surface-floating-tint": "0.06",
              "--surface-floating-blur": "22px",
              "--surface-floating-border": "0.18",
              "--surface-floating-light": "0.14",
              "--surface-floating-shadow": "0.45",
              "--surface-deep-alpha": "0.7",
              "--surface-deep-tint": "0.07",
              "--surface-deep-blur": "22px",
              "--surface-deep-border": "0.16",
              "--surface-deep-light": "0.14",
              "--surface-deep-shadow": "0.4",
              "--surface-interactive-alpha": "0.3",
              "--surface-interactive-tint": "0.06",
              "--surface-interactive-blur": "0px",
              "--surface-interactive-border": "0.18",
              "--surface-interactive-light": "0.1",
              "--surface-interactive-shadow": "0",
          },
          material="glass",
          room={"accent": "#e0306a", "palette": ["#e0306a", "#8e2a44", "#f2b8c6"], "back_top": "#120a0c",
                "back_bottom": "#030202", "fire": 0.4, "bloom": 0.8, "mist": 0.8}),
    # DEC-0312 (Zac, 2026-12-16: "garage a more sharp steel look"): the Garage's own look, and a theme to pick.
    Theme("steel", "Steel", "Sharp steel for a garage: brushed gunmetal panels, square edges, cold steel-blue light.",
          tokens={
              "--rgb-bg": "12, 14, 17", "--bg": "#0c0e11", "--bg-soft": "#111418",
              "--rgb-panel": "38, 42, 48", "--rgb-panel-2": "46, 51, 58", "--rgb-panel-3": "56, 62, 70",
              "--surface-solid": "#262a30", "--rgb-line": "196, 206, 218",
              "--text": "#eef2f6", "--text-dim": "#bcc5cf", "--text-faint": "#939ea9",
              "--rgb-accent": "143, 176, 204", "--accent": "#8fb0cc", "--accent-soft": "#c4d6e6",
              "--accent-deep": "#4d6a84",
              "--rgb-accent-2": "176, 184, 194", "--accent-2": "#b0b8c2", "--rgb-accent-3": "110, 140, 168",
              "--accent-3": "#6e8ca8",
              "--chart-1": "#8fb0cc", "--chart-2": "#b0b8c2", "--chart-3": "#6e8ca8", "--chart-4": "#d6dde4",
              "--chart-5": "#5a7186", "--chart-6": "#9aa4ae",
              "--radius": "3px", "--radius-sm": "2px", "--label-track": "0.12em",
              "--font": 'Bahnschrift, "DIN Alternate", "Roboto Condensed", "Segoe UI", system-ui, sans-serif',
              "--dur": "160ms", "--dur-fast": "90ms",
              # brushed metal: fine horizontal grain over a cold top light
              "--theme-backdrop": "repeating-linear-gradient(0deg, rgba(255, 255, 255, 0.018) 0 1px, transparent 1px 3px), "
                                  "radial-gradient(1000px 520px at 50% -10%, rgba(143, 176, 204, 0.16), transparent 65%), "
                                  "linear-gradient(180deg, #181c21, #0a0c0e)",
              "--frame-glow": "0.15",
              "--surface-primary-alpha": "0.9", "--surface-primary-tint": "0.03", "--surface-primary-blur": "0px",
              "--surface-primary-border": "0.22", "--surface-primary-light": "0.16", "--surface-primary-shadow": "0.45",
              "--surface-secondary-alpha": "0.82", "--surface-secondary-tint": "0.02",
              "--surface-secondary-blur": "0px", "--surface-secondary-border": "0.18",
              "--surface-secondary-light": "0.1", "--surface-secondary-shadow": "0.3",
              "--surface-floating-alpha": "0.96", "--surface-floating-tint": "0.03", "--surface-floating-blur": "0px",
              "--surface-floating-border": "0.26", "--surface-floating-light": "0.18", "--surface-floating-shadow": "0.5",
              "--surface-deep-alpha": "0.92", "--surface-deep-tint": "0.03", "--surface-deep-blur": "0px",
              "--surface-deep-border": "0.2", "--surface-deep-light": "0.12", "--surface-deep-shadow": "0.45",
              "--surface-interactive-alpha": "0.5", "--surface-interactive-tint": "0.04",
              "--surface-interactive-blur": "0px", "--surface-interactive-border": "0.28",
              "--surface-interactive-light": "0.14", "--surface-interactive-shadow": "0.1",
          },
          material="solid",
          room={"accent": "#8fb0cc", "palette": ["#8fb0cc", "#b0b8c2", "#6e8ca8"], "back_top": "#181c21",
                "back_bottom": "#060708", "fire": 0.5, "bloom": 0.4, "mist": 0.3, "scan": 0.0, "grain": 0.3}),
)}


# The Studio's fonts: system stacks only (MIA is offline, DEC-0023).
FONTS: dict[str, tuple[str, str]] = {
    "system": ("System (Segoe UI)", '"Segoe UI Variable Text", "Segoe UI", system-ui, -apple-system, Roboto, '
                                    '"Helvetica Neue", Arial, sans-serif'),
    "display": ("Display (light, wide)", '"Segoe UI Variable Display", "Segoe UI", system-ui, -apple-system, '
                                         '"Helvetica Neue", sans-serif'),
    "y2k": ("Y2K (Trebuchet)", '"Trebuchet MS", Verdana, "Segoe UI", system-ui, sans-serif'),
    "technical": ("Technical (Bahnschrift)", 'Bahnschrift, "DIN Alternate", "Roboto Condensed", "Arial Narrow", '
                                             'system-ui, sans-serif'),
    "rounded": ("Rounded", '"Segoe UI Variable Small", "Nunito", "Varela Round", "Arial Rounded MT Bold", system-ui, '
                           'sans-serif'),
    "mono": ("Monospace", 'ui-monospace, "Cascadia Mono", "SF Mono", "JetBrains Mono", Menlo, Consolas, monospace'),
}
# Stark's values, which live in web/tokens.css rather than in its (empty) token list.
STARK_CHOICES = {"accent": "#35d4ff", "background": "#05070a", "panel": "#0c1016", "text": "#e6eef6",
                 "line": "#96b6d4", "radius": 6, "font": "system", "material": "solid",
                 "fire": 1.0, "bloom": 1.0, "mist": 1.0, "scan": 0.0, "grain": 0.0, "palette": [],
                 # DEC-0140: a picture MIA painted, behind every page and on the room's far wall, and how strongly
                 "backdrop": "", "backdrop_strength": 0.6,
                 "sound": "classic"}  # the theme's chimes (SOUND_SETS), opt-in by picking one
_ART_ID = re.compile(r"^[a-f0-9]{12}$")
# Hues that mean something (DEC-0014, DEC-0186): an accent near them would read as a warning, an error, "done" or a
# reward. Each with the saturation from which it reads as that meaning: since DEC-0186 (Zac, Q-41: "Allow gold") a soft
# gold, champagne or bronze accent is allowed (under 0.8), while a vivid amber or orange still reads as "needs you".
# Rewards are a deep legendary orange (Zac, 2026-11-16: "A reward can be like borderlands legendary orange"), which
# sits inside amber's band, so a vivid orange accent is refused for both meanings.
MEANING_HUES = (("amber or orange, which means something needs you or a reward", 34, 0.8),
                ("red, which means an error", 2, 0.35), ("green, which means done", 151, 0.35))


def _rgb(hex_colour: str) -> tuple[int, int, int]:
    """Pure logic. "#rrggbb" as (r, g, b)."""
    n = int(hex_colour[1:7], 16)
    return n >> 16 & 255, n >> 8 & 255, n & 255


def _hex(rgb: tuple) -> str:
    """Pure logic. (r, g, b) as "#rrggbb"."""
    return "#" + "".join(f"{max(0, min(255, round(v))):02x}" for v in rgb)


def mix(a: str, b: str, t: float) -> str:
    """Pure logic. Colour a moved t of the way to b (web/studio.js mixes the same way)."""
    x, y = _rgb(a), _rgb(b)
    return _hex(tuple(x[i] + (y[i] - x[i]) * t for i in range(3)))


def triplet(hex_colour: str) -> str:
    """Pure logic. "#rrggbb" as the "r, g, b" the --rgb-* tokens take."""
    return ", ".join(str(v) for v in _rgb(hex_colour))


def contrast(a: str, b: str) -> float:
    """Pure logic. The WCAG contrast ratio of two colours (1 to 21)."""
    def lum(c):
        def ch(v):
            v /= 255
            return v / 12.92 if v <= 0.03928 else ((v + 0.055) / 1.055) ** 2.4
        r, g, bl = (ch(v) for v in _rgb(c))
        return 0.2126 * r + 0.7152 * g + 0.0722 * bl
    hi, lo = sorted((lum(a), lum(b)), reverse=True)
    return (hi + 0.05) / (lo + 0.05)


def accent_problem(hex_colour: str) -> Optional[str]:
    """Pure logic. Why this accent can't be a theme's (it would read as vivid amber or orange, red or green), or None.
    Pale and grey accents are fine whatever their hue, and so is a soft gold (DEC-0186)."""
    import colorsys

    r, g, b = (v / 255 for v in _rgb(hex_colour))
    hue, light, sat = colorsys.rgb_to_hls(r, g, b)
    if sat < 0.35 or light > 0.85 or light < 0.12:
        return None
    degrees = hue * 360
    for meaning, centre, vivid in MEANING_HUES:
        if min(abs(degrees - centre), 360 - abs(degrees - centre)) < 20 and sat >= vivid:
            return f"That accent would look like {meaning}. Try a blue, violet, pink, cyan, a soft gold or white."
    return None


def choices_of(theme: dict) -> dict:
    """Pure logic. A theme as the Studio's choices: its saved ones, else read back from its tokens, room, backdrop
    picture and sound set over Stark's."""
    if theme.get("choices"):
        return {**STARK_CHOICES, **theme["choices"]}
    tokens, room = theme.get("tokens") or {}, theme.get("room") or {}

    def rgb_token(name, fallback):
        value = tokens.get(name)
        if not value:
            return fallback
        try:
            return _hex(tuple(int(v) for v in value.split(",")))
        except ValueError:
            return fallback
    font = next((k for k, (_label, stack) in FONTS.items() if stack == tokens.get("--font")), "system")
    radius = tokens.get("--radius", "6px").rstrip("px")
    return {**STARK_CHOICES,
            "accent": tokens.get("--accent", STARK_CHOICES["accent"]),
            "background": tokens.get("--bg", STARK_CHOICES["background"]),
            "panel": rgb_token("--rgb-panel", STARK_CHOICES["panel"]),
            "text": tokens.get("--text", STARK_CHOICES["text"]),
            "line": rgb_token("--rgb-line", STARK_CHOICES["line"]),
            "radius": int(float(radius)) if radius.replace(".", "", 1).isdigit() else 6,
            "font": font, "material": theme.get("material") or "solid",
            **{k: room[k] for k in ROOM_LEVELS if k in room}, "palette": list(room.get("palette") or []),
            "backdrop": (theme.get("backdrop") or {}).get("art", ""),
            "backdrop_strength": (theme.get("backdrop") or {}).get("strength", 0.6),
            "sound": theme.get("sound") if theme.get("sound") in SOUND_SETS else "classic"}


def build_theme(choices: dict, base: Optional[dict] = None, theme_id: str = "", name: str = "") -> dict:
    """Pure logic. A whole theme (cleaned) from the Studio's choices, on top of a base theme's other tokens (its
    backdrop gradient, label spacing, motion, living scene), with the backdrop picture the choices name (DEC-0140). Raises ValueError
    when a colour isn't #rrggbb, the accent would read as a meaning colour, the text and background are under
    4.5:1, or (a glass theme) the text on any glass tier as it really shows is (core/appearance.readability_problems)."""
    c = {**STARK_CHOICES, **{k: v for k, v in (choices or {}).items() if v is not None}}
    for key in ("accent", "background", "panel", "text", "line"):
        if not _HEX.match(str(c[key])):
            raise ValueError(f"Pick a colour for the {key}.")
    problem = accent_problem(c["accent"])
    if problem:
        raise ValueError(problem)
    if contrast(c["text"], c["background"]) < 4.5 or contrast(c["text"], c["panel"]) < 4.5:
        raise ValueError("The text would be hard to read on that background. Make one lighter or darker.")
    radius = max(0, min(28, int(float(c["radius"]))))
    base = base or {}
    tokens = dict(base.get("tokens") or {})
    tokens.update({
        "--accent": c["accent"], "--rgb-accent": triplet(c["accent"]),
        "--accent-soft": mix(c["accent"], "#ffffff", 0.6), "--accent-deep": mix(c["accent"], "#000000", 0.45),
        "--bg": c["background"], "--rgb-bg": triplet(c["background"]), "--bg-soft": mix(c["background"], "#ffffff", 0.025),
        "--rgb-panel": triplet(c["panel"]), "--rgb-panel-2": triplet(mix(c["panel"], "#ffffff", 0.04)),
        "--rgb-panel-3": triplet(mix(c["panel"], "#ffffff", 0.09)), "--surface-solid": c["panel"],
        "--text": c["text"], "--text-dim": mix(c["text"], c["background"], 0.3),
        "--text-faint": mix(c["text"], c["background"], 0.45),
        "--rgb-line": triplet(c["line"]),
        "--radius": f"{radius}px", "--radius-sm": f"{round(radius * 0.66)}px",
        "--font": FONTS.get(c["font"], FONTS["system"])[1],
    })
    room = dict(base.get("room") or {})
    room.update({"accent": c["accent"], **{k: c[k] for k in ROOM_LEVELS if k in c}})
    palette = [p for p in (c.get("palette") or []) if _HEX.match(str(p))]
    if palette:
        room["palette"] = palette
    else:
        room.pop("palette", None)
    data = clean_theme({"id": theme_id or base.get("id") or "my_theme", "name": name or base.get("name") or "My theme",
                        "line": base.get("line", ""), "tokens": tokens, "material": c["material"], "room": room,
                        "sound": c.get("sound"), "scene": base.get("scene")})  # a copy of Valley keeps its valley
    art = str(c.get("backdrop") or "")
    if _ART_ID.match(art):
        try:
            strength = max(0.1, min(1.0, float(c.get("backdrop_strength", 0.6))))
        except (TypeError, ValueError):
            strength = 0.6
        data["backdrop"] = {"art": art, "strength": strength}
    data["choices"] = {k: c[k] for k in STARK_CHOICES}
    data["choices"]["radius"] = radius
    data["choices"]["palette"] = palette
    data["choices"]["backdrop"] = art if _ART_ID.match(art) else ""
    data["choices"]["sound"] = data["sound"]
    from core.appearance import readability_problems  # late: appearance is built on this module

    faint = readability_problems(data)  # the glass tiers as they really show (DEC-0184; Fable's review, 2026-11-16)
    if faint:
        raise ValueError(f"The text would be hard to read on this theme's glass ({faint[0]}). Make the text lighter "
                         "or the panels darker.")
    return data


def _hue(hex_colour: str) -> float:
    """Pure logic. A #rrggbb colour's hue, 0 to 360."""
    import colorsys

    r, g, b = (int(hex_colour[i:i + 2], 16) / 255 for i in (1, 3, 5))
    return colorsys.rgb_to_hsv(r, g, b)[0] * 360


def meaning_problems(tokens: dict) -> list[str]:
    """Pure logic. Why a light theme's meaning colours can't stand ([] when they can): each one it sets, and its deep
    version, must be a #rrggbb within 15 degrees of its meaning's hue (amber stays amber), nearer its own meaning's hue
    than any other's (the reward's orange never becomes amber), and read at 4.5:1 on white; each main one must stay a
    colour (saturation 0.5 or more, brightness 0.3 or more: never near-black, which would read as body text); each rgb
    triplet must be its colour's own. Review of 2026-11-23."""
    import colorsys

    out = []
    meaning_of = {"--attention": "amber", "--soon": "amber", "--ok": "ok", "--bad": "bad", "--win": "win"}
    hues = {"amber": _hue(MEANING_BASE["--attention"]), "ok": _hue(MEANING_BASE["--ok"]),
            "bad": _hue(MEANING_BASE["--bad"]), "win": _hue(MEANING_BASE["--win"])}

    def apart(a: float, b: float) -> float:
        d = abs(a - b) % 360
        return min(d, 360 - d)

    for key, meaning in meaning_of.items():
        value = str(tokens.get(key, ""))
        if not _HEX.match(value):
            continue
        r, g, b = (int(value[i:i + 2], 16) / 255 for i in (1, 3, 5))
        _h, sat, bright = colorsys.rgb_to_hsv(r, g, b)
        if sat < 0.5 or bright < 0.3:
            out.append(f"{key} would be too grey or too dark to read as its meaning")
        own = apart(_hue(value), hues[meaning])
        if any(apart(_hue(value), h) < own for m, h in hues.items() if m != meaning):
            out.append(f"{key} would read as another meaning's colour")
    for rgb_key, key in MEANING_RGB.items():
        if rgb_key in tokens and (not _HEX.match(str(tokens.get(key, ""))) or
                                  str(tokens[rgb_key]).replace(" ", "") != triplet(tokens[key]).replace(" ", "")):
            out.append(f"{rgb_key} isn't {key}'s own colour")
    for key, base in [*MEANING_BASE.items(), *((deep, MEANING_BASE[of]) for deep, of in MEANING_DEEP.items())]:
        value = str(tokens.get(key, ""))
        if not value:
            continue
        if not _HEX.match(value):
            out.append(f"{key} isn't a colour")
            continue
        apart = abs(_hue(value) - _hue(base)) % 360
        if min(apart, 360 - apart) > 15:
            out.append(f"{key} would no longer read as its meaning")
        if contrast(value, "#ffffff") < 4.5:
            out.append(f"{key} would be {contrast(value, '#ffffff'):.1f}:1 on white, under 4.5:1")
    return out


ON_ACCENT = "#02121a"  # web/tokens.css's dark ink on an accent fill, kept wherever it reads


def readable_inks(tokens: dict, light: bool = False) -> dict:
    """Pure logic. The two inks a theme's accent needs to stay readable (WCAG AA, 4.5:1; benchmark C12-T03): `--on-accent`,
    text on a button filled with the accent (web/tokens.css's dark ink where it reads, else whichever of black, white
    and the theme's own text and background reads best: a dark accent gets light text), and `--accent-ink`, text drawn
    in the accent itself, the accent lifted toward white (or, on a light theme, taken toward black) until it reads on
    the theme's panels. {} when the accent isn't a #rrggbb colour."""
    accent = str(tokens.get("--accent", ""))
    if not _HEX.match(accent):
        return {}
    out = {}
    if contrast(accent, ON_ACCENT) < 4.5:
        inks = [c for c in (ON_ACCENT, "#000000", "#ffffff", tokens.get("--text"), tokens.get("--bg"))
                if _HEX.match(str(c or ""))]
        out["--on-accent"] = max(inks, key=lambda c: contrast(accent, c))
    try:
        panel = _hex(tuple(int(v) for v in str(tokens.get("--rgb-panel", "")).split(",")))
    except ValueError:
        return out
    toward = "#000000" if light else "#ffffff"
    ink = accent
    for step in range(1, 21):
        if contrast(ink, panel) >= 4.5:
            break
        ink = mix(accent, toward, step * 0.05)
    out["--accent-ink"] = ink
    return out


def clean_theme(data: dict) -> dict:
    """Pure logic. A theme's data as the page may use it: {id, name, line, tokens, material, room, light}, keeping
    only the tokens and room settings a theme may change (and, for a theme that says it's light and whose panels are,
    the meaning colours' darker shades when `meaning_problems` finds none: Q-115), dropping any value that could break out of CSS (url(), braces,
    semicolons, angle brackets, backslashes) or runs long, clamping the glass tiers' values (`clamp_tier`) and the
    room's levels, and keeping only #rrggbb
    colours in the room; a backdrop picture is kept only as a picture id with its strength (DEC-0140), and the sound
    set only as one of SOUND_SETS (else classic), and a scene only as one of SCENES. Raises ValueError without an id or name."""
    theme_id = str(data.get("id") or "").strip()
    name = str(data.get("name") or "").strip()
    if not re.fullmatch(r"[a-z0-9_]{1,32}", theme_id) or not name:
        raise ValueError("A theme needs an id (lowercase letters, digits, _) and a name.")
    tokens = {}
    for key, value in (data.get("tokens") or {}).items():
        value = str(value).strip()
        if key in TOKENS and value and len(value) <= 600 and not _BAD.search(value):
            if key in TIER_TOKENS:
                value = clamp_tier(key, value)
                if not value:
                    continue
            tokens[key] = value
    light = bool(data.get("light")) and is_light(tokens)
    meanings = {k: str(v).strip() for k, v in (data.get("tokens") or {}).items() if k in MEANING_TOKENS}
    if light and meanings and not meaning_problems(meanings) \
            and not any(_BAD.search(v) or len(v) > 40 for v in meanings.values()):
        tokens.update(meanings)  # Q-115: a light theme's darker shades of the same meanings, checked
    room: dict = {}
    raw = data.get("room") or {}
    for key in ROOM_COLOURS:
        if _HEX.match(str(raw.get(key, ""))):
            room[key] = raw[key]
    palette = [c for c in (raw.get("palette") or []) if _HEX.match(str(c))][:6]
    if palette:
        room["palette"] = palette
    for key, (low, high) in ROOM_LEVELS.items():
        if key in raw:
            try:
                room[key] = max(low, min(high, float(raw[key])))
            except (TypeError, ValueError):
                pass
    material = data.get("material") if data.get("material") in MATERIALS else "solid"
    out = {"id": theme_id, "name": name[:40], "line": str(data.get("line") or "")[:160], "tokens": tokens,
           "material": material, "room": room, "light": light,
           "sound": data.get("sound") if data.get("sound") in SOUND_SETS else "classic"}
    if data.get("scene") in SCENES:
        out["scene"] = data["scene"]
    backdrop = data.get("backdrop") if isinstance(data.get("backdrop"), dict) else {}
    if _ART_ID.match(str(backdrop.get("art", ""))):  # one of the person's pictures, by id (core/art_studio.py)
        try:
            strength = max(0.1, min(1.0, float(backdrop.get("strength", 0.6))))
        except (TypeError, ValueError):
            strength = 0.6
        out["backdrop"] = {"art": backdrop["art"], "strength": strength}
    return out


def as_data(theme: Theme) -> dict:
    """Pure logic. A built-in theme as plain data (what clean_theme takes), with whether it's light and
    its living scene."""
    return {"id": theme.id, "name": theme.name, "line": theme.line, "tokens": dict(theme.tokens),
            "material": theme.material, "room": dict(theme.room), "sound": "classic", "light": theme.light, "scene": theme.scene}


def custom_themes(context) -> list[dict]:
    """The person's own saved themes, each cleaned again on the way out (a bad one is skipped)."""
    from core import person_settings

    out = []
    for raw in person_settings.get(context, CUSTOM_KEY, []) or []:
        try:
            data = clean_theme(raw)
        except (ValueError, AttributeError, TypeError):
            continue
        if isinstance(raw, dict) and isinstance(raw.get("choices"), dict):
            data["choices"] = {k: raw["choices"][k] for k in STARK_CHOICES if k in raw["choices"]}
        out.append(data)
    return out[:MAX_CUSTOM]


def all_themes(context) -> dict[str, dict]:
    """Every theme this person can use: the built-in ones, then their own, by id."""
    found = {t.id: clean_theme(as_data(t)) for t in THEMES.values()}
    for data in custom_themes(context):
        found.setdefault(data["id"], data)
    return found


def choices(context) -> list[tuple[str, str]]:
    """Pure-ish. (id, name) for every theme this person can pick (Settings' list), each page's own look first
    (DEC-0312)."""
    return [(PAGES, PAGES_NAME)] + [(theme_id, data["name"]) for theme_id, data in all_themes(context).items()]


# DEC-0312: each area's own look (core/web_areas.AREAS ids), worn unless the person picks a theme. Areas not named
# here wear DEFAULT_THEME's.
AREA_LOOKS = {
    "dashboard": "valley", "ai_tools": "valley", "home": "aurelia", "kitchen": "homestead",
    "homestead": "homestead", "businesses": "homestead", "garage": "steel", "smart_devices": "steel",
    "finances": "evergreen", "health": "glacial", "missions": "nebula", "recreation": "cyberpunk",
    "learning": "daylight", "personal_tools": "glass", "accounts": "glass", "your_data": "glass",
    "security": "eclipse", "settings": "stark", "system": "stark",
}


def pages_on(context) -> bool:
    """Whether the person wears each page's own look (DEC-0312): true until they pick a theme, and again once they pick
    "each page's own look" (`PAGES`) or the theme they picked is gone."""
    from core import person_settings

    value = person_settings.get(context, KEY, PAGES) or PAGES
    return value == PAGES or (value not in THEMES and value not in {t["id"] for t in custom_themes(context)})


def area_looks(context) -> dict[str, str]:
    """Each area's theme id while the person wears each page's own look (`AREA_LOOKS`), else {} (their theme then
    overrides every page, DEC-0312)."""
    return dict(AREA_LOOKS) if pages_on(context) else {}


def theme_of(context) -> str:
    """The person's theme id (`DEFAULT_THEME` when they haven't picked one, wear each page's own look, or it isn't one
    of theirs): the look of anything that wears one theme for everything (the room, the glasses, the Studio's base)."""
    from core import person_settings

    value = person_settings.get(context, KEY, DEFAULT_THEME) or DEFAULT_THEME
    return value if value in THEMES or value in {t["id"] for t in custom_themes(context)} else DEFAULT_THEME


def for_shell(context) -> dict:
    """The person's theme (built-in or their own), cleaned, for every page (/api/shell display.theme)."""
    return all_themes(context)[theme_of(context)]


def studio(context) -> dict:
    """The Theme Studio's screen: every theme with its Studio choices and its export file (built-in first, then
    theirs), the one in use, the fonts, materials, the room's level ranges, the sound sets, the parts Mix Two can take,
    the file format, a few sample portals, the checks' values (each meaning hue with the saturation from which it
    reads as that meaning, DEC-0186) and the "Your look" picker (`look`: colours, layout and glass, DEC-0184)."""
    themes = all_themes(context)
    from core.theme_actions import export

    return {"current": theme_of(context),
            "themes": [{**data, "own": theme_id not in THEMES, "choices": choices_of(data), "file": export(data)}
                       for theme_id, data in themes.items()],
            "fonts": [{"id": k, "label": label, "stack": stack} for k, (label, stack) in FONTS.items()],
            "materials": list(MATERIALS), "levels": {k: list(v) for k, v in ROOM_LEVELS.items()},
            "sounds": [{"id": k, "label": label} for k, label in SOUND_SETS.items()],
            "parts": [{"id": k, "label": label} for k, (label, _keys) in PARTS.items()],
            "max_own": MAX_CUSTOM, "sample": _sample_portals(), "file_format": "mia-theme/1",
            # the same checks build_theme makes, so the page can say so as you pick (core still decides on save)
            "meaning_hues": [{"meaning": m, "hue": h, "vivid": v} for m, h, v in MEANING_HUES], "min_contrast": 4.5,
            # "Your look" (prompt 24 A5, DEC-0184): theme, colours, layout and glass as separate picks
            "look": _look(context)}


def _look(context) -> dict:
    """The Studio's "Your look" picker (core/appearance.picker); imported here, as appearance imports this module."""
    from core.appearance import picker

    return picker(context)


def _sample_portals() -> list[dict]:
    """A few areas for the Studio's little room (core/web_areas.AREAS), with their own colours."""
    from core.web_areas import AREAS

    return [{"id": a.id, "name": a.name, "icon": a.icon, "hue": a.hue, "needs": 1 if i == 1 else 0}
            for i, a in enumerate(AREAS[:5])]


# The parts of a theme that can come from another when mixing two (Theme Studio step 3): the Studio's choices in each.
PARTS = {
    "colours": ("Colours", ("accent", "background", "panel", "text", "line")),
    "shape": ("Shape and type", ("radius", "font", "material")),
    "room": ("The room's light", ("fire", "bloom", "mist", "scan", "grain", "palette")),
    "sound": ("Sounds", ("sound",)),
    "backdrop": ("Backdrop picture", ("backdrop", "backdrop_strength")),
}


def combine(context, first: str, second: str, parts) -> dict:
    """Two of the person's themes mixed: the first theme with the named parts (PARTS) taken from the second. Returns
    {name, base, choices, from_second, problem}: problem is the sentence build_theme would refuse it with ("" when it
    can be kept), so the Studio and voice say why before anything is saved. ValueError for a theme that isn't theirs
    or no parts."""
    themes = all_themes(context)
    if first not in themes or second not in themes:
        raise ValueError("Pick two of your themes to mix.")
    taking = [p for p in (parts or []) if p in PARTS]
    if not taking:
        raise ValueError("Pick which parts come from " + themes[second]["name"] + ".")
    a, b = choices_of(themes[first]), choices_of(themes[second])
    choices = dict(a)
    for part in taking:
        for key in PARTS[part][1]:
            choices[key] = b.get(key, a.get(key))
    problem = ""
    try:
        build_theme(choices, themes[first], "mix_check", "Mix")
    except ValueError as why:
        problem = str(why)
    name = f"{themes[first]['name']} \u00d7 {themes[second]['name']}"[:40]
    return {"name": name, "base": first, "choices": choices, "from_second": taking, "problem": problem}


def parts_from(words: str) -> list[str]:
    """Pure logic. The parts someone named ("its colours and the room", "the sounds"), in PARTS' order."""
    said = (words or "").lower()
    keys = {"colours": ("colour", "color", "palette of colours", "accent"), "shape": ("shape", "font", "corner", "type", "material", "panels"),
            "room": ("room", "light", "glow", "mist", "fire"), "sound": ("sound", "chime"),
            "backdrop": ("backdrop", "background picture", "painting", "wallpaper")}
    return [p for p in PARTS if any(k in said for k in keys[p])]


def glasses_accent(context) -> dict:
    """The person's theme accent for the glasses (DEC-0136 devices): the display shows light and black is see-through,
    so only the accent travels, lifted until it's bright enough to read on the lens. {accent, rgb, soft, deep}."""
    accent = choices_of(for_shell(context)).get("accent") or STARK_CHOICES["accent"]
    if not _HEX.match(str(accent)):
        accent = STARK_CHOICES["accent"]
    for _ in range(10):
        if contrast(accent, "#000000") >= 9:
            break
        accent = mix(accent, "#ffffff", 0.15)
    return {"accent": accent, "rgb": triplet(accent), "soft": mix(accent, "#ffffff", 0.6),
            "deep": mix(accent, "#000000", 0.45)}


def own_id(name: str, taken: set) -> str:
    """Pure logic. A new id for a theme of one's own: "my_" and its name, made unique."""
    slug = re.sub(r"[^a-z0-9]+", "_", (name or "theme").lower()).strip("_")
    slug = re.sub(r"^my_", "", slug)[:20] or "theme"  # "My Stark" is my_stark, not my_my_stark
    theme_id, n = f"my_{slug}", 2
    while theme_id in taken or theme_id in THEMES:
        theme_id, n = f"my_{slug}_{n}", n + 1
    return theme_id


_WORDS = (
    ("y2k", re.compile(r"\b(y2k|y 2 k|myspace|2000s|two thousands|rave|chrome|liquid)\b", re.I)),
    ("cyberpunk", re.compile(r"\b(cyber ?punk|neon city|blade runner)\b", re.I)),
    ("glass", re.compile(r"\b(glass|frosted|minimal|minimalist|calm|clean)\b", re.I)),
    ("stark", re.compile(r"\b(stark|jarvis|holographic|iron ?man|original|cyan)\b", re.I)),
    ("valley", re.compile(r"\b(valley|mountains?|misty)\b", re.I)),
    ("aquatic", re.compile(r"\b(aquatic|ocean|underwater)\b", re.I)),
    ("nebula", re.compile(r"\b(nebula|cosmic|galaxy)\b", re.I)),
    ("evergreen", re.compile(r"\b(evergreen|forest)\b", re.I)),
    ("aurelia", re.compile(r"\b(aurelia|champagne|luxur\w*)\b", re.I)),
    ("glacial", re.compile(r"\b(glacial|ice|icy|crystal\w*)\b", re.I)),
    ("eclipse", re.compile(r"\b(eclipse|crimson|cinematic)\b", re.I)),
    ("steel", re.compile(r"\b(steel|gunmetal|brushed metal|metal)\b", re.I)),
    ("homestead", re.compile(r"\b(homestead|parchment|walnut)\b", re.I)),
    (PAGES, re.compile(r"\b(each|every) (page|app|area)'?s?'? (own )?looks?\b|\bpage looks?\b|\bper[- ]page\b|"
                       r"\b(each|every) (page|app|area) (its|their) own\b|\bdefault\b", re.I)),
)


def wants_theme(words: str) -> Optional[str]:
    """Pure logic. The theme someone asked for from their words, else None (the first match in the order above, so
    "the cyberpunk one, not the Y2K one" is ambiguous: two named means None)."""
    found = [theme_id for theme_id, pattern in _WORDS if pattern.search(words or "")]
    return found[0] if len(found) == 1 else None
