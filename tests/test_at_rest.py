"""
tests.test_at_rest
====================

MIA's most private files sealed at rest (DEC-0126, core/at_rest.py): a sealed name is written as an AES-256-GCM
envelope and read back, any other file stays plain; a plain file still reads (each store moves at its next save); a
file that won't open is copied aside before the error, so a store starting empty can't lose it (and every sealed
store starts empty rather than stopping MIA, a store whose file is a module constant too, and a sealed file kept by functions reads as none; every file naming a sealed file reads it with open_text); a changed file is
refused; a recovery key brings a key back; sync and export carry the real content; the Fix-It Log is written whole,
sealed, and never part of an undoable change; the history is sealed a line at a time; and, on Windows, the key is protected by DPAPI and only opens for this
Windows user.
"""

import json
import sys
import zipfile
from pathlib import Path

from unittest.mock import MagicMock

import pytest

from core import at_rest
from core.atomic_write import atomic_write_text
from core.conversation_manager import ConversationManager
from core.user_memory_manager import UserMemoryManager

KEY = bytes(range(32))


@pytest.fixture(autouse=True)
def test_key(tmp_path, monkeypatch):
    """Each test seals with the suite's test key and keeps its key file in its own folder."""
    monkeypatch.setattr(at_rest, "KEY_DIR", tmp_path / ".keys")
    at_rest.use_key(KEY)
    yield
    at_rest.use_key(KEY)


def test_a_sealed_name_is_written_sealed_and_reads_back_while_others_stay_plain(tmp_path):
    """conversations.json on disk is an envelope with no trace of its words; notes.json is untouched."""
    secret, plain = tmp_path / "conversations.json", tmp_path / "notes.json"
    atomic_write_text(secret, json.dumps({"said": "my bank is Lakeside"}))
    atomic_write_text(plain, json.dumps({"said": "buy milk"}))
    on_disk = secret.read_text(encoding="utf-8")
    assert on_disk.startswith(at_rest.PREFIX) and "Lakeside" not in on_disk
    assert json.loads(at_rest.open_text(secret)) == {"said": "my bank is Lakeside"}
    assert "buy milk" in plain.read_text(encoding="utf-8") and at_rest.open_text(plain) == plain.read_text("utf-8")


def test_the_stores_read_their_old_plain_files_and_seal_them_at_the_next_save(tmp_path):
    """A plain user_memories.json from before DEC-0126 loads; the store's next save seals it."""
    (tmp_path / "user_memories.json").write_text(json.dumps([]), encoding="utf-8")
    store = UserMemoryManager(MagicMock(), data_dir=tmp_path)
    assert store.all_memories() == []
    store.add_memory("Their sister is called Rowan")
    on_disk = (tmp_path / "user_memories.json").read_text(encoding="utf-8")
    assert at_rest.is_sealed(on_disk) and "Rowan" not in on_disk
    assert [m.text for m in UserMemoryManager(MagicMock(), data_dir=tmp_path).all_memories()] == [
        "Their sister is called Rowan"]


def test_a_conversation_store_round_trips_through_its_sealed_file(tmp_path):
    """Saved and loaded again by a fresh store, the same conversations."""
    store = ConversationManager(MagicMock(), data_dir=tmp_path)
    talk = store.create_conversation()
    store.add_message(talk.conversation_id, "user", "I owe Dana forty dollars")
    on_disk = (tmp_path / "conversations.json").read_text(encoding="utf-8")
    assert at_rest.is_sealed(on_disk) and "Dana" not in on_disk
    again = ConversationManager(MagicMock(), data_dir=tmp_path).get_conversation(talk.conversation_id)
    assert again.messages[-1].content == "I owe Dana forty dollars"


def test_a_file_whose_key_is_gone_is_copied_aside_before_the_error(tmp_path):
    """Sealed with one key, opened with another: UnreadableFile, and a byte-for-byte copy kept beside it."""
    path = tmp_path / "life_notes.json"
    atomic_write_text(path, '{"notes": []}')
    before = path.read_bytes()
    at_rest.use_key(bytes(32))
    with pytest.raises(at_rest.UnreadableFile) as caught:
        at_rest.open_text(path)
    assert caught.value.aside.read_bytes() == before and "isn't held" in str(caught.value)


def test_a_changed_sealed_file_is_refused_not_misread(tmp_path):
    """One character of the ciphertext changed: GCM refuses it."""
    path = tmp_path / "journal_entries.json"
    atomic_write_text(path, "[]")
    text = path.read_text(encoding="utf-8")
    flipped = text[:-6] + ("A" if text[-6] != "A" else "B") + text[-5:]
    path.write_text(flipped, encoding="utf-8")
    with pytest.raises(at_rest.UnreadableFile) as caught:
        at_rest.open_text(path)
    assert "changed or damaged" in str(caught.value)


def test_sealing_twice_doesn_t_wrap_an_envelope_in_another(tmp_path):
    """Undo writes a file's old bytes back; a sealed text given to seal comes back as it is."""
    once = at_rest.seal("hello")
    assert at_rest.seal(once) == once and at_rest.unseal(once) == "hello"


def test_the_recovery_key_brings_the_key_back_and_old_files_open(tmp_path):
    """Written out in groups of five and taken back (any case, any spaces): the same key id, the old file opens."""
    path = tmp_path / "conversations.json"
    atomic_write_text(path, "[1, 2]")
    code = at_rest.recovery_key()
    assert all(len(g) <= 5 for g in code.split("-"))
    at_rest.use_key(bytes(32))  # another key, as on a reinstalled Windows
    assert at_rest.restore(code.lower().replace("-", " ")) == at_rest._kid(KEY)
    assert at_rest.open_text(path) == "[1, 2]"
    with pytest.raises(ValueError):
        at_rest.restore("not a key")


def test_sync_and_export_carry_the_real_content(tmp_path):
    """open_bytes gives a sealed file's content (so both sides hash and merge the same thing); plain bytes pass."""
    path, other = tmp_path / "conversations.json", tmp_path / "kitchen.json"
    atomic_write_text(path, '{"a": 1}')
    other.write_bytes(b'{"b": 2}')
    assert at_rest.open_bytes(path) == b'{"a": 1}' and at_rest.open_bytes(other) == b'{"b": 2}'


def test_the_account_export_holds_readable_files(tmp_path):
    """The export's _add writes a sealed file's content into the zip, and copies any other file."""
    from core.account_data import _add

    sealed, plain = tmp_path / "conversations.json", tmp_path / "workouts.json"
    atomic_write_text(sealed, '{"talk": "hi"}')
    plain.write_text("[]", encoding="utf-8")
    out = tmp_path / "export.zip"
    with zipfile.ZipFile(out, "w") as archive:
        _add(archive, sealed, "personal/conversations.json")
        _add(archive, plain, "personal/workouts.json")
    with zipfile.ZipFile(out) as archive:
        assert archive.read("personal/conversations.json") == b'{"talk": "hi"}'
        assert archive.read("personal/workouts.json") == b"[]"


def test_seal_now_seals_the_plain_ones_and_leaves_the_rest(tmp_path):
    """Two plain sealed-kind files and one other: two sealed, the other untouched; again, none."""
    for name in ("conversations.json", "life_notes.json", "kitchen.json"):
        (tmp_path / name).write_text("{}", encoding="utf-8")
    assert at_rest.seal_now([tmp_path]) == 2
    assert (tmp_path / "kitchen.json").read_text(encoding="utf-8") == "{}"
    assert at_rest.seal_now([tmp_path]) == 0


@pytest.mark.skipif(sys.platform != "win32", reason="DPAPI is Windows'")
def test_on_windows_the_key_file_holds_only_a_dpapi_protected_key(tmp_path):
    """The real path: a key made, written protected (the raw key nowhere in the file), opened again after forget."""
    at_rest.use_key(None)
    path = tmp_path / "conversations.json"
    atomic_write_text(path, '"kept"')
    record = json.loads(at_rest.key_file().read_text(encoding="utf-8"))
    at_rest.forget()
    assert at_rest.open_text(path) == '"kept"'
    raw = at_rest._key_for(record["current"])
    assert raw is not None and raw.hex() not in at_rest.key_file().read_text(encoding="utf-8")
    assert at_rest.status()["protection"] == "dpapi"


@pytest.mark.skipif(sys.platform != "win32", reason="DPAPI is Windows'")
def test_a_key_file_that_won_t_open_is_never_replaced(tmp_path):
    """A key file this Windows user can't open: sealing stops, files are written plain, the key file stays."""
    at_rest.use_key(None)
    at_rest.KEY_DIR.mkdir(parents=True)
    at_rest.key_file().write_text(json.dumps({"v": 1, "current": "abcd1234", "keys": [
        {"id": "abcd1234", "blob": "bm90IGEgZHBhcGkgYmxvYg=="}]}), encoding="utf-8")
    before = at_rest.key_file().read_text(encoding="utf-8")
    path = tmp_path / "conversations.json"
    atomic_write_text(path, "[]")
    assert path.read_text(encoding="utf-8") == "[]" and not at_rest.status()["sealing"]
    assert at_rest.key_file().read_text(encoding="utf-8") == before


SEALED_STORES = [
    ("core.brand_kit", "BrandKit", "brand_kit.json"),  # the maker business
    ("core.channel_profit", "ProfitSettings", "channel_profit.json"),  # the maker business
    ("core.consignment", "ConsignmentBook", "consignment.json"),  # the maker business
    ("core.cure_dry", "CureDryBook", "cure_dry.json"),  # the maker business
    ("core.event_debrief", "DebriefBook", "event_debriefs.json"),  # the maker business
    ("core.maker_balance", "BalanceBook", "maker_balance.json"),  # the maker business
    ("core.maker_classes", "ClassBook", "maker_classes.json"),  # the maker business
    ("core.maker_experiments", "ExperimentBook", "maker_experiments.json"),  # the maker business
    ("core.maker_marketing", "MarketingBook", "maker_marketing.json"),  # the maker business
    ("core.maker_requests", "RequestBook", "maker_requests.json"),  # the maker business
    ("core.wood_lineage", "LineageBook", "wood_lineage.json"),  # the maker business
    ("core.square_sales", "SquareBook", "square_sales.json"),  # the maker business
    ("core.content_library", "ContentLibrary", "content_library.json"),  # the maker business
    ("core.festival_finder", "FestivalBook", "festivals.json"),  # the maker business
    ("core.listing_sync", "ListingBook", "listing_links.json"),  # the maker business
    ("core.conversation_manager", "ConversationManager", "conversations.json"),
    ("core.conversation_manager", "ConversationManager", "chat_projects.json"),
    ("core.conversation_manager", "ConversationManager", "chat_project_files.json"),
    ("core.journal_manager", "JournalManager", "journal_entries.json"),
    ("core.user_memory_manager", "UserMemoryManager", "user_memories.json"),
    ("core.life_notes", "LifeNotes", "life_notes.json"),
    ("core.relationships_manager", "RelationshipsManager", "relationships_people.json"),
    ("core.relationships_manager", "RelationshipsManager", "relationships_pets.json"),
    ("core.finance_manager", "FinanceManager", "financial_snapshots.json"),
    ("core.budget_manager", "BudgetManager", "savings_goals.json"),
    ("core.insurance", "InsuranceBook", "insurance.json"),
    ("core.gps_tracks", "GpsTracks", "gps_tracks.json"),
    ("core.operating_journal", "OperatingJournal", "operating_journal.json"),
    ("core.turn_trace", "TurnTraces", "turn_traces.jsonl"),
    ("core.health_manager", "HealthStore", "health.json"),
    ("core.id_wallet", "IdWallet", "id_wallet.json"),
    ("core.intent_manager", "IntentManager", "intents.json"),
    ("core.communication_gate", "CommunicationGate", "communication_log.json"),
    ("core.freedom", "FreedomLog", "freedom_log.json"),
    ("core.recreation", "RecreationLog", "recreation.json"),
    ("core.paths", "PathBook", "paths.json"),
    ("core.browser_routines", "BrowserRoutines", "browser_routines.json"),
    ("core.living_worlds", "LivingWorldsBook", "living_worlds.json"),
    ("core.response_style", "StyleBook", "response_styles.json"),
    ("core.direction", "DirectionBook", "directions.json"),
    ("core.connections", "ConnectionBook", "connections.json"),
    ("core.email_drafts", "EmailDrafts", "email_drafts.json"),
    ("core.places", "Places", "places.json"),
    ("core.work_dungeon", "DungeonBook", "work_dungeon.json"),
    ("core.smart_closet", "ClosetBook", "smart_closet.json"),
    ("core.world_intel", "WorldBook", "world_intel.json"),
    ("core.price_book", "PriceBook", "price_observations.json"),
    ("core.focus_timer", "FocusBook", "focus_sessions.json"),  # their focus time (DEC-0318)
    ("core.iou_book", "IouBook", "ious.json"),  # money owed him (DEC-0301)
    ("core.taught_skills", "SkillBook", "taught_skills.json"),
    ("core.condition_watch", "WatchList", "condition_watches.json"),
    ("core.standing_reports", "ReportList", "standing_reports.json"),
    ("core.notification_manager", "NotificationManager", "notifications.json"),
    ("core.workout_manager", "WorkoutManager", "workout_exercises.json"),
    ("core.workout_manager", "WorkoutManager", "workout_templates.json"),
    ("core.workout_manager", "WorkoutManager", "workout_sessions.json"),
    ("core.fitness_manager", "FitnessManager", "fitness.json"),
    ("core.reward_shop", "RewardShop", "reward_shop.json"),
    ("core.boss_battles", "BossBook", "boss_battles.json"),
    ("core.questlines", "QuestBook", "questlines.json"),
    ("core.world_map", "WorldMap", "world_map.json"),
    ("core.classroom_manager", "ClassroomManager", "classroom_subjects.json"),
    ("core.classroom_manager", "ClassroomManager", "classroom_courses.json"),
    ("core.classroom_manager", "ClassroomManager", "classroom_lessons.json"),
    ("core.answer_ratings", "AnswerRatings", "answer_ratings.json"),
    ("core.creations", "Creations", "creations.json"),
    ("core.record_sets", "RecordSets", "record_sets.json"),
    ("core.online_watch", "OnlineReminders", "online_reminders.json"),
    ("core.activity_watch", "ActivityLog", "activity.json"),
    ("core.recall_index", "RecallIndex", "recall_index.json"),
    ("core.art_studio", "ArtStore", "art.json"),
    ("core.the_loop", "LoopBook", "loop.json"),
    ("core.training_session", "TrainingStore", "training_session.json"),
    ("core.cooking_session", "CookingStore", "cooking_session.json"),
    ("core.saga", "SagaMoments", "saga_moments.json"),
    ("core.failure_log", "FailureLog", "failures.jsonl"),
    ("core.failure_log", "FailureLog", "failure_state.json"),
    ("core.trade_session", "TradeStore", "trade_session.json"),
    ("core.requirements", "RequirementBook", "requirements.json"),  # WP-04, 2026-11-20
    ("core.shelf", "Shelf", "shelf.json"),
    ("core.step_plans", "StepPlanBook", "step_plans.json"),
    ("core.project_plans", "ProjectPlanBook", "project_plans.json"),
    ("core.inventions", "InventionBook", "inventions.json"),
    ("core.teamwork", "TeamworkBook", "teamwork.json"),
    ("core.alarm_manager", "AlarmManager", "alarms.json"),
    ("core.business_book", "BusinessBook", "business.json"),
    ("core.craft_recipes", "CraftRecipeBook", "craft_recipes.json"),
    ("core.energy_manager", "EnergyManager", "energy_sources.json"),
    ("core.flock", "FlockBook", "flock.json"),
    ("core.grow_lab", "GrowLab", "grow_lab.json"),
    ("core.job_manager", "JobManager", "jobs.json"),
    ("core.links", "LinkStore", "links.json"),
    ("core.maintenance_manager", "MaintenanceManager", "maintenance.json"),
    ("core.obligations", "ObligationBook", "obligations.json"),
    ("core.project_manager", "ProjectManager", "projects.json"),
    ("core.task_manager", "TaskManager", "tasks.json"),
    ("core.trip_manager", "TripManager", "trips.json"),
    ("core.waypoint_manager", "WaypointManager", "waypoints.json"),
    ("core.business_use", "BusinessUseManager", "business_use.json"),
    ("core.component_manager", "ComponentManager", "component_usage_log.json"),
    ("core.component_manager", "ComponentManager", "components.json"),
    ("core.bench_builds", "BuildBook", "bench_builds.json"),
    ("core.insight_manager", "InsightManager", "insights.json"),
    ("core.insight_manager", "InsightManager", "recommendations.json"),
    ("core.inventory_manager", "InventoryManager", "inventory_items.json"),
    ("core.inventory_manager", "InventoryManager", "inventory_usage_log.json"),
    ("core.material_manager", "MaterialManager", "material_usage_log.json"),
    ("core.material_manager", "MaterialManager", "materials.json"),
    ("core.product_manager", "ProductManager", "product_usage_log.json"),
    ("core.product_manager", "ProductManager", "products.json"),
    ("core.real_estate_manager", "RealEstateManager", "properties.json"),
    ("core.script_library_manager", "ScriptLibraryManager", "scripts.json"),
    ("core.expedition_manager", "ExpeditionManager", "expeditions.json"),
    ("core.kitchen_manager", "KitchenManager", "kitchen_recipes.json"),
    ("core.kitchen_manager", "KitchenManager", "kitchen_pantry.json"),
    ("core.kitchen_manager", "KitchenManager", "kitchen_grocery_list.json"),
    ("core.kitchen_manager", "KitchenManager", "kitchen_meal_log.json"),
    ("core.kitchen_manager", "KitchenManager", "kitchen_recipe_user_stats.json"),
    ("core.ledger_manager", "LedgerManager", "expenses.json"),
    ("core.ledger_manager", "LedgerManager", "revenue.json"),
    ("core.net_worth_history", "NetWorthHistory", "net_worth_history.json"),
    ("core.plan_library", "PlanLibrary", "plans.json"),
    ("core.sensors", "SensorStore", "sensors.json"),
    ("core.lite_capture_manager", "LiteCaptureManager", "capture_proposals.json"),
    ("core.homestead_manager", "HomesteadManager", "homestead_snapshots.json"),
    ("core.inbox_manager", "InboxManager", "inbox.json"),
    ("core.textbook_manager", "TextbookManager", "textbooks.json"),
    ("core.data_logger_manager", "DataLoggerManager", "data_logger_readings.json"),
    ("core.password_vault", "PasswordVault", "password_vault.json"),
    ("core.private_journal", "PrivateJournalManager", "private_journal.json"),
    ("core.private_journal", "PrivateJournalManager", "private_journal_keys.json"),
    ("core.calendar_manager", "CalendarManager", "calendar_events.json"),
]


# Stores whose file is a module constant, not a data folder: (module, class, the constant, file).
SEALED_FIXED = [
    ("core.pathway_manager", "PathwayManager", "_PROGRESS_FILE", "pathway_progress.json"),
    ("core.discovery_manager", "DiscoveryManager", "_PROPOSALS_FILE", "mission_proposals.json"),
    ("core.trail_map_library", "TrailMapLibrary", "_TRAIL_MAPS_FILE", "trail_maps.json"),
    ("core.mission_manager", "MissionManager", "_MISSIONS_FILE", "missions.json"),
    ("core.skill_manager", "SkillManager", "_SKILL_PROGRESS_FILE", "skill_progress.json"),
    ("core.skill_manager", "SkillManager", "_SKILL_XP_LOG_FILE", "skill_xp_log.json"),
    ("core.music_manager", "MusicManager", "_TRACKS_FILE", "music_tracks.json"),
    ("core.music_manager", "MusicManager", "_PLAYLISTS_FILE", "music_playlists.json"),
    ("core.recurring_mission_manager", "RecurringMissionManager", "_TEMPLATES_FILE", "recurring_mission_templates.json"),
]


@pytest.mark.parametrize("module, cls, attr, name", SEALED_FIXED)
def test_a_sealed_store_with_a_fixed_file_starts_empty_and_keeps_a_copy(tmp_path, monkeypatch, module, cls,
                                                                        attr, name):
    """The same as above, the store's file constant pointed at the test's folder."""
    import importlib

    found = importlib.import_module(module)
    for other in [a for a in dir(found) if a.endswith("_FILE") and isinstance(getattr(found, a), Path)]:
        monkeypatch.setattr(found, other, tmp_path / getattr(found, other).name)
    at_rest.use_key(bytes(32))
    atomic_write_text(tmp_path / name, "[]")
    before = (tmp_path / name).read_bytes()
    at_rest.use_key(KEY)
    context = MagicMock()
    context.config.get.side_effect = lambda key, default=None: default
    getattr(found, cls)(context)
    [aside] = tmp_path.glob(name + ".unreadable-*")
    assert aside.read_bytes() == before


# Stores kept by functions, not classes: (module, reader, file, what the reader takes: a context whose person's
# folder is the test's, the folder itself, or the file's path).
SEALED_READERS = [
    ("core.capability_gaps", "load", "capability_gaps.json", "context"),
    ("core.good_news", "heard", "good_news_heard.json", "context"),
    ("core.good_news", "following", "good_news_following.json", "context"),
    ("core.inbox_mail", "load_state", "inbox_mail_state.json", "path"),
    ("core.seasons", "kept", "seasons.json", "context"),
    ("core.why_graph", "load_checkpoints", "why_checkpoints.json", "context"),
    ("core.sync", "SyncState.game", "game.json", "folder"),
    ("core.youtube_music", "key_in", "youtube_key.json", "path"),
    ("core.bambu", "load", "printers.json", "path"),
    ("core.print_queue", "entries_in", "print_queue.json", "path"),
    ("core.etsy_api", "load", "etsy_key.json", "path"),
    ("core.publish_queue", "PublishQueue.all", "publish_queue.json", "folder"),
    ("core.engagement", "EngagementStore.all", "engagement.json", "folder"),
    ("core.post_results", "PostResults.all_snapshots", "post_results.json", "folder"),
]


def test_every_sealed_name_has_its_store_here():
    """SEALED and these three lists agree, so each sealed file's store (or reader) is tested below."""
    names = [name for _, _, name in SEALED_STORES] + [name for _, _, name, _ in SEALED_READERS] + \
        [name for _, _, _, name in SEALED_FIXED]
    assert set(names) == set(at_rest.SEALED)


@pytest.mark.parametrize("module, reader, name, takes", SEALED_READERS)
def test_a_sealed_file_kept_by_functions_reads_as_none_and_keeps_a_copy(tmp_path, module, reader, name, takes):
    """Sealed under a key that's gone: the reader gives nothing back rather than failing, and the file's copy is
    set aside. A reader written "Class.method" is a method of the class made with what it takes."""
    import importlib
    from types import SimpleNamespace

    at_rest.use_key(bytes(32))
    atomic_write_text(tmp_path / name, "{}")
    before = (tmp_path / name).read_bytes()
    at_rest.use_key(KEY)
    found = importlib.import_module(module)
    owner, _, method = reader.rpartition(".")  # "Class.method": a method of the class made with what it takes
    read = (lambda given: getattr(getattr(found, owner)(given), method)()) if owner else getattr(found, reader)
    mine = SimpleNamespace(data_dir=tmp_path)  # the person's folder, wherever a reader looks for it
    given = {"context": SimpleNamespace(failures=mine, intents=mine), "folder": tmp_path,
             "path": tmp_path / name}[takes]
    assert not read(given)
    [aside] = tmp_path.glob(name + ".unreadable-*")
    assert aside.read_bytes() == before


@pytest.mark.parametrize("module, cls, name", SEALED_STORES)
def test_a_sealed_store_whose_file_won_t_open_starts_empty_and_keeps_a_copy(tmp_path, module, cls, name):
    """Sealed under a key that's gone: the store loads (MIA still starts), and the file's copy is set aside."""
    import importlib

    at_rest.use_key(bytes(32))
    atomic_write_text(tmp_path / name, "[]")
    before = (tmp_path / name).read_bytes()
    at_rest.use_key(KEY)
    store_class = getattr(importlib.import_module(module), cls)
    context = MagicMock()
    # A setting reads as its default, and a watched folder is this test's own, never a folder named after a mock.
    context.config.get.side_effect = lambda key, default=None: (str(tmp_path / "watched") if key.endswith("_folder")
                                                               else default)
    store_class(context, data_dir=tmp_path)
    [aside] = tmp_path.glob(name + ".unreadable-*")
    assert aside.read_bytes() == before


def test_every_file_that_names_a_sealed_file_reads_it_with_open_text():
    """A core, server or tools file with a sealed name in it and a read_text or json.load must use open_text (or be one
    of the few that only list names), so no reader is left behind when a name joins SEALED."""
    from pathlib import Path

    root = Path(at_rest.__file__).resolve().parent.parent
    lists_only = {"core/at_rest.py", "core/personal_data.py", "core/sync.py", "core/account_data.py",
                  "core/conversation_modes.py", "core/talk_it_out.py"}
    missing = []
    for folder in ("core", "server", "tools", "modules", "gui"):
        for path in (root / folder).rglob("*.py"):
            rel = path.relative_to(root).as_posix()
            text = path.read_text(encoding="utf-8")
            if rel in lists_only or not any(f'"{n}"' in text for n in at_rest.SEALED):
                continue
            if ("read_text" in text or "json.load(" in text) and "open_text" not in text:
                missing.append(rel)
    assert not missing, missing


def test_the_fix_it_log_is_written_sealed_whole_and_reads_back(tmp_path):
    """Each stumble rewrites failures.jsonl whole, sealed: no trace of what was said on disk, every line read back,
    a plain log from before is read and sealed by the next one, and past the limit the newest three fifths stay."""
    from unittest.mock import MagicMock

    from core import failure_log

    (tmp_path / "failures.jsonl").write_text('{"event_id": "old", "at": "2026-11-01T00:00:00+00:00", '
                                             '"kind": "slow"}\n', encoding="utf-8")
    book = failure_log.FailureLog(MagicMock(), data_dir=tmp_path)
    book.record("report", prompt="the gate code is wrong in my notes")
    disk = (tmp_path / "failures.jsonl").read_text(encoding="utf-8")
    assert at_rest.is_sealed(disk) and "gate" not in disk
    assert [e["kind"] for e in book.events()] == ["slow", "report"]
    book.learn("feed the hens", "log_flock")
    assert at_rest.is_sealed((tmp_path / "failure_state.json").read_text(encoding="utf-8"))
    assert failure_log.FailureLog(MagicMock(), data_dir=tmp_path).phrases[0]["said"] == "feed the hens"
    keep = failure_log._MAX_LINES
    try:
        failure_log._MAX_LINES = 5
        for _ in range(4):
            book.record("slow")
        assert len(book.events()) == 3  # six lines went over five: the newest three fifths of five
    finally:
        failure_log._MAX_LINES = keep


def test_a_stumble_written_during_a_change_is_never_part_of_it(tmp_path):
    """A tool that errors while an Assistant change is recorded writes to the Fix-It Log; "undo that" must not take
    the stumble back, and a change that touched nothing else isn't kept at all."""
    from unittest.mock import MagicMock

    from core import failure_log, undo_log

    book = failure_log.FailureLog(MagicMock(), data_dir=tmp_path)
    other = tmp_path / "notes.json"
    with undo_log.recording("a tool that broke", "p1") as change:
        book.record("tool_error", tool="log_shift", error="boom")
    assert change.files == {}
    with undo_log.recording("a tool that wrote, then broke", "p1") as change:
        atomic_write_text(other, "{}")
        book.record("tool_error", tool="log_shift", error="boom")
    assert list(change.files) == [other]


def test_the_history_is_sealed_a_line_at_a_time_and_sync_carries_it_open(tmp_path):
    """life_events.jsonl (LINE_SEALED): a line appended is its own envelope; a file mixing plain lines from before,
    sealed lines and one that won't open here opens line by line (that one kept as it is, never the rest lost); sync
    reads its real content wherever the sealed lines are, and a merge written back is sealed line by line."""
    from core import your_data

    path = tmp_path / "life_events.jsonl"
    assert at_rest.line_sealed(path) and not at_rest.line_sealed(tmp_path / "notes.jsonl")
    stranger = at_rest.PREFIX + "deadbeef:bm90IGEgcmVhbCBsaW5l"
    path.write_text('{"a": "plain before"}\n' + at_rest.seal_line(path, '{"b": "Added a person: Sam"}') + "\n"
                    + stranger + "\n", encoding="utf-8")
    assert "Sam" not in path.read_text(encoding="utf-8")
    opened = at_rest.open_text(path)
    assert opened.splitlines() == ['{"a": "plain before"}', '{"b": "Added a person: Sam"}', stranger]
    assert at_rest.open_bytes(path) == opened.encode("utf-8")  # the first line is plain: still opened for sync
    assert your_data.describe(path)["sealed"] is False  # older lines are plain: not all of it is sealed
    atomic_write_text(path, '{"a": 1}\n{"b": 2}\n')  # a sync merge written back
    raw = path.read_text(encoding="utf-8").splitlines()
    assert len(raw) == 2 and all(at_rest.is_sealed(x) for x in raw)
    assert at_rest.open_text(path) == '{"a": 1}\n{"b": 2}\n' and your_data.describe(path)["sealed"] is True
    assert "life_events.jsonl" in at_rest.status()["lines"] and at_rest.seal_line(tmp_path / "notes.jsonl", "x") == "x"


def test_sealing_the_earlier_history_keeps_every_line_and_waits_for_mia_to_close(tmp_path, monkeypatch, capsys):
    """seal_history seals a history's plain lines once, every line kept in order (sealed ones and one that won't open
    as they were); a history already all sealed isn't touched; the command refuses while MIA is open."""
    from tools import data_key

    mine = tmp_path / "me"
    mine.mkdir()
    stranger = at_rest.PREFIX + "deadbeef:bm90IGEgcmVhbCBsaW5l"
    path = mine / "life_events.jsonl"
    path.write_text('{"n": 1}\n' + at_rest.seal_line(path, '{"n": 2}') + "\n" + stranger + "\n" + '{"n": 3}\n',
                    encoding="utf-8")
    before = at_rest.open_text(path)
    assert at_rest.seal_history([tmp_path, mine]) == 1
    raw = [x for x in path.read_text(encoding="utf-8").splitlines() if x]
    assert len(raw) == 4 and all(at_rest.is_sealed(x) for x in raw) and raw[2] == stranger
    assert at_rest.open_text(path) == before
    assert at_rest.seal_history([mine]) == 0  # all sealed now
    monkeypatch.setattr(data_key, "folders", lambda: [mine])
    monkeypatch.setattr(data_key, "mia_open", lambda: True)
    assert data_key.main(["seal", "--history"]) == 1 and "Close her first" in capsys.readouterr().out
    monkeypatch.setattr(data_key, "mia_open", lambda: False)
    assert data_key.main(["seal", "--history"]) == 0 and "0 histories" in capsys.readouterr().out
