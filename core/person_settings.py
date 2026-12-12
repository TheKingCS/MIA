"""
core.person_settings
======================

Settings that belong to a person, not the device (2026-10-01, accounts):
how many messages MIA may send you a day, the weekly journal reflection,
whether she asks what kind of support you want (and what you usually
pick), your trusted contact for the safety floor, and which apps you
see first (core/focus_presets.py).

Kept on the profile record, `profiles.<id>.settings`, under the same key
names the device config used. The person is the context's own
(`context.profile_id` on a phone turn's view, core/personal_data.py) or
whoever is signed in. The device's first account keeps any value that
was set before settings were per person; everyone else starts from the
defaults, so nobody inherits someone else's trusted contact.
"""

from __future__ import annotations

from typing import Any, Optional

PERSONAL_SETTINGS = (
    "communication.daily_budget",
    "money.savings",  # what he's said he has saved (core/quit_runway.py)
    "water.rain_inches_a_year",  # his place's yearly rain (core/rain_catchment.py)
    # his own heating fuel prices (core/heat_cost.py)
    "heat.price.natural_gas", "heat.price.propane", "heat.price.heating_oil", "heat.price.electric",
    "heat.price.heat_pump", "heat.price.wood", "heat.price.pellets",
    "grants.kinds",  # Approve From Now On: his standing yeses by kind (core/kind_grants.py, DEC-0215)
    "world.on",  # World Intelligence switched on (DEC-0170)
    "procurement.cost_per_mile", "procurement.mpg", "procurement.fuel_price",  # their own trip cost (DEC-0172)
    "procurement.local_store",  # their local hardware store's name and website (DEC-0295)
    "procurement.lowes_store",  # the Lowe's store she picked from their town (DEC-0295)
    "communication.min_spacing_minutes",
    "communication.repeat_days",
    "journal.weekly_reflection",
    "journal.reflection_weekday",
    "system.last_journal_reflection_date",
    "assistant.ask_support_kind",
    "assistant.support_choices",
    "assistant.safety.trusted_contact",
    "assistant.humor_level",  # how funny MIA is with them (core/personality.py HUMOR_LEVELS)
    "apps.focus",
    "apps.featured",
    "apps.hidden",
    "setup.questions_done",
    "first_boot.progress",
    "user_sync.progress",
    "welcome.progress",
    "achievements.seen",  # the achievement cards they've seen, by id (core/achievement_cards.py)
    "character.crest",  # the painting on the Character portrait card (core/art_studio.py "crest", 2026-11-09)
    "email.send.address",
    "email.send.host",
    "email.send.port",
    "email.send.security",
    "region.country",
    "festival.on",  # the festival finder reading event listings (core/festival_finder.py)
    "festival.radius",
    "festival.towns",
    "festival.states",
    "festival.feeds",
    "region.currency",
    "budget.private",
    "display.text_size",
    "display.high_contrast",
    "display.theme",  # DEC-0136: Stark, Y2K Cyber, Cyberpunk, Glass (core/themes.py)
    "display.style",  # DEC-0135: spatial, cards, or spatial on the computer and cards on the phone (core/display_style.py)
    # The look's other choices (DEC-0184, core/appearance.py): colour scheme, spacing, sidebar, how much glass to draw
    "display.scheme", "display.density", "display.sidebar", "display.effects", "display.reduce_transparency", "display.ambient", "browser.everyday", "browser.sensitive_sites", "mia.stop_everything",
    "style.compare",  # DEC-0138: whether MIA now and then offers an answer two ways (core/answer_compare.py)
    "style.last_offer",  # DEC-0138: the day she last offered two ways
    "style.pending",  # DEC-0138: the two-ways offer waiting for a pick
    "nexus.portal_pictures",  # DEC-0140: their own paintings in the Nexus portals (core/portal_pictures.py)
    "system.last_season_note",
    "party.leaderboard",
    "sound.on",
    "sound.voice",
    "places.watch",
    "activity.on",  # DEC-0197: noting which app is in front of him
    "activity.browser_titles", "activity.skip_words",  # a browser's page titles kept (off), his own words to skip
    "vault.on",
    "vault.wifi_only",
    "vault.keep_days",
    # DEC-0038: the person's own freedom plan (core/freedom.py)
    "freedom.monthly_needs",
    "freedom.cushion_months",
    "freedom.saved",
    "freedom.monthly_saving",
    "freedom.hourly",
    "freedom.shift_hours",
    "freedom.fund_accounts",
    "freedom.build_order",
    # DEC-0165: the Universal Action Layer (core/ual.py): may selections search the web, and which actions they pick
    "ual.online",
    "ual.picks",
)


def person_id(context) -> Optional[str]:
    """Whose settings these are: the context's own person (the phone's view), else the signed-in profile; None
    with neither.
    """
    own = getattr(context, "profile_id", None)
    if isinstance(own, str) and own:
        return own
    get_active = getattr(getattr(context, "profiles", None), "get_active_profile", None)
    active = get_active() if callable(get_active) else None
    return getattr(active, "profile_id", None) if active is not None else None


def _is_first_account(context, profile_id: str) -> bool:
    """Whether a profile is the device's first account (which keeps the old device-wide settings)."""
    profiles = getattr(context, "profiles", None)
    listed = profiles.list_profiles() if profiles is not None else []
    return bool(listed) and sorted(listed, key=lambda p: p.created_at or "")[0].profile_id == profile_id


def get(context, key: str, default: Any = None) -> Any:
    """A setting for this person: a personal setting from their own record (the device's value for the first account,
    else the default); any other setting from the device's config.
    """
    config = getattr(context, "config", None)
    if config is None:
        return default
    profile_id = person_id(context)
    if key not in PERSONAL_SETTINGS or profile_id is None:
        return config.get(key, default)
    record = config.get(f"profiles.{profile_id}") or {}
    own = record.get("settings", {}) or {}
    if key in own:
        return own[key]
    return config.get(key, default) if _is_first_account(context, profile_id) else default


def put(context, key: str, value: Any) -> None:
    """Saves a setting: a personal one into this person's record, any other into the device's config."""
    config = context.config
    profile_id = person_id(context)
    if key not in PERSONAL_SETTINGS or profile_id is None or config.get(f"profiles.{profile_id}") is None:
        config.set(key, value)
    else:
        record = dict(config.get(f"profiles.{profile_id}"))
        record["settings"] = {**(record.get("settings") or {}), key: value}
        config.set(f"profiles.{profile_id}", record)
    config.save()
