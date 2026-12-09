"""
tests.test_system_helper
==========================

FW-06 (PoC 5; DEC-0194, REQ-ARC-010, REQ-AGT-024, REQ-SEC-022): MIA changes the system only through her helper's three
fixed operations, each confirmed twice (her card, then his password in polkit's dialog). Checked here, on any
machine: the helper's own rules refuse anything but its operations and their listed arguments; MIA's side builds only
those calls and runs no shell; both sides hold the same lists; each kind needs his approval and reaches the system;
the policy asks his password every time; on the portable drive (DEC-0308) only the PC's own disks open, never
her drive, a removable one or a BitLocker one, read-only unless writing was approved, and only by his card; only
root owns the name; it starts on demand and leaves when idle; the image
installs it all; and her session runs the agent that shows the dialog. The VM test (mia-os-vm.yml) calls it for real.
"""
import importlib.machinery
import importlib.util
import json
import re
import xml.etree.ElementTree as ET
from pathlib import Path
from types import SimpleNamespace

import pytest

from core import system_helper as client
from core.actions import ACTION_TYPES, ActionError, Refused, Unavailable

ROOT = Path(__file__).resolve().parent.parent
FILES = ROOT / "os" / "files"


def _helper():
    """The helper script as a module (its D-Bus part is only imported when it runs)."""
    loader = importlib.machinery.SourceFileLoader("mia_system_helper", str(FILES / "mia-system-helper"))
    spec = importlib.util.spec_from_loader(loader.name, loader)
    module = importlib.util.module_from_spec(spec)
    loader.exec_module(module)
    return module


def test_the_helper_does_only_its_three_operations_with_only_their_listed_arguments():
    """A8: anything else is refused by the helper's own rules, before polkit is asked."""
    helper = _helper()
    assert helper.check("RestartUnit", ("ollama.service",)) == "org.mia.system1.restart-unit"
    assert helper.check("Power", ("reboot",)) == "org.mia.system1.power"
    assert helper.check("ApplyUpdate", ()) == "org.mia.system1.apply-update"
    for method, args in [("RestartUnit", ("sshd.service",)), ("RestartUnit", ("ollama.service; rm -rf /",)),
                         ("Power", ("halt",)), ("Power", ()), ("ApplyUpdate", ("now",)), ("Format", ("x",)),
                         ("RestartUnit", (1,))]:
        with pytest.raises(helper.Refused):
            helper.check(method, args)
    assert helper.staged('{"status": {"staged": {"image": "x"}}}') and not helper.staged('{"status": {"staged": null}}')
    assert not helper.staged("not json")


def test_mias_side_builds_only_those_calls_and_runs_no_shell():
    """The gdbus command is a list of fixed words with the argument as a D-Bus string; anything else never runs."""
    assert client.argv("RestartUnit", "ollama.service")[-1] == "'ollama.service'"
    assert client.argv("ApplyUpdate")[:3] == ["gdbus", "call", "--system"]
    for method, args in [("RestartUnit", ("sshd.service",)), ("Power", ("halt",)), ("ApplyUpdate", ("x",)),
                         ("Format", ())]:
        with pytest.raises(ValueError):
            client.argv(method, *args)
    source = (ROOT / "core" / "system_helper.py").read_text(encoding="utf-8")
    assert "shell=True" not in source and "os.system" not in source


def test_both_sides_hold_the_same_lists():
    """The units, power words, PC-disk modes and disk-name rule MIA asks with are exactly those the helper allows."""
    helper = _helper()
    assert set(helper.ALLOWED_UNITS) == set(client.ALLOWED_UNITS) and set(helper.POWER) == set(client.POWER)
    assert set(helper.OPERATIONS) == {"ApplyUpdate", "RestartUnit", "Power", "OpenPCDisk", "ClosePCDisk"}
    assert set(helper.PC_DISK_MODES) == set(client.PC_DISK_MODES) and helper.DEVICE.pattern == client.DEVICE.pattern


def test_a_refusal_or_no_helper_is_said_and_a_done_call_says_what_it_did(monkeypatch):
    """Refused from the dialog or the helper's rules; Unavailable off MIA OS or when it can't be reached."""
    monkeypatch.setattr(client.sys, "platform", "linux")
    no = lambda argv, **kw: SimpleNamespace(returncode=1, stdout="", stderr="GDBus.Error:org.mia.System1.Error.Refused: not authorised")  # noqa: E731
    with pytest.raises(Refused):
        client.call("RestartUnit", "ollama.service", run=no)
    gone = lambda argv, **kw: SimpleNamespace(returncode=1, stdout="", stderr="The name org.mia.System1 was not provided")  # noqa: E731
    with pytest.raises(Unavailable):
        client.call("Power", "reboot", run=gone)
    done = lambda argv, **kw: SimpleNamespace(returncode=0, stdout="('restarted ollama.service',)\n", stderr="")  # noqa: E731
    assert client.call("RestartUnit", "ollama.service", run=done) == "restarted ollama.service"
    monkeypatch.setattr(client.sys, "platform", "win32")
    with pytest.raises(Unavailable):
        client.call("ApplyUpdate", run=done)


def test_each_kind_needs_his_yes_reaches_the_system_and_checks_its_arguments():
    """act_with_approval in Settings' manifest; declared as reaching the system; a unit off the list can't be proposed."""
    from core.action_effects import effect_of

    tiers = json.loads((ROOT / "apps" / "settings" / "manifest.json").read_text(encoding="utf-8"))["capabilities"]["tiers"]
    for kind in client.SYSTEM_ACTIONS:
        assert kind in ACTION_TYPES and tiers[kind] == "act_with_approval" and effect_of(kind)[0] == "system"
    assert effect_of("system.power")[1] == "irreversible"
    with pytest.raises(ActionError):
        ACTION_TYPES["system.restart_service"].describe(None, {"unit": "sshd.service"})
    assert "password" in ACTION_TYPES["system.power"].describe(None, {"what": "reboot"})


def test_the_policy_asks_his_password_every_time_and_no_one_away_may():
    """Every operation's action: auth_self while at the desk (never kept), no for anyone else; closing a PC disk he
    opened only gives it back, so it asks no password (still only at the desk)."""
    tree = ET.parse(FILES / "org.mia.system1.policy").getroot()
    actions = {a.get("id"): a for a in tree.iter("action")}
    assert set(actions) == {"org.mia.system1." + v[0] for v in _helper().OPERATIONS.values()}
    for action in actions.values():
        d = action.find("defaults")
        at_desk = "yes" if action.get("id") == "org.mia.system1.pc-disk-close" else "auth_self"
        assert (d.findtext("allow_any"), d.findtext("allow_inactive"), d.findtext("allow_active")) == ("no", "no", at_desk)


def test_only_root_owns_the_name_it_starts_on_demand_and_the_image_installs_it_all():
    """The bus policy, the activation file, the unit, the Containerfile's copies, and her session's polkit agent."""
    conf = (FILES / "org.mia.System1.conf").read_text(encoding="utf-8")
    assert re.search(r'<policy user="root">\s*<allow own="org.mia.System1"/>', conf) and conf.count("allow own") == 1
    service = (FILES / "org.mia.System1.service").read_text(encoding="utf-8")
    assert "SystemdService=mia-system-helper.service" in service and "User=root" in service
    unit = (FILES / "mia-system-helper.service").read_text(encoding="utf-8")
    assert "Type=dbus" in unit and "BusName=org.mia.System1" in unit and "[Install]" not in unit  # never enabled: on demand
    containerfile = (ROOT / "os" / "Containerfile").read_text(encoding="utf-8")
    for name in ("mia-system-helper", "org.mia.system1.policy", "org.mia.System1.conf", "org.mia.System1.service",
                 "mia-system-helper.service"):
        assert f"COPY os/files/{name} " in containerfile, name
    assert "polkit-kde-authentication-agent-1" in (FILES / "mia-session").read_text(encoding="utf-8")
    assert _helper().IDLE_SECONDS <= 120


# ------------------------------------------------------------------ the PC's own disks (DEC-0308, the portable drive)

LSBLK = json.dumps({"blockdevices": [
    {"path": "/dev/sda", "type": "disk", "fstype": None, "rm": False, "tran": "usb", "mountpoints": [None], "children": [
        {"path": "/dev/sda4", "type": "part", "fstype": "crypto_LUKS", "mountpoints": [None], "children": [
            {"path": "/dev/mapper/root", "type": "crypt", "fstype": "btrfs", "mountpoints": ["/sysroot"]}]}]},
    {"path": "/dev/nvme0n1", "type": "disk", "fstype": None, "rm": False, "tran": "nvme", "mountpoints": [None],
     "children": [
        {"path": "/dev/nvme0n1p1", "type": "part", "fstype": "vfat", "mountpoints": [None]},
        {"path": "/dev/nvme0n1p3", "type": "part", "fstype": "ntfs", "mountpoints": [None]},
        {"path": "/dev/nvme0n1p4", "type": "part", "fstype": "BitLocker", "mountpoints": [None]}]},
    {"path": "/dev/sdb", "type": "disk", "fstype": None, "rm": True, "tran": "usb", "mountpoints": [None], "children": [
        {"path": "/dev/sdb1", "type": "part", "fstype": "exfat", "mountpoints": [None]}]},
    {"path": "/dev/sdc", "type": "disk", "fstype": "ext4", "rm": False, "tran": "sata",
     "mountpoints": ["/run/mia-pc/sdc"]},
]})


def test_the_helper_opens_only_the_pcs_own_disks_never_her_drive_a_removable_one_or_a_locked_one():
    """Decided from lsblk's listing, whatever the caller says; an already-open PC disk can be opened again."""
    helper = _helper()
    assert helper.pc_disk(LSBLK, "/dev/nvme0n1p3") == ("ntfs3", "nvme0n1p3")
    assert helper.pc_disk(LSBLK, "/dev/sdc") == ("ext4", "sdc")  # open under /run/mia-pc already: not hers
    for device, why in [("/dev/sda4", "runs from"), ("/dev/sdb1", "removable"), ("/dev/nvme0n1p4", "BitLocker"),
                        ("/dev/nvme9n1", "no /dev/nvme9n1")]:
        with pytest.raises(helper.Refused, match=why):
            helper.pc_disk(LSBLK, device)
    assert helper.check("OpenPCDisk", ("/dev/nvme0n1p3", "write")) == "org.mia.system1.pc-disk"
    assert helper.check("ClosePCDisk", ("/dev/nvme0n1p3",)) == "org.mia.system1.pc-disk-close"
    for args in [("/dev/../etc", "read"), ("/dev/sda1", "format"), ("/dev/sda1",), ("nvme0n1p3", "read")]:
        with pytest.raises(helper.Refused):
            helper.check("OpenPCDisk", args)


def test_a_pc_disk_is_mounted_read_only_unless_writing_was_approved_and_never_runs_programs():
    """ro by default, rw only for write; nosuid, nodev, noexec always; his own where the filesystem has no owners."""
    helper = _helper()
    assert helper.mount_options("ntfs3", "read", 1000, 1000) == "ro,nosuid,nodev,noexec,uid=1000,gid=1000"
    assert helper.mount_options("ext4", "write", 1000, 1000) == "rw,nosuid,nodev,noexec"


def test_opening_a_pc_disk_is_his_card_and_says_what_it_does():
    """act_with_approval; the sentence says reading or writing and that the computer asks his password."""
    card = ACTION_TYPES["system.open_pc_disk"]
    said = card.describe(None, {"device": "/dev/nvme0n1p3", "mode": "read", "label": "Windows"})
    assert "Windows (/dev/nvme0n1p3)" in said and "nothing is written" in said and "password" in said
    assert "written to this PC" in card.describe(None, {"device": "/dev/nvme0n1p3", "mode": "write"})
    for bad in [{"device": "/etc/passwd"}, {"device": "/dev/sda1", "mode": "format"}]:
        with pytest.raises(ActionError):
            card.describe(None, bad)
    assert client.argv("ClosePCDisk", "/dev/nvme0n1p3")[-1] == "'/dev/nvme0n1p3'"
