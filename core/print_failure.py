"""
core.print_failure
====================

A failure explained (docs/future/JARVIS_BRAINSTORM.md round 20): the error codes his Bambu printer raises
(core/bambu.read_status: "print error 0x0300400C", "HMS_0300_1000_0002_0001") turned into which part of the printer
it's about, how serious the printer calls it and what to check first, in code; the code itself is always said too.

How the codes are read (`explain_one`, pure logic): an HMS code's first group names the printer's module, its first
byte (`MODULES`: motion and heating, the mainboard, the AMS, the toolhead, the camera's checks); the third group the
level Bambu gives it (`LEVELS`: fatal, serious, common, info). A print error's first two bytes are the same module.
What to check (`CHECKS`) is each area's own usual causes, most likely first, never a guessed meaning for an exact
code: Bambu's wiki has one page per code, and when his offline library gains it, its words come before these.
A code from a module not listed is said plainly, with only the code.

`explain(errors)`: the sentence for all of a status's codes, "" when none can be read; used by core/printer.py where
a paused or failed print is said (the Printer page, "how's the print?", the notification).
"""

from __future__ import annotations

import re
from typing import Optional

MODULES = {
    0x03: "motion and heating (the nozzle, bed, motors and fans)",
    0x05: "the mainboard (storage, the network, the files)",
    0x07: "the AMS (feeding filament)",
    0x08: "the toolhead (the extruder and filament sensor)",
    0x0C: "the camera's print checks (first layer, spaghetti)",
}
LEVELS = {1: "a fatal error", 2: "a serious error", 3: "a common warning", 4: "a notice"}
CHECKS = {
    0x03: ("the nozzle for a clog or a blob of plastic around it", "that the bed and nozzle reached their temperature",
           "the build plate is seated on its pins and clean", "nothing blocks the toolhead's travel or the fans"),
    0x05: ("the SD card (reseat it, or try another)", "the printer's Wi-Fi signal", "the file: slice it again"),
    0x07: ("the filament for a tangle or a snapped end in the AMS", "the PTFE tube is pushed fully home at both ends",
           "the spool turns freely"),
    0x08: ("the filament reached the extruder and isn't snapped or ground down", "the nozzle for a clog",
           "the filament sensor: run a little filament through by hand"),
    0x0C: ("the plate for spaghetti or a part knocked loose", "the first layer: clean the plate, check the plate's "
           "type matches the slicer's", "the camera lens is clean"),
}

_HMS = re.compile(r"HMS_([0-9A-F]{4})_([0-9A-F]{4})_([0-9A-F]{4})_([0-9A-F]{4})", re.I)
_ERROR = re.compile(r"print error 0x([0-9A-F]{8})", re.I)


def explain_one(code: str) -> Optional[dict]:
    """Pure logic. {code, area, level, checks} for one code as core/bambu says it; None for one it can't read or
    whose module isn't known."""
    hms = _HMS.search(code or "")
    if hms:
        module, level = int(hms.group(1)[:2], 16), int(hms.group(3), 16)
    else:
        err = _ERROR.search(code or "")
        if not err:
            return None
        module, level = int(err.group(1)[:2], 16), None
    if module not in MODULES:
        return None
    return {"code": code, "area": MODULES[module], "level": LEVELS.get(level, ""), "checks": CHECKS[module]}


def explain(errors: list) -> str:
    """Pure logic. All of a status's codes explained, the first known area's checks said once: "" when none is
    known."""
    found = [f for f in (explain_one(e) for e in errors or []) if f]
    if not found:
        return ""
    first = found[0]
    level = f"{first['level'][:1].upper()}{first['level'][1:]} from " if first["level"] else "From "
    more = "".join(f" {f['code']} is from {f['area']}." for f in found[1:] if f["area"] != first["area"])
    return (f"{level}{first['area']}. Check, most likely first: " + "; ".join(first["checks"]) + "." + more)
