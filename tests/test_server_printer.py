"""
tests.test_server_printer
===========================

The Printer page's routes on the real server (server/app.py; core/printer.py): the page with no printer set up says
so, a setup with a bad address is refused, a good one is kept (its access code never sent back, by the page or the
setup's answer), the camera's picture is 404 before there is one, and forgetting it lets the code go. Nothing reaches
a printer: the context's simulated P1P (core/bambu_sim.py) answers instead.
"""

from __future__ import annotations

import pytest

import core.data_root as data_root
from core import bambu_sim, printer
from tests.test_server_app import _login, client, context  # noqa: F401  (the server's own fixtures)


@pytest.fixture
def owner(client, context, tmp_path, monkeypatch):  # noqa: F811
    """The signed-in owner's headers, the printer's files in a temporary folder and a simulated P1P to answer."""
    monkeypatch.setattr(printer, "DATA_DIR", tmp_path / "device")
    monkeypatch.setattr(data_root, "DATA_DIR", tmp_path / "home")  # the prints folder (core/print_parts._folder)
    (tmp_path / "device").mkdir()
    sim = bambu_sim.SimulatedP1P()
    context.printer_opener, context.printer_uploader, context.sim = sim.opener, sim.receive, sim
    return {"Authorization": f"Bearer {_login(client, context)}"}


def test_the_printer_is_set_up_tested_and_forgotten_and_its_code_never_comes_back(client, context, owner):  # noqa: F811
    page = client.get("/api/printer", headers=owner).json()
    assert page["printer"] is None and "No printer is set up yet" in page["said"]
    bad = client.post("/api/printer/setup", json={"host": "not a host", "serial": "X1", "access_code": "1"},
                      headers=owner)
    assert bad.status_code == 400
    code = context.sim.access_code
    answer = client.post("/api/printer/setup", json={"name": "P1P", "host": "192.168.1.50",
                                                     "serial": context.sim.serial, "access_code": code}, headers=owner)
    assert answer.status_code == 200 and answer.json()["said"].startswith("Connected to P1P")
    assert code not in answer.text
    page = client.get("/api/printer", headers=owner)
    assert page.json()["printer"]["host"] == "192.168.1.50" and code not in page.text
    assert client.get("/api/printer/snapshot", headers=owner).status_code == 404
    fresh = client.get("/api/printer/snapshot?fresh=1", headers=owner)
    assert fresh.status_code == 200 and fresh.content.startswith(b"\xff\xd8")
    assert client.post("/api/printer/forget", headers=owner).json()["said"].startswith("Your printer is forgotten")
    assert client.get("/api/printer", headers=owner).json()["printer"] is None
    assert client.get("/api/printer").status_code == 401  # a stranger gets nothing
