"""
tests.test_pocket_api
=======================

MIA Pocket's routes on the PC (DEC-0299, devices/pocket/docs/api-contract.md): pairing by a code a person approves
(core/pocket_pairing.py: the key handed over once, only its hash kept, a "pocket" linked device), the key's scope
reaching only /api/pocket/v1 (core/linked_devices.allows), the listener's gate answering nothing else on its port
(server/app.py pocket_listener_gate), status and messages (core/pocket_view.py), a long answer cut for its screen, the
quest journal and the greenhouse (read only), the access switch as a card for his yes, and what the review closed: no
waiting card approved from the 3DS, no code in the notification, one waiting request an address, no private message;
and a paired speaker's spoken turn (/api/pocket/v1/voice, the Echo, DEC-0316: devices/speaker/mia_speaker.py).
"""

from __future__ import annotations

from types import SimpleNamespace as E

import pytest
from fastapi.testclient import TestClient

import server.app as server_app_module
from core import linked_devices, pocket_pairing, pocket_view
from tests.test_server_app import _FakeLLM, _FakeVoice, _profile_id, _wav_bytes, context  # noqa: F401  (the fixture)


@pytest.fixture(autouse=True)
def _no_requests_left():
    """Each test starts with no pairing waiting."""
    pocket_pairing._reset()
    yield
    pocket_pairing._reset()


def _paired(client, context) -> str:
    """Pairs a 3DS the way it would: asks, a person approves the code, it collects its key."""
    asked = client.post("/api/pocket/v1/pair", json={"device_id": "mia-pocket-01", "name": "Zac's 3DS"}).json()
    assert asked["v"] == 1 and len(asked["code"]) == 6
    assert client.get(f"/api/pocket/v1/pair/{asked['request']}").json()["state"] == "waiting"
    pocket_pairing.approve(context.config, asked["code"], _profile_id(context))
    got = client.get(f"/api/pocket/v1/pair/{asked['request']}").json()
    assert got["state"] == "approved" and got["key"]
    assert client.get(f"/api/pocket/v1/pair/{asked['request']}").json()["state"] == "expired"  # once only
    return got["key"]


def test_pairing_by_a_code_and_the_key_reaches_only_pocket(context):  # noqa: F811
    """The key collected once, kept as a hash of kind pocket; it reads status, and is refused anywhere else."""
    context.voice, context.llm = _FakeVoice(), _FakeLLM()
    client = TestClient(server_app_module.create_app(context))
    key = _paired(client, context)
    entry = context.config.get(linked_devices.KEY)[linked_devices.key_hash(key)]
    assert entry["kind"] == "pocket" and entry["scope"] == linked_devices.POCKET
    assert key not in str(context.config.get(linked_devices.KEY))
    auth = {"Authorization": f"Bearer {key}"}
    status = client.get("/api/pocket/v1/status", headers=auth)
    assert status.status_code == 200 and status.json()["v"] == 1 and "live" in status.json()
    assert client.get("/api/today", headers=auth).status_code == 403
    assert client.get("/api/pocket/v1/status").status_code == 401


def test_a_wrong_code_and_too_many_waiting():
    """No request waits with a wrong code; a fourth waiting request is refused."""
    with pytest.raises(ValueError):
        pocket_pairing.approve(E(get=lambda k, d=None: {}, set=lambda k, v: None, save=lambda: None), "000000", "p1")
    for n in range(pocket_pairing.MAX_OPEN):
        pocket_pairing.request(f"device-{n}")
    with pytest.raises(ValueError):
        pocket_pairing.request("one-more")


def test_a_code_runs_out():
    """Past CODE_SECONDS a request is gone."""
    asked = pocket_pairing.request("mia-pocket-01", now=1000.0)
    assert pocket_pairing.poll(asked["request"], now=1000.0 + pocket_pairing.CODE_SECONDS + 1)["state"] == "expired"


def test_the_listener_answers_only_pocket(context):  # noqa: F811
    """On Pocket's port (the port its listener bound, kept as the app's pocket_port; the test client's own, 80, standing
    in), anything but /api/pocket/v1 is 404."""
    app = server_app_module.create_app(context)
    app.state.pocket_port = 80  # as core/phone_server.start_pocket sets it, the port it really bound
    client = TestClient(app)
    assert client.get("/api/setup").status_code == 404
    assert client.post("/api/pocket/v1/pair", json={"device_id": "mia-pocket-01"}).status_code == 200


def test_pocket_scope_routes():
    """The scope's own routes only."""
    assert linked_devices.allows(linked_devices.POCKET, "/api/pocket/v1/status")
    assert linked_devices.allows(linked_devices.POCKET, "/api/pocket/v1/messages?after=m3")
    assert not linked_devices.allows(linked_devices.POCKET, "/api/actions")
    assert not linked_devices.allows(linked_devices.POCKET, "/api/pocket/v1x")


def test_short_and_messages():
    """A long answer cut at a sentence with where to read the rest; the newest messages, or those after an id."""
    long = "One. " * 200
    cut = pocket_view.short(long)
    assert cut.endswith("(more on your phone)") and len(cut) <= pocket_view.SHORT_CHARS + 25
    convo = E(messages=[E(role="user", content="hi", timestamp="t1"), E(role="assistant", content="Hello.", timestamp="t2"),
                        E(role="system", content="x", timestamp="t3")])
    rows = pocket_view.messages(convo)
    assert [r["role"] for r in rows] == ["user", "mia"]
    assert pocket_view.messages(convo, "m0") == [rows[1]]


def test_a_message_from_the_3ds_is_answered(context):  # noqa: F811
    """A paired 3DS sends a message; MIA's turn answers it (here a sentence answered in code), and it's in the
    conversation the 3DS reads back."""
    context.voice, context.llm = _FakeVoice(), _FakeLLM()
    client = TestClient(server_app_module.create_app(context))
    auth = {"Authorization": f"Bearer {_paired(client, context)}"}
    sent = client.post("/api/pocket/v1/messages", json={"text": "what time is it?"}, headers=auth)
    assert sent.status_code == 200 and sent.json()["v"] == 1
    assert sent.json()["reply"]["role"] == "mia" and sent.json()["reply"]["text"].startswith("It's ")
    read = client.get("/api/pocket/v1/messages", headers=auth).json()["messages"]
    assert [m["role"] for m in read[-2:]] == ["user", "mia"] and read[-2]["text"] == "what time is it?"
    assert client.post("/api/pocket/v1/messages", json={"text": "  "}, headers=auth).status_code == 400


class _FakeServer:
    """A phone server that records the Pocket switch instead of listening."""

    def __init__(self, starts: bool = True):
        """`starts`: whether switching it on succeeds."""
        self.starts, self.calls, self.last_error = starts, [], "port 8766 is already in use"

    def set_pocket_enabled(self, on):
        """Records the switch; whether it's listening after."""
        self.calls.append(on)
        return on and self.starts

    def pocket_address(self):
        """A home-network address, as the 3DS would type it."""
        return "192.168.1.20:8766"


def test_the_access_switch_is_a_card_and_says_the_address():
    """pocket_access never switches on by itself (a card for his press, said so); approved, it switches the listener and says
    the address to type into the 3DS; a listener that can't start is said, and off is off."""
    proposed = []
    ctx = E(config=E(get=lambda key, default=None: False), phone_server=_FakeServer(),
            actions=E(propose=lambda c, kind, params: proposed.append((kind, params)) or E(summary="Let MIA Pocket in")))
    said = pocket_pairing._access_tool(ctx, {"on": True})
    assert proposed == [("pocket.access", {"on": True})] and "waiting for your press" in said
    assert ctx.phone_server.calls == []
    assert "already off" in pocket_pairing._access_tool(ctx, {"on": "off"})
    assert "192.168.1.20:8766" in pocket_pairing._execute_access(ctx, {"on": True})
    assert "off" in pocket_pairing._execute_access(ctx, {"on": False}) and ctx.phone_server.calls == [True, False]
    from core.actions import ActionError

    with pytest.raises(ActionError, match="already in use"):
        pocket_pairing._execute_access(E(phone_server=_FakeServer(starts=False)), {"on": True})


def test_the_quest_journal_and_the_greenhouse_for_the_3ds(context):  # noqa: F811
    """Missions come from the Missions screen's own cards, cut for the 3DS; the Homestead tab says plainly when the
    greenhouse hasn't been heard from, and reads the node's state when it has."""
    context.voice, context.llm = _FakeVoice(), _FakeLLM()
    client = TestClient(server_app_module.create_app(context))
    auth = {"Authorization": f"Bearer {_paired(client, context)}"}
    server_app_module.view_for(context, _profile_id(context)).missions.add_mission("Fix the gate",
                                                                              profile_id=_profile_id(context))
    got = client.get("/api/pocket/v1/missions", headers=auth).json()
    assert got["v"] == 1 and got["available"]
    assert "Fix the gate" in [m["name"] for m in got["active"]]
    home = client.get("/api/pocket/v1/homestead", headers=auth).json()
    assert home["v"] == 1 and not home["available"] and "haven't heard" in home["line"]
    state = {"cells": [{"name": "Pilot", "readings": [{"type": "ph", "unit": "", "value": 6.8, "is_stale": False}]}],
             "alerts": [{"severity": "warning", "message": "Water low", "resolved": False}]}
    view = E(greenhouse_link=E(state=state, fetched_at="2026-12-04T09:00:00"))
    read = pocket_view.homestead(view)
    assert read["available"] and read["readings"][0]["value"] == 6.8 and read["alerts"][0]["message"] == "Water low"
    assert read["line"].startswith("Greenhouse: Pilot: ph 6.8")
    assert client.get("/api/pocket/v1/missions").status_code == 401


def test_the_3ds_never_approves_a_waiting_card_and_never_sees_a_private_message(context):  # noqa: F811
    """The review's findings: "approve it" from the 3DS refuses a card already waiting (here a second device's
    pairing, which then stays unpaired); the pairing notification never carries the code; one address holds one
    waiting request; a private message stays off the 3DS."""
    context.voice, context.llm = _FakeVoice(), _FakeLLM()
    told = []
    context.notifications = E(notify=lambda title, body, **kw: told.append(body))
    client = TestClient(server_app_module.create_app(context))
    auth = {"Authorization": f"Bearer {_paired(client, context)}"}
    other = client.post("/api/pocket/v1/pair", json={"device_id": "someone-else"}).json()
    assert told and all(other["code"] not in body for body in told)
    view = server_app_module.view_for(context, _profile_id(context))
    card = view.actions.propose(view, "device.pair", {"code": other["code"]})
    said = client.post("/api/pocket/v1/messages", json={"text": "approve it"}, headers=auth).json()["reply"]["text"]
    assert "needs your press" in said  # a device let in is a press on a screen, never a voice (spoken_approval)
    assert view.actions.get(card.proposal_id, _profile_id(context)).status == "proposed"
    assert client.get(f"/api/pocket/v1/pair/{other['request']}").json()["state"] == "waiting"
    view.actions.reject(view, card.proposal_id)
    owed = view.actions.propose(view, "iou.add", {"who": "Mike", "amount": 50})  # an ordinary card, voice-approvable
    said = client.post("/api/pocket/v1/messages", json={"text": "approve it"}, headers=auth).json()["reply"]["text"]
    assert "phone or the PC" in said  # refused by actions.waiting_cards_held: it was waiting before the 3DS spoke
    assert view.actions.get(owed.proposal_id, _profile_id(context)).status == "proposed"
    again = client.post("/api/pocket/v1/pair", json={"device_id": "someone-else"}).json()  # same address: replaced
    assert client.get(f"/api/pocket/v1/pair/{other['request']}").json()["state"] == "expired" and again["code"]
    convo = E(messages=[E(role="user", content="my secret", timestamp="t1", privacy="private"),
                        E(role="assistant", content="Kept private.", timestamp="t2", privacy="private"),
                        E(role="user", content="hi", timestamp="t3", privacy="")])
    assert [r["text"] for r in pocket_view.messages(convo)] == ["hi"]


def test_a_paired_speaker_says_something_and_hears_her_answer(context):  # noqa: F811
    """A speaker paired like the 3DS sends a recording; it's heard on the PC, answered by the same turn, and comes
    back as words and her voice. Bad audio is refused, and the key works only on Pocket's routes."""
    context.voice, context.llm = _FakeVoice(transcript="what time is it"), _FakeLLM()
    client = TestClient(server_app_module.create_app(context))
    auth = {"Authorization": f"Bearer {_paired(client, context)}"}
    said = client.post("/api/pocket/v1/voice", content=_wav_bytes(), headers=auth)
    assert said.status_code == 200, said.text
    body = said.json()
    assert body["v"] == 1 and body["transcript"] == "what time is it"
    assert body["reply"].startswith("It's ") and body["audio_wav_base64"]
    assert client.post("/api/pocket/v1/voice", content=_wav_bytes(channels=2), headers=auth).status_code == 400
    assert client.post("/api/voice/turn", content=_wav_bytes(), headers=auth).status_code == 403
