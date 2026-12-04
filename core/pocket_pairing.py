"""
core.pocket_pairing
=====================

Pairing MIA Pocket, the 3DS, with a code instead of a password (DEC-0299, devices/pocket/docs/api-contract.md).

1. The 3DS asks (`request`): it gets a request id and a 6-digit code, good for CODE_SECONDS, and shows the code. At
   most MAX_OPEN requests wait at once (a flood is refused), and a person is told one is waiting (a notification).
2. A person approves it by that code on the PC or the phone (`approve`, the action `device.pair`: act_with_approval,
   so MIA never approves one herself). Approving makes the device key, keeps only its hash as a linked device of kind
   "pocket" with the POCKET scope (core/linked_devices.py: it reaches only /api/pocket/v1), and holds the key for the
   3DS to collect.
3. The 3DS polls (`poll`) and gets the key exactly once; then the request is gone. Unlinking and "report lost" work
   as for a phone (core/linked_devices.py).

Requests live in memory only: a restart forgets them, and the 3DS asks again. Nothing here is ever written but the
key's hash.
"""

from __future__ import annotations

import secrets
import threading
import time
from typing import Optional

CODE_SECONDS = 300  # how long a pairing code is good for
MAX_OPEN = 3  # requests waiting at once

_lock = threading.Lock()
_requests: dict[str, dict] = {}  # request id -> {device_id, name, code, at, state, key, profile_id}


def _expire(now: float) -> None:
    """Drops requests past CODE_SECONDS (under the lock)."""
    for rid in [r for r, q in _requests.items() if now - q["at"] > CODE_SECONDS]:
        _requests.pop(rid, None)


def request(device_id: str, name: str = "", now: Optional[float] = None, source: str = "") -> dict:
    """A new pairing request from a device: {request, code, expires_in}; ValueError with too many waiting, one already
    waiting from the same address (`source`: a second ask replaces it, so one host can't hold every slot), or no device
    id."""
    now = time.time() if now is None else now
    device_id = " ".join(str(device_id or "").split())[:40]
    if not device_id:
        raise ValueError("Which device is pairing?")
    with _lock:
        _expire(now)
        if source:  # one waiting request an address: asking again replaces it
            for rid in [r for r, q in _requests.items() if q["state"] == "waiting" and q.get("source") == source]:
                _requests.pop(rid, None)
        if sum(1 for q in _requests.values() if q["state"] == "waiting") >= MAX_OPEN:
            raise ValueError("Too many devices are waiting to pair; try again in a few minutes.")
        rid = secrets.token_urlsafe(12)
        code = f"{secrets.randbelow(1_000_000):06d}"
        _requests[rid] = {"device_id": device_id, "name": " ".join(str(name or "").split())[:60] or "MIA Pocket",
                          "code": code, "at": now, "state": "waiting", "key": "", "profile_id": "", "source": source}
    return {"request": rid, "code": code, "expires_in": CODE_SECONDS}


def waiting(code: str, now: Optional[float] = None) -> Optional[dict]:
    """The request waiting with this code ({request, name, device_id}), or None."""
    now = time.time() if now is None else now
    with _lock:
        _expire(now)
        found = next(((rid, q) for rid, q in _requests.items() if q["state"] == "waiting" and q["code"] == str(code).strip()),
                     None)
    return {"request": found[0], "name": found[1]["name"], "device_id": found[1]["device_id"]} if found else None


def approve(config, code: str, profile_id: str, now: Optional[float] = None) -> dict:
    """Approves the request waiting with this code for this person: makes the device key, keeps its hash as a
    "pocket" linked device, and holds the key for the 3DS to collect. ValueError when no request waits with that
    code."""
    from core import linked_devices

    now = time.time() if now is None else now
    with _lock:
        _expire(now)
        found = next(((rid, q) for rid, q in _requests.items() if q["state"] == "waiting" and q["code"] == str(code).strip()),
                     None)
        if found is None:
            raise ValueError("No device is waiting with that code (it may have run out: they last 5 minutes).")
        rid, q = found
        key = secrets.token_urlsafe(32)
        q.update(state="approved", key=key, profile_id=profile_id)
    with linked_devices._lock:
        devices = linked_devices._devices(config)
        devices[linked_devices.key_hash(key)] = linked_devices.record(profile_id, q["name"], "pocket",
                                                                     linked_devices.POCKET)
        linked_devices._save(config, devices)
    return {"request": rid, "name": q["name"]}


def decline(code: str) -> bool:
    """Declines the request waiting with this code; whether there was one."""
    with _lock:
        rid = next((r for r, q in _requests.items() if q["state"] == "waiting" and q["code"] == str(code).strip()), None)
        if rid is None:
            return False
        _requests[rid]["state"] = "declined"
    return True


def poll(request_id: str, now: Optional[float] = None) -> dict:
    """What the 3DS sees while it waits: {state: waiting | approved (with key and profile, once) | declined |
    expired}. An approved request is forgotten once its key is handed over."""
    now = time.time() if now is None else now
    with _lock:
        _expire(now)
        q = _requests.get(str(request_id))
        if q is None:
            return {"state": "expired"}
        if q["state"] == "approved":
            _requests.pop(str(request_id), None)
            return {"state": "approved", "key": q["key"], "profile": q["profile_id"]}
        if q["state"] == "declined":
            _requests.pop(str(request_id), None)
        return {"state": q["state"]}


def _reset() -> None:
    """Forgets every request (tests)."""
    with _lock:
        _requests.clear()


# ------------------------------------------------------------------ the action: a person approves by the code
def _describe(context, params) -> str:
    """The approval sentence for `device.pair`."""
    from core.actions import ActionError

    found = waiting(str(params.get("code") or ""))
    if found is None:
        raise ActionError("No device is waiting with that code (they last 5 minutes).")
    return f"Pair {found['name']} ({found['device_id']}) with MIA as yours"


def _execute(context, params) -> str:
    """Does `device.pair` for the person approving (their profile)."""
    from core.actions import ActionError

    profile_id = str(getattr(context, "profile_id", "") or "")
    if not profile_id:
        raise ActionError("Sign in first, then approve the device.")
    try:
        done = approve(context.config, str(params.get("code") or ""), profile_id)
    except ValueError as problem:
        raise ActionError(str(problem)) from None
    return (f"Paired {done['name']}. It can read your day and talk to MIA, nothing else; unlink it on the Sign-ins page "
            "any time.")


def _pair_tool(context, arguments: dict) -> str:
    """Tool pair_device: puts the pairing up as a card for his press (device.pair, press-only: never a spoken yes);
    never approves it itself."""
    from core.actions import ActionError

    actions = getattr(context, "actions", None)
    if actions is None:
        return "Approve it on the Sign-ins page."
    try:
        card = actions.propose(context, "device.pair", {"code": str(arguments.get("code") or "").strip()})
    except ActionError as problem:
        return str(problem)
    return (f"{card.summary}. It's waiting for your press: Approve it on this screen or your phone (a device let in is never a spoken yes).")


def _on_of(params) -> bool:
    """`on` from an action's or tool's parameters (true, "on", "yes"...)."""
    value = params.get("on", True)
    return value if isinstance(value, bool) else str(value).strip().lower() in ("1", "true", "on", "yes")


def _describe_access(context, params) -> str:
    """The approval sentence for `pocket.access`."""
    return ("Let MIA Pocket reach MIA on the home network (its routes only)" if _on_of(params)
            else "Turn off MIA Pocket's access")


def _execute_access(context, params) -> str:
    """Does `pocket.access`: switches the listener (core/phone_server.set_pocket_enabled) and says where it stands."""
    from core.actions import ActionError

    server = getattr(context, "phone_server", None)
    if server is None:
        raise ActionError("MIA's server isn't available here.")
    if not _on_of(params):
        server.set_pocket_enabled(False)
        return "MIA Pocket's access is off; paired devices can't reach MIA until it's back on."
    if not server.set_pocket_enabled(True):
        raise ActionError(server.last_error or "MIA Pocket's listener couldn't start.")
    return (f"MIA Pocket can reach MIA now. On the 3DS, set MIA's address to {server.pocket_address()} and press "
            "Pair.")


def _access_tool(context, arguments: dict) -> str:
    """Tool pocket_access: says where the switch stands and puts a change up as a card for his press (press-only)."""
    from core.actions import ActionError

    server = getattr(context, "phone_server", None)
    on = _on_of(arguments)
    if server is not None and bool(context.config.get("pocket.enabled", False)) == on:
        return (f"MIA Pocket's access is already on: its address is {server.pocket_address() or 'not known'}." if on
                else "MIA Pocket's access is already off.")
    actions = getattr(context, "actions", None)
    if actions is None:
        return "Switch it in Settings, under MIA Pocket."
    try:
        card = actions.propose(context, "pocket.access", {"on": on})
    except ActionError as problem:
        return str(problem)
    return (f"{card.summary}. It's waiting for your press: Approve it on this screen or your phone (a device let in is never a spoken yes).")


def register_pocket_actions(registry) -> None:
    """Registers pair_device and pocket_access (each a card for his yes: act_with_approval)."""
    from core.assistant_actions import AssistantAction

    registry.register(AssistantAction(
        name="pocket_access", domain="apps",
        description="Switch MIA Pocket's (the 3DS's) access to MIA on the home network on or off: a card for his yes.",
        parameters={"type": "object", "properties": {"on": {"type": "boolean", "description": "true to allow"}},
                    "required": ["on"]},
        handler=_access_tool,
        trigger_phrases=("turn on mia pocket", "switch on mia pocket", "turn off mia pocket", "mia pocket access"),
    ))

    registry.register(AssistantAction(
        name="pair_device", domain="apps",
        description="Pair MIA Pocket (or another device asking) by the 6-digit code it shows: a card for his yes.",
        parameters={"type": "object", "properties": {"code": {"type": "string", "description": "the 6-digit code"}},
                    "required": ["code"]},
        handler=_pair_tool, trigger_phrases=("pair the device", "pair the 3ds", "pair mia pocket", "pair my 3ds"),
    ))


def _register() -> None:
    """Adds `device.pair` and `pocket.access` to ACTION_TYPES. Runs once, when this module is imported (core/actions.py)."""
    from core.actions import ACTION_TYPES, ActionType

    ACTION_TYPES["device.pair"] = ActionType("device.pair", "Pair Device", {"code": "the 6-digit code it shows"},
                                             _describe, _execute)
    ACTION_TYPES["pocket.access"] = ActionType("pocket.access", "MIA Pocket Access", {"on": "true to allow, false to stop"},
                                               _describe_access, _execute_access)


_register()
