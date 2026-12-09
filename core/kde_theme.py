"""
core.kde_theme
================

MIA OS's desktop in the Aquatic look (DEC-0304, docs/mia_os/MIA_OS_DESKTOP_BUILD_PLAN.md D1): KDE Plasma's own theme
files generated from `core/themes.py`'s Aquatic tokens, so the desktop and her web screens are one look and a change
to Aquatic is one change. Never hand-copied: `python -m core.kde_theme` writes them into `os/plasma/`, the image
copies them into place (`os/Containerfile`), and `tests/test_kde_theme.py` fails when the committed files differ from
what this makes.

What it makes (`files()`, path -> text, pure):
- `color-schemes/MIAAquatic.colors`: the colour scheme every KDE and Qt app follows (windows, views, buttons,
  selection, tooltips, title bars). Each colour comes from a token; meaning colours (problems, warnings, all fine)
  are `core/themes.MEANING_BASE`'s, never the theme's (DEC-0014). Text is checked at 4.5:1 on its background.
- `desktoptheme/mia-aquatic/`: the Plasma theme: the taskbar, popups, tooltips and desktop widgets as graphite glass
  (Aquatic's floating tier for what he reads, the primary tier for the taskbar), a thin light edge and her corner
  radius, nine-part frames as Plasma reads them. The translucent set is what KWin blurs behind (D0: its blur is
  built in); the opaque set is for when compositing is off.
- `wallpapers/MIAAquatic/`: the mockup's dim room: the theme's backdrop gradients and a faint grid, as SVG.
- `look-and-feel/org.mia.aquatic/`: the global theme bundling them, and the default layout for a new account: one
  taskbar along the bottom (start menu, her orb, pinned Files and Terminal, icons-only task manager, the tray and the
  clock). Her apps' entries and the desktop icons are core/desktop_entries.py's (D4).
- `plasmoids/org.mia.orb/`: her orb on the taskbar (D2): breathing, in what she's really doing (her companion's
  `Presence`); a click opens or closes Talk.
- `plasmoids/org.mia.today/` and `plasmoids/org.mia.status/` (D8): the "Today" card on the desktop (her greeting,
  the weather, what needs him, what's next) and her status line beside the orb ("2 need you", which opens Talk on
  them, and the greenhouse in one line; hidden when there's neither), both from core/desktop_today.py through
  os/files/mia-today every few minutes.
- `look-and-feel/.../splash/Splash.qml`: the start-up splash, her orb breathing on the dim room.
- `icons/hicolor/scalable/apps/mia-<name>.svg`: her apps' icons for the start menu and the taskbar (D4): each line
  icon from web/icons.js (`web_icons`) in the accent on a glass tile.
- `xdg/kdeglobals`, `xdg/plasmarc`, `xdg/kwinrc`, `xdg/ksplashrc`: the system defaults that make it the look for
  every new account (he can still change any of it in System Settings); kdeglobals also names her sound theme,
  "mia", which core/kde_sounds.py writes when the image is built (D8).

Fonts: Inter for text, JetBrains Mono for the small labels (Fedora's own packages, D0), standing in for Aquatic's
Segoe UI Variable, which isn't on Linux.
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path
from typing import Optional

from core import themes

THEME_ID = "aquatic"
SCHEME = "MIAAquatic"
DESKTOP_THEME = "mia-aquatic"
LOOK = "org.mia.aquatic"
WALLPAPER = "MIAAquatic"
FONT = "Inter,10,-1,5,400,0,0,0,0,0,0,0,0,0,0,1"
FIXED_FONT = "JetBrains Mono,10,-1,5,400,0,0,0,0,0,0,0,0,0,0,1"
OUT = Path(__file__).resolve().parent.parent / "os" / "plasma"
# The taskbar, left to right: Plasma's own pieces (D0 checked each is installed) and her orb (D2) after the start menu
PANEL_WIDGETS = ("org.kde.plasma.kickoff", "org.mia.orb", "org.mia.status", "org.kde.plasma.icontasks",
                 "org.kde.plasma.marginsseparator", "org.kde.plasma.systemtray", "org.kde.plasma.digitalclock",
                 "org.kde.plasma.showdesktop")
PINNED = ("applications:org.kde.dolphin.desktop", "applications:org.kde.konsole.desktop")


def tokens(theme_id: str = THEME_ID) -> dict:
    """The theme's tokens (Aquatic by default), cleaned as every theme is (core/themes.clean_theme)."""
    data = themes.clean_theme(themes.as_data(themes.THEMES[theme_id]))
    return dict(data.get("tokens") or {})


def _rgb_of(value: str) -> tuple:
    """A token's colour as (r, g, b): from "#35d4ff" or "53, 212, 255"."""
    value = str(value).strip()
    if value.startswith("#"):
        return themes._rgb(value)
    return tuple(int(float(p)) for p in value.split(",")[:3])


def _hex_of(value: str) -> str:
    """A token's colour as #rrggbb."""
    return themes._hex(_rgb_of(value))


def _kde(colour: str) -> str:
    """A colour as KDE's colour files write it: "r,g,b"."""
    return ",".join(str(c) for c in _rgb_of(colour))


def _alpha(t: dict, key: str, fallback: float) -> float:
    """A glass tier's number (alpha, border, light), clamped into core/themes.TIER_RANGES."""
    value = themes.clamp_tier(key, t.get(key, str(fallback)))
    try:
        return float(value)
    except ValueError:
        return fallback


def palette(theme_id: str = THEME_ID) -> dict:
    """The few colours every generated file uses, each from a token: window and view backgrounds (the panel tiers
    laid over the room), text, its dim and faint shades, the accent and its deep shade, the line colour, and the
    meaning colours (fixed, never the theme's)."""
    t = tokens(theme_id)
    bg = _hex_of(t["--bg"])
    panel, panel2, panel3 = (_hex_of(t[k]) for k in ("--rgb-panel", "--rgb-panel-2", "--rgb-panel-3"))
    floating = _alpha(t, "--surface-floating-alpha", 0.92)
    return {
        "room": bg,
        "window": themes.mix(bg, panel, floating),  # a window reads as floating glass, laid flat
        "view": themes.mix(bg, panel, 0.75),
        "alternate": themes.mix(bg, panel2, 0.75),
        "button": themes.mix(bg, panel3, floating),
        "header": themes.mix(bg, panel2, floating),
        "panel": panel, "panel2": panel2, "panel3": panel3,
        "solid": _hex_of(t.get("--surface-solid", panel)),
        "text": _hex_of(t["--text"]), "dim": _hex_of(t["--text-dim"]), "faint": _hex_of(t["--text-faint"]),
        "accent": _hex_of(t["--accent"]), "accent_soft": _hex_of(t.get("--accent-soft", t["--accent"])),
        "accent_deep": _hex_of(t.get("--accent-deep", t["--accent"])),
        "accent2": _hex_of(t.get("--accent-2", t["--accent"])), "accent3": _hex_of(t.get("--accent-3", t["--accent"])),
        "line": _hex_of(t["--rgb-line"]),
        "bad": themes.MEANING_BASE["--bad"], "soon": themes.MEANING_BASE["--attention"],
        "ok": themes.MEANING_BASE["--ok"],
        "primary_alpha": _alpha(t, "--surface-primary-alpha", 0.62),
        "floating_alpha": floating,
        "border": _alpha(t, "--surface-floating-border", 0.18),
        "light": _alpha(t, "--surface-floating-light", 0.14),
        "radius": int(float(str(t.get("--radius", "16px")).removesuffix("px"))),
        "radius_sm": int(float(str(t.get("--radius-sm", "10px")).removesuffix("px"))),
    }


def contrast_problems(p: dict) -> list[str]:
    """Pure logic. Every text-on-background pair the scheme uses under 4.5:1 (the web's rule, tests/test_appearance.py),
    as "text on window: 3.2"; empty when all read."""
    pairs = {"text on window": ("text", "window"), "text on view": ("text", "view"), "dim on window": ("dim", "window"),
             "text on button": ("text", "button"), "text on header": ("text", "header"),
             "selected text on accent": ("room", "accent"), "faint on window": ("faint", "window"),
             "accent on window": ("accent", "window")}
    out = []
    for name, (fg, bg) in pairs.items():
        ratio = themes.contrast(p[fg], p[bg])
        if ratio < 4.5:
            out.append(f"{name}: {ratio:.1f}")
    return out


def _group(name: str, background: str, alternate: str, p: dict, text: str = "") -> str:
    """One [Colors:...] group of a KDE colour scheme."""
    text = text or p["text"]
    rows = {
        "BackgroundNormal": background, "BackgroundAlternate": alternate,
        "DecorationFocus": p["accent"], "DecorationHover": p["accent_soft"],
        "ForegroundNormal": text, "ForegroundInactive": p["dim"], "ForegroundActive": p["accent"],
        "ForegroundLink": p["accent"], "ForegroundVisited": p["accent3"],
        "ForegroundNegative": p["bad"], "ForegroundNeutral": p["soon"], "ForegroundPositive": p["ok"],
    }
    return f"[Colors:{name}]\n" + "".join(f"{k}={_kde(v)}\n" for k, v in rows.items())


def color_scheme(p: dict) -> str:
    """The KDE colour scheme file: every group from the palette, selection in the accent with dark text on it."""
    selection = _group("Selection", p["accent"], p["accent_deep"], p, text=p["room"])
    return ("[ColorEffects:Disabled]\nColor=" + _kde(p["room"]) + "\nColorAmount=0.55\nColorEffect=3\n"
            "ContrastAmount=0.65\nContrastEffect=1\nIntensityAmount=0.1\nIntensityEffect=2\n\n"
            "[ColorEffects:Inactive]\nChangeSelectionColor=true\nEnable=false\n\n"
            + _group("Button", p["button"], p["header"], p) + "\n"
            + _group("Complementary", p["room"], p["window"], p) + "\n"
            + _group("Header", p["header"], p["window"], p) + "\n"
            + _group("Header][Inactive", p["window"], p["window"], p) + "\n"
            + selection + "\n"
            + _group("Tooltip", p["header"], p["window"], p) + "\n"
            + _group("View", p["view"], p["alternate"], p) + "\n"
            + _group("Window", p["window"], p["header"], p) + "\n"
            + "[General]\nColorScheme=" + SCHEME + "\nName=MIA Aquatic\nshadeSortColumn=true\n\n"
            "[KDE]\ncontrast=4\n\n"
            "[WM]\nactiveBackground=" + _kde(p["header"]) + "\nactiveBlend=" + _kde(p["accent"])
            + "\nactiveForeground=" + _kde(p["text"]) + "\ninactiveBackground=" + _kde(p["window"])
            + "\ninactiveBlend=" + _kde(p["dim"]) + "\ninactiveForeground=" + _kde(p["dim"]) + "\n")


def _rgba(colour: str, alpha: float) -> str:
    """An SVG fill: rgb() with its opacity as a separate attribute value, for Plasma's SVG renderer."""
    r, g, b = _rgb_of(colour)
    return f'fill="rgb({r},{g},{b})" fill-opacity="{alpha:.3f}"'


def frame_svg(fill: str, alpha: float, edge: str, edge_alpha: float, radius: int, prefix: str = "") -> str:
    """A nine-part frame as Plasma reads it (topleft, top, topright, left, center, right, bottomleft, bottom,
    bottomright, each a group with that id, `prefix` before each id for a panel's edge variants), with matching
    `mask-` parts beside them so KWin blurs only inside its rounded shape: the glass. Pure."""
    r = max(2, radius)
    c = 3 * r  # the drawing is a 3r square; Plasma stretches the edges and the centre
    edge_fill = _rgba(edge, edge_alpha)

    def parts(id_prefix: str, body: str, edged: bool, dx: int = 0) -> str:
        """The nine parts, filled with `body`, with the light edge when `edged`, drawn `dx` to the right (the mask
        parts sit beside the visible ones, never on them)."""
        line = (lambda x, y, w, h: f'<rect x="{x}" y="{y}" width="{w}" height="{h}" {edge_fill}/>') if edged else \
            (lambda *a: "")
        corner = {
            "topleft": f'<path d="M0,{r} A{r},{r} 0 0 1 {r},0 L{r},{r} Z" {body}/>'
                       + (f'<path d="M0.5,{r} A{r - .5},{r - .5} 0 0 1 {r},0.5" fill="none" stroke="rgb{_rgb_of(edge)}" '
                          f'stroke-opacity="{edge_alpha:.3f}"/>' if edged else ""),
            "topright": f'<path d="M{2 * r},0 A{r},{r} 0 0 1 {c},{r} L{2 * r},{r} Z" {body}/>'
                        + (f'<path d="M{2 * r},0.5 A{r - .5},{r - .5} 0 0 1 {c - .5},{r}" fill="none" '
                           f'stroke="rgb{_rgb_of(edge)}" stroke-opacity="{edge_alpha:.3f}"/>' if edged else ""),
            "bottomleft": f'<path d="M0,{2 * r} L{r},{2 * r} L{r},{c} A{r},{r} 0 0 1 0,{2 * r} Z" {body}/>',
            "bottomright": f'<path d="M{2 * r},{2 * r} L{c},{2 * r} A{r},{r} 0 0 1 {2 * r},{c} Z" {body}/>',
        }
        cells = {
            "top": (f'<rect x="{r}" y="0" width="{r}" height="{r}" {body}/>' + line(r, 0, r, 1)),
            "left": (f'<rect x="0" y="{r}" width="{r}" height="{r}" {body}/>' + line(0, r, 1, r)),
            "center": f'<rect x="{r}" y="{r}" width="{r}" height="{r}" {body}/>',
            "right": f'<rect x="{2 * r}" y="{r}" width="{r}" height="{r}" {body}/>',
            "bottom": f'<rect x="{r}" y="{2 * r}" width="{r}" height="{r}" {body}/>',
        }
        cells.update(corner)
        order = ("topleft", "top", "topright", "left", "center", "right", "bottomleft", "bottom", "bottomright")
        move = f' transform="translate({dx},0)"' if dx else ""
        return "".join(f'<g id="{id_prefix}{name}"><g{move}>{cells[name]}</g></g>' for name in order)

    body = f'fill="rgb{_rgb_of(fill)}" fill-opacity="{alpha:.3f}"'
    mask = 'fill="rgb(0,0,0)" fill-opacity="1"'
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{2 * c + r}" height="{c}" viewBox="0 0 {2 * c + r} {c}">'
            + parts(prefix, body, True) + parts(f"mask-{prefix}", mask, False, dx=c + r) + "</svg>\n")


def wallpaper_svg(p: dict, width: int = 3840, height: int = 2160) -> str:
    """The mockup's dim room: the room colour, cyan light from the upper right and blue-violet from the lower left
    (the theme's backdrop), and a faint grid. Pure."""
    grid = 96
    lines = "".join(f'<line x1="{x}" y1="0" x2="{x}" y2="{height}"/>' for x in range(grid, width, grid))
    lines += "".join(f'<line x1="0" y1="{y}" x2="{width}" y2="{y}"/>' for y in range(grid, height, grid))
    top = themes.mix(p["room"], p["panel"], 0.25)
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
            f'viewBox="0 0 {width} {height}">'
            '<defs>'
            f'<linearGradient id="room" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{top}"/>'
            f'<stop offset="1" stop-color="{p["room"]}"/></linearGradient>'
            f'<radialGradient id="cyan" cx="0.82" cy="0.08" r="0.55"><stop offset="0" stop-color="{p["accent"]}" '
            f'stop-opacity="0.16"/><stop offset="1" stop-color="{p["accent"]}" stop-opacity="0"/></radialGradient>'
            f'<radialGradient id="violet" cx="0.08" cy="0.92" r="0.55"><stop offset="0" stop-color="{p["accent3"]}" '
            f'stop-opacity="0.14"/><stop offset="1" stop-color="{p["accent2"]}" stop-opacity="0"/></radialGradient>'
            '</defs>'
            f'<rect width="{width}" height="{height}" fill="url(#room)"/>'
            f'<g stroke="{p["line"]}" stroke-opacity="0.03" stroke-width="2">{lines}</g>'
            f'<rect width="{width}" height="{height}" fill="url(#cyan)"/>'
            f'<rect width="{width}" height="{height}" fill="url(#violet)"/>'
            "</svg>\n")


def layout_js() -> str:
    """The default layout for a new account (Plasma runs it once, on first sign-in): the desktop with the
    wallpaper and her Today card at the top right (D8), and one taskbar along the bottom with Plasma's own widgets in PANEL_WIDGETS order, Files and Terminal
    pinned. Windows-like (DEC-0304, Zac: "Windows-like")."""
    launchers = ",".join(PINNED)
    adds = "\n".join(f'var w{i} = panel.addWidget("{w}");' for i, w in enumerate(PANEL_WIDGETS))
    tasks = PANEL_WIDGETS.index("org.kde.plasma.icontasks")
    return f"""// os/plasma/look-and-feel/{LOOK}/contents/layouts/org.kde.plasma.desktop-layout.js
// Generated by core/kde_theme.py (never edit by hand): MIA OS's default desktop for a new account (DEC-0304, D1).
var desktopsArray = desktopsForActivity(currentActivity());
for (var j = 0; j < desktopsArray.length; j++) {{
    desktopsArray[j].wallpaperPlugin = "org.kde.image";
    desktopsArray[j].currentConfigGroup = ["Wallpaper", "org.kde.image", "General"];
    desktopsArray[j].writeConfig("Image", "file:///usr/share/wallpapers/{WALLPAPER}/contents/images/3840x2160.svg");
}}
if (desktopsArray.length > 0) {{
    var screen = screenGeometry(desktopsArray[0].screen);
    desktopsArray[0].addWidget("{TODAY}", screen.width - 460, 48, 420, 280);
}}
var panel = new Panel;
panel.location = "bottom";
panel.height = 2 * Math.floor(gridUnit * 2.5 / 2);
panel.floating = true;
panel.alignment = "center";
{adds}
w{tasks}.currentConfigGroup = ["General"];
w{tasks}.writeConfig("launchers", "{launchers}");
w{tasks}.writeConfig("showOnlyCurrentDesktop", "false");
"""


def splash_qml(p: dict) -> str:
    """The start-up splash (KSplash runs it from the global theme while Plasma starts): the dim room, her orb (a
    cyan ring breathing slowly) and "MIA", a thin line that fills as Plasma's start-up stages pass (`stage` 1 to 6,
    which Plasma sets). Pure."""
    return f"""// os/plasma/look-and-feel/{LOOK}/contents/splash/Splash.qml
// Generated by core/kde_theme.py (never edit by hand): MIA OS's start-up splash (DEC-0304, D1).
import QtQuick

Rectangle {{
    id: root
    color: "{p["room"]}"
    property int stage

    Rectangle {{
        id: orb
        anchors.centerIn: parent
        anchors.verticalCenterOffset: -root.height * 0.04
        width: Math.round(root.height * 0.12); height: width; radius: width / 2
        color: "transparent"
        border.color: "{p["accent"]}"; border.width: Math.max(2, Math.round(width * 0.04))
        Rectangle {{
            anchors.centerIn: parent
            width: parent.width * 0.62; height: width; radius: width / 2
            color: "{p["accent"]}"; opacity: 0.18
        }}
        SequentialAnimation on opacity {{
            loops: Animation.Infinite
            NumberAnimation {{ from: 1.0; to: 0.55; duration: 1400; easing.type: Easing.InOutSine }}
            NumberAnimation {{ from: 0.55; to: 1.0; duration: 1400; easing.type: Easing.InOutSine }}
        }}
    }}
    Text {{
        anchors.top: orb.bottom; anchors.topMargin: orb.height * 0.35
        anchors.horizontalCenter: parent.horizontalCenter
        text: "MIA"; color: "{p["text"]}"
        font.family: "Inter"; font.pixelSize: Math.round(root.height * 0.03); font.letterSpacing: 6
    }}
    Rectangle {{
        anchors.bottom: parent.bottom; anchors.bottomMargin: root.height * 0.12
        anchors.horizontalCenter: parent.horizontalCenter
        width: root.width * 0.16; height: 2; radius: 1
        color: "{p["line"]}"; opacity: 0.15
    }}
    Rectangle {{
        anchors.bottom: parent.bottom; anchors.bottomMargin: root.height * 0.12
        x: (root.width - root.width * 0.16) / 2
        width: root.width * 0.16 * Math.min(1, root.stage / 6); height: 2; radius: 1
        color: "{p["accent"]}"
        Behavior on width {{ NumberAnimation {{ duration: 300 }} }}
    }}
}}
"""


ICONS_JS = Path(__file__).resolve().parent.parent / "web" / "icons.js"


def web_icons(text: Optional[str] = None) -> dict[str, str]:
    """Her line icons from web/icons.js (`P`: name -> SVG markup on a 24 grid), the one set the web frame uses, so the
    desktop's app icons are the same drawings. Pure given the file's text."""
    text = ICONS_JS.read_text(encoding="utf-8") if text is None else text
    return dict(re.findall(r"^    ([a-z_0-9]+): '([^']*)',?$", text, re.M))


def icon_svg(markup: str, p: dict) -> str:
    """An app icon for the desktop: her line icon in the accent on a glass tile (the panel colour with a thin light
    edge and her corner radius, scaled to a 48 grid). Pure."""
    r, g, b = _rgb_of(p["panel"])
    lr, lg, lb = _rgb_of(p["line"])
    return ('<svg xmlns="http://www.w3.org/2000/svg" width="48" height="48" viewBox="0 0 48 48">'
            f'<rect x="1" y="1" width="46" height="46" rx="11" fill="rgb({r},{g},{b})" fill-opacity="0.96" '
            f'stroke="rgb({lr},{lg},{lb})" stroke-opacity="{max(p["border"], 0.2):.2f}"/>'
            f'<g transform="translate(9 9) scale(1.25)" fill="none" stroke="{p["accent"]}" stroke-width="1.6" '
            f'stroke-linecap="round" stroke-linejoin="round">{markup}</g></svg>\n')


ORB = "org.mia.orb"
FULLSCREEN_COMMAND = "/usr/lib/mia/os/files/mia-fullscreen"  # D7's toggle, also Meta+M


PRESENCE_COMMAND = ("gdbus call --session --timeout 2 --dest org.mia.Desktop --object-path / "
                    "--method org.mia.Desktop.Presence")
PRESENCE_EVERY_MS = 1000  # the orb asks her companion what she's doing each second
BUSY_STATES = ("thinking", "working", "council")  # her orb breathes faster while she works


def orb_qml(p: dict) -> str:
    """Her orb on the taskbar (D2): a ring in the accent breathing slowly beside the start button, showing what she's
    really doing (core/orb_state.py, through her companion's `Presence`, asked each second): faster while she's
    thinking, working or asking the council, amber when something needs him or went wrong, green a moment on success,
    grey and still when her runtime isn't running; its tooltip says it in words ("Thinking · Reading your library").
    A click opens or closes Talk, and its right-click menu has "Full-screen MIA" (D7, the same toggle as Meta+M).
    Both run `gdbus` through Plasma's command data source (D0's fallback, sure to work on any Plasma 6, rather than
    QML D-Bus, unproven headless; it can't hear a signal, so the orb asks). Pure."""
    busy = ", ".join(f'"{state}"' for state in BUSY_STATES)
    return f"""// os/plasma/plasmoids/{ORB}/contents/ui/main.qml
// Generated by core/kde_theme.py (never edit by hand): her orb on MIA OS's taskbar (DEC-0304, D2).
import QtQuick
import QtQuick.Layouts
import org.kde.plasma.plasmoid
import org.kde.plasma.core as PlasmaCore
import org.kde.plasma.plasma5support as P5Support

PlasmoidItem {{
    id: root
    property string state_: "off"
    property string words: "MIA isn't running"
    readonly property bool busy: [{busy}].indexOf(state_) >= 0
    readonly property color tint: (state_ === "needs-you" || state_ === "warning") ? "{p["soon"]}"
                                  : state_ === "success" ? "{p["ok"]}" : state_ === "off" ? "{p["faint"]}"
                                  : "{p["accent"]}"
    preferredRepresentation: fullRepresentation
    toolTipMainText: "MIA"
    toolTipSubText: words + " · click to talk"
    Plasmoid.contextualActions: [
        PlasmaCore.Action {{
            text: "Full-screen MIA"
            icon.name: "view-fullscreen"
            onTriggered: run.call("{FULLSCREEN_COMMAND}")
        }}
    ]

    P5Support.DataSource {{
        id: run
        engine: "executable"
        connectedSources: []
        onNewData: (source, data) => disconnectSource(source)
        function call(command) {{ connectSource(command) }}
    }}
    // What she's doing: her companion's Presence ("state|words", gdbus prints it as ('state|words',)).
    P5Support.DataSource {{
        engine: "executable"
        connectedSources: ["{PRESENCE_COMMAND}"]
        interval: {PRESENCE_EVERY_MS}
        onNewData: (source, data) => {{
            const found = /^\\((['"])(.*)\\1,\\)\\s*$/.exec((data["stdout"] || "").trim())
            const said = found ? found[2] : "off|MIA isn't running"
            const cut = said.indexOf("|")
            root.state_ = cut > 0 ? said.slice(0, cut) : "off"
            root.words = cut > 0 ? said.slice(cut + 1) : "MIA isn't running"
        }}
    }}

    fullRepresentation: Item {{
        Layout.preferredWidth: Layout.preferredHeight
        Layout.preferredHeight: parent ? parent.height : 32
        Layout.minimumWidth: 24

        Rectangle {{
            id: ring
            anchors.centerIn: parent
            width: Math.round(Math.min(parent.width, parent.height) * 0.72); height: width; radius: width / 2
            color: "transparent"
            border.color: root.tint; border.width: Math.max(2, Math.round(width * 0.09))
            Behavior on border.color {{ ColorAnimation {{ duration: 300 }} }}
            Rectangle {{
                anchors.centerIn: parent
                width: parent.width * 0.5; height: width; radius: width / 2
                color: root.tint; opacity: hover.containsMouse ? 0.55 : 0.3
                Behavior on color {{ ColorAnimation {{ duration: 300 }} }}
            }}
            SequentialAnimation on opacity {{
                loops: Animation.Infinite
                running: root.state_ !== "off"
                NumberAnimation {{ from: 1.0; to: 0.6; duration: root.busy ? 500 : 1800; easing.type: Easing.InOutSine }}
                NumberAnimation {{ from: 0.6; to: 1.0; duration: root.busy ? 500 : 1800; easing.type: Easing.InOutSine }}
            }}
        }}
        MouseArea {{
            id: hover
            anchors.fill: parent
            hoverEnabled: true
            onClicked: run.call("gdbus call --session --dest org.mia.Desktop --object-path / "
                                + "--method org.mia.Desktop.ToggleTalk")
        }}
    }}
}}
"""


TODAY = "org.mia.today"
STATUS = "org.mia.status"
TODAY_EVERY_MS = 5 * 60 * 1000  # the card is re-read every five minutes, and at once when clicked
# ...but every 15 s until she first answers: Plasma draws it before her runtime is up at login, and the card said she
# wasn't running for five minutes (the MIA OS VM test's shot, run 48287529949).
TODAY_WAITING_MS = 15 * 1000
TODAY_COMMAND = "/usr/lib/mia/os/files/mia-today"


def today_qml(p: dict) -> str:
    """The "Today" card on the desktop (D8): her greeting and the date, the weather, how many things need him and the
    first few, and what's next, from core/desktop_today.py (os/files/mia-today prints it as JSON). The card's glass is
    the desktop theme's widget background. A click opens her Home through her companion. Re-read every five minutes,
    and every 15 s until she first answers (at login Plasma draws it before her runtime is up). Pure."""
    return f"""// os/plasma/plasmoids/{TODAY}/contents/ui/main.qml
// Generated by core/kde_theme.py (never edit by hand): her Today card on MIA OS's desktop (DEC-0304, D8).
import QtQuick
import QtQuick.Layouts
import org.kde.plasma.plasmoid
import org.kde.plasma.plasma5support as P5Support

PlasmoidItem {{
    id: root
    property var card: ({{}})
    preferredRepresentation: fullRepresentation
    toolTipMainText: "Today"
    toolTipSubText: "From MIA. Click to open Home."

    P5Support.DataSource {{
        id: feed
        engine: "executable"
        connectedSources: ["{TODAY_COMMAND}"]
        interval: root.card.greeting ? {TODAY_EVERY_MS} : {TODAY_WAITING_MS}
        onNewData: (source, data) => {{
            try {{ root.card = JSON.parse(data["stdout"] || "{{}}") }} catch (e) {{ root.card = {{}} }}
        }}
    }}
    P5Support.DataSource {{
        id: run
        engine: "executable"
        connectedSources: []
        onNewData: (source, data) => disconnectSource(source)
        function call(command) {{ connectSource(command) }}
    }}

    fullRepresentation: Item {{
        Layout.preferredWidth: 420
        Layout.preferredHeight: 280
        ColumnLayout {{
            anchors.fill: parent
            anchors.margins: 18
            spacing: 6
            Text {{
                text: root.card.greeting || "MIA"
                color: "{p["text"]}"; font.family: "Inter"; font.pixelSize: 22; font.weight: Font.DemiBold
                Layout.fillWidth: true; elide: Text.ElideRight
            }}
            Text {{
                text: [root.card.date, root.card.weather].filter(Boolean).join(" · ")
                visible: text.length > 0
                color: "{p["dim"]}"; font.family: "Inter"; font.pixelSize: 13
                Layout.fillWidth: true; wrapMode: Text.WordWrap; maximumLineCount: 2
            }}
            Text {{
                text: !root.card.greeting ? "MIA isn't running yet."
                      : root.card.needs > 0 ? (root.card.needs === 1 ? "1 needs you" : root.card.needs + " need you")
                      : "Nothing needs you right now."
                color: "{p["accent"]}"; font.family: "JetBrains Mono"; font.pixelSize: 12; font.letterSpacing: 1
                Layout.topMargin: 8
            }}
            Repeater {{
                model: root.card.due || []
                Text {{
                    text: "• " + modelData
                    color: "{p["text"]}"; font.family: "Inter"; font.pixelSize: 14
                    Layout.fillWidth: true; elide: Text.ElideRight
                }}
            }}
            Text {{
                text: root.card.next ? "Next: " + root.card.next : ""
                visible: text.length > 0
                color: "{p["dim"]}"; font.family: "Inter"; font.pixelSize: 13
                Layout.fillWidth: true; elide: Text.ElideRight; Layout.topMargin: 4
            }}
            Item {{ Layout.fillHeight: true }}
        }}
        MouseArea {{
            anchors.fill: parent
            onClicked: {{
                run.call("gdbus call --session --dest org.mia.Desktop --object-path / "
                         + "--method org.mia.Desktop.OpenPage index.html")
                feed.disconnectSource("{TODAY_COMMAND}"); feed.connectSource("{TODAY_COMMAND}")
            }}
        }}
    }}
}}
"""


def status_qml(p: dict) -> str:
    """Her status line on the taskbar, beside the orb (D5 and D8): a "2 need you" chip when things need him (a click
    opens Talk asking what), then the greenhouse in one line (core/desktop_today.py's `needs` and `status`); hidden
    when there's neither; the whole line in its tooltip. Like the Today card, re-read every 15 s until she first
    answers, then every five minutes. Pure."""
    return f"""// os/plasma/plasmoids/{STATUS}/contents/ui/main.qml
// Generated by core/kde_theme.py (never edit by hand): her status line on MIA OS's taskbar (DEC-0304, D5, D8).
import QtQuick
import QtQuick.Layouts
import org.kde.plasma.plasmoid
import org.kde.plasma.core as PlasmaCore
import org.kde.plasma.plasma5support as P5Support

PlasmoidItem {{
    id: root
    property string line: ""
    property int needs: 0
    property bool answered: false
    preferredRepresentation: fullRepresentation
    toolTipMainText: "MIA"
    toolTipSubText: line
    Plasmoid.status: (line.length > 0 || needs > 0) ? PlasmaCore.Types.ActiveStatus : PlasmaCore.Types.HiddenStatus

    P5Support.DataSource {{
        engine: "executable"
        connectedSources: ["{TODAY_COMMAND}"]
        interval: root.answered ? {TODAY_EVERY_MS} : {TODAY_WAITING_MS}
        onNewData: (source, data) => {{
            try {{
                const card = JSON.parse(data["stdout"] || "{{}}")
                root.line = card.status || ""; root.needs = card.needs || 0; root.answered = !!card.greeting
            }} catch (e) {{ root.line = ""; root.needs = 0 }}
        }}
    }}
    P5Support.DataSource {{
        id: run
        engine: "executable"
        connectedSources: []
        onNewData: (source, data) => disconnectSource(source)
        function call(command) {{ connectSource(command) }}
    }}

    fullRepresentation: RowLayout {{
        spacing: 8
        Layout.preferredHeight: parent ? parent.height : 32
        Rectangle {{
            visible: root.needs > 0
            radius: height / 2
            color: "transparent"; border.color: "{p["accent"]}"; border.width: 1
            Layout.preferredHeight: chip.implicitHeight + 6
            Layout.preferredWidth: chip.implicitWidth + 16
            Text {{
                id: chip
                anchors.centerIn: parent
                text: root.needs + " need" + (root.needs === 1 ? "s" : "") + " you"
                color: "{p["accent"]}"; font.family: "JetBrains Mono"; font.pixelSize: 11
            }}
            MouseArea {{
                anchors.fill: parent
                onClicked: run.call("gdbus call --session --dest org.mia.Desktop --object-path / "
                                    + "--method org.mia.Desktop.Ask 'What needs me?'")
            }}
        }}
        Text {{
            visible: root.line.length > 0
            Layout.maximumWidth: 308
            text: root.line.replace(/^Greenhouse: /, "")
            color: "{p["dim"]}"; font.family: "JetBrains Mono"; font.pixelSize: 11
            elide: Text.ElideRight
        }}
    }}
}}
"""


def files(theme_id: str = THEME_ID) -> dict[str, str]:
    """Pure logic. Every generated file, path (under os/plasma/) -> text: the scheme, the desktop theme, the
    wallpaper, the global theme with its layout and splash, her orb widget, her Today card and status line widgets
    (D8), her app icons, and the system defaults (naming her sound theme, core/kde_sounds.py)."""
    p = palette(theme_id)
    meta_desktop = {"KPlugin": {"Id": DESKTOP_THEME, "Name": "MIA Aquatic",
                                "Description": "Graphite glass with a cyan edge: MIA OS's taskbar and popups.",
                                "Authors": [{"Name": "MIA"}], "Version": "1", "Website": ""},
                    "X-Plasma-API-Minimum-Version": "6.0"}
    meta_look = {"KPackageStructure": "Plasma/LookAndFeel",
                 "KPlugin": {"Id": LOOK, "Name": "MIA Aquatic",
                             "Description": "MIA OS: a Windows-like desktop in the Aquatic look, with MIA built in.",
                             "Authors": [{"Name": "MIA"}], "Version": "1", "Website": ""},
                 "X-Plasma-APIVersion": "2"}
    meta_wall = {"KPackageStructure": "Wallpaper/Images", "KPlugin": {"Id": WALLPAPER, "Name": "MIA Aquatic", "Authors": [{"Name": "MIA"}],
                             "License": "", "Version": "1"}}
    meta_orb = {"KPackageStructure": "Plasma/Applet",
                "KPlugin": {"Id": ORB, "Name": "MIA", "Description": "Her orb: click to talk to MIA.",
                            "Icon": "mia-mia", "Authors": [{"Name": "MIA"}], "Version": "1", "Website": "",
                            "Category": "Utilities"},
                "X-Plasma-API-Minimum-Version": "6.0"}
    meta_today = {"KPackageStructure": "Plasma/Applet",
                  "KPlugin": {"Id": TODAY, "Name": "MIA: Today", "Description": "What needs you today, from MIA.",
                              "Icon": "mia-mia", "Authors": [{"Name": "MIA"}], "Version": "1", "Website": "",
                              "Category": "Utilities", "FormFactors": ["desktop"]},
                  "X-Plasma-API-Minimum-Version": "6.0"}
    meta_status = {"KPackageStructure": "Plasma/Applet",
                   "KPlugin": {"Id": STATUS, "Name": "MIA: status", "Description": "The greenhouse in one line.",
                               "Icon": "mia-mia", "Authors": [{"Name": "MIA"}], "Version": "1", "Website": "",
                               "Category": "Utilities", "FormFactors": ["panel"]},
                   "X-Plasma-API-Minimum-Version": "6.0"}
    scheme = color_scheme(p)
    dt = f"desktoptheme/{DESKTOP_THEME}"
    panel = frame_svg(p["panel"], p["primary_alpha"], p["line"], p["border"], p["radius"])
    popup = frame_svg(p["panel"], p["floating_alpha"], p["line"], p["border"], p["radius"])
    tooltip = frame_svg(p["panel3"], p["floating_alpha"], p["line"], p["border"], p["radius_sm"])
    solid = lambda colour, r: frame_svg(colour, 1.0, p["line"], p["border"], r)  # noqa: E731
    defaults = (f"[kdeglobals][General]\nColorScheme={SCHEME}\nfont={FONT}\nfixed={FIXED_FONT}\n"
                f"smallestReadableFont=Inter,8,-1,5,400,0,0,0,0,0,0,0,0,0,0,1\ntoolBarFont={FONT}\n"
                f"menuFont={FONT}\n\n[kdeglobals][KDE]\nwidgetStyle=Breeze\n\n"
                f"[kdeglobals][Icons]\nTheme=breeze-dark\n\n[plasmarc][Theme]\nname={DESKTOP_THEME}\n\n"
                f"[kwinrc][org.kde.kdecoration2]\nlibrary=org.kde.breeze\ntheme=Breeze\n\n"
                f"[kwinrc][Plugins]\nblurEnabled=true\ncontrastEnabled=true\n\n"
                f"[ksplashrc][KSplash]\nEngine=KSplashQML\nTheme={LOOK}\n\n"
                f"[Wallpaper]\nImage={WALLPAPER}\n")
    icons = {f"icons/hicolor/scalable/apps/mia-{name}.svg": icon_svg(markup, p)
             for name, markup in sorted(web_icons().items())}
    return icons | {
        f"color-schemes/{SCHEME}.colors": scheme,
        f"{dt}/metadata.json": json.dumps(meta_desktop, indent=2) + "\n",
        f"{dt}/colors": scheme,
        f"{dt}/plasmarc": "[ContrastEffect]\nenabled=true\ncontrast=0.9\nintensity=0.8\nsaturation=1.4\n\n"
                          "[AdaptiveTransparency]\nenabled=false\n",
        f"{dt}/translucent/widgets/panel-background.svg": panel,
        f"{dt}/translucent/dialogs/background.svg": popup,
        f"{dt}/translucent/widgets/tooltip.svg": tooltip,
        f"{dt}/translucent/widgets/background.svg": popup,
        f"{dt}/widgets/panel-background.svg": solid(p["solid"], p["radius"]),
        f"{dt}/dialogs/background.svg": solid(p["solid"], p["radius"]),
        f"{dt}/widgets/tooltip.svg": solid(p["solid"], p["radius_sm"]),
        f"{dt}/widgets/background.svg": solid(p["solid"], p["radius"]),
        f"plasmoids/{ORB}/metadata.json": json.dumps(meta_orb, indent=2) + "\n",
        f"plasmoids/{ORB}/contents/ui/main.qml": orb_qml(p),
        f"plasmoids/{TODAY}/metadata.json": json.dumps(meta_today, indent=2) + "\n",
        f"plasmoids/{TODAY}/contents/ui/main.qml": today_qml(p),
        f"plasmoids/{STATUS}/metadata.json": json.dumps(meta_status, indent=2) + "\n",
        f"plasmoids/{STATUS}/contents/ui/main.qml": status_qml(p),
        f"wallpapers/{WALLPAPER}/metadata.json": json.dumps(meta_wall, indent=2) + "\n",
        f"wallpapers/{WALLPAPER}/contents/images/3840x2160.svg": wallpaper_svg(p),
        f"look-and-feel/{LOOK}/metadata.json": json.dumps(meta_look, indent=2) + "\n",
        f"look-and-feel/{LOOK}/contents/defaults": defaults,
        f"look-and-feel/{LOOK}/contents/layouts/org.kde.plasma.desktop-layout.js": layout_js(),
        f"look-and-feel/{LOOK}/contents/splash/Splash.qml": splash_qml(p),
        "xdg/kdeglobals": (f"[General]\nColorScheme={SCHEME}\nfont={FONT}\nfixed={FIXED_FONT}\n\n"
                           f"[Icons]\nTheme=breeze-dark\n\n[KDE]\nLookAndFeelPackage={LOOK}\nwidgetStyle=Breeze\n\n"
                           f"[Sounds]\nTheme=mia\n"),
        "xdg/plasmarc": f"[Theme]\nname={DESKTOP_THEME}\n",
        "xdg/kwinrc": "[Plugins]\nblurEnabled=true\ncontrastEnabled=true\n",
        "xdg/ksplashrc": f"[KSplash]\nEngine=KSplashQML\nTheme={LOOK}\n",
    }


def write(out: Path = OUT) -> list[Path]:
    """Writes every generated file under `out` (os/plasma/ by default) and removes files there it no longer makes;
    returns the paths written."""
    made = files()
    written = []
    for rel, text in made.items():
        path = out / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
        written.append(path)
    if out.exists():
        for old in out.rglob("*"):
            if old.is_file() and old.relative_to(out).as_posix() not in made:
                old.unlink()
    return written


def main(argv: list[str]) -> int:
    """`python -m core.kde_theme`: regenerates os/plasma/; refuses (exit 1) when a text pair would read under 4.5:1."""
    problems = contrast_problems(palette())
    if problems:
        print("Text would be hard to read: " + "; ".join(problems))
        return 1
    print(f"Wrote {len(write())} files under {OUT}.")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
