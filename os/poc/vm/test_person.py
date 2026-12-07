"""
os/poc/vm/test_person.py
========================

A made-up person signed in on a fresh MIA OS, for the VM test's desktop checks (D9, DEC-0304). Her search runner
and the Today card ask her server as the signed-in person (core/desktop_session.py writes that person's token), so
on a machine nobody has signed in to they rightly answer nothing. This makes one synthetic profile ("Test Person",
an example.com address) and leaves it signed in, in the config MIA_HOME points at, so the checks see what he will.

Run as the desktop's user with her runtime stopped, then start the runtime again:

    MIA_HOME=~/.local/share/mia /usr/lib/mia/venv/bin/python os/poc/vm/test_person.py

Run again, it signs the same person in and makes no second one. Nothing real is written: it's for a test machine.
"""

from __future__ import annotations

import sys

NAME = "Test Person"
EMAIL = "test.person@example.com"


def sign_in(context) -> str:
    """Signs the test person in on this context's profiles, making them the first time; their profile id."""
    from core.profile_manager import ProfileManager

    profiles = ProfileManager(context)
    for profile in profiles.list_profiles():
        if getattr(profile, "name", "") == NAME:
            profiles.set_active_profile(profile.profile_id)
            return profile.profile_id
    return profiles.create_profile(NAME, make_active=True, email=EMAIL).profile_id


def main() -> int:
    """Builds a plain context on MIA_HOME's config and signs the test person in; prints their id."""
    from core.app_context import AppContext
    from core.config_manager import ConfigManager
    from core.event_bus import EventBus

    context = AppContext(config=ConfigManager(), events=EventBus())
    print(f"signed in: {sign_in(context)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
