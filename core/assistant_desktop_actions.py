"""
core.assistant_desktop_actions
================================

MIA OS's own desktop by voice (FW-11, DEC-0125: every feature by voice and on a screen): "open the display settings"
opens KDE's System Settings at that page (REQ-DSK-023), and "open Krita" opens one of the computer's Linux apps
(REQ-DSK-007), both through core/linux_apps.py. Neither changes a record; both happen on the computer itself.
"Full screen" switches to full-screen MIA over the desktop and back (DEC-0304 D7, `full_screen_mia`, through her
desktop companion, like Meta+M).
"Remove the 7b model" and "fetch it again" put up a card for one of her models (core/model_store.py, REQ-HW-014).
"""

from __future__ import annotations

from core.assistant_actions import AssistantAction


def _open_setting(context, arguments: dict) -> str:
    """Tool open_system_setting: the matching page of the computer's own System Settings."""
    from core.linux_apps import SYSTEM_SETTINGS, open_setting, setting_for

    key = setting_for(str(arguments.get("setting", "")))
    if key is None:
        return "I can open these in the computer's settings: " + ", ".join(v[0] for v in SYSTEM_SETTINGS.values()) + "."
    try:
        return f"Opened {open_setting(key)} in the computer's settings."
    except (ValueError, RuntimeError) as problem:
        return str(problem)


def _open_app(context, arguments: dict) -> str:
    """Tool open_linux_app: one of the computer's Linux apps, by its name."""
    from core.linux_apps import entries, launch

    wanted = str(arguments.get("name", "")).strip().lower()
    apps = entries()
    if not apps:
        return "There are no Linux apps here: that's on MIA OS."
    found = next((a for a in apps if a["name"].lower() == wanted), None) or next(
        (a for a in apps if wanted and wanted in a["name"].lower()), None)
    if found is None:
        return f"I don't see {arguments.get('name', 'that')} among the computer's apps."
    try:
        return f"Opened {launch(found['id'])}."
    except (ValueError, RuntimeError) as problem:
        return str(problem)


def _model_card(kind: str):
    """A tool that puts up a card for removing or fetching one of her models (REQ-HW-014): a tool call is MIA's own
    and never stands for his yes."""
    def handler(context, arguments: dict) -> str:
        """The card, or why not."""
        from core.actions import ActionError

        actions = getattr(context, "actions", None)
        if actions is None:
            return "I can't put that to you from here: it's on Settings, MIA's Models."
        try:
            card = actions.propose(context, kind, {"name": str(arguments.get("name", "")).strip()})
        except ActionError as problem:
            return str(problem)
        return f"{card.summary}. It's waiting for your yes: press Approve, or say \"approve it\"."
    return handler


def _update_card(context, arguments: dict) -> str:
    """A card to restart into the waiting update (Q-114), or why there's nothing to restart for."""
    from core.actions import ActionError
    from core.update_notice import waiting

    if waiting() is None:
        return "There's no MIA OS update waiting for a restart."
    actions = getattr(context, "actions", None)
    if actions is None:
        return "I can't put that to you from here: it's in Settings, This Computer's Settings."
    try:
        card = actions.propose(context, "system.apply_update", {})
    except ActionError as problem:
        return str(problem)
    return f"{card.summary}. It's waiting for your yes: press Approve, or say \"approve it\"."


def _full_screen(context, arguments: dict) -> str:
    """Tool full_screen_mia: full-screen MIA over the desktop, or back to the desktop (D7, the same toggle as Meta+M),
    through her desktop companion (gui/desktop_companion.py's FullScreen); only on MIA OS's desktop."""
    import subprocess

    from core import desktop_session

    if desktop_session.path_from_env() is None:
        return "Full-screen MIA is on MIA OS's desktop; here I'm already in my own window."
    try:
        done = subprocess.run(["gdbus", "call", "--session", "--timeout", "5", "--dest", "org.mia.Desktop",
                               "--object-path", "/", "--method", "org.mia.Desktop.FullScreen"],
                              capture_output=True, check=False, timeout=8, creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
    except (OSError, subprocess.TimeoutExpired):
        return "I couldn't reach the desktop just now. Meta+M does the same."
    if done.returncode != 0:
        return "I couldn't reach the desktop just now. Meta+M does the same."
    return "Done. Say it again, or press Meta+M, to switch back."


def register_desktop_actions(registry) -> None:
    """Registers open_system_setting, open_linux_app, full_screen_mia (D7), restart_to_update (Q-114),
    remove_ai_model and fetch_ai_model."""
    registry.register(AssistantAction(
        name="open_system_setting", domain="apps",
        description="Open a page of the computer's own System Settings: display, network, sound, bluetooth, users, "
                    "power, time, keyboard, mouse, printers, accessibility, language, updates.",
        parameters={"type": "object", "properties": {"setting": {"type": "string",
                    "description": "Which setting, in the person's words (e.g. 'display', 'wifi')."}},
                    "required": ["setting"]},
        handler=_open_setting,
        trigger_phrases=("display settings", "network settings", "sound settings", "system settings", "bluetooth",
                         "wifi settings", "printer settings", "keyboard settings"),
    ))
    registry.register(AssistantAction(
        name="open_linux_app", domain="apps",
        description="Open one of the computer's installed Linux apps (not MIA's own apps) by its name.",
        parameters={"type": "object", "properties": {"name": {"type": "string", "description": "The app's name."}},
                    "required": ["name"]},
        handler=_open_app,
        trigger_phrases=("open the app", "launch", "start the program"),
    ))
    registry.register(AssistantAction(
        name="full_screen_mia", domain="apps",
        description="On MIA OS's desktop: switch to full-screen MIA, or back to the desktop (the same as Meta+M).",
        parameters={"type": "object", "properties": {}},
        handler=_full_screen,
        trigger_phrases=("full screen", "fullscreen", "back to the desktop", "show the desktop"),
    ))
    registry.register(AssistantAction(
        name="restart_to_update", domain="apps",
        description="Put up a card to restart the computer into the MIA OS update that's waiting (his password is asked "
                    "by the system's own dialog; MIA never restarts by herself).",
        parameters={"type": "object", "properties": {}},
        handler=_update_card, trigger_phrases=("restart to update", "install the update", "apply the update"),
    ))
    for name, kind, said, phrases in (
            ("remove_ai_model", "model.remove", "Put up a card to remove one of MIA's own AI models from this computer "
             "(not the one she answers with); it can be fetched again.", ("remove the model", "delete the model")),
            ("fetch_ai_model", "model.fetch", "Put up a card to download one of MIA's AI models again (one she uses or "
             "one removed here).", ("fetch the model", "download the model", "get the model back"))):
        registry.register(AssistantAction(
            name=name, domain="apps", description=said,
            parameters={"type": "object", "properties": {"name": {"type": "string",
                        "description": "The model's name, e.g. qwen2.5:7b."}}, "required": ["name"]},
            handler=_model_card(kind), trigger_phrases=phrases,
        ))
