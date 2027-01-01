"""
tests.test_server_app
========================

Unit tests for server.app (the Sign-ins page's chain check among them, WP-05) — exercised via FastAPI's TestClient, a real
in-process HTTP client that needs no running server, no real network,
and no HTTPS (see the Mobile Phase 1 plan's verification section for
why this is a legitimate, complete way to verify this code from a
sandbox with no real browser/phone). pywebpush.webpush is mocked in
the push-test cases, same as tests/test_web_push.py. Also the inbox's
email endpoints (they answer plainly without a mailbox, and need a
signed-in person), a startup sound to hear before choosing it, and the
phones linked to the computer, listed and unlinked from it. The Lockdown button
signs everything out and only his password lifts it (WP-01).
No secret used in sign-in, two-step or a password change reaches a log
line (docs/SECURITY.md step 6). The recovery key for sealed files is shown
only on the PC itself, with the password, and logged (DEC-0126). Your Data
lists the person's files and exports or deletes the account behind the password.
Good News Radio's page reports an episode played, only for a signed-in person.
A selection's actions (the Universal Action Layer) and a taught skill's run are
checked end to end: nothing changes before the person's yes. MIA OS's start-menu
search (/api/desktop/search, D3) and its Today card (/api/desktop/today, D8)
answer only a signed-in person.

Builds a real AppContext via core.core_runtime.build_core_context(),
same fixture pattern as tests/test_core_runtime.py — proving
server.app.create_app() works against the actual object
core/application.py hands it, not a hand-rolled stand-in. Also wires
context.push_subscriptions directly (build_core_context() doesn't —
that's core/application.py's job, gated by server.enabled).
Also a course's labs page, and reading the board to check a lab.
And the ESP32 simulator's route: a lab run on his wires and where his build is.
And My Bench: a free build checked, and its page.
"""

from __future__ import annotations

from unittest.mock import MagicMock

import time

import pytest
from fastapi.testclient import TestClient

import core.alarm_manager as alarm_manager_module
import core.activity_log_manager as activity_log_manager_module
import core.calendar_manager as calendar_manager_module
import core.config_manager as config_manager_module
import core.expedition_manager as expedition_manager_module
import core.inventory_manager as inventory_manager_module
import core.journal_manager as journal_manager_module
import core.mission_manager as mission_manager_module
import core.notification_manager as notification_manager_module
import core.push_subscription_manager as push_subscription_manager_module
import core.trip_manager as trip_manager_module
import core.user_memory_manager as user_memory_manager_module
import core.waypoint_manager as waypoint_manager_module
import core.web_push as web_push_module
import server.app as server_app_module
from core.config_manager import ConfigManager
from core.core_runtime import build_core_context
from core.event_bus import EventBus
from core.push_subscription_manager import PushSubscriptionManager


@pytest.fixture
def context(tmp_path, monkeypatch):
    """MIA's core context with every store's files in a temporary folder (config, push keys, history...) and one profile, Alice, with a password (tests/conftest.move_home moves every folder MIA writes, then the stores named here are pinned too)."""
    data_dir = tmp_path / "data"
    from tests.conftest import move_home

    move_home(tmp_path, monkeypatch, ("core/core_runtime.py", "server/app.py"))  # every store and folder, the ones not named below too (2026-12-12)
    monkeypatch.setattr(config_manager_module, "_CONFIG_FILE", tmp_path / "config.json")
    # 2026-09-28: Core also loads what "remind me why" reads.
    import core.budget_manager, core.energy_manager, core.intent_manager, core.kitchen_manager, core.project_manager, core.real_estate_manager, core.security_log, core.why_graph
    for _module in (core.budget_manager, core.energy_manager, core.intent_manager, core.kitchen_manager,
                    core.project_manager, core.real_estate_manager, core.security_log, core.why_graph):
        _original = _module._DATA_DIR
        for _attr, _value in list(vars(_module).items()):
            if isinstance(_value, Path) and (_value == _original or _original in _value.parents):
                monkeypatch.setattr(_module, _attr, data_dir / _value.relative_to(_original))
    monkeypatch.setattr(notification_manager_module, "_DATA_DIR", data_dir)
    monkeypatch.setattr(notification_manager_module, "_NOTIFICATIONS_FILE", data_dir / "notifications.json")
    monkeypatch.setattr(calendar_manager_module, "_DATA_DIR", data_dir)
    monkeypatch.setattr(calendar_manager_module, "_EVENTS_FILE", data_dir / "calendar_events.json")
    monkeypatch.setattr(alarm_manager_module, "_DATA_DIR", data_dir)
    monkeypatch.setattr(alarm_manager_module, "_ALARMS_FILE", data_dir / "alarms.json")
    monkeypatch.setattr(journal_manager_module, "_DATA_DIR", data_dir)
    monkeypatch.setattr(journal_manager_module, "_ENTRIES_FILE", data_dir / "journal_entries.json")
    monkeypatch.setattr(inventory_manager_module, "_DATA_DIR", data_dir)
    monkeypatch.setattr(inventory_manager_module, "_ITEMS_FILE", data_dir / "inventory_items.json")
    monkeypatch.setattr(waypoint_manager_module, "_DATA_DIR", data_dir)
    monkeypatch.setattr(waypoint_manager_module, "_WAYPOINTS_FILE", data_dir / "waypoints.json")
    monkeypatch.setattr(expedition_manager_module, "_DATA_DIR", data_dir)
    monkeypatch.setattr(expedition_manager_module, "_EXPEDITIONS_FILE", data_dir / "expeditions.json")
    monkeypatch.setattr(trip_manager_module, "_DATA_DIR", data_dir)
    monkeypatch.setattr(trip_manager_module, "_TRIPS_FILE", data_dir / "trips.json")
    monkeypatch.setattr(mission_manager_module, "_DATA_DIR", data_dir)
    monkeypatch.setattr(mission_manager_module, "_MISSIONS_FILE", data_dir / "missions.json")
    monkeypatch.setattr(user_memory_manager_module, "_DATA_DIR", data_dir)
    monkeypatch.setattr(user_memory_manager_module, "_USER_MEMORIES_FILE", data_dir / "user_memories.json")
    monkeypatch.setattr(activity_log_manager_module, "_DATA_DIR", data_dir)
    monkeypatch.setattr(activity_log_manager_module, "_ACTIVITY_LOG_FILE", data_dir / "activity_log.json")
    monkeypatch.setattr(push_subscription_manager_module, "_DATA_DIR", data_dir)
    monkeypatch.setattr(push_subscription_manager_module, "_SUBSCRIPTIONS_FILE", data_dir / "push_subscriptions.json")
    monkeypatch.setattr(web_push_module, "_DATA_DIR", data_dir)
    monkeypatch.setattr(web_push_module, "_VAPID_KEYS_FILE", data_dir / "vapid_keys.json")

    import core.life_events
    monkeypatch.setattr(core.life_events, "_DATA_DIR", data_dir)  # undo records history
    ctx = build_core_context(ConfigManager(), EventBus())
    ctx.push_subscriptions = PushSubscriptionManager(ctx)
    ctx.profiles.create_profile("Alice", password="hunter2")
    return ctx


@pytest.fixture
def client(context) -> TestClient:
    """A test client for the server on that context."""
    app = server_app_module.create_app(context)
    return TestClient(app)


def _profile_id(context) -> str:
    """The first profile's id."""
    return context.profiles.list_profiles()[0].profile_id


# ----------------------------------------------------------------------
# Login
# ----------------------------------------------------------------------

def test_login_succeeds_with_correct_password(client, context):
    res = client.post("/api/login", json={"profile_id": _profile_id(context), "password": "hunter2"})
    assert res.status_code == 200
    body = res.json()
    assert body["name"] == "Alice"
    assert body["token"]


def test_logout_ends_that_session(client, context):
    token = client.post("/api/login", json={"profile_id": _profile_id(context), "password": "hunter2"}).json()["token"]
    auth = {"Authorization": f"Bearer {token}"}
    assert client.get("/api/today", headers=auth).status_code != 401
    assert client.post("/api/logout", headers=auth).json() == {"signed_out": True}
    assert client.get("/api/today", headers=auth).status_code == 401


def test_login_succeeds_with_profile_name_case_insensitive(client, context):
    res = client.post("/api/login", json={"profile_id": "aLiCe", "password": "hunter2"})
    assert res.status_code == 200
    assert res.json()["name"] == "Alice"


def test_login_fails_with_wrong_password(client, context):
    res = client.post("/api/login", json={"profile_id": _profile_id(context), "password": "wrong"})
    assert res.status_code == 401


def test_login_fails_with_unknown_profile(client):
    res = client.post("/api/login", json={"profile_id": "nonexistent", "password": "x"})
    assert res.status_code == 401


# ----------------------------------------------------------------------
# VAPID public key
# ----------------------------------------------------------------------

def test_vapid_public_key_returns_a_real_key(client):
    res = client.get("/api/vapid-public-key")
    assert res.status_code == 200
    assert len(res.json()["public_key"]) > 0


# ----------------------------------------------------------------------
# Push subscribe
# ----------------------------------------------------------------------

def test_push_subscribe_requires_auth(client):
    res = client.post("/api/push/subscribe", json={"endpoint": "https://push.example/ep1", "keys": {"p256dh": "a", "auth": "b"}})
    assert res.status_code == 401


def _login(client, context, password="hunter2") -> str:
    """Signs in through /api/login and returns the session token."""
    res = client.post("/api/login", json={"profile_id": _profile_id(context), "password": password})
    return res.json()["token"]


def test_push_subscribe_persists_a_real_subscription(client, context):
    token = _login(client, context)
    res = client.post(
        "/api/push/subscribe",
        json={"endpoint": "https://push.example/ep1", "keys": {"p256dh": "p256dh-key", "auth": "auth-key"}},
        headers={"Authorization": f"Bearer {token}"},
    )
    assert res.status_code == 200
    stored = context.push_subscriptions.subscriptions_for_profile(_profile_id(context))
    assert len(stored) == 1
    assert stored[0].endpoint == "https://push.example/ep1"
    assert stored[0].p256dh_key == "p256dh-key"


# ----------------------------------------------------------------------
# Push test-send
# ----------------------------------------------------------------------

def test_push_test_requires_auth(client):
    res = client.post("/api/push/test")
    assert res.status_code == 401


def test_push_test_404_with_no_subscriptions(client, context):
    token = _login(client, context)
    res = client.post("/api/push/test", headers={"Authorization": f"Bearer {token}"})
    assert res.status_code == 404


def test_push_test_sends_via_webpush_with_the_right_subscription(client, context, monkeypatch):
    token = _login(client, context)
    client.post(
        "/api/push/subscribe",
        json={"endpoint": "https://push.example/ep1", "keys": {"p256dh": "p256dh-key", "auth": "auth-key"}},
        headers={"Authorization": f"Bearer {token}"},
    )

    mock_webpush = MagicMock(return_value="ok")
    monkeypatch.setattr(web_push_module, "webpush", mock_webpush)

    res = client.post("/api/push/test", headers={"Authorization": f"Bearer {token}"})

    assert res.status_code == 200
    assert res.json() == {"sent": 1, "attempted": 1}
    mock_webpush.assert_called_once()
    call_kwargs = mock_webpush.call_args.kwargs
    assert call_kwargs["subscription_info"]["endpoint"] == "https://push.example/ep1"
    assert call_kwargs["subscription_info"]["keys"] == {"p256dh": "p256dh-key", "auth": "auth-key"}


# ----------------------------------------------------------------------
# Phone voice (2026-09-27) — fake STT/TTS/LLM, real turn logic
# ----------------------------------------------------------------------

import base64 as _base64
import io as _io
import wave as _wave
from pathlib import Path

from core.assistant_actions import AssistantAction
from core.assistant_chat import build_memory_extraction_prompt
from core.llm_manager import ChatReply, ToolCall
from server.app import LLM_UNAVAILABLE_REPLY, MAX_VOICE_UPLOAD_BYTES, NOT_HEARD_REPLY, validate_voice_wav


def _wav_bytes(channels=1, sampwidth=2, rate=16000, frames=1600) -> bytes:
    """A silent WAV of the shape given, as bytes."""
    buf = _io.BytesIO()
    with _wave.open(buf, "wb") as wf:
        wf.setnchannels(channels)
        wf.setsampwidth(sampwidth)
        wf.setframerate(rate)
        wf.writeframes(b"\x00" * sampwidth * channels * frames)
    return buf.getvalue()


class _FakeVoice:
    """Stands in for the voice: speech to text gives a fixed transcript, text to speech writes a tiny WAV and remembers what was said."""
    def __init__(self, transcript="what's on my schedule"):
        """The transcript to give, and nothing said yet."""
        self.transcript = transcript
        self.spoken = []

    def is_stt_available(self):
        """Speech to text is available."""
        return True

    def is_tts_available(self):
        """Text to speech is available."""
        return True

    def transcribe(self, wav_path):
        """The transcript (the recording must exist)."""
        assert Path(wav_path).exists()
        return self.transcript

    def synthesize(self, text, output_path):
        """Remembers the text and writes a short WAV for it."""
        self.spoken.append(text)
        Path(output_path).write_bytes(_wav_bytes(rate=22050, frames=100))
        return Path(output_path)


class _FakeLLM:
    """Stands in for the model: a fixed reply, and every call remembered."""
    def __init__(self, reply=None):
        """The reply to give (a walkthrough at 10 by default), and no calls yet."""
        self.reply = reply if reply is not None else ChatReply(content="You have a walkthrough at 10.")
        self.chat_calls = []
        self.generate_calls = []

    def is_available(self):
        """The model is available."""
        return True

    def chat_with_tools(self, messages, tools):
        """Remembers the messages and gives the reply."""
        self.chat_calls.append(messages)
        return self.reply

    def generate(self, prompt):
        """Remembers the prompt and gives nothing."""
        self.generate_calls.append(prompt)
        return ""


@pytest.fixture
def voice_client(context):
    """A client signed in as Alice, on a context with the fake voice and model."""
    context.voice = _FakeVoice()
    context.llm = _FakeLLM()
    app = server_app_module.create_app(context)
    client = TestClient(app)
    token = client.post("/api/login", json={"profile_id": "Alice", "password": "hunter2"}).json()["token"]
    client.headers.update({"Authorization": f"Bearer {token}"})
    return client


def test_login_refused_for_profile_without_password(context):
    context.profiles.create_profile("NoPass", make_active=False)
    client = TestClient(server_app_module.create_app(context))
    res = client.post("/api/login", json={"profile_id": "NoPass", "password": ""})
    assert res.status_code == 403
    assert "password" in res.json()["detail"].lower()


def test_validate_voice_wav_accepts_mono_16bit():
    validate_voice_wav(_wav_bytes())


@pytest.mark.parametrize("audio", [b"", b"garbage", b"not a wav", _wav_bytes(channels=2), _wav_bytes(sampwidth=1), _wav_bytes(frames=0)])
def test_validate_voice_wav_rejects_bad_audio(audio):
    with pytest.raises(ValueError):
        validate_voice_wav(audio)


def test_voice_endpoints_require_auth(context):
    client = TestClient(server_app_module.create_app(context))
    assert client.get("/api/voice/status").status_code == 401
    assert client.post("/api/voice/text", json={"text": "hi"}).status_code == 401
    assert client.post("/api/voice/turn", content=_wav_bytes()).status_code == 401


def test_voice_status_reports_availability(voice_client):
    assert voice_client.get("/api/voice/status").json() == {
        "speech_to_text": True, "text_to_speech": True, "assistant": True,
    }


def test_voice_turn_transcribes_answers_and_returns_speech(voice_client, context):
    res = voice_client.post("/api/voice/turn", content=_wav_bytes(), headers={"Content-Type": "audio/wav"})
    assert res.status_code == 200
    body = res.json()
    assert body["transcript"] == "what's on my schedule"
    assert body["reply_text"] == "You have a walkthrough at 10."
    validate_wav_reply = _base64.b64decode(body["audio_wav_base64"])
    with _wave.open(_io.BytesIO(validate_wav_reply), "rb") as wf:
        assert wf.getnframes() == 100
    assert context.voice.spoken == ["You have a walkthrough at 10."]


def test_voice_turn_keeps_conversation_history_between_turns(voice_client, context):
    voice_client.post("/api/voice/text", json={"text": "first question"})
    voice_client.post("/api/voice/text", json={"text": "second question"})
    second_call_contents = [m.get("content") for m in context.llm.chat_calls[1]]
    assert any("first question" in (c or "") for c in second_call_contents)


def test_voice_reset_starts_a_fresh_conversation(voice_client, context):
    voice_client.post("/api/voice/text", json={"text": "first question"})
    assert voice_client.post("/api/voice/reset").json() == {"reset": True, "project_id": ""}
    voice_client.post("/api/voice/text", json={"text": "second question"})
    second_call_contents = [m.get("content") for m in context.llm.chat_calls[1]]
    assert not any("first question" in (c or "") for c in second_call_contents)


def _memory_prompts(context, user_text):
    """The memory-extraction prompts the model was asked for this text."""
    return [c for c in context.llm.generate_calls if c == build_memory_extraction_prompt(user_text)]


def test_voice_turn_runs_memory_extraction_after_a_plain_reply(voice_client, context):
    voice_client.post("/api/voice/text", json={"text": "my truck is a Ridgeline"})
    assert len(_memory_prompts(context, "my truck is a Ridgeline")) == 1


def test_voice_turn_executes_tool_calls_and_speaks_confirmation(voice_client, context):
    context.assistant_actions.register(AssistantAction(
        name="fake_add_note", domain="notes", description="Add a note.", parameters={"type": "object", "properties": {}},
        handler=lambda ctx, args: "Note saved.", trigger_phrases=("note that",),
    ))  # offered for what was said, as a real note tool is: only an offered tool runs
    context.llm.reply = ChatReply(content="", tool_calls=[ToolCall(name="fake_add_note", arguments={})])
    body = voice_client.post("/api/voice/text", json={"text": "can you note that the coop is framed"}).json()
    assert body["replies"] == ["Note saved."]
    assert _memory_prompts(context, "can you note that the coop is framed") == []  # none on tool turns, same as the voice loop


def test_voice_turn_when_model_is_down_says_so(voice_client, context):
    """A turn no model answered says so, naming what didn't answer (core/model_reach.py)."""
    context.llm.reply = None
    # a question only the model answers ("hello" is greeted in code now, model or not)
    body = voice_client.post("/api/voice/text", json={"text": "tell me something interesting about owls"}).json()
    from core.model_reach import unavailable_reply

    assert body["reply_text"] == unavailable_reply(context)  # what didn't answer (core/model_reach.py)
    assert body["audio_wav_base64"]


def test_voice_turn_with_nothing_heard(voice_client, context):
    context.voice.transcript = "   "
    body = voice_client.post("/api/voice/turn", content=_wav_bytes()).json()
    assert body["transcript"] == ""
    assert body["reply_text"] == NOT_HEARD_REPLY
    assert context.llm.chat_calls == []


def test_voice_turn_503_when_speech_recognition_unavailable(voice_client, context):
    context.voice.transcript = None
    assert voice_client.post("/api/voice/turn", content=_wav_bytes()).status_code == 503


def test_voice_turn_rejects_bad_and_oversized_audio(voice_client):
    assert voice_client.post("/api/voice/turn", content=b"garbage").status_code == 400
    assert voice_client.post("/api/voice/turn", content=b"\x00" * (MAX_VOICE_UPLOAD_BYTES + 1)).status_code == 413


def test_voice_text_rejects_empty(voice_client):
    assert voice_client.post("/api/voice/text", json={"text": "   "}).status_code == 400


# ----------------------------------------------------------------------
# The phone's first account (DEC-0019, 2026-10-07)
# ----------------------------------------------------------------------

@pytest.fixture
def fresh(context):
    """A device like the phone test build: one placeholder person, no password."""
    context.profiles.set_password(_profile_id(context), None)
    return context


def _phone(context):
    """A client for the server as the phone app runs it (setup allowed, sign-in remembered)."""
    app = server_app_module.create_app(context)
    app.state.allow_setup = True
    app.state.remember_sign_in = True
    return TestClient(app)


_ZAC_LIKE = {"name": "Robin", "email": "robin@example.com", "password": "secret1", "country": "US",
             "interests": ["Fitness", "Not a category"]}


def test_setup_is_never_offered_by_a_computers_server(client, fresh):
    assert client.get("/api/setup").json() == {"needed": False}
    assert client.post("/api/setup", json=_ZAC_LIKE).status_code == 403
    assert not any(p.has_password for p in fresh.profiles.list_profiles())


def test_setup_takes_over_the_placeholder_and_signs_in(fresh):
    phone = _phone(fresh)
    info = phone.get("/api/setup").json()
    assert info["needed"] and info["min_password"] == 6 and any(c["code"] == "US" for c in info["countries"])
    placeholder = _profile_id(fresh)
    res = phone.post("/api/setup", json=_ZAC_LIKE)
    assert res.status_code == 200, res.text
    body = res.json()
    assert body["profile_id"] == placeholder and body["name"] == "Robin" and body["recovery_code"]
    assert len(fresh.profiles.list_profiles()) == 1
    me = fresh.profiles.get_profile(placeholder)
    assert me.email == "robin@example.com" and fresh.profiles.verify_password(placeholder, "secret1")
    assert fresh.profiles.check_recovery_code(placeholder, body["recovery_code"])
    assert fresh.config.get("phone.signed_in_profile_id") == placeholder
    auth = {"Authorization": f"Bearer {body['token']}"}
    assert phone.get("/api/today", headers=auth).status_code == 200
    # Only once: after that, people sign in.
    assert phone.get("/api/setup").json()["needed"] is False
    again = phone.post("/api/setup", json={**_ZAC_LIKE, "email": "other@example.com"})
    assert again.status_code == 400 and "Sign in" in again.json()["detail"]
    # Logging out forgets the remembered sign-in.
    phone.post("/api/logout", headers=auth)
    assert fresh.config.get("phone.signed_in_profile_id") is None


@pytest.mark.parametrize("change, words", [
    ({"name": "  "}, "call you"),
    ({"email": "not-an-email"}, "email"),
    ({"password": "123"}, "at least 6"),
    ({"country": "ZZ"}, "country"),
])
def test_setup_refuses_plainly_and_saves_nothing(fresh, change, words):
    res = _phone(fresh).post("/api/setup", json={**_ZAC_LIKE, **change})
    assert res.status_code == 400 and words in res.json()["detail"]
    assert not any(p.has_password for p in fresh.profiles.list_profiles())


# ----------------------------------------------------------------------
# Profile and Settings (the gear's screens, 2026-10-07)
# ----------------------------------------------------------------------

def _signed_in(client, context) -> dict:
    """The Authorization header for a signed-in session."""
    token = client.post("/api/login", json={"profile_id": _profile_id(context), "password": "hunter2"}).json()["token"]
    return {"Authorization": f"Bearer {token}"}


def _do(client, auth, kind, params):
    """Proposes an action and approves it; returns the proposal's response when it was refused, else the approval's."""
    proposal = client.post("/api/actions/propose", json={"kind": kind, "params": params}, headers=auth)
    if proposal.status_code != 200:
        return proposal
    return client.post(f"/api/actions/{proposal.json()['proposal_id']}/approve", headers=auth)


def test_profile_page_and_editing_it_is_an_undoable_action(client, context):
    auth = _signed_in(client, context)
    page = client.get("/api/profile", headers=auth).json()
    assert page["name"] == "Alice" and page["signed_in"] and page["me"]["level"] >= 1
    area = page["interest_options"][0]
    proposal = client.post("/api/actions/propose", headers=auth, json={"kind": "profile.edit", "params": {
        "name": "Ally", "email": "ally@example.com", "country": "GB", "interests": [area]}}).json()
    assert "Ally" in proposal["summary"] and "United Kingdom" in proposal["summary"]
    done = client.post(f"/api/actions/{proposal['proposal_id']}/approve", headers=auth).json()
    assert done["status"] == "executed"
    page = client.get("/api/profile", headers=auth).json()
    assert (page["name"], page["email"], page["country"], page["interests"]) == ("Ally", "ally@example.com", "GB", [area])
    assert client.post(f"/api/actions/{done['proposal_id']}/undo", headers=auth).status_code == 200
    assert client.get("/api/profile", headers=auth).json()["name"] == "Alice"


def test_profile_edit_refuses_a_taken_email_and_unknown_areas(client, context):
    context.profiles.create_profile("Bo", password="pw1234", make_active=False, email="bo@example.com")
    auth = _signed_in(client, context)
    taken = _do(client, auth, "profile.edit", {"email": "BO@example.com"})
    assert taken.status_code == 409 and "already signs in" in taken.json()["detail"]
    unknown = _do(client, auth, "profile.edit", {"interests": ["Juggling"]})
    assert unknown.status_code == 409 and "Juggling" in unknown.json()["detail"]
    assert _do(client, auth, "profile.edit", {"name": "Alice"}).json()["detail"] == "Nothing to change."


def test_settings_page_and_changing_a_setting(client, context):
    auth = _signed_in(client, context)
    page = client.get("/api/settings", headers=auth).json()
    budget = next(s for g in page["groups"] for s in g["settings"] if s["key"] == "communication.daily_budget")
    assert budget["value"] == 0 and budget["kind"] == "number"  # no fixed cap by default (DEC-0171)
    assert _do(client, auth, "setting.set", {"key": "communication.daily_budget", "value": "3"}).json()["status"] == "executed"
    page = client.get("/api/settings", headers=auth).json()
    assert next(s for g in page["groups"] for s in g["settings"] if s["key"] == "communication.daily_budget")["value"] == 3
    too_many = _do(client, auth, "setting.set", {"key": "communication.daily_budget", "value": "50"})
    assert too_many.status_code == 409 and "0 to 20" in too_many.json()["detail"]
    assert _do(client, auth, "setting.set", {"key": "system.active_profile_id", "value": "x"}).status_code == 409
    assert _do(client, auth, "setting.set", {"key": "journal.weekly_reflection", "value": True}).json()["status"] == "executed"


def test_how_funny_mia_is_changes_on_the_settings_screen_like_by_voice(client, context):
    """The Settings choice moves the same setting "be funnier" does (DEC-0125), and only to one of the five levels."""
    from core.personality import humor_level

    auth = _signed_in(client, context)
    page = client.get("/api/settings", headers=auth).json()
    humor = next(s for g in page["groups"] for s in g["settings"] if s["key"] == "assistant.humor_level")
    assert humor["kind"] == "choice" and humor["value"] == "sometimes" and len(humor["options"]) == 5
    assert _do(client, auth, "setting.set", {"key": "assistant.humor_level", "value": "lots"}).json()["status"] == "executed"
    assert humor_level(context) == "lots"
    assert _do(client, auth, "setting.set", {"key": "assistant.humor_level", "value": "constant"}).status_code == 409


def test_changing_the_password_needs_the_current_one(client, context):
    auth = _signed_in(client, context)
    wrong = client.post("/api/account/password", headers=auth, json={"current": "nope", "new": "longenough"})
    assert wrong.status_code == 400
    short = client.post("/api/account/password", headers=auth, json={"current": "hunter2", "new": "abc"})
    assert short.status_code == 400 and "at least" in short.json()["detail"]
    assert client.post("/api/account/password", headers=auth, json={"current": "hunter2", "new": "longenough"}).json() == {"changed": True}
    changed = [e for e in context.security_log.entries() if e["kind"] == "password_changed"]
    assert len(changed) == 1 and changed[0]["device"] != "this computer"  # logged once, with the device
    assert client.post("/api/login", json={"profile_id": "Alice", "password": "longenough"}).status_code == 200
    assert client.post("/api/account/password", json={"current": "x", "new": "yyyyyy"}).status_code == 401


def test_a_new_recovery_code_needs_the_password(client, context):
    auth = _signed_in(client, context)
    assert client.post("/api/account/recovery-code", headers=auth, json={"password": "nope"}).status_code == 400
    code = client.post("/api/account/recovery-code", headers=auth, json={"password": "hunter2"}).json()["recovery_code"]
    assert context.profiles.check_recovery_code(_profile_id(context), code)


# ----------------------------------------------------------------------
# Fitness (DEC-0020): the screens' data and saying it in plain words
# ----------------------------------------------------------------------

def test_fitness_endpoints_and_a_plain_word_log(client, context):
    auth = _signed_in(client, context)
    plan = {"targets": {"protein_g": 160}, "training": {"days": ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"],
                                                        "rotation": [{"name": "Push", "exercises": [{"name": "Dips"}]}]}}
    proposal = client.post("/api/actions/propose", headers=auth, json={"kind": "fitness.plan", "params": {"changes": plan}}).json()
    assert client.post(f"/api/actions/{proposal['proposal_id']}/approve", headers=auth).json()["status"] == "executed"
    page = client.get("/api/fitness", headers=auth).json()
    assert page["available"] and page["today"]["training"]["name"] == "Push"
    assert {m["kind"] for m in page["missions"]} == {"training", "protein"}
    assert "Nothing logged yet" in page["progress"]["sentence"]
    reply = client.post("/api/voice/text", headers=auth, json={"text": "workout complete"}).json()
    assert reply["reply_text"].startswith("Push done") and "undo that" in reply["reply_text"]
    page = client.get("/api/fitness", headers=auth).json()
    assert page["today"]["training"]["done"] is True
    assert next(m for m in page["missions"] if m["kind"] == "training")["status"] == "completed"
    week = client.get("/api/fitness/week", headers=auth).json()
    assert week["available"] and len(week["days"]) == 7
    assert client.get("/api/fitness/week?day=nope", headers=auth).status_code == 400


def test_one_recipe_opens_on_its_own_page(client, context):
    """Zac, 2026-10-14: a meal card opens the recipe, with Schedule meal and Add to grocery list."""
    auth = _signed_in(client, context)
    recipe = context.kitchen.add_recipe("Chili", instructions="Brown it.\nSimmer.")
    context.kitchen.add_ingredient(recipe.recipe_id, "ground beef", 1, "lb")
    page = client.get(f"/api/kitchen/recipe/{recipe.recipe_id}", headers=auth).json()
    assert page["name"] == "Chili" and page["steps"] == ["Brown it.", "Simmer."] and page["to_buy"] == ["ground beef"]
    assert client.get("/api/kitchen/recipe/nope", headers=auth).status_code == 404
    assert client.get(f"/api/kitchen/recipe/{recipe.recipe_id}").status_code == 401


def test_a_web_screen_counts_itself(client, context, tmp_path, monkeypatch):
    import core.usage_tracker as usage_tracker_module

    monkeypatch.setattr(usage_tracker_module, "_PAGE_FILE", tmp_path / "page_usage.json")
    token = _login(client, context)
    res = client.post("/api/usage/page", json={"page": "workout.html"}, headers={"Authorization": f"Bearer {token}"})
    assert res.status_code == 200 and res.json() == {"counted": True}
    assert context.usage_tracker.page_usage()["workout.html"]["count"] == 1
    assert client.post("/api/usage/page", json={"page": "x.html"}).status_code == 401  # signed in only


def test_the_radio_page_reports_listening_only_when_signed_in(client, context):
    token = _login(client, context)
    res = client.post("/api/news/heard", json={"personality": "morning"}, headers={"Authorization": f"Bearer {token}"})
    assert res.status_code == 200 and res.json() == {"counted": False}  # off until switched on: nothing is counted
    assert client.post("/api/news/heard", json={}).status_code == 401


# ----------------------------------------------------------------------
# The council from the phone (build plan step 16) and sight (step 15)
# ----------------------------------------------------------------------

def test_the_council_is_the_owners_only(client, context, monkeypatch):
    from core import council, council_floor

    said, ran = [], []
    monkeypatch.setattr(council, "recent", lambda n=60: [{"id": "m1", "at": "2026-11-06T10:00:00", "who": "claude",
                                                          "text": "Ready.", "secret": "never shown"}])
    monkeypatch.setattr(council, "members", lambda: {"claude": {"role": "Engine"}, "codex": {"role": "Review"}})
    monkeypatch.setattr(council_floor, "ready_members", lambda: {"claude"})
    monkeypatch.setattr(council_floor, "plan", lambda text, ready: {})
    monkeypatch.setattr(council, "post", lambda who, text, **kw: said.append((who, text)) or {
        "id": "m2", "thread": "m2", "text": text})
    monkeypatch.setattr(council_floor, "run", lambda message: ran.append(message["id"]))
    owner = {"Authorization": f"Bearer {_login(client, context)}"}
    got = client.get("/api/council", headers=owner).json()
    assert got["messages"][0]["text"] == "Ready." and "secret" not in got["messages"][0]
    assert got["members"] == [{"name": "claude", "role": "Engine", "ready": True},
                              {"name": "codex", "role": "Review", "ready": False}]
    assert client.post("/api/council", json={"text": "@claude status?"}, headers=owner).json()["id"] == "m2"
    assert said == [("zac", "@claude status?")] and ran == ["m2"]  # the turn ran after the reply
    context.profiles.create_profile("Bea", password="pass1234")
    bea = next(p for p in context.profiles.list_profiles() if p.name == "Bea")
    token = client.post("/api/login", json={"profile_id": bea.profile_id, "password": "pass1234"}).json()["token"]
    assert client.get("/api/council", headers={"Authorization": f"Bearer {token}"}).status_code == 403
    said = client.get("/api/diagnostics", headers={"Authorization": f"Bearer {token}"})  # the PC's check-up too
    assert said.status_code == 403 and "owner" in said.json()["detail"]


def test_sight_takes_a_photo_and_a_question(client, context, monkeypatch):
    from core import sight

    monkeypatch.setattr(sight, "_ollama", lambda model, prompt, image: "A garden trowel.")
    owner = {"Authorization": f"Bearer {_login(client, context)}", "x-question": "what is this?"}
    got = client.post("/api/sight", content=b"\xff\xd8photo", headers=owner).json()
    assert got["said"] == "From the photo: A garden trowel." and got["kind"] == "what"
    assert client.post("/api/sight", content=b"", headers=owner).status_code == 422


def test_only_the_owner_sees_the_council_in_the_sidebar(client, context):
    owner = {"Authorization": f"Bearer {_login(client, context)}"}
    assert [o["page"] for o in client.get("/api/shell", headers=owner).json()["owner"]] == ["council.html",
                                                                                          "diagnostics.html"]
    context.profiles.create_profile("Bea", password="pass1234")
    bea = next(p for p in context.profiles.list_profiles() if p.name == "Bea")
    token = client.post("/api/login", json={"profile_id": bea.profile_id, "password": "pass1234"}).json()["token"]
    assert client.get("/api/shell", headers={"Authorization": f"Bearer {token}"}).json()["owner"] == []


def test_the_new_screens_and_the_journal_keeps_its_own_route(client, context):
    owner = {"Authorization": f"Bearer {_login(client, context)}"}
    assert "available" in client.get("/api/journal", headers=owner).json()  # the Journal's own screen, untouched
    journal = client.get("/api/operating-journal", headers=owner).json()
    assert journal["lines"] == [] and "rules" in journal["sections"]
    play = client.get("/api/play", headers=owner).json()
    assert play["played"] == [] and len(play["weeks"]) == 6 and "hard" in play["efforts"]
    news = client.get("/api/news", headers=owner).json()
    assert news["on"] is False and len(news["personalities"]) == 4
    assert "vector" in client.get("/api/maps", headers=owner).json()  # the vector areas kept on this PC
    assert client.get("/api/maps/vector/..%2Fsecrets", headers=owner).status_code == 404  # names only, never paths
    know = client.get("/api/knowledge?q=water", headers=owner).json()  # the offline library
    assert know["hits"] == [] and "packs" in know  # no library in a test: nothing found, never an error
    assert client.get("/api/knowledge/article?pack=none&path=x", headers=owner).status_code == 404
    kept = client.get("/api/life-notes", headers=owner).json()  # Kept (DEC-0054)
    assert [k["kind"] for k in kept["kinds"]] == ["commitment", "decision", "idea", "dropped_goal"]
    assert all(k["notes"] == [] for k in kept["kinds"])




def test_the_pcs_check_up_is_its_owners(client, context, monkeypatch):
    import core.diagnostics as diagnostics

    monkeypatch.setattr(diagnostics, "screen", lambda ctx: {"checks": [{"id": "pc_ready", "ok": True}], "error": ""})
    owner = {"Authorization": f"Bearer {_login(client, context)}"}
    assert client.get("/api/diagnostics", headers=owner).json()["checks"][0]["id"] == "pc_ready"


def test_learning_paths_list_and_a_guitar_check_is_heard(client, context, tmp_path):
    """GET /api/paths gives each path started with its stats and open checks; POST /api/paths/guitar/verify hears a
    recording against a check; a path not started is 404, a bad recording 422, a stranger 401."""
    import io
    import wave

    import numpy as np

    from core import guitar, guitar_ear, paths

    from core.personal_data import view_for

    owner = {"Authorization": f"Bearer {_login(client, context)}"}
    assert client.post("/api/paths/guitar/verify", content=b"x", headers=owner).status_code == 404
    view_for(context, _profile_id(context)).paths.start(guitar.PROGRAM, "songs")  # the person's own store
    state = client.get("/api/paths", headers=owner).json()
    assert state["paths"][0]["id"] == "guitar" and state["paths"][0]["open"][0]["id"] == "tuned"
    shape = guitar.CHORDS["Em"]
    opens = [guitar_ear.freq_of(n, o) for n, o in guitar_ear.STANDARD_TUNING]
    sound = guitar_ear.synth([f * 2 ** (int(x) / 12) for f, x in zip(opens, shape.frets) if x != "x"])
    out = io.BytesIO()
    with wave.open(out, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(22050)
        w.writeframes((np.asarray(sound) * 32767).astype("<i2").tobytes())
    heard = client.post("/api/paths/guitar/verify", content=out.getvalue(),
                        headers={**owner, "x-check": "em_clean"}).json()
    assert heard["passed"] and heard["said"].startswith("That's a clean Em")
    assert client.post("/api/paths/guitar/verify", content=b"noise",
                       headers={**owner, "x-check": "em_clean"}).status_code == 422
    assert client.post("/api/paths/guitar/verify", content=out.getvalue(),
                       headers={"x-check": "em_clean"}).status_code == 401


def test_the_inbox_email_endpoints(client, context):
    """The web Inbox's email endpoints answer: without a mailbox here they say so plainly (400), never a crash, and
    they need a signed-in person."""
    token = client.post("/api/login", json={"profile_id": _profile_id(context), "password": "hunter2"}).json()["token"]
    auth = {"Authorization": f"Bearer {token}"}
    assert client.post("/api/inbox/email/check").status_code == 401
    res = client.post("/api/inbox/email", headers=auth, json={"address": "me@example.com", "password": "p",
                                                               "passphrase": "a long passphrase"})
    assert res.status_code == 400 and "Email isn't available" in res.json()["detail"]
    assert client.post("/api/inbox/email/unlock", headers=auth, json={"passphrase": "x"}).status_code == 400


def test_a_startup_sound_to_hear_before_choosing(client, context):
    """Settings' Play button gets a real WAV for a startup sound, 404 for one that isn't there, and needs a
    signed-in person."""
    token = client.post("/api/login", json={"profile_id": _profile_id(context), "password": "hunter2"}).json()["token"]
    auth = {"Authorization": f"Bearer {token}"}
    assert client.get("/api/sounds/startup/warm_chord").status_code == 401
    res = client.get("/api/sounds/startup/warm_chord", headers=auth)
    assert res.status_code == 200 and res.headers["content-type"] == "audio/wav" and res.content[:4] == b"RIFF"
    assert client.get("/api/sounds/startup/nope", headers=auth).status_code == 404


def test_power_on_the_web_lists_sources_and_adds_one_through_an_action(client, context):
    """Power on the phone (DEC-0125): the screen reads the battery and the sources; adding one is an action."""
    auth = _signed_in(client, context)
    page = client.get("/api/power", headers=auth).json()
    assert page["available"] and page["sources"] == [] and "energy_source" in page["forms"]
    assert _do(client, auth, "energy_source.add", {"name": "Propane tank", "source_type": "Propane"}).json()["status"] == "executed"
    assert [s["name"] for s in client.get("/api/power", headers=auth).json()["sources"]] == ["Propane tank"]


def test_guessing_a_password_slows_down_and_the_right_one_still_works_after_the_wait(client, context, monkeypatch):
    """Sign-in protection (core/sign_in_guard.py): five wrong tries cost nothing, the sixth must wait (429 with
    Retry-After), and once the wait is over the right password signs in and clears the count."""
    import core.sign_in_guard as guard

    who = _profile_id(context)
    for _ in range(guard.FREE_TRIES):
        assert client.post("/api/login", json={"profile_id": who, "password": "nope"}).status_code == 401
    blocked = client.post("/api/login", json={"profile_id": who, "password": "hunter2"})
    assert blocked.status_code == 429 and int(blocked.headers["Retry-After"]) > 0
    later = time.time() + guard.BASE_WAIT + 1
    monkeypatch.setattr(guard.time, "time", lambda: later)
    assert client.post("/api/login", json={"profile_id": who, "password": "hunter2"}).status_code == 200


def test_a_session_from_another_device_ends_when_unused_too_long(client, context, monkeypatch):
    """Sessions signed in from a phone end after IDLE_SECONDS unused (core/sign_in_guard.session_expired)."""
    import core.sign_in_guard as guard

    auth = _signed_in(client, context)
    assert client.get("/api/settings", headers=auth).status_code == 200
    later = time.time() + guard.IDLE_SECONDS + 60
    monkeypatch.setattr(server_app_module.time, "time", lambda: later)
    assert client.get("/api/settings", headers=auth).status_code == 401


def test_changing_the_password_ends_the_account_s_other_sessions(client, context):
    """A session signed in elsewhere doesn't outlive the old password; the one that changed it stays."""
    phone, laptop = _signed_in(client, context), _signed_in(client, context)
    changed = client.post("/api/account/password", headers=phone, json={"current": "hunter2", "new": "longer-pass-1"})
    assert changed.status_code == 200
    assert client.get("/api/settings", headers=phone).status_code == 200
    assert client.get("/api/settings", headers=laptop).status_code == 401


def test_every_response_carries_the_security_headers(client, context):
    """Pages run only MIA's own scripts and can't be framed elsewhere; API answers aren't cached."""
    auth = _signed_in(client, context)
    answer = client.get("/api/settings", headers=auth)
    assert "script-src 'self'" in answer.headers["Content-Security-Policy"]
    assert answer.headers["X-Content-Type-Options"] == "nosniff" and answer.headers["Cache-Control"] == "no-store"
    assert answer.headers["Referrer-Policy"] == "no-referrer"


def test_connect_apps_lists_sources_and_previews_a_rental_calendar_before_anything_changes(client, context):
    """Connect Apps (core/connectors.py): the page lists the sources; a preview reads, changes nothing, and refuses a
    preview with no property."""
    auth = _signed_in(client, context)
    page = client.get("/api/connect", headers=auth).json()
    assert [c["id"] for c in page["connectors"]] == ["file", "rental_calendar"]
    ics = ("BEGIN:VCALENDAR\nBEGIN:VEVENT\nDTSTART;VALUE=DATE:20261120\nDTEND;VALUE=DATE:20261123\nSUMMARY:Reserved\n"
           "END:VEVENT\nEND:VCALENDAR\n")
    before = len(context.calendar.all_events())
    preview = client.post("/api/connect/preview", headers=auth,
                          json={"source": "rental_calendar", "text": ics, "property": "Lake Cabin"}).json()
    assert preview["count"] == 2 and preview["adds"][0] == "Check-in · Lake Cabin on 2026-11-20"
    assert len(context.calendar.all_events()) == before
    assert client.post("/api/connect/preview", headers=auth, json={"source": "rental_calendar", "text": ics}).status_code == 400


def test_a_new_device_and_repeated_wrong_passwords_alert_the_owner_and_nothing_secret_is_logged(client, context):
    """The security log (core/security_log.py): the first sign-in from a device alerts, the second doesn't; wrong
    passwords are logged, and once they cause a wait the owner is told once; no password reaches the log."""
    import core.sign_in_guard as guard
    from core.personal_data import view_for

    who = _profile_id(context)
    phone = {"user-agent": "Mozilla/5.0 (Linux; Android 14) Chrome/120"}
    assert client.post("/api/login", headers=phone, json={"profile_id": who, "password": "hunter2"}).status_code == 200
    assert client.post("/api/login", headers=phone, json={"profile_id": who, "password": "hunter2"}).status_code == 200
    notes = view_for(context, who).notifications
    titles = lambda: [n.title for n in notes.list_all()]  # noqa: E731
    assert titles().count("New sign-in to MIA") == 1
    for _ in range(guard.FREE_TRIES + 1):
        client.post("/api/login", headers=phone, json={"profile_id": who, "password": "wrong-guess-77"})
    assert titles().count("Wrong passwords on your MIA account") == 1
    events = context.security_log.for_person(who)
    kinds = [e["kind"] for e in events]
    assert "sign_in_failed" in kinds and "waiting" in kinds and kinds.count("sign_in") == 2
    assert "hunter2" not in context.security_log.path.read_text(encoding="utf-8")
    assert "wrong-guess-77" not in context.security_log.path.read_text(encoding="utf-8")


def test_sign_out_everywhere_ends_every_other_session_and_shows_on_the_log(client, context):
    """This session stays; the others end (no phone was linked, so none is unlinked); the page shows the event."""
    phone, laptop = _signed_in(client, context), _signed_in(client, context)
    assert client.get("/api/security/log", headers=phone).json()["other_sessions"] == 1
    assert client.post("/api/security/sign-out-everywhere", headers=phone).json() == {"ended": 1, "unlinked": 0}
    assert client.get("/api/settings", headers=laptop).status_code == 401
    events = client.get("/api/security/log", headers=phone).json()["events"]
    assert events[0]["kind"] == "signed_out_everywhere" and events[0]["what"] == "Signed out everywhere"


def test_the_page_says_whether_the_log_is_intact_and_tells_him_when_it_no_longer_holds_what_his_phone_saw(client, context):
    """WP-05: the chain's state comes with the page; a head the phone kept is "held" while the log is as it was, and
    "missing" once the log is rewritten, which is logged and told once."""
    import json

    from core.at_rest import open_text

    phone = _signed_in(client, context)
    _signed_in(client, context)  # a second line, so cutting back to the first loses the head
    page = client.get("/api/security/log", headers=phone).json()
    assert page["chain"]["ok"] and page["chain"]["seen"] == ""
    head = page["chain"]["head"]["h"]
    assert client.get("/api/security/log", params={"seen": head}, headers=phone).json()["chain"]["seen"] == "held"
    path = context.security_log.path
    first = json.loads([x for x in open_text(path).splitlines() if x.strip()][0])
    path.write_text(json.dumps(first) + chr(10), encoding="utf-8")  # the log cut back to its first line by hand
    told = client.get("/api/security/log", params={"seen": head}, headers=phone).json()
    assert told["chain"]["seen"] == "missing" and told["events"][0]["kind"] == "log_changed"
    again = client.get("/api/security/log", params={"seen": head}, headers=phone).json()
    assert [e["kind"] for e in again["events"]].count("log_changed") == 1


def test_the_lockdown_button_signs_everything_out_and_only_his_password_lifts_it(client, context, monkeypatch):
    """Lockdown (WP-01): every session ends, this one too; a linked phone's key is refused; signing in with his password
    lifts it, and the log shows both."""
    monkeypatch.setattr("core.stop._mark_on_disk", lambda value: None)
    here, laptop = _signed_in(client, context), _signed_in(client, context)
    phone = _linked_phone(client, context)
    done = client.post("/api/security/lockdown", headers=here).json()
    assert done["sessions"] >= 2 and done["phones"] == 1
    for auth in (here, laptop, phone):
        assert client.get("/api/settings", headers=auth).status_code == 401
    after = _signed_in(client, context)
    kinds = [e["kind"] for e in client.get("/api/security/log", headers=after).json()["events"]]
    assert "lockdown" in kinds and "lockdown_lifted" in kinds


def _linked_phone(client, context) -> dict:
    """The Authorization header of a phone linked to this computer (/api/model/link), as its device key."""
    who = _profile_id(context)
    key = client.post("/api/model/link", json={"profile_id": who, "password": "hunter2"}).json()["key"]
    return {"Authorization": f"Bearer {key}"}


def test_a_linked_phone_is_listed_and_unlinked_from_the_computer_its_key_then_refused(client, context):
    """The Sign-ins page lists the phone with when it last reached the PC; Unlink removes its key, and only that one."""
    auth = _signed_in(client, context)
    lost, kept = _linked_phone(client, context), _linked_phone(client, context)
    assert client.get("/api/model/info", headers=lost).json()["available"] is not None
    phones = client.get("/api/security/log", headers=auth).json()["linked_devices"]
    assert len(phones) == 2 and all(len(d["id"]) == 12 for d in phones)
    assert any(d["last_seen"] for d in phones)  # the lost one reached the PC just now
    lost_id = next(d["id"] for d in phones if d["last_seen"])
    assert client.post("/api/security/devices/unlink", headers=auth, json={"device": "000000000000"}).status_code == 404
    assert client.post("/api/security/devices/unlink", headers=auth, json={"device": lost_id}).json() == {"unlinked": True}
    assert client.get("/api/model/info", headers=lost).status_code == 401
    assert client.get("/api/model/info", headers=kept).status_code == 200
    assert [d["id"] for d in client.get("/api/security/log", headers=auth).json()["linked_devices"]] != [lost_id]
    events = client.get("/api/security/log", headers=auth).json()["events"]
    assert events[0]["kind"] == "phone_unlinked"


def test_sign_out_everywhere_and_a_password_change_each_unlink_every_linked_phone(client, context):
    auth = _signed_in(client, context)
    phone = _linked_phone(client, context)
    assert client.post("/api/security/sign-out-everywhere", headers=auth).json()["unlinked"] == 1
    assert client.get("/api/model/info", headers=phone).status_code == 401
    phone = _linked_phone(client, context)
    changed = client.post("/api/account/password", headers=auth, json={"current": "hunter2", "new": "a-new-password-9"})
    assert changed.status_code == 200
    assert client.get("/api/model/info", headers=phone).status_code == 401
    assert client.get("/api/security/log", headers=auth).json()["linked_devices"] == []


def test_two_step_sign_in_turns_on_with_a_code_then_asks_for_one_at_sign_in(client, context, monkeypatch):
    """Start (password) gives a key; a code from it turns it on; signing in then asks for a code (401 marked
    X-MIA-Two-Step), takes a right one, refuses it used again; turning it off needs a current code."""
    from core import two_step

    who = _profile_id(context)
    auth = _signed_in(client, context)
    started = client.post("/api/account/two-step/start", headers=auth, json={"password": "hunter2"}).json()
    secret = started["key"].replace(" ", "")
    assert started["link"].startswith("otpauth://totp/")
    clock = {"now": time.time()}  # the real time: a clock far ahead would end this session (unused too long)
    monkeypatch.setattr(two_step.time, "time", lambda: clock["now"])
    code = lambda: two_step.code_at(secret, two_step.step_of(clock["now"]))  # noqa: E731
    assert client.post("/api/account/two-step/confirm", headers=auth, json={"code": "000000"}).status_code == 400
    assert client.post("/api/account/two-step/confirm", headers=auth, json={"code": code()}).json() == {"on": True}
    asked = client.post("/api/login", json={"profile_id": who, "password": "hunter2"})
    assert asked.status_code == 401 and asked.headers.get("X-MIA-Two-Step") == "required"
    clock["now"] += 30
    good = client.post("/api/login", json={"profile_id": who, "password": "hunter2", "code": code()})
    assert good.status_code == 200
    assert client.post("/api/login", json={"profile_id": who, "password": "hunter2", "code": code()}).status_code == 401
    clock["now"] += 30
    phone = {"Authorization": f"Bearer {good.json()['token']}"}
    assert client.post("/api/account/two-step/off", headers=phone, json={"password": "hunter2", "code": code()}).json() == {"on": False}
    assert client.post("/api/login", json={"profile_id": who, "password": "hunter2"}).status_code == 200


def test_signing_in_and_changing_secrets_logs_none_of_them(client, context):
    """No secret reaches a log (docs/SECURITY.md step 6): passwords right and wrong, the two-step key, the recovery
    code and the session token stay out of every log line."""
    import logging

    from tests.test_no_secrets_in_logs import Keep

    keep, root = Keep(), logging.getLogger()
    old_level = root.level
    root.addHandler(keep)
    root.setLevel(logging.DEBUG)
    try:
        who = _profile_id(context)
        client.post("/api/login", json={"profile_id": who, "password": "Wr0ng-Guess-Pass"})
        token = client.post("/api/login", json={"profile_id": who, "password": "hunter2"}).json()["token"]
        auth = {"Authorization": f"Bearer {token}"}
        key = client.post("/api/account/two-step/start", headers=auth, json={"password": "hunter2"}).json()["key"]
        code = client.post("/api/account/recovery-code", headers=auth, json={"password": "hunter2"}).json()["recovery_code"]
        client.post("/api/account/password", headers=auth, json={"current": "hunter2", "new": "N3w-Secret-Pass"})
    finally:
        root.removeHandler(keep)
        root.setLevel(old_level)
    everything = "\n".join(keep.lines)
    assert keep.lines, "nothing was logged at all: the check saw nothing"
    for secret in ("hunter2", "Wr0ng-Guess-Pass", "N3w-Secret-Pass", token, key.replace(" ", ""), code):
        assert secret not in everything, "a secret reached the log"


def test_the_recovery_key_is_shown_only_on_this_pc_with_the_password_and_is_logged(context):
    """From another device (or forwarded through Tailscale): refused. On the PC: a wrong password refused, the right
    one gives the key (DEC-0126), and the security log says it was shown; the page reports sealing on."""
    from core import at_rest

    away = TestClient(server_app_module.create_app(context))
    auth = _signed_in(away, context)
    assert away.post("/api/security/recovery-key", headers=auth, json={"password": "hunter2"}).status_code == 403
    here = TestClient(server_app_module.create_app(context), client=("127.0.0.1", 50000))
    auth = _signed_in(here, context)
    forwarded = dict(auth, **{"X-Forwarded-For": "100.64.0.7"})
    assert here.post("/api/security/recovery-key", headers=forwarded, json={"password": "hunter2"}).status_code == 403
    assert here.post("/api/security/recovery-key", headers=auth, json={"password": "nope"}).status_code == 400
    shown = here.post("/api/security/recovery-key", headers=auth, json={"password": "hunter2"}).json()
    assert shown == {"key": at_rest.recovery_key()}
    page = here.get("/api/security/log", headers=auth).json()
    assert page["on_this_pc"] and page["at_rest"]["sealing"] and page["events"][0]["kind"] == "data_key_shown"
    assert not away.get("/api/security/log", headers=_signed_in(away, context)).json()["on_this_pc"]


def test_your_data_lists_the_person_s_files_and_exports_and_deletes_behind_the_password(client, context):
    """The page lists their files; export needs the password and gives a .zip (logged); delete is refused for the only
    account, then, with a second account there, deletes this one and ends its sessions."""
    import io
    import zipfile

    auth = _signed_in(client, context)
    page = client.get("/api/your-data", headers=auth).json()
    assert {"mine", "home", "answers", "sealing"} <= set(page)
    assert client.post("/api/account/export", headers=auth, json={"password": "nope"}).status_code == 400
    got = client.post("/api/account/export", headers=auth, json={"password": "hunter2"})
    assert got.status_code == 200 and got.headers["content-type"] == "application/zip"
    assert "profile.json" in zipfile.ZipFile(io.BytesIO(got.content)).namelist()
    assert client.get("/api/security/log", headers=auth).json()["events"][0]["kind"] == "data_exported"
    assert client.post("/api/account/delete", headers=auth, json={"password": "hunter2"}).status_code == 409
    context.profiles.create_profile("Bo", password="pw1234", make_active=False, email="bo@example.com")
    assert client.post("/api/account/delete", headers=auth, json={"password": "nope"}).status_code == 400
    assert client.post("/api/account/delete", headers=auth, json={"password": "hunter2"}).json() == {
        "deleted": True, "erased": False}
    assert client.get("/api/your-data", headers=auth).status_code == 401
    assert [p.name for p in context.profiles.list_profiles()] == ["Bo"]


def test_the_current_conversation_is_exported_and_summarised_and_one_that_is_not_there_is_not_found(client, context):
    auth = _signed_in(client, context)
    out = client.get("/api/talk/conversations/current/export?form=json", headers=auth)
    assert out.status_code == 200 and out.json()["count"] == 0 and out.json()["filename"].endswith(".json")
    summary = client.post("/api/talk/conversations/current/summary", headers=auth)
    assert summary.status_code == 200 and summary.json()["text"] == "Nothing has been said in this conversation yet."
    assert client.get("/api/talk/conversations/current/export?form=pdf", headers=auth).status_code == 400
    assert client.get("/api/talk/conversations/nope/export", headers=auth).status_code == 404
    assert client.post("/api/talk/conversations/nope/summary", headers=auth).status_code == 404
    assert client.get("/api/talk/conversations/current/export").status_code == 401


def test_a_selection_is_offered_actions_and_an_act_pick_runs_only_when_approved(client, context):
    """The Universal Action Layer over the API (DEC-0165): the offer, a read action's result, an act action as a
    proposal that changes nothing until approved, and plain refusals."""
    auth = _signed_in(client, context)
    assert client.post("/api/ual/offer", json={"capture": {"text": "x"}}).status_code == 401
    capture = {"text": "Plan the greenhouse expansion this spring", "source_app": "firefox", "url": "https://example.com/g"}
    offer = client.post("/api/ual/offer", headers=auth, json={"capture": capture}).json()
    assert [a["id"] for a in offer["actions"]][:2] == ["find_known", "save_inbox"]
    assert offer["capture"]["from"] == "https://example.com/g" and "text" not in offer["capture"]
    read = client.post("/api/ual/run", headers=auth, json={"action_id": "find_known", "capture": capture}).json()
    assert read["tier"] == "read" and "greenhouse" in read["result"]["searched_for"]
    before = len(context.missions.all_missions())
    got = client.post("/api/ual/run", headers=auth, json={"action_id": "make_mission", "capture": capture}).json()
    assert got["tier"] == "act" and got["proposal"]["status"] == "proposed"
    assert len(context.missions.all_missions()) == before
    done = client.post(f"/api/actions/{got['proposal']['proposal_id']}/approve", headers=auth).json()
    assert done["status"] == "executed" and len(context.missions.all_missions()) == before + 1
    assert client.post("/api/ual/run", headers=auth, json={"action_id": "convert", "capture": capture}).status_code == 409
    assert client.post("/api/ual/offer", headers=auth, json={"capture": {"text": " "}}).status_code == 400
    listed = client.get("/api/ual/actions", headers=auth).json()["actions"]
    assert any(a["id"] == "convert" and not a["ready"] for a in listed)


def test_a_taught_skill_is_taught_run_and_answered_over_the_api_and_each_change_still_waits_for_a_yes(client, context, tmp_path):
    """Taught skills over the API (DEC-0123): taught through the action contract, run through its own endpoints,
    and a change inside a practising skill happens only after the person's yes."""
    from core.taught_skills import SkillBook

    auth = _signed_in(client, context)
    if getattr(context, "taught_skills", None) is None:
        context.taught_skills = SkillBook(context, data_dir=tmp_path / "taught")
    assert client.get("/api/taught-skills").status_code == 401
    assert client.post("/api/taught-skills/run", json={"skill_id": "x"}).status_code == 401
    steps = "ask: What needs doing? -> thing\naction: mission.add name={thing}"
    p = client.post("/api/actions/propose", headers=auth, json={"kind": "taught_skill.add",
                                                                "params": {"name": "Capture it", "steps": steps}}).json()
    assert client.post(f"/api/actions/{p['proposal_id']}/approve", headers=auth).json()["status"] == "executed"
    page = client.get("/api/taught-skills", headers=auth).json()
    row = page["skills"][0]
    assert row["name"] == "Capture it" and row["state"] == "practising" and [s["asks"] for s in row["steps"]] == [False, True]
    before = len(context.missions.all_missions())
    got = client.post("/api/taught-skills/run", headers=auth, json={"skill_id": row["skill_id"]}).json()
    assert got["status"] == "waiting" and got["waiting"]["kind"] == "ask"
    assert client.post("/api/taught-skills/run", headers=auth, json={"skill_id": row["skill_id"]}).status_code == 409
    got = client.post("/api/taught-skills/answer", headers=auth, json={"text": "Oil the hinges"}).json()
    assert got["waiting"]["kind"] == "confirm" and len(context.missions.all_missions()) == before
    assert client.get("/api/taught-skills", headers=auth).json()["run"]["waiting"]["kind"] == "confirm"
    got = client.post("/api/taught-skills/answer", headers=auth, json={"text": "yes"}).json()
    assert got["status"] == "done" and len(context.missions.all_missions()) == before + 1
    assert client.post("/api/taught-skills/answer", headers=auth, json={"text": "yes"}).status_code == 409
    assert client.post("/api/taught-skills/stop", headers=auth).json() == {"stopped": False}



def test_a_courses_labs_page_and_reading_the_board_check_the_lab(client, context, tmp_path, monkeypatch):
    """GET /api/labs/esp32: the course page; POST .../read with the board saying five blinks: the blink check passed and
    kept; an unknown lab is 422, a course without labs 404, and both need a sign-in.
    The serial stub takes the board's speed too."""
    from core import esp32_lab, paths
    from core.esp32_path import PROGRAM

    auth = _signed_in(client, context)
    assert client.get("/api/labs/esp32").status_code == 401
    if getattr(context, "paths", None) is None:
        context.paths = paths.PathBook(context, data_dir=tmp_path / "paths")
    monkeypatch.setattr(esp32_lab, "board", lambda *a, **k: {"port": "COM5", "description": "CP2102", "pio": [],
                                                             "missing": ""})
    monkeypatch.setattr(esp32_lab, "read_serial", lambda port, seconds, **kw: "MIA BLINK 1\nMIA BLINK 5\n")
    page = client.get("/api/labs/esp32?lesson=blink", headers=auth).json()
    assert page["available"] and page["lab"]["id"] == "blink" and page["board"]["port"] == "COM5"
    if context.paths.path("esp32") is None:
        context.paths.start(PROGRAM, "", *PROGRAM.plan)
    got = client.post("/api/labs/esp32/read", headers=auth, json={"lesson": "blink", "seconds": 60}).json()
    assert got["port"] == "COM5" and "MIA BLINK 5" in got["serial"] and got["results"][0]["passed"]
    assert context.paths.passed("esp32", "esp_blink")
    assert client.post("/api/labs/esp32/read", headers=auth, json={"lesson": "nope"}).status_code == 422
    assert client.post("/api/labs/guitar/read", headers=auth, json={"lesson": "blink"}).status_code == 404


def test_the_simulator_runs_a_lab_on_his_wires_and_says_where_his_build_is(client, context):
    """POST /api/labs/esp32/sim: the blink lab's LED backwards runs (serial counts) with the warning, step 1 done;
    a short doesn't run; an unknown terminal or lab is 422, another course 404, and it needs a sign-in."""
    auth = _signed_in(client, context)
    body = {"lesson": "blink", "wires": [["GPIO 2", "r1.a"], ["r1.b", "led1.cathode"], ["led1.anode", "GND"]]}
    assert client.post("/api/labs/esp32/sim", json=body).status_code == 401
    got = client.post("/api/labs/esp32/sim", headers=auth, json=body).json()
    assert got["sim"]["ran"] and "MIA BLINK" in got["sim"]["serial"] and "backwards" in got["sim"]["said"]
    assert [s["done"] for s in got["build"]["steps"]] == [True, False, False]
    short = client.post("/api/labs/esp32/sim", headers=auth, json={"lesson": "pot", "wires": [["3V3", "GND"]]}).json()
    assert short["sim"]["ran"] is False
    bad = {"lesson": "blink", "wires": [["GPIO 2", "nowhere"]]}
    assert client.post("/api/labs/esp32/sim", headers=auth, json=bad).status_code == 422
    assert client.post("/api/labs/esp32/sim", headers=auth, json={"lesson": "nope"}).status_code == 422
    assert client.post("/api/labs/guitar/sim", headers=auth, json={"lesson": "blink"}).status_code == 404


def test_the_bench_checks_his_free_build_and_needs_a_sign_in(client, context):
    """POST /api/bench/check: an HC-SR04's ECHO straight into the ESP32 is a stop; GET /api/bench lists the boards;
    an unknown part is 422; both need a sign-in."""
    assert client.get("/api/bench").status_code == 401
    auth = _signed_in(client, context)
    assert [b["id"] for b in client.get("/api/bench?board=nano", headers=auth).json()["boards"]][:2] == ["esp32dev",
                                                                                                    "mega"]
    body = {"board": "esp32dev", "parts": [{"id": "p1", "spec": "hcsr04"}],
            "wires": [["p1.vcc", "VIN"], ["p1.gnd", "GND"], ["p1.echo", "GPIO 18"]]}
    got = client.post("/api/bench/check", headers=auth, json=body).json()
    assert got["problems"][0]["level"] == "stop" and "D18" in got["problems"][0]["text"]
    bad = dict(body, parts=[{"id": "p1", "spec": "nope"}])
    assert client.post("/api/bench/check", headers=auth, json=bad).status_code == 422


def test_the_desktop_search_answers_signed_in_with_krunner_shaped_matches(client, context):
    """/api/desktop/search (D3): signed in only; a destination by name first, the Ask MIA line last."""
    assert client.get("/api/desktop/search?q=garage").status_code == 401
    token = client.post("/api/login", json={"profile_id": _profile_id(context), "password": "hunter2"}).json()["token"]
    body = client.get("/api/desktop/search?q=garage", headers={"Authorization": f"Bearer {token}"}).json()
    assert body["matches"][0][1] == "Garage" and body["matches"][-1][1] == "Ask MIA: garage"
    assert body["matches"][-1][0] == "ask:garage" and set(body["matches"][0][5]) == {"subtext"}


def test_the_desktop_today_card_answers_signed_in_with_its_parts(client, context):
    """/api/desktop/today (D8): signed in only; the card's parts are all there."""
    assert client.get("/api/desktop/today").status_code == 401
    token = client.post("/api/login", json={"profile_id": _profile_id(context), "password": "hunter2"}).json()["token"]
    body = client.get("/api/desktop/today", headers={"Authorization": f"Bearer {token}"}).json()
    assert set(body) == {"greeting", "date", "weather", "needs", "due", "next", "status"}
    assert body["greeting"] and isinstance(body["needs"], int)
