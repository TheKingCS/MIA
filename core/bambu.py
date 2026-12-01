"""
core.bambu
============

His Bambu Lab printer, on his own network (docs/future/PRINT_BUSINESS_PLAN.md step 1; Zac, 2026-11-30: "connect with
my printer and make prints and watch them (it's the Bambu Lab P1P)"). Never through Bambu's cloud: the printer's own
local protocol, with nothing but Python's standard library.

**The three channels** (each over TLS, user `bblp`, his access code as the password):

- **MQTT 3.1.1 on 8883**: the printer reports on `device/<serial>/report` and takes commands on
  `device/<serial>/request`. A P1P sends only what changed, so a full report is asked for (`pushall`) and the pieces are
  merged (`merge`). The small client here (`Mqtt`) speaks just what's needed: connect, subscribe, publish at QoS 0,
  ping and disconnect (`connect_packet`, `subscribe_packet`, `publish_packet`, `read_packet`).
- **Implicit FTPS on 990**: a sliced project (.3mf, core/slicing.py) is put on the printer's card (`ftps_upload`; the
  data connection resumes the control connection's TLS session and is closed without TLS's goodbye, which the
  printer's FTP server never answers), then started with the `project_file` command (`start`).
- **The camera on 6000**: an 80-byte hello, then JPEG frames, each after a 16-byte header giving its size
  (`snapshot`).

**One connection, kept open** (the Fable review, 2026-11-30): a P1P takes only a few connections and shouldn't be
asked for a full report more than every few minutes, and a printer that's off takes seconds to fail. So each printer
has one `Link`: a worker thread (the scoped thread CLAUDE.md allows where a module needs one) that holds the MQTT
session, asks for the full report when it connects, merges what the printer pushes, pings it every 30 seconds, sends
the commands handed to it (all socket I/O stays on that thread) and reconnects with a growing wait when the printer
drops. `status`, the watcher and the page read its merged report at once, with no network wait. A link that hasn't
heard the printer's state yet says "connecting", never idle.

**Commands are confirmed** (`Link.send`): a command counts as done only when the printer answers it (its reply on
the report topic with the same sequence id saying success) or its state moves the way the command asks (`expect`).
A refusal says why; nothing heard says the printer didn't take it, with the likely reason: newer firmware takes
commands from other programs only with **Developer Mode** on (Settings, Network, with LAN Only mode).

**Whose printer it is, and trusting it.** The printer (`Printer`: its name, address, serial and access code) is kept
in `printers.json`, sealed at rest (core/at_rest.SEALED), in the device's own data folder: it's this PC's printer,
never a profile's. A Bambu printer's certificate is its own, so it's pinned rather than checked against the system's
authorities: each port's certificate fingerprint is kept the first time a connection to it works (`Printer.pins`), and
from then on a connection to that port whose certificate differs, or that shows none, is refused (`PrinterError`).

**What it says** (`Status`, read by `read_status` from the merged report): its state (idle, preparing, printing,
paused, finished, failed; offline or connecting from the link), how far, the file, the temperatures, the spool, the
light, any error the printer raises (its print error as a hex code, its HMS codes, said as the printer gives them,
never guessed at; a print stopped at the printer is `stopped_here`), and the speed. Starting a print is always his
press (the action printer.print, core/printer.py), never MIA's own.

**Tests** never reach a network: each function takes an `opener` (host, port, timeout, printer) giving a connected
socket, and core/bambu_sim.py is a P1P that speaks this same protocol over a socket pair.
"""

from __future__ import annotations

import ftplib
import hashlib
import io
import json
import queue as queue_module
import socket
import ssl
import struct
import threading
import time
import uuid
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Callable, Iterator, Optional

from core.at_rest import open_text
from core.atomic_write import atomic_write_text
from core.data_root import DATA_DIR
from core.logger import get_logger

log = get_logger(__name__)

MQTT_PORT, FTP_PORT, CAMERA_PORT = 8883, 990, 6000
USER = "bblp"
TIMEOUT = 6.0  # seconds to reach the printer before it's said offline
PING_EVERY = 30.0
PRINTERS_FILE = DATA_DIR / "printers.json"
STATES = {"IDLE": "idle", "PREPARE": "preparing", "SLICING": "preparing", "RUNNING": "printing", "PAUSE": "paused",
          "FINISH": "finished", "FAILED": "failed", "INIT": "preparing", "OFFLINE": "offline", "UNKNOWN": "connecting"}
FREE = ("idle", "finished", "failed")  # a print may start only from one of these, positively read
SPEEDS = {"silent": "1", "standard": "2", "sport": "3", "ludicrous": "4"}
SPEED_NAMES = {v: k for k, v in SPEEDS.items()}
CANCELLED = 0x0300400C  # the print error a P1P reports for a print stopped by hand
DEVELOPER_MODE = ("The printer didn't take the command. On newer firmware it takes commands from other programs only "
                  "with Developer Mode on: on the printer, Settings, Network, LAN Only mode, then Developer Mode.")


class PrinterError(RuntimeError):
    """The printer can't be reached, refused the access code, isn't the printer it was, or said no."""


# ------------------------------------------------------------------ the printer he set up


@dataclass
class Printer:
    """His printer: a short id, the name he calls it, its address on his network, its serial number, its access code
    (from the printer's own screen; never in its repr) and each port's certificate fingerprint once kept (`pins`)."""
    printer_id: str
    name: str
    host: str
    serial: str
    access_code: str = field(repr=False)
    model: str = "P1P"
    pins: dict = field(default_factory=dict)

    def public(self) -> dict:
        """The printer for a screen: everything but the access code (said only as whether it's set) and the pins
        (said only as whether any is kept)."""
        return {"printer_id": self.printer_id, "name": self.name, "host": self.host, "serial": self.serial,
                "model": self.model, "has_code": bool(self.access_code), "pinned": bool(self.pins)}


def load(path: Optional[Path] = None) -> list[Printer]:
    """The printers kept on this device ([] with none, or a file that can't be read: it's set aside by open_text); a
    row missing what a printer needs is skipped."""
    path = path or PRINTERS_FILE
    if not path.exists():
        return []
    try:
        rows = json.loads(open_text(path)).get("printers", [])
    except Exception:  # noqa: BLE001 - a file that can't be read is no printer, never a crash
        log.exception("Couldn't read the printers")
        return []
    known, out = set(Printer.__dataclass_fields__), []
    for row in rows if isinstance(rows, list) else []:
        try:
            printer = Printer(**{k: v for k, v in row.items() if k in known})
        except (TypeError, AttributeError):
            continue
        printer.pins = dict(printer.pins) if isinstance(printer.pins, dict) else {}
        out.append(printer)
    return out


def save(printers: list[Printer], path: Optional[Path] = None) -> None:
    """Keeps the printers (sealed at rest: printers.json is in core/at_rest.SEALED), through atomic_write_text so undo
    can restore it."""
    path = path or PRINTERS_FILE
    path.parent.mkdir(parents=True, exist_ok=True)
    atomic_write_text(path, json.dumps({"printers": [asdict(p) for p in printers]}, indent=1))


def the_printer(path: Optional[Path] = None) -> Optional[Printer]:
    """His printer (the first kept), or None with none set up."""
    found = load(path)
    return found[0] if found else None


# ------------------------------------------------------------------ connecting


def _tls() -> ssl.SSLContext:
    """TLS for the printer: its certificate is Bambu's own, so it's pinned by fingerprint (`_open`), not checked
    against the system's authorities."""
    context = ssl.create_default_context()
    context.check_hostname = False
    context.verify_mode = ssl.CERT_NONE
    return context


def fingerprint(sock) -> str:
    """The SHA-256 of the certificate a TLS socket was shown, as hex ("" for a plain socket: the simulator's)."""
    try:
        der = sock.getpeercert(binary_form=True)
    except (AttributeError, ValueError):
        return ""
    return hashlib.sha256(der).hexdigest() if der else ""


def _open(host: str, port: int, timeout: float, printer: Printer):
    """A TLS connection to the printer, refused when this port's kept certificate isn't the one shown (or none is)."""
    raw = socket.create_connection((host, port), timeout=timeout)
    try:
        sock = _tls().wrap_socket(raw, server_hostname=host)
    except Exception:
        raw.close()
        raise
    pinned = (printer.pins or {}).get(str(port), "")
    if pinned and fingerprint(sock) != pinned:
        sock.close()
        raise PrinterError(f"The printer at {host} isn't the one you set up: its certificate changed. If you replaced "
                           f"it or reset it, press Save And Test on the Printer page again.")
    return sock


Opener = Callable[[str, int, float, Printer], object]


# ------------------------------------------------------------------ MQTT 3.1.1, the little the printer needs


def _varint(n: int) -> bytes:
    """Pure logic. MQTT's remaining length: 7 bits a byte, the top bit saying more follows."""
    out = bytearray()
    while True:
        byte, n = n % 128, n // 128
        out.append(byte | (0x80 if n else 0))
        if not n:
            return bytes(out)


def _text(value: str) -> bytes:
    """Pure logic. An MQTT string: two bytes of length, then UTF-8."""
    data = value.encode("utf-8")
    return struct.pack("!H", len(data)) + data


def connect_packet(client_id: str, user: str, password: str, keepalive: int = 60) -> bytes:
    """Pure logic. CONNECT for MQTT 3.1.1: a clean session with a user name and password."""
    body = _text("MQTT") + bytes([4, 0b11000010]) + struct.pack("!H", keepalive)
    body += _text(client_id) + _text(user) + _text(password)
    return bytes([0x10]) + _varint(len(body)) + body


def subscribe_packet(packet_id: int, topic: str) -> bytes:
    """Pure logic. SUBSCRIBE to one topic at QoS 0."""
    body = struct.pack("!H", packet_id) + _text(topic) + bytes([0])
    return bytes([0x82]) + _varint(len(body)) + body


def publish_packet(topic: str, payload: bytes) -> bytes:
    """Pure logic. PUBLISH at QoS 0 (no packet id)."""
    body = _text(topic) + payload
    return bytes([0x30]) + _varint(len(body)) + body


PINGREQ, PINGRESP, DISCONNECT = b"\xc0\x00", b"\xd0\x00", b"\xe0\x00"


def _exact(sock, n: int) -> bytes:
    """Exactly n bytes from the socket (PrinterError when it closes first)."""
    data = bytearray()
    while len(data) < n:
        chunk = sock.recv(n - len(data))
        if not chunk:
            raise PrinterError("The printer closed the connection.")
        data += chunk
    return bytes(data)


def _rest(sock, first: int) -> tuple[int, int, bytes]:
    """The rest of an MQTT packet after its first byte: (its type, its flags, its body)."""
    length, shift = 0, 0
    while True:
        byte = _exact(sock, 1)[0]
        length += (byte & 0x7F) << shift
        if not byte & 0x80:
            break
        shift += 7
        if shift > 21:
            raise PrinterError("The printer sent a packet MQTT doesn't allow.")
    return first >> 4, first & 0x0F, _exact(sock, length) if length else b""


def read_packet(sock) -> tuple[int, int, bytes]:
    """One MQTT packet: (its type, its flags, its body)."""
    return _rest(sock, _exact(sock, 1)[0])


def parse_publish(flags: int, body: bytes) -> tuple[str, bytes]:
    """Pure logic. A PUBLISH's topic and payload (a packet id skipped when its QoS has one); PrinterError for one
    cut short."""
    if len(body) < 2:
        raise PrinterError("The printer sent a message cut short.")
    size = struct.unpack("!H", body[:2])[0]
    if len(body) < 2 + size:
        raise PrinterError("The printer sent a message cut short.")
    topic = body[2:2 + size].decode("utf-8", "replace")
    rest = body[2 + size:]
    if (flags >> 1) & 0b11:
        rest = rest[2:]
    return topic, rest


def _json(payload: bytes) -> Optional[dict]:
    """Pure logic. A payload's JSON object, or None (not JSON, or not an object)."""
    try:
        got = json.loads(payload.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError):
        return None
    return got if isinstance(got, dict) else None


class Mqtt:
    """An MQTT 3.1.1 session over a connected socket: `hello` (CONNECT, checked), `subscribe`, `publish` (JSON),
    `poll` (one packet, or None when nothing comes in time) and `messages` (what arrives, for so many seconds)."""

    def __init__(self, sock) -> None:
        """Keeps the socket; nothing is sent yet."""
        self.sock = sock
        self._packet_id = 0

    def hello(self, client_id: str, user: str, password: str) -> None:
        """Connects; PrinterError for a wrong access code (return code 4 or 5) or any other refusal."""
        self.sock.sendall(connect_packet(client_id, user, password))
        kind, _, body = read_packet(self.sock)
        if kind != 2 or len(body) < 2:
            raise PrinterError("The printer didn't answer as an MQTT broker.")
        if body[1] in (4, 5):
            raise PrinterError("The printer turned down the access code: check it on the printer's screen "
                               "(Settings, Network) and enter it again.")
        if body[1]:
            raise PrinterError(f"The printer refused the connection (code {body[1]}).")

    def subscribe(self, topic: str) -> None:
        """Subscribes to one topic at QoS 0 (its acknowledgement is read with the messages)."""
        self._packet_id = self._packet_id % 65535 + 1
        self.sock.sendall(subscribe_packet(self._packet_id, topic))

    def publish(self, topic: str, message: dict) -> None:
        """Publishes a JSON message at QoS 0."""
        self.sock.sendall(publish_packet(topic, json.dumps(message).encode("utf-8")))

    def poll(self, seconds: float) -> Optional[tuple[int, int, bytes]]:
        """One packet if one starts arriving within the seconds, else None. Once its first byte is in, the rest is
        read with the full timeout, so a packet is never cut in half by a short wait."""
        self.sock.settimeout(max(0.01, seconds))
        try:
            first = self.sock.recv(1)
        except (socket.timeout, TimeoutError):
            return None
        except ssl.SSLWantReadError:
            return None
        if not first:
            raise PrinterError("The printer closed the connection.")
        self.sock.settimeout(TIMEOUT)
        return _rest(self.sock, first[0])

    def messages(self, seconds: float) -> Iterator[tuple[str, dict]]:
        """What arrives in the next so many seconds, each (topic, its JSON object); anything else is skipped."""
        end = time.monotonic() + seconds
        while True:
            left = end - time.monotonic()
            if left <= 0:
                return
            got = self.poll(left)
            if got is None:
                return
            kind, flags, body = got
            if kind == 3:
                topic, payload = parse_publish(flags, body)
                message = _json(payload)
                if message is not None:
                    yield topic, message

    def bye(self) -> None:
        """Disconnects politely and closes the socket."""
        try:
            self.sock.sendall(DISCONNECT)
        except OSError:
            pass
        finally:
            try:
                self.sock.close()
            except OSError:
                pass


# ------------------------------------------------------------------ what the printer says


def merge(into: dict, part: dict) -> dict:
    """Pure logic. A report's changed pieces merged into what's known (dicts deeply, anything else replaced); a part
    that isn't a dict changes nothing."""
    if not isinstance(part, dict):
        return into
    for key, value in part.items():
        if isinstance(value, dict) and isinstance(into.get(key), dict):
            merge(into[key], value)
        else:
            into[key] = value
    return into


@dataclass
class Status:
    """What the printer says now (see the module docstring); `state` "offline" or "connecting" with `problem` when it
    can't be read."""
    state: str
    percent: Optional[int] = None
    minutes_left: Optional[int] = None
    layer: Optional[int] = None
    layers: Optional[int] = None
    file: str = ""
    nozzle: Optional[float] = None
    nozzle_target: Optional[float] = None
    bed: Optional[float] = None
    bed_target: Optional[float] = None
    spool: str = ""
    light: Optional[bool] = None
    speed: str = ""
    errors: list = field(default_factory=list)
    stopped_here: bool = False
    problem: str = ""

    def to_dict(self) -> dict:
        """The status as a plain dict, for a screen."""
        return asdict(self)


def _num(value, kind=float):
    """Pure logic. A report's number, or None when it isn't a finite one."""
    try:
        got = kind(value)
    except (TypeError, ValueError, OverflowError):
        return None
    if isinstance(got, float) and got != got or got in (float("inf"), float("-inf")):
        return None
    return got


def hms_code(entry: dict) -> str:
    """Pure logic. An HMS entry as the printer's own code, "HMS_0300_1000_0002_0001" (attr's halves, then code's);
    "" for one that isn't numbers."""
    attr, code = _num(entry.get("attr", 0) or 0, int), _num(entry.get("code", 0) or 0, int)
    if attr is None or code is None:
        return ""
    return f"HMS_{attr >> 16 & 0xFFFF:04X}_{attr & 0xFFFF:04X}_{code >> 16 & 0xFFFF:04X}_{code & 0xFFFF:04X}"


def tray_in_use(report: dict) -> Optional[int]:
    """Pure logic. The AMS tray feeding the printer (0 to 15: unit * 4 + tray), or None for the external spool or
    none."""
    now = str(((report.get("print", report) or {}).get("ams") or {}).get("tray_now", "") or "")
    return int(now) if now.isdigit() and int(now) < 16 else None


def _spool(report: dict) -> str:
    """Pure logic. The filament loaded: the AMS tray in use, else the external spool ("PLA, #FFFFFF"); "" unknown."""
    ams = report.get("ams") or {}
    now = tray_in_use({"ams": ams})
    if now is not None:
        unit_id, tray_id = divmod(now, 4)
        for unit in ams.get("ams") or []:
            if str(unit.get("id")) != str(unit_id):
                continue
            for tray in unit.get("tray") or []:
                if str(tray.get("id")) == str(tray_id):
                    return _tray_words(tray)
    return _tray_words(report.get("vt_tray") or {})


def _tray_words(tray: dict) -> str:
    """Pure logic. A tray as words: its type, and its colour as hex when it gives one ("PLA, #FFFFFF")."""
    if not isinstance(tray, dict):
        return ""
    kind = str(tray.get("tray_type") or "").strip()
    colour = str(tray.get("tray_color") or "").strip()
    if not kind:
        return ""
    return f"{kind}, #{colour[:6]}" if colour and colour[:6] != "000000" else kind


def read_status(report: dict) -> Status:
    """Pure logic. The merged report's "print" part as a Status. With no state in it yet, it's "connecting" (never
    idle: a start is allowed only from a state really read)."""
    p = report.get("print") if isinstance(report.get("print"), dict) else {}
    raw = str(p.get("gcode_state") or "").upper()
    errors = []
    code = _num(p.get("print_error"), int)
    if code:
        errors.append(f"print error 0x{code & 0xFFFFFFFF:08X}")
    errors += [c for c in (hms_code(e) for e in p.get("hms") or [] if isinstance(e, dict)) if c]
    light = None
    for node in p.get("lights_report") or []:
        if isinstance(node, dict) and node.get("node") == "chamber_light":
            light = node.get("mode") == "on"
    total = _num(p.get("total_layer_num"), int)
    state = STATES.get(raw, raw.lower()) if raw else "connecting"
    return Status(state=state, percent=_num(p.get("mc_percent"), int),
                  minutes_left=_num(p.get("mc_remaining_time"), int), layer=_num(p.get("layer_num"), int),
                  layers=total or None, file=str(p.get("subtask_name") or p.get("gcode_file") or ""),
                  nozzle=_num(p.get("nozzle_temper")), nozzle_target=_num(p.get("nozzle_target_temper")),
                  bed=_num(p.get("bed_temper")), bed_target=_num(p.get("bed_target_temper")), spool=_spool(p),
                  light=light, speed=SPEED_NAMES.get(str(p.get("spd_lvl") or ""), ""), errors=errors,
                  stopped_here=state == "failed" and code == CANCELLED,
                  problem="" if raw else "Waiting for the printer's first report.")


# ------------------------------------------------------------------ one session, kept open


def _session(printer: Printer, opener: Optional[Opener], timeout: float = TIMEOUT) -> Mqtt:
    """A connected, greeted MQTT session subscribed to the printer's reports, with a client id of its own; PrinterError
    when it can't be."""
    try:
        sock = (opener or _open)(printer.host, MQTT_PORT, timeout, printer)
    except PrinterError:
        raise
    except (OSError, ssl.SSLError) as problem:
        raise PrinterError(f"I can't reach the printer at {printer.host}: is it on, and in LAN Only mode?") \
            from problem
    session = Mqtt(sock)
    try:
        session.hello(f"mia-{uuid.uuid4().hex[:12]}", USER, printer.access_code)
        session.subscribe(f"device/{printer.serial}/report")
    except (OSError, ssl.SSLError) as problem:
        session.bye()
        raise PrinterError(f"The printer at {printer.host} stopped answering.") from problem
    except PrinterError:
        session.bye()
        raise
    return session


class Link:
    """One printer's kept-open MQTT session on its own thread (see the module docstring): `report()` (the merged
    report, a copy), `status()`, `send(message, expect)` and `close()`. `first_pins` is the certificate fingerprint
    its first connection saw, for core/printer.py to keep when none is kept yet."""

    def __init__(self, printer: Printer, opener: Optional[Opener] = None) -> None:
        """Starts the thread; nothing is waited for."""
        self.printer, self.opener = printer, opener
        self._report: dict = {}
        self._replies: dict[str, dict] = {}
        self._outbox: queue_module.Queue = queue_module.Queue()
        self._lock = threading.Condition()
        self._stop = threading.Event()
        self.connected = False
        self.failed = False  # a connection has failed since the last one that worked
        self.problem = "Connecting to the printer…"
        self.first_pin = ""
        self._thread = threading.Thread(target=self._run, name=f"printer-link-{printer.serial[-4:]}", daemon=True)
        self._thread.start()

    # -------------------------------------------------------------- the thread

    def _opening(self, host, port, timeout, printer):
        """Opens the connection and notes the certificate it showed."""
        sock = (self.opener or _open)(host, port, timeout, printer)
        self.first_pin = self.first_pin or fingerprint(sock)
        return sock

    def _run(self) -> None:
        """Connects, reads and sends until closed, reconnecting after a wait that grows to a minute."""
        wait = 2.0
        while not self._stop.is_set():
            session = None
            try:
                session = _session(self.printer, self._opening)
                with self._lock:
                    self.connected, self.failed, self.problem = True, False, ""
                    self._report = {}
                session.publish(self._topic, {"pushing": {"sequence_id": _seq(), "command": "pushall"}})
                pinged = time.monotonic()
                wait = 2.0
                while not self._stop.is_set():
                    self._drain(session)
                    got = session.poll(0.25)
                    if got is not None:
                        self._take(*got)
                    if time.monotonic() - pinged > PING_EVERY:
                        session.sock.sendall(PINGREQ)
                        pinged = time.monotonic()
            except (PrinterError, OSError, ssl.SSLError, struct.error, ValueError) as problem:
                with self._lock:
                    self.connected, self.failed = False, True
                    self.problem = str(problem) if isinstance(problem, PrinterError) else \
                        f"I lost touch with the printer at {self.printer.host}."
                    self._lock.notify_all()
            except Exception:  # noqa: BLE001 - the link never dies: it says so and tries again
                log.exception("The printer link failed")
                with self._lock:
                    self.connected, self.failed = False, True
                    self.problem = "Something went wrong talking to the printer."
            finally:
                if session is not None:
                    session.bye()
            if self._stop.wait(wait):
                return
            wait = min(60.0, wait * 2)

    @property
    def _topic(self) -> str:
        """The printer's request topic."""
        return f"device/{self.printer.serial}/request"

    def _drain(self, session: Mqtt) -> None:
        """Sends what's waiting to be sent (only this thread touches the socket)."""
        while True:
            try:
                message = self._outbox.get_nowait()
            except queue_module.Empty:
                return
            session.publish(self._topic, message)

    def _take(self, kind: int, flags: int, body: bytes) -> None:
        """A packet in: a report merged, a command's reply kept by its sequence id; anything else ignored."""
        if kind != 3:
            return
        _topic, payload = parse_publish(flags, body)
        message = _json(payload)
        if message is None:
            return
        with self._lock:
            for part in message.values():
                if isinstance(part, dict) and part.get("sequence_id") is not None and "result" in part:
                    self._replies[str(part["sequence_id"])] = part
            merge(self._report, message)
            self._lock.notify_all()

    # -------------------------------------------------------------- what the rest of MIA uses

    def report(self) -> dict:
        """The merged report so far (a copy)."""
        with self._lock:
            return json.loads(json.dumps(self._report))

    def status(self) -> Status:
        """What the printer says now, from the merged report: offline with why when the link is down, connecting
        until its state has been heard."""
        with self._lock:
            connected, failed, problem = self.connected, self.failed, self.problem
            report = json.loads(json.dumps(self._report)) if connected else {}
        if not connected:
            return Status(state="offline" if failed else "connecting", problem=problem)
        return read_status(report)

    def wait_for(self, check: Callable[[Status], bool], seconds: float) -> Optional[Status]:
        """Waits until the status passes the check (returned), or the seconds pass (None)."""
        end = time.monotonic() + seconds
        with self._lock:
            while True:
                got = read_status(json.loads(json.dumps(self._report))) if self.connected else None
                if got is not None and check(got):
                    return got
                left = end - time.monotonic()
                if left <= 0:
                    return None
                self._lock.wait(left)

    def send(self, message: dict, expect: Optional[Callable[[Status], bool]] = None, seconds: float = 10.0) -> None:
        """Sends a command and waits for it to be taken: the printer's success reply to its sequence id, or its state
        passing `expect`. PrinterError for a refusal (with the printer's reason), the link being down, or nothing
        heard (most likely Developer Mode off)."""
        with self._lock:
            if not self.connected:
                raise PrinterError(self.problem or "I can't reach the printer.")
        part = next(iter(message.values()))
        sequence = _seq()
        part["sequence_id"] = sequence
        self._outbox.put(message)
        end = time.monotonic() + seconds
        with self._lock:
            while True:
                reply = self._replies.pop(sequence, None)
                if reply is not None:
                    result = str(reply.get("result", "")).lower()
                    if result in ("success", "ok", ""):
                        return
                    reason = str(reply.get("reason") or reply.get("err_code") or result)
                    raise PrinterError(f"The printer said no ({reason}). {DEVELOPER_MODE}"
                                       if "verif" in reason.lower() or "auth" in reason.lower() or "permission" in
                                       reason.lower() else f"The printer said no: {reason}.")
                if expect is not None and self.connected and expect(read_status(json.loads(json.dumps(self._report)))):
                    return
                if not self.connected:
                    raise PrinterError(self.problem or "I lost touch with the printer.")
                left = end - time.monotonic()
                if left <= 0:
                    raise PrinterError(DEVELOPER_MODE)
                self._lock.wait(left)

    def close(self) -> None:
        """Stops the thread (the session says goodbye)."""
        self._stop.set()


_links: dict[tuple, Link] = {}
_links_lock = threading.Lock()


def _key(printer: Printer, opener) -> tuple:
    """Pure logic. What makes a link the same: the printer's address, serial, code and pins, and what opens it (a
    bound method's owner, since each access makes a new bound method)."""
    return (printer.host, printer.serial, printer.access_code, json.dumps(printer.pins, sort_keys=True),
            getattr(opener, "__self__", opener))


def link_for(printer: Printer, opener: Optional[Opener] = None) -> Link:
    """The printer's link, started the first time it's asked for; a printer set up differently gets a new one."""
    key = _key(printer, opener)
    with _links_lock:
        found = _links.get(key)
        if found is None:
            for other_key in [k for k in _links if k[1] == printer.serial or k[0] == printer.host]:
                _links.pop(other_key).close()
            found = _links[key] = Link(printer, opener)
        return found


def close_links() -> None:
    """Closes every printer link (a printer set up again or forgotten)."""
    with _links_lock:
        for link in _links.values():
            link.close()
        _links.clear()


_sequence = 0
_sequence_lock = threading.Lock()


def _seq() -> str:
    """The next command's sequence id, as the printer wants it (a string)."""
    global _sequence
    with _sequence_lock:
        _sequence += 1
        return str(_sequence)


def report(printer: Printer, opener: Optional[Opener] = None, seconds: float = 6.0) -> dict:
    """One full report on a short-lived session (the Test on setup): a pushall, and what comes back merged until the
    state and temperatures have come. PrinterError when it can't be reached or never says its state."""
    session = _session(printer, opener)
    known: dict = {}
    try:
        session.publish(f"device/{printer.serial}/request", {"pushing": {"sequence_id": _seq(), "command": "pushall"}})
        for _topic, message in session.messages(seconds):
            merge(known, message)
            p = known.get("print") if isinstance(known.get("print"), dict) else {}
            if "gcode_state" in p and "nozzle_temper" in p:
                break
    except (OSError, ssl.SSLError) as problem:
        raise PrinterError(f"The printer at {printer.host} stopped answering.") from problem
    finally:
        session.bye()
    if "gcode_state" not in (known.get("print") if isinstance(known.get("print"), dict) else {}):
        raise PrinterError("The printer connected but never said what it's doing: is LAN Only mode on, and is the "
                           "serial number right?")
    return known


def status(printer: Optional[Printer], opener: Optional[Opener] = None) -> Status:
    """What the printer says now, from its link; never raises: not set up, unreachable or anything going wrong is said
    as offline with the problem."""
    if printer is None:
        return Status(state="offline", problem="No printer is set up yet: add it on the Printer page.")
    try:
        return link_for(printer, opener).status()
    except Exception as problem:  # noqa: BLE001 - a status read never breaks a page or a check
        log.exception("Couldn't read the printer's status")
        return Status(state="offline", problem=str(problem) or "I can't read the printer.")


def command(printer: Printer, what: str, value: str = "", opener: Optional[Opener] = None) -> None:
    """Sends one command through the link and waits for the printer to take it (`Link.send`): pause, resume, stop,
    light ("on"/"off") or speed (silent, standard, sport, ludicrous). ValueError for one it doesn't know; PrinterError
    when it isn't taken."""
    if what in ("pause", "resume", "stop"):
        message = {"print": {"command": what, "param": ""}}
        expect = {"pause": lambda s: s.state == "paused", "resume": lambda s: s.state == "printing",
                  "stop": lambda s: s.state in ("failed", "idle", "finished")}[what]
    elif what == "light":
        if value not in ("on", "off"):
            raise ValueError("The light is on or off.")
        message = {"system": {"command": "ledctrl", "led_node": "chamber_light", "led_mode": value,
                              "led_on_time": 500, "led_off_time": 500, "loop_times": 0, "interval_time": 0}}
        expect = lambda s: s.light == (value == "on")  # noqa: E731
    elif what == "speed":
        if value not in SPEEDS:
            raise ValueError("The speed is silent, standard, sport or ludicrous.")
        message = {"print": {"command": "print_speed", "param": SPEEDS[value]}}
        expect = lambda s: s.speed == value  # noqa: E731
    else:
        raise ValueError(f"I don't know the printer command {what!r}.")
    link_for(printer, opener).send(message, expect)


# ------------------------------------------------------------------ putting a print on the card, and starting it


class _ImplicitFTPS(ftplib.FTP_TLS):
    """FTPS the way the printer speaks it: TLS from the first byte (port 990), each file's data connection resuming
    the control connection's TLS session, which the printer insists on."""

    def __init__(self, printer: Printer, opener: Optional[Opener]) -> None:
        """Keeps the printer and how to open a connection to it."""
        super().__init__(context=_tls())
        self._printer, self._opener = printer, opener

    def connect(self, host="", port=0, timeout=-999, source_address=None):  # noqa: D401 - ftplib's signature
        """Opens the control connection, TLS at once, pinned like every connection to the printer."""
        self.host, self.port = host or self._printer.host, port or FTP_PORT
        self.timeout = 15.0 if timeout == -999 else timeout
        self.sock = (self._opener or _open)(self.host, self.port, self.timeout, self._printer)
        self.af = self.sock.family
        self.file = self.sock.makefile("r", encoding=self.encoding)
        self.welcome = self.getresp()
        return self.welcome

    def ntransfercmd(self, cmd, rest=None):
        """A data connection wrapped in TLS that resumes the control connection's session."""
        conn, size = ftplib.FTP.ntransfercmd(self, cmd, rest)
        if self._prot_p and isinstance(self.sock, ssl.SSLSocket):
            conn = self.context.wrap_socket(conn, server_hostname=self.host, session=self.sock.session)
        return conn, size

    def put(self, name: str, data: bytes) -> None:
        """Stores a file: the data sent and the connection closed without TLS's goodbye (the printer's FTP server
        never answers it, so ftplib's storbinary would wait it out), then the server's own reply read."""
        self.voidcmd("TYPE I")
        conn = self.transfercmd(f"STOR {name}")
        try:
            conn.sendall(data)
        finally:
            conn.close()
        self.voidresp()


Uploader = Callable[[Printer, str, bytes], None]


def ftps_upload(printer: Printer, name: str, data: bytes, opener: Optional[Opener] = None) -> None:
    """Puts a file on the printer's card over implicit FTPS (PrinterError when it can't)."""
    ftp = _ImplicitFTPS(printer, opener)
    try:
        ftp.connect()
        ftp.login(USER, printer.access_code)
        ftp.prot_p()
        ftp.put(name, data)
    except ftplib.error_perm as problem:
        raise PrinterError(f"The printer wouldn't take the file: {problem}") from problem
    except (OSError, ssl.SSLError, ftplib.Error) as problem:
        raise PrinterError(f"I couldn't put the file on the printer at {printer.host}: is its card in?") from problem
    finally:
        try:
            ftp.close()
        except Exception:  # noqa: BLE001 - closing never hides what went wrong
            pass


def card_name(path: Path) -> str:
    """Pure logic. A file's name on the printer's card: its own name, kept to letters, digits, dashes, dots and
    underscores (spaces become dashes), ending .3mf."""
    stem = "".join(c if c.isalnum() or c in "-_." else "-" for c in path.stem).strip("-.") or "print"
    return f"{stem[:60]}.3mf"


def start(printer: Printer, path: Path, name: str = "", plate: int = 1, opener: Optional[Opener] = None,
          uploader: Optional[Uploader] = None) -> str:
    """Puts a sliced project (.3mf) on the card and starts it: plate `plate`, bed levelling on, from the AMS tray the
    printer has in use (else the external spool). Waits until the printer has left idle (up to 30 seconds). Returns
    the file's name on the card. ValueError for a file that isn't a sliced .3mf; PrinterError when the printer is
    busy, can't take it, or doesn't start."""
    path = Path(path)
    if path.suffix.lower() != ".3mf" or not path.exists():
        raise ValueError("A print starts from a sliced project (.3mf): slice it first.")
    data = path.read_bytes()
    if f"Metadata/plate_{plate}.gcode".encode() not in data:
        raise ValueError(f"{path.name} has no sliced plate {plate}: slice it in Bambu Studio or ask me to slice it.")
    link = link_for(printer, opener)
    now = link.status()
    if now.state not in FREE:
        raise PrinterError(f"The printer isn't free ({now.state}{': ' + now.problem if now.problem else ''}).")
    on_card = card_name(path)
    (uploader or (lambda p, n, d: ftps_upload(p, n, d, opener)))(printer, on_card, data)
    tray = tray_in_use(link.report())
    message = {"print": {"command": "project_file", "param": f"Metadata/plate_{plate}.gcode",
                         "project_id": "0", "profile_id": "0", "task_id": "0", "subtask_id": "0",
                         "subtask_name": name or path.stem, "url": f"file:///sdcard/{on_card}", "md5": "",
                         "timelapse": False, "bed_type": "auto", "bed_levelling": True, "flow_cali": False,
                         "vibration_cali": False, "layer_inspect": False, "use_ams": tray is not None,
                         "ams_mapping": [tray] if tray is not None else []}}
    link.send(message, expect=lambda s: s.state in ("preparing", "printing"), seconds=30.0)
    return on_card


# ------------------------------------------------------------------ the camera


def camera_hello(access_code: str) -> bytes:
    """Pure logic. The camera's 80-byte hello: four little-endian words (0x40, 0x3000, 0, 0), then the user and the
    access code, each padded to 32 bytes."""
    return (struct.pack("<IIII", 0x40, 0x3000, 0, 0) + USER.encode().ljust(32, b"\0")
            + access_code.encode("utf-8")[:32].ljust(32, b"\0"))


def snapshot(printer: Printer, opener: Optional[Opener] = None, timeout: float = 4.0) -> bytes:
    """One frame from the printer's camera, as JPEG bytes. PrinterError when it can't be had."""
    try:
        sock = (opener or _open)(printer.host, CAMERA_PORT, timeout, printer)
    except PrinterError:
        raise
    except (OSError, ssl.SSLError) as problem:
        raise PrinterError(f"I can't reach the printer's camera at {printer.host}.") from problem
    try:
        sock.settimeout(timeout)
        sock.sendall(camera_hello(printer.access_code))
        header = _exact(sock, 16)
        size = int.from_bytes(header[:4], "little")
        if not 0 < size < 8_000_000:
            raise PrinterError("The camera sent a frame size that makes no sense: check the access code.")
        frame = _exact(sock, size)
    except (OSError, ssl.SSLError) as problem:
        raise PrinterError("The printer's camera stopped answering.") from problem
    finally:
        try:
            sock.close()
        except OSError:
            pass
    if not (frame.startswith(b"\xff\xd8") and frame.rstrip(b"\0").endswith(b"\xff\xd9")):
        raise PrinterError("The camera's frame wasn't a picture.")
    return frame


# ------------------------------------------------------------------ setting it up


def test(printer: Printer, opener: Optional[Opener] = None) -> tuple[Status, str]:
    """Connects once to check the address, serial and access code: (its status, the MQTT certificate's fingerprint,
    "" for none). PrinterError when it can't be reached, turns the code down or never says its state."""
    seen = {}

    def keeping(host, port, timeout, p):
        sock = (opener or _open)(host, port, timeout, p)
        seen["fingerprint"] = fingerprint(sock)
        return sock

    got = read_status(report(printer, keeping))
    return got, seen.get("fingerprint", "")
