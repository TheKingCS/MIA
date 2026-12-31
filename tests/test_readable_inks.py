"""
tests.test_readable_inks
==========================
Every built-in theme's accent stays readable at WCAG AA (benchmark C12-T03, colour contrast): text on a button filled
with the accent, and text drawn in the accent on the theme's panels, read at 4.5:1 or more once the inks
(core/themes.readable_inks) are on, whatever colour scheme is over the theme.
"""

from core import appearance, themes


def test_every_built_in_theme_and_scheme_keeps_its_accent_readable():
    for theme in themes.THEMES.values():
        data = themes.clean_theme(themes.as_data(theme))
        for scheme in appearance.SCHEMES:
            look = appearance.compose(data, scheme)
            tokens = dict(look["tokens"], **look["inks"])
            accent = tokens.get("--accent", "")
            if not themes._HEX.match(accent):
                continue
            on = tokens.get("--on-accent", themes.ON_ACCENT)
            assert themes.contrast(accent, on) >= 4.5, (theme.id, scheme, accent, on)
            if "--accent-ink" in tokens and "--rgb-panel" in tokens:
                panel = themes._hex(tuple(int(v) for v in tokens["--rgb-panel"].split(",")))
                assert themes.contrast(tokens["--accent-ink"], panel) >= 4.5, (theme.id, scheme)


def test_a_dark_accent_gets_light_text_and_a_light_one_keeps_the_dark_ink():
    assert themes.readable_inks({"--accent": "#3f6628"})["--on-accent"] in ("#ffffff",)
    assert "--on-accent" not in themes.readable_inks({"--accent": "#35d4ff"})
    assert themes.readable_inks({"--accent": "not a colour"}) == {}
