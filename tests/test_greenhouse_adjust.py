"""
tests.test_greenhouse_adjust
==============================

MIA setting the greenhouse node's targets (core/greenhouse_adjust.py, DEC-0185 step 4): his words read in code, the
exact change said and sent only on "yes, set it", signed so the node's own check accepts it (homestead's
core/command_auth.verify, loaded on its own: MIA never imports the node's packages), the outcome read back from the
node's export, and nothing sent without the node's key or outside his network.
And the pH and EC said against their targets, read only.
And a dropped link said plainly, nothing claimed.
And the air temperature and humidity read from his words.
And each value said with its unit.
And the irrigation interval, the grow light's hours and the mode (2026-12-01) read from his words and said by name.
"""

from __future__ import annotations

import importlib.util
import json
import sqlite3
from pathlib import Path

import pytest

from core import greenhouse_adjust as ga
from core import greenhouse_link as gl
from core import greenhouse_provision as gp
from core.actions import ACTION_TYPES, ActionError

NODE_AUTH = Path(__file__).resolve().parent.parent / "homestead" / "core" / "command_auth.py"


def _node_auth():
    """The node's own signature check, loaded from its file alone (stdlib only)."""
    spec = importlib.util.spec_from_file_location("node_command_auth", NODE_AUTH)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _state(ph_min=6.6, recent=()):
    """A node export with one cell and MIA's directions section."""
    return {"cells": [{"id": 1, "name": "Pilot", "readings": []}],
            "mia_directions": {"targets": {"1": {"ph_target_min": ph_min, "ph_target_max": 7.2,
                                                 "ec_target_min": 800, "ec_target_max": 1400}},
                               "recent": list(recent)}}


@pytest.fixture
def linked(tmp_path, monkeypatch):
    """A context with a greenhouse link on the home network, and this node's key on file."""
    from types import SimpleNamespace

    link = gl.GreenhouseLink(None, data_dir=tmp_path / "gh")
    link.url, link.taken_over = "http://192.168.1.50:8770", True
    monkeypatch.setattr(gp, "COMMAND_KEY", tmp_path / ".keys" / "greenhouse_command_key")
    monkeypatch.setattr(gl, "own_node", lambda url: url.startswith("http://192.168."))
    context = SimpleNamespace(greenhouse_link=link, config=None, profiles=None)
    return context, link


def test_his_words_become_one_parameter_and_value():
    """pH or EC, minimum or maximum in his words, a value; anything else isn't one."""
    assert ga.parse("set the greenhouse pH minimum to 6.4") == ("ph_target_min", 6.4)
    assert ga.parse("lower the greenhouse's EC ceiling to 1600") == ("ec_target_max", 1600.0)
    assert ga.parse("raise the pH floor in the greenhouse to 6.8") == ("ph_target_min", 6.8)
    assert ga.parse("what's the greenhouse pH?") is None
    assert ga.parse("set the greenhouse pump to 1") is None


def test_the_change_is_said_then_sent_on_yes_signed_so_the_node_accepts_it(linked):
    """"set ... to 6.4" says the exact change and sends nothing; "yes, set it" sends one direction the node's own
    check verifies, believing the node's current value, and says what it became (waiting for his Approve)."""
    context, link = linked
    key = gp.command_key("192.168.1.50")
    node = _node_auth()
    sent, db = [], sqlite3.connect(":memory:")
    gets = iter([_state(), _state(), _state(recent=[{"id": 7, "outcome": "waiting for approval"}])])

    def get(url):
        """The node's export, read fresh each time."""
        return json.dumps(next(gets)).encode()

    def post(url, body, headers):
        """The node's door: its own signature check, then a staged answer."""
        ok, why = node.verify(db, key, headers, body)
        sent.append((url, json.loads(body), ok, why))
        return (200, {"state": "staged", "command_id": 7}) if ok else (401, {"state": "refused"})

    said = ga.reply(context, "set the greenhouse pH minimum to 6.4", get=get)
    assert "from 6.6 to 6.4" in said and "yes, set it" in said and sent == []
    answer = ga.reply(context, "yes, set it", post=post, get=get)
    [(url, body, ok, why)] = sent
    assert url == "http://192.168.1.50:8770/mia/command" and ok, why
    assert body["param_name"] == "ph_target_min" and body["value"] == 6.4 and body["believed_current"] == 6.6
    assert "holding it for your Approve" in answer


def test_outside_its_limits_no_key_or_off_his_network_nothing_is_sent(linked, monkeypatch):
    """A pH of 4 is refused before anything is read; with no key for this node, nothing is sent; an address off his
    network is never posted to."""
    context, link = linked
    get = lambda url: json.dumps(_state()).encode()  # noqa: E731
    with pytest.raises(ActionError, match="limits"):
        ga.plan(context, "ph_target_min", 4.0, get=get)
    p = ga.plan(context, "ph_target_min", 6.4, get=get)
    posted = []
    with pytest.raises(ActionError, match="key"):
        ga.send(context, p, post=lambda *a: posted.append(a) or (200, {}), get=get)
    gp.command_key("192.168.1.50")
    monkeypatch.setattr(gl, "own_node", lambda url: False)
    with pytest.raises(ActionError, match="own network"):
        ga.send(context, p, post=lambda *a: posted.append(a) or (200, {}), get=get)
    assert posted == []


def test_the_action_card_reads_the_node_fresh_and_a_refusal_is_said(linked):
    """greenhouse.adjust's card says the exact change from the node's current value; a node refusal is said with
    its reason, not as done.
    Values carry their units (uS/cm for EC)."""
    context, link = linked
    gp.command_key("192.168.1.50")
    from unittest.mock import patch

    get = lambda url: json.dumps(_state()).encode()  # noqa: E731
    with patch.object(gl, "_get", get):
        card = ACTION_TYPES["greenhouse.adjust"].describe(context, {"param": "ec_target_max", "value": 1600})
        assert "EC maximum on Pilot from 1400 uS/cm to 1600 uS/cm" in card
        p = ga.plan(context, "ec_target_max", 1600)
        said = ga.send(context, p, post=lambda *a: (200, {"state": "refused", "reason": "ec_target_max changed less "
                                                                                       "than 60 minutes ago"}))
    assert said.startswith("The node refused") and "60 minutes" in said


def test_the_page_card_shows_the_targets_and_outcomes_from_the_last_read(linked):
    """node_card reads only the last state (no network): the cell's targets in words, the latest outcomes."""
    context, link = linked
    link.state = _state(recent=[{"param_name": "ph_target_min", "value": 6.4, "outcome": "refused",
                                 "reason": "stale", "received_at": "2026-11-24T12:00:00"}])
    card = ga.node_card(context)
    assert card["linked"] and card["cells"][0]["name"] == "Pilot"
    assert card["recent"][0] == {"param": "pH minimum", "value": 6.4, "outcome": "refused", "reason": "stale",
                                 "when": "2026-11-24T12:00"}


def test_the_ph_and_ec_are_said_against_their_targets(linked):
    """Inside, below by how much, a stale reading said so; asked in his words, read only (nothing pending)."""
    context, link = linked
    state = _state()
    state["cells"][0]["readings"] = [{"type": "ph", "value": 6.3, "is_stale": False},
                                     {"type": "ec", "value": 1000, "is_stale": True}]
    lines = ga.against_targets(state)
    assert lines[0] == "Pilot's pH is 6.3, below its 6.6 minimum by 0.3."
    assert "inside its 800-1400 uS/cm band (that reading is stale)" in lines[1]
    said = ga.reply(context, "how's the greenhouse pH against its target?", get=lambda url: json.dumps(state).encode())
    assert said.startswith("Pilot's pH is 6.3") and not link.pending


def test_a_dropped_link_is_said_and_nothing_is_claimed(linked):
    """The node gone mid-send (connection refused): said plainly, never "done"; nothing kept pending; and an unreadable
    node before sending is said too."""
    context, link = linked
    gp.command_key("192.168.1.50")
    get = lambda url: json.dumps(_state()).encode()  # noqa: E731
    p = ga.plan(context, "ph_target_min", 6.4, get=get)

    def dropped(*_args):
        """The link drops."""
        raise ConnectionRefusedError("refused")

    with pytest.raises(ActionError, match="didn't answer"):
        ga.send(context, p, post=dropped, get=get)
    link.pending = {"kind": "adjust", "plan": p}
    said = ga.reply(context, "yes, set it", post=dropped, get=get)
    assert "didn't answer" in said and not link.pending

    def unreachable(url):
        """The node can't be read."""
        raise OSError("no route to host")

    with pytest.raises(ActionError, match="didn't answer"):
        ga.plan(context, "ph_target_min", 6.4, get=unreachable)


def test_the_air_temperature_and_humidity_are_read_from_his_words():
    """The air's band and the humidity limit, in his words; asking what it is never sets anything."""
    assert ga.parse("set the greenhouse air temperature maximum to 82") == ("temp_max", 82.0)
    assert ga.parse("lower the heating minimum in the greenhouse to 50") == ("temp_min", 50.0)
    assert ga.parse("set the greenhouse humidity to 70") == ("humidity_max", 70.0)
    assert ga.parse("what is the greenhouse temperature") is None
    assert {"temp_min", "temp_max", "humidity_max"} <= set(ga.shipped_limits())


def test_each_value_is_said_with_its_unit():
    """"from 85 °F to 80 °F", "70%", and pH without one."""
    said = ga.say_plan({"param": "temp_max", "value": 80.0, "current": 85.0, "cell": "Cell A"})
    assert "air temperature maximum on Cell A from 85 °F to 80 °F" in said
    assert ga._v("humidity_max", 70) == "70%" and ga._v("ph_target_min", 6.4) == "6.4"


def test_the_irrigation_interval_light_hours_and_mode_are_read_from_his_words():
    """The schedule and mode the node reads from an override since 2026-12-01: minutes (hours turned to minutes), hours
    of light, and a mode by name; asking about them never sets anything; all three are in the shipped limits."""
    assert ga.parse("set the greenhouse irrigation interval to 90") == ("irrigation_interval_minutes", 90.0)
    assert ga.parse("change the greenhouse watering interval to 2 hours") == ("irrigation_interval_minutes", 120.0)
    assert ga.parse("set the greenhouse grow light hours to 16") == ("light_hours", 16.0)
    assert ga.parse("put the greenhouse in conservative mode") == ("mode", 1.0)
    assert ga.parse("set the greenhouse mode to normal") == ("mode", 0.0)
    assert ga.parse("what mode is the greenhouse in") is None
    assert ga.parse("set the greenhouse grow light to on") is None
    assert {"irrigation_interval_minutes", "light_hours", "mode"} <= set(ga.shipped_limits())
    assert ga.shipped_limits()["irrigation_interval_minutes"] == {"low": 30.0, "high": 360.0}


def test_a_mode_is_said_by_name_and_only_its_two_values_are_planned(linked):
    """"from normal to conservative", 90 minutes and 16 hours with their units; a mode of 0.5 is refused before
    anything is sent, and "conservative" from the page's form is taken as 1."""
    said = ga.say_plan({"param": "mode", "value": 1.0, "current": 0.0, "cell": "Cell A"})
    assert "mode on Cell A from normal to conservative" in said
    assert ga._v("irrigation_interval_minutes", 90) == "90 minutes" and ga._v("light_hours", 16) == "16 hours"
    context, link = linked
    state = _state()
    state["mia_directions"]["targets"]["1"].update(mode=0, light_hours=24, irrigation_interval_minutes=120)
    get = lambda url: json.dumps(state).encode()  # noqa: E731
    with pytest.raises(ActionError, match="normal"):
        ga.plan(context, "mode", 0.5, get=get)
    assert ga.plan(context, "mode", "conservative", get=get)["value"] == 1.0
    p = ga.plan(context, "light_hours", 16, get=get)
    assert p["current"] == 24.0 and p["value"] == 16.0


def test_a_target_the_node_reports_as_none_is_left_off_the_page_card(linked):
    """The pilot has no grow light, so the node reports its light hours as None: the card shows only what's set."""
    context, link = linked
    link.state = _state()
    link.state["mia_directions"]["targets"]["1"].update(light_hours=None, mode=0)
    targets = ga.node_card(context)["cells"][0]["targets"]
    assert "light_hours" not in targets and targets["mode"] == 0
