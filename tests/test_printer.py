"""
tests.test_printer
====================

His Bambu printer (core/bambu.py, core/printer.py, core/assistant_printer_actions.py; docs/future/PRINT_BUSINESS_PLAN.md
step 1), end to end against the simulated P1P (core/bambu_sim.py), which speaks the printer's own protocol over a
socket pair: nothing here reaches a network. With the Fable review's cases: a state never read is never idle, a
refused command is said (Developer Mode), nothing that reaches the printer offers Undo, a moment offline loses no
finish, a stop at the printer isn't a failure, the access code never goes to another address on its own.
"""

from __future__ import annotations

import time
import zipfile
from datetime import datetime, timedelta
from types import SimpleNamespace

import pytest

from core import bambu, bambu_sim, printer

SLICE_INFO = ('<?xml version="1.0" encoding="UTF-8"?><config><plate><metadata key="index" value="1"/>'
              '<metadata key="prediction" value="7500"/><metadata key="weight" value="34.62"/></plate></config>')


def _until(check, seconds: float = 5.0) -> bool:
    """Waits for the simulator's and the link's threads to catch up."""
    end = time.monotonic() + seconds
    while time.monotonic() < end:
        if check():
            return True
        time.sleep(0.02)
    return check()


def _sliced(path, info: bool = True):
    """A sliced project as Bambu Studio writes one: its plate's G-code, and its slice info."""
    path.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(path, "w") as project:
        project.writestr("Metadata/plate_1.gcode", "G28\n")
        if info:
            project.writestr("Metadata/slice_info.config", SLICE_INFO)
    return path


@pytest.fixture(autouse=True)
def _links_closed():
    """Every printer link a test started is closed after it."""
    yield
    bambu.close_links()


@pytest.fixture
def shop(tmp_path):
    """A context with a simulated P1P, its own device folder and prints folder, and notifications collected."""
    sim = bambu_sim.SimulatedP1P()
    said = []
    context = SimpleNamespace(device_dir=tmp_path / "device", home_dir=tmp_path / "home", printer_opener=sim.opener,
                              printer_uploader=sim.receive,
                              notifications=SimpleNamespace(notify=lambda **kw: said.append(kw)))
    context.device_dir.mkdir()
    context.sim, context.said = sim, said
    return context


def _set_up(shop, wait: bool = True):
    """His printer set up against the simulator, its link connected and its state heard."""
    said = printer.setup(shop, "P1P", "192.168.1.50", shop.sim.serial, shop.sim.access_code)
    if wait:
        assert _until(lambda: printer.status(shop).state not in ("connecting", "offline")), printer.status(shop)
    return said


def _state(shop, state: str) -> bool:
    """Waits until the link reads this state."""
    return _until(lambda: printer.status(shop).state == state)


def test_the_mqtt_packets_are_what_the_protocol_says():
    assert bambu._varint(0) == b"\x00" and bambu._varint(127) == b"\x7f" and bambu._varint(321) == b"\xc1\x02"
    packet = bambu.connect_packet("mia", "bblp", "12345678")
    assert packet[0] == 0x10 and packet[2:8] == b"\x00\x04MQTT" and packet[8] == 4 and packet[9] == 0b11000010
    assert bambu_sim._connect_password(packet[2:]) == "12345678"
    topic, payload = bambu.parse_publish(0, bambu.publish_packet("device/X/report", b"{}")[2:])
    assert (topic, payload) == ("device/X/report", b"{}")
    assert bambu.camera_hello("abc")[:16] == b"\x40\x00\x00\x00\x00\x30\x00\x00" + b"\x00" * 8
    assert len(bambu.camera_hello("abc")) == 80
    with pytest.raises(bambu.PrinterError):
        bambu.parse_publish(0, b"\x00\x09short")


def test_a_report_reads_as_its_status_and_a_report_without_a_state_is_never_idle():
    known = {}
    bambu.merge(known, {"print": {"gcode_state": "RUNNING", "mc_percent": 10, "nozzle_temper": 219.6}})
    bambu.merge(known, {"print": {"mc_percent": 42, "layer_num": 21, "total_layer_num": 50, "bed_temper": 55,
                                  "hms": [{"attr": 0x03001000, "code": 0x00020001}], "spd_lvl": 3}})
    bambu.merge(known, None)  # a payload that isn't an object changes nothing
    got = bambu.read_status(known)
    assert (got.state, got.percent, got.layer, got.layers, got.speed) == ("printing", 42, 21, 50, "sport")
    assert got.errors == ["HMS_0300_1000_0002_0001"]
    ams = {"tray_now": "5", "ams": [{"id": "1", "tray": [{"id": "1", "tray_type": "PETG", "tray_color": "FF0000FF"}]}]}
    assert bambu.read_status({"print": {"gcode_state": "IDLE", "ams": ams}}).spool == "PETG, #FF0000"
    assert bambu.tray_in_use({"print": {"ams": ams}}) == 5
    assert bambu.read_status({"print": {"nozzle_temper": 30}}).state == "connecting"  # no state heard: not idle
    weird = bambu.read_status({"print": {"gcode_state": "RUNNING", "mc_percent": "inf", "hms": [{"attr": "x"}]}})
    assert weird.percent is None and weird.errors == []
    stopped = bambu.read_status({"print": {"gcode_state": "FAILED", "print_error": bambu.CANCELLED}})
    assert stopped.stopped_here and printer.say_status(stopped) == "The print was stopped."


def test_set_up_it_connects_keeps_the_code_sealed_away_from_the_page_and_says_what_it_found(shop):
    said = _set_up(shop)
    assert said.startswith("Connected to P1P: It's idle.") and "Loaded: PLA, #FFFFFF." in said
    page = printer.page(shop)
    assert "access_code" not in page["printer"] and page["printer"]["has_code"] and page["free"]
    assert printer.the_printer(shop).access_code == shop.sim.access_code
    assert "access_code" not in repr(printer.the_printer(shop))
    from core import at_rest

    assert "printers.json" in at_rest.SEALED


def test_the_access_code_never_goes_off_his_network_or_to_a_new_address_on_its_own(shop):
    _set_up(shop)
    for host in ("http://x/", "8.8.8.8", "printer.example.com"):
        with pytest.raises(ValueError, match="your own network"):
            printer.setup(shop, "P1P", host, shop.sim.serial, "12345678")
    with pytest.raises(ValueError, match="type the access code again"):  # moved, with no certificate kept to check
        printer.setup(shop, "P1P", "192.168.1.77", shop.sim.serial, "")
    with pytest.raises(ValueError, match="Type the access code"):  # another printer
        printer.setup(shop, "P1P", "192.168.1.50", "01S00OTHER0001", "")
    assert printer.setup(shop, "P1P", "192.168.1.50", shop.sim.serial, "").startswith("Connected")  # same: kept
    assert printer.local_address("p1p.local") and printer.local_address("10.0.0.9")


def test_a_wrong_access_code_is_said_and_the_printer_kept_for_later(shop):
    said = printer.setup(shop, "P1P", "192.168.1.50", shop.sim.serial, "wrong123")
    assert "turned down the access code" in said and printer.the_printer(shop) is not None
    assert _state(shop, "offline") and "turned down" in printer.status(shop).problem


def test_a_different_certificate_on_a_pinned_port_is_refused_and_so_is_none(monkeypatch):
    kept = bambu.Printer("printer", "P1P", "10.0.0.5", "SERIAL01", "12345678", pins={"8883": "aa" * 32})

    class Shown:
        def __init__(self, der):
            self.der = der

        def getpeercert(self, binary_form=False):
            return self.der

        def close(self):
            pass

    for der in (b"another device", None):
        monkeypatch.setattr(bambu, "_tls", lambda der=der: SimpleNamespace(wrap_socket=lambda raw, **k: Shown(der)))
        monkeypatch.setattr(bambu.socket, "create_connection", lambda *a, **k: Shown(None))
        with pytest.raises(bambu.PrinterError, match="certificate changed"):
            bambu._open("10.0.0.5", 8883, 1, kept)
    assert bambu._open("10.0.0.5", 6000, 1, kept) is not None  # a port with nothing kept yet is let through


def test_his_sliced_files_are_listed_with_time_and_grams_and_nothing_outside_the_folder_starts(shop, tmp_path):
    _sliced(printer.prints_folder(shop) / "soil-box" / "soil-box_plate_1.3mf")
    _sliced(printer.prints_folder(shop) / "bare.3mf", info=False)
    (printer.prints_folder(shop) / "not-sliced.3mf").write_bytes(b"PK")  # not a sliced project: skipped
    files = printer.print_files(shop)
    assert {f["name"] for f in files} == {"soil-box", "bare"}
    box = next(f for f in files if f["name"] == "soil-box")
    assert (box["seconds"], box["grams"], box["time"]) == (7500, 34.6, "2 h 5 min")
    assert printer.file_named(shop, "the soil box")["id"] == "soil-box/soil-box_plate_1.3mf"
    _sliced(tmp_path / "elsewhere.3mf")
    with pytest.raises(ValueError):
        printer.file_path(shop, "../../elsewhere.3mf")


def test_printing_is_his_yes_then_pause_resume_stop_and_the_light_reach_the_printer(shop):
    from core.actions import ACTION_TYPES, ActionError

    _set_up(shop)
    _sliced(printer.prints_folder(shop) / "bracket.3mf")
    sentence = ACTION_TYPES["printer.print"].describe(shop, {"file": "bracket.3mf"})
    assert sentence == ("Start \"bracket\" on P1P (about 2 h 5 min, 34.6 g of filament). The plate must be clear and "
                        "the filament loaded.")
    assert ACTION_TYPES["printer.print"].execute(shop, {"file": "bracket"}).startswith("Started \"bracket\"")
    assert "bracket.3mf" in shop.sim.card and printer.status(shop).state == "printing"  # taken before it said so
    with pytest.raises(ActionError, match="isn't free"):
        ACTION_TYPES["printer.print"].describe(shop, {"file": "bracket"})
    shop.sim.advance(40)
    assert ACTION_TYPES["printer.pause"].execute(shop, {}) == "Paused."
    assert printer.status(shop).state == "paused"
    with pytest.raises(ActionError, match="nothing to pause"):
        ACTION_TYPES["printer.pause"].describe(shop, {})
    ACTION_TYPES["printer.resume"].execute(shop, {})
    ACTION_TYPES["printer.light"].execute(shop, {"on": False})
    assert printer.status(shop).light is False
    ACTION_TYPES["printer.stop"].execute(shop, {})
    assert printer.status(shop).state == "failed"


def test_a_refused_command_is_said_with_developer_mode_and_a_start_the_printer_never_takes_too(shop):
    from core.actions import ACTION_TYPES, ActionError

    _set_up(shop)
    _sliced(printer.prints_folder(shop) / "bracket.3mf")
    shop.sim.developer_mode = False
    with pytest.raises(ActionError, match="Developer Mode"):
        ACTION_TYPES["printer.print"].execute(shop, {"file": "bracket"})
    shop.sim.developer_mode, shop.sim.answers = True, False  # no reply at all: the state moving is enough
    assert ACTION_TYPES["printer.print"].execute(shop, {"file": "bracket"}).startswith("Started")


def test_nothing_that_reaches_the_printer_offers_undo(shop):
    from core.actions import ActionCenter
    from core.undo_log import UndoLog

    shop.undo, center = UndoLog(), ActionCenter()
    _set_up(shop)
    _sliced(printer.prints_folder(shop) / "bracket.3mf")
    card = center.propose(shop, "printer.print", {"file": "bracket"})
    done = center.approve(shop, card.proposal_id)
    assert done.status == "executed" and not done.as_dict()["undoable"]
    card = center.propose(shop, "printer.stop", {})
    assert not center.approve(shop, card.proposal_id).as_dict()["undoable"]


def test_the_watch_says_a_finish_and_a_pause_at_the_printer_never_what_he_asked(shop):
    from core.actions import ACTION_TYPES

    _set_up(shop)
    _sliced(printer.prints_folder(shop) / "bracket.3mf")
    t = datetime(2026, 11, 30, 9)
    printer.watch(shop, t)
    ACTION_TYPES["printer.print"].execute(shop, {"file": "bracket"})
    assert printer.watch(shop, t + timedelta(minutes=1)) == []  # printing, as he started it
    shop.sim.run_out()
    _state(shop, "paused")
    said = printer.watch(shop, t + timedelta(minutes=2))
    assert said and "paused \"bracket\" (print error 0x07008011)" in said[0]
    shop.sim._change(gcode_state="RUNNING", print_error=0)
    _state(shop, "printing")
    printer.watch(shop, t + timedelta(minutes=3))
    shop.sim._change(gcode_state="PAUSE")
    _state(shop, "paused")
    assert printer.watch(shop, t + timedelta(minutes=4)) == ["\"bracket\" was paused at the printer."]
    shop.sim._change(gcode_state="RUNNING")
    _state(shop, "printing")
    printer.watch(shop, t + timedelta(minutes=5))
    shop.sim.finish()
    _state(shop, "finished")
    said = printer.watch(shop, t + timedelta(minutes=6))
    assert said == ["\"bracket\" finished. Clear the plate before the next print."]
    assert shop.said[-1]["title"] == "Print finished" and shop.said[-1]["source"] == "printer"
    assert (shop.device_dir / "printer" / "latest.jpg").exists()  # a camera frame kept beside it


def test_a_moment_offline_loses_no_finish_and_only_three_quiet_looks_are_said(shop, monkeypatch):
    from core.actions import ACTION_TYPES

    _set_up(shop)
    _sliced(printer.prints_folder(shop) / "bracket.3mf")
    t = datetime(2026, 11, 30, 9)
    ACTION_TYPES["printer.print"].execute(shop, {"file": "bracket"})
    printer.watch(shop, t)
    real = printer.status
    monkeypatch.setattr(printer, "status", lambda c: bambu.Status(state="offline", problem="Wi-Fi dropped"))
    assert printer.watch(shop, t + timedelta(minutes=1)) == []
    assert printer.watch(shop, t + timedelta(minutes=2)) == []
    said = printer.watch(shop, t + timedelta(minutes=3))
    assert said and said[0].startswith("I've lost touch with the printer while it was printing \"bracket\"")
    assert printer.watch(shop, t + timedelta(minutes=4)) == []  # said once
    monkeypatch.setattr(printer, "status", real)
    shop.sim.finish()
    _state(shop, "finished")
    assert printer.watch(shop, t + timedelta(minutes=5)) == ["\"bracket\" finished. Clear the plate before the next "
                                                             "print."]


def test_a_stop_he_asked_for_isnt_said_back_and_one_at_the_printer_is_said_as_stopped(shop):
    from core.actions import ACTION_TYPES

    _set_up(shop)
    _sliced(printer.prints_folder(shop) / "bracket.3mf")
    now = datetime.now()
    ACTION_TYPES["printer.print"].execute(shop, {"file": "bracket"})
    printer.watch(shop, now)
    ACTION_TYPES["printer.stop"].execute(shop, {})
    assert printer.watch(shop, now + timedelta(minutes=1)) == []
    printer._asked.clear()
    shop.sim._change(gcode_state="IDLE", print_error=0)
    _state(shop, "idle")
    printer.watch(shop, now + timedelta(minutes=2))
    ACTION_TYPES["printer.print"].execute(shop, {"file": "bracket"})
    printer._asked.clear()
    printer.watch(shop, now + timedelta(minutes=3))
    shop.sim._change(gcode_state="FAILED", print_error=bambu_sim.CANCELLED)  # stopped on the printer's own screen
    _state(shop, "failed")
    assert printer.watch(shop, now + timedelta(minutes=4)) == ["\"bracket\" was stopped at the printer."]


def test_no_printer_is_said_plainly_and_forgetting_it_leaves_no_copy(shop):
    from core.assistant_printer_actions import _printer_status
    from core.atomic_write import prev_path

    assert "No printer is set up yet" in _printer_status(shop, {})
    assert printer.watch(shop) == [] and printer.page(shop)["status"]["state"] == "offline"
    _set_up(shop, wait=False)
    prev_path(printer.printers_path(shop)).write_text("old copy")
    assert printer.forget(shop) == "Your printer is forgotten, its access code with it."
    assert not prev_path(printer.printers_path(shop)).exists() and printer.the_printer(shop) is None


def test_by_voice_the_status_files_a_card_to_print_and_pause_at_once(shop):
    from core.actions import ActionCenter
    from core.assistant_printer_actions import _print_files, _printer_control, _printer_print, _printer_status

    shop.actions = ActionCenter()
    _set_up(shop)
    _sliced(printer.prints_folder(shop) / "soil box.3mf")
    assert _printer_status(shop, {}).startswith("It's idle.")
    assert _print_files(shop, {}) == "Ready to print: soil box (2 h 5 min, 34.6 g)."
    said = _printer_print(shop, {"file": "the soil box"})
    assert said.startswith("Start \"soil box\" on P1P") and "waiting for your yes" in said
    assert shop.sim.state["gcode_state"] == "IDLE"  # nothing printed on the model's say-so
    assert "I don't see a print file called a dragon" in _printer_print(shop, {"file": "a dragon"})
    assert "nothing to pause" in _printer_control(shop, {"what": "pause"})


def test_the_camera_frame_is_a_picture_and_a_wrong_code_gets_none(shop):
    _set_up(shop)
    path = printer.take_snapshot(shop)
    assert path is not None and path.read_bytes().startswith(b"\xff\xd8")
    bad = bambu.Printer("printer", "P1P", "h", shop.sim.serial, "nope1234")
    with pytest.raises(bambu.PrinterError):
        bambu.snapshot(bad, shop.sim.opener)
