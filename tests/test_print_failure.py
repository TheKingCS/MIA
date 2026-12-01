"""
tests.test_print_failure
==========================

A failure explained (core/print_failure.py; Jarvis brainstorm round 20): a printer code is said with the part of the
printer it's from, how serious the printer calls it and what to check first; a code it can't place is said plainly;
in the printer's status sentence and its notification.
"""

from __future__ import annotations

from core import bambu, print_failure
from core.printer import say_status


def test_an_hms_code_is_its_module_level_and_checks():
    found = print_failure.explain_one("HMS_0300_1000_0002_0001")
    assert found["area"].startswith("motion and heating") and found["level"] == "a serious error"
    assert found["checks"][0].startswith("the nozzle for a clog")
    assert print_failure.explain_one("print error 0x07008011")["area"] == "the AMS (feeding filament)"
    assert print_failure.explain_one("HMS_9900_0000_0001_0001") is None  # a module it doesn't know
    assert print_failure.explain_one("something else") is None


def test_several_codes_are_said_with_the_first_areas_checks_once():
    told = print_failure.explain(["HMS_0C00_0300_0003_0008", "print error 0x03004001"])
    assert told.startswith("A common warning from the camera's print checks (first layer, spaghetti). Check, most "
                           "likely first: the plate for spaghetti")
    assert told.endswith("print error 0x03004001 is from motion and heating (the nozzle, bed, motors and fans).")
    assert print_failure.explain(["HMS_9900_0000_0001_0001"]) == ""


def test_a_failed_print_says_what_to_check_and_a_stopped_one_doesnt():
    failed = bambu.Status(state="failed", file="Egg rack", errors=["HMS_0700_2000_0002_0001"])
    assert say_status(failed).startswith('"Egg rack" didn\'t finish (HMS_0700_2000_0002_0001). A serious error from '
                                         "the AMS (feeding filament). Check, most likely first: the filament for a "
                                         "tangle")
    stopped = bambu.Status(state="failed", file="Egg rack", stopped_here=True, errors=["print error 0x0300400C"])
    assert "Check" not in say_status(stopped)
