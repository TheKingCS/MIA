"""
core.model_reach
==================

What MIA says when no model answered a turn, naming what didn't answer (Zac, 2026-12-16: on the phone, "Hey MIA, how
are you?" got "my home computer isn't answering", and he asked why the phone's own model hadn't answered). On the phone
her turn tries the home computer's model first and then the phone's own (core/llm_manager.py, DEC-0022), so the reply
says which was missing and what to do about it:
- the phone has no model of its own (none downloaded), or one downloaded but not started;
- the phone's model is still loading, or stopped (with why, from core/local_model.py);
- on a computer, its own model server (Ollama) isn't running.

`unavailable_reply(context)` is pure apart from reading the context's model and the phone's model state; it never
raises, and falls back to the general words.
"""

from __future__ import annotations

QUICK = "Quick things still work, like “add milk to the list” or “what's on today”."
GENERAL = ("I'm having trouble thinking that one through right now: my home computer isn't answering (it might be "
           "asleep or restarting). " + QUICK)
NO_PHONE_MODEL = ("I can't think that one through right now: my home computer isn't answering, and this phone doesn't "
                  "have a model of its own yet. Set one up in Settings, MIA's model on this phone (the smallest is "
                  "about 1 GB), and I can answer here too. " + QUICK)
PHONE_NOT_STARTED = ("I can't think that one through right now: my home computer isn't answering, and the model on "
                     "this phone isn't started. Start it in Settings, MIA's model on this phone, and I'll answer here "
                     "too. " + QUICK)
PHONE_LOADING = ("Give me a minute: my home computer isn't answering, and the model on this phone is still loading. "
                 "Ask me again shortly. " + QUICK)
PHONE_STOPPED = ("I can't think that one through right now: my home computer isn't answering, and the model on this "
                 "phone stopped ({why}). You can start it again in Settings, MIA's model on this phone. " + QUICK)
PHONE_READY = ("I couldn't think that one through: neither my home computer nor the model on this phone answered in "
               "time. Try again in a moment. " + QUICK)
THIS_COMPUTER = ("I can't think that one through right now: my model isn't running on this computer. Starting MIA "
                 "again usually starts it (Ollama). " + QUICK)


def unavailable_reply(context) -> str:
    """The words for a turn no model answered: by what's missing, the phone's own model's state where this MIA runs on
    a phone (it has `local_models`), else this computer's model server; the general words when it can't tell."""
    try:
        phone = getattr(context, "local_models", None)
        if phone is None:
            llm = getattr(context, "llm", None)
            linked = llm is not None and getattr(llm, "home", None) is not None
            return GENERAL if linked else THIS_COMPUTER
        if getattr(phone, "note", ""):
            return PHONE_STOPPED.format(why=phone.note.rstrip(".").split(":")[0].lower())
        server = (phone.status() or {}).get("server") or {}
        state = server.get("state") or "stopped"
        if state == "starting":
            return PHONE_LOADING
        if state == "ready":
            return PHONE_READY
        if state == "error":
            why = str(server.get("error") or "it didn't say why").rstrip(".")
            return PHONE_STOPPED.format(why=why[:1].lower() + why[1:])
        downloaded = any(m.get("downloaded") for m in (phone.status() or {}).get("models") or [])
        return PHONE_NOT_STARTED if downloaded else NO_PHONE_MODEL
    except Exception:  # noqa: BLE001 - the reply is never lost to a state it couldn't read
        return GENERAL
