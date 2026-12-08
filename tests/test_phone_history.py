"""
Phone conversations in the desktop's History, open screens refreshing
after changes made elsewhere (core/main_thread.py, ModuleBase.refresh,
MainWindow), and per-turn timings for the phone.
A file put in a project from the page: read, listed, and given to her in that project's chats.
"""

import json
import threading
from datetime import datetime, timedelta
from types import SimpleNamespace

import pytest
from fastapi.testclient import TestClient

import core.conversation_manager as conversation_module
import server.app as server_app_module
from core.assistant_actions import AssistantAction, AssistantActionRegistry
from core.at_rest import open_text
from core.conversation_manager import ConversationManager
from core.event_bus import EventBus
from core.main_thread import publish
from modules.module_base import ModuleBase
from server.app import describe_timings, phone_title, turn_timings
from tests.test_server_app import _FakeLLM, _FakeVoice, context  # noqa: F401  (`context` is the fixture)


# ------------------------------------------------------------------ the main-thread hand-off


def test_publish_on_the_main_thread_is_direct():
    seen = []
    ctx = SimpleNamespace(events=EventBus(), main_thread_call=lambda fn: pytest.fail("not needed on the main thread"))
    ctx.events.subscribe("x", lambda **kw: seen.append(kw))
    publish(ctx, "x", a=1)
    assert seen == [{"a": 1}]


def test_publish_from_another_thread_is_handed_to_the_main_thread():
    seen, handed = [], []
    ctx = SimpleNamespace(events=EventBus(), main_thread_call=handed.append)
    ctx.events.subscribe("x", lambda **kw: seen.append(kw))
    worker = threading.Thread(target=publish, args=(ctx, "x"), kwargs={"a": 2})
    worker.start()
    worker.join()
    assert seen == [] and len(handed) == 1  # nothing touched the screen from the worker
    handed[0]()
    assert seen == [{"a": 2}]


def test_the_qt_invoker_runs_on_the_gui_thread():
    from PySide6.QtWidgets import QApplication

    from core.application import MainThreadInvoker

    app = QApplication.instance() or QApplication([])
    invoker = MainThreadInvoker()
    ran_on = []
    worker = threading.Thread(target=invoker.call, args=(lambda: ran_on.append(threading.current_thread()),))
    worker.start()
    worker.join()
    for _ in range(20):
        app.processEvents()
    assert ran_on == [threading.main_thread()]


def test_tools_that_change_things_announce_it():
    changed = []
    ctx = SimpleNamespace(events=EventBus())
    ctx.events.subscribe("records.changed", lambda **kw: changed.append(kw["action"]))
    registry = AssistantActionRegistry()
    for name in ("add_grocery_item", "list_grocery_list", "get_budget_summary"):
        registry.register(AssistantAction(name=name, domain="x", description="", parameters={},
                                          handler=lambda c, a: "ok"))
    for name in ("add_grocery_item", "list_grocery_list", "get_budget_summary"):
        registry.execute(ctx, name, {})
    assert changed == ["add_grocery_item"]


# ------------------------------------------------------------------ screens refreshing


class _Module(ModuleBase):
    """A module that counts how often it was asked to refresh."""
    module_id = "fake"

    def __init__(self, context):
        """Not refreshed yet."""
        super().__init__(context)
        self.refreshed = 0

    def get_widget(self):
        """Any object stands in for its widget."""
        return object()

    def _refresh(self):
        """Counts a refresh."""
        self.refreshed += 1


def test_module_refresh_defaults_to_its_own_refresh():
    module = _Module(None)
    module.refresh()
    assert module.refreshed == 1


def test_main_window_refreshes_the_open_screen_now_and_others_when_opened():
    from gui.main_window import MainWindow

    shown, hidden = _Module(None), _Module(None)
    shown_widget, hidden_widget = object(), object()
    window = SimpleNamespace(
        _module_widgets={"shown": shown_widget, "hidden": hidden_widget}, _stale_modules=set(),
        _stack=SimpleNamespace(currentWidget=lambda: shown_widget),
        module_manager=SimpleNamespace(get={"shown": shown, "hidden": hidden}.get),
    )
    window._refresh_module = lambda module_id: MainWindow._refresh_module(window, module_id)
    MainWindow._on_records_changed(window)
    assert (shown.refreshed, hidden.refreshed) == (1, 0) and window._stale_modules == {"hidden"}
    window._refresh_module("hidden")  # what open_module() does for a stale screen
    assert hidden.refreshed == 1 and window._stale_modules == set()


def test_a_failing_refresh_never_takes_the_window_down():
    from gui.main_window import MainWindow

    class Broken(_Module):
        def _refresh(self):
            raise RuntimeError("boom")

    noted = []
    window = SimpleNamespace(_stale_modules={"b"}, module_manager=SimpleNamespace(get=lambda _id: Broken(None)),
                             _note_broken=lambda mid, problem: noted.append((mid, str(problem))))
    MainWindow._refresh_module(window, "b")
    assert window._stale_modules == set() and noted == [("b", "boom")]  # noted for the screens.broken loop


# ------------------------------------------------------------------ phone conversations in History


@pytest.fixture
def phone(context, tmp_path, monkeypatch):  # noqa: F811  (context is the imported fixture)
    """The phone's server signed in as Alice, with her own conversations, a pretend voice and model, and the calls handed to the desktop's thread."""
    monkeypatch.setattr(conversation_module, "_DATA_DIR", tmp_path / "data")
    monkeypatch.setattr(conversation_module, "_CONVERSATIONS_FILE", tmp_path / "data" / "conversations.json")
    context.conversations = ConversationManager(context)
    context.voice = _FakeVoice()
    context.llm = _FakeLLM()
    handed = []
    context.main_thread_call = handed.append
    client = TestClient(server_app_module.create_app(context))
    token = client.post("/api/login", json={"profile_id": "Alice", "password": "hunter2"}).json()["token"]
    client.headers.update({"Authorization": f"Bearer {token}"})
    # Phone turns go to the signed-in person's own conversations (core/personal_data.py).
    alice = context.profiles.list_profiles()[0].profile_id
    own = context.personal_data.view(alice).conversations
    return SimpleNamespace(client=client, context=context, handed=handed, conversations=own, file=own._conversations_file)


def test_phone_turns_are_saved_for_the_desktop_history(phone):
    """Two phone turns make one conversation the desktop's history shows, saved (sealed, DEC-0126) with all four
    messages."""
    updates = []
    phone.context.events.subscribe("conversation.updated", lambda **kw: updates.append(kw["conversation_id"]))
    first = phone.client.post("/api/voice/text", json={"text": "What's on my schedule today?"}).json()
    phone.client.post("/api/voice/text", json={"text": "And tomorrow?"})
    [conversation] = phone.conversations.all_conversations()
    assert conversation.title == "What's on my schedule today?"
    assert [m.role for m in conversation.messages] == ["user", "assistant", "user", "assistant"]
    saved = json.loads(open_text(phone.file))  # sealed on disk (DEC-0126)
    assert saved[0]["title"] == "What's on my schedule today?" and len(saved[0]["messages"]) == 4
    # Screens heard about it on the GUI thread, not the server's.
    assert updates == [] and len(phone.handed) >= 2
    for fn in phone.handed:
        fn()
    assert updates and set(updates) == {conversation.conversation_id}
    assert set(first["timings"]) == {"thinking", "speaking"}


def test_a_new_phone_conversation_after_hours_of_quiet(phone):
    phone.client.post("/api/voice/text", json={"text": "Good morning"})
    [morning] = phone.conversations.all_conversations()
    morning.updated_at = (datetime.now() - timedelta(hours=7)).isoformat(timespec="seconds")
    phone.client.post("/api/voice/text", json={"text": "Heading home now"})
    assert len(phone.conversations.all_conversations()) == 2


def test_off_the_record_on_the_phone_stays_off_the_record(phone):
    phone.client.post("/api/voice/text", json={"text": "Off the record, work was rough"})
    [conversation] = phone.conversations.all_conversations()
    assert conversation.title == "Off the record"
    saved = json.loads(open_text(phone.file))  # sealed on disk (DEC-0126)
    assert all("rough" not in m["content"] for c in saved for m in c["messages"])


def test_voice_turns_report_hearing_time(phone):
    import tests.test_server_app as server_tests

    phone.context.voice.transcript = "What's on my schedule today?"
    res = phone.client.post("/api/voice/turn", content=server_tests._wav_bytes(),
                            headers={"Content-Type": "audio/wav"}).json()
    assert set(res["timings"]) == {"hearing", "thinking", "speaking"}


def test_timing_and_title_wording():
    assert turn_timings(1.23, 3.41, 0.84) == {"hearing": 1.2, "thinking": 3.4, "speaking": 0.8}
    assert describe_timings(turn_timings(None, 2.0, 0.5)) == "thought 2.0s · spoke 0.5s"
    assert phone_title("  what's   on my schedule  ") == "What's on my schedule"
    assert phone_title("x" * 60).endswith("…") and len(phone_title("x" * 60)) == 41
    assert phone_title("how many eggs did the hens lay this week and last week") == "How many eggs did the hens lay this…"
    assert phone_title("") == "New chat"


def test_one_conversation_everywhere(phone):
    """DEC-0029 (ALICE pick 2): the person at the desktop continues the same
    conversation from the phone and the glasses, and can start a fresh one."""
    ctx = phone.context
    alice = ctx.profiles.list_profiles()[0].profile_id
    ctx.profiles.set_active_profile(alice)
    ctx.personal_data.activate(alice)  # what signing in at the desktop does
    assert ctx.conversations is phone.conversations
    started = ctx.conversations.get_or_create_active_conversation()
    ctx.conversations.add_message(started.conversation_id, "user", "Let's plan the garden")
    phone.client.post("/api/voice/text", json={"text": "Where were we?"})
    assert [m.content for m in started.messages][:2] == ["Let's plan the garden", "Where were we?"]
    thread = phone.client.get("/api/talk/thread").json()
    assert thread["conversation_id"] == started.conversation_id
    assert [m["content"] for m in thread["messages"]][:2] == ["Let's plan the garden", "Where were we?"]
    phone.client.post("/api/voice/reset")
    phone.client.post("/api/voice/text", json={"text": "Something new"})
    assert ctx.conversations.get_active_conversation_id() != started.conversation_id
    assert phone.client.get("/api/talk/thread").json()["messages"][0]["content"] == "Something new"


def test_the_glasses_log_goes_back_past_a_new_chat(phone):
    ctx = phone.context
    alice = ctx.profiles.list_profiles()[0].profile_id
    ctx.profiles.set_active_profile(alice)
    ctx.personal_data.activate(alice)
    started = ctx.conversations.get_or_create_active_conversation()
    ctx.conversations.add_message(started.conversation_id, "user", "Let's plan the garden")
    phone.client.post("/api/voice/reset")
    phone.client.post("/api/voice/text", json={"text": "Something new"})
    said = [m["content"] for m in phone.client.get("/api/talk/thread?earlier=1").json()["messages"]]
    assert "Let's plan the garden" in said and said.index("Let's plan the garden") < said.index("Something new")


def test_a_new_chat_started_in_a_project_is_kept_in_it_and_listed_with_it(phone):
    """New Chat inside a project: the next turn's conversation is in that project, and the chat list says so with
    the project counted; search finds it by what was said."""
    project = phone.conversations.create_project("Garden", "Short answers.")
    assert phone.client.post("/api/voice/reset", json={"project_id": project.project_id}).json() == \
        {"reset": True, "project_id": project.project_id}
    phone.client.post("/api/voice/text", json={"text": "When do I plant garlic?"})
    [chat] = phone.conversations.all_conversations()
    assert chat.project_id == project.project_id and chat.title == "When do I plant garlic?"
    page = phone.client.get("/api/talk/conversations").json()
    assert page["projects"][0]["count"] == 1 and page["conversations"][0]["project"] == "Garden"
    assert page["conversations"][0]["group"] == "Today" and page["conversations"][0]["current"]
    assert phone.client.get("/api/talk/conversations?q=garlic").json()["total"] == 1
    assert phone.client.get("/api/talk/conversations?q=tomatoes").json()["total"] == 0
    assert phone.client.get(f"/api/talk/conversations?project={project.project_id}").json()["total"] == 1
    phone.client.post("/api/voice/reset")
    assert not any(c["current"] for c in phone.client.get("/api/talk/conversations").json()["conversations"])


def test_an_old_chat_opened_from_the_list_is_continued_however_long_it_has_been_quiet(phone):
    """A chat quiet for days, opened on purpose, gets the next message (it isn't split into a new chat), and opening
    it alone doesn't move it up the list."""
    old = phone.conversations.create_conversation()
    phone.conversations.add_message(old.conversation_id, "user", "Plan the chicken coop.")
    old.updated_at = "2026-01-01T09:00:00"
    phone.conversations.save()
    assert phone.client.post("/api/talk/continue", json={"conversation_id": old.conversation_id}).status_code == 200
    assert old.updated_at == "2026-01-01T09:00:00"
    phone.client.post("/api/voice/text", json={"text": "How big should the run be?"})
    assert [m.content for m in old.messages][-2] == "How big should the run be?"
    assert len(phone.conversations.all_conversations()) == 1


def test_a_file_put_in_a_project_from_the_page_is_read_listed_and_given_to_her_in_its_chats(phone):
    """The upload keeps the file's text (a picture is refused with why, one too big as it comes in), the chat list
    shows it with its project, and the next turn in that project's chat hands it to the model."""
    import core.project_files as pf

    project = phone.conversations.create_project("Garden")
    url = f"/api/talk/projects/{project.project_id}/files"
    got = phone.client.post(url + "?name=seeds.txt", content=b"Garlic: plant the hardneck in October.")
    assert got.status_code == 200 and got.json()["name"] == "seeds.txt" and got.json()["size"] == 38
    refused = phone.client.post(url + "?name=coop.jpg", content=b"\xff\xd8")
    assert refused.status_code == 422 and "pictures" in refused.json()["detail"]
    assert phone.client.post(f"/api/talk/projects/nope/files?name=a.txt", content=b"x").status_code == 422
    big = phone.client.post(url + "?name=big.txt", content=b"x" * (pf.UPLOAD_MAX + 1))
    assert big.status_code == 413
    [listed] = phone.client.get("/api/talk/conversations").json()["projects"]
    assert [f["name"] for f in listed["files"]] == ["seeds.txt"]
    phone.client.post("/api/voice/reset", json={"project_id": project.project_id})
    said = phone.client.post("/api/voice/text", json={"text": "What does my file say?"}).json()
    assert phone.context.llm.chat_calls, said
    system = phone.context.llm.chat_calls[-1][0]["content"]
    assert "Their file “seeds.txt”" in system and "hardneck in October" in system
