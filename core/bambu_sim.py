"""
core.bambu_sim
================

A Bambu Lab P1P that lives in a test (docs/future/PRINT_BUSINESS_PLAN.md step 1): it speaks the printer's own local
protocol (core/bambu.py) over a socket pair, so the real client code runs end to end with no printer and no network.

- **MQTT**: checks the CONNECT's user and access code (a wrong code gets return code 5, as the printer does),
  acknowledges a SUBSCRIBE and a ping, answers `pushall` with the full report, a command with its reply (its sequence id
  and result) and the changed fields only, the way a P1P sends just what changed. With `developer_mode` off it refuses
  every command, as newer firmware refuses another program's; with `answers` off it sends no replies. It knows pause, resume, stop (the print ends FAILED with the cancelled code, as the
  printer reports a print stopped by hand), the light, the speed and `project_file` (only for a file it was given).
- **The card**: `receive` stands in for FTPS (core/bambu.start takes an `uploader`), keeping the file by name.
- **The camera**: checks the 80-byte hello and sends one JPEG frame after its 16-byte header.
- **The print going on** is moved by the test: `advance(percent)`, `finish()`, `fail(hms)`, `run_out()`.

`opener` is what core/bambu's functions take: (host, port, timeout, printer) gives the client's end of a socket pair,
with a thread serving the other end for that one connection. It's in core/ so the Printer page can be shown working
before the real printer is reachable (a demo), and never touches a network.
"""

from __future__ import annotations

import json
import socket
import struct
import threading

from core import bambu

CANCELLED = 0x0300400C  # the print error a P1P reports for a print stopped by hand
JPEG = b"\xff\xd8\xff\xe0" + b"\x00\x10JFIF\x00" + b"\x00" * 40 + b"\xff\xd9"


class SimulatedP1P:
    """One simulated printer: its serial, access code, what's on its card and its report (see the module
    docstring)."""

    def __init__(self, serial: str = "01S00SIMULATED", access_code: str = "12345678") -> None:
        """An idle printer, PLA on the external spool, the light on, at standard speed."""
        self.serial, self.access_code = serial, access_code
        self.card: dict[str, bytes] = {}
        self.commands: list[dict] = []
        self.connections = 0
        self.developer_mode = True  # off: commands are refused, as newer firmware refuses other programs' commands
        self.answers = True  # off: commands get no reply (some firmware only changes its state)
        self.lock = threading.Lock()
        self.state = {"gcode_state": "IDLE", "mc_percent": 0, "mc_remaining_time": 0, "layer_num": 0,
                      "total_layer_num": 0, "subtask_name": "", "gcode_file": "", "nozzle_temper": 24.0,
                      "nozzle_target_temper": 0.0, "bed_temper": 23.0, "bed_target_temper": 0.0, "print_error": 0,
                      "hms": [], "spd_lvl": 2, "lights_report": [{"node": "chamber_light", "mode": "on"}],
                      "vt_tray": {"id": "254", "tray_type": "PLA", "tray_color": "FFFFFFFF"},
                      "ams": {"ams": [], "tray_now": "254"}}
        self._sessions: list[socket.socket] = []

    # -------------------------------------------------------------- the print going on, moved by the test

    def _change(self, **fields) -> None:
        """Changes the report and sends just those fields to every open session, as a P1P does."""
        with self.lock:
            self.state.update(fields)
        for sock in list(self._sessions):
            try:
                self._send_report(sock, fields)
            except OSError:
                self._sessions.remove(sock)

    def advance(self, percent: int, minutes_left: int = 30) -> None:
        """The print reaches a percent."""
        layers = self.state["total_layer_num"] or 100
        self._change(mc_percent=percent, mc_remaining_time=minutes_left, layer_num=layers * percent // 100)

    def finish(self) -> None:
        """The print finishes."""
        self._change(gcode_state="FINISH", mc_percent=100, mc_remaining_time=0,
                     layer_num=self.state["total_layer_num"], nozzle_target_temper=0.0, bed_target_temper=0.0)

    def fail(self, attr: int = 0x03001000, code: int = 0x00020001) -> None:
        """The print fails with an HMS code."""
        self._change(gcode_state="FAILED", hms=[{"attr": attr, "code": code}], print_error=0x0300800A)

    def run_out(self) -> None:
        """The filament runs out: the print pauses with an error."""
        self._change(gcode_state="PAUSE", print_error=0x07008011)

    def receive(self, printer, name: str, data: bytes) -> None:
        """Stands in for FTPS: keeps a file on the card (refused for the wrong access code, as the printer would)."""
        if printer.access_code != self.access_code:
            raise bambu.PrinterError("The printer wouldn't take the file: 530 Login incorrect.")
        self.card[name] = data

    # -------------------------------------------------------------- serving a connection

    def opener(self, host: str, port: int, timeout: float, printer) -> socket.socket:
        """The client's end of a socket pair; a thread serves the other end as this printer's port would."""
        mine, theirs = socket.socketpair()
        self.connections += 1
        serve = {bambu.MQTT_PORT: self._serve_mqtt, bambu.CAMERA_PORT: self._serve_camera}.get(port)
        if serve is None:
            mine.close()
            theirs.close()
            raise OSError(f"Nothing listens on port {port} here.")
        threading.Thread(target=serve, args=(mine,), daemon=True).start()
        theirs.settimeout(timeout)
        return theirs

    def _send_report(self, sock: socket.socket, fields: dict) -> None:
        """Sends a report holding these print fields."""
        payload = json.dumps({"print": dict(fields, command="push_status")}).encode()
        sock.sendall(bambu.publish_packet(f"device/{self.serial}/report", payload))

    def _serve_mqtt(self, sock: socket.socket) -> None:
        """One MQTT session: CONNECT checked, SUBSCRIBE acknowledged, requests answered, until it's closed."""
        try:
            kind, _, body = bambu.read_packet(sock)
            if kind != 1:
                return
            password = _connect_password(body)
            if password != self.access_code:
                sock.sendall(b"\x20\x02\x00\x05")
                return
            sock.sendall(b"\x20\x02\x00\x00")
            while True:
                kind, flags, body = bambu.read_packet(sock)
                if kind == 8:  # SUBSCRIBE
                    _quietly(sock, b"\x90\x03" + body[:2] + b"\x00")
                    self._sessions.append(sock)
                elif kind == 12:
                    _quietly(sock, bambu.PINGRESP)
                elif kind == 14:
                    return
                elif kind == 3:
                    _topic, payload = bambu.parse_publish(flags, body)
                    self._request(sock, json.loads(payload))
        except (bambu.PrinterError, OSError):
            return
        finally:
            if sock in self._sessions:
                self._sessions.remove(sock)
            sock.close()

    def _request(self, sock: socket.socket, message: dict) -> None:
        """A request on the printer's request topic: pushall, a print command, the light. A command's changed report is
        sent before its answer, so a caller that returns on the answer reads the new state (a test once raced it)."""
        self.commands.append(message)
        if (message.get("pushing") or {}).get("command") == "pushall":
            with self.lock:
                full = dict(self.state)
            try:
                self._send_report(sock, full)
            except OSError:
                pass  # the client left before its answer: what it sent after is still read
            return
        print_part = message.get("print") or {}
        system = message.get("system") or {}
        what = print_part.get("command") or system.get("command")
        sequence = print_part.get("sequence_id") or system.get("sequence_id")
        if not self.developer_mode:
            self._reply(sock, "system" if system else "print", what, sequence, "failed", "auth verify failed")
            return
        if what == "pause" and self.state["gcode_state"] == "RUNNING":
            self._change(gcode_state="PAUSE")
        elif what == "resume" and self.state["gcode_state"] == "PAUSE":
            self._change(gcode_state="RUNNING", print_error=0)
        elif what == "stop" and self.state["gcode_state"] in ("RUNNING", "PAUSE", "PREPARE"):
            self._change(gcode_state="FAILED", print_error=CANCELLED)
        elif what == "ledctrl":
            self._change(lights_report=[{"node": "chamber_light", "mode": system.get("led_mode", "off")}])
        elif what == "print_speed":
            self._change(spd_lvl=int(print_part.get("param") or 2))
        elif what == "project_file":
            name = str(print_part.get("url", "")).rsplit("/", 1)[-1]
            if name in self.card:
                self._change(gcode_state="RUNNING", mc_percent=0, mc_remaining_time=60, layer_num=0,
                             total_layer_num=100, subtask_name=print_part.get("subtask_name", name),
                             gcode_file=name, nozzle_target_temper=220.0, bed_target_temper=55.0, print_error=0,
                             hms=[])
        # the changed report goes out before the answer, so whoever waits on the answer already reads the new state
        self._reply(sock, "system" if system else "print", what, sequence, "success")

    def _reply(self, sock: socket.socket, part: str, what, sequence, result: str, reason: str = "") -> None:
        """A command's reply on the report topic, as the printer sends one (its sequence id and result)."""
        if not self.answers:
            return
        body = {"command": what, "sequence_id": sequence, "result": result}
        if reason:
            body["reason"] = reason
        _quietly(sock, bambu.publish_packet(f"device/{self.serial}/report", json.dumps({part: body}).encode()))

    def _serve_camera(self, sock: socket.socket) -> None:
        """The camera: the hello checked, then one frame after its header (nothing for a wrong access code)."""
        try:
            hello = bambu._exact(sock, 80)
            if hello != bambu.camera_hello(self.access_code):
                return
            sock.sendall(struct.pack("<IIII", len(JPEG), 0, 1, 0) + JPEG)
        except (bambu.PrinterError, OSError):
            return
        finally:
            sock.close()


def _quietly(sock: socket.socket, data: bytes) -> None:
    """Sends an acknowledgement, ignoring a client that already left (a real printer still reads what it was sent
    before the client closed, so the simulator goes on reading too)."""
    try:
        sock.sendall(data)
    except OSError:
        pass


def _connect_password(body: bytes) -> str:
    """Pure logic. The password in a CONNECT's body (protocol name, level, flags, keepalive, then the client id, user
    and password, each a length-prefixed string)."""
    at = 2 + struct.unpack("!H", body[:2])[0] + 4  # the protocol name, then level, flags and keepalive
    values = []
    while at < len(body):
        size = struct.unpack("!H", body[at:at + 2])[0]
        values.append(body[at + 2:at + 2 + size].decode("utf-8", "replace"))
        at += 2 + size
    return values[2] if len(values) > 2 else ""
