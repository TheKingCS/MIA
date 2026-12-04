"""
core.phone_server
====================

Turning phone access on and off from Settings (2026-09-28), instead of
hand-editing `server.enabled` in config/config.json (one missing comma
there and MIA won't read its config).

`PhoneServer` (context.phone_server) owns the phone API server
(server/app.py) that used to be started inline in core/application.py:
start, stop (live, no restart), and a plain-language status for the
Settings page:
- running or not, and why not (FastAPI missing, port already in use);
- the phone address from Tailscale (`tailscale status --json`) and
  whether `tailscale serve` already forwards to MIA, with the exact
  command to run when it doesn't;
- whether any profile has a password (the phone login needs one);
- when a phone last used MIA.

Why it runs in-process on a thread, loopback-only, is unchanged; see
start() below. MIA Pocket, the 3DS (DEC-0299), gets a second listener on the
home network when `pocket.enabled` is on (`start_pocket`): the same app, whose
gate answers only /api/pocket/v1 on that port.
"""

from __future__ import annotations

import json
import os
import shutil
import socket
import subprocess
import threading
import time
from dataclasses import dataclass, field
from typing import Callable, Optional

from core.logger import get_logger

log = get_logger(__name__)

DEFAULT_PORT = 8765


def lan_address() -> str:
    """This PC's address on the home network (the one its default route uses; nothing is sent), or "" when it has
    none. For MIA Pocket's listener (DEC-0299)."""
    probe = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        probe.connect(("192.0.2.1", 9))  # TEST-NET-1: never routed anywhere, only picks the interface
        return probe.getsockname()[0]
    except OSError:
        return ""
    finally:
        probe.close()
_START_WAIT_SECONDS = 5.0


# ---------------------------------------------------------------------------
# Tailscale (pure parsing + a thin runner)
# ---------------------------------------------------------------------------


@dataclass
class TailscaleInfo:
    """What Tailscale says about this computer: installed, signed in and connected, its phone address, whether
    `tailscale serve` forwards to MIA, and the problem in words if any.
    """
    installed: bool = False
    running: bool = False  # signed in and connected
    address: str = ""  # https://mia-home.tail1234.ts.net
    serving_mia: bool = False  # `tailscale serve` forwards to MIA's port
    problem: str = ""


def parse_tailscale_status(text: str) -> tuple[bool, str]:
    """Pure logic. (connected, https address) from `tailscale status --json`."""
    try:
        data = json.loads(text)
    except ValueError:
        return False, ""
    running = data.get("BackendState") == "Running"
    dns_name = str((data.get("Self") or {}).get("DNSName") or "").rstrip(".")
    return running, f"https://{dns_name}" if dns_name else ""


def serve_forwards_to(text: str, port: int) -> bool:
    """Pure logic. Whether `tailscale serve status --json` output forwards to MIA."""
    return any(f"{host}:{port}" in text for host in ("127.0.0.1", "localhost"))


def serve_command(port: int) -> str:
    """The exact command that makes Tailscale forward to MIA's port."""
    return f"sudo tailscale serve --bg http://127.0.0.1:{port}"


def tailscale_info(port: int, run: Callable = subprocess.run, which: Callable = shutil.which) -> TailscaleInfo:
    """Asks Tailscale (status, then serve status, each with a 5-second timeout) whether it's installed, connected,
    what this computer's address is and whether it forwards to MIA; any problem said in words with what to run.
    """
    exe = which("tailscale")
    if exe is None:
        return TailscaleInfo(problem="Tailscale isn't installed on this computer (docs/SETUP_GUIDE.md, Part 8).")
    info = TailscaleInfo(installed=True)
    try:
        quiet = getattr(subprocess, "CREATE_NO_WINDOW", 0)  # no window flashing on the desktop
        status = run([exe, "status", "--json"], capture_output=True, text=True, timeout=5, creationflags=quiet)
        info.running, info.address = parse_tailscale_status(status.stdout)
        if not info.running:
            info.problem = "Tailscale is installed but not connected. Run: sudo tailscale up"
            return info
        serve = run([exe, "serve", "status", "--json"], capture_output=True, text=True, timeout=5,
                    creationflags=quiet)
        info.serving_mia = serve_forwards_to(serve.stdout or "", port)
    except (OSError, subprocess.SubprocessError) as exc:
        info.problem = f"Couldn't ask Tailscale: {exc}"
    return info


# ---------------------------------------------------------------------------
# The server
# ---------------------------------------------------------------------------


@dataclass
class PhoneServerStatus:
    """The phone server's status for Settings: switched on, running, its address and port, any error, how many
    profiles have a password (the phone login needs one), and which phones used it last (newest first).
    """
    enabled: bool
    running: bool
    host: str
    port: int
    error: str = ""
    profiles_with_password: int = 0
    phones: list[tuple[str, float]] = field(default_factory=list)  # (profile_id, last seen), newest first


def port_free(host: str, port: int) -> bool:
    """Whether a port can be bound now (on Linux, a port just released is free, as uvicorn sees it)."""
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as probe:
        if os.name == "posix":
            # Like uvicorn itself: a port just released by switching off
            # (TIME_WAIT) is free to use again; one still listening isn't.
            probe.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        try:
            probe.bind((host, port))
            return True
        except OSError:
            return False


class PhoneServer:
    """Owns the phone and web API server (server/app.py), run in this process on a thread and listening on loopback
    only: switched on and off from Settings live, with a plain-language status.
    """
    def __init__(self, context) -> None:
        """Nothing runs yet: start() makes the server."""
        self.context = context
        self._server = None  # uvicorn.Server
        self._thread: Optional[threading.Thread] = None
        self._app = None
        self._relay_registered = False
        self._local = False  # the desktop's own web view uses it (ensure_local)
        self._local_tokens: set[str] = set()
        self.last_error = ""

    @property
    def config(self):
        """The config (server.* settings live there)."""
        return self.context.config

    @property
    def enabled(self) -> bool:
        """Whether phone access is switched on (server.enabled)."""
        return bool(self.config.get("server.enabled", False))

    @property
    def host(self) -> str:
        """The address it listens on (127.0.0.1 by default)."""
        return str(self.config.get("server.host", "127.0.0.1") or "127.0.0.1")

    @property
    def port(self) -> int:
        """The port it listens on."""
        return int(self.config.get("server.port", DEFAULT_PORT) or DEFAULT_PORT)

    @property
    def running(self) -> bool:
        """Whether the server's thread is alive."""
        return self._thread is not None and self._thread.is_alive()

    def set_enabled(self, enabled: bool) -> bool:
        """The Settings switch: saves the choice and starts/stops now.
        Returns whether the server is running afterwards."""
        self.config.set("server.enabled", bool(enabled))
        self.config.save()
        if enabled:
            return self.start()
        if self._local:
            # The desktop's web view still needs it; with phone access off,
            # server/app.py turns away anything forwarded from outside.
            return self.running
        self.stop()
        return False

    def start(self) -> bool:
        """Mobile access (2026-09-12): the phone API server (server/app.py)
        on a daemon thread in this process, on the same context every
        screen shares, so events raised anywhere reach the phone (web push
        relay). The server thread reads/writes the same managers as the
        GUI thread with no new locking, an accepted simplification scoped
        to this opt-in feature. Loopback by default: the phone reaches MIA
        through `tailscale serve`, which adds HTTPS (needed for the phone's
        microphone). Never raises: problems land in last_error. Once started, MIA Pocket's
        listener too when it's switched on (`start_pocket`)."""
        if self.running:
            return True
        self.last_error = ""
        try:
            import uvicorn

            from core.web_push import register_notification_relay
            from server.app import create_app
        except ImportError:
            self.last_error = "The phone server's packages aren't installed. Run: pip install -r requirements.txt"
            log.warning("Phone server: fastapi/uvicorn/pywebpush aren't installed.")
            return False
        host, port = self.host, self.port
        if not port_free(host, port):
            self.last_error = f"Port {port} is already in use (is another copy of MIA running?)."
            log.warning("Phone server: %s", self.last_error)
            return False
        try:
            self._app = create_app(self.context)
            # log_config=None: MIA's own logging (logs/mia.log). uvicorn's would ask the
            # console whether it's a terminal, and the desktop shortcut (pythonw.exe) has no
            # console at all: that crashed MIA as she opened (2026-10-19).
            self._server = uvicorn.Server(uvicorn.Config(self._app, host=host, port=port, log_level="warning",
                                                         log_config=None))
        except Exception as problem:  # never take the desktop down with it
            self.last_error = f"The phone server couldn't start: {problem}"
            log.exception("Phone server: couldn't start")
            return False
        self._thread = threading.Thread(target=self._server.run, daemon=True, name="mia-mobile-server")
        self._thread.start()
        deadline = time.monotonic() + _START_WAIT_SECONDS
        while time.monotonic() < deadline and self._thread.is_alive() and not self._server.started:
            time.sleep(0.05)
        if not (self._thread.is_alive() and self._server.started):
            self.last_error = f"The phone server couldn't start on port {port}; see logs/."
            log.warning("Phone server: didn't start on %s:%d.", host, port)
            return False
        log.info("Phone server started on %s:%d.", host, port)
        self.start_pocket()
        if not self._relay_registered:
            # Notifications also go out as phone push (Mobile Phase 2).
            register_notification_relay(self.context)
            self._relay_registered = True
        return True

    def start_pocket(self) -> bool:
        """MIA Pocket's listener (DEC-0299): when `pocket.enabled`, the same app served on the home network (the
        PC's own address on it, or `pocket.host`) at `pocket.port`, where server/app.py's gate answers only
        /api/pocket/v1 (on the port it really bound, kept as the app's `pocket_port`) and the device key's scope
        reaches nothing else. Off by default; never raises (problems land in last_error). Returns whether it's running."""
        if not bool(self.config.get("pocket.enabled", False)) or self._app is None:
            return False
        if getattr(self, "_pocket_thread", None) is not None and self._pocket_thread.is_alive():
            return True
        import uvicorn

        host = str(self.config.get("pocket.host", "") or "") or lan_address()
        port = int(self.config.get("pocket.port", 8766) or 8766)
        if not host or host.startswith("127."):
            self.last_error = "MIA Pocket: this PC has no home-network address to listen on."
            return False
        if not port_free(host, port):
            self.last_error = f"MIA Pocket: port {port} is already in use."
            return False
        try:
            self._pocket_server = uvicorn.Server(uvicorn.Config(self._app, host=host, port=port, log_level="warning",
                                                                log_config=None))
        except Exception as problem:  # never take the desktop down with it
            self.last_error = f"MIA Pocket couldn't start: {problem}"
            log.exception("MIA Pocket listener: couldn't start")
            return False
        self._app.state.pocket_port = port  # the gate answers only Pocket's routes on the port it really bound
        self._pocket_thread = threading.Thread(target=self._pocket_server.run, daemon=True, name="mia-pocket-listener")
        self._pocket_thread.start()
        log.info("MIA Pocket listener on %s:%d (Pocket routes only).", host, port)
        return True

    def stop_pocket(self) -> None:
        """Stops MIA Pocket's listener (the phone server stays), waiting up to 5 seconds for its thread, and clears the
        app's `pocket_port` so the gate stops matching it."""
        pocket = getattr(self, "_pocket_server", None)
        if pocket is not None:
            pocket.should_exit = True
            if getattr(self, "_pocket_thread", None) is not None:
                self._pocket_thread.join(timeout=5)
        self._pocket_server = self._pocket_thread = None
        if self._app is not None:
            self._app.state.pocket_port = 0

    @property
    def pocket_running(self) -> bool:
        """Whether MIA Pocket's listener thread is alive."""
        thread = getattr(self, "_pocket_thread", None)
        return thread is not None and thread.is_alive()

    def pocket_address(self) -> str:
        """The address to type into MIA Pocket ("192.168.1.20:8766"), or "" when this PC has none on a home
        network."""
        host = str(self.config.get("pocket.host", "") or "") or lan_address()
        if not host or host.startswith("127."):
            return ""
        return f"{host}:{int(self.config.get('pocket.port', 8766) or 8766)}"

    def set_pocket_enabled(self, enabled: bool) -> bool:
        """The switch for MIA Pocket (DEC-0299): saves `pocket.enabled` and starts or stops its listener now (it needs
        the phone server running, for the desktop's web view or the phone). Returns whether it's listening after."""
        self.config.set("pocket.enabled", bool(enabled))
        self.config.save()
        if not enabled:
            self.stop_pocket()
            return False
        if self._app is None and not self.start():
            return False
        return self.start_pocket()

    def ensure_local(self) -> bool:
        """For the desktop's own web view (Phase 2, DEC-0012): make sure
        the server runs, even with phone access off. With phone access
        off, server/app.py turns away anything forwarded from outside, so
        this doesn't open MIA to the phone. Returns whether it's running."""
        self._local = True
        return self.start()

    def local_session(self, profile_id: str) -> Optional[str]:
        """A sign-in token for the person already signed in at the
        desktop, so the web view needs no second password. None if the
        server isn't running, or while a lockdown is on (WP-01: only his
        password lifts it)."""
        if self._app is None:
            return None
        from core import lockdown
        from core.personal_data import view_for

        try:
            if lockdown.active(view_for(self.context, profile_id)) is not None:
                return None  # a lockdown lifts only with his password (Fable's review, 2026-11-22)
        except Exception:  # noqa: BLE001 - unsure: no session
            return None
        import secrets

        token = secrets.token_urlsafe(32)
        self._app.state.sessions[token] = profile_id
        self._local_tokens.add(token)  # the desktop, not a phone: left out of "phone last connected"
        return token

    @property
    def local_url(self) -> str:
        """The address the desktop's own web view uses."""
        return f"http://127.0.0.1:{self.port}"

    def stop(self) -> None:
        """Asks the server (and MIA Pocket's listener) to exit and waits for their threads (up to 5 seconds each)."""
        self.stop_pocket()
        if self._server is not None:
            self._server.should_exit = True
        if self._thread is not None:
            self._thread.join(timeout=5)
        self._server = self._thread = self._app = None
        log.info("Phone server stopped.")

    def status(self) -> PhoneServerStatus:
        """The status for Settings, including which phones have used it (the desktop's own web view left out)."""
        profiles = getattr(self.context, "profiles", None)
        with_password = sum(1 for p in profiles.list_profiles() if p.has_password) if profiles else 0
        phones: list[tuple[str, float]] = []
        if self._app is not None and self.running:
            sessions, last_seen = self._app.state.sessions, getattr(self._app.state, "last_seen", {})
            phones = sorted(((sessions[t], seen) for t, seen in list(last_seen.items())
                             if t in sessions and t not in self._local_tokens),
                            key=lambda pair: -pair[1])
        return PhoneServerStatus(
            enabled=self.enabled, running=self.running, host=self.host, port=self.port, error=self.last_error,
            profiles_with_password=with_password, phones=phones,
        )


def describe_last_seen(seconds_ago: float) -> str:
    """Pure logic. 'just now', '5 minutes ago', '2 hours ago', '3 days ago'."""
    if seconds_ago < 90:
        return "just now"
    minutes = int(seconds_ago // 60)
    if minutes < 60:
        return f"{minutes} minutes ago"
    hours = minutes // 60
    if hours < 48:
        return f"{hours} hour{'s' if hours != 1 else ''} ago"
    return f"{hours // 24} days ago"


def describe_status(status: PhoneServerStatus, tailscale: Optional[TailscaleInfo], now: float) -> list[str]:
    """Pure logic. The Settings page's checklist, one line each, in the
    order the owner fixes things."""
    lines: list[str] = []
    if not status.enabled:
        return ["Phone access is off."]
    if status.running:
        lines.append(f"✓ MIA is listening for your phone (port {status.port}).")
    else:
        lines.append(f"✕ Not running: {status.error or 'starting…'}")
    if status.profiles_with_password:
        lines.append("✓ A profile has a password for signing in from the phone.")
    else:
        lines.append("✕ Give your profile a password (Change Password, above): the phone sign-in needs one.")
    if tailscale is not None:
        if tailscale.problem:
            lines.append(f"✕ {tailscale.problem}")
        elif not tailscale.serving_mia:
            lines.append(f"✕ Tailscale isn't forwarding to MIA yet. Run once: {serve_command(status.port)}")
        else:
            lines.append(f"✓ Your phone address: {tailscale.address}")
    if status.phones:
        _, seen = status.phones[0]
        lines.append(f"✓ Phone last connected {describe_last_seen(now - seen)}.")
    elif status.running:
        lines.append("… No phone has signed in since MIA started.")
    return lines
